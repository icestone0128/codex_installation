# 59-SOIL Motion Deck Skill 安裝

> 2026-10-23 建立。以自己的話整合 SOIL 教學規劃、動畫影片與可編輯簡報，提供 Codex、Claude、AntiGravity 共用的完整技能包。

## 這個 Item 解決什麼

安裝 soil-motion-deck，將 SOIL 教學簡報頁面與同一內容的動畫解說影片接在一起。預設流程會產出可編輯 PPTX、配音字幕 MP4，以及逐頁縮圖；簡報裡的動畫片段無聲、無字幕，並以結論畫面作為封面。

## 必要相依技能

Item 59 內嵌本技能完整套件。要達到完整製作效果，另外安裝並啟用：

| LazyPack 項目 | 技能 | 提供能力 |
|---:|---|---|
| 21 | soil-general-deck | SOIL 六引擎教學規劃與簡報內容 |
| 26 | HyperFrames 技能組、video-tool-evaluation | 動畫渲染、工具評估與使用前驗證 |
| 37 | voice-reply | 共用 TTS 路由 |
| 51 | code-animation-video | 分鏡、動畫、字幕、配音與影片審查 |

缺少相依技能時，Item 59 仍可安裝；但技能會先提示需補裝的項目，不會自行 clone 或改寫別的技能。四項都安裝後，重新載入 Codex、Claude 與 AntiGravity。

## 執行環境

- Node.js 22 以上、FFmpeg、Python 3.10 以上。
- 每個輸出簡報資料夾以 npm 安裝 PptxGenJS 與 JSZip 最新版（JSZip 給 `save()` 清字型提示用）。
- Windows 可用 PowerPoint 輸出逐頁預覽；macOS／Linux 需 LibreOffice 與 Poppler。
- 需要電腦上已有的繁中字型；Item 59 不散布、也不安裝字型檔。簡報 helper 會唯讀查詢已安裝的字型（有 `fc-list` 時用它），把選到的 heading／body family 印在 `FONT` 輸出；明確指定的 `headingFont`／`bodyFont` 找不到就停止，不會偷偷換字型。播放簡報的電腦也要有同一個 family。

Item 34 可準備 Python 工具與 FFmpeg；Item 26 的安裝流程提供 HyperFrames 與 Node 環境。若平台尚未具備必要工具，依各 Item 的安裝說明處理。

## 安裝方式

1. 依 README 的設定表填好共享主版本路徑 {{SYNC_ROOT}}。
2. 先安裝或確認 Items 21、26、37、51。
3. 複製文末「內建 Skill 完整安裝內容」中的整段腳本執行。它只會寫入 {{SYNC_ROOT}}/skills/soil-motion-deck，不會安裝 runtime 或修改既有作品。
4. 開啟新工作階段，確認三個 Agent 都能辨識 soil-motion-deck。

## 驗證

安裝後離線執行技能自帶的測試（只用測試自己產生的暫存檔，不需要網路、不呼叫配音或雲端服務）：

```bash
python3 -m unittest discover -s "{{SYNC_ROOT}}/skills/soil-motion-deck/tests" -v
node "{{SYNC_ROOT}}/skills/soil-motion-deck/tests/test_helpers.js"
```

通過標準：

- unittest 全部 `OK`；Node 測試印出 `PASS`。
- Codex、Claude、AntiGravity 的 skills 入口都看得到 `soil-motion-deck/SKILL.md`（`find -L` 三個入口）。
- 第一次實際製作時，`FONT` 輸出列出的 family 確實存在，縮圖沒有方塊或空字。

## 使用方式

例如：「用 SOIL 幫我把國中七年級的光合作用做成教學簡報，重點頁放動畫，另外交一支有旁白字幕的影片。」

工作流程會先確認必要的課程資料和聲音，再執行 video-tool-evaluation；依 SOIL 完成教學規劃，沿著同一份分鏡製作影片與簡報。每次成品放進新工作資料夾，既有教材與檔案不覆寫。

## 授權與來源

本 Item 內嵌的工作流程、腳本與模板改寫自 mathruffian-dot/soil-motion-deck，依其 MIT 授權散布，授權文字與來源致謝均隨包附上。SOIL、動畫與聲音相關技能以相依項目安裝；PptxGenJS 由輸出資料夾 npm 安裝。上游 commit、實際整合範圍與改寫檢查記在私有 knowledge/upstream-sources.md。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`soil-motion-deck`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- soil-motion-deck ----
mkdir -p "{{SYNC_ROOT}}/skills/soil-motion-deck"
# soil-motion-deck/LICENSE
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/LICENSE")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/LICENSE" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_LICENSE_C693279643'
MIT License

Copyright (c) 2026 mathruffian-dot

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
AGENT_LAZYPACK_SOIL_MOTION_DECK_LICENSE_C693279643

# soil-motion-deck/NOTICE.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/NOTICE.md")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/NOTICE.md" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_NOTICE_MD_53337BF7EA'
# Third-party notices

## Adapted source

The workflow concepts and selected utility logic in this package are adapted from
[mathruffian-dot/soil-motion-deck](https://github.com/mathruffian-dot/soil-motion-deck),
Copyright (c) 2026 mathruffian-dot, licensed under the MIT License. The upstream
license is included as LICENSE. This package rewrites the workflow for the shared
Codex, Claude, and AntiGravity environment, adds no-overwrite behavior, removes
the bundled example lesson, adapts `scripts/fix_cjk_fonts.py` and the `save()` helper with no-overwrite defaults, and routes narration through the shared voice-reply skill.

## Referenced dependencies, not bundled

- [soil-teaching-deck](https://github.com/mathruffian-dot/soil-teaching-deck) — MIT; installed separately as LazyPack Item 21.
- [claude-motion-explainer](https://github.com/mathruffian-dot/claude-motion-explainer) — MIT; its adapted animation workflow is installed separately as LazyPack Item 51.
- [HyperFrames](https://github.com/heygen-com/hyperframes) and official skills — Apache-2.0; installed separately as LazyPack Item 26.
- [PptxGenJS](https://github.com/gitbrent/PptxGenJS) — MIT; installed by npm in each output deck folder.
- [GenSeki Gothic / 源石黑體](https://github.com/ButTaiwan/genseki-font) — SIL Open Font License 1.1; install separately when needed. No font files are included here.
AGENT_LAZYPACK_SOIL_MOTION_DECK_NOTICE_MD_53337BF7EA

# soil-motion-deck/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/SKILL.md" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_SKILL_MD_0E95F5A366'
---
name: soil-motion-deck
description: 製作 SOIL 動畫教學簡報與配套解說影片；使用者要簡報嵌動畫或把教材做成簡報時使用。
metadata:
  short-description: SOIL 教學簡報與動畫影片
  version: 0.1.3
  last-updated: 2026-11-23
---

# SOIL 動畫教學簡報

把 SOIL 教學規劃、動畫影片與可編輯 PowerPoint 串成一份連貫的製作流程。預設交付兩項成品：含 2–4 頁靜音動畫片段的 PPTX，以及同內容的旁白字幕 MP4。使用者只要其中一項時，照其選擇交付。

適用於「做有動畫的教學簡報」、「簡報關鍵頁加動畫」、「SOIL 簡報和解說影片」、「把這個單元做成投影片與動畫」等需求，也可將既有簡報的指定頁重建為動畫版。

## 開始前

先檢查本機是否有下列全域技能：

| 技能 | LazyPack 項目 | 用途 |
|---|---:|---|
| soil-general-deck | 21 | SOIL 六引擎的規劃、簡報內容與版面 |
| HyperFrames 技能組與 video-tool-evaluation | 26 | 動畫輸出與影片工具評估 |
| voice-reply | 37 | 遵守共用的語音合成路由 |
| code-animation-video | 51 | 分鏡、動畫、旁白、字幕與影片審查 |

缺少任何一項時，先告知使用者技能名稱與對應 LazyPack 項目，請其安裝後重新載入 Agent，再繼續。這四項是 Item 59 的相依技能，不會在 Item 59 重複複製。

執行環境需有 Node.js 22 以上、FFmpeg、Python 3.10 以上。簡報資料夾會用 npm 安裝 PptxGenJS 與 JSZip 最新版。投影片縮圖可用 Windows PowerPoint；其他平台需 LibreOffice 與 Poppler。製作前用 `node -e 'console.log(require("./deck_helpers").resolveFonts({}))'` 檢查桌面字型；helper 以 `fc-list :lang=zh-tw` 或作業系統字型清單確認 family，優先源石 H／M，沒有時選實際存在的繁中 fallback，例如 PingFang TC、Noto Sans CJK TC 或 Microsoft JhengHei。完全找不到就停止，不自動安裝。影片專案內的 Bold OTF 資產不等於桌面 H／M 已安裝，也不能取代簡報縮圖的中文字形檢查。

## 共用流程

### 1. 確認需求並選定工作區

如果必要資訊還缺，集中問一輪：科目或主題、學生年級／背景、課程時間、教材來源、成品要 PPTX／MP4／兩者，以及旁白聲音。已有答案就沿用，不重問。成品預設放在專案的 100_Todo/projects/<主題>-soil-motion-deck/；路徑已存在時，改用新的唯一資料夾，不能覆寫。使用者提供的原始檔保持原樣。

旁白性別未知時，合成前詢問男聲或女聲。文字涉及機密或個資時只使用 voice-reply 的本機 say 路線；其他情況一律使用共用 voice-reply 的旁白路線（`voice-reply --use narration`），不直接呼叫其他 TTS provider。

### 2. 評估影片工具

讀取並依 video-tool-evaluation 評估共享 catalog 的所有 route，在工作區建立 TOOL_EVALUATION.md。先檢查工具可用性，不因評估自動安裝、下載、付費、上傳、渲染或發布。依 code-animation-video 的入口選定動畫路線，使用專案內的 validator 驗證評估表；通過後才修改素材、下載或渲染。

### 3. 先規劃 SOIL 教學，再標註動畫頁

讀取 soil-general-deck/SKILL.md 及它指定的必要 references，完成 SOIL 引擎一至三：核心概念、學習脈絡、頁面角色。依內容選出動畫頁；通常 2–4 頁，每頁約 15–25 秒。動畫只用在變化本身有助於理解的內容，例如推導、累加、迷思翻轉或空間關係。地形與等高線、分子結構、公轉自轉與四季、立體圖形的展開與截面這類需要 3D 的內容，影片那一格照 code-animation-video 的 references/threejs-frames.md 做成 three.js 格，剪出的片段仍是 MP4，嵌進簡報的方式不變。定義、表格、練習和總結通常用靜態版面。

每個動畫頁記下三項：簡報頁碼、唯一要說清楚的重點、對應影片格名稱。用 p 加兩位數做剪輯名稱（例如 p03），影片格名稱使用英數字與連字號。列一份簡報頁碼到影片格的對照表，確保數字、用詞、顏色一致。規劃完成後，直接依需求製作；只有會改變教學目的或大幅增加工作量的選擇才先問使用者。

### 4. 依 code-animation-video 製作影片

此版本只接 code-animation-video 的 A 模式外掛影片格，需有 `compositions/frames/` 與各格 `data-start`／`data-duration`。在寫分鏡前確定採 A，建立初始專案後先跑 `make_silent.py --project <影片專案> --check-only`，成功才繼續素材或渲染；既有 B 模式需另行重建為 A，不能直接承諾可剪。接著依 code-animation-video 共用流程完成分鏡、畫面、旁白、字幕、三色主題與審查。動畫頁即使靜音也要讀得懂：保留關鍵數字、標籤和結論，最後停在完整結論至少一秒，重要圖文避開字幕區。三 Agent 預設依序製作，只有使用者明確要求平行才委派。

每個動畫片段的內容應能獨立播放；影片剪接前後的轉場不要落進片段。影片、旁白或分鏡變更後，重做靜音版本、片段與簡報，避免兩份成品時間或內容不同。

### 5. 從影片產生簡報用片段

先在影片完成後建立靜音孿生專案，再渲染無旁白、無字幕版本。範例指令如下，將路徑換成實際值：

```bash
python3 <skill>/scripts/make_silent.py --project <影片專案>
export HYPERFRAMES_SKIP_SKILLS=1
export HYPERFRAMES_NO_TELEMETRY=1
cd <靜音專案>
npx hyperframes render --quality high --output renders/silent.mp4
python3 <skill>/scripts/cut_clips.py --project <影片專案> --video <靜音專案>/renders/silent.mp4 --map p03=02-concept p06=04-proof --out <工作區>/deck/media
```

Windows PowerShell 將兩行 export 改為 `$env:HYPERFRAMES_SKIP_SKILLS='1'` 與 `$env:HYPERFRAMES_NO_TELEMETRY='1'`；所有 HyperFrames 呼叫都保留這兩個設定，不讓 render 管理全域 skills 或送遙測。靜音腳本只移除真正的 audio／字幕節點，不把註解或 script 裡的字串當標籤；輸出前會核對其餘節點與場景保全。

剪片腳本依影片時間資料避開相鄰場景的重疊區，輸出無音軌 H.264 MP4 與 PNG 封面；封面預設取片段結尾的定格。依每段實際秒數補上講者備註。腳本會拒絕覆寫既有目的地；需要重做時另選新路徑，或由使用者自行整理其檔案。

### 6. 建立可編輯 PPTX

複製 templates/package.json、templates/deck_helpers.js 和 templates/starter-deck.js 到簡報資料夾，先檢查目標檔名尚不存在，再以 npm install 安裝依賴。從 starter-deck.js 開始，依 soil-general-deck 的規劃完成簡報。寬螢幕比例固定為 16:9；動畫放在深色播放框，旁邊保留靜態重點，確保不播放時也能理解。影片片段與封面由 helper 以 PPTX 媒體物件嵌入。

投影片維持可編輯文字與圖形。影片主題 `fg` 用於深色頁文字；淺色頁另用 `lightText`，卡片的文字與裝飾 accent 分開。helper 會拒絕基本文字與實際底色低於 4.5:1 的組合；仍須檢視整頁的大小、重疊與細節。確認 `FONT` 輸出列出的 heading／body 是實際存在的 family，必要時明確提供 `headingFont`／`bodyFont`；指定但不存在會停止。不要把字幕或旁白音軌塞入簡報播放片段。既有簡報重建到新檔，原檔保持原樣。

存檔一律用 helper 的 `deck.save(<新檔名>)`，不要用 `pptx.writeFile()`：PptxGenJS 在字型標籤上寫的字元集提示會讓只宣告 Big5 的繁中字型（例如源石黑體 TW）在 PowerPoint 編輯畫面裡把表格中的中文畫成方框，文字框和縮圖卻看起來正常。`save()` 存檔時會拿掉這些提示，目的檔已存在就停止。用其他方式寫出、或之後又有程式改寫投影片 XML 的簡報，最後一步跑 `python3 <skill>/scripts/fix_cjk_fonts.py <簡報>.pptx`（預設另存 `<名稱>.fixed.pptx`，不動原檔；`--in-place` 會取代原檔，只用在本輪剛產生的檔案，使用者既有的簡報要先備份或取得同意）。

### 7. 審查與交付

先對要交付的那一份簡報跑 `python3 <skill>/scripts/fix_cjk_fonts.py <要交付的簡報>.pptx --check`（用過預設另存時就是 `.fixed.pptx`），必須回報 0 個字型提示（縮圖看不出表格方框，只有這個檢查抓得到）。再用 scripts/thumbs.py 輸出每頁縮圖與總覽，並目視檢查：動畫封面停在結論、播放框與文字沒有重疊、頁面只有一個主重點、簡報與影片資訊一致、講者備註含片段秒數和提問提示。依 code-animation-video 完成影片審查。若 Agent 無法目視縮圖，需在交付紀錄中明說並提供總覽圖路徑。

macOS 的 LibreOffice 可能未讀到桌面繁中字型；縮圖腳本會在已存在 `fc-list` 及其同一安裝前綴的 `etc/fonts/fonts.conf` 時，只為該次 renderer 子程序傳入 `FONTCONFIG_FILE`，不改系統設定或安裝字型。使用者明設的值會保留；即使 family 存在，縮圖仍有方塊／空字就不能通過字形驗收。

交付 PPTX、MP4、工作原始檔的絕對路徑，列出動畫頁碼、秒數與實際字型；播放電腦也要有同一 family，檔案不隨附字型。旁白需由使用者聽一次確認發音。Google Slides 匯入可能不保留內嵌影片，若使用者選擇該平台，另提供媒體檔讓其上傳並插入。

## 三 Agent adapter

- 共用步驟：三個 Agent 使用同一份 SOIL 規劃、影片格對照表、腳本、PPTX 模板、工作區規則與交付檢查表。
- Codex adapter：終端機執行 Python、Node 與 FFmpeg；用可用的內建影像能力目視縮圖。
- Claude adapter：用 Bash 執行相同腳本；使用可用的圖片檢視能力檢查縮圖。
- AntiGravity adapter：用終端機執行相同腳本；使用可用的圖片或瀏覽器能力檢查縮圖。
- Fallback：某 Agent 沒有對等原生功能時，優先使用共用 CLI 與腳本，再用該 Agent 的 MCP／plugin；仍不可用時記錄需要使用者完成的手動步驟。
- 驗證：三條路徑都交付同一組 PPTX、MP4、來源檔與檢查結果；不得因 Agent 不同而略過影片工具評估、語音路由或防覆寫檢查。

維護時可離線執行 `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s <skill>/tests -v`（避免把 `__pycache__` 寫進 skill 資料夾）與 `node <skill>/tests/test_helpers.js`，驗證 HTML 註解／script、模式前檢、轉場範圍、對比與字型拒絕。合成媒體測試仍需另外驗 H.264／無音軌、封面與 PPTX 內嵌雜湊、實際中文字形；這些不代表 PowerPoint 點播或真實 HyperFrames render 已通過。

## 參考

- references/adaptation-notes.md：來源整合範圍與本技能的相依界線。
- scripts/：安全建立靜音版本、剪出簡報片段、輸出簡報縮圖、清除會讓表格中文變方框的字型提示（fix_cjk_fonts.py）。
- templates/：PptxGenJS 起始設定、嵌入影片的共用版面工具與空白簡報範例。

MIT 授權與上游致謝見技能資料夾內的 LICENSE 和 NOTICE.md。
AGENT_LAZYPACK_SOIL_MOTION_DECK_SKILL_MD_0E95F5A366

# soil-motion-deck/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/agents/openai.yaml" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "SOIL 動畫教學簡報"
  short_description: "SOIL 教學規劃、動畫影片與可編輯簡報的跨 Agent 工作流程"
  default_prompt: "使用 $soil-motion-deck，把這個單元做成含動畫頁的 SOIL 教學簡報與解說影片。"
AGENT_LAZYPACK_SOIL_MOTION_DECK_AGENTS_OPENAI_YAML_DEB9755D27

# soil-motion-deck/references/adaptation-notes.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/references/adaptation-notes.md")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/references/adaptation-notes.md" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_REFERENCES_ADAPTATION_NOTES_MD_1D62FA8F1F'
# 整合範圍與相依界線

## 來源與授權

本技能改寫並調整 mathruffian-dot/soil-motion-deck 的工作流程、片段剪輯方式與簡報工具；原始專案採 MIT 授權，保留其授權文字於同目錄 LICENSE。上游 commit 與改寫範圍登錄在私有 knowledge/upstream-sources.md。

動畫、旁白、字幕與 SOIL 教學規劃會使用其他已安裝技能，不複製其內容：

- soil-general-deck：教學目標、頁面架構、可編輯 PPTX 的通用規則。
- code-animation-video：影片製作、voice-reply 路由、片段審查與輸出。
- video-tool-evaluation：規劃階段工具盤點和使用前驗證。
- HyperFrames 技能組：動畫專案 render。
- voice-reply：受控 TTS 入口。

PptxGenJS 由簡報專案自己的 package.json 安裝。字型由 helper 唯讀確認桌面 family；源石 H／M 不存在時採可用繁中 fallback，指定但不存在的字型會拒絕，完全沒有則停止，不隨包散布或自動安裝。LibreOffice、Poppler、FFmpeg、Node.js 與 Python 是執行環境條件。

## 與上游流程的差異

上游面向特定 Agent 的技能資料夾；此版本使用 codex_symlink 的三 Agent 共用主版本，並明列 Codex、Claude、AntiGravity adapters。上游把 Edge-TTS 列為常見直接依賴；此版本所有配音都走共用 voice-reply，不在技能內直接呼叫 provider。

上游範例使用固定 PptxGenJS 版本；此版本採 npm 最新版，符合 LazyPack 不釘死軟體版本的規則。複製／剪輯／縮圖腳本遇到既有目標時停止，不會先刪除或覆寫輸出。範例投影片改為可編輯的空白起始檔，不攜帶上游示範課程內容。

本版只接 CAV A 模式；`--check-only` 必須在製作／渲染前驗證時間節點，B 模式先停止。HTML 移除以真實節點範圍處理，保留 comments、script 與其他結構；顏色分離影片 fg 與淺底 lightText，搭配實際底色對比檢查。這些離線保護不代表已完成 HyperFrames 真實渲染、PowerPoint 點播或旁白審聽。

## 2026-11-23 補上的上游更新

- 表格中文變方框：上游發現 PptxGenJS 的字元集提示會讓只宣告 Big5 的字型在 PowerPoint 編輯畫面的表格裡顯示成方框（依上游實測，本機未在 PowerPoint 實跑）。本版在 helper 加 `save()`，並收入改寫過的 `scripts/fix_cjk_fonts.py`；和上游不同的是兩者都不覆寫既有檔案，腳本預設另存 `.fixed.pptx`，要取代原檔須明確加 `--in-place`。`jszip` 跟 PptxGenJS 一樣不釘版本。

- 3D 內容：影片格交給 code-animation-video 的 three.js 做法，本技能只在選頁時提示，不重複收錄。

## 使用者資料保護

原始教材與原簡報僅讀取。新素材寫入工作區新資料夾；檔名衝突時另選目標。影片上傳、付費生成、外部字型服務或任何會把教材送出本機的服務，都必須依上游技能和使用者授權規則處理。
AGENT_LAZYPACK_SOIL_MOTION_DECK_REFERENCES_ADAPTATION_NOTES_MD_1D62FA8F1F

# soil-motion-deck/scripts/cut_clips.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/cut_clips.py")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/cut_clips.py" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_CUT_CLIPS_PY_D42D93B593'
"""Extract transition-free, silent clips and poster images from a HyperFrames render.

Adapted from mathruffian-dot/soil-motion-deck (MIT). Existing output files are preserved.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

from project_html import a_scenes

OUTPUT_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")


def read_scenes(html: str) -> list[tuple[str, float, float]]:
    return a_scenes(html)


def isolated_span(scenes: list[tuple[str, float, float]], wanted: str) -> tuple[float, float]:
    position = next((i for i, scene in enumerate(scenes) if scene[0] == wanted), None)
    if position is None:
        raise ValueError(f"影片中沒有這一格：{wanted}")
    _, start, end = scenes[position]
    left = max([start, *(prior_end for _, _, prior_end in scenes[:position] if prior_end > start)])
    right = min([end, *(next_start for _, next_start, _ in scenes[position + 1:] if next_start < end)])
    if right - left < 0.5:
        raise ValueError(f"{wanted} 扣除轉場後只剩 {right-left:.2f} 秒，請延長該格")
    return left, right


def run_ffmpeg(arguments: list[str]) -> None:
    result = subprocess.run(
        ["ffmpeg", "-v", "error", "-n", *arguments],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError(result.stderr[-2000:] or "FFmpeg 無法完成輸出")


def parse_map(entry: str, default_poster: str) -> tuple[str, str, str]:
    if "=" not in entry:
        raise ValueError(f"映射格式需為名稱=影片格，例如 p03=02-concept：{entry}")
    output_name, frame_spec = entry.split("=", 1)
    frame, marker, poster = frame_spec.partition("@")
    poster = poster if marker else default_poster
    if not OUTPUT_NAME.fullmatch(output_name):
        raise ValueError(f"輸出名稱只接受英數字、底線與連字號：{output_name}")
    return output_name, frame, poster


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, help="包含 index.html 的影片專案")
    parser.add_argument("--video", required=True, help="靜音渲染出的 MP4")
    parser.add_argument("--map", nargs="+", required=True, metavar="NAME=FRAME[@POSTER]")
    parser.add_argument("--out", required=True, help="新媒體輸出資料夾")
    parser.add_argument("--poster", default="last", help="共用封面位置：last、first 或片段秒數")
    parser.add_argument("--crf", type=int, default=20)
    args = parser.parse_args()

    project = Path(args.project).expanduser().resolve()
    video = Path(args.video).expanduser().resolve()
    output = Path(args.out).expanduser().resolve()
    try:
        if not (project / "index.html").is_file():
            raise ValueError(f"影片專案缺少 index.html：{project}")
        if not video.is_file():
            raise ValueError(f"找不到靜音影片：{video}")
        if not shutil.which("ffmpeg"):
            raise ValueError("需要安裝 FFmpeg 並加入 PATH")
        scenes = read_scenes((project / "index.html").read_text(encoding="utf-8"))
        if not scenes:
            raise ValueError("index.html 中找不到動畫格的時間資料")
        mappings = [parse_map(entry, args.poster) for entry in args.map]
        names = [name for name, _, _ in mappings]
        if len(names) != len(set(names)):
            raise ValueError("映射中有重複輸出名稱，請每頁使用不同名稱")
        if output.exists() and not output.is_dir():
            raise ValueError(f"輸出路徑不是資料夾：{output}")
        conflicts = [output / f"{name}.{suffix}" for name in names for suffix in ("mp4", "png")
                     if (output / f"{name}.{suffix}").exists()]
        if conflicts:
            raise FileExistsError("輸出已存在，為避免覆寫而停止：\n" + "\n".join(map(str, conflicts)))
        known = {frame for frame, _, _ in scenes}
        # Check every frame name and poster value before encoding, so a typo never leaves half the clips behind.
        for name, frame, poster in mappings:
            if frame not in known:
                raise ValueError(f"影片格 {frame} 不存在；可用格：{', '.join(sorted(known))}")
            isolated_span(scenes, frame)
            if poster not in ("last", "first"):
                try:
                    float(poster)
                except ValueError:
                    raise ValueError(f"{name} 的封面位置要是 last、first 或秒數：{poster}") from None
        output.mkdir(parents=True, exist_ok=True)
        print(f"{'檔名':<10}{'影片格':<22}{'起始':>8}{'結束':>8}{'秒數':>8}  封面")
        for name, frame, poster in mappings:
            if frame not in known:
                raise ValueError(f"影片格 {frame} 不存在；可用格：{', '.join(sorted(known))}")
            start, end = isolated_span(scenes, frame)
            duration = end - start
            clip = output / f"{name}.mp4"
            poster_file = output / f"{name}.png"
            run_ffmpeg(["-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-i", str(video), "-an",
                        "-c:v", "libx264", "-crf", str(args.crf), "-preset", "slow",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(clip)])
            if poster == "last":
                seek = ["-sseof", "-0.1"]
            elif poster == "first":
                seek = ["-ss", "0"]
            else:
                seconds = float(poster)
                seek = ["-ss", f"{min(max(seconds, 0), max(duration - 0.1, 0)):.3f}"]
            run_ffmpeg([*seek, "-i", str(clip), "-frames:v", "1", "-update", "1", str(poster_file)])
            if not poster_file.is_file() or poster_file.stat().st_size == 0:
                raise RuntimeError(f"封面輸出失敗：{poster_file}")
            print(f"{name:<10}{frame:<22}{start:>8.2f}{end:>8.2f}{duration:>7.1f}s  {poster}")
    except (OSError, ValueError, RuntimeError) as error:
        print(error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_CUT_CLIPS_PY_D42D93B593

# soil-motion-deck/scripts/export_thumbs.ps1
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/export_thumbs.ps1")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/export_thumbs.ps1" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_EXPORT_THUMBS_PS1_D7D4F41788'
# Export PPTX slide images through PowerPoint for accurate fonts and video posters.
param([string]$Pptx, [string]$OutDir, [int]$Width = 1280)
$ErrorActionPreference = "Stop"
if (-not (Test-Path -LiteralPath $Pptx -PathType Leaf)) {
  throw "簡報檔不存在：$Pptx"
}
if (Test-Path -LiteralPath $OutDir) {
  if (Get-ChildItem -LiteralPath $OutDir -Force | Where-Object { $_.Name -like "slide*.png" }) {
    throw "輸出資料夾已有投影片圖片，拒絕覆寫：$OutDir"
  }
} else {
  New-Item -ItemType Directory -Path $OutDir | Out-Null
}
$pp = New-Object -ComObject PowerPoint.Application
try {
  $pres = $pp.Presentations.Open((Resolve-Path -LiteralPath $Pptx).Path, $true, $false, $false)
  $height = [int]($Width * 9 / 16)
  for ($i = 1; $i -le $pres.Slides.Count; $i++) {
    $target = Join-Path (Resolve-Path -LiteralPath $OutDir).Path ("slide{0:D2}.png" -f $i)
    $pres.Slides.Item($i).Export($target, "PNG", $Width, $height)
  }
  "已輸出 $($pres.Slides.Count) 頁"
  $pres.Close()
} finally {
  $pp.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($pp) | Out-Null
}
AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_EXPORT_THUMBS_PS1_D7D4F41788

# soil-motion-deck/scripts/fix_cjk_fonts.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/fix_cjk_fonts.py")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/fix_cjk_fonts.py" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_FIX_CJK_FONTS_PY_6028EF9F65'
"""Remove the charset / pitchFamily hints from every font tag in a .pptx so CJK text in tables renders.

PptxGenJS tags each run's East Asian font as GB2312 (charset="-122") and, inside table cells, adds an
end-of-paragraph run whose fonts say ANSI (charset="0"). When the chosen Traditional Chinese font only
declares Big5 in its OS/2 code pages (GenSeki Gothic TW does), PowerPoint's editing view draws the
Chinese in those table cells as tofu boxes. Text boxes are fine, and exported PNGs / thumbs.py look fine,
so visual review misses it. Both attributes are optional in DrawingML; without them PowerPoint picks the
face by name.

deck_helpers.js `save()` already does this. Use this script for a deck written any other way, or after
any later step that rewrites slide XML — always as the last step.

  python3 fix_cjk_fonts.py deck.pptx [more.pptx ...]          # write <name>.fixed.pptx next to each deck
  python3 fix_cjk_fonts.py deck.pptx --in-place                # replace the deck itself (atomic swap)
  python3 fix_cjk_fonts.py deck.pptx --check                   # report only; exit 1 if any hint is left

By default the original deck is left untouched and the fixed copy must not exist yet.

Adapted from mathruffian-dot/soil-motion-deck (MIT); see NOTICE.md.
"""
import argparse
import os
import re
import sys
import tempfile
import zipfile
from pathlib import Path
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese file names on a non-UTF-8 console

FONT_TAG = re.compile(r"<a:(?:latin|ea|cs|sym)\b[^>]*>")
HINT = re.compile(r'\s+(?:pitchFamily|charset)="[^"]*"')


def strip_hints(xml):
    """Return xml without font-tag hints, plus how many tags changed."""
    changed = 0

    def fix(match):
        nonlocal changed
        tag = HINT.sub("", match.group(0))
        changed += tag != match.group(0)
        return tag
    return FONT_TAG.sub(fix, xml), changed


def scan(path):
    parts, total, entries = {}, 0, []
    with zipfile.ZipFile(path) as zin:
        for info in zin.infolist():
            data = zin.read(info.filename)
            if info.filename.startswith("ppt/") and info.filename.endswith(".xml"):
                xml, n = strip_hints(data.decode("utf-8"))
                if n:
                    parts[info.filename] = n
                    total += n
                    data = xml.encode("utf-8")
            entries.append((info, data))
    return parts, total, entries


def write_zip(entries, target, replace):
    fd, tmp = tempfile.mkstemp(suffix=".pptx", dir=target.parent)
    os.close(fd)
    try:
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
            for info, data in entries:
                zout.writestr(info, data)
        if replace:
            os.replace(tmp, target)
        else:
            # "xb" refuses to open a file that already exists, so a copy is never overwritten; works on
            # every file system (no hard links needed)
            with open(tmp, "rb") as src, open(target, "xb") as dst:
                dst.write(src.read())
    except FileExistsError:
        sys.exit(f"{target} already exists; move it away or choose --in-place")
    except PermissionError:
        sys.exit(f"cannot write {target}: check that it is not open in PowerPoint and the folder is writable")
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pptx", nargs="+")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="only report; exit 1 if any font tag still has a hint")
    mode.add_argument("--in-place", action="store_true", help="replace the given deck instead of writing a copy")
    a = ap.parse_args()
    left = 0
    for name in a.pptx:
        path = Path(name)
        parts, total, entries = scan(path)
        slides = sorted(int(m.group(1)) for p in parts if (m := re.fullmatch(r"ppt/slides/slide(\d+)\.xml", p)))
        where = f"; slides {slides}" if slides else ""
        if a.check or not total:
            print(f"{path}: {total} font tag(s) with hints in {len(parts)} part(s){where}")
            left += total
            continue
        target = path if a.in_place else path.with_name(path.stem + ".fixed.pptx")
        if not a.in_place and target.exists():
            sys.exit(f"{target} already exists; move it away or choose --in-place")
        write_zip(entries, target, a.in_place)
        print(f"{path}: fixed {total} font tag(s) in {len(parts)} part(s){where} -> {target}")
    if a.check and left:
        sys.exit(1)


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_FIX_CJK_FONTS_PY_6028EF9F65

# soil-motion-deck/scripts/make_silent.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/make_silent.py")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/make_silent.py" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_MAKE_SILENT_PY_4AFAA82B95'
"""Build a separate silent copy of a rendered HyperFrames project for slide clips.

Usage: python3 make_silent.py --project PATH [--out PATH]
The source project is read only. Existing output folders are never replaced.
Adapted from mathruffian-dot/soil-motion-deck (MIT).
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from project_html import a_scenes, silent_markup

IGNORED_DIRS = ("renders", "review", "deck", "node_modules", "voice", ".git", "capture")


def build_twin(source: Path, destination: Path) -> tuple[int, int]:
    source = source.resolve()
    destination = destination.resolve()
    if not (source / "index.html").is_file():
        raise ValueError(f"找不到影片專案的 index.html：{source}")
    if source == destination or source in destination.parents or destination in source.parents:
        raise ValueError("靜音專案必須和原專案分開存放")
    if destination.exists():
        raise FileExistsError(f"目的地已存在，為避免覆寫而停止：{destination}")

    page = (source / "index.html").read_text(encoding="utf-8")
    a_scenes(page)
    page, audio_count, caption_count = silent_markup(page)
    shutil.copytree(source, destination, ignore=shutil.ignore_patterns(*IGNORED_DIRS))
    index_path = destination / "index.html"
    index_path.write_text(page, encoding="utf-8")
    return audio_count, caption_count


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, help="已完成的動畫影片專案")
    parser.add_argument("--out", help="新靜音專案資料夾；預設在原專案旁加上 -silent")
    parser.add_argument("--check-only", action="store_true", help="製作或渲染前只驗證 A 模式時間資料，不寫入")
    args = parser.parse_args()
    source = Path(args.project).expanduser()
    destination = Path(args.out).expanduser() if args.out else source.with_name(source.name + "-silent")
    try:
        if args.check_only:
            scenes = a_scenes((source / "index.html").read_text(encoding="utf-8"))
            print(f"RESULT mode=A scenes={len(scenes)} ready=yes")
            return 0
        audio_count, caption_count = build_twin(source, destination)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    print(f"靜音專案：{destination.resolve()}")
    print(f"移除音軌 {audio_count} 組、字幕區塊 {caption_count} 個")
    if caption_count == 0:
        print("提示：找不到字幕區塊；若影片原本沒有字幕可忽略。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_MAKE_SILENT_PY_4AFAA82B95

# soil-motion-deck/scripts/project_html.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/project_html.py")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/project_html.py" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_PROJECT_HTML_PY_59E9D303D0'
"""Read real composition nodes and remove media without rewriting unrelated HTML."""
from __future__ import annotations

import math
from html.parser import HTMLParser

VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}


class CompositionHTML(HTMLParser):
    def __init__(self, page: str):
        super().__init__(convert_charrefs=False)
        self.page = page
        self.line_offsets = [0]
        # HTMLParser counts lines by "\n" only; str.splitlines would also break on U+2028 and shift every offset.
        for line in page.split("\n"):
            self.line_offsets.append(self.line_offsets[-1] + len(line) + 1)
        self.stack = []
        self.removals = []
        self.preserved = []
        self.scenes = []

    def character_offset(self) -> int:
        line, column = self.getpos()
        return self.line_offsets[line - 1] + column

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        blocked = any(entry[2] for entry in self.stack)
        remove = not blocked and (tag == "audio" or attributes.get("id") == "el-captions")
        if not blocked and not remove:
            self.preserved.append((tag, tuple(attrs)))
            if tag == "div" and attributes.get("data-composition-src", "").replace("\\", "/").startswith("compositions/frames/"):
                self.scenes.append(attributes)
        if tag not in VOID_TAGS:
            self.stack.append((tag, self.character_offset(), remove))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        position = next((index for index in range(len(self.stack) - 1, -1, -1) if self.stack[index][0] == tag), None)
        if position is None:
            return
        removed = self.stack[position:]
        del self.stack[position:]
        ending = self.page.find(">", self.character_offset()) + 1
        for opening_tag, start, selected in removed:
            if selected:
                if opening_tag != tag:
                    raise ValueError("音軌或字幕節點結束標籤不匹配，停止輸出")
                self.removals.append((start, ending, tag))


def parse_page(page: str) -> CompositionHTML:
    parsed = CompositionHTML(page)
    parsed.feed(page)
    parsed.close()
    if any(selected for _, _, selected in parsed.stack):
        raise ValueError("音軌或字幕節點沒有完整結束標籤，停止建立靜音副本")
    return parsed


def silent_markup(page: str) -> tuple[str, int, int]:
    before = parse_page(page)
    output = page
    for start, end, _ in sorted(before.removals, reverse=True):
        output = output[:start] + output[end:]
    after = parse_page(output)
    if after.preserved != before.preserved or after.scenes != before.scenes or after.removals:
        raise ValueError("移除音訊／字幕後的 HTML 結構不一致，停止輸出")
    audio_count = sum(tag == "audio" for _, _, tag in before.removals)
    return output, audio_count, len(before.removals) - audio_count


def a_scenes(page: str) -> list[tuple[str, float, float]]:
    parsed = parse_page(page)
    result = []
    for attributes in parsed.scenes:
        identifier = attributes.get("id", "")
        if not identifier.startswith("el-"):
            raise ValueError("A 模式影片格需要 el-<名稱> 的唯一 id")
        try:
            start = float(attributes["data-start"])
            duration = float(attributes["data-duration"])
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError("A 模式影片格缺少有效 data-start／data-duration") from error
        if not all(math.isfinite(value) for value in (start, duration)) or start < 0 or duration <= 0:
            raise ValueError("A 模式影片格時間必須為非負起點與正數長度")
        result.append((identifier[3:], start, start + duration))
    if not result:
        raise ValueError("目前只支援 CAV A 模式（compositions/frames 外掛影片格）；B 模式需先重建為 A，請在製作／渲染前確認")
    identifiers = [identifier for identifier, _, _ in result]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("A 模式影片格 id 重複")
    return sorted(result, key=lambda scene: scene[1])
AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_PROJECT_HTML_PY_59E9D303D0

# soil-motion-deck/scripts/thumbs.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/thumbs.py")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/thumbs.py" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_THUMBS_PY_4D50E9A323'
"""Export slide previews to a new directory and build a contact sheet when available.

Adapted from mathruffian-dot/soil-motion-deck (MIT). Refuses to reuse output folders.
"""
from __future__ import annotations

import argparse
import glob
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def libreoffice_binary() -> str | None:
    candidates = (
        shutil.which("soffice"),
        shutil.which("libreoffice"),
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
        r"C:\Program Files\LibreOffice\program\soffice.exe",
    )
    return next((item for item in candidates if item and Path(item).exists()), None)


def render_environment() -> dict[str, str]:
    environment = os.environ.copy()
    if environment.get("FONTCONFIG_FILE"):
        if not Path(environment["FONTCONFIG_FILE"]).is_file():
            raise ValueError("指定的 FONTCONFIG_FILE 不存在，停止縮圖")
        return environment
    fontconfig = shutil.which("fc-list")
    if sys.platform == "darwin" and fontconfig:
        configuration = Path(fontconfig).parent.parent / "etc/fonts/fonts.conf"
        if configuration.is_file():
            environment["FONTCONFIG_FILE"] = str(configuration)
    return environment


def export_with_libreoffice(pptx: Path, output: Path, width: int) -> None:
    soffice = libreoffice_binary()
    if not soffice or not shutil.which("pdftoppm"):
        raise RuntimeError("需安裝 LibreOffice 與 Poppler，或在 Windows 使用 PowerPoint")
    environment = render_environment()
    subprocess.run([soffice, "--headless", "--convert-to", "pdf",
                    "--outdir", str(output), str(pptx)], check=True, env=environment)
    pdf = output / f"{pptx.stem}.pdf"
    subprocess.run(["pdftoppm", "-png", "-scale-to-x", str(width), "-scale-to-y", "-1",
                    str(pdf), str(output / "slide")], check=True, env=environment)
    for number, filename in enumerate(sorted(output.glob("slide-*.png")), 1):
        filename.rename(output / f"slide{number:02d}.png")
    pdf.unlink(missing_ok=True)


def export_with_powerpoint(pptx: Path, output: Path, width: int) -> None:
    script = HERE / "export_thumbs.ps1"
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script),
                    "-Pptx", str(pptx), "-OutDir", str(output), "-Width", str(width)], check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pptx")
    parser.add_argument("--out", default="thumbs")
    parser.add_argument("--width", type=int, default=960)
    args = parser.parse_args()
    pptx = Path(args.pptx).expanduser().resolve()
    output = Path(args.out).expanduser().resolve()
    try:
        if not pptx.is_file():
            raise ValueError(f"找不到簡報：{pptx}")
        if output.exists():
            raise FileExistsError(f"輸出資料夾已存在，請指定新位置：{output}")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.mkdir()
        if os.name == "nt" and shutil.which("powershell"):
            export_with_powerpoint(pptx, output, args.width)
        else:
            export_with_libreoffice(pptx, output, args.width)
        slides = sorted(glob.glob(str(output / "slide*.png")))
        if not slides:
            raise RuntimeError("沒有輸出投影片圖片")
        print(f"{len(slides)} 頁：{output}")
        skills_root = HERE.parent.parent
        candidates = (
            skills_root / "code-animation-video" / "scripts" / "sheet.py",
            skills_root / "review-loop" / "scripts" / "sheet.py",
        )
        sheet_script = next((item for item in candidates if item.is_file()), None)
        if sheet_script:
            labels = ",".join(str(i) for i in range(1, len(slides) + 1))
            subprocess.run([sys.executable, str(sheet_script), "--images", *slides,
                            "--labels", labels, "--width", "480", "--out", str(output),
                            "--name", "deck"], check=True)
        else:
            print("未找到共用 sheet.py；已輸出逐頁圖片，請直接檢視。")
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_THUMBS_PY_4D50E9A323

# soil-motion-deck/templates/deck_helpers.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/templates/deck_helpers.js")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/templates/deck_helpers.js" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_TEMPLATES_DECK_HELPERS_JS_E2009233AA'
// SOIL 教學投影片的可編輯元件與影片嵌入工具。
"use strict";

const fs = require("fs");
const path = require("path");
const { spawnSync } = require("child_process");

function normalizedColor(value) {
  const normalized = String(value).replace(/^#/, "").toUpperCase();
  if (!/^[0-9A-F]{6}$/.test(normalized)) throw new Error("色彩必須是六位十六進位值：" + value);
  return normalized;
}

function contrastRatio(foreground, background) {
  const luminance = (color) => {
    const channels = normalizedColor(color).match(/../g).map((channel) => {
      const value = parseInt(channel, 16) / 255;
      return value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4;
    });
    return channels[0] * 0.2126 + channels[1] * 0.7152 + channels[2] * 0.0722;
  };
  const first = luminance(foreground);
  const second = luminance(background);
  return (Math.max(first, second) + 0.05) / (Math.min(first, second) + 0.05);
}

function readableText(preferred, background, fallback) {
  if (contrastRatio(preferred, background) >= 4.5) return preferred;
  if (contrastRatio(fallback, background) >= 4.5) return fallback;
  throw new Error("文字與底色對比不足 4.5:1，請調整主題色");
}

function installedCjkFonts() {
  const fontconfig = spawnSync("fc-list", [":lang=zh-tw", "family"], { encoding: "utf8" });
  if (fontconfig.status === 0 && fontconfig.stdout.trim()) {
    return [...new Set(fontconfig.stdout.split(/[\n,]/).map((name) => name.trim()).filter(Boolean))];
  }
  if (process.platform === "darwin") {
    const native = spawnSync("system_profiler", ["SPFontsDataType", "-json"], { encoding: "utf8", maxBuffer: 16 * 1024 * 1024 });
    if (native.status === 0) {
      const families = [];
      const visit = (entry) => {
        if (!entry || typeof entry !== "object") return;
        for (const [key, value] of Object.entries(entry)) {
          if (["family", "_name"].includes(key) && typeof value === "string") families.push(value);
          if (typeof value === "object") visit(value);
        }
      };
      visit(JSON.parse(native.stdout));
      return [...new Set(families)];
    }
  }
  if (process.platform === "win32") {
    const native = spawnSync("powershell", ["-NoProfile", "-Command", "$OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::new(); Get-ItemProperty 'HKLM:\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Fonts','HKCU:\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Fonts' -ErrorAction SilentlyContinue | ForEach-Object { $_.PSObject.Properties.Name }"], { encoding: "utf8" });
    if (native.status === 0) return native.stdout.split(/\r?\n/).map((name) => name.replace(/\s*\([^)]*\)$/, "").trim());
  }
  throw new Error("無法唯讀確認桌面字型；請提供可查詢的字型環境，不自動安裝字型");
}

function resolveFonts(options, available = installedCjkFonts()) {
  const candidates = ["Noto Sans CJK TC", "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", "Heiti TC", "Arial Unicode MS"];
  const select = (explicit, preferred) => {
    const requested = explicit ? [explicit] : [preferred, ...candidates];
    const match = requested.find((name) => available.some((installed) => installed.toLowerCase() === name.toLowerCase()));
    if (!match) throw new Error("缺少已確認的繁中字型：" + (explicit || preferred) + "；請先安裝或明確指定已存在的 CJK family");
    return match;
  };
  return { heading: select(options.headingFont, "GenSekiGothic2 TW H"), body: select(options.bodyFont, "GenSekiGothic2 TW M") };
}

function createMotionDeck(pptx, options = {}) {
  const theme = options.theme || {};
  const colors = {
    dark: normalizedColor(theme.bg || "121212"),
    light: normalizedColor(theme.light || "F7F5F0"),
    text: normalizedColor(theme.lightText || "1F1F1F"),
    onDark: normalizedColor(theme.onDark || theme.fg || "F2F0EA"),
    accent: normalizedColor(theme.accent || "FF7A1A"),
    panel: normalizedColor(theme.panel || "ECE7DC"),
    muted: normalizedColor(theme.muted || "5A5A5A"),
  };
  for (const [foreground, background] of [[colors.text, colors.light], [colors.text, colors.panel], [colors.onDark, colors.dark], [colors.muted, colors.light]]) {
    if (contrastRatio(foreground, background) < 4.5) throw new Error("主題文字對比不足 4.5:1：" + foreground + " / " + background);
  }
  colors.accentText = readableText(normalizedColor(theme.accentText || colors.accent), colors.panel, colors.text);
  const fonts = resolveFonts(options);
  console.log("FONT heading=" + fonts.heading + " body=" + fonts.body + " verified=installed-family");
  const mediaDirectory = path.resolve(options.mediaDirectory || path.join(process.cwd(), "media"));

  function addTitle(slide, text, settings = {}) {
    slide.addText(text, {
      x: 0.65, y: 0.75, w: 12.0, h: 1.0,
      fontFace: fonts.heading, fontSize: settings.size || 40, bold: true,
      color: settings.color || colors.text, margin: 0, valign: "top",
    });
  }

  function addPage(role, titleText, dark = false) {
    const slide = pptx.addSlide();
    slide.background = { color: dark ? colors.dark : colors.light };
    if (role) {
      slide.addText(role, {
        x: 0.65, y: 0.3, w: 2.8, h: 0.42,
        fontFace: fonts.body, fontSize: 14, bold: true,
        color: dark ? readableText(colors.dark, colors.accent, colors.onDark) : readableText(colors.onDark, colors.text, colors.light),
        fill: { color: dark ? colors.accent : colors.text },
        align: "center", valign: "mid",
      });
    }
    if (titleText) addTitle(slide, titleText, { color: dark ? colors.onDark : colors.text });
    return slide;
  }

  function addAnimation(slide, name, box = {}) {
    if (!/^[A-Za-z0-9][A-Za-z0-9_-]*$/.test(name)) {
      throw new Error("動畫片段名稱只能使用英數字、底線與連字號");
    }
    const x = box.x ?? 0.65;
    const y = box.y ?? 2.0;
    const width = box.width ?? 8.0;
    const height = width * 9 / 16;
    const movie = path.join(mediaDirectory, name + ".mp4");
    const poster = path.join(mediaDirectory, name + ".png");
    // The caption sits on the slide itself, so its colour must read on that slide's background.
    const slideBackground = normalizedColor((slide.background && slide.background.color) || colors.light);
    slide.addShape(pptx.ShapeType.rect, {
      x: x - 0.06, y: y - 0.06, w: width + 0.12, h: height + 0.12,
      fill: { color: colors.dark }, line: { color: colors.dark },
    });
    if (fs.existsSync(movie)) {
      const cover = fs.existsSync(poster)
        ? "image/png;base64," + fs.readFileSync(poster).toString("base64")
        : undefined;
      slide.addMedia({ type: "video", path: movie, x, y, w: width, h: height, cover });
    } else {
      slide.addText("動畫片段待產生：" + name + ".mp4", {
        x, y, w: width, h: height, fontFace: fonts.body, fontSize: 18,
        color: colors.onDark, align: "center", valign: "mid",
      });
    }
    slide.addText("▶ 點一下播放（靜音，教師講解）", {
      x, y: y + height + 0.12, w: width, h: 0.35,
      fontFace: fonts.body, fontSize: 13,
      color: readableText(colors.muted, slideBackground, slideBackground === colors.dark ? colors.onDark : colors.text),
    });
    return { x, y, width, height };
  }

  function addCard(slide, x, y, width, height, heading, body, accent = colors.accent) {
    slide.addShape(pptx.ShapeType.roundRect, {
      x, y, w: width, h: height, rectRadius: 0.12,
      fill: { color: colors.panel }, line: { color: accent, width: 1.4 },
    });
    slide.addText(heading, {
      x: x + 0.22, y: y + 0.15, w: width - 0.44, h: 0.55,
      fontFace: fonts.heading, fontSize: 22, bold: true, color: readableText(normalizedColor(accent), colors.panel, colors.accentText),
    });
    slide.addText(body, {
      x: x + 0.22, y: y + 0.78, w: width - 0.44, h: height - 0.9,
      fontFace: fonts.body, fontSize: 17, color: colors.text, valign: "top",
    });
  }

  // 存檔一律走這裡，不直接用 pptx.writeFile()。PptxGenJS 在每個字型標籤上加了字元集提示（東亞字型標成
  // GB2312，表格格子的段落結尾又標成 ANSI）；只宣告 Big5 的繁中字型（例如源石黑體 TW）在 PowerPoint
  // 編輯畫面裡，表格中的中文會變成方框，文字框與匯出的縮圖卻正常。兩個屬性在 DrawingML 都是選填，
  // 存檔時拿掉即可。其他方式產生的簡報用 scripts/fix_cjk_fonts.py 處理。
  async function save(fileName) {
    if (fs.existsSync(fileName)) throw new Error(path.basename(fileName) + " 已存在；請更換輸出檔名以保留既有作品。");
    const JSZip = require("jszip");
    const zip = await JSZip.loadAsync(await pptx.write({ outputType: "nodebuffer" }));
    for (const name of Object.keys(zip.files)) {
      if (!/^ppt\/.*\.xml$/.test(name)) continue;
      const xml = await zip.file(name).async("string");
      const cleaned = stripFontHints(xml);
      if (cleaned !== xml) zip.file(name, cleaned);
    }
    fs.writeFileSync(fileName, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }), { flag: "wx" });
    return fileName;
  }

  return { colors, fonts, addTitle, addPage, addAnimation, addCard, save };
}

// 拿掉 <a:latin|ea|cs|sym> 上的 charset 與 pitchFamily（與 scripts/fix_cjk_fonts.py 同一條規則）。
function stripFontHints(xml) {
  return xml.replace(/<a:(?:latin|ea|cs|sym)\b[^>]*>/g, (tag) => tag.replace(/\s+(?:pitchFamily|charset)="[^"]*"/g, ""));
}

module.exports = { createMotionDeck, contrastRatio, resolveFonts, installedCjkFonts, stripFontHints };
AGENT_LAZYPACK_SOIL_MOTION_DECK_TEMPLATES_DECK_HELPERS_JS_E2009233AA

# soil-motion-deck/templates/package.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/templates/package.json")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/templates/package.json" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_TEMPLATES_PACKAGE_JSON_BA5D43A7B0'
{
  "name": "soil-motion-deck",
  "private": true,
  "type": "commonjs",
  "dependencies": {
    "jszip": "latest",
    "pptxgenjs": "latest"
  }
}
AGENT_LAZYPACK_SOIL_MOTION_DECK_TEMPLATES_PACKAGE_JSON_BA5D43A7B0

# soil-motion-deck/templates/starter-deck.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/templates/starter-deck.js")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/templates/starter-deck.js" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_TEMPLATES_STARTER_DECK_JS_4C5C0E207D'
// 複製到新簡報資料夾，先改標題和動畫名稱，再逐頁完成 SOIL 規劃。
"use strict";

const fs = require("fs");
const path = require("path");
const PptxGenJS = require("pptxgenjs");
const { createMotionDeck } = require("./deck_helpers");

const output = path.join(__dirname, "lesson.pptx");
if (fs.existsSync(output)) {
  throw new Error("lesson.pptx 已存在；請更換輸出檔名以保留既有作品。");
}

const pptx = new PptxGenJS();
pptx.layout = "LAYOUT_WIDE";
pptx.author = "SOIL Motion Deck";
pptx.subject = "SOIL 教學簡報與動畫";
pptx.title = "請填入課程名稱";

const deck = createMotionDeck(pptx, {
  theme: { bg: "121212", light: "F7F5F0", lightText: "1F1F1F", fg: "F2F0EA", accent: "FF7A1A" },
  mediaDirectory: path.join(__dirname, "media"),
});

const cover = deck.addPage(null, null, true);
cover.addText("課程名稱", {
  x: 0.8, y: 2.0, w: 11.5, h: 1.2, fontFace: deck.fonts.heading,
  fontSize: 54, bold: true, color: deck.colors.onDark,
});
cover.addText("學生年級・課程時間", {
  x: 0.85, y: 3.35, w: 10.5, h: 0.65,
  fontFace: deck.fonts.body, fontSize: 22, color: deck.colors.accent,
});

const animationSlide = deck.addPage("動畫重點", "替換成這一頁的核心問題");
deck.addAnimation(animationSlide, "p03");
animationSlide.addText("在此放不播放動畫也能讀懂的重點。", {
  x: 9.0, y: 2.2, w: 3.7, h: 2.2,
  fontFace: deck.fonts.body, fontSize: 20, color: deck.colors.text,
  valign: "mid", breakLine: false,
});
animationSlide.addNotes("補上動畫秒數、停頓提問與預期答案。");

const closing = deck.addPage("總結", "把核心概念說成一句話", true);
closing.addText("請填入學生離開課堂後要記得的結論。", {
  x: 0.9, y: 2.6, w: 11.2, h: 1.4,
  fontFace: deck.fonts.heading, fontSize: 34, color: deck.colors.onDark,
  valign: "mid", align: "center",
});

deck.save(output).then(() => console.log("已輸出：" + output));   // 不要改回 pptx.writeFile，原因見 deck_helpers.js 的 save()
AGENT_LAZYPACK_SOIL_MOTION_DECK_TEMPLATES_STARTER_DECK_JS_4C5C0E207D

# soil-motion-deck/tests/test_fix_cjk_fonts.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/tests/test_fix_cjk_fonts.py")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/tests/test_fix_cjk_fonts.py" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_TESTS_TEST_FIX_CJK_FONTS_PY_0467846555'
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "fix_cjk_fonts.py"
SLIDE = ('<p:sld><a:rPr><a:latin typeface="X" pitchFamily="34" charset="0"/>'
         '<a:ea typeface="源石黑體" charset="-122"/></a:rPr><a:endParaRPr><a:cs typeface="Y" charset="0"/>'
         '</a:endParaRPr><a:t>charset="-122" stays in text</a:t></p:sld>')


def make_deck(folder):
    deck = Path(folder) / "deck.pptx"
    with zipfile.ZipFile(deck, "w") as z:
        z.writestr("ppt/slides/slide1.xml", SLIDE)
        z.writestr("docProps/app.xml", '<a:latin charset="0"/>')
    return deck


def run(*args):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True, text=True)


class FixCjkFontsTests(unittest.TestCase):
    def test_check_reports_and_fails(self):
        with tempfile.TemporaryDirectory() as d:
            result = run(make_deck(d), "--check")
            self.assertEqual(result.returncode, 1)
            self.assertIn("3 font tag(s)", result.stdout)

    def test_default_writes_copy_and_keeps_original(self):
        with tempfile.TemporaryDirectory() as d:
            deck = make_deck(d)
            before = deck.read_bytes()
            self.assertEqual(run(deck).returncode, 0)
            self.assertEqual(deck.read_bytes(), before)
            fixed = Path(d) / "deck.fixed.pptx"
            xml = zipfile.ZipFile(fixed).read("ppt/slides/slide1.xml").decode("utf-8")
            self.assertNotIn('pitchFamily', xml)
            self.assertIn('charset="-122" stays in text', xml)
            self.assertNotIn('<a:ea typeface="源石黑體" charset', xml)
            self.assertEqual(zipfile.ZipFile(fixed).read("docProps/app.xml").decode(), '<a:latin charset="0"/>')
            self.assertEqual(run(fixed, "--check").returncode, 0)
            self.assertNotEqual(run(deck).returncode, 0)  # refuses to overwrite the existing copy

    def test_in_place(self):
        with tempfile.TemporaryDirectory() as d:
            deck = make_deck(d)
            self.assertEqual(run(deck, "--in-place").returncode, 0)
            self.assertEqual(run(deck, "--check").returncode, 0)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_SOIL_MOTION_DECK_TESTS_TEST_FIX_CJK_FONTS_PY_0467846555

# soil-motion-deck/tests/test_helpers.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/tests/test_helpers.js")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/tests/test_helpers.js" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_TESTS_TEST_HELPERS_JS_1066C9425A'
"use strict";
const assert = require("assert/strict");
const childProcess = require("child_process");
const originalSpawn = childProcess.spawnSync;
childProcess.spawnSync = () => ({ status: 0, stdout: "PingFang TC\n" });
const { createMotionDeck, contrastRatio, resolveFonts, stripFontHints } = require("../templates/deck_helpers");
childProcess.spawnSync = originalSpawn;

assert.deepEqual(resolveFonts({}, ["PingFang TC"]), { heading: "PingFang TC", body: "PingFang TC" });
assert.throws(() => resolveFonts({ headingFont: "Missing" }, ["PingFang TC"]), /缺少/);
assert.throws(() => resolveFonts({}, ["Latin Only"]), /缺少/);
const textCalls = [];
const pptx = { ShapeType: { rect: "rect", roundRect: "roundRect" }, addSlide: () => ({ addText: (text, settings) => textCalls.push({ text, settings }), addShape: () => {} }) };
const deck = createMotionDeck(pptx, { theme: { bg: "#121212", fg: "#F2F0EA", accent: "#FF7A1A" } });
assert.ok(contrastRatio(deck.colors.text, deck.colors.light) >= 4.5);
assert.ok(contrastRatio(deck.colors.onDark, deck.colors.dark) >= 4.5);
assert.ok(contrastRatio(deck.colors.accentText, deck.colors.panel) >= 4.5);
const slide = deck.addPage("角色", "測試標題");
deck.addCard(slide, 1, 1, 4, 3, "卡片標題", "卡片文字");
assert.equal(textCalls.find((call) => call.text === "測試標題").settings.color, "1F1F1F");
assert.throws(() => createMotionDeck(pptx, { theme: { lightText: "FFFFFF", light: "FFFFFF" } }), /對比不足/);
assert.equal(stripFontHints('<a:ea typeface="T" charset="-122"/><a:latin typeface="L" pitchFamily="34" charset="0"/><a:t>charset="0"</a:t>'),
  '<a:ea typeface="T"/><a:latin typeface="L"/><a:t>charset="0"</a:t>');
assert.equal(typeof deck.save, "function");
console.log("PASS font-hint stripping; theme semantic colors, contrast, verified CJK fallback and missing-font rejection");
AGENT_LAZYPACK_SOIL_MOTION_DECK_TESTS_TEST_HELPERS_JS_1066C9425A

# soil-motion-deck/tests/test_html_and_clips.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/tests/test_html_and_clips.py")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/tests/test_html_and_clips.py" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_TESTS_TEST_HTML_AND_CLIPS_PY_B37B2577FA'
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from cut_clips import isolated_span
from make_silent import build_twin
from project_html import a_scenes, silent_markup
from thumbs import render_environment

PROJECT = '''<!doctype html><html><head><!-- remove <audio> only -->
<script>const example = "<audio>not an element</audio>";</script></head><body>
<div id="root" data-composition-id="main"><div id='el-first' data-composition-src='compositions/frames/first.html' data-start='0' data-duration='3'></div>
<audio src="voice/line.wav"><source src="voice/line.wav"></audio>
<div id="el-captions"><div>字幕</div></div>
<div id="el-second" data-composition-src="compositions/frames/second.html" data-start="2.5" data-duration="2.5"></div>
</div><script src="timeline.js"></script></body></html>'''


class MarkupAndClipTests(unittest.TestCase):
    def test_comments_script_strings_and_root_are_preserved(self):
        result, audio, captions = silent_markup(PROJECT)
        self.assertEqual((audio, captions), (1, 1))
        self.assertIn('<!-- remove <audio> only -->', result)
        self.assertIn('"<audio>not an element</audio>"', result)
        self.assertIn('id="root"', result)
        self.assertIn('<script src="timeline.js"></script>', result)
        self.assertNotIn('src="voice/line.wav"', result)
        self.assertNotIn('id="el-captions"', result)
        self.assertEqual(a_scenes(PROJECT), a_scenes(result))

    def test_unclosed_or_mismatched_target_is_rejected(self):
        for page in ['<div><audio src="line.wav"></div>', '<div id="el-captions">unfinished']:
            with self.subTest(page=page):
                with self.assertRaises(ValueError):
                    silent_markup(page)

    def test_comment_frame_is_not_a_real_scene(self):
        with self.assertRaisesRegex(ValueError, "只支援"):
            a_scenes('<!-- <div id="el-fake" data-composition-src="compositions/frames/fake.html" data-start="0" data-duration="5"></div> -->')

    def test_b_mode_stops_before_output_is_created(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "source"
            source.mkdir()
            (source / "index.html").write_text('<html><div id="scene-01"></div><script src="timeline.js"></script></html>')
            output = Path(temporary) / "silent"
            with self.assertRaisesRegex(ValueError, "B 模式"):
                build_twin(source, output)
            self.assertFalse(output.exists())

    def test_twin_preserves_original_and_rejects_overwrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "source"
            source.mkdir()
            (source / "index.html").write_text(PROJECT)
            output = Path(temporary) / "silent"
            self.assertEqual(build_twin(source, output), (1, 1))
            self.assertEqual((source / "index.html").read_text(), PROJECT)
            with self.assertRaises(FileExistsError):
                build_twin(source, output)

    def test_transition_overlap_is_excluded(self):
        scenes = a_scenes(PROJECT)
        self.assertEqual(isolated_span(scenes, "first"), (0, 2.5))
        self.assertEqual(isolated_span(scenes, "second"), (3, 5))

    def test_renderer_fontconfig_is_process_local_and_preserves_explicit_value(self):
        with tempfile.TemporaryDirectory() as temporary:
            prefix = Path(temporary)
            configuration = prefix / "etc/fonts/fonts.conf"
            configuration.parent.mkdir(parents=True)
            configuration.write_text("<fontconfig/>")
            with patch("thumbs.sys.platform", "darwin"), patch("thumbs.shutil.which", return_value=str(prefix / "bin/fc-list")), patch.dict("thumbs.os.environ", {}, clear=True):
                self.assertEqual(render_environment()["FONTCONFIG_FILE"], str(configuration))
                import os
                self.assertNotIn("FONTCONFIG_FILE", os.environ)
            with patch.dict("thumbs.os.environ", {"FONTCONFIG_FILE": str(configuration)}):
                self.assertEqual(render_environment()["FONTCONFIG_FILE"], str(configuration))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_SOIL_MOTION_DECK_TESTS_TEST_HTML_AND_CLIPS_PY_B37B2577FA

test -f "{{SYNC_ROOT}}/skills/soil-motion-deck/SKILL.md" && echo "soil-motion-deck installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
