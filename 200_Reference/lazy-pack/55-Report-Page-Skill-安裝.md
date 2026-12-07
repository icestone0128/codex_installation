# 55-Report Page Skill 安裝

> 2026-10-17 建立。依外部教材描述的「一頁報告」能力，以自己的話重寫成 Codex／Claude／AntiGravity 三 Agent 共用的 `report-page`；
> HTML 範本、本機存檔伺服器與規格檢查腳本都是本 repo 自行撰寫，不含任何第三方品牌頁尾。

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
- Python 3（檢查腳本與本機存檔伺服器只用標準函式庫）。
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

3. 需要讓 ⌘S 寫回原檔時，Agent 會替你執行：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/report-page/scripts/serve_report.py" "<報告所在資料夾>"
   ```

   它只綁 `127.0.0.1`，只覆蓋資料夾內既有的 `.html`（不碰 `.bak/`），覆蓋前把舊版存進 `.bak/`，同一秒存兩次也不會互相覆蓋；只接受本機頁面送出的 JSON 存檔請求，別的網站無法跨站覆蓋。

## 驗證

- `check_report.py` 沒有 FAIL（外部資源、base64 影音、`palt`、深色 token 三處、切換鈕、`<title>`、viewport）。
- 淺色與深色、375px 與桌面寬度都沒有整頁橫向捲動。
- 只看第一屏與圖形，讀者答得出「選哪個／過了沒、為什麼、下一步」。
- 新對話輸入 `$report-page` 或「做一頁給我看」能正確觸發。

## 踩坑修正

- **直接雙擊開啟時 ⌘S 是下載新檔**，不會覆蓋原檔；要寫回原檔用 `serve_report.py` 開。
- **不要用 mermaid**：內嵌執行檔會讓頁面膨脹成好幾 MB，外連又違反離線規格；用 CSS 或 inline SVG。
- **不要開 `font-feature-settings: "palt"`**：全形標點會被壓窄。
- **要交出去的資料夾先清掉 `.DS_Store`、`.bak/`、`__pycache__/`**，`.gitignore` 擋不住複製與壓縮。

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
  version: "0.1.2"
  last-updated: "2026-12-02"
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
2. **前後對照**：有數字就放數字，例如 `1.4s → 0.3s`。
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

元件寫法、長報告的側邊目錄、中文排版與字型子集、版面禁忌都在 `references/visual-patterns.md`。起手式直接用 `assets/report-shell.html`，它已經內建深淺色 token、切換鈕、流程條、KPI、長條、對照卡、收合、複製區與就地改字。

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

## 就地改字

文字多、之後一定會想改字的報告，預設內建改字功能，不用等人開口：讓人自己改五個字，比叫 Agent 重讀、重寫、重驗一輪快得多。

- `assets/report-shell.html` 已內建：按 ⌘E（Windows 用 Ctrl+E）進出編輯模式，⌘S 存檔。只有「沒有子元素的文字節點」可以改，避免一個退格鍵刪掉整張卡；夾在元素旁邊的裸文字會在進入編輯時暫時包起來，存檔時還原。
- 直接雙擊開啟時，⌘S 會下載一份新檔，不會覆蓋原檔。要寫回原檔，替使用者執行 `python3 scripts/serve_report.py <報告資料夾>`，給他可以點的網址：它只綁 `127.0.0.1`、只接受資料夾內的 `.html`，覆蓋前把舊版存進 `.bak/`。
- 純資料表、需要精算版位的印刷稿、要正式對外的頁面不要開改字。
- 交付前真的按 ⌘E 逐區點一次，確認每段文字都改得到。

## 存放與交付

- 檔名用 `YYYY-MM-DD_主題.html`，日期用當地日期。專案有 `100_Todo/` 時放 `100_Todo/drafts/reports/`（定稿可移到 `100_Todo/projects/<任務名>/`）；沒有就放目前專案的 `reports/`，並告訴使用者路徑。用 `ls` 確認檔案真的在那裡。
- 一定要留一份在本機；只存在聊天或雲端的頁面，換個對話就找不回來。
- 要交給別人的資料夾，先清掉 `.DS_Store`、`__pycache__/`、`.bak/`、`*.tmp`，刪除用垃圾桶（macOS `trash`），不要 `rm -rf`。`.gitignore` 擋不住複製、壓縮或上傳。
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

- 共用步驟：用 `assets/report-shell.html` 起手，寫完跑 `scripts/check_report.py`，再用瀏覽器看淺色、深色與窄螢幕。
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

.flow{min-width:min-content;display:flex;align-items:stretch}
.flow .step{display:grid;place-items:center;min-width:84px;padding:9px 12px;font-size:.86rem;text-align:center}
.flow .step.on{font-weight:700;border-color:var(--accent);background:var(--accent-soft)}
.flow .to{display:grid;place-items:center;padding:0 8px;color:var(--muted)}

.bars{display:grid;gap:8px;margin:12px 0}
.bar{display:grid;gap:10px;align-items:center;grid-template-columns:7.5em 1fr 4.5em;font-size:.88rem}
.bar .track{height:10px;overflow:hidden;border-radius:999px;background:var(--accent-soft)}
.bar .track i{display:block;height:100%;border-radius:999px;background:var(--accent)}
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
.copy .head{display:flex;justify-content:space-between;align-items:center;padding:6px 12px;
  font-size:.8rem;color:var(--muted);border-bottom:1px solid var(--rule)}
.copy pre{margin:0;padding:12px 14px;overflow-x:auto;font:13px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace}
.copy button{padding:1px 10px;font:inherit;font-size:.78rem;color:var(--accent);cursor:pointer;
  border:1px solid var(--accent);border-radius:999px;background:none}

.theme-switch{position:fixed;z-index:20;top:14px;right:14px;width:36px;height:36px;font-size:16px;cursor:pointer;
  color:var(--text);border:1px solid var(--rule);border-radius:50%;background:var(--card)}

body.editing [data-edit]{outline:1px dashed var(--accent);outline-offset:2px;border-radius:3px}
body.editing [data-edit]:focus{outline-style:solid;background:var(--accent-soft)}
.edit-badge{display:none;position:fixed;z-index:20;left:14px;bottom:14px;padding:4px 10px;font-size:.8rem;
  color:var(--accent);border:1px solid var(--accent);border-radius:999px;background:var(--card)}
body.editing .edit-badge,.edit-badge.show{display:block}

footer{margin-top:56px;padding-top:16px;font-size:.8rem;text-align:center;color:var(--muted);border-top:1px solid var(--rule)}
</style>
</head>
<body>
<button class="theme-switch" type="button" data-theme-toggle aria-label="切換淺色或深色">◐</button>
<div class="edit-badge">編輯模式｜⌘E 結束｜⌘S 存檔</div>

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
    <div class="kpi surface raised"><b>0.3s</b><span>改版後載入時間（實測）</span></div>
    <div class="kpi surface raised"><b>−78%</b><span>相對於現況</span></div>
    <div class="kpi surface raised"><b>3</b><span>待你決定的項目</span></div>
  </div>

  <h2>主流程</h2>
  <div class="scroll">
    <div class="flow">
      <div class="step surface">收集資料</div><div class="to">→</div>
      <div class="step surface on">比較三個方案</div><div class="to">→</div>
      <div class="step surface">你選一個</div><div class="to">→</div>
      <div class="step surface">實作與驗收</div>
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
    <div class="bar"><span>現況</span><div class="track"><i style="width:100%"></i></div><span class="val">1.4s</span></div>
    <div class="bar"><span>方案 A</span><div class="track"><i style="width:21%"></i></div><span class="val">0.3s</span></div>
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
  var doc = document.documentElement;
  var KEY = "report-theme";

  /* ---------- theme ---------- */
  var store = {
    get: function () { try { return window.localStorage.getItem(KEY); } catch (err) { return null; } },
    set: function (value) { try { window.localStorage.setItem(KEY, value); } catch (err) { /* private mode */ } }
  };
  function effectiveTheme() {
    var forced = doc.getAttribute("data-theme");
    if (forced) return forced;
    var query = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
    return query && query.matches ? "dark" : "light";
  }
  var saved = store.get();
  if (saved === "dark" || saved === "light") doc.setAttribute("data-theme", saved);
  document.querySelector("[data-theme-toggle]").addEventListener("click", function () {
    var flipped = { dark: "light", light: "dark" }[effectiveTheme()];
    doc.setAttribute("data-theme", flipped);
    store.set(flipped);
  });

  /* ---------- copy buttons ---------- */
  function copyText(text, done) {
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(done, function () { legacyCopy(text); done(); });
      return;
    }
    legacyCopy(text); done();
  }
  function legacyCopy(text) {
    var box = document.createElement("textarea");
    box.value = text;
    document.body.appendChild(box);
    box.select();
    try { document.execCommand("copy"); } catch (err) { /* nothing else to try */ }
    document.body.removeChild(box);
  }
  Array.prototype.forEach.call(document.querySelectorAll("[data-copy]"), function (btn) {
    btn.addEventListener("click", function onCopyClick() {
      var block = btn.closest(".copy").querySelector("pre");
      copyText(block.innerText, function () {
        btn.textContent = "已複製";
        window.setTimeout(function () { btn.textContent = "複製"; }, 1500);
      });
    });
  });

  /* ---------- in-place editing ---------- */
  var canvas = document.querySelector("main");
  var NOT_TEXT = "script,style,svg,button,pre,code,[data-copy]";
  var state = { editing: false };

  function allNodes() { return Array.prototype.slice.call(canvas.querySelectorAll("*")); }
  function isEditableLeaf(node) {
    return node.children.length === 0 && node.textContent.trim() !== "" && !node.closest(NOT_TEXT);
  }
  function wrapBareText() {
    allNodes().forEach(function (node) {
      if (node.children.length === 0 || node.closest(NOT_TEXT)) return;
      Array.prototype.slice.call(node.childNodes).forEach(function (child) {
        if (child.nodeType !== Node.TEXT_NODE || !child.textContent.trim()) return;
        var holder = document.createElement("span");
        holder.setAttribute("data-bare", "");
        node.insertBefore(holder, child);
        holder.appendChild(child);
      });
    });
  }
  function unwrapBareText() {
    Array.prototype.forEach.call(canvas.querySelectorAll("span[data-bare]"), function (holder) {
      holder.parentNode.replaceChild(document.createTextNode(holder.textContent), holder);
    });
  }
  function applyEditing(turnOn) {
    if (turnOn) {
      wrapBareText();
      allNodes().filter(isEditableLeaf).forEach(function (node) {
        node.setAttribute("data-edit", "");
        node.setAttribute("contenteditable", "plaintext-only");
      });
    } else {
      Array.prototype.forEach.call(canvas.querySelectorAll("[data-edit]"), function (node) {
        node.removeAttribute("data-edit");
        node.removeAttribute("contenteditable");
      });
      unwrapBareText();
    }
    state.editing = turnOn;
    document.body.classList.toggle("editing", turnOn);
  }
  function cleanSource() {
    var resume = state.editing;
    var theme = doc.getAttribute("data-theme");
    applyEditing(false);
    doc.removeAttribute("data-theme");
    if (!document.body.getAttribute("class")) document.body.removeAttribute("class");
    var source = "<!doctype html>\n" + doc.outerHTML;
    if (theme) doc.setAttribute("data-theme", theme);
    if (resume) applyEditing(true);
    return source;
  }
  function saveAsDownload(source) {
    var parts = location.pathname.split("/");
    var fileName = decodeURIComponent(parts[parts.length - 1]) || "report.html";
    var blob = new Blob([source], { type: "text/html" });
    var link = document.createElement("a");
    link.download = fileName;
    link.href = URL.createObjectURL(blob);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  }
  function notice(message) {
    var badge = document.querySelector(".edit-badge");
    var original = badge.textContent;
    badge.textContent = message;
    badge.classList.add("show");
    window.setTimeout(function () { badge.textContent = original; badge.classList.remove("show"); }, 1800);
  }
  function saveReport() {
    var source = cleanSource();
    var served = location.protocol === "http:" || location.protocol === "https:";
    if (!served) { saveAsDownload(source); return; }
    var payload = JSON.stringify({ path: decodeURIComponent(location.pathname), html: source });
    fetch("/__save", { method: "POST", headers: { "Content-Type": "application/json", "X-Report-Save": "1" }, body: payload })
      .then(function (res) { if (!res.ok) throw new Error(String(res.status)); notice("已存回原檔"); })
      .catch(function () { saveAsDownload(source); notice("無法寫回原檔，已改成下載"); });
  }
  window.addEventListener("keydown", function (ev) {
    var withModifier = ev.metaKey || ev.ctrlKey;
    if (!withModifier) return;
    var key = ev.key.toLowerCase();
    if (key === "e") { ev.preventDefault(); applyEditing(!state.editing); }
    else if (key === "s") { ev.preventDefault(); saveReport(); }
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
| 有先後 | 流程條 | `.flow` `.step` `.to`，強調那格加 `.on` | 外層包 `.scroll`，窄螢幕可以左右滑而不撐破整頁 |
| 單一關鍵數字 | KPI 卡 | `.kpis` `.kpi` | 大字放數字，小字寫「這是什麼、怎麼量的」 |
| 比大小 | 橫條 | `.bars` `.bar`，寬度用 `style="width:N%"` | 比「比較貴」精準；數值放右側 |
| 2～3 個方案 | 並排卡 | `.cards` `.card` `.sample` `.cost` | 每張卡有真樣本與代價 |
| 4 個以上或欄位多 | 表格 | 包在 `.scroll` 裡 | 卡片比得出質感，表格比得出數字 |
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
- [ ] 按 ⌘E 逐區點過，文字都改得到；需要寫回原檔時用 `serve_report.py` 開。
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
"""Serve a folder of report pages on 127.0.0.1 so Cmd/Ctrl+S writes back to the original file.

A report opened straight from disk can only download a new copy when saved. Served
through this script, the page's save action POSTs to /__save and the file on disk is
replaced in place, after the previous version is copied into <folder>/.bak/.

Limits: binds 127.0.0.1 only, overwrites only existing .html files inside the folder
(never inside .bak/), refuses paths that leave it, and caps a save at 20 MB. A save must be
JSON with the X-Report-Save header, and any Origin must be this server, so another web page
cannot post a save across sites. Backups never overwrite each other. Stop it with Ctrl+C.

Usage: python3 serve_report.py <folder> [--port 8765]
"""
from __future__ import annotations

import argparse
import datetime as dt
import functools
import http.server
import json
import os
import shutil
import sys
from pathlib import Path

MAX_BYTES = 20 * 1024 * 1024


def backup_path(folder: Path, target: Path) -> Path:
    """A backup name that never collides, even for several saves within one second."""
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    candidate = folder / f"{target.stem}.{stamp}{target.suffix}"
    n = 1
    while candidate.exists():
        candidate = folder / f"{target.stem}.{stamp}-{n}{target.suffix}"
        n += 1
    return candidate


def make_handler(root: Path, port: int):
    allowed_origins = {f"http://127.0.0.1:{port}", f"http://localhost:{port}"}

    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, fmt, *args):  # keep the terminal quiet except for saves
            pass

        def reply(self, code: int, payload: dict) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):  # noqa: N802 (http.server naming)
            if self.path != "/__save":
                return self.reply(404, {"error": "unknown endpoint"})
            # Cross-site guard: a page on another origin can send a "simple" POST without a
            # preflight, so insist on JSON plus a custom header and check Origin when present.
            ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            origin = self.headers.get("Origin")
            if ctype != "application/json" or self.headers.get("X-Report-Save") != "1":
                return self.reply(415, {"error": "save requests must be JSON with X-Report-Save: 1"})
            if origin is not None and origin not in allowed_origins:
                return self.reply(403, {"error": "saves are only accepted from this local server"})
            length = int(self.headers.get("Content-Length") or 0)
            if length <= 0 or length > MAX_BYTES:
                return self.reply(413, {"error": "empty or too large"})
            try:
                data = json.loads(self.rfile.read(length).decode("utf-8"))
                rel = str(data["path"]).lstrip("/")
                text = str(data["html"])
            except (ValueError, KeyError, UnicodeDecodeError):
                return self.reply(400, {"error": "expected JSON with path and html"})
            target = (root / rel).resolve()
            backup_dir = root / ".bak"
            if root not in target.parents or target.suffix.lower() != ".html" or backup_dir in target.parents:
                return self.reply(403, {"error": "only .html files inside the served folder, outside .bak/"})
            if not target.is_file():
                return self.reply(404, {"error": "file does not exist; this server only overwrites"})
            backup_dir.mkdir(exist_ok=True)
            backup = backup_path(backup_dir, target)
            shutil.copy2(target, backup)
            tmp = target.with_name(target.name + ".tmp")
            tmp.write_text(text, encoding="utf-8")
            os.replace(tmp, target)
            print(f"saved {target.relative_to(root)} (previous version: .bak/{backup.name})", flush=True)
            return self.reply(200, {"saved": str(target.relative_to(root)), "backup": f".bak/{backup.name}"})

    return functools.partial(Handler, directory=str(root))


def main() -> int:
    ap = argparse.ArgumentParser(description="Serve report pages locally with write-back saving.")
    ap.add_argument("folder", help="folder that holds the report .html files")
    ap.add_argument("--port", type=int, default=8765)
    args = ap.parse_args()
    root = Path(args.folder).expanduser().resolve()
    if not root.is_dir():
        print(f"not a folder: {root}", file=sys.stderr)
        return 2
    server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(root, args.port))
    pages = sorted(p.name for p in root.glob("*.html"))
    print(f"serving {root}")
    for name in pages or ["<no .html files yet>"]:
        print(f"  http://127.0.0.1:{args.port}/{name}")
    print("edit with Cmd/Ctrl+E, save with Cmd/Ctrl+S; stop with Ctrl+C")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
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

test -f "{{SYNC_ROOT}}/skills/report-page/SKILL.md" && echo "report-page installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
