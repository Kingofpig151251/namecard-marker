# 名片製作工具 (namecard-marker)

一個自架的單張名片製作 Web 工具：填表 → 即時預覽 A4 proof → 下載 PDF / VectorCraft。

> 注意：本專案用於內部名片版面流程。`build-context/master/*.vectorcraft` 與 `build-context/fonts/` 內含組織使用的素材/字型，公開 fork 前請自行確認授權與內容是否適合公開。

現行版本：**Round 27（2026-12-30）**——在 Round 26 基礎上，辦事處及地址四個長欄改為**按實際行數動態佔位**（單行唔再預留第二行空白；兩行才推落，後面欄位及電話跟住上移）；撤銷「細一級」、四長欄 1–2 行手動換行、行首空白縮排不變；母版 **v4**、規則 **v3.11**。詳細見「現行母版／規則」一節。

> 部署狀態：線上容器現正運行 **Round 27**；Round 26（`9efaee3`）已被取代。

## 功能

- **版型選擇**：員工版（`staff`，預設）／委員版（`committee`）兩個版型；切換只改 `card_type` 與卡面排版，表單欄位值全部保留。
- **單一表單欄位**（13 個）：
  - 中文姓名（必填；不含稱謂）、稱謂（中文，選填，最多 20 字）、英文姓名（必填）；學歷／資格（選填，中英混合）。
  - **單一「職銜」textarea**（`roles_zh`）：中英混合、由用戶自行排版，每行一項、最多 3 行；不區分中文／英文職銜，**不要求中英行數相同、不自動加 `-`、不自動分左右欄**；原文 lines 直出。
  - 聯絡資料：手提電話、電郵（必填）、電話、傳真（電話欄位 `maxlength` 已與後端對齊為 14 字元，會自動整理成 `+852 XXXX XXXX` 等格式）。
  - **辦事處及地址**（四個長欄均改用多行輸入）：辦事處（中文／英文，必填）、地址（中文／英文，必填），各最多 **2 行**；需要分行時可按 Enter，**行首空白會保留作縮排**。
- **換行與空白鍵政策（Round 26；Round 27 動態佔位）**：
  - **職銜（`roles_zh`）**：每行一項、最多 **3 行**；逐行去除頭尾空白；4 行會即時提示「職銜最多 3 行，請減少行數。」。
  - **四長欄（`office_zh`、`office_en`、`address_zh`、`address_en`）**：各 **1–2 行**（手動換行加上面積欄自動折行合計，超過 2 行會回傳錯誤並阻止下載，例：「辦事處（英文）最多 2 行，請減少行數。」）。每行行尾去除空白，**首行及各行行首空白保留作縮排**；行內連續半形空格 1:1 保留、不設硬上限；Tab 與不換行空格會轉為半形空格；全形空格保留；頭尾空行自動去除，段中純空白行會提示「請刪去多餘嘅空行。」。
  - **四個長欄按實際行數動態佔位（Round 27）**：單行時後面欄位即時上移，唔會預留空白行；填兩行時才推落；`STATIC_org_name` 頁腳固定母版原位。
  - **其餘 8 個單行欄**（`name_zh`、`name_title_zh`、`name_en`、`qualifications`、`tel`、`fax`、`mobile`、`email`）：一律只准單行；貼上含換行的內容會即時攔截，提示「呢一欄只可以填一行，請將內容合併成一行。」（後端稱謂換行提示為「稱謂不可分行，請輸入一行文字。」）。
- **已撤銷「細一級」字級控制**：全卡一律沿用自動調整字級（不設「文字大小」單選按鈕）。如欄位已縮到最細字級，預覽會顯示提示：「〈欄位〉已用最細字級，請考慮縮短內容。」（提示不阻止下載）；若縮到最細仍放不下，則回傳 422 並禁用下載，不截字、不溢出。舊版瀏覽器分頁若仍送出 `text_size_mode: "compact"`，後端會靜默當作標準處理，其他非法值仍回 422。
- **重設**：一鍵還原所有欄位及預設辦事處／地址／電話。
- **稱謂顯示**：委員版以 10pt（Noto Sans TC Bold）在姓名後顯示稱謂；員工版把稱謂併入姓名以 13pt 顯示（不自動拆稱謂）。
- **即時預覽**：由對應母版即時 render（完整 A4 proof，正／背 90×54mm、CMYK；不裁切）；可縮放／拖曳。
- **下載**：
  - 「下載 PDF」：與預覽同一條 pipeline，輸出可直接交印刷的 A4 proof PDF。
  - 「下載 VectorCraft」：輸出可再編輯的 `.vectorcraft` 原始檔；按鈕含官方 app icon。
  - 下載檔名：兩版都用完整姓名 = `name_zh` + `name_title_zh`（去重）；非法檔名字元 `[\\/:*?"<>|]` 轉 `_`；例：`張復熾醫生.pdf`、`張復熾醫生.vectorcraft`。
- **表單／卡面規則**：
  - 即時 client validation；缺必填、職銜 >3 行、四長欄 >2 行或出現段中空行時顯示原因、標紅對應欄位並提示；未填齊仍可看 partial 預覽，但 export 會被擋。
  - `name_title_zh` 最長 20 字；電話／傳真／手提電話 `maxlength="14"`；`email` UI `maxlength="120"`（生成器上限 60 字元）；電郵格式檢查。
  - 自動 fallback：姓名縮字／英文名第二行；學歷混合 run；職銜 single block 縮字；聯絡動態位置；四長欄整欄同一字級（7.0→6.5→6.0→5.5）；電話／傳真同行；不截字、溢出即報錯。
  - 2 個 ⓘ tooltip（稱謂、職銜），hover／focus／tap toggle；0 layout shift。
- 錯誤訊息以友善繁體中文顯示；不會產生半成品 PDF 或下載。

## 現行母版／規則（2026-12-30，Round 27；母版 v4）

- **Round 26 更新**（依用戶指示撤銷「細一級」，改為四長欄支援手動換行與空白排版）：
  - **四長欄動態垂直流（Round 27）**：`office_zh`、`office_en`、`address_zh`、`address_en` 各 1–2 行，**全部左對齊**（確保行首空格縮排不會造成置中偏移），共用字級階梯 `7.0 → 6.5 → 6.0 → 5.5pt`（行距 `1.4 × 字級`：9.8／9.1／8.4／7.7）。按**實際行數**佔位：單行唔會預留第二行空白，兩行才推落；後面欄位及 T｜F 跟住上移（四欄全 2 行 @7pt 時位置與 v4 相同：office_en top 37.606、address_zh 65.8、address_en top 79.206、T｜F 106.5）；`STATIC_org_name` 頁腳固定母版原位。公式及 gap 記於 `master_v4_geometry.json` 的 `r27_dynamic_back_flow`。
  - **`office_zh`／`address_zh`**：point 文字（無框）、x `18.825`、每行上限 `217.512pt`；無手動換行時維持單行、不自動折行，只縮字。`office_zh` 首基線 `24.300`（第 2 行 `34.100 / 33.400 / 32.700 / 32.000`）；`address_zh` 首基線 `65.800`（第 2 行 `75.600 / 74.900 / 74.200 / 73.500`）。
  - **`office_en`／`address_en`**：面積文字、高度 `2 × leading`、手動與自動折行合計 ≤2 行。`office_en` top `37.606`（7pt 首基線 `44.100`、w `155.050`）；`address_en` top `79.206`（7pt 首基線 `85.700`、w `165.0`）。
  - **`tel`／`fax` 同行**：基線改為 **`106.500`**（`fax` placeholder x `43.516`）；`org_name_zh` 基線 `117.522`；`org_name_en` 框 top `120.356`（首基線 `125.922`）。
  - **規則文件**：`D:\Name Card\_Workflow\master\master_rules.md`＝`layout_rules.md`（**v3.11**，SHA-256 `0F34F030564C6270A4695C454687E61D44862A44C7B5A6F92B370C65D770DA07`，110,169 B；改前 v3.10 `91F50243…` 已備份至 `master\archive\round26_2026-12-28\`）。
- **員工版母版（v4）**：`master/namecard_master.vectorcraft`（SHA-256 `352EF12F2E7D556D2EDCCA7B27872645FB1FD28A62A7336BFCC9CC72D6F8927C`，402,631 B；321 objects／21 Type；warnings `[]`；前版 v3 `32673B8D…` 312,845 B 已備份）。
- **委員版母版（v4）**：`master/namecard_master_committee.vectorcraft`（SHA-256 `7E98BF569553F3DDB302A20DEE0BAEE6EFC350CB96738659727E7AE2E3A77D33`，403,755 B；322 objects／22 Type；warnings `[]`；前版 v3 `C5D11D9F…` 313,629 B 已備份）。
- **兩個母版都只剩 `FIELD_roles_zh`** 一個 roles area block（`FIELD_roles_en` 已於 Round 16 移除）；職銜字體 **mixed-run**：CJK 段 → Noto Sans TC Bold tracking 50；非 CJK 段 → Roboto Bold tracking 0。
  - **員工版 roles**：x `18.825`、w `217.512`、框 top `59.731` 固定（＝帶3 頂）、框高動態 `h = n × leading`；硬約束＝渲染墨跡底 ≤ `85.109`＋行數上限 3（4 行 422）；n≤2 → `7.0/9.8`（B0 `66.731`），n=3 → `6.5/9.0`（B0 `66.231`）；M/E floor-ladder（1–2 行 `90.365/100.165`，3 行 `92.231/102.031`）。
  - **委員版 roles**：x `18.825`、w `217.512`；ladder `5.5→5.0→4.5`；`B0` base `46.50`（quals `50.690`、name2 `53.718`、both `64.690`）；active 上限 3 行（4 行 422）；contact 錨定不變（`mobile_y=max(94.57,last+8.0)`、`email_y=mobile_y+10.62`、`email_y≤112.866`）。
- **品牌字體**只准 Noto Sans TC（Bold／Regular／Thin）＋Roboto（Bold／Regular）；母版全部字體 `exact`、無 missing glyph。幾何清單見 `reports\assets_round26_layout\master_v4_geometry.json`（38,407 B，`5B48778B…`；已加 `approved_changes` 及 `r27_dynamic_back_flow`）。
- **歷史版本註記**：Round 26（四長欄固定 2 行槽位、`9efaee3`）及 Round 25（`text_size_mode` auto/compact、v3 母版、`ba17680`）均已由 Round 27 取代；Round 22 及更早版本均屬歷史。

## 架構

```
Browser (single-page HTML/CSS/JS)
        │ JSON API
Python stdlib HTTP server (server.py)
        │ subprocess（每次請求寫暫存 CSV／呼叫生成器）
generate_namecards.py（Round 27：背面四長欄按實際行數動態垂直流；沿用 auto 縮字階梯、四長欄多行、line_texts）
        │ subprocess
vectorcraft-cli（Linux x86_64 0.26.0）
        │
兩個 master（staff v4／committee v4）＋ fonts
```

- Base image：`python:3.12-slim`（Debian 13 / glibc 2.41）
- Fonts 目錄：`NotoSansTC-VF.ttf`、`Roboto-VF.ttf`（現行母版只用 Noto Sans TC／Roboto 品牌字重；`Play-Bold.ttf` 為早期遺留，未用於現行母版）
- 沒有外部網絡請求；沒有前端第三方資源
- 沒有持久化資料：每次預覽／匯出在 `/tmp` 建立暫存，完成後即時刪除
- 現行本機檔案版本（Round 27，已 redeploy）：
  - 前端 `app/static/index.html`＝`build-context/static/index.html`：`4D4246095A7B421746673F222AFE83CDDB10434F8376D577C32D39F4179332B4`（66,959 B；Round 26 已移除「細一級」、四長欄改 textarea、電話 `maxlength="14"`、`limiting_fields` 新文案）
  - 後端 `app/server.py`：`D2956F6D78385CDCD1C4FE9A13D893D1DC3C99E915973594C1A1DE2F787B5934`（31,776 B）
  - 生成器 `build-context/tools/generate_namecards.py`：`729B6D76346BFF560673524E1ADC45A613AC66E743485E964ABCF03B5EAB2256`（204,750 B；v3.4）
  - 母版 v4（兩版）：staff `352EF12F…`（402,631 B）、committee `7E98BF56…`（403,755 B）
  - 規則 v3.11：`0F34F030…`（110,169 B）
  - 線上容器：**Round 27**；Round 26（`9efaee3`）已被取代，可經 git 歷史回滾。

## 檔案

```
namecard-marker/
  app/server.py              web server + 驗證 + 呼叫生成器
  app/static/index.html      前端（單一表單 + 即時預覽 + PDF/VectorCraft 下載）
  build-context/
    Dockerfile               映像定義
    server.py / static/      複製自 app/
    tools/generate_namecards.py   複製自 D:\Name Card\_Workflow\tools\
    master/namecard_master.vectorcraft            員工版母版（v4）
    master/namecard_master_committee.vectorcraft  委員版母版（v4）
    vendor/vectorcraft-cli   Linux CLI（0.26.0）
    fonts/                   Noto Sans TC VF、Roboto VF（+ 歷史 Play-Bold）
  readme.md                 本文件
  NOTICE                    第三方資產／授權聲明
```

- Round 26 報告與幾何：`reports\layout_round26_master_v4_2026-12-28.md`、`reports\assets_round26_layout\master_v4_geometry.json`、`reports\Producer_integration_round26_2026-12-28.md`。

## 第三方資產／授權

- **VectorCraft app icon**（`#vcBtn` 按鈕內嵌的 64×64 PNG data URI；顯示 18×18px）
  - 來源：官方 repo `https://github.com/storytold/vectorcraft/tree/main/assets/app-icon`（commit `44b0713cfc68d0935baf60be0702d529cbc5da07`，檔案 `hicolor/64x64/apps/ai.storyteller.vectorcraft.png`）
  - 作者／版權：VectorCraft app icon © ArtCraft Team（original artwork drawn in ArtCraft for VectorCraft）
  - 授權：**MIT OR Apache-2.0**（`assets/app-icon/LICENSE.txt`）；本機記錄見 `C:\Program Files\ArtCraft\VectorCraft\ASSETS.md`
  - 用途：僅用於標示「下載 VectorCraft」功能；**不使用** `docs/brand/` 的 ArtCraft 字標／商標（`LICENSE-brand.txt` 為商標、非 open source）
  - 官方配色（官方 `assets/app-icon/README.md`，icon 只用三色）：`#e8573f`（field 底）、`#efe9dc`（paper 紙）、`#0b0b0c`（ink 墨）；按鈕以 paper 底＋ink 字＋field 邊框呈現
  - 圖示以 data URI 內嵌於 `index.html`，**不產生任何外部網絡請求**；詳見根目錄 `NOTICE`

## 環境變數（container）

| 變數 | 預設 | 說明 |
|---|---|---|
| `PORT` | `8080` | 容器內 port（host 映射 8090） |
| `HOST` | `0.0.0.0` | 監聽地址 |
| `NAMECARD_MAX_CONCURRENCY` | `2` | 同時生成上限（避免 CPU 過載） |
| `NAMECARD_AUTH` | 空 | 可選 Basic Auth，格式 `user:password`；設定後所有頁面／API 需登入（`/api/health` 除外） |
| `NAMECARD_GENERATOR` | `tools/generate_namecards.py` | generator 路徑 |
| `NAMECARD_MASTER` | `master/namecard_master.vectorcraft` | 員工版母版路徑 |
| `NAMECARD_COMMITTEE_MASTER` | 同目錄 `namecard_master_committee.vectorcraft` | 委員版母版路徑 |
| `NAMECARD_CLI` | `vendor/vectorcraft-cli` | Linux vectorcraft-cli 路徑 |

## API

- `GET /api/health` → `{ok: true}`
- `GET /api/defaults` → 預設辦事處／地址／電話
- `POST /api/preview`（JSON 表單欄位）→ `{ok:true, image:"data:image/png;base64,...", summary:{...}}`；partial 預覽容許缺必填（`preview_lenient`）；驗證錯誤回 422 `{ok:false, errors:[...]}`。`summary` 保留 `limiting_fields`（已用最細字級的欄位只提示、不禁止下載），並由生成器 manifest 新增 `line_texts`（移除 `text_size_mode`／`fixed_fields`）。
- `POST /api/export`（JSON 表單欄位）→ `application/pdf`；驗證失敗 422 JSON
- `POST /api/export-vectorcraft`（JSON 表單欄位）→ `.vectorcraft`（application/octet-stream）；驗證失敗 422 JSON

**JSON 欄位**：`name_zh`、`name_title_zh`、`name_en`、`qualifications`、**`roles_zh`（單一 string；1–3 行）**、`mobile`、`email`、`tel`、`fax`、`office_zh`（1–2 行）、`office_en`（1–2 行）、`address_zh`（1–2 行）、`address_en`（1–2 行）、`card_type`（`staff` 預設／`committee`）。新 UI **不再送出 `text_size_mode`**；後端為兼容舊分頁，收到 `"compact"` 時靜默當作 `"auto"` 處理，其他非法值回 422。`roles_en` 只為舊版向後兼容而接受。`name_title_zh` 最多 20 字。回應若含錯誤碼，客戶端只顯示友善中文訊息。

## 本機執行

```bash
docker build -t namecard-marker:latest build-context
docker run --rm -p 8090:8080 namecard-marker:latest
# http://localhost:8090/
```

## GitHub Actions（GHCR）

`.github/workflows/docker-image.yml` 會在 push 到 `main` 或推 `v*` tag 時自動 build 並 push image 到 GHCR：

- `ghcr.io/<owner>/namecard-marker:latest`（main）
- `ghcr.io/<owner>/namecard-marker:<tag>`（v* tag）
- `ghcr.io/<owner>/namecard-marker:sha-...` 

> 本 repo 以 Git LFS 追蹤 `build-context/vendor/vectorcraft-cli`。clone/build 前請先安裝 Git LFS（`git lfs install`）。

## 更新

1. 修改 `build-context/`（`static/index.html`、`server.py`、`tools/`、`master/`、`fonts/`）
2. push 到 `main`，等待 GitHub Actions build 完成
3. 部署端拉取新 image 並重建容器

## 限制／後續

- **只支援單張名卡**。**批量已於 2026-12-22 正式取消，不再需要**（17 張／全體 staff／任何批量生成、CSV/Excel 上載、多張 ZIP 匯出全部不再做；`out\2027_pending` 保持凍結、不再生成）。不會再等用戶批准批量。
- 無登入；只適合公司內聯網。需要保護 PII 時可加 `NAMECARD_AUTH`，或放喺 Wiki.js / 反向代理後面。
- 每次改完欄位都會重新生成整個 PDF（約 1 秒）；如要更快可改生成器加 preview-only 模式（跳過 PDF／vectorcraft）。
- QR 沿用舊卡固定向量；動態 QR、列印出血版（90×54mm 獨立卡）等屬未做擴充（非現行需求）。
- 四長欄按實際行數動態佔位（Round 27；四欄全 2 行 @7pt 時與 v4 原位相同）；`STATIC_org_name` 頁腳固定母版原位，短內容時頁腳上方留白會較多；`office_zh`／`address_zh` 無手動換行時不自動折行，只縮字。
- 舊 staff baseline 及 old two-column roles 屬歷史；現行 Round 27 規則以 `master_rules.md` v3.11（§0、§4.2、§5.5、§5.11、§11.5）＋`master_v4_geometry.json` 的 `r27_dynamic_back_flow` 為準。

## 授權

本專案以 MIT License 授權，詳見 [LICENSE](LICENSE)。第三方元件（VectorCraft CLI、字型、圖示等）聲明見 [NOTICE](NOTICE)。
