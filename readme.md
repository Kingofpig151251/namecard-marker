# 名片製作工具 (namecard-marker)

一個自架的單張名片製作 Web 工具：填表 → 即時預覽 A4 proof → 下載 PDF / VectorCraft。

> 注意：本專案用於內部名片版面流程。`build-context/master/*.vectorcraft` 與 `build-context/fonts/` 內含組織使用的素材/字型，公開 fork 前請自行確認授權與內容是否適合公開。

現行版本：**Round 25（2026-12-28）**——新增「文字大小」控制、單行欄換行政策、預覽 `limiting_fields` 提示；母版幾何不變。詳細見「現行母版／規則」一節。

## 功能

- **版型選擇**：員工版（`staff`，預設）／委員版（`committee`）兩個版型；切換只改 `card_type` 與卡面排版，表單欄位值全部保留。
- **單一表單欄位**（13 個）：
  - 中文姓名（必填；不含稱謂）、稱謂（中文，選填，最多 20 字）、英文姓名（必填）；學歷／資格（選填，中英混合）。
  - **單一「職銜」textarea**（`roles_zh`）：中英混合、由用戶自行排版，每行一項、最多 3 行；不區分中文／英文職銜，**不要求中英行數相同、不自動加 `-`、不自動分左右欄**；原文 lines 直出。
  - 聯絡資料：手提電話、電郵（必填）、電話、傳真（電話會自動整理成 `+852 XXXX XXXX` 等格式）。
  - 辦事處及地址：辦事處（中文／英文，必填）、地址（中文／英文，必填）。
- **「文字大小」控制（每張卡一個）**：標準（自動配合，預設，即沿用的自動縮字）／細一級（固定）。開放 9 個內文欄——學歷／資格 6.0→5.5，其餘 8 欄（辦事處中／英文、地址中／英文、電話、傳真、手提電話、電郵）7.0→6.5，下限 5.5。姓名、稱謂、職銜不開放（字級照舊由系統決定）。揀「細一級」而固定字級放唔落 → 匯出時顯示友善提示（例：「已選「細一級」，但地址（中文）內容太長，未能放入名卡；請縮短內容或改回「標準」。」），唔會偷偷再縮或轉回標準。
- **換行政策**：**只有「職銜」可以手動換行**（每行一項、最多 3 行；4 行會提示「職銜最多 3 行，請減少行數。」）。其餘欄位一律單行——貼上含換行的內容會即時擋住，提示「呢一欄只可以填一行，請將內容合併成一行。」並跳去該欄，唔會靜靜代你刪。`address_en` 手動換行留待 v2。
- **預覽提示**：預覽會指出有邊個欄位內容太長（例如已自動縮到最細一級字）。呢個提示唔會禁止下載；「細一級」固定模式放唔落就直接在匯出時提示（見上）。
- **重設**：一鍵還原所有欄位同「文字大小」返「標準」。
- **稱謂顯示**：委員版以 10pt（Noto Sans TC Bold）在姓名後顯示稱謂；員工版把稱謂併入姓名以 13pt 顯示（不自動拆稱謂）。
- **即時預覽**：由對應母版即時 render（完整 A4 proof，正／背 90×54mm、CMYK；不裁切）；可縮放／拖曳。
- **下載**：
  - 「下載 PDF」：與預覽同一條 pipeline，輸出可直接交印刷的 A4 proof PDF。
  - 「下載 VectorCraft」：輸出可再編輯的 `.vectorcraft` 原始檔；按鈕含官方 app icon。
  - 下載檔名：兩版都用完整姓名 = `name_zh` + `name_title_zh`（去重）；非法檔名字元 `[\\/:*?"<>|]` 轉 `_`；例：`張復熾醫生.pdf`、`張復熾醫生.vectorcraft`。
- **表單／卡面規則**：
  - 即時 client validation；缺必填或職銜 >3 行時顯示原因、focus 對應欄位、阻止下載；未填齊仍可看 partial 預覽，但 export 會被擋。
  - `name_title_zh` 最長 20 字；`roles_zh` 最多 3 行；其餘欄位只准單行（貼上換行即擋）；電郵格式檢查。
  - 自動 fallback：姓名縮字／英文名第二行；學歷混合 run；職銜 single block 縮字；聯絡動態位置；`address_en` 面積框 165pt、最多 2 行；電話／傳真同行；不截字、溢出即報錯。
  - 2 個 ⓘ tooltip（稱謂、職銜），hover／focus／tap toggle；0 layout shift。
- 錯誤訊息以友善繁體中文顯示；不會產生半成品 PDF 或下載。

## 現行母版／規則（2026-12-28，Round 25）

- **Round 25 新增**（用戶 2026-12-28 11:36 接納）：①「文字大小」標準（自動配合）／細一級（固定），開放 9 個內文欄（學歷／資格 6.0→5.5；辦事處中／英文、地址中／英文、電話、傳真、手提電話、電郵 7.0→6.5；下限 5.5），姓名／稱謂／職銜不開放，固定字級放唔落時匯出提示；② 手動換行只限職銜（最多 3 行，4 行提示減少行數），其餘欄位單行、貼上換行即時擋；③ 預覽指出太長欄位（已用到最細一級字）——只提示、唔禁下載；「細一級」放唔落會在匯出時提示。**所有卡面幾何、字級階梯、兩個母版檔案完全不變。** 規則文件升 **v3.10**（新增 §5.11）。
- **員工版母版**：`master/namecard_master.vectorcraft`（SHA-256 `32673B8D93BED0CE611C96A82E356B97221AAE9130B23DDBFA27F4F4F81A1CDB`，312,845 B；v3 幾何＋Round 16 單一 roles block＋**Round 23 roles 框 x/w/top＝帶3（框高動態，見 §5.3）**；前值 `9B15738D…4237` 已 archive）。
- **委員版母版**：`master/namecard_master_committee.vectorcraft`（SHA-256 `C5D11D9FD7F6FA9883A0FFB0FC0910E6B6A5F02774CC5114F369A271DF302901`，313,629 B；Round 18 對齊員工版、Round 19 恢復 contact 錨定、**Round 23 roles 框收窄 x18.825／w217.512**；前值 `A9565923…3C81` 已 archive）。
- **兩個母版都只剩 `FIELD_roles_zh`** 一個 roles area block（`FIELD_roles_en` 已於 Round 16 移除）；職銜字體 **mixed-run**：CJK 段 → Noto Sans TC Bold tracking 50；非 CJK 段 → Roboto Bold tracking 0。**Round 23（用戶批核方案甲「帶界＝文字框規格」）：staff 行數 1–3（4 行 422 不受理）；Round 23b 字級 ladder：n≤2 → 7.0／9.8（B0 66.731）、n=3 → 6.5／9.0（B0 66.231）；母版 placeholder keep 6.5／9.0，生成器按行數覆寫字級／leading／B0。**
  - **員工版 roles**：x 18.825、w 217.512、**框 top 59.731 固定（＝帶3 頂）、框高動態 `h = n × leading`（Round 23c Chief D-03 明文准許；n=3 → 27.0、框底 86.731 屬不列印外框超帶3 1.622pt、墨跡未超界）**；**硬約束＝渲染墨跡底 ≤ 85.109（帶3 底）＋行數上限 3（4 行 422；固定 h 25.378 會裁走第 3 行，不得還原）**；字級 ladder：n≤2 → 7.0/9.8/`last=66.731+(n−1)×9.8`（n=2 末線 76.531）、n=3 → 6.5/9.0/`last=66.231+(n−1)×9.0`（n=3 末線 84.231，帶內餘 0.878）；**M/E floor-ladder（Round 23b Chief 裁決）：`M=max(90.365,last+8.0)`、`E=M+9.8`（1–2 行＝90.365／100.165 零回歸；3 行 M 92.231／E 102.031 帶4內；ROLES_GAP_MIN 8.0 保留）**。
  - **委員版 roles**：x 18.825、w 217.512（Round 23 收窄，同 staff；前值 x19.16／w232.3）；字級 5.5／leading 10；`B0` base 46.50（quals +4.19 → 50.690；name2 +7.218 → 53.718；quals＋name2 both → 64.690 防撞）；`last=B0+(n−1)×L`；**roles 跨帶為明文例外（documented exception）**；contact 錨定不變。
  - **注意**：Round 23 嘅 generator 行為改動（>3 行 422、字級 ladder n≤2→7.0/n=3→6.5、M/E floor-ladder、committee x/w 常數）連同 Round 25 新功能（文字大小、單行欄檢查、`limiting_fields`）已寫入 generator／server／前端；**live 容器仲未 redeploy（仍 Round 20）**，所以線上行為未變。
- **委員版除稱謂／職銜外，全部對齊員工版 v3**：
  - 姓名：`name_zh` x 18.825、baseline 29.088（13pt Noto Bold）；`name_en` 同行 dynamic（有稱謂時 title 後 gap 3.60，無稱謂時 gap 0.277×中文字級）；兩行 fallback baseline 43.088、x 18.825。
  - 稱謂（委員版保留）：`name_title_zh` 10pt Noto Bold 緊接中文名、x 59.775、baseline 29.088（title 規則不變）；員工版無獨立 title field，稱謂併入姓名 13pt（不自動拆）。
  - 學歷／資格：baseline 40.690（姓名兩行時 54.690）、6pt mixed-run、max width 217.512。
  - `STATIC_website`：Roboto Regular 7pt／9.8pt，位置 (42.820, 134.059)。
  - 聯絡 M/E：x 18.825；**Round 19 恢復 R16 底部錨定**——`mobile_y=max(94.57,last+8.0)`、`email_y=mobile_y+10.62`、`email_y≤112.866`（email 底留淨空到 QR top 114.575）；短 roles 固定 **94.57／105.19**，長 roles 才下推；master placeholder `FIELD_mobile` y 94.57、`FIELD_email` y 105.19。
- **背面**：委員版與員工版相同；`address_en` 165.0pt 兩行；`office_zh` 24.300／`office_en` top 27.606／`address_zh` 65.228／`address_en` top 68.534／`tel` 及 `fax` 94.628。
- **歷史**：Round 16 委員版 roles 曾用 `B0 46.50 + quals 3.49 + name2 8.72`；Round 18 contact 曾暫用員工版動態公式（M 例如 C01 77.223／E 87.023），Round 19 已恢復上述底部錨定；staff contact 曾用 `gap=min(15.323,102.20−last)` 動態公式，Round 23b 改 M/E floor-ladder。
- **品牌字體**只准 Noto Sans TC（Bold／Regular／Thin）＋Roboto（Bold／Regular）；母版全部字體 `exact`、無 missing glyph。詳細規格見 `D:\Name Card\_Workflow\master\master_rules.md`＝`layout_rules.md`（**v3.10 Round 25，SHA-256 `91F5024334959FFD204FD183C2479E2091204104E122325E6072E5101E1FA368`，96,861 B**；新增 §5.11；前值 v3.9 `BE47258F…68AAD` 已 archive 至 `master\archive\*_pre_round25_2026-12-28.md`，更早 v3.8／v3.7／v3.6 亦已 archive 至 `master\archive\`）。
- **Round 22 baseline 已凍結**：下述 committee preview（C01 `329d8c94…` 94,618 B、C03 `849493d6…` 97,834 B、C04 `0461ae45…` 91,969 B、C10 `a174bd97…` 91,222 B、C13 `28e32ad7…` 90,591 B、C16 `65e052dc…` 90,239 B；staff 17/17 零回歸）為 **Round 23 前母版＋Round 22 generator** 產物，屬歷史，未反映 Round 23／25；Round 25 實測（T1–T8、R23 A–E 回歸）見 `reports\QA_round25_2026-12-28.md` 同 `reports\Producer_gate_round25_2026-12-28.md`。

## 架構

```
Browser (single-page HTML/CSS/JS)
        │ JSON API
Python stdlib HTTP server (server.py)
        │ subprocess（每次請求寫暫存 CSV／呼叫生成器）
generate_namecards.py（現行 Round 25：沿用 Round 23 幾何——single roles block、mixed-run、staff 帶3 框＋3 行 cap＋字級 ladder＋M/E floor-ladder、committee 收窄框＋R19 錨定；另加文字大小 auto／compact、單行欄換行檢查、limiting_fields）
        │ subprocess
vectorcraft-cli（Linux x86_64 0.26.0）
        │
兩個 master（staff／committee）＋ fonts
```

- Base image：`python:3.12-slim`（Debian 13 / glibc 2.41）
- Fonts 目錄：`NotoSansTC-VF.ttf`、`Roboto-VF.ttf`（現行母版只用 Noto Sans TC／Roboto 品牌字重；`Play-Bold.ttf` 為早期遺留，未用於現行母版）
- 沒有外部網絡請求；沒有前端第三方資源
- 沒有持久化資料：每次預覽／匯出在 `/tmp` 建立暫存，完成後即時刪除
- 生成器／server 目前版本（Round 25 未部署前 live 仍 Round 20 版）：app／build-context 側 generator `839107C489BD…`（200,077 B，兩副本一致；沿用 Round 23 幾何＋`--text-size-mode auto|compact`）、server `44EF19B83D6C…`（30,268 B，兩份一致）、index `574E616A3B9F…`（66,372 B，兩份一致）＝Round 25；母版不變：staff `32673B8D93BE…`（312,845 B）、committee `C5D11D9FD7F6…`（313,629 B）；資料表 `NameCard_Master.xlsx` v1.4 `AF4CD1B59EC0…`（36,292 B）。**live 容器未 redeploy，仍為 server `8FC54BFE…`／index `1257626E…`（Round 20）；R23、R25 均未上線。**

## 檔案

```
namecard-marker/
  app/server.py              web server + 驗證 + 呼叫生成器
  app/static/index.html      前端（單一表單 + 即時預覽 + PDF/VectorCraft 下載）
  build-context/
    Dockerfile               映像定義
    server.py / static/      複製自 app/
    tools/generate_namecards.py   複製自 D:\Name Card\_Workflow\tools\
    master/namecard_master.vectorcraft            員工版母版
    master/namecard_master_committee.vectorcraft  委員版母版
    vendor/vectorcraft-cli   Linux CLI（0.26.0）
    fonts/                   Noto Sans TC VF、Roboto VF（+ 歷史 Play-Bold）
  readme.md                 本文件
  NOTICE                    第三方資產／授權聲明
```

- 設計／文件報告：`reports\Producer_integration_round19_2026-12-23.md`、`reports\QA_round19_2026-12-23.md`、`reports\committee_align_staff_round18_2026-12-22.md`、`reports\contact_anchor_round19_2026-12-23.md`、`reports\Producer_integration_round16_2026-12-22.md`。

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
- `POST /api/preview`（JSON 表單欄位）→ `{ok:true, image:"data:image/png;base64,...", summary:{...}}`；partial 預覽容許缺必填（`preview_lenient`）；嚴重格式錯誤 422 `{ok:false, errors:[...]}`。`summary` 新增 `text_size_mode` 同 `limiting_fields`（內容太長嘅欄位；自動模式縮到最細一級＝`severity: warn` 只提示；「細一級」放唔落直接 422）
- `POST /api/export`（JSON 表單欄位）→ `application/pdf`；驗證失敗 422 JSON
- `POST /api/export-vectorcraft`（JSON 表單欄位）→ `.vectorcraft`（application/octet-stream）；驗證失敗 422 JSON

**JSON 欄位**：`name_zh`、`name_title_zh`、`name_en`、`qualifications`、**`roles_zh`（單一 string；中英混合 lines）**、`mobile`、`email`、`tel`、`fax`、`office_zh`、`office_en`、`address_zh`、`address_en`、`card_type`（`staff` 預設／`committee`）、`text_size_mode`（`auto` 預設／`compact`；其他值 422）。`roles_en` 只為舊版向後兼容而接受（新 UI 不再送出；若同時有 `roles_zh` 與 `roles_en` 會按行配對合併成單一 block）。`name_title_zh` 最多 20 字。回應若含錯誤碼，客戶端只顯示友善中文訊息。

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
- 舊 staff baseline 及 old two-column roles 屬歷史；現行 Round 25 規則以 `master_rules.md` v3.10（§0、§5.3、§5.9、§5.10、§5.11）為準。

## 授權

本專案以 MIT License 授權，詳見 [LICENSE](LICENSE)。第三方元件（VectorCraft CLI、字型、圖示等）聲明見 [NOTICE](NOTICE)。
