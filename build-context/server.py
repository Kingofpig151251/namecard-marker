#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""名卡製作工具 — SideBySide / 香港善導會
Single-page web tool: live preview (PNG from approved master v3) + one-click PDF export.
Stdlib only; uses the existing approved generator + Linux vectorcraft-cli.
"""
from __future__ import annotations

import base64
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"
GENERATOR = Path(os.environ.get("NAMECARD_GENERATOR", str(APP_DIR / "tools" / "generate_namecards.py")))
MASTER = Path(os.environ.get("NAMECARD_MASTER", str(APP_DIR / "master" / "namecard_master.vectorcraft")))
COMMITTEE_MASTER = Path(os.environ.get(
    "NAMECARD_COMMITTEE_MASTER",
    str(MASTER.parent / "namecard_master_committee.vectorcraft"),
))
CLI = Path(os.environ.get("NAMECARD_CLI", str(APP_DIR / "vendor" / "vectorcraft-cli")))
PORT = int(os.environ.get("PORT", "8080"))
HOST = os.environ.get("HOST", "0.0.0.0")
MAX_CONCURRENCY = max(1, int(os.environ.get("NAMECARD_MAX_CONCURRENCY", "2")))
AUTH = os.environ.get("NAMECARD_AUTH", "").strip()  # optional "user:password"

GEN_SEM = threading.BoundedSemaphore(MAX_CONCURRENCY)
MAX_BODY = 200_000
MAX_DRAIN = 2_000_000
GENERIC_GEN_ERROR = "未能生成名卡，請檢查資料後再試；如問題持續，請聯絡管理員。"
_FORBIDDEN_ERROR_RE = re.compile(
    r"(?i)(fallback|role_count|schema|overflow|traceback|\bERROR\b|\bmanifest\b|vectorcraft|"
    r"\d{4}-[A-Z]\d{2,}|\b\d+(?:\.\d+)?\s*pt\b)"
)

CSV_COLUMNS = [
    "card_id", "year", "card_type", "status", "quantity", "name_zh", "name_title_zh", "name_en",
    "qualifications", "name_line_raw", "roles", "roles_zh", "roles_en",
    "role_count", "unit_code", "plan_name_zh", "plan_name_en", "office_zh",
    "office_en", "address_zh", "address_en", "tel", "fax", "mobile", "email",
    "qr_url", "notes",
]

# Round 26：四長欄可手動換行（1–2 行）；職銜 1–3 行。其餘一律單行，收到換行即擋。
MULTILINE_FIELDS = {
    "roles_zh": 3,
    "office_zh": 2,
    "office_en": 2,
    "address_zh": 2,
    "address_en": 2,
}
SINGLE_LINE_FIELDS = (
    "name_zh", "name_title_zh", "name_en", "qualifications",
    "tel", "fax", "mobile", "email",
)
_ZERO_WIDTH_CONTROL_RE = re.compile(
    "[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f-\u009f"
    "\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff]"
)

DEFAULTS = {
    "office_zh": "總辦事處",
    "office_en": "Head Office",
    "address_zh": "香港灣仔軒尼詩道15號溫莎公爵社會服務大廈603室",
    "address_en": "Room 603, Duke of Windsor Social Service Building, 15 Hennessy Road, Wanchai, Hong Kong",
    "tel": "+852 2527 1322",
    "fax": "+852 2865 1089",
}

FIELD_LABELS = {
    "name_zh": "中文姓名", "name_en": "英文姓名", "qualifications": "學歷／資格",
    "roles_zh": "職銜", "roles_en": "職銜（英文）", "roles_text": "職銜", "office_zh": "辦事處（中文）",
    "office_en": "辦事處（英文）", "address_zh": "地址（中文）", "address_en": "地址（英文）",
    "tel": "電話", "fax": "傳真", "mobile": "手提電話", "email": "電郵",
}


class ValidationError(Exception):
    pass


class GenerationError(Exception):
    pass


def clean(v):
    return str(v or "").strip()


def normalize_text(v):
    """Round 26 空白正規化：Tab→1 半形、NBSP→半形、移除零寬／控制字元。"""
    s = str(v or "").replace("\r\n", "\n").replace("\r", "\n")
    s = s.replace("\t", " ").replace("\u00a0", " ")
    return _ZERO_WIDTH_CONTROL_RE.sub("", s)


def normalize_single(v):
    return normalize_text(v).strip()


def normalize_multiline(v, field):
    """回傳行清單；頭尾空行去除，段中空行保留由驗證擋。

    四長欄保留行首（ASCII 空格及 U+3000）作縮排、只 trim 行尾；
    roles 逐行 trim。U+3000 行內保留。
    """
    s = normalize_text(v)
    lines = s.split("\n")
    if field == "roles_zh":
        lines = [ln.strip() for ln in lines]
    else:
        lines = [ln.rstrip() for ln in lines]
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    return lines


def split_lines(v):
    return normalize_multiline(v, "roles_zh")


def normalize_phone(v):
    v = normalize_single(v)
    if not v:
        return ""
    digits = "".join(ch for ch in v if ch.isdigit())
    if digits.startswith("852") and len(digits) == 11:
        local = digits[3:]
        return "+852 " + local[:4] + " " + local[4:]
    if len(digits) == 8 and not v.startswith("+"):
        return "+852 " + digits[:4] + " " + digits[4:]
    return v


def build_row(fields, preview_lenient=False):
    """Turn JSON form fields into one CSV row for the approved generator.

    preview_lenient: /api/preview only — missing required fields are allowed
    (empty strings flow to the generator in --preview-lenient mode). Exports
    always call this with preview_lenient=False (strict 422).
    """
    bad_types = []
    for k, label in FIELD_LABELS.items():
        if k in fields and not isinstance(fields[k], str):
            msg = f"{label}只可輸入文字，請重新輸入。"
            if msg not in bad_types:
                bad_types.append(msg)
    if "name_title_zh" in fields and not isinstance(fields["name_title_zh"], str):
        bad_types.append("稱謂只可輸入文字，請重新輸入。")
    if bad_types:
        raise ValidationError(bad_types)
    raw_title = fields.get("name_title_zh", "")
    name_title_zh = normalize_single(raw_title)
    if len(name_title_zh) > 20:
        raise ValidationError(["稱謂最多 20 個字，請縮短。"])
    raw_card_type = fields.get("card_type", "staff")
    if raw_card_type is None:
        raw_card_type = "staff"
    if not isinstance(raw_card_type, str):
        raise ValidationError(["名卡版本不正確，請選擇「員工版」或「委員版」。"])
    card_type = clean(raw_card_type) or "staff"
    if card_type not in ("staff", "committee"):
        raise ValidationError(["名卡版本只可選擇「員工版」或「委員版」。"])
    # Round 26：不再有「細一級」；舊分頁送 compact 靜默當 auto，其他非法值 422。
    raw_size_mode = fields.get("text_size_mode", "auto")
    if raw_size_mode is None:
        raw_size_mode = "auto"
    if not isinstance(raw_size_mode, str):
        raise ValidationError(["文字大小選項不正確，請重新選擇。"])
    text_size_mode = clean(raw_size_mode) or "auto"
    if text_size_mode == "compact":
        text_size_mode = "auto"
    if text_size_mode != "auto":
        raise ValidationError(["文字大小選項不正確，請重新選擇。"])

    out = {"name_title_zh": name_title_zh}
    for k in ("name_zh", "name_en", "qualifications", "email"):
        out[k] = normalize_single(fields.get(k))
    for k in ("tel", "fax", "mobile"):
        out[k] = normalize_phone(fields.get(k))

    # Round 26：四長欄 1–2 行；保留行首縮排（ASCII 空格／U+3000），只 trim 行尾。
    open_lines = {}
    for k in ("office_zh", "office_en", "address_zh", "address_en"):
        lines = normalize_multiline(fields.get(k), k)
        open_lines[k] = lines
        out[k] = "\n".join(lines)

    # Round 16：職銜不再分中英文 — 單一「職銜」text 欄（roles_text 或 roles_zh 單欄）。
    # 向後兼容：舊 roles_zh + roles_en 兩欄 payload 仍接受，逐行 pair 合并成單一 block。
    zh = normalize_multiline(fields.get("roles_zh"), "roles_zh")
    en = normalize_multiline(fields.get("roles_en"), "roles_zh")
    roles_text_raw = fields.get("roles_text") if isinstance(fields.get("roles_text"), str) else None
    roles_text_lines = (
        normalize_multiline(roles_text_raw, "roles_zh") if roles_text_raw is not None else None
    )
    legacy_mode = False
    legacy_pair_mismatch = False
    if roles_text_raw is not None:
        lines = roles_text_lines
    elif zh and en:
        legacy_mode = True
        if len(zh) != len(en):
            legacy_pair_mismatch = True
            lines = []
        else:
            lines = [((z + " " + e).strip()) for z, e in zip(zh, en)]
    elif zh:
        lines = zh
    elif en:
        lines = en
    else:
        lines = []

    errors = []
    required = [
        ("name_zh", "中文姓名"), ("name_en", "英文姓名"),
        ("office_zh", "辦事處（中文）"), ("office_en", "辦事處（英文）"),
        ("address_zh", "地址（中文）"), ("address_en", "地址（英文）"),
        ("email", "電郵"),
    ]
    if not preview_lenient:
        for k, label in required:
            if not out[k]:
                errors.append(f"{label}為必填，請填寫。")
    if legacy_pair_mismatch:
        errors.append(f"職銜行數不符：中文職銜有 {len(zh)} 行、英文職銜有 {len(en)} 行，請調整至行數相同。")
    elif not lines:
        if not preview_lenient:
            errors.append("職銜為必填，請填寫。")
    elif len(lines) > MULTILINE_FIELDS["roles_zh"]:
        errors.append("職銜最多 3 行，請減少行數。")

    # 段中純空白行（頭尾空行已由 normalize 去掉）。
    role_sources = [zh, en] + ([roles_text_lines] if roles_text_lines is not None else [])
    role_blank = any(any(not ln for ln in src) for src in role_sources)
    if role_blank:
        if "請刪去多餘嘅空行。" not in errors:
            errors.append("請刪去多餘嘅空行。")
    for src in role_sources:
        if len(src) > MULTILINE_FIELDS["roles_zh"] and "職銜最多 3 行，請減少行數。" not in errors:
            errors.append("職銜最多 3 行，請減少行數。")

    for k, field_lines in open_lines.items():
        if any(not ln for ln in field_lines):
            if "請刪去多餘嘅空行。" not in errors:
                errors.append("請刪去多餘嘅空行。")
        if len(field_lines) > MULTILINE_FIELDS[k]:
            msg = f"{FIELD_LABELS[k]}最多 2 行，請減少行數。"
            if msg not in errors:
                errors.append(msg)

    # Round 26：單行欄見換行即擋（含稱謂，友善文案）。
    for k in SINGLE_LINE_FIELDS:
        raw = fields.get(k)
        if not isinstance(raw, str) or ("\n" not in raw and "\r" not in raw):
            continue
        if k == "name_title_zh":
            msg = "稱謂不可分行，請輸入一行文字。"
        else:
            msg = f"{FIELD_LABELS[k]}：呢一欄只可以填一行，請將內容合併成一行。"
        if msg not in errors:
            errors.append(msg)
    if errors:
        raise ValidationError(errors)

    year = time.strftime("%Y")
    card_id = f"{year}-C01"
    role_count = len(lines) if lines else (1 if preview_lenient else 0)
    roles_block = "\n".join(lines)
    if legacy_mode:
        row_roles_zh = "\n".join(zh)
        row_roles_en = "\n".join(en)
    else:
        row_roles_zh = roles_block
        row_roles_en = ""
    row = {c: "" for c in CSV_COLUMNS}
    row.update({
        "card_id": card_id,
        "year": year,
        "card_type": card_type,
        "status": "data_verified",
        "name_zh": out["name_zh"],
        "name_title_zh": out["name_title_zh"],
        "name_en": out["name_en"],
        "qualifications": out["qualifications"],
        "name_line_raw": (out["name_zh"] + " " + out["name_en"]).strip(),
        "roles": roles_block,
        "roles_zh": row_roles_zh,
        "roles_en": row_roles_en,
        "role_count": str(role_count),
        "office_zh": out["office_zh"],
        "office_en": out["office_en"],
        "address_zh": out["address_zh"],
        "address_en": out["address_en"],
        "tel": out["tel"],
        "fax": out["fax"],
        "mobile": out["mobile"],
        "email": out["email"],
        "qr_url": "",
        "notes": "",
    })
    return row, out, card_id


def _strip_error_line(line):
    s = str(line or "").replace("\x1b", "").strip()
    s = re.sub(r"(?i)^\[[^\]]+\]\s*ERROR\s*:\s*", "", s)
    s = re.sub(r"(?i)^ERROR\s*:\s*", "", s)
    s = re.sub(r"^[-•]\s*", "", s)
    s = re.sub(r"^\d{4}-[A-Za-z]\d{2,}\s*[：:]\s*", "", s)
    return s.strip()


def _friendly_error_messages(text):
    """Map one raw generator error line to user-facing Traditional Chinese."""
    t = str(text or "").strip()
    msgs = []

    def add(m):
        if m not in msgs:
            msgs.append(m)

    if not t:
        return [GENERIC_GEN_ERROR]

    # Schema length validation: "<field> 長度 N 超過 schema 上限 M"
    for m in re.finditer(r"([a-z_]+)\s+長度\s+\d+\s+超過\s+schema\s+上限\s+(\d+)", t, re.I):
        field = m.group(1).lower()
        limit = m.group(2)
        label = FIELD_LABELS.get(field)
        if field == "name_zh":
            add(f"中文姓名太長（最多 {limit} 個字），請縮短。")
        elif field == "name_title_zh":
            add(f"稱謂最多 {limit} 個字，請縮短。")
        elif field == "name_en":
            add(f"英文姓名太長（最多 {limit} 個字），請縮短。")
        elif field.startswith("roles"):
            add(f"職銜太長（最多 {limit} 個字），請縮短。")
        elif label:
            add(f"{label}太長（最多 {limit} 個字），請縮短。")
    if msgs:
        return msgs

    if re.search(r"\bname_title_zh\b", t, re.I) and "換行" in t:
        add("稱謂不可分行，請輸入一行文字。")
    # Round 26：四長欄行數上限／空白行／逐行超寬文案。
    for field in ("office_zh", "office_en", "address_zh", "address_en"):
        if re.search(r"\b" + field + r"\s+行數\s+\d+\s*超過上限", t, re.I):
            add(f"{FIELD_LABELS[field]}最多 2 行，請減少行數。")
    if re.search(
        r"\b(?:roles(?:_zh|_en)?|office_zh|office_en|address_zh|address_en)\b\s*含空白行",
        t, re.I,
    ):
        add("請刪去多餘嘅空行。")
    overflow_words = ("超寬", "overflow", "超出", "太長", "唔 fit", "不 fit")
    line_too_long_fields = set()
    for field in ("office_zh", "office_en", "address_zh", "address_en"):
        if re.search(r"\b" + field + r"\b", t, re.I) and any(k in t for k in overflow_words) and (
            "行太長" in t or re.search(r"第\s*\d+\s*行", t)
        ):
            add(f"{FIELD_LABELS[field]}有行太長，放唔落名卡；請縮短太長嘅一行。")
            line_too_long_fields.add(field)
    # Required / newline / basic format errors per known field.
    for field, label in FIELD_LABELS.items():
        if not re.search(r"(?<![a-z_])" + re.escape(field) + r"(?![a-z_])", t, re.I):
            continue
        if "必填" in t:
            add(f"{label}為必填，請填寫。")
        if "換行" in t:
            add(f"{label}不可分行，請輸入一行文字。")
        if "格式" in t and field in ("tel", "fax", "mobile"):
            add(f"{label}格式不正確，請輸入 8 位數字或 +852 XXXX XXXX，例如 +852 9876 5432。")
        elif ("格式" in t or "無效" in t) and field == "email":
            add("電郵格式不正確，請檢查（例如 name@example.org）。")

    # Roles line-count / too-many-lines / overflow.
    if re.search(r"\broles(?:_zh|_en)?\s+行數\s+\d+\s+超過上限", t, re.I):
        add("職銜最多 3 行，請減少行數。")
    elif re.search(r"\broles(?:_zh|_en)?\s+行數", t, re.I):
        add("職銜行數不符：中文職銜與英文職銜的行數必須相同（最多 3 行），請調整。")
    if ("職銜" in t and any(k in t for k in ("超寬", "overflow", "唔 fit", "不 fit", "超出"))) or (
        re.search(r"\broles_(?:zh|en)\b", t, re.I)
        and any(k in t for k in ("超寬", "overflow", "唔 fit", "太長", "超出"))
    ):
        add("職銜太長，未能放入名卡；請縮短職銜或減少行數（最多 3 行）。")

    # Field-specific overflow / too-long messages.
    if re.search(r"\bname_zh\b|中文姓名", t, re.I) and any(k in t for k in overflow_words):
        add("中文姓名太長，未能放入名卡；請縮短姓名。")
    if re.search(r"\bname_en\b|英文姓名", t, re.I) and any(k in t for k in overflow_words):
        add("英文姓名太長，未能放入名卡；請縮短姓名。")
    if re.search(r"\bqualifications\b|學歷", t, re.I) and any(k in t for k in overflow_words):
        add("學歷／資格太長，未能放入名卡；請縮短內容。")
    if re.search(r"tel\s*[／/]\s*fax", t, re.I) and any(k in t for k in overflow_words):
        add("電話／傳真太長，未能放入同一行；請縮短內容或只填其中一項。")
    if re.search(r"\bemail\b", t, re.I) and any(k in t for k in overflow_words):
        add("電郵太長，未能放入名卡；請縮短電郵地址。")
    if re.search(r"\bmobile\b", t, re.I) and any(k in t for k in overflow_words):
        add("手提電話太長，未能放入名卡；請檢查號碼。")
    for field in ("office_zh", "office_en", "address_zh", "address_en"):
        if field in line_too_long_fields:
            continue
        if re.search(r"\b" + field + r"\b", t, re.I) and any(k in t for k in overflow_words):
            add(f"{FIELD_LABELS[field]}太長，未能放入名卡；請縮短內容。")
    if re.search(r"\bqr_url\b", t, re.I):
        add("二維碼網址暫不支援，請清空二維碼網址。")

    if not msgs:
        add(GENERIC_GEN_ERROR)
    return msgs


def extract_error_messages(text):
    """Turn generator stderr into deduplicated, user-friendly error messages."""
    raw = str(text or "").replace("\x1b", "")
    lines = [ln.rstrip() for ln in raw.splitlines() if ln.strip()]
    validation_mode = any("CSV 驗證失敗" in ln for ln in lines)
    raws = []
    if validation_mode:
        for ln in lines:
            s = ln.strip()
            if re.match(r"(?i)^(?:\[[^\]]+\]\s*)?ERROR\s*:", s) and "CSV 驗證失敗" in s:
                continue
            if re.match(r"^[-•]\s*\d{4}-[A-Za-z]\d{2,}\s*[：:]", s):
                cleaned = _strip_error_line(s)
                if cleaned:
                    raws.append(cleaned)
    else:
        for ln in lines:
            if re.match(r"(?i)^\s*(?:\[[^\]]+\]\s*)?ERROR\s*:", ln):
                cleaned = _strip_error_line(ln)
                if cleaned:
                    raws.append(cleaned)

    messages = []
    for t in raws:
        for m in _friendly_error_messages(t):
            if _FORBIDDEN_ERROR_RE.search(m):
                m = GENERIC_GEN_ERROR
            if m not in messages:
                messages.append(m)
    if not messages:
        messages = [GENERIC_GEN_ERROR]
    return messages


def summarize_card(card):
    exceptions = []
    for e in (card.get("exceptions") or []):
        t = str(e.get("type") or "")
        if t == "name_two_line_fallback":
            label = "姓名：英文名轉到第二行"
        elif t == "roles_two_column_fallback":
            label = "職銜：改用左右兩欄排列"
        elif t == "qualifications_single_font_fallback":
            label = "學歷／資格：改用單一字體"
        elif t in ("roles_size_shrunk", "committee_roles_size_shrunk"):
            label = "職銜：字體已自動縮小"
        else:
            label = "版面已自動調整"
        item = {"type": t, "label": label, "detail": str(e.get("detail") or "")}
        if e.get("size_pt") is not None:
            item["size_pt"] = e.get("size_pt")
        exceptions.append(item)
    shrunk = []
    for f in (card.get("fields_shrunk") or []):
        shrunk.append(FIELD_LABELS.get(f, f))
    limiting = []
    for lf in (card.get("limiting_fields") or []):
        if not isinstance(lf, dict):
            continue
        item = {
            "field": str(lf.get("field") or ""),
            "mode": str(lf.get("mode") or ""),
            "severity": str(lf.get("severity") or "warn"),
        }
        for k in ("reason", "measured_pt", "limit_pt", "selected_pt", "line"):
            if lf.get(k) is not None:
                item[k] = lf.get(k)
        limiting.append(item)
    return {
        "name_layout": card.get("name_layout"),
        "roles_layout": card.get("roles_layout"),
        "fields_shrunk": shrunk,
        "exceptions": exceptions,
        "warnings": [],
        "limiting_fields": limiting,
    }


def run_generator(fields, want_pdf=False, want_vectorcraft=False, png_width=1400, preview_lenient=False):
    row, norm, card_id = build_row(fields, preview_lenient=preview_lenient)
    tmp = tempfile.mkdtemp(prefix="ncweb_")
    try:
        csv_path = os.path.join(tmp, "input.csv")
        with open(csv_path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
            w.writeheader()
            w.writerow(row)
        out_dir = os.path.join(tmp, "out")
        os.makedirs(out_dir, exist_ok=True)
        cmd = [
            sys.executable, str(GENERATOR),
            "--input", csv_path, "--out", out_dir,
            "--master", str(MASTER), "--committee-master", str(COMMITTEE_MASTER),
            "--cli", str(CLI),
            "--png-width", str(int(png_width)),
        ]
        if preview_lenient:
            cmd.append("--preview-lenient")
        env = os.environ.copy()
        if os.path.isdir("/root"):
            env.setdefault("HOME", "/root")
        t0 = time.time()
        with GEN_SEM:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120, env=env)
        elapsed = round(time.time() - t0, 2)
        combined = (proc.stdout or "") + "\n" + (proc.stderr or "")
        if proc.returncode != 0:
            # Keep full technical stderr/stdout in server log for debugging;
            # only user-friendly, deduplicated messages go back to the API.
            sys.stderr.write("generator failed (rc=%s):\n%s\n" % (proc.returncode, combined))
            raise GenerationError(extract_error_messages(combined))
        manifest_path = os.path.join(out_dir, "manifest.json")
        if not os.path.isfile(manifest_path):
            raise GenerationError(["未能產生名卡資料，請稍後再試。"])
        with open(manifest_path, encoding="utf-8") as f:
            manifest = json.load(f)
        cards = manifest.get("cards") or []
        if not cards:
            raise GenerationError(["未能產生名卡資料，請稍後再試。"])
        card = cards[0]
        if card.get("errors"):
            sys.stderr.write("generator card errors: %s\n" % json.dumps(card["errors"], ensure_ascii=False))
            raw_msgs = []
            for x in card["errors"]:
                if isinstance(x, dict):
                    raw_msgs.append(str(x.get("message") or ""))
                else:
                    raw_msgs.append(str(x))
            friendly = []
            for raw_msg in raw_msgs:
                for m in _friendly_error_messages(raw_msg):
                    if _FORBIDDEN_ERROR_RE.search(m):
                        m = GENERIC_GEN_ERROR
                    if m not in friendly:
                        friendly.append(m)
            raise GenerationError(friendly or [GENERIC_GEN_ERROR])
        outputs = card.get("outputs") or {}
        png_path = (outputs.get("png") or {}).get("path") or os.path.join(out_dir, card.get("card_id", card_id) + ".png")
        pdf_path = (outputs.get("pdf") or {}).get("path") or os.path.join(out_dir, card.get("card_id", card_id) + ".pdf")
        png_bytes = open(png_path, "rb").read() if os.path.isfile(png_path) else b""
        if not png_bytes:
            raise GenerationError(["未能產生名卡預覽圖，請稍後再試。"])
        pdf_bytes = None
        if want_pdf:
            pdf_bytes = open(pdf_path, "rb").read() if os.path.isfile(pdf_path) else b""
            if not pdf_bytes:
                raise GenerationError(["未能產生 PDF 檔，請稍後再試。"])
        vc_path = (outputs.get("vectorcraft") or {}).get("path") or os.path.join(out_dir, card.get("card_id", card_id) + ".vectorcraft")
        vc_bytes = None
        if want_vectorcraft:
            vc_bytes = open(vc_path, "rb").read() if os.path.isfile(vc_path) else b""
            if not vc_bytes:
                raise GenerationError(["未能產生 VectorCraft 可再編輯檔案，請稍後再試。"])
        summary = summarize_card(card)
        summary["elapsed_s"] = elapsed
        return {
            "png": png_bytes,
            "pdf": pdf_bytes,
            "vectorcraft": vc_bytes,
            "summary": summary,
            "card_id": card.get("card_id", card_id),
            "name_zh": norm.get("name_zh", ""),
            "name_en": norm.get("name_en", ""),
        }
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


class Handler(BaseHTTPRequestHandler):
    server_version = "namecard-marker/1.0"
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        sys.stderr.write("[%s] %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), fmt % args))

    def _auth_ok(self):
        if not AUTH:
            return True
        want = "Basic " + base64.b64encode(AUTH.encode("utf-8")).decode("ascii")
        return self.headers.get("Authorization", "") == want

    def _send(self, code, body, ctype, extra=None):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if getattr(self, "_force_close", False):
            self.send_header("Connection", "close")
        if extra:
            for k, v in extra.items():
                self.send_header(k, v)
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _json(self, code, obj):
        self._send(code, json.dumps(obj, ensure_ascii=False), "application/json; charset=utf-8")

    def _discard_body(self, n):
        """Read/discard a request body before replying; return True if fully drained."""
        remaining = n
        budget = MAX_DRAIN
        while remaining > 0 and budget > 0:
            want = min(remaining, budget, 65536)
            try:
                chunk = self.rfile.read(want)
            except Exception:
                return False
            if not chunk:
                return False
            remaining -= len(chunk)
            budget -= len(chunk)
        return remaining <= 0

    def _read_json(self):
        try:
            n = int(self.headers.get("Content-Length", "0") or "0")
        except ValueError:
            raise ValidationError(["提交的資料格式有誤，請重新整理頁面後再試。"])
        if n <= 0:
            raise ValidationError(["資料為空或內容過大"])
        if n > MAX_BODY:
            # Drain oversized bodies before responding 422; otherwise an HTTP/1.1
            # client may still be writing and see IncompleteRead / connection reset.
            if not self._discard_body(n):
                self.close_connection = True
                self._force_close = True
            raise ValidationError(["資料為空或內容過大"])
        raw = self.rfile.read(n)
        if len(raw) < n:
            raise ValidationError(["資料傳送不完整，請重新提交。"])
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            raise ValidationError(["提交的資料無法讀取，請重新整理頁面後再試。"])
        if not isinstance(data, dict):
            raise ValidationError(["提交的資料格式有誤，請重新整理頁面後再試。"])
        return data

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            self._json(200, {"ok": True, "service": "namecard-marker", "version": "1.0"})
            return
        if not self._auth_ok():
            self._send(401, "請先登入", "text/plain; charset=utf-8", {"WWW-Authenticate": 'Basic realm="NameCard"'})
            return
        if path in ("/", "/index.html"):
            p = STATIC_DIR / "index.html"
            if not p.is_file():
                self._send(500, "找不到頁面，請稍後再試", "text/plain; charset=utf-8")
                return
            self._send(200, p.read_bytes(), "text/html; charset=utf-8")
            return
        if path == "/api/defaults":
            self._json(200, DEFAULTS)
            return
        self._send(404, "找不到頁面", "text/plain; charset=utf-8")

    def do_POST(self):
        path = urlparse(self.path).path
        if not self._auth_ok():
            self._send(401, "請先登入", "text/plain; charset=utf-8", {"WWW-Authenticate": 'Basic realm="NameCard"'})
            return
        if path not in ("/api/preview", "/api/export", "/api/export-vectorcraft"):
            self._send(404, "找不到頁面", "text/plain; charset=utf-8")
            return
        try:
            data = self._read_json()
            if path == "/api/preview":
                res = run_generator(data, want_pdf=False, png_width=2000, preview_lenient=True)
                img = base64.b64encode(res["png"]).decode("ascii")
                self._json(200, {"ok": True, "image": "data:image/png;base64," + img, "summary": res["summary"]})
            elif path == "/api/export":
                res = run_generator(data, want_pdf=True, png_width=1000)
                self._send(200, res["pdf"], "application/pdf",
                           {"Content-Disposition": 'attachment; filename="namecard.pdf"'})
            elif path == "/api/export-vectorcraft":
                res = run_generator(data, want_vectorcraft=True, png_width=1000)
                self._send(200, res["vectorcraft"], "application/octet-stream",
                           {"Content-Disposition": 'attachment; filename="namecard.vectorcraft"'})
        except ValidationError as e:
            self._json(422, {"ok": False, "errors": list(e.args[0]) if e.args and isinstance(e.args[0], list) else [str(e)]})
        except GenerationError as e:
            self._json(422, {"ok": False, "errors": list(e.args[0]) if e.args and isinstance(e.args[0], list) else [str(e)]})
        except subprocess.TimeoutExpired:
            self._json(500, {"ok": False, "errors": ["產生名卡時間較長，請稍後再試。"]})
        except Exception as e:
            sys.stderr.write("ERROR %r\n" % (e,))
            self._json(500, {"ok": False, "errors": ["系統暫時未能處理，請稍後再試。"]})


def main():
    for p, label in ((GENERATOR, "generator"), (MASTER, "staff master"), (COMMITTEE_MASTER, "committee master"), (CLI, "vectorcraft-cli")):
        if not p.exists():
            sys.stderr.write(f"missing {label}: {p}\n")
            sys.exit(1)
    if not os.access(CLI, os.X_OK):
        try:
            os.chmod(CLI, 0o755)
        except Exception:
            pass
    if AUTH:
        sys.stderr.write("Basic auth enabled\n")
    srv = ThreadingHTTPServer((HOST, PORT), Handler)
    srv.daemon_threads = True
    sys.stderr.write(f"namecard-marker listening on {HOST}:{PORT}\n")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
