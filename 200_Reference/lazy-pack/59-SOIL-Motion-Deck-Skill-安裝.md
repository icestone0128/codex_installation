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

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- soil-motion-deck ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "soil-motion-deck：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "soil-motion-deck：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/soil-motion-deck"
lazypack_backup=""
lazypack_shipped='LICENSE
NOTICE.md
SKILL.md
agents/openai.yaml
references/adaptation-notes.md
scripts/check_pptx_media.py
scripts/cut_clips.py
scripts/export_thumbs.ps1
scripts/fix_cjk_fonts.py
scripts/keynote_check.py
scripts/make_silent.py
scripts/project_html.py
scripts/thumbs.py
templates/deck_helpers.js
templates/package.json
templates/starter-deck.js
tests/test_check_pptx_media.py
tests/test_fix_cjk_fonts.py
tests/test_helpers.js
tests/test_html_and_clips.py
tests/test_keynote_check.py'
if [ -d "$lazypack_skill_dir" ]; then
  lazypack_real="$(cd -P "$lazypack_skill_dir" && pwd -P)"
  lazypack_links="$(printf '%s\n' "$lazypack_shipped" | while IFS= read -r lazypack_rel; do
    lazypack_walk="$lazypack_skill_dir"
    lazypack_left="$lazypack_rel"
    while [ -n "$lazypack_left" ]; do
      lazypack_walk="$lazypack_walk/${lazypack_left%%/*}"
      case "$lazypack_left" in (*/*) lazypack_left="${lazypack_left#*/}" ;; (*) lazypack_left="" ;; esac
      [ -L "$lazypack_walk" ] || continue
      lazypack_at="$lazypack_walk"
      lazypack_hops=0
      while [ -L "$lazypack_at" ] && [ "$lazypack_hops" -lt 40 ]; do
        lazypack_next="$(readlink "$lazypack_at" || true)"
        case "$lazypack_next" in (/*) lazypack_at="$lazypack_next" ;; (*) lazypack_at="$(dirname "$lazypack_at")/$lazypack_next" ;; esac
        lazypack_hops=$((lazypack_hops + 1))
      done
      lazypack_to=""
      if [ -L "$lazypack_at" ]; then
        lazypack_to=""
      elif [ -d "$lazypack_at" ]; then
        lazypack_to="$(cd -P "$lazypack_at" 2>/dev/null && pwd -P || true)"
      else
        lazypack_to="$(cd -P "$(dirname "$lazypack_at")" 2>/dev/null && printf '%s/%s' "$(pwd -P)" "$(basename "$lazypack_at")" || true)"
      fi
      case "$lazypack_to/" in
        ("$lazypack_real"/*)
          case "/${lazypack_to#"$lazypack_real"/}/" in (*/.venv/*|*/node_modules/*|*/.git/*|*/__pycache__/*|*/.pytest_cache/*) ;; (*) continue ;; esac ;;
      esac
      printf '  %s -> %s\n' "${lazypack_walk#"$lazypack_skill_dir"/}" "$(readlink "$lazypack_walk" || true)"
      break
    done
  done | LC_ALL=C sort -u)"
  if [ -n "$lazypack_links" ]; then
    printf '%s\n' "soil-motion-deck：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/soil-motion-deck.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "soil-motion-deck：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/soil-motion-deck.bak.$(date +%Y%m%d-%H%M%S)"
    while [ -e "$lazypack_backup" ] || [ -e "$lazypack_backup.incomplete" ]; do lazypack_backup="$lazypack_backup-1"; done
    if ! mkdir -p "$lazypack_backup" || ! (
      set -o pipefail
      (cd "$lazypack_skill_dir" && find . \( -name .venv -o -name node_modules -o -name .git -o -name __pycache__ -o -name .pytest_cache \) -prune -o -print0) | {
        lazypack_bad=0
        while IFS= read -r -d '' lazypack_file; do
          if [ -L "$lazypack_skill_dir/$lazypack_file" ]; then
            ln -s "$(readlink "$lazypack_skill_dir/$lazypack_file")" "$lazypack_backup/$lazypack_file" || lazypack_bad=1
          elif [ -d "$lazypack_skill_dir/$lazypack_file" ]; then
            mkdir -p "$lazypack_backup/$lazypack_file" || lazypack_bad=1
          elif [ -f "$lazypack_skill_dir/$lazypack_file" ]; then
            cat "$lazypack_skill_dir/$lazypack_file" > "$lazypack_backup/$lazypack_file" || lazypack_bad=1
            if [ -x "$lazypack_skill_dir/$lazypack_file" ]; then chmod +x "$lazypack_backup/$lazypack_file" 2>/dev/null || true; fi
          else
            printf '%s\n' "soil-motion-deck：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "soil-motion-deck：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "soil-motion-deck：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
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
  version: 0.2.8
  last-updated: 2026-12-30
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

字型：製作前用 `node -e 'console.log(require("./deck_helpers").resolveFonts({}))'` 檢查桌面字型；helper 以 `fc-list :lang=zh-tw` 或作業系統字型清單確認 family（沒有 fc-list 的 Mac 用 `system_profiler` 的 PostScript 名稱對照，例如 `GenSekiGothic2TW-H` 就是 `GenSekiGothic2 TW H`；Windows 讀登錄檔），優先源石 H／M，沒有時選實際存在的繁中 fallback，例如 PingFang TC、Noto Sans CJK TC 或 Microsoft JhengHei。完全找不到就停止，不自動安裝。源石黑體 H／B／M 是預設字型，影片畫面與字幕用的是源石 B；沒裝時 helper 印出 `genseki=no` 與 `FONT fallback` 警告，簡報改用 fallback，看起來就和影片不同。要兩邊一致，請使用者自己到源石黑體的 GitHub release（ButTaiwan/genseki-font）下載 TW 版 OTF，把 H、B、M 三個字重裝進 `~/Library/Fonts`（Windows 用右鍵「安裝」；Linux 放進 `~/.local/share/fonts` 後跑 `fc-cache -f`），重開終端機再檢查一次；Agent 不代為下載或安裝（上游由 Agent 照 SOIL 的字型步驟安裝；Arry 2026-11-28 確認維持，理由見 references/adaptation-notes.md）。用了 fallback 時，交付紀錄必須寫明。影片專案內的 Bold OTF 資產不等於桌面 H／M 已安裝，也不能取代簡報縮圖的中文字形檢查。

## 共用流程

### 1. 確認需求並選定工作區

如果必要資訊還缺，集中問一輪：科目或主題、學生年級／背景、課程時間、教材來源、成品要 PPTX／MP4／兩者，以及旁白聲音。已有答案就沿用，不重問。問完這一輪就開工，不另外整理需求摘要等使用者確認（自主模式，沿用 code-animation-video；Arry 2026-11-28 確認維持）。成品預設放在專案的 100_Todo/projects/<主題>-soil-motion-deck/；路徑已存在時，改用新的唯一資料夾，不能覆寫。使用者提供的原始檔保持原樣。

成品選擇會影響流程：兩者都要是預設。只要 PPTX 時照樣先做有旁白的影片，因為旁白長度決定每一格的節奏，動畫才不會忽快忽慢；只是影片不交付，也不必請使用者試聽。只要 MP4 時略過第 5、6 步。code-animation-video 開場會問的平台、片長、聲音與三色，在這一輪一併問完，進入第 4 步後不再重問。

旁白性別未知時，合成前詢問男聲或女聲。文字涉及機密或個資時只使用 voice-reply 的本機 say 路線；其他情況一律使用共用 voice-reply 的旁白路線（`voice-reply --use narration`），不直接呼叫其他 TTS provider。

### 2. 評估影片工具

讀取並依 video-tool-evaluation 評估共享 catalog 的所有 route，在工作區建立 TOOL_EVALUATION.md。素材來源先問：這支片另外要配樂、音效或 B-roll 時（工作流自己生成的不算），來源不設預設，規劃時一次問完各用素材庫、AI 生成、程式合成（只有配樂、音效）還是不需要，記進 `TOOL_EVALUATION.md` 的〈素材來源〉表後照做；沒有人可以問就寫「待問」並停在規劃（`video-creation-automation/references/quick-intake.md`〈素材來源〉）。先檢查工具可用性，不因評估自動安裝、下載、付費、上傳、渲染或發布。依 code-animation-video 的入口選定動畫路線，用 `video-tool-evaluation/scripts/validate_tool_evaluation.py <工作區>/TOOL_EVALUATION.md` 驗證評估表；通過後才修改素材、下載或渲染。

### 3. 先規劃 SOIL 教學，再標註動畫頁

讀取 soil-general-deck/SKILL.md 及它指定的必要 references，完成 SOIL 引擎一至三：核心概念、學習脈絡、頁面角色。依內容選出動畫頁；通常 2–4 頁，每頁約 15–25 秒。動畫只用在變化本身有助於理解的內容，例如推導、累加、迷思翻轉或空間關係。地形與等高線、分子結構、公轉自轉與四季、立體圖形的展開與截面這類需要 3D 的內容，影片那一格照 code-animation-video 的 references/threejs-frames.md 做成 three.js 格，剪出的片段仍是 MP4，嵌進簡報的方式不變。定義、表格、練習和總結通常用靜態版面。

定每個動畫頁怎麼動之前，自己先查動態做法目錄（有裝 `motion-craft` 才做，沒裝就略過、照本技能與 code-animation-video 原本的做法）：`python3 "{{SYNC_ROOT}}/skills/motion-craft/scripts/motion_pick.py" --need <情境詞，例如 步驟 比較 累加> --media slides --used <這份簡報已用的代號,逗號分隔>`，選定才用 `--id <代號>` 讀完整一條。每頁最多一條當主角，說得出用途（換段、強調、解釋），同一個代號整份只當一次主角；選定的代號記在下面對照表「唯一重點」那一欄的最後，第 4 步寫分鏡時照它做。條目只管怎麼動與怎麼排：顏色字型照〈個人風格優先序〉，和本技能第 4 步的四條、code-animation-video 的規則衝突時以這些規則為準。使用者不滿意或想要更特別的效果時，照 `motion-craft` 的 `SKILL.md`〈目錄裡沒有合適的，或使用者想要更特別的效果〉主動提兩個參考網站。

每個動畫頁記下簡報頁碼、唯一要說清楚的重點、對應影片格名稱與封面取哪一格，列成一份對照表（寫進影片專案的 BRIEF 或工作區規劃檔），確保兩份成品的數字、用詞、顏色一致：

| 簡報頁 | 剪輯名 | 影片格 | 唯一重點 | 封面 |
|---|---|---|---|---|
| 3 | p03 | 02-concept | 這一頁要學生帶走的一件事 | last |
| 9 | p09 | 06-myths | 三個誤解逐一翻正 | 1.0 |

剪輯名用 p 加兩位數頁碼。影片格名稱就是影片專案 `STORYBOARD.md` 裡那一格 `src` 的檔名，去掉 `compositions/frames/` 與 `.html`（`src` 是 `compositions/frames/02-concept.html` 就填 `02-concept`），只用英數字與連字號；第 4 步寫分鏡時照這一欄定 `src`，之後 index.html 的 `el-<名稱>` 與 `cut_clips.py --map` 都是同一個名字，對不上就剪不到。只在影片裡出現的格（問題引入、總結）也列進表，封面欄標「只在影片」。封面預設 `last`，停在結論；迷思翻轉頁要停在開頭，因為結尾畫面就是正確說法，拿來當封面會在老師提問前先把答案亮出來。但照第 4 步第 1 條，每格從空白畫面開始，片段第 0 秒（`@first`）通常是空的，所以迷思頁填秒數（例如 `1.0`，主角 0.5 秒內出現之後），剪完看一眼封面 PNG。規劃完成後直接依需求製作，不在每顆引擎後停下確認（與上游不同，理由見 references/adaptation-notes.md；Arry 2026-11-28 確認維持）；只有會改變教學目的或大幅增加工作量的選擇才先問使用者。

### 4. 依 code-animation-video 製作影片

此版本只接 code-animation-video 的 A 模式外掛影片格，需有 `compositions/frames/` 與各格 `data-start`／`data-duration`。在寫分鏡前確定採 A；既有 B 模式需另行重建為 A，不能直接承諾可剪。接著依 code-animation-video 共用流程完成分鏡、畫面、旁白、字幕、三色主題與審查。片長等於旁白總長，不套用 code-animation-video A 模式 60–90 秒的建議；每個動畫格約 15–25 秒，其餘格順著簡報流程補上。三 Agent 預設依序製作，只有使用者明確要求平行才委派（上游有 sub-agent 就平行；Arry 2026-11-28 確認維持）。旁白照 code-animation-video 的自主模式做完，不先停下來請使用者試聽前兩句，發音統一在第 7 步交付時請人聽（上游開工前先試聽；Arry 2026-11-28 確認維持）。

模式檢查的時機：影片格要等 code-animation-video 第 7 步的 `explainer_build.py build`（先建字幕、再組裝 index）跑完才會寫進 `index.html`，剛建好的專案只有 `#root`。所以 `make_silent.py --project <影片專案> --check-only` 放在第一次 `build` 之後、第一次 draft 渲染之前跑：印出 `RESULT mode=A … ready=yes` 才渲染；結束碼 3（`mode=unassembled`）是還沒組裝，先跑完組裝再檢查，不是模式選錯；結束碼 2 才是 B 模式或時間資料有問題，要先處理；結束碼 4 是 `--project` 裡讀不到 `index.html`（路徑錯了）。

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

先在影片完成後建立靜音孿生專案，再渲染無旁白、無字幕版本。範例指令如下，將路徑換成實際值（`<CAV>` 是 code-animation-video 技能資料夾）：

```bash
python3 <skill>/scripts/make_silent.py --project <影片專案>
cd <靜音專案>
python3 <CAV>/scripts/hf_cli.py render . -q high --fps 30 -o renders/silent.mp4
python3 <skill>/scripts/cut_clips.py --project <影片專案> --video <靜音專案>/renders/silent.mp4 --map p03=02-concept p06=04-proof p09=06-myths@1.0 --out <工作區>/deck/media
```

靜音版一樣經 code-animation-video 的 `hf_cli.py`（它的文件寫成 `hf`）算圖，不在專案資料夾直接跑 `npx hyperframes`：`hf_cli.py` 走共用 launcher，自動帶 `HYPERFRAMES_SKIP_SKILLS=1`、`HYPERFRAMES_NO_TELEMETRY=1`，把服務金鑰設成空值，專案有 `.env` 就停下。更要緊的是孿生版是複製出來的資料夾，HyperFrames 不把它算成這台電腦 `init` 建的專案，算圖時會略過專案外的圖片、字型與媒體、只印一行警告、照樣以 0 結束；`hf_cli.py` 看到這行會以結束碼 3 結束，並把片子改名成 `silent.incomplete.mp4`。遇到結束碼 3 就把警告列出的檔複製進原專案的 `assets/`、引用改成 `assets/…`、重跑 `build`，再整串重做（見下面〈影片有任何修改〉）；不要自己加 `--include-outside-files`，那個旗標要由使用者決定。`make_silent.py` 會把原專案裡經 symlink 連出去的檔案複製成實體檔，所以 `assets/` 裡的 symlink 不會在孿生版消失。它先複製到同層的 `<孿生>.copying-<時間>`，拿掉旁白與字幕、核對 index 與每個影片格引用的本機檔都在之後才改名成孿生資料夾；任何一步失敗（斷掉的 symlink、雲端硬碟還沒下載的檔、引用的檔不見）就以結束碼 2 停下，說明原因，把那份改名成 `<孿生>.incomplete-<時間>` 留著（不刪），不會留下還有聲音、卻叫孿生名字的半成品。`renders/`、`review/`、`capture/`、`node_modules/` 這類資料夾只在專案最上層略過；影片格引用到裡面的檔仍會帶過去。引用核對只看 HTML 屬性與 CSS，看不到 script 在執行時才載入的檔：這種檔請放在 `assets/` 裡。`make_silent.py` 會掃 index 與影片格的 inline script，以及它們引用的專案 `.js` 檔，找 `fetch()`、`import()`、`import … from "…"`、`import "…"`、`.load()`（例如 three.js 的 `TextureLoader`）、`.src =` 與 import map 裡寫成字串的路徑，指向最上層被略過的資料夾時印 `WARN`（那個檔孿生版裡沒有）；執行時才拼出來的路徑（字串相加、`${…}`）和只被別的 script 載入的 script 掃不到。被 Ctrl-C、SIGTERM 或 SIGHUP 中斷時，暫存資料夾一樣改名 `.incomplete-…`（結束碼 130／143／129）；孿生資料夾已經改好名之後才收到訊號，算完成（結束碼 0，並說明）。

靜音腳本只移除真正的 audio／字幕節點，不把註解或 script 裡的字串當標籤；輸出前會核對其餘節點與場景保全。它只動 `index.html`：影片格檔裡手寫的 `<audio>`（code-animation-video 的媒體層允許）會留在靜音版裡，算出的靜音版可能有聲音；這由 `cut_clips.py` 擋住：剪片一律 `-an` 去掉音軌，剪完再確認片段沒有音軌，有就停。

剪片腳本依影片時間資料避開相鄰場景的重疊區，輸出無音軌 H.264 MP4 與 PNG 封面；封面預設取片段結尾的定格，`--map` 的 `@first` 或 `@秒數` 照對照表的封面欄逐段指定，秒數要落在片段裡，超過就停（`@first` 常是空白畫面，見第 3 步）。剪片時間讀的是靜音影片所在孿生資料夾的 `index.html`（所以靜音版要照上面的指令算到孿生資料夾的 `renders/`），並和 `--project` 原專案的影片格時間比對，不同就停（原專案在建孿生版後改過：重建孿生版、重算）；`make_silent.py` 在複製前先記下原專案 `index.html`（取靜音處理後的內容，只改旁白或字幕不算）與引用核對走得到的每個本機檔（影片格、樣式、圖、js、字型、影片）的 SHA-256，複製完核對複本一致才寫進孿生資料夾的 `.silent-twin.json`（只記相對路徑）；`cut_clips.py` 拿原專案現況比對，內容改了或讀不到都會停並分開列出，沒有這份紀錄（舊版建的孿生版）也停（script 在執行時才載入的檔不在紀錄裡）；孿生版的 `index.html` 還有音軌或字幕、資料夾名稱有 `.copying-` 或 `.incomplete-`（沒做完的複本）、算在原專案裡的影片（有旁白字幕的原片）和檔名有 `.incomplete` 的影片都不收。剪之前先比靜音影片長度和孿生版的影片長度，差超過 0.1 秒就停（算錯專案或算到一半）。片段與封面先寫成 `<名稱>.partial.mp4／.png`，每段用 ffprobe 量過長度與畫面數、全部通過才改成正式檔名；量測不符、出錯、Ctrl-C 或 SIGTERM 中斷時，這一輪寫出的檔都改名成 `<名稱>.incomplete.mp4／.png`（不刪）；被強制結束（SIGKILL）留下的 `.partial` 檔會擋住下一輪，先移走再剪。表格印的是實測秒數與實際取封面的秒數（`last` 印片段結尾前 0.1 秒的秒數），講者備註照這張表寫。

影片有任何修改（任一格、旁白、配色、長度），都要整串重跑：靜音孿生 → 靜音 render → cut_clips.py → 重建簡報 → check_pptx_media.py；孿生版只是當下的快照，不會跟著原專案變。這幾支腳本和 `deck.save()` 都不覆寫既有檔案，所以每一輪換新路徑：`make_silent.py --out <影片專案>-silent-v2`、`cut_clips.py --out <工作區>/deck/media-v2`，並把簡報腳本的 `mediaDirectory` 與輸出檔名一起改成新版（例如 `<單元>-v2.pptx`）。漏改 `mediaDirectory` 會把舊片段嵌進新簡報，第 7 步的內嵌檢查會抓出來。舊檔由使用者自行整理。

### 6. 建立可編輯 PPTX

複製 templates/package.json、templates/deck_helpers.js 和 templates/starter-deck.js 到簡報資料夾，先檢查目標檔名尚不存在，再以 npm install 安裝依賴。從 starter-deck.js 開始，依 soil-general-deck 的規劃完成簡報，用 `node <簡報腳本>.js` 產生；片段還沒剪好時，播放框會先放「動畫片段待產生」的佔位字，可以先排版，但這樣的簡報不能交付（第 7 步的內嵌檢查會擋）；片段在、封面 PNG 不在時，helper 會印 `POSTER` 警告（封面會變成預設的播放鍵圖）。寬螢幕比例固定為 16:9：先設 `pptx.layout = "LAYOUT_WIDE"`（13.333 × 7.5 吋）再呼叫 `createMotionDeck`，helper 的座標照這個寬度畫，沒設或設成別的版面就停止。動畫放在深色播放框，旁邊保留靜態重點，確保不播放時也能理解。影片片段與封面由 helper 以 PPTX 媒體物件嵌入；播放框下方的提示預設是「點一下播放（靜音，教師講解）」，給學生自學的版本可用 `playHint` 改寫，傳空字串就不放。

投影片維持可編輯文字與圖形。影片主題 `fg` 用於深色頁文字；淺色頁另用 `lightText`，卡片的文字與裝飾 accent 分開。淺色頁上的強調文字用同色系深一階、對淺底至少 4.5:1 的顏色，以 `theme.accentText` 傳入（starter 的 `FF7A1A` 配 `A84300`）；沒給時 helper 把卡片標題退成內文色並印出 `ACCENT` 警告，給了但對比不足會直接停止。helper 也會拒絕基本文字與實際底色低於 4.5:1 的組合；仍須檢視整頁的大小、重疊與細節。確認 `FONT` 輸出列出的 heading／body 是實際存在的 family，必要時明確提供 `headingFont`／`bodyFont`；指定但不存在會停止。不要把字幕或旁白音軌塞入簡報播放片段。

動畫頁的講者備註寫片長、在哪裡停下來提問與預期答案。練習題的答案只放講者備註，不上投影片；交付前自己動手算一次，和備註不同就先修正。

既有簡報：PptxGenJS 不能改寫現有 .pptx，所以先用 `doc-to-md`（或 `markitdown <檔案>.pptx`）讀出每頁文字與講者備註，把要保留的頁寫進新的簡報腳本、選定的頁換成動畫版面，整份重建到新檔；原檔保持原樣，交付時說明這是重建版。

存檔一律用 helper 的 `deck.save(<新檔名>)`，不要用 `pptx.writeFile()`：PptxGenJS 在字型標籤上寫的字元集提示會讓只宣告 Big5 的繁中字型（例如源石黑體 TW）在 PowerPoint 編輯畫面裡把表格中的中文畫成方框，文字框和縮圖卻看起來正常。`save()` 存檔時會拿掉這些提示，目的檔已存在就停止。用其他方式寫出、或之後又有程式改寫投影片 XML 的簡報，最後一步跑 `python3 <skill>/scripts/fix_cjk_fonts.py <簡報>.pptx`（預設另存 `<名稱>.fixed.pptx`，不動原檔；`--in-place` 會取代原檔，只用在本輪剛產生的檔案，使用者既有的簡報要先備份或取得同意）。

### 7. 審查與交付

先對要交付的那一份簡報跑 `python3 <skill>/scripts/fix_cjk_fonts.py <要交付的簡報>.pptx --check`（用過預設另存時就是 `.fixed.pptx`），必須回報 0 個字型提示（縮圖看不出表格方框，只有這個檢查抓得到）。

接著確認片段真的嵌進簡報：`python3 <skill>/scripts/check_pptx_media.py <要交付的簡報>.pptx <這一輪的片段資料夾> --names <對照表裡全部的剪輯名，例如 p03 p06 p09>`。它只用 Python 標準庫讀 PPTX，逐頁列出影片與圖片媒體，再以 SHA-256 比對每個 `pNN.mp4` 與它的封面 PNG 是否就是該頁影片物件用的那兩個檔；缺片段、封面不符（例如變成 PptxGenJS 預設的播放鍵圖）、嵌的是舊版片段、頁碼對不上，或任何一頁還留著「動畫片段待產生」的佔位框，都回傳非 0。`--names` 一定要照對照表給：不給時只檢查資料夾裡現有、檔名只有英數字與連字號的 `.mp4`（`.incomplete`、`.partial` 不算），漏剪的那一段不會被列出來（佔位框仍會抓到）。沒有 PowerPoint 的 Mac 靠它確認內嵌；本技能用 PptxGenJS 最新版，封面寫法以這支檢查的結果為準。

縮圖用 `python-tools-python <skill>/scripts/thumbs.py <簡報>.pptx --out <新資料夾>` 輸出（沒有這個共用指令的電腦改用 `python3`）：總覽圖由共用 `sheet.py` 產生，需要 Pillow；目前的 Python 沒有 Pillow 時，腳本會改找 `python-tools-python`，兩者都沒有就只輸出逐頁圖並提示。逐張目視檢查：

- 動畫頁的封面是那一格的畫面（迷思頁是開頭，其餘停在結論），不是黑框或佔位字
- 播放框沒有被文字或圖形蓋到，下方的播放提示看得到
- 每頁只有一個主重點
- 有裝 `motion-craft` 時，交付前跑 `python3 "{{SYNC_ROOT}}/skills/motion-craft/scripts/motion_pick.py" --principles --media slides`，照印出的簡報原則清單逐項對（落定後沒有還在動的東西、一頁一個主動作、同一手法沒有當兩次主角）
- 深淺深三明治：封面、行動頁、結語是深色，內容頁是淺色
- 強調色和影片同一色系；淺色頁上用深一階、對比至少 4.5:1 的同色
- 簡報和影片的數字、用語一致；講者備註含片段秒數、提問停頓與預期答案；練習題答案算過一次
- 投影片文字、講者備註與影片畫面字，中文和英文、數字之間留一個半形空白（「用 GSAP 做」「第 3 頁」），全形標點旁不留；算式、程式碼、檔名與引用原文照原樣。影片那一半由 `code-animation-video` 的 `build` 與算圖關卡列出漏掉的；簡報用 `markitdown <簡報>.pptx > <草稿>/deck.md` 讀出文字後跑 `python3 <CAV>/scripts/spacing_check.py --text <草稿>/deck.md`（只提醒），逐條補上或寫明為什麼照原樣
- 影片有數學內容時，交付前跑 `code-animation-video` 的數學檢查（`math_check.py verify`，見它的 `references/math-visuals.md`〈交片前的數學檢查〉），必須通過

依 code-animation-video 完成影片審查。若 Agent 無法目視縮圖，需在交付紀錄中明說並提供總覽圖路徑。

macOS 的 LibreOffice 可能未讀到桌面繁中字型；縮圖腳本會在已存在 `fc-list` 及其同一安裝前綴的 `etc/fonts/fonts.conf` 時，只為該次 renderer 子程序傳入 `FONTCONFIG_FILE`，不改系統設定或安裝字型。使用者明設的值會保留；即使 family 存在，縮圖仍有方塊／空字就不能通過字形驗收。轉檔用一次性的 LibreOffice 設定檔，使用者已開著的 LibreOffice 視窗不會攔走這次轉檔，也不套用使用者自己的設定；沒產生 PDF、或轉檔超過 10 分鐘沒結束就停下。逐頁圖依頁碼排序（100 頁以上也對），輸出資料夾名稱有 `[`、`]` 也可以。Windows 走 PowerPoint 時，這份簡報已在 PowerPoint 開著就停（免得關掉使用者未存的修改），只關自己開的那份，PowerPoint 是腳本自己啟動、又沒有別份簡報開著才結束它；匯出逾時只會停掉 PowerShell，背景的 PowerPoint 可能還開著這份簡報，訊息會請使用者到工作管理員結束 POWERPNT（依程式碼修正，沒有在 Windows 實跑）。

macOS 可再用 Keynote 做選配的目視與播放檢查：`python3 <skill>/scripts/keynote_check.py <簡報.pptx> <新的或空的輸出資料夾>`（最多等 `--timeout` 預設 600 秒，最少要 25 秒；Agent 的 Bash 工具預設 2 分鐘就會強制結束指令，所以要把工具逾時設得比 `--timeout` 長，或在背景執行；收到 SIGTERM、SIGHUP 或 Ctrl-C 時，腳本會關掉已認定是自己開的那份匯入再結束，還沒認定就什麼都不動） 用新版 Keynote（Keynote Creator Studio，`com.apple.Keynote`，15 版起）開檔、每頁匯出 PNG、列出每頁的影片數，不存回原檔。它只動這次開的那一份：Keynote 沒在跑時先啟動，等開著的文件清單連三次一樣、而且 Keynote 回報在執行後至少 10 秒（Keynote 可能會重開使用者上次的文件；原本就開著時連兩次一樣即可）才記下已開的文件，開檔後只認「之前沒有、名稱又是簡報檔名」的那一份，用它的 id 匯出並不存檔關閉，名稱對不上的新文件一律不碰（Keynote 每次開 PPTX 都轉成一份新文件，同一份已開著也一樣；這時新的那份叫「<名稱>2」，腳本不認、停下來，請先關掉已開的那份再跑，2026-12-21 實測）；匯入警告視窗只關標題是「警告 – <這份文件名>」的那一個，而且是認出文件之後才關；`open` 失敗就立刻停，匯出失敗也會關掉自己開的那份，本來沒在跑的 Keynote 結束時若沒有任何文件就關掉；認文件還要求它沒有存檔位置（`file` 是 missing value，剛匯入的那份；使用者自己存過的同名 `lesson.key` 不算），名稱兩邊都先做 Unicode NFC 正規化；認到之後文件清單要再穩定兩輪才往下，途中多出第二份同名、未存檔的新文件就停；等不到恰好一份就停下，什麼都不動；投影片數也要等於 PPTX 的頁數（從 `ppt/presentation.xml` 讀；匯入警告開著時也讀得到，2026-12-21 實測），任一邊讀不到就不認、等到逾時停下，所以前一次被強制中斷留下、又被 Keynote 重開的同名未存檔文件，頁數不同就不會被認錯。已知限制：同名、未存檔、頁數也相同、在那 10 秒的等待之後才被重開、又比這次的文件早兩輪以上出現的舊匯入仍可能被認成這次的，照每輪換新檔名的做法內容一樣，後果是 Keynote 多一份文件開著；查字型的 osascript 失敗時回報「無法確認字型」，不算通過；輸出資料夾要是新的或空的；舊版 Keynote（14 版）會說要用新版而打不開。Keynote 開檔會跳匯入警告：源石黑體會被列成遺失（簡報用 PowerPoint 認的字型名「GenSekiGothic2 TW M／H」，Keynote 實際仍用已安裝的源石黑體顯示），主題字型照上游維持 Calibri＋新細明體（只有空白版位用到，2026-11-27 作者決定），沒裝 Office 字型時也會列進警告，有影片的頁會提示封面可能不同；腳本關掉警告後，改從 Keynote 讀出每個文字框實際用的字型並確認都有安裝，有沒裝的字型、或有文字框讀不到字型，就回報失敗（表格與圖形裡的文字目前沒讀，表格方框靠前面的 `fix_cjk_fonts.py --check`）；第一次要在「系統設定 → 隱私權與安全性」的「自動化」與「輔助使用」允許終端機或 Agent 控制 Keynote。看匯出的動畫頁有沒有封面，並由人實際點播一個動畫頁。這一步不能取代上面的內嵌與字型檢查。

交付 PPTX、MP4、工作原始檔的絕對路徑，列出動畫頁碼、秒數、封面取哪一格與實際字型；播放電腦也要有同一 family，檔案不隨附字型。交付紀錄另外寫明兩件事：是否用了 fallback 字型（用了就寫實際 family，並說明和影片的源石 B 不同）；是否在 Keynote 或 PowerPoint 實際點播過動畫頁（沒有就寫「未驗證播放」）。旁白需由使用者聽一次確認發音（只交 PPTX 時略過）；有字唸錯時用 code-animation-video 的 `fix_voice.py` 只換那一句，修完照第 5 步整串重跑。Google Slides 匯入可能不保留內嵌影片，若使用者選擇該平台，另提供媒體檔讓其上傳並插入。

## 三 Agent adapter

- 共用步驟：三個 Agent 使用同一份 SOIL 規劃、影片格對照表、腳本、PPTX 模板、工作區規則與交付檢查表。
- Codex adapter：終端機執行 Python、Node 與 FFmpeg；用可用的內建影像能力目視縮圖。
- Claude adapter：用 Bash 執行相同腳本；使用可用的圖片檢視能力檢查縮圖。
- AntiGravity adapter：用終端機執行相同腳本；使用可用的圖片或瀏覽器能力檢查縮圖。
- Fallback：某 Agent 沒有對等原生功能時，優先使用共用 CLI 與腳本，再用該 Agent 的 MCP／plugin；仍不可用時記錄需要使用者完成的手動步驟。
- 驗證：三條路徑都交付同一組 PPTX、MP4、來源檔與檢查結果；不得因 Agent 不同而略過影片工具評估、語音路由或防覆寫檢查。

維護時可離線執行 `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s <skill>/tests -v`（避免把 `__pycache__` 寫進 skill 資料夾）與 `node <skill>/tests/test_helpers.js`，驗證 HTML 註解／script、模式前檢（含「還沒組裝」與 B 模式分開回報）、用 code-animation-video 現行 `explainer_build.py` 組出的 index（旁邊有裝該技能時）、轉場範圍、封面秒數、對比、accentText、`LAYOUT_WIDE`、字型拒絕與 fallback 警告、PPTX 內嵌與佔位框檢查、Keynote 檢查只動自己開的文件（以假 Keynote 測）與總覽圖的 Pillow 判斷。合成媒體仍需另外驗 H.264／無音軌與實際中文字形；`check_pptx_media.py` 只證明位元組有嵌進去，不代表 PowerPoint／Keynote 點播或真實 HyperFrames render 已通過。

## 參考

- references/adaptation-notes.md：來源整合範圍與本技能的相依界線。
- scripts/：安全建立靜音版本、剪出簡報片段、輸出簡報縮圖、清除會讓表格中文變方框的字型提示（fix_cjk_fonts.py）、離線核對片段與封面是否真的內嵌（check_pptx_media.py）、macOS 選配的 Keynote 匯出與字型檢查（keynote_check.py）。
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

圖表的畫法不在這裡另寫：簡報頁照 soil-general-deck 的 `references/layout-recipes.md`〈圖表怎麼讓人一眼看懂〉，影片格照 code-animation-video 的 `references/motion-design.md`〈6.5 圖表〉。同一張圖在兩邊出現時，強調的是同一筆、數值與「示意資料」的標註也相同。

PptxGenJS 由簡報專案自己的 package.json 安裝。字型由 helper 唯讀確認桌面 family；源石 H／M 不存在時採可用繁中 fallback，指定但不存在的字型會拒絕，完全沒有則停止，不隨包散布或自動安裝。LibreOffice、Poppler、FFmpeg、Node.js 與 Python 是執行環境條件。

## 與上游流程的差異

上游面向特定 Agent 的技能資料夾；此版本使用 codex_symlink 的三 Agent 共用主版本，並明列 Codex、Claude、AntiGravity adapters。上游把 Edge-TTS 列為常見直接依賴；此版本所有配音都走共用 voice-reply，不在技能內直接呼叫 provider。

上游範例使用固定 PptxGenJS 版本；此版本採 npm 最新版，符合 LazyPack 不釘死軟體版本的規則。複製／剪輯／縮圖腳本遇到既有目標時停止，不會先刪除或覆寫輸出。範例投影片改為可編輯的空白起始檔，不攜帶上游示範課程內容：上游附一份 13 頁的畢氏定理範例簡報，本版的 `templates/starter-deck.js` 只有封面、一個動畫頁、總結三頁空白版面（Arry 2026-11-28 確認維持）。

本版只接 CAV A 模式；`--check-only` 在 code-animation-video 的組裝（現行入口 `explainer_build.py build`：先建字幕、再組裝 index）之後、第一次 draft 之前驗證時間節點，B 模式先停止。2026-11-28 修正：原本寫成「建立初始專案後」就跑，但那時 `index.html` 只有 `#root`，影片格要等組裝才寫進去，舊版會把它誤報成「B 模式需先重建」。現在 `project_html.py` 分得出兩種情況：沒有任何影片格、也沒有 B 模式特徵（`timeline.js`、`<svg>`／`<canvas>`／`<audio>`、scene 元素等）時回報「還沒組裝」，`make_silent.py --check-only` 以結束碼 3 結束；真的有 B 模式特徵才以結束碼 2 停止。HTML 移除以真實節點範圍處理，保留 comments、script 與其他結構；顏色分離影片 fg 與淺底 lightText，搭配實際底色對比檢查。這些離線保護不代表已完成 HyperFrames 真實渲染、PowerPoint 點播或旁白審聽。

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

- 影片格名稱：對照表的「影片格」寫明就是 `STORYBOARD.md` 那一格 `src` 的檔名（去掉路徑與 `.html`），與上游的定義相同；code-animation-video 的組裝（`explainer_build.py assemble`）用它組成 `el-<名稱>`，`cut_clips.py` 也靠它找格。
- 下列三點和上游不同，原本只寫在 SKILL.md 的步驟裡，Arry 2026-11-28 確認維持：
  - 影片格預設依序製作，使用者明確要求才平行派工（上游有 sub-agent 就平行）。理由同 code-animation-video：平行派工每格要十幾到二十幾萬 token，動畫頁通常只有 2–4 格。
  - 第 1 步問完就開工，不另外整理需求摘要等確認（上游 motion-explainer 要先確認摘要）；需求已在第 1 步集中問過一輪。
  - 不在製作途中先請使用者試聽前兩句（上游會先試聽），發音統一在第 7 步交付時請人聽；只交 PPTX 時影片不交付，就不請人聽。

## 2026-12-21 排程深度核對後的調整

上游沒有新 commit（仍是 `ea92232`），這輪用上游完整內容重新清點八類，並用 code-animation-video 現行的 `explainer_build.py` 組一個三格專案、經 `hf_cli.py` 實際算出靜音版再剪片，確認整串接得起來。

- 靜音版算圖改走 code-animation-video 的 `hf_cli.py`，不再在孿生資料夾直接跑 `npx hyperframes render`。理由：孿生版是複製出來的資料夾，HyperFrames 不把它當成這台電腦建的專案，算圖時會悄悄略過專案外的檔案而且照樣以 0 結束；`hf_cli.py` 會把這種情況改成結束碼 3。同時也和 code-animation-video「不在專案資料夾直接跑 npx」的規則一致。`make_silent.py` 複製時本來就把 symlink 換成實體檔，這輪加了測試固定下來。
- 還沒組裝時的提示改成現行指令 `explainer_build.py build`；舊的 `captions.mjs`、`assemble-index.mjs` 已隨上游工作流退役。
- `check_pptx_media.py` 會把仍留著「動畫片段待產生」佔位框的頁判成不通過；第 7 步改成一定要用 `--names` 帶對照表的剪輯名，漏剪的片段才不會因為不在資料夾裡而被跳過。
- `keynote_check.py` 只動這次新開的文件（以 Keynote 的文件 id 對照開檔前後），不再對「最前面的文件」匯出並不存檔關閉，免得關掉使用者原本開著的簡報；輸出資料夾要是新的或空的。這是我們自己的腳本，上游沒有對應檔。實測：先開著另一份簡報再跑，那一份仍開著、沒被匯出；Keynote 每次開 PPTX 都轉成新文件，同一份已開著時也一樣。
- helper 檢查 `pptx.layout` 必須是 `LAYOUT_WIDE`（上游只寫在文件裡）；播放提示和上游一樣可以用 `playHint` 改寫或拿掉。
- `thumbs.py` 的 LibreOffice 轉檔改用一次性設定檔（`-env:UserInstallation`），已開著的 LibreOffice 不會攔走轉檔，沒產生 PDF 時直接說明原因；上游沒有這一步。
- 封面秒數擋掉 `nan`、`inf`；四支會印中文路徑的腳本在無法顯示中文的主控台改印問號，不再當掉（上游在每支腳本開頭都有這一行）。

## 2026-12-21 獨立審查後的第二輪修正

- `keynote_check.py`：Keynote 沒在跑時先啟動、等文件清單連兩次一樣才記下已開的文件；只認「之前沒有、名稱等於簡報檔名或主檔名」的那一份；匯入警告只關標題是「警告 – <該文件名>」的視窗，而且認出文件之後才關（實測標題用 U+2013 連字號；未存檔的匯入文件沒有 AXDocument，不能靠它分辨）；`open` 失敗立刻停；匯出失敗也關掉自己開的那份；自己啟動的 Keynote 結束時沒有文件就關掉；讀不到字型的文字框算失敗。實測：同一份 PPTX 已開著時 Keynote 把新的那份命名為「<名稱>2」，名稱對不上所以腳本停下、不碰任何文件；Keynote 只有一個匯入警告視窗，開新的 PPTX 會換掉前一份的警告視窗（不是腳本關的）。
- `export_thumbs.ps1`：只關自己開的簡報，PowerPoint 是腳本自己啟動、又沒有別份簡報時才結束；訊息改成只用 ASCII（Windows PowerShell 5.1 讀沒有 BOM 的 .ps1 用 ANSI）。依程式碼修正，沒有在 Windows 實跑。
- `cut_clips.py`：剪前比對靜音影片長度與 `#root` 的 `data-duration`（差超過 0.1 秒就停）；每段剪完量長度與畫面數，不符就停，這一輪寫出的檔改名 `.incomplete`；封面秒數要落在片段裡；表格印實測秒數與實際取封面的秒數。
- `make_silent.py`：先複製到同層 `.copying-<時間>`，靜音處理與引用核對都過了才改名；失敗改名 `.incomplete-<時間>` 留著並說明原因；略過資料夾只在最上層生效，影片格引用到略過資料夾裡的檔仍帶過去；`--project .` 可用，讀不到 index.html 回 4。
- `project_html.py`：`<audio …/>`、`<div id="el-captions"/>` 這種自我結尾寫法直接停（瀏覽器不會在那裡結束它）；自我結尾標籤的結束位置照整個標籤文字算；`./compositions/frames/…` 視為同一格。
- `check_pptx_media.py`：簡報裡的檔損壞（CRC 錯）回 2，不丟 traceback。
- `thumbs.py`：逐頁圖依頁碼排序、資料夾名稱含 `[`、`]` 也可以；LibreOffice 與 pdftoppm 設 10 分鐘逾時。
- `deck_helpers.js`：Windows 登錄檔字型名稱照 ` & ` 拆開、去掉 `(TrueType)`／`(OpenType)`（和 soil-image-deck 同一套規則，只模擬測試）；片段在、封面 PNG 不在時印 `POSTER` 警告。
- 文件：迷思頁封面改用秒數（`@first` 照「從空白畫面開始」通常是空的）。

## 2026-12-21 第二次獨立審查後的修正

- `keynote_check.py`：認文件另外要求沒有存檔位置（`file of d` 是 missing value；實測剛匯入的 PPTX 是這樣，使用者自己存過的同名 Keynote 檔不是），名稱比對前兩邊做 Unicode NFC；認到之後文件清單再穩定兩輪、仍恰好一份才往下，途中多出同名未存檔的新文件就停、不碰任何文件；查字型的 osascript 失敗改報「無法確認字型」。之後主 Agent 要求再加一道：文件的投影片數要等於 PPTX 的頁數（讀 `ppt/presentation.xml` 的 sldIdLst），任一邊讀不到就不認、等到逾時停下；被強制中斷留下、又被 Keynote 重開的同名未存檔文件因此不會被認錯（頁數相同時兩份同名會讓腳本停下）。
- `cut_clips.py`：片段與封面先寫 `.partial`，全部量過才改正式檔名；Ctrl-C、SIGTERM 中斷時把這一輪的檔改名 `.incomplete`；剪片時間改讀靜音算圖所在孿生資料夾的 `index.html`，並和原專案比對影片格，不同就停；不收檔名有 `.incomplete` 的影片與原專案裡的算圖。
- `make_silent.py`：引用核對也看 `xlink:href`、`srcset` 與 CSS `image-set()`。影片格檔裡手寫的 `<audio>` 不在 `index.html`，靜音版可能有聲音，由 `cut_clips.py` 的 `-an` 與片段音軌檢查擋住（文件寫明）。
- `deck_helpers.js`：沒有 fc-list 的 Mac 用 `system_profiler` 的 PostScript 名稱對照（實測這台的 family／fullname 是「源石黑體月」「源石黑體月 H」，只有 PostScript 名稱 `GenSekiGothic2TW-H` 對得上），比對字型名稱不看大小寫、空白與連字號。
- `export_thumbs.ps1`：這份簡報已在 PowerPoint 開著就停。依程式碼修正，沒有在 Windows 實跑。

## 2026-12-21 最終審查後的修正

- Keynote 實測（2026-12-21，Keynote Creator Studio，開始前沒在跑、結束後恢復）：用會跳匯入警告的簡報（源石黑體以 PowerPoint 名稱寫入）跑 `keynote_check.py`，警告視窗開著時 `count of slides of document id …` 讀得到，頁數比對通過、確認後才關警告視窗，全程約 13 秒、結束碼 0。頁數那道保留。
- `keynote_check.py`：確認期間只比文件 id，每輪更新名稱（匯入途中名稱在「lesson.pptx」與「lesson」間變動也能確認）。說明照實寫已知限制：同名、未存檔、頁數相同、早兩輪以上被重開的舊匯入仍可能被認，後果是多一份文件開著。
- `cut_clips.py`：孿生版的 `index.html` 要真的是靜音版（音軌與字幕數都是 0），資料夾名稱有 `.copying-`、`.incomplete-` 就不收；`--project` 誤給成孿生版時提示要給原專案；說明改成「只比各格時間」。
- `make_silent.py`：暫存資料夾改用 `tempfile.mkdtemp` 建，失敗時只改名這次自己建的那個。
- `project_html.py`：srcset 只在「逗號後接空白」處切開、略過 `data:`；image-set 先拿掉 `type(...)` 再找檔名。
- `check_pptx_media.py`：不給 `--names` 時只收檔名只有英數字、底線、連字號的片段（`.incomplete`、`.partial` 不算）。
- `thumbs.py`：PowerPoint 匯出逾時的訊息請使用者到工作管理員結束 POWERPNT（依程式碼，Windows 未實跑）。

## 2026-12-21 補做（Arry 指示：不需要 Windows 的剩餘項目）

- `make_silent.py` 在孿生資料夾寫 `.silent-twin.json`（原專案 `index.html`、每個影片格檔與樣式檔的 SHA-256），`cut_clips.py` 拿原專案現況比對，格的時間或內容改了都停；沒有紀錄的舊孿生版也停。
- `keynote_check.py`：腳本自己啟動 Keynote 時，文件清單要連三輪相同、而且啟動後至少 10 秒才記下已開的文件；已知限制縮小成「10 秒之後才被重開、又早兩輪以上出現的同名同頁數未存檔舊匯入」。
- `make_silent.py` 被 Ctrl-C 或 SIGTERM 中斷時，暫存資料夾一樣改名 `.incomplete-…`（130／143）。
- 引用核對的限制：script 在執行時才載入的檔（`fetch()`、`import()`、`.load()`、import map）看不到；這類載入指向最上層被略過的資料夾時印 `WARN`。這種檔請放在 `assets/`。
- `cut_clips.py` 表格：封面 `last` 印實際取的秒數（片段結尾前 0.1 秒）。
- SKILL 提醒：`keynote_check.py` 最多等 600 秒，Agent 的 Bash 工具預設 2 分鐘就會強制結束，要給夠長的逾時或在背景執行。
- 不做：`export_thumbs.ps1` 的 OneDrive／UNC 路徑（`ProviderPath`），要 Windows 才能做與驗。

## 2026-12-21 補做後的再一次審查

- `.silent-twin.json`：改記引用核對走得到的所有本機檔（影片格、樣式、圖、js、字型、影片）；雜湊在複製前從原專案算（index 用一開始讀到、經靜音處理後的內容），複製完核對複本一致才寫，不一致就停並改名 `.incomplete-`；不再寫原專案的絕對路徑。`cut_clips.py` 把「讀不到」和「內容不同」分開報，兩種都停。
- script 載入的 WARN：另外掃 index 與影片格引用的專案 `.js`，並認得靜態 `import … from`、`import "…"`、`.src =`；掃不到執行時拼出來的路徑與只被別的 script 載入的 script。
- `make_silent.py`：也處理 SIGHUP（129）；暫存資料夾的建立放進失敗處理範圍；孿生資料夾改好名之後才收到訊號就算完成（結束碼 0，並說明）。
- `keynote_check.py`：Keynote 自己啟動時的 10 秒改從它回報在執行起算；文件清單到逾時都還在變時，照實說是逾時（不再說成權限問題）；`--timeout` 少於 25 秒直接拒絕；收到 SIGTERM、SIGHUP 或 Ctrl-C 時關掉已認定是自己開的那份再結束，還沒認定就不碰。
- 測試：子程序先把 SIGINT 設回 Python 預設處理，背景執行（SIGINT 被忽略的環境）也測得到；新增端到端測試（CAV 組專案 → make_silent → 假算圖 → cut_clips → 改圖再剪要停）。

## 2026-12-30 接上動態做法目錄（本機新增，上游沒有）

- 第 3 步選定動畫頁之後、列對照表之前，先查共用技能 `motion-craft` 的動態做法目錄（`--media slides`），選定的條目代號記在對照表；第 7 步交付前跑簡報的原則清單。沒裝 `motion-craft` 時整段略過。
- 只加了查詢與自查兩處文字，沒有改腳本、範本與關卡；本技能第 4 步的四條與 code-animation-video 的規則仍然優先。
- 下次比對上游時保留這兩處：上游沒有對應內容，不是漂移。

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

A slide that still shows deck_helpers.js's placeholder ("動畫片段待產生：<name>.mp4", written when
the clip was missing at build time) fails too, even when that clip is not in the folder at all.
Pass --names with the clip names from the planning table, so a clip that was never cut is
reported as missing instead of being skipped.

Exit codes: 0 everything embedded, 1 something missing or different, 2 cannot read input (including a
damaged part inside the deck, such as a bad CRC).
"""
from __future__ import annotations

import argparse
import hashlib
import posixpath
import re
import sys
import zipfile
import zlib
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
CLIP_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")   # cut_clips.py's names; leaves out p02.incomplete / p02.partial
SLIDE_PART = re.compile(r"ppt/slides/slide(\d+)\.xml")
# The text templates/deck_helpers.js addAnimation() puts in the player box when the clip file is missing.
PLACEHOLDER = "動畫片段待產生"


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


def placeholders(root: ElementTree.Element) -> list[str]:
    """Text of every paragraph on the slide that still carries the missing-clip placeholder."""
    found = []
    for paragraph in root.iter(f"{{{NS['a']}}}p"):
        text = "".join(node.text or "" for node in paragraph.iter(f"{{{NS['a']}}}t"))
        if PLACEHOLDER in text:
            found.append(text.strip())
    return found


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


def compare(archive: zipfile.ZipFile, clips: Path, names: list[str], only_named: bool) -> list[str]:
    """List every slide's media, then compare each clip and poster with what the deck embeds; returns the problems."""
    failures: list[str] = []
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
        for text in placeholders(parse_xml(archive.read(part))):
            failures.append(f"第 {page} 頁還是動畫佔位框（{text}）：片段沒有嵌進去，剪好片段後重建簡報")
        media = sorted({(item.kind, item.target, item.external) for item in relations.values()
                        if item.kind in MEDIA_KINDS})
        if not media:
            continue
        print(f"第 {page} 頁（{part}）")
        for kind, target, external in media:
            label = "影片" if kind in ("video", "media") else "圖片"
            detail = "外部連結，未內嵌" if external else f"sha256 {(digest(target) or '檔案不在簡報內')[:12]}"
            print(f"  {label}（{kind}）{target}  {detail}")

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
            elif id(item) not in matched and not only_named:
                print(f"注意：第 {page} 頁的影片 {', '.join(item.media)} 不在片段資料夾裡")
    return failures


def main() -> int:
    for stream in (sys.stdout, sys.stderr):  # never crash printing Chinese names on a console that cannot show them
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pptx")
    parser.add_argument("clips", help="cut_clips.py 的輸出資料夾（含 <名稱>.mp4 與 <名稱>.png）")
    parser.add_argument("--names", nargs="+",
                        help="對照表裡要嵌的剪輯名（例如 p03 p06 p09）；資料夾裡少了哪一個就回報。不給時檢查資料夾內"
                             "檔名只有英數字、底線與連字號的 .mp4（不含 .incomplete／.partial）")
    args = parser.parse_args()
    deck = Path(args.pptx).expanduser().resolve()
    clips = Path(args.clips).expanduser().resolve()
    try:
        if not clips.is_dir():
            raise ValueError(f"找不到片段資料夾：{clips}")
        names = args.names or sorted(item.stem for item in clips.glob("*.mp4") if CLIP_NAME.fullmatch(item.stem))
        if not names:
            raise ValueError(f"片段資料夾裡沒有 .mp4：{clips}")
        archive = zipfile.ZipFile(deck)
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        print(f"無法讀取：{error}", file=sys.stderr)
        return 2

    try:
        with archive:
            failures = compare(archive, clips, names, only_named=bool(args.names))
    except (KeyError, ElementTree.ParseError, zipfile.BadZipFile, zlib.error, EOFError, OSError) as error:
        # a damaged part (bad CRC, cut-off deflate data) or a slide that is not valid XML
        print(f"讀不出來（簡報裡的檔或片段檔可能損壞）：{error}", file=sys.stderr)
        return 2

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

The timing comes from the index.html of the folder the silent render sits in (the twin made by
make_silent.py, `<twin>/renders/silent.mp4`). That index.html must really be silent (no audio, no
captions), the folder must not be an unfinished copy (`.copying-` / `.incomplete-` in its name), and
its frame times must match --project's, and the files the film is made of must still be what they were
when the twin was made: make_silent.py notes in the twin's `.silent-twin.json` the SHA-256 of index.html
(in its silent form: a narration-only change does not count) and of every project file the reference check
reaches (compositions, stylesheets, images, scripts, fonts, video); a file that differs or cannot be read
now stops the run (rebuild the twin and render again), each reported as such. Files that scripts load at
run time are not in the record. A twin without that record is refused too.
A render inside --project itself (the narrated film) and a file marked `.incomplete` are refused.
Before anything is cut, the render's length is compared with the twin's #root data-duration (more than
0.1 s apart stops the run: a short or stale render gives short or empty clips). Clips and posters are
written as `<name>.partial.mp4/.png`; ffprobe measures each clip's length and frame count, and only
when every clip passes do they get their real names. On a mismatch, an error, Ctrl-C (SIGINT) or
SIGTERM, every file this run wrote is renamed `<name>.incomplete.<ext>` (nothing is deleted); a run
killed outright (SIGKILL) leaves `.partial` files, which the next run refuses to work over.
The table shows the measured length and the poster second actually used. A poster given in seconds
must fall inside the clip.

Adapted from mathruffian-dot/soil-motion-deck (MIT). Existing output files are preserved.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import signal
import subprocess
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from project_html import TWIN_RECORD, a_scenes, changed_since_twin, replace_unprintable, root_duration, silent_markup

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


LENGTH_TOLERANCE = 0.1   # seconds


@dataclass
class Probe:
    duration: float
    frames: int | None
    fps: float | None
    has_audio: bool


def probe(path: Path) -> Probe:
    """Length, video frame count, frame rate and whether there is an audio stream, as ffprobe reports them."""
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-count_packets", "-show_entries",
         "format=duration:stream=codec_type,nb_read_packets,avg_frame_rate,r_frame_rate", "-of", "json", str(path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError(f"ffprobe 讀不了 {path.name}：{result.stderr.strip()[-500:]}")
    data = json.loads(result.stdout or "{}")
    streams = data.get("streams") or []
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    if video is None:
        raise RuntimeError(f"{path.name} 沒有影像串流")
    fps = None
    for key in ("avg_frame_rate", "r_frame_rate"):
        try:
            rate = Fraction(video.get(key) or "0/0")
        except (ValueError, ZeroDivisionError):
            continue
        if rate > 0:
            fps = float(rate)
            break
    try:
        frames = int(video.get("nb_read_packets"))
    except (TypeError, ValueError):
        frames = None
    try:
        duration = float((data.get("format") or {}).get("duration"))
    except (TypeError, ValueError):
        raise RuntimeError(f"ffprobe 量不到 {path.name} 的長度") from None
    return Probe(duration, frames, fps, any(s.get("codec_type") == "audio" for s in streams))


class Interrupted(Exception):
    """SIGTERM arrived while clips were being written."""


def stop_on_sigterm(signum, frame):
    raise Interrupted(f"收到結束訊號（{signal.Signals(signum).name}）")


def twin_folder(video: Path) -> Path | None:
    """The project the silent render came from: the nearest folder above the video that holds an index.html."""
    for folder in list(video.parents)[:4]:
        if (folder / "index.html").is_file():
            return folder
    return None


def set_aside(paths: list[Path]) -> list[Path]:
    """Rename files this run wrote to `<name>.incomplete<ext>` (or -2, -3 ...), so no later step takes them."""
    moved = []
    for path in paths:
        if not path.is_file():
            continue
        stem = path.stem[:-len(".partial")] if path.stem.endswith(".partial") else path.stem
        target = path.with_name(f"{stem}.incomplete{path.suffix}")
        number = 1
        while target.exists():
            number += 1
            target = path.with_name(f"{stem}.incomplete-{number}{path.suffix}")
        path.rename(target)
        moved.append(target)
    return moved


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


def poster_problem(poster: str, length: float | None = None) -> str | None:
    """Why a poster position is unusable, or None: last, first, or a finite number of seconds inside the clip."""
    if poster in ("last", "first"):
        return None
    try:
        seconds = float(poster)
    except ValueError:
        return "要是 last、first 或秒數"
    # float() also takes "nan" and "inf"; nan would reach FFmpeg as "-ss nan" after the clip is written.
    if not math.isfinite(seconds):
        return "秒數要是一般數字（不能是 nan 或 inf）"
    if seconds < 0 or (length is not None and seconds >= length):
        return f"秒數要在片段裡（0 到 {length:.2f} 秒之前）" if length is not None else "秒數不能是負的"
    return None


def poster_seek(poster: str, length: float) -> tuple[list[str], str]:
    """FFmpeg seek arguments for the poster frame, and the second of the clip it is taken at (for the table)."""
    if poster == "last":
        return ["-sseof", "-0.1"], f"{max(length - 0.1, 0):.2f}s"   # 0.1 s before the end of the measured clip
    if poster == "first":
        return ["-ss", "0"], "0.00s"
    seconds = min(float(poster), max(length - 0.1, 0))   # the last 0.1 s may hold no frame to grab
    return ["-ss", f"{seconds:.3f}"], f"{seconds:.2f}s"


def main() -> int:
    replace_unprintable()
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
        if ".incomplete" in video.name:
            raise ValueError(f"{video.name} 被標成不完整（hf_cli.py 或上一輪剪片標的），不能拿來剪；照第 5 步重算靜音版")
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            raise ValueError("需要安裝 FFmpeg（含 ffprobe）並加入 PATH")
        twin = twin_folder(video)
        if twin is None:
            raise ValueError(f"找不到這支靜音影片所在的孿生資料夾（上層要有 index.html）：{video}；"
                             "照第 5 步把靜音版算到孿生資料夾的 renders/ 裡")
        project_page = (project / "index.html").read_text(encoding="utf-8")
        if twin == project:
            _, audio, captions = silent_markup(project_page)
            if audio == 0 and captions == 0:
                raise ValueError(f"--project 給的 {project.name} 沒有旁白也沒有字幕，像是孿生版；--project 要給原專案"
                                 "（有旁白字幕的那個），--video 給孿生資料夾裡 renders/ 的靜音版")
            raise ValueError(f"{video.name} 在原專案資料夾裡，是有旁白和字幕的原片；先用 make_silent.py 建孿生版、"
                             "在孿生資料夾裡算靜音版再剪")
        unfinished = [part for part in video.relative_to(twin).parent.parts + (twin.name,)
                      if ".incomplete-" in part or ".copying-" in part]
        if unfinished:
            raise ValueError(f"{twin.name} 是沒做完的靜音複本（make_silent.py 失敗或還在複製），不能拿來剪；"
                             "重跑 make_silent.py 建新的孿生版")
        scenes = read_scenes(project_page)
        page = (twin / "index.html").read_text(encoding="utf-8")
        _, twin_audio, twin_captions = silent_markup(page)
        if twin_audio or twin_captions:
            raise ValueError(f"{twin.name} 的 index.html 還有 {twin_audio} 組音軌、{twin_captions} 個字幕區塊，不是靜音版；"
                             "用 make_silent.py 建孿生版、在那裡算靜音版再剪")
        twin_scenes = read_scenes(page)
        if twin_scenes != scenes:
            changed = next((f"{a[0]} {a[1]:.2f}–{a[2]:.2f} 秒 ≠ 孿生版 {b[0]} {b[1]:.2f}–{b[2]:.2f} 秒"
                            for a, b in zip(scenes, twin_scenes) if a != b), "影片格數量不同")
            raise ValueError(f"原專案和孿生版 {twin.name} 的影片格時間不同（{changed}）：原專案在建孿生版之後改過；"
                             "用 make_silent.py --out <新路徑> 重建孿生版、重算靜音版再剪")
        comparison = changed_since_twin(project, twin)
        if comparison is None:
            raise ValueError(f"{twin.name} 裡沒有可用的 {TWIN_RECORD}（建孿生版時記下的內容紀錄，可能是舊版 make_silent.py 建的），"
                             "分不出影片改過沒有；用 make_silent.py --out <新路徑> 重建孿生版、重算靜音版再剪")
        unreadable, different = comparison
        if unreadable or different:
            listed = lambda files: "、".join(files[:5]) + (" 等" if len(files) > 5 else "")  # noqa: E731
            parts = ([f"原專案裡讀不到（不見了、雲端還沒下載或沒有權限）：{listed(unreadable)}"] if unreadable else []) \
                + ([f"原專案在建孿生版 {twin.name} 之後內容改了：{listed(different)}"] if different else [])
            raise ValueError("；".join(parts) + "；用 make_silent.py --out <新路徑> 重建孿生版、重算靜音版再剪")
        if not scenes:
            raise ValueError("index.html 中找不到動畫格的時間資料")
        mappings = [parse_map(entry, args.poster) for entry in args.map]
        names = [name for name, _, _ in mappings]
        if len(names) != len(set(names)):
            raise ValueError("映射中有重複輸出名稱，請每頁使用不同名稱")
        if output.exists() and not output.is_dir():
            raise ValueError(f"輸出路徑不是資料夾：{output}")
        conflicts = [output / f"{name}{middle}.{suffix}" for name in names for middle in ("", ".partial")
                     for suffix in ("mp4", "png") if (output / f"{name}{middle}.{suffix}").exists()]
        if conflicts:
            raise FileExistsError("輸出已存在（.partial 是上一輪被中斷留下的），為避免覆寫而停止，先移走：\n"
                                  + "\n".join(map(str, conflicts)))
        known = {frame for frame, _, _ in scenes}
        # Check every frame name and poster value before encoding, so a typo never leaves half the clips behind.
        for name, frame, poster in mappings:
            if frame not in known:
                raise ValueError(f"影片格 {frame} 不存在；可用格：{', '.join(sorted(known))}")
            start, end = isolated_span(scenes, frame)
            problem = poster_problem(poster, end - start)
            if problem:
                raise ValueError(f"{name} 的封面位置{problem}：{poster}")
        # The render must be the film index.html describes: a short or stale render cuts short or empty clips.
        source = probe(video)
        expected = root_duration(page) or max(end for _, _, end in scenes)
        if abs(source.duration - expected) > LENGTH_TOLERANCE:
            raise ValueError(f"靜音影片長 {source.duration:.2f} 秒，index.html 的影片是 {expected:.2f} 秒，差超過 "
                             f"{LENGTH_TOLERANCE} 秒：可能算錯專案、算到一半，或影片改過後沒重算；重算靜音版再剪")
    except (OSError, ValueError, RuntimeError) as error:
        print(error, file=sys.stderr)
        return 2

    written: list[Path] = []          # .partial files, then real names once they are in place
    staged: list[tuple[Path, Path]] = []
    previous_handler = signal.signal(signal.SIGTERM, stop_on_sigterm)
    try:
        output.mkdir(parents=True, exist_ok=True)
        print(f"{'檔名':<10}{'影片格':<22}{'起始':>8}{'結束':>8}{'實測秒數':>8}  封面")
        for name, frame, poster in mappings:
            start, end = isolated_span(scenes, frame)
            duration = end - start
            clip = output / f"{name}.partial.mp4"
            poster_file = output / f"{name}.partial.png"
            written += [clip, poster_file]
            staged += [(clip, output / f"{name}.mp4"), (poster_file, output / f"{name}.png")]
            run_ffmpeg(["-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-i", str(video), "-an",
                        "-c:v", "libx264", "-crf", str(args.crf), "-preset", "slow",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(clip)])
            measured = probe(clip)
            wanted_frames = round(duration * source.fps) if source.fps else None
            if (abs(measured.duration - duration) > LENGTH_TOLERANCE or measured.has_audio
                    or (wanted_frames is not None and measured.frames is not None
                        and abs(measured.frames - wanted_frames) > 1)):
                raise RuntimeError(
                    f"{name}：剪出 {measured.duration:.2f} 秒、{measured.frames} 格"
                    f"{'、有音軌' if measured.has_audio else ''}，應為 {duration:.2f} 秒"
                    + (f"、約 {wanted_frames} 格" if wanted_frames is not None else "") + "（靜音影片可能不完整）")
            seek, shown = poster_seek(poster, measured.duration if poster == "last" else duration)
            run_ffmpeg([*seek, "-i", str(clip), "-frames:v", "1", "-update", "1", str(poster_file)])
            if not poster_file.is_file() or poster_file.stat().st_size == 0:
                raise RuntimeError(f"封面輸出失敗：{poster_file}")
            print(f"{name:<10}{frame:<22}{start:>8.2f}{end:>8.2f}{measured.duration:>7.2f}s  {shown}")
        # Every clip measured right: only now do the files get the names the deck and the checks use.
        for partial, final in staged:
            if final.exists():
                raise FileExistsError(f"{final} 在剪片途中出現，為避免覆寫而停止")
        for partial, final in staged:
            partial.rename(final)
            written.append(final)
    except (OSError, ValueError, RuntimeError, KeyboardInterrupt, Interrupted) as error:
        interrupted = isinstance(error, (KeyboardInterrupt, Interrupted))
        print(("中斷了：" if interrupted else "") + (str(error) or error.__class__.__name__), file=sys.stderr)
        moved = set_aside(written)
        if moved:
            print("這次寫出的檔已改名、不要拿來用（沒有刪除）：\n" + "\n".join(f"  {path}" for path in moved),
                  file=sys.stderr)
        if isinstance(error, KeyboardInterrupt):
            return 130
        return 143 if interrupted else 2
    finally:
        signal.signal(signal.SIGTERM, previous_handler)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_CUT_CLIPS_PY_D42D93B593

# soil-motion-deck/scripts/export_thumbs.ps1
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/export_thumbs.ps1")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/export_thumbs.ps1" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_EXPORT_THUMBS_PS1_D7D4F41788'
# Export PPTX slide images through PowerPoint for accurate fonts and video posters.
# PowerPoint runs as one instance: New-Object attaches to a PowerPoint the person already has open. So this
# script only closes the deck it opened, and quits PowerPoint only when it started PowerPoint itself and no
# other presentation is open. (Written from the code, not run on Windows: there is no Windows machine here.)
# Messages are ASCII only: Windows PowerShell 5.1 reads a .ps1 without a byte-order mark in the ANSI code page.
param([string]$Pptx, [string]$OutDir, [int]$Width = 1280)
$ErrorActionPreference = "Stop"
if (-not (Test-Path -LiteralPath $Pptx -PathType Leaf)) {
  throw "Deck not found: $Pptx"
}
if (Test-Path -LiteralPath $OutDir) {
  if (Get-ChildItem -LiteralPath $OutDir -Force | Where-Object { $_.Name -like "slide*.png" }) {
    throw "Output folder already holds slide images, not overwriting: $OutDir"
  }
} else {
  New-Item -ItemType Directory -Path $OutDir | Out-Null
}
$wasRunning = $null -ne (Get-Process -Name POWERPNT -ErrorAction SilentlyContinue)
$pp = New-Object -ComObject PowerPoint.Application
$pres = $null
try {
  $full = (Resolve-Path -LiteralPath $Pptx).Path
  # If the person already has this deck open, Open() may hand back their copy, and Close() below would drop their
  # unsaved changes without asking. Stop instead.
  foreach ($open in $pp.Presentations) {
    if ($open.FullName -ieq $full) {
      throw "This deck is already open in PowerPoint; save and close it, then run again: $full"
    }
  }
  # ReadOnly, not Untitled, no window
  $pres = $pp.Presentations.Open($full, $true, $false, $false)
  $height = [int]($Width * 9 / 16)
  $digits = [Math]::Max(2, $pres.Slides.Count.ToString().Length)
  for ($i = 1; $i -le $pres.Slides.Count; $i++) {
    $target = Join-Path (Resolve-Path -LiteralPath $OutDir).Path (("slide{0:D" + $digits + "}.png") -f $i)
    $pres.Slides.Item($i).Export($target, "PNG", $Width, $height)
  }
  "Exported $($pres.Slides.Count) slides"
} finally {
  if ($null -ne $pres) {
    $pres.Close()
  }
  if (-not $wasRunning -and $pp.Presentations.Count -eq 0) {
    $pp.Quit()
  }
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

  python3 keynote_check.py <deck.pptx> <new or empty output folder>

Only the document this run opened is touched:
  - When Keynote is not running, the script starts it first and waits until its list of open documents stops
    changing (three polls in a row the same AND at least 10 seconds after Keynote reports it is running: it may reopen the
    person's documents on launch), and only then notes the documents already open. When Keynote was already
    running, two polls in a row the same are enough.
  - After opening the deck it waits for exactly one document that was not open before, whose name is the deck's
    file name or its name without ".pptx" (Keynote names an imported PPTX after the file; both sides are compared
    in Unicode NFC, since file names on macOS may come decomposed), and that has no file yet (`file of d` is missing
    value: an import that was never saved; a person's own "lesson.key" reopened late has a file). Once found, the
    document list must stay the same for two more polls with that document still the only match; if a second
    matching document appears at any point before the export, the script stops without touching anything.
    A new document with any other name (one the person opens meanwhile, or one Keynote restores late) is never
    touched. The document must also have as many slides as the PPTX (counted from ppt/presentation.xml's
    sldIdLst); while either count cannot be read, no document is taken and the script stops at the timeout.
    Measured 2026-12-21: the slide count can be read while the import-warnings window is still open.
    Known limit: an unsaved import with the deck's name AND the same slide count, left open by an earlier run that
    was killed, which Keynote reopens only after that 10-second / three-poll wait and still two or more polls before
    this run's own import shows up, is still taken (exported and closed unsaved); this run's own import then stays
    open. With a new file name each round (as the skill asks) that old import holds the same content, so the result
    is one extra document left open.
  - Every later step names that document by its id; the script never works on "the front document".
  - If the deck cannot be opened (`open` fails) it stops at once instead of waiting.
  - If no single matching document appears, it stops without exporting or closing anything.
  - If the export fails, it still closes the document it opened (without saving).
  - If it started Keynote itself and no document is left open at the end, it quits Keynote again.
  - On SIGTERM, SIGHUP or Ctrl-C it closes the document it has already confirmed as its own (unsaved) and stops;
    before that point it touches nothing. Exit 143 / 129 / 130.
  - --timeout must be at least 25 seconds (the 10-second wait after a launch plus time to import); a wait that
    runs out is reported as such, not as a permission problem.
Measured 2026-12-21 (Keynote Creator Studio): opening a PPTX always converts it into a new document, even when the
same PPTX is already open, so a deck the person has open stays open and unchanged; documents have an `id`. When the
same PPTX is already open, the new copy is named "<name>2" (then 3 ...): that name is not the deck's, so the script
stops without touching anything and leaves that extra copy open for the person to close; close the open copy first.
Keynote keeps one import-warnings window: opening another PPTX replaces the previous document's warnings window.

The output folder must be new or empty (Keynote writes slide images into it and the page count is read from it).

Which Keynote: macOS ships the new Keynote as "Keynote Creator Studio" (bundle id com.apple.Keynote, 15.x) and may
still have the older "Keynote" (com.apple.iWork.Keynote, 14.x), which stops on "needs the new Keynote" for these
decks. This script drives the new one and only falls back to the old one when it is the only copy.

Import warnings: Keynote opens a window titled "警告 – <document name>" / "Warnings – <document name>" (U+2013 en
dash) for these decks. Measured 2026-11-27:
  - the slide text names GenSeki by its Windows-style family names ("GenSekiGothic2 TW M" / "... H", the names
    PowerPoint looks up), which Keynote lists as missing even though it then uses the installed GenSekiGothic2TW-M/-H;
  - Calibri / 新細明體 (upstream's theme fonts, used only by empty placeholders) are listed when the Microsoft Office
    fonts are not installed in ~/Library/Fonts;
  - a slide with a movie gets "the poster frame may look different".
So instead of trusting the warning, the script reads the font of every non-empty text box from Keynote and checks
that each one is installed; text it cannot read a font for fails the check. The script closes only the warnings
window whose title names the document it opened, and only after it has identified that document (a document of the
person's called "警告…" is never clicked). Closing it goes through System Events, which needs the terminal or agent
to be allowed in System Settings → Privacy & Security → Accessibility (and Automation for Keynote); a person allows
it once.

Exit status: 0 when every slide exported and every font the text uses is installed and readable; 1 otherwise.
"""
import argparse
import re
import signal
import subprocess
import sys
import time
import unicodedata
import zipfile
from pathlib import Path
from xml.etree import ElementTree

NEW, OLD = "com.apple.Keynote", "com.apple.iWork.Keynote"
POLL_SECONDS = 2


def installed(bundle_id: str) -> bool:
    r = subprocess.run(["mdfind", f"kMDItemCFBundleIdentifier == '{bundle_id}'"], capture_output=True, text=True)
    return bool(r.stdout.strip())


def osa(script: str, timeout: int = 120) -> subprocess.CompletedProcess:
    """Run one AppleScript. A call that hangs (for example on a permission prompt nobody answers) comes back as a
    failure with exit code 124 instead of a traceback, so the caller's own stop message is printed."""
    try:
        return subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(["osascript"], 124, "", f"osascript 超過 {timeout} 秒沒有回應")


def applescript_text(value: str) -> str:
    """`value` as an AppleScript string literal (a path or id with a quote or backslash stays one string)."""
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def is_running(bundle: str) -> bool | None:
    """Whether Keynote runs now (asking does not start it); None when it cannot be asked."""
    r = osa(f'return application id "{bundle}" is running', timeout=30)
    if r.returncode:
        return None
    return r.stdout.strip() == "true"


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def documents(bundle: str) -> list[tuple[str, str, bool]] | None:
    """(id, name, unsaved) of the documents open in Keynote now ([] when it is not running); None when it cannot
    be asked. `unsaved` is True only when `file of d` is missing value (measured 2026-12-21: an imported PPTX)."""
    r = osa(f'''if application id "{bundle}" is running then
  tell application id "{bundle}"
    set out to ""
    repeat with d in documents
      set unsaved to "0"
      try
        if (file of d) is missing value then set unsaved to "1"
      end try
      set out to out & (id of d) & tab & (name of d) & tab & unsaved & linefeed
    end repeat
    return out
  end tell
end if
return ""''', timeout=30)
    if r.returncode:
        return None
    found = []
    for line in r.stdout.splitlines():
        identifier, _, rest = line.partition("\t")
        name, _, unsaved = rest.rpartition("\t") if rest.count("\t") else (rest, "", "0")
        if identifier.strip():
            found.append((identifier.strip(), name.strip(), unsaved.strip() == "1"))
    return found


LAUNCH_SETTLE_POLLS, LAUNCH_SETTLE_SECONDS = 3, 10
MINIMUM_TIMEOUT = LAUNCH_SETTLE_SECONDS + 15


class SettleTimeout(Exception):
    """The document list kept changing until the deadline."""


class Interrupted(Exception):
    """SIGTERM or SIGHUP arrived."""

    def __init__(self, signum: int):
        super().__init__(f"收到結束訊號（{signal.Signals(signum).name}）")
        self.code = 128 + signum


def stop_on_signal(signum, frame):
    raise Interrupted(signum)


OWNED: dict[str, str | None] = {"document": None}   # the document confirmed as this run's, until it is closed


def settled_documents(bundle: str, deadline: float, polls: int = 2, seconds: float = 0,
                      since: float | None = None) -> list[tuple[str, str, bool]] | None:
    """The open documents once `polls` polls in a row agree and at least `seconds` have passed since `since`
    (Keynote may still be reopening documents after a launch); None when Keynote cannot be asked; SettleTimeout
    when the deadline comes first."""
    since = time.time() if since is None else since
    history: list[list[tuple[str, str, bool]]] = []
    while time.time() < deadline:
        current = documents(bundle)
        if current is None:
            return None
        history.append(sorted(current))
        if len(history) >= polls and all(item == history[-1] for item in history[-polls:]) \
                and time.time() - since >= seconds:
            return current
        time.sleep(POLL_SECONDS)
    raise SettleTimeout


def deck_candidates(current: list[tuple[str, str, bool]], before: set[str], names: set[str]) -> list[tuple[str, str]]:
    """New, unsaved documents named after the deck (names compared in NFC)."""
    return [(identifier, name) for identifier, name, unsaved in current
            if identifier not in before and unsaved and nfc(name) in names]


PRESENTATION_NS = "{http://schemas.openxmlformats.org/presentationml/2006/main}"


def pptx_slide_count(deck: Path) -> int | None:
    """Slides listed in the PPTX's ppt/presentation.xml (sldIdLst); None when that cannot be read."""
    try:
        with zipfile.ZipFile(deck) as archive:
            data = archive.read("ppt/presentation.xml")
        if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
            return None
        root = ElementTree.fromstring(data)
    except (OSError, KeyError, zipfile.BadZipFile, ElementTree.ParseError):
        return None
    listing = root.find(f"{PRESENTATION_NS}sldIdLst")
    return len(listing.findall(f"{PRESENTATION_NS}sldId")) if listing is not None else 0


def slide_count(bundle: str, document: str) -> int | None:
    """Slides Keynote reports for the document; None when it cannot say."""
    r = osa(f'tell application id "{bundle}" to count of slides of document id {applescript_text(document)}',
            timeout=30)
    text = r.stdout.strip()
    return int(text) if r.returncode == 0 and text.isdigit() else None


def document_ready(bundle: str, document: str) -> bool:
    count = slide_count(bundle, document)
    return count is not None and count > 0


def close_warnings(bundle: str, name: str) -> bool:
    """Close the import-warnings window of the document called `name` (and no other window). True if one closed."""
    titles = [applescript_text(prefix + " \u2013 " + name) for prefix in ("警告", "Warnings")]
    r = osa(f'''tell application "System Events"
  tell (first process whose bundle identifier is "{bundle}")
    set closed to 0
    repeat with w in (windows whose name is {titles[0]} or name is {titles[1]})
      try
        click (first button of w whose subrole is "AXCloseButton")
        set closed to closed + 1
      end try
    end repeat
    return closed
  end tell
end tell''', timeout=30)
    return r.returncode == 0 and r.stdout.strip() not in ("", "0")


def close_document(bundle: str, document: str) -> None:
    osa(f'tell application id "{bundle}" to close document id {applescript_text(document)} saving no', timeout=60)


def quit_if_idle(bundle: str) -> None:
    """Quit Keynote when no document is open (used only when this run started it)."""
    if documents(bundle) == []:
        osa(f'tell application id "{bundle}" to quit', timeout=60)


def export_script(bundle: str, document: str, out: Path, timeout: int) -> str:
    """AppleScript that reports movies, fonts and unreadable text of `document`, exports its slides into `out` and
    closes it unsaved. Output: "<slide>:<movies> ..." / fonts joined by "|" / "<text boxes>:<boxes without a font>"."""
    return f'''with timeout of {timeout} seconds
  tell application id "{bundle}"
    set d to document id {applescript_text(document)}
    set report to ""
    set fontsUsed to {{}}
    set textCount to 0
    set unreadable to 0
    repeat with i from 1 to (count of slides of d)
      set report to report & i & ":" & (count of movies of slide i of d) & " "
      repeat with t in (text items of slide i of d)
        set s to ""
        try
          set s to (object text of t) as text
        end try
        if s is not "" then
          set textCount to textCount + 1
          try
            set f to font of object text of t
            if fontsUsed does not contain f then set end of fontsUsed to f
          on error
            set unreadable to unreadable + 1
          end try
        end if
      end repeat
    end repeat
    export d to POSIX file {applescript_text(str(out))} as slide images with properties {{image format:PNG, skipped slides:false}}
    close d saving no
    set AppleScript's text item delimiters to "|"
    return report & linefeed & (fontsUsed as text) & linefeed & textCount & ":" & unreadable
  end tell
end timeout'''


def installed_fonts(names: list[str]) -> dict[str, bool] | None:
    """PostScript name -> whether macOS can load it (the same lookup Keynote uses); None when the lookup itself
    failed or hung (then the fonts cannot be confirmed, which is not a pass either)."""
    if not names:
        return {}
    js = 'function run(a){ObjC.import("AppKit");return a.map(n=>n+"\\t"+($.NSFont.fontWithNameSize(n,12).isNil()?0:1)).join("\\n")}'
    try:
        r = subprocess.run(["osascript", "-l", "JavaScript", "-e", js, *names], capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return None
    if r.returncode:
        return None
    found = dict(line.rsplit("\t", 1) for line in r.stdout.splitlines() if "\t" in line)
    return {n: found.get(n) == "1" for n in names}


def open_and_export(bundle: str, deck: Path, out: Path, deadline: float, timeout: int, launched: bool):
    """Open the deck, find its document, export it and close it. Returns an exit code on failure, or the export's
    osascript result and whether a warnings window was closed."""
    try:
        if launched:
            while time.time() < deadline and not is_running(bundle):
                time.sleep(POLL_SECONDS)
            running_since = time.time()   # the 10 seconds count from when Keynote says it is running
            before_documents = settled_documents(bundle, deadline, LAUNCH_SETTLE_POLLS, LAUNCH_SETTLE_SECONDS,
                                                 running_since)
        else:
            before_documents = settled_documents(bundle, deadline)
    except SettleTimeout:
        print(f"Keynote 的文件清單到 --timeout（{timeout} 秒）都還在變（可能還在重開上次的文件，或逾時設得太短），"
              "所以沒有開簡報、什麼都沒動；等 Keynote 開好後重跑，或把 --timeout 加長")
        return 1
    if before_documents is None:
        print("問不到 Keynote 目前開著哪些文件：第一次要在「系統設定 → 隱私權與安全性 → 自動化」允許這個終端機或 Agent"
              " 控制 Keynote，然後重跑（沒問到就不開簡報，免得動到別的文件）")
        return 1
    before = {identifier for identifier, *_ in before_documents}
    opened = subprocess.run(["open", "-b", bundle, str(deck)], check=False)
    if opened.returncode:
        print(f"Keynote 打不開這份簡報（open 結束碼 {opened.returncode}）；確認檔案是完整的 PPTX")
        return 1
    names = {nfc(deck.name), nfc(deck.stem)}
    expected_slides = pptx_slide_count(deck)   # None: never take a document, stop at the timeout
    warned, found, confirmed, steady, last = False, None, False, 0, None
    while time.time() < deadline:
        current = documents(bundle)
        if current is not None:
            candidates = deck_candidates(current, before, names)
            if len(candidates) > 1 or (found and any(candidate[0] != found[0] for candidate in candidates)):
                print("有兩份以上新開、同名、還沒存檔的文件，分不出哪一份是這次開的；什麼都沒動，請關掉多的那份再跑")
                return 1
            listing = sorted(current)
            # only a document with as many slides as the PPTX can be the deck (unknown counts never match)
            matching = [candidate for candidate in candidates if expected_slides is not None
                        and slide_count(bundle, candidate[0]) == expected_slides]
            if found is None and matching:
                found, steady, last = matching[0], 0, listing
            elif found is not None and not confirmed:
                steady, last = (steady + 1, last) if listing == last else (0, listing)
                # compare by id only: the name may switch between "lesson.pptx" and "lesson" while it imports
                confirmed = steady >= 2 and [candidate[0] for candidate in matching] == [found[0]]
            if found is not None:
                found = next((candidate for candidate in matching if candidate[0] == found[0]), found)
            if confirmed:
                if close_warnings(bundle, found[1]):
                    warned = True
                if document_ready(bundle, found[0]):
                    OWNED["document"] = found[0]
                    break
        time.sleep(POLL_SECONDS)
    else:
        if confirmed:
            close_document(bundle, found[0])   # confirmed ours; it never became ready
        if expected_slides is None:
            print(f"讀不到 {deck.name} 的頁數（ppt/presentation.xml），所以不認任何文件")
        print("沒有等到這次開的簡報（或同時多出兩份同名的，分不出哪一份；或頁數和 PPTX 不同）：Keynote 裡已經開著同一份簡報時，新開的會叫"
              "「<名稱>2」，腳本不認、也不動它，請先關掉舊的那份（和多出來的那份）再跑；第一次要在「系統設定 → 隱私權與安全性」的"
              "「自動化」與「輔助使用」允許這個終端機或 Agent 控制 Keynote；或 Keynote 停在要人處理的對話框（例如要用新版），"
              "在畫面上處理後重跑。其他已開的 Keynote 文件都沒有動")
        return 1
    document, name = found
    out.mkdir(parents=True, exist_ok=True)
    r = osa(export_script(bundle, document, out, timeout), timeout=timeout + 30)
    if r.returncode:
        close_document(bundle, document)   # the export stopped before its own "close d saving no"
        OWNED["document"] = None
        print("Keynote 匯出失敗：" + (r.stderr.strip() or "（沒有訊息）"))
        return 1
    OWNED["document"] = None   # the export script closed it
    warned = close_warnings(bundle, name) or warned   # the warnings window can outlive the closed document
    return r, warned


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("deck", type=Path)
    ap.add_argument("out", type=Path, help="new or empty folder for the slide images")
    ap.add_argument("--timeout", type=int, default=600, help="seconds to wait for Keynote (large decks convert slowly)")
    a = ap.parse_args(argv)
    if a.timeout < MINIMUM_TIMEOUT:
        ap.error(f"--timeout 至少要 {MINIMUM_TIMEOUT} 秒：Keynote 沒在跑時要先等 {LAUNCH_SETTLE_SECONDS} 秒讓它開好，"
                 "還要時間匯入簡報")
    if sys.platform != "darwin":
        print("只給 macOS；其他系統用 PowerPoint 或 LibreOffice 檢查")
        return 1
    deck, out = a.deck.expanduser().resolve(), a.out.expanduser().resolve()
    if not deck.is_file():
        print(f"找不到簡報：{deck}")
        return 1
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        print(f"輸出資料夾已有檔案（或不是資料夾），請指定新的或空的資料夾：{out}")
        return 1
    bundle = NEW if installed(NEW) else OLD if installed(OLD) else None
    if not bundle:
        print("這台沒有 Keynote；從 App Store 裝新版 Keynote，或改用 LibreOffice 的縮圖檢查")
        return 1
    if bundle == OLD:
        print("只找到舊版 Keynote（14.x）：它可能說要用新版才打不開這份簡報，請先從 App Store 更新 Keynote")
    deadline = time.time() + a.timeout
    was_running = is_running(bundle)
    if was_running is None:
        print("問不到 Keynote 有沒有在跑：第一次要在「系統設定 → 隱私權與安全性 → 自動化」允許這個終端機或 Agent"
              " 控制 Keynote，然後重跑")
        return 1
    if not was_running:
        started = subprocess.run(["open", "-g", "-b", bundle], check=False)
        if started.returncode:
            print(f"開不了 Keynote（open 結束碼 {started.returncode}）")
            return 1
    OWNED["document"] = None
    previous = {number: signal.signal(number, stop_on_signal) for number in (signal.SIGTERM, signal.SIGHUP)}
    try:
        result = open_and_export(bundle, deck, out, deadline, a.timeout, launched=not was_running)
    except (Interrupted, KeyboardInterrupt) as error:
        mine = OWNED["document"]
        if mine:
            close_document(bundle, mine)   # confirmed as this run's import: close it unsaved
        print(f"中斷了（{error or 'Ctrl-C'}）："
              + ("已關掉這次開的簡報文件。" if mine else "還沒認定這次開的文件，Keynote 裡什麼都沒動。"))
        return 130 if isinstance(error, KeyboardInterrupt) else error.code
    finally:
        for number, handler in previous.items():
            signal.signal(number, handler)
        if not was_running:
            quit_if_idle(bundle)   # this run started Keynote: leave it as it was when nothing else is open
    if isinstance(result, int):
        return result
    r, warned = result
    movie_line, _, rest = r.stdout.strip().partition("\n")
    font_line, _, count_line = rest.partition("\n")
    movies = {int(k): int(v) for k, v in (p.split(":") for p in movie_line.split())}
    counted = re.fullmatch(r"(\d+):(\d+)", count_line.strip())
    text_boxes, unreadable = (int(counted.group(1)), int(counted.group(2))) if counted else (None, 0)
    looked_up = installed_fonts([f for f in font_line.strip().split("|") if f])
    fonts = looked_up or {}
    pngs = sorted(out.glob("*.png"))
    print(f"Keynote（{bundle}）匯出 {len(pngs)} 頁到 {out}")
    if warned:
        print("  Keynote 開檔時跳出匯入警告，已關掉；警告會把源石黑體列成遺失（簡報用 PowerPoint 認的字型名，Keynote 實際仍用已安裝的"
              "源石黑體），沒裝 Office 字型時也會列 Calibri／新細明體，有影片的頁會提示封面可能不同。實際用的字型看下一行")
    missing = [f for f, ok_font in fonts.items() if not ok_font]
    print("  文字實際用的字型：" + ("、".join(f"{f}（{'已安裝' if ok_font else '沒裝'}）" for f, ok_font in fonts.items()) or "（讀不到）"))
    for i, n in sorted(movies.items()):
        print(f"  第 {i} 頁：{n} 個影片")
    # No count line means the text could not be inspected at all: without fonts that is not a pass either.
    unread = (not fonts) if text_boxes is None else (text_boxes > 0 and (not fonts or unreadable > 0))
    ok = len(pngs) == len(movies) and not missing and not unread and looked_up is not None
    if looked_up is None:
        print("無法確認字型：查字型的 osascript 失敗或沒有回應（權限或系統問題，不代表字型沒裝）；不能算通過")
    if len(pngs) != len(movies):
        print("匯出的頁數和簡報頁數不同")
    if missing:
        print("有文字用到這台沒裝的字型，Keynote 會用替代字型顯示：" + "、".join(missing))
    if unread:
        print(f"有 {unreadable or text_boxes or '一些'} 個文字框讀不到字型，無法確認字型；不能算通過")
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
--check-only runs after code-animation-video's `explainer_build.py build` (captions, then
assemble: frames reach index.html only then) and before the first draft.
Exit codes: 0 ready (A mode) or twin built; 2 stopped (B mode, broken timing data, the output
already exists, a file could not be copied, or a file the film points at is missing); 3 not
assembled yet (build first, then check again); 4 no readable index.html in --project.

The copy goes into a new sibling folder `<twin>.copying-<time>-<random>` (made by tempfile.mkdtemp, so it
never collides with another run's) first and only becomes `<twin>` after
the audio and captions are out and every file index.html and its frames point at is there. When
something fails, that folder is renamed `<twin>.incomplete-<time>-<random>` and left in place (nothing is
deleted), so a half copy that still talks is never mistaken for the twin. Ctrl-C (exit 130), SIGTERM
(143) and SIGHUP (129) rename it the same way; a signal that arrives after the twin got its name counts
as done (exit 0, with a note).
The twin gets `.silent-twin.json`: the SHA-256 of index.html (in its silent form, so a narration-only change
does not count) and of every project file the reference check reaches from it (compositions, stylesheets,
images, scripts, fonts, video ...), taken BEFORE copying; after copying, the twin's files must match those
fingerprints, or the run stops (the project changed during the copy). cut_clips.py compares the project
with them later. Only project-relative paths are written. Files that scripts load at run time are not in it.
Files that scripts load while they run are not followed by the reference check. A WARN line names such a
path when it points into a folder skipped at the top of the project (the twin will not have it). Scanned:
inline <script> in index.html and its compositions, and the project .js files they reference, for fetch(),
import(), `import ... from "x"`, `import "x"`, a loader's .load(), `.src =` and import maps. Not seen: paths
built at run time (concatenation, ${...}) and scripts loaded only by other scripts.
Folders such as renders/, review/, capture/ and node_modules/ are skipped only at the top of the
project; a file the film points at inside one of them is still copied. Files that sit behind a
symlink are copied as real files, so the twin (a copied project, which HyperFrames treats as not
made on this machine) still has them; render the twin through code-animation-video's hf_cli.py,
which stops when a render leaves files outside the project out.
Adapted from mathruffian-dot/soil-motion-deck (MIT).
"""
from __future__ import annotations

import argparse
import os
import posixpath
import shutil
import signal
import sys
import tempfile
import time
from pathlib import Path

from project_html import (TWIN_RECORD, NotAssembledError, a_scenes, clean_reference, css_references, dynamic_load_paths,
                          file_digest, local_references, project_path, replace_unprintable, script_load_paths,
                          silent_markup, text_digest, write_twin_record)

IGNORED_DIRS = ("renders", "review", "deck", "node_modules", "voice", ".git", "capture")
EXIT_STOP, EXIT_UNASSEMBLED, EXIT_NO_PROJECT = 2, 3, 4


class TwinError(RuntimeError):
    """The twin could not be finished; the message says why and where the unfinished copy is."""


class Interrupted(Exception):
    """SIGTERM or SIGHUP arrived while the twin was being made."""

    def __init__(self, signum: int):
        super().__init__(f"收到結束訊號（{signal.Signals(signum).name}）")
        self.code = 128 + signum


def stop_on_signal(signum, frame):
    raise Interrupted(signum)


FINISHED: Path | None = None   # set once the twin has its final name; a later interruption counts as done


def dynamic_load_warnings(source: Path, twin: Path) -> list[str]:
    """WARN lines for files that scripts load while they run (inline scripts of index.html and its compositions,
    and the project .js files they reference) when the path points into a folder skipped at the top of the
    project and so is missing from the twin."""
    warnings = []
    targets = [target for _, target in walk_references(twin)]
    pages = ["index.html"] + [target for target in targets if target.lower().endswith((".html", ".htm"))]
    scripts = [target for target in targets if target.lower().endswith((".js", ".mjs"))]
    for relative in dict.fromkeys(pages + scripts):
        try:
            text = (twin / relative).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if relative in scripts:
            # a module's own imports are relative to the module; fetch() and friends to the page (project root)
            folder = posixpath.dirname(relative)
            paths = script_load_paths(text)
            paths += [project_path(posixpath.join(folder, path)) for path in paths if folder]
        else:
            paths = dynamic_load_paths(text)
        for path in dict.fromkeys(paths):
            top = path.split("/", 1)[0]
            if top in IGNORED_DIRS and (source / top).is_dir() and not (twin / path).exists():
                warnings.append(f"WARN {relative}：script 在執行時載入 {path}（fetch、import、.load()、.src = 或 import map），"
                                f"引用核對看不到這種載入；{top}/ 在專案最上層被略過，孿生版裡沒有這個檔。"
                                "請把它放進 assets/ 並改引用，或確認靜音版用不到它")
    return warnings


def top_level_ignore(source: Path):
    """shutil.copytree ignore function that skips IGNORED_DIRS at the top of the project only."""
    top = os.path.normpath(str(source))

    def ignore(directory: str, names: list[str]) -> list[str]:
        if os.path.normpath(directory) != top:
            return []
        return [name for name in names if name in IGNORED_DIRS and (source / name).is_dir()]
    return ignore


def copy_failures(error: shutil.Error) -> str:
    """A readable account of shutil.copytree's list of (source, destination, reason)."""
    entries = error.args[0] if error.args and isinstance(error.args[0], list) else [str(error)]
    lines = []
    for item in entries[:5]:
        if isinstance(item, tuple) and len(item) == 3:
            lines.append(f"  {item[0]}：{item[2]}")
        else:
            lines.append(f"  {item}")
    if len(entries) > 5:
        lines.append(f"  …另有 {len(entries) - 5} 個")
    return (f"有 {len(entries)} 個檔案複製失敗（常見原因：斷掉的 symlink，或雲端硬碟裡還沒下載到這台電腦的檔）：\n"
            + "\n".join(lines))


def references_of(root: Path, relative: str, text: str | None = None) -> list[str]:
    """Project-relative files one HTML or CSS file of the project points at (`text`: its content, if given)."""
    if text is None:
        try:
            text = (root / relative).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return []
    if relative.lower().endswith(".css"):
        # url() in a stylesheet is relative to the stylesheet itself
        folder = posixpath.dirname(relative)
        return [project_path(posixpath.join(folder, ref)) for ref in map(clean_reference, css_references(text)) if ref]
    # HyperFrames resolves asset paths from the project root, in sub-compositions too
    return local_references(text)


def walk_references(root: Path, index_text: str | None = None) -> list[tuple[str, str]]:
    """(file that points, file it points at) for index.html (or `index_text` in its place), every composition
    it mounts and their CSS."""
    found, queue, seen = [], ["index.html"], set()
    while queue:
        relative = queue.pop(0)
        if relative in seen:
            continue
        seen.add(relative)
        for target in references_of(root, relative, index_text if relative == "index.html" else None):
            if target in ("", ".") or target.startswith("../"):
                continue   # outside the project: hf_cli.py reports that at render time (exit 3)
            found.append((relative, target))
            if target.lower().endswith((".html", ".htm", ".css")) and (root / target).is_file():
                queue.append(target)
    return found


def complete_references(source: Path, twin: Path) -> list[str]:
    """Copy in files the film points at that the top-level skip left out; list what is still missing."""
    missing = []
    for _ in range(10):   # each pass can reveal compositions or stylesheets that point further
        copied = False
        missing = []
        for referrer, target in walk_references(twin):
            if (twin / target).exists():
                continue
            original = source / target
            if original.is_file():
                (twin / target).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(original, twin / target)
                copied = True
            else:
                missing.append(f"  {referrer} → {target}（原專案也沒有這個檔）")
        if not copied:
            break
    return list(dict.fromkeys(missing))


def copied_digest(twin: Path, relative: str) -> str | None:
    """Fingerprint of a file in the twin, the way the record has it (index.html as text, the rest as bytes)."""
    if relative == "index.html":
        try:
            return text_digest((twin / relative).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError):
            return None
    return file_digest(twin / relative)


def build_twin(source: Path, destination: Path) -> tuple[int, int]:
    source = source.resolve()
    destination = destination.resolve()
    if not (source / "index.html").is_file():
        raise ValueError(f"找不到影片專案的 index.html：{source}")
    if source == destination or source in destination.parents or destination in source.parents:
        raise ValueError("靜音專案必須和原專案分開存放")
    if destination.exists():
        raise FileExistsError(f"目的地已存在，為避免覆寫而停止：{destination}")

    global FINISHED
    FINISHED = None
    page = (source / "index.html").read_text(encoding="utf-8")
    a_scenes(page)
    page, audio_count, caption_count = silent_markup(page)
    # Fingerprints come from the project as it is now, before anything is copied; the twin must match them.
    uses = sorted({target for _, target in walk_references(source, index_text=page) if (source / target).is_file()})
    digests = {"index.html": text_digest(page), **{relative: file_digest(source / relative) for relative in uses}}
    unreadable = [relative for relative, digest in digests.items() if digest is None]
    if unreadable:
        raise ValueError("讀不到這些檔（雲端硬碟還沒下載到這台電腦，或沒有權限）：" + "、".join(unreadable))
    stamp = time.strftime("%Y%m%d-%H%M%S")
    staging = None
    try:
        # Only the folder this run created is ever renamed below; another run's .copying- folder is left alone.
        staging = Path(tempfile.mkdtemp(prefix=f"{destination.name}.copying-{stamp}-", dir=destination.parent))
        try:
            shutil.copytree(source, staging, ignore=top_level_ignore(source), dirs_exist_ok=True)
        except shutil.Error as error:
            raise TwinError(copy_failures(error)) from error
        (staging / "index.html").write_text(page, encoding="utf-8")
        missing = complete_references(source, staging)
        if missing:
            raise TwinError("index.html 或影片格引用的檔不在靜音專案裡：\n" + "\n".join(missing))
        for line in dynamic_load_warnings(source, staging):
            print(line, file=sys.stderr)
        moved = [relative for relative, digest in digests.items() if copied_digest(staging, relative) != digest]
        if moved:
            raise TwinError("複製途中原專案的這些檔變了（或複本讀不到），複本和紀錄對不上：" + "、".join(moved)
                            + "；等專案不再變動後重跑")
        write_twin_record(staging, digests)
        if destination.exists():
            raise FileExistsError(f"目的地在複製途中出現，為避免覆寫而停止：{destination}")
        staging.rename(destination)
        FINISHED = destination
    except (OSError, ValueError, TwinError, KeyboardInterrupt, Interrupted) as error:
        if staging is not None and not staging.exists() and (destination / TWIN_RECORD).is_file():
            FINISHED = destination   # the rename went through just before the signal: the twin is complete
        if staging is not None and staging.exists():
            unfinished = staging.with_name(staging.name.replace(".copying-", ".incomplete-", 1))
            staging.rename(unfinished)
            if isinstance(error, (KeyboardInterrupt, Interrupted)):
                print(f"中斷了：沒做完的複本留在 {unfinished}（沒有刪除；確認後可自行移到垃圾桶），原專案沒有被改動。",
                      file=sys.stderr)
                raise
            raise TwinError(f"{error}\n沒做完的複本留在 {unfinished}（沒有刪除；確認後可自行移到垃圾桶），"
                            "原專案沒有被改動。") from error
        raise
    return audio_count, caption_count


def main() -> int:
    replace_unprintable()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--project", required=True, help="已完成的動畫影片專案")
    parser.add_argument("--out", help="新靜音專案資料夾；預設在原專案旁加上 -silent")
    parser.add_argument("--check-only", action="store_true",
                        help="explainer_build.py build 之後、第一次 draft 之前只驗證 A 模式時間資料，不寫入")
    args = parser.parse_args()
    source = Path(args.project).expanduser().resolve()
    try:
        page = (source / "index.html").read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        print(f"讀不到影片專案的 index.html：{source / 'index.html'}（{error.__class__.__name__}）", file=sys.stderr)
        return EXIT_NO_PROJECT
    try:
        if args.check_only:
            scenes = a_scenes(page)
            print(f"RESULT mode=A scenes={len(scenes)} ready=yes")
            return 0
        destination = Path(args.out).expanduser().resolve() if args.out else source.with_name(source.name + "-silent")
        previous = {number: signal.signal(number, stop_on_signal) for number in (signal.SIGTERM, signal.SIGHUP)}
        try:
            audio_count, caption_count = build_twin(source, destination)
            print(f"靜音專案：{destination}")
            print(f"移除音軌 {audio_count} 組、字幕區塊 {caption_count} 個")
            if caption_count == 0:
                print("提示：找不到字幕區塊；若影片原本沒有字幕可忽略。")
        finally:
            for number, handler in previous.items():
                signal.signal(number, handler)
        return 0
    except (KeyboardInterrupt, Interrupted) as error:
        if FINISHED is not None:
            print(f"靜音專案已建好：{FINISHED}（建好之後才收到中斷訊號；靜音專案是完整的）")
            return 0
        return 130 if isinstance(error, KeyboardInterrupt) else error.code
    except NotAssembledError as error:
        print("RESULT mode=unassembled ready=no")
        print(error, file=sys.stderr)
        frames = sorted((source / "compositions" / "frames").glob("*.html"))
        if frames:
            print(f"專案裡已有 {len(frames)} 個影片格檔案（compositions/frames/），只是還沒接進 index.html。", file=sys.stderr)
        return EXIT_UNASSEMBLED
    except (OSError, ValueError, TwinError) as error:
        print(error, file=sys.stderr)
        return EXIT_STOP


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_MAKE_SILENT_PY_4AFAA82B95

# soil-motion-deck/scripts/project_html.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/project_html.py")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/project_html.py" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_PROJECT_HTML_PY_59E9D303D0'
"""Read real composition nodes and remove media without rewriting unrelated HTML."""
from __future__ import annotations

import math
import posixpath
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote


def replace_unprintable() -> None:
    """Never crash printing Chinese or other names on a console whose code page cannot show them
    (for example a redirected Windows console); unprintable characters become '?'."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")


VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
FRAMES_PREFIX = "compositions/frames/"


def project_path(value: str) -> str:
    """A path as written in index.html, in one spelling: forward slashes, no "./" or "a/../" detours.

    explainer_build.py copies STORYBOARD's `src` into index.html as written, so "./compositions/frames/x.html"
    is the same frame as "compositions/frames/x.html".
    """
    value = (value or "").replace("\\", "/").strip()
    return posixpath.normpath(value) if value else ""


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
        self.root = None

    def character_offset(self) -> int:
        line, column = self.getpos()
        return self.line_offsets[line - 1] + column

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        blocked = any(entry[2] for entry in self.stack)
        remove = not blocked and (tag == "audio" or attributes.get("id") == "el-captions")
        if not blocked and not remove:
            self.preserved.append((tag, tuple(attrs)))
            if tag == "div" and project_path(attributes.get("data-composition-src", "")).startswith(FRAMES_PREFIX):
                self.scenes.append(attributes)
            if attributes.get("id") == "root" and self.root is None:
                self.root = attributes
        if tag not in VOID_TAGS:
            self.stack.append((tag, self.character_offset(), remove))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        blocked = any(entry[2] for entry in self.stack)
        if not blocked and tag not in VOID_TAGS and (tag == "audio" or attributes.get("id") == "el-captions"):
            # A browser does not end <audio .../> or <div id="el-captions"/> there: whatever follows stays inside it,
            # so where the node really ends is a guess. Stop instead of cutting at the wrong place.
            raise ValueError(f"<{tag}> 寫成自我結尾（/>），瀏覽器不會在那裡結束它；請改成 <{tag} …></{tag}> 再建立靜音版")
        self.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS:
            # The tag ends where its own text ends; a ">" inside a quoted attribute value is not the end.
            self.handle_endtag(tag, self.character_offset() + len(self.get_starttag_text() or ""))

    def handle_endtag(self, tag: str, ending: int | None = None) -> None:
        position = next((index for index in range(len(self.stack) - 1, -1, -1) if self.stack[index][0] == tag), None)
        if position is None:
            return
        removed = self.stack[position:]
        del self.stack[position:]
        if ending is None:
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

    An A project before it is assembled has none of these: hyperframes init leaves only #root
    (plus a placeholder title clip), and the frames reach index.html only when code-animation-video's
    `explainer_build.py build` (captions, then assemble) runs.
    """
    markers = []
    for tag, attrs in parsed.preserved:
        attributes = dict(attrs)
        identifier = attributes.get("id") or ""
        classes = (attributes.get("class") or "").split()
        source = (attributes.get("src") or "").replace("\\", "/")
        composition = project_path(attributes.get("data-composition-src") or "")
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
            "先照 code-animation-video 第 7 步跑完 explainer_build.py build --project <影片專案>"
            "（它依序建字幕、組裝 index），再重跑 --check-only；這不代表模式選錯。"
        )
    identifiers = [identifier for identifier, _, _ in result]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("A 模式影片格 id 重複")
    return sorted(result, key=lambda scene: scene[1])


def root_duration(page: str) -> float | None:
    """data-duration of the film's #root (the length a render of this index.html has), or None."""
    root = parse_page(page).root or {}
    try:
        value = float(root.get("data-duration") or "")
    except ValueError:
        return None
    return value if math.isfinite(value) and value > 0 else None


URL_IN_CSS = re.compile(r"""url\(\s*(['"]?)([^'")]+)\1\s*\)""")
# image-set('a.png' 1x, url(b.png) 2x): bare quoted strings count as files too (url() ones are caught above)
IMAGE_SET = re.compile(r"(?:-webkit-)?image-set\(((?:[^()]|\([^()]*\))*)\)", re.IGNORECASE)
QUOTED = re.compile(r"""(['"])([^'"]+)\1""")
TYPE_HINT = re.compile(r"""type\(\s*(['"])[^'"]*\1\s*\)""", re.IGNORECASE)   # image-set's type('image/png')
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
REFERENCE_ATTRIBUTES = ("src", "href", "xlink:href", "poster", "data-composition-src")


def css_references(text: str) -> list[str]:
    """Raw file references in CSS text: url(...) and the quoted entries of image-set(...)."""
    found = [match.group(2) for match in URL_IN_CSS.finditer(text)]
    for block in IMAGE_SET.finditer(text):
        found += [match.group(2) for match in QUOTED.finditer(TYPE_HINT.sub("", URL_IN_CSS.sub("", block.group(1))))]
    return found


def srcset_references(value: str) -> list[str]:
    """The file of each candidate in a srcset ("a.png 1x, b.png 2x"). Candidates are split only where a comma is
    followed by white space, so a data: URI (whose base64 part follows a comma) stays whole; data: ones are skipped."""
    files = [candidate.split()[0] for candidate in re.split(r",\s+", value.strip()) if candidate.strip()]
    return [item for item in files if not item.lower().startswith("data:")]


class _References(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.found: list[str] = []
        self.in_style = False

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in REFERENCE_ATTRIBUTES and value:
                self.found.append(value)
            elif name == "srcset" and value:
                self.found += srcset_references(value)
            elif name == "style" and value:
                self.found += css_references(value)
        self.in_style = tag == "style"

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.in_style = False

    def handle_endtag(self, tag):
        if tag == "style":
            self.in_style = False

    def handle_data(self, data):
        if self.in_style:
            self.found += css_references(data)


def clean_reference(raw: str) -> str | None:
    """A file reference as a relative path, or None for web addresses, data: URIs, #fragments, absolute paths
    and template placeholders. Absolute paths point outside the project, which HyperFrames itself reports
    (hf_cli.py exit 3)."""
    value = (raw or "").strip()
    if not value or value.startswith(("#", "/", "\\")) or SCHEME.match(value) or "{" in value or "$" in value:
        return None
    value = unquote(value.split("#", 1)[0].split("?", 1)[0])
    return project_path(value) if value else None


def local_references(page: str) -> list[str]:
    """Project-relative files an index.html or a composition file points at (src, href, xlink:href, poster,
    data-composition-src, srcset, and CSS url() / image-set() in <style> and style attributes)."""
    parser = _References()
    parser.feed(page)
    parser.close()
    return list(dict.fromkeys(ref for ref in map(clean_reference, parser.found) if ref))


# ---- what a twin was made from (make_silent.py writes it, cut_clips.py checks it) ----
TWIN_RECORD = ".silent-twin.json"


def text_digest(text: str) -> str:
    import hashlib
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def file_digest(path) -> str | None:
    """SHA-256 of a file, or None when it cannot be read."""
    import hashlib
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def silent_index_digest(page: str) -> str:
    """The index.html fingerprint: of its silent version, so a change to the narration or captions alone does
    not make a twin stale (the twin has neither)."""
    return text_digest(silent_markup(page)[0])


def write_twin_record(twin, digests: dict[str, str]) -> None:
    """Write the fingerprints (project-relative path -> SHA-256) into the twin. Only relative paths: the record
    says nothing about where the project lives."""
    import json
    record = {"made_by": "soil-motion-deck make_silent.py", "files": digests}
    (twin / TWIN_RECORD).write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")


def changed_since_twin(project, twin) -> tuple[list[str], list[str]] | None:
    """(unreadable, different): files of `project` that cannot be read now, and files whose content differs from
    when `twin` was made (index.html compared in its silent form). None when the twin has no usable record."""
    import json
    try:
        record = json.loads((twin / TWIN_RECORD).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    files = record.get("files") if isinstance(record, dict) else None
    if not isinstance(files, dict) or "index.html" not in files:
        return None
    unreadable, different = [], []
    for relative, digest in files.items():
        if relative == "index.html":
            try:
                now = silent_index_digest((project / relative).read_text(encoding="utf-8"))
            except (OSError, UnicodeDecodeError, ValueError):
                now = None
        else:
            now = file_digest(project / relative)
        if now is None:
            unreadable.append(relative)
        elif now != digest:
            different.append(relative)
    return unreadable, different


class _Scripts(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.texts: list[tuple[str, str]] = []   # (type attribute, inline text)
        self.current = None

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            self.current = [dict(attrs).get("type") or "", ""]

    def handle_data(self, data):
        if self.current is not None:
            self.current[1] += data

    def handle_endtag(self, tag):
        if tag == "script" and self.current is not None:
            self.texts.append(tuple(self.current))
            self.current = None


# Ways a script loads a file while it runs; the reference check (HTML attributes, CSS) cannot see them.
RUN_TIME_LOAD = re.compile(r"""fetch\(|\bimport\s*\(|\.load\(|\bimport\s[^;]*?\bfrom\s*['"`]|\bimport\s*['"`]|\.src\s*=""")
STRING_LITERAL = re.compile(r"""(['"`])([^'"`\s]+?)\1""")


def script_load_paths(text: str, importmap: bool = False) -> list[str]:
    """Relative paths (with a folder) written as string literals in script text that loads files while it runs:
    fetch(), import(), static `import ... from "x"` and `import "x"`, a loader's .load(), `.src =`, or an import
    map. Paths built at run time (concatenation, ${...}) cannot be seen."""
    if not importmap and not RUN_TIME_LOAD.search(text):
        return []
    found = [ref for ref in (clean_reference(match.group(2)) for match in STRING_LITERAL.finditer(text))
             if ref and "/" in ref]
    return list(dict.fromkeys(found))


def dynamic_load_paths(page: str) -> list[str]:
    """script_load_paths() for every inline <script> of an HTML page (import maps included)."""
    parser = _Scripts()
    parser.feed(page)
    parser.close()
    found = []
    for kind, text in parser.texts:
        found += script_load_paths(text, importmap=kind.lower() == "importmap")
    return list(dict.fromkeys(found))
AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_PROJECT_HTML_PY_59E9D303D0

# soil-motion-deck/scripts/thumbs.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/thumbs.py")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/scripts/thumbs.py" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_SCRIPTS_THUMBS_PY_4D50E9A323'
"""Export slide previews to a new directory and build a contact sheet when available.

Adapted from mathruffian-dot/soil-motion-deck (MIT). Refuses to reuse output folders.
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONVERT_TIMEOUT = 600   # seconds for one LibreOffice or pdftoppm run; a hung soffice must not block forever
SLIDE_IMAGE = re.compile(r"slide-?(\d+)\.png")


def slide_images(folder: Path) -> list[Path]:
    """slideN.png / slide-N.png in page order (by number, so slide100 comes after slide99, not after slide10).
    Path.glob takes only the pattern as a pattern, so a folder name with [ or ] still works."""
    found = [(int(match.group(1)), path) for path in folder.glob("slide*.png")
             if (match := SLIDE_IMAGE.fullmatch(path.name))]
    return [path for _, path in sorted(found)]


def run_tool(command: list[str], what: str, environment: dict[str, str], stuck: str = "關掉卡住的程序後重跑") -> None:
    try:
        subprocess.run(command, check=True, env=environment, timeout=CONVERT_TIMEOUT)
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"{what}超過 {CONVERT_TIMEOUT} 秒沒有結束，已停止；{stuck}") from None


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
    # A throwaway LibreOffice profile: with the person's own profile, a LibreOffice window that is already open takes
    # the job and the headless convert can end without writing anything; their settings also stay out of the render.
    with tempfile.TemporaryDirectory(prefix="soil-thumbs-lo-") as profile:
        run_tool([soffice, f"-env:UserInstallation={Path(profile).as_uri()}", "--headless",
                  "--convert-to", "pdf", "--outdir", str(output), str(pptx)], "LibreOffice 轉 PDF ", environment)
    pdf = output / f"{pptx.stem}.pdf"
    if not pdf.is_file():
        raise RuntimeError(f"LibreOffice 沒有產生 {pdf.name}；確認簡報打得開，或關掉卡住的 soffice 程序後重跑")
    run_tool(["pdftoppm", "-png", "-scale-to-x", str(width), "-scale-to-y", "-1",
              str(pdf), str(output / "slide")], "pdftoppm 轉圖", environment)
    pages = slide_images(output)
    digits = max(2, len(str(len(pages))))
    for number, filename in enumerate(pages, 1):
        filename.rename(output / f"slide{number:0{digits}d}.png")
    pdf.unlink(missing_ok=True)


def sheet_python() -> str | None:
    """sheet.py needs Pillow; use this interpreter if it has it, else the shared python-tools one."""
    if importlib.util.find_spec("PIL") is not None:
        return sys.executable
    return shutil.which("python-tools-python")


def export_with_powerpoint(pptx: Path, output: Path, width: int) -> None:
    script = HERE / "export_thumbs.ps1"
    run_tool(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script),
              "-Pptx", str(pptx), "-OutDir", str(output), "-Width", str(width)], "PowerPoint 匯出", os.environ.copy(),
             # Only powershell is stopped: the windowless PowerPoint it started can stay open with this deck, and the
             # next run would then stop on "already open". (From the code; not run on Windows.)
             "PowerPoint 可能還在背景開著這份簡報（沒有視窗）：到工作管理員結束 POWERPNT 再重跑")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):  # never crash printing Chinese names on a console that cannot show them
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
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
        slides = [str(path) for path in slide_images(output)]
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

// Windows 登錄檔的字型項目名稱轉成家族名：去掉 (TrueType)／(OpenType)、拆開「A & B」、另列去掉字重字尾的名稱
// （和 soil-image-deck 的 pack_pptx.py 同一套規則）。"Microsoft JhengHei & Microsoft JhengHei UI (TrueType)"
// → Microsoft JhengHei、Microsoft JhengHei UI。
const WINDOWS_SUFFIX = /\s*\((?:TrueType|OpenType|All res|VGA res)[^)]*\)\s*$/i;
const WINDOWS_WEIGHT = /\s+(?:Thin|Hairline|ExtraLight|UltraLight|Light|SemiLight|Regular|Normal|Book|Medium|SemiBold|DemiBold|Bold|ExtraBold|UltraBold|Heavy|ExtraBlack|Italic|Oblique|EL|XL|UL|L|R|M|SB|DB|B|EB|XB|H|W[1-9])$/i;

function windowsFamilyNames(entry) {
  const names = [];
  for (const part of String(entry).replace(WINDOWS_SUFFIX, "").split("&")) {
    const raw = part.trim();
    let family = raw;
    for (;;) {
      const stripped = family.replace(WINDOWS_WEIGHT, "").trim();
      if (stripped === family || !stripped) break;
      family = stripped;
    }
    for (const name of [family, raw]) if (name && !names.includes(name)) names.push(name);
  }
  return names;
}

// platform 與 run 只為測試可以換掉（模擬 macOS 沒有 fc-list、Windows 登錄檔）。
function installedCjkFonts(platform = process.platform, run = spawnSync) {
  const fontconfig = run("fc-list", [":lang=zh-tw", "family"], { encoding: "utf8" });
  if (fontconfig.status === 0 && fontconfig.stdout.trim()) {
    return [...new Set(fontconfig.stdout.split(/[\n,]/).map((name) => name.trim()).filter(Boolean))];
  }
  if (platform === "darwin") {
    const native = run("system_profiler", ["SPFontsDataType", "-json"], { encoding: "utf8", maxBuffer: 16 * 1024 * 1024 });
    if (native.status === 0) {
      // system_profiler 給的 family／fullname 是系統語言的名稱（源石黑體 TW-H 在中文系統是「源石黑體月」「源石黑體月 H」），
      // 簡報要的是 PowerPoint 認的「GenSekiGothic2 TW H」，所以另用字面的 PostScript 名稱（_name，例如 GenSekiGothic2TW-H）
      // 對照：resolveFonts 比對時不看大小寫、空白與連字號（2026-12-21 這台實際輸出）。
      const families = [];
      const visit = (entry) => {
        if (!entry || typeof entry !== "object") return;
        const typeface = typeof entry._name === "string" && ("family" in entry || "fullname" in entry || "style" in entry);
        if (typeface) families.push(...postScriptFamilies(entry._name));
        for (const [key, value] of Object.entries(entry)) {
          if (["family", "fullname", "_name"].includes(key) && typeof value === "string") families.push(value);
          if (typeof value === "object") visit(value);
        }
      };
      visit(JSON.parse(native.stdout));
      return [...new Set(families)];
    }
  }
  if (platform === "win32") {
    const native = run("powershell", ["-NoProfile", "-Command", "$OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::new(); Get-ItemProperty 'HKLM:\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Fonts','HKCU:\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Fonts' -ErrorAction SilentlyContinue | ForEach-Object { $_.PSObject.Properties.Name }"], { encoding: "utf8" });
    if (native.status === 0) return [...new Set(native.stdout.split(/\r?\n/).flatMap(windowsFamilyNames))];
  }
  throw new Error("無法唯讀確認桌面字型；請提供可查詢的字型環境，不自動安裝字型");
}

// 比對字型名稱用的鍵：不看大小寫、空白、連字號與底線（"GenSekiGothic2 TW H" 與 "GenSekiGothic2TW-H" 同一個）。
function fontKey(name) {
  return String(name).toLowerCase().replace(/[\s_-]+/g, "");
}

// PostScript 名稱推得出的家族名稱："GenSekiGothic2TW-H" → 本身與 "GenSekiGothic2TW"；"PingFangTC-Regular" → "PingFangTC"；
// "MicrosoftJhengHeiRegular" → "MicrosoftJhengHei"。
function postScriptFamilies(postScript) {
  const names = [postScript];
  const hyphen = postScript.lastIndexOf("-");
  if (hyphen > 0) names.push(postScript.slice(0, hyphen));
  const plain = postScript.replace(/(?:Regular|Normal|Book)$/i, "");
  if (plain && plain !== postScript) names.push(plain);
  return names;
}

function resolveFonts(options, available = installedCjkFonts()) {
  const candidates = ["Noto Sans CJK TC", "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", "Heiti TC", "Arial Unicode MS"];
  const select = (explicit, preferred) => {
    const requested = explicit ? [explicit] : [preferred, ...candidates];
    const keys = new Set(available.map(fontKey));
    const match = requested.find((name) => keys.has(fontKey(name)));
    if (!match) throw new Error("缺少已確認的繁中字型：" + (explicit || preferred) + "；請先安裝或明確指定已存在的 CJK family");
    return match;
  };
  return { heading: select(options.headingFont, "GenSekiGothic2 TW H"), body: select(options.bodyFont, "GenSekiGothic2 TW M") };
}

function createMotionDeck(pptx, options = {}) {
  // 所有座標照 LAYOUT_WIDE（13.333 × 7.5 吋）設計；PptxGenJS 沒設版面時是 10 吋寬，內容會跑出右邊。
  if (pptx.layout !== "LAYOUT_WIDE") {
    throw new Error("先設 pptx.layout = \"LAYOUT_WIDE\"，再呼叫 createMotionDeck（目前是 " + pptx.layout + "）");
  }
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
  // 播放框下方的提示；傳空字串就不放（例如給學生自學、沒有老師講解的版本可以改寫或拿掉）。
  const playHint = options.playHint === undefined ? "▶ 點一下播放（靜音，教師講解）" : options.playHint;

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
      if (!cover) {
        console.warn("POSTER 找不到 " + poster + "：這一頁的封面會變成 PowerPoint 預設的播放鍵圖；先用 cut_clips.py 產生封面再建檔");
      }
      slide.addMedia({ type: "video", path: movie, x, y, w: width, h: height, cover });
    } else {
      // scripts/check_pptx_media.py 靠「動畫片段待產生」這幾個字抓出沒嵌片段的頁，改字時兩邊一起改。
      slide.addText("動畫片段待產生：" + name + ".mp4", {
        x, y, w: width, h: height, fontFace: fonts.body, fontSize: 18,
        color: colors.onDark, align: "center", valign: "mid",
      });
    }
    if (playHint) {
      slide.addText(playHint, {
        x, y: y + height + 0.12, w: width, h: 0.35,
        fontFace: fonts.body, fontSize: 13,
        color: readableText(colors.muted, slideBackground, slideBackground === colors.dark ? colors.onDark : colors.text),
      });
    }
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

module.exports = { createMotionDeck, contrastRatio, resolveFonts, installedCjkFonts, windowsFamilyNames, postScriptFamilies, fontKey, stripFontHints };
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
# What deck_helpers.js addAnimation() writes when the clip file did not exist yet (one run, as PptxGenJS writes it).
PLACEHOLDER_SLIDE = ('<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
                     'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><p:cSld><p:spTree><p:sp>'
                     '<p:txBody><a:p><a:r><a:t>動畫片段待產生：p01.mp4</a:t></a:r></a:p></p:txBody>'
                     '</p:sp></p:spTree></p:cSld></p:sld>')


def make_case(folder, movie=MOVIE, poster=POSTER, clip_name="p02", clip_poster=True, first_slide=EMPTY_SLIDE):
    folder = Path(folder)
    deck = folder / "deck.pptx"
    with zipfile.ZipFile(deck, "w") as archive:
        archive.writestr("ppt/presentation.xml", PRESENTATION)
        archive.writestr("ppt/_rels/presentation.xml.rels", PRESENTATION_RELS)
        archive.writestr("ppt/slides/slide1.xml", first_slide)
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

    def test_placeholder_slide_fails_even_when_its_clip_was_never_cut(self):
        # p01 is not in the clips folder at all; before 2026-12-21 the check said "0 個問題" here.
        with tempfile.TemporaryDirectory() as d:
            result = run(*make_case(d, first_slide=PLACEHOLDER_SLIDE))
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("第 1 頁還是動畫佔位框", result.stdout)
            self.assertIn("OK  p02", result.stdout)

    def test_planned_name_missing_from_folder_fails(self):
        with tempfile.TemporaryDirectory() as d:
            result = run(*make_case(d), "--names", "p02", "p05")
            self.assertEqual(result.returncode, 1)
            self.assertIn("p05：片段資料夾沒有 p05.mp4", result.stdout)

    def test_damaged_embedded_media_exits_2_without_traceback(self):
        with tempfile.TemporaryDirectory() as d:
            deck, clips = make_case(d)
            data = bytearray(deck.read_bytes())
            spot = data.find(MOVIE)          # stored, not compressed: flip one byte of the embedded movie
            data[spot] ^= 0xFF
            deck.write_bytes(bytes(data))
            result = run(deck, clips)
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertIn("損壞", result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_default_names_skip_incomplete_and_partial_clips(self):
        with tempfile.TemporaryDirectory() as d:
            deck, clips = make_case(d)
            (clips / "p02.incomplete.mp4").write_bytes(b"failed run")
            (clips / "p02.partial.mp4").write_bytes(b"killed run")
            result = run(deck, clips)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("1 個片段，0 個問題", result.stdout)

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
const { createMotionDeck, contrastRatio, resolveFonts, installedCjkFonts, windowsFamilyNames, stripFontHints } = require("../templates/deck_helpers");
const fs = require("fs");
const os = require("os");
const path = require("path");
childProcess.spawnSync = originalSpawn;

assert.deepEqual(resolveFonts({}, ["PingFang TC"]), { heading: "PingFang TC", body: "PingFang TC" });
assert.throws(() => resolveFonts({ headingFont: "Missing" }, ["PingFang TC"]), /缺少/);
assert.throws(() => resolveFonts({}, ["Latin Only"]), /缺少/);
const textCalls = [];
const warnings = [];
const originalWarn = console.warn;
console.warn = (message) => warnings.push(String(message));
const pptx = { layout: "LAYOUT_WIDE", ShapeType: { rect: "rect", roundRect: "roundRect" }, addSlide: () => ({ addText: (text, settings) => textCalls.push({ text, settings }), addShape: () => {}, addMedia: () => {} }) };
// PptxGenJS leaves layout undefined (10 in wide) until it is set; the helper is drawn for LAYOUT_WIDE.
assert.throws(() => createMotionDeck({ ...pptx, layout: undefined }), /LAYOUT_WIDE/);
assert.throws(() => createMotionDeck({ ...pptx, layout: "LAYOUT_16x9" }), /LAYOUT_WIDE/);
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
// Missing clip: placeholder text that check_pptx_media.py looks for, plus the default play hint.
textCalls.length = 0;
deck.addAnimation(deck.addPage("動畫", "頁"), "p99");
assert.ok(textCalls.some((call) => String(call.text).startsWith("動畫片段待產生：p99.mp4")));
assert.ok(textCalls.some((call) => String(call.text).startsWith("▶ 點一下播放")));
console.warn = () => {};
const quiet = createMotionDeck(pptx, { theme: { accentText: "A84300" }, playHint: "" });
const custom = createMotionDeck(pptx, { theme: { accentText: "A84300" }, playHint: "Click to play" });
console.warn = originalWarn;
textCalls.length = 0;
quiet.addAnimation(quiet.addPage(null, null), "p98");
assert.ok(!textCalls.some((call) => String(call.text).startsWith("▶")), "empty playHint hides the hint");
custom.addAnimation(custom.addPage(null, null), "p97");
assert.ok(textCalls.some((call) => call.text === "Click to play"));

// Windows: registry entries such as "Microsoft JhengHei & Microsoft JhengHei UI (TrueType)" (simulated; no Windows here).
assert.deepEqual(windowsFamilyNames("Microsoft JhengHei & Microsoft JhengHei UI (TrueType)"), ["Microsoft JhengHei", "Microsoft JhengHei UI"]);
assert.ok(windowsFamilyNames("GenSekiGothic2 TW H (OpenType)").includes("GenSekiGothic2 TW H"));
const noFontconfig = { status: 1, stdout: "" };
const windowsRun = (command) => command === "powershell"
  ? { status: 0, stdout: "PSPath\r\nArial (TrueType)\r\nMicrosoft JhengHei & Microsoft JhengHei UI (TrueType)\r\nMicrosoft JhengHei Bold & Microsoft JhengHei UI Bold (TrueType)\r\n" }
  : noFontconfig;
const windowsFonts = installedCjkFonts("win32", windowsRun);
assert.deepEqual(resolveFonts({}, windowsFonts), { heading: "Microsoft JhengHei", body: "Microsoft JhengHei" });
// macOS without fc-list: system_profiler's JSON, in the shape this Mac really prints (2026-12-21): family and
// fullname are the localised names ("源石黑體月"), so the PostScript name (_name) is what identifies GenSeki TW-H/M.
const profilerFont = (file, postScript, family, fullname, style) => ({ _name: file, enabled: "yes", type: "opentype",
  typefaces: [{ _name: postScript, family, fullname, style, enabled: "yes", valid: "yes" }], valid: "yes" });
const macRun = (fonts) => (command) => command === "system_profiler"
  ? { status: 0, stdout: JSON.stringify({ SPFontsDataType: fonts }) }
  : noFontconfig;
const gensekiH = profilerFont("GenSekiGothic2TW-H.otf", "GenSekiGothic2TW-H", "源石黑體月", "源石黑體月 H", "H");
const gensekiM = profilerFont("GenSekiGothic2TW-M.otf", "GenSekiGothic2TW-M", "源石黑體月", "源石黑體月 M", "M");
const jhengHei = profilerFont("MSJH.ttf", "MicrosoftJhengHeiRegular", "微軟正黑體", "微軟正黑體", "Regular");
const pingFang = profilerFont("PingFang.ttc", "PingFangTC-Regular", "蘋方-繁", "蘋方-繁 標準體", "標準體");
assert.deepEqual(resolveFonts({}, installedCjkFonts("darwin", macRun([gensekiH, gensekiM, jhengHei]))),
  { heading: "GenSekiGothic2 TW H", body: "GenSekiGothic2 TW M" });
assert.deepEqual(resolveFonts({}, installedCjkFonts("darwin", macRun([jhengHei]))), { heading: "Microsoft JhengHei", body: "Microsoft JhengHei" });
assert.deepEqual(resolveFonts({}, installedCjkFonts("darwin", macRun([pingFang]))), { heading: "PingFang TC", body: "PingFang TC" });
assert.throws(() => resolveFonts({ headingFont: "GenSekiGothic2 TW B" }, installedCjkFonts("darwin", macRun([gensekiH]))), /缺少/);
assert.throws(() => installedCjkFonts("linux", () => noFontconfig), /無法唯讀確認/);

// A clip without its poster PNG warns at build time (the slide would show the default play-button picture).
const media = fs.mkdtempSync(path.join(os.tmpdir(), "smd-media-"));
fs.writeFileSync(path.join(media, "p05.mp4"), "clip");
const posterWarnings = [];
console.warn = (message) => posterWarnings.push(String(message));
const withMedia = createMotionDeck(pptx, { theme: { accentText: "A84300" }, mediaDirectory: media });
withMedia.addAnimation(withMedia.addPage(null, null), "p05");
console.warn = originalWarn;
assert.ok(posterWarnings.some((line) => line.startsWith("POSTER") && line.includes("p05.png")), "missing poster should warn");

// save() never writes over an existing file (it stops before PptxGenJS or JSZip are touched).
(async () => {
  const existing = path.join(media, "lesson.pptx");
  fs.writeFileSync(existing, "keep me");
  await assert.rejects(() => deck.save(existing), /已存在/);
  assert.equal(fs.readFileSync(existing, "utf8"), "keep me");
  fs.rmSync(media, { recursive: true, force: true });   // this test's own temporary folder
  console.log("PASS font-hint stripping; LAYOUT_WIDE guard; theme semantic colors, contrast, accentText check, verified CJK fallback warning and missing-font rejection; placeholder and playHint; Windows and system_profiler (PostScript names) font lists; poster warning; save() keeps existing files");
})().catch((error) => { console.error(error); process.exit(1); });
AGENT_LAZYPACK_SOIL_MOTION_DECK_TESTS_TEST_HELPERS_JS_1066C9425A

# soil-motion-deck/tests/test_html_and_clips.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/tests/test_html_and_clips.py")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/tests/test_html_and_clips.py" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_TESTS_TEST_HTML_AND_CLIPS_PY_B37B2577FA'
import io
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
CAV = Path(__file__).resolve().parents[2] / "code-animation-video"
CAV_STARTER = CAV / "assets" / "starter" / "index.html"
CAV_BUILD = CAV / "scripts" / "explainer_build.py"
sys.path.insert(0, str(SCRIPTS))
import cut_clips  # noqa: E402
from cut_clips import isolated_span, poster_problem
import make_silent  # noqa: E402
from make_silent import TwinError, build_twin

# Builds a three-frame A project with code-animation-video's own explainer_build.py (captions -> assemble ->
# transitions inject), so the tests see the index.html the current tool writes, not a hand-made copy.
CAV_PROJECT = r'''
import io, json, sys
from contextlib import redirect_stdout
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import explainer_build as eb
p = Path(sys.argv[2])
board = """---
format: 1920x1080
duration: 16s
message: "t"
---

## Video direction

Dark.
"""
frames = (("01-hook", 5, "cut"), ("02-why", 7, "crossfade 0.5s"), ("03-end", 4, "push-slide LEFT 0.4s"))
for n, (fid, dur, tx) in enumerate(frames, 1):
    board += f"\n## Frame {n} — F{n}\n\n- duration: {dur}s\n- transition_in: {tx}\n- status: animated\n- src: compositions/frames/{fid}.html\n\nText.\n"
meta = {"bgm": None, "sfx": [], "voices": [{"frame": n, "path": f"assets/voice/{n:02d}.wav", "duration_s": float(dur),
        "words": [{"text": "一句話", "start": 0.1, "end": 1.0}]} for n, (_, dur, _) in enumerate(frames, 1)]}
(p / "compositions" / "frames").mkdir(parents=True)
(p / "assets" / "voice").mkdir(parents=True)
(p / "STORYBOARD.md").write_text(board, encoding="utf-8")
(p / "audio_meta.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
for v in meta["voices"]:
    (p / v["path"]).write_bytes(b"RIFF")
for fid, dur, _ in frames:
    (p / "compositions" / "frames" / f"{fid}.html").write_text(
        f'<template><div id="root" data-composition-id="{fid}"><div id="{fid}-bg" class="clip" data-start="0" '
        f'data-duration="{dur}" data-track-index="0"></div></div>'
        f'<script>window.__timelines["{fid}"] = gsap.timeline({{ paused: true }});</script></template>', encoding="utf-8")
for argv in (["captions"], ["assemble"], ["transitions", "inject"]):
    with redirect_stdout(io.StringIO()):
        if eb.main(argv + ["--project", str(p)]):
            sys.exit(f"explainer_build {argv} failed")
'''
from project_html import (TWIN_RECORD, NotAssembledError, a_scenes, dynamic_load_paths, local_references,
                          silent_index_digest, silent_markup, write_twin_record)
from thumbs import export_with_libreoffice, export_with_powerpoint, render_environment, sheet_python, slide_images

FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))

# A fresh A project before it is assembled (explainer_build.py build): only the root composition.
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


def write_project(folder: Path, page: str = PROJECT) -> Path:
    """A project folder with index.html and every file PROJECT points at (frames and timeline.js)."""
    (folder / "compositions" / "frames").mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(page, encoding="utf-8")
    for frame in ("first", "second"):
        (folder / "compositions" / "frames" / f"{frame}.html").write_text("<template></template>", encoding="utf-8")
    (folder / "timeline.js").write_text("// timeline", encoding="utf-8")
    return folder


# Runs cut_clips.py with SIGINT handled by Python even when the test itself was started with SIGINT ignored
# (a background job in a non-interactive shell), so Ctrl-C can be tested there too.
CUT_WITH_PYTHON_SIGINT = ("import runpy, signal, sys\n"
                          "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                          f"sys.argv = [{str(SCRIPTS / 'cut_clips.py')!r}, *sys.argv[1:]]\n"
                          f"sys.path.insert(0, {str(SCRIPTS)!r})\n"
                          f"runpy.run_path({str(SCRIPTS / 'cut_clips.py')!r}, run_name='__main__')\n")


def silent_render_path(folder: Path, page: str, project: Path | None = None) -> Path:
    """A twin folder next to the film, holding the same index.html, and the path its silent render would have.
    Like make_silent.py, it notes what the film (`project`, default <folder>/film when it exists) was made of."""
    twin = folder / "film-silent"
    (twin / "renders").mkdir(parents=True, exist_ok=True)
    (twin / "index.html").write_text(page, encoding="utf-8")
    project = project or folder / "film"
    if (project / "index.html").is_file():
        write_twin_record(twin, {"index.html": silent_index_digest((project / "index.html").read_text(encoding="utf-8"))})
    return twin / "renders" / "silent.mp4"


def run_script(name: str, *args, cwd=None, env=None):
    return subprocess.run([sys.executable, str(SCRIPTS / name), *map(str, args)], capture_output=True, text=True,
                          encoding="utf-8", cwd=cwd, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", **(env or {})})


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
                self.assertIn("explainer_build.py build", message)
                self.assertNotIn("assemble-index.mjs", message)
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
            self.assertIn("explainer_build.py build", unassembled.stderr)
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
            source = write_project(Path(temporary) / "source")
            output = Path(temporary) / "silent"
            self.assertEqual(build_twin(source, output), (1, 1))
            self.assertEqual((source / "index.html").read_text(), PROJECT)
            with self.assertRaises(FileExistsError):
                build_twin(source, output)

    def test_transition_overlap_is_excluded(self):
        scenes = a_scenes(PROJECT)
        self.assertEqual(isolated_span(scenes, "first"), (0, 2.5))
        self.assertEqual(isolated_span(scenes, "second"), (3, 5))

    @unittest.skipUnless(CAV_BUILD.is_file(), "code-animation-video is not installed next to this skill")
    def test_index_assembled_by_code_animation_video_is_read_and_silenced(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "film"
            built = subprocess.run([sys.executable, "-c", CAV_PROJECT, str(CAV / "scripts"), str(project)],
                                   capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
            self.assertEqual(built.returncode, 0, built.stderr)
            page = (project / "index.html").read_text(encoding="utf-8")
            scenes = a_scenes(page)
            self.assertEqual([name for name, _, _ in scenes], ["01-hook", "02-why", "03-end"])
            # crossfade 0.5 s into 02-why and push-slide 0.4 s into 03-end: clips stop short of both overlaps
            self.assertEqual(isolated_span(scenes, "01-hook"), (0.0, 5.0))
            self.assertEqual(isolated_span(scenes, "02-why"), (5.5, 12.0))
            self.assertEqual(isolated_span(scenes, "03-end"), (12.4, 16.0))
            silent, audio, captions = silent_markup(page)
            self.assertEqual((audio, captions), (3, 1))
            self.assertNotIn("<audio", silent)
            self.assertNotIn('id="el-captions"', silent)
            self.assertEqual(a_scenes(silent), scenes)

    def test_symlinked_asset_becomes_a_real_file_in_the_twin(self):
        # HyperFrames leaves out files from outside the folder when it renders a copied project, so the twin
        # must hold real files, not links that point back out of it.
        with tempfile.TemporaryDirectory() as temporary:
            outside = Path(temporary) / "outside.png"
            outside.write_bytes(b"picture")
            source = write_project(Path(temporary) / "source")
            (source / "assets").mkdir(parents=True)
            (source / "assets" / "picture.png").symlink_to(outside)
            output = Path(temporary) / "silent"
            build_twin(source, output)
            copied = output / "assets" / "picture.png"
            self.assertFalse(copied.is_symlink())
            self.assertEqual(copied.read_bytes(), b"picture")

    def test_poster_position_must_be_finite(self):
        for good in ("last", "first", "0", "2.5"):
            self.assertIsNone(poster_problem(good), good)
        for bad in ("nan", "inf", "-inf", "end", "", "-1"):
            self.assertIsNotNone(poster_problem(bad), bad)
        self.assertIsNone(poster_problem("4.2", 4.5))
        self.assertIsNotNone(poster_problem("4.5", 4.5))
        self.assertIsNotNone(poster_problem("99", 4.5))

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg is not on PATH")
    def test_bad_poster_stops_before_any_clip_is_written(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "film"
            project.mkdir()
            (project / "index.html").write_text(PROJECT, encoding="utf-8")
            video = silent_render_path(Path(temporary), silent_markup(PROJECT)[0])   # what make_silent writes
            video.write_bytes(b"not read before the checks")
            out = Path(temporary) / "media"
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "cut_clips.py"), "--project", str(project), "--video", str(video),
                 "--map", "p02=first", "p03=second@nan", "--out", str(out)],
                capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
            self.assertEqual(result.returncode, 2)
            self.assertIn("nan", result.stderr)
            self.assertFalse(out.exists())

    def test_console_that_cannot_show_chinese_does_not_crash(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = write_project(Path(temporary) / "影片")
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "make_silent.py"), "--project", str(source)],
                capture_output=True, env={**os.environ, "PYTHONIOENCODING": "ascii", "PYTHONDONTWRITEBYTECODE": "1"})
            self.assertEqual(result.returncode, 0, result.stderr.decode("ascii", "replace"))
            self.assertTrue((Path(temporary) / "影片-silent" / "index.html").is_file())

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

    def test_libreoffice_runs_with_a_throwaway_profile_and_missing_pdf_stops(self):
        calls = []
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "thumbs"
            output.mkdir()
            deck = Path(temporary) / "lesson.pptx"
            deck.write_bytes(b"pptx")
            with patch("thumbs.libreoffice_binary", return_value="/apps/soffice"), \
                    patch("thumbs.shutil.which", return_value="/bin/pdftoppm"), \
                    patch("thumbs.subprocess.run", side_effect=lambda args, **kwargs: calls.append(args)):
                with self.assertRaisesRegex(RuntimeError, "沒有產生 lesson.pdf"):
                    export_with_libreoffice(deck, output, 960)
        self.assertEqual(len(calls), 1)  # pdftoppm never runs on a PDF that is not there
        profile = [arg for arg in calls[0] if arg.startswith("-env:UserInstallation=file://")]
        self.assertEqual(len(profile), 1, calls[0])
        self.assertIn("soil-thumbs-lo-", profile[0])  # a throwaway folder, not the person's LibreOffice profile

    def test_contact_sheet_interpreter_needs_pillow(self):
        with patch("thumbs.importlib.util.find_spec", return_value=object()):
            self.assertEqual(sheet_python(), sys.executable)
        with patch("thumbs.importlib.util.find_spec", return_value=None), patch("thumbs.shutil.which", return_value="/shared/python-tools-python"):
            self.assertEqual(sheet_python(), "/shared/python-tools-python")
        with patch("thumbs.importlib.util.find_spec", return_value=None), patch("thumbs.shutil.which", return_value=None):
            self.assertIsNone(sheet_python())

    # ---- make_silent: copy safety ----
    def test_folders_named_like_skipped_ones_are_copied_below_the_top(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = write_project(Path(temporary) / "film")
            for relative in ("assets/capture/shot.png", "assets/review/diagram.png", "renders/old.mp4",
                             "capture/logo.png", "capture/unused.png"):
                (source / relative).parent.mkdir(parents=True, exist_ok=True)
                (source / relative).write_bytes(b"x")
            (source / "compositions/frames/first.html").write_text(
                '<template><img src="capture/logo.png"></template>', encoding="utf-8")
            output = Path(temporary) / "film-silent"
            build_twin(source, output)
            self.assertTrue((output / "assets/capture/shot.png").is_file())
            self.assertTrue((output / "assets/review/diagram.png").is_file())
            self.assertFalse((output / "renders").exists())          # the top-level render folder stays out
            self.assertTrue((output / "capture/logo.png").is_file())  # skipped folder, but a frame points into it
            self.assertFalse((output / "capture/unused.png").exists())

    def test_missing_reference_stops_and_keeps_the_unfinished_copy(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = write_project(Path(temporary) / "film")
            (source / "compositions/frames/second.html").write_text(
                '<template><style>.a{background:url("../../assets/x.png")}</style><img src="assets/gone.png"></template>',
                encoding="utf-8")
            output = Path(temporary) / "film-silent"
            result = run_script("make_silent.py", "--project", source, "--out", output)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn("assets/gone.png", result.stderr)
            self.assertFalse(output.exists())
            self.assertEqual(len(list(Path(temporary).glob("film-silent.incomplete-*"))), 1)
            self.assertEqual((source / "index.html").read_text(encoding="utf-8"), PROJECT)

    def test_copy_failure_reads_clearly_and_leaves_no_twin(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = write_project(Path(temporary) / "film")
            (source / "assets").mkdir()
            (source / "assets" / "gone.png").symlink_to(Path(temporary) / "nowhere.png")
            output = Path(temporary) / "film-silent"
            result = run_script("make_silent.py", "--project", source)
            self.assertEqual(result.returncode, 2)
            self.assertIn("個檔案複製失敗", result.stderr)
            self.assertNotIn("[('", result.stderr)   # not Python's raw error list
            self.assertFalse(output.exists())
            unfinished = list(Path(temporary).glob("film-silent.incomplete-*"))
            self.assertEqual(len(unfinished), 1)   # the half copy (which still has its audio) is named as such
            # a half copy never blocks the next run
            (source / "assets" / "gone.png").unlink()
            self.assertEqual(run_script("make_silent.py", "--project", source).returncode, 0)
            self.assertNotIn('src="voice/line.wav"', (output / "index.html").read_text(encoding="utf-8"))

    def test_project_given_as_dot_and_missing_project(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = write_project(Path(temporary) / "film")
            self.assertEqual(run_script("make_silent.py", "--project", ".", "--check-only", cwd=source).returncode, 0)
            built = run_script("make_silent.py", "--project", ".", cwd=source)
            self.assertEqual(built.returncode, 0, built.stderr)
            self.assertTrue((Path(temporary) / "film-silent" / "index.html").is_file())
            missing = run_script("make_silent.py", "--project", Path(temporary) / "nothing", "--check-only")
            self.assertEqual(missing.returncode, 4)
            self.assertIn("index.html", missing.stderr)
            self.assertNotIn("Traceback", missing.stderr)

    # ---- project_html: markup edge cases ----
    def test_self_closing_audio_or_captions_is_refused(self):
        for page in ['<div id="root"><audio src="a.wav" data-note="a>b" /><p>keep</p></div>',
                     '<div id="root"><div id="el-captions"/><div>字幕</div></div>']:
            with self.subTest(page=page):
                with self.assertRaisesRegex(ValueError, "自我結尾"):
                    silent_markup(page)

    def test_self_closing_svg_children_are_kept_whole(self):
        page = PROJECT.replace("<audio", '<svg><path d="M0 0" data-x="a>b"/></svg><audio', 1)
        silent, audio, captions = silent_markup(page)
        self.assertIn('<path d="M0 0" data-x="a>b"/>', silent)
        self.assertEqual((audio, captions), (1, 1))

    def test_dot_slash_frame_paths_are_a_mode(self):
        page = PROJECT.replace("compositions/frames/", "./compositions/frames/")
        self.assertEqual([name for name, _, _ in a_scenes(page)], ["first", "second"])

    # ---- cut_clips: lengths ----
    CUT_PAGE = ('<div id="root" data-composition-id="main" data-start="0" data-duration="10">'
                '<div id="el-01-a" data-composition-src="compositions/frames/01-a.html" data-start="0" data-duration="5.5"></div>'
                '<div id="el-02-b" data-composition-src="compositions/frames/02-b.html" data-start="5" data-duration="5"></div></div>')

    def cut_case(self, folder: Path, seconds: float) -> tuple[Path, Path]:
        project = folder / "film"
        project.mkdir()
        (project / "index.html").write_text(self.CUT_PAGE, encoding="utf-8")
        video = silent_render_path(folder, self.CUT_PAGE)
        subprocess.run(["ffmpeg", "-v", "error", "-n", "-f", "lavfi", "-i", f"color=c=blue:s=320x180:r=30:d={seconds}",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", str(video)], check=True)
        return project, video

    @unittest.skipUnless(FFMPEG, "ffmpeg / ffprobe are not on PATH")
    def test_render_shorter_than_the_film_stops_before_cutting(self):
        with tempfile.TemporaryDirectory() as temporary:
            project, video = self.cut_case(Path(temporary), 7)
            out = Path(temporary) / "media"
            result = run_script("cut_clips.py", "--project", project, "--video", video, "--map", "p02=02-b", "--out", out)
            self.assertEqual(result.returncode, 2)
            self.assertIn("7.00", result.stderr)
            self.assertFalse(out.exists())

    @unittest.skipUnless(FFMPEG, "ffmpeg / ffprobe are not on PATH")
    def test_clip_lengths_are_measured_and_shown(self):
        with tempfile.TemporaryDirectory() as temporary:
            project, video = self.cut_case(Path(temporary), 10)
            out = Path(temporary) / "media"
            result = run_script("cut_clips.py", "--project", project, "--video", video,
                                "--map", "p01=01-a", "p02=02-b@4.2", "--out", out)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertAlmostEqual(cut_clips.probe(out / "p01.mp4").duration, 5.0, delta=0.05)
            self.assertAlmostEqual(cut_clips.probe(out / "p02.mp4").duration, 4.5, delta=0.05)
            self.assertIn("5.00s", result.stdout)
            self.assertIn("4.50s", result.stdout)
            self.assertIn("4.20s", result.stdout)   # the poster second actually used
            self.assertIn("4.90s", result.stdout)   # "last" is shown as the second it is taken at, not as "last"
            self.assertNotIn("  last", result.stdout)

    @unittest.skipUnless(FFMPEG, "ffmpeg / ffprobe are not on PATH")
    def test_poster_beyond_the_clip_is_refused_before_cutting(self):
        with tempfile.TemporaryDirectory() as temporary:
            project, video = self.cut_case(Path(temporary), 10)
            out = Path(temporary) / "media"
            result = run_script("cut_clips.py", "--project", project, "--video", video, "--map", "p02=02-b@99",
                                "--out", out)
            self.assertEqual(result.returncode, 2)
            self.assertIn("片段裡", result.stderr)
            self.assertFalse(out.exists())

    def test_clip_that_measures_wrong_is_set_aside(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "film"
            project.mkdir()
            (project / "index.html").write_text(self.CUT_PAGE, encoding="utf-8")
            video = silent_render_path(Path(temporary), self.CUT_PAGE)
            video.write_bytes(b"render")
            out = Path(temporary) / "media"

            def fake_probe(path):
                if Path(path) == video.resolve():
                    return cut_clips.Probe(10.0, 300, 30.0, False)
                return cut_clips.Probe(1.5, 45, 30.0, False)   # the render ended early: clip too short

            def fake_ffmpeg(arguments):
                Path(arguments[-1]).write_bytes(b"clip")

            argv = ["cut_clips.py", "--project", str(project), "--video", str(video), "--map", "p01=01-a",
                    "--out", str(out)]
            with patch.object(cut_clips, "probe", fake_probe), patch.object(cut_clips, "run_ffmpeg", fake_ffmpeg), \
                    patch.object(cut_clips.shutil, "which", return_value="/bin/tool"), patch.object(sys, "argv", argv), \
                    patch("sys.stderr", new_callable=io.StringIO) as errors, patch("sys.stdout", new_callable=io.StringIO):
                self.assertEqual(cut_clips.main(), 2)
            self.assertIn("剪出 1.50 秒", errors.getvalue())
            self.assertFalse((out / "p01.mp4").exists())
            self.assertFalse((out / "p01.partial.mp4").exists())
            self.assertTrue((out / "p01.incomplete.mp4").is_file())

    def test_clips_get_their_names_only_after_every_clip_measured_right(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "film"
            project.mkdir()
            (project / "index.html").write_text(self.CUT_PAGE, encoding="utf-8")
            video = silent_render_path(Path(temporary), self.CUT_PAGE)
            video.write_bytes(b"render")
            out = Path(temporary) / "media"
            seen = []

            def fake_probe(path):
                path = Path(path)
                if path == video.resolve():
                    return cut_clips.Probe(10.0, 300, 30.0, False)
                seen.append(sorted(item.name for item in out.iterdir()))
                return cut_clips.Probe(5.0, 150, 30.0, False) if path.name.startswith("p01") else \
                    cut_clips.Probe(4.5, 135, 30.0, False)

            def fake_ffmpeg(arguments):
                Path(arguments[-1]).write_bytes(b"x")

            argv = ["cut_clips.py", "--project", str(project), "--video", str(video), "--map", "p01=01-a", "p02=02-b",
                    "--out", str(out)]
            with patch.object(cut_clips, "probe", fake_probe), patch.object(cut_clips, "run_ffmpeg", fake_ffmpeg), \
                    patch.object(cut_clips.shutil, "which", return_value="/bin/tool"), patch.object(sys, "argv", argv), \
                    patch("sys.stderr", new_callable=io.StringIO), patch("sys.stdout", new_callable=io.StringIO):
                self.assertEqual(cut_clips.main(), 0)
            # while p02 was being measured, nothing had a real name yet
            self.assertEqual(seen[-1], ["p01.partial.mp4", "p01.partial.png", "p02.partial.mp4"])
            self.assertEqual(sorted(item.name for item in out.iterdir()), ["p01.mp4", "p01.png", "p02.mp4", "p02.png"])

    @unittest.skipUnless(FFMPEG, "ffmpeg / ffprobe are not on PATH")
    def test_leftover_partial_files_block_the_next_run(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "film"
            project.mkdir()
            (project / "index.html").write_text(self.CUT_PAGE, encoding="utf-8")
            video = silent_render_path(Path(temporary), self.CUT_PAGE)
            video.write_bytes(b"render")
            out = Path(temporary) / "media"
            out.mkdir()
            (out / "p01.partial.mp4").write_bytes(b"killed run")
            result = run_script("cut_clips.py", "--project", project, "--video", video, "--map", "p01=01-a", "--out", out)
            self.assertEqual(result.returncode, 2)
            self.assertIn("p01.partial.mp4", result.stderr)
            self.assertEqual((out / "p01.partial.mp4").read_bytes(), b"killed run")

    @unittest.skipUnless(FFMPEG, "ffmpeg / ffprobe are not on PATH")
    def test_render_must_come_from_a_matching_twin(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            project = folder / "film"
            (project / "renders").mkdir(parents=True)
            talking = self.CUT_PAGE.replace('</div></div>', '</div><audio src="a.wav"></audio></div>')
            (project / "index.html").write_text(talking, encoding="utf-8")   # the narrated film
            narrated = project / "renders" / "draft.mp4"
            narrated.write_bytes(b"film")
            loose = folder / "elsewhere" / "silent.mp4"
            loose.parent.mkdir()
            loose.write_bytes(b"film")
            marked = silent_render_path(folder, self.CUT_PAGE).with_name("silent.incomplete.mp4")
            marked.write_bytes(b"film")
            # the film was changed after the twin was made: one frame +0.5 s, the other -0.5 s, same total
            changed = folder / "changed"
            changed.mkdir()
            stale = silent_render_path(changed, self.CUT_PAGE.replace('data-start="5" data-duration="5"',
                                                                      'data-start="5.5" data-duration="4.5"'))
            stale.write_bytes(b"film")
            (changed / "film").mkdir()
            (changed / "film" / "index.html").write_text(self.CUT_PAGE, encoding="utf-8")
            cases = [(project, narrated, "原專案資料夾裡"), (project, loose, "找不到這支靜音影片所在的孿生資料夾"),
                     (project, marked, "不完整"), (changed / "film", stale, "重建孿生版")]
            for film, video, message in cases:
                with self.subTest(video=video.name, message=message):
                    out = folder / f"media-{abs(hash(str(video)))}"
                    result = run_script("cut_clips.py", "--project", film, "--video", video, "--map", "p01=01-a",
                                        "--out", out)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn(message, result.stderr)
                    self.assertFalse(out.exists())

    @unittest.skipUnless(FFMPEG, "ffmpeg / ffprobe are not on PATH")
    def test_twin_that_is_not_silent_or_not_finished_is_refused(self):
        talking = self.CUT_PAGE.replace('</div></div>', '</div><audio src="a.wav"></audio>'
                                        '<div id="el-captions"><div>字幕</div></div></div>')
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            project = folder / "film"
            project.mkdir()
            (project / "index.html").write_text(talking, encoding="utf-8")
            cases = [("film-silent", talking, "不是靜音版"),
                     ("film-silent.incomplete-20261221-000000-x1", self.CUT_PAGE, "沒做完"),
                     ("film-silent.copying-20261221-000000-x2", self.CUT_PAGE, "沒做完")]
            for name, page, message in cases:
                with self.subTest(twin=name):
                    twin = folder / name
                    (twin / "renders").mkdir(parents=True)
                    (twin / "index.html").write_text(page, encoding="utf-8")
                    video = twin / "renders" / "silent.mp4"
                    video.write_bytes(b"render")
                    out = folder / f"media-{name}"
                    result = run_script("cut_clips.py", "--project", project, "--video", video, "--map", "p01=01-a",
                                        "--out", out)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn(message, result.stderr)
                    self.assertFalse(out.exists())

    @unittest.skipUnless(FFMPEG, "ffmpeg / ffprobe are not on PATH")
    def test_project_given_as_the_twin_is_explained(self):
        with tempfile.TemporaryDirectory() as temporary:
            video = silent_render_path(Path(temporary), self.CUT_PAGE)
            video.write_bytes(b"render")
            result = run_script("cut_clips.py", "--project", video.parents[1], "--video", video, "--map", "p01=01-a",
                                "--out", Path(temporary) / "media")
            self.assertEqual(result.returncode, 2)
            self.assertIn("--project 要給原專案", result.stderr)
            self.assertNotIn("是有旁白和字幕的原片", result.stderr)

    def test_srcset_data_uri_and_image_set_type_are_not_files(self):
        page = ('<template><img srcset="data:image/png;base64,iVBORw0KGgo= 1x, assets/hero.png 2x">'
                '<div style="background:image-set(\'assets/bg.png\' type(\'image/png\') 1x)"></div></template>')
        self.assertEqual(sorted(local_references(page)), ["assets/bg.png", "assets/hero.png"])
        with tempfile.TemporaryDirectory() as temporary:
            source = write_project(Path(temporary) / "film")
            (source / "compositions/frames/first.html").write_text(page, encoding="utf-8")
            (source / "assets").mkdir()
            for name in ("hero.png", "bg.png"):
                (source / "assets" / name).write_bytes(b"x")
            self.assertEqual(build_twin(source, Path(temporary) / "film-silent"), (1, 1))

    def test_another_runs_copying_folder_is_left_alone(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            source = write_project(folder / "film")
            (source / "assets").mkdir()
            (source / "assets" / "gone.png").symlink_to(folder / "nowhere.png")   # makes this run fail
            other = folder / "film-silent.copying-20261221-120000"                 # another run, same second
            other.mkdir()
            (other / "OTHER_RUN_IN_PROGRESS").write_text("busy")
            with patch.object(make_silent.time, "strftime", return_value="20261221-120000"):
                with self.assertRaises(TwinError):
                    build_twin(source, folder / "film-silent")
            self.assertTrue((other / "OTHER_RUN_IN_PROGRESS").is_file())
            unfinished = list(folder.glob("film-silent.incomplete-*"))
            self.assertEqual(len(unfinished), 1)
            self.assertFalse((unfinished[0] / "OTHER_RUN_IN_PROGRESS").exists())

    def test_powerpoint_timeout_says_to_end_powerpnt(self):
        def hang(args, **kwargs):
            raise subprocess.TimeoutExpired(args, kwargs.get("timeout"))
        with patch("thumbs.subprocess.run", side_effect=hang):
            with self.assertRaisesRegex(RuntimeError, "POWERPNT"):
                export_with_powerpoint(Path("/tmp/lesson.pptx"), Path("/tmp/thumbs"), 960)

    # ---- the twin's record of what the film was made of ----
    def content_case(self, folder: Path) -> tuple[Path, Path]:
        project = folder / "film"
        frames = project / "compositions" / "frames"
        frames.mkdir(parents=True)
        (project / "index.html").write_text(self.CUT_PAGE, encoding="utf-8")
        (frames / "01-a.html").write_text('<template><link href="assets/look.css"><p>一</p><img src="assets/pic.png">'
                                          '</template>', encoding="utf-8")
        (frames / "02-b.html").write_text("<template><p>二</p></template>", encoding="utf-8")
        (project / "assets").mkdir()
        (project / "assets" / "look.css").write_text("p { color: red }", encoding="utf-8")
        (project / "assets" / "pic.png").write_bytes(b"picture one")
        twin = folder / "film-silent"
        build_twin(project, twin)
        (twin / "renders").mkdir()
        video = twin / "renders" / "silent.mp4"
        video.write_bytes(b"render")
        return project, video

    def test_twin_records_index_frames_and_stylesheets(self):
        with tempfile.TemporaryDirectory() as temporary:
            _, video = self.content_case(Path(temporary))
            import json
            record = json.loads((video.parents[1] / TWIN_RECORD).read_text(encoding="utf-8"))
            self.assertEqual(sorted(record["files"]), ["assets/look.css", "assets/pic.png", "compositions/frames/01-a.html",
                                                       "compositions/frames/02-b.html", "index.html"])
            self.assertNotIn("source", record)                  # no absolute path of the project in the twin
            self.assertNotIn(temporary, json.dumps(record))

    @unittest.skipUnless(FFMPEG, "ffmpeg / ffprobe are not on PATH")
    def test_changed_frame_content_after_the_twin_stops_the_cut(self):
        for changed in ("compositions/frames/02-b.html", "assets/look.css", "assets/pic.png"):
            with self.subTest(changed=changed), tempfile.TemporaryDirectory() as temporary:
                project, video = self.content_case(Path(temporary))
                (project / changed).write_text((project / changed).read_text(encoding="utf-8") + " ",
                                               encoding="utf-8")   # same times, other content
                out = Path(temporary) / "media"
                result = run_script("cut_clips.py", "--project", project, "--video", video, "--map", "p01=01-a",
                                    "--out", out)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn(changed, result.stderr)
                self.assertIn("重建孿生版", result.stderr)
                self.assertFalse(out.exists())

    @unittest.skipUnless(FFMPEG, "ffmpeg / ffprobe are not on PATH")
    def test_twin_without_a_record_is_refused(self):
        with tempfile.TemporaryDirectory() as temporary:
            project, video = self.content_case(Path(temporary))
            (video.parents[1] / TWIN_RECORD).rename(video.parents[1] / "record-moved.json")
            result = run_script("cut_clips.py", "--project", project, "--video", video, "--map", "p01=01-a",
                                "--out", Path(temporary) / "media")
            self.assertEqual(result.returncode, 2)
            self.assertIn(TWIN_RECORD, result.stderr)

    @unittest.skipUnless(FFMPEG, "ffmpeg / ffprobe are not on PATH")
    def test_unreadable_and_changed_files_are_reported_apart(self):
        with tempfile.TemporaryDirectory() as temporary:
            project, video = self.content_case(Path(temporary))
            (project / "assets" / "pic.png").rename(project / "assets" / "pic-moved.png")   # cannot be read now
            (project / "assets" / "look.css").write_text("p { color: blue }", encoding="utf-8")
            result = run_script("cut_clips.py", "--project", project, "--video", video, "--map", "p01=01-a",
                                "--out", Path(temporary) / "media")
            self.assertEqual(result.returncode, 2)
            unreadable, _, different = result.stderr.partition("內容改了")
            self.assertIn("讀不到", unreadable)
            self.assertIn("assets/pic.png", unreadable)
            self.assertIn("assets/look.css", different)
            self.assertNotIn("assets/pic.png", different)

    @unittest.skipUnless(FFMPEG, "ffmpeg / ffprobe are not on PATH")
    def test_narration_only_change_does_not_make_the_twin_stale(self):
        talking = self.CUT_PAGE.replace('</div></div>', '</div><audio src="assets/voice/01.wav"></audio>'
                                        '<div id="el-captions" data-composition-src="compositions/captions.html">'
                                        '</div></div>')
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            project = folder / "film"
            (project / "compositions" / "frames").mkdir(parents=True)
            (project / "assets" / "voice").mkdir(parents=True)
            (project / "assets" / "voice" / "01.wav").write_bytes(b"RIFF")
            (project / "index.html").write_text(talking, encoding="utf-8")
            for frame in ("01-a", "02-b"):
                (project / "compositions" / "frames" / f"{frame}.html").write_text("<template></template>")
            twin = folder / "film-silent"
            build_twin(project, twin)
            (twin / "renders").mkdir()
            video = twin / "renders" / "silent.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-n", "-f", "lavfi", "-i", "color=c=blue:s=320x180:r=30:d=10",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", str(video)], check=True)
            # a new narration take: only the audio element of index.html changes
            (project / "index.html").write_text(talking.replace("01.wav", "01-take2.wav"), encoding="utf-8")
            result = run_script("cut_clips.py", "--project", project, "--video", video, "--map", "p01=01-a",
                                "--out", folder / "media")
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_project_changing_during_the_copy_is_caught(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            project = folder / "film"
            frames = project / "compositions" / "frames"
            frames.mkdir(parents=True)
            (project / "index.html").write_text(self.CUT_PAGE, encoding="utf-8")
            for frame in ("01-a", "02-b"):
                (frames / f"{frame}.html").write_text("<template>old</template>", encoding="utf-8")
            original = make_silent.shutil.copytree

            def edit_then_copy(*args, **kwargs):   # the frame changes after it was fingerprinted, before the copy
                (frames / "02-b.html").write_text("<template>new</template>", encoding="utf-8")
                return original(*args, **kwargs)

            with patch.object(make_silent.shutil, "copytree", edit_then_copy):
                with self.assertRaisesRegex(TwinError, "compositions/frames/02-b.html"):
                    build_twin(project, folder / "film-silent")
            self.assertFalse((folder / "film-silent").exists())
            self.assertEqual(len(list(folder.glob("film-silent.incomplete-*"))), 1)

    def test_signal_after_the_twin_is_named_counts_as_done(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = write_project(Path(temporary) / "film")
            destination = Path(temporary) / "film-silent"
            real_rename = Path.rename

            def rename_then_interrupt(self, target):
                result = real_rename(self, target)
                if Path(target).resolve() == destination.resolve():   # the twin just got its final name
                    raise KeyboardInterrupt
                return result

            argv = ["make_silent.py", "--project", str(source)]
            with patch.object(Path, "rename", rename_then_interrupt), patch.object(sys, "argv", argv), \
                    patch("sys.stdout", new_callable=io.StringIO) as printed, \
                    patch("sys.stderr", new_callable=io.StringIO):
                self.assertEqual(make_silent.main(), 0)
            self.assertIn("已建好", printed.getvalue())
            self.assertTrue((destination / TWIN_RECORD).is_file())
            self.assertFalse(list(Path(temporary).glob("film-silent.incomplete-*")))

    @unittest.skipUnless(CAV_BUILD.is_file() and FFMPEG, "needs code-animation-video and ffmpeg")
    def test_end_to_end_twin_render_cut_and_a_changed_picture(self):
        # explainer_build.py project -> make_silent.py -> a stand-in silent render (ffmpeg) -> cut_clips.py
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            project = folder / "film"
            built = subprocess.run([sys.executable, "-c", CAV_PROJECT, str(CAV / "scripts"), str(project)],
                                   capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
            self.assertEqual(built.returncode, 0, built.stderr)
            frame = project / "compositions" / "frames" / "02-why.html"
            frame.write_text(frame.read_text(encoding="utf-8").replace(
                "</template>", '<img src="assets/diagram.png"></template>'), encoding="utf-8")
            (project / "assets" / "diagram.png").write_bytes(b"diagram one")
            twin = run_script("make_silent.py", "--project", project)
            self.assertEqual(twin.returncode, 0, twin.stderr)
            video = folder / "film-silent" / "renders" / "silent.mp4"
            video.parent.mkdir()
            subprocess.run(["ffmpeg", "-v", "error", "-n", "-f", "lavfi", "-i", "color=c=blue:s=320x180:r=30:d=16",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", str(video)], check=True)
            cut = run_script("cut_clips.py", "--project", project, "--video", video,
                             "--map", "p02=01-hook", "p03=02-why@1.0", "p05=03-end", "--out", folder / "media")
            self.assertEqual(cut.returncode, 0, cut.stderr)
            self.assertEqual(sorted(path.name for path in (folder / "media").iterdir()),
                             ["p02.mp4", "p02.png", "p03.mp4", "p03.png", "p05.mp4", "p05.png"])
            (project / "assets" / "diagram.png").write_bytes(b"diagram two")
            again = run_script("cut_clips.py", "--project", project, "--video", video, "--map", "p03=02-why",
                               "--out", folder / "media-2")
            self.assertEqual(again.returncode, 2)
            self.assertIn("assets/diagram.png", again.stderr)

    # ---- make_silent: run-time loads and interruptions ----
    def test_dynamic_load_into_a_skipped_folder_warns(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = write_project(Path(temporary) / "film")
            (source / "capture").mkdir()
            (source / "capture" / "tex.png").write_bytes(b"x")
            (source / "assets").mkdir()
            (source / "assets" / "data.json").write_text("{}")
            (source / "compositions/frames/first.html").write_text(
                '<template><script>new THREE.TextureLoader().load("capture/tex.png");'
                'fetch("assets/data.json")</script></template>', encoding="utf-8")
            self.assertEqual(dynamic_load_paths((source / "compositions/frames/first.html").read_text()),
                             ["capture/tex.png", "assets/data.json"])
            result = run_script("make_silent.py", "--project", source)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("WARN compositions/frames/first.html", result.stderr)
            self.assertIn("capture/tex.png", result.stderr)
            self.assertNotIn("assets/data.json", result.stderr)   # inside assets/: copied, nothing to warn about

    def test_scripts_in_js_files_and_static_imports_are_scanned(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = write_project(Path(temporary) / "film")
            (source / "capture").mkdir()
            (source / "assets").mkdir()
            (source / "assets" / "app.js").write_text(
                'import { scene } from "capture/scene.js";\nconst img = new Image(); img.src = "capture/photo.png";\n',
                encoding="utf-8")
            (source / "compositions/frames/first.html").write_text(
                '<template><script src="assets/app.js"></script><script type="module">import "capture/side.js";'
                '</script></template>', encoding="utf-8")
            result = run_script("make_silent.py", "--project", source)
            self.assertEqual(result.returncode, 0, result.stderr)
            for path in ("capture/scene.js", "capture/photo.png", "capture/side.js"):
                self.assertIn(path, result.stderr)
            self.assertIn("WARN assets/app.js", result.stderr)

    @unittest.skipUnless(hasattr(os, "killpg"), "needs process groups")
    def test_interrupted_twin_copy_is_renamed_incomplete(self):
        # The copy is slowed down (0.3 s a file) so the signal arrives mid-copy; the signal itself is real.
        slow = ("import shutil, signal, sys, time, types\n"
                "signal.signal(signal.SIGINT, signal.default_int_handler)   # even when started with SIGINT ignored\n"
                f"sys.path.insert(0, {str(SCRIPTS)!r})\n"
                "import make_silent\n"
                "def copy(source, target, **kwargs):\n"
                "    time.sleep(0.3)\n"
                "    return shutil.copy2(source, target, **kwargs)\n"
                "slowed = types.ModuleType('shutil')\n"
                "slowed.__dict__.update(shutil.__dict__)\n"
                "slowed.copytree = lambda *args, **kwargs: shutil.copytree(*args, copy_function=copy, **kwargs)\n"
                "make_silent.shutil = slowed\n"
                "sys.argv = ['make_silent.py', '--project', sys.argv[1]]\n"
                "raise SystemExit(make_silent.main())\n")
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            source = write_project(folder / "film")
            (source / "assets").mkdir()
            for number in range(40):
                (source / "assets" / f"f{number:02d}.png").write_bytes(b"x")
            for name, code in (("SIGTERM", 143), ("SIGINT", 130), ("SIGHUP", 129)):
                with self.subTest(signal=name):
                    process = subprocess.Popen([sys.executable, "-c", slow, str(source)], start_new_session=True,
                                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                               env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
                    deadline = time.time() + 30
                    while not list(folder.glob("film-silent.copying-*")) and time.time() < deadline:
                        time.sleep(0.05)
                    time.sleep(0.6)
                    self.assertIsNone(process.poll(), "the copy finished before it could be interrupted")
                    os.killpg(process.pid, getattr(signal, name))
                    _, errors = process.communicate(timeout=30)
                    self.assertEqual(process.returncode, code, errors)
                    self.assertFalse(list(folder.glob("film-silent.copying-*")))
                    self.assertFalse((folder / "film-silent").exists())
                    self.assertIn("中斷了", errors)
            self.assertEqual(len(list(folder.glob("film-silent.incomplete-*"))), 3)

    @unittest.skipUnless(FFMPEG and hasattr(os, "killpg"), "needs ffmpeg, ffprobe and process groups")
    def test_interrupted_cut_leaves_only_incomplete_files(self):
        page = ('<div id="root" data-composition-id="main" data-start="0" data-duration="40">'
                '<div id="el-01-a" data-composition-src="compositions/frames/01-a.html" data-start="0" data-duration="3"></div>'
                '<div id="el-02-b" data-composition-src="compositions/frames/02-b.html" data-start="3" data-duration="37"></div></div>')
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            project = folder / "film"
            project.mkdir()
            (project / "index.html").write_text(page, encoding="utf-8")
            video = silent_render_path(folder, page)
            subprocess.run(["ffmpeg", "-v", "error", "-n", "-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30:d=40",
                            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(video)], check=True)
            for name, code in (("SIGTERM", 143), ("SIGINT", 130)):
                with self.subTest(signal=name):
                    out = folder / f"media-{name}"
                    process = subprocess.Popen(
                        [sys.executable, "-c", CUT_WITH_PYTHON_SIGINT, "--project", str(project), "--video", str(video),
                         "--map", "p01=01-a", "p02=02-b", "--out", str(out)], start_new_session=True,
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
                    deadline = time.time() + 120
                    while not (out / "p01.partial.png").exists() and time.time() < deadline and process.poll() is None:
                        time.sleep(0.05)
                    time.sleep(0.5)                           # p02 is being encoded now
                    self.assertIsNone(process.poll(), "the cut finished before it could be interrupted")
                    os.killpg(process.pid, getattr(signal, name))   # like Ctrl-C or a tool timeout: ffmpeg gets it too
                    _, errors = process.communicate(timeout=60)
                    self.assertEqual(process.returncode, code, errors)
                    names = sorted(item.name for item in out.iterdir())
                    self.assertNotIn("p01.mp4", names)
                    self.assertNotIn("p02.mp4", names)
                    self.assertFalse([item for item in names if ".partial" in item], names)
                    self.assertIn("p01.incomplete.mp4", names)

    # ---- thumbs: page order, folder names, hung tools ----
    def test_slide_images_sort_by_number_and_brackets_in_folder_are_literal(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary) / "th[1]"
            folder.mkdir()
            for number in (1, 2, 10, 11, 99, 100, 101):
                (folder / f"slide{number:02d}.png").write_bytes(b"x")
            (folder / "deck-1.png").write_bytes(b"x")
            self.assertEqual([path.name for path in slide_images(folder)],
                             ["slide01.png", "slide02.png", "slide10.png", "slide11.png", "slide99.png",
                              "slide100.png", "slide101.png"])

    def test_pdftoppm_pages_are_renamed_in_order_with_enough_digits(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "thumbs"
            output.mkdir()
            deck = Path(temporary) / "lesson.pptx"
            deck.write_bytes(b"pptx")

            def tool(args, **kwargs):
                if args[0] == "/apps/soffice":
                    (output / "lesson.pdf").write_bytes(b"%PDF")
                else:
                    for page in range(1, 102):
                        (output / f"slide-{page:03d}.png").write_text(str(page))

            with patch("thumbs.libreoffice_binary", return_value="/apps/soffice"), \
                    patch("thumbs.shutil.which", return_value="/bin/pdftoppm"), patch("thumbs.subprocess.run", side_effect=tool):
                export_with_libreoffice(deck, output, 960)
            pages = slide_images(output)
            self.assertEqual(len(pages), 101)
            self.assertEqual([path.name for path in pages[:2] + pages[-1:]], ["slide001.png", "slide002.png", "slide101.png"])
            self.assertEqual([path.read_text() for path in pages], [str(page) for page in range(1, 102)])

    def test_hung_libreoffice_is_stopped(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "thumbs"
            output.mkdir()
            deck = Path(temporary) / "lesson.pptx"
            deck.write_bytes(b"pptx")

            def hang(args, **kwargs):
                raise subprocess.TimeoutExpired(args, kwargs.get("timeout"))

            with patch("thumbs.libreoffice_binary", return_value="/apps/soffice"), \
                    patch("thumbs.shutil.which", return_value="/bin/pdftoppm"), patch("thumbs.subprocess.run", side_effect=hang):
                with self.assertRaisesRegex(RuntimeError, "沒有結束"):
                    export_with_libreoffice(deck, output, 960)

    def test_powerpoint_export_quits_only_a_powerpoint_it_started(self):
        # No Windows here: this reads the script. PowerPoint is one instance, so a person's open PowerPoint must stay.
        script = (SCRIPTS / "export_thumbs.ps1").read_text(encoding="utf-8")
        self.assertRegex(script, r"\$wasRunning\s*=.*Get-Process -Name POWERPNT")
        before_quit = script[:script.index("$pp.Quit()")]
        self.assertIn("if (-not $wasRunning -and $pp.Presentations.Count -eq 0)", before_quit)
        self.assertIn("$pres.Close()", script[script.index("finally"):])
        self.assertTrue(all(ord(character) < 128 for character in script), "Windows PowerShell 5.1 reads it as ANSI")

    def test_powerpoint_export_stops_when_the_deck_is_already_open(self):
        # Open() could hand back the person's own copy, and Close() would drop their unsaved changes (read, not run).
        script = (SCRIPTS / "export_thumbs.ps1").read_text(encoding="utf-8")
        check = script.index("$open.FullName -ieq $full")
        self.assertLess(check, script.index("$pp.Presentations.Open("))
        self.assertIn("throw", script[check:script.index("$pp.Presentations.Open(")])

if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_SOIL_MOTION_DECK_TESTS_TEST_HTML_AND_CLIPS_PY_B37B2577FA

# soil-motion-deck/tests/test_keynote_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-motion-deck/tests/test_keynote_check.py")"
cat > "{{SYNC_ROOT}}/skills/soil-motion-deck/tests/test_keynote_check.py" <<'AGENT_LAZYPACK_SOIL_MOTION_DECK_TESTS_TEST_KEYNOTE_CHECK_PY_5D19C657B7'
"""keynote_check.py must only ever touch the Keynote document it opened itself (Keynote is faked here)."""
import io
import re
import signal
import subprocess
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import keynote_check  # noqa: E402


def write_deck(path, slides=3):
    """A PPTX that is only what keynote_check reads from it: ppt/presentation.xml with `slides` slide ids."""
    ids = "".join(f'<p:sldId id="{256 + n}" r:id="rId{n + 2}"/>' for n in range(slides))
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("ppt/presentation.xml",
                         '<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
                         'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                         f'<p:sldIdLst>{ids}</p:sldIdLst></p:presentation>')
    return path


def done(out="", code=0):
    return subprocess.CompletedProcess(["osascript"], code, out, "")


class FakeKeynote:
    """Answers keynote_check.osa() and the `open` calls like Keynote would, and records every script it was sent.

    before: documents open before the check, as (id, name), (id, name, saved) or (id, name, saved, slides); saved
    documents have a file, the rest are unsaved imports; `slides` overrides the slide count for that document. deck: the document opening the PPTX creates, shown `deck_after` document polls
    after `open`. restore: documents Keynote reopens when this run starts it, shown `restore_after` polls after the
    launch. also_on_open: (polls, document) pairs that appear that many polls after `open`. Documents never appear
    unless scheduled.
    """

    def __init__(self, before=(), running=True, deck=("NEW-DOC", "lesson"), deck_after=1, restore=(),
                 restore_after=0, slides=3, fonts="GenSekiGothic2TW-M", counts="5:0", export_code=0, pngs=None,
                 open_code=0, also_on_open=()):
        self.docs = list(before)
        self.running = running
        self.deck, self.deck_after = deck, deck_after
        self.restore, self.restore_after = list(restore), restore_after
        self.slides, self.fonts, self.counts = slides, fonts, counts
        self.export_code, self.open_code = export_code, open_code
        self.pngs = slides if pngs is None else pngs
        self.also_on_open = list(also_on_open)   # [(polls after open, document)]
        self.pending = []   # [polls left, document]
        self.scripts = []
        self.deck_opened = False
        self.deck_seen_at = None   # index in self.scripts of the first document list that showed the deck

    def poll(self):
        for item in self.pending:
            item[0] -= 1
        for left, document in [item for item in self.pending if item[0] <= 0]:
            self.docs.append(document)
        self.pending = [item for item in self.pending if item[0] > 0]

    def ids(self):
        return [document[0] for document in self.docs]

    def osa(self, script, timeout=120):
        self.scripts.append(script)
        if script.startswith("return application id"):
            return done("true" if self.running else "false")
        if "repeat with d in documents" in script:
            if not self.running:
                return done("")
            self.poll()
            if self.deck and self.deck_seen_at is None and self.deck[0] in self.ids():
                self.deck_seen_at = len(self.scripts) - 1
            return done("".join(f"{d[0]}\t{d[1]}\t{'0' if len(d) > 2 and d[2] else '1'}\n" for d in self.docs))
        if "count of slides of document id" in script:
            wanted = re.search(r'document id "([^"]*)"', script).group(1)
            document = next((d for d in self.docs if d[0] == wanted), None)
            if document is None or self.slides is None:
                return done("", 1)
            return done(str(document[3] if len(document) > 3 else self.slides))
        if 'tell application "System Events"' in script:
            return done("0")
        if "export d to POSIX file" in script:
            if self.export_code:
                return done("", self.export_code)
            wanted = re.search(r'set d to document id "([^"]*)"', script).group(1)
            folder = Path(script.split('export d to POSIX file "', 1)[1].split('"', 1)[0])
            for number in range(1, self.pngs + 1):
                (folder / f"slide{number:03d}.png").write_bytes(b"png")
            self.docs = [d for d in self.docs if d[0] != wanted]
            movies = " ".join(f"{n}:{1 if n == 2 else 0}" for n in range(1, (self.slides or 0) + 1))
            return done(f"{movies}\n{self.fonts}\n{self.counts}" if self.counts is not None else f"{movies}\n{self.fonts}")
        if "close document id" in script:
            wanted = re.search(r'document id "([^"]*)"', script).group(1)
            self.docs = [d for d in self.docs if d[0] != wanted]
            return done()
        if script.rstrip().endswith("to quit"):
            self.running = False
            return done()
        return done()

    def run(self, args, **kwargs):
        if args[:3] == ["open", "-g", "-b"]:
            self.running = True
            self.pending += [[self.restore_after, document] for document in self.restore]
        elif args[:2] == ["open", "-b"] and self.open_code == 0:
            self.deck_opened = True
            if self.deck:
                self.pending.append([self.deck_after, self.deck])
            self.pending += [[polls, document] for polls, document in self.also_on_open]
        return subprocess.CompletedProcess(args, self.open_code if args[:2] == ["open", "-b"] else 0, "", "")

    def sent(self, text):
        return [script for script in self.scripts if text in script]


def run_check(fake, deck, out, timeout="40", fonts_installed=None):
    ticks = iter(range(0, 100_000))
    installed_fonts = fonts_installed or (lambda names: {n: True for n in names})
    with mock.patch.object(keynote_check, "osa", fake.osa), \
            mock.patch.object(keynote_check, "installed", lambda bundle: bundle == keynote_check.NEW), \
            mock.patch.object(keynote_check, "installed_fonts", installed_fonts), \
            mock.patch.object(keynote_check.subprocess, "run", fake.run), \
            mock.patch.object(keynote_check.sys, "platform", "darwin"), \
            mock.patch.object(keynote_check.time, "sleep", lambda seconds: None), \
            mock.patch.object(keynote_check.time, "time", lambda: next(ticks)), \
            redirect_stdout(io.StringIO()) as printed:
        code = keynote_check.main([str(deck), str(out), "--timeout", timeout])
    fake.printed = printed.getvalue()
    return code


class KeynoteCheckTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.folder = Path(self.temporary.name)
        self.deck = write_deck(self.folder / "lesson.pptx", slides=3)
        self.out = self.folder / "keynote"

    def tearDown(self):
        self.temporary.cleanup()

    def exported_ids(self, fake):
        return [re.search(r'set d to document id "([^"]*)"', s).group(1) for s in fake.sent("export d to POSIX file")]

    def test_only_the_new_document_named_after_the_deck_is_exported_and_closed(self):
        fake = FakeKeynote(before=[("USER-DOC", "lesson")])
        self.assertEqual(run_check(fake, self.deck, self.out), 0, fake.printed)
        self.assertEqual(self.exported_ids(fake), ["NEW-DOC"])
        self.assertFalse(fake.sent("front document"))
        self.assertIn(("USER-DOC", "lesson"), fake.docs)   # same name, but it was open before: untouched
        self.assertEqual(len(list(self.out.glob("*.png"))), 3)

    def test_document_reopened_on_launch_is_never_taken(self):
        # Keynote was not running; on launch it reopens the person's document, which shows up before the deck.
        fake = FakeKeynote(running=False, restore=[("USER-DOC", "notes")], restore_after=1, deck_after=3)
        self.assertEqual(run_check(fake, self.deck, self.out), 0, fake.printed)
        self.assertEqual(self.exported_ids(fake), ["NEW-DOC"])
        self.assertIn(("USER-DOC", "notes"), fake.docs)
        self.assertTrue(fake.running)   # a document of the person's is open, so Keynote is not quit

    def test_document_reopened_late_and_first_is_not_taken(self):
        # The reviewer's race: a reopened document of the person's shows up after the deck was opened and before
        # the deck's own document. Its name is not the deck's, so it is skipped and the deck is exported.
        fake = FakeKeynote(running=False, restore=[("USER-DOC", "notes")], restore_after=3, deck_after=4)
        self.assertEqual(run_check(fake, self.deck, self.out), 0, fake.printed)
        self.assertEqual(self.exported_ids(fake), ["NEW-DOC"])
        self.assertIn(("USER-DOC", "notes"), fake.docs)

    def test_late_document_with_another_name_is_ignored(self):
        # A document that appears only after the deck was opened, under another name, is not the deck.
        fake = FakeKeynote(running=False, restore=[("USER-DOC", "notes")], restore_after=4, deck=None)
        self.assertEqual(run_check(fake, self.deck, self.out), 1)
        self.assertFalse(fake.sent("export d"))
        self.assertFalse(fake.sent("close document id"))
        self.assertIn(("USER-DOC", "notes"), fake.docs)

    def test_two_new_documents_with_the_deck_name_are_not_guessed(self):
        fake = FakeKeynote(deck=("A", "lesson"), also_on_open=[(1, ("B", "lesson.pptx"))])
        self.assertEqual(run_check(fake, self.deck, self.out), 1)
        self.assertFalse(fake.sent("export d"))
        self.assertFalse(fake.sent("close document id"))

    def test_same_name_documents_one_poll_apart_are_not_guessed(self):
        # The second one shows up a poll later, while the first is still being confirmed.
        fake = FakeKeynote(deck=("A", "lesson"), deck_after=1, also_on_open=[(2, ("B", "lesson"))])
        self.assertEqual(run_check(fake, self.deck, self.out), 1)
        self.assertFalse(fake.sent("export d") or fake.sent("close document id") or fake.sent("System Events"))
        self.assertIn("分不出", fake.printed)

    def test_same_name_document_reopened_late_with_a_file_is_not_taken(self):
        # The reviewer's case: Keynote reopens the person's own "lesson" (lesson.key, saved) after the document list
        # had settled and before the deck's document appears. It has a file, so it is not this run's import.
        fake = FakeKeynote(running=False, restore=[("USER-DOC", "lesson", True)], restore_after=3, deck_after=5)
        self.assertEqual(run_check(fake, self.deck, self.out), 0, fake.printed)
        self.assertEqual(self.exported_ids(fake), ["NEW-DOC"])
        self.assertIn(("USER-DOC", "lesson", True), fake.docs)

    def test_unsaved_same_name_leftover_with_other_slide_count_is_not_taken(self):
        # The edge left after the second review: an unsaved "lesson" from an earlier, killed run, reopened by Keynote
        # only after the launch wait and two or more polls before the deck's own document. Its slide count (5) is not
        # the PPTX's (3), so it is never taken; when the deck's document then appears, two same-named documents
        # are open and the script stops without touching either.
        fake = FakeKeynote(running=False, restore=[("OLD-DOC", "lesson", False, 5)], restore_after=8, deck_after=6)
        self.assertEqual(run_check(fake, self.deck, self.out), 1, fake.printed)
        self.assertFalse(fake.sent("export d") or fake.sent("close document id") or fake.sent("System Events"))
        self.assertIn(("OLD-DOC", "lesson", False, 5), fake.docs)

    def test_import_reopened_during_the_launch_wait_is_not_taken(self):
        # The final review's case: Keynote was not running and reopens an unsaved "lesson" with the same slide count
        # a few polls after the launch; the real import shows up later. The longer wait after a launch (three equal
        # polls and at least 10 seconds) counts the reopened one as already open, so the deck's own import is taken.
        fake = FakeKeynote(running=False, restore=[("OLD-DOC", "lesson", False)], restore_after=3, deck_after=8)
        self.assertEqual(run_check(fake, self.deck, self.out, timeout="200"), 0, fake.printed)
        self.assertEqual(self.exported_ids(fake), ["NEW-DOC"])
        self.assertIn(("OLD-DOC", "lesson", False), fake.docs)

    def test_launch_wait_needs_three_equal_polls_and_ten_seconds(self):
        clock = {"now": 0.0}
        polls = {"count": 0}

        def documents(bundle):
            polls["count"] += 1
            return []

        def sleep(seconds):
            clock["now"] += seconds

        with mock.patch.object(keynote_check, "documents", documents), \
                mock.patch.object(keynote_check.time, "time", lambda: clock["now"]), \
                mock.patch.object(keynote_check.time, "sleep", sleep):
            self.assertEqual(keynote_check.settled_documents(keynote_check.NEW, 100, 3, 10, since=0), [])
            self.assertGreaterEqual(clock["now"], 10)
            self.assertEqual(polls["count"], 6)        # polls at 0, 2, 4, 6, 8, 10 s
            clock["now"], polls["count"] = 0.0, 0
            self.assertEqual(keynote_check.settled_documents(keynote_check.NEW, 100), [])
            self.assertEqual(polls["count"], 2)        # Keynote was already running: two equal polls are enough

    def test_short_timeout_is_refused(self):
        fake = FakeKeynote()
        with self.assertRaises(SystemExit) as stopped, mock.patch("sys.stderr", new_callable=io.StringIO) as errors:
            run_check(fake, self.deck, self.out, timeout="20")
        self.assertEqual(stopped.exception.code, 2)
        self.assertIn(str(keynote_check.MINIMUM_TIMEOUT), errors.getvalue())
        self.assertEqual(fake.scripts, [])

    def test_document_list_that_keeps_changing_is_reported_as_a_timeout(self):
        fake = FakeKeynote(running=False)
        original = fake.osa
        counter = {"n": 0}

        def osa(script, timeout=120):
            if "repeat with d in documents" in script:   # Keynote keeps reopening documents: never settles
                counter["n"] += 1
                fake.docs.append((f"R{counter['n']}", f"restored {counter['n']}", True))
            return original(script, timeout)

        fake.osa = osa
        self.assertEqual(run_check(fake, self.deck, self.out, timeout="40"), 1)
        self.assertIn("還在變", fake.printed)
        self.assertNotIn("自動化", fake.printed)
        self.assertFalse(fake.deck_opened)

    def test_launch_wait_counts_from_when_keynote_reports_running(self):
        clock = {"now": 0.0}
        answers = iter([False, False, False, True])
        seen = {}

        def is_running(bundle):
            running = next(answers, True)
            if running and "at" not in seen:
                seen["at"] = clock["now"]
            return running

        def settled(bundle, deadline, polls=2, seconds=0, since=None):
            seen["since"], seen["polls"], seen["seconds"] = since, polls, seconds
            return None

        def sleep(seconds):
            clock["now"] += seconds

        with mock.patch.object(keynote_check, "is_running", is_running), \
                mock.patch.object(keynote_check, "settled_documents", settled), \
                mock.patch.object(keynote_check.time, "time", lambda: clock["now"]), \
                mock.patch.object(keynote_check.time, "sleep", sleep), redirect_stdout(io.StringIO()):
            self.assertEqual(keynote_check.open_and_export(keynote_check.NEW, self.deck, self.out, 100, 100,
                                                           launched=True), 1)
        self.assertEqual(seen["since"], seen["at"])
        self.assertGreater(seen["since"], 0)          # not the moment of the launch
        self.assertEqual((seen["polls"], seen["seconds"]), (3, 10))

    def test_signal_after_confirmation_closes_only_its_own_document(self):
        fake = FakeKeynote(before=[("USER-DOC", "notes")])
        original = fake.osa

        def osa(script, timeout=120):
            if "export d to POSIX file" in script:     # SIGTERM arrives while the slides are being exported
                raise keynote_check.Interrupted(signal.SIGTERM)
            return original(script, timeout)

        fake.osa = osa
        self.assertEqual(run_check(fake, self.deck, self.out), 143)
        self.assertEqual([re.search(r'document id "([^"]*)"', s).group(1) for s in fake.sent("close document id")],
                         ["NEW-DOC"])
        self.assertIn(("USER-DOC", "notes"), fake.docs)

    def test_signal_before_confirmation_touches_nothing(self):
        fake = FakeKeynote(deck_after=1)
        original = fake.osa

        def osa(script, timeout=120):
            if "repeat with d in documents" in script and fake.deck_opened and fake.deck_seen_at is not None:
                raise keynote_check.Interrupted(signal.SIGHUP)   # right after the deck shows, before it is confirmed
            return original(script, timeout)

        fake.osa = osa
        self.assertEqual(run_check(fake, self.deck, self.out), 129)
        self.assertFalse(fake.sent("close document id") or fake.sent("export d"))

    def test_document_with_other_slide_count_alone_is_not_taken(self):
        fake = FakeKeynote(deck=("NEW-DOC", "lesson", False, 7))
        self.assertEqual(run_check(fake, self.deck, self.out), 1)
        self.assertFalse(fake.sent("export d") or fake.sent("close document id"))
        self.assertIn("頁數", fake.printed)

    def test_unknown_slide_counts_never_match(self):
        for case in ("keynote", "pptx"):
            with self.subTest(case=case):
                fake = FakeKeynote(slides=None) if case == "keynote" else FakeKeynote()
                deck = self.deck
                if case == "pptx":
                    deck = self.folder / "broken.pptx"
                    deck.write_bytes(b"not a zip")
                    fake.deck = ("NEW-DOC", "broken")
                self.assertEqual(run_check(fake, deck, self.folder / f"out-{case}"), 1)
                self.assertFalse(fake.sent("export d") or fake.sent("close document id"))
        self.assertIn("讀不到 broken.pptx 的頁數", fake.printed)

    def test_pptx_slide_count_reads_the_slide_list(self):
        self.assertEqual(keynote_check.pptx_slide_count(write_deck(self.folder / "five.pptx", slides=5)), 5)
        bad = self.folder / "bad.pptx"
        bad.write_bytes(b"nope")
        self.assertIsNone(keynote_check.pptx_slide_count(bad))

    def test_document_renamed_between_accepted_names_while_confirming(self):
        # The import first shows as "lesson.pptx" and two polls later as "lesson": still the same document (same id).
        fake = FakeKeynote(deck=("NEW-DOC", "lesson.pptx"))
        polls = {"count": 0}
        original = fake.osa

        def osa(script, timeout=120):
            if "repeat with d in documents" in script and fake.deck_opened:
                polls["count"] += 1
                if polls["count"] == 2:
                    fake.docs = [("NEW-DOC", "lesson") if d[0] == "NEW-DOC" else d for d in fake.docs]
            return original(script, timeout)

        fake.osa = osa
        self.assertEqual(run_check(fake, self.deck, self.out, timeout="200"), 0, fake.printed)
        self.assertEqual(self.exported_ids(fake), ["NEW-DOC"])
        closing = fake.sent("System Events")
        self.assertTrue(closing)
        self.assertIn('"警告 \u2013 lesson"', closing[-1])   # the warnings window is matched with the current name

    def test_saved_document_with_the_deck_name_is_never_the_deck(self):
        fake = FakeKeynote(deck=("NEW-DOC", "lesson", True))   # it has a file: not an import from this run
        self.assertEqual(run_check(fake, self.deck, self.out), 1)
        self.assertFalse(fake.sent("export d") or fake.sent("close document id"))

    def test_deck_name_is_compared_in_nfc(self):
        decomposed = write_deck(self.folder / "Cafe\u0301.pptx")    # how a macOS file name may come back
        fake = FakeKeynote(deck=("NEW-DOC", "Caf\u00e9"))
        self.assertEqual(run_check(fake, decomposed, self.out), 0, fake.printed)
        self.assertEqual(self.exported_ids(fake), ["NEW-DOC"])

    def test_no_new_document_means_nothing_is_touched(self):
        # Keynote never shows the deck (stuck on a dialog, or permission not given yet).
        fake = FakeKeynote(before=[("USER-DOC", "警告標誌教學")], deck=None)
        self.assertEqual(run_check(fake, self.deck, self.out), 1)
        self.assertFalse(fake.sent("export d") or fake.sent("close document id") or fake.sent("System Events"))

    def test_warnings_window_is_matched_by_the_identified_document_only(self):
        fake = FakeKeynote(before=[("USER-DOC", "警告標誌教學")], deck_after=3)
        self.assertEqual(run_check(fake, self.deck, self.out), 0, fake.printed)
        closing = fake.sent("System Events")
        self.assertTrue(closing)
        for script in closing:
            self.assertIn('name is "警告 \u2013 lesson" or name is "Warnings \u2013 lesson"', script)
            self.assertNotIn("starts with", script)
        # nothing is clicked before the deck's own document has been identified
        self.assertIsNotNone(fake.deck_seen_at)
        self.assertGreater(fake.scripts.index(closing[0]), fake.deck_seen_at)

    def test_open_failure_stops_at_once(self):
        fake = FakeKeynote(open_code=1)
        self.assertEqual(run_check(fake, self.deck, self.out, timeout="600"), 1)
        self.assertIn("打不開這份簡報", fake.printed)
        self.assertLess(len(fake.sent("repeat with d in documents")), 5)

    def test_failed_export_still_closes_its_own_document(self):
        fake = FakeKeynote(before=[("USER-DOC", "notes")], export_code=1)
        self.assertEqual(run_check(fake, self.deck, self.out), 1)
        self.assertEqual([re.search(r'document id "([^"]*)"', s).group(1) for s in fake.sent("close document id")],
                         ["NEW-DOC"])
        self.assertIn(("USER-DOC", "notes"), fake.docs)

    def test_keynote_started_by_the_check_is_quit_when_nothing_is_open(self):
        fake = FakeKeynote(running=False)
        self.assertEqual(run_check(fake, self.deck, self.out), 0, fake.printed)
        self.assertTrue(fake.sent("to quit"))
        self.assertFalse(fake.running)

    def test_keynote_that_was_running_is_left_running(self):
        fake = FakeKeynote(running=True)
        self.assertEqual(run_check(fake, self.deck, self.out), 0, fake.printed)
        self.assertFalse(fake.sent("to quit"))

    def test_font_lookup_failure_is_reported_as_unconfirmed(self):
        fake = FakeKeynote()
        self.assertEqual(run_check(fake, self.deck, self.out, fonts_installed=lambda names: None), 1)
        self.assertIn("無法確認字型", fake.printed)
        self.assertNotIn("沒裝的字型", fake.printed)

    def test_installed_fonts_returns_none_when_osascript_fails(self):
        failed = subprocess.CompletedProcess(["osascript"], 1, "", "not allowed")
        with mock.patch.object(keynote_check.subprocess, "run", lambda *args, **kwargs: failed):
            self.assertIsNone(keynote_check.installed_fonts(["GenSekiGothic2TW-M"]))

    def test_font_not_installed_fails(self):
        fake = FakeKeynote()
        code = run_check(fake, self.deck, self.out, fonts_installed=lambda names: {n: False for n in names})
        self.assertEqual(code, 1)
        self.assertIn("沒裝的字型", fake.printed)

    def test_unreadable_fonts_fail(self):
        for counts in ("4:0", "4:2", None):
            with self.subTest(counts=counts):
                fake = FakeKeynote(fonts="" if counts != "4:2" else "GenSekiGothic2TW-M", counts=counts)
                out = self.folder / f"keynote-{counts}"
                self.assertEqual(run_check(fake, self.deck, out), 1, fake.printed)
                self.assertIn("讀不到字型", fake.printed)

    def test_deck_without_text_passes_with_no_fonts(self):
        fake = FakeKeynote(fonts="", counts="0:0")
        self.assertEqual(run_check(fake, self.deck, self.out), 0, fake.printed)

    def test_page_count_mismatch_fails(self):
        fake = FakeKeynote(pngs=2)
        self.assertEqual(run_check(fake, self.deck, self.out), 1)
        self.assertIn("頁數和簡報頁數不同", fake.printed)

    def test_unanswered_running_check_stops_before_opening(self):
        fake = FakeKeynote()
        fake.osa = lambda script, timeout=120: subprocess.CompletedProcess(["osascript"], 1, "", "not allowed")
        self.assertEqual(run_check(fake, self.deck, self.out), 1)
        self.assertFalse(fake.deck_opened)

    def test_output_folder_with_files_is_refused_before_keynote_starts(self):
        self.out.mkdir()
        (self.out / "old.png").write_bytes(b"old")
        fake = FakeKeynote()
        self.assertEqual(run_check(fake, self.deck, self.out), 1)
        self.assertEqual(fake.scripts, [])
        self.assertFalse(fake.deck_opened)

    def test_hanging_osascript_is_a_failure_not_a_traceback(self):
        def hang(*args, **kwargs):
            raise subprocess.TimeoutExpired(args[0], kwargs.get("timeout"))
        with mock.patch.object(keynote_check.subprocess, "run", hang):
            result = keynote_check.osa("return 1", timeout=5)
            self.assertIsNone(keynote_check.documents(keynote_check.NEW))
            self.assertIsNone(keynote_check.installed_fonts(["X"]))
        self.assertEqual(result.returncode, 124)

    def test_paths_and_ids_stay_one_applescript_string(self):
        self.assertEqual(keynote_check.applescript_text('a "b" \\c'), '"a \\"b\\" \\\\c"')
        script = keynote_check.export_script(keynote_check.NEW, 'id"1', Path('/tmp/x "y"'), 60)
        self.assertIn('document id "id\\"1"', script)
        self.assertIn('POSIX file "/tmp/x \\"y\\""', script)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_SOIL_MOTION_DECK_TESTS_TEST_KEYNOTE_CHECK_PY_5D19C657B7

if [ -n "$lazypack_backup" ]; then
  lazypack_changed="$(find "$lazypack_backup" -type f -not -name .DS_Store -not -path '*/.venv/*' -not -path '*/node_modules/*' -not -path '*/.git/*' -not -path '*/__pycache__/*' -not -path '*/.pytest_cache/*' -not -path '*/local-examples/*' | LC_ALL=C sort | while IFS= read -r lazypack_file; do
    lazypack_rel="${lazypack_file#"$lazypack_backup"/}"
    if [ -f "$lazypack_skill_dir/$lazypack_rel" ]; then
      cmp -s "$lazypack_file" "$lazypack_skill_dir/$lazypack_rel" || printf '  %s\n' "$lazypack_rel"
    fi
  done)"
  lazypack_removed="$(find "$lazypack_backup" -type f -not -name .DS_Store -not -path '*/.venv/*' -not -path '*/node_modules/*' -not -path '*/.git/*' -not -path '*/__pycache__/*' -not -path '*/.pytest_cache/*' -not -path '*/local-examples/*' | LC_ALL=C sort | while IFS= read -r lazypack_file; do
    lazypack_rel="${lazypack_file#"$lazypack_backup"/}"
    printf '%s\n' "$lazypack_shipped" | grep -qxF -e "$lazypack_rel" || printf '  %s\n' "$lazypack_rel"
  done)"
  printf '%s\n' "soil-motion-deck：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "soil-motion-deck：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "soil-motion-deck：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "soil-motion-deck：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/soil-motion-deck/SKILL.md" && echo "soil-motion-deck installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
