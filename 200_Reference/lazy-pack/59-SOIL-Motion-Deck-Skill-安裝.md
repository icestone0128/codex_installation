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
- Windows 可用 PowerPoint 輸出逐頁預覽；macOS／Linux 需 LibreOffice 與 Poppler：Item 34 的安裝腳本預設會裝 Poppler，LibreOffice 要加 `INSTALL_OFFICE_TOOLS=1` 重跑一次。沒有 PowerPoint 的 Mac 用新版 Keynote（Keynote Creator Studio，15 版起；舊版 14 會說要用新版而打不開）檢查：skill 的 `scripts/keynote_check.py` 會開檔、每頁匯出圖片、列出影片數與文字實際用的字型；Keynote 開檔的匯入警告會把源石黑體列成遺失（名稱寫法不同，實際仍用源石黑體顯示），沒裝 Office 字型時也會列主題字型 Calibri＋新細明體，腳本會關掉警告並自己核對字型（第一次要在系統設定允許「自動化」與「輔助使用」），影片與封面有沒有真的嵌進簡報，用 skill 的 `scripts/check_pptx_media.py <簡報.pptx> <片段資料夾>` 離線比對（SHA-256，缺一個就回非 0）。
- 需要電腦上已有的繁中字型；Item 59 不散布、也不安裝字型檔。要和影片一致就自己裝源石黑體（SIL OFL）：從官方 [ButTaiwan/genseki-font](https://github.com/ButTaiwan/genseki-font/releases/latest) 最新版下載 `GenSekiGothic2TW-otf.zip`，把 `GenSekiGothic2TW-H.otf`、`-M.otf`、`-B.otf` 複製到 `~/Library/Fonts`（不需要 sudo），helper 就會選到 TW H／M。簡報 helper 會唯讀查詢已安裝的字型（有 `fc-list` 時用它），把選到的 heading／body family 印在 `FONT` 輸出；明確指定的 `headingFont`／`bodyFont` 找不到就停止，不會偷偷換字型。播放簡報的電腦也要有同一個 family。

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
  version: 0.2.4
  last-updated: 2026-11-28
---

# SOIL 動畫教學簡報

把 SOIL 教學規劃、動畫影片與可編輯 PowerPoint 串成一份連貫的製作流程。預設交付兩項成品：含 2–4 頁靜音動畫片段的 PPTX，以及同內容的旁白字幕 MP4。使用者只要其中一項時照其選擇交付；只要 PPTX 也一樣先做有旁白的影片（見第 1 步）。

適用於「做有動畫的教學簡報」、「簡報關鍵頁加動畫」、「SOIL 簡報和解說影片」、「把這個單元做成投影片與動畫」等需求，也可將既有簡報的指定頁重建為動畫版。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。

## 開始前

先檢查本機是否有下列全域技能：

| 技能 | LazyPack 項目 | 用途 |
|---|---:|---|
| soil-general-deck | 21 | SOIL 六引擎的規劃、簡報內容與版面 |
| HyperFrames 技能組與 video-tool-evaluation | 26 | 動畫輸出與影片工具評估 |
| voice-reply | 37 | 遵守共用的語音合成路由 |
| code-animation-video | 51 | 分鏡、動畫、旁白、字幕與影片審查 |

缺少任何一項時，先告知使用者技能名稱與對應 LazyPack 項目，請其安裝後重新載入 Agent，再繼續。這四項是 Item 59 的相依技能，不會在 Item 59 重複複製。

執行環境需有 Node.js 22 以上、FFmpeg、Python 3.10 以上。簡報資料夾會用 npm 安裝 PptxGenJS 與 JSZip 最新版。投影片縮圖可用 Windows PowerPoint；其他平台需 LibreOffice 與 Poppler，macOS 另可用 Keynote 做選配的目視檢查（見第 7 步）。

簡報的建檔工具與字型由本技能自己的 helper 決定：PptxGenJS＋`deck_helpers.js`、`LAYOUT_WIDE`、helper 選出的字型。soil-general-deck 的 python-pptx 建檔路線與微軟正黑體預設在這裡不採用，只沿用它的 SOIL 規劃與版面規則。

字型：製作前用 `node -e 'console.log(require("./deck_helpers").resolveFonts({}))'` 檢查桌面字型；helper 以 `fc-list :lang=zh-tw` 或作業系統字型清單確認 family，優先源石 H／M，沒有時選實際存在的繁中 fallback，例如 PingFang TC、Noto Sans CJK TC 或 Microsoft JhengHei。完全找不到就停止，不自動安裝。源石黑體 H／B／M 是預設字型，影片畫面與字幕用的是源石 B；沒裝時 helper 印出 `genseki=no` 與 `FONT fallback` 警告，簡報改用 fallback，看起來就和影片不同。要兩邊一致，請使用者自己到源石黑體的 GitHub release（ButTaiwan/genseki-font）下載 TW 版 OTF，把 H、B、M 三個字重裝進 `~/Library/Fonts`（Windows 用右鍵「安裝」；Linux 放進 `~/.local/share/fonts` 後跑 `fc-cache -f`），重開終端機再檢查一次；Agent 不代為下載或安裝（上游由 Agent 照 SOIL 的字型步驟安裝；Arry 2026-11-28 確認維持，理由見 references/adaptation-notes.md）。用了 fallback 時，交付紀錄必須寫明。影片專案內的 Bold OTF 資產不等於桌面 H／M 已安裝，也不能取代簡報縮圖的中文字形檢查。

## 共用流程

### 1. 確認需求並選定工作區

如果必要資訊還缺，集中問一輪：科目或主題、學生年級／背景、課程時間、教材來源、成品要 PPTX／MP4／兩者，以及旁白聲音。已有答案就沿用，不重問。問完這一輪就開工，不另外整理需求摘要等使用者確認（自主模式，沿用 code-animation-video；Arry 2026-11-28 確認維持）。成品預設放在專案的 100_Todo/projects/<主題>-soil-motion-deck/；路徑已存在時，改用新的唯一資料夾，不能覆寫。使用者提供的原始檔保持原樣。

成品選擇會影響流程：兩者都要是預設。只要 PPTX 時照樣先做有旁白的影片，因為旁白長度決定每一格的節奏，動畫才不會忽快忽慢；只是影片不交付，也不必請使用者試聽。只要 MP4 時略過第 5、6 步。code-animation-video 開場會問的平台、片長、聲音與三色，在這一輪一併問完，進入第 4 步後不再重問。

旁白性別未知時，合成前詢問男聲或女聲。文字涉及機密或個資時只使用 voice-reply 的本機 say 路線；其他情況一律使用共用 voice-reply 的旁白路線（`voice-reply --use narration`），不直接呼叫其他 TTS provider。

### 2. 評估影片工具

讀取並依 video-tool-evaluation 評估共享 catalog 的所有 route，在工作區建立 TOOL_EVALUATION.md。先檢查工具可用性，不因評估自動安裝、下載、付費、上傳、渲染或發布。依 code-animation-video 的入口選定動畫路線，使用專案內的 validator 驗證評估表；通過後才修改素材、下載或渲染。

### 3. 先規劃 SOIL 教學，再標註動畫頁

讀取 soil-general-deck/SKILL.md 及它指定的必要 references，完成 SOIL 引擎一至三：核心概念、學習脈絡、頁面角色。依內容選出動畫頁；通常 2–4 頁，每頁約 15–25 秒。動畫只用在變化本身有助於理解的內容，例如推導、累加、迷思翻轉或空間關係。地形與等高線、分子結構、公轉自轉與四季、立體圖形的展開與截面這類需要 3D 的內容，影片那一格照 code-animation-video 的 references/threejs-frames.md 做成 three.js 格，剪出的片段仍是 MP4，嵌進簡報的方式不變。定義、表格、練習和總結通常用靜態版面。

每個動畫頁記下簡報頁碼、唯一要說清楚的重點、對應影片格名稱與封面取哪一格，列成一份對照表（寫進影片專案的 BRIEF 或工作區規劃檔），確保兩份成品的數字、用詞、顏色一致：

| 簡報頁 | 剪輯名 | 影片格 | 唯一重點 | 封面 |
|---|---|---|---|---|
| 3 | p03 | 02-concept | 這一頁要學生帶走的一件事 | last |
| 9 | p09 | 06-myths | 三個誤解逐一翻正 | first |

剪輯名用 p 加兩位數頁碼。影片格名稱就是影片專案 `STORYBOARD.md` 裡那一格 `src` 的檔名，去掉 `compositions/frames/` 與 `.html`（`src` 是 `compositions/frames/02-concept.html` 就填 `02-concept`），只用英數字與連字號；第 4 步寫分鏡時照這一欄定 `src`，之後 index.html 的 `el-<名稱>` 與 `cut_clips.py --map` 都是同一個名字，對不上就剪不到。只在影片裡出現的格（問題引入、總結）也列進表，封面欄標「只在影片」。封面預設 `last`，停在結論；迷思翻轉頁用 `first`，因為結尾畫面就是正確說法，拿來當封面會在老師提問前先把答案亮出來。規劃完成後直接依需求製作，不在每顆引擎後停下確認（與上游不同，理由見 references/adaptation-notes.md；Arry 2026-11-28 確認維持）；只有會改變教學目的或大幅增加工作量的選擇才先問使用者。

### 4. 依 code-animation-video 製作影片

此版本只接 code-animation-video 的 A 模式外掛影片格，需有 `compositions/frames/` 與各格 `data-start`／`data-duration`。在寫分鏡前確定採 A；既有 B 模式需另行重建為 A，不能直接承諾可剪。接著依 code-animation-video 共用流程完成分鏡、畫面、旁白、字幕、三色主題與審查。片長等於旁白總長，不套用 code-animation-video A 模式 60–90 秒的建議；每個動畫格約 15–25 秒，其餘格順著簡報流程補上。三 Agent 預設依序製作，只有使用者明確要求平行才委派（上游有 sub-agent 就平行；Arry 2026-11-28 確認維持）。旁白照 code-animation-video 的自主模式做完，不先停下來請使用者試聽前兩句，發音統一在第 7 步交付時請人聽（上游開工前先試聽；Arry 2026-11-28 確認維持）。

模式檢查的時機：影片格要等 code-animation-video 組裝步驟的 `assemble-index.mjs` 跑完才會寫進 `index.html`，剛建好的專案只有 `#root`。所以 `make_silent.py --project <影片專案> --check-only` 放在 `assemble-index` 之後、第一次 draft 渲染之前跑：印出 `RESULT mode=A … ready=yes` 才渲染；結束碼 3（`mode=unassembled`）是還沒組裝，先跑完組裝再檢查，不是模式選錯；結束碼 2 才是 B 模式或時間資料有問題，要先處理。

旁白稿直接取材自 SOIL 引擎一的產出：

- 「三個常見誤解」寫進迷思翻轉那一格，一個誤解一段。
- 「帶走一句話」一字不改當最後一格的旁白，簡報總結頁也用同一句。
- 每個動畫頁的唯一重點，就是那一格旁白的最後一句。
- 長度以每秒 4–4.5 個中文字估算；動畫格的旁白約 70–100 字。

派工前在 `_dispatch_context.md`（從 code-animation-video 範本複製）加一節「簡報動畫格」，列出對照表裡要剪的格名與下列四條；這幾格之後會在沒有聲音、也沒有字幕的投影片上單獨播放：

1. 從空白畫面開始，不帶前一格留下的元素（主角仍照範本在 0.5 秒內出現）。
2. 只看畫面也讀得懂：關鍵數字、標籤與結論都要出現在畫面上，不能只靠旁白。
3. 最後停在完整結論並靜止至少 1 秒，這個畫面就是投影片封面。
4. 重要圖文避開字幕區，上限照範本填好的 keep-out 數字（1080 高時 y ≤ 896）。

相鄰格共用的幾何照常接續；轉場重疊會由 cut_clips.py 剪掉，不必為了剪片取消轉場。

### 5. 從影片產生簡報用片段

先在影片完成後建立靜音孿生專案，再渲染無旁白、無字幕版本。範例指令如下，將路徑換成實際值：

```bash
python3 <skill>/scripts/make_silent.py --project <影片專案>
export HYPERFRAMES_SKIP_SKILLS=1
export HYPERFRAMES_NO_TELEMETRY=1
cd <靜音專案>
npx hyperframes render --quality high --output renders/silent.mp4
python3 <skill>/scripts/cut_clips.py --project <影片專案> --video <靜音專案>/renders/silent.mp4 --map p03=02-concept p06=04-proof p09=06-myths@first --out <工作區>/deck/media
```

Windows PowerShell 將兩行 export 改為 `$env:HYPERFRAMES_SKIP_SKILLS='1'` 與 `$env:HYPERFRAMES_NO_TELEMETRY='1'`；所有 HyperFrames 呼叫都保留這兩個設定，不讓 render 管理全域 skills 或送遙測。靜音腳本只移除真正的 audio／字幕節點，不把註解或 script 裡的字串當標籤；輸出前會核對其餘節點與場景保全。

剪片腳本依影片時間資料避開相鄰場景的重疊區，輸出無音軌 H.264 MP4 與 PNG 封面；封面預設取片段結尾的定格，`--map` 的 `@first` 或 `@秒數` 照對照表的封面欄逐段指定。依每段實際秒數補上講者備註。

影片有任何修改（任一格、旁白、配色、長度），都要整串重跑：靜音孿生 → 靜音 render → cut_clips.py → 重建簡報 → check_pptx_media.py；孿生版只是當下的快照，不會跟著原專案變。這幾支腳本和 `deck.save()` 都不覆寫既有檔案，所以每一輪換新路徑：`make_silent.py --out <影片專案>-silent-v2`、`cut_clips.py --out <工作區>/deck/media-v2`，並把簡報腳本的 `mediaDirectory` 與輸出檔名一起改成新版（例如 `<單元>-v2.pptx`）。漏改 `mediaDirectory` 會把舊片段嵌進新簡報，第 7 步的內嵌檢查會抓出來。舊檔由使用者自行整理。

### 6. 建立可編輯 PPTX

複製 templates/package.json、templates/deck_helpers.js 和 templates/starter-deck.js 到簡報資料夾，先檢查目標檔名尚不存在，再以 npm install 安裝依賴。從 starter-deck.js 開始，依 soil-general-deck 的規劃完成簡報。寬螢幕比例固定為 16:9；動畫放在深色播放框，旁邊保留靜態重點，確保不播放時也能理解。影片片段與封面由 helper 以 PPTX 媒體物件嵌入。

投影片維持可編輯文字與圖形。影片主題 `fg` 用於深色頁文字；淺色頁另用 `lightText`，卡片的文字與裝飾 accent 分開。淺色頁上的強調文字用同色系深一階、對淺底至少 4.5:1 的顏色，以 `theme.accentText` 傳入（starter 的 `FF7A1A` 配 `A84300`）；沒給時 helper 把卡片標題退成內文色並印出 `ACCENT` 警告，給了但對比不足會直接停止。helper 也會拒絕基本文字與實際底色低於 4.5:1 的組合；仍須檢視整頁的大小、重疊與細節。確認 `FONT` 輸出列出的 heading／body 是實際存在的 family，必要時明確提供 `headingFont`／`bodyFont`；指定但不存在會停止。不要把字幕或旁白音軌塞入簡報播放片段。

動畫頁的講者備註寫片長、在哪裡停下來提問與預期答案。練習題的答案只放講者備註，不上投影片；交付前自己動手算一次，和備註不同就先修正。

既有簡報：PptxGenJS 不能改寫現有 .pptx，所以先用 `doc-to-md`（或 `markitdown <檔案>.pptx`）讀出每頁文字與講者備註，把要保留的頁寫進新的簡報腳本、選定的頁換成動畫版面，整份重建到新檔；原檔保持原樣，交付時說明這是重建版。

存檔一律用 helper 的 `deck.save(<新檔名>)`，不要用 `pptx.writeFile()`：PptxGenJS 在字型標籤上寫的字元集提示會讓只宣告 Big5 的繁中字型（例如源石黑體 TW）在 PowerPoint 編輯畫面裡把表格中的中文畫成方框，文字框和縮圖卻看起來正常。`save()` 存檔時會拿掉這些提示，目的檔已存在就停止。用其他方式寫出、或之後又有程式改寫投影片 XML 的簡報，最後一步跑 `python3 <skill>/scripts/fix_cjk_fonts.py <簡報>.pptx`（預設另存 `<名稱>.fixed.pptx`，不動原檔；`--in-place` 會取代原檔，只用在本輪剛產生的檔案，使用者既有的簡報要先備份或取得同意）。

### 7. 審查與交付

先對要交付的那一份簡報跑 `python3 <skill>/scripts/fix_cjk_fonts.py <要交付的簡報>.pptx --check`（用過預設另存時就是 `.fixed.pptx`），必須回報 0 個字型提示（縮圖看不出表格方框，只有這個檢查抓得到）。

接著確認片段真的嵌進簡報：`python3 <skill>/scripts/check_pptx_media.py <要交付的簡報>.pptx <這一輪的片段資料夾>`。它只用 Python 標準庫讀 PPTX，逐頁列出影片與圖片媒體，再以 SHA-256 比對每個 `pNN.mp4` 與它的封面 PNG 是否就是該頁影片物件用的那兩個檔；缺片段、封面不符（例如變成 PptxGenJS 預設的播放鍵圖）、嵌的是舊版片段或頁碼對不上，都回傳非 0。沒有 PowerPoint 的 Mac 靠它確認內嵌；本技能用 PptxGenJS 最新版，封面寫法以這支檢查的結果為準。

縮圖用 `python-tools-python <skill>/scripts/thumbs.py <簡報>.pptx --out <新資料夾>` 輸出（沒有這個共用指令的電腦改用 `python3`）：總覽圖由共用 `sheet.py` 產生，需要 Pillow；目前的 Python 沒有 Pillow 時，腳本會改找 `python-tools-python`，兩者都沒有就只輸出逐頁圖並提示。逐張目視檢查：

- 動畫頁的封面是那一格的畫面（迷思頁是開頭，其餘停在結論），不是黑框或佔位字
- 播放框沒有被文字或圖形蓋到，下方的播放提示看得到
- 每頁只有一個主重點
- 深淺深三明治：封面、行動頁、結語是深色，內容頁是淺色
- 強調色和影片同一色系；淺色頁上用深一階、對比至少 4.5:1 的同色
- 簡報和影片的數字、用語一致；講者備註含片段秒數、提問停頓與預期答案；練習題答案算過一次
- 影片有數學內容時，交付前跑 `code-animation-video` 的數學檢查（`math_check.py verify`，見它的 `references/math-visuals.md`〈交片前的數學檢查〉），必須通過

依 code-animation-video 完成影片審查。若 Agent 無法目視縮圖，需在交付紀錄中明說並提供總覽圖路徑。

macOS 的 LibreOffice 可能未讀到桌面繁中字型；縮圖腳本會在已存在 `fc-list` 及其同一安裝前綴的 `etc/fonts/fonts.conf` 時，只為該次 renderer 子程序傳入 `FONTCONFIG_FILE`，不改系統設定或安裝字型。使用者明設的值會保留；即使 family 存在，縮圖仍有方塊／空字就不能通過字形驗收。

macOS 可再用 Keynote 做選配的目視與播放檢查：`python3 <skill>/scripts/keynote_check.py <簡報.pptx> <輸出資料夾>` 用新版 Keynote（Keynote Creator Studio，`com.apple.Keynote`，15 版起）開檔、每頁匯出 PNG、列出每頁的影片數，不存回原檔；舊版 Keynote（14 版）會說要用新版而打不開。Keynote 開檔會跳匯入警告：源石黑體會被列成遺失（簡報用 PowerPoint 認的字型名「GenSekiGothic2 TW M／H」，Keynote 實際仍用已安裝的源石黑體顯示），主題字型照上游維持 Calibri＋新細明體（只有空白版位用到，2026-11-27 作者決定），沒裝 Office 字型時也會列進警告，有影片的頁會提示封面可能不同；腳本關掉警告後，改從 Keynote 讀出每個文字框實際用的字型並確認都有安裝，有沒裝的字型就回報失敗；第一次要在「系統設定 → 隱私權與安全性」的「自動化」與「輔助使用」允許終端機或 Agent 控制 Keynote。看匯出的動畫頁有沒有封面，並由人實際點播一個動畫頁。這一步不能取代上面的內嵌與字型檢查。

交付 PPTX、MP4、工作原始檔的絕對路徑，列出動畫頁碼、秒數、封面取哪一格與實際字型；播放電腦也要有同一 family，檔案不隨附字型。交付紀錄另外寫明兩件事：是否用了 fallback 字型（用了就寫實際 family，並說明和影片的源石 B 不同）；是否在 Keynote 或 PowerPoint 實際點播過動畫頁（沒有就寫「未驗證播放」）。旁白需由使用者聽一次確認發音（只交 PPTX 時略過）；有字唸錯時用 code-animation-video 的 `fix_voice.py` 只換那一句，修完照第 5 步整串重跑。Google Slides 匯入可能不保留內嵌影片，若使用者選擇該平台，另提供媒體檔讓其上傳並插入。

## 三 Agent adapter

- 共用步驟：三個 Agent 使用同一份 SOIL 規劃、影片格對照表、腳本、PPTX 模板、工作區規則與交付檢查表。
- Codex adapter：終端機執行 Python、Node 與 FFmpeg；用可用的內建影像能力目視縮圖。
- Claude adapter：用 Bash 執行相同腳本；使用可用的圖片檢視能力檢查縮圖。
- AntiGravity adapter：用終端機執行相同腳本；使用可用的圖片或瀏覽器能力檢查縮圖。
- Fallback：某 Agent 沒有對等原生功能時，優先使用共用 CLI 與腳本，再用該 Agent 的 MCP／plugin；仍不可用時記錄需要使用者完成的手動步驟。
- 驗證：三條路徑都交付同一組 PPTX、MP4、來源檔與檢查結果；不得因 Agent 不同而略過影片工具評估、語音路由或防覆寫檢查。

維護時可離線執行 `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s <skill>/tests -v`（避免把 `__pycache__` 寫進 skill 資料夾）與 `node <skill>/tests/test_helpers.js`，驗證 HTML 註解／script、模式前檢（含「還沒組裝」與 B 模式分開回報）、轉場範圍、對比、accentText、字型拒絕與 fallback 警告、PPTX 內嵌檢查與總覽圖的 Pillow 判斷。合成媒體仍需另外驗 H.264／無音軌與實際中文字形；`check_pptx_media.py` 只證明位元組有嵌進去，不代表 PowerPoint／Keynote 點播或真實 HyperFrames render 已通過。

## 參考

- references/adaptation-notes.md：來源整合範圍與本技能的相依界線。
- scripts/：安全建立靜音版本、剪出簡報片段、輸出簡報縮圖、清除會讓表格中文變方框的字型提示（fix_cjk_fonts.py）、離線核對片段與封面是否真的內嵌（check_pptx_media.py）。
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

上游範例使用固定 PptxGenJS 版本；此版本採 npm 最新版，符合 LazyPack 不釘死軟體版本的規則。複製／剪輯／縮圖腳本遇到既有目標時停止，不會先刪除或覆寫輸出。範例投影片改為可編輯的空白起始檔，不攜帶上游示範課程內容：上游附一份 13 頁的畢氏定理範例簡報，本版的 `templates/starter-deck.js` 只有封面、一個動畫頁、總結三頁空白版面（Arry 2026-11-28 確認維持）。

本版只接 CAV A 模式；`--check-only` 在 code-animation-video 的 `assemble-index` 之後、第一次 draft 之前驗證時間節點，B 模式先停止。2026-11-28 修正：原本寫成「建立初始專案後」就跑，但那時 `index.html` 只有 `#root`，影片格要等 `assemble-index` 才寫進去，舊版會把它誤報成「B 模式需先重建」。現在 `project_html.py` 分得出兩種情況：沒有任何影片格、也沒有 B 模式特徵（`timeline.js`、`<svg>`／`<canvas>`／`<audio>`、scene 元素等）時回報「還沒組裝」，`make_silent.py --check-only` 以結束碼 3 結束；真的有 B 模式特徵才以結束碼 2 停止。HTML 移除以真實節點範圍處理，保留 comments、script 與其他結構；顏色分離影片 fg 與淺底 lightText，搭配實際底色對比檢查。這些離線保護不代表已完成 HyperFrames 真實渲染、PowerPoint 點播或旁白審聽。

## 2026-11-23 補上的上游更新

- 表格中文變方框：上游發現 PptxGenJS 的字元集提示會讓只宣告 Big5 的字型在 PowerPoint 編輯畫面的表格裡顯示成方框（依上游實測，本機未在 PowerPoint 實跑）。本版在 helper 加 `save()`，並收入改寫過的 `scripts/fix_cjk_fonts.py`；和上游不同的是兩者都不覆寫既有檔案，腳本預設另存 `.fixed.pptx`，要取代原檔須明確加 `--in-place`。`jszip` 跟 PptxGenJS 一樣不釘版本。

- 3D 內容：影片格交給 code-animation-video 的 three.js 做法，本技能只在選頁時提示，不重複收錄。

## 2026-11-27 稽核後的調整

- 不逐引擎確認：上游在 SOIL 引擎一、二、三各停一次等使用者確認；本版規劃完直接製作，只在會改變教學目的或大幅增加工作量時才問。選這個較小的改動，是因為本技能的需求在第 1 步已集中問完一輪，三次停頓只會打斷流程；對照表仍列在規劃檔，使用者隨時可以回頭改。Arry 2026-11-28 確認維持。
- 內嵌檢查：本版用 PptxGenJS 最新版（上游釘舊版），而常見的 Mac 沒有 PowerPoint，無法照上游用 PowerPoint 縮圖確認影片封面。因此新增 `scripts/check_pptx_media.py`，只用標準庫讀 PPTX，以 SHA-256 核對每段片段與封面是否就是該頁影片物件用的檔案。2026-11-27 以當天 npm 最新版 PptxGenJS 實際建一份小簡報驗證：有封面時通過，沒有封面時（變成預設播放鍵圖）回報不符。Keynote 只當 macOS 的選配目視與播放檢查。
- 字型：上游要求先照 SOIL 的字型安裝步驟裝源石黑體；本版不自動下載或安裝，由使用者手動裝進使用者字型資料夾，沒裝時 helper 用實際存在的 fallback 並印出警告，交付紀錄必須寫明（Arry 2026-11-28 確認維持）。建檔工具與字型以本技能的 helper 為準，不採 soil-general-deck 的 python-pptx 與微軟正黑體預設。
- 強調色：上游舉的淺色頁深一階橘色，實測對淺底只有約 3:1，不夠當文字。本版要求 `theme.accentText` 對淺色頁與卡片底都至少 4.5:1，不足就停止；沒給時卡片標題退成內文色並印警告，不再默默換色。
- 縮圖總覽：共用 `sheet.py` 需要 Pillow，`thumbs.py` 在目前的 Python 沒有 Pillow 時改用共用的 `python-tools-python`，兩者都沒有就只輸出逐頁圖並說明原因。

## 2026-11-28 上游對照後的補充

- 影片格名稱：對照表的「影片格」寫明就是 `STORYBOARD.md` 那一格 `src` 的檔名（去掉路徑與 `.html`），與上游的定義相同；`assemble-index` 用它組成 `el-<名稱>`，`cut_clips.py` 也靠它找格。
- 下列三點和上游不同，原本只寫在 SKILL.md 的步驟裡，Arry 2026-11-28 確認維持：
  - 影片格預設依序製作，使用者明確要求才平行派工（上游有 sub-agent 就平行）。理由同 code-animation-video：平行派工每格要十幾到二十幾萬 token，動畫頁通常只有 2–4 格。
  - 第 1 步問完就開工，不另外整理需求摘要等確認（上游 motion-explainer 要先確認摘要）；需求已在第 1 步集中問過一輪。
  - 不在製作途中先請使用者試聽前兩句（上游會先試聽），發音統一在第 7 步交付時請人聽；只交 PPTX 時影片不交付，就不請人聽。

## 使用者資料保護

原始教材與原簡報僅讀取。新素材寫入工作區新資料夾；檔名衝突時另選目標。影片上傳、付費生成、外部字型服務或任何會把教材送出本機的服務，都必須依上游技能和使用者授權規則處理。
AGENT_LAZYPACK_SOIL_MOTION_DECK_REFERENCES_ADAPTATION_NOTES_MD_1D62FA8F1F

# soil-motion-deck/scripts/check_pptx_media.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/check_pptx_media.py")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/check_pptx_media.py" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_CHECK_PPTX_MEDIA_PY_56635C4F08'
"""Confirm that a PPTX really embeds every slide clip and its poster image.

Usage: python3 check_pptx_media.py <deck.pptx> <clips_dir> [--names p03 p06]

Works offline with the standard library only, so a Mac without PowerPoint can still
check what PptxGenJS wrote. The deck is read with zipfile (nothing is extracted);
each slide's video and image media are listed from its .rels part, and every
expected <name>.mp4 / <name>.png in the clips folder is compared by SHA-256 with
the video and the poster image of the same video object on the slide.

Exit codes: 0 everything embedded, 1 something missing or different, 2 cannot read input.
"""
from __future__ import annotations

import argparse
import hashlib
import posixpath
import re
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "p14": "http://schemas.microsoft.com/office/powerpoint/2010/main",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}
R_ID = f"{{{NS['r']}}}id"
R_EMBED = f"{{{NS['r']}}}embed"
R_LINK = f"{{{NS['r']}}}link"
VIDEO_TAGS = (f"{{{NS['a']}}}videoFile", f"{{{NS['p14']}}}media")
MEDIA_KINDS = ("video", "media", "image")
PAGE_NAME = re.compile(r"p(\d+)")
SLIDE_PART = re.compile(r"ppt/slides/slide(\d+)\.xml")


@dataclass
class Relation:
    kind: str
    target: str
    external: bool


@dataclass
class VideoObject:
    media: list[str]
    poster: str | None
    external: bool


def parse_xml(data: bytes) -> ElementTree.Element:
    # OOXML parts never carry a DTD; refusing one keeps entity expansion out of the stdlib parser.
    if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
        raise ElementTree.ParseError("XML 內含 DTD／實體宣告，不是正常的簡報內容")
    return ElementTree.fromstring(data)


def rels_part(part: str) -> str:
    return posixpath.join(posixpath.dirname(part), "_rels", posixpath.basename(part) + ".rels")


def read_rels(archive: zipfile.ZipFile, part: str) -> dict[str, Relation]:
    name = rels_part(part)
    if name not in archive.namelist():
        return {}
    relations = {}
    for item in parse_xml(archive.read(name)).findall("rel:Relationship", NS):
        target = item.get("Target", "")
        external = item.get("TargetMode") == "External"
        if not external:
            target = target.lstrip("/") if target.startswith("/") else posixpath.normpath(
                posixpath.join(posixpath.dirname(part), target))
        relations[item.get("Id", "")] = Relation(item.get("Type", "").rsplit("/", 1)[-1], target, external)
    return relations


def slide_parts(archive: zipfile.ZipFile) -> list[str]:
    names = set(archive.namelist())
    ordered: list[str] = []
    if "ppt/presentation.xml" in names:
        relations = read_rels(archive, "ppt/presentation.xml")
        root = parse_xml(archive.read("ppt/presentation.xml"))
        for slide in root.iterfind("p:sldIdLst/p:sldId", NS):
            relation = relations.get(slide.get(R_ID, ""))
            if relation and relation.target in names:
                ordered.append(relation.target)
    if not ordered:
        found = [name for name in names if SLIDE_PART.fullmatch(name)]
        ordered = sorted(found, key=lambda name: int(SLIDE_PART.fullmatch(name).group(1)))
    return ordered


def video_objects(archive: zipfile.ZipFile, part: str, relations: dict[str, Relation]) -> list[VideoObject]:
    objects = []
    for picture in parse_xml(archive.read(part)).iter(f"{{{NS['p']}}}pic"):
        ids = [node.get(R_LINK) or node.get(R_EMBED) for node in picture.iter() if node.tag in VIDEO_TAGS]
        linked = [relations[item] for item in ids if item in relations]
        if not linked:
            continue
        blip = picture.find("p:blipFill/a:blip", NS)
        poster = relations.get(blip.get(R_EMBED, "")) if blip is not None else None
        objects.append(VideoObject(
            media=sorted({item.target for item in linked if not item.external}),
            poster=poster.target if poster and not poster.external else None,
            external=any(item.external for item in linked),
        ))
    return objects


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pptx")
    parser.add_argument("clips", help="cut_clips.py 的輸出資料夾（含 <名稱>.mp4 與 <名稱>.png）")
    parser.add_argument("--names", nargs="+", help="只檢查這些片段名稱；預設檢查資料夾內全部 .mp4")
    args = parser.parse_args()
    deck = Path(args.pptx).expanduser().resolve()
    clips = Path(args.clips).expanduser().resolve()
    try:
        if not clips.is_dir():
            raise ValueError(f"找不到片段資料夾：{clips}")
        names = args.names or sorted(item.stem for item in clips.glob("*.mp4"))
        if not names:
            raise ValueError(f"片段資料夾裡沒有 .mp4：{clips}")
        archive = zipfile.ZipFile(deck)
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        print(f"無法讀取：{error}", file=sys.stderr)
        return 2

    failures: list[str] = []
    with archive:
        try:
            parts = slide_parts(archive)
            hashes: dict[str, str] = {}

            def digest(part: str) -> str | None:
                if part not in hashes:
                    if part not in archive.namelist():
                        return None
                    hashes[part] = hashlib.sha256(archive.read(part)).hexdigest()
                return hashes[part]

            # page number -> video objects on that slide
            videos: dict[int, list[VideoObject]] = {}
            for page, part in enumerate(parts, 1):
                relations = read_rels(archive, part)
                videos[page] = video_objects(archive, part, relations)
                media = sorted({(item.kind, item.target, item.external) for item in relations.values()
                                if item.kind in MEDIA_KINDS})
                if not media:
                    continue
                print(f"第 {page} 頁（{part}）")
                for kind, target, external in media:
                    label = "影片" if kind in ("video", "media") else "圖片"
                    detail = "外部連結，未內嵌" if external else f"sha256 {(digest(target) or '檔案不在簡報內')[:12]}"
                    print(f"  {label}（{kind}）{target}  {detail}")
        except (KeyError, ElementTree.ParseError) as error:
            print(f"簡報結構無法解析：{error}", file=sys.stderr)
            return 2

        matched: set[int] = set()
        print("-----")
        for name in names:
            movie, poster = clips / f"{name}.mp4", clips / f"{name}.png"
            if not movie.is_file():
                failures.append(f"{name}：片段資料夾沒有 {movie.name}")
                continue
            movie_hash = hashlib.sha256(movie.read_bytes()).hexdigest()
            poster_hash = hashlib.sha256(poster.read_bytes()).hexdigest() if poster.is_file() else None
            hits = [(page, item) for page, items in videos.items() for item in items
                    if any(digest(part) == movie_hash for part in item.media)]
            if not hits:
                failures.append(f"{name}：簡報裡沒有和 {movie.name} 相同的影片（未內嵌，或內嵌的是舊版片段）")
                continue
            for page, item in hits:
                matched.add(id(item))
                problems = []
                if poster_hash is None:
                    problems.append(f"片段資料夾沒有 {poster.name}")
                elif item.poster is None or digest(item.poster) != poster_hash:
                    problems.append(f"封面不是 {poster.name}（可能是 PptxGenJS 預設的播放鍵圖或舊封面）")
                number = PAGE_NAME.fullmatch(name)
                if number and int(number.group(1)) != page:
                    problems.append(f"名稱頁碼是第 {int(number.group(1))} 頁，實際嵌在第 {page} 頁")
                if problems:
                    failures.extend(f"{name}：" + problem for problem in problems)
                else:
                    print(f"OK  {name}：第 {page} 頁的影片與封面都和片段資料夾一致")
        for page, items in videos.items():
            for item in items:
                if item.external:
                    failures.append(f"第 {page} 頁有外部連結的影片，沒有內嵌在簡報裡")
                elif id(item) not in matched and not args.names:
                    print(f"注意：第 {page} 頁的影片 {', '.join(item.media)} 不在片段資料夾裡")

    for failure in failures:
        print(f"NG  {failure}")
    print(f"{len(names)} 個片段，{len(failures)} 個問題")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_CHECK_PPTX_MEDIA_PY_56635C4F08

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

# soil-motion-deck/scripts/keynote_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/keynote_check.py")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/keynote_check.py" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_KEYNOTE_CHECK_PY_F48582348F'
#!/usr/bin/env python3
"""Optional macOS check of a finished deck in Keynote: open the PPTX, export every slide as a PNG, and count the
movies Keynote recognised on each slide. The PPTX is never saved over (Keynote converts it into a new document,
which is closed without saving).

  python3 keynote_check.py <deck.pptx> <output folder>

Which Keynote: macOS ships the new Keynote as "Keynote Creator Studio" (bundle id com.apple.Keynote, 15.x) and may
still have the older "Keynote" (com.apple.iWork.Keynote, 14.x), which stops on "needs the new Keynote" for these
decks. This script drives the new one and only falls back to the old one when it is the only copy.

Import warnings: Keynote opens a "警告 – <deck>" / "Warnings – <deck>" window for these decks. Measured 2026-11-27:
  - the slide text names GenSeki by its Windows-style family names ("GenSekiGothic2 TW M" / "... H", the names
    PowerPoint looks up), which Keynote lists as missing even though it then uses the installed GenSekiGothic2TW-M/-H;
  - Calibri / 新細明體 (upstream's theme fonts, used only by empty placeholders) are listed when the Microsoft Office
    fonts are not installed in ~/Library/Fonts;
  - a slide with a movie gets "the poster frame may look different".
So instead of trusting the warning, the script reads the font of every non-empty text box from Keynote and checks
that each one is installed. While the warnings window is open the document cannot be scripted; the script closes it
through System Events and says so. That needs the terminal or agent to be allowed in System Settings → Privacy &
Security → Accessibility (and Automation for Keynote); a person allows it once.

Exit status: 0 when every slide exported and every font the text uses is installed; 1 otherwise.
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

NEW, OLD = "com.apple.Keynote", "com.apple.iWork.Keynote"


def installed(bundle_id: str) -> bool:
    r = subprocess.run(["mdfind", f"kMDItemCFBundleIdentifier == '{bundle_id}'"], capture_output=True, text=True)
    return bool(r.stdout.strip())


def osa(script: str, timeout: int = 120) -> subprocess.CompletedProcess:
    return subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=timeout)


def document_ready(bundle: str) -> bool:
    r = osa(f'tell application id "{bundle}" to count of slides of front document', timeout=30)
    return r.returncode == 0 and r.stdout.strip().isdigit() and int(r.stdout.strip()) > 0


def close_warnings(bundle: str) -> bool:
    """Close Keynote's import-warnings window (localised name starts with 警告 or Warnings). True if one was closed."""
    r = osa(f'''tell application "System Events"
  tell (first process whose bundle identifier is "{bundle}")
    set closed to 0
    repeat with w in (windows whose name starts with "警告" or name starts with "Warnings")
      try
        click (first button of w whose subrole is "AXCloseButton")
        set closed to closed + 1
      end try
    end repeat
    return closed
  end tell
end tell''', timeout=30)
    return r.returncode == 0 and r.stdout.strip() not in ("", "0")


def installed_fonts(names: list[str]) -> dict[str, bool]:
    """PostScript name -> whether macOS can load it (the same lookup Keynote uses)."""
    if not names:
        return {}
    js = 'function run(a){ObjC.import("AppKit");return a.map(n=>n+"\\t"+($.NSFont.fontWithNameSize(n,12).isNil()?0:1)).join("\\n")}'
    r = subprocess.run(["osascript", "-l", "JavaScript", "-e", js, *names], capture_output=True, text=True, timeout=60)
    found = dict(line.rsplit("\t", 1) for line in r.stdout.splitlines() if "\t" in line)
    return {n: found.get(n) == "1" for n in names}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("deck", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--timeout", type=int, default=600, help="seconds to wait for Keynote (large decks convert slowly)")
    a = ap.parse_args()
    if sys.platform != "darwin":
        print("只給 macOS；其他系統用 PowerPoint 或 LibreOffice 檢查")
        return 1
    deck, out = a.deck.expanduser().resolve(), a.out.expanduser().resolve()
    if not deck.is_file():
        print(f"找不到簡報：{deck}")
        return 1
    bundle = NEW if installed(NEW) else OLD if installed(OLD) else None
    if not bundle:
        print("這台沒有 Keynote；從 App Store 裝新版 Keynote，或改用 LibreOffice 的縮圖檢查")
        return 1
    if bundle == OLD:
        print("只找到舊版 Keynote（14.x）：它可能說要用新版才打不開這份簡報，請先從 App Store 更新 Keynote")
    subprocess.run(["open", "-b", bundle, str(deck)], check=False)
    warned, deadline = False, time.time() + a.timeout
    while time.time() < deadline and not document_ready(bundle):
        if close_warnings(bundle):
            warned = True
        time.sleep(2)
    if not document_ready(bundle):
        print("Keynote 沒有把簡報開好：第一次要在「系統設定 → 隱私權與安全性」的「自動化」與「輔助使用」允許這個終端機或"
              " Agent 控制 Keynote；或 Keynote 停在要人處理的對話框（例如要用新版），在畫面上處理後重跑")
        return 1
    out.mkdir(parents=True, exist_ok=True)
    r = osa(f'''with timeout of {a.timeout} seconds
  tell application id "{bundle}"
    set d to front document
    set report to ""
    set fontsUsed to {{}}
    repeat with i from 1 to (count of slides of d)
      set report to report & i & ":" & (count of movies of slide i of d) & " "
      repeat with t in (text items of slide i of d)
        try
          if ((object text of t) as text) is not "" then
            set f to font of object text of t
            if fontsUsed does not contain f then set end of fontsUsed to f
          end if
        end try
      end repeat
    end repeat
    export d to POSIX file "{out}" as slide images with properties {{image format:PNG, skipped slides:false}}
    close d saving no
    set AppleScript's text item delimiters to "|"
    return report & linefeed & (fontsUsed as text)
  end tell
end timeout''', timeout=a.timeout + 30)
    if r.returncode:
        print("Keynote 匯出失敗：" + (r.stderr.strip() or "（沒有訊息）"))
        return 1
    warned = close_warnings(bundle) or warned   # the warnings window can outlive the closed document
    movie_line, _, font_line = r.stdout.strip().partition("\n")
    movies = {int(k): int(v) for k, v in (p.split(":") for p in movie_line.split())}
    fonts = installed_fonts([f for f in font_line.strip().split("|") if f])
    pngs = sorted(out.glob("*.png"))
    print(f"Keynote（{bundle}）匯出 {len(pngs)} 頁到 {out}")
    if warned:
        print("  Keynote 開檔時跳出匯入警告，已關掉；警告會把源石黑體列成遺失（簡報用 PowerPoint 認的字型名，Keynote 實際仍用已安裝的"
              "源石黑體），沒裝 Office 字型時也會列 Calibri／新細明體，有影片的頁會提示封面可能不同。實際用的字型看下一行")
    missing = [f for f, ok_font in fonts.items() if not ok_font]
    print("  文字實際用的字型：" + ("、".join(f"{f}（{'已安裝' if ok_font else '沒裝'}）" for f, ok_font in fonts.items()) or "（讀不到）"))
    for i, n in sorted(movies.items()):
        print(f"  第 {i} 頁：{n} 個影片")
    ok = len(pngs) == len(movies) and not missing
    if len(pngs) != len(movies):
        print("匯出的頁數和簡報頁數不同")
    if missing:
        print("有文字用到這台沒裝的字型，Keynote 會用替代字型顯示：" + "、".join(missing))
    print("看匯出的圖：動畫頁要看得到封面（不是黑框或播放鍵預設圖）；實際點播仍要人在 Keynote 裡播一次")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_KEYNOTE_CHECK_PY_F48582348F

# soil-motion-deck/scripts/make_silent.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/make_silent.py")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/make_silent.py" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_MAKE_SILENT_PY_4AFAA82B95'
"""Build a separate silent copy of a rendered HyperFrames project for slide clips.

Usage: python3 make_silent.py --project PATH [--out PATH]
       python3 make_silent.py --project PATH --check-only
The source project is read only. Existing output folders are never replaced.
--check-only runs after code-animation-video's assemble-index (frames reach index.html only then)
and before the first draft. Exit codes: 0 ready (A mode), 3 not assembled yet (assemble first,
then check again), 2 B mode or broken timing data.
Adapted from mathruffian-dot/soil-motion-deck (MIT).
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from project_html import NotAssembledError, a_scenes, silent_markup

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
    parser.add_argument("--check-only", action="store_true", help="assemble-index 之後、第一次 draft 之前只驗證 A 模式時間資料，不寫入")
    args = parser.parse_args()
    source = Path(args.project).expanduser()
    destination = Path(args.out).expanduser() if args.out else source.with_name(source.name + "-silent")
    try:
        if args.check_only:
            scenes = a_scenes((source / "index.html").read_text(encoding="utf-8"))
            print(f"RESULT mode=A scenes={len(scenes)} ready=yes")
            return 0
        audio_count, caption_count = build_twin(source, destination)
    except NotAssembledError as error:
        print("RESULT mode=unassembled ready=no")
        print(error, file=sys.stderr)
        frames = sorted((source / "compositions" / "frames").glob("*.html"))
        if frames:
            print(f"專案裡已有 {len(frames)} 個影片格檔案（compositions/frames/），只是還沒接進 index.html。", file=sys.stderr)
        return 3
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
FRAMES_PREFIX = "compositions/frames/"


class NotAssembledError(ValueError):
    """index.html has no frame scene yet and nothing that marks a single-file (B mode) film."""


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
            if tag == "div" and attributes.get("data-composition-src", "").replace("\\", "/").startswith(FRAMES_PREFIX):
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


def b_mode_markers(parsed: CompositionHTML) -> list[str]:
    """Traits of a CAV B-mode film (one index.html that draws everything itself).

    An A project before assemble-index has none of these: hyperframes init leaves only #root
    (plus a placeholder title clip), and the frames reach index.html only when assemble-index runs.
    """
    markers = []
    for tag, attrs in parsed.preserved:
        attributes = dict(attrs)
        identifier = attributes.get("id") or ""
        classes = (attributes.get("class") or "").split()
        source = (attributes.get("src") or "").replace("\\", "/")
        composition = (attributes.get("data-composition-src") or "").replace("\\", "/")
        if tag == "script" and source.rsplit("/", 1)[-1] == "timeline.js":
            markers.append("timeline.js")
        elif tag in ("svg", "canvas", "video"):
            markers.append(f"<{tag}>")
        elif composition and not composition.startswith(FRAMES_PREFIX):
            markers.append(f"data-composition-src={composition}")
        elif identifier.startswith("scene") or "scene" in classes:
            markers.append(f"#{identifier}" if identifier else ".scene")
    if any(tag == "audio" for _, _, tag in parsed.removals):
        markers.append("<audio>")
    return list(dict.fromkeys(markers))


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
        markers = b_mode_markers(parsed)
        if markers:
            raise ValueError(
                "目前只支援 CAV A 模式（compositions/frames 外掛影片格）；這份 index.html 是 B 模式單一主檔"
                f"（看到 {'、'.join(markers[:4])}），需先重建為 A，請在製作／渲染前確認"
            )
        raise NotAssembledError(
            "index.html 還沒有任何 compositions/frames/ 影片格，也沒有 B 模式單一主檔的特徵：看起來是還沒組裝。"
            "先照 code-animation-video 跑完 captions.mjs build → assemble-index.mjs，再重跑 --check-only；這不代表模式選錯。"
        )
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
import importlib.util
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


def sheet_python() -> str | None:
    """sheet.py needs Pillow; use this interpreter if it has it, else the shared python-tools one."""
    if importlib.util.find_spec("PIL") is not None:
        return sys.executable
    return shutil.which("python-tools-python")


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
        interpreter = sheet_python()
        if sheet_script and not interpreter:
            print("總覽圖需要 Pillow：改用 python-tools-python 執行本腳本（或先 source 共用 python-tools 載入檔）；"
                  "逐頁圖片已輸出，可直接檢視。")
        elif sheet_script:
            labels = ",".join(str(i) for i in range(1, len(slides) + 1))
            subprocess.run([interpreter, str(sheet_script), "--images", *slides,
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
  if (theme.accentText) {
    // An explicit darker accent must really read on the light pages; never swap it silently.
    colors.accentText = normalizedColor(theme.accentText);
    for (const background of [colors.light, colors.panel]) {
      if (contrastRatio(colors.accentText, background) < 4.5) throw new Error("accentText 在淺色頁對比不足 4.5:1：" + colors.accentText + " / " + background);
    }
  } else {
    colors.accentText = readableText(colors.accent, colors.panel, colors.text);
    if (colors.accentText !== colors.accent) {
      console.warn("ACCENT " + colors.accent + " 在淺色卡片對比不足 4.5:1，卡片標題改用內文色；要保留同色系，請在 theme.accentText 傳深一階的同色");
    }
  }
  const fonts = resolveFonts(options);
  const genseki = /^GenSekiGothic2 TW /i.test(fonts.heading) && /^GenSekiGothic2 TW /i.test(fonts.body);
  console.log("FONT heading=" + fonts.heading + " body=" + fonts.body + " verified=installed-family genseki=" + (genseki ? "yes" : "no"));
  if (!genseki) console.warn("FONT fallback：未使用源石黑體，簡報字型和影片（源石 B）不同；交付時要註明實際字型");
  // 主題字型照上游維持 PptxGenJS 預設（英文 Calibri、繁中新細明體，作者 2026-11-27 決定）：投影片文字一律指定上面的字型，
  // 只有講者備註這類沒指定字型的文字用主題字型。沒裝 Office 的 Mac，Keynote 開檔會提示缺這兩個字型，屬正常。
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
  // accentText：淺色頁用的深一階同色（A84300 在 F7F5F0／ECE7DC 上 ≥4.5:1）；換主題時一起換。
  theme: { bg: "121212", light: "F7F5F0", lightText: "1F1F1F", fg: "F2F0EA", accent: "FF7A1A", accentText: "A84300" },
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
deck.addAnimation(animationSlide, "p02");   // 片段名稱的頁碼＝實際頁碼（這是第 2 頁）；check_pptx_media.py 會核對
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

# soil-motion-deck/tests/test_check_pptx_media.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/tests/test_check_pptx_media.py")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/tests/test_check_pptx_media.py" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_TESTS_TEST_CHECK_PPTX_MEDIA_PY_3EE687AA12'
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_pptx_media.py"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PRESENTATION = ('<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
                f'xmlns:r="{REL}"><p:sldIdLst><p:sldId id="256" r:id="rId2"/><p:sldId id="257" r:id="rId3"/>'
                '</p:sldIdLst></p:presentation>')
PRESENTATION_RELS = ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                     f'<Relationship Id="rId2" Type="{REL}/slide" Target="slides/slide1.xml"/>'
                     f'<Relationship Id="rId3" Type="{REL}/slide" Target="slides/slide2.xml"/></Relationships>')
EMPTY_SLIDE = '<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"/>'
# Same shape PptxGenJS writes for a local video: videoFile link + p14:media embed + poster blip.
VIDEO_SLIDE = ('<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
               'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
               f'xmlns:r="{REL}"><p:cSld><p:spTree><p:pic><p:nvPicPr><p:cNvPr id="4" name="Media 1"/>'
               '<p:cNvPicPr/><p:nvPr><a:videoFile r:link="rId2"/><p:extLst><p:ext uri="{DAA4B4D4}">'
               '<p14:media xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" r:embed="rId3"/>'
               '</p:ext></p:extLst></p:nvPr></p:nvPicPr><p:blipFill><a:blip r:embed="rId4"/></p:blipFill>'
               '</p:pic></p:spTree></p:cSld></p:sld>')
VIDEO_RELS = ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
              f'<Relationship Id="rId1" Type="{REL}/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
              f'<Relationship Id="rId2" Type="{REL}/video" Target="../media/media-2-1.mp4"/>'
              '<Relationship Id="rId3" Type="http://schemas.microsoft.com/office/2007/relationships/media" '
              'Target="../media/media-2-1.mp4"/>'
              f'<Relationship Id="rId4" Type="{REL}/image" Target="../media/image-2-3.png"/></Relationships>')
MOVIE, POSTER = b"fake mp4 bytes", b"fake png poster"


def make_case(folder, movie=MOVIE, poster=POSTER, clip_name="p02", clip_poster=True):
    folder = Path(folder)
    deck = folder / "deck.pptx"
    with zipfile.ZipFile(deck, "w") as archive:
        archive.writestr("ppt/presentation.xml", PRESENTATION)
        archive.writestr("ppt/_rels/presentation.xml.rels", PRESENTATION_RELS)
        archive.writestr("ppt/slides/slide1.xml", EMPTY_SLIDE)
        archive.writestr("ppt/slides/slide2.xml", VIDEO_SLIDE)
        archive.writestr("ppt/slides/_rels/slide2.xml.rels", VIDEO_RELS)
        archive.writestr("ppt/media/media-2-1.mp4", movie)
        archive.writestr("ppt/media/image-2-3.png", poster)
    clips = folder / "media"
    clips.mkdir()
    (clips / f"{clip_name}.mp4").write_bytes(MOVIE)
    if clip_poster:
        (clips / f"{clip_name}.png").write_bytes(POSTER)
    return deck, clips


def run(*args):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True, text=True)


class CheckPptxMediaTests(unittest.TestCase):
    def test_matching_clip_and_poster_pass(self):
        with tempfile.TemporaryDirectory() as d:
            result = run(*make_case(d))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("OK  p02", result.stdout)
            self.assertIn("ppt/media/image-2-3.png", result.stdout)

    def test_wrong_poster_fails(self):
        with tempfile.TemporaryDirectory() as d:
            result = run(*make_case(d, poster=b"default play button"))
            self.assertEqual(result.returncode, 1)
            self.assertIn("封面不是 p02.png", result.stdout)

    def test_stale_or_missing_clip_fails(self):
        with tempfile.TemporaryDirectory() as d:
            result = run(*make_case(d, movie=b"older render"))
            self.assertEqual(result.returncode, 1)
            self.assertIn("沒有和 p02.mp4 相同的影片", result.stdout)

    def test_page_number_mismatch_fails(self):
        with tempfile.TemporaryDirectory() as d:
            result = run(*make_case(d, clip_name="p03"))
            self.assertEqual(result.returncode, 1)
            self.assertIn("實際嵌在第 2 頁", result.stdout)

    def test_missing_poster_in_clips_fails(self):
        with tempfile.TemporaryDirectory() as d:
            result = run(*make_case(d, clip_poster=False))
            self.assertEqual(result.returncode, 1)
            self.assertIn("沒有 p02.png", result.stdout)

    def test_unreadable_input_exits_2(self):
        with tempfile.TemporaryDirectory() as d:
            _, clips = make_case(d)
            broken = Path(d) / "broken.pptx"
            broken.write_text("not a zip")
            self.assertEqual(run(broken, clips).returncode, 2)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_SOIL_MOTION_DECK_TESTS_TEST_CHECK_PPTX_MEDIA_PY_3EE687AA12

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
const warnings = [];
const originalWarn = console.warn;
console.warn = (message) => warnings.push(String(message));
const pptx = { ShapeType: { rect: "rect", roundRect: "roundRect" }, addSlide: () => ({ addText: (text, settings) => textCalls.push({ text, settings }), addShape: () => {} }) };
const deck = createMotionDeck(pptx, { theme: { bg: "#121212", fg: "#F2F0EA", accent: "#FF7A1A" } });
assert.equal(deck.colors.accentText, "1F1F1F");
assert.ok(warnings.some((line) => line.startsWith("ACCENT FF7A1A")), "low-contrast accent should warn");
assert.ok(warnings.some((line) => line.startsWith("FONT fallback")), "non-GenSeki font should warn");
const darker = createMotionDeck(pptx, { theme: { accent: "FF7A1A", accentText: "#A84300" } });
assert.equal(darker.colors.accentText, "A84300");
assert.throws(() => createMotionDeck(pptx, { theme: { accentText: "E8601A" } }), /accentText/);
console.warn = originalWarn;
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
console.log("PASS font-hint stripping; theme semantic colors, contrast, accentText check, verified CJK fallback warning and missing-font rejection");
AGENT_LAZYPACK_SOIL_MOTION_DECK_TESTS_TEST_HELPERS_JS_1066C9425A

# soil-motion-deck/tests/test_html_and_clips.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/tests/test_html_and_clips.py")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/tests/test_html_and_clips.py" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_TESTS_TEST_HTML_AND_CLIPS_PY_B37B2577FA'
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
CAV_STARTER = Path(__file__).resolve().parents[2] / "code-animation-video" / "assets" / "starter" / "index.html"
sys.path.insert(0, str(SCRIPTS))
from cut_clips import isolated_span
from make_silent import build_twin
from project_html import NotAssembledError, a_scenes, silent_markup
from thumbs import render_environment, sheet_python

# A fresh A project before assemble-index: only the root composition.
ROOT_ONLY = '<!doctype html><html><body><div id="root" data-composition-id="main" data-start="0" data-duration="10" data-width="1920" data-height="1080"></div></body></html>'
# What `hyperframes init --example=blank` leaves: the root, one placeholder title clip and an inline timeline script.
INIT_BLANK = '''<!doctype html><html><head><script src="assets/lib/gsap.min.js"></script></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="10" data-width="1920" data-height="1080">
<h1 id="title" class="clip" data-start="0" data-duration="10" data-track-index="0">Title</h1></div>
<script>const tl = gsap.timeline({ paused: true }); window.__timelines["main"] = tl;</script></body></html>'''
# A CAV B-mode film: everything drawn inside one index.html, captions from timeline.js, its own track.
B_FILM = '''<!doctype html><html><head><script src="timeline.js"></script></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="12"><div id="camera"><div class="scene" id="scene-book"><svg viewBox="0 0 10 10"></svg></div></div>
<canvas id="dust"></canvas><audio id="track" src="audio/track.wav" data-start="0" data-duration="12"></audio></div></body></html>'''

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
        # A commented-out frame is not a scene, so the page counts as "not assembled yet", never as A.
        with self.assertRaisesRegex(NotAssembledError, "還沒組裝"):
            a_scenes('<!-- <div id="el-fake" data-composition-src="compositions/frames/fake.html" data-start="0" data-duration="5"></div> -->')

    def test_root_only_page_is_not_assembled_rather_than_b_mode(self):
        for page in [ROOT_ONLY, INIT_BLANK]:
            with self.subTest(page=page[:40]):
                with self.assertRaises(NotAssembledError) as caught:
                    a_scenes(page)
                message = str(caught.exception)
                self.assertIn("assemble-index", message)
                self.assertIn("不代表模式選錯", message)
                self.assertNotIn("需先重建為 A", message)

    def test_single_file_film_is_reported_as_b_mode(self):
        with self.assertRaises(ValueError) as caught:
            a_scenes(B_FILM)
        self.assertNotIsInstance(caught.exception, NotAssembledError)
        self.assertIn("B 模式", str(caught.exception))
        self.assertIn("timeline.js", str(caught.exception))

    @unittest.skipUnless(CAV_STARTER.is_file(), "code-animation-video is not installed next to this skill")
    def test_code_animation_video_b_starter_is_b_mode(self):
        with self.assertRaises(ValueError) as caught:
            a_scenes(CAV_STARTER.read_text(encoding="utf-8"))
        self.assertNotIsInstance(caught.exception, NotAssembledError)
        self.assertIn("B 模式", str(caught.exception))

    def test_check_only_tells_unassembled_apart_from_b_mode(self):
        with tempfile.TemporaryDirectory() as temporary:
            cases = {"unassembled": ROOT_ONLY, "assembled": PROJECT, "b-mode": B_FILM}
            results = {}
            for name, page in cases.items():
                project = Path(temporary) / name
                (project / "compositions" / "frames").mkdir(parents=True)
                (project / "index.html").write_text(page, encoding="utf-8")
                for frame in ("01-hook.html", "02-concept.html"):
                    (project / "compositions" / "frames" / frame).write_text("<template></template>", encoding="utf-8")
                results[name] = subprocess.run(
                    [sys.executable, str(SCRIPTS / "make_silent.py"), "--project", str(project), "--check-only"],
                    capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
                )
                self.assertFalse((Path(temporary) / f"{name}-silent").exists())
            unassembled = results["unassembled"]
            self.assertEqual(unassembled.returncode, 3)
            self.assertIn("RESULT mode=unassembled ready=no", unassembled.stdout)
            self.assertIn("assemble-index", unassembled.stderr)
            self.assertIn("已有 2 個影片格檔案", unassembled.stderr)
            self.assertEqual(results["assembled"].returncode, 0)
            self.assertIn("RESULT mode=A scenes=2 ready=yes", results["assembled"].stdout)
            self.assertEqual(results["b-mode"].returncode, 2)
            self.assertIn("B 模式", results["b-mode"].stderr)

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

    def test_contact_sheet_interpreter_needs_pillow(self):
        with patch("thumbs.importlib.util.find_spec", return_value=object()):
            self.assertEqual(sheet_python(), sys.executable)
        with patch("thumbs.importlib.util.find_spec", return_value=None), patch("thumbs.shutil.which", return_value="/shared/python-tools-python"):
            self.assertEqual(sheet_python(), "/shared/python-tools-python")
        with patch("thumbs.importlib.util.find_spec", return_value=None), patch("thumbs.shutil.which", return_value=None):
            self.assertIsNone(sheet_python())


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_SOIL_MOTION_DECK_TESTS_TEST_HTML_AND_CLIPS_PY_B37B2577FA

test -f "{{SYNC_ROOT}}/skills/soil-motion-deck/SKILL.md" && echo "soil-motion-deck installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
