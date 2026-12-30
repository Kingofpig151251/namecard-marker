#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SideBySide 名卡自動生成器（S3 Automation）

版本：v3.4（2026-12-30）——對應母版 v4（Round 26）＋Round 27 背面動態垂直流：
      13 個可變 placeholder（FIELD_*）＋3 個固定文字
      （STATIC_website／STATIC_org_name_zh／STATIC_org_name_en）。
      v4 佈局：姓名同一行動態 x（超出 fallback 兩行）、職銜中英垂直排列
      （超限兩欄 fallback）、tel/fax 同行 pipe、office_en／address_en 面積文字、
      qualifications 中英混合 run；Round 26 起 office_zh／office_en／
      address_zh／address_en 可用手動換行（最多 2 行，逐行量度、整欄同一字級），
      roles_zh 最多 3 行；Round 27 起背面四長欄按實際行數動態佔位（單行唔留空行），
      tel/fax 跟住上移；STATIC_org_name 頁腳保持母版原位；所有 fallback 選項寫入
      manifest layout／exceptions。
      CSV 的 website／org_name_zh／org_name_en 一律忽略（unused／fixed），
      生成器唔會再由 CSV 覆蓋或改動 3 個 STATIC_* 物件。

流程：CSV（逐張校驗）→ 母版 namecard_master.vectorcraft（只讀）→
      probe run 量度／姓名、職銜、欄位 fallback 演算法 → 正式 run 注入 + preflight →
      匯出 .vectorcraft / .pdf（A4 proof CMYK）/ .png（預覽）→
      vectorcraft-cli info 自動檢查 → manifest.json / manifest.csv。

只用 Python 標準庫、只在本機執行、不連網、不上載任何資料。
不修改母版、不修改來源 CSV、不改寫任何個人資料內容。
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unicodedata
from datetime import datetime

GENERATOR_NAME = "generate_namecards.py"
GENERATOR_VERSION = "3.4"
GENERATOR_MASTER_VERSION = "v4 (staff) + committee-v4"  # 13 可變 placeholder + 3 固定 STATIC_* 文字

DEFAULT_MASTER = r"D:\Name Card\_Workflow\master\namecard_master.vectorcraft"
DEFAULT_COMMITTEE_MASTER = r"D:\Name Card\_Workflow\master\namecard_master_committee.vectorcraft"
COMMITTEE_MASTER_BASENAME = "namecard_master_committee.vectorcraft"
DEFAULT_CLI = r"C:\Program Files\ArtCraft\VectorCraft\vectorcraft-cli.exe"
DEFAULT_INPUT = r"D:\Name Card\_Workflow\data\2027_committee_17.csv"

# 品牌字體白名單（方案 B 硬規格；v3 母版實際使用 4 個字重，Thin 允許但未用）
ALLOWED_FONTS = {
    ("Noto Sans TC", "Bold"),
    ("Noto Sans TC", "Regular"),
    ("Noto Sans TC", "Thin"),
    ("Roboto", "Bold"),
    ("Roboto", "Regular"),
}
REQUIRED_FONTS_V3 = {
    ("Noto Sans TC", "Bold"),
    ("Noto Sans TC", "Regular"),
    ("Roboto", "Bold"),
    ("Roboto", "Regular"),
}

# ---------------------------------------------------------------------------
# v4 版面常數（master_rules.md v4 §4／§5；Round 26 更新背面 y 座標；所有座標為 card-local pt）
# 注意：§5 fallback 數字為規則 v3 現行「提案」，待 Producer／用戶確認；
#      如規則調整，只需同步本段常數（及對應 manifest layout 欄）。
# ---------------------------------------------------------------------------
FRONT_ORIGIN = (122.778, 246.806)     # 正面裁切框左上（global）
BACK_ORIGIN = (477.934, 246.806)      # 背面裁切框左上（global）
CARD_W_PT = 255.118
CARD_H_PT = 153.071
CONTENT_LEFT = 18.825                 # 內文左邊距（card-local x）
CONTENT_WIDTH = 217.512               # 內容寬度（至 x=236.337）

# 姓名（§5.1）：同一行優先，失敗才兩行 fallback
NAME_BASELINE = 29.088
NAME_GAP_FACTOR = 0.277               # gap = 0.277 × 中文字級（13pt → 3.601）
NAME_SAME_LINE_LADDER = [
    # (name_zh pt, name_en pt)
    (13.0, 10.0), (12.5, 9.5), (12.0, 9.0), (11.5, 8.5), (11.0, 8.0),
]
NAME_ZH_FALLBACK_SIZES = [13.0, 12.5, 12.0, 11.5, 11.0]
NAME_EN_FALLBACK_SIZES = [10.0, 9.5, 9.0, 8.5, 8.0]
NAME_TWO_LINE_EN_BASELINE = 43.088     # = 29.088 + 14.0
NAME_TWO_LINE_QUAL_BASELINE = 54.690   # = 40.690 + 14.0

# qualifications（§5.2）：混合 run；位置由姓名 layout 決定
QUALIFICATIONS_BASELINE = 40.690
QUALIFICATIONS_LADDER = [6.0, 5.5, 5.0]
QUALIFICATIONS_MAX_WIDTH = 217.512
QUALIFICATIONS_LEADING_DEFAULT = 8.4
NAME_ZH_13_LEADING = 16.5              # §4.1／§5.1 第 0 級；其餘 zh = 1.4×字級

# 職銜（§5.3，Round 23）：帶界＝文字框規格；staff 行數 1–3（>3 行輸入端 422）。
# 字級 ladder 由行數決定（Round 23b 裁決）：n≤2 → 7.0／leading 9.8／B0 66.731（框頂 59.731+7.0）；
# n=3 → 6.5／leading 9.0／B0 66.231（框頂+6.5，leading 固定 9.0 非 1.4×）。
# 無 6.0／5.5 後備 rung：6.5 仍 overflow 即報錯，不得截斷或再縮字。
ROLES_FRAME_TOP = 59.731               # 帶3 頂（母版 FIELD_roles_zh 框＝帶3 虛線界）
ROLES_SIZE_12 = 7.0                    # n≤2 字級
ROLES_LEADING_12 = 9.8                 # n≤2 行距（1.4×7.0）
ROLES_SIZE_3 = 6.5                     # n=3 字級
ROLES_LEADING_3 = 9.0                  # n=3 行距（Round 23b 裁決固定 9.0）
ROLES_VERTICAL_WIDTH = 217.512
ROLES_ZH_ASCENT_FACTOR = 1.000         # Noto Sans TC ascent 實測 1.000 em
ROLES_EN_ASCENT_FACTOR = 0.9277        # Roboto ascent 實測 0.9277 em
ROLES_GAP_MIN = 8.0                    # roles 尾行與 M 最少淨空（floor-ladder 保證）
ROLES_LINE_LEADING = 9.8               # E 與 M 的基線差
CONTACT_EMAIL_MAX_BASELINE = 112.0     # E 基線硬上限（guard；Round 23 ladder 下最大 E 102.231）

# 正面聯絡（§5.4，Round 23 floor-ladder）：M＝max(90.365, last+8.0)、E＝M+9.8
MOBILE_DEFAULT_BASELINE = 90.365
EMAIL_DEFAULT_BASELINE = 100.165
MOBILE_MAX_WIDTH = 217.512
EMAIL_MAX_WIDTH = 119.0
MOBILE_LADDER = [7.0, 6.5, 6.0, 5.5]
EMAIL_LADDER = [7.0, 6.5, 6.0, 5.5]

# 背面 T｜F 同行（§5.4）
TEL_FAX_BASELINE = 106.500
TEL_FAX_MAX_WIDTH = 217.512
TEL_FAX_LADDER = [7.0, 6.5, 6.0, 5.5]
TEL_FAX_GAP_FACTOR = 0.248             # 7pt → 1.736pt；其後 0.248 × 字級

# 背面其他欄位（§5.5）
OFFICE_ZH_BASELINE = 24.300
OFFICE_ZH_MAX_WIDTH = 217.512
ADDRESS_ZH_BASELINE = 65.800
ADDRESS_ZH_MAX_WIDTH = 217.512
OFFICE_EN_TOP = 37.606
OFFICE_EN_WIDTH = 155.05
ADDRESS_EN_TOP = 79.206
# Round 12：地址英文框寬由 217.512 → 165.0（兩行斷點固定為
# "Room 603, Duke of Windsor Social Service Building," /
# "15 Hennessy Road, Wanchai, Hong Kong"；office_en 維持 155.05 不受影響）
ADDRESS_EN_WIDTH = 165.0
AREA_MAX_LINES = 2
AREA_LADDER = [7.0, 6.5, 6.0, 5.5]

# Round 27（2026-12-30）：背面動態垂直流。四長欄按實際行數佔位；單行唔再留空行。
# 下列 gap 由 v4「四欄全 2 行 @7pt」版面反推，確保最壞情況位置與 v4 完全一致：
#   office_zh last baseline + 3.506 = office_en top
#   office_en last baseline + 11.9 = address_zh baseline
#   address_zh last baseline + 3.606 = address_en top
#   address_en last baseline + 11.0 = tel/fax baseline
# 後面嘅 tel/fax 跟實際行數上移；靜態 org_name 頁腳唔郁。
OFFICE_ZH_TO_EN_GAP = 3.506
OFFICE_EN_TO_ADDRESS_ZH_GAP = 11.9
ADDRESS_ZH_TO_EN_GAP = 3.606
ADDRESS_EN_TO_TEL_GAP = 11.0
AREA_FIRST_BASELINE_FACTOR = 1900.0 / 2048.0

# ---------------------------------------------------------------------------
# Committee 母版版面常數（Round 18，2026-12-22：除「稱謂」＋「職銜」外，
# 全部跟員工版 v3 layout）
#   非 roles 欄位：x=18.825、寬=217.512、姓名 baseline=29.088、兩行 fallback=43.088、
#   qualifications=40.690／54.690、email 上限 119.0、M/E 用員工版同一動態公式。
#   委員版保留：稱謂 10pt 緊接中文名（title 規則不變）；職銜 roles block 自己一套
#   （Round 23 收窄：x 18.825／w 217.512；B0 46.50、ladder 5.5→4.5、leading 1.4×、
#   contact 跟 roles 動態；跨帶為明文例外，屬 master_rules 幾何記錄）。
# ---------------------------------------------------------------------------
COMMITTEE_CONTENT_LEFT = CONTENT_LEFT          # 18.825（同員工版）
COMMITTEE_CONTENT_WIDTH = CONTENT_WIDTH        # 217.512（同員工版）
COMMITTEE_CONTENT_RIGHT = round(COMMITTEE_CONTENT_LEFT + COMMITTEE_CONTENT_WIDTH, 3)  # 236.337
COMMITTEE_ROLES_LEFT = 18.825
COMMITTEE_ROLES_WIDTH = 217.512
COMMITTEE_ROLES_RIGHT = round(COMMITTEE_ROLES_LEFT + COMMITTEE_ROLES_WIDTH, 3)  # 236.337
COMMITTEE_NAME_BASELINE = NAME_BASELINE        # 29.088（同員工版）
COMMITTEE_NAME_TITLE_BASELINE = NAME_BASELINE  # 29.088（稱謂 10pt 同 baseline）
COMMITTEE_NAME_EN_TWO_LINE_BASELINE = NAME_TWO_LINE_EN_BASELINE  # 43.088
COMMITTEE_NAME_TITLE_GAP_FACTOR = 0.0          # 實測：title x = name_zh 右邊界（寬度已含 tracking）
COMMITTEE_NAME_EN_GAP_WITH_TITLE = 3.60        # 稱謂後英文名 gap（title 規則不變）
COMMITTEE_NAME_EN_GAP_NO_TITLE = 5.55          # 舊常數（保留）；無稱謂時跟員工版 gap = 0.277×字級
COMMITTEE_NAME_SIZE_LADDER = [
    # (name_zh pt, name_en/title pt)
    (13.0, 10.0), (12.5, 9.5), (12.0, 9.0), (11.5, 8.5), (11.0, 8.0),
]
COMMITTEE_QUALIFICATIONS_BASELINE = QUALIFICATIONS_BASELINE  # 40.690（同員工版）
COMMITTEE_QUALIFICATIONS_BASELINE_NAME_TWO_LINE = NAME_TWO_LINE_QUAL_BASELINE  # 54.690
COMMITTEE_QUALIFICATIONS_LADDER = [6.0, 5.5, 5.0]
COMMITTEE_QUALIFICATIONS_MAX_WIDTH = COMMITTEE_CONTENT_WIDTH  # 217.512
COMMITTEE_ROLES_FIRST_BASELINE = 46.50
# Round 18 Layout 定案：名次位移按新基準重算——
#   quals baseline 40.690（+0.70）→ QUAL_SHIFT 4.19；
#   name2 baseline 43.088（−1.502）→ NAME_TWO_LINE_SHIFT 7.218；
#   none 46.50／quals 50.69／name2 53.718／both 64.690（both 用 max(..., qual_baseline+10.0)）。
COMMITTEE_ROLES_QUAL_SHIFT = 4.19
COMMITTEE_ROLES_NAME_TWO_LINE_SHIFT = 7.218
COMMITTEE_ROLES_SIZES = [5.5, 5.0, 4.5]
COMMITTEE_ROLES_LEADING = 10.0              # 舊常數（保留）；Round 15 每字級 leading = 1.4 × 字級
COMMITTEE_ROLES_ZH_ASCENT_FACTOR = 1.000    # Noto Sans TC ascent（同 staff）
COMMITTEE_ROLES_EN_ASCENT_FACTOR = 0.9277   # Roboto ascent（同 staff）
COMMITTEE_ROLES_GAP_MIN = 8.0               # R16／Round 19：roles 尾行與 mobile 最少淨空
# Round 19（2026-12-23）：委員版 contact 恢復 R16／Kwan 底部錨定（避免 short roles 向上移位）
COMMITTEE_MOBILE_BASELINE = 94.57           # short roles floor（R16）
COMMITTEE_EMAIL_BASELINE = 105.19           # 94.57 + 10.62（R16）
COMMITTEE_MOBILE_EMAIL_GAP = 10.62          # Round 19：email = mobile + 10.62（R16）
COMMITTEE_ROLES_EMAIL_MAX_BASELINE = 112.866  # email_y + 1.709 ≤ 114.575（QR top）→ 上限 112.866（R16）
COMMITTEE_CONTACT_MAX_WIDTH = MOBILE_MAX_WIDTH  # 217.512（同員工版）
COMMITTEE_OFFICE_ZH_BASELINE = 24.300
COMMITTEE_OFFICE_EN_TOP = 37.606
# Round 26：委員版卡背統一用員工版 v4 排版（移除 −4.90 位移；address_zh／address_en／tel／fax
# 與 staff v4 相同位置：address_zh baseline 65.800、address_en top 79.206、T｜F 106.500）
COMMITTEE_ADDRESS_ZH_BASELINE = ADDRESS_ZH_BASELINE          # 65.800
COMMITTEE_ADDRESS_EN_TOP = ADDRESS_EN_TOP                    # 79.206
COMMITTEE_TEL_FAX_BASELINE = TEL_FAX_BASELINE                # 106.500
COMMITTEE_BACK_SHIFT = 0.0                                   # Round 12：已停用（保留常數作向後兼容）

# 由 master_rules.md v3 固定的欄位規格（生成器啟動時會同母版逐一核對）
FIELD_SPECS = {
    "FIELD_name_zh": {
        "field": "name_zh", "template": "{{name_zh}}", "base_pt": 13.0,
        "font": ("Noto Sans TC", "Bold"), "tracking": 50.0, "mode": "point",
    },
    "FIELD_name_en": {
        "field": "name_en", "template": "{{name_en}}", "base_pt": 10.0,
        "font": ("Roboto", "Bold"), "tracking": 0.0, "mode": "point",
    },
    "FIELD_qualifications": {
        "field": "qualifications", "template": "{{qualifications}}", "base_pt": 6.0,
        "font": ("Roboto", "Regular"), "tracking": 0.0, "mode": "point",
    },
    "FIELD_roles_zh": {
        # Round 23b defect 1：新 staff 母版 placeholder 為 6.5／9.0；
        # guard 對齊母版，生成器仍按 n≤2→7.0、n=3→6.5 覆寫（Chief 12:28 裁決）。
        "field": "roles_zh", "template": "{{roles_zh}}", "base_pt": 6.5,
        "font": ("Noto Sans TC", "Bold"), "tracking": 50.0, "mode": "roles",
    },
    "FIELD_mobile": {
        "field": "mobile", "template": "M {{mobile}}", "base_pt": 7.0,
        "font": ("Roboto", "Regular"), "tracking": 0.0, "mode": "point",
    },
    "FIELD_email": {
        "field": "email", "template": "E {{email}}", "base_pt": 7.0,
        "font": ("Roboto", "Regular"), "tracking": 0.0, "mode": "point",
    },
    "FIELD_office_zh": {
        "field": "office_zh", "template": "{{office_zh}}", "base_pt": 7.0,
        "font": ("Noto Sans TC", "Bold"), "tracking": 50.0, "mode": "point",
    },
    "FIELD_office_en": {
        "field": "office_en", "template": "{{office_en}}", "base_pt": 7.0,
        "font": ("Roboto", "Bold"), "tracking": 0.0, "mode": "area",
    },
    "FIELD_address_zh": {
        "field": "address_zh", "template": "{{address_zh}}", "base_pt": 7.0,
        "font": ("Noto Sans TC", "Regular"), "tracking": 50.0, "mode": "point",
    },
    "FIELD_address_en": {
        "field": "address_en", "template": "{{address_en}}", "base_pt": 7.0,
        "font": ("Roboto", "Regular"), "tracking": 0.0, "mode": "area",
    },
    "FIELD_tel": {
        "field": "tel", "template": "T {{tel}}", "base_pt": 7.0,
        "font": ("Roboto", "Regular"), "tracking": 0.0, "mode": "point",
    },
    "FIELD_fax": {
        "field": "fax", "template": "| F {{fax}}", "base_pt": 7.0,
        "font": ("Roboto", "Regular"), "tracking": 0.0, "mode": "point",
    },
}

# ---------------------------------------------------------------------------
# Committee 母版 v2 欄位規格（14 個 FIELD_*；Round 15 職銜改 full-width multi-line：
# 移除 16 個 roleN_* 欄位，改用 FIELD_roles_zh／FIELD_roles_en；追蹤值由母版實際樣式讀取）
# ---------------------------------------------------------------------------
COMMITTEE_FIELD_SPECS = {
    "FIELD_name_zh": {
        "field": "name_zh", "base_pt": 13.0,
        "font": ("Noto Sans TC", "Bold"), "layer": "Front",
    },
    "FIELD_name_title_zh": {
        "field": "name_title_zh", "base_pt": 10.0,
        "font": ("Noto Sans TC", "Bold"), "layer": "Front",
    },
    "FIELD_name_en": {
        "field": "name_en", "base_pt": 10.0,
        "font": ("Roboto", "Bold"), "layer": "Front",
    },
    "FIELD_qualifications": {
        "field": "qualifications", "base_pt": 6.0,
        "font": ("Noto Sans TC", "Regular"), "layer": "Front",
    },
    "FIELD_roles_zh": {
        "field": "roles_zh", "base_pt": 5.5,
        "font": ("Noto Sans TC", "Bold"), "layer": "Front",
    },
    "FIELD_mobile": {
        "field": "mobile", "base_pt": 7.0,
        "font": ("Roboto", "Regular"), "layer": "Front",
    },
    "FIELD_email": {
        "field": "email", "base_pt": 7.0,
        "font": ("Roboto", "Regular"), "layer": "Front",
    },
    "FIELD_office_zh": {
        "field": "office_zh", "base_pt": 7.0,
        "font": ("Noto Sans TC", "Bold"), "layer": "Back",
    },
    "FIELD_office_en": {
        "field": "office_en", "base_pt": 7.0,
        "font": ("Roboto", "Bold"), "layer": "Back",
    },
    "FIELD_address_zh": {
        "field": "address_zh", "base_pt": 7.0,
        "font": ("Noto Sans TC", "Regular"), "layer": "Back",
    },
    "FIELD_address_en": {
        "field": "address_en", "base_pt": 7.0,
        "font": ("Roboto", "Regular"), "layer": "Back",
    },
    "FIELD_tel": {
        "field": "tel", "base_pt": 7.0,
        "font": ("Roboto", "Regular"), "layer": "Back",
    },
    "FIELD_fax": {
        "field": "fax", "base_pt": 7.0,
        "font": ("Roboto", "Regular"), "layer": "Back",
    },
}
COMMITTEE_FIELD_KEYS = [spec["field"] for spec in COMMITTEE_FIELD_SPECS.values()]

# ---------------------------------------------------------------------------
# v2 起固定文字（3 個）：由母版 STATIC_* 物件提供，生成器只讀不改
# 舊 v1 的 FIELD_website／FIELD_org_name_zh／FIELD_org_name_en 及其 placeholder
# 只保留作防呆清單：母版 v3 如仍出現任何一個即報錯，唔會注入。
# ---------------------------------------------------------------------------
FIXED_FIELD_KEYS = ("website", "org_name_zh", "org_name_en")
FIXED_FIELD_OBJECTS = {
    "FIELD_website": "website",
    "FIELD_org_name_zh": "org_name_zh",
    "FIELD_org_name_en": "org_name_en",
}
FIXED_FIELD_PLACEHOLDERS = {
    "website": "{{website}}",
    "org_name_zh": "{{org_name_zh}}",
    "org_name_en": "{{org_name_en}}",
}
FIXED_STATIC_TEXTS = {
    "STATIC_website": "sidebyside.org.hk",
    "STATIC_org_name_zh": "本會註冊名稱: 香港善導會 (為註冊擔保有限公司)",
    "STATIC_org_name_en": (
        "Registered company name: The Society of Rehabilitation and Crime Prevention, "
        "Hong Kong (Incorporated with limited liability by guarantee)"
    ),
}
# 凍結 CSV（2027 committee／pilot／samples）仍保留這 3 欄：可選、unused／fixed，一律忽略
LEGACY_FIXED_CSV_COLUMNS = ["website", "org_name_zh", "org_name_en"]

# 一般單行（point）欄位：field, 欄位鍵, 可用寬度（pt）, 縮字階梯（v3）
# （name／qualifications／tel／fax 有專屬規則，見上正常數及 probe_card）
POINT_RULES = [
    ("FIELD_mobile", "mobile", MOBILE_MAX_WIDTH, MOBILE_LADDER),
    ("FIELD_email", "email", EMAIL_MAX_WIDTH, EMAIL_LADDER),
    ("FIELD_office_zh", "office_zh", OFFICE_ZH_MAX_WIDTH, [7.0, 6.5, 6.0, 5.5]),
    ("FIELD_address_zh", "address_zh", ADDRESS_ZH_MAX_WIDTH, [7.0, 6.5, 6.0, 5.5]),
]

# 面積型（area）欄位：field, 欄位鍵, 固定框寬（pt）, 縮字階梯（高度＝2×leading）
AREA_RULES = [
    ("FIELD_office_en", "office_en", OFFICE_EN_WIDTH, AREA_LADDER),
    ("FIELD_address_en", "address_en", ADDRESS_EN_WIDTH, AREA_LADDER),
]

# Round 26：「細一級（compact）」固定字級模式已全套移除；各欄一律沿用原本 auto 縮字階梯。
# --text-size-mode 只為舊 client 保留一輪 no-op（接受任何值、不影響輸出）。
# 手動換行欄（roles_zh、office_zh、office_en、address_zh、address_en）逐行量度，
# 整欄共用同一 selected_pt（area 用 overflow flag＋真渲染墨跡判行數／溢出）。


def limiting_from_shrink(field_shrink, text_size_mode=None):
    """預覽提示用（唔郁 summary.warnings）。
    某欄已用到 ladder 最細一級（再縮無路）→ severity=warn（可修，不阻下載）。
    """
    out = []
    for key in FIELD_KEYS:
        fs = field_shrink.get(key) or {}
        if fs.get("empty"):
            continue
        cands = fs.get("candidates") or []
        sizes = [c.get("size_pt") for c in cands]
        if sizes and fs.get("selected_pt") == sizes[-1]:
            measured = fs.get("measured_width_pt")
            if measured is None and cands:
                for c in cands:
                    if c.get("size_pt") == fs.get("selected_pt"):
                        measured = c.get("width_pt")
            out.append({
                "field": key,
                "field_id": fs.get("field_id"),
                "mode": fs.get("mode") or "point",
                "reason": "shrink_floor",
                "measured_pt": measured,
                "limit_pt": fs.get("limit_pt"),
                "selected_pt": fs.get("selected_pt"),
                "severity": "warn",
            })
    return out


def probe_sizes(key, ladder, text_size_mode=None):
    """兼容舊呼叫：Round 26 只有原本 ladder，沒有固定字級分支。"""
    return list(ladder)


FIELD_KEYS = [
    "name_zh", "name_en", "qualifications", "roles_zh",
    "mobile", "email", "office_zh", "office_en",
    "address_zh", "address_en", "tel", "fax",
]

# v2 CSV schema：26 個必要欄（website／org_name_zh／org_name_en 已固定於母版，
# 唔再要求；凍結 CSV 如有該 3 欄會當作 LEGACY_FIXED_CSV_COLUMNS 忽略）
CSV_COLUMNS = [
    "card_id", "year", "card_type", "status", "quantity", "name_zh", "name_en",
    "qualifications", "name_line_raw", "roles", "roles_zh", "roles_en",
    "role_count", "unit_code", "plan_name_zh", "plan_name_en", "office_zh",
    "office_en", "address_zh", "address_en", "tel", "fax", "mobile", "email",
    "qr_url", "notes",
]

REQUIRED_FIELDS = [
    "card_id", "year", "card_type", "status", "name_zh", "name_en",
    "name_line_raw", "roles", "role_count", "office_zh", "office_en",
    "address_zh", "address_en", "email",
]

MAX_LEN = {
    "card_id": 20, "name_zh": 80, "name_title_zh": 20, "name_en": 80, "qualifications": 100,
    "name_line_raw": 160, "roles": 1000, "roles_zh": 1000, "roles_en": 1000,
    "unit_code": 20, "plan_name_zh": 100, "plan_name_en": 200,
    "office_zh": 40, "office_en": 60, "address_zh": 120, "address_en": 160,
    "tel": 14, "fax": 14, "mobile": 14, "email": 120,
    "qr_url": 300, "notes": 1000,
}

# Round 23：全版本共用輸入驗證（委員版同受此輸入上限約束；委員版幾何 4 行能力
# 只屬 master_rules 跨帶明文例外記錄，唔代表輸入端受理）。C03（4 行）兩版都 422。
ROLE_COUNT_MAX = 3
PNG_DEFAULT_WIDTH = 2400
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^\+852 \d{4} \d{4}$")
CARD_ID_RE = re.compile(r"^\d{4}-C\d{2}$")
PLACEHOLDER_RE = re.compile(r"\{\{([a-z0-9_]+)\}\}")


class NameCardError(Exception):
    exit_code = 1

    def __init__(self, message, details=None):
        super().__init__(message)
        self.message = message
        self.details = details or []


class InputError(NameCardError):
    exit_code = 2


class GenerationError(NameCardError):
    exit_code = 3


class MasterError(NameCardError):
    exit_code = 4


class VerificationError(NameCardError):
    exit_code = 5


def now_iso():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def png_dimensions(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        raise VerificationError("PNG 檔頭無效：%s" % path)
    w, h = struct.unpack(">II", head[16:24])
    return w, h


def safe_filename_name(row, used):
    """把姓名轉為 Windows 安全檔名：保留中文，處理空格、逗號、點及非法字元。"""
    raw = (row.get("name_en") or "").strip() or (row.get("name_zh") or "").strip()
    s = unicodedata.normalize("NFC", raw)
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", s)
    s = s.replace(",", " ").replace(".", " ")
    s = re.sub(r"\s+", " ", s).strip(" .")
    if not s:
        s = row["card_id"].strip()
    s = s[:80].rstrip(" .")
    reserved = {
        "CON", "PRN", "AUX", "NUL",
        *("COM%d" % i for i in range(1, 10)),
        *("LPT%d" % i for i in range(1, 10)),
    }
    if s.upper() in reserved:
        s = s + "_"
    base = s
    i = 2
    while s.lower() in used:
        s = "%s (%d)" % (base, i)
        i += 1
    used.add(s.lower())
    return s


# ---------------------------------------------------------------------------
# vectorcraft-cli helpers
# ---------------------------------------------------------------------------

class Cli:
    def __init__(self, path):
        self.path = path

    def _run(self, args, stdin_bytes=None, timeout=300):
        try:
            p = subprocess.run(
                [self.path] + args,
                input=stdin_bytes,
                capture_output=True,
                timeout=timeout,
            )
        except FileNotFoundError:
            raise MasterError("找不到 vectorcraft-cli：%s" % self.path)
        except subprocess.TimeoutExpired:
            raise GenerationError("vectorcraft-cli 逾時（%s）" % " ".join(args[:4]))
        stdout = p.stdout.decode("utf-8", errors="replace")
        stderr = p.stderr.decode("utf-8", errors="replace")
        return p.returncode, stdout, stderr

    def info(self, path):
        rc, out, err = self._run(["info", path], timeout=120)
        if rc != 0:
            raise VerificationError("vectorcraft-cli info 失敗（%s）：%s" % (path, (err or out)[:800]))
        try:
            return json.loads(out)
        except json.JSONDecodeError:
            raise VerificationError("vectorcraft-cli info 輸出非 JSON（%s）：%s" % (path, out[:300]))

    def run(self, master, commands, exports=None, png_width=None):
        args = ["run", "--in", master, "--commands", "-"]
        if exports:
            for e in exports:
                args += ["--export", e]
            if png_width:
                args += ["--width", str(int(png_width))]
        payload = json.dumps(commands, ensure_ascii=False).encode("utf-8")
        rc, out, err = self._run(args, stdin_bytes=payload)
        if rc != 0:
            raise GenerationError(
                "vectorcraft-cli run 失敗（rc=%s）：%s" % (rc, (err or out)[-1200:])
            )
        objs = []
        junk = []
        for line in out.splitlines():
            s = line.strip()
            if not s:
                continue
            if s.startswith("{"):
                try:
                    objs.append(json.loads(s))
                    continue
                except json.JSONDecodeError:
                    pass
            junk.append(s)
        if junk:
            raise GenerationError("vectorcraft-cli 輸出含非 JSON 行：%s" % " | ".join(junk[:3]))
        return objs


def split_run_output(objs, expected_commands):
    cmd_objs = [o for o in objs if "command" in o]
    exports = [o for o in objs if o.get("step") == "export"]
    opens = [o for o in objs if o.get("step") == "open"]
    others = [o for o in objs if "command" not in o and o.get("step") not in ("export", "open")]
    if others:
        raise GenerationError("vectorcraft-cli 輸出含未知步驟：%s" % json.dumps(others[:2], ensure_ascii=False)[:400])
    if len(cmd_objs) != len(expected_commands):
        raise GenerationError(
            "vectorcraft-cli 回應步驟數不符：預期 %d，實得 %d"
            % (len(expected_commands), len(cmd_objs))
        )
    results = []
    for i, (o, exp) in enumerate(zip(cmd_objs, expected_commands)):
        if o.get("command") != exp["command"]:
            raise GenerationError(
                "vectorcraft-cli 回應次序不符（step %d）：預期 %s，實得 %s"
                % (i, exp["command"], o.get("command"))
            )
        results.append(o.get("result"))
    return results, exports, opens


# ---------------------------------------------------------------------------
# 母版讀取與核對
# ---------------------------------------------------------------------------

def walk_text_nodes(node):
    k = node.get("kind")
    if isinstance(k, dict):
        if k.get("type") == "text":
            yield node
        for ch in k.get("children", []) or []:
            yield from walk_text_nodes(ch)
    for ch in node.get("children", []) or []:
        yield from walk_text_nodes(ch)


def walk_all_named(node):
    if node.get("name"):
        yield node
    k = node.get("kind")
    if isinstance(k, dict):
        for ch in k.get("children", []) or []:
            yield from walk_all_named(ch)
    for ch in node.get("children", []) or []:
        yield from walk_all_named(ch)


def node_text(node):
    k = node.get("kind") or {}
    return "".join(r.get("text", "") for r in k.get("runs", []))


def node_style(node):
    k = node.get("kind") or {}
    runs = k.get("runs") or []
    return runs[0].get("style", {}) if runs else {}


def area_frame_dims(node):
    k = (node.get("kind") or {}).get("kind")
    if not isinstance(k, dict) or k.get("kind") != "area":
        return None
    pts = []
    for sp in (k.get("frame") or {}).get("subpaths") or []:
        for a in sp.get("anchors") or []:
            p = a.get("p") or [0, 0]
            pts.append((p[0], p[1]))
    if not pts:
        return None
    return max(p[0] for p in pts), max(p[1] for p in pts)


def load_master(cli, master_path):
    if not os.path.isfile(master_path):
        raise MasterError("找不到母版：%s" % master_path)
    master_info = cli.info(master_path)
    errors = []
    if master_info.get("info", {}).get("colorMode") != "cmyk":
        errors.append("母版 colorMode 不是 cmyk")
    if master_info.get("warnings"):
        errors.append("母版 info warnings 非空：%r" % master_info["warnings"])
    if len(master_info.get("artboards", [])) != 1:
        errors.append("母版 artboard 數不是 1")
    expected_kinds = master_info.get("kinds", {})
    if "Image" in expected_kinds:
        errors.append("母版含點陣圖 Image")
    if errors:
        raise MasterError("母版基本檢查失敗", errors)

    objs = cli.run(master_path, [{"command": "document.json"}])
    results, _, _ = split_run_output(objs, [{"command": "document.json"}])
    doc = results[0]
    if not isinstance(doc, dict) or "layers" not in doc:
        raise MasterError("母版 document.json 結構異常")

    nodes = {}
    node_layers = {}
    dup = []
    all_texts = []
    for layer in doc.get("layers", []):
        layer_name = layer.get("name") or ""
        for n in walk_text_nodes(layer):
            name = n.get("name") or ""
            t = node_text(n)
            all_texts.append((name, t))
            if name.startswith("FIELD_"):
                if name in nodes:
                    dup.append(name)
                nodes[name] = n
                node_layers[name] = layer_name
    if dup:
        errors.append("母版 FIELD_ 物件重複：%s" % ", ".join(sorted(set(dup))))
    # v2 防呆：3 個固定文字唔可以再以 FIELD_ 物件存在
    legacy_field_objs = sorted(k for k in nodes if k in FIXED_FIELD_OBJECTS)
    if legacy_field_objs:
        errors.append(
            "母版 v3 仍含固定文字舊 FIELD_ 物件（防呆）：%s；v2 起應為 STATIC_* 固定文字"
            % ", ".join(legacy_field_objs)
        )
    missing = [k for k in FIELD_SPECS if k not in nodes]
    extra = [k for k in nodes if k not in FIELD_SPECS and k not in FIXED_FIELD_OBJECTS]
    if missing:
        errors.append("母版缺少 FIELD_ 物件：%s" % ", ".join(missing))
    if extra:
        errors.append("母版有未知 FIELD_ 物件：%s" % ", ".join(extra))

    # v2 防呆：3 個固定文字嘅舊 placeholder 唔可以再出現喺任何文字物件
    legacy_phs = [
        ph for key, ph in FIXED_FIELD_PLACEHOLDERS.items()
        if any(ph in t for _, t in all_texts)
    ]
    if legacy_phs:
        errors.append(
            "母版仍含 v2 固定文字舊 placeholder（防呆）：%s" % ", ".join(legacy_phs)
        )

    # v2 固定文字：STATIC_* 必須存在、文字 exact、無 placeholder，生成器只讀不改
    static_entries = {}
    for name, want_text in FIXED_STATIC_TEXTS.items():
        found = [
            n for layer in doc.get("layers", [])
            for n in walk_text_nodes(layer)
            if (n.get("name") or "") == name
        ]
        if len(found) != 1:
            errors.append("母版找不到唯一固定文字物件 %s（防呆；實得 %d 個）" % (name, len(found)))
            continue
        n = found[0]
        actual = node_text(n)
        if actual != want_text:
            errors.append(
                "母版固定文字 %s 內容不符：預期 %r，實得 %r" % (name, want_text, actual)
            )
        if "{{" in actual or "}}" in actual:
            errors.append("母版固定文字 %s 含 placeholder：%r" % (name, actual))
        static_entries[name] = {
            "id": n.get("id"),
            "text": want_text,
        }

    ctx = {
        "path": master_path,
        "sha256": sha256_file(master_path),
        "info": master_info,
        "expected_kinds": expected_kinds,
        "ids": {},
        "placeholders": {},
        "fields": {},
        "static": static_entries,
    }
    if errors:
        raise MasterError("母版欄位核對失敗", errors)

    for name, spec in FIELD_SPECS.items():
        n = nodes[name]
        t = node_text(n)
        st = node_style(n)
        font = (st.get("font_family"), st.get("font_style"))
        mode_k = (n.get("kind") or {}).get("kind")
        actual_mode = mode_k.get("kind") if isinstance(mode_k, dict) else None
        layer_name = node_layers.get(name, "")
        if layer_name.startswith("Front"):
            origin = FRONT_ORIGIN
        elif layer_name.startswith("Back"):
            origin = BACK_ORIGIN
        else:
            origin = (0.0, 0.0)
            errors.append("%s 唔在 Front／Back 文字圖層（%r）" % (name, layer_name))
        if t != spec["template"]:
            errors.append("%s 文字模板不符：預期 %r，實得 %r" % (name, spec["template"], t))
        if font != spec["font"]:
            errors.append("%s 字體不符：預期 %s，實得 %s" % (name, spec["font"], font))
        if abs(float(st.get("size", -1)) - spec["base_pt"]) > 1e-6:
            errors.append("%s 字級不符：預期 %s，實得 %s" % (name, spec["base_pt"], st.get("size")))
        if abs(float(st.get("tracking", -1)) - spec["tracking"]) > 1e-6:
            errors.append("%s tracking 不符：預期 %s，實得 %s" % (name, spec["tracking"], st.get("tracking")))
        want_mode = "area" if spec["mode"] in ("area", "roles") else "point"
        if actual_mode != want_mode:
            errors.append("%s 文字類型不符：預期 %s，實得 %s" % (name, want_mode, actual_mode))
        ctx["ids"][name] = n.get("id")
        ctx["placeholders"][name] = spec["template"]
        xf = (n.get("kind") or {}).get("xf") or [1, 0, 0, 1, 0, 0]
        entry = {
            "field": spec["field"],
            "base_pt": spec["base_pt"],
            "mode": spec["mode"],
            "font": spec["font"],
            "tracking": spec["tracking"],
            "layer": layer_name,
            "origin": origin,
            # point：x／baseline y；area：frame 左上 x／top y（皆 card-local）
            "master_x_pt": float(xf[4]) - origin[0],
            "master_y_pt": float(xf[5]) - origin[1],
        }
        if spec["mode"] in ("area", "roles"):
            dims = area_frame_dims(n)
            if not dims:
                errors.append("%s 讀不到 area frame 尺寸" % name)
            else:
                entry["area_width_pt"], entry["area_height_pt"] = dims
        ctx["fields"][name] = entry

    # placeholder 檢查：母版 v3 只可有 13 個已定義可變 placeholder
    found_placeholders = set()
    for name, t in all_texts:
        for m in PLACEHOLDER_RE.findall(t):
            found_placeholders.add(m)
            if not name.startswith("FIELD_"):
                errors.append("非 FIELD_ 物件 %s 含 placeholder {{%s}}" % (name, m))
    want_placeholders = {s["field"] for s in FIELD_SPECS.values()}
    if found_placeholders != want_placeholders:
        errors.append(
            "母版 placeholder 集合不符：缺少 %s；多出 %s"
            % (sorted(want_placeholders - found_placeholders), sorted(found_placeholders - want_placeholders))
        )

    # QR 固定素材存在
    qr_nodes = [n for layer in doc.get("layers", []) for n in walk_all_named(layer) if n.get("name") == "ASSET_front_qr_default"]
    if len(qr_nodes) != 1:
        errors.append("母版找不到唯一 ASSET_front_qr_default（實得 %d 個）" % len(qr_nodes))
    else:
        ctx["qr_asset_id"] = qr_nodes[0].get("id")

    if errors:
        raise MasterError("母版與 master_rules.md v3 規格不符，請交 Layout／Producer 處理", errors)
    return ctx


def load_committee_master(cli, master_path):
    """載入並核對 Committee v1 母版（只讀；欄位命名／字級／字體／靜態文字）。"""
    if not os.path.isfile(master_path):
        raise MasterError("找不到 Committee 母版：%s" % master_path)
    master_info = cli.info(master_path)
    errors = []
    if master_info.get("info", {}).get("colorMode") != "cmyk":
        errors.append("Committee 母版 colorMode 不是 cmyk")
    if master_info.get("warnings"):
        errors.append("Committee 母版 info warnings 非空：%r" % master_info["warnings"])
    if len(master_info.get("artboards", [])) != 1:
        errors.append("Committee 母版 artboard 數不是 1")
    expected_kinds = master_info.get("kinds", {})
    if "Image" in expected_kinds:
        errors.append("Committee 母版含點陣圖 Image")
    if errors:
        raise MasterError("Committee 母版基本檢查失敗", errors)

    objs = cli.run(master_path, [{"command": "document.json"}])
    results, _, _ = split_run_output(objs, [{"command": "document.json"}])
    doc = results[0]
    if not isinstance(doc, dict) or "layers" not in doc:
        raise MasterError("Committee 母版 document.json 結構異常")

    nodes = {}
    node_layers = {}
    dup = []
    all_texts = []
    for layer in doc.get("layers", []):
        layer_name = layer.get("name") or ""
        for n in walk_text_nodes(layer):
            name = n.get("name") or ""
            t = node_text(n)
            all_texts.append((name, t))
            if name.startswith("FIELD_"):
                if name in nodes:
                    dup.append(name)
                nodes[name] = n
                node_layers[name] = layer_name
    if dup:
        errors.append("Committee 母版 FIELD_ 物件重複：%s" % ", ".join(sorted(set(dup))))
    legacy_field_objs = sorted(k for k in nodes if k in FIXED_FIELD_OBJECTS)
    if legacy_field_objs:
        errors.append("Committee 母版含固定文字舊 FIELD_ 物件（防呆）：%s" % ", ".join(legacy_field_objs))
    missing = [k for k in COMMITTEE_FIELD_SPECS if k not in nodes]
    extra = [k for k in nodes if k not in COMMITTEE_FIELD_SPECS]
    if missing:
        errors.append("Committee 母版缺少 FIELD_ 物件：%s" % ", ".join(missing))
    if extra:
        errors.append("Committee 母版有未知 FIELD_ 物件：%s" % ", ".join(extra))

    legacy_phs = [
        ph for ph in FIXED_FIELD_PLACEHOLDERS.values()
        if any(ph in t for _, t in all_texts)
    ]
    if legacy_phs:
        errors.append("Committee 母版仍含 v2 固定文字舊 placeholder：%s" % ", ".join(legacy_phs))

    static_entries = {}
    static_styles = {}
    for name, want_text in FIXED_STATIC_TEXTS.items():
        found = [
            n for layer in doc.get("layers", [])
            for n in walk_text_nodes(layer)
            if (n.get("name") or "") == name
        ]
        if len(found) != 1:
            errors.append("Committee 母版找不到唯一固定文字物件 %s（實得 %d 個）" % (name, len(found)))
            continue
        n = found[0]
        actual = node_text(n)
        if actual != want_text:
            errors.append("Committee 母版固定文字 %s 內容不符：預期 %r，實得 %r" % (name, want_text, actual))
        if "{{" in actual or "}}" in actual:
            errors.append("Committee 母版固定文字 %s 含 placeholder：%r" % (name, actual))
        st = node_style(n)
        static_entries[name] = {"id": n.get("id"), "text": want_text}
        static_styles[name] = {
            "font": (st.get("font_family"), st.get("font_style")),
            "size_pt": float(st.get("size", -1)),
            "tracking": st.get("tracking"),
        }

    ctx = {
        "card_type": "committee",
        "path": master_path,
        "sha256": sha256_file(master_path),
        "info": master_info,
        "expected_kinds": expected_kinds,
        "ids": {},
        "placeholders": {},
        "fields": {},
        "specs": {},
        "static": static_entries,
        "static_styles": static_styles,
    }

    found_placeholders = set()
    for name, t in all_texts:
        for ph in PLACEHOLDER_RE.findall(t):
            found_placeholders.add(ph)
            if not name.startswith("FIELD_"):
                errors.append("非 FIELD_ 物件 %s 含 placeholder {{%s}}" % (name, ph))
    if errors:
        raise MasterError("Committee 母版欄位核對失敗", errors)

    for name, spec in COMMITTEE_FIELD_SPECS.items():
        n = nodes[name]
        t = node_text(n)
        st = node_style(n)
        font = (st.get("font_family"), st.get("font_style"))
        mode_k = (n.get("kind") or {}).get("kind")
        actual_mode = mode_k.get("kind") if isinstance(mode_k, dict) else None
        layer_name = node_layers.get(name, "")
        if not layer_name.startswith(spec["layer"]):
            errors.append("%s 圖層不符：預期 %s*，實得 %r" % (name, spec["layer"], layer_name))
        origin = FRONT_ORIGIN if layer_name.startswith("Front") else BACK_ORIGIN
        phs = PLACEHOLDER_RE.findall(t)
        if phs != [spec["field"]]:
            errors.append(
                "%s 文字模板不符：預期唯一 placeholder {{%s}}，實得 %r"
                % (name, spec["field"], t)
            )
        if font != spec["font"]:
            if not (name == "FIELD_qualifications" and font in (
                ("Noto Sans TC", "Regular"), ("Roboto", "Regular")
            )):
                errors.append("%s 字體不符：預期 %s，實得 %s" % (name, spec["font"], font))
        if abs(float(st.get("size", -1)) - spec["base_pt"]) > 1e-6:
            errors.append("%s 字級不符：預期 %s，實得 %s" % (name, spec["base_pt"], st.get("size")))
        if actual_mode not in ("point", "area"):
            errors.append("%s 文字類型不符：預期 point 或 area，實得 %s" % (name, actual_mode))
        tracking = st.get("tracking")
        if tracking is None:
            tracking = 0.0
        ctx["ids"][name] = n.get("id")
        ctx["placeholders"][name] = "{{%s}}" % spec["field"]
        xf = (n.get("kind") or {}).get("xf") or [1, 0, 0, 1, 0, 0]
        entry = {
            "field": spec["field"],
            "base_pt": spec["base_pt"],
            "mode": actual_mode,
            "font": spec["font"],
            "tracking": float(tracking),
            "layer": layer_name,
            "origin": origin,
            "master_x_pt": float(xf[4]) - origin[0],
            "master_y_pt": float(xf[5]) - origin[1],
        }
        if actual_mode == "area":
            dims = area_frame_dims(n)
            if not dims:
                errors.append("%s 讀不到 area frame 尺寸" % name)
            else:
                entry["area_width_pt"], entry["area_height_pt"] = dims
        ctx["fields"][name] = entry
        ctx["specs"][name] = {
            "field": spec["field"], "base_pt": spec["base_pt"], "mode": actual_mode,
            "font": spec["font"], "tracking": float(tracking),
        }

    want_placeholders = set(COMMITTEE_FIELD_KEYS)
    if found_placeholders != want_placeholders:
        errors.append(
            "Committee 母版 placeholder 集合不符：缺少 %s；多出 %s"
            % (sorted(want_placeholders - found_placeholders), sorted(found_placeholders - want_placeholders))
        )

    qr_nodes = [n for layer in doc.get("layers", []) for n in walk_all_named(layer) if n.get("name") == "ASSET_front_qr_default"]
    if len(qr_nodes) != 1:
        errors.append("Committee 母版找不到唯一 ASSET_front_qr_default（實得 %d 個）" % len(qr_nodes))
    else:
        ctx["qr_asset_id"] = qr_nodes[0].get("id")

    if errors:
        raise MasterError("Committee 母版欄位核對失敗", errors)
    return ctx


# ---------------------------------------------------------------------------
# CSV 讀取與驗證
# ---------------------------------------------------------------------------

def read_csv(path):
    if not os.path.isfile(path):
        raise InputError("找不到輸入 CSV：%s" % path)
    try:
        with open(path, "r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            header = reader.fieldnames or []
            rows = []
            for row in reader:
                if None in row:
                    raise InputError("CSV 第 %d 行欄數多於表頭" % reader.line_num)
                if all((v or "").strip() == "" for v in row.values()):
                    continue
                row["__csv_row__"] = len(rows) + 2  # 試算表行號（表頭為第 1 行）
                row["__csv_line_end__"] = reader.line_num
                rows.append(row)
    except UnicodeDecodeError as e:
        raise InputError("CSV 不是 UTF-8：%s" % e)
    except csv.Error as e:
        raise InputError("CSV 解析失敗：%s" % e)
    missing_cols = [c for c in CSV_COLUMNS if c not in header]
    if missing_cols:
        raise InputError("CSV 缺少欄位：%s" % ", ".join(missing_cols))
    if not rows:
        raise InputError("CSV 沒有資料列：%s" % path)
    # v2：凍結 CSV 仍保留 website／org_name_zh／org_name_en 3 欄；一律忽略（unused／fixed）
    ignored_fixed_cols = [c for c in LEGACY_FIXED_CSV_COLUMNS if c in header]
    return header, rows, ignored_fixed_cols


def clean(v):
    return (v or "").strip()


# Round 26：與 server normalize 一致；generator 為最終防線。
_ZERO_WIDTH_CONTROL_RE = re.compile(
    "[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f-\u009f"
    "\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff]"
)
MULTILINE_TEXT_FIELDS = {
    "roles_zh": 3,
    "office_zh": 2,
    "office_en": 2,
    "address_zh": 2,
    "address_en": 2,
}


def normalize_text(v):
    s = str(v or "").replace("\r\n", "\n").replace("\r", "\n")
    s = s.replace("\t", " ").replace("\u00a0", " ")
    return _ZERO_WIDTH_CONTROL_RE.sub("", s)


def normalize_single(v):
    return normalize_text(v).strip()


def normalize_multiline(v, field):
    lines = normalize_text(v).split("\n")
    if field == "roles_zh":
        lines = [ln.strip() for ln in lines]
    else:
        lines = [ln.rstrip() for ln in lines]  # 四長欄保留行首 ASCII/U+3000
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    return lines


def normalize_card_text(v, field):
    if field in MULTILINE_TEXT_FIELDS:
        return "\n".join(normalize_multiline(v, field))
    return normalize_single(v)


def validate_card(row, all_rows, lenient_preview=False):
    errs = []
    card_id = clean(row.get("card_id"))

    # 全域重複 card_id
    if card_id:
        count = sum(1 for r in all_rows if clean(r.get("card_id")) == card_id)
        if count > 1:
            errs.append("card_id 重複：%s（%d 次）" % (card_id, count))

    if not card_id:
        errs.append("card_id 必填")
    elif not CARD_ID_RE.match(card_id):
        errs.append("card_id 格式應為 YYYY-CNN：%r" % card_id)

    if not lenient_preview:
        for f in REQUIRED_FIELDS:
            if not clean(row.get(f)):
                errs.append("%s 必填但空白" % f)

    year = clean(row.get("year"))
    if year:
        if not re.match(r"^\d{4}$", year):
            errs.append("year 應為 4 位整數：%r" % year)
        else:
            yi = int(year)
            if not (2020 <= yi <= 2100):
                errs.append("year 超出 2020–2100：%s" % year)
            if card_id[:4] != year:
                errs.append("year 與 card_id 年份不一致：%s vs %s" % (year, card_id))

    if clean(row.get("card_type")) and clean(row.get("card_type")) not in ("committee", "staff"):
        errs.append("card_type 只可 committee|staff：%r" % row.get("card_type"))
    if clean(row.get("status")) and clean(row.get("status")) not in (
        "draft", "data_verified", "ready_for_layout", "approved", "printed", "void",
    ):
        errs.append("status 不在 schema 枚舉：%r" % row.get("status"))

    qty = clean(row.get("quantity"))
    if qty:
        if not re.match(r"^\d+$", qty) or not (1 <= int(qty) <= 9999):
            errs.append("quantity 應為 1–9999 整數或空白：%r" % qty)

    for f, limit in MAX_LEN.items():
        v = clean(row.get(f))
        if len(v) > limit:
            errs.append("%s 長度 %d 超過 schema 上限 %d" % (f, len(v), limit))

    # 單行欄位不可含換行；Round 26 四長欄開放 1–2 行
    single_line_fields = [
        "card_id", "year", "card_type", "status", "quantity", "name_zh", "name_title_zh",
        "name_en", "qualifications", "name_line_raw", "role_count",
        "unit_code", "plan_name_zh", "plan_name_en",
        "tel", "fax", "mobile", "email",
        "qr_url", "notes",
    ]
    for f in single_line_fields:
        if "\n" in (row.get(f) or "") or "\r" in (row.get(f) or ""):
            errs.append("%s 不可含換行" % f)

    for f in ("office_zh", "office_en", "address_zh", "address_en"):
        lines = normalize_multiline(row.get(f), f)
        if any(not ln for ln in lines):
            errs.append("%s 含空白行" % f)
        if len(lines) > MULTILINE_TEXT_FIELDS[f]:
            errs.append(
                "%s 行數 %d 超過上限 %d"
                % (f, len(lines), MULTILINE_TEXT_FIELDS[f])
            )

    # role_count / roles 行數
    rc_raw = clean(row.get("role_count"))
    role_count = None
    if rc_raw:
        if not re.match(r"^\d+$", rc_raw):
            errs.append("role_count 不是整數：%r" % rc_raw)
        else:
            role_count = int(rc_raw)
            if not (1 <= role_count <= ROLE_COUNT_MAX):
                errs.append("role_count 必須 1–%d：%d" % (ROLE_COUNT_MAX, role_count))

    def split_lines(val):
        return normalize_multiline(val, "roles_zh")

    lines_roles = split_lines(row.get("roles"))
    lines_zh = split_lines(row.get("roles_zh"))
    lines_en = split_lines(row.get("roles_en"))
    if not lines_roles and not lines_zh and not lines_en:
        if not lenient_preview:
            errs.append("roles 必填但空白")
    for f, lines in (("roles", lines_roles), ("roles_zh", lines_zh), ("roles_en", lines_en)):
        if lines:
            if any(not ln.strip() for ln in lines):
                errs.append("%s 含空白行" % f)
            if len(lines) > ROLE_COUNT_MAX:
                errs.append("%s 行數 %d 超過上限 %d" % (f, len(lines), ROLE_COUNT_MAX))
    if role_count is not None and not (
            lenient_preview and not lines_roles and not lines_zh and not lines_en):
        if lines_en:
            # 舊 roles_zh + roles_en 兩欄（legacy）路徑
            if len(lines_zh) != role_count:
                errs.append("roles_zh 行數 %d ≠ role_count %d" % (len(lines_zh), role_count))
            if len(lines_en) != role_count:
                errs.append("roles_en 行數 %d ≠ role_count %d" % (len(lines_en), role_count))
            if len(lines_roles) != role_count:
                errs.append("roles 行數 %d ≠ role_count %d" % (len(lines_roles), role_count))
        else:
            # Round 16 單一 roles block（roles_zh 或 roles 一條 string）
            main = lines_zh or lines_roles
            if len(main) != role_count:
                errs.append("roles 行數 %d ≠ role_count %d" % (len(main), role_count))

    # email V-24
    email = clean(row.get("email"))
    if email and (email.count("@") != 1 or " " in email or len(email) <= 5 or not EMAIL_RE.match(email)):
        errs.append("email 格式無效：%r" % email)

    # 電話格式
    for f in ("tel", "fax", "mobile"):
        v = clean(row.get(f))
        if v and not PHONE_RE.match(v):
            errs.append("%s 格式應為 +852 XXXX XXXX：%r" % (f, v))

    # v2：website／org_name_zh／org_name_en 已固定於母版 STATIC_*，忽略 CSV 該 3 欄，不驗證、不注入

    # 必填 office 但 plan_name 可覆寫
    for lang in ("zh", "en"):
        if not clean(row.get("office_" + lang)) and not clean(row.get("plan_name_" + lang)):
            if not lenient_preview:
                errs.append("office_%s 必填但空白（且 plan_name_%s 亦空白）" % (lang, lang))

    # qr_url：2027 全部留空；非空必須由生成器產生可靠 QR，本離線生成器未配置 → 明確報錯
    qr = clean(row.get("qr_url"))
    if qr:
        if not (
            (qr.lower().startswith("http://") or qr.lower().startswith("https://"))
            and len(qr) > 10 and " " not in qr
        ):
            errs.append("qr_url 格式無效：%r" % qr)
        errs.append(
            "qr_url 非空（%r）：本離線生成器未配置可靠 QR 產生器，"
            "依 master_rules.md §6 必須報錯而不可印錯 QR；請 Producer 確認 QR 處理方案" % qr
        )

    return errs


def build_values(row):
    """把 CSV 欄位組成注入文字（前綴／後綴依 master_rules §4；v2 只注入 13 個可變欄位）。"""
    plan_zh = normalize_single(row.get("plan_name_zh"))
    plan_en = normalize_single(row.get("plan_name_en"))
    office_zh = plan_zh if plan_zh else normalize_card_text(row.get("office_zh"), "office_zh")
    office_en = plan_en if plan_en else normalize_card_text(row.get("office_en"), "office_en")
    name_zh_raw = normalize_single(row.get("name_zh"))
    explicit_title = normalize_single(row.get("name_title_zh"))
    if explicit_title:
        if name_zh_raw == explicit_title:
            staff_name_zh = name_zh_raw
            title_source = "explicit_same_as_name"
        elif name_zh_raw.endswith(explicit_title):
            staff_name_zh = name_zh_raw
            title_source = "explicit_deduped"
        else:
            staff_name_zh = name_zh_raw + explicit_title
            title_source = "explicit"
    else:
        staff_name_zh = name_zh_raw
        title_source = "none"

    # Round 16：單一 roles block（roles_zh 一條 string）；舊 roles_zh+roles_en 逐行 pair 合併
    def _rlines(val):
        return normalize_multiline(val, "roles_zh")
    _rzh = _rlines(row.get("roles_zh"))
    _ren = _rlines(row.get("roles_en"))
    if _rzh and _ren:
        if len(_rzh) != len(_ren):
            raise GenerationError("%s：roles_zh 與 roles_en 行數不一致（%d／%d）" % (clean(row.get("card_id")), len(_rzh), len(_ren)))
        if len(_rzh) + len(_ren) <= 4:
            _rblock = _rzh + _ren
        else:
            _rblock = [(z + " " + e).strip() for z, e in zip(_rzh, _ren)]
    else:
        _rblock = _rzh or _ren
    roles_zh_text = "\n".join(_rblock)

    mobile = normalize_single(row.get("mobile"))
    tel_raw = normalize_single(row.get("tel"))
    fax_raw = normalize_single(row.get("fax"))
    # v3 §5.4：tel/fax 同一行，fax 物件自帶 `| ` pipe 前綴；空值規則見下
    if tel_raw and fax_raw:
        tel_text = "T " + tel_raw
        fax_text = "| F " + fax_raw
        contact_mode = "tel_fax_same_line"
    elif tel_raw:
        tel_text = "T " + tel_raw
        fax_text = ""
        contact_mode = "tel_only"
    elif fax_raw:
        tel_text = ""
        fax_text = "F " + fax_raw
        contact_mode = "fax_only_no_pipe"
    else:
        tel_text = ""
        fax_text = ""
        contact_mode = "both_empty"
    values = {
        "name_zh": staff_name_zh,
        "name_en": normalize_single(row.get("name_en")),
        "qualifications": normalize_single(row.get("qualifications")),
        "roles_zh": roles_zh_text,
        "mobile": ("M " + mobile) if mobile else "",
        "email": "E " + normalize_single(row.get("email")),
        "office_zh": office_zh,
        "office_en": office_en,
        "address_zh": normalize_card_text(row.get("address_zh"), "address_zh"),
        "address_en": normalize_card_text(row.get("address_en"), "address_en"),
        "tel": tel_text,
        "fax": fax_text,
    }
    meta = {
        "qr_url": clean(row.get("qr_url")),
        "plan_name_zh_applied": bool(plan_zh),
        "plan_name_en_applied": bool(plan_en),
        "office_zh_source": "plan_name_zh" if plan_zh else "office_zh",
        "office_en_source": "plan_name_en" if plan_en else "office_en",
        "tel_raw": tel_raw,
        "fax_raw": fax_raw,
        "contact_mode": contact_mode,
        "name_title_zh": explicit_title,
        "name_title_source": title_source,
    }
    return values, meta


# ---------------------------------------------------------------------------
# v3 layout helpers + probe（量度、姓名／職銜／欄位 fallback、混合 run）
# ---------------------------------------------------------------------------

def r3(v):
    return round(float(v), 3)


def overflow_ids(res):
    if isinstance(res, dict):
        ov = res.get("overflow") or []
        if isinstance(ov, list):
            return [str(x) for x in ov]
    return []


def any_warning(results, labels):
    out = []
    for res, label in zip(results, labels):
        if isinstance(res, dict) and res.get("warning"):
            out.append("%s: %s" % (label, res["warning"]))
    return out


def leading_14(size):
    return round(float(size) * 1.4, 2)


def name_zh_leading(size):
    # §4.1／§5.1：13pt 專用 16.5pt leading；其餘 1.4×字級
    if abs(float(size) - 13.0) < 1e-9:
        return NAME_ZH_13_LEADING
    return leading_14(size)


def is_cjk_char(ch):
    """CJK 字元判斷（Unified Ideographs／Extensions／CJK 標點＋全形形式）。"""
    cp = ord(ch)
    return (
        0x3400 <= cp <= 0x4DBF or
        0x4E00 <= cp <= 0x9FFF or
        0xF900 <= cp <= 0xFAFF or
        0x20000 <= cp <= 0x2FA1F or
        0x3000 <= cp <= 0x303F or
        0xFE30 <= cp <= 0xFE4F or
        0xFF00 <= cp <= 0xFFEF
    )


def quals_segments(text):
    """把 qualifications 切成連續 CJK／非 CJK 段的 UTF-8 byte ranges。"""
    if not text:
        return []
    segs = []
    start = 0
    byte_pos = 0
    cur = is_cjk_char(text[0])
    for ch in text:
        nb = len(ch.encode("utf-8"))
        flag = is_cjk_char(ch)
        if flag != cur:
            segs.append((start, byte_pos, cur))
            start = byte_pos
            cur = flag
        byte_pos += nb
    segs.append((start, byte_pos, cur))
    return segs


def quals_contains_cjk(text):
    return any(is_cjk_char(ch) for ch in text)


def quals_run_commands(qid, text, size, mode):
    """回傳 qualifications run styling 指令。

    mode = "mixed"：CJK 段 → Noto Sans TC Regular tracking 50；
                    其餘 → Roboto Regular tracking 0（§5.2 混合 run）。
    mode = "single_font_fallback"：整欄單一字體 fallback
                    （含 CJK → Noto Sans TC Regular tracking 50；否則 Roboto Regular tracking 0）。
    """
    if not text:
        return []
    if mode == "mixed":
        cmds = []
        for start, end, cjk in quals_segments(text):
            if cjk:
                cmds.append({
                    "command": "text.setRangeStyle",
                    "params": {
                        "id": qid, "start": start, "end": end,
                        "font": "Noto Sans TC", "style": "Regular",
                        "tracking": 50, "size": size,
                    },
                })
            else:
                cmds.append({
                    "command": "text.setRangeStyle",
                    "params": {
                        "id": qid, "start": start, "end": end,
                        "font": "Roboto", "style": "Regular",
                        "tracking": 0, "size": size,
                    },
                })
        return cmds
    if quals_contains_cjk(text):
        font, style, tracking = "Noto Sans TC", "Regular", 50
    else:
        font, style, tracking = "Roboto", "Regular", 0
    return [{
        "command": "text.setStyle",
        "params": {
            "id": qid, "font": font, "style": style,
            "size": size, "leading": leading_14(size), "tracking": tracking,
        },
    }]


def quals_runs_summary(text, mode):
    if not text:
        return []
    if mode == "mixed":
        return [{
            "start": s, "end": e,
            "font": "Noto Sans TC" if cjk else "Roboto",
            "style": "Regular",
            "tracking": 50 if cjk else 0,
        } for s, e, cjk in quals_segments(text)]
    if quals_contains_cjk(text):
        font, tracking = "Noto Sans TC", 50
    else:
        font, tracking = "Roboto", 0
    return [{"start": 0, "end": len(text.encode("utf-8")),
             "font": font, "style": "Regular", "tracking": tracking}]


def run_probe(cli, master_ctx, card_id, commands, labels):
    objs = cli.run(master_ctx["path"], commands)
    results, _, _ = split_run_output(objs, commands)
    warns = any_warning(results, labels)
    if warns:
        raise GenerationError(
            "%s：probe／vectorcraft-cli 回報字型或樣式警告（可能是字體缺失／替換）" % card_id,
            warns,
        )
    return results


def parse_inspect_widths(result):
    nodes = (result or {}).get("nodes") or []
    out = {}
    for n in nodes:
        b = n.get("bounds")
        if isinstance(b, dict):
            out[str(n.get("id"))] = float(b.get("width", 0.0))
    return out


def probe_name(cli, master_ctx, values, card_id):
    """§5.1：同一行優先（逐級縮字），全部失敗才兩行 fallback。"""
    ids = master_ctx["ids"]
    zh_id = ids["FIELD_name_zh"]
    en_id = ids["FIELD_name_en"]
    cmds = []
    labels = []

    def add(cmd, label):
        cmds.append(cmd)
        labels.append(label)

    add({"command": "text.setText", "params": {"id": zh_id, "text": values["name_zh"]}}, "name_text_zh")
    add({"command": "text.setText", "params": {"id": en_id, "text": values["name_en"]}}, "name_text_en")
    for zs, es in NAME_SAME_LINE_LADDER:
        add({"command": "text.setStyle", "params": {
            "id": zh_id, "size": zs, "leading": name_zh_leading(zs),
        }}, "name_style_zh:%s" % zs)
        add({"command": "text.setStyle", "params": {
            "id": en_id, "size": es, "leading": leading_14(es),
        }}, "name_style_en:%s" % es)
        add({"command": "document.inspect", "params": {"ids": [zh_id, en_id]}},
            "name_inspect:%s:%s" % (zs, es))
    results = run_probe(cli, master_ctx, card_id, cmds, labels)

    widths_zh = {}
    widths_en = {}
    for res, lab in zip(results, labels):
        if not lab.startswith("name_inspect:"):
            continue
        _, zs, es = lab.split(":")
        ws = parse_inspect_widths(res)
        if str(zh_id) not in ws or str(en_id) not in ws:
            raise GenerationError("%s：量度唔到姓名寬度（%s／%s）" % (card_id, zs, es))
        widths_zh[float(zs)] = ws[str(zh_id)]
        widths_en[float(es)] = ws[str(en_id)]

    candidates = []
    chosen = None
    for zs, es in NAME_SAME_LINE_LADDER:
        if zs not in widths_zh or es not in widths_en:
            raise GenerationError("%s：姓名量度缺少候選 %s/%s" % (card_id, zs, es))
        w_zh = widths_zh[zs]
        w_en = widths_en[es]
        gap = NAME_GAP_FACTOR * zs
        total = w_zh + gap + w_en
        fits = total <= CONTENT_WIDTH + 1e-6
        cand = {
            "zh_size_pt": zs, "en_size_pt": es,
            "zh_width_pt": r3(w_zh), "en_width_pt": r3(w_en),
            "gap_pt": r3(gap), "combined_width_pt": r3(total),
            "limit_pt": CONTENT_WIDTH, "fits": fits,
        }
        candidates.append(cand)
        if fits and chosen is None:
            chosen = dict(cand, w_zh=w_zh, w_en=w_en)

    if chosen is not None:
        en_x = CONTENT_LEFT + chosen["w_zh"] + NAME_GAP_FACTOR * chosen["zh_size_pt"]
        return {
            "layout": "same_line",
            "zh_size_pt": chosen["zh_size_pt"],
            "en_size_pt": chosen["en_size_pt"],
            "zh_width_pt": r3(chosen["w_zh"]),
            "en_width_pt": r3(chosen["w_en"]),
            "gap_pt": r3(NAME_GAP_FACTOR * chosen["zh_size_pt"]),
            "combined_width_pt": r3(chosen["combined_width_pt"]),
            "limit_pt": CONTENT_WIDTH,
            "zh_x_pt": r3(CONTENT_LEFT),
            "en_x_pt": r3(en_x),
            "zh_baseline_pt": r3(NAME_BASELINE),
            "en_baseline_pt": r3(NAME_BASELINE),
            "qualifications_baseline_pt": r3(QUALIFICATIONS_BASELINE),
            "candidates": candidates,
            "exception": False,
        }

    # 兩行 fallback：中文名保持 13pt，單獨超 217.512 才逐級縮至 11pt；
    # 英文名第二行 x=18.825、baseline=43.088，10→9.5→9→8.5→8pt。
    zh_choice = None
    for zs in NAME_ZH_FALLBACK_SIZES:
        if zs in widths_zh and widths_zh[zs] <= CONTENT_WIDTH + 1e-6:
            zh_choice = zs
            break
    en_choice = None
    for es in NAME_EN_FALLBACK_SIZES:
        if es in widths_en and widths_en[es] <= CONTENT_WIDTH + 1e-6:
            en_choice = es
            break
    details = [
        "同一行候選：" + json.dumps(candidates, ensure_ascii=False),
        "中文名候選寬度：" + json.dumps({str(k): r3(v) for k, v in widths_zh.items()}, ensure_ascii=False),
        "英文名候選寬度：" + json.dumps({str(k): r3(v) for k, v in widths_en.items()}, ensure_ascii=False),
    ]
    if zh_choice is None:
        raise GenerationError(
            "%s：name_zh 於 11pt 仍超寬（上限 %spt）" % (card_id, CONTENT_WIDTH), details
        )
    if en_choice is None:
        raise GenerationError(
            "%s：name_en 兩行 fallback 於 8pt 仍超寬（上限 %spt）" % (card_id, CONTENT_WIDTH), details
        )
    return {
        "layout": "two_line_fallback",
        "zh_size_pt": zh_choice,
        "en_size_pt": en_choice,
        "zh_width_pt": r3(widths_zh[zh_choice]),
        "en_width_pt": r3(widths_en[en_choice]),
        "gap_pt": 0.0,
        "combined_width_pt": r3(widths_en[en_choice]),
        "limit_pt": CONTENT_WIDTH,
        "zh_x_pt": r3(CONTENT_LEFT),
        "en_x_pt": r3(CONTENT_LEFT),
        "zh_baseline_pt": r3(NAME_BASELINE),
        "en_baseline_pt": r3(NAME_TWO_LINE_EN_BASELINE),
        "qualifications_baseline_pt": r3(NAME_TWO_LINE_QUAL_BASELINE),
        "candidates": candidates,
        "zh_fallback_candidates": [
            {"size_pt": s, "width_pt": r3(widths_zh[s]) if s in widths_zh else None,
             "fits": s in widths_zh and widths_zh[s] <= CONTENT_WIDTH + 1e-6}
            for s in NAME_ZH_FALLBACK_SIZES
        ],
        "en_fallback_candidates": [
            {"size_pt": s, "width_pt": r3(widths_en[s]) if s in widths_en else None,
             "fits": s in widths_en and widths_en[s] <= CONTENT_WIDTH + 1e-6}
            for s in NAME_EN_FALLBACK_SIZES
        ],
        "exception": True,
        "exception_note": "同一行 13/10→11/8 全部超 217.512pt，改用兩行 fallback（qualifications 基線 54.690）",
    }


def _probe_quals_mode(cli, master_ctx, card_id, value, mode, text_size_mode="auto"):
    qid = master_ctx["ids"]["FIELD_qualifications"]
    cmds = []
    labels = []

    def add(cmd, label):
        cmds.append(cmd)
        labels.append(label)

    ladder = probe_sizes("qualifications", QUALIFICATIONS_LADDER, text_size_mode)
    add({"command": "text.setText", "params": {"id": qid, "text": value}}, "quals_text")
    for s in ladder:
        add({"command": "text.setStyle", "params": {
            "id": qid, "size": s, "leading": leading_14(s),
        }}, "quals_style:%s" % s)
        for c in quals_run_commands(qid, value, s, mode):
            add(c, "quals_run:%s" % s)
        add({"command": "document.inspect", "params": {"ids": [qid]}}, "quals_inspect:%s" % s)
    results = run_probe(cli, master_ctx, card_id, cmds, labels)

    widths = {}
    for res, lab in zip(results, labels):
        if lab.startswith("quals_inspect:"):
            s = float(lab.split(":")[1])
            ws = parse_inspect_widths(res)
            if str(qid) not in ws:
                raise GenerationError("%s：量度唔到 qualifications 寬度（%spt）" % (card_id, s))
            widths[s] = ws[str(qid)]
    candidates = []
    chosen = None
    for s in ladder:
        if s not in widths:
            raise GenerationError("%s：qualifications 量度缺少 %spt" % (card_id, s))
        fits = widths[s] <= QUALIFICATIONS_MAX_WIDTH + 1e-6
        candidates.append({
            "size_pt": s, "leading_pt": leading_14(s),
            "width_pt": r3(widths[s]), "limit_pt": QUALIFICATIONS_MAX_WIDTH, "fits": fits,
        })
        if fits and chosen is None:
            chosen = s
    return candidates, widths, chosen


def probe_qualifications(cli, master_ctx, values, card_id, text_size_mode="auto"):
    value = values["qualifications"]
    if not value:
        return {
            "size_pt": 6.0, "leading_pt": QUALIFICATIONS_LEADING_DEFAULT,
            "width_pt": 0.0, "limit_pt": QUALIFICATIONS_MAX_WIDTH,
            "mode": "empty", "fallback": False, "runs": [],
            "candidates": [], "empty": True, "baseline_pt": r3(QUALIFICATIONS_BASELINE),
        }
    mode = "mixed"
    try:
        candidates, widths, chosen = _probe_quals_mode(
            cli, master_ctx, card_id, value, "mixed", text_size_mode)
    except GenerationError as e:
        msg = "%s %s" % (getattr(e, "message", ""), " ".join(str(x) for x in getattr(e, "details", [])))
        if "setRangeStyle" not in msg and "range" not in msg.lower():
            raise
        mode = "single_font_fallback"
        candidates, widths, chosen = _probe_quals_mode(
            cli, master_ctx, card_id, value, "single_font_fallback", text_size_mode
        )
    if chosen is None:
        details = ["qualifications 候選：" + json.dumps(candidates, ensure_ascii=False),
                   "值：%r" % value]
        raise GenerationError(
            "%s：qualifications 於 5.0pt 仍超寬（上限 %spt）" % (card_id, QUALIFICATIONS_MAX_WIDTH),
            details,
        )
    return {
        "size_pt": chosen,
        "leading_pt": leading_14(chosen),
        "width_pt": r3(widths[chosen]),
        "limit_pt": QUALIFICATIONS_MAX_WIDTH,
        "mode": mode,
        "fallback": mode != "mixed",
        "runs": quals_runs_summary(value, mode),
        "candidates": candidates,
        "empty": False,
        "baseline_pt": r3(QUALIFICATIONS_BASELINE),
        "exception_note": (
            "setRangeStyle 混合 run 不可用，整欄改用單一字體 fallback"
            if mode != "mixed" else None
        ),
    }


def probe_point_fields(cli, master_ctx, values, card_id, text_size_mode="auto"):
    ids = master_ctx["ids"]
    cmds = []
    labels = []

    def add(cmd, label):
        cmds.append(cmd)
        labels.append(label)

    for fid, key, limit, sizes in POINT_RULES:
        val = values[key]
        if not val:
            continue
        lines = val.split("\n") if key in MULTILINE_TEXT_FIELDS else [val]
        cand_sizes = probe_sizes(key, sizes, text_size_mode)
        for li, line in enumerate(lines):
            add({"command": "text.setText", "params": {"id": ids[fid], "text": line}},
                "point_text:%s:%d" % (fid, li))
            for s in cand_sizes:
                add({"command": "text.setStyle", "params": {
                    "id": ids[fid], "size": s, "leading": leading_14(s),
                }}, "point_style:%s:%d:%s" % (fid, li, s))
                add({"command": "document.inspect", "params": {"ids": [ids[fid]]}},
                    "point_inspect:%s:%d:%s" % (fid, li, s))
    results = run_probe(cli, master_ctx, card_id, cmds, labels) if cmds else []
    widths = {}
    for res, lab in zip(results, labels):
        if lab.startswith("point_inspect:"):
            _, fid, li, s = lab.split(":")
            ws = parse_inspect_widths(res)
            if str(ids[fid]) not in ws:
                raise GenerationError("%s：量度唔到 %s 寬度（%spt）" % (card_id, fid, s))
            widths[(fid, int(li), float(s))] = ws[str(ids[fid])]

    selected_sizes = {}
    field_shrink = {}
    errors = []
    details = []
    for fid, key, limit, sizes in POINT_RULES:
        base = sizes[0]
        cur_val = values[key]
        if not cur_val:
            selected_sizes[key] = base
            field_shrink[key] = {
                "base_pt": base, "selected_pt": base, "shrunk": False,
                "mode": "point", "limit_pt": limit, "measured_width_pt": 0.0,
                "empty": True,
            }
            continue
        cur_lines = (cur_val.split("\n") if key in MULTILINE_TEXT_FIELDS else [cur_val])
        cand = []
        chosen = None
        for s in sizes:
            line_ws = []
            for li in range(len(cur_lines)):
                w = widths.get((fid, li, s))
                if w is None:
                    raise GenerationError("%s：量度唔到 %s 於 %spt 的寬度" % (card_id, key, s))
                line_ws.append(w)
            w_max = max(line_ws) if line_ws else 0.0
            fits = w_max <= limit + 1e-6
            cand.append({
                "size_pt": s, "width_pt": r3(w_max), "fits": fits,
                "line_widths_pt": [r3(x) for x in line_ws],
            })
            if fits and chosen is None:
                chosen = s
        if chosen is None:
            worst_li = max(
                range(len(cur_lines)),
                key=lambda i: widths.get((fid, i, sizes[-1]), 0.0),
            )
            errors.append(
                "%s：%s 第 %d 行太長，在 %spt 仍超寬（量得 %.3fpt > 上限 %spt），內容：%r"
                % (card_id, key, worst_li + 1, sizes[-1],
                   widths.get((fid, worst_li, sizes[-1]), 0.0), limit,
                   cur_lines[worst_li])
            )
            details.append("%s 候選：" % key + json.dumps(cand, ensure_ascii=False))
            chosen = sizes[-1]
        selected_sizes[key] = chosen
        chosen_ws = [
            widths.get((fid, li, chosen), 0.0) for li in range(len(cur_lines))
        ]
        field_shrink[key] = {
            "base_pt": base, "selected_pt": chosen,
            "shrunk": chosen != base, "mode": "point",
            "limit_pt": limit,
            "measured_width_pt": r3(max(chosen_ws) if chosen_ws else 0.0),
            "line_widths_pt": [r3(x) for x in chosen_ws],
            "candidates": cand,
        }
    if errors:
        raise GenerationError("；".join(errors), details)
    return {"selected_sizes": selected_sizes, "field_shrink": field_shrink, "widths": widths}


def probe_tel_fax(cli, master_ctx, values, meta, card_id, left=CONTENT_LEFT, text_size_mode="auto"):
    """§5.4：T｜F 同一行；只有 fax 去 pipe；兩者一併縮字；空值不留孤立前綴。"""
    ids = master_ctx["ids"]
    tel_id = ids["FIELD_tel"]
    fax_id = ids["FIELD_fax"]
    tel_text = values["tel"]
    fax_text = values["fax"]
    master_fax_x = master_ctx["fields"]["FIELD_fax"]["master_x_pt"]
    base = 7.0
    ladder = TEL_FAX_LADDER

    def empty_entry():
        return {
            "base_pt": base, "selected_pt": base, "shrunk": False,
            "mode": "point", "limit_pt": TEL_FAX_MAX_WIDTH,
            "measured_width_pt": 0.0, "empty": True,
        }

    if not tel_text and not fax_text:
        return {
            "selected_sizes": {"tel": base, "fax": base},
            "field_shrink": {"tel": empty_entry(), "fax": empty_entry()},
            "contact": {
                "mode": "both_empty", "tel_text": "", "fax_text": "",
                "size_pt": base, "tel_width_pt": 0.0, "fax_width_pt": 0.0,
                "gap_pt": 0.0, "combined_width_pt": 0.0,
                "limit_pt": TEL_FAX_MAX_WIDTH,
                "fax_x_pt": r3(master_fax_x), "fax_moved": False, "candidates": [],
            },
        }

    cmds = []
    labels = []

    def add(cmd, label):
        cmds.append(cmd)
        labels.append(label)

    add({"command": "text.setText", "params": {"id": tel_id, "text": tel_text}}, "tf_text_tel")
    add({"command": "text.setText", "params": {"id": fax_id, "text": fax_text}}, "tf_text_fax")
    for s in ladder:
        lead = leading_14(s)
        add({"command": "text.setStyle", "params": {"id": tel_id, "size": s, "leading": lead}},
            "tf_style_tel:%s" % s)
        add({"command": "text.setStyle", "params": {"id": fax_id, "size": s, "leading": lead}},
            "tf_style_fax:%s" % s)
        add({"command": "document.inspect", "params": {"ids": [tel_id, fax_id]}},
            "tf_inspect:%s" % s)
    results = run_probe(cli, master_ctx, card_id, cmds, labels)

    tel_widths = {}
    fax_widths = {}
    for res, lab in zip(results, labels):
        if not lab.startswith("tf_inspect:"):
            continue
        s = float(lab.split(":")[1])
        ws = parse_inspect_widths(res)
        if str(tel_id) not in ws or str(fax_id) not in ws:
            raise GenerationError("%s：量度唔到 tel／fax 寬度（%spt）" % (card_id, s))
        tel_widths[s] = ws[str(tel_id)]
        fax_widths[s] = ws[str(fax_id)]

    candidates = []
    chosen = None
    chosen_metrics = None
    for s in ladder:
        wt = tel_widths[s] if tel_text else 0.0
        wf = fax_widths[s] if fax_text else 0.0
        gap = TEL_FAX_GAP_FACTOR * s if (tel_text and fax_text) else 0.0
        combined = wt + gap + wf
        fits = combined <= TEL_FAX_MAX_WIDTH + 1e-6
        cand = {
            "size_pt": s,
            "tel_width_pt": r3(wt), "fax_width_pt": r3(wf),
            "gap_pt": r3(gap), "combined_width_pt": r3(combined),
            "limit_pt": TEL_FAX_MAX_WIDTH, "fits": fits,
        }
        candidates.append(cand)
        if fits and chosen is None:
            chosen = s
            chosen_metrics = dict(cand, wt=wt, wf=wf, gap=gap)

    if chosen is None:
        details = ["tel/fax 候選：" + json.dumps(candidates, ensure_ascii=False),
                   "tel_text=%r fax_text=%r" % (tel_text, fax_text)]
        raise GenerationError(
            "%s：tel／fax 合併行於 5.5pt 仍超寬（上限 %spt）"
            % (card_id, TEL_FAX_MAX_WIDTH),
            details,
        )

    tel_sel = chosen if tel_text else base
    fax_sel = chosen if fax_text else base
    if tel_text and fax_text:
        fax_x = left + chosen_metrics["wt"] + chosen_metrics["gap"]
        fax_moved = True
    elif fax_text:
        fax_x = left
        fax_moved = True
    else:
        fax_x = master_fax_x
        fax_moved = False

    def entry(key, is_empty):
        if is_empty:
            return {
                "base_pt": base, "selected_pt": base, "shrunk": False,
                "mode": "point", "limit_pt": TEL_FAX_MAX_WIDTH,
                "measured_width_pt": 0.0, "empty": True, "candidates": candidates,
            }
        return {
            "base_pt": base,
            "selected_pt": chosen,
            "shrunk": chosen != base,
            "mode": "point",
            "limit_pt": TEL_FAX_MAX_WIDTH,
            "measured_width_pt": (
                r3(chosen_metrics["wt"]) if key == "tel" else r3(chosen_metrics["wf"])
            ),
            "candidates": candidates,
        }

    return {
        "selected_sizes": {"tel": tel_sel, "fax": fax_sel},
        "field_shrink": {"tel": entry("tel", not tel_text), "fax": entry("fax", not fax_text)},
        "contact": {
            "mode": meta["contact_mode"],
            "tel_text": tel_text, "fax_text": fax_text,
            "size_pt": chosen,
            "tel_width_pt": r3(chosen_metrics["wt"]),
            "fax_width_pt": r3(chosen_metrics["wf"]),
            "gap_pt": r3(chosen_metrics["gap"]),
            "combined_width_pt": r3(chosen_metrics["combined_width_pt"]),
            "limit_pt": TEL_FAX_MAX_WIDTH,
            "fax_x_pt": r3(fax_x),
            "fax_moved": bool(fax_moved),
            "candidates": candidates,
        },
    }


def probe_areas(cli, master_ctx, values, card_id, left=CONTENT_LEFT, area_tops=None, text_size_mode="auto"):
    """§5.5：office_en／address_en 面積文字，最多 2 行；高度 = 2×leading。"""
    ids = master_ctx["ids"]
    if area_tops is None:
        area_tops = {
            "FIELD_office_en": OFFICE_EN_TOP,
            "FIELD_address_en": ADDRESS_EN_TOP,
        }
    cmds = []
    labels = []

    def add(cmd, label):
        cmds.append(cmd)
        labels.append(label)

    for fid, key, width, sizes in AREA_RULES:
        val = values[key]
        cand_sizes = probe_sizes(key, sizes, text_size_mode)
        add({"command": "text.setText", "params": {"id": ids[fid], "text": val}},
            "area_text0:%s" % fid)
        for s in cand_sizes:
            lead = leading_14(s)
            h1 = lead
            h2 = round(AREA_MAX_LINES * lead, 2)
            add({"command": "text.setStyle", "params": {
                "id": ids[fid], "size": s, "leading": lead,
            }}, "area_style:%s:%s" % (fid, s))
            # Round 27：先用 1 行高度試，判斷實際會唔會自動折行到 2 行。
            add({"command": "text.areaOptions", "params": {
                "id": ids[fid], "width": width, "height": h1,
            }}, "area_opt1:%s:%s" % (fid, s))
            add({"command": "text.setText", "params": {"id": ids[fid], "text": val}},
                "area_text1:%s:%s" % (fid, s))
            add({"command": "text.areaOptions", "params": {
                "id": ids[fid], "width": width, "height": h2,
            }}, "area_opt:%s:%s" % (fid, s))
            add({"command": "text.setText", "params": {"id": ids[fid], "text": val}},
                "area_text:%s:%s" % (fid, s))
    results = run_probe(cli, master_ctx, card_id, cmds, labels)

    area_ov = {}
    area_ov1 = {}
    for res, lab in zip(results, labels):
        if lab.startswith("area_text1:"):
            _, fid, s = lab.split(":")
            area_ov1[(fid, float(s))] = overflow_ids(res)
        elif lab.startswith("area_text:"):
            _, fid, s = lab.split(":")
            area_ov[(fid, float(s))] = overflow_ids(res)

    selected_sizes = {}
    field_shrink = {}
    areas_info = {}
    errors = []
    details = []
    for fid, key, width, sizes in AREA_RULES:
        base = sizes[0]
        val = values[key]
        cand = []
        chosen = None
        for s in sizes:
            lead = leading_14(s)
            h = round(AREA_MAX_LINES * lead, 2)
            ov = area_ov.get((fid, s))
            ov1 = area_ov1.get((fid, s))
            if ov is None or ov1 is None:
                raise GenerationError("%s：量度唔到 %s 於 %spt 的 overflow" % (card_id, key, s))
            fits = not ov
            cand.append({
                "size_pt": s, "leading_pt": lead,
                "area_width_pt": width, "area_height_pt": h,
                "one_line_fits": not ov1,
                "overflow": ov, "fits": fits,
            })
            if fits and chosen is None:
                chosen = s
        if chosen is None:
            errors.append(
                "%s：%s 有行太長，在 %spt 仍 overflow（面積 %.2f×%.2fpt，最多 2 行），內容：%r"
                % (card_id, key, sizes[-1], width,
                   round(AREA_MAX_LINES * leading_14(sizes[-1]), 2), val)
            )
            details.append("%s 候選：" % key + json.dumps(cand, ensure_ascii=False))
            chosen = sizes[-1]
        lead = leading_14(chosen)
        # Round 27：實際行數（1 或 2）；框高 = 行數 × leading，唔再固定 2 行。
        n_lines = 1 if not area_ov1.get((fid, chosen)) else AREA_MAX_LINES
        h = round(n_lines * lead, 2)
        selected_sizes[key] = chosen
        field_shrink[key] = {
            "base_pt": base, "selected_pt": chosen,
            "shrunk": chosen != base,
            "mode": "area", "limit_pt": width, "max_lines": AREA_MAX_LINES,
            "lines": n_lines,
            "area_width_pt": width, "area_height_pt": h,
            "overflow_at_sizes_pt": [c["size_pt"] for c in cand if c["overflow"]],
            "candidates": cand,
        }
        areas_info[key] = {
            "size_pt": chosen, "leading_pt": lead,
            "area_width_pt": width, "area_height_pt": h,
            "max_lines": AREA_MAX_LINES, "lines": n_lines,
            "frame": {
                "x_pt": r3(left),
                "top_pt": r3(area_tops[fid]),
                "width_pt": width, "height_pt": h,
            },
            "overflow_at_sizes_pt": [c["size_pt"] for c in cand if c["overflow"]],
            "candidates": cand,
        }
    if errors:
        raise GenerationError("；".join(errors), details)
    return {
        "selected_sizes": selected_sizes,
        "field_shrink": field_shrink,
        "areas": areas_info,
    }


def compute_back_positions(values, field_sizes, areas_info):
    """Round 27：背面四長欄按實際行數動態垂直流（baseline／top 皆 card-local pt）。

    四欄全 2 行 @7pt 時與 v4 常數完全一致（office_en top 37.606、address_zh 65.8、
    address_en top 79.206、tel/fax 106.5）；單行時後面欄位按少咗嘅 leading 上移。
    org_name 頁腳（STATIC_*）保持母版原位。
    """
    def _nlines(v):
        return max(1, len([ln for ln in str(v or "").split("\n")]))

    n_oz = _nlines(values.get("office_zh"))
    n_az = _nlines(values.get("address_zh"))
    n_oe = int(areas_info["office_en"].get("lines", 1))
    n_ae = int(areas_info["address_en"].get("lines", 1))
    l_oz = leading_14(field_sizes["office_zh"])
    l_az = leading_14(field_sizes["address_zh"])
    l_oe = leading_14(field_sizes["office_en"])
    l_ae = leading_14(field_sizes["address_en"])
    asc_oe = field_sizes["office_en"] * AREA_FIRST_BASELINE_FACTOR
    asc_ae = field_sizes["address_en"] * AREA_FIRST_BASELINE_FACTOR

    office_en_top = r3(OFFICE_ZH_BASELINE + (n_oz - 1) * l_oz + OFFICE_ZH_TO_EN_GAP)
    address_zh_base = r3(
        office_en_top + asc_oe + (n_oe - 1) * l_oe + OFFICE_EN_TO_ADDRESS_ZH_GAP
    )
    address_en_top = r3(
        address_zh_base + (n_az - 1) * l_az + ADDRESS_ZH_TO_EN_GAP
    )
    tel_fax_base = r3(
        address_en_top + asc_ae + (n_ae - 1) * l_ae + ADDRESS_EN_TO_TEL_GAP
    )
    return {
        "office_zh_baseline": r3(OFFICE_ZH_BASELINE),
        "office_en_top": office_en_top,
        "address_zh_baseline": address_zh_base,
        "address_en_top": address_en_top,
        "tel_fax_baseline": tel_fax_base,
        "lines": {
            "office_zh": n_oz, "office_en": n_oe,
            "address_zh": n_az, "address_en": n_ae,
        },
    }


def _roles_metrics(size, lead, n):
    """Round 23：帶3 框頂固定 59.731，B0＝框頂＋字級（n≤2→66.731、n=3→66.231）；
    contact floor-ladder M＝max(90.365, last+8.0)、E＝M+9.8（Round 23b 裁決）。"""
    h = round(n * lead, 2)
    top = ROLES_FRAME_TOP
    first = top + ROLES_ZH_ASCENT_FACTOR * size
    last = first + (n - 1) * lead
    m_y = max(MOBILE_DEFAULT_BASELINE, last + ROLES_GAP_MIN)
    e_y = m_y + ROLES_LINE_LEADING
    gap = m_y - last
    gap_ok = gap >= ROLES_GAP_MIN - 1e-9
    email_ok = e_y <= CONTACT_EMAIL_MAX_BASELINE + 1e-9
    return {
        "layout": "full_width_lines",
        "size_pt": size,
        "leading_pt": lead,
        "area_height_pt": h,
        "roles_zh_frame": {"x_pt": r3(CONTENT_LEFT), "top_pt": r3(top),
                           "width_pt": ROLES_VERTICAL_WIDTH, "height_pt": h},
        "first_baseline_pt": r3(first),
        "last_baseline_pt": r3(last),
        "gap_pt": r3(gap),
        "mobile_baseline_pt": r3(m_y),
        "email_baseline_pt": r3(e_y),
        "gap_ok": bool(gap_ok),
        "email_ok": bool(email_ok),
    }


def probe_roles(cli, master_ctx, values, role_count, card_id):
    """§5.3（Round 23）：單一 roles block（roles_zh 一條 string）原文直出，
    mixed-run 字體由 roles_run_commands 套用；字級 ladder 由行數決定（Round 23b）：
    n≤2 → 7.0/9.8/B0 66.731；n=3 → 6.5/9.0/B0 66.231；無 6.0/5.5 後備，
    6.5 仍 overflow 即報錯；>3 行由 ROLE_COUNT_MAX 輸入端 422 攔截。"""
    ids = master_ctx["ids"]
    zh_id = ids["FIELD_roles_zh"]
    cmds = []
    labels = []

    def add(cmd, label):
        cmds.append(cmd)
        labels.append(label)

    if role_count > ROLE_COUNT_MAX:
        raise GenerationError(
            "%s：roles_zh 行數 %d 超過上限 %d（Round 23，不得截斷或再縮字）"
            % (card_id, role_count, ROLE_COUNT_MAX),
        )

    if role_count <= 2:
        size, lead = ROLES_SIZE_12, ROLES_LEADING_12
        rung = "n<=2"
    else:
        size, lead = ROLES_SIZE_3, ROLES_LEADING_3
        rung = "n=3"
    h = round(role_count * lead, 2)
    add({"command": "text.setStyle", "params": {
        "id": zh_id, "size": size, "leading": lead,
    }}, "roles_style")
    add({"command": "text.areaOptions", "params": {
        "id": zh_id, "width": ROLES_VERTICAL_WIDTH, "height": h,
    }}, "roles_area")
    add({"command": "text.setText", "params": {
        "id": zh_id, "text": values["roles_zh"],
    }}, "roles_text0")
    for c in roles_run_commands(zh_id, values["roles_zh"], size):
        add(c, "roles_run")
    add({"command": "document.inspect", "params": {"ids": [zh_id]}},
        "roles_inspect")

    results = run_probe(cli, master_ctx, card_id, cmds, labels)
    ov = None
    for res, lab in zip(results, labels):
        if lab == "roles_inspect":
            nodes = (res or {}).get("nodes") or []
            hit = any(bool(n.get("overflow")) for n in nodes if str(n.get("id")) == str(zh_id))
            ov = [str(zh_id)] if hit else []

    m = _roles_metrics(size, lead, role_count)
    if ov is None:
        raise GenerationError("%s：量度唔到職銜 overflow（single block %spt）" % (card_id, size))
    m["roles_zh_overflow"] = ov
    m["area_fits"] = not ov
    m["fits"] = bool(m["area_fits"] and m["gap_ok"] and m["email_ok"])
    m["ladder_rung"] = rung
    candidates = [m]

    if not m["fits"]:
        lines = values["roles_zh"].split("\n")
        details = [
            "roles（%d 行）：" % len(lines),
        ] + ["  %d. %s" % (i + 1, ln) for i, ln in enumerate(lines)] + [
            "single-block 候選：" + json.dumps(candidates, ensure_ascii=False),
        ]
        if m["area_fits"] and (not m["gap_ok"] or not m["email_ok"]):
            raise GenerationError(
                "%s：職銜 %spt 帶內 contact 淨空唔符合（role_count=%d，M=%s／E=%s）；不得截斷或再縮字"
                % (card_id, size, role_count, m["mobile_baseline_pt"], m["email_baseline_pt"]),
                details,
            )
        raise GenerationError(
            "%s：職銜在 %spt 單一 block 仍超寬（role_count=%d）；Round 23 無 6.0/5.5 後備，不得截斷或再縮字"
            % (card_id, size, role_count),
            details,
        )

    return {
        "layout": m["layout"],
        "size_pt": m["size_pt"],
        "leading_pt": m["leading_pt"],
        "area_height_pt": m["area_height_pt"],
        "role_count": role_count,
        "roles_zh_frame": m["roles_zh_frame"],
        "first_baseline_pt": m["first_baseline_pt"],
        "last_baseline_pt": m["last_baseline_pt"],
        "gap_pt": m["gap_pt"],
        "mobile_baseline_pt": m["mobile_baseline_pt"],
        "email_baseline_pt": m["email_baseline_pt"],
        "candidates": candidates,
        "ladder_rung": rung,
        "exception": m["size_pt"] != ROLES_SIZE_12,
    }


def roles_run_commands(rid, text, size):
    """Round 16：單一 roles block mixed-run 字體（CJK → Noto Sans TC Bold tracking 50；
    非 CJK → Roboto Bold tracking 0；size 用選定字級）。邊界用 UTF-8 byte offsets。"""
    if not text:
        return []
    cmds = []
    for start, end, cjk in quals_segments(text):
        cmds.append({
            "command": "text.setRangeStyle",
            "params": {
                "id": rid, "start": start, "end": end,
                "font": "Noto Sans TC" if cjk else "Roboto",
                "style": "Bold",
                "tracking": 50 if cjk else 0,
                "size": size,
            },
        })
    return cmds


def probe_card(cli, master_ctx, row, values, meta, text_size_mode="auto"):
    card_id = clean(row.get("card_id"))
    _rb = [ln for ln in (values.get("roles_zh") or "").split("\n") if ln.strip()]
    role_count = len(_rb) if _rb else int(clean(row.get("role_count")) or 0)
    exceptions = []

    name = probe_name(cli, master_ctx, values, card_id)
    if name["layout"] != "same_line":
        exceptions.append({
            "type": "name_two_line_fallback",
            "detail": name.get("exception_note", ""),
            "zh_size_pt": name["zh_size_pt"], "en_size_pt": name["en_size_pt"],
        })

    quals = probe_qualifications(cli, master_ctx, values, card_id, text_size_mode)
    quals["baseline_pt"] = name["qualifications_baseline_pt"]
    if quals["fallback"]:
        exceptions.append({
            "type": "qualifications_single_font_fallback",
            "detail": quals.get("exception_note", ""),
            "size_pt": quals["size_pt"],
        })

    roles = probe_roles(cli, master_ctx, values, role_count, card_id)

    point = probe_point_fields(cli, master_ctx, values, card_id, text_size_mode)
    tel_fax = probe_tel_fax(cli, master_ctx, values, meta, card_id, text_size_mode=text_size_mode)
    areas = probe_areas(cli, master_ctx, values, card_id, text_size_mode=text_size_mode)

    selected_sizes = {}
    selected_sizes["name_zh"] = name["zh_size_pt"]
    selected_sizes["name_en"] = name["en_size_pt"]
    selected_sizes["qualifications"] = quals["size_pt"]
    selected_sizes["roles_zh"] = roles["size_pt"]
    selected_sizes.update(point["selected_sizes"])
    selected_sizes.update(tel_fax["selected_sizes"])
    selected_sizes.update(areas["selected_sizes"])

    # Round 27：按實際行數計背面動態位置（四欄全 2 行 @7pt 時＝v4 原位）。
    back_positions = compute_back_positions(values, selected_sizes, areas["areas"])
    areas["areas"]["office_en"]["frame"]["top_pt"] = back_positions["office_en_top"]
    areas["areas"]["address_en"]["frame"]["top_pt"] = back_positions["address_en_top"]
    tel_fax["contact"]["tel_fax_baseline_pt"] = back_positions["tel_fax_baseline"]

    field_shrink = {}
    field_shrink["name_zh"] = {
        "base_pt": 13.0, "selected_pt": name["zh_size_pt"],
        "shrunk": name["zh_size_pt"] != 13.0, "mode": "point",
        "limit_pt": CONTENT_WIDTH,
        "measured_width_pt": name["zh_width_pt"],
        "layout": name["layout"],
        "gap_pt": name["gap_pt"],
        "combined_width_pt": name["combined_width_pt"],
        "candidates": name["candidates"],
    }
    field_shrink["name_en"] = {
        "base_pt": 10.0, "selected_pt": name["en_size_pt"],
        "shrunk": name["en_size_pt"] != 10.0, "mode": "point",
        "limit_pt": CONTENT_WIDTH,
        "measured_width_pt": name["en_width_pt"],
        "layout": name["layout"],
        "gap_pt": name["gap_pt"],
        "combined_width_pt": name["combined_width_pt"],
        "candidates": name["candidates"],
    }
    field_shrink["qualifications"] = {
        "base_pt": 6.0, "selected_pt": quals["size_pt"],
        "shrunk": quals["size_pt"] != 6.0, "mode": "point",
        "limit_pt": QUALIFICATIONS_MAX_WIDTH,
        "measured_width_pt": quals["width_pt"],
        "runs_mode": quals["mode"], "fallback": quals["fallback"],
        "candidates": quals["candidates"],
    }
    cands = roles["candidates"]
    frame = roles["roles_zh_frame"]
    field_shrink["roles_zh"] = {
        "base_pt": 7.0, "selected_pt": roles["size_pt"],
        "shrunk": roles["size_pt"] != 7.0, "mode": "area",
        "layout": roles["layout"],
        "limit_pt": frame["width_pt"],
        "area_width_pt": frame["width_pt"],
        "area_height_pt": roles["area_height_pt"],
        "overflow_at_sizes_pt": [
            c["size_pt"] for c in cands if c.get("roles_zh_overflow")
        ],
        "candidates": cands,
    }
    field_shrink.update(point["field_shrink"])
    field_shrink.update(tel_fax["field_shrink"])
    field_shrink.update(areas["field_shrink"])
    missing_shrink = [k for k in FIELD_KEYS if k not in field_shrink]
    if missing_shrink:
        raise GenerationError("%s：field_shrink 缺少欄位：%s" % (card_id, ", ".join(missing_shrink)))

    layout = {
        "name": name,
        "qualifications": quals,
        "roles": roles,
        "contact": tel_fax["contact"],
        "areas": areas["areas"],
        "back_positions": back_positions,
        "field_sizes": selected_sizes,
        "exceptions": exceptions,
    }

    return {
        "name": name,
        "qualifications": quals,
        "roles": roles,
        "contact": tel_fax["contact"],
        "areas": areas["areas"],
        "back_positions": back_positions,
        "field_sizes": selected_sizes,
        "field_shrink": field_shrink,
        "exceptions": exceptions,
        "layout": layout,
        "values": values,
        "meta": meta,
        "limiting_fields": limiting_from_shrink(field_shrink),
    }


# ---------------------------------------------------------------------------
# 正式生成 + 匯出 + 驗證
# ---------------------------------------------------------------------------

def build_production_commands(master_ctx, selection):
    ids = master_ctx["ids"]
    fc = master_ctx["fields"]
    sizes = selection["field_sizes"]
    values = selection["values"]
    name = selection["name"]
    quals = selection["qualifications"]
    roles = selection["roles"]
    contact = selection["contact"]
    areas = selection["areas"]
    back = selection["back_positions"]

    commands = []

    def set_style(fid, size, leading):
        commands.append({"command": "text.setStyle", "params": {
            "id": ids[fid], "size": size, "leading": leading,
        }})

    def move_to(fid, target_x=None, target_y=None):
        f = fc[fid]
        dx = 0.0 if target_x is None else float(target_x) - f["master_x_pt"]
        dy = 0.0 if target_y is None else float(target_y) - f["master_y_pt"]
        if abs(dx) < 1e-9:
            dx = 0.0
        if abs(dy) < 1e-9:
            dy = 0.0
        if dx != 0.0 or dy != 0.0:
            commands.append({"command": "object.move", "params": {
                "ids": [ids[fid]], "dx": dx, "dy": dy,
            }})

    # 1) 姓名：同一行（name_en x 動態＝zh 右邊界＋0.277×zh 字級）或兩行 fallback
    set_style("FIELD_name_zh", name["zh_size_pt"], name_zh_leading(name["zh_size_pt"]))
    set_style("FIELD_name_en", name["en_size_pt"], leading_14(name["en_size_pt"]))
    move_to("FIELD_name_zh", target_x=name["zh_x_pt"], target_y=name["zh_baseline_pt"])
    move_to("FIELD_name_en", target_x=name["en_x_pt"], target_y=name["en_baseline_pt"])

    # 2) qualifications：位置跟姓名 layout（兩行時 y=54.690）
    set_style("FIELD_qualifications", quals["size_pt"], leading_14(quals["size_pt"]))
    move_to("FIELD_qualifications", target_x=CONTENT_LEFT,
            target_y=quals["baseline_pt"])

    # 3) roles（Round 16）：單一 roles block（FIELD_roles_zh）
    _rf = roles["roles_zh_frame"]
    set_style("FIELD_roles_zh", roles["size_pt"], roles["leading_pt"])
    commands.append({"command": "text.areaOptions", "params": {
        "id": ids["FIELD_roles_zh"], "width": _rf["width_pt"], "height": _rf["height_pt"],
    }})
    move_to("FIELD_roles_zh", target_x=_rf["x_pt"], target_y=_rf["top_pt"])

    # 4) 正面聯絡 M／E：y 跟 roles 垂直流（M_y／E_y）；x 固定
    set_style("FIELD_mobile", sizes["mobile"], leading_14(sizes["mobile"]))
    move_to("FIELD_mobile", target_x=CONTENT_LEFT,
            target_y=roles["mobile_baseline_pt"])
    set_style("FIELD_email", sizes["email"], leading_14(sizes["email"]))
    move_to("FIELD_email", target_x=CONTENT_LEFT,
            target_y=roles["email_baseline_pt"])

    # 5) 背面 office／address：固定位置；面積欄位設定寬高
    set_style("FIELD_office_zh", sizes["office_zh"], leading_14(sizes["office_zh"]))
    move_to("FIELD_office_zh", target_x=CONTENT_LEFT, target_y=back["office_zh_baseline"])
    office_frame = areas["office_en"]["frame"]
    set_style("FIELD_office_en", sizes["office_en"], leading_14(sizes["office_en"]))
    commands.append({"command": "text.areaOptions", "params": {
        "id": ids["FIELD_office_en"],
        "width": office_frame["width_pt"], "height": office_frame["height_pt"],
    }})
    move_to("FIELD_office_en", target_x=office_frame["x_pt"], target_y=office_frame["top_pt"])
    set_style("FIELD_address_zh", sizes["address_zh"], leading_14(sizes["address_zh"]))
    move_to("FIELD_address_zh", target_x=CONTENT_LEFT, target_y=back["address_zh_baseline"])
    addr_frame = areas["address_en"]["frame"]
    set_style("FIELD_address_en", sizes["address_en"], leading_14(sizes["address_en"]))
    commands.append({"command": "text.areaOptions", "params": {
        "id": ids["FIELD_address_en"],
        "width": addr_frame["width_pt"], "height": addr_frame["height_pt"],
    }})
    move_to("FIELD_address_en", target_x=addr_frame["x_pt"], target_y=addr_frame["top_pt"])

    # 6) T｜F 同一行：fax x 動態＝tel 右邊界＋gap；只有 fax 時去 pipe 並移行首
    set_style("FIELD_tel", sizes["tel"], leading_14(sizes["tel"]))
    move_to("FIELD_tel", target_x=CONTENT_LEFT, target_y=back["tel_fax_baseline"])
    set_style("FIELD_fax", sizes["fax"], leading_14(sizes["fax"]))
    fax_x = contact["fax_x_pt"] if contact.get("fax_moved") else None
    move_to("FIELD_fax", target_x=fax_x, target_y=back["tel_fax_baseline"])

    # 7) 寫入 13 個可變欄位文字（空值明確設 ""，不留孤立前綴／pipe）
    for fid, spec in FIELD_SPECS.items():
        commands.append({
            "command": "text.setText",
            "params": {"id": ids[fid], "text": values[spec["field"]]},
        })

    # 8) qualifications 混合 run（或單字體 fallback）＋重套 K80 CMYK
    qval = values["qualifications"]
    if qval:
        for c in quals_run_commands(ids["FIELD_qualifications"], qval,
                                    quals["size_pt"], quals["mode"]):
            commands.append(c)
        commands.append({"command": "paint.setFill", "params": {
            "ids": [ids["FIELD_qualifications"]],
            "color": {"c": 0, "m": 0, "y": 0, "k": 80},
        }})

    # 9) roles 單一 block mixed-run 字體（CJK Noto Bold 50 / 非CJK Roboto Bold 0）＋橙色
    rval = values["roles_zh"]
    if rval:
        for c in roles_run_commands(ids["FIELD_roles_zh"], rval, roles["size_pt"]):
            commands.append(c)
        commands.append({"command": "paint.setFill", "params": {
            "ids": [ids["FIELD_roles_zh"]],
            "color": {"c": 0, "m": 65, "y": 90, "k": 0},
        }})

    commands.append({"command": "document.inspect", "params": {"ids": [ids["FIELD_roles_zh"]]}})
    commands.append({"command": "document.preflight"})
    commands.append({"command": "document.json"})
    return commands


def validate_info_structure(info, label, master_ctx):
    errs = []
    if info.get("info", {}).get("colorMode") != "cmyk":
        errs.append("%s colorMode=%r，非 cmyk" % (label, info.get("info", {}).get("colorMode")))
    if info.get("warnings"):
        errs.append("%s warnings 非空：%r" % (label, info["warnings"]))
    artboards = info.get("artboards") or []
    if len(artboards) != 1:
        errs.append("%s artboard 數 %d ≠ 1" % (label, len(artboards)))
    else:
        r = artboards[0].get("rect") or []
        if len(r) == 4 and (abs(r[2] - 841.8897637795277) > 0.5 or abs(r[3] - 595.2755905511812) > 0.5):
            errs.append("%s artboard 尺寸不是 A4 橫向：%r" % (label, r))
    fonts = info.get("fonts") or []
    seen = set()
    for f in fonts:
        key = (f.get("family"), f.get("style"))
        if key not in ALLOWED_FONTS:
            errs.append("%s 含非品牌字體：%s %s" % (label, key[0], key[1]))
        if f.get("missing") or f.get("status") != "exact" or f.get("missingGlyphs", 0) != 0:
            errs.append(
                "%s 字體 %s %s 狀態異常（missing=%r status=%r missingGlyphs=%r）"
                % (label, key[0], key[1], f.get("missing"), f.get("status"), f.get("missingGlyphs"))
            )
        resolved = f.get("resolved") or {}
        if resolved and (resolved.get("family"), resolved.get("style")) != key:
            errs.append("%s 字體 %s %s 被替換為 %r" % (label, key[0], key[1], resolved))
        seen.add(key)
    if not REQUIRED_FONTS_V3.issubset(seen) or not seen.issubset(ALLOWED_FONTS):
        errs.append(
            "%s 字體集合不符：缺少 %s；多出 %s"
            % (label, sorted(REQUIRED_FONTS_V3 - seen), sorted(seen - ALLOWED_FONTS))
        )
    kinds = info.get("kinds") or {}
    if "Image" in kinds:
        errs.append("%s 含 Image 物件" % label)
    if kinds != master_ctx["expected_kinds"]:
        errs.append("%s 物件種類／數量與母版不同：%r vs %r" % (label, kinds, master_ctx["expected_kinds"]))
    return errs


def summarize_info(info, path):
    return {
        "file": path,
        "colorMode": info.get("info", {}).get("colorMode"),
        "units": info.get("info", {}).get("units"),
        "artboards": info.get("artboards"),
        "fonts": [
            {
                "family": f.get("family"),
                "style": f.get("style"),
                "status": f.get("status"),
                "missing": f.get("missing"),
                "missingGlyphs": f.get("missingGlyphs"),
                "runs": f.get("runs"),
                "objects": f.get("objects"),
                "resolved": f.get("resolved"),
            }
            for f in info.get("fonts") or []
        ],
        "kinds": info.get("kinds", {}),
        "warnings": info.get("warnings", []),
        "objects": info.get("info", {}).get("objects"),
    }


def _color_equals(color, expected, tol=1e-3):
    if not isinstance(color, dict):
        return False
    if color.get("model") != "cmyk":
        return False
    for ch in ("c", "m", "y", "k"):
        if abs(float(color.get(ch, -1.0)) - float(expected.get(ch, 0.0))) > tol:
            return False
    return True


def _expected_fill(field_key):
    # master_rules §2.2：職銜／辦事處名橙色 0/65/90/0；其餘文字 K80（0/0/0/80）
    if field_key in ("roles_zh", "roles_en", "office_zh", "office_en"):
        return {"c": 0.0, "m": 0.65, "y": 0.9, "k": 0.0}
    return {"c": 0.0, "m": 0.0, "y": 0.0, "k": 0.8}


def _expected_leading(key, size, roles):
    if key == "name_zh":
        return name_zh_leading(size)
    if key in ("roles_zh", "roles_en"):
        # Round 23c D-02：與 committee 一致，讀 selection 實際 leading；
        # staff n=3 ladder 9.0 不可被通用 1.4×size（9.1）覆寫。
        return roles["leading_pt"]
    return leading_14(size)


def verify_model_doc(doc, master_ctx, selection, card_id):
    errs = []
    values = selection["values"]
    sizes = selection["field_sizes"]
    name = selection["name"]
    quals = selection["qualifications"]
    roles = selection["roles"]
    contact = selection["contact"]
    areas = selection["areas"]
    back = selection["back_positions"]
    nodes = {}
    all_texts = []
    for layer in doc.get("layers", []):
        for n in walk_text_nodes(layer):
            name_ = n.get("name") or ""
            t = node_text(n)
            all_texts.append((name_, t))
            if name_.startswith("FIELD_"):
                nodes[name_] = n
    if set(nodes) != set(FIELD_SPECS):
        errs.append("%s：匯出前 document.json 的 FIELD_ 物件集合不符" % card_id)
        return errs, {}
    if any("{{" in t or "}}" in t for _, t in all_texts):
        errs.append("%s：文件中仍有未替換 placeholder {{...}}" % card_id)

    # 固定文字 STATIC_* 必須原樣保留（生成器從不寫入或改動）
    static_found = {name_: t for name_, t in all_texts if name_ in FIXED_STATIC_TEXTS}
    for name_, want_text in FIXED_STATIC_TEXTS.items():
        if name_ not in static_found:
            errs.append("%s：固定文字物件 %s 不存在" % (card_id, name_))
        elif static_found[name_] != want_text:
            errs.append(
                "%s：固定文字 %s 被改動（預期 %r，實得 %r）"
                % (card_id, name_, want_text, static_found[name_])
            )

    actual_styles = {}
    for fid, spec in FIELD_SPECS.items():
        n = nodes[fid]
        key = spec["field"]
        t = node_text(n)
        kind_obj = n.get("kind") or {}
        runs = kind_obj.get("runs") or []
        if t != values[key]:
            errs.append("%s：%s 文字不符（預期 %r，實得 %r）" % (card_id, key, values[key], t))
        exp_size = sizes[key]
        exp_lead = _expected_leading(key, exp_size, roles)

        if key == "qualifications":
            if t == "":
                actual_styles[key] = {
                    "size_pt": exp_size, "leading_pt": exp_lead, "empty": True,
                    "mode": quals["mode"],
                }
                continue
            if not runs:
                errs.append("%s：qualifications 無 run style 但文字非空" % card_id)
                continue
            q_runs = []
            for r in runs:
                rtext = r.get("text") or ""
                st = r.get("style") or {}
                font = (st.get("font_family"), st.get("font_style"))
                tracking = st.get("tracking")
                if rtext:
                    for ch in rtext:
                        if quals["mode"] == "mixed":
                            want_font = ("Noto Sans TC", "Regular") if is_cjk_char(ch) else ("Roboto", "Regular")
                            want_tr = 50.0 if is_cjk_char(ch) else 0.0
                        else:
                            if quals_contains_cjk(values[key]):
                                want_font, want_tr = ("Noto Sans TC", "Regular"), 50.0
                            else:
                                want_font, want_tr = ("Roboto", "Regular"), 0.0
                        if font != want_font:
                            errs.append(
                                "%s：qualifications run 字體 %r ≠ 預期 %r（字 %r）"
                                % (card_id, font, want_font, ch)
                            )
                            break
                        if tracking is None or abs(float(tracking) - want_tr) > 1e-6:
                            errs.append(
                                "%s：qualifications run tracking %r ≠ 預期 %s（字 %r）"
                                % (card_id, tracking, want_tr, ch)
                            )
                            break
                if abs(float(st.get("size", -1)) - exp_size) > 1e-6:
                    errs.append(
                        "%s：qualifications run 字級 %r ≠ 選定 %r"
                        % (card_id, st.get("size"), exp_size)
                    )
                fill = (st.get("fill") or {}).get("color")
                if not _color_equals(fill, _expected_fill("qualifications")):
                    errs.append("%s：qualifications run fill 不是 K80 CMYK：%r" % (card_id, fill))
                q_runs.append({
                    "text": rtext, "font": "%s %s" % font, "size": st.get("size"),
                    "tracking": tracking,
                    "fill": "%s" % (fill,),
                })
            st0 = runs[0].get("style") or {}
            if abs(float(st0.get("leading", -1)) - exp_lead) > 1e-2:
                errs.append(
                    "%s：qualifications leading %r ≠ 預期 %r"
                    % (card_id, st0.get("leading"), exp_lead)
                )
            actual_styles[key] = {
                "size_pt": exp_size, "leading_pt": exp_lead,
                "runs_mode": quals["mode"], "runs": q_runs,
            }
            continue

        if key == "roles_zh":
            if t == "":
                actual_styles[key] = {"size_pt": exp_size, "leading_pt": exp_lead, "empty": True}
                continue
            if not runs:
                errs.append("%s：roles_zh 無 run style 但文字非空" % card_id)
                continue
            rr = []
            for r in runs:
                rtext = r.get("text") or ""
                st = r.get("style") or {}
                font = (st.get("font_family"), st.get("font_style"))
                tracking = st.get("tracking")
                for ch in rtext:
                    want_font = ("Noto Sans TC", "Bold") if is_cjk_char(ch) else ("Roboto", "Bold")
                    want_tr = 50.0 if is_cjk_char(ch) else 0.0
                    if font != want_font:
                        errs.append("%s：roles_zh run 字體 %r ≠ 預期 %r（字 %r）" % (card_id, font, want_font, ch))
                        break
                    if tracking is None or abs(float(tracking) - want_tr) > 1e-6:
                        errs.append("%s：roles_zh run tracking %r ≠ 預期 %s（字 %r）" % (card_id, tracking, want_tr, ch))
                        break
                if abs(float(st.get("size", -1)) - exp_size) > 1e-6:
                    errs.append("%s：roles_zh run 字級 %r ≠ 選定 %r" % (card_id, st.get("size"), exp_size))
                fill = (st.get("fill") or {}).get("color")
                if not _color_equals(fill, _expected_fill("roles_zh")):
                    errs.append("%s：roles_zh run fill 不是橙 CMYK：%r" % (card_id, fill))
                rr.append({"text": rtext, "font": "%s %s" % font, "size": st.get("size"), "tracking": tracking})
            st0 = runs[0].get("style") or {}
            if abs(float(st0.get("leading", -1)) - exp_lead) > 1e-2:
                errs.append("%s：roles_zh leading %r ≠ 預期 %r" % (card_id, st0.get("leading"), exp_lead))
            actual_styles[key] = {"size_pt": exp_size, "leading_pt": exp_lead, "runs_mode": "mixed", "runs": rr}
            continue

        st = runs[0].get("style", {}) if runs else {}
        if t != "":
            if len(runs) != 1:
                errs.append("%s：%s 應只有 1 個 run（實得 %d）" % (card_id, key, len(runs)))
            font = (st.get("font_family"), st.get("font_style"))
            if font != spec["font"]:
                errs.append("%s：%s 字體被改動 %s → %s" % (card_id, key, spec["font"], font))
            tracking = st.get("tracking")
            if tracking is None or abs(float(tracking) - spec["tracking"]) > 1e-6:
                errs.append("%s：%s tracking 被改動 %r" % (card_id, key, tracking))
            if abs(float(st.get("size", -1)) - exp_size) > 1e-6:
                errs.append("%s：%s 字級 %r ≠ 選定 %r" % (card_id, key, st.get("size"), exp_size))
            if abs(float(st.get("leading", -1)) - exp_lead) > 1e-2:
                errs.append(
                    "%s：%s leading %r ≠ 預期 %r"
                    % (card_id, key, st.get("leading"), exp_lead)
                )
            fill = (st.get("fill") or {}).get("color")
            if not _color_equals(fill, _expected_fill(key)):
                errs.append("%s：%s fill 不是預期 CMYK：%r" % (card_id, key, fill))
            actual_styles[key] = {
                "size_pt": st.get("size"), "leading_pt": st.get("leading"),
                "font": "%s %s" % font, "tracking": tracking,
                "fill": "%s" % (fill,),
            }
        else:
            # 空值欄位（mobile／tel／fax／qualifications 等）保留物件、可無 run
            actual_styles[key] = {
                "size_pt": exp_size, "leading_pt": exp_lead, "empty": True,
            }

    # ---- 位置／面積框核對（card-local pt） ----
    def local_xy(n, fid):
        f = master_ctx["fields"][fid]
        xf = (n.get("kind") or {}).get("xf") or [1, 0, 0, 1, 0, 0]
        return float(xf[4]) - f["origin"][0], float(xf[5]) - f["origin"][1]

    expected_pos = {
        "FIELD_name_zh": (name["zh_x_pt"], name["zh_baseline_pt"]),
        "FIELD_name_en": (name["en_x_pt"], name["en_baseline_pt"]),
        "FIELD_qualifications": (CONTENT_LEFT, quals["baseline_pt"]),
        "FIELD_roles_zh": (roles["roles_zh_frame"]["x_pt"], roles["roles_zh_frame"]["top_pt"]),
        "FIELD_mobile": (CONTENT_LEFT, roles["mobile_baseline_pt"]),
        "FIELD_email": (CONTENT_LEFT, roles["email_baseline_pt"]),
        "FIELD_office_zh": (CONTENT_LEFT, back["office_zh_baseline"]),
        "FIELD_office_en": (areas["office_en"]["frame"]["x_pt"], areas["office_en"]["frame"]["top_pt"]),
        "FIELD_address_zh": (CONTENT_LEFT, back["address_zh_baseline"]),
        "FIELD_address_en": (areas["address_en"]["frame"]["x_pt"], areas["address_en"]["frame"]["top_pt"]),
        "FIELD_tel": (CONTENT_LEFT, back["tel_fax_baseline"]),
        "FIELD_fax": (contact["fax_x_pt"], back["tel_fax_baseline"]),
    }
    for fid, (ex, ey) in expected_pos.items():
        if fid == "FIELD_fax" and not contact.get("fax_text"):
            continue  # 空 fax 物件位置不影響輸出
        ax, ay = local_xy(nodes[fid], fid)
        if abs(ax - ex) > 0.02 or abs(ay - ey) > 0.02:
            errs.append(
                "%s：%s 位置不符（預期 local (%.3f, %.3f)，實得 (%.3f, %.3f)）"
                % (card_id, FIELD_SPECS[fid]["field"], ex, ey, ax, ay)
            )

    expected_frames = {
        "FIELD_roles_zh": roles["roles_zh_frame"],
        "FIELD_office_en": areas["office_en"]["frame"],
        "FIELD_address_en": areas["address_en"]["frame"],
    }
    for fid, frame in expected_frames.items():
        dims = area_frame_dims(nodes[fid])
        if not dims:
            errs.append("%s：%s 讀不到面積框" % (card_id, FIELD_SPECS[fid]["field"]))
            continue
        aw, ah = dims
        if abs(aw - frame["width_pt"]) > 0.02 or abs(ah - frame["height_pt"]) > 0.02:
            errs.append(
                "%s：%s 面積框 %.3f×%.3f ≠ 預期 %.3f×%.3f"
                % (card_id, FIELD_SPECS[fid]["field"], aw, ah,
                   frame["width_pt"], frame["height_pt"])
            )

    return errs, actual_styles


# ---------------------------------------------------------------------------
# Committee v1（Gate 2 已批）— values / probe / production / verification
# ---------------------------------------------------------------------------

COMMITTEE_POINT_RULES = [
    ("FIELD_mobile", "mobile", "Front", MOBILE_MAX_WIDTH, MOBILE_LADDER),
    ("FIELD_email", "email", "Front", EMAIL_MAX_WIDTH, EMAIL_LADDER),
    ("FIELD_office_zh", "office_zh", "Back", OFFICE_ZH_MAX_WIDTH, [7.0, 6.5, 6.0, 5.5]),
    ("FIELD_address_zh", "address_zh", "Back", ADDRESS_ZH_MAX_WIDTH, [7.0, 6.5, 6.0, 5.5]),
]


def resolve_committee_name(name_zh, explicit_title):
    """Round 10 新決定：Committee 稱謂只用明確 name_title_zh（冇就空）；
    唔再從 name_zh 尾綴自動識別／拆分。有明確 title 且姓名尾已含同一稱謂 → 去重一次。
    回傳 (name_core, title, source)；name core 不可以變空。
    """
    name = clean(name_zh)
    explicit = clean(explicit_title)
    if not explicit:
        return name, "", "none"
    if name == explicit:
        return name, "", "explicit_same_as_name"
    if name.endswith(explicit):
        core = name[:-len(explicit)].strip()
        if core:
            return core, explicit, "explicit_deduped"
        return name, "", "explicit_same_as_name"
    return name, explicit, "explicit"


def build_committee_values(row):
    card_id = clean(row.get("card_id"))
    plan_zh = normalize_single(row.get("plan_name_zh"))
    plan_en = normalize_single(row.get("plan_name_en"))
    office_zh = plan_zh if plan_zh else normalize_card_text(row.get("office_zh"), "office_zh")
    office_en = plan_en if plan_en else normalize_card_text(row.get("office_en"), "office_en")
    explicit_title = normalize_single(row.get("name_title_zh"))
    name_core, name_title, name_title_source = resolve_committee_name(
        normalize_single(row.get("name_zh")), explicit_title
    )
    mobile = normalize_single(row.get("mobile"))
    tel_raw = normalize_single(row.get("tel"))
    fax_raw = normalize_single(row.get("fax"))
    if tel_raw and fax_raw:
        tel_text = "T " + tel_raw
        fax_text = "| F " + fax_raw
        contact_mode = "tel_fax_same_line"
    elif tel_raw:
        tel_text = "T " + tel_raw
        fax_text = ""
        contact_mode = "tel_only"
    elif fax_raw:
        tel_text = ""
        fax_text = "F " + fax_raw
        contact_mode = "fax_only_no_pipe"
    else:
        tel_text = ""
        fax_text = ""
        contact_mode = "both_empty"
    def _lines(val):
        return normalize_multiline(val, "roles_zh")
    zh_lines = _lines(row.get("roles_zh"))
    en_lines = _lines(row.get("roles_en"))
    legacy_separate = False
    if zh_lines and en_lines:
        if len(zh_lines) != len(en_lines):
            raise GenerationError("%s：roles_zh 與 roles_en 行數不一致（%d／%d）" % (card_id, len(zh_lines), len(en_lines)))
        if len(zh_lines) + len(en_lines) <= 4:
            block_lines = zh_lines + en_lines
            legacy_separate = True
        else:
            block_lines = [(z + " " + e).strip() for z, e in zip(zh_lines, en_lines)]
    else:
        block_lines = zh_lines or en_lines
    _row_rc = int(clean(row.get("role_count")) or len(block_lines))
    role_count = _row_rc
    if len(block_lines) != role_count:
        if not block_lines:
            # 空 roles（preview-lenient 用）不是資料錯誤；probe 會以 0 行處理
            role_count = 0
        elif legacy_separate and _row_rc == len(zh_lines):
            role_count = len(block_lines)
        else:
            raise GenerationError("%s：roles 行數 %d ≠ role_count %d" % (card_id, len(block_lines), role_count))
    roles_block = "\n".join(block_lines)
    values = {
        "name_zh": name_core,
        "name_title_zh": name_title,
        "name_en": normalize_single(row.get("name_en")),
        "qualifications": normalize_single(row.get("qualifications")),
        "roles_zh": roles_block,
        "mobile": ("M " + mobile) if mobile else "",
        "email": "E " + normalize_single(row.get("email")),
        "office_zh": office_zh,
        "office_en": office_en,
        "address_zh": normalize_card_text(row.get("address_zh"), "address_zh"),
        "address_en": normalize_card_text(row.get("address_en"), "address_en"),
        "tel": tel_text,
        "fax": fax_text,
    }
    meta = {
        "qr_url": clean(row.get("qr_url")),
        "plan_name_zh_applied": bool(plan_zh),
        "plan_name_en_applied": bool(plan_en),
        "office_zh_source": "plan_name_zh" if plan_zh else "office_zh",
        "office_en_source": "plan_name_en" if plan_en else "office_en",
        "tel_raw": tel_raw,
        "fax_raw": fax_raw,
        "contact_mode": contact_mode,
        "name_zh_core": name_core,
        "name_title_zh": name_title,
        "name_title_zh_input": explicit_title,
        "name_title_source": name_title_source,
        "name_zh_raw": normalize_single(row.get("name_zh")),
        "role_count": role_count,
        "role_lines": block_lines,
    }
    return values, meta


def probe_committee_name(cli, master_ctx, values, card_id):
    ids = master_ctx["ids"]
    zh_id = ids["FIELD_name_zh"]
    title_id = ids["FIELD_name_title_zh"]
    en_id = ids["FIELD_name_en"]
    has_title = bool(values["name_title_zh"])
    cmds = [
        {"command": "text.setText", "params": {"id": zh_id, "text": values["name_zh"]}},
        {"command": "text.setText", "params": {"id": title_id, "text": values["name_title_zh"]}},
        {"command": "text.setText", "params": {"id": en_id, "text": values["name_en"]}},
    ]
    labels = ["name_text_zh", "name_text_title", "name_text_en"]
    for zs, es in COMMITTEE_NAME_SIZE_LADDER:
        cmds.append({"command": "text.setStyle", "params": {"id": zh_id, "size": zs, "leading": name_zh_leading(zs)}})
        labels.append("name_style_zh:%s" % zs)
        cmds.append({"command": "text.setStyle", "params": {"id": title_id, "size": es, "leading": leading_14(es)}})
        labels.append("name_style_title:%s" % zs)
        cmds.append({"command": "text.setStyle", "params": {"id": en_id, "size": es, "leading": leading_14(es)}})
        labels.append("name_style_en:%s" % zs)
        cmds.append({"command": "document.inspect", "params": {"ids": [zh_id, title_id, en_id]}})
        labels.append("name_inspect:%s:%s" % (zs, es))
    results = run_probe(cli, master_ctx, card_id, cmds, labels)
    widths = {}
    for res, lab in zip(results, labels):
        if not lab.startswith("name_inspect:"):
            continue
        _, zs, es = lab.split(":")
        ws = parse_inspect_widths(res)
        if str(zh_id) not in ws or str(en_id) not in ws:
            raise GenerationError("%s：量度唔到 Committee 姓名寬度（%s／%s）" % (card_id, zs, es))
        w_title = ws.get(str(title_id), 0.0)
        if has_title and str(title_id) not in ws:
            raise GenerationError("%s：量度唔到中文稱謂寬度（%spt）" % (card_id, es))
        widths[(float(zs), float(es))] = {
            "zh": ws[str(zh_id)],
            "title": w_title if has_title else 0.0,
            "en": ws[str(en_id)],
        }

    sl_cands = []
    tl_cands = []
    for zs, es in COMMITTEE_NAME_SIZE_LADDER:
        w = widths[(zs, es)]
        title_gap = COMMITTEE_NAME_TITLE_GAP_FACTOR * zs
        # Round 18：有稱謂時 title→en gap 不變（3.60）；無稱謂時跟員工版 gap = 0.277×中文字級
        en_gap = COMMITTEE_NAME_EN_GAP_WITH_TITLE if has_title else (NAME_GAP_FACTOR * zs)
        total = w["zh"] + ((title_gap + w["title"]) if has_title else 0.0) + en_gap + w["en"]
        fits = total <= COMMITTEE_CONTENT_WIDTH + 1e-6
        sl_cands.append({
            "layout": "same_line", "zh_size_pt": zs, "title_size_pt": es, "en_size_pt": es,
            "zh_width_pt": r3(w["zh"]), "title_width_pt": r3(w["title"]), "en_width_pt": r3(w["en"]),
            "title_gap_pt": r3(title_gap), "en_gap_pt": r3(en_gap),
            "combined_width_pt": r3(total), "limit_pt": COMMITTEE_CONTENT_WIDTH, "fits": fits,
            "w_zh": w["zh"], "w_title": w["title"], "w_en": w["en"],
        })
        line1 = w["zh"] + ((title_gap + w["title"]) if has_title else 0.0)
        line2 = w["en"]
        fits2 = line1 <= COMMITTEE_CONTENT_WIDTH + 1e-6 and line2 <= COMMITTEE_CONTENT_WIDTH + 1e-6
        tl_cands.append({
            "layout": "two_line_fallback", "zh_size_pt": zs, "title_size_pt": es, "en_size_pt": es,
            "zh_width_pt": r3(w["zh"]), "title_width_pt": r3(w["title"]), "en_width_pt": r3(w["en"]),
            "title_gap_pt": r3(title_gap), "line1_width_pt": r3(line1), "line2_width_pt": r3(line2),
            "combined_width_pt": r3(max(line1, line2)), "limit_pt": COMMITTEE_CONTENT_WIDTH, "fits": fits2,
            "w_zh": w["zh"], "w_title": w["title"], "w_en": w["en"],
        })
    candidates = sl_cands + tl_cands
    # 同一字級：同一行優先，失敗才 en 轉第二行；全部字級都失敗才繼續縮字
    chosen = None
    for i in range(len(COMMITTEE_NAME_SIZE_LADDER)):
        if sl_cands[i]["fits"]:
            chosen = sl_cands[i]
            break
        if tl_cands[i]["fits"]:
            chosen = tl_cands[i]
            break
    if chosen is None:
        raise GenerationError(
            "%s：name_zh／name_en 姓名（連稱謂）於 %.1fpt 仍超寬（上限 %spt）"
            % (card_id, COMMITTEE_NAME_SIZE_LADDER[-1][1], COMMITTEE_CONTENT_WIDTH),
            ["姓名候選：" + json.dumps(candidates, ensure_ascii=False)],
        )

    zs = float(chosen["zh_size_pt"])
    es = float(chosen["en_size_pt"])
    title_gap = COMMITTEE_NAME_TITLE_GAP_FACTOR * zs
    en_gap = COMMITTEE_NAME_EN_GAP_WITH_TITLE if has_title else (NAME_GAP_FACTOR * zs)
    zh_x = COMMITTEE_CONTENT_LEFT
    title_x = zh_x + chosen["w_zh"] + title_gap
    if chosen["layout"] == "same_line":
        en_x = (title_x + chosen["w_title"] + en_gap) if has_title else (zh_x + chosen["w_zh"] + en_gap)
        en_baseline = COMMITTEE_NAME_BASELINE
    else:
        en_x = COMMITTEE_CONTENT_LEFT
        en_baseline = COMMITTEE_NAME_EN_TWO_LINE_BASELINE
    return {
        "layout": chosen["layout"],
        "zh_size_pt": zs,
        "title_size_pt": es,
        "en_size_pt": es,
        "zh_width_pt": r3(chosen["w_zh"]),
        "title_width_pt": r3(chosen["w_title"]),
        "en_width_pt": r3(chosen["w_en"]),
        "title_gap_pt": r3(title_gap),
        "gap_pt": r3(en_gap),
        "combined_width_pt": chosen["combined_width_pt"],
        "limit_pt": COMMITTEE_CONTENT_WIDTH,
        "zh_x_pt": r3(zh_x),
        "title_x_pt": r3(title_x),
        "en_x_pt": r3(en_x),
        "zh_baseline_pt": COMMITTEE_NAME_BASELINE,
        "title_baseline_pt": COMMITTEE_NAME_TITLE_BASELINE,
        "en_baseline_pt": en_baseline,
        "candidates": candidates,
        "exception": chosen["layout"] != "same_line",
        "exception_note": (
            "同一行（含稱謂／英文名）超 %spt，英文名轉第二行" % COMMITTEE_CONTENT_WIDTH
            if chosen["layout"] != "same_line" else None
        ),
    }


def _probe_committee_quals_mode(cli, master_ctx, card_id, value, mode, text_size_mode="auto"):
    qid = master_ctx["ids"]["FIELD_qualifications"]
    ladder = probe_sizes("qualifications", COMMITTEE_QUALIFICATIONS_LADDER, text_size_mode)
    cmds = [{"command": "text.setText", "params": {"id": qid, "text": value}}]
    labels = ["quals_text"]
    for s in ladder:
        cmds.append({"command": "text.setStyle", "params": {
            "id": qid, "size": s, "leading": leading_14(s),
        }})
        labels.append("quals_style:%s" % s)
        for c in quals_run_commands(qid, value, s, mode):
            cmds.append(c)
            labels.append("quals_run:%s" % s)
        cmds.append({"command": "document.inspect", "params": {"ids": [qid]}})
        labels.append("quals_inspect:%s" % s)
    results = run_probe(cli, master_ctx, card_id, cmds, labels)
    widths = {}
    for res, lab in zip(results, labels):
        if lab.startswith("quals_inspect:"):
            s = float(lab.split(":")[1])
            ws = parse_inspect_widths(res)
            if str(qid) not in ws:
                raise GenerationError("%s：量度唔到 qualifications 寬度（%spt）" % (card_id, s))
            widths[s] = ws[str(qid)]
    candidates = []
    chosen = None
    for s in ladder:
        if s not in widths:
            raise GenerationError("%s：qualifications 量度缺少 %spt" % (card_id, s))
        fits = widths[s] <= COMMITTEE_QUALIFICATIONS_MAX_WIDTH + 1e-6
        candidates.append({
            "size_pt": s, "leading_pt": leading_14(s),
            "width_pt": r3(widths[s]), "limit_pt": COMMITTEE_QUALIFICATIONS_MAX_WIDTH, "fits": fits,
        })
        if fits and chosen is None:
            chosen = s
    return candidates, widths, chosen


def probe_committee_qualifications(cli, master_ctx, values, card_id, name_layout, text_size_mode="auto"):
    value = values["qualifications"]
    baseline = (
        COMMITTEE_QUALIFICATIONS_BASELINE_NAME_TWO_LINE
        if name_layout == "two_line_fallback" else COMMITTEE_QUALIFICATIONS_BASELINE
    )
    if not value:
        return {
            "size_pt": 6.0, "leading_pt": leading_14(6.0),
            "width_pt": 0.0, "limit_pt": COMMITTEE_QUALIFICATIONS_MAX_WIDTH,
            "mode": "empty", "fallback": False, "runs": [],
            "candidates": [], "empty": True, "baseline_pt": r3(baseline),
        }
    mode = "mixed"
    try:
        candidates, widths, chosen = _probe_committee_quals_mode(
            cli, master_ctx, card_id, value, "mixed", text_size_mode)
    except GenerationError as e:
        msg = "%s %s" % (getattr(e, "message", ""), " ".join(str(x) for x in getattr(e, "details", [])))
        if "setRangeStyle" not in msg and "range" not in msg.lower():
            raise
        mode = "single_font_fallback"
        candidates, widths, chosen = _probe_committee_quals_mode(
            cli, master_ctx, card_id, value, "single_font_fallback", text_size_mode
        )
    if chosen is None:
        raise GenerationError(
            "%s：qualifications 於 5.0pt 仍超寬（上限 %spt）" % (card_id, COMMITTEE_QUALIFICATIONS_MAX_WIDTH),
            ["qualifications 候選：" + json.dumps(candidates, ensure_ascii=False), "值：%r" % value],
        )
    return {
        "size_pt": chosen,
        "leading_pt": leading_14(chosen),
        "width_pt": r3(widths[chosen]),
        "limit_pt": COMMITTEE_QUALIFICATIONS_MAX_WIDTH,
        "mode": mode,
        "fallback": mode != "mixed",
        "runs": quals_runs_summary(value, mode),
        "candidates": candidates,
        "empty": False,
        "baseline_pt": r3(baseline),
        "exception_note": (
            "setRangeStyle 混合 run 不可用，整欄改用單一字體 fallback"
            if mode != "mixed" else None
        ),
    }


def probe_committee_points(cli, master_ctx, values, card_id, text_size_mode="auto"):
    ids = master_ctx["ids"]
    cmds = []
    labels = []

    def add(cmd, label):
        cmds.append(cmd)
        labels.append(label)

    for fid, key, _layer, _limit, sizes in COMMITTEE_POINT_RULES:
        val = values[key]
        if not val:
            continue
        lines = val.split("\n") if key in MULTILINE_TEXT_FIELDS else [val]
        cand_sizes = probe_sizes(key, sizes, text_size_mode)
        for li, line in enumerate(lines):
            add({"command": "text.setText", "params": {"id": ids[fid], "text": line}},
                "cpoint_text:%s:%d" % (fid, li))
            for s in cand_sizes:
                add({"command": "text.setStyle", "params": {
                    "id": ids[fid], "size": s, "leading": leading_14(s),
                }}, "cpoint_style:%s:%d:%s" % (fid, li, s))
                add({"command": "document.inspect", "params": {"ids": [ids[fid]]}},
                    "cpoint_inspect:%s:%d:%s" % (fid, li, s))
    results = run_probe(cli, master_ctx, card_id, cmds, labels) if cmds else []
    widths = {}
    for res, lab in zip(results, labels):
        if lab.startswith("cpoint_inspect:"):
            _, fid, li, s = lab.split(":")
            ws = parse_inspect_widths(res)
            if str(ids[fid]) not in ws:
                raise GenerationError("%s：量度唔到 %s 寬度（%spt）" % (card_id, fid, s))
            widths[(fid, int(li), float(s))] = ws[str(ids[fid])]
    selected_sizes = {}
    field_shrink = {}
    errors = []
    details = []
    for fid, key, _layer, limit, sizes in COMMITTEE_POINT_RULES:
        base = sizes[0]
        cur_val = values[key]
        if not cur_val:
            selected_sizes[key] = base
            field_shrink[key] = {
                "base_pt": base, "selected_pt": base, "shrunk": False,
                "mode": "point", "limit_pt": limit, "measured_width_pt": 0.0, "empty": True,
            }
            continue
        cur_lines = (cur_val.split("\n") if key in MULTILINE_TEXT_FIELDS else [cur_val])
        cand = []
        chosen = None
        for s in sizes:
            line_ws = []
            for li in range(len(cur_lines)):
                w = widths.get((fid, li, s))
                if w is None:
                    raise GenerationError("%s：量度唔到 %s 於 %spt 的寬度" % (card_id, key, s))
                line_ws.append(w)
            w_max = max(line_ws) if line_ws else 0.0
            fits = w_max <= limit + 1e-6
            cand.append({
                "size_pt": s, "width_pt": r3(w_max), "fits": fits,
                "line_widths_pt": [r3(x) for x in line_ws],
            })
            if fits and chosen is None:
                chosen = s
        if chosen is None:
            worst_li = max(
                range(len(cur_lines)),
                key=lambda i: widths.get((fid, i, sizes[-1]), 0.0),
            )
            errors.append(
                "%s：%s 第 %d 行太長，在 %spt 仍超寬（量得 %.3fpt > 上限 %spt），內容：%r"
                % (card_id, key, worst_li + 1, sizes[-1],
                   widths.get((fid, worst_li, sizes[-1]), 0.0), limit,
                   cur_lines[worst_li])
            )
            details.append("%s 候選：" % key + json.dumps(cand, ensure_ascii=False))
            chosen = sizes[-1]
        selected_sizes[key] = chosen
        chosen_ws = [widths.get((fid, li, chosen), 0.0) for li in range(len(cur_lines))]
        field_shrink[key] = {
            "base_pt": base, "selected_pt": chosen,
            "shrunk": chosen != base,
            "mode": "point", "limit_pt": limit,
            "measured_width_pt": r3(max(chosen_ws) if chosen_ws else 0.0),
            "line_widths_pt": [r3(x) for x in chosen_ws],
            "candidates": cand,
        }
    if errors:
        raise GenerationError("；".join(errors), details)
    return {"selected_sizes": selected_sizes, "field_shrink": field_shrink, "widths": widths}


def _committee_roles_metrics(size, n, first_baseline):
    """Round 19：committee 單一 roles block（FIELD_roles_zh）面積框、contact 基線與 fit 條件。
    職銜保留委員版自己一套（Round 23 收窄：x 18.825／w 217.512；B0 46.50、ladder 5.5→4.5 不變）；
    contact 恢復 R16／Kwan 底部錨定：M = max(94.57, last + 8.0)、E = M + 10.62 ≤ 112.866
    （email 底留淨空到 QR top 114.575）；x = 18.825。"""
    lead = leading_14(size)
    h = round(n * lead, 2)
    top = first_baseline - COMMITTEE_ROLES_ZH_ASCENT_FACTOR * size
    last = first_baseline + (n - 1) * lead if n > 0 else first_baseline
    if n > 0:
        mobile_y = max(COMMITTEE_MOBILE_BASELINE, last + COMMITTEE_ROLES_GAP_MIN)
    else:
        mobile_y = COMMITTEE_MOBILE_BASELINE
    gap = mobile_y - last
    gap_ok = gap >= COMMITTEE_ROLES_GAP_MIN - 1e-9
    email_y = mobile_y + COMMITTEE_MOBILE_EMAIL_GAP
    contact_ok = email_y <= COMMITTEE_ROLES_EMAIL_MAX_BASELINE + 1e-9
    frame = {
        "x_pt": r3(COMMITTEE_ROLES_LEFT),
        "top_pt": r3(top),
        "width_pt": COMMITTEE_ROLES_WIDTH,
        "height_pt": h,
    }
    return {
        "layout": "full_width_lines",
        "size_pt": size,
        "leading_pt": lead,
        "area_height_pt": h,
        "line_count": n,
        "first_baseline_pt": r3(first_baseline),
        "last_baseline_pt": r3(last),
        "roles_zh_frame": frame,
        "gap_pt": r3(gap),
        "gap_ok": bool(gap_ok),
        "mobile_baseline_pt": r3(mobile_y),
        "email_baseline_pt": r3(email_y),
        "contact_ok": bool(contact_ok),
    }


def probe_committee_roles(cli, master_ctx, values, meta, role_count, first_baseline, card_id):
    """Round 16：committee 職銜單一 roles block（FIELD_roles_zh）逐行原文直出；
    mixed-run 字體；字級 5.5→5.0→4.5；仍超即報錯。"""
    ids = master_ctx["ids"]
    zh_id = ids["FIELD_roles_zh"]
    cmds = []
    labels = []

    def add(cmd, label):
        cmds.append(cmd)
        labels.append(label)

    for s in COMMITTEE_ROLES_SIZES:
        lead = leading_14(s)
        n_eff = max(1, role_count)
        h = round(n_eff * lead, 2)
        add({"command": "text.setStyle", "params": {
            "id": zh_id, "size": s, "leading": lead,
        }}, "roles_style:%s" % s)
        add({"command": "text.areaOptions", "params": {
            "id": zh_id, "width": COMMITTEE_ROLES_WIDTH, "height": h,
        }}, "roles_area:%s" % s)
        add({"command": "text.setText", "params": {
            "id": zh_id, "text": values["roles_zh"],
        }}, "roles_text0:%s" % s)
        for c in roles_run_commands(zh_id, values["roles_zh"], s):
            add(c, "roles_run:%s" % s)
        add({"command": "document.inspect", "params": {"ids": [zh_id]}},
            "roles_inspect:%s" % s)

    results = run_probe(cli, master_ctx, card_id, cmds, labels)
    overflows = {}
    for res, lab in zip(results, labels):
        if lab.startswith("roles_inspect:"):
            _, s = lab.split(":")
            nodes = (res or {}).get("nodes") or []
            ov = any(bool(n.get("overflow")) for n in nodes if str(n.get("id")) == str(zh_id))
            overflows[float(s)] = [str(zh_id)] if ov else []

    candidates = []
    chosen = None
    for s in COMMITTEE_ROLES_SIZES:
        ov = overflows.get(s)
        if ov is None:
            raise GenerationError("%s：量度唔到 committee 職銜 overflow（single block %spt）" % (card_id, s))
        m = _committee_roles_metrics(s, role_count, first_baseline)
        m["roles_zh_overflow"] = ov
        m["area_fits"] = not ov
        m["fits"] = bool(m["area_fits"] and m["contact_ok"])
        candidates.append(m)
        if m["fits"] and chosen is None:
            chosen = m

    if chosen is None:
        lines = values["roles_zh"].split("\n") if values["roles_zh"] else []
        details = [
            "roles（%d 行）：" % len(lines),
        ] + ["  %d. %s" % (i + 1, ln) for i, ln in enumerate(lines)] + [
            "single-block 候選：" + json.dumps(candidates, ensure_ascii=False),
        ]
        raise GenerationError(
            "%s：職銜在 single-block 排列 4.5pt 仍唔 fit（role_count=%d）；不得截斷或再縮字"
            % (card_id, role_count),
            details,
        )

    return {
        "layout": chosen["layout"],
        "size_pt": chosen["size_pt"],
        "leading_pt": chosen["leading_pt"],
        "area_height_pt": chosen["area_height_pt"],
        "role_count": role_count,
        "first_baseline_pt": chosen["first_baseline_pt"],
        "roles_zh_frame": chosen["roles_zh_frame"],
        "last_baseline_pt": chosen["last_baseline_pt"],
        "mobile_baseline_pt": chosen["mobile_baseline_pt"],
        "email_baseline_pt": chosen["email_baseline_pt"],
        "candidates": candidates,
        "exception": chosen["size_pt"] != COMMITTEE_ROLES_SIZES[0],
    }


def probe_committee_card(cli, master_ctx, row, values, meta, text_size_mode="auto"):
    card_id = clean(row.get("card_id"))
    _rb = [ln for ln in (values.get("roles_zh") or "").split("\n") if ln.strip()]
    role_count = len(_rb) if _rb else int(clean(row.get("role_count")) or 0)
    exceptions = []
    name = probe_committee_name(cli, master_ctx, values, card_id)
    if name["layout"] != "same_line":
        exceptions.append({
            "type": "name_two_line_fallback",
            "detail": name.get("exception_note") or "英文名轉第二行",
            "zh_size_pt": name["zh_size_pt"], "title_size_pt": name["title_size_pt"],
            "en_size_pt": name["en_size_pt"],
        })
    quals = probe_committee_qualifications(cli, master_ctx, values, card_id, name["layout"], text_size_mode)
    if quals["fallback"]:
        exceptions.append({
            "type": "qualifications_single_font_fallback",
            "detail": quals.get("exception_note") or "",
            "size_pt": quals["size_pt"],
        })
    first_baseline = COMMITTEE_ROLES_FIRST_BASELINE
    has_quals = not quals["empty"]
    if has_quals:
        first_baseline += COMMITTEE_ROLES_QUAL_SHIFT
    if name["layout"] == "two_line_fallback":
        first_baseline += COMMITTEE_ROLES_NAME_TWO_LINE_SHIFT
    if has_quals and name["layout"] == "two_line_fallback":
        # Round 18 Layout 定案：both quals+name2 用 max(..., qual_baseline+10.0)=64.690
        first_baseline = max(first_baseline, quals["baseline_pt"] + 10.0)
    roles = probe_committee_roles(cli, master_ctx, values, meta, role_count, first_baseline, card_id)
    if roles["exception"]:
        exceptions.append({
            "type": "roles_size_shrunk",
            "detail": "職銜字級由 5.5pt 縮至 %spt（5.5→5.0→4.5）" % roles["size_pt"],
            "size_pt": roles["size_pt"],
        })
    points = probe_committee_points(cli, master_ctx, values, card_id, text_size_mode)
    tel_fax = probe_tel_fax(cli, master_ctx, values, meta, card_id, left=CONTENT_LEFT, text_size_mode=text_size_mode)
    areas = probe_areas(
        cli, master_ctx, values, card_id, left=CONTENT_LEFT,
        area_tops={"FIELD_office_en": COMMITTEE_OFFICE_EN_TOP,
                   "FIELD_address_en": COMMITTEE_ADDRESS_EN_TOP},
        text_size_mode=text_size_mode,
    )
    selected_sizes = {
        "name_zh": name["zh_size_pt"],
        "name_en": name["en_size_pt"],
        "name_title_zh": name["title_size_pt"],
        "qualifications": quals["size_pt"],
        "roles_zh": roles["size_pt"],
    }
    selected_sizes.update(points["selected_sizes"])
    selected_sizes.update(tel_fax["selected_sizes"])
    selected_sizes.update(areas["selected_sizes"])

    # Round 27：按實際行數計背面動態位置（同員工版；四欄全 2 行 @7pt 時＝v4 原位）。
    back_positions = compute_back_positions(values, selected_sizes, areas["areas"])
    areas["areas"]["office_en"]["frame"]["top_pt"] = back_positions["office_en_top"]
    areas["areas"]["address_en"]["frame"]["top_pt"] = back_positions["address_en_top"]
    tel_fax["contact"]["tel_fax_baseline_pt"] = back_positions["tel_fax_baseline"]

    field_shrink = {
        "name_zh": {
            "base_pt": 13.0, "selected_pt": name["zh_size_pt"],
            "shrunk": name["zh_size_pt"] != 13.0, "mode": "point",
            "limit_pt": COMMITTEE_CONTENT_WIDTH, "measured_width_pt": name["zh_width_pt"],
            "layout": name["layout"], "gap_pt": name["gap_pt"],
            "combined_width_pt": name["combined_width_pt"], "candidates": name["candidates"],
            "title_size_pt": name["title_size_pt"], "title_width_pt": name["title_width_pt"],
        },
        "name_en": {
            "base_pt": 10.0, "selected_pt": name["en_size_pt"],
            "shrunk": name["en_size_pt"] != 10.0, "mode": "point",
            "limit_pt": COMMITTEE_CONTENT_WIDTH, "measured_width_pt": name["en_width_pt"],
            "layout": name["layout"], "gap_pt": name["gap_pt"],
            "combined_width_pt": name["combined_width_pt"], "candidates": name["candidates"],
        },
        "qualifications": {
            "base_pt": 6.0, "selected_pt": quals["size_pt"],
            "shrunk": quals["size_pt"] != 6.0, "mode": "point",
            "limit_pt": COMMITTEE_QUALIFICATIONS_MAX_WIDTH, "measured_width_pt": quals["width_pt"],
            "runs_mode": quals["mode"], "fallback": quals["fallback"],
            "candidates": quals["candidates"],
        },
    }
    cands = roles["candidates"]
    frame = roles["roles_zh_frame"]
    field_shrink["roles_zh"] = {
        "base_pt": 5.5, "selected_pt": roles["size_pt"],
        "shrunk": roles["size_pt"] != 5.5, "mode": "area",
        "layout": roles["layout"],
        "limit_pt": frame["width_pt"],
        "area_width_pt": frame["width_pt"],
        "area_height_pt": roles["area_height_pt"],
        "leading_pt": roles["leading_pt"],
        "overflow_at_sizes_pt": [
            c["size_pt"] for c in cands if c.get("roles_zh_overflow")
        ],
        "candidates": cands,
    }
    field_shrink.update(points["field_shrink"])
    field_shrink.update(tel_fax["field_shrink"])
    field_shrink.update(areas["field_shrink"])
    missing_shrink = [k for k in FIELD_KEYS if k not in field_shrink]
    if missing_shrink:
        raise GenerationError("%s：field_shrink 缺少欄位：%s" % (card_id, ", ".join(missing_shrink)))
    layout = {
        "card_type": "committee",
        "name": name,
        "qualifications": quals,
        "roles": roles,
        "contact": tel_fax["contact"],
        "areas": areas["areas"],
        "back_positions": back_positions,
        "field_sizes": selected_sizes,
        "exceptions": exceptions,
        "name_zh_core": meta["name_zh_core"],
        "name_title_zh": meta["name_title_zh"],
        "roles_detail": {
            "size_pt": roles["size_pt"],
            "leading_pt": roles["leading_pt"],
            "first_baseline_pt": roles["first_baseline_pt"],
            "last_baseline_pt": roles["last_baseline_pt"],
            "layout": roles["layout"],
            "lines": meta["role_lines"][:role_count],
            "roles_zh_frame": roles["roles_zh_frame"],
            "mobile_baseline_pt": roles["mobile_baseline_pt"],
            "email_baseline_pt": roles["email_baseline_pt"],
            "candidates": roles["candidates"],
        },
    }
    return {
        "card_type": "committee",
        "name": name,
        "qualifications": quals,
        "roles": roles,
        "contact": tel_fax["contact"],
        "areas": areas["areas"],
        "back_positions": back_positions,
        "field_sizes": selected_sizes,
        "field_shrink": field_shrink,
        "exceptions": exceptions,
        "layout": layout,
        "values": values,
        "meta": meta,
        "limiting_fields": limiting_from_shrink(field_shrink),
    }


def build_committee_commands(master_ctx, selection):
    ids = master_ctx["ids"]
    fields = master_ctx["fields"]
    specs = master_ctx["specs"]
    sizes = selection["field_sizes"]
    values = selection["values"]
    name = selection["name"]
    quals = selection["qualifications"]
    roles = selection["roles"]
    contact = selection["contact"]
    areas = selection["areas"]
    back = selection["back_positions"]
    commands = []

    def set_style(fid, size, leading):
        commands.append({"command": "text.setStyle", "params": {
            "id": ids[fid], "size": size, "leading": leading,
        }})

    def move_to(fid, target_x=None, target_y=None):
        f = fields[fid]
        dx = 0.0 if target_x is None else float(target_x) - f["master_x_pt"]
        dy = 0.0 if target_y is None else float(target_y) - f["master_y_pt"]
        if abs(dx) < 1e-9:
            dx = 0.0
        if abs(dy) < 1e-9:
            dy = 0.0
        if dx != 0.0 or dy != 0.0:
            commands.append({"command": "object.move", "params": {"ids": [ids[fid]], "dx": dx, "dy": dy}})

    # 1) name (zh + optional title zh + en)
    set_style("FIELD_name_zh", name["zh_size_pt"], name_zh_leading(name["zh_size_pt"]))
    set_style("FIELD_name_title_zh", name["title_size_pt"], leading_14(name["title_size_pt"]))
    set_style("FIELD_name_en", name["en_size_pt"], leading_14(name["en_size_pt"]))
    move_to("FIELD_name_zh", target_x=name["zh_x_pt"], target_y=name["zh_baseline_pt"])
    move_to("FIELD_name_title_zh", target_x=name["title_x_pt"], target_y=name["title_baseline_pt"])
    move_to("FIELD_name_en", target_x=name["en_x_pt"], target_y=name["en_baseline_pt"])

    # 2) qualifications
    set_style("FIELD_qualifications", quals["size_pt"], leading_14(quals["size_pt"]))
    move_to("FIELD_qualifications", target_x=COMMITTEE_CONTENT_LEFT, target_y=quals["baseline_pt"])

    # 3) roles（Round 16）：單一 roles block（FIELD_roles_zh）
    _rf = roles["roles_zh_frame"]
    set_style("FIELD_roles_zh", roles["size_pt"], roles["leading_pt"])
    commands.append({"command": "text.areaOptions", "params": {
        "id": ids["FIELD_roles_zh"], "width": _rf["width_pt"], "height": _rf["height_pt"],
    }})
    move_to("FIELD_roles_zh", target_x=_rf["x_pt"], target_y=_rf["top_pt"])

    # 4) mobile / email (front)
    for fid, key, baseline in (
        ("FIELD_mobile", "mobile", roles["mobile_baseline_pt"]),
        ("FIELD_email", "email", roles["email_baseline_pt"]),
    ):
        set_style(fid, sizes[key], leading_14(sizes[key]))
        move_to(fid, target_x=COMMITTEE_CONTENT_LEFT, target_y=baseline)

    # 5) back: office / address / tel-fax（沿用 v3 x=CONTENT_LEFT 18.825；
    #    Round 12：委員版卡背統一用員工版排版，address_zh／address_en／tel／fax 與 staff 相同 y）
    set_style("FIELD_office_zh", sizes["office_zh"], leading_14(sizes["office_zh"]))
    move_to("FIELD_office_zh", target_x=CONTENT_LEFT, target_y=back["office_zh_baseline"])
    office_frame = areas["office_en"]["frame"]
    set_style("FIELD_office_en", sizes["office_en"], leading_14(sizes["office_en"]))
    commands.append({"command": "text.areaOptions", "params": {
        "id": ids["FIELD_office_en"], "width": office_frame["width_pt"], "height": office_frame["height_pt"],
    }})
    move_to("FIELD_office_en", target_x=office_frame["x_pt"], target_y=office_frame["top_pt"])
    set_style("FIELD_address_zh", sizes["address_zh"], leading_14(sizes["address_zh"]))
    move_to("FIELD_address_zh", target_x=CONTENT_LEFT, target_y=back["address_zh_baseline"])
    addr_frame = areas["address_en"]["frame"]
    set_style("FIELD_address_en", sizes["address_en"], leading_14(sizes["address_en"]))
    commands.append({"command": "text.areaOptions", "params": {
        "id": ids["FIELD_address_en"], "width": addr_frame["width_pt"], "height": addr_frame["height_pt"],
    }})
    move_to("FIELD_address_en", target_x=addr_frame["x_pt"], target_y=addr_frame["top_pt"])
    set_style("FIELD_tel", sizes["tel"], leading_14(sizes["tel"]))
    move_to("FIELD_tel", target_x=CONTENT_LEFT, target_y=back["tel_fax_baseline"])
    set_style("FIELD_fax", sizes["fax"], leading_14(sizes["fax"]))
    fax_x = contact["fax_x_pt"] if contact.get("fax_moved") else None
    move_to("FIELD_fax", target_x=fax_x, target_y=back["tel_fax_baseline"])

    # 6) write all 28 variable texts
    for fid, spec in COMMITTEE_FIELD_SPECS.items():
        commands.append({"command": "text.setText", "params": {"id": ids[fid], "text": values[spec["field"]]}})

    # 7) qualifications mixed runs + K80
    qval = values["qualifications"]
    if qval:
        for c in quals_run_commands(ids["FIELD_qualifications"], qval, quals["size_pt"], quals["mode"]):
            commands.append(c)
        commands.append({"command": "paint.setFill", "params": {
            "ids": [ids["FIELD_qualifications"]],
            "color": {"c": 0, "m": 0, "y": 0, "k": 80},
        }})

    # 8) roles 單一 block mixed-run 字體（CJK Noto Bold 50 / 非CJK Roboto Bold 0）＋橙色
    rval = values["roles_zh"]
    if rval:
        for c in roles_run_commands(ids["FIELD_roles_zh"], rval, roles["size_pt"]):
            commands.append(c)
        commands.append({"command": "paint.setFill", "params": {
            "ids": [ids["FIELD_roles_zh"]],
            "color": {"c": 0, "m": 65, "y": 90, "k": 0},
        }})

    commands.append({"command": "document.inspect", "params": {"ids": [ids["FIELD_roles_zh"]]}})
    commands.append({"command": "document.preflight"})
    commands.append({"command": "document.json"})
    return commands


def verify_committee_doc(doc, master_ctx, selection, card_id):
    errs = []
    values = selection["values"]
    sizes = selection["field_sizes"]
    name = selection["name"]
    quals = selection["qualifications"]
    roles = selection["roles"]
    contact = selection["contact"]
    areas = selection["areas"]
    back = selection["back_positions"]
    specs = master_ctx["specs"]
    nodes = {}
    all_texts = []
    for layer in doc.get("layers", []):
        for n in walk_text_nodes(layer):
            name_ = n.get("name") or ""
            t = node_text(n)
            all_texts.append((name_, t))
            if name_.startswith("FIELD_"):
                nodes[name_] = n
    if set(nodes) != set(COMMITTEE_FIELD_SPECS):
        errs.append("%s：匯出前 document.json 的 FIELD_ 物件集合不符" % card_id)
        return errs, {}
    if any("{{" in t or "}}" in t for _, t in all_texts):
        errs.append("%s：文件中仍有未替換 placeholder {{...}}" % card_id)
    static_found = {name_: t for name_, t in all_texts if name_ in FIXED_STATIC_TEXTS}
    for name_, want_text in FIXED_STATIC_TEXTS.items():
        if name_ not in static_found:
            errs.append("%s：固定文字物件 %s 不存在" % (card_id, name_))
        elif static_found[name_] != want_text:
            errs.append("%s：固定文字 %s 被改動（預期 %r，實得 %r）" % (card_id, name_, want_text, static_found[name_]))

    def expected_fill(fid, key):
        if key in ("roles_zh", "roles_en") or fid in ("FIELD_office_zh", "FIELD_office_en"):
            return {"c": 0.0, "m": 0.65, "y": 0.9, "k": 0.0}
        return {"c": 0.0, "m": 0.0, "y": 0.0, "k": 0.8}

    def expected_size(fid, key):
        if fid == "FIELD_name_zh":
            return name["zh_size_pt"]
        if fid == "FIELD_name_title_zh":
            return name["title_size_pt"]
        if fid == "FIELD_name_en":
            return name["en_size_pt"]
        return sizes[key]

    def expected_leading(fid, key, exp_size):
        if fid == "FIELD_name_zh":
            return name_zh_leading(exp_size)
        if key in ("roles_zh", "roles_en"):
            return roles["leading_pt"]
        return leading_14(exp_size)

    actual_styles = {}
    for fid, spec in COMMITTEE_FIELD_SPECS.items():
        key = spec["field"]
        n = nodes[fid]
        t = node_text(n)
        kind_obj = n.get("kind") or {}
        runs = kind_obj.get("runs") or []
        if t != values[key]:
            errs.append("%s：%s 文字不符（預期 %r，實得 %r）" % (card_id, key, values[key], t))
        exp_size = expected_size(fid, key)
        exp_lead = expected_leading(fid, key, exp_size)
        if key == "qualifications":
            if t == "":
                actual_styles[key] = {"size_pt": exp_size, "leading_pt": exp_lead, "empty": True, "mode": quals["mode"]}
                continue
            if not runs:
                errs.append("%s：qualifications 無 run style 但文字非空" % card_id)
                continue
            q_runs = []
            for r in runs:
                rtext = r.get("text") or ""
                st = r.get("style") or {}
                font = (st.get("font_family"), st.get("font_style"))
                tracking = st.get("tracking")
                if rtext:
                    for ch in rtext:
                        if quals["mode"] == "mixed":
                            want_font = ("Noto Sans TC", "Regular") if is_cjk_char(ch) else ("Roboto", "Regular")
                            want_tr = 50.0 if is_cjk_char(ch) else 0.0
                        else:
                            if quals_contains_cjk(values[key]):
                                want_font, want_tr = ("Noto Sans TC", "Regular"), 50.0
                            else:
                                want_font, want_tr = ("Roboto", "Regular"), 0.0
                        if font != want_font:
                            errs.append("%s：qualifications run 字體 %r ≠ 預期 %r（字 %r）" % (card_id, font, want_font, ch))
                            break
                        if tracking is None or abs(float(tracking) - want_tr) > 1e-6:
                            errs.append("%s：qualifications run tracking %r ≠ 預期 %s（字 %r）" % (card_id, tracking, want_tr, ch))
                            break
                if abs(float(st.get("size", -1)) - exp_size) > 1e-6:
                    errs.append("%s：qualifications run 字級 %r ≠ 選定 %r" % (card_id, st.get("size"), exp_size))
                fill = (st.get("fill") or {}).get("color")
                if not _color_equals(fill, expected_fill(fid, key)):
                    errs.append("%s：qualifications run fill 不是 K80 CMYK：%r" % (card_id, fill))
                q_runs.append({"text": rtext, "font": "%s %s" % font, "size": st.get("size"), "tracking": tracking})
            st0 = runs[0].get("style") or {}
            if abs(float(st0.get("leading", -1)) - exp_lead) > 1e-2:
                errs.append("%s：qualifications leading %r ≠ 預期 %r" % (card_id, st0.get("leading"), exp_lead))
            actual_styles[key] = {"size_pt": exp_size, "leading_pt": exp_lead, "runs_mode": quals["mode"], "runs": q_runs}
            continue
        if key == "roles_zh":
            if t == "":
                actual_styles[key] = {"size_pt": exp_size, "leading_pt": exp_lead, "empty": True}
                continue
            if not runs:
                errs.append("%s：roles_zh 無 run style 但文字非空" % card_id)
                continue
            rr = []
            for r in runs:
                rtext = r.get("text") or ""
                st = r.get("style") or {}
                font = (st.get("font_family"), st.get("font_style"))
                tracking = st.get("tracking")
                for ch in rtext:
                    want_font = ("Noto Sans TC", "Bold") if is_cjk_char(ch) else ("Roboto", "Bold")
                    want_tr = 50.0 if is_cjk_char(ch) else 0.0
                    if font != want_font:
                        errs.append("%s：roles_zh run 字體 %r ≠ 預期 %r（字 %r）" % (card_id, font, want_font, ch)); break
                    if tracking is None or abs(float(tracking) - want_tr) > 1e-6:
                        errs.append("%s：roles_zh run tracking %r ≠ 預期 %s（字 %r）" % (card_id, tracking, want_tr, ch)); break
                if abs(float(st.get("size", -1)) - exp_size) > 1e-6:
                    errs.append("%s：roles_zh run 字級 %r ≠ 選定 %r" % (card_id, st.get("size"), exp_size))
                fill = (st.get("fill") or {}).get("color")
                if not _color_equals(fill, expected_fill(fid, key)):
                    errs.append("%s：roles_zh run fill 不是橙 CMYK：%r" % (card_id, fill))
                rr.append({"text": rtext, "font": "%s %s" % font, "size": st.get("size"), "tracking": tracking})
            st0 = runs[0].get("style") or {}
            if abs(float(st0.get("leading", -1)) - exp_lead) > 1e-2:
                errs.append("%s：roles_zh leading %r ≠ 預期 %r" % (card_id, st0.get("leading"), exp_lead))
            actual_styles[key] = {"size_pt": exp_size, "leading_pt": exp_lead, "runs_mode": "mixed", "runs": rr}
            continue
        if t == "":
            actual_styles[key] = {"size_pt": exp_size, "leading_pt": exp_lead, "empty": True}
            continue
        st = runs[0].get("style", {}) if runs else {}
        if len(runs) != 1:
            errs.append("%s：%s 應只有 1 個 run（實得 %d）" % (card_id, key, len(runs)))
        font = (st.get("font_family"), st.get("font_style"))
        if font != specs[fid]["font"]:
            errs.append("%s：%s 字體被改動 %s → %s" % (card_id, key, specs[fid]["font"], font))
        tracking = st.get("tracking")
        if tracking is None or abs(float(tracking) - specs[fid]["tracking"]) > 1e-6:
            errs.append("%s：%s tracking 被改動 %r" % (card_id, key, tracking))
        if abs(float(st.get("size", -1)) - exp_size) > 1e-6:
            errs.append("%s：%s 字級 %r ≠ 選定 %r" % (card_id, key, st.get("size"), exp_size))
        if abs(float(st.get("leading", -1)) - exp_lead) > 1e-2:
            errs.append("%s：%s leading %r ≠ 預期 %r" % (card_id, key, st.get("leading"), exp_lead))
        fill = (st.get("fill") or {}).get("color")
        if not _color_equals(fill, expected_fill(fid, key)):
            errs.append("%s：%s fill 不是預期 CMYK：%r" % (card_id, key, fill))
        actual_styles[key] = {
            "size_pt": st.get("size"), "leading_pt": st.get("leading"),
            "font": "%s %s" % font, "tracking": tracking, "fill": "%s" % (fill,),
        }

    def local_xy(node, fid):
        f = master_ctx["fields"][fid]
        xf = (node.get("kind") or {}).get("xf") or [1, 0, 0, 1, 0, 0]
        return float(xf[4]) - f["origin"][0], float(xf[5]) - f["origin"][1]

    expected_pos = {
        "FIELD_name_zh": (name["zh_x_pt"], name["zh_baseline_pt"]),
        "FIELD_name_title_zh": (name["title_x_pt"], name["title_baseline_pt"]),
        "FIELD_name_en": (name["en_x_pt"], name["en_baseline_pt"]),
        "FIELD_qualifications": (COMMITTEE_CONTENT_LEFT, quals["baseline_pt"]),
        "FIELD_roles_zh": (roles["roles_zh_frame"]["x_pt"], roles["roles_zh_frame"]["top_pt"]),
        "FIELD_mobile": (COMMITTEE_CONTENT_LEFT, roles["mobile_baseline_pt"]),
        "FIELD_email": (COMMITTEE_CONTENT_LEFT, roles["email_baseline_pt"]),
        "FIELD_office_zh": (CONTENT_LEFT, back["office_zh_baseline"]),
        "FIELD_office_en": (areas["office_en"]["frame"]["x_pt"], areas["office_en"]["frame"]["top_pt"]),
        "FIELD_address_zh": (CONTENT_LEFT, back["address_zh_baseline"]),
        "FIELD_address_en": (areas["address_en"]["frame"]["x_pt"], areas["address_en"]["frame"]["top_pt"]),
        "FIELD_tel": (CONTENT_LEFT, back["tel_fax_baseline"]),
        "FIELD_fax": (contact["fax_x_pt"], back["tel_fax_baseline"]),
    }
    for fid, (ex, ey) in expected_pos.items():
        if fid == "FIELD_fax" and not contact.get("fax_text"):
            continue
        if fid in ("FIELD_name_title_zh",) and not values["name_title_zh"]:
            continue
        if fid == "FIELD_mobile" and not values["mobile"]:
            continue
        ax, ay = local_xy(nodes[fid], fid)
        if abs(ax - ex) > 0.02 or abs(ay - ey) > 0.02:
            errs.append("%s：%s 位置不符（預期 local (%.3f, %.3f)，實得 (%.3f, %.3f)）"
                        % (card_id, SPEC_FIELD_LABEL.get(fid, fid), ex, ey, ax, ay))
    expected_frames = {
        "FIELD_roles_zh": roles["roles_zh_frame"],
        "FIELD_office_en": areas["office_en"]["frame"],
        "FIELD_address_en": areas["address_en"]["frame"],
    }
    for fid, frame in expected_frames.items():
        dims = area_frame_dims(nodes[fid])
        if not dims:
            errs.append("%s：%s 讀不到面積框" % (card_id, fid))
            continue
        aw, ah = dims
        if abs(aw - frame["width_pt"]) > 0.02 or abs(ah - frame["height_pt"]) > 0.02:
            errs.append("%s：%s 面積框 %.3f×%.3f ≠ 預期 %.3f×%.3f"
                        % (card_id, fid, aw, ah, frame["width_pt"], frame["height_pt"]))
    return errs, actual_styles


SPEC_FIELD_LABEL = {fid: spec["field"] for fid, spec in COMMITTEE_FIELD_SPECS.items()}


def generate_card(cli, master_ctx, row, selection, staging_dir, out_dir, final_base_rel, png_width, card_type="staff"):
    card_id = clean(row.get("card_id"))
    commands = (
        build_committee_commands(master_ctx, selection)
        if card_type == "committee"
        else build_production_commands(master_ctx, selection)
    )

    rel_vc = final_base_rel + ".vectorcraft"
    rel_pdf = final_base_rel + ".pdf"
    rel_png = final_base_rel + ".png"
    st_vc = os.path.join(staging_dir, rel_vc)
    st_pdf = os.path.join(staging_dir, rel_pdf)
    st_png = os.path.join(staging_dir, rel_png)
    for p in (st_vc, st_pdf, st_png):
        os.makedirs(os.path.dirname(p), exist_ok=True)

    objs = cli.run(
        master_ctx["path"],
        commands,
        exports=[st_vc, st_pdf, st_png],
        png_width=png_width,
    )
    results, export_steps, open_steps = split_run_output(objs, commands)
    if open_steps:
        ow = open_steps[0].get("result", {}).get("warnings")
        if ow:
            raise VerificationError("%s：開啟母版時有 warnings：%r" % (card_id, ow))

    labels = ["cmd:%d" % i for i in range(len(commands))]
    warns = any_warning(results, labels)
    if warns:
        raise VerificationError("%s：正式 run 有字型／樣式警告" % card_id, warns)

    preflight = results[-2]
    doc_result = results[-1]

    # 檢查所有 setText／setStyle 無 overflow
    # 註：roles 單一 block 用 mixed-run；setText 當刻 base font 量度可能短暫 overflow，
    #      最終以 roles run 之後的 document.inspect 為準（見下）。
    roles_id = master_ctx["ids"].get("FIELD_roles_zh")
    text_overflows = []
    for cmd, res in zip(commands, results):
        if cmd["command"] in ("text.setText", "text.setStyle"):
            ov = overflow_ids(res)
            if ov:
                if cmd["command"] == "text.setText" and roles_id is not None and str(cmd["params"].get("id")) == str(roles_id):
                    continue
                text_overflows.append({"command": cmd["command"], "id": cmd["params"].get("id"), "overflow": ov})
    if text_overflows:
        raise VerificationError("%s：正式注入後仍有 text overflow：%r" % (card_id, text_overflows))
    if roles_id is not None:
        for cmd, res in zip(commands, results):
            if cmd["command"] == "document.inspect" and cmd["params"].get("ids") == [roles_id]:
                nodes = (res or {}).get("nodes") or []
                if any(bool(n.get("overflow")) for n in nodes if str(n.get("id")) == str(roles_id)):
                    raise VerificationError("%s：roles 單一 block 於 mixed-run 後仍 overflow" % card_id)

    # preflight
    pf_checks = preflight.get("checks") if isinstance(preflight, dict) else None
    pf_findings = preflight.get("findings") if isinstance(preflight, dict) else None
    if not isinstance(preflight, dict) or any(c.get("status") != "passed" for c in (pf_checks or [])) or pf_findings:
        raise VerificationError(
            "%s：document.preflight 未通過" % card_id,
            ["checks=%r" % (pf_checks,), "findings=%r" % (pf_findings,)],
        )

    # 匯出結果
    if len(export_steps) != 3:
        raise VerificationError("%s：預期 3 個匯出步驟，實得 %d" % (card_id, len(export_steps)))
    exp_by_fmt = {}
    for e in export_steps:
        r = e.get("result") or {}
        fmt = r.get("format")
        if r.get("warnings"):
            raise VerificationError("%s：匯出 %s 有 warnings：%r" % (card_id, fmt, r["warnings"]))
        exp_by_fmt[fmt] = r
    for fmt in ("vectorcraft", "pdf", "png"):
        if fmt not in exp_by_fmt:
            raise VerificationError("%s：缺少 %s 匯出" % (card_id, fmt))
        if not os.path.isfile({"vectorcraft": st_vc, "pdf": st_pdf, "png": st_png}[fmt]):
            raise VerificationError("%s：%s 匯出檔案不存在" % (card_id, fmt))

    # 注入後 model 檢查
    if card_type == "committee":
        model_errs, actual_styles = verify_committee_doc(doc_result, master_ctx, selection, card_id)
    else:
        model_errs, actual_styles = verify_model_doc(doc_result, master_ctx, selection, card_id)
    if model_errs:
        raise VerificationError("%s：注入內容／樣式驗證失敗" % card_id, model_errs)

    # vectorcraft-cli info 檢查：.vectorcraft 與 .pdf
    info_vc = cli.info(st_vc)
    info_pdf = cli.info(st_pdf)
    info_png = cli.info(st_png)
    verrs = []
    verrs += validate_info_structure(info_vc, "vectorcraft", master_ctx)
    verrs += validate_info_structure(info_pdf, "PDF", master_ctx)
    if info_png.get("warnings"):
        verrs.append("PNG warnings 非空：%r" % info_png["warnings"])
    png_w, png_h = png_dimensions(st_png)
    if png_w != int(png_width):
        verrs.append("PNG 寬度 %d ≠ 指定 %d" % (png_w, int(png_width)))
    if verrs:
        raise VerificationError("%s：匯出後自動檢查失敗" % card_id, verrs)

    final_vc = os.path.join(out_dir, rel_vc)
    final_pdf = os.path.join(out_dir, rel_pdf)
    final_png = os.path.join(out_dir, rel_png)

    outputs = {
        "vectorcraft": {
            "path": final_vc, "bytes": os.path.getsize(st_vc), "sha256": sha256_file(st_vc),
        },
        "pdf": {
            "path": final_pdf, "bytes": os.path.getsize(st_pdf), "sha256": sha256_file(st_pdf),
        },
        "png": {
            "path": final_png, "bytes": os.path.getsize(st_png), "sha256": sha256_file(st_png),
            "width_px": png_w, "height_px": png_h,
        },
    }
    verification = {
        "vectorcraft_cli_info": {
            "vectorcraft": summarize_info(info_vc, final_vc),
            "pdf": summarize_info(info_pdf, final_pdf),
            "png": {
                "file": final_png,
                "width_px": png_w,
                "height_px": png_h,
                "colorMode": info_png.get("info", {}).get("colorMode"),
                "warnings": info_png.get("warnings", []),
            },
        },
        "preflight": {
            "checks": pf_checks,
            "findings": pf_findings,
            "outputWarnings": preflight.get("outputWarnings", []),
        },
        "actual_field_styles": actual_styles,
        "layout": {
            "card_type": card_type,
            "name_layout": selection["name"]["layout"],
            "name_sizes_pt": {
                "zh": selection["name"]["zh_size_pt"],
                "en": selection["name"]["en_size_pt"],
                **({"title": selection["name"].get("title_size_pt")} if card_type == "committee" else {}),
            },
            "qualifications_mode": selection["qualifications"]["mode"],
            "roles_layout": selection["roles"]["layout"],
            "roles_size_pt": selection["roles"]["size_pt"],
            "contact_mode": selection["contact"]["mode"],
            "positions_checked": True,
            "area_frames_checked": True,
        },
        "checks": {
            "color_mode_cmyk": True,
            "fonts_brand_only_exact": True,
            "warnings_empty": True,
            "preflight_passed": True,
            "no_text_overflow": True,
            "placeholders_fully_replaced": True,
            "fonts_and_styles_preserved": True,
            "fixed_static_texts_unchanged": True,
            "a4_artboard_unchanged": True,
            **({
                "committee_brand_fonts_only": True,
                "committee_name_title_split_rules": True,
                "committee_roles_full_width_lines": True,
                "committee_roles_size_fallback": True,
                "committee_back_layout_unified": True,
                "committee_positions_and_frames": True,
            } if card_type == "committee" else {
                "v3_dynamic_name_layout": True,
                "v3_roles_full_width_lines": True,
                "v3_tel_fax_same_line": True,
                "v3_qualifications_runs": True,
                "v3_positions_and_frames": True,
            }),
        },
    }
    staged = {
        rel_vc: (st_vc, final_vc),
        rel_pdf: (st_pdf, final_pdf),
        rel_png: (st_png, final_png),
    }
    return outputs, verification, staged


# ---------------------------------------------------------------------------
# Manifest 輸出
# ---------------------------------------------------------------------------

def card_manifest_base(row, selection, source_path):
    card_id = clean(row.get("card_id"))
    field_shrink = selection["field_shrink"]
    roles = selection["roles"]
    is_committee = selection.get("card_type") == "committee"
    shrunk_fields = [k for k in FIELD_KEYS if field_shrink.get(k, {}).get("shrunk")]
    values = selection["values"]
    line_text_keys = list(FIELD_KEYS)
    if "name_title_zh" in values:
        line_text_keys.append("name_title_zh")
    line_texts = {}
    for key in line_text_keys:
        text = values.get(key) or ""
        line_texts[key] = text.split("\n") if text else []
    return {
        "card_id": card_id,
        "card_type": "committee" if is_committee else "staff",
        "limiting_fields": selection.get("limiting_fields") or [],
        "line_texts": line_texts,
        "name_zh": clean(row.get("name_zh")),
        "name_title_zh": selection["meta"].get("name_title_zh", ""),
        "name_title_source": selection["meta"].get("name_title_source", "none"),
        "name_en": clean(row.get("name_en")),
        **({
            "name_zh_core": selection["meta"].get("name_zh_core", ""),
            "name_title_size_pt": selection["name"].get("title_size_pt"),
        } if is_committee else {}),
        "source_csv": {
            "path": source_path,
            "row": row.get("__csv_row__"),
            "line_end_in_file": row.get("__csv_line_end__"),
        },
        "role_count": len([ln for ln in (selection["values"].get("roles_zh") or "").split("\n") if ln.strip()]) or int(clean(row.get("role_count"))),
        "name_layout": selection["name"]["layout"],
        "name_exception": bool(selection["name"].get("exception")),
        "roles_layout": selection["roles"]["layout"],
        "roles_exception": bool(selection["roles"].get("exception")),
        "qualifications_mode": selection["qualifications"]["mode"],
        "contact_mode": selection["contact"]["mode"],
        "roles": {
            "layout": roles["layout"],
            "size_pt": roles["size_pt"],
            "leading_pt": roles["leading_pt"],
            "area_height_pt": roles["area_height_pt"],
            "candidates": roles["candidates"],
            **({
                "committee_lines": selection["meta"].get("role_lines", []),
                "committee_roles_zh_frame": roles.get("roles_zh_frame"),
                "committee_mobile_baseline_pt": roles.get("mobile_baseline_pt"),
                "committee_email_baseline_pt": roles.get("email_baseline_pt"),
            } if is_committee else {}),
        },
        "layout": selection["layout"],
        "exceptions": selection["exceptions"],
        "field_shrink": field_shrink,
        "fields_shrunk": shrunk_fields,
        "overflow_check": {
            "roles_passed": any(
                c.get("fits") and c.get("size_pt") == roles["size_pt"]
                for c in roles["candidates"]
            ),
            "roles_chosen_size_pt": roles["size_pt"],
            "roles_layout": roles["layout"],
            "name_layout": selection["name"]["layout"],
            "area_candidates": {k: v.get("candidates") for k, v in selection["areas"].items()},
            "text_set_overflow": [],
        },
        "qr_url": selection["meta"]["qr_url"],
        "qr_mode": "master_default" if not selection["meta"]["qr_url"] else "unsupported",
        "plan_name": {
            "zh_applied": selection["meta"]["plan_name_zh_applied"],
            "en_applied": selection["meta"]["plan_name_en_applied"],
            "office_zh_source": selection["meta"]["office_zh_source"],
            "office_en_source": selection["meta"]["office_en_source"],
        },
    }


def write_manifest(out_dir, manifest, mode):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        f.write("\n")
    csv_path = os.path.join(out_dir, "manifest.csv")
    cols = [
        "card_id", "name_zh", "name_en", "role_count", "roles_pt",
        "fields_shrunk", "status", "warnings", "vectorcraft", "pdf", "png",
        "generated_at",
    ]
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for c in manifest["cards"]:
            outs = c.get("outputs") or {}
            w.writerow({
                "card_id": c.get("card_id"),
                "name_zh": c.get("name_zh"),
                "name_en": c.get("name_en"),
                "role_count": c.get("role_count"),
                "roles_pt": (c.get("roles") or {}).get("size_pt"),
                "fields_shrunk": ";".join(c.get("fields_shrunk") or []),
                "status": c.get("status"),
                "warnings": "; ".join(c.get("warnings") or []),
                "vectorcraft": (outs.get("vectorcraft") or {}).get("path", ""),
                "pdf": (outs.get("pdf") or {}).get("path", ""),
                "png": (outs.get("png") or {}).get("path", ""),
                "generated_at": c.get("generated_at", ""),
            })
    return csv_path


def write_dryrun_report(out_dir, manifest):
    lines = []
    lines.append("# S3 Dry-run 報告（%s）" % manifest["generated_at"])
    lines.append("")
    lines.append("- 輸入：`%s`" % manifest["input_csv"])
    lines.append("- 母版：`%s`" % manifest["master"])
    lines.append("- 模式：dry-run（只校驗＋縮字／fallback 運算，不輸出卡片檔案）")
    lines.append("- 總數：%d；成功：%d；錯誤：%d"
                 % (manifest["summary"]["total"], manifest["summary"]["ok"], manifest["summary"]["errors"]))
    lines.append("")
    dist = manifest["summary"]["roles_size_distribution"]
    lines.append("職銜字級分佈：" + "、".join("%spt × %d" % (k, v) for k, v in dist.items()))
    lines.append("")
    lines.append("| card_id | 中文姓名 | 姓名佈局 | 職銜佈局 | 職銜行數 | 職銜字級 | 縮字欄位 | 狀態 |")
    lines.append("|---|---|---|---|---:|---:|---|---|")
    for c in manifest["cards"]:
        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
            c.get("card_id"),
            c.get("name_zh", ""),
            c.get("name_layout", ""),
            c.get("roles_layout", ""),
            c.get("role_count", ""),
            (c.get("roles") or {}).get("size_pt", ""),
            "、".join(c.get("fields_shrunk") or []) or "—",
            c.get("status", ""),
        ))
    lines.append("")
    if manifest["summary"]["errors"]:
        lines.append("## 錯誤")
        lines.append("")
        for c in manifest["cards"]:
            for e in c.get("errors") or []:
                lines.append("- %s：%s" % (c.get("card_id"), e.get("message") if isinstance(e, dict) else e))
        lines.append("")
    lines.append("## 職銜字級備註")
    lines.append("")
    for c in manifest["cards"]:
        r = c.get("roles") or {}
        cand = r.get("candidates") or []
        tried = "；".join("%spt→%s" % (x["size_pt"], "fit" if x["fits"] else "overflow") for x in cand)
        lines.append("- %s（%d 行）：選 %spt；%s" % (
            c.get("card_id"), c.get("role_count", 0), r.get("size_pt"), tried))
    lines.append("")
    lines.append("## Fallback／Exception 記錄")
    lines.append("")
    for c in manifest["cards"]:
        excs = c.get("exceptions") or []
        if not excs:
            lines.append("- %s：無 fallback exception（name_layout=%s；roles_layout=%s）"
                         % (c.get("card_id"), c.get("name_layout"), c.get("roles_layout")))
        else:
            for e in excs:
                lines.append("- %s：%s — %s" % (
                    c.get("card_id"), e.get("type"), e.get("detail", "")))
    lines.append("")
    with open(os.path.join(out_dir, "dryrun_report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))


def commit_staged(staging_dir, out_dir, pending):
    """把 staging 內全部檔案一次過提交到最終目錄（all-or-nothing transaction）。

    提交前先把已存在的同名舊檔移入 staging 內備份；任何一步失敗即 rollback：
    移除已放入的新檔、還原舊檔備份、刪除新建的空目錄，最終目錄保持原狀。
    """
    if not pending:
        return
    backup_dir = os.path.join(staging_dir, ".backup")
    os.makedirs(backup_dir, exist_ok=True)
    done = []          # (final_path, backup_path or None)
    created_dirs = []  # newly created directories, in creation order
    try:
        for i, (st_path, final_path) in enumerate(pending):
            if not os.path.isfile(st_path):
                raise OSError("staging 檔案不存在：%s" % st_path)
            parent = os.path.dirname(final_path)
            if not os.path.isdir(parent):
                missing = []
                p = parent
                while p and not os.path.isdir(p):
                    missing.append(p)
                    nxt = os.path.dirname(p)
                    if nxt == p:
                        break
                    p = nxt
                os.makedirs(parent, exist_ok=True)
                created_dirs.extend(reversed(missing))

            backup_path = None
            if os.path.isfile(final_path):
                backup_path = os.path.join(backup_dir, "%04d_%s" % (i, os.path.basename(final_path)))
                os.replace(final_path, backup_path)
            try:
                os.replace(st_path, final_path)
            except Exception:
                # 這一步失敗：若已把舊檔移走，先還原它
                if backup_path and os.path.isfile(backup_path) and not os.path.exists(final_path):
                    try:
                        os.replace(backup_path, final_path)
                    except Exception:
                        pass
                raise
            done.append((final_path, backup_path))
    except Exception as e:
        # 反向 rollback 已完成的所有替換
        for final_path, backup_path in reversed(done):
            try:
                if os.path.exists(final_path):
                    os.remove(final_path)
                if backup_path and os.path.isfile(backup_path):
                    os.replace(backup_path, final_path)
            except Exception:
                pass
        # 移除本次新建、現在為空的目錄（由最深層開始）
        for d in reversed(created_dirs):
            try:
                os.rmdir(d)
            except OSError:
                pass
        raise GenerationError(
            "提交輸出至最終目錄失敗，已 rollback；最終目錄保持原狀",
            ["%s: %s" % (type(e).__name__, e)],
        )


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def parse_args(argv):
    ap = argparse.ArgumentParser(
        description="SideBySide 名卡生成器：CSV → 唯一母版 → .vectorcraft / PDF / PNG / manifest（只在本機執行）"
    )
    ap.add_argument("--input", default=DEFAULT_INPUT, help="輸入 CSV（UTF-8，v2/v3 schema 26 個必要欄；website／org_name_zh／org_name_en 如有會忽略）")
    ap.add_argument("--out", required=True, help="輸出目錄")
    ap.add_argument("--ids", default="", help="只處理指定 card_id，逗號分隔，例：2027-C01,2027-C03,2027-C13（省略＝全部）")
    ap.add_argument("--dry-run", action="store_true", help="只校驗及縮字運算，不輸出卡片檔；寫 manifest／dryrun_report.md")
    ap.add_argument("--master", default=DEFAULT_MASTER, help="Staff 母版 v4 .vectorcraft（只讀）")
    ap.add_argument("--committee-master", default=None,
                    help="Committee 母版 v4 .vectorcraft（省略＝與 --master 同目錄的 namecard_master_committee.vectorcraft）")
    ap.add_argument("--preview-lenient", action="store_true",
                    help="（server 內部用）容許 required 欄位空白，產生 partial preview；不適用 export")
    ap.add_argument("--cli", default=DEFAULT_CLI, help="vectorcraft-cli.exe 路徑")
    ap.add_argument("--naming", choices=["card_id", "committee"], default="card_id",
                    help="檔名：card_id（<card_id>.pdf）或 committee（Committee/<year>/<safe-name> - <year>.pdf）")
    ap.add_argument("--png-width", type=int, default=PNG_DEFAULT_WIDTH, help="PNG 預覽寬度（px，預設 2400）")
    # Round 26：舊 --text-size-mode 保留一輪 no-op；接受任何值（含已廢除的 compact），不影響輸出。
    ap.add_argument("--text-size-mode", default="auto",
                    help="（已廢除，只為舊 client 保留 no-op；任何值都接受且不影響輸出）")
    return ap.parse_args(argv)


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    args = parse_args(argv)
    out_dir = os.path.abspath(args.out)
    input_path = os.path.abspath(args.input)
    staff_master_path = os.path.abspath(args.master)
    committee_master_path = os.path.abspath(
        args.committee_master if args.committee_master
        else os.path.join(os.path.dirname(staff_master_path), COMMITTEE_MASTER_BASENAME)
    )
    cli_path = os.path.abspath(args.cli)
    started = now_iso()

    try:
        if not os.path.isfile(cli_path):
            raise MasterError("找不到 vectorcraft-cli：%s" % cli_path)
        cli = Cli(cli_path)
        header, all_rows, ignored_fixed_cols = read_csv(input_path)
        ignored_warning = None
        if ignored_fixed_cols:
            ignored_warning = (
                "CSV 含 v2 起固定欄位（%s），已忽略（unused／fixed；卡面用母版 STATIC_* 固定文字）"
                % ", ".join(ignored_fixed_cols)
            )
            print("[info] %s" % ignored_warning)

        if args.ids.strip():
            wanted = [x.strip() for x in args.ids.replace(" ", ",").split(",") if x.strip()]
            seen = set()
            for w in wanted:
                if w in seen:
                    raise InputError("--ids 有重複：%s" % w)
                seen.add(w)
            by_id = {clean(r.get("card_id")): r for r in all_rows}
            missing = [w for w in wanted if w not in by_id]
            if missing:
                raise InputError("--ids 指定的 card_id 不存在於 CSV：%s" % ", ".join(missing))
            selected_rows = [by_id[w] for w in wanted]
        else:
            selected_rows = list(all_rows)

        # 先驗證所有選中列，有錯即停（不出任何檔）
        all_errors = []
        for row in selected_rows:
            errs = validate_card(row, all_rows, lenient_preview=args.preview_lenient)
            if errs:
                all_errors.append((clean(row.get("card_id")), errs))
        if all_errors:
            details = []
            for cid, errs in all_errors:
                for e in errs:
                    details.append("%s：%s" % (cid, e))
            raise InputError("CSV 驗證失敗，共 %d 項；未生成任何檔案" % len(details), details)

        selected_types = set()
        for row in selected_rows:
            ctype = clean(row.get("card_type")) or "staff"
            if ctype not in ("staff", "committee"):
                raise InputError(
                    "%s：未知 card_type %r（只可 staff 或 committee；fail closed，未生成任何檔案）"
                    % (clean(row.get("card_id")), row.get("card_type"))
                )
            selected_types.add(ctype)
        staff_ctx = load_master(cli, staff_master_path) if "staff" in selected_types else None
        committee_ctx = load_committee_master(cli, committee_master_path) if "committee" in selected_types else None
        primary_ctx = staff_ctx or committee_ctx
        master_path = primary_ctx["path"]
        master_ctx = primary_ctx

        # 預先計算 naming（避免碰撞）
        used_names = set()
        rel_bases = {}
        for row in selected_rows:
            cid = clean(row.get("card_id"))
            if args.naming == "card_id":
                rel_bases[cid] = cid
            else:
                year = clean(row.get("year"))
                safe = safe_filename_name(row, used_names)
                rel_bases[cid] = os.path.join("Committee", year, "%s - %s" % (safe, year))

        os.makedirs(out_dir, exist_ok=True)
        staging_dir = None
        if not args.dry_run:
            staging_dir = tempfile.mkdtemp(prefix=".staging-", dir=out_dir)

        cards = []
        error_count = 0
        roles_dist = {}
        pending_files = []  # (staging_path, final_path)：全部成功後才一次過提交
        try:
            for row in selected_rows:
                cid = clean(row.get("card_id"))
                ctype = clean(row.get("card_type")) or "staff"
                ctx = committee_ctx if ctype == "committee" else staff_ctx
                values, meta = (
                    build_committee_values(row) if ctype == "committee" else build_values(row)
                )
                card_entry = None
                try:
                    if ctype == "committee":
                        selection = probe_committee_card(
                            cli, ctx, row, values, meta, text_size_mode=args.text_size_mode)
                    else:
                        selection = probe_card(
                            cli, ctx, row, values, meta, text_size_mode=args.text_size_mode)
                    base = card_manifest_base(row, selection, input_path)
                    roles_pt = str(selection["roles"]["size_pt"])
                    roles_dist[roles_pt] = roles_dist.get(roles_pt, 0) + 1
                    if args.dry_run:
                        entry = {
                            "card_id": cid,
                            "card_type": ctype,
                            "limiting_fields": base["limiting_fields"],
                            "line_texts": base["line_texts"],
                            "name_title_zh": base.get("name_title_zh", ""),
                            "name_title_source": base.get("name_title_source", "none"),
                            **({k: base.get(k) for k in ("name_zh_core", "name_title_size_pt")}
                               if ctype == "committee" else {}),
                            "name_zh": base["name_zh"],
                            "name_en": base["name_en"],
                            "source_csv": base["source_csv"],
                            "role_count": base["role_count"],
                            "name_layout": base["name_layout"],
                            "name_exception": base["name_exception"],
                            "roles_layout": base["roles_layout"],
                            "roles_exception": base["roles_exception"],
                            "qualifications_mode": base["qualifications_mode"],
                            "contact_mode": base["contact_mode"],
                            "roles": base["roles"],
                            "layout": base["layout"],
                            "exceptions": base["exceptions"],
                            "field_shrink": base["field_shrink"],
                            "fields_shrunk": base["fields_shrunk"],
                            "overflow_check": base["overflow_check"],
                            "qr_url": base["qr_url"],
                            "qr_mode": base["qr_mode"],
                            "plan_name": base["plan_name"],
                            "status": "ok",
                            "errors": [],
                            "warnings": [ignored_warning] if ignored_warning else [],
                            "outputs": None,
                            "verification": None,
                            "generated_at": now_iso(),
                        }
                        cards.append(entry)
                        print("[dry-run] %s OK: 職銜 %spt（%s 行）；縮字：%s" % (
                            cid, selection["roles"]["size_pt"], base["role_count"],
                            ", ".join(base["fields_shrunk"]) or "無"))
                    else:
                        outputs, verification, staged = generate_card(
                            cli, ctx, row, selection, staging_dir, out_dir,
                            rel_bases[cid], args.png_width, card_type=ctype,
                        )
                        # 只留在 staging；所有卡片成功並通過檢查後才一次過提交，
                        # 任何一張失敗即清走 staging，最終目錄完全不變。
                        pending_files.extend(staged.values())
                        entry = {
                            "card_id": cid,
                            "card_type": ctype,
                            "limiting_fields": base["limiting_fields"],
                            "line_texts": base["line_texts"],
                            "name_title_zh": base.get("name_title_zh", ""),
                            "name_title_source": base.get("name_title_source", "none"),
                            **({k: base.get(k) for k in ("name_zh_core", "name_title_size_pt")}
                               if ctype == "committee" else {}),
                            "name_zh": base["name_zh"],
                            "name_en": base["name_en"],
                            "source_csv": base["source_csv"],
                            "role_count": base["role_count"],
                            "name_layout": base["name_layout"],
                            "name_exception": base["name_exception"],
                            "roles_layout": base["roles_layout"],
                            "roles_exception": base["roles_exception"],
                            "qualifications_mode": base["qualifications_mode"],
                            "contact_mode": base["contact_mode"],
                            "roles": base["roles"],
                            "layout": base["layout"],
                            "exceptions": base["exceptions"],
                            "field_shrink": base["field_shrink"],
                            "fields_shrunk": base["fields_shrunk"],
                            "overflow_check": base["overflow_check"],
                            "qr_url": base["qr_url"],
                            "qr_mode": base["qr_mode"],
                            "plan_name": base["plan_name"],
                            "status": "ok",
                            "errors": [],
                            "warnings": [ignored_warning] if ignored_warning else [],
                            "outputs": outputs,
                            "vectorcraft_cli_info": verification["vectorcraft_cli_info"],
                            "verification": verification,
                            "generated_at": now_iso(),
                        }
                        cards.append(entry)
                        print("[%s] OK（已驗證，尚未提交）: 職銜 %spt（%s 行）；縮字：%s；輸出：%s" % (
                            cid, selection["roles"]["size_pt"], base["role_count"],
                            ", ".join(base["fields_shrunk"]) or "無",
                            outputs["pdf"]["path"]))
                except GenerationError as e:
                    error_count += 1
                    err_obj = {"type": type(e).__name__, "message": e.message, "details": e.details}
                    print("[%s] ERROR: %s" % (cid, e.message), file=sys.stderr)
                    for d in e.details:
                        print("  - %s" % d, file=sys.stderr)
                    if not args.dry_run:
                        raise
                    cards.append({
                        "card_id": cid,
                        "card_type": ctype,
                        "limiting_fields": [],
                        "line_texts": {k: [] for k in FIELD_KEYS},
                        "name_zh": clean(row.get("name_zh")),
                        "name_en": clean(row.get("name_en")),
                        "source_csv": {"path": input_path, "row": row.get("__csv_row__"),
                                       "line_end_in_file": row.get("__csv_line_end__")},
                        "role_count": int(clean(row.get("role_count"))) if clean(row.get("role_count")).isdigit() else None,
                        "roles": None,
                        "layout": None,
                        "exceptions": [],
                        "field_shrink": None,
                        "fields_shrunk": [],
                        "overflow_check": None,
                        "status": "error",
                        "errors": [err_obj],
                        "warnings": [ignored_warning] if ignored_warning else [],
                        "outputs": None,
                        "verification": None,
                        "generated_at": now_iso(),
                    })
            # ---- 全部選中卡片已成功生成並通過自動檢查 ----
            summary = {
                "total": len(cards),
                "ok": sum(1 for c in cards if c.get("status") == "ok"),
                "errors": error_count,
                "limiting_fields": [
                    dict(lf, card_id=c.get("card_id"))
                    for c in cards for lf in (c.get("limiting_fields") or [])
                ],
                "roles_size_distribution": dict(sorted(roles_dist.items(), key=lambda kv: -float(kv[0]))),
            }
            manifest = {
                "generator": GENERATOR_NAME,
                "generator_version": GENERATOR_VERSION,
                "master_version": GENERATOR_MASTER_VERSION,
                "variable_fields": list(FIELD_KEYS),
                "fixed_static_fields": dict(FIXED_STATIC_TEXTS),
                "ignored_csv_columns": ignored_fixed_cols,
                "ignored_csv_columns_note": (
                    "固定文字（website／org_name_zh／org_name_en）由母版 STATIC_* 提供；"
                    "CSV 如有該 3 欄一律忽略（unused／fixed），生成器唔會寫入或改動 CSV"
                ),
                "mode": "dry-run" if args.dry_run else "generate",
                "started_at": started,
                "generated_at": now_iso(),
                "input_csv": input_path,
                "input_csv_sha256": sha256_file(input_path),
                "master": master_path,
                "master_sha256": primary_ctx["sha256"],
                "card_types": sorted(selected_types),
                "masters": {
                    "staff": (
                        {"path": staff_ctx["path"], "sha256": staff_ctx["sha256"]}
                        if staff_ctx else None
                    ),
                    "committee": (
                        {"path": committee_ctx["path"], "sha256": committee_ctx["sha256"]}
                        if committee_ctx else None
                    ),
                },
                "vectorcraft_cli": cli_path,
                "options": {
                    "ids": args.ids or "ALL",
                    "naming": args.naming,
                    "png_width": args.png_width,
                    "dry_run": bool(args.dry_run),
                },
                "summary": summary,
                "cards": cards,
            }
            if args.dry_run:
                write_manifest(out_dir, manifest, "dry-run")
                write_dryrun_report(out_dir, manifest)
            else:
                # 先把 manifest 寫入 staging，再連同全部卡片檔一次過提交到最終目錄。
                # 提交中途失敗會 rollback（見 commit_staged），舊檔／舊 manifest 不被破壞。
                write_manifest(staging_dir, manifest, "generate")
                pending_files.append((
                    os.path.join(staging_dir, "manifest.json"),
                    os.path.join(out_dir, "manifest.json"),
                ))
                pending_files.append((
                    os.path.join(staging_dir, "manifest.csv"),
                    os.path.join(out_dir, "manifest.csv"),
                ))
                commit_staged(staging_dir, out_dir, pending_files)
                print("已提交 %d 張卡片及 manifest 到 %s（all-or-nothing）" % (len(cards), out_dir))
        finally:
            if staging_dir and os.path.isdir(staging_dir):
                shutil.rmtree(staging_dir, ignore_errors=True)

        print("完成：%s，共 %d 張，成功 %d，錯誤 %d；manifest：%s"
              % (manifest["mode"], summary["total"], summary["ok"], summary["errors"],
                 os.path.join(out_dir, "manifest.json")))
        if args.dry_run and error_count:
            return 3
        return 0
    except NameCardError as e:
        print("ERROR: %s" % e.message, file=sys.stderr)
        for d in e.details:
            print("  - %s" % d, file=sys.stderr)
        return e.exit_code
    except KeyboardInterrupt:
        print("中斷", file=sys.stderr)
        return 130
    except Exception as e:
        print("ERROR: 未預期錯誤（%s）：%s" % (type(e).__name__, e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
