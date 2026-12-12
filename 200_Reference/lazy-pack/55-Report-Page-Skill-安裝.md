# 55-Report Page Skill 安裝

> 2026-10-17 建立。依外部教材描述的「一頁報告」能力，以自己的話重寫成 Codex／Claude／AntiGravity 三 Agent 共用的 `report-page`；
> HTML 範本、本機存檔伺服器與規格檢查腳本都是本 repo 自行撰寫，不含任何第三方品牌頁尾。
> 2026-12-12 起（0.2.0）改字功能與存檔伺服器整份重寫成「修字模式」：點一段文字開小框改字，頁面結構不可編輯；伺服器改用新的寫回方式、預設埠與歷史資料夾。舊版留下的 `.bak/` 資料夾不會再被使用，可自行移到垃圾桶。

## 這個 Item 解決什麼

Agent 查完資料或做完一輪工作後，最常見的失敗是把幾十件事攤成一長段文字交回來，讀的人得自己重建結構、找差異、猜要決定什麼。

本 Item 安裝 `report-page`：把結果排成一頁可以掃、可以比、可以拍板的單檔 HTML。兩種模式：

- **提案模式**（讀者要選）：決策總表 → 逐項並排對照（真的渲染出來的樣本、每案寫代價）→ 實測數據 → 可複製成品。
- **成果模式**（讀者要驗收）：結果總表 → 前後對照 → 出過的錯（含 Agent 自己的錯）→ 還原方式 → 待辦與待決定。

## 這個 Item 不解決什麼

| 需求 | 用哪個 |
| :-- | :-- |
| 三句話講得完的事 | 直接在對話回答 |
| 文章、貼文、信件等成品草稿 | 寫成 `.md` |
| 正式對外的網站或簡報 | Item 15 `landing-page`、Item 19 `soil-html-deck` |

## 前置條件

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}` 位置。
- Python 3（檢查腳本與本機存檔伺服器只用標準函式庫）。修字模式的瀏覽器行為測試另外需要 Playwright（Python 套件與瀏覽器）；沒有時那組測試顯示 skipped，不影響使用。
- 一個瀏覽器；選配：Playwright 或 Agent 內建瀏覽器，用來自動截圖檢查深淺色與窄螢幕。

## 安裝方式

複製文末「內建 Skill 完整安裝內容」的整段腳本執行。package 只寫入共用主版本，Item 16 與 chezmoi 負責三個 Agent 的原生入口。

## 安裝後的第一次試跑

1. 檢查範本本身：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/report-page/scripts/check_report.py" \
     "{{SYNC_ROOT}}/skills/report-page/assets/report-shell.html"
   ```

   應輸出 `OK`。

2. 對 Agent 說「把這次的工作做成一頁成果報告」，確認它：用範本起手、把檔案放在專案 `100_Todo/drafts/reports/`（沒有 `100_Todo/` 時放 `reports/`）、跑過檢查腳本、對話裡只回檔案位置、重點與下一步。

3. 報告右上角的 ✎ 是修字模式（窄螢幕時在畫面底部）：點在字上就能改，改完按「存檔」（或 ⌘S／Ctrl+S）。需要寫回原檔時，Agent 會替你執行：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/report-page/scripts/serve_report.py" "<報告所在資料夾>"
   ```

   它只聽 `127.0.0.1`（預設埠 8642），只覆蓋資料夾內已經存在的 `.html`，覆蓋前把上一版放進 `_history/`（檔名帶子資料夾與時間，同一秒存兩次也不會互相覆蓋）；只接受這個伺服器自己的頁面送來的寫回請求，別的網站寫不進來；`_history/`、點開頭的檔案與通往它們的連結都不對外提供。埠被占用時加 `--port <別的埠>`。

## 驗證

- `check_report.py` 沒有 FAIL（外部資源、base64 影音、`palt`、深色 token 三處、切換鈕、`<title>`、viewport）。
- 淺色與深色、375px 與桌面寬度都沒有整頁橫向捲動。
- 只看第一屏與圖形，讀者答得出「選哪個／過了沒、為什麼、下一步」。
- 新對話輸入 `$report-page` 或「做一頁給我看」能正確觸發。
- 改過範本或伺服器時：在技能資料夾跑 `python-tools-python -m unittest discover -s tests`，瀏覽器行為測試不可以是 skipped。

## 踩坑修正

- **直接雙擊開啟時存檔是下載一份新檔**，不會覆蓋原檔；要寫回原檔用 `serve_report.py` 開。
- **修字模式只改字**：要刪掉整段、改結構或改程式碼區，交給 Agent。
- **不要用 mermaid**：內嵌執行檔會讓頁面膨脹成好幾 MB，外連又違反離線規格；用 CSS 或 inline SVG。
- **不要開 `font-feature-settings: "palt"`**：全形標點會被壓窄。
- **要交出去的資料夾先清掉 `.DS_Store`、`_history/`、`__pycache__/`**，`.gitignore` 擋不住複製與壓縮。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`report-page`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- report-page ----
mkdir -p "{{SYNC_ROOT}}/skills/report-page"
# report-page/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/report-page/SKILL.md" <<'AGENT_LAZYPACK_REPORT_PAGE_SKILL_MD_0E95F5A366'
---
name: report-page
description: "觸發：做一頁給我看、比較這幾個方案、提案報告、成果報告、驗收報告。輸出單檔可離線的視覺化 HTML。"
metadata:
  short-description: 把研究、方案比較或成果做成一頁視覺化 HTML
  version: "0.2.0"
  last-updated: "2026-12-12"
---

# 一頁報告（report-page）

資訊多到用講的會漏、用文字排會亂時，把結果排成**一頁可以掃、可以比、可以拍板**的 HTML。單一檔案，雙擊就開，不用伺服器也不用網路。

最常見的失敗不是資料不夠，而是把幾十件事攤成一長段文字交回去，讀的人得自己重建結構、找差異、猜要決定什麼。這個 skill 把那份工作做掉。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。

## 何時使用

- 要從幾個方案中選一個，差別在**長相**（版面、配色、字級、元件樣式）或在成本、授權、風險。
- 查完一輪資料，有多個選項要並排比較（工具、廠商、價格、路線）。
- 有前後數字要對照（量測、試算、效能、成本）。
- 一次改了很多東西，要交代做了什麼、驗了什麼、還剩什麼。
- Agent 剛做完一輪研究、比較或改版，要交代結果給人判斷。

## 何時不要用

- 三句話講得完：直接在對話裡講。
- 文章、貼文、電子報、信件這類成品草稿：寫成 `.md`。
- 純步驟、純清單、單一決策紀錄：寫成 `.md`。
- 要正式對外發布的網站或簡報：改用 `landing-page`、`soil-html-deck` 等對應 skill。

## 必要輸入

- **這頁要回答的問題**：讀者看完要「選哪個」還是「驗收過了沒」。決定不了模式就先問。
- **資料與證據**：實測數字、來源連結、截圖以外的可重現量法。沒有證據的數字不進報告。
- **讀者**：預設是懂自己的工作、但不想先讀技術名詞的人。
- **存放位置**：見〈存放與交付〉。

## 兩種模式

### 提案模式（讀者要選）

依序排四段：

1. **決策總表**：每列「項目｜狀態｜一句話結論」。狀態只用四種：`定案`、`待你決定`、`暫停`、`已上線`。讀者掃完這張表就知道哪幾段要細看。
2. **逐項對照**：每個項目一組並排卡片，「現況」對「方案 A／B／C」。現況卡寫問題出在哪，不寫「舊版」；每張方案卡都寫代價。比較的是長相時，卡片裡放**真的用 CSS 渲染出來的樣本**，不放截圖、不用形容詞。
3. **判準與數據**：表格或圖表，數字全部實測（量法見 `references/visual-patterns.md`〈實測〉）。
4. **可直接複製的成品**：設定值、CSS、指令或 prompt，附複製按鈕。

### 成果模式（讀者要驗收）

依序排五段：

1. **結果總表**：「項目｜改成什麼｜驗證結果」。
2. **前後對照**：有數字就放數字，例如 `2.6s → 0.9s`。
3. **出過的錯**：包含 Agent 自己犯的錯——錯在哪、影響多久、怎麼發現、驗證怎麼補強。只報好消息的成果報告沒有參考價值。
4. **還原方式**：備份在哪、怎麼退回。
5. **待辦與待你決定**：沒做完的、需要人拍板的。

## 讀者看到的順序

預設用白話：先講「做什麼 → 為什麼 → 會得到什麼」，術語第一次出現時先翻成白話再附原名，例如「收到留言時的通知（webhook）」。白話不等於刪掉風險或條件。

| 層級 | 讀者要看懂什麼 | 呈現 |
| :-- | :-- | :-- |
| 第一屏 | 這是什麼、走到哪、下一步 | 一句結論＋3～5 個狀態＋至少一個視覺錨點（KPI、流程、對照卡或圖），直接可見 |
| 主流程 | 事情怎麼一步步發生 | 3～7 步，每步寫「做什麼 → 得到什麼」，直接可見 |
| 決策與風險 | 為什麼這樣選、什麼情況不能做 | 保留代價、限制、數字與未完成狀態，直接可見 |
| 技術細節 | 程式、API、設定、除錯過程、長段證據 | 收進原生 `<details>`，預設關閉 |

收合規則：

- `<summary>` 寫「打開會看到什麼」，不寫「更多資訊」。一個 `<details>` 只回答一個問題。
- **會改變決策的資訊不准收**：價格、成本、權限、風險、驗證結果、未完成狀態、停損條件都放第一層。
- 全部收合時，讀者仍說得出這頁在做什麼、目前狀態、主流程與下一步。

## 依資料形狀選呈現方式

先看資料本來的形狀，再決定畫什麼；表格是精確證據，不是唯一的呈現方式。

| 內容出現 | 優先用 |
| :-- | :-- |
| 2 個以上步驟或階段 | 流程條 |
| 2 個以上數字要比 | KPI 卡加 CSS 長條 |
| 2～3 個方案 | 並排卡片（放真樣本）；4 個以上或欄位多改用表格 |
| 3 個以上時間點或版本 | 時間軸 |
| 前後狀態或分流 | before／after 對照、泳道 |
| 網狀關係、迴圈、象限 | inline SVG（不要用 mermaid，理由見 reference） |

元件寫法、長報告的側邊目錄、中文排版與字型子集、版面禁忌都在 `references/visual-patterns.md`。起手式直接用 `assets/report-shell.html`，它已經內建深淺色 token、切換鈕、流程條、KPI、長條、對照卡、收合、複製區與修字模式。

## 硬性規格

標 ✓ 的由 `scripts/check_report.py` 自動檢查，其餘要自己看。

- ✓ **單一檔案**：CSS 內嵌，不載入外部的 CSS、JS、字型或圖片網址（指向來源的 `<a>` 連結可以）。音檔、影片、大圖放同層 `assets/<日期>_<主題>/` 用相對路徑，不要 base64 內嵌，並在頁尾註明移動時要一起帶走。
- ✓ **深淺色都能看**：色彩 token 定義在 `:root`、`@media (prefers-color-scheme: dark)`（加 `:root:not([data-theme="light"])` 防護）與 `:root[data-theme="dark"]` 三處，而且頁面上有切換鈕，預設跟隨系統。不要做成兩個檔案。被比較的對象本身是淺色網站時，樣本區固定淺色底並註明。
- ✓ **不開 `font-feature-settings: "palt"`**：全形標點會被壓窄，跟其他頁擺在一起明顯不一致。
- ✓ 有 `<title>` 與 viewport 設定。
- **不准整頁橫向捲動**：表格、程式碼與寬內容各自包 `overflow-x: auto`，用 375px 寬實際看一次。
- **樣本是真的渲染**，數字是真的量過，每個方案都有代價，最後有可複製的成品。
- **不掛別人的品牌**。顏色、字型照〈個人風格優先序〉；使用者在 knowledge 裡有自己的頁尾（例如 visual identity 檔）就照用，沒有就不放頁尾品牌行。
  <!-- 2026-12-07 改指向〈個人風格優先序〉前的寫法：使用者在 knowledge 裡有自己的品牌色或頁尾（例如 visual identity 檔）就照用；沒有就不放頁尾品牌行。 -->

## 修字模式

報告交出去之後，最常回來的要求是「這個詞換一下」「這句太硬」。這種事讓讀的人自己動手最快，所以範本預設帶修字功能。

- **怎麼用**：`assets/report-shell.html` 右上角 ✎ 進出修字模式（窄螢幕時按鈕排在畫面底部）。修字只作用在 `<main>` 裡的文字，報告內容要放在 `<main>` 裡。要點在字上才會開小框，點空白處沒有反應；Enter 完成、Esc 取消、點頁面其他地方也算完成。改過之後「存檔」鈕會一直留著並帶一個圓點，直到存好為止；也可以按 ⌘S／Ctrl+S。
- **改得到什麼**：一次只改一小段文字的字，標籤、表格列、圖表這些結構都碰不到，按錯鍵頂多改壞那幾個字；貼進來的格式或標記也只會變成純文字。一句話中間夾了粗體或標籤時，前、中、後是三段，各點各改。不能改的有：程式碼區（`pre`、`code`）、按鈕、SVG 圖裡的字、表單欄位、保留原始換行的段落（`white-space: pre*`），以及加了 `data-no-fix` 的區塊；要刪整段、改結構或改這些地方，交給 Agent。
- **存的是什麼**：當下頁面整理過的一份：不含修字小框與提示、不含深淺色的指定（`<html>` 上的 `data-theme` 一律拿掉，回到跟隨系統），摺疊區維持開檔時的狀態，不換行空白與全形空白原樣保留。第一次存檔後，瀏覽器會把標記寫成它的標準寫法（例如 `data-copy` 變成 `data-copy=""`），內容不變，之後靜態頁每次存檔都一致。兩種情況要先知道：頁面裡若有程式在載入後產生內容，產生出來的東西會被一起存進去；瀏覽器外掛（翻譯、深色、文法檢查）往頁面塞的東西也會。修字時用沒有這類外掛的視窗，存完用 `check_report.py` 再看一次。
- **寫回原檔**：替使用者執行 `python3 scripts/serve_report.py <報告資料夾>`（預設埠 8642，被占用時加 `--port <別的埠>`），把它印出的網址給使用者；子資料夾裡的報告也會列出。它只聽 `127.0.0.1`，只覆蓋資料夾裡已經存在的 `.html`，覆蓋前把上一版放進 `_history/`（檔名帶子資料夾與時間，不會互相蓋掉）；`_history/`、點開頭的檔案與通往它們的連結都不對外提供。它是給看報告與改字用的：檔案整個讀進記憶體、不支援影片拖曳播放需要的分段讀取，大型影音請直接開檔看。
- **寫不回去時**：直接雙擊開檔（網址是 `file://`）、伺服器拒絕，或頁面不是從這台電腦的 `127.0.0.1`／`localhost` 開的（這種情況不會送出寫回請求），都會改成下載一份新檔，原檔不變；提示會留在畫面上直到點掉，而且仍算「未存檔」，關頁面前瀏覽器會再問一次。
- **不要留修字的頁面**：會公開給外部的頁面（讀者不該看到編輯按鈕）、字數一變版面就跑掉的列印稿、內容全是數字而且要和原始資料一致的表。刪掉 `data-fix-toggle` 與 `data-fix-keep` 兩顆按鈕即可，其餘功能照常。
- **交付前**：真的開一次修字模式，每一區各點一段文字確認改得到，存檔後看一次檔案。

## 存放與交付

- 檔名用 `YYYY-MM-DD_主題.html`，日期用當地日期。專案有 `100_Todo/` 時放 `100_Todo/drafts/reports/`（定稿可移到 `100_Todo/projects/<任務名>/`）；沒有就放目前專案的 `reports/`，並告訴使用者路徑。用 `ls` 確認檔案真的在那裡。
- 一定要留一份在本機；只存在聊天或雲端的頁面，換個對話就找不回來。
- 要交給別人的資料夾，先清掉 `.DS_Store`、`__pycache__/`、`_history/`、`*.tmp`，刪除用垃圾桶（macOS `trash`），不要 `rm -rf`。`.gitignore` 擋不住複製、壓縮或上傳。
- 對話裡只回三件事：檔案位置（或連結）、三行內的重點、下一步。不要把報告內容再講一遍。

## 停止條件

- 三句話講得完，或內容其實是成品草稿：不做頁面，直接回答或寫 `.md`。
- 關鍵數字量不到：標「未實測」並說明缺什麼，不要填推算值。
- 素材含未去識別化的個資、客戶資料或未公開價格：先去識別化（`deid`），再做頁面。
- 要公開發布或寄給外部的人：先取得使用者同意。

## 驗收標準

- `python3 scripts/check_report.py <檔案>` 沒有 FAIL。
- 淺色與深色都親眼看過（或截圖），375px 與桌面寬度都沒有整頁橫向捲動。
- 只看第一屏與圖形，讀者答得出「選哪個／過了沒、為什麼、下一步」。
- 每個樣本是真的渲染、每個數字有量法、每個方案有代價、最後有可複製成品。
- 檔案落在說好的位置，對話只回位置、重點與下一步。

## 三 Agent 執行

- 共用步驟：用 `assets/report-shell.html` 起手，寫完跑 `scripts/check_report.py`，再用瀏覽器看淺色、深色與窄螢幕。改了範本或 `scripts/serve_report.py` 之後跑 `python-tools-python -m unittest discover -s tests`：其中 `test_fix_mode_browser.py` 用 Playwright 開真瀏覽器測修字與存檔，沒有 Playwright 時會顯示 skipped，那就不算測過。
- Codex adapter：用可用的瀏覽器工具或 `playwright` skill 截圖檢查；需要寫回原檔時用 `scripts/serve_report.py`。
- Claude adapter：同上；Claude Code 桌面版可用內建瀏覽器預覽。使用者要一個可分享的私人連結時，可另外發布成 Artifact，但本機檔仍要留一份。
- AntiGravity adapter：用內建瀏覽器開啟本機檔檢查；寫回原檔同樣用 `scripts/serve_report.py`。
- Fallback：沒有瀏覽器工具時，用系統預設瀏覽器打開檔案，請使用者確認深淺色切換，並在回報中寫明這一步沒有自動化驗證。
- 驗證：三個 Agent 交出的都是同一種單檔 HTML，`check_report.py` 結果相同。
AGENT_LAZYPACK_REPORT_PAGE_SKILL_MD_0E95F5A366

# report-page/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/report-page/agents/openai.yaml" <<'AGENT_LAZYPACK_REPORT_PAGE_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "一頁報告"
  short_description: "把研究、方案比較或成果做成一頁可離線的視覺化 HTML"
  default_prompt: "Use $report-page to turn these findings into a one-page offline HTML report the reader can scan and decide from."
AGENT_LAZYPACK_REPORT_PAGE_AGENTS_OPENAI_YAML_DEB9755D27

# report-page/assets/report-shell.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/assets/report-shell.html")"
cat > "{{SYNC_ROOT}}/skills/report-page/assets/report-shell.html" <<'AGENT_LAZYPACK_REPORT_PAGE_ASSETS_REPORT_SHELL_HTML_DC615C12A5'
<!doctype html>
<!-- report-page shell: copy, rename, replace the sample content -->
<html lang="zh-Hant" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="color-scheme" content="light dark">
<meta name="viewport" content="initial-scale=1, width=device-width">
<title>報告標題</title>
<style>
/* color tokens are declared three times: light default, system dark, manual dark */
:root{
  --bg:#f6f5f1; --card:#ffffff; --text:#23241f; --muted:#686961; --rule:rgba(0,0,0,.12);
  --accent:#1f6f78; --accent-soft:rgba(31,111,120,.10); --ok:#2f7a3d; --warn:#a1551c; --stop:#8a3b3b;
  --lift:0 1px 2px rgba(0,0,0,.05),0 6px 18px rgba(0,0,0,.05);
}
@media screen and (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    --bg:#161714; --card:#1f201c; --text:#e8e7e1; --muted:#a3a39a; --rule:rgba(255,255,255,.13);
    --accent:#6cc3cb; --accent-soft:rgba(108,195,203,.13); --ok:#7fc58b; --warn:#e3a46d; --stop:#e08f8f; --lift:none;
  }
}
:root[data-theme="dark"]{
  --bg:#161714; --card:#1f201c; --text:#e8e7e1; --muted:#a3a39a; --rule:rgba(255,255,255,.13);
  --accent:#6cc3cb; --accent-soft:rgba(108,195,203,.13); --ok:#7fc58b; --warn:#e3a46d; --stop:#e08f8f; --lift:none;
}

*{box-sizing:border-box}
body{margin:0;color:var(--text);background:var(--bg);
  font:16px/1.75 -apple-system,BlinkMacSystemFont,"PingFang TC","Noto Sans TC","Microsoft JhengHei",sans-serif}
main{margin:0 auto;max-width:880px;padding:40px 16px 64px}
header{padding-right:44px}
h1{margin:0 0 6px;font-size:1.75rem;line-height:1.35}
h2{margin:40px 0 12px;font-size:1.2rem}
p{margin:0 0 12px}
.meta{margin-bottom:20px;font-size:.85rem;color:var(--muted)}
.lede{font-size:1.08rem}
.scroll{overflow-x:auto}

/* one shared surface; components only add spacing */
.surface{background:var(--card);border-radius:12px;border:1px solid var(--rule)}
.raised{box-shadow:var(--lift)}

table{width:100%;border-collapse:collapse;font-size:.92rem}
th,td{padding:9px 10px;text-align:left;vertical-align:top;border-bottom:1px solid var(--rule)}
th{font-weight:600;color:var(--muted);white-space:nowrap}

/* status chips: colored text plus a hairline, never a filled block */
.chip{display:inline-block;padding:1px 8px;border:1px solid currentColor;border-radius:999px;
  font-size:.78rem;line-height:1.4;white-space:nowrap}
.chip.decided{color:var(--ok)} .chip.pending{color:var(--warn)}
.chip.paused{color:var(--muted)} .chip.live{color:var(--accent)} .chip.stop{color:var(--stop)}

.kpis{display:grid;gap:12px;margin:16px 0;grid-template-columns:repeat(auto-fit,minmax(150px,1fr))}
.kpi{padding:14px 16px}
.kpi b{display:block;font-size:1.6rem;line-height:1.2}
.kpi span{font-size:.84rem;color:var(--muted)}

/* process strip: one grid row, stages and arrows alternate */
.stages{display:grid;grid-auto-flow:column;grid-auto-columns:max-content;gap:6px;align-items:stretch;width:max-content}
.stages .stage{display:grid;place-items:center;min-width:88px;padding:8px 14px;font-size:.87rem;text-align:center}
.stages .stage.now{font-weight:700;border-color:var(--accent);background:var(--accent-soft)}
.stages .next{align-self:center;color:var(--muted)}

.bars{display:grid;gap:8px;margin:12px 0}
.bar{display:grid;gap:10px;align-items:center;grid-template-columns:7.5em 1fr 4.5em;font-size:.88rem}
/* the bar length is the custom property --share on the track, e.g. style="--share:35%" */
.bar .track{height:10px;border-radius:999px;background:linear-gradient(to right,var(--accent) var(--share,0%),var(--accent-soft) var(--share,0%))}
.bar .val{text-align:right;color:var(--muted);font-variant-numeric:tabular-nums}

.cards{display:grid;gap:14px;margin:14px 0;grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}
.card{padding:16px;border-radius:14px}
.card h3{margin:8px 0;font-size:1rem}
.card .sample{margin:10px 0;padding:12px;overflow-x:auto;border:1px dashed var(--rule);border-radius:10px}
.card .cost{font-size:.86rem;color:var(--muted)}

.timeline{margin:12px 0;padding:0 0 0 18px;list-style:none;border-left:2px solid var(--rule)}
.timeline li{position:relative;margin:0 0 12px;padding-left:6px}
.timeline li::before{content:"";position:absolute;left:-25px;top:.62em;width:10px;height:10px;
  border:2px solid var(--accent);border-radius:50%;background:var(--card)}

details{margin:12px 0;padding:10px 14px}
details summary{font-weight:600;cursor:pointer}
details[open] summary{margin-bottom:8px}

.copy{position:relative;margin:14px 0}
.copy .head{display:grid;grid-template-columns:1fr auto;gap:8px;align-items:center;padding:6px 12px;
  font-size:.8rem;color:var(--muted);border-bottom:1px solid var(--rule)}
.copy pre{margin:0;padding:12px 14px;overflow-x:auto;font:13px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace}
.copy button{padding:1px 10px;font:inherit;font-size:.78rem;color:var(--accent);cursor:pointer;
  border:1px solid var(--accent);border-radius:999px;background:none}

/* page tools sit outside <main>; the wording-fix tools are described in SKILL.md */
.tool{position:fixed;z-index:20;right:14px;min-width:36px;height:36px;padding:0 8px;font:inherit;font-size:15px;line-height:1;
  cursor:pointer;color:var(--text);border:1px solid var(--rule);border-radius:18px;background:var(--card)}
.tool.theme{top:14px}
.tool.fix{top:58px}
.tool.keep{top:102px;display:none;font-size:.82rem;font-weight:600;color:var(--card);background:var(--accent);border-color:var(--accent)}
.tool[aria-pressed="true"]{color:var(--card);background:var(--accent);border-color:var(--accent)}
body.fixing .tool.keep,body.unsaved .tool.keep{display:block}
body.unsaved .tool.keep::after{content:"●";margin-left:4px;font-size:.6rem;vertical-align:middle}
body.fixing main{cursor:text}
.fix-box{position:absolute;z-index:30;margin:0;padding:3px 6px;resize:none;overflow:hidden;color:var(--text);
  border:2px solid var(--accent);border-radius:6px;background:var(--card);box-shadow:var(--lift)}
.fix-note{position:fixed;z-index:30;left:14px;bottom:14px;max-width:min(560px,calc(100vw - 28px));padding:6px 14px;
  font-size:.84rem;cursor:pointer;color:var(--accent);border:1px solid var(--accent);border-radius:14px;background:var(--card)}
/* narrow screens: the tools become one row along the bottom so they never sit on the text */
@media (max-width:640px){
  header{padding-right:0}
  main{padding-bottom:112px}
  .tool.theme,.tool.fix,.tool.keep{top:auto;bottom:14px}
  .tool.fix{right:58px}
  .tool.keep{right:102px}
  .fix-note{bottom:60px}
}
/* in between, the page is wider than a phone but the tools would still sit on the content column */
@media (min-width:641px) and (max-width:1040px){main{padding-right:68px}}
@media print{.tool,.fix-box,.fix-note{display:none}}

footer{margin-top:48px;padding:14px 0 0;font-size:.82rem;color:var(--muted);border-top:1px dashed var(--rule)}
</style>
</head>
<body>
<button class="tool theme" type="button" data-theme-toggle aria-label="切換淺色或深色">◐</button>
<button class="tool fix" type="button" data-fix-toggle aria-pressed="false" aria-label="修字模式：點文字直接改" title="修字模式">✎</button>
<button class="tool keep" type="button" data-fix-keep aria-label="把修改存回檔案">存檔</button>

<main>
  <header>
    <h1>報告標題：一句話說出這頁要讀者決定或驗收什麼</h1>
    <div class="meta">YYYY-MM-DD｜提案報告｜資料截至 YYYY-MM-DD</div>
    <p class="lede">一句話結論：推薦哪一個、為什麼、下一步是什麼。</p>
  </header>

  <!-- first screen: decision table plus one visual anchor -->
  <section class="scroll surface">
    <table>
      <thead><tr><th>項目</th><th>狀態</th><th>一句話結論</th></tr></thead>
      <tbody>
        <tr><td>項目 A</td><td><span class="chip pending">待你決定</span></td><td>要選的是什麼、差在哪</td></tr>
        <tr><td>項目 B</td><td><span class="chip decided">定案</span></td><td>已經決定的理由</td></tr>
        <tr><td>項目 C</td><td><span class="chip paused">暫停</span></td><td>先不做的原因</td></tr>
      </tbody>
    </table>
  </section>

  <div class="kpis">
    <div class="kpi surface raised"><b>0.9s</b><span>改版後載入時間（實測）</span></div>
    <div class="kpi surface raised"><b>−65%</b><span>相對於現況</span></div>
    <div class="kpi surface raised"><b>3</b><span>待你決定的項目</span></div>
  </div>

  <h2>主流程</h2>
  <div class="scroll">
    <div class="stages">
      <div class="stage surface">收集資料</div><span class="next">→</span>
      <div class="stage surface now">比較三個方案</div><span class="next">→</span>
      <div class="stage surface">你選一個</div><span class="next">→</span>
      <div class="stage surface">實作與驗收</div>
    </div>
  </div>

  <h2>逐項對照</h2>
  <div class="cards">
    <div class="card surface raised">
      <span class="chip paused">現況</span>
      <h3>問題出在哪</h3>
      <div class="sample">把現況真的渲染在這裡</div>
      <p class="cost">問題：具體寫哪裡不好</p>
    </div>
    <div class="card surface raised">
      <span class="chip live">方案 A</span>
      <h3>方案名稱</h3>
      <div class="sample">把方案真的渲染在這裡</div>
      <p class="cost">代價：一定要寫</p>
    </div>
  </div>

  <h2>判準與數據</h2>
  <div class="bars">
    <div class="bar"><span>現況</span><div class="track" style="--share:100%"></div><span class="val">2.6s</span></div>
    <div class="bar"><span>方案 A</span><div class="track" style="--share:35%"></div><span class="val">0.9s</span></div>
  </div>

  <details class="surface">
    <summary>打開看量測方式與原始數據</summary>
    <p>寫清楚用什麼工具、在哪個環境、量了幾次。</p>
  </details>

  <h2>可直接複製的成品</h2>
  <div class="copy surface">
    <div class="head"><span>settings.css</span><button type="button" data-copy>複製</button></div>
    <pre>/* 可以直接貼上的成品 */</pre>
  </div>

  <footer>移動這個檔案時，同層的 assets/ 資料夾要一起帶走（沒有就刪掉這行）。</footer>
</main>

<script>
(function () {
  "use strict";
  var page = document.documentElement;
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };

  /* ===== light or dark ===== */
  var THEME_KEY = "onepage.colour";
  var DARK_QUERY = "(prefers-color-scheme: dark)";
  function remembered() {
    try { return window.localStorage.getItem(THEME_KEY); } catch (blocked) { return null; }
  }
  function remember(name) {
    try { window.localStorage.setItem(THEME_KEY, name); } catch (blocked) { /* storage is off */ }
  }
  function systemIsDark() {
    return typeof window.matchMedia === "function" && window.matchMedia(DARK_QUERY).matches;
  }
  function shownTheme() {
    var chosen = page.getAttribute("data-theme");
    if (chosen === "dark" || chosen === "light") return chosen;
    if (systemIsDark()) return "dark";
    return "light";
  }
  (function () {
    var earlier = remembered();
    if (earlier === "dark" || earlier === "light") page.setAttribute("data-theme", earlier);
  })();
  document.querySelector("[data-theme-toggle]").onclick = function () {
    var next = shownTheme() === "dark" ? "light" : "dark";
    page.setAttribute("data-theme", next);
    remember(next);
  };

  /* ===== copy buttons ===== */
  var copyButtons = document.querySelectorAll("[data-copy]");
  var copyLabels = [];
  function putOnClipboard(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
    return new Promise(function (resolve, reject) {
      var holder = document.createElement("textarea");
      holder.setAttribute("data-transient", "");
      holder.style.cssText = "position:fixed;top:0;left:0;opacity:0";
      holder.value = text;
      document.body.appendChild(holder);
      holder.select();
      var copied = false;
      try { copied = document.execCommand("copy"); } catch (unsupported) { copied = false; }
      holder.remove();
      if (copied) resolve(); else reject(new Error("copy refused"));
    });
  }
  each(copyButtons, function (button, index) {
    copyLabels[index] = button.textContent;
    button.onclick = function () {
      var code = button.closest(".copy").querySelector("pre");
      var restore = function () { button.textContent = copyLabels[index]; };
      putOnClipboard(code.innerText).then(
        function () { button.textContent = "已複製"; window.setTimeout(restore, 1500); },
        function () { button.textContent = "複製失敗，請手動選取"; window.setTimeout(restore, 2500); }
      );
    };
  });

  /* ===== wording fixes =====
     In fix mode a click on a piece of text opens a small box over it. Only that one text node
     changes, and only its characters: the page structure is never editable, so nothing can be
     deleted or restyled by accident. What gets saved is a cleaned copy of the page, sent back
     to scripts/serve_report.py when the page came from it, otherwise handed over as a download. */
  var content = document.querySelector("main");
  var fixToggle = document.querySelector("[data-fix-toggle]");
  var keepButton = document.querySelector("[data-fix-keep]");
  if (!content || !fixToggle || !keepButton) return; /* a page may ship without the fix tools */
  var OFF_LIMITS = "script,style,svg,button,pre,code,textarea,input,select,[data-no-fix]";
  var GAPS = /[ \t\r\n\f]+/g; /* ordinary spacing only: no-break and full-width spaces are content */
  var foldedAtLoad = [];
  each(document.querySelectorAll("details"), function (fold, index) { foldedAtLoad[index] = fold.open; });
  /* edits counts every change; savedAt is the count that is safely on disk */
  var fix = { on: false, box: null, node: null, edits: 0, savedAt: 0, sending: null, noteTimer: 0 };

  function unsaved() { return fix.edits !== fix.savedAt; }
  function showUnsaved() { document.body.classList.toggle("unsaved", unsaved()); }

  /* brief notes fade; results of a save stay until the reader taps them away */
  function notify(message, stays) {
    var old = document.querySelector(".fix-note");
    if (old) old.remove();
    window.clearTimeout(fix.noteTimer);
    var note = document.createElement("div");
    note.className = "fix-note";
    note.setAttribute("data-transient", "");
    note.setAttribute("role", "status");
    note.textContent = stays ? message + "　（點一下關閉）" : message;
    note.onclick = function () { note.remove(); };
    document.body.appendChild(note);
    if (!stays) fix.noteTimer = window.setTimeout(function () { note.remove(); }, 3500);
  }

  function tidy(text) {
    return text.replace(GAPS, " ").replace(/^ | $/g, "");
  }

  function textUnder(x, y) {
    var node = null;
    if (document.caretPositionFromPoint) {
      var spot = document.caretPositionFromPoint(x, y);
      node = spot && spot.offsetNode;
    } else if (document.caretRangeFromPoint) {
      var caret = document.caretRangeFromPoint(x, y);
      node = caret && caret.startContainer;
    }
    if (!node || node.nodeType !== Node.TEXT_NODE || !tidy(node.nodeValue)) return null;
    var owner = node.parentElement;
    if (!owner || !content.contains(owner) || owner.closest(OFF_LIMITS)) return null;
    /* text whose line breaks are kept as written cannot go through a one-line box */
    if (/^pre|^break-spaces/.test(window.getComputedStyle(owner).whiteSpace)) return null;
    /* the caret lookup snaps to the nearest text; accept it only when the click was on the text */
    var span = document.createRange();
    span.selectNodeContents(node);
    var hit = false;
    each(span.getClientRects(), function (r) {
      if (x >= r.left - 3 && x <= r.right + 3 && y >= r.top - 3 && y <= r.bottom + 3) hit = true;
    });
    return hit ? node : null;
  }

  function openBox(node) {
    closeBox(true);
    var span = document.createRange();
    span.selectNodeContents(node);
    var area = span.getBoundingClientRect();
    var look = window.getComputedStyle(node.parentElement);
    var box = document.createElement("textarea");
    box.className = "fix-box";
    box.setAttribute("data-transient", "");
    box.setAttribute("aria-label", "修改這段文字；Enter 完成，Esc 取消");
    box.value = tidy(node.nodeValue);
    box.style.font = look.font;
    box.style.letterSpacing = look.letterSpacing;
    var room = document.documentElement.clientWidth;
    var width = Math.min(Math.max(area.width + 44, 180), room - 16);
    var left = Math.max(8, Math.min(area.left, room - width - 8));
    box.style.width = width + "px";
    box.style.left = (left + window.scrollX) + "px";
    box.style.top = (area.top + window.scrollY - 5) + "px";
    document.body.appendChild(box);
    var fit = function () { box.style.height = "auto"; box.style.height = (box.scrollHeight + 4) + "px"; };
    fit();
    box.addEventListener("input", fit);
    box.addEventListener("keydown", function (ev) {
      var choosingCandidate = ev.isComposing || ev.keyCode === 229;
      if (ev.key === "Enter" && !ev.shiftKey && !choosingCandidate) { ev.preventDefault(); closeBox(true); }
      else if (ev.key === "Escape") { ev.preventDefault(); closeBox(false); }
    });
    /* leaving the box for another part of the page finishes the edit; switching to another
       window does not, so the box is still there when the reader comes back */
    box.addEventListener("blur", function () {
      if (fix.box === box && document.hasFocus()) closeBox(true);
    });
    fix.box = box;
    fix.node = node;
    box.focus();
    box.select();
  }

  function closeBox(keepText) {
    var box = fix.box;
    var node = fix.node;
    if (!box) return;
    fix.box = null;
    fix.node = null;
    box.remove();
    if (!keepText) return;
    if (!node.isConnected) { notify("這段文字已經被頁面換掉，剛才打的字沒有套用"); return; }
    var typed = tidy(box.value);
    var before = node.nodeValue;
    if (!typed) { notify("這段沒有改：不能改成空白，要整段拿掉請交給 Agent"); return; }
    if (typed === tidy(before)) return; /* nothing was changed, so the spacing stays as written */
    var lead = /^[ \t\r\n\f]*/.exec(before)[0];
    var tail = /[ \t\r\n\f]*$/.exec(before)[0];
    node.nodeValue = lead + typed + tail;
    fix.edits += 1;
    showUnsaved();
    notify("已改，還沒存檔：按「存檔」或 ⌘S／Ctrl+S");
  }

  function setFixMode(on) {
    if (!on) closeBox(true);
    fix.on = on;
    document.body.classList.toggle("fixing", on);
    fixToggle.setAttribute("aria-pressed", on ? "true" : "false");
    if (on) notify("修字模式開了：直接點在要改的字上");
    else if (unsaved()) notify("有修改還沒存檔，「存檔」鈕還在右邊", true);
  }

  /* capture phase, so a link or a <summary> under the click does not also act */
  content.addEventListener("click", function (ev) {
    if (!fix.on) return;
    var node = textUnder(ev.clientX, ev.clientY);
    if (!node) return;
    ev.preventDefault();
    ev.stopPropagation();
    openBox(node);
  }, true);

  function cleanCopy() {
    closeBox(true);
    var copy = page.cloneNode(true);
    copy.removeAttribute("data-theme");
    each(copy.querySelectorAll("[data-transient]"), function (extra) { extra.remove(); });
    var body = copy.querySelector("body");
    body.classList.remove("fixing");
    body.classList.remove("unsaved");
    if (!body.getAttribute("class")) body.removeAttribute("class");
    /* the parser moves the line breaks after </body> into the body; without this every
       save-and-reload round would add one more blank line */
    while (body.lastChild && body.lastChild.nodeType === Node.TEXT_NODE && !body.lastChild.nodeValue.trim()) {
      body.removeChild(body.lastChild);
    }
    body.appendChild(document.createTextNode("\n"));
    each(copy.querySelectorAll("[data-fix-toggle]"), function (toggle) { toggle.setAttribute("aria-pressed", "false"); });
    each(copy.querySelectorAll("details"), function (fold, index) {
      if (index < foldedAtLoad.length) fold.open = foldedAtLoad[index];
    });
    each(copy.querySelectorAll("[data-copy]"), function (button, index) {
      if (index < copyLabels.length) button.textContent = copyLabels[index];
    });
    var lines = [];
    each(document.childNodes, function (top) {
      if (top.nodeType === Node.DOCUMENT_TYPE_NODE) lines.push("<!doctype html>");
      else if (top.nodeType === Node.COMMENT_NODE) lines.push("<!--" + top.data + "-->");
    });
    if (!lines.length || lines[0] !== "<!doctype html>") lines.unshift("<!doctype html>");
    lines.push(copy.outerHTML);
    return lines.join("\n") + "\n";
  }

  function fileName() {
    var tail = /[^\/]+$/.exec(location.pathname);
    if (!tail) return "index.html";
    try { return decodeURIComponent(tail[0]); } catch (badEscape) { return "report.html"; }
  }

  /* no server to write to: hand the cleaned page to the browser as a download.
     The file on disk is not changed by this, so the page still counts as unsaved. */
  function asDownload(source) {
    var blob = new Blob([source], { type: "text/html;charset=utf-8" });
    var link = document.createElement("a");
    link.setAttribute("data-transient", "");
    link.href = URL.createObjectURL(blob);
    link.download = fileName();
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.setTimeout(function () { URL.revokeObjectURL(link.href); }, 4000);
  }

  function writeBack(source) {
    var address = location.pathname.slice(-1) === "/" ? location.pathname + "index.html" : location.pathname;
    return fetch(address, {
      method: "PUT",
      headers: { "Content-Type": "text/html; charset=utf-8", "X-Report-Writer": "1" },
      body: source
    }).then(function (reply) {
      if (!reply.ok) throw new Error("HTTP " + reply.status);
      return reply.json();
    }).then(function (receipt) {
      /* only this skill's server answers with a receipt; any other 200 did not save the file */
      if (!receipt || typeof receipt.saved !== "string") throw new Error("no receipt");
      return receipt;
    });
  }

  function keep() {
    if (fix.sending) return fix.sending; /* a second press while one save is on its way joins it */
    var source = cleanCopy();
    var upTo = fix.edits;
    /* write back only to a server on this computer; a page hosted anywhere else is never sent a PUT */
    var local = location.protocol === "http:" && /^(127\.0\.0\.1|localhost)$/.test(location.hostname);
    var attempt = local ? writeBack(source) : Promise.reject(new Error("no local server"));
    var done = function () { fix.sending = null; showUnsaved(); };
    fix.sending = attempt.then(function (receipt) {
      fix.savedAt = upTo;
      var more = fix.edits !== upTo ? "；存檔途中又改的部分還沒存，請再按一次「存檔」" : "";
      notify("已存回原檔，上一版在 " + (receipt.previous || "_history/") + more, true);
    }, function () {
      asDownload(source);
      notify((local ? "寫不回原檔。" : "") + "已下載一份新檔，原檔沒有變；請確認下載完成，再用它取代原檔", true);
    }).then(done, function () {
      done();
      notify("存檔失敗，修改還在這一頁", true);
    });
    return fix.sending;
  }

  fixToggle.onclick = function () { setFixMode(!fix.on); };
  keepButton.onclick = keep;
  window.addEventListener("keydown", function (ev) {
    if ((ev.metaKey || ev.ctrlKey) && !ev.altKey && ev.key.toLowerCase() === "s" && (fix.on || unsaved())) {
      ev.preventDefault();
      keep();
    }
  });
  window.addEventListener("beforeunload", function (ev) {
    if (!unsaved()) return;
    ev.preventDefault();
    ev.returnValue = "";
  });
})();
</script>
</body>
</html>
AGENT_LAZYPACK_REPORT_PAGE_ASSETS_REPORT_SHELL_HTML_DC615C12A5

# report-page/references/visual-patterns.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/references/visual-patterns.md")"
cat > "{{SYNC_ROOT}}/skills/report-page/references/visual-patterns.md" <<'AGENT_LAZYPACK_REPORT_PAGE_REFERENCES_VISUAL_PATTERNS_MD_3861DC5CDF'
# 一頁報告的呈現細節

`SKILL.md` 決定要做什麼；這份是動手時查的細節。所有元件在 `assets/report-shell.html` 都有可用的樣子，直接改那份最快。

## 元件與資料形狀

外框統一用 `.surface`（細框、圓角、卡片底色），需要浮起再加 `.raised`；下表的元件只負責間距與排列。

| 資料形狀 | 元件 | 範本裡的 class | 備註 |
| :-- | :-- | :-- | :-- |
| 有先後 | 流程條 | `.stages` `.stage`，箭頭用 `.next`，目前那格加 `.now` | 外層包 `.scroll`，窄螢幕可以左右滑而不撐破整頁 |
| 單一關鍵數字 | KPI 卡 | `.kpis` `.kpi` | 大字放數字，小字寫「這是什麼、怎麼量的」 |
| 比大小 | 橫條 | `.bars` `.bar`，長度寫在 `.track` 的 `style="--share:N%"` | 比「比較貴」精準；數值放右側 |
| 2～3 個方案 | 並排卡 | `.cards` `.card` `.sample` `.cost` | 每張卡有真樣本與代價 |
| 4 個以上或欄位多 | 表格 | 包在 `.scroll` 裡 | 欄位一多卡片就排不齊，改用表格才對得上每一格 |
| 時間點、版本 | 時間軸 | `.timeline` | 左側一條線加圓點 |
| 狀態 | 晶片 | `.chip.decided／.pending／.paused／.live／.stop` | 用文字色加細外框，不要填滿色塊 |
| 細節 | 收合 | 原生 `<details>` | summary 寫打開會看到什麼 |
| 可複製成品 | 複製區 | `.copy`（頂列 `.head`）加 `[data-copy]` 按鈕 | 頂列寫檔名或用途 |

網狀關係、迴圈、2×2 象限、狀態機：用手寫 inline SVG，線條用 `currentColor` 或 token 色，深淺色才會跟著變。只用一個強調色標焦點，其他用中性灰。

**不要用 mermaid。** 內嵌它的執行檔會讓一頁幾十 KB 的報告膨脹成好幾 MB，自動化工具開頁或截圖會逾時；改成外連又違反離線規格。圖不複雜時 CSS 就畫得出來，複雜時寫 SVG。

## 長報告的側邊目錄

超過四個章節時，在左側放一個固定目錄：`position: fixed; left: 24px; top: 96px;`，內文仍然置中（`max-width` 不變）。目錄用等寬編號加簡短標題，不加粗框或底色。螢幕寬度不夠時隱藏，改成角落的收合按鈕。

## 實測

報告的價值在數字是真的。對象是網頁時，在瀏覽器主控台或自動化工具裡量：

```js
getComputedStyle(el).fontSize            // 真正生效的值，不是 CSS 檔裡寫的值
const a = el.getBoundingClientRect();    // 兩元素間距 = 下一個的 top − 這一個的 bottom
const r = document.createRange(); r.selectNodeContents(el); r.getBoundingClientRect().width; // 一段文字實際寬度
document.fonts.forEach(f => console.log(f.family, f.weight, f.status)); // 實際載入的字型
```

- 有 `!important` 或多層覆蓋時，讀 CSS 推算常常是錯的，一律量 computed 值。
- **比較中文字重不能量寬度**：CJK 字在同一個方框裡，換字重寬度幾乎不變，量寬度會得出「一樣」的錯誤結論。把文字畫到 canvas，加總每個像素的「墨量」（255 減去亮度）來比，或直接比兩張圖的 `toDataURL()`。
- 可以在報告裡放一顆「在你的瀏覽器重新量一次」的按鈕，把驗證交到讀者手上；環境不同時，他看到的數字才是對的。
- 寫進報告的每個數字都附量法、環境與次數，收在 `<details>` 裡。

## 中文排版

- **不要開 `font-feature-settings: "palt"`**。它把全形標點改成比例寬，「，。：、」會變窄、黏在前一個字上。拿掉之後中文會變寬一些，原本剛好一行的句子可能折行，要一起調欄寬或縮句。
- **需要比較字型時才嵌字型，而且只嵌用得到的字**：從頁面抽出實際出現的字，向字型服務要子集（例如 Google Fonts 的 `text=` 參數），下載 woff2 後轉 base64 放進 `@font-face`。
- 拿到字型檔先驗明正身，不要信檔名：服務沒有那款字時會默默換成別的。用 `fontTools` 讀 family 名稱與字數：

  ```python
  from fontTools.ttLib import TTFont
  font = TTFont(path, lazy=True)
  print(font["name"].getDebugName(1), len(font.getBestCmap()))
  ```

- 嵌入前查授權：讀字型 `name` 表的 ID 13（授權）與 ID 14（授權網址）。很多付費中文字型不能做成網頁字型。

## 版面禁忌

這些是生成式 UI 一眼就認得出來的習慣，避開：

- 卡片、引言或表格列左邊加一條 3px 以上的彩色邊框來強調。要強調改用細外框、整體浮起的陰影或一顆晶片；時間軸那種 1～2px 的中性細線不算。`check_report.py` 看到左邊框寬 3px 以上會發 WARN（不擋交付），確認是不是這種強調手法。
- 每張卡一個高飽和顏色。整頁用同一組色系，最多留一個暖色點綴。
- 到處放提示框。一頁最多一兩個，只給真正的旁註。
- 置中的大標題配巨大 emoji 圖示。
- 只做深色版、沒有切換鈕。

## 交付前清單

- [ ] 第一屏有結論、狀態與至少一個視覺錨點。
- [ ] 每個樣本是真的渲染；每個數字有量法；每個方案有代價。
- [ ] 會改變決策的資訊都在第一層。
- [ ] `check_report.py` 沒有 FAIL；淺色、深色、375px 都看過。
- [ ] 開修字模式（右上角 ✎）每區各點一段，文字都改得到；需要寫回原檔時用 `scripts/serve_report.py`，存檔後看過檔案
- [ ] 有可複製的成品；檔案在說好的位置；要交出去的資料夾已清掉本機暫存檔。
AGENT_LAZYPACK_REPORT_PAGE_REFERENCES_VISUAL_PATTERNS_MD_3861DC5CDF

# report-page/scripts/check_report.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/scripts/check_report.py")"
cat > "{{SYNC_ROOT}}/skills/report-page/scripts/check_report.py" <<'AGENT_LAZYPACK_REPORT_PAGE_SCRIPTS_CHECK_REPORT_PY_94A7EC11E1'
#!/usr/bin/env python3
"""Check a report page against the report-page hard rules that a script can see.

FAIL (exit 1):
  - loads an external stylesheet, script, font, image, frame or media by http(s) URL,
    including SVG <image>/<use> href or xlink:href, CSS url() written with &quot; entities,
    and an inline script that imports from or fetch()es a network URL
    (links in <a href> are fine; they point readers at sources, and so are
    <link rel="canonical"> / rel="alternate", which only name an address)
  - embeds audio or video as base64
  - uses font-feature-settings "palt"
  - lacks dark-mode tokens in all three places, or lacks a theme toggle
  - lacks <title> or a viewport meta tag
WARN:
  - file larger than 1.5 MB, or a single base64 image larger than 200 KB
  - a <details> whose <summary> only says "more" instead of what it reveals
  - a left border 3px or wider (border-left, border-left-width, border-inline-start):
    a thick coloured stripe used as emphasis; use a thin outline, a shadow or a chip

HTML comments, and /* */ comments inside <style>, <script> and style="" attributes, are
removed before checking, so a dark-mode block or toggle that exists only in a comment does
not count, and a commented-out border does not warn.

What it cannot see, and you still have to check by eye: horizontal scrolling at 375px,
whether samples are really rendered, whether numbers were measured, whether each option
states its cost.

Usage: python3 check_report.py <report.html> [more.html ...]
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

NET = r"(?:https?:)?//"  # also catches protocol-relative //cdn.example.com
EXTERNAL = [
    (r"<script\b[^>]*\bsrc\s*=\s*[\"']?" + NET, "external <script>"),
    (r"<(?:img|iframe|video|audio|source|embed|object|track)\b[^>]*\b(?:src|data|poster)\s*=\s*[\"']?" + NET,
     "external media or frame"),
    (r"<(?:image|use|feimage)\b[^>]*\b(?:xlink:)?href\s*=\s*[\"']?" + NET, "SVG <image>/<use> from the network"),
    (r"\bsrcset\s*=\s*[\"'][^\"']*" + NET, "srcset pointing at the network"),
    (r"@import\s+(?:url\()?\s*[\"']?" + NET, "CSS @import from the network"),
    (r"url\(\s*[\"']?" + NET, "CSS url() from the network"),
]
# Checked only inside inline <script> bodies, so prose that mentions them is not caught.
SCRIPT_NET = [
    (r"\bimport\b[^;]*?\bfrom\s*[\"'`]" + NET + r"|\bimport\s*\(?\s*[\"'`]" + NET,
     "inline script imports from the network"),
    (r"\bfetch\s*\(\s*[\"'`]" + NET, "inline script fetch()es from the network"),
]
# <link rel=...> values that only name an address and load nothing.
LINK_ADDRESS_ONLY = {"canonical", "alternate"}
LINK_LOADS = {"stylesheet", "icon", "preload", "modulepreload", "prefetch", "manifest"}
LINK_TAG = re.compile(r"<link\b[^>]*>", re.I)
LINK_HREF = re.compile(r"\bhref\s*=\s*[\"']?" + NET, re.I)
LINK_REL = re.compile(r"\brel\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s>]+))", re.I)
HTML_COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.S)
BLOCK_COMMENT = re.compile(r"/\*.*?(?:\*/|\Z)", re.S)
STYLE_OR_SCRIPT = re.compile(r"(<(style|script)\b[^>]*>)(.*?)(</\2\s*>)", re.I | re.S)
STYLE_ATTR = re.compile(r"(\bstyle\s*=\s*)(\"[^\"]*\"|'[^']*')", re.I)
ENTITY = re.compile(r"&(?:#[0-9]+|#x[0-9a-f]+|[a-z][a-z0-9]*);?", re.I)
SCRIPT_BODY = re.compile(r"<script\b(?![^>]*\bsrc\s*=)[^>]*>(.*?)</script\s*>", re.I | re.S)
# border-left: 4px solid red / border-left-width: .25rem / border-inline-start: 3px solid ...
LEFT_BORDER = re.compile(
    r"border-(?:left|inline-start)(?:-width)?\s*:\s*([^;}\"'>]*)", re.I)
WIDTH = re.compile(r"(?<![\w.-])(\d*\.?\d+)(px|rem|em)\b", re.I)
VAGUE_SUMMARY = {"更多", "更多資訊", "詳情", "詳細", "展開", "more", "details", "show more", "click"}


def decode_entities(text: str) -> str:
    """Decode character references, but keep &lt; &gt; &amp; so escaped markup stays text."""
    def one(match: re.Match) -> str:
        char = html.unescape(match.group(0))
        return match.group(0) if char in {"<", ">", "&"} else char
    return ENTITY.sub(one, text)


def strip_comments(text: str) -> str:
    """Drop HTML comments, and /* */ comments inside <style>, <script> and style attributes."""
    text = HTML_COMMENT.sub("", text)
    text = STYLE_OR_SCRIPT.sub(
        lambda m: m.group(1) + BLOCK_COMMENT.sub("", m.group(3)) + m.group(4), text)
    return STYLE_ATTR.sub(lambda m: m.group(1) + BLOCK_COMMENT.sub("", m.group(2)), text)


def prepare(text: str) -> str:
    return decode_entities(strip_comments(text))


def external_links(text: str) -> int:
    """Count <link> tags that pull a resource from the network."""
    count = 0
    for tag in LINK_TAG.findall(text):
        if not LINK_HREF.search(tag):
            continue
        rel_match = LINK_REL.search(tag)
        rels = set((next((g for g in rel_match.groups() if g is not None), "") if rel_match else "")
                   .lower().split())
        if rels & LINK_ADDRESS_ONLY and not rels & LINK_LOADS:
            continue
        count += 1
    return count


def check(path: Path) -> tuple[list[str], list[str]]:
    fails: list[str] = []
    warns: list[str] = []
    raw = path.read_text(encoding="utf-8", errors="replace")
    text = prepare(raw)
    low = text.lower()

    links = external_links(text)
    if links:
        fails.append(f"external <link> (stylesheet, font or icon): {links} found")
    for pattern, label in EXTERNAL:
        hits = re.findall(pattern, text, flags=re.I)
        if hits:
            fails.append(f"{label}: {len(hits)} found")
    scripts = "\n".join(SCRIPT_BODY.findall(text))
    for pattern, label in SCRIPT_NET:
        hits = re.findall(pattern, scripts, flags=re.I)
        if hits:
            fails.append(f"{label}: {len(hits)} found")
    if re.search(r"data:(?:audio|video)/", low):
        fails.append("audio or video embedded as base64; keep media next to the page and link it relatively")
    if re.search(r"font-feature-settings\s*:[^;]*palt", low):
        fails.append('font-feature-settings "palt" squeezes full-width punctuation; remove it')

    if not re.search(r"prefers-color-scheme\s*:\s*dark", low):
        fails.append("no @media (prefers-color-scheme: dark) token block")
    elif not re.search(r":root:not\(\[data-theme=[\"']?light[\"']?\]\)", low):
        fails.append('system dark block lacks the :root:not([data-theme="light"]) guard, so the light switch cannot win')
    if not re.search(r"\[data-theme=[\"']?dark[\"']?\]", low):
        fails.append('no :root[data-theme="dark"] token block for the manual switch')
    if not re.search(r"data-theme-toggle|setattribute\(\s*[\"']data-theme", low):
        fails.append("no theme toggle (button with data-theme-toggle, or script setting data-theme)")
    if not re.search(r"<title\b[^>]*>\s*[^<\s]", text, flags=re.I):
        fails.append("missing or empty <title>")
    if not re.search(r"<meta\b[^>]*name\s*=\s*[\"']?viewport", text, flags=re.I):
        fails.append("missing <meta name=viewport>; phones will render it zoomed out")

    size = path.stat().st_size
    if size > 1_500_000:
        warns.append(f"file is {size / 1_000_000:.1f} MB; check for embedded media or unused fonts")
    for match in re.finditer(r"data:image/[a-z+]+;base64,([A-Za-z0-9+/=]+)", raw):
        if len(match.group(1)) * 3 // 4 > 200_000:
            warns.append("a base64 image is larger than 200 KB; move it to assets/ and link it")
            break
    for summary in re.findall(r"<summary[^>]*>(.*?)</summary>", text, flags=re.I | re.S):
        plain = re.sub(r"<[^>]+>", "", summary).strip().lower()
        if plain in VAGUE_SUMMARY:
            warns.append(f'<summary> says only "{plain}"; say what opening it shows')
    thick = thick_left_borders(text)
    if thick:
        warns.append(f"{len(thick)} left border(s) 3px or wider ({', '.join(thick[:3])}); "
                     "a thick coloured left stripe reads as AI-made emphasis, use a thin outline, shadow or chip")
    return fails, warns


def thick_left_borders(text: str) -> list[str]:
    """Return the declarations whose left border is 3px or wider (em/rem counted at 16px)."""
    found: list[str] = []
    for match in LEFT_BORDER.finditer(text):
        value = match.group(1).strip().lower()
        if re.search(r"\b(?:none|hidden)\b|\btransparent\b", value):
            continue
        widths = [float(n) * (16 if unit.lower() in {"em", "rem"} else 1)
                  for n, unit in WIDTH.findall(value)]
        if not widths:
            if re.search(r"\bthick\b|\bmedium\b", value):
                found.append(match.group(0).strip())
            continue
        if widths[0] >= 3:
            found.append(match.group(0).strip())
    return found


def main(argv: list[str]) -> int:
    if not argv or argv[0] in {"-h", "--help"}:
        print(__doc__)
        return 0 if argv else 2
    worst = 0
    for name in argv:
        path = Path(name)
        if not path.is_file():
            print(f"FAIL {name}: not a file")
            worst = 1
            continue
        fails, warns = check(path)
        for item in fails:
            print(f"FAIL {name}: {item}")
        for item in warns:
            print(f"WARN {name}: {item}")
        if not fails and not warns:
            print(f"OK   {name}")
        if fails:
            worst = 1
    return worst


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
AGENT_LAZYPACK_REPORT_PAGE_SCRIPTS_CHECK_REPORT_PY_94A7EC11E1
chmod +x "{{SYNC_ROOT}}/skills/report-page/scripts/check_report.py"

# report-page/scripts/serve_report.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/scripts/serve_report.py")"
cat > "{{SYNC_ROOT}}/skills/report-page/scripts/serve_report.py" <<'AGENT_LAZYPACK_REPORT_PAGE_SCRIPTS_SERVE_REPORT_PY_D1E67C1811'
#!/usr/bin/env python3
"""Local page server for report-page: view reports and write wording fixes back to the file.

    python3 serve_report.py <report folder> [--port 8642]

Reading: GET returns files inside the folder. Names starting with a dot and the history
folder are not served, and nothing outside the folder is reachable.

Writing: the report page sends the whole document back with

    PUT /<the page's own path>
    Content-Type: text/html
    X-Report-Writer: 1

A write is accepted only when all of these hold:
  - the Host header is this server (127.0.0.1 or localhost on the chosen port), and an
    Origin header, when present, is this server too, so no other web page can write here;
  - the target is an existing regular .html file inside the folder (never the history folder);
  - the body is UTF-8 text that begins with <!doctype html and is at most 20 MB.
Before the file is replaced, the version on disk is copied to _history/ under a name that
carries the sub-folder and a timestamp, so earlier versions are never overwritten.

The server listens on 127.0.0.1 only. Stop it with Ctrl+C.
"""
from __future__ import annotations

import contextlib
import html
import mimetypes
import os
import sys
import tempfile
import threading
import time
from argparse import ArgumentParser
from http import HTTPStatus
from http import server as web
from json import dumps
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

HISTORY = "_history"
LIMIT = 20 * 1024 * 1024
MARK = "X-Report-Writer"
# sent with every reply: pages are re-read from disk each time, and types are never guessed
ALWAYS = {"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
          "Cross-Origin-Resource-Policy": "same-origin"}
WRITING = threading.Lock()  # one write at a time, so two saves cannot mix their files


class Refuse(Exception):
    """A request this server will not carry out; holds the status and a one-line reason."""

    def __init__(self, status: HTTPStatus, reason: str):
        super().__init__(reason)
        self.status = status
        self.reason = reason


def allowed_names(parts) -> None:
    if any(p in (".", "..") or p.startswith(".") or "\\" in p or "\x00" in p for p in parts):
        raise Refuse(HTTPStatus.FORBIDDEN, "dot names and parent paths are not served")
    if any(p.casefold() == HISTORY.casefold() for p in parts):
        raise Refuse(HTTPStatus.FORBIDDEN, f"{HISTORY}/ is kept out of reach")


def inside(root: Path, url_path: str) -> Path:
    """Map a request path to a real path under root, or refuse.

    The names are checked twice: as written in the address, and again after links are
    followed, so a link inside the folder cannot lead to a dot file or to the history."""
    parts = [p for p in unquote(urlsplit(url_path).path).split("/") if p]
    allowed_names(parts)
    try:
        target = root.joinpath(*parts).resolve()
    except (OSError, RuntimeError):  # links that point at each other
        raise Refuse(HTTPStatus.NOT_FOUND, "no such file") from None
    if target != root and root not in target.parents:
        raise Refuse(HTTPStatus.FORBIDDEN, "outside the served folder")
    allowed_names(target.relative_to(root).parts)
    return target


def keep_version(root: Path, target: Path) -> Path:
    """Copy the version on disk into the history folder under a name nothing else has."""
    folder = root / HISTORY
    folder.mkdir(exist_ok=True)
    label = "__".join(target.relative_to(root).with_suffix("").parts)
    when = time.strftime("%Y%m%d-%H%M%S")
    current = target.read_bytes()
    serial = 1
    while True:
        name = f"{label}.{when}.html" if serial == 1 else f"{label}.{when}.{serial}.html"
        try:
            with open(folder / name, "xb") as out:  # "x": fail instead of replacing
                out.write(current)
            return folder / name
        except FileExistsError:
            serial += 1


def replace_text(target: Path, text: str) -> None:
    """Write next to the file, then swap it in, so a failed write leaves the file as it was."""
    handle, draft = tempfile.mkstemp(dir=target.parent, prefix=".", suffix=".writing")
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="") as out:
            out.write(text)
        os.chmod(draft, target.stat().st_mode & 0o7777)  # the new file keeps the old file's permissions
        os.replace(draft, target)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(draft)
        raise


def looks_like_page(text: str) -> bool:
    return text.lstrip("﻿ \t\r\n")[:14].lower() == "<!doctype html"


class LocalServer(web.ThreadingHTTPServer):
    """127.0.0.1 only. The default waiting line of 5 drops connections when a page and its
    assets, or several saves, arrive together."""

    request_queue_size = 64
    daemon_threads = True


def build_handler(root: Path, port: int):
    """port is the port the server really listens on; Host and Origin must name it."""
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
    origins = {f"http://{h}" for h in hosts}

    class ReportHandler(web.BaseHTTPRequestHandler):
        server_version = "report-page"
        protocol_version = "HTTP/1.1"
        timeout = 30  # a client that stops sending does not hold a thread for ever

        # ---- replies -------------------------------------------------------
        def send_bytes(self, status: HTTPStatus, body: bytes, ctype: str) -> None:
            self.send_response(status)
            fields = {"Content-Type": ctype, "Content-Length": str(len(body)), **ALWAYS}
            for name, value in fields.items():
                self.send_header(name, value)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def send_note(self, status: HTTPStatus, **fields) -> None:
            self.send_bytes(status, dumps(fields, ensure_ascii=False).encode("utf-8"),
                            "application/json; charset=utf-8")

        def log_message(self, fmt, *args):  # the terminal shows writes only
            return

        def local_only(self) -> None:
            if (self.headers.get("Host") or "").lower() not in hosts:
                raise Refuse(HTTPStatus.FORBIDDEN, "this server answers to 127.0.0.1 or localhost only")

        # ---- reading -------------------------------------------------------
        def do_GET(self):  # noqa: N802
            if self.headers.get("Content-Length") or self.headers.get("Transfer-Encoding"):
                self.close_connection = True  # a body on a read request is never parsed as a next request
            try:
                self.local_only()
                target = inside(root, self.path)
                address = urlsplit(self.path).path
                if target.is_dir() and not address.endswith("/"):
                    self.send_response(HTTPStatus.MOVED_PERMANENTLY)
                    self.send_header("Location", quote(unquote(address)) + "/")
                    self.send_header("Content-Length", "0")
                    return self.end_headers()
                if target.is_file() and address.endswith("/"):
                    raise Refuse(HTTPStatus.NOT_FOUND, "a file address does not end with a slash")
                if target.is_dir():
                    if (target / "index.html").is_file():
                        target = target / "index.html"
                    else:
                        return self.send_bytes(HTTPStatus.OK, self.listing(target), "text/html; charset=utf-8")
                if not target.is_file():
                    raise Refuse(HTTPStatus.NOT_FOUND, "no such file")
                ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
                if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
                    ctype += "; charset=utf-8"
                self.send_bytes(HTTPStatus.OK, target.read_bytes(), ctype)
            except Refuse as no:
                self.send_note(no.status, error=no.reason)
            except OSError as err:
                self.send_note(HTTPStatus.INTERNAL_SERVER_ERROR, error=f"cannot read: {err.strerror or err}")

        do_HEAD = do_GET  # noqa: N815

        def listing(self, folder: Path) -> bytes:
            rel = folder.relative_to(root).as_posix()
            prefix = "/" + (rel + "/" if rel != "." else "")
            names = sorted(p.name for p in folder.glob("*.html") if not p.name.startswith("."))
            rows = "".join(f'<li><a href="{quote(prefix + n)}">{html.escape(n)}</a></li>' for n in names)
            rows = rows or "<li>no .html files here yet</li>"
            page = ('<!doctype html><html lang="zh-Hant"><meta charset="utf-8">'
                    f"<title>reports</title><ul>{rows}</ul></html>")
            return page.encode("utf-8")

        # ---- writing -------------------------------------------------------
        def do_PUT(self):  # noqa: N802
            try:
                self.local_only()
                saved, kept = self.write_back()
            except Refuse as no:
                self.close_connection = True  # the body may not have been read
                return self.send_note(no.status, error=no.reason)
            except OSError as err:
                self.close_connection = True
                return self.send_note(HTTPStatus.INTERNAL_SERVER_ERROR, error=f"cannot write: {err.strerror or err}")
            print(f"wrote {saved}  (previous version: {HISTORY}/{kept})", flush=True)
            self.send_note(HTTPStatus.OK, saved=saved, previous=f"{HISTORY}/{kept}")

        def write_back(self) -> tuple[str, str]:
            origin = self.headers.get("Origin")
            if origin is not None and origin.lower() not in origins:
                raise Refuse(HTTPStatus.FORBIDDEN, "writes are accepted from this server's own pages only")
            kind = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            if self.headers.get(MARK) != "1" or kind != "text/html":
                raise Refuse(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, f"send text/html with {MARK}: 1")
            declared = self.headers.get("Content-Length")
            if declared is None or not (declared.isascii() and declared.isdigit()):
                raise Refuse(HTTPStatus.LENGTH_REQUIRED, "Content-Length must be a whole number")
            size = int(declared)
            if size == 0:
                raise Refuse(HTTPStatus.BAD_REQUEST, "empty body")
            if size > LIMIT:
                raise Refuse(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, "larger than 20 MB")
            target = inside(root, self.path)
            if target.suffix.lower() != ".html":
                raise Refuse(HTTPStatus.FORBIDDEN, "only .html files can be written")
            if not target.is_file():
                raise Refuse(HTTPStatus.NOT_FOUND, "this server only replaces a file that already exists")
            raw = self.rfile.read(size)
            if len(raw) != size:
                raise Refuse(HTTPStatus.BAD_REQUEST, "the body ended before its declared length")
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                raise Refuse(HTTPStatus.BAD_REQUEST, "body is not UTF-8") from None
            if not looks_like_page(text):
                raise Refuse(HTTPStatus.UNPROCESSABLE_ENTITY, "body does not start with <!doctype html")
            with WRITING:
                kept = keep_version(root, target)
                replace_text(target, text)
            return target.relative_to(root).as_posix(), kept.name

    return ReportHandler


def main() -> int:
    parser = ArgumentParser(description="View report pages locally and write wording fixes back to the file.")
    parser.add_argument("folder", help="folder that holds the report .html files")
    parser.add_argument("--port", type=int, default=8642)
    opts = parser.parse_args()
    root = Path(opts.folder).expanduser().resolve()
    if not root.is_dir():
        print(f"not a folder: {root}", file=sys.stderr)
        return 2
    try:
        httpd = LocalServer(("127.0.0.1", opts.port), None)
    except OSError as err:
        print(f"cannot listen on 127.0.0.1:{opts.port}: {err}; pick another with --port", file=sys.stderr)
        return 2
    port = httpd.server_address[1]
    httpd.RequestHandlerClass = build_handler(root, port)
    pages = [p for p in sorted(root.rglob("*.html"))
             if not any(part.startswith(".") or part.casefold() == HISTORY.casefold()
                        for part in p.relative_to(root).parts)]
    print(f"folder: {root}", flush=True)
    for page in pages[:40]:
        print(f"  http://127.0.0.1:{port}/{quote(page.relative_to(root).as_posix())}", flush=True)
    if len(pages) > 40:
        print(f"  ... and {len(pages) - 40} more; open http://127.0.0.1:{port}/ for a list", flush=True)
    print(f"earlier versions go to {HISTORY}/ ; Ctrl+C stops the server", flush=True)
    with httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("stopped", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_REPORT_PAGE_SCRIPTS_SERVE_REPORT_PY_D1E67C1811
chmod +x "{{SYNC_ROOT}}/skills/report-page/scripts/serve_report.py"

# report-page/tests/test_check_report.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/tests/test_check_report.py")"
cat > "{{SYNC_ROOT}}/skills/report-page/tests/test_check_report.py" <<'AGENT_LAZYPACK_REPORT_PAGE_TESTS_TEST_CHECK_REPORT_PY_01D457B727'
"""check_report.py 的測試。執行：cd skills/report-page && python3 -m unittest discover -s tests"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
SCRIPT = SKILL / "scripts" / "check_report.py"
SHELL = SKILL / "assets" / "report-shell.html"
sys.path.insert(0, str(SCRIPT.parent))
import check_report as cr  # noqa: E402

BASE = """<!doctype html><html><head><meta charset="utf-8"><title>測試報告</title>
<meta name="viewport" content="initial-scale=1, width=device-width">
<style>
:root{--text:#111}
@media (prefers-color-scheme: dark){/* 跟隨系統 */ :root:not([data-theme="light"]){--text:#eee}}
:root[data-theme="dark"]{--text:#eee}
%s
</style></head><body><button data-theme-toggle>切換</button>%s</body></html>
"""


def page(css: str = "", body: str = "") -> str:
    return BASE % (css, body)


class ThickLeftBorderTest(unittest.TestCase):
    def test_four_px_coloured_stripe_warns(self):
        self.assertEqual(len(cr.thick_left_borders(".card{border-left:4px solid #e11}")), 1)

    def test_three_px_is_the_threshold(self):
        self.assertEqual(len(cr.thick_left_borders(".a{border-left: 3px solid red}")), 1)
        self.assertEqual(cr.thick_left_borders(".a{border-left: 2px solid red}"), [])

    def test_width_property_and_logical_property(self):
        self.assertEqual(len(cr.thick_left_borders(".a{border-left-width:5px}")), 1)
        self.assertEqual(len(cr.thick_left_borders(".a{border-inline-start:6px solid blue}")), 1)

    def test_rem_and_keyword_widths(self):
        self.assertEqual(len(cr.thick_left_borders(".a{border-left:.25rem solid red}")), 1)
        self.assertEqual(cr.thick_left_borders(".a{border-left:.1rem solid red}"), [])
        self.assertEqual(len(cr.thick_left_borders(".a{border-left:thick solid red}")), 1)

    def test_inline_style_attribute(self):
        html = '<div style="border-left: 4px solid var(--accent)">x</div>'
        self.assertEqual(len(cr.thick_left_borders(html)), 1)

    def test_none_transparent_and_colour_only_are_ignored(self):
        self.assertEqual(cr.thick_left_borders(".a{border-left:none}"), [])
        self.assertEqual(cr.thick_left_borders(".a{border-left:4px solid transparent}"), [])
        self.assertEqual(cr.thick_left_borders(".a{border-left-color:red}"), [])

    def test_shell_timeline_two_px_line_is_fine(self):
        text = SHELL.read_text(encoding="utf-8")
        self.assertEqual(cr.thick_left_borders(text), [])


class CheckIntegrationTest(unittest.TestCase):
    def write(self, folder: str, html: str) -> Path:
        path = Path(folder) / "report.html"
        path.write_text(html, encoding="utf-8")
        return path

    def test_thick_border_is_warn_not_fail(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write(folder, page(".note{border-left:4px solid #0a7}", '<p class="note">重點</p>'))
            fails, warns = cr.check(path)
            self.assertEqual(fails, [])
            self.assertTrue(any("left border" in w for w in warns), warns)
            run = subprocess.run([sys.executable, str(SCRIPT), str(path)],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertIn("WARN", run.stdout)
            self.assertNotIn("FAIL", run.stdout)

    def test_clean_page_is_ok(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write(folder, page(".note{border:1px solid #ccc}", "<p>內容</p>"))
            fails, warns = cr.check(path)
            self.assertEqual((fails, warns), ([], []))

    def test_shell_has_no_fail(self):
        fails, _ = cr.check(SHELL)
        self.assertEqual(fails, [])


class ExitCodeTest(unittest.TestCase):
    def run_main(self, *names):
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = cr.main(list(names))
        return code, out.getvalue()

    def test_clean_page_exits_zero(self):
        code, out = self.run_main(str(SHELL))
        self.assertEqual(code, 0)
        self.assertIn("OK", out)

    def test_page_with_a_fail_exits_one(self):
        with tempfile.TemporaryDirectory() as folder:
            bad = Path(folder) / "bad.html"
            bad.write_text("<!doctype html><html><head><title>x</title></head><body></body></html>", encoding="utf-8")
            code, out = self.run_main(str(bad))
        self.assertEqual(code, 1)
        self.assertIn("FAIL", out)

    def test_missing_file_exits_one_even_next_to_a_clean_page(self):
        code, out = self.run_main(str(SHELL), "/nonexistent/none.html")
        self.assertEqual(code, 1)
        self.assertIn("not a file", out)


GOOD_HEAD = ('<title>測試報告</title><meta charset="utf-8">'
             '<meta name="viewport" content="initial-scale=1, width=device-width">')
GOOD_THEME = ('<style>:root{--t:#111} @media (prefers-color-scheme: dark){html:root:not([data-theme="light"]){--t:#eee}}'
              ' :root[data-theme="dark"]{--t:#eee}</style>')


def fails_of(html: str) -> list[str]:
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "report.html"
        path.write_text(html, encoding="utf-8")
        return cr.check(path)[0]


class EveryFailRuleTest(unittest.TestCase):
    """Each FAIL rule in the docstring has one page that trips it, and only it."""

    def assert_only(self, html: str, needle: str):
        got = fails_of(html)
        self.assertEqual(len(got), 1, got)
        self.assertIn(needle, got[0])

    def test_external_stylesheet(self):
        self.assert_only(page(body='<link rel="stylesheet" href="https://cdn.example/a.css">'), "external <link>")

    def test_external_font_link(self):
        self.assert_only(page(body='<link rel="preload" as="font" href="//fonts.example/f.woff2">'), "external <link>")

    def test_external_script(self):
        self.assert_only(page(body='<script src="https://cdn.example/x.js"></script>'), "external <script>")

    def test_external_image_frame_and_media(self):
        for tag in ('<img src="https://x.example/a.png">', '<iframe src="https://x.example/"></iframe>',
                    '<video poster="https://x.example/p.jpg"></video>'):
            with self.subTest(tag=tag):
                self.assert_only(page(body=tag), "external media or frame")

    def test_srcset(self):
        self.assert_only(page(body='<img src="a.png" srcset="https://x.example/a2.png 2x">'), "srcset")

    def test_css_import_and_url(self):
        self.assertTrue(any("@import" in f for f in fails_of(page('@import "https://x.example/a.css";'))))
        self.assert_only(page(".a{background:url(https://x.example/a.png)}"), "CSS url()")

    def test_base64_audio_video(self):
        self.assert_only(page(body='<audio src="data:audio/mpeg;base64,AAAA"></audio>'), "base64")

    def test_palt(self):
        self.assert_only(page('body{font-feature-settings:"palt"}'), "palt")

    def test_no_dark_media_block(self):
        html = (f'<html><head>{GOOD_HEAD}<style>:root[data-theme="dark"]{{--t:#eee}}</style></head>'
                '<body><button data-theme-toggle>t</button></body></html>')
        self.assert_only(html, "prefers-color-scheme")

    def test_dark_media_block_without_light_guard(self):
        html = (f'<html><head>{GOOD_HEAD}<style>@media (prefers-color-scheme: dark){{:root{{--t:#eee}}}}'
                ' :root[data-theme="dark"]{--t:#eee}</style></head><body><button data-theme-toggle>t</button></body></html>')
        self.assert_only(html, "guard")

    def test_no_manual_dark_block(self):
        html = (f'<html><head>{GOOD_HEAD}<style>@media (prefers-color-scheme: dark)'
                '{html:root:not([data-theme="light"]){--t:#eee}}</style></head><body><button data-theme-toggle>t</button></body></html>')
        self.assert_only(html, 'data-theme="dark"')

    def test_no_toggle(self):
        self.assert_only(f"<html><head>{GOOD_HEAD}{GOOD_THEME}</head><body>x</body></html>", "theme toggle")

    def test_missing_title(self):
        html = page().replace("<title>測試報告</title>", "<title> </title>")
        self.assert_only(html, "<title>")

    def test_missing_viewport(self):
        html = page().replace('<meta name="viewport" content="initial-scale=1, width=device-width">', "")
        self.assert_only(html, "viewport")


class HiddenNetworkLoadTest(unittest.TestCase):
    """R5: loads that used to slip through."""

    def test_entity_quoted_css_url(self):
        body = '<div style="background:url(&quot;https://x.example/a.png&quot;)"></div>'
        self.assertTrue(any("CSS url()" in f for f in fails_of(page(body=body))))

    def test_svg_image_href_and_xlink(self):
        for tag in ('<svg><image href="https://x.example/a.png"/></svg>',
                    '<svg><image xlink:href="https://x.example/a.png"/></svg>',
                    '<svg><use href="https://x.example/s.svg#i"/></svg>'):
            with self.subTest(tag=tag):
                self.assertTrue(any("SVG" in f for f in fails_of(page(body=tag))))

    def test_inline_script_import_and_fetch(self):
        body = ('<script type="module">import x from "https://cdn.example/l.js";'
                'const m = await import("https://cdn.example/m.js"); fetch(`https://api.example/`);</script>')
        got = fails_of(page(body=body))
        self.assertTrue(any("imports" in f and "2 found" in f for f in got), got)
        self.assertTrue(any("fetch()" in f for f in got), got)

    def test_local_import_and_fetch_are_fine(self):
        body = '<script type="module">import x from "./l.js"; fetch("data.json");</script>'
        self.assertEqual(fails_of(page(body=body)), [])

    def test_prose_mentioning_fetch_is_fine(self):
        self.assertEqual(fails_of(page(body='<p>fetch("https://api.example/") 是範例</p>')), [])

    def test_dark_tokens_only_in_html_comment_fail(self):
        html = (f'<html><head>{GOOD_HEAD}<!-- @media (prefers-color-scheme: dark) '
                'html:root:not([data-theme="light"]) :root[data-theme="dark"] data-theme-toggle --></head><body></body></html>')
        got = fails_of(html)
        self.assertEqual(len(got), 3, got)

    def test_dark_tokens_only_in_css_comment_fail(self):
        html = (f'<html><head>{GOOD_HEAD}<style>/* :root[data-theme="dark"]{{--t:#eee}} */'
                '@media (prefers-color-scheme: dark){html:root:not([data-theme="light"]){--t:#eee}}</style>'
                '</head><body><button data-theme-toggle>t</button></body></html>')
        self.assertEqual(len(fails_of(html)), 1)

    def test_commented_out_thick_border_does_not_warn(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.html"
            path.write_text(page("/* .a{border-left:4px solid red} */"), encoding="utf-8")
            self.assertEqual(cr.check(path), ([], []))


class FalseFailTest(unittest.TestCase):
    """R13: valid pages that used to FAIL."""

    def test_extra_space_in_media_query(self):
        html = page().replace("prefers-color-scheme: dark", "prefers-color-scheme:  dark")
        self.assertEqual(fails_of(html), [])

    def test_title_with_attribute(self):
        self.assertEqual(fails_of(page().replace("<title>", '<title lang="zh">')), [])

    def test_canonical_and_alternate_links(self):
        body = ('<link rel="canonical" href="https://example.com/r">'
                '<link rel="alternate" hreflang="en" href="https://example.com/en">')
        self.assertEqual(fails_of(page(body=body)), [])

    def test_alternate_stylesheet_still_fails(self):
        body = '<link rel="alternate stylesheet" href="https://example.com/a.css">'
        self.assertTrue(any("external <link>" in f for f in fails_of(page(body=body))))

    def test_escaped_markup_in_code_sample_is_text(self):
        body = '<pre><code>&lt;script src="https://cdn.example/x.js"&gt;&lt;/script&gt;</code></pre>'
        self.assertEqual(fails_of(page(body=body)), [])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_REPORT_PAGE_TESTS_TEST_CHECK_REPORT_PY_01D457B727

# report-page/tests/test_fix_mode_browser.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/tests/test_fix_mode_browser.py")"
cat > "{{SYNC_ROOT}}/skills/report-page/tests/test_fix_mode_browser.py" <<'AGENT_LAZYPACK_REPORT_PAGE_TESTS_TEST_FIX_MODE_BROWSER_PY_CF8805360E'
"""report-shell.html 修字模式的真瀏覽器行為測試。

需要 Playwright（Python 套件與瀏覽器）；沒有就整組標成 skipped，不算通過也不算失敗。
執行：cd skills/report-page && python-tools-python -m unittest tests.test_fix_mode_browser -v
（用一般 python3 跑、而它沒有 playwright 時，會看到 skipped。）
"""
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
SHELL = SKILL / "assets" / "report-shell.html"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(SKILL / "scripts"))
import check_report as cr  # noqa: E402
import serve_report as sr  # noqa: E402
from test_serve_report import LiveServer  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover - depends on the machine
    sync_playwright = None

TITLE = "報告標題：一句話說出這頁要讀者決定或驗收什麼"


class FixModeMixin:
    engine = ""

    @classmethod
    def setUpClass(cls):
        if sync_playwright is None:
            raise unittest.SkipTest("playwright is not installed for this interpreter")
        cls.pw = sync_playwright().start()
        try:
            cls.browser = getattr(cls.pw, cls.engine).launch()
        except Exception as err:  # browser binary missing
            cls.pw.stop()
            raise unittest.SkipTest(f"{cls.engine} cannot start: {str(err).splitlines()[0]}")

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        (self.root / "sub").mkdir()
        shutil.copyfile(SHELL, self.root / "report.html")
        shutil.copyfile(SHELL, self.root / "sub" / "index.html")
        self.srv = LiveServer(self.root)
        self.ctx = self.browser.new_context(accept_downloads=True)
        self.page = self.ctx.new_page()
        self.errors = []
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))
        self.base = f"http://127.0.0.1:{self.srv.port}"
        self.page.goto(f"{self.base}/report.html")

    def tearDown(self):
        self.ctx.close()
        self.srv.close()
        self.tmp.cleanup()
        self.assertEqual(self.errors, [])

    # ---- helpers ----
    def saved(self, rel="report.html"):
        return (self.root / rel).read_text(encoding="utf-8")

    def fix_on(self):
        self.page.click("[data-fix-toggle]")
        self.assertEqual(self.page.get_attribute("[data-fix-toggle]", "aria-pressed"), "true")

    def open_box(self, selector, position=None):
        # the box opens only when the click lands on the text itself, so aim at the first characters
        self.page.click(selector, position=position or {"x": 14, "y": 14})
        self.page.wait_for_selector("textarea.fix-box", timeout=5000)

    def retype(self, selector, text, key="Enter", position=None):
        self.open_box(selector, position)
        self.page.fill("textarea.fix-box", text)
        self.page.press("textarea.fix-box", key)

    def keep(self):
        with self.page.expect_response(lambda r: r.request.method == "PUT") as waiting:
            self.page.click("[data-fix-keep]")
        self.page.wait_for_function("!document.body.classList.contains('unsaved')")
        return waiting.value

    def history(self):
        folder = self.root / sr.HISTORY
        return sorted(p.name for p in folder.iterdir()) if folder.is_dir() else []

    # ---- tests ----
    def test_text_is_not_editable_until_fix_mode_is_on(self):
        self.page.click("main h1")
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 0)
        self.assertEqual(self.page.locator("[contenteditable]").count(), 0)

    def test_change_one_text_and_write_it_back(self):
        original = self.saved()
        self.fix_on()
        self.retype("main h1", "新的標題")
        self.assertEqual(self.page.inner_text("main h1"), "新的標題")
        self.assertEqual(self.saved(), original, "nothing is written before the user saves")
        reply = self.keep()
        self.assertEqual(reply.status, 200)
        text = self.saved()
        self.assertIn("<h1>新的標題</h1>", text)
        self.assertNotIn(TITLE, text)
        self.assertEqual(len(self.history()), 1)
        self.assertEqual((self.root / sr.HISTORY / self.history()[0]).read_text(encoding="utf-8"), original)

    def test_saved_file_is_clean_and_stable(self):
        self.fix_on()
        self.page.click("[data-theme-toggle]")           # a forced theme must not be saved
        self.page.evaluate("document.querySelector('details').open = true")  # nor an opened fold
        self.retype("main h1", "乾淨的存檔")
        self.keep()
        first = self.saved()
        self.assertTrue(first.startswith("<!doctype html>\n<!-- report-page shell"), first[:80])
        self.assertTrue(first.endswith("</html>\n"))
        body = first.split("<body", 1)[1].split("<script>", 1)[0]  # markup only: no CSS, no script
        for leftover in ("data-transient", "fix-box", "fix-note", "fixing", 'aria-pressed="true"',
                         "<textarea", "contenteditable"):
            self.assertNotIn(leftover, body, leftover)
        self.assertNotIn("data-theme=", first.split("<head", 1)[0])
        self.assertIsNone(re.search(r"<details[^>]*\sopen", first), "an opened fold was saved")
        fails, _ = cr.check(self.root / "report.html")
        self.assertEqual(fails, [])
        # saving again right away, while the status note is still up, writes the same bytes
        self.keep()
        self.assertEqual(self.saved(), first)
        # and the saved page still works after a reload
        self.page.reload()
        self.fix_on()
        self.retype("main h1", "第二次")
        self.keep()
        self.assertIn("<h1>第二次</h1>", self.saved())
        self.assertEqual(self.saved().replace("第二次", "乾淨的存檔"), first)

    def test_text_beside_an_element_keeps_the_element(self):
        self.page.evaluate("""() => {
            const p = document.querySelector('main .lede');
            p.innerHTML = '前段文字 <span class="chip live">標籤</span> 後段文字';
        }""")
        self.fix_on()
        self.open_box("main .lede", position={"x": 12, "y": 10})
        self.assertEqual(self.page.input_value("textarea.fix-box"), "前段文字")
        self.page.fill("textarea.fix-box", "改過的前段")
        self.page.press("textarea.fix-box", "Enter")
        html = self.page.inner_html("main .lede")
        self.assertEqual(html, '改過的前段 <span class="chip live">標籤</span> 後段文字')

    def test_markup_typed_or_pasted_stays_text(self):
        self.fix_on()
        self.retype("main h1", "<b>粗體</b> & <img src=x onerror=alert(1)>")
        self.assertEqual(self.page.locator("main h1 b, main h1 img").count(), 0)
        self.assertEqual(self.page.inner_text("main h1"), "<b>粗體</b> & <img src=x onerror=alert(1)>")
        self.keep()
        self.assertIn("&lt;b&gt;粗體&lt;/b&gt; &amp; &lt;img", self.saved())

    def test_line_breaks_become_spaces(self):
        self.fix_on()
        self.open_box("main h1")
        self.page.fill("textarea.fix-box", "第一行\n第二行")
        self.page.press("textarea.fix-box", "Enter")
        self.assertEqual(self.page.evaluate("document.querySelector('main h1').firstChild.nodeValue"), "第一行 第二行")

    def test_escape_cancels_and_empty_is_refused(self):
        self.fix_on()
        self.retype("main h1", "不要這個", key="Escape")
        self.assertEqual(self.page.inner_text("main h1"), TITLE)
        self.retype("main h1", "   ")
        self.assertEqual(self.page.inner_text("main h1"), TITLE)
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 0)

    def test_enter_that_confirms_an_input_method_candidate_does_not_close_the_box(self):
        self.fix_on()
        self.open_box("main h1")
        self.page.evaluate("""() => {
            const box = document.querySelector('textarea.fix-box');
            box.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', isComposing: true, bubbles: true, cancelable: true}));
            // Safari reports the candidate-confirming Enter with keyCode 229 and isComposing false
            box.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', keyCode: 229, bubbles: true, cancelable: true}));
        }""")
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 1)

    def test_clicking_elsewhere_keeps_the_change(self):
        self.fix_on()
        self.open_box("main h1")
        self.page.fill("textarea.fix-box", "點旁邊也算完成")
        self.page.click("footer")
        self.assertEqual(self.page.inner_text("main h1"), "點旁邊也算完成")

    def test_code_and_buttons_are_off_limits(self):
        self.fix_on()
        self.page.evaluate("""() => {
            const add = (html) => document.querySelector('main').insertAdjacentHTML('beforeend', html);
            add('<p id="t-code">前 <code>inline code</code></p>');
            add('<p id="t-nofix" data-no-fix>不能改的段落</p>');
            add('<p id="t-pre" style="white-space:pre-line">保留換行的段落</p>');
            add('<p id="t-ok">可以改的段落</p>');
        }""")
        at_text = {"x": 14, "y": 12}
        for selector in (".copy pre", ".copy [data-copy]", "#t-code code", "#t-nofix", "#t-pre"):
            self.page.click(selector, position=at_text)
            self.assertEqual(self.page.locator("textarea.fix-box").count(), 0, selector)
        self.page.click("#t-ok", position=at_text)   # the same click on ordinary text does open
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 1)

    def test_click_beside_the_text_or_outside_main_opens_nothing(self):
        self.page.evaluate("""() => {
            document.querySelector('main').insertAdjacentHTML('afterbegin', '<p id="t-short">短</p>');
            document.body.insertAdjacentHTML('beforeend', '<p id="t-out" style="padding:20px">main 外面的字</p>');
        }""")
        self.fix_on()
        width = self.page.evaluate("document.querySelector('#t-short').getBoundingClientRect().width")
        self.page.click("#t-short", position={"x": width - 20, "y": 12})   # far right: empty space
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 0)
        self.page.click("#t-out", position={"x": 30, "y": 30})
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 0)
        self.page.click("#t-short", position={"x": 6, "y": 12})
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 1)

    def test_special_spaces_survive_and_an_unchanged_box_changes_nothing(self):
        self.page.evaluate("""() => {
            document.querySelector('main h1').textContent = '\\n  甲乙\\u00a0丙丁\\u3000戊己  ';
        }""")
        before = self.page.evaluate("document.querySelector('main h1').firstChild.nodeValue")
        self.fix_on()
        self.open_box("main h1")
        self.assertEqual(self.page.input_value("textarea.fix-box"), "甲乙\u00a0丙丁\u3000戊己")
        self.page.press("textarea.fix-box", "Enter")
        self.assertEqual(self.page.evaluate("document.querySelector('main h1').firstChild.nodeValue"), before)
        self.assertFalse(self.page.evaluate("document.body.classList.contains('unsaved')"))
        self.retype("main h1", "甲乙\u00a0丙丁\u3000改過")
        self.assertEqual(self.page.evaluate("document.querySelector('main h1').firstChild.nodeValue"),
                         "\n  甲乙\u00a0丙丁\u3000改過  ")

    def test_shift_enter_keeps_the_box_open(self):
        self.fix_on()
        self.open_box("main h1")
        self.page.press("textarea.fix-box", "Shift+Enter")
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 1)

    def test_unsaved_state_is_shown_asked_about_and_cleared_by_a_save(self):
        leaving = """() => { const ev = new Event('beforeunload', {cancelable: true});
                             window.dispatchEvent(ev); return ev.defaultPrevented; }"""
        self.assertFalse(self.page.evaluate(leaving))
        self.fix_on()
        self.assertFalse(self.page.evaluate(leaving), "fix mode alone is not a change")
        self.retype("main h1", "還沒存")
        self.assertTrue(self.page.evaluate(leaving))
        self.page.click("[data-fix-toggle]")              # leave fix mode with a change pending
        self.assertTrue(self.page.is_visible("[data-fix-keep]"), "the save button must stay while unsaved")
        self.assertTrue(self.page.evaluate("document.body.classList.contains('unsaved')"))
        self.keep()
        self.page.wait_for_function("!document.body.classList.contains('unsaved')")
        self.assertFalse(self.page.evaluate(leaving))
        self.assertFalse(self.page.is_visible("[data-fix-keep]"))
        self.assertIn("已存回原檔", self.page.inner_text(".fix-note"))
        self.page.wait_for_timeout(3600)                   # a save result stays until tapped
        self.assertEqual(self.page.locator(".fix-note").count(), 1)
        self.page.click(".fix-note")
        self.assertEqual(self.page.locator(".fix-note").count(), 0)

    def test_two_presses_send_one_write(self):
        puts = []
        self.page.on("request", lambda r: puts.append(r.url) if r.method == "PUT" else None)
        self.fix_on()
        self.retype("main h1", "連按兩下")
        self.page.evaluate("() => { const b = document.querySelector('[data-fix-keep]'); b.click(); b.click(); }")
        self.page.wait_for_function("!document.body.classList.contains('unsaved')")
        self.assertEqual(len(puts), 1)
        self.assertEqual(len(self.history()), 1)
        self.assertIn("已存回原檔", self.page.inner_text(".fix-note"))

    def test_a_200_without_the_server_receipt_is_not_a_save(self):
        original = self.saved()
        self.page.route("**/report.html", lambda route: route.fulfill(status=200, content_type="application/json", body='{"ok": true}')
                        if route.request.method == "PUT" else route.continue_())
        self.fix_on()
        self.retype("main h1", "假的成功")
        with self.page.expect_download():
            self.page.click("[data-fix-keep]")
        self.page.wait_for_selector(".fix-note")
        self.assertIn("寫不回原檔", self.page.inner_text(".fix-note"))
        self.assertEqual(self.saved(), original)
        self.assertTrue(self.page.evaluate("document.body.classList.contains('unsaved')"))

    def test_a_change_made_while_a_save_is_on_its_way_stays_unsaved(self):
        # hold the write back for a moment inside the page, so a second edit can land before the reply
        self.page.evaluate("""() => {
            const send = window.fetch.bind(window);
            window.fetch = (...args) => new Promise(resolve => setTimeout(() => resolve(send(...args)), 900));
        }""")
        self.fix_on()
        self.retype("main h1", "第一段")
        self.page.click("[data-fix-keep]")
        self.retype("main .lede", "存檔途中改的第二段")   # typed before the reply arrives
        self.page.wait_for_selector(".fix-note:has-text('已存回原檔')")
        self.assertIn("<h1>第一段</h1>", self.saved())
        self.assertNotIn("存檔途中改的第二段", self.saved())
        self.assertTrue(self.page.evaluate("document.body.classList.contains('unsaved')"))
        self.assertTrue(self.page.is_visible("[data-fix-keep]"))
        self.assertIn("再按一次", self.page.inner_text(".fix-note"))

    def test_keyboard_save_is_left_to_the_browser_when_nothing_is_being_fixed(self):
        prevented = self.page.evaluate("""() => {
            const ev = new KeyboardEvent('keydown', {key: 's', ctrlKey: true, bubbles: true, cancelable: true});
            window.dispatchEvent(ev); return ev.defaultPrevented; }""")
        self.assertFalse(prevented)

    def test_wider_than_a_phone_the_tools_do_not_sit_on_the_content(self):
        self.page.set_viewport_size({"width": 800, "height": 700})
        self.fix_on()
        gap = self.page.evaluate("""() => {
            const card = document.querySelector('main .cards').getBoundingClientRect();
            const tool = document.querySelector('[data-fix-keep]').getBoundingClientRect();
            return tool.left - card.right; }""")
        self.assertGreaterEqual(gap, 0)

    def test_saving_closes_an_open_box_first_and_so_does_leaving_fix_mode(self):
        self.fix_on()
        self.open_box("main h1")
        self.page.fill("textarea.fix-box", "框還開著就存")
        with self.page.expect_response(lambda r: r.request.method == "PUT"):
            self.page.keyboard.press("Control+s")
        self.assertIn("<h1>框還開著就存</h1>", self.saved())
        self.assertNotIn("<textarea", self.saved().split("<script>")[0])
        self.open_box("main h1")
        self.page.fill("textarea.fix-box", "離開模式也算完成")
        self.page.evaluate("document.querySelector('[data-fix-toggle]').onclick()")
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 0)
        self.assertEqual(self.page.inner_text("main h1"), "離開模式也算完成")

    def test_text_replaced_by_the_page_while_the_box_is_open_is_reported(self):
        self.fix_on()
        self.open_box("main h1")
        self.page.fill("textarea.fix-box", "打到一半")
        self.page.evaluate("document.querySelector('main h1').textContent = '頁面自己換掉了'")
        self.page.press("textarea.fix-box", "Enter")
        self.assertEqual(self.page.inner_text("main h1"), "頁面自己換掉了")
        self.assertIn("沒有套用", self.page.inner_text(".fix-note"))

    def test_the_older_caret_lookup_also_works(self):
        if not self.page.evaluate("typeof document.caretRangeFromPoint === 'function'"):
            self.skipTest("this engine has no caretRangeFromPoint")
        self.page.evaluate("document.caretPositionFromPoint = undefined")
        self.fix_on()
        self.retype("main h1", "舊的查法")
        self.assertEqual(self.page.inner_text("main h1"), "舊的查法")

    def test_narrow_screen_keeps_the_tools_off_the_text(self):
        self.page.set_viewport_size({"width": 375, "height": 700})
        self.fix_on()
        boxes = self.page.evaluate("""() => ['[data-theme-toggle]', '[data-fix-toggle]', '[data-fix-keep]']
            .map(s => document.querySelector(s).getBoundingClientRect()).map(r => [r.top, r.bottom, r.left, r.right])""")
        for top, bottom, left, right in boxes:
            self.assertGreater(top, 700 - 70)
            self.assertLessEqual(right, 375)
        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"), 375)
        # scrolled to the end, the last line of content is above the tool row
        self.page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
        footer_bottom = self.page.evaluate("document.querySelector('footer').getBoundingClientRect().bottom")
        self.assertLess(footer_bottom, min(b[0] for b in boxes))

    def test_summary_text_is_edited_without_toggling_the_fold(self):
        self.fix_on()
        before = self.page.evaluate("document.querySelector('details').open")
        self.retype("details summary", "新的摺疊標題", position={"x": 60, "y": 12})
        self.assertEqual(self.page.evaluate("document.querySelector('details').open"), before)
        self.assertEqual(self.page.inner_text("details summary"), "新的摺疊標題")

    def test_keyboard_save(self):
        self.fix_on()
        self.retype("main h1", "鍵盤存檔")
        with self.page.expect_response(lambda r: r.request.method == "PUT") as waiting:
            self.page.keyboard.press("Control+s")
        self.assertEqual(waiting.value.status, 200)
        self.assertIn("<h1>鍵盤存檔</h1>", self.saved())

    def test_copy_button_label_is_not_saved(self):
        self.fix_on()
        self.retype("main h1", "複製鈕")
        self.page.evaluate("document.querySelector('[data-copy]').textContent = '已複製'")
        self.keep()
        self.assertNotIn("已複製</button>", self.saved())
        self.assertIn(">複製</button>", self.saved())

    def test_folder_address_writes_index_html(self):
        self.page.goto(f"{self.base}/sub/")
        self.fix_on()
        self.retype("main h1", "子資料夾首頁")
        reply = self.keep()
        self.assertEqual(reply.status, 200)
        self.assertIn("<h1>子資料夾首頁</h1>", self.saved("sub/index.html"))
        self.assertNotIn("子資料夾首頁", self.saved("report.html"))

    def test_when_the_server_refuses_the_user_gets_a_download_and_the_file_is_untouched(self):
        original = self.saved()
        self.page.route("**/report.html", lambda route: route.fulfill(status=403, body="{}")
                        if route.request.method == "PUT" else route.continue_())
        self.fix_on()
        self.retype("main h1", "下載這一份")
        with self.page.expect_download() as waiting:
            self.page.click("[data-fix-keep]")
        download = waiting.value
        self.assertEqual(download.suggested_filename, "report.html")
        got = Path(download.path()).read_text(encoding="utf-8")
        self.assertIn("<h1>下載這一份</h1>", got)
        self.assertEqual(self.saved(), original)
        self.page.wait_for_selector(".fix-note")
        self.assertIn("寫不回原檔", self.page.inner_text(".fix-note"))

    def test_opened_as_a_file_it_downloads(self):
        self.page.goto((self.root / "report.html").as_uri())
        original = self.saved()
        self.fix_on()
        self.retype("main h1", "直接開檔")
        with self.page.expect_download() as waiting:
            self.page.click("[data-fix-keep]")
        got = Path(waiting.value.path()).read_text(encoding="utf-8")
        self.assertIn("<h1>直接開檔</h1>", got)
        self.assertEqual(self.saved(), original)

    def test_page_without_fix_buttons_still_works(self):
        text = re.sub(r'<button class="tool (?:fix|keep)"[^>]*>[^<]*</button>\n?', "", self.saved())
        self.assertNotIn("<button class=\"tool fix\"", text)
        (self.root / "plain.html").write_text(text, encoding="utf-8")
        self.page.goto(f"{self.base}/plain.html")
        self.assertEqual(self.page.locator("[data-fix-toggle], [data-fix-keep]").count(), 0)
        self.page.click("[data-theme-toggle]")
        self.assertIn(self.page.get_attribute("html", "data-theme"), ("dark", "light"))
        self.page.click("[data-copy]")
        self.page.wait_for_function("document.querySelector('[data-copy]').textContent !== '複製'")
        self.page.click("main h1", position={"x": 14, "y": 14})
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 0)


class ChromiumFixModeTest(FixModeMixin, unittest.TestCase):
    engine = "chromium"


class WebKitFixModeTest(FixModeMixin, unittest.TestCase):
    engine = "webkit"


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_REPORT_PAGE_TESTS_TEST_FIX_MODE_BROWSER_PY_CF8805360E

# report-page/tests/test_serve_report.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/tests/test_serve_report.py")"
cat > "{{SYNC_ROOT}}/skills/report-page/tests/test_serve_report.py" <<'AGENT_LAZYPACK_REPORT_PAGE_TESTS_TEST_SERVE_REPORT_PY_3DE80E018B'
"""serve_report.py 的測試（讀檔與寫回）。執行：cd skills/report-page && python3 -m unittest discover -s tests"""
import contextlib
import http.client
import io
import json
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.parse import quote

SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))
import serve_report as sr  # noqa: E402

PAGE = "<!doctype html>\n<html><body><p>new</p></body></html>\n"


class LiveServer:
    """A serve_report server on a free port, for tests in this folder."""

    def __init__(self, root: Path):
        self.root = root
        self.httpd = sr.LocalServer(("127.0.0.1", 0), None)
        self.port = self.httpd.server_address[1]
        self.httpd.RequestHandlerClass = sr.build_handler(root, self.port)
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=5)

    def call(self, method, path, body=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                conn.request(method, quote(path), body=body, headers=headers or {})
                res = conn.getresponse()
                return res.status, res.read(), res.getheader("Content-Type") or ""
        finally:
            conn.close()


class ServeReportTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        (self.root / "report.html").write_text("<!doctype html><p>old</p>", encoding="utf-8")
        (self.root / "notes.txt").write_text("keep", encoding="utf-8")
        (self.root / ".env").write_text("SECRET", encoding="utf-8")
        (self.root / "sub").mkdir()
        (self.root / "sub" / "report.html").write_text("<!doctype html><p>sub old</p>", encoding="utf-8")
        (self.root / "中文 報告.html").write_text("<!doctype html><p>舊</p>", encoding="utf-8")
        self.outside = self.root.parent / (self.root.name + "-outside.html")
        self.outside.write_text("<!doctype html><p>outside</p>", encoding="utf-8")
        self.srv = LiveServer(self.root)
        self.good = {"Content-Type": "text/html; charset=utf-8", sr.MARK: "1"}

    def tearDown(self):
        self.srv.close()
        self.outside.unlink()
        self.tmp.cleanup()

    def put(self, path, body=PAGE, headers=None):
        raw = body if isinstance(body, bytes) else body.encode("utf-8")
        status, data, _ = self.srv.call("PUT", path, raw, self.good if headers is None else headers)
        return status, json.loads(data.decode("utf-8"))

    def text(self, rel):
        return (self.root / rel).read_text(encoding="utf-8")

    def history(self):
        folder = self.root / sr.HISTORY
        return sorted(p.name for p in folder.iterdir()) if folder.is_dir() else []

    # ---- reading ----
    def test_get_serves_pages_and_assets(self):
        status, data, ctype = self.srv.call("GET", "/report.html")
        self.assertEqual((status, data.decode()), (200, "<!doctype html><p>old</p>"))
        self.assertIn("text/html", ctype)
        self.assertEqual(self.srv.call("GET", "/notes.txt")[0], 200)
        self.assertEqual(self.srv.call("GET", "/中文 報告.html")[0], 200)
        self.assertEqual(self.srv.call("GET", "/missing.html")[0], 404)

    def test_get_folder_lists_html_files(self):
        status, data, _ = self.srv.call("GET", "/")
        self.assertEqual(status, 200)
        page = data.decode("utf-8")
        self.assertIn("report.html", page)
        self.assertIn(quote("/中文 報告.html"), page)
        self.assertNotIn("notes.txt", page)

    def test_get_refuses_dot_files_history_and_outside(self):
        self.put("/report.html")
        self.assertEqual(self.srv.call("GET", "/.env")[0], 403)
        self.assertEqual(self.srv.call("GET", f"/{sr.HISTORY}/{self.history()[0]}")[0], 403)
        self.assertEqual(self.srv.call("GET", f"/../{self.outside.name}")[0], 403)

    def test_get_refuses_another_host_name(self):
        self.assertEqual(self.srv.call("GET", "/report.html", headers={"Host": "evil.example"})[0], 403)

    # ---- writing ----
    def test_put_replaces_the_file_and_keeps_the_old_version(self):
        status, note = self.put("/report.html")
        self.assertEqual(status, 200)
        self.assertEqual(self.text("report.html"), PAGE)
        self.assertEqual(note["saved"], "report.html")
        kept = self.history()
        self.assertEqual(len(kept), 1)
        self.assertEqual(self.text(f"{sr.HISTORY}/{kept[0]}"), "<!doctype html><p>old</p>")
        self.assertEqual(note["previous"], f"{sr.HISTORY}/{kept[0]}")
        self.assertEqual([p.name for p in self.root.iterdir() if p.name.endswith(".writing")], [])

    def test_two_quick_writes_keep_two_versions(self):
        self.put("/report.html", PAGE)
        self.put("/report.html", PAGE.replace("new", "newer"))
        kept = self.history()
        self.assertEqual(len(kept), 2)
        self.assertEqual({self.text(f"{sr.HISTORY}/{k}") for k in kept}, {"<!doctype html><p>old</p>", PAGE})

    def test_same_name_in_a_subfolder_gets_its_own_history_name(self):
        self.put("/report.html")
        self.put("/sub/report.html")
        kept = self.history()
        self.assertEqual(len(kept), 2)
        self.assertTrue(any(k.startswith("sub__report.") for k in kept), kept)
        self.assertEqual(self.text("sub/report.html"), PAGE)

    def test_put_works_for_names_with_spaces_and_cjk(self):
        self.assertEqual(self.put("/中文 報告.html")[0], 200)
        self.assertEqual(self.text("中文 報告.html"), PAGE)

    def test_put_needs_the_marker_and_html_type(self):
        self.assertEqual(self.put("/report.html", headers={"Content-Type": "text/html"})[0], 415)
        self.assertEqual(self.put("/report.html", headers={"Content-Type": "text/plain", sr.MARK: "1"})[0], 415)
        self.assertEqual(self.put("/report.html", headers={"Content-Type": "application/json", sr.MARK: "1"})[0], 415)
        self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>")
        self.assertEqual(self.history(), [])

    def test_put_refuses_a_foreign_origin_or_host(self):
        self.assertEqual(self.put("/report.html", headers=dict(self.good, Origin="http://evil.example"))[0], 403)
        self.assertEqual(self.put("/report.html", headers=dict(self.good, Origin="null"))[0], 403)
        self.assertEqual(self.put("/report.html", headers=dict(self.good, Host="evil.example"))[0], 403)
        self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>")
        own = dict(self.good, Origin=f"http://127.0.0.1:{self.srv.port}")
        self.assertEqual(self.put("/report.html", headers=own)[0], 200)

    def test_put_only_replaces_existing_html_inside_the_folder(self):
        self.assertEqual(self.put("/notes.txt")[0], 403)
        self.assertEqual(self.put("/new.html")[0], 404)
        self.assertEqual(self.put("/")[0], 403)
        self.assertEqual(self.put(f"/../{self.outside.name}")[0], 403)
        self.assertEqual(self.put("/.hidden.html")[0], 403)
        self.assertEqual(self.text("notes.txt"), "keep")
        self.assertFalse((self.root / "new.html").exists())
        self.assertEqual(self.outside.read_text(encoding="utf-8"), "<!doctype html><p>outside</p>")

    def test_put_cannot_touch_history_in_any_letter_case(self):
        self.put("/report.html")
        name = self.history()[0]
        for folder in (sr.HISTORY, sr.HISTORY.upper(), sr.HISTORY.title()):
            self.assertEqual(self.put(f"/{folder}/{name}", "<!doctype html>HACK")[0], 403, folder)
        self.assertEqual(self.text(f"{sr.HISTORY}/{name}"), "<!doctype html><p>old</p>")

    def test_put_refuses_a_symlink_that_points_outside(self):
        link = self.root / "link.html"
        try:
            link.symlink_to(self.outside)
        except OSError:
            self.skipTest("symlinks unavailable")
        self.assertEqual(self.put("/link.html")[0], 403)
        self.assertEqual(self.outside.read_text(encoding="utf-8"), "<!doctype html><p>outside</p>")

    def test_put_checks_the_body(self):
        self.assertEqual(self.put("/report.html", "<p>no doctype</p>")[0], 422)
        self.assertEqual(self.put("/report.html", "123")[0], 422)
        self.assertEqual(self.put("/report.html", b"\xff\xfe\x00bad")[0], 400)
        self.assertEqual(self.put("/report.html", "")[0], 400)
        self.assertEqual(self.put("/report.html", "﻿  <!DOCTYPE HTML><p>bom</p>")[0], 200)

    def test_put_checks_the_declared_length(self):
        too_big = dict(self.good, **{"Content-Length": str(sr.LIMIT + 1)})
        self.assertEqual(self.put("/report.html", "x", headers=too_big)[0], 413)
        not_a_number = dict(self.good, **{"Content-Length": "abc"})
        self.assertEqual(self.put("/report.html", "x", headers=not_a_number)[0], 411)
        self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>")

    def test_links_inside_the_folder_cannot_reach_dot_files_or_history(self):
        self.put("/report.html")
        name = self.history()[0]
        try:
            (self.root / "old").symlink_to(self.root / sr.HISTORY, target_is_directory=True)
            (self.root / "env.html").symlink_to(self.root / ".env")
        except OSError:
            self.skipTest("symlinks unavailable")
        self.assertEqual(self.srv.call("GET", f"/old/{name}")[0], 403)
        self.assertEqual(self.put(f"/old/{name}", "<!doctype html>HACK")[0], 403)
        self.assertEqual(self.srv.call("GET", "/env.html")[0], 403)
        self.assertEqual(self.text(f"{sr.HISTORY}/{name}"), "<!doctype html><p>old</p>")

    def test_origin_and_host_must_match_exactly(self):
        port = self.srv.port
        for origin in (f"http://127.0.0.1:{port}.evil.example", f"http://127.0.0.1:{port + 1}",
                       f"https://127.0.0.1:{port}", f"http://127.0.0.1:{port}/"):
            self.assertEqual(self.put("/report.html", headers=dict(self.good, Origin=origin))[0], 403, origin)
        for host in (f"127.0.0.1:{port + 1}", "127.0.0.1", f"127.0.0.1:{port}.evil.example"):
            self.assertEqual(self.put("/report.html", headers=dict(self.good, Host=host))[0], 403, host)
            self.assertEqual(self.srv.call("GET", "/report.html", headers={"Host": host})[0], 403, host)
        self.assertEqual(self.put("/report.html", headers=dict(self.good, Host=f"localhost:{port}"))[0], 200)

    def test_line_endings_and_characters_are_written_exactly(self):
        body = "<!doctype html>\r\n<p>甲\u00a0乙\u3000丙</p>\r\n"
        self.assertEqual(self.put("/report.html", body)[0], 200)
        self.assertEqual((self.root / "report.html").read_bytes(), body.encode("utf-8"))

    def test_many_writes_at_once_all_succeed_and_every_version_is_kept(self):
        import threading
        bodies = [PAGE.replace("new", f"v{i}") for i in range(12)]
        results = []

        def send(body):
            try:
                results.append(self.put("/report.html", body)[0])
            except Exception as err:  # a dropped connection is a failure here
                results.append(repr(err))

        threads = [threading.Thread(target=send, args=(b,)) for b in bodies]
        for th in threads:
            th.start()
        for th in threads:
            th.join(timeout=20)
        self.assertEqual(results, [200] * 12)
        kept = [self.text(f"{sr.HISTORY}/{k}") for k in self.history()]
        self.assertEqual(len(kept), 12)
        final = self.text("report.html")
        self.assertIn(final, bodies)
        # the 12 kept versions are the original plus every body except the one now on disk
        self.assertEqual(sorted(kept), sorted(["<!doctype html><p>old</p>"] + [b for b in bodies if b != final]))
        self.assertEqual([p.name for p in self.root.iterdir() if p.name.endswith(".writing")], [])

    def test_a_failed_write_leaves_the_file_and_no_draft(self):
        original = sr.os.replace

        def broken(src, dst):
            raise OSError(28, "No space left on device")

        sr.os.replace = broken
        try:
            status, note = self.put("/report.html")
        finally:
            sr.os.replace = original
        self.assertEqual(status, 500)
        self.assertIn("cannot write", note["error"])
        self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>")
        self.assertEqual([p.name for p in self.root.iterdir() if p.name.endswith(".writing")], [])

    def test_length_must_be_plain_digits(self):
        for odd in ("\u00b2", "\u0665", "+5", "5.0"):
            headers = dict(self.good, **{"Content-Length": odd})
            conn = http.client.HTTPConnection("127.0.0.1", self.srv.port, timeout=5)
            try:
                conn.putrequest("PUT", "/report.html")
                for k, v in headers.items():
                    conn.putheader(k, v.encode("utf-8") if isinstance(v, str) else v)
                conn.endheaders()
                self.assertEqual(conn.getresponse().status, 411, repr(odd))
            finally:
                conn.close()
        self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>")

    def test_replies_carry_the_fixed_headers(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.srv.port, timeout=5)
        try:
            conn.request("GET", "/report.html")
            res = conn.getresponse()
            res.read()
            self.assertEqual(res.getheader("Cache-Control"), "no-store")
            self.assertEqual(res.getheader("X-Content-Type-Options"), "nosniff")
            self.assertEqual(res.getheader("Cross-Origin-Resource-Policy"), "same-origin")
        finally:
            conn.close()

    def test_folder_without_slash_redirects_and_file_with_slash_is_missing(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.srv.port, timeout=5)
        try:
            conn.request("GET", "/sub")
            res = conn.getresponse()
            res.read()
            self.assertEqual((res.status, res.getheader("Location")), (301, "/sub/"))
        finally:
            conn.close()
        self.assertEqual(self.srv.call("GET", "/report.html/")[0], 404)

    def test_listing_escapes_file_names(self):
        (self.root / "a&b <i>.html").write_text("<!doctype html>", encoding="utf-8")
        page = self.srv.call("GET", "/")[1].decode("utf-8")
        self.assertIn("a&amp;b &lt;i&gt;.html", page)
        self.assertNotIn("<i>.html", page)

    def test_a_refused_write_closes_the_connection_so_its_body_is_never_run(self):
        hidden = (f"PUT /report.html HTTP/1.1\r\nHost: 127.0.0.1:{self.srv.port}\r\n"
                  f"Content-Type: text/html\r\n{sr.MARK}: 1\r\nContent-Length: {len(PAGE.encode())}\r\n\r\n{PAGE}")
        import socket
        for first in ("PUT /notes.txt HTTP/1.1", "GET /report.html HTTP/1.1"):
            with socket.create_connection(("127.0.0.1", self.srv.port), timeout=5) as sock:
                head = (f"{first}\r\nHost: 127.0.0.1:{self.srv.port}\r\nContent-Type: text/html\r\n"
                        f"{sr.MARK}: 1\r\nContent-Length: {len(hidden.encode())}\r\n\r\n")
                sock.sendall((head + hidden).encode("utf-8"))
                sock.settimeout(3)
                chunks = b""
                try:
                    while True:
                        got = sock.recv(65536)
                        if not got:
                            break
                        chunks += got
                except OSError:
                    pass
            self.assertEqual(chunks.count(b"HTTP/1.1 "), 1, first)
            self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>", first)

    def test_a_body_shorter_than_declared_is_not_written(self):
        import socket
        with socket.create_connection(("127.0.0.1", self.srv.port), timeout=5) as sock:
            head = (f"PUT /report.html HTTP/1.1\r\nHost: 127.0.0.1:{self.srv.port}\r\nContent-Type: text/html\r\n"
                    f"{sr.MARK}: 1\r\nContent-Length: 5000\r\n\r\n<!doctype html><p>cut")
            sock.sendall(head.encode("utf-8"))
            sock.shutdown(socket.SHUT_WR)
            sock.settimeout(5)
            reply = b""
            try:
                while True:
                    got = sock.recv(65536)
                    if not got:
                        break
                    reply += got
            except OSError:
                pass
        self.assertTrue(reply.startswith(b"HTTP/1.1 400"), reply[:40])
        self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>")
        self.assertEqual(self.history(), [])

    def test_the_file_keeps_its_permissions(self):
        import os
        import stat
        target = self.root / "report.html"
        os.chmod(target, 0o644)
        self.assertEqual(self.put("/report.html")[0], 200)
        self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o644)

    def test_folder_redirect_works_for_names_with_spaces_and_cjk(self):
        (self.root / "子 資料夾").mkdir()
        (self.root / "子 資料夾" / "index.html").write_text("<!doctype html><p>子</p>", encoding="utf-8")
        conn = http.client.HTTPConnection("127.0.0.1", self.srv.port, timeout=5)
        try:
            conn.request("GET", quote("/子 資料夾"))
            res = conn.getresponse()
            res.read()
            self.assertEqual((res.status, res.getheader("Location")), (301, quote("/子 資料夾") + "/"))
        finally:
            conn.close()
        self.assertEqual(self.srv.call("GET", "/子 資料夾/")[0], 200)

    def test_links_that_point_at_each_other_are_just_missing(self):
        try:
            (self.root / "a.html").symlink_to(self.root / "b.html")
            (self.root / "b.html").symlink_to(self.root / "a.html")
        except OSError:
            self.skipTest("symlinks unavailable")
        self.assertIn(self.srv.call("GET", "/a.html")[0], (403, 404))
        self.assertIn(self.put("/a.html")[0], (403, 404))

    def test_other_methods_are_not_implemented(self):
        self.assertEqual(self.srv.call("POST", "/report.html", b"x", self.good)[0], 501)
        self.assertEqual(self.srv.call("DELETE", "/report.html")[0], 501)
        self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>")


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_REPORT_PAGE_TESTS_TEST_SERVE_REPORT_PY_3DE80E018B

test -f "{{SYNC_ROOT}}/skills/report-page/SKILL.md" && echo "report-page installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
