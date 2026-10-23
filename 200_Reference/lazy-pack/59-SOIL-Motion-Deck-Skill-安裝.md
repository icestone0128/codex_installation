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
- 每個輸出簡報資料夾以 npm 安裝 PptxGenJS 最新版。
- Windows 可用 PowerPoint 輸出逐頁預覽；macOS／Linux 需 LibreOffice 與 Poppler。
- 字型由 soil-general-deck 指引安裝；Item 59 不散布字型檔。

Item 34 可準備 Python 工具與 FFmpeg；Item 26 的安裝流程提供 HyperFrames 與 Node 環境。若平台尚未具備必要工具，依各 Item 的安裝說明處理。

## 安裝方式

1. 依 README 的設定表填好共享主版本路徑 {{SYNC_ROOT}}。
2. 先安裝或確認 Items 21、26、37、51。
3. 複製文末「內建 Skill 完整安裝內容」中的整段腳本執行。它只會寫入 {{SYNC_ROOT}}/skills/soil-motion-deck，不會安裝 runtime 或修改既有作品。
4. 開啟新工作階段，確認三個 Agent 都能辨識 soil-motion-deck。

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
the bundled example lesson, and routes narration through the shared voice-reply skill.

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
  version: 0.1.0
  last-updated: 2026-10-23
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

執行環境需有 Node.js 22 以上、FFmpeg、Python 3.10 以上。簡報資料夾會用 npm 安裝 PptxGenJS 最新版。投影片縮圖可用 Windows PowerPoint；其他平台需 LibreOffice 與 Poppler。源石黑體依 soil-general-deck 的 F-0 安裝，不把字型檔複製進技能或作品。

## 共用流程

### 1. 確認需求並選定工作區

如果必要資訊還缺，集中問一輪：科目或主題、學生年級／背景、課程時間、教材來源、成品要 PPTX／MP4／兩者，以及旁白聲音。已有答案就沿用，不重問。成品預設放在專案的 100_Todo/projects/<主題>-soil-motion-deck/；路徑已存在時，改用新的唯一資料夾，不能覆寫。使用者提供的原始檔保持原樣。

旁白性別未知時，合成前詢問男聲或女聲。文字涉及機密或個資時只使用 voice-reply 的本機 say 路線；其他情況也一律使用共用 voice-reply 入口，不直接呼叫其他 TTS provider。

### 2. 評估影片工具

讀取並依 video-tool-evaluation 評估共享 catalog 的所有 route，在工作區建立 TOOL_EVALUATION.md。先檢查工具可用性，不因評估自動安裝、下載、付費、上傳、渲染或發布。依 code-animation-video 的入口選定動畫路線，使用專案內的 validator 驗證評估表；通過後才修改素材、下載或渲染。

### 3. 先規劃 SOIL 教學，再標註動畫頁

讀取 soil-general-deck/SKILL.md 及它指定的必要 references，完成 SOIL 引擎一至三：核心概念、學習脈絡、頁面角色。依內容選出動畫頁；通常 2–4 頁，每頁約 15–25 秒。動畫只用在變化本身有助於理解的內容，例如推導、累加、迷思翻轉或空間關係。定義、表格、練習和總結通常用靜態版面。

每個動畫頁記下三項：簡報頁碼、唯一要說清楚的重點、對應影片格名稱。用 p 加兩位數做剪輯名稱（例如 p03），影片格名稱使用英數字與連字號。列一份簡報頁碼到影片格的對照表，確保數字、用詞、顏色一致。規劃完成後，直接依需求製作；只有會改變教學目的或大幅增加工作量的選擇才先問使用者。

### 4. 依 code-animation-video 製作影片

依 code-animation-video 的共用流程建立影片專案、逐格分鏡、畫面、旁白、字幕與三色主題，並完成其指定的審查與輸出。動畫頁的畫面即使靜音也要讀得懂：把關鍵數字、標籤和結論放在畫面上；最後停在完整結論畫面至少一秒；重要圖文避開字幕區。三個 Agent 預設依序製作各格；只有使用者明確要求平行工作才委派。

每個動畫片段的內容應能獨立播放；影片剪接前後的轉場不要落進片段。影片、旁白或分鏡變更後，重做靜音版本、片段與簡報，避免兩份成品時間或內容不同。

### 5. 從影片產生簡報用片段

先在影片完成後建立靜音孿生專案，再渲染無旁白、無字幕版本。範例指令如下，將路徑換成實際值：

```bash\npython <skill>/scripts/make_silent.py --project <影片專案>\ncd <靜音專案> && npx hyperframes render --quality high --output renders/silent.mp4\npython <skill>/scripts/cut_clips.py --project <影片專案> --video <靜音專案>/renders/silent.mp4 --map p03=02-concept p06=04-proof --out <工作區>/deck/media\n```

剪片腳本依影片時間資料避開相鄰場景的重疊區，輸出無音軌 H.264 MP4 與 PNG 封面；封面預設取片段結尾的定格。依每段實際秒數補上講者備註。腳本會拒絕覆寫既有目的地；需要重做時另選新路徑，或由使用者自行整理其檔案。

### 6. 建立可編輯 PPTX

複製 templates/package.json、templates/deck_helpers.js 和 templates/starter-deck.js 到簡報資料夾，先檢查目標檔名尚不存在，再以 npm install 安裝依賴。從 starter-deck.js 開始，依 soil-general-deck 的規劃完成簡報。寬螢幕比例固定為 16:9；動畫放在深色播放框，旁邊保留靜態重點，確保不播放時也能理解。影片片段與封面由 helper 以 PPTX 媒體物件嵌入。

投影片維持可編輯文字與圖形。使用主題指定的字型和色彩；預設沿用影片三色，SOIL 淺色內容頁再配合使用。不要把影片中的字幕或旁白音軌塞入簡報播放片段。已有簡報需重建時，先讀原簡報並轉寫內容到新檔；明確說明交付的是新檔，原檔未更動。

### 7. 審查與交付

用 scripts/thumbs.py 輸出每頁縮圖與總覽，並目視檢查：動畫封面停在結論、播放框與文字沒有重疊、頁面只有一個主重點、簡報與影片資訊一致、講者備註含片段秒數和提問提示。依 code-animation-video 完成影片審查。若 Agent 無法目視縮圖，需在交付紀錄中明說並提供總覽圖路徑。

交付 PPTX、MP4、工作原始檔的絕對路徑，列出動畫頁碼和秒數；提醒播放電腦需安裝源石黑體。旁白需由使用者聽一次確認發音。Google Slides 匯入可能不保留內嵌影片，若使用者選擇該平台，另提供媒體檔讓其上傳並插入。

## 三 Agent adapter

- 共用步驟：三個 Agent 使用同一份 SOIL 規劃、影片格對照表、腳本、PPTX 模板、工作區規則與交付檢查表。
- Codex adapter：終端機執行 Python、Node 與 FFmpeg；用可用的內建影像能力目視縮圖。
- Claude adapter：用 Bash 執行相同腳本；使用可用的圖片檢視能力檢查縮圖。
- AntiGravity adapter：用終端機執行相同腳本；使用可用的圖片或瀏覽器能力檢查縮圖。
- Fallback：某 Agent 沒有對等原生功能時，優先使用共用 CLI 與腳本，再用該 Agent 的 MCP／plugin；仍不可用時記錄需要使用者完成的手動步驟。
- 驗證：三條路徑都交付同一組 PPTX、MP4、來源檔與檢查結果；不得因 Agent 不同而略過影片工具評估、語音路由或防覆寫檢查。

## 參考

- references/adaptation-notes.md：來源整合範圍與本技能的相依界線。
- scripts/：安全建立靜音版本、剪出簡報片段、輸出簡報縮圖。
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

PptxGenJS 由簡報專案自己的 package.json 安裝。源石黑體依 SOIL 安裝指引處理，不隨技能包散布字型檔。LibreOffice、Poppler、FFmpeg、Node.js 與 Python 是執行環境條件。

## 與上游流程的差異

上游面向特定 Agent 的技能資料夾；此版本使用 codex_symlink 的三 Agent 共用主版本，並明列 Codex、Claude、AntiGravity adapters。上游把 Edge-TTS 列為常見直接依賴；此版本所有配音都走共用 voice-reply，不在技能內直接呼叫 provider。

上游範例使用固定 PptxGenJS 版本；此版本採 npm 最新版，符合 LazyPack 不釘死軟體版本的規則。複製／剪輯／縮圖腳本遇到既有目標時停止，不會先刪除或覆寫輸出。範例投影片改為可編輯的空白起始檔，不攜帶上游示範課程內容。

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

FRAME_TAG = re.compile(r"<div\b[^>]*>")
OUTPUT_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")


def read_scenes(html: str) -> list[tuple[str, float, float]]:
    result = []
    for tag in FRAME_TAG.findall(html):
        frame = re.search(r'\bid="el-([^"]+)"', tag)
        source = re.search(r'\bdata-composition-src="([^"]+)"', tag)
        start = re.search(r'\bdata-start="([\d.]+)"', tag)
        duration = re.search(r'\bdata-duration="([\d.]+)"', tag)
        if frame and source and start and duration and "/frames/" in source.group(1):
            begins = float(start.group(1))
            result.append((frame.group(1), begins, begins + float(duration.group(1))))
    return sorted(result, key=lambda scene: scene[1])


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
        output.mkdir(parents=True, exist_ok=True)
        known = {frame for frame, _, _ in scenes}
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

# soil-motion-deck/scripts/make_silent.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/make_silent.py")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/make_silent.py" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_MAKE_SILENT_PY_4AFAA82B95'
"""Build a separate silent copy of a rendered HyperFrames project for slide clips.

Usage: python make_silent.py --project PATH [--out PATH]
The source project is read only. Existing output folders are never replaced.
Adapted from mathruffian-dot/soil-motion-deck (MIT).
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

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

    shutil.copytree(source, destination, ignore=shutil.ignore_patterns(*IGNORED_DIRS))
    index_path = destination / "index.html"
    page = index_path.read_text(encoding="utf-8")
    page, audio_count = re.subn(r"\s*<audio\b.*?</audio>", "", page, flags=re.S)
    page, caption_count = re.subn(
        r'\s*(?:<!-- captions -->\s*)?<div\b[^>]*\bid="el-captions".*?</div>',
        "", page, flags=re.S)
    index_path.write_text(page, encoding="utf-8")
    return audio_count, caption_count


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, help="已完成的動畫影片專案")
    parser.add_argument("--out", help="新靜音專案資料夾；預設在原專案旁加上 -silent")
    args = parser.parse_args()
    source = Path(args.project).expanduser()
    destination = Path(args.out).expanduser() if args.out else source.with_name(source.name + "-silent")
    try:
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


def export_with_libreoffice(pptx: Path, output: Path, width: int) -> None:
    soffice = libreoffice_binary()
    if not soffice or not shutil.which("pdftoppm"):
        raise RuntimeError("需安裝 LibreOffice 與 Poppler，或在 Windows 使用 PowerPoint")
    subprocess.run([soffice, "--headless", "--convert-to", "pdf",
                    "--outdir", str(output), str(pptx)], check=True)
    pdf = output / f"{pptx.stem}.pdf"
    subprocess.run(["pdftoppm", "-png", "-scale-to-x", str(width), "-scale-to-y", "-1",
                    str(pdf), str(output / "slide")], check=True)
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

function createMotionDeck(pptx, options = {}) {
  const theme = options.theme || {};
  const colors = {
    dark: theme.bg || "121212",
    light: theme.light || "F7F5F0",
    text: theme.fg || "1F1F1F",
    onDark: theme.onDark || "F2F0EA",
    accent: theme.accent || "FF7A1A",
    panel: theme.panel || "ECE7DC",
    muted: theme.muted || "5A5A5A",
  };
  const fonts = {
    heading: options.headingFont || "GenSekiGothic2 TW H",
    body: options.bodyFont || "GenSekiGothic2 TW M",
  };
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
        color: dark ? colors.dark : "FFFFFF",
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
      fontFace: fonts.body, fontSize: 13, color: colors.muted,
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
      fontFace: fonts.heading, fontSize: 22, bold: true, color: accent,
    });
    slide.addText(body, {
      x: x + 0.22, y: y + 0.78, w: width - 0.44, h: height - 0.9,
      fontFace: fonts.body, fontSize: 17, color: colors.text, valign: "top",
    });
  }

  return { colors, fonts, addTitle, addPage, addAnimation, addCard };
}

module.exports = { createMotionDeck };
AGENT_LAZYPACK_SOIL_MOTION_DECK_TEMPLATES_DECK_HELPERS_JS_E2009233AA

# soil-motion-deck/templates/package.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/templates/package.json")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/templates/package.json" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_TEMPLATES_PACKAGE_JSON_BA5D43A7B0'
{
  "name": "soil-motion-deck",
  "private": true,
  "type": "commonjs",
  "dependencies": {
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
  theme: { bg: "121212", light: "F7F5F0", fg: "1F1F1F", onDark: "F2F0EA", accent: "FF7A1A" },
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

pptx.writeFile({ fileName: output }).then(() => console.log("已輸出：" + output));
AGENT_LAZYPACK_SOIL_MOTION_DECK_TEMPLATES_STARTER_DECK_JS_4C5C0E207D

test -f "{{SYNC_ROOT}}/skills/soil-motion-deck/SKILL.md" && echo "soil-motion-deck installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
