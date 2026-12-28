# SideBySide 名卡母版規則（S2 Layout）

- 版本：**v3 → v3.9（Round 23c 現行）＋Round 17 文件收尾**（v3 於 2026-12-18 按品牌指引 page 45 重修，起點為用戶手改版 16:14，已備份；現行規格見 §0）
- 規則文件修訂：**v3.1（2026-12-18 17:20）** — QA 低嚴重度修正：§2.1／§5.1 分開「指引固定 leading」與「fallback 比例」；§5.3 C03 兩欄 gap 算式更正為 7.558pt（結論不變）。母版、預覽、備份不變。
- 規則文件修訂：**v3.2（Round 12，2026-12-22）** — `address_en` 面積框寬由 217.512pt 改回 **165.0pt**（兩個母版；固定二行斷點 `Room 603, Duke of Windsor Social Service Building,` ／ `15 Hennessy Road, Wanchai, Hong Kong`）；`namecard_master_committee.vectorcraft` 背面文字全面對齊員工版 staff v3（移除 Round 8 的 −4.90 位移；office／address／T｜F／org_name 全部與 staff 同座標）。staff master SHA-256 `ECC148EC9BDEC77C0E1B09B0E525739F353F865FA2ED780610E56138C353243B`（313,751 B）；committee master SHA-256 `089D02E765DC543155034E83625552B56CAAA1825E7B0177777CEFA434F9D06F`（325,839 B）。
- 規則文件修訂：**v3.3（Round 15，2026-12-22）** — 用戶決定 B（職銜自由排版）：**兩版卡面 roles 改 full-width lines 原文直出**（取消兩欄 fallback／自動加 `- ` 前綴／自動拆 `" - "`）；委員版 16 個 `FIELD_roleN_*` 欄位 → `FIELD_roles_zh`／`FIELD_roles_en` 兩個 full-width 面積文字（x 19.16、w 232.3、字級 5.5→5.0→4.5、leading 1.4×字級）；委員版 contact block 隨 roles 長度動態下移（§5.9）。staff master 不變 `ECC148EC9BDEC77C0E1B09B0E525739F353F865FA2ED780610E56138C353243B`（313,751 B）；committee master SHA-256 `C8C72978EC80ABECAC3F648E569F8C524C491286D9F88FF64046F65DFFFC96D1`（314,664 B）。
- 規則文件修訂：**v3.4（Round 16，2026-12-22）** — 用戶「職銜不用區分中英文，用戶自行排版」：取消 `roles_en` 第二 roles block；兩個母版各只保留單一 `FIELD_roles_zh`（刪 `FIELD_roles_en`）；字體改 **mixed-run**（CJK 段 Noto Sans TC Bold tracking 50；非CJK 段 Roboto Bold tracking 0，照 qualifications 做法）；前端一個「職銜」textarea（id `roles_zh`；payload 只送 `roles_zh`，不送 `roles_en`）；staff ladder 7.0→5.5、committee 5.5→4.5、leading 1.4×、B0 不變。staff master SHA-256 `9B15738D46433F4FFA92578CC8710C65DF10C7F633A614413BECFEE3F01B4237`（312,841 B）；committee master `F48CB4262B13EF20671D8DB9945D22491B3044FD8976370E57B2CE207CD5F21F`（313,769 B）。
- 規則文件修訂：**v3.5（Round 18，2026-12-22）** — 委員版除「稱謂」及「職銜」外全部對齊員工版 v3：`name_zh` x18.825 baseline29.088；`name_en` 兩行 fallback 43.088；`qualifications` 40.690／兩行54.690；`STATIC_website` 7pt（42.820,134.059）；`mobile`／`email` 用員工版同一動態公式（master placeholder 90.365／100.165）；committee 卡背同 staff。保留：稱謂 10pt 緊接中文名（baseline29.088、title 規則不變）；roles block x19.16／w232.3／B0 base46.50、quals shift4.19、name2 shift7.218、both guard64.690、ladder5.5→4.5、leading1.4×。committee master SHA-256 `C6361FC0E44E749BF2ED39535D989AC2FC7A01E081F3A1F57E0EBC9ECAA89767`（313,631 B）；staff master 不變 `9B15738D…`（312,841 B）。
- 規則文件修訂：**v3.6（Round 19，2026-12-23）** — 用戶報委員版聯絡資料向上移；**恢復 R16／Kwan 底部錨定**：committee `mobile=max(94.57,last+8.0)`、`email=mobile+10.62`、`email≤112.866`；committee master placeholder `FIELD_mobile` y**94.57**、`FIELD_email` y**105.19**（x18.825）；其他 Round18 對齊（name/quals/website/title/roles）不變；staff 完全不變。committee master SHA-256 `A9565923089E4FB6B18C1D68867F2C3B214474D3C3D61889740155419D313C81`（313,625 B）；staff master 不變 `9B15738D…`。
- 規則文件修訂：**v3.7（Round 23，2026-12-26）** — 用戶批核方案甲「帶界＝文字框規格」：staff roles 框＝帶3 虛線界（x18.825、w217.512、top 59.731、h 25.378、B0 66.231、字級 6.5／leading 9.0）、1–3 行（4 行 422）、M/E 改 static 90.365／100.165、committee 收窄 x18.825／w217.512＋roles 跨帶明文例外、推翻 §9.1 #14／#16／§9.3 #10／§2.1 舊句＋橙 legend callout 補記（§9.2 D11）。staff master SHA-256 `32673B8D93BED0CE611C96A82E356B97221AAE9130B23DDBFA27F4F4F81A1CDB`（312,844 B）、committee `C5D11D9FD7F6FA9883A0FFB0FC0910E6B6A5F02774CC5114F369A271DF302901`（313,629 B）；前值已 archive。
- 規則文件修訂：**v3.8（Round 23b 決定點，2026-12-26）** — Chief 裁決（§9.2 D12）：① 字級 ladder n≤2 → 7.0／9.8／B0 66.731、n=3 → 6.5／9.0／B0 66.231（母版 placeholder keep 6.5／9.0，生成器按 n 覆寫字級／leading／B0）；② M/E 撤完全 static 改 **floor-ladder** `M=max(90.365,last+8.0)`、`E=M+9.8`（ROLES_GAP_MIN 8.0 保留；1–2 行零回歸、3 行 M 92.231／E 102.031）。母版檔不變（staff `32673B8D…`、committee `C5D11D9F…`）。
- 規則文件修訂：**v3.9（Round 23c，2026-12-26）** — Chief D-03 裁決（§9.2 D13，據 QA 像素證據）：**明文准許 staff roles 動態框高 `h = n × leading`、框 top 59.731 不變**；硬約束改為「**渲染墨跡底 ≤ 85.109（帶3 底）、行數上限 3（4 行 422）**」；n=3 框底 86.731 屬不列印外框超界 1.622pt、墨跡（最低 84.688）未超界。固定 h 25.378 會完全裁走第 3 行（CLI preflight overflow＋PDF warning＋PNG pixel diff 3,959px），故不還原固定框。母版兩檔唔郁（staff `32673B8D…`、committee `C5D11D9F…`）。
- **最終確認（2026-12-22，用戶→Chief→Producer；Round 17 文件收尾）**：
  - **下載檔名**：員工版與委員版都用**完整姓名** = `name_zh` + `name_title_zh`（重複去重；例：`張復熾醫生.pdf`）。此項已確認並**關閉**。
  - **批量：正式取消**——17 張／全體 staff／日後任何批量生成全部唔再需要，亦**唔使等用戶批准**；`out\2027_pending` 等既有輸出保持凍結、不再生成。本文件以下（包括歷史修訂行）任何「須經批准才可批量／等候批准才批量」類字句，一律屬 **2026-12-22 前歷史**，現行不適用。

- 修訂：
  - v2（已批准）：`website`／`org_name_zh`／`org_name_en` 由可變 placeholder 改為 3 個固定文字（`STATIC_*`）。
  - v3（本版，依用戶 2026-12-18 16:16 指示）：按 `善導會品牌指引_SideBySide-Brand-guidelines 2025 (page 45).pdf` 重新量度，修正姓名同行、職銜中英垂直排列、T｜F 同行、office_en 可折 2 行、整體垂直節奏與 QR／website／logo 位置；新增姓名／職銜／其他欄位 fallback 規則（v3 當時提案；已於後續 Round 納入／取代，現行見 §0／§5）。
- 母版（員工版 staff）：`D:\Name Card\_Workflow\master\namecard_master.vectorcraft`（SHA-256 `9B15738D46433F4FFA92578CC8710C65DF10C7F633A614413BECFEE3F01B4237`，312,841 bytes，Round 16 2026-12-22；單一 `FIELD_roles_zh` mixed-run block）
- 母版（委員版 committee）：`D:\Name Card\_Workflow\master\namecard_master_committee.vectorcraft`（SHA-256 `A9565923089E4FB6B18C1D68867F2C3B214474D3C3D61889740155419D313C81`，313,625 bytes，Round 19 2026-12-23；Round18 非 roles/title 對齊 staff；contact placeholder 94.57／105.19；背面同 staff）
- 備份（唯讀，勿改）：
  - 用戶手改版：`master\archive\namecard_master_userhand_2026-12-18_1614.vectorcraft`（313,276 bytes，SHA-256 `020477FF2A1B32E323F519EE2982D35C24E019C639944CC0BBD9BB708A643342`）
  - v1：`master\archive\namecard_master_v1.vectorcraft`（314,551 bytes，SHA-256 `E9AFD4277C64C27B780C3A69D82096C22A0A593483C0FB548BFDB6AB875F3853`）
  - Round 15 改動前（2026-12-22）：`master\archive\round15_2026-12-22\namecard_master_committee_pre_round15_20261222.vectorcraft`（舊 committee `089D02E7…`，325,839 B）；`master_rules_pre_round15_20261222.md`；`layout_rules_pre_round15_20261222.md`（唯讀）
  - Round 16 改動前（2026-12-22）：`master\archive\round16_2026-12-22\namecard_master_staff_pre_round16_20261222.vectorcraft`（舊 staff `ECC148EC…`，313,751 B）、`namecard_master_committee_pre_round16_20261222.vectorcraft`（舊 committee `C8C72978…`，314,664 B）；`master_rules_pre_round16_20261222.md`、`layout_rules_pre_round16_20261222.md`（唯讀）
  - Round 17 文件收尾前（2026-12-22）：`master\archive\round17_2026-12-22\master_rules_pre_round17_20261222.md`、`layout_rules_pre_round17_20261222.md`（唯讀；規則 v3.4 原檔）。
  - Round 18 改動前（2026-12-22）：`master\archive\round18_2026-12-22\namecard_master_committee_pre_round18_20261222.vectorcraft`（舊 committee `F48CB426…`，313,769 B）；`master_rules_pre_round18_20261222.md`、`layout_rules_pre_round18_20261222.md`（唯讀）
  - Round 19 改動前（2026-12-23）：`master\archive\round19_2026-12-23\namecard_master_committee_pre_round19_20261223.vectorcraft`（舊 committee `C6361FC0…`，313,631 B）；`master_rules_pre_round19_20261223.md`、`layout_rules_pre_round19_20261223.md`（唯讀）
- 建立日期：2026-12-18
- 依據：`D:\Name Card\善導會品牌指引_SideBySide-Brand-guidelines 2025 (page 45).pdf`（以 VectorCraft 匯入量度，卡面本地座標換算 s＝1.99773、卡框 1075.7949/196.0999 → 255.118×153.071pt）、S1 `NameCard_Master.xlsx` / `2027_committee_17.csv`、`data\field_limits.md`、舊卡 PDF／AI 參考（唯讀）
- 工具：`C:\Program Files\ArtCraft\VectorCraft\vectorcraft-cli.exe`（headless `run`／`info`／`convert`）
- 私隱：母版只含佔位符、固定品牌文字及向量素材，**0 個人資料**；所有預覽／量度只在本機處理；未生成任何名卡、未啟動批量（**批量已於 2026-12-22 正式取消，不再需要**）。

> 座標單位全部為 **pt**（1pt = 1/72 吋；90mm = 255.118pt、54mm = 153.071pt）。「local」＝以卡片裁切框左上角為原點的座標；「global」＝A4 畫板座標（正面卡 origin global (122.778, 246.806)；背面卡 origin global (477.934, 246.806)）。以下所有位置均由指引 page 45 量度換算，並非沿用 2027 舊卡位置。


---

## 0. 現行最終狀態摘要（2026-12-26，Round 23c 後）

> 以下為現行有效規格；§1–§13 保留歷次量度／歷史規則，如與本節或 §5.3／§5.9／§5.10 有出入，以本節現行規則為準。

- **兩個母版**（D:\Name Card\_Workflow\master\，亦同步 `namecard-maker\build-context\master\`）：
  - staff `namecard_master.vectorcraft`：SHA-256 `32673B8D93BED0CE611C96A82E356B97221AAE9130B23DDBFA27F4F4F81A1CDB`（312,844 B）；員工版 v3 幾何＋Round 16 單一 roles block＋**Round 23 roles 框 x/w/top＝帶3（框高動態，見 §5.3）**（前值 `9B15738D46433F4FFA92578CC8710C65DF10C7F633A614413BECFEE3F01B4237` 312,841 B，已 archive 至 `build-context\master\archive\namecard_master_staff_pre_round23_2026-12-26.vectorcraft`）。
  - committee `namecard_master_committee.vectorcraft`：SHA-256 `C5D11D9FD7F6FA9883A0FFB0FC0910E6B6A5F02774CC5114F369A271DF302901`（313,629 B）；**除稱謂／職銜／contact 錨定外全部對齊 staff v3**，背面同 staff（前值 `A9565923089E4FB6B18C1D68867F2C3B214474D3C3D61889740155419D313C81` 313,625 B，已 archive 至 `build-context\master\archive\namecard_master_committee_pre_round23_2026-12-26.vectorcraft`）。
- **兩版差異（Round 19 最終）**：① 稱謂（committee 10pt 細字緊接中文名；staff 併入姓名 13pt）；② 職銜（roles block 自己一套；見 §5.9）；③ **committee contact 底部錨定**（短 roles 固定 94.57／105.19；長 roles 才下移）。其餘 front／back 座標、字級、字體、tracking 同 staff（§5.10）。
- **roles 單一 full-width block（Round 23，2026-12-26 用戶批核方案甲「帶界＝文字框規格」）**：兩個母版都只餘 `FIELD_roles_zh`（`FIELD_roles_en` 已刪）；前端單一 textarea／payload 只送 `roles_zh` string（中英混合、每行一項、**1–3 行；4 行不受理 → 422**；無中英行數配對；無自動 dash、無兩欄）。字級 **ladder（Round 23b Chief 裁決）：n≤2 → 7.0／leading 9.8、B0 66.731（＝框 top＋7.0）；n=3 → 6.5／leading 9.0、B0 66.231（＝框 top＋6.5）**；母版 placeholder keep 6.5／9.0，生成器按 n 覆寫字級／leading／B0；字體 **mixed-run**：CJK 段 → Noto Sans TC Bold tracking 50；非 CJK 段 → Roboto Bold tracking 0。staff 框 x18.825、w217.512、top 59.731（＝帶3 頂），**框高動態 `h = n × leading`（Round 23c 明文准許；n=3 → 27.0、框底 86.731）；硬約束＝渲染墨跡底 ≤ 85.109（帶3 底）＋行數上限 3**（n=3 墨跡最低 84.688，未超界；不列印外框超界 1.622pt 可接受；固定 h 25.378 會裁走第 3 行，不得還原）；**M/E floor-ladder：`M = max(90.365, last+8.0)`、`E = M+9.8`**（1–2 行＝90.365／100.165 零回歸；3 行 M 92.231／E 102.031 帶4 內；撤完全 static）。committee：x18.825、w217.512（Round 23 收窄，同 staff）、B0 base46.50／quals50.69／name2 53.718／both 64.690 不變、字級 5.5／leading 10 不變、**roles 跨帶為明文例外（documented exception）**、contact R16 錨定不變（`M=max(94.57,last+8.0)`；§5.9）。
- **`name_title_zh`（稱謂，中文，選填，≤20 字）**：committee 以 `FIELD_name_title_zh` 10pt 細字緊接中文名（Noto Sans TC Bold、tracking 50，baseline同 name 29.088）；**staff 冇獨立 title field，`name_title_zh` 以 13pt 併入姓名**（與 `name_zh` 去重；**不自動拆稱謂**）。
- **非 roles/title front（Round18 對齊 staff）**：`name_zh` x18.825 baseline29.088；`name_en` 同 baseline29.088／兩行 fallback baseline43.088 x18.825；`qualifications` baseline40.690／兩行54.690（6pt mixed-run）；`STATIC_website` Roboto Regular 7pt at (42.820,134.059)；`mobile`／`email` x18.825（Roboto Regular 7／9.8、email max119.0）；**staff M/E floor-ladder（Round 23b）：`mobile_y=max(90.365,last+8.0)`、`email_y=mobile_y+9.8`（1–2 行＝90.365／100.165 不變；3 行 92.231／102.031）**。**committee contact（Round19 恢復）**：master placeholder **94.57／105.19**；`mobile_y=max(94.57,last+8.0)`、`email_y=mobile_y+10.62`、`email_y≤112.866`（見 §5.9）。
- **背面**：committee 卡背同 staff：`office_zh` 24.300、`office_en` top 27.606、`address_zh` 65.228、`address_en` top 68.534（**w 165.0pt、2 行**）、`tel/fax` 94.628、org name 117.522/120.356。
- **下載檔名**：員工版及委員版都用**完整姓名** = `name_zh` + `name_title_zh`（去重；非法檔名字元 `[\\/:*?"<>|]` → `_`）；例 `張復熾醫生.pdf`、`張復熾醫生.vectorcraft`。**2026-12-22 最終確認，已關閉**。
- **批量**：**2026-12-22 正式取消，不再需要**（唔使等批准；所有批量輸出如 `out\2027_pending` 保持凍結、不再生成）。Web 工具（`namecard-maker`）為單張工具，已完成至 Round 16（live `http://192.168.1.139:8090/`；HTML 60,093 B SHA-256 `722fd3e5…64fa8`）；詳見 `namecard-maker\reports\Producer_integration_round16_2026-12-22.md`。Round18 為 committee 版面 update（待 gate）。

---

## 1. 母版檔案結構

- 畫板：1 個，名稱 `A4 Proof (front + back)`，A4 橫向 **297 × 210mm（841.890 × 595.276pt）**，檔案色彩模式 **CMYK**、單位 Millimeters、raster effects 300ppi。
- 版面：沿用舊卡 A4 proof 版式 —— 左邊正面卡、右邊背面卡，兩張卡按實際裁切尺寸 **90 × 54mm** 排於同一 A4 頁，不縮放；四角有印刷裁切線；頁首只有舊卡原有標題（`SideBySide – Name card`）及規格標註（`Size: 90mm (W) x 54mm (H)`／`Colour: 4C + 4C`），不設其他自加標籤或頁尾說明。
- 卡片裁切框（global，v3 未改）：
  - 正面 FRONT：x **122.778**、y **246.806**、w **255.118**、h **153.071**（右下 x 377.896、y 399.877）
  - 背面 BACK：x **477.934**、y **246.806**、w **255.118**、h **153.071**（右下 x 733.052、y 399.877）
- 圖層（由下至上）：

| # | 圖層名 | 內容（v3） | 狀態 |
|---:|---|---|---|
| 1 | `Card frames (not for output)` | 兩張卡的裁切框矩形（K100、0.1pt 描邊），非輸出 | 隱藏、已鎖定（隱藏故不輸出） |
| 2 | `Front - fixed art` | 正面固定向量素材：`ASSET_front_logo_lockup`、`ASSET_front_qr_default` | 顯示 |
| 3 | `Front - text` | 正面可變文字欄位（7 個 `FIELD_*`）＋固定文字 `STATIC_website`（共 8 個文字物件） | 顯示 |
| 4 | `Back - fixed art` | 背面固定向量圖案 `ASSET_back_quote_mark` + 品牌標語文字（4 個靜態） | 顯示 |
| 5 | `Back - text` | 背面可變文字欄位（6 個 `FIELD_*`）＋固定文字 `STATIC_org_name_zh`、`STATIC_org_name_en`（共 8 個文字物件） | 顯示 |
| 6 | `Card crop marks` | 16 條裁切線（每張卡 8 條）：0.3pt、`[Registration]`、距裁切邊 18pt、線長 36pt | 顯示 |
| 7 | `Proof info (static)` | proof 標題及規格標註（與舊卡相同，只有 `PROOF_title`、`PROOF_spec` 兩個文字物件） | 顯示 |

- 尺規輔助線：無（母版 guides 0，不複製示範圖標註；示範圖 artwork 本身有 9 條帶界虛線＋bracket＋legend callout 等描邊元素，帶界以規格值套用於文字框，見 §5.3／§9.1 #16）。外部連結：**無**。三個品牌素材以 `file.place`（`link:false`）嵌入，`images: 0`（無點陣圖）、無失效連結。
- 文字物件共 22 個：13 個 `FIELD_*`、7 個 `STATIC_*`（3 個公司／網址固定文字＋4 個背面標語）、2 個 `PROOF_*`。固定素材以 `ASSET_*` 命名。物件總數 322（Path 240、Compound Path 13、Group 22、Layer 7、Line 16、Rectangle 2、Type 22）。

---

## 2. 字體與顏色

### 2.1 字體（只准以下品牌字重）

| 字體 | 字重 | 母版用途（v3） |
|---|---|---|
| Noto Sans TC | Bold | 中文姓名、中文職銜（roles_zh）、辦事處中文名、back 標語「自在共融」 |
| Noto Sans TC | Regular | 中文地址、中文註冊名稱 |
| Noto Sans TC | Thin | **未使用**（仍屬品牌允許字重；v1/v2 曾用於「自在共融」，v3 依用戶手改版用 Bold） |
| Roboto | Bold | 英文姓名、英文職銜（roles_en）、英文辦事處名、標語英文 |
| Roboto | Regular | 學歷／資格、英文地址、電話／傳真／手機／電郵／網址、英文註冊名稱、proof 標題／規格 |

- 母版內**沒有** Myriad Pro、Play、Adobe Ming Std 等非品牌字體（舊卡字體已全部替換）。
- `vectorcraft-cli info` 驗證（v3）：實際使用 4 個字重（Noto Sans TC Bold／Regular；Roboto Bold／Regular），全部 `status: exact`、`missing: false`、`missingGlyphs: 0`、`warnings: []`。
- 中文（Noto Sans TC）依指引文字規格用 **tracking 50**（背面標語除外，用 100）；英文（Roboto）用 **tracking 0**。
- 行距分兩類：
  - **指引固定值**：姓名中文 13pt→leading **16.5pt**（指引 13pt/(16.5pt)）、姓名英文 10pt→leading **14.0pt**（指引 10pt/(14pt)）。此兩項依指引固定值，**不是** 13×1.4（＝18.2）。
  - **其餘字級**：leading ＝ **1.4 × 字級**（7→9.8、6.5→9.1、6→8.4、5.5→7.7、5→7.0）。
  - 姓名縮字 fallback 的 leading 按指引固定值等比換算：中文 **16.5 × size/13**、英文 **14.0 × size/10**（見 §5.1）；姓名為單行 point text，leading 不參與基線定位。
- （Round 22 修正，推翻舊句）指引 page 45 示範圖 artwork 實際內嵌字體只有 **Roboto Light／Bold／Regular、Noto Sans TC Bold／Regular／Black、Play Bold**（objstm 實證）；先前以為的 Roboto Medium／Noto DemiLight／Thin 及 tracking 4–56 等，實為示範圖**橙色 legend callout 標註文字**（非卡片 artwork）。母版依同頁文字規格（Bold／Regular、中文 tracking 50、英文 tracking 0），見 §9.1 #14／§9.3 #10。

### 2.2 顏色（CMYK，全部 Device CMYK）

| 名稱 | C | M | Y | K | 用途 |
|---|---:|---:|---:|---:|---|
| 品牌深灰 K80 | 0 | 0 | 0 | 80 | 姓名、學歷、地址、電話／傳真／手機／電郵／網址、註冊名稱（依指引 page 45） |
| 品牌橙 | 0 | 65 | 90 | 0 | 職銜、辦事處名（依指引 page 45「65M 90Y」） |
| 深灰 K85（素材原色） | 0 | 0 | 0 | 85 | 固定品牌素材：logo 深灰部分、QR code（沿用舊卡原 CMYK，不重新調色） |
| 淺藍（素材原色） | 25 | 0 | 8 | 0 | 背面 quote mark 淺藍對話框 |
| 白 | 0 | 0 | 0 | 0 | 背面標語文字（反白） |
| 黑 K100 | 0 | 0 | 0 | 100 | proof 標題及規格；隱藏裁切框描邊 |
| Registration | 100 | 100 | 100 | 100 | 裁切線 `[Registration]`（四色版都印） |

- 母版色彩模式為 CMYK；沒有 RGB、Lab、spot 或點陣圖。母版文字 fill 統計（v3）：K80 ×12、橙 0/65/90/0 ×4、白 ×4、K100 ×2。
- 舊卡文字用 K85，指引 page 45 列明 **K80**，故文字依指引用 K80；品牌向量素材保留舊檔原色（K85／橙／淺藍）。

---

## 3. 列印規格（依指引 page 45）

- 名片完成尺寸：**90mm（W）× 54mm（H）**；**4C + 4C（雙面四色 CMYK）**；**260gsm white card**（指引列「e-print white card 260gsm」；紙張不在檔內繪製，只作印刷規格）。
- 裁切線：0.3pt `[Registration]`，offset 18pt、長 36pt（沿用舊卡 proof 規格）。
- 字級依指引：姓名中文 13pt／英文 10pt；學歷／註冊名稱中文、英文 6pt／8.4pt；職銜、辦事處名、地址、聯絡中文／英文 7pt／9.8pt。超長時依第 5 節 fallback 規則縮字，仍超即報錯（不得截斷）。
- 母版為 **A4 proof 格式（正／背面同一頁）**，不含獨立 90×54mm 出血畫板；用戶 2026-12-18 已批准不另加 3mm 出血版（見 §9.2）。

---

## 4. 欄位對應表（12 個可變 placeholder + 3 個固定文字；committee 另加 `FIELD_name_title_zh`）

placeholder 寫法：`{{field_name}}`，直接用於文字物件內容。S3 生成器注入時以 `text.setText` 按 placeholder 替換，並依第 5 節調整位置／字級／面積框；固定文字不得替換。**Round 16**：兩個母版已刪 `FIELD_roles_en`／`{{roles_en}}`，只留單一 `FIELD_roles_zh`：staff 文字物件 **21** 個（12 `FIELD_*`、7 `STATIC_*`、2 `PROOF_*`）、committee **22** 個（13 `FIELD_*` 含 `FIELD_name_title_zh`）。

> **BRIEF → 母版欄位對照**：BRIEF 所稱 `role_lines` = 本母版單一 `roles_zh`（Round16：中英混合 1–4 行、行數＝`role_count`）。`org_name_zh`／`org_name_en`／`website` 自 v2 起為固定文字（見 4.4）。

### 4.1 正面卡（Front）— 位置為 local（x, 基線 y）；面積型列框左上（x, top y）及 w×h

| S1 欄位 | Placeholder | 物件名稱 | 圖層 | 字體／字重 | 字級 | 行距 | Tracking | 顏色 | v3 位置 local（基線 y） | 預設／規則（詳見第 5 節） |
|---|---|---|---|---|---:|---:|---:|---|---|---|
| `name_zh` | `{{name_zh}}` | `FIELD_name_zh` | Front - text | Noto Sans TC Bold | 13pt | 16.5pt | 50 | K80 | point x **18.825**、baseline y **29.088** | 單行；與 `name_en` **同一行、同一 baseline**（指引示範）。可用合併寬度 **217.512pt**；fallback 見 5.1 |
| `name_en` | `{{name_en}}` | `FIELD_name_en` | Front - text | Roboto Bold | 10pt | 14pt | 0 | K80 | point、baseline y **29.088**、x **動態**（＝中文名右邊界＋gap 3.601，見 5.1）；母版 placeholder 放 x 107.667 | 與中文名同一行；同一行放不下先按階梯縮字（13/10→12.5/9.5→12/9→11.5/8.5→11/8），仍超才移至第二行 baseline **43.088**（見 5.1） |
| `qualifications` | `{{qualifications}}` | `FIELD_qualifications` | Front - text | 中文：Noto Sans TC Regular；英數：Roboto Regular（混合 run，見 5.2） | 6pt | 8.4pt | 中文 50／英數 0 | K80 | point x **18.825**、baseline y **40.690**（姓名兩行 fallback 時 **54.690**） | 單行、緊接姓名之下；選填，空值→物件文字 `""`；寬度上限 217.512pt；縮 5.5→5.0pt，仍超報錯 |
| `roles_zh` | `{{roles_zh}}` | `FIELD_roles_zh` | Front - text | **mixed-run**：CJK Noto Sans TC Bold tracking 50／非CJK Roboto Bold tracking 0（見 5.3） | 7pt 起，可縮至 5.5pt | 1.4 × 字級（7→9.8） | 中文 50／英文 0 | 橙 0/65/90/0 | 面積框 x **18.825**、top y **58.242**（首基線 **65.242**）、w **217.512pt**、h **39.2pt**（4 行；生成器按實際 n × L） | **Round 16 單一 block**：逐行原文（可中英混合）、最多 4 行；見 5.3。**`FIELD_roles_en`／`{{roles_en}}` 已刪（Round16）** |
| `mobile` | `{{mobile}}` | `FIELD_mobile` | Front - text | Roboto Regular | 7pt | 9.8pt | 0 | K80 | point x **18.825**、baseline y **90.365** | 物件原文 `M {{mobile}}`；空值→整行 `""`（不可留孤立 `M`）；單行上限 217.512pt；縮 6.5→6→5.5pt，仍超報錯。`mobile` 緊接職銜之後（動態位置見 5.3/5.7） |
| `email` | `{{email}}` | `FIELD_email` | Front - text | Roboto Regular | 7pt | 9.8pt | 0 | K80 | point x **18.825**、baseline y **100.165** | 物件原文 `E {{email}}`；必填（空值報錯）；因避開右方 logo（logo 左邊界 x=140.196），單行上限 **119.0pt**；縮 6.5→6→5.5pt，仍超報錯。位置隨職銜／聯絡流（見 5.3/5.7） |
| `website`（固定） | — | `STATIC_website` | Front - text | Roboto Regular | 7pt | 9.8pt | 0 | K80 | point x **42.820**、baseline y **134.059** | 固定文字 `sidebyside.org.hk`（不經 CSV、不得替換）；位於 QR 右側，基線與 QR 底部對齊 |

> **Round 18 委員版對照**：committee 除「稱謂」及「職銜」外，所有 front 欄位座標／字級／字體／tracking 跟 staff v3 一致（見 §5.10）。roles 仍只有單一 `FIELD_roles_zh`（full-width 面積文字；x 19.16、w 232.3；5.5→5.0→4.5、leading 1.4×字級、mixed-run），詳見 §5.9。committee 文字物件共 22 個（13 `FIELD_*`：含 `FIELD_name_title_zh`、`FIELD_roles_zh`；7 `STATIC_*`；2 `PROOF_*`）。

正面固定素材（v3 位置）：
- `ASSET_front_qr_default`：舊卡 QR code 向量，**19.536 × 19.536pt**，local 左上 **(18.824, 114.575)** → global (141.602, 361.381)，K85（對齊指引 QR；與舊卡素材尺寸相同、未重畫）。
- `ASSET_front_logo_lockup`：善導會 + SideBySide + 心形對話標誌，**102.624 × 39.686pt**，local 左上 **(140.196, 100.974)** → global (262.974, 347.780)（右邊界 local 242.820、右邊距 12.30pt，依指引；未重畫）。

### 4.2 背面卡（Back）— 位置為 local（x, 基線 y）；面積型列框左上（x, top y）及 w×h

| S1 欄位 | Placeholder | 物件名稱 | 圖層 | 字體／字重 | 字級 | 行距 | Tracking | 顏色 | v3 位置 local（基線 y） | 預設／規則（詳見第 5 節） |
|---|---|---|---|---|---:|---:|---:|---|---|---|
| `office_zh` | `{{office_zh}}` | `FIELD_office_zh` | Back - text | Noto Sans TC Bold | 7pt | 9.8pt | 50 | 橙 0/65/90/0 | point x **18.825**、baseline y **24.300** | 單行；上限 217.512pt；縮 6.5→6→5.5pt，仍超報錯。擴展規則見 4.3 |
| `office_en` | `{{office_en}}` | `FIELD_office_en` | Back - text | Roboto Bold | 7pt 起 | 9.8pt | 0 | 橙 0/65/90/0 | **面積框** x **18.825**、top y **27.606**（首基線 **34.100**）、w **155.050pt**、h **26.094pt**（最多 **2 行**） | 由 point 改為面積文字，可折 2 行；溢出縮 6.5→6→5.5pt（每次高度＝2 × leading）；仍超報錯（不截斷）。擴展規則見 4.3 |
| `address_zh` | `{{address_zh}}` | `FIELD_address_zh` | Back - text | Noto Sans TC Regular | 7pt | 9.8pt | 50 | K80 | point x **18.825**、baseline y **65.228** | 單行；上限 217.512pt（2027 最長 175.175pt）；縮 6.5→6→5.5pt，仍超報錯 |
| `address_en` | `{{address_en}}` | `FIELD_address_en` | Back - text | Roboto Regular | 7pt | 9.8pt | 0 | K80 | **面積框** x **18.825**、top y **68.534**（首基線 **75.028**）、w **165.0pt**、h **19.6pt**（最多 2 行） | 自動折行、最多 2 行；Round 12 框寬由 217.512 改回 **165.0**（固定二行斷點：`Room 603, Duke of Windsor Social Service Building,` ／ `15 Hennessy Road, Wanchai, Hong Kong`）；溢出縮 6.5→6→5.5pt（高度＝2×leading）；仍超報錯 |
| `tel` | `{{tel}}` | `FIELD_tel` | Back - text | Roboto Regular | 7pt | 9.8pt | 0 | K80 | point x **18.825**、baseline y **94.628** | 物件原文 `T {{tel}}`；與 `fax` **同一行、同一 baseline、以 ` | ` 分隔**；空值規則見 5.4；合併行上限 217.512pt；縮 6.5→6→5.5pt，仍超報錯 |
| `fax` | `{{fax}}` | `FIELD_fax` | Back - text | Roboto Regular | 7pt | 9.8pt | 0 | K80 | point baseline y **94.628**、x **動態**（母版 placeholder x 43.516）；物件原文 **`| F {{fax}}`**（前綴含分隔 pipe） | 與 `tel` 同行；生成器按 `tel` 寬度定位（見 5.4）；只有 fax 時去掉 pipe、移至行首；合併行上限 217.512pt；縮字同上 |
| `org_name_zh`（固定） | — | `STATIC_org_name_zh` | Back - text | Noto Sans TC Regular | 6pt | 8.4pt | 50 | K80 | point x **18.825**、baseline y **117.522** | 固定文字 `本會註冊名稱: 香港善導會 (為註冊擔保有限公司)`（不經 CSV、不得替換） |
| `org_name_en`（固定） | — | `STATIC_org_name_en` | Back - text | Roboto Regular | 6pt | 8.4pt | 0 | K80 | **面積框** x **18.825**、top y **120.356**（首基線 **125.922**）、w **217.512pt**、h **19.6pt**（最多 2 行） | 固定文字 `Registered company name: The Society of Rehabilitation and Crime Prevention, Hong Kong (Incorporated with limited liability by guarantee)`；完整 2 行、不截斷（`overflow: false`） |

> **委員版母版背面（Round 12）**：`namecard_master_committee.vectorcraft` 背面文字（`FIELD_office_zh/en`、`FIELD_address_zh/en`、`FIELD_tel`、`FIELD_fax`、`STATIC_org_name_zh/en`）全部採用本章 staff v3 座標（office_zh 24.300／office_en top 27.606、address_zh 65.228／address_en top 68.534、T｜F 94.628、org_name 117.522／120.356）；Round 8 的 −4.90 位移已取消；背面固定素材（quote mark、slogan）相同。

背面固定素材／靜態文字：
- `ASSET_back_quote_mark`：大型橙色 + 淺藍色 SideBySide 引號圖案（向量，未重畫），local 左上 **(178.013, -3.520)** → global (655.947, 243.286)，**78.434 × 105.318pt**（與指引量度 177.996/-3.626、78.47×105.33 相差 ≤0.11pt，沿用舊卡素材）；素材原設計向上出血（超出卡片上裁切邊約 3.5pt），在 A4 proof 上完整顯示，裁切後貼邊裁走。
- `STATIC_slogan_zh`：「自在共融」，**Noto Sans TC Bold** 7.507pt、tracking 100、白色、點文字、baseline global (691.6445, 286.5573)（local 213.710, 39.751）；bounds x 213.710–246.741（右邊界 724.6753 global）。
- `STATIC_slogan_en1/2/3`：「Everyone」／「deserves to」／「belong」，Roboto Bold 6pt、tracking 0、白色、**右對齊（justify right）**；baseline y 與舊卡相同：Everyone anchor x **724.6808**（bounds local 222.0–246.747）、baseline **294.2975**；deserves to anchor x **723.2998**（bounds local 214.024–245.366）、baseline **301.5004**；belong anchor x **724.6813**（bounds local 228.366–246.747）、baseline **308.7033**。三行 baseline 間距 7.2029pt。
- 與指引 page 45 示範對照（示範用 Play Bold 6.002、Noto Sans TC Black 7.507；品牌字體只允許 Noto Sans TC Bold/Regular/Thin＋Roboto Bold/Regular，故用 Roboto Bold 6pt、Noto Sans TC Bold 7.507pt）：示範右邊界 Everyone／belong 在 local 246.75（曾對應 global 724.68），deserves to 在 local 245.37（global 723.30），與本母版 en1/en2/en3 的右邊界 246.747／245.366／246.747 一致；示範基線約低 0.11pt（字型不同），本母版沿用舊卡基線不變。

### 4.3 擴展欄位與不印刷欄位（歷史：批量已於 2026-12-22 取消，不再需要）

> **2026-12-22 最終確認：批量已正式取消**（不再需要、唔使等批准）。以下 `plan_name_*` 等擴展規則保留作歷史／如有需要參考，不會再有批量 gate。

- `plan_name_zh` / `plan_name_en`（S1 schema，2027 committee 全空）：不另設獨立 placeholder。擴展規則：背面標題槽（`FIELD_office_zh` / `FIELD_office_en`）輸出值 = `plan_name_zh/en` 若非空，否則 `office_zh/en`。2027 committee 因 `plan_name` 全空，實際輸出即 `office_zh/en`。
- `unit_code`：不印刷，只在 manifest／命名使用。
- 其他 schema 欄位不印刷於卡面：`card_id`、`year`、`card_type`、`status`、`quantity`、`name_line_raw`、`roles`、`role_count`（用於職銜行數規則）、`notes`。
- 可變文字欄位共 **12 個 placeholder**（Round16）：`name_zh`、`name_en`、`qualifications`、`roles_zh`、`office_zh`、`office_en`、`address_zh`、`address_en`、`tel`、`fax`、`mobile`、`email`；另 3 個固定文字見 4.4；`qr_url` 以 QR 圖形規則處理（第 6 節）。

### 4.4 固定文字（v2 起；非 placeholder，生成器不得替換）

| 物件名稱 | 固定文字（exact 字串） | 圖層 | 字體／字重 | 字級／行距／Tracking | 顏色 | v3 位置 local（x, 基線 y）→ global | 備註 |
|---|---|---|---|---|---|---|---|
| `STATIC_website` | `sidebyside.org.hk` | Front - text | Roboto Regular | 7pt／9.8pt／0 | K80 | point (42.820, 134.059) → global (165.598, 380.865) | 位於 QR 右側 |
| `STATIC_org_name_zh` | `本會註冊名稱: 香港善導會 (為註冊擔保有限公司)` | Back - text | Noto Sans TC Regular | 6pt／8.4pt／50 | K80 | point (18.825, 117.522) → global (496.759, 364.328) | 單行；寬 135.912pt（上限 217.512pt） |
| `STATIC_org_name_en` | `Registered company name: The Society of Rehabilitation and Crime Prevention, Hong Kong (Incorporated with limited liability by guarantee)` | Back - text | Roboto Regular | 6pt／8.4pt／0 | K80 | 面積框 (18.825, 120.356) → global (496.759, 367.162)，w **217.512pt**、h **19.6pt** | 面積型自動折行，完整 2 行（第 1 行 `Registered company name: The Society of Rehabilitation and Crime Prevention,`／第 2 行 `Hong Kong (Incorporated with limited liability by guarantee)`）；`overflow: false` |

- 上述字串內冒號、括號、逗號全部為半形 ASCII，句末無多餘空格。

---

## 5. 排版、欄位注入與 fallback 規則（核心）

> 本節及 §5.9 為現行規則（Round 16 已落實）：v3 時期的提案與後續修改已於 Round 12–16 決定；歷史 v3 提案見 §13（只作紀錄）。母版只實作預設狀態；所有縮字／fallback 由生成器執行，**禁止溢出、禁止截斷、禁止靜默改字**；任何 fallback 必須記錄 exception（manifest）。以下字級階梯有下限，低於下限或仍超即**報錯並停止該卡**。

### 5.1 姓名（同一行優先）

- 預設（指引）：`FIELD_name_zh`（Noto Sans TC Bold，tracking 50）與 `FIELD_name_en`（Roboto Bold，tracking 0）**同一行、同一 baseline y=29.088**。gap＝中文名右邊界至英文名左邊界的水平距離＝**0.277 × 中文字級**（13pt 時 3.601pt，即 Noto Sans TC Bold 一個空格＋tracking 的實測 advance）。
- 生成器注入：
  1. `text.setText(FIELD_name_zh, name_zh)`；`text.setText(FIELD_name_en, name_en)`。
  2. 量度 `FIELD_name_zh` 的 bounds 寬度（`document.inspect` 或等效）；`name_en` 的 x（local）＝18.825 + w_zh + gap。
  3. 檢查合併寬度 = w_zh + gap + w_en ≤ **217.512pt**（內容寬度）。
- 同一行縮字階梯（**先縮字，後分行**）：

| 級 | name_zh 字級 | name_en 字級 | leading（zh／en）＝zh 16.5×size/13、en 14.0×size/10 |
|---:|---:|---:|---|
| 0（預設） | 13pt | 10pt | 16.5／14.0 |
| 1 | 12.5pt | 9.5pt | 15.9／13.3 |
| 2 | 12pt | 9pt | 15.2／12.6 |
| 3 | 11.5pt | 8.5pt | 14.6／11.9 |
| 4（同一行下限） | 11pt | 8pt | 14.0／11.2 |

> 姓名為單行 point text，leading 只用於比例一致性（不參與基線定位；基線固定 29.088／兩行 fallback 43.088）。表內 leading 由指引固定值 16.5／14.0 等比縮放、單調遞減（對應 §2.1）。

  由第 0 級起逐級試，第一個合併寬度 ≤217.512pt 者採用；gap 隨中文字級用 0.277 × 字級。若第 4 級仍超 → 進入兩行 fallback。記錄 `name_layout: "same_line"` 及所用字級（如縮字則記 `name_sizes`）。
- 兩行 fallback（**同一行第 4 級仍超**）：
  - `name_zh` 保持 13pt、x 18.825、baseline **29.088**；若中文名單獨 13pt >217.512pt，依次縮 12.5→12→11.5→11pt（leading 按 16.5×size/13），仍超報錯。
  - `name_en` 移至第二行：x 18.825、baseline **43.088**（＝29.088＋14.0），字級由 10pt 起按 **10→9.5→9→8.5→8pt**（下限 8pt）縮至寬度 ≤217.512pt；仍超報錯。leading 按 §2.1 姓名比例（14.0×size/10），tracking 不變（zh 50、en 0）。
  - 其下欄位位移：**`FIELD_qualifications` 基線改為 54.690**（＋14.0）；職銜區（roles）維持指引錨點（首基線 65.242、框 top 58.242），見 5.3；QR／website／logo 不動。
  - 記錄 `name_layout: "two_line_fallback"`、`name_sizes`（zh／en）、原因（same-line 各級寬度）於 manifest（`warnings` 或 `exceptions` 欄，建議 `name_layout_note`）。
- 2027 實測（VectorCraft 量度，非生成卡）：15/17 人同一行（14 人 13/10；C14 需第 4 級 11/8、實測寬 209.5pt）；C04、C10 需兩行 fallback（C04 英文名 9.5pt、C10 英文名 10pt，均單行 fit 217.512pt）。C04、C10 兩行時 `qualifications` 基線 54.690、職銜首基線仍 65.242（與 qualifications 視覺間距約 2.1pt，緊湊但無重疊）。

### 5.2 學歷／資格 `qualifications`（中文＋英文混合一行，面積不需）

- 位置：point x 18.825、baseline **40.690**（姓名兩行 fallback 時 54.690）。字級 6pt、leading 8.4pt、K80。
- **混合 run 規則**（指引：中文 Noto Sans TC Regular 6pt/tracking 50、英文 Roboto Regular 6pt/tracking 0）：
  - 生成器以 `text.setText(FIELD_qualifications, value)`，然後以 `text.setRangeStyle` 按 UTF-8 byte range 對每個連續 **CJK 字元段**（Unicode CJK Unified Ideographs、CJK 標點）套 `font: Noto Sans TC, style: Regular, tracking: 50`；其餘字元（拉丁字母、數字、ASCII 標點、空格）套 `font: Roboto, style: Regular, tracking: 0`；全部維持 size 6、color K80（`paint.setFill` 於 setRangeStyle 後重套 CMYK K80 一次，確保全部 run CMYK）。
  - 母版 `FIELD_qualifications` 預設為單一 Roboto Regular run（placeholder `{{qualifications}}` 全屬 ASCII）；只要 placeholder 名稱 `{{qualifications}}` 存在。
  - 若生成器暫未能做混合 run：整個欄位 fallback 為單一字體——值含 CJK → Noto Sans TC Regular 6pt tracking 50；否則 Roboto Regular 6pt tracking 0；記錄 exception。位置／字高不變；影響：純中文或純英文值完全符合指引，中英混合值只有其中一種字體（非指引示範的混合效果）。
- 寬度：單行上限 **217.512pt**；溢出縮 **5.5→5.0pt**（下限 5.0pt；tracking 50／0 不變），仍超報錯。空值（2027 有 14/17 空）→ `text.setText(..., "")`、保留物件及位置（不影響其他欄位）；`qualifications` 為選填。
- 2027：有值 3 人（C02 `JP`、C07 `MH`、C16 `Barrister-at-law`，全部 ASCII，6pt 最寬 40.576pt），其餘 `""`。

### 5.3 職銜 `roles_zh`（Round 23：單一 block、中英混合、1–3 行、框＝帶3 虛線界；Round 23b：字級 ladder 7.0（n≤2）/6.5（n=3）；Round 23c：准許動態框高、硬約束＝墨跡底 ≤ 85.109）

> **Round 16（用戶：「職銜不用區分中英文，用戶自行排版」）**：取消 `roles_en` 第二 block、取消「中英文行數相同」配對；同一個 block 逐行原文直出（**不拆 `" - "`、不 join、不加 `- ` 前綴**），不設左右欄。

- 欄位：單一 `FIELD_roles_zh`（area text）＋ payload `roles_zh` string。輸入 lines **1–3 行**（Round 23 起；**4 行不受理 → 422 `GenerationError`**），中英混合任意；必填；**不再有「中英文行數相同」validation**。
- 字體：**mixed-run**（照 qualifications 做法）——CJK 段（`is_cjk_char`）→ **Noto Sans TC Bold tracking 50**；非CJK 段（拉丁、數字、ASCII 標點、空格）→ **Roboto Bold tracking 0**；同 size。母版 placeholder 單一 style（Noto Sans TC Bold）；generator 注入後用 `text.setRangeStyle` 分段 set。
- **Round 23c 框高與硬約束（Chief D-03 裁決，§9.2 D13）**：staff roles 框 x 18.825、w 217.512、top **59.731 固定**（＝帶3 頂），**框高動態 `h = n × leading`**（n=1 9.8／n=2 19.6／n=3 27.0；框底 n=3 為 **86.731**，超帶3 底 85.109 約 **1.622pt**，屬**不列印外框超界、墨跡未超界**）。**硬約束：① 行數上限 3（4 行 → 422）；② 渲染墨跡底 ≤ 85.109（帶3 底）**；x／w／top 不得改，框高為唯一允許動態值。QA 像素實測（真新 staff 母版 `32673B8D…`，n=3 6.5/9.0）：動態 h 27.0 三行墨跡 60.484–84.688 全喺帶3 內、無截字；固定 h 25.378 會**完全裁走第 3 行**（`vectorcraft-cli document.preflight` 報 `overflow` id 339、PDF 匯出 warning「text past the end of the frame isn't drawn」、PNG diff 3,959px 正落第 3 行）。故 Round 23 曾訂「框固定 h 25.378、框不得超出帶3」**已明文撤銷**，不還原固定框。
- **Round 23 幾何（2026-12-26 用戶批核方案甲「帶界＝文字框規格」，套用 D5′「roles 文字框＝帶3 虛線界、撤銷已接受偏離」；框高部分由 Round 23c D13 修訂）**：正面帶界（page 45 向量重量）＝18.789／35.990／59.731／85.109／107.822，**帶3＝59.731–85.109（h 25.378）**。字級 **ladder（Round 23b Chief 決定點 2）：n≤2 → 7.0／leading 9.8（跟品牌 legend Title 7/9.8，n≤2 卡零視覺變化）、n=3 → 6.5／leading 9.0**；母版 placeholder keep **6.5／9.0**，生成器按 n 覆寫字級／leading／B0。首基線 **B0＝框 top＋字級**（staff 舊值 58.242＋7.0＝65.242、committee 41.0＋5.5＝46.5 同一規則）：n≤2 → **66.731**（＝59.731＋7.0）、n=3 → **66.231**（＝59.731＋6.5）；directive 原寫 66.731 係 7.0 offset 配 6.5 字級嘅算式誤植，已於 D11 申報、D12 按 ladder 落實。`last = B0 + (n−1)×leading`：n=1 66.731、n=2 76.531（7.0/9.8）、n=3 84.231（6.5/9.0，帶3 內餘 0.878，安全無貼邊）；**n≤3 渲染墨跡全部喺帶3 內**（見上段硬約束）。
- **contact（Round 23，Round 23b Chief 決定點 1 修訂：floor-ladder）**：`mobile_y = max(90.365, last + 8.0)`、`email_y = mobile_y + 9.8`（**ROLES_GAP_MIN 8.0 保留**）——1–2 行 floor 生效＝**90.365／100.165**（母版 placeholder 值，零回歸、毋須移動 M/E 物件）；3 行 last 84.231 對 static M 90.365 淨空 6.134 < 8.0 → **M 92.231／E 102.031**（帶4 85.109–107.822 內）。舊 dynamic ladder 公式（`gap = min(15.323, 102.20−last)`、`E_y = M_y + 9.8 ≤ 112.0`）仍停用；n=4 已 422，舊 E_y 112.0 溢帶4底（107.822）問題一併消失。
- 舊 ladder／contact 公式與「2027 樣本合併 7.0×13／6.5×2／6.0×1／5.5×1」分配只屬歷史（G-01 更正：`6.5×2（C03、C13）` 係縮字分佔非行數——**C13 實為 2 行 @6.5 帶內**；**2027 唯一 4 行個案＝C03**，4 行需 S≤4.730 違 D7，Round 23 起 4 行 422 → **C03 出唔到卡，列為已知結果**，內容改動未獲批）。

### 5.4 聯絡資料（`mobile`、`email`、`tel`、`fax`）

- 位置：M/E 在正面、**Round 23b floor-ladder（Chief 裁決）**：`M = max(90.365, last + 8.0)`、`E = M + 9.8`（ROLES_GAP_MIN 8.0 保留）——1–2 行 **90.365／100.165**（floor 生效）、3 行 **92.231／102.031**；舊「動態 y 見 5.3／5.7」嘅 min-gap 公式撤銷（floor-ladder 見 5.3）；T/F 在背面固定 baseline **94.628**。M/E/T/F 全部 Roboto Regular 7pt、leading 9.8、tracking 0、K80。
- 物件原文：`FIELD_mobile` = `M {{mobile}}`；`FIELD_email` = `E {{email}}`；`FIELD_tel` = `T {{tel}}`；`FIELD_fax` = `| F {{fax}}`（**v3 起 fax 物件自帶分隔 pipe 前綴**）。
- **T｜F 同一行規則**（同一 baseline 94.628、同一行）：
  - tel 與 fax 都有值：`FIELD_tel` text = `T {tel}`；`FIELD_fax` text = `| F {fax}`；`FIELD_fax` x（local）＝18.825 + w(FIELD_tel bounds) + **1.736pt**（Roboto Regular 7pt 一個空格 advance）。視覺：`T +852 2352 3398 | F +852 2321 7900`。
  - 只有 tel（fax 空）：`FIELD_tel` = `T {tel}`；`FIELD_fax` text = `""`（不顯示；不可留 `|`）。
  - 只有 fax（tel 空）：`FIELD_tel` = `""`；`FIELD_fax` text = `F {fax}`（**去掉 pipe 前綴**）；`FIELD_fax` x = 18.825（行首）。
  - 兩者皆空：兩個物件 text 均為 `""`（不顯示；不留孤立前綴／pipe）。
  - 合併行寬度上限 **217.512pt**（tel 寬 + 1.736 + fax 寬）；超寬：兩者一併縮 **6.5→6.0→5.5pt**（gap＝0.248×字級；tel 7pt 時 1.736pt），仍超報錯。
  - 空值判斷：value 去除空白後為空字串即視為空。`tel`／`fax` 為選填（2027 17/17 有值：tel 56.496pt、fax 56.325pt；合併行 118.002pt ≤217.512pt，7pt fit）。
- **mobile**：單行、物件原文 `M {mobile}`；`mobile` 空 → 整行 `""`（不可留孤立 `M`；2027-C01 空）。單行上限 217.512pt；超寬縮 6.5→6.0→5.5pt，仍超報錯。2027 有值者最寬 58.567pt（7pt）。
- **email**：單行、物件原文 `E {email}`；必填（空值報錯）。上限 **119.0pt**（避開右方 logo：logo 左 x=140.196；email 基線 100.165 的字底約 101.9，逾 140.196 會壓 logo）；超寬縮 6.5→6.0→5.5pt，仍超報錯。2027：C11（`christineleung@ALSC-chambers.com`）7pt 121.563pt 超限 → 6.5pt 112.88pt fit；其餘 16 人 7pt（最寬 C16 109.843pt）fit。
- **M/E 與職銜的垂直流（Round 23b floor-ladder）**：`M_y = max(90.365, last + 8.0)`、`E_y = M_y + 9.8`——1–2 行等於母版位置 90.365／100.165（毋須移動物件）；3 行 `M`/`E` 物件 y 同步下移至 92.231／102.031（舊 min-gap 公式不恢復）；QR（top 114.575）、website、logo 同樣固定。
- **Round 19 委員版 contact**：恢復 R16／Kwan 底部錨定——`mobile_y=max(94.57,last+8.0)`、`email_y=mobile_y+10.62`、`email_y≤112.866`；x18.825；master placeholder **94.57／105.19**；短 roles 固定 94.57／105.19，長 roles 才下移；詳見 §5.9；QR/logo 不變。

### 5.5 背面 `office_zh`／`office_en`／`address_zh`／`address_en`

- `office_zh`：point、baseline 24.300、7pt；單行上限 217.512pt；超寬縮 6.5→6.0→5.5pt，仍超報錯；必填（空值報錯）。
- `office_en`：**面積文字**、框 (18.825, 27.606)、w **155.050**、h **26.094**、首基線 34.100；最多 **2 行**。生成器 `text.setText`；若 `text.areaOptions` 回報 overflow → 依次試 6.5、6.0、5.5pt，並把面積框高度設為 **2 × leading**（7.0→19.6、6.5→18.2、6.0→16.8、5.5→15.4；寬度 155.05 不變），每次檢查 overflow；仍超報錯（不得截斷）。必填（空值報錯）。2027：`Head Office`（全部 17 人，7pt 36.911pt）fit；示範字串（Chuk Yuen Revival Hub…，47 字）於 7pt 折 2 行 fit。
- `address_zh`：point、baseline 65.228、7pt；上限 217.512pt；超寬縮 6.5→6.0→5.5pt，仍超報錯。2027：175.175pt fit。
- `address_en`：**面積文字**、框 (18.825, 68.534)、w **165.0**、h **19.6**、首基線 75.028；最多 2 行。溢出 → 縮 6.5→6.0→5.5pt（高度＝2×leading：19.6／18.2／16.8／15.4），仍超報錯。2027 標準地址於 7pt 折 2 行：`Room 603, Duke of Windsor Social Service Building,` ／ `15 Hennessy Road, Wanchai, Hong Kong`（兩行完整、無截斷）；實測行 1 墨跡右邊界 local 178.04、行 2 143.84（框右界 183.825）；同一 y band 橙色引號墨跡左界 215.92／223.11，無重疊。委員版母版同一框寬及座標。

### 5.6 固定文字（不縮、不換）

- `STATIC_website`、`STATIC_org_name_zh`、`STATIC_org_name_en` 內容固定，不經 CSV、不縮字；`STATIC_org_name_en` 面積框 217.512×19.6pt 於 6pt／8.4pt leading 完整 2 行（實測 `overflow: false`、`fitScale: 1.0`），不得截斷。

### 5.7 正面垂直流總結（生成器）

1. `name_zh` baseline **29.088** 固定；`name_en` 同一行（同 baseline）或兩行 fallback（baseline **43.088**）——見 5.1。
2. `qualifications` baseline＝**40.690**（同一行姓名）或 **54.690**（兩行姓名 fallback）；空值保留空行位置（字串 `""`）。
3. `roles_zh` 單一 block：**框 x18.825／w217.512／top 59.731 固定，框高動態 `h = n × leading`（Round 23c 准許；n=3 → 27.0、框底 86.731 超帶3 1.622pt 但不列印）；硬約束＝渲染墨跡底 ≤ 85.109（帶3 底）＋行數上限 3（4 行 422）**、字級 ladder **n≤2 → 7.0／9.8／B0 66.731；n=3 → 6.5／9.0／B0 66.231**——見 5.3（母版 placeholder keep 6.5/9.0，生成器按 n 覆寫字級／leading／B0／框高；不得改 x／w／top，不得還原固定 h 25.378 以免裁走第 3 行）。
4. `mobile` baseline＝`max(90.365, last + 8.0)`、`email` baseline＝mobile＋**9.8**（Round 23b floor-ladder）：1–2 行＝**90.365／100.165**（毋須移動 M/E 物件）、3 行＝**92.231／102.031**。
5. QR 素材、`STATIC_website`、logo 素材位置固定（不隨文字移動）。
6. 任何欄位超限／報錯即停止該卡並在 manifest 記錄（不得產出截斷卡）。

### 5.8 其他通用規則

- 所有縮字階梯只可逐級遞減，不可跳級加大或低於下限；不得改字體、顏色、tracking（中文 50／英文 0 固定）、行距（一般 1.4×字級；姓名用指引固定值 16.5／14.0，縮字按 §5.1 比例）。
- 空值（`qualifications`、`mobile`、`tel`、`fax`）保留物件，文字設 `""`；其余可變欄（`name_zh`、`name_en`、`roles_zh`、`office_zh`、`office_en`、`address_zh`、`address_en`、`email`）為 schema 必填，空值報錯（Round16 起 roles 只一個 `roles_zh`）。
- 報錯格式建議：`card_id`、`field`、嘗試字級、量度寬／高、可用上限；寫入 manifest `errors` 並停止該卡。
- Exception 記錄建議：manifest 每卡加 `layout`／`exceptions`（`name_layout`、`name_sizes`、`roles_layout`、`roles_size`、欄位縮字清單）。
- 禁止：文字溢出、截斷、靜默改寫內容、把超長文字自行拆行（roles 1 項＝1 行的硬保證；address_en／office_en 只可按面積框自動折行）。

### 5.9 委員版（committee）Round 18–19：單一 roles block（保留委員版自己一套）

- 母版：`FIELD_roles_en` 已刪；只保留 **`FIELD_roles_zh`**（id 369）一個 area text；**Round 23 收窄**：x local **18.825**（global 141.603）、w **217.512**（同 staff；前值 x19.16／w232.3，右界 251.46→236.337 對齊帶線右界）；frame h 40.0、top 41.0（首基線 46.50）、placeholder `{{roles_zh}}` 不變；placeholder 預設 Noto Sans TC Bold 5.5／leading 10／tracking 50／橙 0/65/90/0。**roles 跨帶（帶2 起）為明文例外（documented exception，Round 23 批核，套用 D8′「帶界＝文字框界、committee 跨帶為明文例外」）：唔迫入帶3——強制入帶3 會令 17/17 全爆；contact 錨定公式不變。**
- 單一 block 原文逐行（1–4 行、可中英混合）；無 roles_en／無中英行數配對；字體 mixed-run（CJK Noto Sans TC Bold tracking 50；非CJK Roboto Bold tracking 0）；`L=1.4×S`；ladder 5.5→5.0→4.5。
- **B0（Round 18 新基準，base 46.50）**：

  | 條件 | B0 |
  |---|---:|
  | 無 quals、姓名一行 | **46.500** |
  | 有 quals（qual baseline 40.690） | **50.690**（＝40.690＋10.0；quals shift +4.19） |
  | 姓名兩行 fallback、無 quals（name_en baseline 43.088） | **53.718**（shift +7.218；＝43.088＋10.63） |
  | quals ＋ 姓名兩行（qual baseline 54.690） | **64.690**（＝54.690＋10.0；避免 quals→roles 重疊；非 46.5＋4.19＋7.218＝57.908） |

  - `last=B0+(n−1)L`；frame top=B0−1.000×S；h=n×L；n=總行數。
  - 2027 rows：C01/C03/C13 B0=46.5；C04/C10 B0=53.718；C16 B0=50.69（17 人無 both）。
- **fit 條件（逐 S；Round 19 恢復 R16 contact）**：area width 232.3 `overflow:false`（每行 ≤232.3、不折行）＋ contact fit：`mobile_y=max(94.57, last+8.0)`、`email_y=mobile_y+10.62`、`email_y≤112.866`；第一個通過即用；全唔過 → 422 `GenerationError`。
- **Contact 錨定（Round 19）**：`FIELD_mobile` x18.825 baseline=94.57（短 roles 固定）；`FIELD_email` x18.825 baseline=105.19；只有 `last>86.57` 才下移（M=max(...)、E=M+10.62）；master placeholder 94.57／105.19；email 底≤114.575（QR top 淨空）；QR top 114.575、logo top100.974／left140.196 不變。
- **2027 17 人（mixed-run 合併 single block）**：全部 **5.5pt**（max width 208.57≤232.3）；舊兩欄 CSV 經 hybrid 合併後 lines 2–4（role_count1→2行、2→4行、3→3行、4→4行）。例：C01 3行 last61.9→M94.57/E105.19；C03 4行 last69.6→M94.57/E105.19；C04 4行 B053.718 last76.818→M94.57/E105.19；C13 4行 last69.6→M94.57/E105.19；C16 4行 B050.69 last73.79→M94.57/E105.19；全部 fit、0 error。若 both guard 且4行5.5（last87.79）→ M95.79／E106.41 仍 fit（≤112.866）。

### 5.10 委員版（committee）Round 18–19：非稱謂／職銜欄位對齊員工版 v3（contact 除外錨定）

| 項目 | staff v3 | committee（Round 18） |
|---|---|---|
| `name_zh` | x18.825、baseline29.088、13pt Noto Bold tracking50、K80、leading16.5 | **同 staff** |
| `name_title_zh` | 冇獨立 field；併入姓名 13pt（與 name_zh 去重、不自動拆） | **保留**：`FIELD_name_title_zh` 10pt Noto Bold tracking50、緊接中文名（x=name_zh 右邊界＋gap0，baseline29.088） |
| `name_en` | 同行 dynamic x（gap=0.277×中文字級）、baseline29.088；兩行 fallback baseline43.088 x18.825；10pt Roboto Bold tracking0 | **同 staff**；有稱謂時 en 於 title 後 gap3.60（title 規則不變），無稱謂時 gap=0.277×中文字級；兩行 fallback 43.088 |
| `qualifications` | x18.825、baseline40.690／兩行54.690、6pt mixed-run、K80、max width217.512 | **同 staff** |
| `STATIC_website` | Roboto Regular 7pt／9.8pt、K80、(42.820,134.059) | **同 staff**（原6.5 Bold已改） |
| `mobile` | x18.825、Roboto Regular7／9.8、K80；master placeholder90.365；max width217.512；**Round 23b floor-ladder `max(90.365,last+8.0)`** | **Round19 錨定**：placeholder **94.57**；`max(94.57,last+8.0)`（§5.9） |
| `email` | x18.825、Roboto Regular7／9.8、K80；master placeholder100.165；max width119.0；**Round 23b floor-ladder `M+9.8`** | **Round19 錨定**：placeholder **105.19**；`mobile+10.62`、`≤112.866`（§5.9） |
| `roles_zh` | **Round 23／23c**：x18.825/w217.512/top 59.731 固定、**框高動態 `h=n×leading`**（n=3 → 27.0、框底 86.731 不列印外框超 1.622pt）/Round 23b 字級 ladder 7.0（n≤2）/6.5（n=3）、leading 9.8/9.0、B0 66.731/66.231/1–3 行（4行 422）、**硬約束墨跡底 ≤ 85.109** | **保留委員版**：x18.825/w217.512（Round 23 收窄）/B0 base46.50/5.5、leading 10/**跨帶明文例外**（§5.9） |
| 背面（office/address/tel-fax/org/slogan/quote） | staff v3 | **同 staff**（Round 12 已對齊，本輪 diff 0） |

- 量度：兩母版 `document.json` 比對，Round 18 只有 `FIELD_name_title_zh`（只在 committee）、`FIELD_roles_zh`（frame/字級不同）、`FIELD_name_en` x（title 造成）不同；Round 19 再加 `FIELD_mobile`／`FIELD_email` y（committee 94.57／105.19 vs staff 90.365／100.165；x18.825 相同）。其餘文字 node 的座標／font／size／leading／tracking／fill 一致（diff 0）；fixed art／back 不變。`vectorcraft-cli info`：committee warnings[]、objects322、fonts4 exact、missingGlyphs0。

---

## 6. QR 佔位規則（`qr_url`）

- 母版在正面左下已嵌入固定 QR 向量 `ASSET_front_qr_default`（19.536 × 19.536pt，local (18.824, 114.575)，K85），來源為 2027 舊卡 PDF（舊卡印刷網址 `sidebyside.org.hk` 旁之 QR）；與指引 page 45 示範 QR 位置／尺寸一致（量度 19.537pt、local 18.824/114.575）。此素材是從舊卡抽出的固定向量，不是重新繪製。
- S1 2027 資料 `qr_url` 全部空白（issue I-08）→ **2027 生成時沿用 `ASSET_front_qr_default` 不變**，不要自行生成新 QR 或改動位置。
- 日後如用戶確認新 `qr_url`（非空）且與現有 QR 不同：生成器須以該 URL 重新產生 QR 向量（建議版本 ≥ 21×21 modules、容錯 M、K100 於白底、保留 quiet zone），放在同一 19.536pt 方形位置並隱藏／替換 `ASSET_front_qr_default`；若生成器未能產生可靠 QR，必須**報錯**。
- `STATIC_website`（固定文字）在 QR 右側 (42.820, 134.059)，與 QR 相鄰但獨立；v2 起固定，不由資料替換。

---

## 7. 固定向量素材清單（由舊 PDF 抽取，未重畫）

| 物件名 | 來源 | 尺寸（pt） | v3 位置（local 左上 → global） | 顏色（CMYK） | 備註 |
|---|---|---|---|---|---|
| `ASSET_front_logo_lockup` | 2027 舊卡 PDF（`Committee member_Angie CHUNG - 2027.pdf`）選取 logo 群組，`document.serialize` 匯出 SVG 再嵌入 | 102.624 × 39.686 | (140.196, 100.974) → (262.974, 347.780) | K85、0/65/90/0、25/0/8/0、白 | 善導會 + SideBySide + 心形標誌；向量路徑，非點陣；右邊界 local 242.820（右邊距 12.30pt，依指引） |
| `ASSET_front_qr_default` | 同上，舊卡 QR 群組 | 19.536 × 19.536 | (18.824, 114.575) → (141.602, 361.381) | K85 | 193 個向量模組；見第 6 節 |
| `ASSET_back_quote_mark` | 同上，背面橙色 + 淺藍引號圖案群組 | 78.434 × 105.318 | (178.013, -3.520) → (655.947, 243.286) | 0/65/90/0、25/0/8/0 | 向上出血（超出上裁切邊約 3.5pt）；向量路徑；位置沿用舊卡素材（與指引量度差 ≤0.11pt） |

- 素材原檔（SVG，供參考／重建）存於 `master\assets\`：`logo_lockup_front.svg`、`qr_default.svg`、`back_quote_mark.svg`。母版已內嵌，不依賴此資料夾。
- 素材 SVG 匯出自 CMYK 文件，SVG 本身只支援 RGB；嵌入母版後已逐一路徑重新套用上述 CMYK 值，母版內無 RGB 填色。匯出 PDF 的實際填色只有：K85、橙 0/65/90/0、淺藍 25/0/8/0、白、K80、K100、Registration。
- 母版 `images: {}`（沒有連結或嵌入的點陣圖）。

---

## 8. 靜態文字與 Proof 標註

- 卡面固定文字：`STATIC_website`、`STATIC_org_name_zh`、`STATIC_org_name_en`（見 4.4）、`M`／`E`／`T`／`F` 欄位前綴（包含在 `FIELD_mobile/email/tel/fax` 內；`FIELD_fax` 另有 `| ` pipe 前綴）、背面標語（自在共融／Everyone deserves to belong）。
- Proof 標註（`Proof info (static)` 圖層，K100；只保留舊卡原有兩項，不含任何自加標註）：
  - 標題 `SideBySide – Name card`：Roboto Regular 18pt，global (55.127, 54.228)。
  - 規格文字：Roboto Regular 10pt／14pt，global (55.127, 82.728)，內容只有 `Size: 90mm (W) x 54mm (H)` 及 `Colour: 4C + 4C` 兩行。
- 已刪除先前自加的 proof 元素：`Paper: 260gsm white card`、`Proof layout: A4 landscape 297 x 210 mm`、`Colour: 4C + 4C (CMYK)` 的「(CMYK)」、`Front / 正面`、`Back / 背面` 標籤、頁尾說明及 10 條 view-only 尺規輔助線。
- v3 未新增任何 proof 標註、尺規或額外圖形；proof 兩個文字物件與 v2 相同。

---

## 9. 與品牌指引 page 45 對照（v3；Round 22 更正示範圖敘述、Round 23 帶界規格）

### 9.1 逐項對照（指引 → v3 母版）

| # | 指引 page 45（示範／文字規格） | v3 母版實際 | 狀態 |
|---:|---|---|---|
| 1 | 名片 90mm (w) × 54mm (h) | 裁切框 255.118×153.071pt（90×54mm） | ✅ |
| 2 | 4C + 4C（CMYK） | 色彩模式 CMYK；文字及外觀填色全 CMYK（無 DeviceRGB） | ✅ |
| 3 | Paper：e-print white card 260gsm | 不繪於卡面；proof 標註保持舊卡 3 項，未自加紙張標註 | ✅（規格記錄） |
| 4 | 姓名：Chinese Noto Sans TC Bold 13pt/(16.5pt)、50 tracking、K80；English Roboto Bold 10pt/(14pt)、K80；示範同一行同一基線 | 同一行同一基線：中文 13pt tracking 50、英文 10pt tracking 0，gap 3.601pt；x=18.825、baseline 29.088；fallback 見 5.1 | ✅ |
| 5 | 學歷／註冊名稱：Chinese Noto Sans TC Regular 6pt/(8.4pt)、50 tracking、K80；English Roboto Regular 6pt/(8.4pt)、K80；示範中英混合一行 | `qualifications` 一行、中文 Noto Regular 6/8.4/50＋英數 Roboto Regular 6/8.4/0（混合 run 介面見 5.2）；baseline 40.690；（註冊名稱在背面 117.522／120.356） | ✅（2027 有值 3 人全為英文，純英數時單一 Roboto run） |
| 6 | 職銜／辦事處名：Chinese Noto Sans TC Bold 7pt/(9.8pt)、50 tracking、65M 90Y；English Roboto Bold 7pt/(9.8pt)、65M 90Y；示範中文一行、英文一行垂直排列 | roles：單一 mixed-run block、逐行直出（**Round 23／23c**：1–3 行、**框 x/w/top＝帶3 虛線界 59.731–85.109、框高動態 `h=n×leading`、硬約束墨跡底 ≤ 85.109**、橙 0/65/90/0；Round 23b 字級 ladder：n≤2 → 7.0/9.8/B0 66.731、n=3 → 6.5/9.0/B0 66.231）；7pt＝legend 值、n≤2 直接沿用，3 行收 6.5 入帶；舊縮字 ladder／兩欄 fallback 已撤銷。office_zh 24.300；office_en 面積框 2 行（首基線 34.100） | ✅（Round 23 帶界規格） |
| 7 | 公司地址／聯絡：Chinese Noto Sans TC Regular 7pt/(9.8pt)、50 tracking、K80；English Roboto Regular 7pt/(9.8pt)、K80 | address_zh 65.228（tracking 50）；address_en 面積 2 行（首基線 75.028、w 165.0）；tel/fax 同行 T + … ｜ F + …（baseline 94.628、單一 pipe、單空格）；mobile/email 在正面（floor-ladder：1–2 行 M 90.365／E 100.165、3 行 M 92.231／E 102.031） | ✅ |
| 8 | 示範垂直節奏：姓名近頂、學歷緊接其下、職銜約 card top + 58pt 開始、聯絡 M/E 緊接 titles、QR+website 左下、logo 右下；後頁 office→address→T｜F→registered name | 正面：name 29.088、quals 40.690、roles 框 top **59.731＝帶3 頂**（首基線 66.231；示範「約 top+58」吻合）、M/E floor-ladder（1–2 行 90.365／100.165；3 行 92.231／102.031）、QR top 114.575、website 134.059、logo top 100.974；背面：office 24.300／34.100、address 65.228／75.028、T｜F 94.628、org name 117.522／125.922 | ✅ |
| 9 | 示範 QR 在左下、website 在其右 | QR local (18.824, 114.575) 19.536×19.536（舊卡向量、未重畫）；website x 42.820、baseline 134.059（與 QR 底對齊） | ✅（尺寸／位置與示範量度一致，差 <0.01pt） |
| 10 | 示範 logo（善導會＋SideBySide＋心形）右下 | logo local (140.196, 100.974)，102.624×39.686；右邊界 242.820（右邊距 12.30pt） | ✅（與示範量度 140.196/100.974/102.621×39.685 一致；舊卡向量未重畫） |
| 11 | 示範背面引號圖案＋「自在共融 / Everyone deserves to belong」 | 引號圖案 local (178.013, -3.520) 78.434×105.318；標語：zh Noto Sans TC Bold 7.507 tracking 100 白（baseline local 39.751）；en Roboto Bold 6pt 白右對齊，baselines local 47.492／54.694／61.897，右邊界 246.747／245.366／246.747 | ✅（位置與示範差約 0.1pt；示範用 Black／Play Bold，受品牌字體限制改用 Bold／Roboto Bold） |
| 12 | Proof：原有標題及規格標註、裁切線；不自加 | 只有 `SideBySide – Name card`、`Size: 90mm (W) x 54mm (H)`、`Colour: 4C + 4C`、16 條 `[Registration]` 裁切線（18pt offset、36pt 長） | ✅（沿用舊卡 proof，與指引頁無衝突） |
| 13 | 示範地址英文折 2 行 | address_en 面積框 w **165.0**、h 19.6：2027 資料折 2 行 `Room 603, Duke of Windsor Social Service Building,` ／ `15 Hennessy Road, Wanchai, Hong Kong`（Round 12 定案；兩行完整） | ✅（位置／字級依指引；Round 12 已按用戶決定固定斷行） |
| 14 | ~~示範 example 字型／tracking：Roboto Medium、Noto DemiLight、tracking 4/13/16/19/21/38/56 等~~（Round 22 推翻前提） | 該等字型／tracking 實為示範圖**橙色 legend callout 標註文字**；artwork objstm 內嵌字體僅 Roboto Light/Bold/Regular、Noto Sans TC Bold/Regular/Black、Play Bold——**無 Roboto Medium、無 Noto DemiLight/ExtraLight/Thin**（21 個 BaseFont 命中核實）。母版依同頁文字規格：Roboto Bold／Regular、Noto Sans TC Bold／Regular、中文 tracking 50、英文 tracking 0 | ✅（前提已更正，結論不變） |
| 15 | 出血：示範只列 90×54mm，未提 3mm 出血 | A4 proof、無獨立出血畫板（用戶 2026-12-18 已批准） | ✅（已批准取捨） |
| 16 | ~~尺規輔助線：無~~（Round 22 推翻前提，改述） | 示範圖 artwork **有**描邊標註元素：**9 條帶界虛線**＋帶框 bracket＋2 條垂直輔助線＋6 條橙 legend leaders＋1 圓標框（2026-12-24 向量重量核實；橙虛線＝legend callout，非版面元素）。母版 guides 仍 0 條：帶界以**規格值**套用於文字框（Round 23 §5.3），不複製示範圖標註 | ✅（示範圖描述已更正；母版不畫線為現行規格） |

### 9.2 已作決定（決策紀錄）

- **D7（v1，2026-12-18 15:48 用戶批准）**：職銜縮字下限 5.5pt；姓名中文 13pt／英文 10pt（當時為分兩行）；Head Office／註冊公司名用 Roboto Bold/Regular；A4 proof 不另加 3mm 出血版；QR 沿用舊卡 QR。
- **D8（v2，2026-12-18 用戶要求）**：`website`、`org_name_zh`、`org_name_en` 改為母版固定文字（`STATIC_website`／`STATIC_org_name_zh`／`STATIC_org_name_en`），其餘 13 個 placeholder 不變；不啟動批量。
- **D9（v3，2026-12-18 16:16 用戶反饋）**：用戶手改母版後仍與品牌指引 page 45 有很大出入，要求按指引修正；只做母版 v3，不得生成 17 張或任何正式卡、不得改凍結 `out\`、不得啟動批量。v3 依指引重修姓名同行、職銜垂直、T｜F 同行、office_en 折行、垂直節奏、qualifications 混合 run、QR／website／logo 位置（見 §9.1）。
- **D10（v3，與用戶手改版的差異處理）**：用戶 16:14 手改版（已備份）相對 v2 有兩處改動：
  1. `STATIC_slogan_zh` 由 Noto Sans TC Thin 改為 **Bold** → **保留**（指引示範「自在共融」用 Noto Sans TC Black，屬較重字重；品牌允許字重只有 Bold／Regular／Thin，Bold 最接近；不與指引衝突）。
  2. `STATIC_slogan_en2` 由 (723.2998, 301.5004) 改為 (724.6813, 301.5568)（右邊界與 en1/en3 對齊）→ **還原為指引／舊卡值 (723.2998, 301.5004)**：指引示範 en2 右邊界 local 245.37（global 723.304），較 en1/en3 右移 1.38pt；用戶手改後偏離指引 1.38pt，故依「保留指引為準」還原，非靜默。
- 其餘 v2 已批准內容不變（固定文字、A4 proof 無出血、QR 沿用舊卡）。
- **D11（Round 23，2026-12-26 02:44 用戶批核方案甲「帶界＝文字框規格」，套用 Layout D5′／D8′）**：
  1. **staff roles 框 x/w/top＝帶3 虛線界**（x18.825、w217.512、top 59.731），**撤銷舊「框底超帶3 12.333pt 為已接受偏離」**；字級 ladder **n≤2 → 7.0／9.8／B0 66.731、n=3 → 6.5／9.0／B0 66.231**（B0＝框頂＋字級；directive 原寫 66.731 係 7.0 offset 配 6.5 舊算式誤植，Layout 已申報；Round 23b 修訂見 D12）；**最多 3 行、4 行 → 422**（4 行需 S≤4.730 違 D7）。*框高部分（原寫固定 h 25.378）已於 Round 23c 由 D13 修訂為動態 `h=n×leading`、硬約束改墨跡底 ≤ 85.109。*
  2. **M/E floor-ladder**（Round 23b Chief 決定點 1 修訂，見 D12）：`M=max(90.365,last+8.0)`、`E=M+9.8`——連帶解決舊 E 112.0 溢帶4問題。
  3. **committee roles 跨帶保留為明文例外**（唔迫入帶3，否則 17/17 全爆）＋**採納收窄 x18.825／w217.512**（2027 最長行 208.57，零影響）。
  4. **C03（2027 唯一 4 行個案；G-01 更正：C13 實為 2 行）唔改文案**（內容改動未獲批）→ C03 出唔到卡（422）列**已知結果**。
  5. **master_rules 落實推翻 §9.1 #14／#16、§9.3 #10、§2.1 舊句**；示範圖**橙 legend callout**（6 leader＋1 圓標框）及 9 條帶界虛線補記入 §9.1 #14／#16／§2.1。全程唔 redeploy、唔出批量。
- **D12（Round 23b 決定點，2026-12-26 Chief 裁決；修訂 D11 #1/#2）**：
  1. **字級 ladder**：n≤2 → 7.0／leading 9.8／B0 66.731（＝框 top＋7.0，跟品牌 legend Title 7/9.8，n≤2 卡零視覺變化）；n=3 → 6.5／leading 9.0／B0 66.231。母版 placeholder keep 6.5／9.0，生成器按 n 覆寫字級／leading／B0——D11 #1「固定 6.5」撤銷。
  2. **M/E floor-ladder**：`M = max(90.365, last + 8.0)`、`E = M + 9.8`（ROLES_GAP_MIN 8.0 保留）——1–2 行＝90.365／100.165 零回歸；3 行 last 84.231 對 static M 90.365 淨空 6.134 < 8.0，M/E 下移 92.231／102.031（帶4 85.109–107.822 內）——D11 #2「完全 static」撤銷。
  3. 其餘 D11 #3/#4/#5 不變；母版檔不動（staff `32673B8D…`、committee `C5D11D9F…`）；全程唔 redeploy、唔出批量。
- **D13（Round 23c，2026-12-26 Chief D-03 裁決；修訂 D11 #1 框高部分）**：
  1. **保留生成器動態框高 `h = n × leading`、框 top 59.731 不改**（x18.825／w217.512 不變）；明文准許動態框高，**硬約束改為「渲染墨跡底 ≤ 85.109（帶3 底）＋行數上限 3（4 行 422）」**。
  2. QA 像素實錘（真新 staff 母版 `32673B8D…`）：n=3 6.5/9.0 動態 h 27.0 三行墨跡 60.484–84.688 全喺帶3 底 85.109 之內、無截字；框底 86.731 屬**不列印外框超界 1.622pt、墨跡未超界**。
  3. 固定 h 25.378 會**完全裁走第 3 行**（CLI preflight overflow id 339、PDF warning「text past the end of the frame isn't drawn」、PNG diff 3,959px 正落第 3 行），不符用戶「甲」帶界＝內容必須完整落帶3 嘅原意；故修 §5.3／§5.7 條文，**唔改返固定框、唔郁兩份母版**；全程唔 redeploy、唔出批量。

### 9.3 其他取捨

1. **職銜排列**：指引示範 1 行中＋1 行英垂直排列；2027 最多 4 行／語言，垂直排列 2n 行在 7pt 下多數放不下，故 v3 訂立垂直優先＋縮字＋兩欄 fallback 的演算法（§5.3）。兩欄 fallback 沿用 v2 已驗證欄寬概念（中文欄 82pt、gutter 6pt、英文欄 129.512pt＝v3 內容寬 217.512−88）。2027 模擬：14 人垂直、3 人兩欄、0 報錯。（**Round 15 已取消兩欄 fallback**：兩版全 full-width lines，見 §5.3／§5.9。）
2. **姓名**：指引示範同一行；2027 有 2 人（C04、C10）同一行即使縮到 11/8 級仍超，故 v3 訂立兩行 fallback（英文第二行 43.088、字級 10→8pt）。其餘 15 人（C14 縮至 11/8 級）同一行。（v3 當時提案；已於後續 Round 採用，現行見 §5.1。）
3. **qualifications 混合 run**：VectorCraft `text.setRangeStyle` 可按 byte range 設定字體／tracking；已實測 CJK 與 ASCII 混合可保留兩個 run（Noto Regular＋Roboto Regular）。母版 placeholder 為純 ASCII，預設單一 Roboto run；生成器注入後重新套 run style。若工具未更新，有單字體 fallback（見 §5.2）。
4. **tel／fax 同一行**：保留 `FIELD_tel`、`FIELD_fax` 兩個物件（13 個 `FIELD_*` 不變）；`FIELD_fax` 文字改為 `| F {{fax}}`，由生成器按 `tel` 寬度定位；空值規則見 §5.4。這是注入介面變更（見 §13）。
5. **office_en 面積文字**：由 point 改為 area（寬 155.05、高 26.094、最多 2 行），對齊指引示範 2 行；縮字時高度＝2×leading。
6. **address_en 框寬**：Round 12 用戶決定由 217.512pt 改回 **165.0pt**（兩個母版），固定二行斷點 `Room 603, Duke of Windsor Social Service Building,` ／ `15 Hennessy Road, Wanchai, Hong Kong`；委員版背面同時統一為 staff v3 座標（不再 −4.90）。
7. **顏色**：指引文字 K80；舊卡文字 K85 → 文字依指引 K80；品牌素材保留舊檔原 CMYK。
8. **背面引號圖案**：沿用舊卡位置及出血（與指引量度差 ≤0.11pt）。
9. **A4 proof**：無独立 90×54 出血畫板（已批准）。
10. **示範圖 vs 文字規格（Round 22 更正，推翻舊敘述）**：示範 artwork **並無** Roboto Medium/ExtraLight、Noto DemiLight/Thin——先前量到嘅係**橙色 legend callout 標註文字**；artwork objstm 內嵌字體僅 Roboto Light/Bold/Regular、Noto Sans TC Bold/Regular/Black、Play Bold。v3／Round 23 以同頁文字規格為準（Bold／Regular、中文 50／英文 0）；原「如用戶想 100% 複製示範需放寬品牌字體限制」結論撤銷——示範 artwork 用字與品牌允許字重無衝突。

---

## 10. 已知限制與歷史待處理（部分已於後續完成；現行見 §0）

- `qr_url` 全部空白（S1 I-08）：沿用舊卡 QR 向量；日後新 URL 確認後依第 6 節替換或報錯。上線前仍需確認舊卡 QR 目標網址。
- `quantity` 空白（I-01）、`office_*`／`address_*`／`tel`／`fax` 資料來自舊 PDF（I-09）等資料 issue 由 S1 管理，非母版職責；v3 未改 `data\`。
- 母版文字依賴本機已安裝 Noto Sans TC（Bold／Regular／Thin）及 Roboto（Bold／Regular）；換機或字體缺失時 `vectorcraft-cli info` 會報 missing／substitute，生成器應中止。
- 母版以 A4 proof 交付，無 3mm 出血畫板（已批准）。
- **欄位注入介面**（歷史）：v3 時期曾要求生成器更新；現行 `tools\generate_namecards.py` 已於 Round 8–16 更新並支援 staff／committee 兩母版、Round16 single roles block 與 mixed-run；舊 v3 初期「未更新前不可用」的字句只屬歷史。
- 2027 模擬（歷史，v3 時期）：當年只用量度軟件量度行寬／字高；現行生成器已按 §5／§5.9 演算法實作，並經 Round 16 local test／QA 驗證（見 `reports\round16_generator_report_2026-12-22.md`、`reports\QA_round16_2026-12-22.md`）。
- 驗證檔（母版）已知非渲染差異：document model 內部分 compound path 成員保留 SVG 匯入時的舊 appearance 記錄（CMYK 61.22/53.69/51.86/35.77 等 legacy 值），但 compound 父層填色已統一 K85；匯出 PDF 檢查只有 CMYK 品牌色（無 DeviceRGB／RGB）。

---

## 11. 驗證結果（2026-12-18 本機實測，v3）

- 母版：`D:\Name Card\_Workflow\master\namecard_master.vectorcraft`（313,755 bytes；SHA-256 `8D681799166EB0FC2E7AD6EACB034C3B57188CF4E3C144F5E3AB0DDD9FAEDF13`；由 CLI 儲存，mtime 2026-12-18 16:41:45）。
- `vectorcraft-cli info`（v3）：
  - artboards **1**（`A4 Proof (front + back)` 841.890×595.276pt）、`colorMode: cmyk`、units Millimeters；`warnings: []`
  - fonts：Noto Sans TC Bold（4 runs）、Noto Sans TC Regular（2 runs）、Roboto Bold（6 runs）、Roboto Regular（10 runs）；全部 `status: exact`、`missing: false`、`missingGlyphs: 0`；無非品牌字體（Noto Sans TC Thin 未使用，仍屬允許字重）
  - kinds：Compound Path 13、Group 22、Layer 7、Line 16、Path 240、Rectangle 2、Type 22；objects 322；images 0
- 母版內容檢查（v3）：
  - 13 個 `FIELD_*`：`FIELD_name_zh`、`FIELD_name_en`、`FIELD_qualifications`、`FIELD_roles_zh`、`FIELD_roles_en`、`FIELD_mobile`、`FIELD_email`、`FIELD_office_zh`、`FIELD_office_en`、`FIELD_address_zh`、`FIELD_address_en`、`FIELD_tel`、`FIELD_fax`；13 個 placeholder 全部存在且對應。
  - 3 個固定文字 exact：`STATIC_website` = `sidebyside.org.hk`；`STATIC_org_name_zh` = `本會註冊名稱: 香港善導會 (為註冊擔保有限公司)`；`STATIC_org_name_en` = `Registered company name: The Society of Rehabilitation and Crime Prevention, Hong Kong (Incorporated with limited liability by guarantee)`；無 `{{...}}` 殘留。
  - 4 個標語（`STATIC_slogan_zh` Noto Sans TC Bold 7.507 tracking 100、`en1/2/3` Roboto Bold 6pt 右對齊；en2 anchor 723.2998／301.5004 已還原）；2 個 `PROOF_*` 不變。
  - 0 個人資料（對 `data\2027_committee_17.csv` 17 人姓名／email／mobile／roles／qualifications／tel／fax 掃描 0 命中）；`images: {}`；doc json 無 `http`；所有文字 fill CMYK（K80 ×12、橙 ×4、白 ×4、K100 ×2）。
- 位置量度（v3，local pt；`document.inspect`）：
  - 正面：name_zh baseline 29.088 x 18.825；name_en 同 baseline、x 107.667（placeholder 狀態：18.825＋85.241＋3.601）；qualifications 40.690；roles_zh 框 (18.825, 58.242) 217.512×39.2；roles_en 框 (18.825, 68.548)；mobile 90.365；email 100.165；website (42.820, 134.059)；QR (18.824, 114.575) 19.536×19.536；logo (140.196, 100.974) 102.624×39.686。
  - 背面：office_zh 24.300；office_en 框 (18.825, 27.606) 155.05×26.094；address_zh 65.228；address_en 框 (18.825, 68.534) **165.0×19.6**（Round 12）；tel 94.628；fax baseline 94.628、x 43.516（placeholder：`T {{tel}}` 寬 22.955＋1.736）；org_name_zh 117.522；org_name_en 框 (18.825, 120.356) 217.512×19.6；back quote mark (178.013, -3.520)；標語不變（zh local x 213.710、top 279.050 global；en1/en2/en3 anchor 724.6808/723.2998/724.6813）。
- 面積文字 overflow（`text.areaOptions`）：
  - `FIELD_roles_zh`／`FIELD_roles_en`：`overflow: false`（框 217.512×39.2）
  - `FIELD_office_en`：`overflow: false`（框 155.05×26.094）
  - `FIELD_address_en`：`overflow: false`（框 165.0×19.6，Round 12）
  - `STATIC_org_name_en`：`overflow: false`、`fitScale: 1.0`（框 217.512×19.6）
- 預覽（由 v3 母版匯出）：
  - `preview\namecard_master_preview.pdf`：48,170 bytes；SHA-256 `784AC9DA335A81AE66CABCA2C524AA10E83F7E42B0F88CD234DE58549FABD9C5`；CLI export warnings `[]`；`info`：1 A4 page（841.890×595.276pt）、colorMode cmyk、4 字重 exact、warnings []；raw PDF：`/DeviceRGB` 0、`/DeviceCMYK` 1、`/Separation` 1、`/Image` 2（只 ProcSet）、字型嵌入；文字層 21 個文字（PDF 匯出把 name 同行合併為 `{{name_zh}} {{name_en}}`、T｜F 合併為 `T {{tel}} | F {{fax}}`）；13 個 placeholder 全部在、3 個固定文字完整、無 `{{website}}`／`{{org_name_zh}}`／`{{org_name_en}}` 舊 placeholder。
  - `preview\namecard_master_preview.png`：91,749 bytes；SHA-256 `900B663DE6052B30C5A63D3A3BCA797B6DC7A33515E018A376AD3C5DB51543DE`；2400×1697 RGBA（透明底，與舊預覽一致）；`preview\` 只保留此 PDF／PNG 一對。
- 2027 fallback 模擬（只用 VectorCraft 量度，未生成卡、未改 `out\`）：見 §5.1／5.3／5.4 結果，全部 17 人可排版（姓名 15 同一行＋2 兩行 fallback；職銜 14 垂直＋3 兩欄 fallback；email 只有 C11 縮至 6.5pt），0 報錯。（Round 15 已取消兩欄，見 §5.9。）
- 與用戶手改版（`archive\namecard_master_userhand_2026-12-18_1614.vectorcraft`）差異：保留 `STATIC_slogan_zh` Bold；還原 `STATIC_slogan_en2` 至指引值 (723.2998, 301.5004)；其餘按指引重修（見 §9.2 D10）。
- 歷史（v1／v2）：v1 2026-12-18 15:21 通過（16 placeholder、5 字重 exact）；v2 15:53 完成（13 placeholder＋3 固定文字、15:51 預覽）；v2 QA Pass（`reports\QA_master_v2_2026-12-18.md`）。v3 未改 `BRIEF.md`、`STATUS.md`、`data\`、`tools\`、`out\`、`reports\`。

### 11.1 Round 15 committee master validation（2026-12-22）

- `D:\Name Card\_Workflow\master\namecard_master_committee.vectorcraft`：**314,664 B**、SHA-256 `C8C72978EC80ABECAC3F648E569F8C524C491286D9F88FF64046F65DFFFC96D1`；`vectorcraft-cli info` warnings `[]`、artboards 1、colorMode cmyk、objects 323、Type 23；fonts Noto Sans TC Bold 5 runs／Regular 2、Roboto Bold 7／Regular 9，全部 exact、missing false、missingGlyphs 0。
- 內容：14 `FIELD_*`（`FIELD_roles_zh`／`FIELD_roles_en` 新增；舊 16 role fields 0）、7 `STATIC_*`、2 `PROOF_*`；placeholder 14 個；其他圖層（Front fixed art、Back fixed art、Back text、crop marks、proof）與 Round 12 master 完全相同（diff 0）。
- 新 roles：`FIELD_roles_zh` id 369／`FIELD_roles_en` id 370；area frame 232.3×40.0；x 141.938（local 19.16）、top 287.806／298.204（local 41.0／51.398）；size 5.5／leading 10／tracking 50／0／CMYK 橙 0/65/90/0；placeholder `{{roles_zh}}`／`{{roles_en}}`。
- 2027 dry-run（generator Round 15）：17/17 OK、0 errors、roles 5.5×16／4.5×1（C03）；C03 last 90.6、mobile 98.6、email 109.22；無 overflow、無重疊。


### 11.2 Round 16 single-block master validation（2026-12-22）

- staff `namecard_master.vectorcraft`: **312,841 B**, SHA-256 `9B15738D46433F4FFA92578CC8710C65DF10C7F633A614413BECFEE3F01B4237`; `vectorcraft-cli info` warnings `[]`, objects 321, Type 21; fonts Noto Sans TC Bold 4／Regular 2、Roboto Bold 5／Regular 10（全部 exact、missing false、missingGlyphs 0）; 21 text objects／12 FIELD／12 placeholder（`roles_en` 0）。
- committee `namecard_master_committee.vectorcraft`: **313,769 B**, SHA-256 `F48CB4262B13EF20671D8DB9945D22491B3044FD8976370E57B2CE207CD5F21F`; warnings `[]`, objects 322, Type 22; fonts Noto Sans TC Bold 5／Regular 2、Roboto Bold 6／Regular 9; 22 text objects／13 FIELD／13 placeholder（`roles_en` 0）。
- 兩個 master 都只剩 `FIELD_roles_zh`（area）一個 roles block：staff id339 x141.603 top305.048 frame 217.512×39.2 size7 leading9.8 tracking50；committee id369 x141.938 top287.806 frame232.3×40.0 size5.5 leading10 tracking50。其他圖層（front fixed art／back／crop／proof）deep equal 前版；只有 `FIELD_roles_en` 被刪。
- 2027 combined single-block dry-run（mixed-run）：staff 7.0×13／6.5×2 C03,C13／6.0×1 C12／5.5×1 C01；committee 5.5×17；0 error。


### 11.3 Round 18 committee master validation（2026-12-22）

- committee `namecard_master_committee.vectorcraft`：**313,631 B**，SHA-256 `C6361FC0E44E749BF2ED39535D989AC2FC7A01E081F3A1F57E0EBC9ECAA89767`；`info` warnings[]、objects322、Type22、fonts Noto TF Bold5/Regular2、Roboto Bold5/Regular10 全部 exact、missingGlyphs0。
- 與 staff master 逐 text-node 比對：only committee=`FIELD_name_title_zh`；expected diffs只餘 `FIELD_roles_zh`（frame 232.3×40 vs 217.512×39.2、size5.5 vs7、leading10 vs9.8）及 `FIELD_name_en` x（placeholder 因 title；generator 無 title 時同 staff）；其餘 14 個同名 text node 全部座標／font/size/leading/tracking/fill 一致（diff 0）；fixed art / back deep equal。
- 量度（local）：name_zh x18.825/y29.088；name_title_zh x59.775(global182.553)/y29.088；name_en x84.375(global207.153)/y29.088；quals x18.825/y40.690；mobile x18.825/y90.365；email x18.825/y100.165；website x42.820/y134.059 Roboto Regular7/9.8。roles 不變 x19.16/w232.3。


### 11.4 Round 19 committee contact validation（2026-12-23）

- committee master：**313,625 B**，SHA-256 `A9565923089E4FB6B18C1D68867F2C3B214474D3C3D61889740155419D313C81`；info warnings[]、objects322、Type22、fonts4 exact、missingGlyphs0。
- 只改 `FIELD_mobile` placeholder y 90.365→**94.57**（global 337.171→341.376）、`FIELD_email` y 100.165→**105.19**（global 346.971→351.996）；x18.825 不變；其餘 Round18 改動、roles、back、fixed art、staff master 不變。
- Committee contact 公式恢復 R16：`M=max(94.57,last+8.0)`、`E=M+10.62`、`E≤112.866`；2027 17人/4樣本角色 last ≤87.79 全部 M94.57／E105.19（只有 extreme both 4行 5.5 last87.79 → M95.79／E106.41）；無 overlap QR（email bottom≤110.93<114.575）。

---

## 12. 檔案清單

| 路徑 | 說明 |
|---|---|
| `D:\Name Card\_Workflow\master\namecard_master.vectorcraft` | 員工版母版（v3＋Round16；單一 `FIELD_roles_zh`；SHA-256 `9B15738D…`，312,841 bytes；Round18 未改） |
| `D:\Name Card\_Workflow\master\namecard_master_committee.vectorcraft` | 委員版母版（Round19；除稱謂／職銜／contact 錨定外跟 staff；SHA-256 `A9565923…`，313,625 bytes） |
| `D:\Name Card\_Workflow\master\archive\namecard_master_userhand_2026-12-18_1614.vectorcraft` | 用戶手改版備份（起點，唯讀；SHA-256 `020477FF…`） |
| `D:\Name Card\_Workflow\master\archive\namecard_master_v1.vectorcraft` | 舊 v1 備份（唯讀） |
| `D:\Name Card\_Workflow\master\archive\round12_2026-12-22\*_pre_round12_*.vectorcraft` | Round 12 改動前備份（staff `8D681799…`／committee `8D5B6500…`，唯讀） |
| `D:\Name Card\_Workflow\master\archive\round15_2026-12-22\*` | Round 15 改動前備份（committee `089D02E7…`／rules，唯讀） |
| `D:\Name Card\_Workflow\master\master_rules.md` | 本規則文件（v3，主檔） |
| `D:\Name Card\_Workflow\master\layout_rules.md` | 與 `master_rules.md` 內容完全相同的同步副本（v3） |
| `D:\Name Card\_Workflow\master\preview\namecard_master_preview.pdf` / `.png` | 母版預覽（由 v3 母版匯出；`preview\` 只有此一對） |
| `D:\Name Card\_Workflow\master\assets\*.svg` | 由舊卡 PDF 抽出的固定向量素材（參考；母版已內嵌） |
| `D:\Name Card\_Workflow\master\work\` | 建立／量度／驗證用的 script 及 log（scratch，非交付） |

---

## 13. 歷史 v3 fallback 規則（歷史紀錄；現行以 §0／§5.3／§5.9 為準）

以下為 v3 時期提出並以 2027 資料模擬的規則，**只作歷史紀錄**；大部分已由 Round 12–16 落實或取代（例如兩欄 fallback 已取消、roles 改單一 full-width block）。**現行規則所有歷史未決事項均已關閉**；任何與 §0／§5.3／§5.9 不同者以現行為準：

1. **姓名同一行縮字階梯**：13/10 → 12.5/9.5 → 12/9 → 11.5/8.5 → 11/8（下限），gap＝0.277×中文字級，合併上限 217.512pt；仍超 → 英文名第二行（baseline 43.088、10→9.5→9→8.5→8pt、x 18.825），qualifications 基線移至 54.690，roles 錨點 65.242 不變。2027 影響：C04、C10 用兩行；C14 同一行縮至 11/8 級。
2. **職銜垂直排列＋縮字**：7.0→6.5→6.0→5.5pt；垂直排列 fit 條件：`M` 基線＝last＋gap、`gap＝min(15.323, 102.20−last) ≥ 8.0`、`E` 基線 ≤112.0（E 字底與 QR 上緣淨空約 0.9pt）。仍超 → 兩欄 fallback（中文欄 82pt、英文欄 129.512pt、gutter 6pt、同一基線／行距）；仍超 → 報錯。2027：垂直 14 人、兩欄 3 人（C01 5.5、C03 6.5、C12 5.5）、0 報錯。（Round 15 已取代：兩版 full-width lines、無兩欄，見 §5.9。）
3. **T｜F 空值與定位**：兩者都有 → `T {tel}` ＋ gap 1.736pt ＋ `| F {fax}`；只有 tel → fax `""`；只有 fax → tel `""`、fax `F {fax}` 於行首（去 pipe）；皆空 → 兩者 `""`；合併上限 217.512pt，縮 6.5→6.0→5.5pt。
4. **qualifications 混合 run**：生成器需要 `text.setRangeStyle`（CJK run → Noto Sans TC Regular tracking 50；其餘 → Roboto Regular tracking 0；size 6、K80）。若工具未及更新：整欄單字體 fallback（含 CJK → Noto Sans TC Regular；否則 Roboto Regular）。
5. **其他欄位上限／縮字**：email 上限 119.0pt（避 logo；縮 6.5→6.0→5.5）；mobile／office_zh／address_zh 上限 217.512pt；office_en 面積 155.05×26.094（2 行，縮 6.5→6.0→5.5，高度＝2×leading）；address_en 面積 165.0×19.6（2 行，同上；Round 12）；qualifications 上限 217.512pt（縮 5.5→5.0）。
6. **address_en 斷行（Round 12 已決定）**：兩個母版框寬改為 165.0pt，2027 地址固定折為 `Room 603, Duke of Windsor Social Service Building,` ／ `15 Hennessy Road, Wanchai, Hong Kong`（兩行完整）；已於 Round 12 定案。
7. **姓名前後兩行 fallback 時 quals→roles 間距**：qualifications 基線 54.690（字底約 56.2）與 roles 首行字頂 58.24 只有約 2.1pt；如覺太貼，可改為壓縮 roles 錨點上移量（例如 roles_top 設 70.24 = 65.24＋5.0；但 C04/C10 的 roles 需縮至 5.5pt）。
8. **工具影響**：`tools\generate_namecards.py` 需要更新（name_en 動態 x、roles 垂直／fallback、tel/fax 同行、office_en 面積文字、quals 混合 run、位置常數全部改為 v3）；在確認及更新工具前不要用舊生成器套 v3 母版。
9. **S1 文件（歷史）**：v3 初期 `data\field_limits.md`／`NameCard_Master.xlsx` 仍以 v2 限制為準；後續已由 Data 更新至現行 Round 16 規格（見 `D:\Name Card\_Workflow\data\field_limits.md`）。
