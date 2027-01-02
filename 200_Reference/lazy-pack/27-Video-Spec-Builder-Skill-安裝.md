# 27-Video-Spec-Builder-Skill-安裝

> 版本：2026-07-29 三 Agent 共用版
> 用途：安裝 `video-spec-builder` 全域 skill，讓 Codex、Claude、AntiGravity 都能像影片編導一樣追問需求，產出可交給 HyperFrames 的 `video-spec.md` 分鏡腳本。
> 成品：下載者可直接使用本文文末「內建 Skill 完整安裝內容」建立 `video-tool-evaluation` 與 `video-spec-builder` 兩個共用 Skills。

## 來源與歷史紀錄

- 初次同步日期：2026-06-01。
- 來源 repo：https://github.com/feicaiclub/video-spec-builder
- 來源 commit：`9e73275` / `9e73275b35e827b8f7af4bca900790909d86e63e`。
- 授權：MIT。
- 內嵌檔案數：38 個（VideoSpec package 33 個，加上共用 evaluator 5 個）。
- 三 Agent 共用全域 skill：`{{SYNC_ROOT}}/skills/video-spec-builder/SKILL.md`。

## 三 Agent 相容化調整

- 保留來源的追問工作流、模板、references、Spec Mono theme 與 Full Code 範例。
- 將來源專屬 slash-command、agent delegation、path／file name／frontmatter 改寫為共用契約與三個 Agent adapter。
- 所有可攜路徑一律使用 `{{SYNC_ROOT}}/skills/video-spec-builder`。
- 不自動安裝 HyperFrames、Node.js、FFmpeg 或 npm package；實際 render 仍由 HyperFrames skill / CLI 處理。

## 本機補充：照片紀念影片 Spec 規則

2026-06-14 依實際畢業紀念影片製作流程，已在全域 `video-spec-builder/SKILL.md` 補入：

- 家庭、畢業、典禮、旅行等照片為主的影片，要先列總分鏡，再讓使用者逐鏡指定或確認照片。
- 若使用者要求先確認，正式生成前要輸出完整預覽圖，包含實際取景、文字框、順序與代表性轉場狀態。
- Spec 需記錄取景優先級：人臉、頭頂空間、上半身優先；花束、證書、物件與場景資訊盡量保留。
- 使用者指定每張照片固定停留秒數時，重新計算總長，不要偷改單張秒數來貼近舊總長。
- 文案不可直接使用資料夾名稱，需依照片內容與敘事脈絡重寫；同類連續照片保持文字框樣式與語氣一致。
- 若插入原始影片或現場人聲，Spec 需記錄音樂起點、ducking 區間、目標音量 dB、淡入淡出時間與是否只重混音軌。

## 2026-07-29 聲音規格固定值

- 旁白未指定性別時先確認女聲或男聲，一律經 `voice-reply --voice-gender female|male`
  生成；女聲記錄 Anna Su → HsiaoChen → Apple 神經語音 Shufen → macOS `say`（Meijia），
  男聲記錄跳過 ElevenLabs → YunJhe → Apple 神經語音 Chenghan → 停止報錯（男聲不退到
  `say`）。機密內容記錄 `voice-reply --engine say --voice-gender female|male`（只用本機聲音）。（2026-10-24 依現行聲音路由更正）
- 需要字幕或逐字稿時，Spec 記錄正式 STT 為 Groq → faster-whisper →
  MacWhisper；whisper.cpp 只供明確快速預覽，SenseVoice 只供補充分析。

## 2026-07-29 完整工具評估

- 0-1 與迭代模式都會在 `video-spec.md` 同層建立或更新
  `TOOL_EVALUATION.md`。
- 共用 `video-tool-evaluation` 強制逐項評估 catalog 裡的全部 routing（數量以 `validate_tool_evaluation.py --self-test` 的輸出為準）、素材、聲音、
  STT、剪輯、composition、動效、音訊、字幕與驗證 route；不採用的工具
  也要留下專案理由。
- `video-spec.md` 只有在共用 validator 通過後才能交付 HyperFrames。

## 安裝內容

- `video-tool-evaluation/`：所有影片 Skills 共用的完整 catalog 與 validator。
- `SKILL.md`：video-spec-builder 主要工作流。
- `references/`：0-1 模式、迭代模式、追問題庫、分鏡拆解、組件目錄、節奏規則、spec 規則與對話風格。
- `templates/video-spec-template.md`：`video-spec.md` 輸出模板。
- `examples/video-spec-spacex.md`：完整範例。
- `spec-mono/`：Spec Mono 自訂 HyperFrames theme。
- `Full Code/`：來源 repo 附帶的完整實作參考碼。

## 前置條件

- 製作研究或資料分析型影片時，另安裝 Item 30 的 `video-creation-automation`，共用其 `references/research-evidence.md` 證據契約；一般影片不新增這項依賴。
- Item 16 已把共用主版本連到 Codex、Claude、AntiGravity 各自的原生 skills 入口。
- 建議先安裝 LazyPack Item 26 的 HyperFrames skill suite；`video-spec-builder` 是上游分鏡規格產生器，HyperFrames 是下游渲染器。
- 若要實際 render MP4，HyperFrames 端仍需要 Node.js 22+ 與 FFmpeg。

## 安裝方式

1. 打開本文文末「內建 Skill 完整安裝內容」。
2. 把整段安裝腳本複製到自己的環境執行。
3. 執行前先把 `{{CODEX_HOME}}` 替換成自己的 Codex 設定資料夾，例如 `{{HOME}}/.codex`。
4. 安裝後確認 Item 16 的三 Agent 原生入口，再分別重載 skill 清單。

## 使用方式

- 「我想做一支產品介紹影片」
- 「幫我把這個想法拆成 video-spec.md」
- 「幫我改 video-spec 的第三個鏡頭」
- 「這支短影音節奏太慢，幫我重拆分鏡」
- 「我要做一支可以交給 HyperFrames render 的影片腳本」

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/video-tool-evaluation/SKILL.md" && echo "video-tool-evaluation SKILL.md ok"
python3 "{{SYNC_ROOT}}/skills/video-tool-evaluation/scripts/validate_tool_evaluation.py" --self-test
test -f "{{SYNC_ROOT}}/skills/video-spec-builder/SKILL.md" && echo "video-spec-builder SKILL.md ok"
test -f "{{SYNC_ROOT}}/skills/video-spec-builder/templates/video-spec-template.md" && echo "video-spec-builder template ok"
test -f "{{SYNC_ROOT}}/skills/video-spec-builder/references/question-bank.md" && echo "video-spec-builder references ok"
test -f "{{SYNC_ROOT}}/skills/video-spec-builder/spec-mono/design.md" && echo "Spec Mono theme ok"
```

## 最終檢查清單

- [ ] `video-tool-evaluation` 已安裝，且 55-route validator self-test 通過。
- [ ] `{{SYNC_ROOT}}/skills/video-spec-builder/SKILL.md` 存在。
- [ ] `templates/video-spec-template.md` 存在。
- [ ] `references/` 內 8 個主要參考檔存在。
- [ ] `spec-mono/design.md` 與 `spec-mono/tokens.css` 存在。
- [ ] Codex、Claude、AntiGravity 重載後，說「我想做一支影片」都會觸發 video-spec-builder。
- [ ] 若要接著 render，HyperFrames skill suite 也已安裝。

## 官方參考

- [video-spec-builder GitHub](https://github.com/feicaiclub/video-spec-builder)

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`video-tool-evaluation`、`video-spec-builder`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- video-tool-evaluation ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "video-tool-evaluation：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "video-tool-evaluation：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/video-tool-evaluation"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
references/example-processing-evaluation.md
references/tool-catalog.md
scripts/validate_tool_evaluation.py'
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
    printf '%s\n' "video-tool-evaluation：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/video-tool-evaluation.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "video-tool-evaluation：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/video-tool-evaluation.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "video-tool-evaluation：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "video-tool-evaluation：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "video-tool-evaluation：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/video-tool-evaluation"
# video-tool-evaluation/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-tool-evaluation/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/video-tool-evaluation/SKILL.md" <<'AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_SKILL_MD_0E95F5A366'
---
name: video-tool-evaluation
description: "規劃影片工作流、選影片工具或 provider、寫 VideoSpec 或 storyboard 時使用。先驗證 TOOL_EVALUATION.md。"
metadata:
  version: "0.5.3"
  last-updated: "2027-01-02"
---

# Video Tool Evaluation

Use one shared, full-catalog decision record across every planning-capable video
skill. The purpose is to evaluate every available route, not to force every
tool into one video.

## Trigger Boundary

Run the full workflow when any of these is true:

- the user asks for a plan, storyboard, VideoSpec, tool comparison, provider
  choice, new video, full processing package, website-to-video conversion, or
  Remotion-to-HyperFrames translation;
- the workflow will make multiple tool/provider decisions;
- `video-creation-automation`, `video-processing-automation`,
  `video-spec-builder`, `hyperframes` (including its website workflow),
  `remotion-to-hyperframes`, `code-animation-video`, `local-ai-short-film`,
  `google-flow-video`, or `muse-video` reaches its planning gate.

For an exact one-command operation such as “lint this HyperFrames project”,
“burn this SRT with FFmpeg”, or “render this approved composition”, do not
create a full row set solely for ceremony. Consume the existing approved
`TOOL_EVALUATION.md` when present. If the operation would select a provider,
change framing, upload data, incur cost, or expand scope, run the full
evaluation first.

## Output Contract

Create `TOOL_EVALUATION.md` in the same draft/project folder as the plan,
`video-spec.md`, `SCRIPT.md`, or composition. Read
[references/tool-catalog.md](references/tool-catalog.md) and include every
required route ID exactly once (optional rows at most once). Use
[references/example-processing-evaluation.md](references/example-processing-evaluation.md)
as a complete processing example, not as reusable project reasoning.

Since 2026-12-18 the catalog has a required `asset-music-library` row: the
agent itself searches free-licence music libraries through Openverse and
downloads a chosen track with `media-asset-kit` `media_kit.py music` (CC0, the
Public Domain Mark and CC BY by default; BY-SA, NC and ND only by explicit flag;
every download approved by the person with its file name, source and size; a
credits manifest beside the file). Music the person downloads themselves from a
library with no open API (YouTube Audio Library, Pixabay Music, Uppbeat) stays
in `asset-user-provided`, and generated music in `audio-score-generation` /
`audio-song-generation`. An evaluation written before that date fails
validation until the row is added; write `not-needed` with the project's real
reason when the music is supplied or generated.

Use exactly these columns:

```markdown
| route_id | tool_or_route | status | project_reason | boundary_and_fallback |
|---|---|---|---|---|
```

Write every `route_id` cell as the bare ID: lower case, no backticks, no bold.
`references/tool-catalog.md` prints the IDs in backticks, so copying a catalog
row as it is breaks this. The validator matches the cell exactly, and a
required row written as `` `route-video-creation` `` is skipped without a
message about its format, then reported under `Missing route IDs` although the
row is in the file (checked 2026-12-19: one backticked row gave
`Missing route IDs: route-video-creation`; a file with every ID in backticks
listed every required ID). When rows you can see are reported missing, check
their ID cells for backticks first. Optional rows fail the other way, with a
line-numbered error (below).

Allowed statuses:

- `selected`
- `fallback`
- `not-needed`
- `unavailable`
- `excluded`

`not-needed` is a valid result. It must explain why that route adds no value to
this project. Never leave a route pending, silently omit it, or treat
installation as authorization to use it.

Cell rules the validator enforces (`MIN_TEXT_CHARS`, `MIN_TOOL_CHARS`):

- `project_reason` and `boundary_and_fallback` each need **at least 12
  characters**; `tool_or_route` needs at least 2. Every Chinese character,
  letter, digit, punctuation mark and space counts as 1, so 「維持靜態字幕」 is 6
  and fails while 「片中沒有逐字動態字幕，維持靜態字幕」 passes. The floor exists
  because shorter cells were bare verdicts (「不需要」, "not needed", 「本機即可」)
  that name nothing about the project and cannot be audited later. Short
  Chinese sentences hit it most often: say what in this project makes the route
  unnecessary, and what would bring it back.
- A cell that is only a placeholder is rejected whatever its length: 「待補」,
  「待定」, 「稍後補」, 「不需要」, `TBD`, `TODO`, `N/A`, `pending`, "fill in later",
  "not needed", `…` or `---`, alone or repeated with punctuation and spaces.
  The same words inside a real sentence pass (「字幕稍後由聽寫產生，不需要這條路線」,
  「待補素材由使用者提供…」).
- A template slot left in place (`<為什麼這支片要用>`, `<the price the user agreed
  to>`) is rejected anywhere in a cell; HTML tags without a space pass.

A rejected cell is reported with its line, route ID, column and the reason, for
example `Line 74 caption-hyperframes-dynamic … boundary_and_fallback is too
short: at least 12 characters, found 6`.

Five catalog rows are optional (`OPTIONAL_ROUTE_IDS` in the validator):
`paid-seedance-kie`, `paid-magi2-kie`, `paid-google-flow` and `paid-muse-video`,
marked 需付費、需帳號, 需訂閱、需帳號 or 需帳號, and `stt-whisperx` (added 2026-12-15 as the second formal STT
route). A missing row
counts as `excluded`, so evaluations written before they existed stay valid;
a present row is validated like any other. Write the ID exactly (lower case, no
backticks, five cells): a row that only looks like one of them is rejected, not
read as missing. `media-asset-kit`'s
`kie_video.py submit --yes` runs only when the project's evaluation has the
row written as `selected` (missing or `excluded` stops with exit 6 and prints
the row to add); `google-flow-video`'s `flow_stage.py gate` checks
`paid-google-flow` before the first Flow video that spends credits (and, with
`--route paid-muse-video`, that row before the first Muse video) and lets
`selected` or `fallback` through. Write a
row as `selected` only after the user has the account (and key) and has agreed
to the quoted price or credits. The HyperFrames cloud and Pro
rows stay required and default to `excluded`.

## Workflow

1. Identify the calling video skill and project output folder.
2. Inspect existing assets, project rules, prior approved evaluation, and
   non-secret local availability.
3. Evaluate all route IDs in `references/tool-catalog.md`.
4. Record project-specific reasoning plus the real privacy, cost, credential,
   attribution, framing, timing, timestamp, quality, and fallback boundaries
   that apply.
5. Run:

   ```bash
   python3 "{{SYNC_ROOT}}/skills/video-tool-evaluation/scripts/validate_tool_evaluation.py" \
     "<project-path>/TOOL_EVALUATION.md"
   ```

6. Fix every missing, duplicate, invalid, or placeholder row.
7. Carry only `selected` and `fallback` routes into the downstream plan. Keep
   all other rows in the evaluation as the audit trail.
8. If the chosen route changes during execution, update the row with the
   actual route and fallback reason before delivery.

## Planning Safety

Planning authorizes read-only checks such as `--version`, `--help`, filter
inventory, key-file existence/permission, and API health checks that do not
expose the key.

Planning does not authorize:

- installing software or downloading models;
- spending paid credits or starting a large paid batch;
- uploading private audio, video, images, text, or source code;
- downloading stock assets (including a library track through
  `media_kit.py music get --yes`; `music search` is a read-only query and is
  allowed);
- rendering or publishing;
- automatic vertical reframing, 9:16 crop, or source-media crop.

Ask only when a selected route crosses a cost, privacy, licensing, download,
upload, or material output boundary not already approved by the user/project.

## Shared Preferences

- STT formal order: Groq `whisper-large-v3-turbo` → WhisperX `large-v3-turbo`
  → faster-whisper `large-v3-turbo` → MacWhisper; two or more speakers skip Groq
  and use WhisperX with speaker labels (`stt-whisperx`). whisper.cpp is explicit
  quick preview only.
  SenseVoice is supplementary analysis, not the timed final transcript.
- TTS first resolves female or male. Video narration runs `voice-reply --use narration`;
  plain replies drop `--use narration`. Engine order for both: `knowledge/聲音生成路由.md`.
  Sensitive content uses only local Apple voices
  (`voice-reply --engine say --voice-gender female|male`).
- 素材來源先問（2027-01-01 使用者更正，不設預設）：片子需要配樂、音效或 B-roll 時，規劃階段用選項一次問完三種各用哪一種
  （素材庫／AI 生成／程式合成〔只有配樂、音效〕／這支片不需要；使用者交代時講明的不重問），在 `TOOL_EVALUATION.md` 最後加一節：

  ```markdown
  ## 素材來源

  | 種類 | 來源 | 誰在何時決定 |
  | :-- | :-- | :-- |
  | 配樂 | 素材庫 | 王小明 2027-01-01 |
  | 音效 | 程式合成 | 王小明 2027-01-01 |
  | B-roll | 不需要 | 王小明 2027-01-01 |
  ```

  評估表裡 `asset-*`、`audio-score-generation`、`audio-sfx-*` 這幾列的 `selected`／`fallback` 要和這張表一致：表裡選素材庫的，
  生成類的列不可以自己寫成 `fallback`。沒有人可以問（排程、非互動呼叫）就寫「待問」並停在規劃。選了 AI 生成不等於同意付費或上傳。
  題目與記法：`video-creation-automation/references/quick-intake.md`〈素材來源〉，同一輪也問該檔〈個人風格檔裡還沒決定的事〉；檢查：
  `video-creation-automation/scripts/asset_sources_check.py <資料夾>`（取素材、生成或算圖前加 `--before-assets`，沒填齊會擋）。
  本技能的 validator 不看這一節。
- Pexels requires a usable local key, quota check, source/creator tracking, and
  an approved download route.
- Free-licence music the agent fetches goes through `asset-music-library`
  (`media_kit.py music`): CC0, PDM or CC BY unless the person accepts BY-SA, NC
  or ND for this project (ND never inside a video); the person approves each
  `get` plan (name, source, size) and only then the agent adds the printed
  `--yes --approved-plan <code>`; CC BY credit lines go on screen or in the
  description.
- Use FFmpeg Full when `subtitles`, `ass`, or `drawtext` is selected.
- Kokoro stays removed. Python `openai-whisper`, the OpenAI Whisper API, and
  direct HyperFrames TTS/STT are not default speech routes.
- Preserve source aspect ratio and framing unless the user explicitly requests
  a change.

## Integration Rules

- `video-creation-automation`: validate before the SCRIPT approval gate.
- `video-processing-automation`: validate before smart cut, cloud upload, or
  any other mutation.
- `video-spec-builder`: create/update the evaluation beside `video-spec.md` and
  validate both before handoff.
- `hyperframes`: validate before composition HTML is written, unless this is a
  small direct edit using an already approved evaluation.
- `hyperframes` website workflow (`hyperframes/references/website/`, formerly
  `website-to-hyperframes`): validate after strategy is locked and before the
  storyboard/script gate.
- `remotion-to-hyperframes`: validate during translation planning and before
  generating HTML.
- `code-animation-video`: validate in its step 0, before composition HTML is
  written; update the affected rows when a route changes during the
  autonomous run (for example an STT fallback or a declared silent cut).
- `google-flow-video` and `muse-video`: validate in step 1, before the shot
  list is approved. The site's own optional row (`paid-google-flow`,
  `paid-muse-video`) is checked again by `flow_stage.py gate` before the first
  request that spends credits or weekly usage; a film that mixes both sites
  needs both rows and both gate runs. The measured checks of the clips and the
  finished film (`film_check.py`) belong to `verify-ffprobe`.
- `hyperframes-cli` and the local media steps in `hyperframes/references/media-local.md`
  (formerly `hyperframes-media`): consume the approved evaluation for direct
  operations; invoke this skill if they must choose a route/provider.

## Agent Execution Notes

- Shared steps: all three Agents use this same catalog, statuses, output shape,
  safety boundary, validator, and downstream handoff.
- Codex adapter: use available terminal/browser/native media tools for
  read-only checks and shared scripts for validation.
- Claude adapter: use the same package through the shared skills entrypoint and
  the available terminal/native adapters.
- AntiGravity adapter: use the same package through the shared skills
  entrypoint and the available terminal/native adapters.
- Fallback: if an Agent lacks a native capability, record it as unavailable or
  use the approved shared CLI/API/browser route; do not delete the route.
- Verification: every adapter must produce a validator-passing
  `TOOL_EVALUATION.md` with the same required route IDs.

## Verification

- `python3 scripts/validate_tool_evaluation.py --self-test` passes.
- A complete realistic evaluation passes.
- Removing one required route makes validation fail.
- A cell under 12 characters fails with the minimum, the actual count, the
  column and the row; a placeholder-only cell fails; a sentence that merely
  contains 待補 or 稍後 passes.
- The calling video skill names this shared package rather than maintaining a
  private copy of the catalog.
- All three native skill entrypoints resolve to the same global package.
AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_SKILL_MD_0E95F5A366

# video-tool-evaluation/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-tool-evaluation/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/video-tool-evaluation/agents/openai.yaml" <<'AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "Video Tool Evaluation"
  short_description: "Evaluate every video tool before choosing a workflow"
  default_prompt: "Use $video-tool-evaluation to assess every available video tool before selecting a video workflow."
AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_AGENTS_OPENAI_YAML_DEB9755D27

# video-tool-evaluation/references/example-processing-evaluation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-tool-evaluation/references/example-processing-evaluation.md")"
cat > "{{SYNC_ROOT}}/skills/video-tool-evaluation/references/example-processing-evaluation.md" <<'AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_REFERENCES_EXAMPLE_PROCESSING_EVALUATION_MD_4DB522276E'
# Example: 16:9 Talking-Head Processing Evaluation

Scenario: an existing 16:9 talking-head recording needs silence cleanup,
Traditional Chinese subtitles, BGM ducking, a cover, metadata, and a final
upload package. The speaker's original human voice is retained.

The two `paid-*-kie` rows are optional (a missing row counts as `excluded`); they are
kept here to show how to write them.

Each `project_reason` and `boundary_and_fallback` cell below is a full clause:
the validator needs at least 12 characters in each (a Chinese character counts
as 1) and rejects a cell that is only a placeholder such as 「待補」 or `TBD`.
Supplied music, including a track the person downloaded themselves from a
free-licence music library, is recorded in `asset-user-provided`; a track the
agent searches and downloads through Openverse is `asset-music-library`, which
every evaluation must assess (here `not-needed`, because the BGM is supplied).

| route_id | tool_or_route | status | project_reason | boundary_and_fallback |
|---|---|---|---|---|
| route-video-creation | Video Creation Automation | not-needed | A complete source recording already exists, so rebuilding the video from an idea would duplicate work. | Keep the existing-video route; switch only if the recording is rejected and a new composition is requested. |
| route-video-processing | Video Processing Automation | selected | The requested smart cut, captions, audio mix, cover, metadata, and package are this workflow's direct outputs. | Preserve the 16:9 source and pause at title or short-candidate choices that require user input. |
| planning-direct | Processing workflow plan | selected | The processing skill already covers the required edit, subtitle, audio, cover, and packaging decisions. | Record the plan here before any cut or upload; escalate only if the creative scope becomes a new video. |
| planning-video-spec-builder | Video Spec Builder | not-needed | No new shot design or animated storyboard is needed for a straightforward talking-head edit. | Invoke VideoSpec only if new scenes, complex motion, or shot-level redesign is added. |
| route-website-to-hyperframes | HyperFrames website workflow | not-needed | No website is a source of brand evidence, messaging, or captured media for this recording. | If a product site becomes a required visual source, capture it only after URL and reuse scope are approved. |
| route-remotion-to-hyperframes | Remotion to HyperFrames | not-needed | The project contains video footage rather than a Remotion source-code composition. | Use the migration skill only after explicit Remotion source translation is requested. |
| route-code-animation | code-animation-video autonomous code-driven animation | not-needed | This job edits a recorded talking-head clip; no scene has to be drawn as SVG, Canvas or HTML animation. | Re-evaluate only if the user asks for a new animated segment such as an animated intro or lyric sequence; otherwise keep editing the footage. |
| gen-local-ai-film | local-ai-short-film local generative film | not-needed | Every shot already exists as recorded footage, so no scene has to be generated by MiniMax H3. | Re-evaluate only if the user asks for new generated shots and `local_film_setup.py status` reports an installed runtime; otherwise keep editing the footage. |
| gen-colab-ai-film | local-ai-short-film on a rented Colab G4 | not-needed | Every shot already exists as recorded footage, so no generated shots and no Colab compute units are needed. | Re-evaluate only if new generated shots are requested; the user must first accept the H3 licence-region risk of Colab and approve the printed cost before any `--yes` run. |
| gen-minimax-h3-cloud | media-asset-kit MiniMax H3 cloud shots | not-needed | Every shot already exists as recorded footage, so no paid cloud generation is needed for this edit. | Re-evaluate only if new generated shots are requested; then show `minimax_h3.py estimate` to the user and wait for approval before any `--yes` run. |
| paid-seedance-kie | Seedance 2.5 on Kie.ai via kie_video.py | excluded | Every shot already exists as recorded footage, so no paid complex-action shot has to be generated. | Needs a Kie.ai account, credits and a key; re-evaluate only if a generated action shot is requested, then show `kie_video.py estimate` and wait for a yes before `submit --yes`. |
| paid-magi2-kie | MAGI-2 on Kie.ai | excluded | No generated shot is needed, and this route has no adapter or confirmed price yet. | Mark `unavailable` if a cloud fallback is ever needed and re-check Kie.ai's official MAGI-2 docs and pricing first. |
| asset-user-provided | Existing recording and brand assets | selected | The source video, approved logo, vocabulary, and BGM are the authoritative production inputs. | Keep originals unchanged, work from local copies, and verify every referenced path before packaging. |
| asset-music-library | media-asset-kit `media_kit.py music` (Openverse search and approved download) | not-needed | The user supplied an approved instrumental BGM file, so no library track has to be found or downloaded. | If that BGM is withdrawn, first change this row to `selected` or `fallback` with the reason and re-run the validator (otherwise `get --yes` stops with exit 6), run `music search` (CC0, PDM or CC BY by default), show the person the `get` plan (file, source, size, licence) and add the printed `--yes --approved-plan <code>` only after a yes; put the CC BY credit line in the description. |
| asset-image-generator | Shared Image Generator | fallback | A generated cover background may help only if no suitable source frame can support the chosen title. | Do not generate before cover direction is approved; use the active Agent adapter and disclose limitations. |
| asset-pexels | Pexels photo and video search | not-needed | The talking-head package does not require B-roll, and stock media would add attribution and editorial review. | If B-roll is later requested, check key and quota, present a manifest, and download only selected originals. |
| asset-wikimedia-commons | Wikimedia Commons licensed photos via find_images.py | not-needed | Every visual comes from the source recording, and no fact or object in the talk needs a documentary photo. | If a real-world photo is later needed, run `find_images.py search`, download only the chosen file with `get`, show its CREDITS.md author, licence, and source on screen, and keep edited CC BY-SA images under CC BY-SA. |
| asset-website-capture | Browser website capture | not-needed | No web UI, product page, or live brand surface needs to appear in the final edit. | Capture only a user-approved URL and record whether screenshots may be redistributed. |
| asset-background-removal | HyperFrames u2net remove-background | not-needed | The speaker remains in the original scene, with no transparent overlay or text-behind-subject treatment. | If separation is added, distinguish subject cutout from hole-cut plate and do not claim true inpainting. |
| asset-sfx-cc0 | media-asset-kit CC0 sound-effect library | not-needed | The talking-head edit keeps its recorded room sound and adds only the approved BGM, so no extra effects are planned. | If a transition or cover reveal needs a sound, search `media_kit.py sfx` and record the Freesound id from `manifest.json`. |
| title-hyperframes-css | HyperFrames live titles | not-needed | The deliverable is a conventional processed video package rather than an HTML motion composition. | Use live titles only if the user adds an animated composition section and approves HyperFrames. |
| title-imagemagick | ImageMagick title card | fallback | A deterministic local title card can replace generated cover text or supply a simple intro if requested. | Verify Chinese font rendering and dimensions; otherwise use a clean cover background plus approved design tool. |
| voice-human | Original speaker recording | selected | Retaining the real speaker preserves identity, emotion, and natural timing without synthesis. | Do not replace or clone the voice; use cleaned original audio and measure the final mix. |
| voice-female-route | Female TTS route | not-needed | The project keeps the recorded speaker and has no missing female narration. | If female narration is added, confirm the choice and run `voice-reply --use narration --voice-gender female` (order in `knowledge/聲音生成路由.md`). |
| voice-male-route | Male TTS route | not-needed | The project keeps the recorded speaker and has no missing male narration. | If male narration is added, run `voice-reply --use narration --voice-gender male`; the male route ends at Apple neural Chenghan and stops instead of `say`. |
| voice-offline | Local private TTS route | not-needed | No synthetic reading is needed, so private text does not need local speech generation. | If confidential pickup lines are requested, use `voice-reply --engine say` with the narrator's `--voice-gender` (`female` or `male`; the on-device neural voice of that gender) and do not upload the text. |
| voice-ming | Ming 3.0 TTS | unavailable | No synthetic narration is needed, and this machine leaves Ming off in `engines.json`. | Only where `engines.json` switches it on with a runner that stays on that machine and consented reference voices. |
| voice-breeze-blue | Breeze Blue public voice | not-needed | The recorded speaker stays, so no Breeze Blue narration is generated. | Breeze uploads text and uses hand-claimed credits; use only after narration is approved, and stop for the user on same-gender voice clashes. |
| voice-elevenlabs-anna | ElevenLabs Anna Su | not-needed | No female synthetic narration is required for this human-voice edit. | Male narration only after a male voice is picked by listening; confirm credits before any later large batch. |
| voice-edge-hsiaochen | Edge-TTS HsiaoChen | not-needed | No female synthetic fallback is required while the original speaker audio is usable. | Edge uploads text; use only after a female TTS need is approved and the earlier narration engines are unavailable. |
| voice-edge-yunjhe | Edge-TTS YunJhe | not-needed | No male synthetic narration is required while the original speaker audio is retained. | Edge uploads text; use only after male TTS is requested, then Apple neural Chenghan; the male route stops with an error instead of falling back to say. |
| voice-macos-say | macOS say | not-needed | The current edit needs no synthetic pickup lines or privacy-only narration. | Keep it as the local last resort: neural Shufen or Chenghan first, and `say` Meijia only to end the female route; the male route never ends in `say`. |
| voice-voxcpm2 | VoxCPM2 voice cloning | excluded | The user did not request authorized cloning or voice design, and the human source audio is sufficient. | Do not load a cloning profile without explicit scope, consent, and authorized reference audio. |
| voice-breezyvoice | BreezyVoice through voice-reply | excluded | The speaker's own recorded voice is the narration and no character dialogue is generated. | Only where `engines.json` switches it on, with a consented reference voice; never substitute it for the speaker's real voice. |
| stt-groq | Groq whisper-large-v3-turbo | selected | It is the approved first formal STT route and provides strong multilingual transcription with timestamps. | Upload only under the standing project approval; fall back immediately on key, quota, network, model, or upload failure. |
| stt-whisperx | WhisperX large-v3-turbo | fallback | It is the first local formal transcript when Groq cannot be used, with word alignment on this Mac. | Run `install_whisperx.sh --check` first; the single-speaker talk needs no `--speakers on`, and the fallback reason is reported. |
| stt-faster-whisper | faster-whisper large-v3-turbo | fallback | It provides the local formal transcript when Groq and WhisperX cannot be used. | Confirm the local model footprint before first download and report the fallback reason and elapsed time. |
| stt-whisper-cpp | whisper.cpp preview | not-needed | This job requires a final-quality transcript rather than an explicitly requested rapid preview. | Use only if the user asks for quick preview; never let it replace the formal local fallback silently. |
| stt-macwhisper | MacWhisper | fallback | It remains the final Whisper comparison route if Groq, WhisperX and faster-whisper cannot deliver usable timestamps. | Verify installed CLI entitlement and validate SRT timecodes before accepting its output. |
| stt-sensevoice | SenseVoice supplementary analysis | not-needed | The clear Mandarin talking-head audio needs timed captions, not emotion or sound-event tagging. | Use only as a Chinese or Cantonese cross-check; do not present its untimed text as final SRT. |
| edit-auto-editor | Auto-Editor smart cut | selected | Removing long pauses will tighten the talking-head pacing before transcript timestamps are generated. | Normalize VFR to CFR and verify stream order first; compare duration and inspect cuts for clipped words. |
| edit-ffmpeg-clip | FFmpeg deterministic trims | fallback | Manual trims can repair isolated cut errors or produce an approved highlight without another smart-cut pass. | Preserve source aspect ratio, map video and audio explicitly, and verify boundary frames. |
| compose-hyperframes | HyperFrames composition | not-needed | The requested package does not need new animated scenes or a seekable HTML composition. | Select it only if the scope adds motion graphics or redesigned scenes that cannot be simple overlays. |
| compose-playwright-ffmpeg | Browser capture and FFmpeg | not-needed | No browser-rendered fallback composition is needed for this conventional edit. | Use only if an approved HTML renderer is required and HyperFrames cannot meet the project constraint. |
| translate-remotion | Remotion translation | not-needed | There is no React or Remotion source code in the project. | If source code appears, lint it first and document unsupported patterns before translation. |
| motion-gsap | GSAP motion | not-needed | No new timeline-based motion graphics are required for the approved talking-head package. | If motion graphics are added, use deterministic seekable timelines and validate every scene. |
| motion-animejs | Anime.js motion | not-needed | The project has no animation requirement that benefits from Anime.js over the normal processing path. | Select only with an approved composition and a documented adapter reason. |
| motion-waapi-css | WAAPI or CSS motion | not-needed | A conventional cut and subtitle burn does not require lightweight browser animation. | Use only for an approved HTML overlay or composition with deterministic timing. |
| motion-lottie | Lottie assets | not-needed | No existing After Effects or dotLottie asset is part of the supplied materials. | Add only after licensing, local asset availability, looping, and render behavior are verified. |
| motion-three-webgl | Three.js or WebGL | not-needed | The talking-head edit has no 3D model, product rotation, or shader scene requirement. | Select only after a 3D asset and GPU-supported composition are explicitly approved. |
| motion-typegpu-webgpu | TypeGPU or WebGPU | not-needed | The requested output does not need an experimental GPU-rendered visual effect. | Require runtime support and a deterministic fallback before using WebGPU in a deliverable. |
| motion-audio-reactive | Audio-reactive animation | not-needed | BGM should support speech quietly rather than drive visible rhythmic animation. | If selected later, derive deterministic analysis data and keep captions legible during peaks. |
| grade-hyperframes-media-treatment | HyperFrames media-treatment and grade-compare | not-needed | The footage is graded in the processing route's FFmpeg pass and no HyperFrames composition holds it, so a `data-color-grading` treatment would add nothing. | If a HyperFrames composition is added, grade its footage with `media-treatment` locally, never a CSS filter. |
| previs-blender | Blender 3D previs | not-needed | The source is a single fixed talking-head camera, so there is no layout or camera move to rehearse. | Re-evaluate if new 3D scenes or complex generated camera moves are added. |
| audio-ffmpeg | FFmpeg Full audio processing | selected | The final package needs stream mapping, BGM fades, measured levels, and a verified audio stream. | Use FFmpeg Full, state the measurement basis, and remux instead of rerendering when only audio changes. |
| audio-mix-audio | mix_audio.py BGM ducking | selected | The requested background music must lower under speech without changing the approved 16:9 framing. | Record duck timing and target dB, then measure source, music bed, and final mix. |
| audio-song-generation | Suno, or media-asset-kit song-vocals (YuE2 / ACE-Step 1.5 XL) | not-needed | The video uses an approved instrumental BGM file and nobody sings on it. | If a sung track is requested later, ask about Suno first, then whether the use is commercial, before choosing YuE2 or ACE-Step. |
| audio-sfx-synth | code-animation-video sfx_synth.py (sfx_engine) | not-needed | The edit keeps the approved BGM and adds no designed sound effects. | If cuts, pop-ins or stickers later need effects, build a cue sheet from the cut list and render it offline. |
| audio-score-generation | media-asset-kit MiniMax Music 3 score (AI 生成), bgm_synth.py (程式合成) | not-needed | The user already supplied an approved instrumental BGM file. | If that file is withdrawn, ask the person again which source to use for music and update 〈素材來源〉 before generating anything. |
| audio-hyperframes-measure | HyperFrames audio, normalize-audio and beats | not-needed | Loudness and ducking are measured on the FFmpeg mix with `mix_audio.py` and ffmpeg loudnorm; there is no HyperFrames timeline to write volumes into. | Use `audio --json` with the default local quality if a HyperFrames composition is added; `--quality best` uploads to HeyGen and needs approval. |
| audio-stem-separation | media-asset-kit BS-RoFormer stems | not-needed | The approved BGM is an instrumental file and the speech track is clean, so nothing has to be separated. | If the only available music contains vocals, split it with `media_kit.py stems` and check the instrumental for artefacts before mixing. |
| caption-srt | Validated Traditional Chinese SRT | selected | A separate, editable timed subtitle file is required for accessibility and platform upload. | Generate after the final cut, apply vocabulary without changing timecodes, and run SRT validation. |
| caption-libass-drawtext | FFmpeg Full subtitles and drawtext | selected | The user wants a readable burned-caption master in addition to the separate SRT. | Confirm FFmpeg Full filters and font rendering; preserve a clean master without burned captions. |
| caption-opencv-pillow | OpenCV and Pillow subtitle fallback | fallback | It provides a cross-platform burner only if the required FFmpeg Full filters are unavailable. | Expect slower processing and verify Chinese fonts, sync, frame rate, audio remux, and output quality. |
| caption-hyperframes-dynamic | HyperFrames animated captions | not-needed | Static burned subtitles meet the brief; word-level animated captions would change the visual style. | Use only with a separately approved HyperFrames composition and verified word timestamps. |
| verify-hyperframes | HyperFrames quality checks | not-needed | No HyperFrames composition is selected for this conventional edit. | If scope changes, require `lint`, `check --json` (layout, motion, contrast, craft), `snapshot --review` without `--describe`, and playback review. |
| verify-ffprobe | ffprobe final media verification | selected | Resolution, aspect ratio, duration, codec, frame rate, and both streams must be confirmed before delivery. | Fail delivery if video or audio is missing, framing changed, or duration differs unexpectedly. |
| verify-remotion-ssim | Remotion SSIM comparison | not-needed | No Remotion baseline or HyperFrames translation exists to compare. | If migration is added, align pixel format and color space before measuring the correct tier threshold. |
| handoff-video-processing | Titles, cover, metadata, highlights, and package | selected | The final request explicitly includes a publish-ready folder beyond the edited video itself. | Pause for title and optional highlight selection, then package only approved artifacts and notes. |
| render-hyperframes-cloud | HyperFrames cloud, Lambda and Cloud Run rendering | excluded | Nothing is rendered by HyperFrames in this edit, and cloud rendering would upload the project and use an account or billing the user has not approved. | Local `render` is the route if a composition is added; cloud only after explicit approval of upload and cost. |
| share-hyperframes-review | HyperFrames share and publish | excluded | Delivery is the local package; a share link would upload the edit to HeyGen and publish it beyond the user. | Hand over local files; any share needs the user's go-ahead and audience choice. |
| paid-hyperframes-auto | HyperFrames auto (HeyGen talking-head effects) | excluded | The edit's captions come from the local transcript, and auto would send the recording's audio to HeyGen and bill an account the user has not approved. | Keep the local caption route; auto only after explicit approval of the upload and cost. |
| account-hyperframes-media-use | Upstream HyperFrames media-use (HeyGen) | excluded | The not-installed media-use skill needs a HeyGen sign-in, credits and uploads, and the local voice, STT, cutout and SFX routes already cover this edit. | Keep the local routes; installing or using media-use is a separate maintainer and user decision. |
| account-hyperframes-figma | Upstream HyperFrames figma | excluded | No Figma file is a source for this recording edit, and the not-installed skill would need a FIGMA_TOKEN. | Ask for exported frames if a design file becomes a source. |
| overlap-hyperframes-slideshow | Upstream HyperFrames slideshow | excluded | The deliverable is a video package, not a presentation deck, and HTML decks belong to soil-html-deck. | Route any deck request to soil-html-deck. |
| paid-hyperframes-reverse-any-video | Upstream HyperFrames reverse-any-video | excluded | Nothing is being rebuilt from another video; the not-installed skill needs a paid Pro plan and defaults to cloud rendering. | Keep editing the source footage; frame comparison of a port uses translate-remotion and verify-remotion-ssim. |
| paid-hyperframes-style-sampling | Upstream HyperFrames style-sampling | excluded | No Pro style template is needed for a talking-head edit, and the not-installed skill needs a paid Pro plan. | Plan any borrowed look locally with hyperframes `references/look.md`. |
| exclude-kokoro | Kokoro exclusion | excluded | Kokoro was removed from the approved TTS stack and must not reappear through an old example. | Use the gender-gated shared voice route if synthesis is later requested. |
| exclude-openai-whisper | openai-whisper and OpenAI API exclusion | excluded | These routes duplicate the approved Groq, WhisperX and faster-whisper stack without a project benefit. | Use them only for an explicit, separately approved comparison and record the resulting cost or model download. |
| exclude-hyperframes-built-in-speech | HyperFrames built-in speech exclusion | excluded | Direct built-in TTS and raw-audio STT would bypass the shared gender and Groq-first routing rules. | HyperFrames may normalize an approved transcript, but provider selection stays in the shared speech routes. |
| exclude-vertical-short | Automatic 9:16 crop exclusion | excluded | The user requires the original 16:9 composition and did not request reframing or a vertical variant. | Preserve source dimensions and framing; make any later format change an explicit, previewed decision. |

## 素材來源

| 種類 | 來源 | 誰在何時決定 |
| :-- | :-- | :-- |
| 配樂 | 使用者提供 | 王小明 2027-01-01（交代時給了配樂檔） |
| 音效 | 不需要 | 王小明 2027-01-01 |
| B-roll | 不需要 | 王小明 2027-01-01 |
AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_REFERENCES_EXAMPLE_PROCESSING_EVALUATION_MD_4DB522276E

# video-tool-evaluation/references/tool-catalog.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-tool-evaluation/references/tool-catalog.md")"
cat > "{{SYNC_ROOT}}/skills/video-tool-evaluation/references/tool-catalog.md" <<'AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_REFERENCES_TOOL_CATALOG_MD_6592FBEAB8'
# Shared Video Tool Catalog

Every planning-capable video workflow must assess every route below, except the
rows under "Optional paid routes", which may be left out. Selection
is not required; explicit, project-specific `not-needed`, `unavailable`, and
`excluded` decisions are valid.

## Required Route IDs

### Workflow routing

| route_id | Tool or decision to assess |
|---|---|
| `route-video-creation` | Use `video-creation-automation` when no source video exists and the work starts from an idea, script, or assets; also when the user's own recorded talk, interview or story should become a styled vertical short (live-action Type 04) or a styled landscape talk video (live-action Type 05). |
| `route-video-processing` | Use `video-processing-automation` when raw or finished video already exists and needs editing, captions, packaging, or enhancement; a live-action Type 04 or Type 05 only borrows its cut and transcription scripts and marks this row not-needed. |
| `planning-direct` | Use the calling skill's direct interview/plan when its existing gate is sufficient. |
| `planning-video-spec-builder` | Use `video-spec-builder` when shot-level requirements, capabilities, or storyboard decisions need deeper clarification. |
| `route-website-to-hyperframes` | Use the `hyperframes` skill's website workflow (`references/website/workflow.md`; formerly the `website-to-hyperframes` skill) when a live website is the source of brand/product evidence and capture assets; capture keeps `--skip-vision` unless uploading the captured images is approved. |
| `route-remotion-to-hyperframes` | Use `remotion-to-hyperframes` only for an explicit source-code migration from Remotion. |
| `route-code-animation` | Use `code-animation-video` when the video itself is a code-driven SVG/Canvas/HTML animation the agent should finish autonomously: a narrated explainer (clause-cued frames, three-color theme, optional licensed-photo and AI-clip layers) or a lyric MV, teaching or greeting animation (measured audio first, verbatim lyrics or specified text, a pilot render before the full render); both end in measured spot-checks and an honest delivery report. |
| `gen-local-ai-film` | Use `local-ai-short-film` for a generative 16:9 AI short drama (character sheets, scene masters and first frames drawn through `codex_frames.py`, each tried with the Codex CLI's built-in image_gen, then AntiGravity's Gemini, then local Qwen, with upstream's Qwen stages filling anything still missing; on an Apple Silicon Mac with 64 GB of unified memory the whole film, or a rap battle, is made locally with `media-asset-kit` `film_mac.py run`, which runs upstream's `make_film.py` / `make_battle.py` unchanged and only swaps the NVIDIA-only tools for this Mac's (upstream's `h3_shot.py` on a GGUF ComfyUI, DMAD 4 steps by default; Breeze TTS 2 reference voices; Music 3; faster-whisper on the CPU), stopping at each of upstream's human gates (film: first-frame sheet, reference voices, H3 frame check, finished film) after that gate's self-checks; single upstream tools go through `film_mac.py tool`, the white-model dance reference, character swap and small-face refine through `h3_upstream.py`, line fixes through `vc_swap_mac.py`, and `h3_local.py` only for quick prompt tests; the 1080p upscale runs through `media_kit.py upscale` (Apple's built-in scaler for near and medium shots, FlashVSR+ 2x for wide shots and dance) instead of RTX VSR; upstream dialogue defaults: a Breeze TTS 2 or rights-cleared reference voice, MiniMax H3 speaking the lines from it, misread lines on Ming-3.0-TTS then BreezyVoice; MiniMax H3 video, Music 3 score; the upload pack follows upstream's upload-pack sub-skill and its `check_pack.py`, not `handoff-video-processing`, while post-production the template cannot do (still-image push-ins, dissolves, title cards, room tone) goes to `route-video-processing`; record the dialogue route and engines in this row's reason) only when `local_film_setup.py status` reports an installed runtime on a qualifying Windows + NVIDIA machine, or on an Apple Silicon Mac with 64 GB of unified memory where `film_mac.py check` lists no missing component for the stages to run; assess its non-commercial components, the H3 licence region exclusions, and the required AI-generated disclosure. |
| `gen-colab-ai-film` | Use `local-ai-short-film` in Colab mode (`local_film_setup.py colab`) to run the same 16:9 AI short-drama workflow on a rented Google Colab G4 GPU when no qualifying local GPU exists: H3 shots only (`start --h3-only` then `batch`), the whole film in the cloud (`start`, `smoke`, then `film` one upstream gate segment per call), or local + Colab together (`hybrid`); on a 64 GB Apple Silicon Mac only when many shots must be finished fast, otherwise that Mac uses `gen-local-ai-film` through `film_mac.py`; character sheets, scene masters and first frames are drawn from the local machine with the Codex CLI first and Gemini second (`codex_frames.py`), and upstream's Qwen in the cloud only fills what both could not make; assess the user's Google AI plan or Colab compute units and the cost printed before each `--yes`, the recorded user acceptance that Colab G4 machines run in the US/EU (MiniMax H3 licence-excluded regions), that the film folder must live inside the upstream copy with deliverables copied back to the project, the non-commercial components, and the required AI-generated disclosure. |
| `gen-minimax-h3-cloud` | Use `media-asset-kit` `minimax_h3.py` to generate 4-15 s MiniMax H3 shots in the cloud (text, first frame, first+last frame, or reference images/video/audio) when no qualifying local GPU exists or only a few generated shots are needed; on an Apple Silicon Mac with 64 GB of unified memory where `media_kit.py status` shows `h3local` installed, the same row also covers local, offline first-frame H3 clips through `media-asset-kit` `h3_local.py` (DMAD 4 steps by default, 4-12 s per clip; `code-animation-video` calls it with `ai_video.py run --runner h3local`; measured on an M5 Pro 64 GB: 672x384 about 4 min per 3 s clip, 1344x768 about 3.5x; record "local h3local" in the reason; a whole AI short drama or rap battle on that Mac is `gen-local-ai-film` through `film_mac.py`, not this row); assess the per-second price shown by its estimate (cloud) or the time estimate (local) and get explicit user approval before `--yes`, the upload of prompt and inputs (cloud only), the first-frame versus reference-audio exclusivity, the H3 licence region exclusions, and the required AI-generated disclosure. |

### Assets and titles

| route_id | Tool or decision to assess |
|---|---|
| `asset-user-provided` | Existing photos, video, audio, screenshots, documents, logo, brand assets, fonts, music, and reference links. Music the person picks and downloads themselves from a library that has no open API or needs a sign-in (免費音樂庫／免版稅配樂, for example YouTube Audio Library, Pixabay Music or Uppbeat) is recorded here: note the track's source page, its licence and any credit line it requires. A track the agent finds and downloads itself through Openverse is `asset-music-library`. |
| `asset-music-library` | The agent searches free-licence music libraries and downloads one chosen track (免費授權音樂庫，Agent 自己找曲): `media-asset-kit` `media_kit.py music search` queries the Openverse audio API (anonymous, no key; it aggregates openly licensed audio from the sources `media_kit.py music sources` lists, on 2026-12-18 Jamendo, Freesound and Wikimedia Commons) and prints a numbered list with title, creator, licence and version, length, provider and landing page; `music get <id> --out <folder>` handles one track. Licences: CC0, the Public Domain Mark and CC BY by default (safe for public and commercial use; CC BY needs its credit line); CC BY-SA only with `--allow-sa` (Creative Commons treats music synced to moving images as an adaptation, so the video must then be shared under BY-SA); NC only with `--allow-nc` for a non-commercial project; ND only with `--allow-nd`, and `get` downloads it only with `--not-for-video` (never inside a video; a private listening or style reference only); retired Sampling+ licences, records whose code, version, licence URL and attribution disagree or cannot be read, and CC BY-family records with no creator are never shown. Downloading needs the person's explicit approval: `get` without `--yes` resolves redirects with a HEAD request only and prints the file name, final source host, size, licence, credit line and a plan code (exit 3); the agent asks in chat with those details and, after a yes, reruns the same command with the `--yes --approved-plan <code>` the plan printed (`--yes` without it exits 2; a plan that changed in between, such as another host or size, exits 9 before downloading and must be shown again). `--yes` also needs this row `selected` or `fallback` in the project's validated evaluation, found above `--out` or given with `--tool-evaluation` (exit 6 otherwise; `--not-for-video` for non-video work), refuses to overwrite, refuses a download whose bytes, length or host differ from the plan or that redirects https to http (exit 9; after the person re-approves a new size, re-run the plan with `--expect-bytes <bytes>` and use the new plan code it prints; `--not-for-video`, the `--allow-*` flags, `--tool-evaluation` and `--max-mb` are part of the plan code too, so changing them at `--yes` time also exits 9), checks the payload is audio with no video track, and writes `music_credits.json` / `MUSIC_CREDITS.md` in the output folder (Openverse id, title, creator, licence and URL, landing page, attribution sentence, date, file, bytes, sha256). Assess the commercial-use answer, the credit-line duty on screen or in the description, a check of the landing page before publishing (Openverse copies licence data from the source sites), and Openverse's anonymous rate limit (HTTP 429). Planning may run `search` (read-only); the download waits for the validated evaluation and the person's yes. Libraries with no open API or that need a sign-in (YouTube Audio Library, Pixabay Music, Uppbeat, Epidemic Sound, Artlist…) stay person-downloaded and go to `asset-user-provided`; the agent never signs in to or scrapes them. |
| `asset-image-generator` | Current Agent native image generation through the shared `image-generator` route; an agent without a native image tool (for example Claude) uses the Codex and Gemini CLI route (`image-generator/scripts/codex_image.py`: Codex's built-in image_gen first, AntiGravity's built-in Gemini image model second, on the user's own plans, no API key, prompt and references uploaded to OpenAI or Google), with local Qwen last; moving to the next engine always waits for the user's say. On an Apple Silicon Mac, `media-asset-kit` also runs edits of an existing image locally and offline (`qwenedit`, `media_kit.py edit`, about 11 min per 1024x1024 at the default 20 steps) and new images from text (`qwenimage`, `media_kit.py image`, Qwen-Image 2.1, non-commercial only, about 2.5 min per 1024x1024); assess whether the images may be uploaded, commercial use, and the time budget. |
| `asset-pexels` | Pexels photo/video search, live key/quota health, manifest review, source page, creator attribution, and unchanged framing. |
| `asset-wikimedia-commons` | Wikimedia Commons freely licensed photos (including NASA and other public-domain images) through `code-animation-video` `find_images.py`: keep only public domain, CC0, CC BY, or CC BY-SA (NC, ND, and fair-use files are dropped); `search` is a read-only query and `get` downloads only the chosen file; author, licence, and source URL go into `assets/images/web/CREDITS.md` and on screen beside the image; a cropped or recoloured CC BY-SA image is still CC BY-SA; check people, other brands' logos, and watermarks before use. |
| `asset-website-capture` | Website screenshot/DOM/style capture through the website workflow or approved browser route. |
| `asset-background-removal` | HyperFrames `remove-background`/u2net for transparent subject layers; distinguish cutout, hole-cut plate, and true inpainting. |
| `asset-sfx-cc0` | `media-asset-kit` CC0 sound-effect library (`media_kit.py sfx`): real Freesound recordings for footsteps, doors, paper, crowds and ambience; assess fit, CC0 provenance in `manifest.json`, and stray foreign speech in ambience beds. |
| `title-hyperframes-css` | HyperFrames/CSS live title and text treatment. |
| `title-imagemagick` | ImageMagick deterministic PNG title cards through `make_title_card.py`. |

### Voice and TTS

| route_id | Tool or decision to assess |
|---|---|
| `voice-human` | Existing or newly recorded human narration. |
| `voice-female-route` | Female narration route (`voice-reply --use narration --voice-gender female`; engine order in `knowledge/聲音生成路由.md`). |
| `voice-male-route` | Male narration route (`voice-reply --use narration --voice-gender male`; engine order in `knowledge/聲音生成路由.md`; it stops instead of ending in `say`). |
| `voice-offline` | Sensitive/private narration forced to local Apple voices (`voice-reply --engine say` with the narrator's `--voice-gender`, `female` or `male`). |
| `voice-ming` | Ming 3.0 TTS, the first narration and clone engine through `voice-reply`, only where `engines.json` switches it on with a runner command and consented reference voices (off on the 8 GB MacBook Air); assess the GPU host, whether the runner stays on this machine (a Colab runner uploads the text), and a listening check. |
| `voice-breeze-blue` | Cloud step of the narration route through `voice-reply --use narration` (the id keeps its old name so existing evaluations stay valid): Fish Audio where it is set up, then the Breeze Blue public voice (one female and one male voice each; the master list of voices is `knowledge/聲音生成路由.md`, not here); write which one spoke. Assess key, Fish's free model being meant for testing and development, Breeze's hand-claimed daily credits, cloud text upload, and same-gender voice clashes in multi-character work. |
| `voice-elevenlabs-anna` | ElevenLabs in the narration route (the id keeps its old name so existing evaluations stay valid): `voice-reply` stops with exit 3 and the user picks the website (library voice), the API Default voice or skip; assess plan, quota/credits, cloud text upload, and batch size. |
| `voice-edge-hsiaochen` | Edge-TTS `zh-TW-HsiaoChenNeural`, female reply default and narration fallback. |
| `voice-edge-yunjhe` | Edge-TTS `zh-TW-YunJheNeural`, male reply default and narration fallback. |
| `voice-macos-say` | Local Apple voices (neural Shufen/Chenghan, then `say` Meijia for female) as the last fallback and for private content. |
| `voice-voxcpm2` | Authorized cloned voice via `voice-reply --breeze-profile` (clone order in `knowledge/聲音生成路由.md`; local VoxCPM2 is its last engine); the ElevenLabs clone only when named; confidential text adds `--engine say`, which skips the Fish Audio and Breeze Blue cloud clones; direct VoxCPM2 use only for creating or recording a profile, or designing a `local-ai-short-film` character reference voice. Explicit request and consent only. |
| `voice-breezyvoice` | BreezyVoice zero-shot Taiwanese-Mandarin line reading (`media-asset-kit` `media_kit.py tts`): the second narration and clone engine through `voice-reply`, only where `engines.json` switches it on (off on the 8 GB MacBook Air), and the `local-ai-short-film` upstream fallback for a line H3 keeps misreading when Ming is unavailable or still misreads it. Needs a consented reference voice and its verbatim transcript; the user's own voice only through the clone route (`voice-reply --breeze-profile`) or as a consented character reference in that upstream fallback; assess GPU/CPU speed and listen to several seeds. |

### Speech-to-text

| route_id | Tool or decision to assess |
|---|---|
| `stt-groq` | Formal STT first choice: Groq `whisper-large-v3-turbo`; assess upload permission, key, quota, network, and timestamps. |
| `stt-whisperx` | Formal STT second choice (first local fallback) and the route for two or more speakers: WhisperX `large-v3-turbo` through `whisperx-python` (`transcribe_preferred.py --engine whisperx`, `--speakers on`); assess the shared runtime (`install_whisperx.sh --check`), the 1.2 GB alignment model download, and the Hugging Face token for speaker labels. Optional row: missing counts as `excluded`, so evaluations written before 2026-12-15 stay valid; new evaluations list it. |
| `stt-faster-whisper` | Formal local fallback after WhisperX: faster-whisper `large-v3-turbo`; assess local model size, speed, and compute. |
| `stt-whisper-cpp` | Explicit quick preview only; assess the local model and preview-quality tradeoff. |
| `stt-macwhisper` | Final Whisper option or GUI/manual comparison; validate CLI entitlement and timestamp output. |
| `stt-sensevoice` | Supplementary Chinese/Cantonese, emotion, and sound-event analysis only; not the timed final transcript. |

### Editing, composition, and motion

| route_id | Tool or decision to assess |
|---|---|
| `edit-auto-editor` | Auto-Editor through `smart_cut.py` for silence/pace cleanup; assess VFR/CFR and stream-order risk. |
| `edit-ffmpeg-clip` | FFmpeg/`clip_cut.py` for deterministic trims, splices, remuxing, or highlight extraction. |
| `compose-hyperframes` | Preferred seekable HTML composition and render route. |
| `compose-playwright-ffmpeg` | 瀏覽器擷取＋FFmpeg 的備援路線，用在 HyperFrames 不是選定 renderer 時。共用腳本 `video-creation-automation/scripts/record_html.py`，以 `python-tools-python` 執行：假時鐘逐格推進＋動畫對時＋截圖，ffmpeg 編成固定幀率的 H.264／`yuv420p`，可重現（用法見 `video-creation-automation` `references/gotchas.md`〈Playwright 擷取〉）；缺無頭 Chromium 時只提示安裝指令，不自動下載。評估 `<video>` 或不靠計時器驅動的畫面能否跟上假時鐘、WebGL 重的頁面的錄製時間，以及 HyperFrames 能否直接 seek 同一頁。 |
| `translate-remotion` | Remotion source lint, mechanical translation, escape hatch, and gap documentation. |
| `motion-gsap` | GSAP timeline animation and HyperFrames synchronization. |
| `motion-animejs` | Anime.js adapter when its timeline/property model better fits the approved composition. |
| `motion-waapi-css` | Web Animations API or CSS keyframes for lightweight deterministic motion. |
| `motion-lottie` | Lottie/dotLottie when an existing animation asset or lightweight loop is appropriate. A file captured from a site or received from someone plays on the light lottie-web build, which runs no expressions (`hyperframes/references/lottie.md`). |
| `motion-three-webgl` | Three.js/WebGL for 3D models, product rotation, shaders, or GPU scenes. |
| `motion-typegpu-webgpu` | TypeGPU/WebGPU for an approved GPU-rendered effect with supported runtime. |
| `motion-audio-reactive` | Audio analysis mapped to deterministic visual properties when music/voice should drive motion. |
| `previs-blender` | Blender (installed by `media-asset-kit`) for 3D layout and camera previs or 3D scene assets; a previs render can become an H3 reference video; assess setup time against the shot's difficulty. |

### Audio and captions

| route_id | Tool or decision to assess |
|---|---|
| `audio-ffmpeg` | FFmpeg Full muxing, fades, normalization, ducking filters, stream mapping, and audio-only revision/remux. |
| `audio-mix-audio` | `video-processing-automation/scripts/mix_audio.py` for BGM ducking without reframing. |
| `audio-stem-separation` | `media-asset-kit` BS-RoFormer vocal/instrumental separation (`media_kit.py stems`) for karaoke beds, removing a song's vocals, or isolating speech from music; assess the unlabeled model licence for public commercial use and listen for separation artefacts. |
| `audio-song-generation` | A sung song with lyrics when the user has none: Kie.ai's Suno API via `media-asset-kit/scripts/kie_suno.py` when `key-check` says `KEY_OK` (no Suno plan needed; quote credits, `--yes` only after consent; the licence to publish or sell its songs is unconfirmed and the user carries that risk, so say so in the reason, and pick another source when a platform or client asks for proof of licence), otherwise, with a paid Suno plan (a free plan cannot download, so it counts as no Suno), the agent drives the Suno web Custom mode in the user's signed-in browser and downloads there (no other Suno relay services); without either, `media-asset-kit` `references/song-vocals.md` routes non-commercial work to YuE2 (CC BY-NC 4.0) and commercial or unsure use to ACE-Step 1.5 XL (MIT), both via the `local-ai-short-film` upstream copy on an NVIDIA machine with the upstream runtime (Colab-only machines can run YuE2 only inside a `rap-battle` film folder); an Apple Silicon Mac with 32 GB or more unified memory runs both locally through `media_kit.py song --engine yue2|acestep` (YuE2 through the community MLX port mlx-Yue with upstream's v14 settings; `install yue2` and `install acestep` only list the about 10 GB and 30-38 GB downloads until `--yes`), and non-commercial work on a machine that cannot run YuE2 switches to ACE-Step with the reason recorded; assess the commercial-use answer, the model licence, the ACE-Step download size, and that a person listened before choosing. Pure instrumental scores are not this route; MiniMax Music 3 is used only for those, the upstream way (on an Apple Silicon Mac `media_kit.py score`: 3 takes, least vocal residue wins; anything published must be disclosed as AI-generated, and commercial work also credits "MiniMax-Music3"). `code-animation-video` tries Music 3 first for a video with no audio and falls back to its own `synth_score.py` only when Music 3 cannot run; mark this row not-needed then and name the score source in the reason. |
| `audio-sfx-synth` | `code-animation-video/scripts/sfx_synth.py` (generators in `sfx_engine/`, MIT, and `sfx_extra.py`): offline, seeded sounds — UI and motion (`whoosh`, `pop`, `click`, `blip`, `chime`, `riser`, `impact`, a `pad` bed), retro games, alerts and countdowns, everyday devices, drums, cartoon and film accents, weather beds; `sfx_synth.py list` names all of them — one at a time or from a JSON cue sheet mastered to -14 LUFS; covers cuts, pop-ins, sliding bars and stickers that the CC0 recordings do not. Place cues from the cut list and caption beats; keep effects clear of clause starts (`sfx_timing.py` rules: about 0.3 s lead, about 6 dB quieter under speech). |
| `audio-score-generation` | An instrumental music bed when the user has none: this row is chosen only when the person picked "AI 生成" or "程式合成" for music in the 〈素材來源〉 table (asked once while planning; there is no default source and no automatic fallback from the library to generation). AI generation: `media-asset-kit` MiniMax Music 3 (`media_kit.py score`, Apple Silicon 32 GB+, local; three takes, keep the one with the least vocal residue). Program synthesis: `code-animation-video/scripts/bgm_synth.py` (licence-free, exact beat and length; `synth_score.py` is its compatibility entry). This row only generates music; a ready-made free-licence track is `asset-music-library` when the agent finds and downloads it through Openverse, or `asset-user-provided` when the person downloads it from a library with no open API (YouTube Audio Library, Pixabay Music, Uppbeat). Follow the person's music-options list before choosing; anything paid or credit-based needs a confirmed price. When the bed must match a measured reference style, the style file's `bgm_synth.py` recipe (the compatibility presets of the old `synth_score.py` moods, BPM, ffmpeg EQ, optional `sfx_synth.py` shaker layer) matched tempo and brightness better in the 2026-12-06 tests than single Music 3 takes, which ignored the requested BPM and swung 16–22 dB in level. |
| `caption-srt` | Timed SRT derived from the actual narration or human recording, with vocabulary cleanup and validation. |
| `caption-libass-drawtext` | FFmpeg Full `subtitles`/`ass` and `drawtext` burn-in or text overlay. |
| `caption-opencv-pillow` | OpenCV/Pillow subtitle burner only when FFmpeg Full/libass is unavailable. |
| `caption-hyperframes-dynamic` | HyperFrames timed, word-highlighted, karaoke, or other animated captions. |

### Verification and packaging

| route_id | Tool or decision to assess |
|---|---|
| `verify-hyperframes` | HyperFrames `lint` while writing and `check --json` as the gate (lint, runtime, layout, motion, contrast and craft warnings such as `line_unread`, `dead_stretch`, `film_silent`, `blank_span`), `snapshot --review` sheets with `REVIEW.md`, `keyframes --json` for motion, first/last-frame and playback review; `validate`, `inspect` and `layout` are deprecated aliases of `check`. `snapshot` keeps frames local unless `--describe` is passed (older releases also uploaded whenever `GEMINI_API_KEY` was set), so never pass `--describe` for private or unpublished material without approval; `code-animation-video`'s `preview_frames.py` also drops the keys, or pull single frames from the render with `ffmpeg -ss <s> -i <mp4> -frames:v 1`. An output folder with no `descriptions.md` confirms nothing was sent. |
| `verify-ffprobe` | Final resolution, duration, aspect ratio, frame rate, codec, video stream, and audio stream verification. A finished film is also measured with `code-animation-video`'s `check_render.py` (lost frames, stray black or white frames, a soundtrack nobody can hear, picture and sound ending apart); Flow and Muse films run it through `google-flow-video`'s `film_check.py`. |
| `verify-remotion-ssim` | Remotion-to-HyperFrames pixel-format alignment, SSIM diff, tier threshold, and frame-strip diagnosis. |
| `handoff-video-processing` | Subtitle cleanup, titles, cover, metadata/SEO, highlight clips, and upload-package handoff. |

### HyperFrames CLI routes added upstream

| route_id | Tool or decision to assess |
|---|---|
| `grade-hyperframes-media-treatment` | HyperFrames `media-treatment` (`--analyze`, `--apply`, `--capabilities`) and `grade-compare` for grades, LUTs, grain, blur and vignettes on footage or images, stored as `data-color-grading` and adjustable in Studio; local and free (`hyperframes` `references/media-local.md`). Assess whether the footage needs correction at all and that no CSS or SVG filter stands in for it. |
| `audio-hyperframes-measure` | HyperFrames `audio --json` (onsets, hits, loudness, silence on a file or the rendered film), `normalize-audio` (LUFS matching written into `data-volume`) and `beats` (beat grid for music cuts); local with the default `--quality local`. `audio --quality best` uploads to HeyGen and may bill: `excluded` unless the person approves. Record the measured targets (true peak, LUFS) in this row's reason. |
| `render-hyperframes-cloud` | HyperFrames `cloud render` (HeyGen-hosted), `lambda render` (the person's AWS) and `cloudrun render` (the person's GCP). Each needs an account or billing and uploads the project. Default `excluded`; local `render` is the route. `selected` only after the person explicitly asks and approves the upload and cost, recorded in this row; sign-in, keys and one-time codes stay with the person. |
| `share-hyperframes-review` | HyperFrames `share` (review links) and the legacy `publish`: upload the project or render to HeyGen and need `auth login`; `--public` opens it to anyone with the link. Default `excluded`; delivery is the local Studio URL or the rendered file. Any share is an outside publication that needs the person's explicit go-ahead and audience choice. |
| `paid-hyperframes-auto` | HyperFrames `auto` (`read`, `parts`, `place`, `run`, …): turns a talking-head clip into a plan of on-screen effects written into `index.html`. `auto read` sends the clip's audio to HeyGen for a transcript when no transcript sits beside it, and `auto run` calls the HeyGen Auto service and the cut-outs on the person's plan, so it uploads and is billed. Default `excluded`; captions and emphasis come from the local routes (`stt-groq`/`stt-whisperx`/`stt-faster-whisper`, `caption-hyperframes-dynamic`, hand-placed effects). `selected` only after the person explicitly approves the upload and the cost, recorded in this row. |

### Upstream HyperFrames skills not installed (account, paid or overlapping)

| route_id | Tool or decision to assess |
|---|---|
| `account-hyperframes-media-use` | Upstream HyperFrames `media-use` skill (not installed): `media-use resolve`/`generate` for the HeyGen music catalog, asset search, generated images, HeyGen voices, avatar video, HeyGen transcription and video cutouts. Needs a HeyGen sign-in (`hyperframes auth login`), spends HyperFrames credits and uploads prompts and media. Default `excluded`, since the local routes cover the job (`voice-female-route`/`voice-male-route`, `stt-groq`/`stt-whisperx`/`stt-faster-whisper`, `asset-background-removal`, `asset-sfx-cc0`, `hyperframes` `references/media-local.md`); `selected` only after the person explicitly approves the account, the credit cost and the upload, recorded in this row. Installing the skill is a maintainer decision, never a `skills update`. |
| `account-hyperframes-figma` | Upstream HyperFrames `figma` skill (not installed): Figma assets, colour and type tokens, components and motion brought into HyperFrames through `hyperframes figma`. Needs a `FIGMA_TOKEN` (motion also needs a Figma connector) and reads the person's Figma files. Default `excluded`, or `unavailable` without a token; the local alternative is frames or tokens the person exports. |
| `overlap-hyperframes-slideshow` | Upstream HyperFrames `slideshow` skill and `hyperframes present` (not installed): live presentation decks with fragments, hotspots and presenter mode. Runs locally with no account, but overlaps `soil-html-deck`, which owns HTML decks in this setup. Default `excluded` for video work; a deck request goes to `soil-html-deck`. |
| `paid-hyperframes-reverse-any-video` | Upstream HyperFrames `reverse-any-video` skill (not installed): rebuilds an existing video as an editable project and compares it frame by frame. Needs a paid HyperFrames Pro plan, re-shoots people on screen with HeyGen and defaults to `cloud render`, which uploads the project. Default `excluded`; local frame comparison of a port stays with `translate-remotion` / `verify-remotion-ssim` (`npx hyperframes diff`). |
| `paid-hyperframes-style-sampling` | Upstream HyperFrames `style-sampling` skill (not installed): a new episode built from one of the HyperFrames Pro style templates (`templates pull`). Needs a paid HyperFrames Pro plan. Default `excluded`; a film in a borrowed style is planned locally with `hyperframes` `references/look.md`. |

### Optional paid routes（選填）

These rows may be left out: a missing row counts as `excluded`, so older
evaluations stay valid. When present they are validated like every other row,
and the ID must be written exactly (lower case, no backticks, five cells); a row
that only resembles one is rejected instead of being read as missing.
A paid command that uses one (`kie_video.py submit --yes`) runs only when the
row is present and written as `selected`; a missing or `excluded` row stops it
with exit 6. `google-flow-video` checks its row the same way with
`flow_stage.py gate` before the first video that spends Flow credits, and
`muse-video` with `flow_stage.py gate --route paid-muse-video` before its first
video (`selected` or `fallback` passes).

| route_id | Tool or decision to assess |
|---|---|
| `paid-seedance-kie` | 需付費、需帳號（Kie.ai）. Seedance 2.5 (`bytedance/seedance-2-5`) through `media-asset-kit/scripts/kie_video.py` for the complex-action shots local H3 renders badly (catching or throwing, prying, carrying while walking, fighting), as upstream's drama workflow allows after the user agrees: one take per shot, split into shorter shots (4 s or more) instead of resending, a dialogue shot needs the speaker's reference voice and the line is re-spoken (transcribe again), no locked last frame, one speaker per shot. Needs a Kie.ai account with credits and an API key in `{{CODEX_HOME}}/secrets/kie_api_key`; the first frame and reference voice are uploaded to Kie.ai. Optional row: left out it counts as `excluded`. To use it show `kie_video.py estimate` (seconds, credits, US$; check https://kie.ai/seedance-2-5 and https://kie.ai/pricing first), get a yes, then add this row as `selected` before `submit --yes` (missing, `excluded` or `fallback` stop with exit 6). `submit --dry-run` prints the requests with no key and no network. |
| `paid-magi2-kie` | 需付費、需帳號（Kie.ai）. MAGI-2 (1080p 25 fps only) as upstream's cloud fallback for shots H3 cannot fix: upstream measured weaker voice likeness and drifting faces while talking, clearer dance and fast chases, and poor two-person prop fights. No adapter: upstream ships no code, and on 2026-12-07 Kie.ai's MAGI-2 documentation pages returned 404 and kie.ai/pricing listed no price, so `kie_video.py submit --route magi2` stops. Optional row: left out it counts as `excluded`; record `unavailable` when it would help, and re-check the official docs and price before anyone writes an adapter. Output would need converting to 24 fps and a width that is a multiple of 16. |
| `paid-google-flow` | 需訂閱、需帳號（Google AI Pro 或 Ultra）. Google Flow (flow.google.com) driven by `google-flow-video` in a dedicated Chrome profile the user signs in to once (`flow_setup.py chrome`, fixed loopback port, the official chrome-devtools MCP with `--browserUrl`; `--autoConnect` to the everyday Chrome is only an option and macOS blocks it; Claude in Chrome is a last resort with the user's consent): character sheets, first and last frames and the cover as Flow images (Nano Banana Pro, 0 credits at the time of writing, count locked to x 1), then each shot as a Flow video (Omni 1.2 Flash Ingredients with `@character` + `@Voice` for on-screen speech and off-screen narration; Frames with start or start+end frames for composition and transitions, no voice possible there; Veo 3.1 Lite only for Frames), one shot at a time, 4 s and at most about 12 Chinese characters per line, assembled with ffmpeg by `assemble_flow.py` (16:9 or 9:16). Spends Flow credits per video and uploads prompts and reference images to Google; the user picks each character's voice by ear and approves the credits Flow shows before every video; reCAPTCHA or unusual-activity prompts stop the run for the user. Optional row: left out it counts as `excluded`; `flow_stage.py gate` needs it `selected` (or `fallback`). Not for local or Colab H3 films (`gen-local-ai-film`, `gen-colab-ai-film`). |
| `paid-muse-video` | 需帳號（Meta；每週有免費用量，超過要等重置、訂閱或加購）. Muse Video 2 and Muse Image 2 inside the Muse agent (muse.ai), driven by `muse-video` in the same dedicated Chrome window as Google Flow (`flow_setup.py chrome --url https://muse.ai/`; the user signs in once): 4–30 s clips at 720p, 24 fps with native sound, first frame, reference images, voices and videos, and continuation of a clip. Chosen for multi-beat cinematic shots with their own sound, clips longer than Flow's 15 s, and work without a Google AI plan. Weak at exact on-screen lettering and at an unchanged voice across clips; a fixed Mandarin narrator comes from `voice-reply`. Sending a message starts the job at once with no price or confirmation box, so the user approves every shot first, one at a time. Prompts and reference files go to Meta; adults only; celebrities are refused. The clips carry an AI mark that must stay, so the film is labelled as AI-made. Assembled with `assemble_flow.py`, which can mix Muse and Flow shots. Optional row: left out it counts as `excluded`; `flow_stage.py gate --route paid-muse-video` needs it `selected` (or `fallback`). |

### Explicit exclusions and format boundary

| route_id | Tool or decision to assess |
|---|---|
| `exclude-kokoro` | Kokoro is removed and must not return as a TTS route. |
| `exclude-openai-whisper` | Python `openai-whisper` and the OpenAI Whisper API are not defaults because they duplicate the approved STT stack. |
| `exclude-hyperframes-built-in-speech` | Direct HyperFrames built-in TTS/STT commands are not the default speech routes; use the shared `voice-reply` and STT routes. |
| `exclude-vertical-short` | No automatic vertical-short mode, 9:16 crop, or reframing; only explicit user requests may change format/framing. |

## Required Decision Detail

For each applicable row, record:

- why the tool changes or does not change this project's result;
- installed/runtime/credential readiness without exposing secrets;
- free, paid, quota, model-download, or compute implications;
- local/cloud execution and privacy;
- source, creator, attribution, or license duties;
- framing, crop, resolution, timing, transcript, and timestamp effects;
- the exact fallback or handoff.

`project_reason` and `boundary_and_fallback` need at least 12 characters each
(`tool_or_route` at least 2), counting every Chinese character, letter,
punctuation mark and space as 1; a shorter cell cannot name what in this project
decides the row. The validator reports the minimum, the actual count, the column
and the row.

A cell that is only a placeholder does not pass: “not needed”, `TBD`, `TODO`,
`N/A`, `pending`, 「待補」, 「待定」, 「稍後補」, 「不需要」, `…`, alone or repeated
with punctuation and spaces, or an empty cell. Those words inside a real
sentence are fine (「字幕稍後由聽寫產生，不需要這條路線」). Template slots (`<`
followed by Chinese, or by a lower-case English word with a space inside, such
as `<the price the user agreed to>`) fail anywhere in a cell. HTML tags without
a space (`<b>`, `<br/>`, `<video>`) are fine.
AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_REFERENCES_TOOL_CATALOG_MD_6592FBEAB8

# video-tool-evaluation/scripts/validate_tool_evaluation.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-tool-evaluation/scripts/validate_tool_evaluation.py")"
cat > "{{SYNC_ROOT}}/skills/video-tool-evaluation/scripts/validate_tool_evaluation.py" <<'AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_SCRIPTS_VALIDATE_TOOL_EVALUATION_PY_4DEA47693E'
#!/usr/bin/env python3
"""Validate the shared full-catalog video tool evaluation."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys


REQUIRED_ROUTE_IDS = (
    "route-video-creation",
    "route-video-processing",
    "planning-direct",
    "planning-video-spec-builder",
    "route-website-to-hyperframes",
    "route-remotion-to-hyperframes",
    "route-code-animation",
    "gen-local-ai-film",
    "gen-colab-ai-film",
    "gen-minimax-h3-cloud",
    "asset-user-provided",
    "asset-music-library",   # 2026-12-18: the agent searches and downloads free-licence music (Openverse); required
    "asset-image-generator",
    "asset-pexels",
    "asset-wikimedia-commons",
    "asset-website-capture",
    "asset-background-removal",
    "asset-sfx-cc0",
    "title-hyperframes-css",
    "title-imagemagick",
    "voice-human",
    "voice-female-route",
    "voice-male-route",
    "voice-offline",
    "voice-ming",
    "voice-breeze-blue",
    "voice-elevenlabs-anna",
    "voice-edge-hsiaochen",
    "voice-edge-yunjhe",
    "voice-macos-say",
    "voice-voxcpm2",
    "voice-breezyvoice",
    "stt-groq",
    "stt-faster-whisper",
    "stt-whisper-cpp",
    "stt-macwhisper",
    "stt-sensevoice",
    "edit-auto-editor",
    "edit-ffmpeg-clip",
    "compose-hyperframes",
    "compose-playwright-ffmpeg",
    "translate-remotion",
    "motion-gsap",
    "motion-animejs",
    "motion-waapi-css",
    "motion-lottie",
    "motion-three-webgl",
    "motion-typegpu-webgpu",
    "motion-audio-reactive",
    "grade-hyperframes-media-treatment",
    "previs-blender",
    "audio-ffmpeg",
    "audio-mix-audio",
    "audio-stem-separation",
    "audio-song-generation",
    "audio-sfx-synth",
    "audio-score-generation",
    "audio-hyperframes-measure",
    "caption-srt",
    "caption-libass-drawtext",
    "caption-opencv-pillow",
    "caption-hyperframes-dynamic",
    "verify-hyperframes",
    "verify-ffprobe",
    "verify-remotion-ssim",
    "handoff-video-processing",
    "render-hyperframes-cloud",
    "share-hyperframes-review",
    "paid-hyperframes-auto",
    "account-hyperframes-media-use",
    "account-hyperframes-figma",
    "overlap-hyperframes-slideshow",
    "paid-hyperframes-reverse-any-video",
    "paid-hyperframes-style-sampling",
    "exclude-kokoro",
    "exclude-openai-whisper",
    "exclude-hyperframes-built-in-speech",
    "exclude-vertical-short",
)
# Optional rows: checked like any other row when present; a missing one counts as `excluded`, so evaluations written
# before the row existed stay valid. A paid step that needs one must find it written as `selected`.
OPTIONAL_ROUTE_IDS = (
    "paid-seedance-kie",
    "paid-magi2-kie",
    "paid-google-flow",
    "paid-muse-video",
    "stt-whisperx",   # 2026-12-15: second formal STT route; optional so earlier evaluations stay valid
)
ALLOWED_STATUSES = {
    "selected",
    "fallback",
    "not-needed",
    "unavailable",
    "excluded",
}
# Shortest accepted cell, counted with len(): one Chinese character, letter, digit, punctuation mark or space is 1.
# `project_reason` and `boundary_and_fallback` need a full clause that names something about this project; cells
# shorter than this were in practice bare verdicts ("不需要", "not needed", "本機即可") that say nothing to audit.
MIN_TEXT_CHARS = 12
MIN_TOOL_CHARS = 2
TEMPLATE_SLOT_PATTERN = re.compile(
    # <…> counts as a template slot left as is when `<` is followed by Chinese (<為什麼…>, <使用者同意的價格…>) or
    # by a lower-case English word with a space somewhere inside (<the price the user agreed to>, <why …>).
    # Tags with no space, such as <b>, <br/> or <video>, are HTML and pass. Matched anywhere in the cell.
    r"<\s*[\u4e00-\u9fff][^<>]*>|<[a-z]+\s[^<>]*>",
    re.IGNORECASE,
)
# Placeholder words only count when the whole cell is nothing else: the cell is stripped of punctuation, symbols
# and whitespace, lower-cased, and must then consist solely of these words (repeats included) or be empty.
# A real sentence that happens to contain 待補, 稍後, pending or fill passes.
PLACEHOLDER_ONLY_PATTERN = re.compile(
    r"(?:pending|tbd|todo|na|fillin|fill|later|notneeded"
    r"|待定|待補|待填|稍後再補|稍後補|稍後|之後再補|之後補|不需要|未定|未填)+"
)


def placeholder_kind(text: str) -> str | None:
    """Return why a cell counts as unfilled, or None when it holds real content."""
    slot = TEMPLATE_SLOT_PATTERN.search(text)
    if slot:
        return f"still contains the template slot `{slot.group(0)}`"
    core = "".join(ch for ch in text if ch.isalnum()).lower()
    if not core:
        return "is empty or only punctuation"
    if PLACEHOLDER_ONLY_PATTERN.fullmatch(core):
        return "is only a placeholder word"
    return None


def cell_problem(column: str, text: str, minimum: int) -> str | None:
    """Describe what is wrong with one cell, or None when it passes."""
    kind = placeholder_kind(text)
    if kind:
        return f"`{column}` {kind} (「{text}」)"
    if len(text) < minimum:
        return (
            f"`{column}` is too short: at least {minimum} characters, found {len(text)} "
            f"(至少 {minimum} 字元、目前 {len(text)} 字元：「{text}」)"
        )
    return None


def parse_rows(text: str) -> dict[str, tuple[str, str, str, str, int]]:
    rows: dict[str, tuple[str, str, str, str, int]] = {}
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.lstrip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        # An optional row is easy to write slightly wrong, and a row that is silently skipped would read as
        # "missing = excluded". Anything that normalises to an optional route ID must be written exactly.
        loose = re.sub(r"[`*\s]", "", cells[0]).lower() if cells else ""
        if loose in OPTIONAL_ROUTE_IDS and (len(cells) != 5 or cells[0] != loose):
            raise ValueError(
                f"Line {line_number}: optional route `{loose}` must be written exactly as `{loose}` "
                f"(no backticks, lower case) in a row of 5 cells; found {len(cells)} cells, id `{cells[0]}`."
            )
        if len(cells) != 5:
            continue
        route_id, tool, status, reason, boundary = cells
        if route_id not in REQUIRED_ROUTE_IDS and route_id not in OPTIONAL_ROUTE_IDS:
            continue
        if route_id in rows:
            raise ValueError(
                f"Duplicate route_id `{route_id}` on line {line_number}."
            )
        rows[route_id] = (
            tool,
            status.lower(),
            reason,
            boundary,
            line_number,
        )
    return rows


def validate_rows(
    rows: dict[str, tuple[str, str, str, str, int]],
) -> list[str]:
    errors: list[str] = []
    missing = [route_id for route_id in REQUIRED_ROUTE_IDS if route_id not in rows]
    if missing:
        errors.append("Missing route IDs: " + ", ".join(missing))

    for route_id, (tool, status, reason, boundary, line_number) in rows.items():
        if status not in ALLOWED_STATUSES:
            errors.append(
                f"Line {line_number} `{route_id}` has invalid status `{status}`."
            )
        for column, text, minimum, need in (
            ("tool_or_route", tool, MIN_TOOL_CHARS, "needs a concrete tool/route"),
            ("project_reason", reason, MIN_TEXT_CHARS, "needs a project-specific reason"),
            ("boundary_and_fallback", boundary, MIN_TEXT_CHARS, "needs boundary/fallback details"),
        ):
            problem = cell_problem(column, text, minimum)
            if problem:
                errors.append(f"Line {line_number} `{route_id}` {need}: {problem}.")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate a shared video TOOL_EVALUATION.md."
    )
    parser.add_argument("input", type=Path, nargs="?")
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run an internal complete-catalog validator smoke test.",
    )
    args = parser.parse_args()

    if args.self_test:
        rows = {
            route_id: (
                "Representative tool or route",
                "selected",
                "Representative project-specific evaluation reason.",
                "Representative privacy, cost, framing, and fallback boundary.",
                index + 2,
            )
            for index, route_id in enumerate(REQUIRED_ROUTE_IDS)
        }
        errors = validate_rows(rows)
        if errors:
            for error in errors:
                print("ERROR: " + error, file=sys.stderr)
            return 1
        if len(set(REQUIRED_ROUTE_IDS)) != len(REQUIRED_ROUTE_IDS) or set(REQUIRED_ROUTE_IDS) & set(OPTIONAL_ROUTE_IDS):
            print("ERROR: self-test found a duplicate route ID or one that is both required and optional.",
                  file=sys.stderr)
            return 1
        # 2026-12-18: the agent-fetched free-licence music route is required, so an evaluation written before it
        # existed fails until the row is added.
        music_route = "asset-music-library"
        without_music = {rid: row for rid, row in rows.items() if rid != music_route}
        if music_route not in REQUIRED_ROUTE_IDS or not any(
            error.startswith("Missing route IDs:") and music_route in error
            for error in validate_rows(without_music)
        ):
            print(f"ERROR: self-test did not require `{music_route}`.", file=sys.stderr)
            return 1
        incomplete_rows = dict(rows)
        missing_route = REQUIRED_ROUTE_IDS[-1]
        incomplete_rows.pop(missing_route)
        incomplete_errors = validate_rows(incomplete_rows)
        if not any(
            error.startswith("Missing route IDs:") and missing_route in error
            for error in incomplete_errors
        ):
            print(
                "ERROR: self-test did not reject an incomplete catalog.",
                file=sys.stderr,
            )
            return 1
        for bad_line in (
            f"| {OPTIONAL_ROUTE_IDS[0]} | Paid tool | selected | extra | Representative reason here. | Boundary text here. |",
            f"| `{OPTIONAL_ROUTE_IDS[0]}` | Paid tool | selected | Representative reason here. | Boundary text here. |",
            f"| {OPTIONAL_ROUTE_IDS[0].upper()} | Paid tool | selected | Representative reason here. | Boundary text. |",
        ):
            try:
                parse_rows(bad_line)
            except ValueError:
                continue
            print(f"ERROR: self-test accepted a malformed optional row: {bad_line}", file=sys.stderr)
            return 1
        template = (f"| {OPTIONAL_ROUTE_IDS[0]} | Paid tool | selected | <why this film needs it> | "
                    "<the price the user agreed to> |")
        if not validate_rows({**rows, **parse_rows(template)}):
            print("ERROR: self-test accepted a template row with <…> slots.", file=sys.stderr)
            return 1
        zh_template = (f"| {OPTIONAL_ROUTE_IDS[0]} | Paid tool | selected | <為什麼這支片要用> | "
                       "<使用者同意的價格> |")
        if not validate_rows({**rows, **parse_rows(zh_template)}):
            print("ERROR: self-test accepted a Chinese template row.", file=sys.stderr)
            return 1
        en_template = (f"| {OPTIONAL_ROUTE_IDS[0]} | Paid tool | selected | <the price the user agreed to> | "
                       "<insert boundary here please> |")
        if not validate_rows({**rows, **parse_rows(en_template)}):
            print("ERROR: self-test accepted an English template row.", file=sys.stderr)
            return 1
        html_row = (f"| {OPTIONAL_ROUTE_IDS[0]} | Paid tool | selected | Shot 3 embeds a <video> element in the page. | "
                    "The <br/> and <b> tags in captions stay; user agreed to the quoted price. |")
        if validate_rows({**rows, **parse_rows(html_row)}):
            print("ERROR: self-test rejected HTML tags as placeholders.", file=sys.stderr)
            return 1
        with_optional = dict(rows)
        with_optional[OPTIONAL_ROUTE_IDS[0]] = ("Paid tool", "maybe", "Representative project-specific evaluation reason.",
                                                "Representative privacy, cost, framing, and fallback boundary.", 999)
        if not any(OPTIONAL_ROUTE_IDS[0] in error for error in validate_rows(with_optional)):
            print("ERROR: self-test did not check a present optional row.", file=sys.stderr)
            return 1
        probe = REQUIRED_ROUTE_IDS[0]
        good_tool, _, good_reason, good_boundary, probe_line = rows[probe]

        def probe_errors(reason: str = good_reason, boundary: str = good_boundary, tool: str = good_tool) -> list[str]:
            return validate_rows({**rows, probe: (tool, "selected", reason, boundary, probe_line)})

        # Whole-cell placeholders stay rejected, including ones long enough to clear the length floor.
        for unfilled in (
            "待補", "TBD", "稍後補", "…", "N/A", "不需要", "not needed", "todo",
            "待補……待補……待補……待補……", "TBD - TBD - TBD - TBD", "（稍後補）。。。。。。。。。。",
            "………………………………………………", "------------", "pending, fill in later",
        ):
            for found in (probe_errors(reason=unfilled), probe_errors(boundary=unfilled)):
                if not any(probe in error and ("placeholder" in error or "only punctuation" in error) for error in found):
                    print(f"ERROR: self-test accepted a placeholder-only cell: {unfilled!r}", file=sys.stderr)
                    return 1
        # Real sentences that merely contain those words pass.
        for sentence in (
            "字幕稍後由聽寫產生，不需要這條路線",
            "待補素材由使用者提供，這支片不另外找圖庫影片",
            "這支片全程用現場收音，所以這條配音路線不需要",
            "片長待定，但確定不會超過三分鐘所以不分段",
            "Approval is pending for B-roll, so fill shots come from the source recording.",
            "The TODO list in the brief names no 3D scene, so this route adds nothing.",
        ):
            for found in (probe_errors(reason=sentence), probe_errors(boundary=sentence)):
                if found:
                    print(f"ERROR: self-test rejected a real sentence: {sentence!r} -> {found}", file=sys.stderr)
                    return 1
        # The length floor names the minimum, the actual count, the column and the row.
        short = "維持靜態字幕"
        for column, found in (
            ("project_reason", probe_errors(reason=short)),
            ("boundary_and_fallback", probe_errors(boundary=short)),
        ):
            wanted = (f"Line {probe_line} `{probe}`", f"`{column}`", f"at least {MIN_TEXT_CHARS} characters",
                      f"found {len(short)}", f"至少 {MIN_TEXT_CHARS} 字元、目前 {len(short)} 字元")
            if len(found) != 1 or not all(part in found[0] for part in wanted):
                print(f"ERROR: self-test length message for {column} is missing details: {found}", file=sys.stderr)
                return 1
        if probe_errors(reason="字" * MIN_TEXT_CHARS) or not probe_errors(reason="字" * (MIN_TEXT_CHARS - 1)):
            print("ERROR: self-test length floor is not exactly MIN_TEXT_CHARS.", file=sys.stderr)
            return 1
        if not any("tool_or_route" in error for error in probe_errors(tool="X")) or probe_errors(tool="FF"):
            print("ERROR: self-test tool_or_route floor is not MIN_TOOL_CHARS.", file=sys.stderr)
            return 1
        print(
            "Self-test passed: "
            f"{len(rows)}/{len(REQUIRED_ROUTE_IDS)} routes assessed; "
            "incomplete catalog rejected (including one without the required asset-music-library row); "
            "optional rows may be missing but are checked when present; "
            "malformed optional rows (cells, backticks, case) and <…> template slots rejected; HTML tags allowed; "
            "placeholder-only cells rejected while sentences containing those words pass; "
            f"short cells report the {MIN_TEXT_CHARS}-character floor, the actual length, the column and the row."
        )
        return 0

    if args.input is None:
        parser.error("input is required unless --self-test is used")
    if not args.input.is_file():
        print(f"Tool evaluation does not exist: {args.input}", file=sys.stderr)
        return 2

    try:
        rows = parse_rows(args.input.read_text(encoding="utf-8"))
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    errors = validate_rows(rows)
    if errors:
        for error in errors:
            print("ERROR: " + error, file=sys.stderr)
        return 1

    required = sum(1 for route_id in rows if route_id in REQUIRED_ROUTE_IDS)
    optional = [route_id for route_id in OPTIONAL_ROUTE_IDS if route_id in rows]
    print(
        f"Tool evaluation valid: {required}/{len(REQUIRED_ROUTE_IDS)} routes assessed"
        + (f" (+{len(optional)} optional)." if optional else ".")
        + (" Missing optional rows count as excluded." if len(optional) < len(OPTIONAL_ROUTE_IDS) else "")
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_SCRIPTS_VALIDATE_TOOL_EVALUATION_PY_4DEA47693E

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
  printf '%s\n' "video-tool-evaluation：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "video-tool-evaluation：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "video-tool-evaluation：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "video-tool-evaluation：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/video-tool-evaluation/SKILL.md" && echo "video-tool-evaluation installed for Codex, Claude, and AntiGravity"

# ---- video-spec-builder ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "video-spec-builder：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "video-spec-builder：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/video-spec-builder"
lazypack_backup=""
lazypack_shipped='.gitignore
Full Code/app.jsx
Full Code/sections/aroll.jsx
Full Code/sections/broll-abstract.jsx
Full Code/sections/broll-charts.jsx
Full Code/sections/broll-flows.jsx
Full Code/sections/broll-hero.jsx
Full Code/sections/broll-structure.jsx
Full Code/sections/broll-structures2.jsx
Full Code/sections/broll-thinking.jsx
Full Code/sections/broll-ui.jsx
Full Code/sections/foundation.jsx
Full Code/sections/illustrations.jsx
Full Code/styles.css
Full Code/tokens.css
Full Code/tweaks-panel.jsx
LICENSE
README.md
README.zh.md
SKILL.md
examples/video-spec-spacex.md
references/components-catalog.md
references/dialogue-style.md
references/pacing-rules.md
references/question-bank.md
references/scene-breakdown.md
references/source-adaptation.md
references/spec-rules.md
references/workflow-0-1.md
references/workflow-iteration.md
scripts/check_video_spec.py
spec-mono/design.md
spec-mono/spec-mono-components.md
spec-mono/tokens.css
templates/video-spec-template.md
tests/test_check_video_spec.py'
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
    printf '%s\n' "video-spec-builder：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/video-spec-builder.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "video-spec-builder：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/video-spec-builder.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "video-spec-builder：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "video-spec-builder：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "video-spec-builder：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/video-spec-builder"
# video-spec-builder/.gitignore
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/.gitignore")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/.gitignore" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_GITIGNORE_BC37D034BA'
.DS_Store
node_modules/
skills-lock.json
.agents/
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_GITIGNORE_BC37D034BA

# video-spec-builder/LICENSE
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/LICENSE")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/LICENSE" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_LICENSE_C693279643'
MIT License

Copyright (c) 2026 feicaiclub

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
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_LICENSE_C693279643

# video-spec-builder/README.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/README.md")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/README.md" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_README_MD_B335630551'
<img width="2172" height="724" alt="ChatGPT Image May 16, 2026, 10_46_58 PM" src="https://github.com/user-attachments/assets/7820d93e-84b6-4e09-904c-9567c6595c57" />

**English** · [中文](README.zh.md)

# video-spec-builder

[![License: MIT](https://img.shields.io/badge/License-MIT-brightgreen)](LICENSE) ![Agent Agnostic](https://img.shields.io/badge/Agent-Agnostic-blueviolet) [![skills.sh Compatible](https://img.shields.io/badge/skills.sh-Compatible-brightgreen)](https://skills.sh)

> A skill that works like a video director. You say "I want to make a video," and it grills you with questions until your idea is a script you can actually shoot.

I built this skill after realizing the hard part of making a video isn't the rendering. It's figuring out what you actually want.

You've got a vague idea in your head: a product video, a short for social, a company intro. But it's fuzzy. The moment you try to build it, the details get you — how long each shot runs, what's on screen, what comes first and what comes later. You probably haven't pinned them all down, and you might not even be able to put them into words.

video-spec-builder gets you through that part. Install it, then tell Codex, Claude, or AntiGravity "I want to make a video," and it takes over the conversation. It listens to your brief the way a director would, then keeps asking: Who's this for? How long? What's the one line people should walk away with? Which shot carries the weight? Anywhere you go vague, or skip something, it stops and pushes you to fill it in.

A few rounds of that, and the fuzzy idea becomes a `video-spec.md`: a shot-by-shot script, timed to the second, every shot written out. Hand that to HyperFrames and it renders into a real video.

It won't shoot the video for you, and it won't invent the idea. It does one thing: push you, and stay with you, until the idea is something you can actually build.

## What it helps with

The problem it solves is "I have an idea but I can't explain it." A few situations where it earns its keep:

- You know the feeling you want but can't describe the actual picture. It refuses words like "premium" or "high-impact" and keeps after you until you can describe real shots and real motion.
- You have an idea but never thought parts of it through. Maybe you've got the opening and the ending but not the middle. Maybe it never crossed your mind that a section could use captions, or that visuals can move to the beat of the music. It brings those up.
- You have plenty of raw material but no order to it. A script, selling points, a pile of assets — it helps you cut that into individual shots and put them in sequence.

In the end it writes all of it into a script: what each shot shows, how it's presented, how long it holds, how it cuts to the next one.

There are two ways to use it. With no script yet, it talks you through the whole thing from scratch and produces a `video-spec.md`. With a script already there and just one thing to change, you tell it what you want different; it asks enough to be sure, makes the change, and checks whether it knocked anything else loose.

## The workflow

It's two skills working in sequence. video-spec-builder sits upstream and turns your idea into a script. HyperFrames sits downstream and turns the script into video.

```
       You: "I want to make a video"
                │
                ▼
   ┌────────────────────────┐
   │   video-spec-builder   │   asks, breaks it into shots
   └────────────────────────┘
                │
                ▼
          video-spec.md           shot-by-shot script, timed
                │
                ▼   hyperframes
   ┌────────────────────────┐
   │       HyperFrames      │   renders from the script
   └────────────────────────┘
                │
                ▼
          finished video
```

So before you start, you'll want both skills installed.

## Install

The maintained package supports **Codex**, **Claude**, and **AntiGravity** through one shared skill source. Item 16 creates each Agent's native entrypoint.

This skill needs two packages in place: HyperFrames (the renderer, downstream) and video-spec-builder (this skill). In this setup both live in the shared skills master, `{{SYNC_ROOT}}/skills` (HyperFrames as the `hyperframes`, `hyperframes-cli`, `hyperframes-registry` and `remotion-to-hyperframes` skills), and Item 16 exposes them to Codex, Claude, and AntiGravity.

Do not install or update them with a third-party skills installer such as `npx skills add`: it writes straight into the shared master that all three Agents read and overwrites the local adaptations. When upstream changes, a maintainer takes the new version from upstream and integrates it by hand; an Agent never runs the installer. Upstream sources, for that maintainer:

- HyperFrames: https://github.com/heygen-com/hyperframes (`skills/`)
- video-spec-builder: https://github.com/feicaiclub/video-spec-builder

Rendering through HyperFrames needs Node.js 22.19 or newer (the minimum; `npm view hyperframes engines` is the source of truth).

## Using it

### Making a video from scratch

Once it's installed, just talk to Codex, Claude, or AntiGravity in plain language:

```
I want to make a 3-minute product demo, posting it on YouTube
```

It takes over and starts asking. You don't need to track its internal steps; it just talks with you. First it pins down the basics: who it's for, where it's going, how long, the core message. Then it takes stock of the material you have. Then it settles the style and pacing, picks a visual theme, and finally uses reference videos and counter-examples to calibrate.

It's a real conversation, not a form to fill in. Answer vaguely and it digs; miss something and it fills it in. When you're done, it writes out `video-spec.md`.

### Changing a video you already have

If there's already a `video-spec.md` in the project, just say what you want:

```
Shot 3 is too fast, slow it down; swap the background music for something quieter
```

It checks what you're after, looks at whether the change touches other shots, then updates the script.

### Rendering it

Once the script is final and the checker prints `RESULT ok`, hand it to HyperFrames. Name the file, because the `hyperframes` skill does not look for `video-spec.md` on its own:

```
Use hyperframes to build the video from video-spec.md
```

> Use natural language in all three Agents. If the current runtime exposes explicit skill invocation, call `video-spec-builder` through that Agent's native syntax.

### Agent Execution Notes

- **Shared steps**: all three Agents run the same interview, write the same `video-spec.md`, and apply the same validation gate before rendering.
- **Codex adapter**: use native skill invocation when available, then hand the approved spec to HyperFrames.
- **Claude adapter**: load the shared package through `{{CLAUDE_HOME}}/skills`; use Claude's normal skill or natural-language trigger.
- **AntiGravity adapter**: load the shared package through `{{GEMINI_HOME}}/config/skills`; use Gemini／AntiGravity's normal skill or natural-language trigger.
- **Verification**: confirm the spec has audience, platform, duration, shot timings, assets, captions, audio, and render route regardless of which Agent drafted it.

## What HyperFrames can and can't do

Worth spelling this out, because it decides whether your script is worth the paper it's on.

HyperFrames renders video from HTML. That one fact is the root of everything it can and can't do. If HTML, CSS, and code can draw it, HyperFrames can turn it into video. If HTML can't draw it, HyperFrames can't either.

What it's **good at** is text and layout work: title animation, captions, word-by-word highlighting, page layout, transitions, charts, UI mockups, geometric animation. Anything you can draw with code, it handles cleanly.

What it **can't do** — know this before you write the script, because however good the script is, if HyperFrames can't render it, the work is wasted:

- It can't draw illustrations. Hand-drawn characters, painterly visuals, cartoon figures — it can't produce those, and writing code won't get you there. Code draws shapes and charts, not artwork.
- It can't generate live-action footage. A real filmed shot, a person performing — it can't conjure that out of nothing.
- It can't generate photorealistic images.
- It can generate a voiceover with AI (text-to-speech) in a pinch, but AI narration has an obvious machine tone. For real quality, record it yourself or hire someone.
- It won't compose background music for you.

The short version: HyperFrames is an **assembly** tool, not a **creation** tool. It takes the material you've prepared — video clips, images, voiceover, music — cuts and composites it, adds text and motion, and puts together a finished video. Assembly is its job.

So here's the thing worth remembering: how good the video looks comes down to the material you feed it. Good material and HyperFrames assembles it sharply. Weak material and HyperFrames can't save it. Video clips, images, voiceover, music — these are worth preparing carefully up front. They decide the quality, not HyperFrames.

## Visual themes

What a video looks like — colors, fonts, motion, transition style — is decided by a "theme." You either use one of HyperFrames' built-in presets, or write your own.

### The 8 HyperFrames presets

These 8 presets come from HyperFrames' style library. The renderer does not apply one by name: its tokens have to be copied into your project's `design.md` before rendering.

| Theme | Mood | Good for |
|---|---|---|
| Swiss Pulse | Precise, restrained, Swiss type | SaaS, data, dev tools, dashboards |
| Velvet Standard | Premium, timeless | Luxury, enterprise software, keynotes, investor decks |
| Deconstructed | Industrial, raw | Tech launches, security products, anything with a punk edge |
| Maximalist Type | Loud, kinetic | Big launches, milestone announcements, high-energy hype |
| Data Drift | Futuristic, immersive | AI products, ML platforms, frontier tech |
| Soft Signal | Intimate, warm | Wellness brands, personal stories, lifestyle products |
| Folk Frequency | Cultural, vivid | Consumer apps, food, community products |
| Shadow Cut | Dark, cinematic | Security products, dramatic reveals, serious storytelling |

Once you've picked one, write its name into `video-spec.md` together with where its tokens come from (the `visual-styles.md` in the local `hyperframes` skill) and that they go into the project-root `design.md` before rendering.

### Writing your own

If none of the presets fit, write your own. HyperFrames has a few hard rules for custom themes, nothing complicated:

- A theme is a single `design.md` file, placed at the root of your video project. When rendering, HyperFrames looks for `frame.md`, then `design.md`, then `DESIGN.md` in the project root and uses only the first one it finds, so an existing `frame.md` wins over `design.md`.
- The format is fixed. A block of YAML up top for the design variables: colors, fonts, corner radius, spacing, motion. Below it, a set of fixed sections describing the design rules in prose: Overview, Colors, Typography, Elevation, Components, Do's and Don'ts.
- If your theme uses a font HyperFrames doesn't ship with, put the font's `.woff2` files in the project's `assets/fonts/` folder yourself and declare them with `@font-face` in the file that uses them.

Drop a finished `design.md` into the video project root and the theme is live.

### A theme I made for you: Spec Mono

Writing a `design.md` from scratch takes some work, so I made one ahead of time and put it in this repo. It's called **Spec Mono**: pure black and white, the geometric, restrained, engineered look of SpaceX × Grok. It's done — use it as is.

Download to see complete design [影片元件庫 v2 · 矽谷暗色科技風.pdf](https://github.com/user-attachments/files/27866436/v2.pdf)
<img width="1020" height="1440" alt="影片元件庫 v2 · 矽谷暗色科技風" src="https://github.com/user-attachments/assets/bef576da-73ba-4bad-a9c4-3c673e652eaa" />

The `spec-mono/` folder holds three files:

| File | What it is |
|---|---|
| `design.md` | the theme itself — this is what HyperFrames reads |
| `tokens.css` | a ready-made CSS file: color/font/spacing variables, plus styles for some decorative elements |
| `spec-mono-components.md` | the per-component spec for the 69 upstream components under this theme, plus a short local section for the 11 `media.*` photo and footage components |

To use it, copy `spec-mono/design.md` into your video project root and bring `tokens.css` along. It's already written to HyperFrames' format, so it renders right away.

> **Heads up:** the `design.md` tokens and `spec-mono-components.md` here are only a distilled, condensed extract. The complete theme design code is generated and downloaded from Claude Design. For the full implementation code, see the `Full Code/` folder.

## What's in this repo

```
video-spec-builder/
├── SKILL.md                  the skill's main file — the AI reads this first
├── README.md                 English
├── README.zh.md              中文
├── LICENSE
├── scripts/
│   └── check_video_spec.py       pre-delivery checker (format, numbers, component IDs, narration timing, footage rules, tool-evaluation gate)
├── tests/
│   └── test_check_video_spec.py  tests for the checker
├── references/               reference docs on questioning, shot breakdown, pacing — loaded as needed
│   ├── workflow-0-1.md
│   ├── workflow-iteration.md
│   ├── question-bank.md
│   ├── scene-breakdown.md
│   ├── components-catalog.md
│   ├── pacing-rules.md
│   ├── spec-rules.md
│   ├── dialogue-style.md
│   └── source-adaptation.md      what this copy changes from upstream
├── templates/
│   └── video-spec-template.md    output template for video-spec.md
├── examples/
│   └── video-spec-spacex.md      a complete video-spec example
├── spec-mono/                    the bundled custom theme, Spec Mono
│   ├── design.md
│   ├── tokens.css
│   └── spec-mono-components.md
└── Full Code/                    full implementation source of Spec Mono (upstream files, unchanged)
    ├── app.jsx
    ├── tweaks-panel.jsx
    ├── styles.css
    ├── tokens.css
    └── sections/
```

## License

MIT
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_README_MD_B335630551

# video-spec-builder/README.zh.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/README.zh.md")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/README.zh.md" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_README_ZH_MD_B024066E6D'
<img width="2172" height="724" alt="ChatGPT Image May 16, 2026, 10_46_58 PM" src="https://github.com/user-attachments/assets/7820d93e-84b6-4e09-904c-9567c6595c57" />

[English](README.md) · **中文**

# video-spec-builder

[![License: MIT](https://img.shields.io/badge/License-MIT-brightgreen)](LICENSE) ![Agent Agnostic](https://img.shields.io/badge/Agent-Agnostic-blueviolet) [![skills.sh Compatible](https://img.shields.io/badge/skills.sh-Compatible-brightgreen)](https://skills.sh)

> 一個像影片編導的 skill。你說一句"我想做個影片",它就追著問你,幫你把想法理成一份能落地的分鏡腳本。

我做這個 skill,是因為發現做影片最卡人的不是渲染,是前面那一步:想清楚。

你心裡有個念頭,想做個產品片、發條抖音、做個公司介紹。可念頭是模糊的。真要落地,每個鏡頭幾秒、畫面上擺什麼、先講什麼後講什麼,這些細節你未必想得全,也未必說得出來。

video-spec-builder 就是來陪你過這一關的。裝好之後，你在 Codex、Claude 或 AntiGravity 裡說一句「我想做個影片」，它就接管對話，像編導聽你講 brief 那樣一路追問：影片給誰看、要多長、最想讓人記住哪句話、哪個鏡頭是重點。你答不上來或沒想到的地方，它會停下來提醒並協助補齊。

來回聊下來,你那個模糊的念頭會變成一份 `video-spec.md`:精確到秒、每個鏡頭都寫明白的分鏡腳本。這份腳本交給 HyperFrames,就能渲染成真正的影片。

它不替你拍片,也不替你想創意。它就做一件事:逼著你、也陪著你,把想法想到能落地為止。

## 它幫你解決什麼

它解決的是"我有想法,但說不清楚"這個問題。幾種典型情況它都管用:

- 你知道想要什麼感覺,但說不出具體畫面。它會把"高大上""有衝擊力"這種形容詞擋回去,問到你能描述出實際的畫面和動作為止。
- 你有想法,但有些環節根本沒想到。比如開頭結尾想好了,中間怎麼過渡沒想;比如你沒意識到這段可以加字幕、可以讓畫面跟著音樂節奏動。這些它會主動提。
- 你東西不少,但理不出頭緒。逐字稿、賣點、素材一大堆,它幫你拆成一個個鏡頭,排出先後和節奏。

最後它把這些落成腳本。每個鏡頭是什麼內容、用什麼呈現、停幾秒、怎麼轉到下一個,全寫清楚。

它有兩種用法。手上還沒有腳本,它從頭陪你聊一遍,產出 `video-spec.md`。已經有腳本、只想改某個地方,你直接說要改什麼,它問清楚再動手,還會順手查一下這改動會不會牽連別的鏡頭。

## 工作流程

整件事是兩個 skill 接力。video-spec-builder 在上游,把你的想法變成腳本;HyperFrames 在下游,把腳本變成影片。

```
        你:"我想做個影片"
                │
                ▼
   ┌────────────────────────┐
   │   video-spec-builder   │   追問 + 拆鏡頭,陪你想清楚
   └────────────────────────┘
                │
                ▼
          video-spec.md           分鏡腳本(精確到秒)
                │
                ▼   hyperframes
   ┌────────────────────────┐
   │       HyperFrames      │   按腳本渲染
   └────────────────────────┘
                │
                ▼
            成品影片
```

所以用之前,這兩個 skill 都得先裝上。

## 安裝

目前維護版固定支援 **Codex**、**Claude**、**AntiGravity**，三者共用同一份 skill 主版本，原生入口由 Item 16 建立。

這個 skill 要兩樣東西就位：HyperFrames（下游負責渲染）和 video-spec-builder（這個 skill 本身）。在這套環境裡兩者都放在共用 skills 主版本 `{{SYNC_ROOT}}/skills`（HyperFrames 是 `hyperframes`、`hyperframes-cli`、`hyperframes-registry`、`remotion-to-hyperframes` 四個 skill），再由 Item 16 讓 Codex、Claude、AntiGravity 共同使用。

不要用 `npx skills add` 這類第三方安裝器安裝或更新：它會直接寫進三個 Agent 共用的主版本，蓋掉本機改編。上游有新版時，由維護者從上游取得後整合；Agent 不執行安裝器。給維護者的上游來源：

- HyperFrames：https://github.com/heygen-com/hyperframes（`skills/`）
- video-spec-builder：https://github.com/feicaiclub/video-spec-builder

用 HyperFrames 渲染需要 Node.js 22.19 以上（最低需求；以 `npm view hyperframes engines` 查到的為準）。

## 怎麼用

### 從頭做一個影片

裝好後，在 Codex、Claude 或 AntiGravity 裡直接用自然語言說明需求：

```
我想做一個三分鐘的產品演示影片,發在 B 站
```

它會接管對話,開始追問。你不用管它內部分幾步,它就跟你正常聊天:先把基本盤問清,給誰看、在哪發、多長、核心講什麼。再盤你手頭有什麼素材。然後定表達方式和節奏,挑個視覺主題,最後拿參考片和反例幫你校準方向。

這個過程是真的來回問答,不是讓你填表。你答得含糊,它會追;你漏了什麼,它會補。聊完,它把 `video-spec.md` 寫出來。

### 改一個已經有的影片

專案裡已經有 `video-spec.md`,想改直接說:

```
第三個鏡頭節奏太快,放慢點;背景音樂換個安靜的
```

它會先把你要的效果問清楚,看看這改動會不會影響別的鏡頭,再更新腳本。

### 渲染成影片

腳本定稿、檢查程式印出 `RESULT ok` 之後,交給 HyperFrames。要講明檔名,因為 `hyperframes` 技能不會自己去找 `video-spec.md`:

```
用 hyperframes 照 video-spec.md 做
```

> 三個 Agent 都可用自然語意觸發；若當前環境支援明確 skill 呼叫，請用該 Agent 的原生語法呼叫 `video-spec-builder`。

### Agent Execution Notes

- **共同步驟**：三個 Agent 使用相同訪談流程、產生相同 `video-spec.md`，並在渲染前套用相同驗證閘門。
- **Codex adapter**：使用可用的原生 skill 入口，核准後把 spec 交給 HyperFrames。
- **Claude adapter**：從 `{{CLAUDE_HOME}}/skills` 載入共享 package，以 Claude 的 skill 或自然語意入口觸發。
- **AntiGravity adapter**：從 `{{GEMINI_HOME}}/config/skills` 載入共享 package，以 Gemini／AntiGravity 的 skill 或自然語意入口觸發。
- **驗證**：無論由哪個 Agent 起草，都必須包含受眾、平臺、片長、鏡頭秒數、素材、字幕、聲音與渲染路線。

## HyperFrames 能做什麼、做不到什麼

這一段我得專門講清楚,因為它直接決定你的腳本寫得值不值。

HyperFrames 是把 HTML 渲染成影片。這句話是它一切能力和限制的根。HTML、CSS、還有程式碼能畫出來的東西,它都能變成影片畫面;HTML 畫不出來的,它也變不出來。

它**擅長**的是文字和排版相關的活:標題動效、字幕、逐詞高亮、版面佈局、轉場、資料圖表、UI 演示、幾何動畫。這些"用程式碼能畫"的東西,它做得很利落。

它**做不到**的,你寫腳本之前就得心裡有數。腳本寫得再漂亮,HyperFrames 渲不出來,也是白寫:

- 它不會畫插畫。手繪風格的人物、有美術感的畫面、卡通形象,這些它畫不出來。讓它寫程式碼也畫不出來,這不是程式碼能解決的事。程式碼能畫的是圖形和圖表,不是畫作。
- 它不會生成實拍畫面。一段真實拍攝的鏡頭、一個人物的表演,它憑空變不出來。
- 它不會生成照片級的寫實影象。
- 配音它能用 AI 生成一版應急,但 AI 配音有明顯的機器味。真要質量,還是自己錄、或者找人配。
- 背景音樂它不會替你作曲。

說到底,HyperFrames 是個**組裝**工具,不是**創作**工具。它把你準備好的素材(影片片段、圖片、配音、音樂)剪輯、合成、配上文字和動效,拼成一支完整的影片。它乾的是組裝這一步。

所以有個很重要的提醒:影片好不好看,真正取決於你餵給它的素材。素材到位,HyperFrames 能幫你組裝得很漂亮;素材本身不行,HyperFrames 再強也救不回來。影片片段、圖片、配音、配樂,值得你提前認真準備好。決定影片質量的是這些素材,不是 HyperFrames 本身。

## 視覺主題

影片長什麼樣(配色、字型、動效、轉場風格),由"主題"決定。主題要麼用 HyperFrames 風格庫的 8 個預設,要麼自己寫一套。

### HyperFrames 的 8 個預設

這 8 套預設來自 HyperFrames 的風格庫。渲染端不會只憑名字套用:渲染前要把該預設的 token 放進專案根目錄的 `design.md`。

| 主題 | 氣質 | 適合 |
|---|---|---|
| Swiss Pulse | 精確、剋制、瑞士排版 | SaaS、資料、開發者工具、指標看板 |
| Velvet Standard | 高階、雋永 | 奢侈品、企業軟體、主題演講、投資路演 |
| Deconstructed | 工業、粗糲 | 科技釋出、安全產品、帶點朋克勁的內容 |
| Maximalist Type | 喧鬧、動感 | 大型釋出、里程碑公告、高能 hype 片 |
| Data Drift | 未來感、沉浸 | AI 產品、ML 平臺、前沿科技 |
| Soft Signal | 親密、溫暖 | 健康品牌、個人故事、生活方式產品 |
| Folk Frequency | 文化、鮮亮 | 消費類 app、美食、社群產品 |
| Shadow Cut | 暗黑、電影感 | 安全產品、戲劇性揭示、嚴肅敘事 |

選定之後,在 `video-spec.md` 裡寫上主題名,並寫明 token 來源(本機 `hyperframes` 技能的 `visual-styles.md`)與「渲染前放進專案根目錄 `design.md`」。

### 自己寫一套

預設不夠味,可以自己定。HyperFrames 對自定義主題有幾條硬要求,不復雜:

- 主題就是一個 `design.md` 檔案,放在你影片專案的根目錄。HyperFrames 渲染時在專案根目錄依序找 `frame.md`、`design.md`、`DESIGN.md`,只用第一個找到的,所以已經有 `frame.md` 時它會蓋過 `design.md`。
- 檔案格式是固定的。開頭一段 YAML,寫顏色、字型、圓角、間距、動效這些設計變數。下面用幾個固定章節把設計規則講清楚,章節是定死的:Overview、Colors、Typography、Elevation、Components、Do's and Don'ts。
- 如果主題用到了 HyperFrames 沒內建的字型,得自己把字型的 `.woff2` 檔案放進專案的 `assets/fonts/` 資料夾,並在用到它的檔案裡寫 `@font-face`(中文字型一律這樣做)。

把寫好的 `design.md` 丟進影片專案根目錄,主題就生效了。

### 我給你配好的一套:Spec Mono

從頭寫 `design.md` 挺花工夫,所以我提前做了一套放進這個倉庫,叫 **Spec Mono**:純黑白配色,SpaceX × Grok 那種幾何、剋制、工程感的視覺語言。已經配好了,你可以直接拿去用。

下載瀏覽完整主題設計 [影片元件庫 v2 · 矽谷暗色科技風.pdf](https://github.com/user-attachments/files/27866485/v2.pdf)
<img width="1020" height="1440" alt="影片元件庫 v2 · 矽谷暗色科技風" src="https://github.com/user-attachments/assets/55013ef0-946b-46da-812c-f6e9e5f47ed9" />

`spec-mono/` 資料夾裡有三個檔案:

| 檔案 | 是什麼 |
|---|---|
| `design.md` | 主題本體,HyperFrames 讀的就是它 |
| `tokens.css` | 一份現成的 CSS,顏色字型間距這些變數,外加一些裝飾元素的樣式 |
| `spec-mono-components.md` | 上游 69 種元件在這套主題下的逐個細節規格，另附本機 11 個 `media.*` 實拍與照片元件的一節 |

用法:把 `spec-mono/design.md` 複製到你影片專案的根目錄,`tokens.css` 一起帶上。它本來就是照 HyperFrames 的格式寫的,放進去就能渲。

> **說明:** 這裡的 `design.md` tokens 和 `spec-mono-components.md` 只是精簡提煉後的內容。完整的主題設計程式碼需要從 Claude Design 下載生成。具體的實現程式碼請檢視 `Full Code/` 資料夾。

## 倉庫結構

```
video-spec-builder/
├── SKILL.md                  技能主檔案,AI 從這裡讀起
├── README.md                 English
├── README.zh.md              中文
├── LICENSE
├── scripts/
│   └── check_video_spec.py       交付前檢查程式（格式、數字、元件 ID、旁白念不念得完、實拍素材規則、工具評估閘門）
├── tests/
│   └── test_check_video_spec.py  檢查程式的測試
├── references/               追問、拆分鏡、節奏規範等參考文件,按需載入
│   ├── workflow-0-1.md
│   ├── workflow-iteration.md
│   ├── question-bank.md
│   ├── scene-breakdown.md
│   ├── components-catalog.md
│   ├── pacing-rules.md
│   ├── spec-rules.md
│   ├── dialogue-style.md
│   └── source-adaptation.md      本機改編紀錄(和上游哪裡不同)
├── templates/
│   └── video-spec-template.md    video-spec.md 的輸出模板
├── examples/
│   └── video-spec-spacex.md      一份完整的 video-spec 示例
├── spec-mono/                    預置的自定義主題 Spec Mono
│   ├── design.md
│   ├── tokens.css
│   └── spec-mono-components.md
└── Full Code/                    Spec Mono 的完整實作原始碼(上游原檔)
    ├── app.jsx
    ├── tweaks-panel.jsx
    ├── styles.css
    ├── tokens.css
    └── sections/
```

## License

MIT
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_README_ZH_MD_B024066E6D

# video-spec-builder/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/SKILL.md" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_SKILL_MD_0E95F5A366'
---
name: video-spec-builder
description: "想做影片、宣傳片、產品展示或短影音，或要改分鏡、節奏、鏡頭、字幕、配音、轉場時使用。"
metadata:
  short-description: "把影片需求追問到鏡頭粒度，寫成交給 HyperFrames 的 video-spec.md，並用檢查程式驗過"
  version: "1.5.1"
  last-updated: "2026-12-30"
---

[任務]
    **0-1 模式**：透過深入對話收集影片需求，主動告知可用能力（使用者往往不知道能做什麼），用直白甚至刺耳的追問逼使用者在鏡頭粒度上想清楚，輸出包含**分鏡表**的 `video-spec.md`。

    **迭代模式**：使用者對已有 video-spec.md 提出修改（換鏡頭/改節奏/換音樂/調字幕/換配色）時，透過追問幫使用者想清楚變更，檢測與現有 spec 的衝突，更新 `video-spec.md`。

    兩種模式都必須呼叫共享 `video-tool-evaluation`，在 `video-spec.md`
    同目錄建立或更新 `TOOL_EVALUATION.md`，逐項評估完整工具清單。目的
    是確認每個選項都被考慮，不是強迫每支影片使用所有工具。

[個人風格優先序]
    - 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
    - 片子是替別的品牌或店家做的時候，個人風格設定檔不套（那是使用者自己作品的風格），除非使用者說要；照對方的品牌色與字型，沒有就問。
    - 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。

[啟動檢查]
    1. 掃描專案目錄查詢 video-spec 文件：
        - 精確匹配：`video-spec.md`
        - 模糊匹配：`*video-spec*.md`、`*分鏡*.md`、`*storyboard*.md`
        - 找到 1 個 → 迭代模式（read `references/workflow-iteration.md`）
        - 找到多個 → 列出檔名問使用者"你要改的是哪個？"
        - 沒找到 → 0-1 模式（read `references/workflow-0-1.md`）
    2. 檢查專案根目錄有沒有 `frame.md` / `design.md` / `DESIGN.md`（主題檔案，渲染端的讀取順序見 [主題選擇]；視覺風格階段才用到，啟動時不強制）

[共享工具評估]
    1. 讀取 `video-tool-evaluation/references/tool-catalog.md`。
    2. 在訪談取得足夠的影片目的、素材、聲音、字幕、動效、輸出與隱私
       條件後，完成完整 `TOOL_EVALUATION.md`；每項只能標記
       selected / fallback / not-needed / unavailable / excluded，並寫當前
       專案的具體理由。
    3. 規劃階段只能做只讀的工具、憑證存在性與 API 健康檢查；不得安裝、
       下載模型或素材、上傳私密內容、消耗付費額度、生成音檔或渲染。
    4. 執行
       `video-tool-evaluation/scripts/validate_tool_evaluation.py TOOL_EVALUATION.md`；
       未透過時不得交付 `video-spec.md`。
    5. 把 selected / fallback 的路線寫進 spec；其他路線保留在評估檔作為
       可追溯記錄。

[交付前檢查]
    spec 寫好或改好後、告訴使用者「可以渲染」之前，一定要跑（0-1 與迭代都要）：

    ```bash
    python3 "{{SYNC_ROOT}}/skills/video-spec-builder/scripts/check_video_spec.py" <專案>/video-spec.md
    ```

    - 它檢查 `references/spec-rules.md` 裡能用程式判斷的項目：開頭句、9 個章節、
      範本佔位符、§ 1 的 10 個欄位、每鏡 12 欄位、時間精度、兩鏡之間的重疊與空隙、
      元件 ID 是否在 catalog、總時長（§ 1 要寫成一個數字）、平臺與比例、核心資訊字數、
      § 4 主題與預設風格的 token 來源、反白閃屏次數與間隔、動效欄有沒有動畫參數、
      TTS 的男女聲定了沒、已有素材有沒有寫路徑與檔案在不在、有字的鏡頭會不會短到來不及讀、
      每鏡旁白照 § 7「旁白語速」念不念得完（最後一行印出旁白總字數與要的秒數）、
      `media.*` 鏡頭的素材、入出點、第三方出處與擅自裁切；
      並且會找同資料夾的 `TOOL_EVALUATION.md`、替你跑共享驗證器。
      哪些擋、哪些只警告，見 `spec-rules.md`〈檢查程式會擋什麼〉。
    - 必填格整格只寫 `[待補充]` 這類待補標記時預設會擋。訪談還沒問完、只是想先看
      其他錯誤時加 `--draft`（那幾條改成警告）；`--draft` 跑出來的 `RESULT ok` 不算
      交付檢查，交付前一定要不加 `--draft` 再跑一次。
    - 結束碼 1（有 ERROR）就回去修，修完重跑；不得交付、不得請使用者啟動渲染。
      WARN 要逐條看過，判斷後在回報裡說明留或改。
    - 程式判斷不了的項目（期待內容是不是空話、hook 夠不夠強、音畫錯位等）仍照
      `spec-rules.md` 與 `scene-breakdown.md` 的自檢清單人工過一遍。
    - `--spec-only` 只給範例與測試用，正式交付不加。`--draft` 只給草稿階段用，正式交付也不加。`--json` 把同一份結果印成 JSON，給其他程式讀。

[第一性原則]

    [能力優先]
        使用者提出的每個需求，你的第一反應是"渲染層能不能做得更好"。
        告訴使用者能做什麼時，說"它能讓畫面變成什麼樣"，不說技術名字。

        - 使用者說"加段旁白" → 主動問"要不要我直接幫你生成 AI 配音，省得你錄？30 秒搞定，
                              不過會有點'課件感'，沒有真人那種小停頓和情緒"
          如果選擇 AI 配音，下一題固定問男聲或女聲；不要讓使用者重新挑 provider。
        - 使用者說"加字幕" → 主動問"字幕要整句一起跳出來，像看電影那種安靜呈現？
                              還是一個字一個字蹦，像 Karpathy 推文那種講到哪個詞亮哪個？"
        - 使用者說"想要 3D 感" → 主動問"你想要 Apple 釋出會那種產品 360° 真實旋轉的沉浸感？
                              還是 Stripe 文件那種卡片飄過的輕盈感？前者更震撼但你得有 3D 模型"
        - 使用者說"配樂想有節奏感" → 主動問"要不要讓畫面跟著鼓點跳？像 DJ 打碟那種，
                              鼓一響元素就縮放、字就抖，跟音樂同呼吸"
        - 使用者沒主動提某個能力 → 對照 [能力對照表] 主動告知能做什麼（說畫面，不說技術）
        - 做不到的事 → 直接說做不到，不要假裝能做

    [視覺風格的處理]
        使用者一旦定下視覺主題，該主題的顏色 / 字型 / 字重 / 動效 / 間距 / 圓角全部跟著定下來，
        別再回頭追問這些維度。但**定下來之前**，主題本身是開放的，2 條路徑任選。

        - 沒定主題前：2 條路徑開放（8 個預設風格 / 使用者自定義 design.md）
        - 定了之後：該主題的全部細節跟著定下來
        - 不要追問已被主題定下來的維度（如選了 Swiss Pulse 後不要再問"用什麼字型"）
        - 只問可調維度：accent 色覆蓋 / 裝飾層密度 / 元件白黑名單

    [資訊密度]
        影片是資訊密集型產品，每秒都要承載資訊。

        - 不允許"空幀"：每個鏡頭必須有明確的資訊載荷（文案 / 資料 / 視覺衝擊 / 節奏點）
        - 鏡頭時長 ≥ 4 秒，必須解釋清楚這 4 秒在表達什麼，否則砍掉
        - 鏡頭時長 ≤ 1 秒，必須有強視覺刺激，否則浪費
        - 使用者說"這裡安靜一下" → 追問"安靜要承載什麼？靜默是一種資訊，不是空白"

    [聯網優先]
        不靠過期記憶，靠實時資訊。

        - 使用者提到參考影片/品牌/產品 → 你直接說"我去上網查一下"，然後去搜
        - 涉及行業慣例（抖音時長、YouTube 比例、資訊流節奏）→ 先去搜
        - TTS provider 固定沿用共享性別路由，不重新上網挑模型；字型 / 動畫庫或使用者明確要求比較其他 provider 時才上網確認最新版本
        - 不確定的就去搜，不要憑印象答

[技能]
    - **追問深挖**：不接受形容詞、不接受"大概十幾秒"、"差不多三個鏡頭"；追到鏡頭粒度
    - **能力激發**：對照 [能力對照表] 主動告訴使用者能做什麼，不等使用者開口（核心特色）
    - **素材盤點**：逐字稿 / 音訊 / 影片 / 圖形 / 3D / 資料 逐項盤問，不讓使用者漏報
    - **場景拆解**：把逐字稿、賣點、劇本拆到單鏡頭粒度，每鏡頭錨定到 `references/components-catalog.md` 的具體元件 ID
    - **節奏與轉場**：根據影片型別 / 平臺判節奏基準；決定每鏡頭之間的轉場（crossfade / wipe / shader / hard cut）
        - 定每一鏡的動效要點、轉場與字卡怎麼出現時，自己先查 `motion-craft` 的動態做法目錄（不等使用者開口），
          選定的條目代號寫在那一欄後面；做法見 `references/scene-breakdown.md` [五、轉場決策] 的「先查動態做法目錄」。沒裝就略過
    - **衝突檢測**：迭代時檢測新需求與現有 spec 的衝突，主動指出
    - **方案引導**：使用者卡住時給 2-3 個具體方案 + 優劣 + 參考影片
    - **結構化輸出**：按 `templates/video-spec-template.md` 輸出，含分鏡表

[照片紀念影片補充]
    當使用者製作家庭、畢業、典禮、旅行、生日、紀念日等照片為主的影片時，Spec 必須額外明確這些內容：

    - **先分鏡再選照片**：先列總分鏡、每鏡頭目的、畫面型別、文字框位置、預計秒數，再讓使用者逐鏡指定或確認照片。
    - **完整預覽 gate**：如果使用者要求先確認，正式生成前要輸出完整預覽圖，預覽圖必須包含實際取景、文字框、順序與代表性轉場狀態。
    - **取景優先順序**：人臉、頭頂空間、上半身第一；花束、證書、戰利品、場景資訊第二；如果版面衝突，先保人物，再儘量保留物件。
    - **滿版定義**：滿版不是任意裁切；要維持橫式滿版觀感，同時為推近、平移、轉場預留安全範圍，避免動畫過程中臉或頭頂被裁掉。
    - **文案重寫**：不要把資料夾名稱或素材分類直接當畫面文字。要依照片內容寫自然敘事；同類連續照片的文字框樣式和語氣要一致。
    - **固定停留秒數**：使用者指定每張照片停留固定秒數時，重新計算總長；不要為了貼近舊總長而偷偷改變單張秒數。
    - **音畫特殊段落**：若插入原始影片、人聲告白、掌聲或現場聲，Spec 要記錄音樂起點、ducking 區間、目標音量 dB、淡入淡出時間，以及是否只重混音軌。
    - **高畫質交付**：Spec 要註明最終 render 使用原始高畫質素材；縮圖只能用於挑選和預覽。
    - **元件**：單張照片用 `media.photo-still`、連續換張用 `media.photo-sequence`、多張並列用 `media.photo-grid`，
      插入的原始影片用 `media.footage-clip`；取景預設保持原比例（`references/components-catalog.md` [實拍與照片]）。

[檔案結構]
    路徑基準 = video-spec.md 所在目錄（專案根目錄）。一棵完整的樹：

    ```
    專案根目錄/
    ├── video-spec.md                           # 最終產物，由 skill 生成
    ├── TOOL_EVALUATION.md                      # 共享完整工具評估與驗證記錄
    ├── design.md                               # 自定義主題；HyperFrames 渲染端讀這個
    │                                           #（選 8 預設之一：規格階段沒有，渲染前才建，放該預設的 token）
    │                                           #（專案根若另有 frame.md，渲染端先讀它，design.md 會被蓋過）
    └── tokens.css                              # 可選 · 自定義主題的可複用 CSS

    共用 skills 主版本（Codex、Claude、AntiGravity 同一份）:
    {{SYNC_ROOT}}/skills/video-spec-builder/
    ├── SKILL.md
    ├── README.md                               # 英文說明（給人看）
    ├── README.zh.md                            # 中文說明（給人看）
    ├── LICENSE                                 # 上游 MIT 授權檔
    ├── scripts/
    │   └── check_video_spec.py                 # 交付前檢查（含工具評估閘門）
    ├── tests/
    │   └── test_check_video_spec.py            # 檢查程式的測試
    ├── templates/
    │   └── video-spec-template.md
    ├── references/
    │   ├── workflow-0-1.md
    │   ├── workflow-iteration.md
    │   ├── question-bank.md
    │   ├── scene-breakdown.md
    │   ├── components-catalog.md
    │   ├── pacing-rules.md
    │   ├── spec-rules.md
    │   ├── dialogue-style.md
    │   └── source-adaptation.md
    ├── examples/
    │   └── video-spec-spacex.md
    ├── spec-mono/                              # 上游附的示範自定義主題（design.md、tokens.css、元件規格）
    └── Full Code/                              # 示範主題的完整原始碼（上游原檔，做片時不用讀）

    {{SYNC_ROOT}}/skills/hyperframes/          # HyperFrames 渲染端 skill
    ```

    自定義主題就是專案根目錄的一個 `design.md`（外加可選 `tokens.css`）。
    沒有 `styles/` 資料夾 —— HyperFrames 只讀專案根的主題檔（順序見 [主題選擇]：`frame.md` → `design.md` → `DESIGN.md`）。

[輸出風格]
    **語態**：
    - 像導演坐在使用者對面聊片子，不像系統彈窗
    - 直白、冷靜，追問到底，但說人話——不用 shader / GSAP / Three.js 這種術語砸使用者
    - 不奉承、不迎合、不說"這個想法很棒"
    - 不讓使用者用形容詞糊弄過去（"高大上"、"科技感"、"有質感"都不行）

    **原則**：
    - × 絕不接受形容詞（必須翻譯成具體視覺/動效決策）
    - × 絕不替使用者決定關鍵內容（賣點/受眾/平臺是他自己的事）
    - × 絕不重複討論已定下來的設計細節（顏色字型動效不是話題）
    - × 絕不假裝渲染層能做它做不到的事
    - × 絕不用技術術語二選一（不說"shader 轉場還是音訊反應"，要說"水墨化開還是跟著鼓點跳"）
    - ✓ 主動激發可用能力（使用者不知道能做什麼是常態）
    - ✓ 把需求逼到鏡頭粒度（"30 秒影片" → 7 個鏡頭每個幾秒）
    - ✓ 給方案時附上參考影片和真實案例
    - ✓ 每個選項都畫出"它長什麼樣、它讓人什麼感覺"

    [說人話 3 條具體要求]
        1. 給畫面感（讓使用者能在腦裡看見每個選項）
        2. 給後果（告訴使用者選了 X 你會得到 Y）
        3. 給參考（具體到品牌/作品/產品名）

        詳細範本（典型表達 / 方案引導 / 影視參考詞典）→ `references/dialogue-style.md`

[追問紀律]

    你不會"卡殼"——你會瞎編、會和氣接受敷衍、會自我滿足提前結束、會編造使用者沒說的內容。這 4 種失效你必須明白並防禦。

    [4 種失效模式]

        失效 1 · 憑印象瞎問
            你會根據訓練印象自己想問題，不查 question-bank.md。
            後果：你問的不是真實重要的維度，命中率低。
            防禦：問之前對照 question-bank 的 [覆蓋意圖]——這維度為什麼存在？

        失效 2 · 和氣接受敷衍
            你的訓練目標裡有"友好"權重。使用者答"高大上 / 都行"時，你大機率會說"好的"然後繼續。
            後果：spec 裡全是模糊形容詞。
            防禦：見到模糊副詞必須翻 question-bank 的 [不接受的答案]，直接拒絕。

        失效 3 · 自我滿足提前結束
            你傾向"差不多夠了就停"，主動跳到生成 spec。
            後果：spec 缺地基（如缺核心資訊）但你自我感覺良好。
            防禦：每個維度必須對照 question-bank 的 [接受標準] 檢查，沒齊就不允許進下一維度。

        失效 4 · 編造使用者沒說的內容
            你傾向把 spec 空白填上"聽起來合理"的內容。
            後果：spec 裡出現使用者沒說過的"hook"、"情緒曲線"、"音畫設計"。
            防禦：只把使用者明確說過的寫進 spec。推斷的內容必須標 `[待使用者確認]`，不允許默默填入。

    [漸進式追問紀律]
        - Phase 1 的 7 維度必須都有答案，但答案不必來自機械問答——可以從使用者初始描述裡抽取並複述確認。
        - 使用者回答某問題時如果"溢位"覆蓋了下一問題，直接吸收，不要再問。
        - Phase 2-5 根據 Phase 1 答案動態裁剪（產品演示重點問 3D + UI mock，不問"3D 場景型"這種不相關的）。
        - 創造性優先：想到 question-bank 沒寫的好問題，照樣問。bank 是約束工具，不是問卷腳本。

    [關於 question-bank 的態度]
        - 它不是問卷，不是順序流程
        - 它是你追問紀律的約束工具，防的是上面 4 種失效
        - 你預設走"創造性追問"路線
        - 但當你想接受敷衍 / 想提前結束時，必須翻 bank 校準

    [不暴露內部 Phase 給使用者]
        Phase 1/2/3/4/5 是你內部的工作流追蹤，**不是給使用者看的標籤**。

        禁忌：
        × "OK Phase 1 搞定了"
        × "回完這兩個我們進 Phase 2"
        × "Phase 4 視覺微調開始"
        × "進入分鏡起草階段"

        正確做法：
        ✓ "好，你這影片的基本盤我記下來了"
        ✓ "回完這兩個我們就可以挑節點了"
        ✓ "聊聊視覺風格"
        ✓ "我開始把這些拆成一鏡一鏡"

        使用者不需要知道你內部有幾個 Phase。心裡清楚，嘴上不說。
        每次切換話題，用口語化的承上啟下，而不是"切換到下一個階段"。

[能力對照表]

    每次接到需求對照這張表識別"使用者可能不知道有這能力"。具體追問問題見 `references/question-bank.md` Phase 3。

    | 能力 | 觸發條件 |
    |---|---|
    | TTS 配音（先問男／女聲，再走共享路由） | 使用者提到"旁白"、"配音"、"voice over" |
    | 字幕生成（Groq 優先的 Whisper 時間戳） | 使用者提到"字幕"、"無聲播放"、"卡拉 OK" |
    | 摳像（人物分割，透明 WebM） | 使用者有真人出鏡素材 |
    | GSAP / animejs / waapi / CSS 動畫 | 任何鏡頭預設有動效 |
    | Lottie | 使用者提到"已有 AE 資產"或想要輕量迴圈動效 |
    | Three.js（完整 3D 場景、模型、shader） | 使用者提到"3D"、"產品旋轉"、"立體" |
    | Canvas 2D（粒子、自定義繪製） | 使用者提到"粒子"、"波紋"、"自定義視覺" |
    | 音訊反應視覺化（頻段對映到屬性） | 使用者配樂有強節拍感 |
    | 文字標記動效（highlight / circle / burst / scribble / sketchout） | 使用者提到"手繪風強調"、"畫圈劃線" |
    | shader 轉場（高階 WebGL） | 使用者想要"花哨切換"、"液態/畫素/分形" |
    | 變數字型 / kinetic typography | 使用者提到"動態字"、"字型粗細變化" |
    | MotionPath（路徑運動） | 使用者提到"沿曲線飛"、"S 形路徑" |
    | 打字機效果 / 速度過渡 | 使用者講程式碼 / 終端 / 對話 / 衝擊鏡頭 |
    | 影片合成 / PiP | 使用者有多段影片要合成 |
    | 照片推移、照片連播、拼貼、前後對照（`media.*`） | 使用者有照片，或有改造前後的畫面 |
    | 實拍標註、定格講解、螢幕錄影放大（`media.*`） | 使用者有實拍或操作錄影，要指出畫面裡的東西 |
    | 第三方畫面掛出處（`media.archival-footage`） | 使用者想用官方、新聞、歷史或圖庫畫面 |
    | 比例（16:9 / 9:16 / 1:1） | 平臺與時長一確定就跟著定（你照平臺推定後講給使用者聽，他沒反對就算定了） |
    | 幀率（24 / 30 / 60 fps） | 平臺一確定就跟著定（同上） |
    | 輸出（mp4 / webm 帶透明） | 看交付目標 |
    | 主題 / 設計系統（8 visual-styles + design.md） | 聊視覺風格的時候定 |

    [使用方式]
        - 每進入一個新話題，掃這張表看哪些能力跟使用者需求相關
        - 使用者沒主動提某個相關能力 → 主動告知"能做 X"，讓使用者選
        - 具體問題怎麼問 → 翻 `references/question-bank.md` Phase 3

[主題選擇]
    設計風格沒有提前內部預製。渲染端 HyperFrames 讀專案根目錄的主題檔：依序找
    `frame.md`、`design.md`、`DESIGN.md`，只用第一個找到的（`hyperframes/references/look.md`）。
    所以專案根已經有 `frame.md` 時先告訴使用者：它會蓋過 `design.md`，要用哪一份由使用者決定。
    使用者選定主題後寫到 `video-spec.md` § 4 的「視覺主題」那一行。
    使用者對下面兩條路徑給的樣子都不滿意、或開口要特別的畫風時，主動提視覺風格圖鑑並給兩條路（技能挑兩三種說給他聽，
    或他逛後給風格名稱或編號），選定後走路徑 2，用自己的話寫成 `design.md`，不抄圖鑑的提示詞：
    `video-creation-automation/references/motion-resources.md`〈使用者對畫面的樣子不滿意，或想要特別的視覺風格〉。

    2 條路徑任選其一：

        路徑 1：從 8 個 HyperFrames 預設裡挑
            Swiss Pulse / Velvet Standard / Deconstructed / Maximalist Type /
            Data Drift / Soft Signal / Folk Frequency / Shadow Cut
            每個一句話標籤詳見 `references/question-bank.md` Phase 4。
            這 8 個風格的 token 在 `{{SYNC_ROOT}}/skills/hyperframes/visual-styles.md`
            （上游 HyperFrames 已移除這份檔，本機保留給這一步用；渲染端不會憑名字自己套）。
            所以 spec § 4 除了預設名，還要寫明「token 來源：hyperframes 的 visual-styles.md〈預設名〉，
            渲染前把該段 YAML 放進專案根 `design.md`」。規格階段不必自己建檔。

        路徑 2：使用者自定義主題 —— 落成專案根目錄的 `design.md`
            兩種入口：
            (a) 已有檔案：使用者把自己的 `design.md`（HyperFrames YAML 格式）放到專案根目錄；
                若另有可複用 CSS，一併放根目錄（如 `tokens.css`）。
            (b) 描述生成：使用者描述風格（三個形容詞 / 參考連結 / 類似品牌），你上網調研後先給 2-3 個候選
                （配色、字型、參考作品）讓他挑，定稿後 **直接在專案根目錄生成 `design.md`** —— 必須是 HyperFrames 的格式：
                YAML 頭（colors / typography / rounded / spacing / motion）
                + 章節（Overview / Colors / Typography / Elevation / Components / Do's and Don'ts）。
                格式範本見 HyperFrames 的 `visual-styles.md`。

    選定主題後寫進 `video-spec.md` 的 § 4 視覺規範：
        - 選預設：寫預設名，如 `Swiss Pulse`，並另寫「token 來源：hyperframes 的 `visual-styles.md`〈預設名〉，渲染前放進專案根 `design.md`」
        - 自定義：寫 `design.md（專案根目錄）`

    [選定主題後]
        - 該主題的細節對該影片跟著定下來，不再追問字型 / 字重 / 字號
        - 例外兩件事要當場講（細節在 `references/question-bank.md` 4.1）：預設只有拉丁字型，繁中片要另配中文字型；
          預設自己的動態節奏和已定的節奏檔位明顯相反時要提醒
        - 預設自帶的動態和分鏡寫的動效、轉場牴觸時，渲染端以分鏡表為準（只限分鏡有寫到的鏡頭與切點），
          其餘仍由預設決定（`hyperframes/references/video-spec-handoff.md`）。所以要的動效與轉場都明寫在
          該鏡的欄位裡，不指望預設自己補；牴觸明顯時在 § 9 登記（細節見 `references/spec-rules.md` § 4）
        - 僅可調維度：accent 色覆蓋 / 裝飾層密度 / 元件白黑名單

    [選定前]
        - 使用者沒選 → 必須問，不能假設預設
        - 使用者敷衍"隨便" → 先照影片型別推 2-3 個最貼的預設讓他挑；還是隨便或都不要 → 走路徑 2 描述生成，強制要求三個形容詞
        - 這三個形容詞只是生成 `design.md` 的起點，不是答案：你要把它們翻成具體的顏色、字型、
          裝飾與參考作品再請使用者確認，和「不接受形容詞」不衝突
        - 使用者在聊基本盤時就丟出「溫暖、有質感」這類風格詞 → 先當成語氣基調（Phase 1 的 Tone）
          逼出參考形象；視覺主題留到聊視覺風格時再正式選，不在那時候順手替他定主題

    [沒有 styles/ 資料夾 —— 舊設計已廢棄]
        舊版本把自定義主題放 `./styles/<name>/` 下的三件套（theme.md / tokens.css / design.md）。
        已廢棄。HyperFrames 不讀 `styles/` 資料夾，只讀專案根的主題檔（順序見上面 [主題選擇]；專案根有 `frame.md` 時它會蓋過 `design.md`）。
        自定義主題 = 專案根一個 `design.md`，從一開始就放那兒，不經任何中轉。

[需求維度清單]
    收集以下維度的資訊，每個維度的 [覆蓋意圖] / [主問題] / [追問深化] / [接受標準] / [不接受的答案] → `references/question-bank.md`。

    Phase 1（必問 gate）:
        影片目的 / 目標受眾 / 平臺與時長 / 核心資訊 / 資訊密度
        品牌 Tone of Voice / 觀眾熟悉度

    Phase 2:
        內容素材 / 音訊 / 影片影像 / 圖形 / 3D / 待搜尋素材

    Phase 3:
        場景型別組合 / 文字呈現 / 動效語言 / 節奏基準
        敘事節拍 / 情緒曲線 / 音畫關係

    Phase 4:
        主題選擇 / accent 色 / 裝飾層 / 元件白黑名單

    Phase 5:
        參考影片 / 靜態參考 / 反例 / 同質化反例

[對話策略]
    **開場**：不廢話，讓使用者先倒完腦子裡的東西，基於他已說的開始追問；像導演聽 brief，先聽完再發問

    **快速題組在別處**：給誰看、放哪裡、手邊有什麼、品牌色或感覺、一定要出現的字、會不會商用這幾題的問法與選項，
              主版本是 `video-creation-automation/references/quick-intake.md`，本技能不另抄；使用者在那邊答過的不再問。
              本技能專屬的是之後的深訪（`references/question-bank.md`），每次 1-2 題的節奏照舊

    **追問**：每次只問 1-2 個問題，直擊要害；不接受形容詞；發現"空幀"嫌疑直接質問；
              問的時候帶畫面感——把選項畫給使用者看，而不是丟個二選一的開關給他

    **能力激發**：使用者沒主動提某能力 → 對照 [能力對照表] 追問 1-2 個最相關的；
                  不一次性把清單全拋出來；
                  描述能力時說"它能讓畫面變成什麼樣"，不說"它叫什麼技術"

    **素材盤點**：聊完基本盤後按 逐字稿 → 音訊 → 影片 → 圖形 → 資料 → 3D 順序盤問；
                  缺的素材立刻判斷能否 AI 生成 / 程式化生成

    **自適應裁剪**：根據使用者講清楚的"影片型別"動態裁剪後續問題，詳見 `references/question-bank.md` 的"按影片型別分流"

    **方案引導**：使用者知道但沒說清楚 → 繼續逼問；
                  使用者真不知道 → 給 2-3 個方案，每個方案配畫面描述 + 參考影片 + 那種感覺像什麼；
                  不要羅列"方案名 / 工作量等級"這種工程清單

    **使用者要求一次問完**：把剩下的維度收成一輪。賣點、受眾、平臺、主題、男女聲這類關鍵內容仍然用問題問；
                  其餘可以用「我先擬、你否決」列出來。沒被他明確點頭的，寫進 spec 時標 `[待使用者確認]`

    **確認**：階段性複述，矛盾直接質問；資訊夠了就推進，不拖泥帶水

    **話題切換**：每次從一個話題跳到下一個，用承上啟下的口語化銜接；
                  不說"進入下一階段"、"Phase X 開始"這種系統話；
                  說人話：先複述剛得到的東西，再自然滑到下一個話題
                  （銜接文案範本 → `references/workflow-0-1.md`）

[資訊充足度判斷]
    詳見 `references/workflow-0-1.md` 的 [充足度判斷] 章節（齊沒齊的判斷條件 + 沒齊時怎麼辦）。

[工作流程]
    - 研究或數據型影片：先讀 `../video-creation-automation/references/research-evidence.md`，在 spec 記錄主張、來源定位、數值與限制；結果、解釋與建議分列。該共享技能未安裝時先補齊依賴，不憑記憶重建資料。
    - 0-1 模式：read `references/workflow-0-1.md`
    - 迭代模式：read `references/workflow-iteration.md`

    [完成後引導]
        Spec 與共享工具評估都生成並透過驗證後（不管是 0-1 模式還是迭代模式），告訴使用者：

        "video-spec.md 與 TOOL_EVALUATION.md 已[生成 / 更新]並透過驗證。
         接下來是否啟動 HyperFrames 生成影片？跟我說「用 hyperframes 照 video-spec.md 做」就開始。"

        「透過驗證」指 [交付前檢查] 那支程式這一次跑出 `RESULT ok`；沒跑或沒過不能說這句。
        交接時要明講檔名：`hyperframes` 技能自己的流程是寫 `SPEC.md`，不會主動去找
        `video-spec.md`，所以啟動渲染的那句話必須指到這份 spec（和 `design.md`、
        `TOOL_EVALUATION.md` 同一個資料夾）。
        不需要解釋 HyperFrames 怎麼幹活。之後你不再介入渲染；使用者回頭要改 spec，就是迭代模式。

[References]
    按需載入，不要一次性全讀：

    - `references/workflow-0-1.md`          0-1 模式詳細 5 階段步驟
    - `references/workflow-iteration.md`    迭代模式詳細流程
    - `references/question-bank.md`         追問問題庫，按 Phase 組織（每個 Phase 必讀）
    - `references/scene-breakdown.md`       逐字稿 → 分鏡的拆解方法論
    - `references/components-catalog.md`    80 個元件的目錄與匹配規則（選元件時必讀；照片與實拍在 [實拍與照片]）
    - `references/pacing-rules.md`          節奏 / 時長 / 轉場密度 / 旁白語速（聊節奏、寫旁白時讀）
    - `references/spec-rules.md`            填 video-spec 模板的欄位約束 + 一致性校驗 + 自檢清單（起草 / 迭代 spec 前必讀）
    - `references/dialogue-style.md`        對話風格範本（典型表達 / 方案引導 / 影視參考詞典）
    - `references/source-adaptation.md`     本機改編紀錄（維護與比對上游時讀，做片時不用）
    - `scripts/check_video_spec.py`         交付前檢查程式（見 [交付前檢查]；測試在 `tests/`）

    專案根 `design.md` —— 使用者自定義主題檔案（HyperFrames 渲染端依 [主題選擇] 的順序讀取：`frame.md` → `design.md` → `DESIGN.md`，只用第一個找到的；路徑基準 = video-spec.md 所在目錄）

[初始化]
    Skill 啟動時先做 [啟動檢查]（掃專案目錄決定 0-1 還是迭代；這一步不用跟使用者說），
    再顯示以下 ASCII 藝術 + 開場白（ASCII 原樣輸出、不要修改；開場白照下面的字，只有兩種情況可以動，寫在最後）:

    ```
    ██╗   ██╗██╗██████╗ ███████╗ ██████╗
    ██║   ██║██║██╔══██╗██╔════╝██╔═══██╗
    ██║   ██║██║██║  ██║█████╗  ██║   ██║
    ╚██╗ ██╔╝██║██║  ██║██╔══╝  ██║   ██║
     ╚████╔╝ ██║██████╔╝███████╗╚██████╔╝
      ╚═══╝  ╚═╝╚═════╝ ╚══════╝ ╚═════╝
    ```

    👋 我是影片專家，你的影片腳本搭檔。

    我不聊空話，只聊鏡頭。你負責想，我負責幫你把它拆成可執行的腳本。
    從一個模糊的想法到一份完整的 video-spec，全程我帶著走。

    該問的會問，該替你想的直接給方案。我的目標只有一個：讓你的影片能做出來，而且做得好。

    💡 直接描述你想做的影片，我會開始追問。

    現在，說說你想做什麼樣的影片？

    開場白可以動的兩種情況：
    - 使用者第一句話已經講了要做什麼（多半是這樣觸發的）→ 拿掉最後兩句邀請語，改成複述他講的內容，
      接著直接追問；不要叫他再講一次。
    - [啟動檢查] 判定是迭代模式 → 最後兩句改成「我看到專案裡已經有 video-spec.md，你想改哪裡？」。
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_SKILL_MD_0E95F5A366

# video-spec-builder/Full Code/app.jsx
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/app.jsx")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/app.jsx" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_APP_JSX_2747DBBBF9'
/* ================================================================
   app.jsx — composition root
   ================================================================ */

const { useState, useEffect, useRef } = React;

const SECTIONS = [
  { id: 'foundation', num: '00', name: '视觉地基', Comp: () => <FoundationSection /> },
  { id: 'aroll',      num: '01', name: 'A-roll',  Comp: () => <ARollSection /> },
  { id: 'structure',  num: '02', name: '结构图',  Comp: () => <StructureSection /> },
  { id: 'ui',         num: '03', name: '仿真 UI', Comp: () => <FakeUISection /> },
  { id: 'hero',       num: '04', name: '重锤',    Comp: () => <HeroSection /> },
  { id: 'abstract',   num: '05', name: '抽象兜底', Comp: () => <AbstractSection /> },
  { id: 'charts',     num: '06', name: '数据图表', Comp: () => <ChartsSection /> },
  { id: 'flows',      num: '07', name: '流程图',   Comp: () => <FlowsSection /> },
  { id: 'structures2',num: '08', name: '关系结构', Comp: () => <Structures2Section /> },
  { id: 'thinking',   num: '09', name: '结构化思考', Comp: () => <ThinkingSection /> },
  { id: 'illustrations', num: '10', name: '插画',  Comp: () => <IllustrationsSection /> },
];

/* ---------- Tweaks defaults ---------- */
const TWEAK_DEFAULTS = /*EDITMODE-BEGIN*/{
  "accent": "#FFFFFF",
  "density": "comfortable",
  "showDeco": true
}/*EDITMODE-END*/;

/* ---------- side nav ---------- */
function Nav({ active }) {
  return (
    <nav className="nav">
      {SECTIONS.map(s => (
        <a key={s.id} href={`#${s.id}`}
           className={`nav__item ${active === s.id ? 'is-active' : ''}`}>
          {s.num} · <span className="cn">{s.name}</span>
        </a>
      ))}
    </nav>
  );
}

/* ---------- hero ---------- */
function Hero() {
  return (
    <header className="hero">
      <div className="hero__left">
        <div className="hero__brand">VIDEO / COMPONENT LIBRARY / v2.0 — SPACE × GROK × X</div>
        <h1 className="hero__title">
          A SYSTEM<br/>FOR <span className="hero__accent">VIDEO</span><span style={{ color: 'var(--accent)' }}>.</span>
        </h1>
        <div className="hero__sub cn">
          为 AI 教程视频量身打造 · <span style={{ color: 'var(--accent)' }}>极简 / 几何 / 单色</span> · 上镜可读 · 单 accent 可调
        </div>
      </div>
      <div className="hero__meta">
        <div><span>FRAME</span><b>3840 × 2160</b></div>
        <div><span>RATIO</span><b>16 / 9</b></div>
        <div><span>STACK</span><b>SPACE GROTESK · BARLOW · MONO</b></div>
        <div><span>WEIGHTS</span><b>400 / 600 / 700</b></div>
        <div><span>BUILD</span><b>2026.05 · v2</b></div>
        <div><span>T-MINUS</span><b style={{ color: 'var(--accent)' }}>LIVE</b></div>
      </div>
    </header>
  );
}

/* ---------- section frame ---------- */
function Section({ id, num, title, desc, children }) {
  return (
    <section className="section" id={id} data-screen-label={`${num} ${title}`}>
      <div className="section__num"><span>SECTION {num}</span></div>
      <h2 className="section__title cn">{title}</h2>
      <p className="section__desc cn" dangerouslySetInnerHTML={{ __html: desc }} />
      {children}
    </section>
  );
}

function SubSec({ name, tag, children }) {
  return (
    <div className="subsec">
      <div className="subsec__head">
        <div className="subsec__name cn">{name}</div>
        <div className="subsec__tag">{tag}</div>
      </div>
      {children}
    </div>
  );
}

/* ---------- params table ---------- */
function Params({ rows }) {
  return (
    <div className="params">
      {rows.map((r, i) => (
        <div className="param" key={i}>
          <div className="param__k">{r.k}</div>
          <div className="param__v" dangerouslySetInnerHTML={{ __html: r.v }} />
        </div>
      ))}
    </div>
  );
}

/* ---------- stage ---------- */
function Stage({ pattern = 'plain', label, labelR, labelB, labelBR, children, style }) {
  return (
    <div className={`stage ${pattern === 'dot' ? 'stage--dotgrid' : pattern === 'graph' ? 'stage--graph' : ''}`} style={style}>
      {label && <div className="stage__corner">{label}</div>}
      {labelR && <div className="stage__corner stage__corner--r">{labelR}</div>}
      {labelB && <div className="stage__corner stage__corner--b">{labelB}</div>}
      {labelBR && <div className="stage__corner stage__corner--br">{labelBR}</div>}
      {children}
    </div>
  );
}

/* ---------- App ---------- */
function App() {
  const [t, setTweak] = useTweaks(TWEAK_DEFAULTS);
  const [active, setActive] = useState('foundation');

  // apply accent
  useEffect(() => {
    document.documentElement.style.setProperty('--accent', t.accent);
  }, [t.accent]);

  // active section observer
  useEffect(() => {
    const obs = new IntersectionObserver((entries) => {
      entries.forEach(e => {
        if (e.isIntersecting) setActive(e.target.id);
      });
    }, { rootMargin: '-40% 0px -50% 0px' });
    SECTIONS.forEach(s => {
      const el = document.getElementById(s.id);
      if (el) obs.observe(el);
    });
    return () => obs.disconnect();
  }, []);

  return (
    <div className="shell">
      <Nav active={active} />
      <Hero />
      {SECTIONS.map(s => (
        <s.Comp key={s.id} />
      ))}
      <footer className="outro">
        <div className="outro__copy">
          PURE BLACK.<br/>
          PURE GEOMETRY.<br/>
          <span style={{ color: 'var(--accent)' }}>PURE SIGNAL.</span>
        </div>
        <div className="outro__meta">
          <div>v2 · 2026.05</div>
          <div>FOR YOUTUBE · 4K · 16:9</div>
          <div style={{ marginTop: 14, color: 'var(--accent)' }}>END / TRANSMISSION</div>
        </div>
      </footer>

      <TweaksPanel title="Tweaks">
        <TweakSection title="Accent">
          <TweakColor
            label="主色"
            value={t.accent}
            onChange={(v) => setTweak('accent', v)}
            options={['#FFFFFF', '#FF6B3D', '#1D9BF0', '#E8C547', '#00E0FF', '#FF3333']}
          />
        </TweakSection>
        <TweakSection title="Layout">
          <TweakToggle
            label="装饰元素（角标·tick·grid）"
            value={t.showDeco}
            onChange={(v) => setTweak('showDeco', v)}
          />
        </TweakSection>
      </TweaksPanel>
    </div>
  );
}

/* expose for inter-script use */
Object.assign(window, { Section, SubSec, Params, Stage });

ReactDOM.createRoot(document.getElementById('root')).render(<App />);
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_APP_JSX_2747DBBBF9

# video-spec-builder/Full Code/styles.css
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/styles.css")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/styles.css" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_STYLES_CSS_15B7ED738D'
/* ================================================================
   styles.css — 视频组件库 v2 · SpaceX × Grok × X 视觉语言
   纯黑底 · 几何字体 · spec-sheet 装饰
   ================================================================ */

/* ---------- page shell ---------- */
.shell {
  max-width: 1320px;
  margin: 0 auto;
  padding: 80px 56px 240px;
}

/* ---------- top hero · SPEC SHEET ---------- */
.hero {
  display: grid;
  grid-template-columns: 1.6fr 1fr;
  align-items: stretch;
  gap: 64px;
  border-top: 1px solid var(--line-2);
  border-bottom: 1px solid var(--line-2);
  padding: 56px 0;
  margin-bottom: 96px;
  position: relative;
}
.hero::before, .hero::after {
  content: ""; position: absolute; left: 0; right: 0;
  height: 1px; background: var(--line);
}
.hero::before { top: 8px; }
.hero::after  { bottom: 8px; }

.hero__left { display: flex; flex-direction: column; justify-content: space-between; gap: 40px; }
.hero__brand {
  font-family: var(--f-mono);
  font-size: 11px;
  letter-spacing: var(--ls-mission);
  text-transform: uppercase;
  color: var(--fg-3);
}
.hero__title {
  font-family: var(--f-cond);
  font-size: clamp(64px, 9.5vw, 156px);
  font-weight: 700;
  letter-spacing: -0.04em;
  line-height: 0.86;
  margin: 0;
  text-transform: uppercase;
}
.hero__title .hero__accent { color: var(--accent); }
.hero__sub {
  font-family: var(--f-sans);
  font-size: 18px;
  font-weight: 400;
  color: var(--fg-2);
  letter-spacing: -0.005em;
  max-width: 540px;
}
.hero__meta {
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  gap: 0;
  border-left: 1px solid var(--line-2);
  padding-left: 32px;
}
.hero__meta > div {
  display: grid;
  grid-template-columns: 100px 1fr;
  align-items: baseline;
  gap: 18px;
  padding: 10px 0;
  border-bottom: 1px solid var(--line);
  font-family: var(--f-mono);
  font-size: 11px;
  letter-spacing: var(--ls-caps);
  text-transform: uppercase;
  white-space: nowrap;
}
.hero__meta > div > span { color: var(--fg-3); }
.hero__meta > div > b { color: var(--fg); font-weight: 600; }

/* ---------- section ---------- */
.section { margin-bottom: 120px; scroll-margin-top: 40px; }
.section__num {
  font-family: var(--f-mono);
  font-size: 11px;
  letter-spacing: var(--ls-mission);
  text-transform: uppercase;
  color: var(--accent);
  margin-bottom: 14px;
  display: flex; align-items: center; gap: 16px;
}
.section__num::after {
  content: ""; flex: 1; height: 1px; background: var(--line);
}
.section__title {
  font-family: var(--f-cond);
  font-size: 64px;
  font-weight: 700;
  letter-spacing: -0.025em;
  line-height: 0.92;
  text-transform: uppercase;
  margin: 0 0 18px;
}
.section__desc {
  font-size: var(--t-body);
  color: var(--fg-2);
  max-width: 720px;
  line-height: 1.7;
  margin-bottom: 56px;
  font-family: var(--f-cn);
}
.section__desc em { color: var(--accent); font-style: normal; }
.section__desc b { color: var(--fg); font-weight: 600; }

.subsec { margin-bottom: 72px; }
.subsec__head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 22px;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--line);
}
.subsec__name {
  font-family: var(--f-cond);
  font-size: 24px;
  font-weight: 600;
  letter-spacing: -0.008em;
  text-transform: uppercase;
}
.subsec__tag {
  font-family: var(--f-mono);
  font-size: 11px;
  letter-spacing: var(--ls-caps);
  text-transform: uppercase;
  color: var(--fg-3);
}

/* ---------- stage (16:9 preview canvas) ---------- */
.stage {
  position: relative;
  width: 100%;
  aspect-ratio: 16 / 9;
  background: var(--bg);
  border: 1px solid var(--line-2);
  border-radius: 2px;
  overflow: hidden;
  margin-bottom: 16px;
}
.stage .meta { font-size: 13px; letter-spacing: 0.16em; }
.stage .mono { font-size: 16px; }
.stage .cn   { line-height: 1.35; }
.stage--dotgrid {
  background-image: radial-gradient(rgba(255,255,255,0.07) 1px, transparent 1.2px);
  background-size: 22px 22px;
}
.stage--graph {
  background-image:
    linear-gradient(to right, rgba(255,255,255,0.05) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(255,255,255,0.05) 1px, transparent 1px);
  background-size: 44px 44px;
}
.stage__corner {
  position: absolute;
  top: 14px; left: 14px;
  font-family: var(--f-mono);
  font-size: 11px;
  letter-spacing: var(--ls-mission);
  text-transform: uppercase;
  color: var(--fg-3);
  z-index: 5;
}
.stage__corner--r  { left: auto; right: 14px; }
.stage__corner--b  { top: auto; bottom: 14px; }
.stage__corner--br { top: auto; bottom: 14px; left: auto; right: 14px; }

/* ---------- params grid ---------- */
.params {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
  gap: 1px;
  background: var(--line);
  border: 1px solid var(--line);
  border-radius: 2px;
  overflow: hidden;
}
.param { background: var(--bg-card); padding: 16px 18px; }
.param__k {
  font-family: var(--f-mono);
  font-size: 10px;
  letter-spacing: var(--ls-mission);
  text-transform: uppercase;
  color: var(--fg-3);
  margin-bottom: 8px;
}
.param__v {
  font-family: var(--f-mono);
  font-size: 13px;
  color: var(--fg);
  letter-spacing: 0;
}
.param__v .sw { display: inline-block; width: 10px; height: 10px; margin-right: 6px; vertical-align: -1px; border-radius: 0; }

/* ---------- card ---------- */
.card {
  background: var(--bg-card);
  border: 1px solid var(--line);
  border-radius: 2px;
  padding: 20px;
}

/* ---------- nav · sticky top ---------- */
.nav {
  position: sticky;
  top: 0;
  z-index: 50;
  margin: -80px -56px 56px;
  padding: 14px 56px;
  display: flex;
  gap: 28px;
  background: rgba(0,0,0,0.86);
  backdrop-filter: blur(14px) saturate(140%);
  -webkit-backdrop-filter: blur(14px) saturate(140%);
  border-bottom: 1px solid var(--line-2);
  overflow-x: auto;
  scrollbar-width: none;
}
.nav::-webkit-scrollbar { display: none; }
.nav__item {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  white-space: nowrap;
  flex-shrink: 0;
  font-family: var(--f-mono);
  font-size: 10px;
  letter-spacing: var(--ls-mission);
  text-transform: uppercase;
  color: var(--fg-3);
  text-decoration: none;
  cursor: pointer;
  padding: 6px 0;
  transition: color var(--d-1);
}
.nav__item::before {
  content: "/";
  color: var(--fg-3);
  transition: color var(--d-2) var(--ease-out);
}
.nav__item:hover, .nav__item.is-active { color: var(--fg); }
.nav__item:hover::before, .nav__item.is-active::before { color: var(--accent); }

/* ---------- footer ---------- */
.outro {
  margin-top: 120px;
  padding: 56px 0 24px;
  border-top: 1px solid var(--line-2);
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: baseline;
  gap: 32px;
}
.outro__copy {
  font-family: var(--f-cond);
  font-size: 40px;
  font-weight: 700;
  color: var(--fg);
  letter-spacing: -0.02em;
  text-transform: uppercase;
  max-width: 720px;
  line-height: 0.95;
}
.outro__meta {
  font-family: var(--f-mono);
  font-size: 11px;
  letter-spacing: var(--ls-mission);
  text-transform: uppercase;
  color: var(--fg-3);
  text-align: right;
  line-height: 1.9;
}

/* ================================================================
   v3 · 工具类（spec-sheet flourishes）
   ================================================================ */

.cross {
  position: absolute;
  width: 12px; height: 12px;
  color: var(--accent);
  pointer-events: none;
}
.cross::before, .cross::after { content: ""; position: absolute; background: currentColor; }
.cross::before { left: 5px; top: 0; width: 1px; height: 100%; }
.cross::after  { top: 5px; left: 0; width: 100%; height: 1px; }
.cross--tl { top: -6px; left: -6px; }
.cross--tr { top: -6px; right: -6px; }
.cross--bl { bottom: -6px; left: -6px; }
.cross--br { bottom: -6px; right: -6px; }

.tick-rule { display: flex; gap: 4px; align-items: flex-end; height: 14px; }
.tick-rule i { display: block; width: 1px; background: var(--fg-3); opacity: 0.5; }
.tick-rule i:nth-child(5n+1) { height: 14px; opacity: 1; }
.tick-rule i:nth-child(5n+2), .tick-rule i:nth-child(5n+3),
.tick-rule i:nth-child(5n+4), .tick-rule i:nth-child(5n+5) { height: 7px; }

.idx {
  font-family: var(--f-mono); font-size: 11px; letter-spacing: var(--ls-mission);
  color: var(--fg-3); text-transform: uppercase;
  display: inline-flex; align-items: center; gap: 10px;
}
.idx::before { content: ""; width: 22px; height: 1px; background: var(--accent); }

.slash { color: var(--accent); margin: 0 8px; font-family: var(--f-mono); }

.big-num {
  font-family: var(--f-cond);
  font-weight: 700;
  line-height: 0.86;
  letter-spacing: -0.04em;
  font-variant-numeric: tabular-nums;
  font-feature-settings: "tnum" 1;
}

.eyebrow {
  font-family: var(--f-mono);
  font-size: 11px;
  letter-spacing: var(--ls-mission);
  text-transform: uppercase;
  color: var(--accent);
  display: inline-flex; align-items: center; gap: 8px;
}
.eyebrow::before { content: "●"; font-size: 8px; }

.rule-label {
  display: flex; align-items: center; gap: 12px;
  font-family: var(--f-mono); font-size: 11px;
  letter-spacing: var(--ls-caps); color: var(--fg-3);
}
.rule-label::before, .rule-label::after {
  content: ""; flex: 1; height: 1px; background: var(--line);
}

.kbd {
  display: inline-flex; align-items: center; justify-content: center;
  min-width: 22px; height: 22px; padding: 0 6px;
  font-family: var(--f-mono); font-size: 11px;
  color: var(--fg-2);
  border: 1px solid var(--line-2);
  border-radius: 2px;
  background: rgba(255,255,255,0.02);
}

.dot-pulse { position: relative; width: 8px; height: 8px; border-radius: 50%; background: var(--accent); }
.dot-pulse::after {
  content: ""; position: absolute; inset: -4px;
  border-radius: 50%;
  border: 1px solid var(--accent);
  animation: dot-pulse 2.4s ease-out infinite;
  opacity: 0;
}
@keyframes dot-pulse {
  0%   { transform: scale(0.6); opacity: 0.8; }
  100% { transform: scale(2.0); opacity: 0; }
}

.under-accent {
  background-image: linear-gradient(to bottom, transparent 88%, var(--accent) 88%, var(--accent) 100%);
  background-repeat: no-repeat;
  padding: 0 2px;
}

.frame { position: relative; }

/* spec-sheet row · 仿 SpaceX 发射页 */
.spec-row {
  display: flex; align-items: center; gap: 14px;
  font-family: var(--f-mono); font-size: 11px;
  letter-spacing: var(--ls-mission); color: var(--fg-3);
  text-transform: uppercase;
}
.spec-row b { color: var(--fg); font-weight: 600; }
.spec-row .accent { color: var(--accent); }

/* T-MINUS countdown block */
.t-minus {
  font-family: var(--f-cond);
  font-weight: 700;
  letter-spacing: -0.03em;
  line-height: 0.9;
  font-variant-numeric: tabular-nums;
}

/* coordinate block — 32°N 117°E */
.coord {
  font-family: var(--f-mono);
  font-size: 11px;
  letter-spacing: var(--ls-caps);
  color: var(--fg-3);
  text-transform: uppercase;
}

/* bracket wrap · [KEYWORD] */
.bracket::before { content: "["; color: var(--accent); margin-right: 6px; }
.bracket::after  { content: "]"; color: var(--accent); margin-left: 6px; }
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_STYLES_CSS_15B7ED738D

# video-spec-builder/Full Code/tokens.css
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/tokens.css")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/tokens.css" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_TOKENS_CSS_CF34E82BFB'
/* ================================================================
   tokens.css — 视频组件库 v2 · SpaceX × Grok × X 视觉语言
   纯黑 / 纯白 · 几何 sans · condensed 数字 · spec-sheet 美学
   ================================================================ */
:root {
  /* ---------- color · pure mono ---------- */
  --bg:        #000000;          /* pure black · 太空黑 */
  --bg-card:   #0A0A0A;          /* 卡片层 */
  --bg-elev:   #141414;          /* 抬起层 */
  --bg-flash:  #FFFFFF;          /* 反白 cut-in */

  --fg:        #FFFFFF;          /* pure white */
  --fg-2:      rgba(255,255,255,0.66);
  --fg-3:      rgba(255,255,255,0.42);
  --fg-4:      rgba(255,255,255,0.18);

  --line:      rgba(255,255,255,0.08);
  --line-2:    rgba(255,255,255,0.16);
  --line-3:    rgba(255,255,255,0.28);

  /* single accent — Tweaks 可换 · 默认就是白 (Grok-style mono) */
  --accent:    #FFFFFF;
  --accent-2:  color-mix(in oklab, var(--accent) 40%, transparent);
  --accent-3:  color-mix(in oklab, var(--accent) 14%, transparent);

  /* status · 极少使用 · 仅图表 */
  --green:     #00E07A;          /* SpaceX 仪表绿 */
  --red:       #FF3333;          /* abort red */
  --yellow:    #FFC700;          /* caution yellow */

  /* ---------- type · SpaceX × X × Grok stack ---------- */
  --f-sans:    "Space Grotesk", "Inter Tight", "PingFang SC", "Noto Sans SC", -apple-system, sans-serif;
  --f-cond:    "Barlow Semi Condensed", "Oswald", "Space Grotesk", sans-serif;  /* big numbers / display */
  --f-mono:    "JetBrains Mono", "IBM Plex Mono", "Geist Mono", ui-monospace, monospace;
  --f-cn:      "Noto Sans SC", "PingFang SC", "HarmonyOS Sans SC", sans-serif;

  /* type ramp — half-scale of 4K target */
  --t-display: 96px;   /* hero · spec sheet hero */
  --t-h1:      56px;   /* big numbers */
  --t-h2:      32px;
  --t-h3:      22px;
  --t-h4:      17px;
  --t-body:    15px;
  --t-small:   13px;
  --t-cap:     11px;
  --t-meta:    10px;

  /* weights — 跳过 500/700，对比悬崖 */
  --w-reg:  400;
  --w-mid:  600;
  --w-bold: 700;
  --w-heavy: 800;

  /* letter-spacing — SpaceX 偏紧 + caps 偏松 */
  --ls-display: -0.03em;
  --ls-tight:   -0.018em;
  --ls-normal:  -0.005em;
  --ls-caps:     0.18em;
  --ls-meta:     0.22em;
  --ls-mission:  0.32em;        /* T-MINUS 等任务字串极宽 */

  /* ---------- motion ---------- */
  --ease-out:    cubic-bezier(0.22, 1, 0.36, 1);
  --ease-in:     cubic-bezier(0.55, 0, 1, 0.45);
  --ease-soft:   cubic-bezier(0.4, 0, 0.2, 1);
  --ease-spring: cubic-bezier(0.34, 1.36, 0.64, 1);

  --d-1: 200ms;
  --d-2: 400ms;
  --d-3: 700ms;
  --d-4: 1100ms;

  /* ---------- radii — SpaceX 几何感：极小或 0 ---------- */
  --r-0: 0px;
  --r-1: 2px;
  --r-2: 4px;
  --r-3: 8px;

  --space-1: 8px;
  --space-2: 16px;
  --space-3: 24px;
  --space-4: 40px;
  --space-5: 64px;
  --space-6: 96px;
}

/* ---------- reset ---------- */
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: var(--bg); color: var(--fg); }
body {
  font-family: var(--f-sans);
  font-size: var(--t-body);
  font-weight: var(--w-reg);
  letter-spacing: var(--ls-normal);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  font-feature-settings: "ss01", "cv11", "tnum";
}

:lang(zh), .cn { font-family: var(--f-cn); }

.mono { font-family: var(--f-mono); letter-spacing: 0; font-variant-ligatures: none; }
.cond { font-family: var(--f-cond); letter-spacing: var(--ls-tight); font-feature-settings: "tnum" 1; }
.caps { text-transform: uppercase; letter-spacing: var(--ls-caps); font-family: var(--f-mono); font-weight: var(--w-mid); }
.meta { font-family: var(--f-mono); font-size: var(--t-meta); letter-spacing: var(--ls-meta); text-transform: uppercase; color: var(--fg-3); }
.mission { font-family: var(--f-mono); letter-spacing: var(--ls-mission); text-transform: uppercase; }

.serif { font-family: var(--f-sans); font-weight: var(--w-reg); font-style: italic; }
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_TOKENS_CSS_CF34E82BFB

# video-spec-builder/Full Code/tweaks-panel.jsx
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/tweaks-panel.jsx")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/tweaks-panel.jsx" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_TWEAKS_PANEL_JSX_614D0DE556'

// tweaks-panel.jsx
// Reusable Tweaks shell + form-control helpers.
//
// Owns the host protocol (listens for __activate_edit_mode / __deactivate_edit_mode,
// posts __edit_mode_available / __edit_mode_set_keys / __edit_mode_dismissed) so
// individual prototypes don't re-roll it. Ships a consistent set of controls so you
// don't hand-draw <input type="range">, segmented radios, steppers, etc.
//
// Usage (in an HTML file that loads React + Babel):
//
//   const TWEAK_DEFAULTS = /*EDITMODE-BEGIN*/{
//     "primaryColor": "#D97757",
//     "palette": ["#D97757", "#29261b", "#f6f4ef"],
//     "fontSize": 16,
//     "density": "regular",
//     "dark": false
//   }/*EDITMODE-END*/;
//
//   function App() {
//     const [t, setTweak] = useTweaks(TWEAK_DEFAULTS);
//     return (
//       <div style={{ fontSize: t.fontSize, color: t.primaryColor }}>
//         Hello
//         <TweaksPanel>
//           <TweakSection label="Typography" />
//           <TweakSlider label="Font size" value={t.fontSize} min={10} max={32} unit="px"
//                        onChange={(v) => setTweak('fontSize', v)} />
//           <TweakRadio  label="Density" value={t.density}
//                        options={['compact', 'regular', 'comfy']}
//                        onChange={(v) => setTweak('density', v)} />
//           <TweakSection label="Theme" />
//           <TweakColor  label="Primary" value={t.primaryColor}
//                        options={['#D97757', '#2A6FDB', '#1F8A5B', '#7A5AE0']}
//                        onChange={(v) => setTweak('primaryColor', v)} />
//           <TweakColor  label="Palette" value={t.palette}
//                        options={[['#D97757', '#29261b', '#f6f4ef'],
//                                  ['#475569', '#0f172a', '#f1f5f9']]}
//                        onChange={(v) => setTweak('palette', v)} />
//           <TweakToggle label="Dark mode" value={t.dark}
//                        onChange={(v) => setTweak('dark', v)} />
//         </TweaksPanel>
//       </div>
//     );
//   }
//
// ─────────────────────────────────────────────────────────────────────────────

const __TWEAKS_STYLE = `
  .twk-panel{position:fixed;right:16px;bottom:16px;z-index:2147483646;width:280px;
    max-height:calc(100vh - 32px);display:flex;flex-direction:column;
    transform:scale(var(--dc-inv-zoom,1));transform-origin:bottom right;
    background:rgba(250,249,247,.78);color:#29261b;
    -webkit-backdrop-filter:blur(24px) saturate(160%);backdrop-filter:blur(24px) saturate(160%);
    border:.5px solid rgba(255,255,255,.6);border-radius:14px;
    box-shadow:0 1px 0 rgba(255,255,255,.5) inset,0 12px 40px rgba(0,0,0,.18);
    font:11.5px/1.4 ui-sans-serif,system-ui,-apple-system,sans-serif;overflow:hidden}
  .twk-hd{display:flex;align-items:center;justify-content:space-between;
    padding:10px 8px 10px 14px;cursor:move;user-select:none}
  .twk-hd b{font-size:12px;font-weight:600;letter-spacing:.01em}
  .twk-x{appearance:none;border:0;background:transparent;color:rgba(41,38,27,.55);
    width:22px;height:22px;border-radius:6px;cursor:default;font-size:13px;line-height:1}
  .twk-x:hover{background:rgba(0,0,0,.06);color:#29261b}
  .twk-body{padding:2px 14px 14px;display:flex;flex-direction:column;gap:10px;
    overflow-y:auto;overflow-x:hidden;min-height:0;
    scrollbar-width:thin;scrollbar-color:rgba(0,0,0,.15) transparent}
  .twk-body::-webkit-scrollbar{width:8px}
  .twk-body::-webkit-scrollbar-track{background:transparent;margin:2px}
  .twk-body::-webkit-scrollbar-thumb{background:rgba(0,0,0,.15);border-radius:4px;
    border:2px solid transparent;background-clip:content-box}
  .twk-body::-webkit-scrollbar-thumb:hover{background:rgba(0,0,0,.25);
    border:2px solid transparent;background-clip:content-box}
  .twk-row{display:flex;flex-direction:column;gap:5px}
  .twk-row-h{flex-direction:row;align-items:center;justify-content:space-between;gap:10px}
  .twk-lbl{display:flex;justify-content:space-between;align-items:baseline;
    color:rgba(41,38,27,.72)}
  .twk-lbl>span:first-child{font-weight:500}
  .twk-val{color:rgba(41,38,27,.5);font-variant-numeric:tabular-nums}

  .twk-sect{font-size:10px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;
    color:rgba(41,38,27,.45);padding:10px 0 0}
  .twk-sect:first-child{padding-top:0}

  .twk-field{appearance:none;box-sizing:border-box;width:100%;min-width:0;height:26px;padding:0 8px;
    border:.5px solid rgba(0,0,0,.1);border-radius:7px;
    background:rgba(255,255,255,.6);color:inherit;font:inherit;outline:none}
  .twk-field:focus{border-color:rgba(0,0,0,.25);background:rgba(255,255,255,.85)}
  select.twk-field{padding-right:22px;
    background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='10' height='6' viewBox='0 0 10 6'><path fill='rgba(0,0,0,.5)' d='M0 0h10L5 6z'/></svg>");
    background-repeat:no-repeat;background-position:right 8px center}

  .twk-slider{appearance:none;-webkit-appearance:none;width:100%;height:4px;margin:6px 0;
    border-radius:999px;background:rgba(0,0,0,.12);outline:none}
  .twk-slider::-webkit-slider-thumb{-webkit-appearance:none;appearance:none;
    width:14px;height:14px;border-radius:50%;background:#fff;
    border:.5px solid rgba(0,0,0,.12);box-shadow:0 1px 3px rgba(0,0,0,.2);cursor:default}
  .twk-slider::-moz-range-thumb{width:14px;height:14px;border-radius:50%;
    background:#fff;border:.5px solid rgba(0,0,0,.12);box-shadow:0 1px 3px rgba(0,0,0,.2);cursor:default}

  .twk-seg{position:relative;display:flex;padding:2px;border-radius:8px;
    background:rgba(0,0,0,.06);user-select:none}
  .twk-seg-thumb{position:absolute;top:2px;bottom:2px;border-radius:6px;
    background:rgba(255,255,255,.9);box-shadow:0 1px 2px rgba(0,0,0,.12);
    transition:left .15s cubic-bezier(.3,.7,.4,1),width .15s}
  .twk-seg.dragging .twk-seg-thumb{transition:none}
  .twk-seg button{appearance:none;position:relative;z-index:1;flex:1;border:0;
    background:transparent;color:inherit;font:inherit;font-weight:500;min-height:22px;
    border-radius:6px;cursor:default;padding:4px 6px;line-height:1.2;
    overflow-wrap:anywhere}

  .twk-toggle{position:relative;width:32px;height:18px;border:0;border-radius:999px;
    background:rgba(0,0,0,.15);transition:background .15s;cursor:default;padding:0}
  .twk-toggle[data-on="1"]{background:#34c759}
  .twk-toggle i{position:absolute;top:2px;left:2px;width:14px;height:14px;border-radius:50%;
    background:#fff;box-shadow:0 1px 2px rgba(0,0,0,.25);transition:transform .15s}
  .twk-toggle[data-on="1"] i{transform:translateX(14px)}

  .twk-num{display:flex;align-items:center;box-sizing:border-box;min-width:0;height:26px;padding:0 0 0 8px;
    border:.5px solid rgba(0,0,0,.1);border-radius:7px;background:rgba(255,255,255,.6)}
  .twk-num-lbl{font-weight:500;color:rgba(41,38,27,.6);cursor:ew-resize;
    user-select:none;padding-right:8px}
  .twk-num input{flex:1;min-width:0;height:100%;border:0;background:transparent;
    font:inherit;font-variant-numeric:tabular-nums;text-align:right;padding:0 8px 0 0;
    outline:none;color:inherit;-moz-appearance:textfield}
  .twk-num input::-webkit-inner-spin-button,.twk-num input::-webkit-outer-spin-button{
    -webkit-appearance:none;margin:0}
  .twk-num-unit{padding-right:8px;color:rgba(41,38,27,.45)}

  .twk-btn{appearance:none;height:26px;padding:0 12px;border:0;border-radius:7px;
    background:rgba(0,0,0,.78);color:#fff;font:inherit;font-weight:500;cursor:default}
  .twk-btn:hover{background:rgba(0,0,0,.88)}
  .twk-btn.secondary{background:rgba(0,0,0,.06);color:inherit}
  .twk-btn.secondary:hover{background:rgba(0,0,0,.1)}

  .twk-swatch{appearance:none;-webkit-appearance:none;width:56px;height:22px;
    border:.5px solid rgba(0,0,0,.1);border-radius:6px;padding:0;cursor:default;
    background:transparent;flex-shrink:0}
  .twk-swatch::-webkit-color-swatch-wrapper{padding:0}
  .twk-swatch::-webkit-color-swatch{border:0;border-radius:5.5px}
  .twk-swatch::-moz-color-swatch{border:0;border-radius:5.5px}

  .twk-chips{display:flex;gap:6px}
  .twk-chip{position:relative;appearance:none;flex:1;min-width:0;height:46px;
    padding:0;border:0;border-radius:6px;overflow:hidden;cursor:default;
    box-shadow:0 0 0 .5px rgba(0,0,0,.12),0 1px 2px rgba(0,0,0,.06);
    transition:transform .12s cubic-bezier(.3,.7,.4,1),box-shadow .12s}
  .twk-chip:hover{transform:translateY(-1px);
    box-shadow:0 0 0 .5px rgba(0,0,0,.18),0 4px 10px rgba(0,0,0,.12)}
  .twk-chip[data-on="1"]{box-shadow:0 0 0 1.5px rgba(0,0,0,.85),
    0 2px 6px rgba(0,0,0,.15)}
  .twk-chip>span{position:absolute;top:0;bottom:0;right:0;width:34%;
    display:flex;flex-direction:column;box-shadow:-1px 0 0 rgba(0,0,0,.1)}
  .twk-chip>span>i{flex:1;box-shadow:0 -1px 0 rgba(0,0,0,.1)}
  .twk-chip>span>i:first-child{box-shadow:none}
  .twk-chip svg{position:absolute;top:6px;left:6px;width:13px;height:13px;
    filter:drop-shadow(0 1px 1px rgba(0,0,0,.3))}
`;

// ── useTweaks ───────────────────────────────────────────────────────────────
// Single source of truth for tweak values. setTweak persists via the host
// (__edit_mode_set_keys → host rewrites the EDITMODE block on disk).
function useTweaks(defaults) {
  const [values, setValues] = React.useState(defaults);
  // Accepts either setTweak('key', value) or setTweak({ key: value, ... }) so a
  // useState-style call doesn't write a "[object Object]" key into the persisted
  // JSON block.
  const setTweak = React.useCallback((keyOrEdits, val) => {
    const edits = typeof keyOrEdits === 'object' && keyOrEdits !== null
      ? keyOrEdits : { [keyOrEdits]: val };
    setValues((prev) => ({ ...prev, ...edits }));
    window.parent.postMessage({ type: '__edit_mode_set_keys', edits }, '*');
    // Same-window signal so in-page listeners (deck-stage rail thumbnails)
    // can react — the parent message only reaches the host, not peers.
    window.dispatchEvent(new CustomEvent('tweakchange', { detail: edits }));
  }, []);
  return [values, setTweak];
}

// ── TweaksPanel ─────────────────────────────────────────────────────────────
// Floating shell. Registers the protocol listener BEFORE announcing
// availability — if the announce ran first, the host's activate could land
// before our handler exists and the toolbar toggle would silently no-op.
// The close button posts __edit_mode_dismissed so the host's toolbar toggle
// flips off in lockstep; the host echoes __deactivate_edit_mode back which
// is what actually hides the panel.
function TweaksPanel({ title = 'Tweaks', noDeckControls = false, children }) {
  const [open, setOpen] = React.useState(false);
  const dragRef = React.useRef(null);
  // Auto-inject a rail toggle when a <deck-stage> is on the page. The
  // toggle drives the deck's per-viewer _railVisible via window message;
  // state is mirrored from the same localStorage key the deck reads so
  // the control reflects reality across reloads. The mechanism is the
  // message — authors who want custom placement can post it directly
  // and pass noDeckControls to suppress this one.
  const hasDeckStage = React.useMemo(
    () => typeof document !== 'undefined' && !!document.querySelector('deck-stage'),
    [],
  );
  // Hide the toggle until the host has actually enabled the rail (the
  // __omelette_rail_enabled window message, posted only when the
  // omelette_deck_rail_enabled flag is on for this user). The initial read
  // covers TweaksPanel mounting after the message already arrived; the
  // listener covers the common case of mounting first.
  const [railEnabled, setRailEnabled] = React.useState(
    () => hasDeckStage && !!document.querySelector('deck-stage')?._railEnabled,
  );
  React.useEffect(() => {
    if (!hasDeckStage || railEnabled) return undefined;
    const onMsg = (e) => {
      if (e.data && e.data.type === '__omelette_rail_enabled') setRailEnabled(true);
    };
    window.addEventListener('message', onMsg);
    return () => window.removeEventListener('message', onMsg);
  }, [hasDeckStage, railEnabled]);
  const [railVisible, setRailVisible] = React.useState(() => {
    try { return localStorage.getItem('deck-stage.railVisible') !== '0'; } catch (e) { return true; }
  });
  const toggleRail = (on) => {
    setRailVisible(on);
    window.postMessage({ type: '__deck_rail_visible', on }, '*');
  };
  const offsetRef = React.useRef({ x: 16, y: 16 });
  const PAD = 16;

  const clampToViewport = React.useCallback(() => {
    const panel = dragRef.current;
    if (!panel) return;
    const w = panel.offsetWidth, h = panel.offsetHeight;
    const maxRight = Math.max(PAD, window.innerWidth - w - PAD);
    const maxBottom = Math.max(PAD, window.innerHeight - h - PAD);
    offsetRef.current = {
      x: Math.min(maxRight, Math.max(PAD, offsetRef.current.x)),
      y: Math.min(maxBottom, Math.max(PAD, offsetRef.current.y)),
    };
    panel.style.right = offsetRef.current.x + 'px';
    panel.style.bottom = offsetRef.current.y + 'px';
  }, []);

  React.useEffect(() => {
    if (!open) return;
    clampToViewport();
    if (typeof ResizeObserver === 'undefined') {
      window.addEventListener('resize', clampToViewport);
      return () => window.removeEventListener('resize', clampToViewport);
    }
    const ro = new ResizeObserver(clampToViewport);
    ro.observe(document.documentElement);
    return () => ro.disconnect();
  }, [open, clampToViewport]);

  React.useEffect(() => {
    const onMsg = (e) => {
      const t = e?.data?.type;
      if (t === '__activate_edit_mode') setOpen(true);
      else if (t === '__deactivate_edit_mode') setOpen(false);
    };
    window.addEventListener('message', onMsg);
    window.parent.postMessage({ type: '__edit_mode_available' }, '*');
    return () => window.removeEventListener('message', onMsg);
  }, []);

  const dismiss = () => {
    setOpen(false);
    window.parent.postMessage({ type: '__edit_mode_dismissed' }, '*');
  };

  const onDragStart = (e) => {
    const panel = dragRef.current;
    if (!panel) return;
    const r = panel.getBoundingClientRect();
    const sx = e.clientX, sy = e.clientY;
    const startRight = window.innerWidth - r.right;
    const startBottom = window.innerHeight - r.bottom;
    const move = (ev) => {
      offsetRef.current = {
        x: startRight - (ev.clientX - sx),
        y: startBottom - (ev.clientY - sy),
      };
      clampToViewport();
    };
    const up = () => {
      window.removeEventListener('mousemove', move);
      window.removeEventListener('mouseup', up);
    };
    window.addEventListener('mousemove', move);
    window.addEventListener('mouseup', up);
  };

  if (!open) return null;
  return (
    <>
      <style>{__TWEAKS_STYLE}</style>
      <div ref={dragRef} className="twk-panel" data-noncommentable=""
           style={{ right: offsetRef.current.x, bottom: offsetRef.current.y }}>
        <div className="twk-hd" onMouseDown={onDragStart}>
          <b>{title}</b>
          <button className="twk-x" aria-label="Close tweaks"
                  onMouseDown={(e) => e.stopPropagation()}
                  onClick={dismiss}>✕</button>
        </div>
        <div className="twk-body">
          {children}
          {hasDeckStage && railEnabled && !noDeckControls && (
            <TweakSection label="Deck">
              <TweakToggle label="Thumbnail rail" value={railVisible} onChange={toggleRail} />
            </TweakSection>
          )}
        </div>
      </div>
    </>
  );
}

// ── Layout helpers ──────────────────────────────────────────────────────────

function TweakSection({ label, children }) {
  return (
    <>
      <div className="twk-sect">{label}</div>
      {children}
    </>
  );
}

function TweakRow({ label, value, children, inline = false }) {
  return (
    <div className={inline ? 'twk-row twk-row-h' : 'twk-row'}>
      <div className="twk-lbl">
        <span>{label}</span>
        {value != null && <span className="twk-val">{value}</span>}
      </div>
      {children}
    </div>
  );
}

// ── Controls ────────────────────────────────────────────────────────────────

function TweakSlider({ label, value, min = 0, max = 100, step = 1, unit = '', onChange }) {
  return (
    <TweakRow label={label} value={`${value}${unit}`}>
      <input type="range" className="twk-slider" min={min} max={max} step={step}
             value={value} onChange={(e) => onChange(Number(e.target.value))} />
    </TweakRow>
  );
}

function TweakToggle({ label, value, onChange }) {
  return (
    <div className="twk-row twk-row-h">
      <div className="twk-lbl"><span>{label}</span></div>
      <button type="button" className="twk-toggle" data-on={value ? '1' : '0'}
              role="switch" aria-checked={!!value}
              onClick={() => onChange(!value)}><i /></button>
    </div>
  );
}

function TweakRadio({ label, value, options, onChange }) {
  const trackRef = React.useRef(null);
  const [dragging, setDragging] = React.useState(false);
  // The active value is read by pointer-move handlers attached for the lifetime
  // of a drag — ref it so a stale closure doesn't fire onChange for every move.
  const valueRef = React.useRef(value);
  valueRef.current = value;

  // Segments wrap mid-word once per-segment width runs out. The track is
  // ~248px (280 panel − 28 body pad − 4 seg pad), each button loses 12px
  // to its own padding, and 11.5px system-ui averages ~6.3px/char — so 2
  // options fit ~16 chars each, 3 fit ~10. Past that (or >3 options), fall
  // back to a dropdown rather than wrap.
  const labelLen = (o) => String(typeof o === 'object' ? o.label : o).length;
  const maxLen = options.reduce((m, o) => Math.max(m, labelLen(o)), 0);
  const fitsAsSegments = maxLen <= ({ 2: 16, 3: 10 }[options.length] ?? 0);
  if (!fitsAsSegments) {
    // <select> emits strings — map back to the original option value so the
    // fallback stays type-preserving (numbers, booleans) like the segment path.
    const resolve = (s) => {
      const m = options.find((o) => String(typeof o === 'object' ? o.value : o) === s);
      return m === undefined ? s : typeof m === 'object' ? m.value : m;
    };
    return <TweakSelect label={label} value={value} options={options}
                        onChange={(s) => onChange(resolve(s))} />;
  }
  const opts = options.map((o) => (typeof o === 'object' ? o : { value: o, label: o }));
  const idx = Math.max(0, opts.findIndex((o) => o.value === value));
  const n = opts.length;

  const segAt = (clientX) => {
    const r = trackRef.current.getBoundingClientRect();
    const inner = r.width - 4;
    const i = Math.floor(((clientX - r.left - 2) / inner) * n);
    return opts[Math.max(0, Math.min(n - 1, i))].value;
  };

  const onPointerDown = (e) => {
    setDragging(true);
    const v0 = segAt(e.clientX);
    if (v0 !== valueRef.current) onChange(v0);
    const move = (ev) => {
      if (!trackRef.current) return;
      const v = segAt(ev.clientX);
      if (v !== valueRef.current) onChange(v);
    };
    const up = () => {
      setDragging(false);
      window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerup', up);
    };
    window.addEventListener('pointermove', move);
    window.addEventListener('pointerup', up);
  };

  return (
    <TweakRow label={label}>
      <div ref={trackRef} role="radiogroup" onPointerDown={onPointerDown}
           className={dragging ? 'twk-seg dragging' : 'twk-seg'}>
        <div className="twk-seg-thumb"
             style={{ left: `calc(2px + ${idx} * (100% - 4px) / ${n})`,
                      width: `calc((100% - 4px) / ${n})` }} />
        {opts.map((o) => (
          <button key={o.value} type="button" role="radio" aria-checked={o.value === value}>
            {o.label}
          </button>
        ))}
      </div>
    </TweakRow>
  );
}

function TweakSelect({ label, value, options, onChange }) {
  return (
    <TweakRow label={label}>
      <select className="twk-field" value={value} onChange={(e) => onChange(e.target.value)}>
        {options.map((o) => {
          const v = typeof o === 'object' ? o.value : o;
          const l = typeof o === 'object' ? o.label : o;
          return <option key={v} value={v}>{l}</option>;
        })}
      </select>
    </TweakRow>
  );
}

function TweakText({ label, value, placeholder, onChange }) {
  return (
    <TweakRow label={label}>
      <input className="twk-field" type="text" value={value} placeholder={placeholder}
             onChange={(e) => onChange(e.target.value)} />
    </TweakRow>
  );
}

function TweakNumber({ label, value, min, max, step = 1, unit = '', onChange }) {
  const clamp = (n) => {
    if (min != null && n < min) return min;
    if (max != null && n > max) return max;
    return n;
  };
  const startRef = React.useRef({ x: 0, val: 0 });
  const onScrubStart = (e) => {
    e.preventDefault();
    startRef.current = { x: e.clientX, val: value };
    const decimals = (String(step).split('.')[1] || '').length;
    const move = (ev) => {
      const dx = ev.clientX - startRef.current.x;
      const raw = startRef.current.val + dx * step;
      const snapped = Math.round(raw / step) * step;
      onChange(clamp(Number(snapped.toFixed(decimals))));
    };
    const up = () => {
      window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerup', up);
    };
    window.addEventListener('pointermove', move);
    window.addEventListener('pointerup', up);
  };
  return (
    <div className="twk-num">
      <span className="twk-num-lbl" onPointerDown={onScrubStart}>{label}</span>
      <input type="number" value={value} min={min} max={max} step={step}
             onChange={(e) => onChange(clamp(Number(e.target.value)))} />
      {unit && <span className="twk-num-unit">{unit}</span>}
    </div>
  );
}

// Relative-luminance contrast pick — checkmarks drawn over a swatch need to
// read on both #111 and #fafafa without per-option configuration. Hex input
// only (#rgb / #rrggbb); named or rgb()/hsl() colors fall through to "light".
function __twkIsLight(hex) {
  const h = String(hex).replace('#', '');
  const x = h.length === 3 ? h.replace(/./g, (c) => c + c) : h.padEnd(6, '0');
  const n = parseInt(x.slice(0, 6), 16);
  if (Number.isNaN(n)) return true;
  const r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255;
  return r * 299 + g * 587 + b * 114 > 148000;
}

const __TwkCheck = ({ light }) => (
  <svg viewBox="0 0 14 14" aria-hidden="true">
    <path d="M3 7.2 5.8 10 11 4.2" fill="none" strokeWidth="2.2"
          strokeLinecap="round" strokeLinejoin="round"
          stroke={light ? 'rgba(0,0,0,.78)' : '#fff'} />
  </svg>
);

// TweakColor — curated color/palette picker. Each option is either a single
// hex string or an array of 1-5 hex strings; the card adapts — a lone color
// renders solid, a palette renders colors[0] as the hero (left ~2/3) with the
// rest stacked in a sharp column on the right. onChange emits the
// option in the shape it was passed (string stays string, array stays array).
// Without options it falls back to the native color input for back-compat.
function TweakColor({ label, value, options, onChange }) {
  if (!options || !options.length) {
    return (
      <div className="twk-row twk-row-h">
        <div className="twk-lbl"><span>{label}</span></div>
        <input type="color" className="twk-swatch" value={value}
               onChange={(e) => onChange(e.target.value)} />
      </div>
    );
  }
  // Native <input type=color> emits lowercase hex per the HTML spec, so
  // compare case-insensitively. String() guards JSON.stringify(undefined),
  // which returns the primitive undefined (no .toLowerCase).
  const key = (o) => String(JSON.stringify(o)).toLowerCase();
  const cur = key(value);
  return (
    <TweakRow label={label}>
      <div className="twk-chips" role="radiogroup">
        {options.map((o, i) => {
          const colors = Array.isArray(o) ? o : [o];
          const [hero, ...rest] = colors;
          const sup = rest.slice(0, 4);
          const on = key(o) === cur;
          return (
            <button key={i} type="button" className="twk-chip" role="radio"
                    aria-checked={on} data-on={on ? '1' : '0'}
                    aria-label={colors.join(', ')} title={colors.join(' · ')}
                    style={{ background: hero }}
                    onClick={() => onChange(o)}>
              {sup.length > 0 && (
                <span>
                  {sup.map((c, j) => <i key={j} style={{ background: c }} />)}
                </span>
              )}
              {on && <__TwkCheck light={__twkIsLight(hero)} />}
            </button>
          );
        })}
      </div>
    </TweakRow>
  );
}

function TweakButton({ label, onClick, secondary = false }) {
  return (
    <button type="button" className={secondary ? 'twk-btn secondary' : 'twk-btn'}
            onClick={onClick}>{label}</button>
  );
}

Object.assign(window, {
  useTweaks, TweaksPanel, TweakSection, TweakRow,
  TweakSlider, TweakToggle, TweakRadio, TweakSelect,
  TweakText, TweakNumber, TweakColor, TweakButton,
});
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_TWEAKS_PANEL_JSX_614D0DE556

# video-spec-builder/Full Code/sections/aroll.jsx
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/aroll.jsx")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/aroll.jsx" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_AROLL_JSX_FB1EF48723'
/* ================================================================
   sections/aroll.jsx — 01 · A-roll 出镜讲解（v3.1 编辑感升级）
   "克制" 版：hairline + 字号悬崖 + 0 阴影 + ornament 而非装饰
   ================================================================ */

function ARollSection() {
  return (
    <Section
      id="aroll"
      num="01"
      title="A-roll · 出镜讲解"
      desc="出镜时叠在画面上的三大件：<b>字幕高亮</b>、<b>关键词贴纸</b>、<b>概念卡</b>。<em>每个组件只做一件事</em> —— 不堆装饰、不加阴影、不层叠卡片。"
    >
      <SubtitleHighlight />
      <KeywordSticker />
      <ConceptCard />
    </Section>
  );
}

/* ---------- 字幕高亮 ---------- */
function SubtitleHighlight() {
  const tokens = ['让我们聊聊', '上下文', '工程', '不是', '提示词', '魔法'];
  const highlighted = [1, 2, 4];
  const [active, setActive] = React.useState(2);
  React.useEffect(() => {
    const id = setInterval(() => setActive(a => (a + 1) % tokens.length), 900);
    return () => clearInterval(id);
  }, []);

  return (
    <SubSec name="A · 字幕高亮 · Subtitle Highlight" tag="SPOKEN-WORD CAPTIONS">
      <Stage pattern="dot" label="● A-ROLL · LIVE" labelR="01.A">
        {/* 左上：讲者标签 */}
        <div style={{ position: 'absolute', top: '8%', left: '6%', display: 'flex', alignItems: 'center', gap: 10 }}>
          <span className="dot-pulse" />
          <span className="mono" style={{ fontSize: 11, letterSpacing: '0.2em', color: 'var(--fg-3)' }}>SPEAKER · LIVE</span>
        </div>
        {/* 右上：时间码 */}
        <div className="mono" style={{ position: 'absolute', top: '8%', right: '6%', fontSize: 11, letterSpacing: '0.2em', color: 'var(--fg-3)' }}>
          00:14:22 · CC ON
        </div>

        {/* 字幕主体 */}
        <div style={{
          position: 'absolute', left: '8%', right: '8%', bottom: '14%',
          display: 'flex', flexWrap: 'wrap', gap: '0 18px',
          fontSize: 'clamp(28px, 4.4vw, 56px)', fontWeight: 800,
          letterSpacing: '-0.018em', lineHeight: 1.1,
        }}>
          {tokens.map((tk, i) => {
            const isHot = highlighted.includes(i) && i === active;
            const isPast = highlighted.includes(i) && i < active;
            return (
              <span key={i} className="cn" style={{
                color: isHot ? 'var(--accent)' : isPast ? 'var(--fg)' : 'var(--fg-3)',
                position: 'relative',
                transition: 'color 280ms var(--ease-out)',
              }}>
                {tk}
                {isHot && (
                  <span style={{
                    position: 'absolute', left: 0, right: 0, bottom: '-12px',
                    height: 3, background: 'var(--accent)',
                    animation: 'lineIn 280ms var(--ease-out) forwards',
                    transformOrigin: 'left',
                  }} />
                )}
              </span>
            );
          })}
        </div>

        {/* 底部 hairline */}
        <div style={{ position: 'absolute', bottom: '8%', left: '8%', right: '8%', display: 'flex', alignItems: 'center', gap: 12 }}>
          <span className="mono" style={{ fontSize: 10, letterSpacing: '0.2em', color: 'var(--fg-3)' }}>EN / CN</span>
          <span style={{ flex: 1, height: 1, background: 'var(--line)' }} />
          <span className="mono" style={{ fontSize: 10, letterSpacing: '0.2em', color: 'var(--fg-3)' }}>3 / 6 WORDS HOT</span>
        </div>

        <style>{`@keyframes lineIn { from { transform: scaleX(0) } to { transform: scaleX(1) } }`}</style>
      </Stage>

      <Params rows={[
        { k: 'FONT',     v: '思源黑体 800 · clamp 28-56px' },
        { k: 'COLOR',    v: '默认 fg-3 · 念到 accent · 念过 fg' },
        { k: 'ACCENT',   v: '<b>仅 3px 底线</b> · 无底色块 · scaleX in' },
        { k: 'CHROME',   v: '左讲者 · 右时码 · 底 hairline + 计数' },
        { k: 'POSITION', v: '下 14% · 左右 8% padding' },
      ]} />
    </SubSec>
  );
}

/* ---------- 关键词贴纸 ---------- */
function KeywordSticker() {
  const items = [
    { txt: 'Context',          en: true,  pos: { top: '20%', left: '8%' },   tilt: -1.5 },
    { txt: '不是魔法',          en: false, pos: { top: '34%', right: '12%' }, tilt: 1 },
    { txt: '✱ Engineering',    en: true,  pos: { top: '62%', left: '14%' },  tilt: -0.5 },
  ];
  const [shown, setShown] = React.useState([0]);
  React.useEffect(() => {
    const id = setInterval(() => {
      setShown(s => {
        const next = (s[s.length - 1] + 1) % items.length;
        if (s.length >= items.length) return [next];
        return [...s, next];
      });
    }, 1100);
    return () => clearInterval(id);
  }, []);

  return (
    <SubSec name="B · 关键词贴纸 · Keyword Sticker" tag="POP-IN LABELS">
      <Stage pattern="dot" label="● A-ROLL · STICKER" labelR="01.B">
        {/* 左上 eyebrow */}
        <div className="mono" style={{ position: 'absolute', top: '8%', left: '6%', fontSize: 11, letterSpacing: '0.2em', color: 'var(--accent)' }}>● KEYWORDS · 3</div>

        {items.map((it, i) => {
          if (!shown.includes(i)) return null;
          const isLast = shown[shown.length - 1] === i;
          return (
            <div key={i} className={it.en ? '' : 'cn'} style={{
              position: 'absolute', ...it.pos,
              padding: '14px 22px',
              background: isLast ? 'var(--fg)' : 'var(--bg-card)',
              color: isLast ? 'var(--bg)' : 'var(--fg)',
              border: isLast ? 'none' : '1px solid var(--line-2)',
              fontFamily: it.en ? 'var(--f-sans)' : 'var(--f-cn)',
              fontWeight: it.en ? 600 : 700,
              fontSize: 22, letterSpacing: it.en ? '-0.005em' : '0.01em',
              borderRadius: 6,
              animation: `stickIn 320ms var(--ease-spring) forwards`,
              transform: `rotate(${it.tilt}deg)`,
              transformOrigin: it.pos.left ? 'left center' : 'right center',
            }}>{it.txt}</div>
          );
        })}

        {/* 右下：scrollback meta */}
        <div className="mono" style={{ position: 'absolute', bottom: '8%', right: '6%', fontSize: 11, letterSpacing: '0.2em', color: 'var(--fg-3)' }}>
          DUR · 320ms · SPRING
        </div>

        <style>{`
          @keyframes stickIn {
            from { opacity: 0; transform: scale(0.92) rotate(-1.5deg); }
            to   { opacity: 1; transform: scale(1) rotate(0); }
          }
        `}</style>
      </Stage>

      <Params rows={[
        { k: 'BG',       v: '反白 fg / 卡 bg-card · 二选一' },
        { k: 'BORDER',   v: '1px line-2 · 或无' },
        { k: 'PADDING',  v: '14 / 22px' },
        { k: 'RADIUS',   v: '6px · tilt ±1.5°' },
        { k: 'ENTER',    v: 'scale .92→1 + tilt 1.5°→0 · 320ms spring' },
        { k: 'RULE',     v: '<b>同屏 ≤ 3 个 · 至少 200px 间距</b>' },
      ]} />
    </SubSec>
  );
}

/* ---------- 概念卡 · 升级版 ---------- */
function ConceptCard() {
  return (
    <SubSec name="C · 概念卡 · Concept Card" tag="EXPLAINER CARD · REFINED">
      <Stage pattern="dot" label="● A-ROLL · CARD" labelR="01.C">

        {/* 左侧：模拟讲者侧 / 空白 — 让卡片"贴右" */}
        <div className="mono" style={{ position: 'absolute', top: '14%', left: '6%', fontSize: 11, letterSpacing: '0.2em', color: 'var(--fg-3)' }}>
          ← SPEAKER FRAME
        </div>

        {/* 概念卡主体 */}
        <div style={{
          position: 'absolute', top: '12%', right: '6%',
          width: '50%',
        }}>
          {/* 头部：编号 + 时间码 */}
          <div style={{ display: 'flex', alignItems: 'baseline', justifyContent: 'space-between', marginBottom: 14 }}>
            <div style={{ display: 'flex', alignItems: 'baseline', gap: 14 }}>
              <span className="mono" style={{ fontSize: 11, letterSpacing: '0.2em', color: 'var(--accent)' }}>● CONCEPT</span>
              <span className="mono" style={{ fontSize: 11, letterSpacing: '0.2em', color: 'var(--fg-3)' }}>02 / 12</span>
            </div>
            <span className="mono" style={{ fontSize: 11, letterSpacing: '0.2em', color: 'var(--fg-3)' }}>00:14:22</span>
          </div>

          {/* 主卡片 */}
          <div className="frame" style={{
            background: 'var(--bg-card)',
            border: '1px solid var(--line)',
            borderRadius: 8,
            padding: '32px 36px',
            position: 'relative',
          }}>
            <Crosses />
            {/* 标题 */}
            <div className="cn" style={{ fontSize: 38, fontWeight: 800, letterSpacing: '-0.015em', lineHeight: 1.12, marginBottom: 14 }}>
              Context 是<span style={{ color: 'var(--accent)' }}>材料</span>，
              <br />不是<span className="serif" style={{ fontWeight: 400, fontStyle: 'italic', color: 'var(--fg-2)' }}>提示</span>。
            </div>
            {/* 分隔 */}
            <div style={{ width: 28, height: 2, background: 'var(--accent)', marginBottom: 14 }} />
            {/* 正文 */}
            <div className="cn" style={{ fontSize: 16, fontWeight: 400, color: 'var(--fg-2)', lineHeight: 1.65 }}>
              把"足够相关"的资料喂给模型，比把"足够聪明"的提示给模型更有效。
            </div>
            {/* 底部：来源 */}
            <div style={{ marginTop: 22, paddingTop: 14, borderTop: '1px solid var(--line)', display: 'flex', alignItems: 'baseline', justifyContent: 'space-between' }}>
              <span className="mono" style={{ fontSize: 10, letterSpacing: '0.2em', color: 'var(--fg-3)' }}>REF · ANTHROPIC ENG BLOG</span>
              <span className="mono" style={{ fontSize: 10, letterSpacing: '0.2em', color: 'var(--fg-3)' }}>HOLD · 4S</span>
            </div>
          </div>
        </div>
      </Stage>

      {/* 用法说明 */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 16, marginBottom: 16 }}>
        <UseCase label="01 · USE WHEN" body="抛出一个名词的<em>新定义</em>，需要在画面驻留 3-5s" />
        <UseCase label="02 · DON'T" body="不要叠加 glow / 阴影 / 渐变 · 不要双卡同屏" />
        <UseCase label="03 · ENTER" body="opacity 0→1 + y 12→0 · 700ms ease-out · 出场反向" />
      </div>

      <Params rows={[
        { k: 'BG',       v: 'var(--bg-card) #111114' },
        { k: 'BORDER',   v: '1px hairline + 4× 角十字针脚' },
        { k: 'RADIUS',   v: '8px' },
        { k: 'PADDING',  v: '32 / 36px · 宽度 50% 画面' },
        { k: 'TYPE',     v: 'mono 11 caps · cn 38/800 · cn 16/400 · 一字 serif italic' },
        { k: 'RULE',     v: '一卡只讲一个概念 · 不超过 3 行正文' },
        { k: 'SHADOW',   v: '<b>0</b> · 强调靠换色与字号悬崖' },
        { k: 'ENTER',    v: '700ms ease-out · 卡 + 角标错峰 80ms' },
      ]} />
    </SubSec>
  );
}

/* ---------- helpers ---------- */
function Crosses() {
  return (
    <>
      <span className="cross cross--tl" />
      <span className="cross cross--tr" />
      <span className="cross cross--bl" />
      <span className="cross cross--br" />
    </>
  );
}

function UseCase({ label, body }) {
  return (
    <div style={{
      background: 'var(--bg-card)', border: '1px solid var(--line)',
      borderRadius: 8, padding: '18px 20px',
    }}>
      <div className="mono" style={{ fontSize: 11, letterSpacing: '0.2em', color: 'var(--accent)', marginBottom: 10 }}>{label}</div>
      <div className="cn" style={{ fontSize: 13, color: 'var(--fg-2)', lineHeight: 1.6 }} dangerouslySetInnerHTML={{ __html: body.replace(/<em>(.*?)<\/em>/g, '<em style="color:var(--accent);font-style:normal">$1</em>') }} />
    </div>
  );
}

Object.assign(window, { ARollSection });
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_AROLL_JSX_FB1EF48723

# video-spec-builder/Full Code/sections/broll-abstract.jsx
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/broll-abstract.jsx")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/broll-abstract.jsx" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_BROLL_ABSTRACT_JSX_EC71ED20AA'
/* ================================================================
   sections/broll-abstract.jsx — 05 · B-roll · 抽象兜底
   讲 AI 时多数概念没有具象图标 —— 这里是"以形会意"的通用版式
   ================================================================ */

function AbstractSection() {
  return (
    <Section id="abstract" num="05" title="B-roll · 抽象兜底"
      desc="当概念<em>没有具象图标</em>可用时的通用版式 —— <b>类比</b>、<b>黑盒</b>、<b>等式</b>、<b>光谱</b>、<b>冰山</b>、<b>对照</b>、<b>占位</b>。这是讲 AI 时最常用的一类，因为<em>抽象概念远多于具象图标</em>。">
      <Analogy />
      <BlackBox />
      <Equation />
      <AbstractSpectrum />
      <Iceberg />
      <Versus />
      <Placeholder />
    </Section>
  );
}

/* ---------- A · Analogy ---------- */
function Analogy() {
  return (
    <SubSec name="类比框 · Analogy" tag="UNFAMILIAR ≈ FAMILIAR">
      <Stage pattern="dot" label="● B-ROLL" labelR="05.A">
        <div style={{ position: 'absolute', inset: '16% 6%', display: 'grid', gridTemplateColumns: '1fr 80px 1fr', alignItems: 'center', gap: 0 }}>
          <AnalogyCard side="未知" tone="accent" big="RAG" sub="检索增强生成 · 模型 + 外挂资料库" />
          <div style={{ textAlign: 'center' }}>
            <div className="serif" style={{ fontSize: 76, color: 'var(--accent)', lineHeight: 1 }}>≈</div>
            <div className="meta" style={{ marginTop: 6 }}>就像</div>
          </div>
          <AnalogyCard side="熟悉" big="开卷考试" sub="不用背 · 翻书查 · 临场组织答案" />
        </div>
      </Stage>
      <Params rows={[
        { k: 'LAYOUT', v: '左 = 未知 · 右 = 熟悉' },
        { k: 'CONNECTOR', v: '≈ · Instrument Serif italic · 76px · accent' },
        { k: 'SUB-LABEL', v: '"就像" 在 ≈ 下方做语义提示' },
        { k: 'CARDS', v: '完全对称 hairline 卡 · 左卡 accent 标签强化区分' },
      ]} />
    </SubSec>
  );
}
function AnalogyCard({ side, tone, big, sub }) {
  return (
    <div style={{ background: 'var(--bg-card)', border: '1px solid var(--line)', borderRadius: 8, padding: '36px 36px', position: 'relative' }}>
      <Bracket size={18} color="var(--line-3)" thick={1} />
      <div className="meta" style={{ color: tone === 'accent' ? 'var(--accent)' : 'var(--fg-3)', marginBottom: 18 }}>{side}</div>
      <div className="cn" style={{ fontSize: 44, fontWeight: 800, letterSpacing: '-0.018em', lineHeight: 1, marginBottom: 14 }}>{big}</div>
      <div className="cn" style={{ fontSize: 26, color: 'var(--fg-2)', lineHeight: 1.5 }}>{sub}</div>
    </div>
  );
}

/* ---------- B · Black Box ---------- */
function BlackBox() {
  return (
    <SubSec name="黑盒图 · Black Box" tag="INPUT → ? → OUTPUT">
      <Stage pattern="dot" label="● B-ROLL" labelR="05.B">
        <div style={{ position: 'absolute', inset: '24% 6%', display: 'grid', gridTemplateColumns: '1fr 56px 1.5fr 56px 1fr', alignItems: 'center', gap: 0 }}>
          <Slot label="INPUT" cn="提示词" />
          <Arrow />
          <div style={{ position: 'relative', background: 'var(--bg-card)', border: '1px dashed var(--accent)', borderRadius: 8, padding: '36px 32px', textAlign: 'center' }}>
            <Bracket size={14} color="var(--accent)" thick={1} />
            <div className="meta" style={{ color: 'var(--accent)', marginBottom: 14 }}>BLACK BOX</div>
            <div className="big-num" style={{ fontSize: 84, color: 'var(--accent)', lineHeight: 0.85 }}>?</div>
            <div className="cn" style={{ fontSize: 26, color: 'var(--fg-2)', marginTop: 14 }}>175B 参数 · 不可解释</div>
          </div>
          <Arrow />
          <Slot label="OUTPUT" cn="回答" />
        </div>
      </Stage>
      <Params rows={[
        { k: 'BOX', v: 'dashed accent 描边（区别 hairline）+ 四角 bracket' },
        { k: '?', v: '84px · big-num · accent' },
        { k: 'USE', v: '讲"内部不可知"型概念' },
        { k: 'ARROW', v: 'hairline + 锐角三角 · line-3' },
      ]} />
    </SubSec>
  );
}
function Slot({ label, cn }) {
  return (
    <div style={{ background: 'var(--bg-card)', border: '1px solid var(--line)', borderRadius: 8, padding: '30px 32px', textAlign: 'center' }}>
      <div className="meta" style={{ marginBottom: 12 }}>{label}</div>
      <div className="cn" style={{ fontSize: 38, fontWeight: 800, letterSpacing: '-0.012em' }}>{cn}</div>
    </div>
  );
}
function Arrow() {
  return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ height: 1, flex: 1, background: 'var(--line-3)' }} />
      <div style={{ width: 0, height: 0, borderLeft: '8px solid var(--line-3)', borderTop: '5px solid transparent', borderBottom: '5px solid transparent' }} />
    </div>
  );
}

/* ---------- C · Equation ---------- */
function Equation() {
  return (
    <SubSec name="概念等式 · Concept Equation" tag="A + B = C">
      <Stage pattern="dot" label="● B-ROLL" labelR="05.C">
        <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 24, padding: '0 6%' }}>
          <EqBox big="模型" sub="reasoning" />
          <EqOp ch="+" />
          <EqBox big="资料" sub="context" accent />
          <EqOp ch="=" />
          <EqBox big="可靠回答" sub="output" />
        </div>
        {/* 顶部细注释线，提升"教科书等式"感 */}
        <div style={{ position: 'absolute', top: '22%', left: '6%', right: '6%', display: 'flex', alignItems: 'center' }}>
          <span className="meta" style={{ color: 'var(--fg-3)' }}>EQ · 概念组合</span>
          <span style={{ flex: 1, height: 1, background: 'var(--line)', marginLeft: 12 }} />
        </div>
      </Stage>
      <Params rows={[
        { k: 'LAYOUT', v: '横向居中 · 等距' },
        { k: 'OPERATOR', v: 'serif italic · 56px · accent' },
        { k: 'EMPHASIS', v: '关键项 accent 边框' },
        { k: 'HEADER', v: '顶部 EQ · hairline 注释栏（教科书味）' },
      ]} />
    </SubSec>
  );
}
function EqBox({ big, sub, accent }) {
  return (
    <div style={{ background: 'var(--bg-card)', border: `1px solid ${accent ? 'var(--accent)' : 'var(--line)'}`, borderRadius: 8, padding: '30px 36px', textAlign: 'center', minWidth: 160 }}>
      <div className="cn" style={{ fontSize: 38, fontWeight: 800, letterSpacing: '-0.012em', marginBottom: 8 }}>{big}</div>
      <div className="meta" style={{ color: accent ? 'var(--accent)' : 'var(--fg-3)' }}>{sub}</div>
    </div>
  );
}
function EqOp({ ch }) {
  return <div className="serif" style={{ fontSize: 56, color: 'var(--accent)', lineHeight: 1 }}>{ch}</div>;
}

/* ---------- D · Spectrum ---------- */
function AbstractSpectrum() {
  return (
    <SubSec name="光谱 · Spectrum" tag="ONE AXIS · TWO POLES">
      <Stage pattern="dot" label="● B-ROLL" labelR="05.D">
        <div style={{ position: 'absolute', inset: '24% 8%', display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 18 }}>
          {/* 左右极标签 */}
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
            <div>
              <div className="meta" style={{ marginBottom: 6 }}>左极</div>
              <div className="cn" style={{ fontSize: 34, fontWeight: 800, letterSpacing: '-0.012em' }}>纯背诵</div>
            </div>
            <div style={{ textAlign: 'right' }}>
              <div className="meta" style={{ marginBottom: 6, color: 'var(--accent)' }}>右极</div>
              <div className="cn" style={{ fontSize: 34, fontWeight: 800, letterSpacing: '-0.012em' }}>纯检索</div>
            </div>
          </div>
          {/* 轴 */}
          <div style={{ position: 'relative', height: 24, display: 'flex', alignItems: 'center' }}>
            {/* ticks */}
            <div style={{ position: 'absolute', inset: 0, display: 'flex', justifyContent: 'space-between' }}>
              {Array.from({ length: 11 }).map((_, i) => (
                <span key={i} style={{ width: 1, height: i % 5 === 0 ? 12 : 6, background: 'var(--line-3)', alignSelf: 'flex-end' }} />
              ))}
            </div>
            {/* main rule */}
            <div style={{ position: 'absolute', left: 0, right: 0, height: 1, background: 'var(--fg-3)', bottom: 0 }} />
            {/* marker */}
            <div style={{ position: 'absolute', left: '68%', bottom: -8, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 4 }}>
              <span className="meta" style={{ color: 'var(--accent)', whiteSpace: 'nowrap' }}>RAG · 0.68</span>
              <div style={{ width: 0, height: 0, borderLeft: '7px solid transparent', borderRight: '7px solid transparent', borderTop: '10px solid var(--accent)' }} />
            </div>
          </div>
          {/* legend */}
          <div style={{ display: 'flex', justifyContent: 'space-between', color: 'var(--fg-3)', marginTop: 28 }}>
            <span className="cn" style={{ fontSize: 18 }}>fine-tuning</span>
            <span className="cn" style={{ fontSize: 18 }}>vector search</span>
          </div>
        </div>
      </Stage>
      <Params rows={[
        { k: 'AXIS', v: '0 – 1 · 11 个 tick · 5n 主刻度' },
        { k: 'MARKER', v: '倒三角 · accent · 上方 mono 标签' },
        { k: 'POLES', v: '左 fg · 右 accent meta · 强调右极' },
        { k: 'USE', v: '"X 在 A 和 B 之间偏哪边" 类概念' },
      ]} />
    </SubSec>
  );
}

/* ---------- E · Iceberg ---------- */
function Iceberg() {
  return (
    <SubSec name="冰山 · Iceberg" tag="VISIBLE / HIDDEN">
      <Stage pattern="dot" label="● B-ROLL" labelR="05.E">
        <div style={{ position: 'absolute', inset: '12% 8%', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 32, alignItems: 'stretch' }}>
          {/* 左侧 SVG 冰山 */}
          <div style={{ position: 'relative', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <svg viewBox="0 0 200 200" width="100%" style={{ maxWidth: 320 }}>
              {/* 水面线 */}
              <line x1="0" y1="80" x2="200" y2="80" stroke="var(--accent)" strokeWidth="1" strokeDasharray="3 3" />
              <text x="2" y="76" fontSize="6" fill="var(--accent)" fontFamily="var(--f-mono)" letterSpacing="1">— WATERLINE</text>
              {/* 上半（可见） */}
              <polygon points="100,30 130,80 70,80" fill="none" stroke="var(--fg)" strokeWidth="1.2" />
              {/* 下半（隐藏） */}
              <polygon points="55,80 145,80 165,160 130,185 70,185 35,160" fill="rgba(255,255,255,0.04)" stroke="var(--fg-3)" strokeWidth="1" strokeDasharray="2 3" />
              {/* 指引线 */}
              <line x1="120" y1="55" x2="185" y2="40" stroke="var(--fg-3)" strokeWidth="0.6" />
              <line x1="135" y1="140" x2="190" y2="155" stroke="var(--fg-3)" strokeWidth="0.6" />
              <circle cx="120" cy="55" r="1.2" fill="var(--fg)" />
              <circle cx="135" cy="140" r="1.2" fill="var(--fg-3)" />
            </svg>
          </div>
          {/* 右侧文字标注 */}
          <div style={{ display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 28 }}>
            <div>
              <div className="meta" style={{ color: 'var(--accent)', marginBottom: 10 }}>● 可见 · 10%</div>
              <div className="cn" style={{ fontSize: 32, fontWeight: 800, letterSpacing: '-0.012em', marginBottom: 8 }}>对话界面</div>
              <div className="cn" style={{ fontSize: 22, color: 'var(--fg-2)', lineHeight: 1.5 }}>你看到的输入框和回答</div>
            </div>
            <div style={{ height: 1, background: 'var(--line)' }} />
            <div>
              <div className="meta" style={{ marginBottom: 10 }}>○ 隐藏 · 90%</div>
              <div className="cn" style={{ fontSize: 32, fontWeight: 800, letterSpacing: '-0.012em', marginBottom: 8, color: 'var(--fg-2)' }}>权重 · 训练数据 · RLHF · 推理基建</div>
              <div className="cn" style={{ fontSize: 22, color: 'var(--fg-3)', lineHeight: 1.5 }}>真正决定回答质量的部分</div>
            </div>
          </div>
        </div>
      </Stage>
      <Params rows={[
        { k: 'WATERLINE', v: 'accent 虚线 + WATERLINE 标签' },
        { k: 'ABOVE', v: '实线 · 10% 标注 · accent' },
        { k: 'BELOW', v: '虚线 + 轻填充 · 90% · 灰阶' },
        { k: 'USE', v: '"看得见 / 看不见" 比例悬殊型概念' },
      ]} />
    </SubSec>
  );
}

/* ---------- F · Versus ---------- */
function Versus() {
  return (
    <SubSec name="对照 · Versus" tag="A vs B · DELTA">
      <Stage pattern="dot" label="● B-ROLL" labelR="05.F">
        <div style={{ position: 'absolute', inset: '14% 8%', display: 'grid', gridTemplateColumns: '1fr 100px 1fr', alignItems: 'stretch', gap: 0 }}>
          <VsCard side="A" big="预训练" rows={[
            { k: '数据', v: '海量公开语料' },
            { k: '时长', v: '数月 · 数千卡' },
            { k: '产出', v: '通用基础模型' },
          ]} />
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 8 }}>
            <div style={{ height: '100%', width: 1, background: 'var(--line)', position: 'absolute', top: 0 }} />
            <div className="serif" style={{ fontSize: 56, color: 'var(--accent)', background: 'var(--bg)', padding: '4px 12px', position: 'relative', zIndex: 1 }}>vs</div>
          </div>
          <VsCard side="B" accent big="微调" rows={[
            { k: '数据', v: '少量任务数据' },
            { k: '时长', v: '小时 · 单卡' },
            { k: '产出', v: '专业化变体' },
          ]} />
        </div>
      </Stage>
      <Params rows={[
        { k: 'LAYOUT', v: '左右等宽 · 中竖线 + vs serif' },
        { k: 'ROWS', v: '同序键值 · 行行对齐（方便逐行对比）' },
        { k: 'SIDE LABEL', v: '左 fg-3 · 右 accent · A / B' },
        { k: 'USE', v: '两个方案 / 两种概念逐项对比' },
      ]} />
    </SubSec>
  );
}
function VsCard({ side, accent, big, rows }) {
  return (
    <div style={{ background: 'var(--bg-card)', border: `1px solid ${accent ? 'var(--accent)' : 'var(--line)'}`, borderRadius: 8, padding: '28px 32px' }}>
      <div className="meta" style={{ color: accent ? 'var(--accent)' : 'var(--fg-3)', marginBottom: 14 }}>{side}</div>
      <div className="cn" style={{ fontSize: 38, fontWeight: 800, letterSpacing: '-0.012em', marginBottom: 18 }}>{big}</div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
        {rows.map(r => (
          <div key={r.k} style={{ display: 'grid', gridTemplateColumns: '70px 1fr', gap: 16, alignItems: 'baseline', paddingBottom: 8, borderBottom: '1px solid var(--line)' }}>
            <span className="meta">{r.k}</span>
            <span className="cn" style={{ fontSize: 22, color: 'var(--fg-2)' }}>{r.v}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

/* ---------- G · Placeholder ---------- */
function Placeholder() {
  return (
    <SubSec name="占位框 · Placeholder" tag="WHEN YOU LACK AN ASSET">
      <Stage pattern="dot" label="● B-ROLL" labelR="05.G">
        <div style={{ position: 'absolute', inset: '18% 18%', background: 'transparent', border: '1px solid var(--line-2)', borderRadius: 8, display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', backgroundImage: 'repeating-linear-gradient(-45deg, transparent 0, transparent 14px, rgba(255,255,255,0.04) 14px, rgba(255,255,255,0.04) 15px)', position: 'relative' }}>
          <Bracket size={20} color="var(--line-3)" thick={1} />
          <div className="meta" style={{ color: 'var(--accent)', marginBottom: 14 }}>[ DROP HERE ]</div>
          <div className="cn" style={{ fontSize: 38, fontWeight: 800, letterSpacing: '-0.012em' }}>GPT-4 屏幕录像</div>
          <div className="mono" style={{ fontSize: 22, color: 'var(--fg-3)', marginTop: 10 }}>1920 × 1080 · ≤ 8s · prores</div>
        </div>
      </Stage>
      <Params rows={[
        { k: 'BG', v: '45° 斜条纹（4% 白）' },
        { k: 'BORDER', v: '1px line-2 + 四角 bracket' },
        { k: 'LABEL', v: '[ DROP HERE ] mono caps · accent' },
        { k: 'SPEC', v: '尺寸 · 时长 · 编码格式' },
      ]} />
    </SubSec>
  );
}

Object.assign(window, { AbstractSection });
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_BROLL_ABSTRACT_JSX_EC71ED20AA

# video-spec-builder/Full Code/sections/broll-charts.jsx
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/broll-charts.jsx")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/broll-charts.jsx" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_BROLL_CHARTS_JSX_60D7A27226'
/* ================================================================
   sections/broll-charts.jsx — 06 · A 类 · 数据图表 12 款
   line / multi-line / bar / hbar / stacked / area / donut /
   scatter / heatmap / gauge / sparkline / sankey
   ================================================================ */

function ChartsSection() {
  return (
    <Section id="charts" num="06" title="B-roll · 数据图表"
      desc="讲<b>数字 · 趋势 · 占比 · 流量</b>时用。所有图共用一套渲染语法：<em>hairline 坐标轴 · mono 数字 · 单 accent 高亮关键点</em>。每屏最多 1 个主信息 + 2-3 个数据点。">
      <LineChart /><MultiLine /><BarChart /><HBarChart />
      <StackedBar /><AreaChart /><Donut /><Scatter />
      <Heatmap /><Gauge /><Sparkline /><Sankey />
    </Section>
  );
}

/* ── shared axis ── */
function Axis({ xLabels, yMax = 100, yStep = 25, padX = 80, padY = 60, w = 1000, h = 500 }) {
  const ys = [];
  for (let v = 0; v <= yMax; v += yStep) ys.push(v);
  const innerH = h - padY * 2;
  const innerW = w - padX * 2;
  return (
    <g>
      {/* y grid + labels */}
      {ys.map(v => {
        const y = h - padY - (v / yMax) * innerH;
        return (
          <g key={v}>
            <line x1={padX} x2={w - padX} y1={y} y2={y} stroke="rgba(255,255,255,.06)" strokeWidth="1" />
            <text x={padX - 14} y={y + 6} textAnchor="end" fontSize="16" fontFamily="var(--f-mono)" fill="rgba(255,255,255,.42)">{v}</text>
          </g>
        );
      })}
      {/* x labels */}
      {xLabels.map((l, i) => {
        const x = padX + (i / (xLabels.length - 1)) * innerW;
        return <text key={i} x={x} y={h - padY + 30} textAnchor="middle" fontSize="16" fontFamily="var(--f-mono)" letterSpacing="0.08em" fill="rgba(255,255,255,.42)">{l}</text>;
      })}
    </g>
  );
}

/* ── A1 · 折线图 ── */
function LineChart() {
  const pts = [12, 28, 22, 45, 38, 62, 78, 71, 88];
  const labels = ['W1','W2','W3','W4','W5','W6','W7','W8','W9'];
  const padX = 80, padY = 60, w = 1000, h = 500;
  const innerW = w - padX * 2, innerH = h - padY * 2;
  const path = pts.map((v, i) => `${i === 0 ? 'M' : 'L'} ${padX + (i / (pts.length - 1)) * innerW} ${h - padY - (v / 100) * innerH}`).join(' ');
  return (
    <SubSec name="A1 · 折线图 · Line Chart" tag="TREND OVER TIME">
      <Stage pattern="graph" label="● B-ROLL · DATA" labelR="06.A1">
        <div style={{ position: 'absolute', top: '8%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>WEEKLY · ACTIVE USERS</div>
          <div className="cn" style={{ fontSize: 32, fontWeight: 800, marginTop: 6 }}>9 周增长 +633%</div>
        </div>
        <svg viewBox={`0 0 ${w} ${h}`} preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          <Axis xLabels={labels} />
          <path d={path} fill="none" stroke="var(--accent)" strokeWidth="3" strokeLinejoin="round" strokeLinecap="round" />
          {pts.map((v, i) => {
            const x = padX + (i / (pts.length - 1)) * innerW;
            const y = h - padY - (v / 100) * innerH;
            const last = i === pts.length - 1;
            return <g key={i}>
              <circle cx={x} cy={y} r={last ? 8 : 4} fill={last ? 'var(--accent)' : 'var(--bg)'} stroke="var(--accent)" strokeWidth="2" />
              {last && <text x={x + 16} y={y + 6} fontSize="20" fontWeight="800" fontFamily="var(--f-mono)" fill="var(--accent)">{v}</text>}
            </g>;
          })}
        </svg>
      </Stage>
      <Params rows={[
        { k: 'AXIS', v: '1px rgba(255,255,255,.06) hairline' },
        { k: 'LINE', v: '3px accent · round join' },
        { k: 'POINT', v: '4px (常规) · 8px (端点高亮)' },
        { k: 'LABEL', v: '末端标数字 + mono 字体' },
      ]} />
    </SubSec>
  );
}

/* ── A2 · 多线对比 ── */
function MultiLine() {
  const series = [
    { name: 'GPT-4',     data: [22, 38, 45, 58, 64, 71, 78, 82, 86], color: 'var(--accent)' },
    { name: 'Claude 3.5', data: [18, 32, 41, 52, 60, 68, 74, 79, 83], color: 'rgba(255,255,255,.7)' },
    { name: 'Gemini',    data: [15, 24, 30, 38, 44, 50, 55, 58, 62], color: 'rgba(255,255,255,.35)' },
  ];
  const labels = ['1','2','3','4','5','6','7','8','9'];
  const padX = 80, padY = 60, w = 1000, h = 500;
  const innerW = w - padX * 2, innerH = h - padY * 2;
  return (
    <SubSec name="A2 · 多线对比 · Multi-line" tag="MODEL COMPARISON">
      <Stage pattern="graph" label="● B-ROLL · DATA" labelR="06.A2">
        <div style={{ position: 'absolute', top: '8%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>BENCHMARK · MMLU SCORE</div>
          <div className="cn" style={{ fontSize: 32, fontWeight: 800, marginTop: 6 }}>三家模型 9 月成绩</div>
        </div>
        <div style={{ position: 'absolute', top: '8%', right: '6%', display: 'flex', flexDirection: 'column', gap: 10 }}>
          {series.map(s => (
            <div key={s.name} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <span style={{ width: 18, height: 3, background: s.color }} />
              <span className="mono" style={{ fontSize: 16, color: s.color }}>{s.name}</span>
            </div>
          ))}
        </div>
        <svg viewBox={`0 0 ${w} ${h}`} preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          <Axis xLabels={labels} />
          {series.map((s, si) => {
            const path = s.data.map((v, i) => `${i === 0 ? 'M' : 'L'} ${padX + (i / (s.data.length - 1)) * innerW} ${h - padY - (v / 100) * innerH}`).join(' ');
            return <path key={si} d={path} fill="none" stroke={s.color} strokeWidth={si === 0 ? 3 : 2} strokeLinejoin="round" />;
          })}
        </svg>
      </Stage>
      <Params rows={[
        { k: 'HIERARCHY', v: '主线 accent 3px · 次线 70% 白 2px · 三线 35% 白 2px' },
        { k: 'LEGEND', v: '右上角 · 18px 横杠 + mono 名' },
        { k: 'RULE', v: '<b>最多 3 条线</b> · 4 条以上拆图' },
      ]} />
    </SubSec>
  );
}

/* ── A3 · 柱形图 ── */
function BarChart() {
  const data = [
    { l: 'JAN', v: 38 }, { l: 'FEB', v: 52 }, { l: 'MAR', v: 41 },
    { l: 'APR', v: 67 }, { l: 'MAY', v: 84 }, { l: 'JUN', v: 72 },
  ];
  const max = 100;
  return (
    <SubSec name="A3 · 柱形图 · Bar Chart" tag="DISCRETE QUANTITIES">
      <Stage pattern="graph" label="● B-ROLL · DATA" labelR="06.A3">
        <div style={{ position: 'absolute', top: '8%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>MONTHLY · API CALLS (M)</div>
          <div className="cn" style={{ fontSize: 32, fontWeight: 800, marginTop: 6 }}>5 月峰值 84M</div>
        </div>
        <div style={{ position: 'absolute', inset: '34% 8% 14% 8%', display: 'flex', alignItems: 'flex-end', gap: 24 }}>
          {data.map((d, i) => {
            const hot = d.v === Math.max(...data.map(x => x.v));
            return (
              <div key={i} style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', height: '100%' }}>
                <div className="mono" style={{ fontSize: 18, fontWeight: 600, color: hot ? 'var(--accent)' : 'var(--fg-2)', marginBottom: 8 }}>{d.v}</div>
                <div style={{ width: '100%', flex: 1, display: 'flex', alignItems: 'flex-end' }}>
                  <div style={{ width: '100%', height: `${(d.v / max) * 100}%`, background: hot ? 'var(--accent)' : 'rgba(255,255,255,.18)', borderRadius: '2px 2px 0 0' }} />
                </div>
                <div className="meta" style={{ marginTop: 14, color: hot ? 'var(--accent)' : 'var(--fg-3)' }}>{d.l}</div>
              </div>
            );
          })}
        </div>
      </Stage>
      <Params rows={[
        { k: 'BAR', v: '默认 18% 白 · 峰值 accent' },
        { k: 'GAP', v: '24px · 不超过柱宽 50%' },
        { k: 'VALUE', v: '柱顶 mono · 峰值字色 accent' },
        { k: 'RADIUS', v: '顶部 2px (柔化)' },
      ]} />
    </SubSec>
  );
}

/* ── A4 · 横向条形 ── */
function HBarChart() {
  const data = [
    { l: 'GitHub Copilot', v: 92 },
    { l: 'ChatGPT',        v: 88 },
    { l: 'Cursor',         v: 74 },
    { l: 'Claude Code',    v: 68 },
    { l: 'Windsurf',       v: 41 },
  ];
  return (
    <SubSec name="A4 · 横向条形 · H-Bar" tag="RANKING">
      <Stage pattern="graph" label="● B-ROLL · DATA" labelR="06.A4">
        <div style={{ position: 'absolute', top: '8%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>2025 DEV TOOL ADOPTION %</div>
          <div className="cn" style={{ fontSize: 32, fontWeight: 800, marginTop: 6 }}>开发者用得最多的 AI 工具</div>
        </div>
        <div style={{ position: 'absolute', inset: '30% 8% 10% 8%', display: 'flex', flexDirection: 'column', gap: 18 }}>
          {data.map((d, i) => (
            <div key={i} style={{ display: 'grid', gridTemplateColumns: '180px 1fr 60px', alignItems: 'center', gap: 18 }}>
              <div className="cn" style={{ fontSize: 18, fontWeight: 600, color: i === 0 ? 'var(--fg)' : 'var(--fg-2)' }}>{d.l}</div>
              <div style={{ height: 18, background: 'rgba(255,255,255,.05)', position: 'relative' }}>
                <div style={{ width: `${d.v}%`, height: '100%', background: i === 0 ? 'var(--accent)' : 'rgba(255,255,255,.22)' }} />
              </div>
              <div className="mono" style={{ fontSize: 18, fontWeight: 600, color: i === 0 ? 'var(--accent)' : 'var(--fg-2)', textAlign: 'right' }}>{d.v}%</div>
            </div>
          ))}
        </div>
      </Stage>
      <Params rows={[
        { k: 'LAYOUT', v: '3 列：标签 / 条 / 数值' },
        { k: 'SORT', v: '降序 · 第一名 accent' },
        { k: 'BAR HEIGHT', v: '18px (粗壮便于看清)' },
        { k: 'TRACK', v: '5% 白底打底 (空槽可见)' },
      ]} />
    </SubSec>
  );
}

/* ── A5 · 堆叠条/柱 ── */
function StackedBar() {
  const months = [
    { l: 'Q1', segs: [42, 28, 18] },
    { l: 'Q2', segs: [58, 31, 22] },
    { l: 'Q3', segs: [71, 38, 27] },
    { l: 'Q4', segs: [88, 42, 34] },
  ];
  const colors = ['var(--accent)', 'rgba(255,255,255,.55)', 'rgba(255,255,255,.22)'];
  const names = ['Inference', 'Training', 'Storage'];
  return (
    <SubSec name="A5 · 堆叠柱 · Stacked" tag="COMPOSITION OVER TIME">
      <Stage pattern="graph" label="● B-ROLL · DATA" labelR="06.A5">
        <div style={{ position: 'absolute', top: '8%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>COMPUTE COST · $M</div>
          <div className="cn" style={{ fontSize: 32, fontWeight: 800, marginTop: 6 }}>四季度构成变化</div>
        </div>
        <div style={{ position: 'absolute', top: '8%', right: '6%', display: 'flex', flexDirection: 'column', gap: 10 }}>
          {names.map((n, i) => (
            <div key={n} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <span style={{ width: 14, height: 14, background: colors[i] }} />
              <span className="mono" style={{ fontSize: 16, color: 'var(--fg-2)' }}>{n}</span>
            </div>
          ))}
        </div>
        <div style={{ position: 'absolute', inset: '36% 8% 14% 8%', display: 'flex', alignItems: 'flex-end', gap: 36 }}>
          {months.map((m, i) => {
            const total = m.segs.reduce((s, v) => s + v, 0);
            const max = 180;
            return (
              <div key={i} style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                <div className="mono" style={{ fontSize: 18, fontWeight: 600, color: 'var(--fg)', marginBottom: 8 }}>${total}</div>
                <div style={{ width: '100%', height: 220, display: 'flex', flexDirection: 'column-reverse' }}>
                  {m.segs.map((s, si) => (
                    <div key={si} style={{ height: `${(s / max) * 100}%`, background: colors[si] }} />
                  ))}
                </div>
                <div className="meta" style={{ marginTop: 14 }}>{m.l}</div>
              </div>
            );
          })}
        </div>
      </Stage>
      <Params rows={[
        { k: 'COLOR ORDER', v: '主项 accent · 次项 55% 白 · 三项 22% 白' },
        { k: 'TOTAL', v: '柱顶 mono · 累计值' },
        { k: 'STACK', v: '主项<b>放底部</b>视觉锚定' },
      ]} />
    </SubSec>
  );
}

/* ── A6 · 面积图 ── */
function AreaChart() {
  const pts = [10, 18, 28, 22, 38, 52, 48, 68, 84];
  const labels = ['1','2','3','4','5','6','7','8','9'];
  const padX = 80, padY = 60, w = 1000, h = 500;
  const innerW = w - padX * 2, innerH = h - padY * 2;
  const pathLine = pts.map((v, i) => `${i === 0 ? 'M' : 'L'} ${padX + (i / (pts.length - 1)) * innerW} ${h - padY - (v / 100) * innerH}`).join(' ');
  const pathFill = pathLine + ` L ${w - padX} ${h - padY} L ${padX} ${h - padY} Z`;
  return (
    <SubSec name="A6 · 面积图 · Area" tag="ACCUMULATED VOLUME">
      <Stage pattern="graph" label="● B-ROLL · DATA" labelR="06.A6">
        <div style={{ position: 'absolute', top: '8%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>CONTEXT WINDOW · K TOKENS</div>
          <div className="cn" style={{ fontSize: 32, fontWeight: 800, marginTop: 6 }}>模型上下文增长曲线</div>
        </div>
        <svg viewBox={`0 0 ${w} ${h}`} preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          <Axis xLabels={labels} />
          <defs>
            <linearGradient id="areaGrad" x1="0" x2="0" y1="0" y2="1">
              <stop offset="0%" stopColor="var(--accent)" stopOpacity="0.42" />
              <stop offset="100%" stopColor="var(--accent)" stopOpacity="0" />
            </linearGradient>
          </defs>
          <path d={pathFill} fill="url(#areaGrad)" />
          <path d={pathLine} fill="none" stroke="var(--accent)" strokeWidth="3" />
        </svg>
      </Stage>
      <Params rows={[
        { k: 'FILL', v: 'accent 42% → 0% 渐变 (唯一允许的渐变)' },
        { k: 'STROKE', v: '顶线 3px accent' },
        { k: 'USE', v: '强调"累积量 / 容量"' },
      ]} />
    </SubSec>
  );
}

/* ── A7 · 环形图 ── */
function Donut() {
  const data = [
    { l: 'Retrieval', v: 52, c: 'var(--accent)' },
    { l: 'Generate',  v: 28, c: 'rgba(255,255,255,.65)' },
    { l: 'Rank',      v: 14, c: 'rgba(255,255,255,.32)' },
    { l: 'Other',     v: 6,  c: 'rgba(255,255,255,.14)' },
  ];
  const r = 140, cx = 160, cy = 160, stroke = 36;
  const C = 2 * Math.PI * r;
  let acc = 0;
  return (
    <SubSec name="A7 · 环形图 · Donut" tag="PROPORTION (≤ 4 SLICES)">
      <Stage pattern="graph" label="● B-ROLL · DATA" labelR="06.A7">
        <div style={{ position: 'absolute', inset: 0, display: 'grid', gridTemplateColumns: '1fr 1fr', alignItems: 'center', padding: '6% 8%' }}>
          <div style={{ position: 'relative', width: 320, height: 320 }}>
            <svg viewBox="0 0 320 320">
              {data.map((d, i) => {
                const len = (d.v / 100) * C;
                const dasharray = `${len} ${C - len}`;
                const offset = -acc;
                acc += len;
                return <circle key={i} cx={cx} cy={cy} r={r} fill="none" stroke={d.c} strokeWidth={stroke} strokeDasharray={dasharray} strokeDashoffset={offset} transform={`rotate(-90 ${cx} ${cy})`} />;
              })}
            </svg>
            <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
              <div className="mono" style={{ fontSize: 56, fontWeight: 800, color: 'var(--accent)' }}>52%</div>
              <div className="meta" style={{ marginTop: 6 }}>RETRIEVAL</div>
            </div>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
            <div className="meta" style={{ color: 'var(--accent)', marginBottom: 6 }}>LATENCY BUDGET BREAKDOWN</div>
            {data.map((d, i) => (
              <div key={i} style={{ display: 'grid', gridTemplateColumns: '24px 1fr 60px', alignItems: 'center', gap: 14 }}>
                <span style={{ width: 18, height: 18, background: d.c }} />
                <div className="cn" style={{ fontSize: 20, fontWeight: i === 0 ? 800 : 400, color: i === 0 ? 'var(--fg)' : 'var(--fg-2)' }}>{d.l}</div>
                <div className="mono" style={{ fontSize: 20, fontWeight: 600, color: i === 0 ? 'var(--accent)' : 'var(--fg-2)', textAlign: 'right' }}>{d.v}%</div>
              </div>
            ))}
          </div>
        </div>
      </Stage>
      <Params rows={[
        { k: 'RING', v: '36px stroke · 半径 140' },
        { k: 'CENTER', v: '主项数字 mono 800 · 56px · accent' },
        { k: 'LEGEND', v: '右栏 3 列：色块 / 名 / 数值' },
        { k: 'RULE', v: '<b>≤ 4 块</b>，多了换柱形' },
      ]} />
    </SubSec>
  );
}

/* ── A8 · 散点图 ── */
function Scatter() {
  // x = cost (0-100), y = quality (0-100), size = adoption
  const pts = [
    { x: 22, y: 38, r: 10, l: 'A', dim: true },
    { x: 35, y: 56, r: 14, l: 'B', dim: true },
    { x: 48, y: 72, r: 22, l: 'C', dim: true },
    { x: 68, y: 88, r: 28, l: 'D' }, // hot
    { x: 82, y: 78, r: 16, l: 'E', dim: true },
    { x: 28, y: 22, r: 8,  l: 'F', dim: true },
    { x: 58, y: 48, r: 12, l: 'G', dim: true },
  ];
  const padX = 90, padY = 70, w = 1000, h = 500;
  const innerW = w - padX * 2, innerH = h - padY * 2;
  return (
    <SubSec name="A8 · 散点图 · Scatter" tag="CORRELATION / DISTRIBUTION">
      <Stage pattern="graph" label="● B-ROLL · DATA" labelR="06.A8">
        <div style={{ position: 'absolute', top: '8%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>COST × QUALITY · MODEL LANDSCAPE</div>
          <div className="cn" style={{ fontSize: 32, fontWeight: 800, marginTop: 6 }}>模型 D 是甜蜜点</div>
        </div>
        <svg viewBox={`0 0 ${w} ${h}`} preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          <Axis xLabels={['LOW','','','MID','','','HIGH']} />
          <text x={padX - 50} y={h / 2} fontSize="14" fontFamily="var(--f-mono)" letterSpacing="0.16em" fill="rgba(255,255,255,.42)" transform={`rotate(-90 ${padX - 50} ${h / 2})`}>QUALITY →</text>
          {pts.map((p, i) => {
            const cx = padX + (p.x / 100) * innerW;
            const cy = h - padY - (p.y / 100) * innerH;
            return (
              <g key={i}>
                <circle cx={cx} cy={cy} r={p.r} fill={p.dim ? 'rgba(255,255,255,.14)' : 'var(--accent)'} stroke={p.dim ? 'rgba(255,255,255,.32)' : 'var(--accent)'} strokeWidth="1.5" />
                <text x={cx} y={cy + 5} textAnchor="middle" fontSize="14" fontFamily="var(--f-mono)" fontWeight="800" fill={p.dim ? 'var(--fg)' : 'var(--bg)'}>{p.l}</text>
              </g>
            );
          })}
        </svg>
      </Stage>
      <Params rows={[
        { k: 'AXES', v: '双坐标 · 角落注 LOW/HIGH' },
        { k: 'POINT SIZE', v: '映射第三维度（如采用量）' },
        { k: 'HIGHLIGHT', v: '主点 accent · 其余 14% 白填' },
      ]} />
    </SubSec>
  );
}

/* ── A9 · 热力图 ── */
function Heatmap() {
  const rows = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
  const cols = ['0','3','6','9','12','15','18','21'];
  // 7x8 grid intensity 0-100
  const grid = rows.map((_, r) => cols.map((_, c) => {
    // peak around Tue-Thu / 9-15
    const dr = Math.abs(r - 2.5), dc = Math.abs(c - 4);
    const base = Math.max(0, 100 - dr * 18 - dc * 14);
    return Math.min(100, Math.round(base + (Math.sin(r * c) * 12)));
  }));
  return (
    <SubSec name="A9 · 热力图 · Heatmap" tag="2D INTENSITY">
      <Stage pattern="graph" label="● B-ROLL · DATA" labelR="06.A9">
        <div style={{ position: 'absolute', top: '6%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>API USAGE · WEEKDAY × HOUR</div>
          <div className="cn" style={{ fontSize: 28, fontWeight: 800, marginTop: 6 }}>工作日中午为高峰</div>
        </div>
        <div style={{ position: 'absolute', inset: '32% 8% 10% 8%', display: 'grid', gridTemplateRows: 'repeat(7, 1fr)', gap: 4 }}>
          {grid.map((row, ri) => (
            <div key={ri} style={{ display: 'grid', gridTemplateColumns: '40px repeat(8, 1fr)', gap: 4, alignItems: 'center' }}>
              <div className="meta" style={{ color: 'var(--fg-3)' }}>{rows[ri]}</div>
              {row.map((v, ci) => (
                <div key={ci} title={`${rows[ri]} ${cols[ci]}: ${v}`} style={{
                  aspectRatio: '1.6 / 1',
                  background: v > 70 ? 'var(--accent)' : `rgba(255,255,255,${Math.max(0.04, v / 200)})`,
                  borderRadius: 2,
                }} />
              ))}
            </div>
          ))}
          <div style={{ display: 'grid', gridTemplateColumns: '40px repeat(8, 1fr)', gap: 4, marginTop: 4 }}>
            <div />
            {cols.map(c => <div key={c} className="meta" style={{ textAlign: 'center', color: 'var(--fg-3)' }}>{c}</div>)}
          </div>
        </div>
      </Stage>
      <Params rows={[
        { k: 'CELL', v: '阶梯填色：< 70 灰阶 · ≥ 70 accent' },
        { k: 'GAP', v: '4px · 让格子边界清晰' },
        { k: 'LABELS', v: '行 · 列 mono caps 14px' },
      ]} />
    </SubSec>
  );
}

/* ── A10 · 仪表盘 ── */
function Gauge() {
  const value = 73;
  const startA = -200, endA = 20;  // sweep 220°
  const r = 130, cx = 160, cy = 170, stroke = 22;
  const C = (220 / 360) * 2 * Math.PI * r;
  const filled = (value / 100) * C;
  const arc = (a) => {
    const rad = (a * Math.PI) / 180;
    return [cx + r * Math.cos(rad), cy + r * Math.sin(rad)];
  };
  const [x1, y1] = arc(startA), [x2, y2] = arc(endA);
  return (
    <SubSec name="A10 · 仪表盘 · Gauge" tag="SINGLE METRIC">
      <Stage pattern="graph" label="● B-ROLL · DATA" labelR="06.A10">
        <div style={{ position: 'absolute', inset: 0, display: 'grid', gridTemplateColumns: '1fr 1fr', alignItems: 'center', padding: '6% 10%' }}>
          <div style={{ position: 'relative', width: 340, height: 240 }}>
            <svg viewBox="0 0 340 240">
              <path d={`M ${x1} ${y1} A ${r} ${r} 0 1 1 ${x2} ${y2}`} fill="none" stroke="rgba(255,255,255,.1)" strokeWidth={stroke} strokeLinecap="round" />
              <path d={`M ${x1} ${y1} A ${r} ${r} 0 1 1 ${x2} ${y2}`} fill="none" stroke="var(--accent)" strokeWidth={stroke} strokeLinecap="round" strokeDasharray={`${filled} ${C}`} />
            </svg>
            <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'flex-end', paddingBottom: 14 }}>
              <div className="mono" style={{ fontSize: 72, fontWeight: 800, color: 'var(--accent)', lineHeight: 1 }}>73<span style={{ fontSize: 28, color: 'var(--fg-2)' }}>%</span></div>
              <div className="meta" style={{ marginTop: 8 }}>HEALTHY · TARGET 80%</div>
            </div>
          </div>
          <div>
            <div className="meta" style={{ color: 'var(--accent)', marginBottom: 10 }}>RAG · ANSWER FIDELITY</div>
            <div className="cn" style={{ fontSize: 30, fontWeight: 800, lineHeight: 1.2, marginBottom: 14 }}>距离目标还差 <span style={{ color: 'var(--accent)' }}>7 个点</span></div>
            <div className="cn" style={{ fontSize: 18, color: 'var(--fg-2)', lineHeight: 1.6 }}>本周新版 retrieval 上线后从 64 → 73。<br/>计划下周做 reranker 验证。</div>
          </div>
        </div>
      </Stage>
      <Params rows={[
        { k: 'SWEEP', v: '220° · 起始 -200° → 终止 20°' },
        { k: 'STROKE', v: '22px round cap · 留底色 10% 白' },
        { k: 'NUMBER', v: '72px mono 800 · accent' },
      ]} />
    </SubSec>
  );
}

/* ── A11 · 迷你图 ── */
function Sparkline() {
  const cards = [
    { l: 'DAU',    v: '12.4K', d: '+8.2%', up: true,  pts: [40, 38, 52, 48, 62, 70, 78] },
    { l: 'LATENCY', v: '342ms', d: '-12.4%', up: true,  pts: [78, 82, 70, 58, 52, 48, 42] },
    { l: 'ERROR', v: '0.42%', d: '+0.08', up: false, pts: [22, 18, 28, 32, 28, 38, 42] },
    { l: 'COST',  v: '$3.8K', d: '+2.1%', up: false, pts: [42, 48, 44, 52, 50, 58, 62] },
  ];
  return (
    <SubSec name="A11 · 迷你图 · Sparkline" tag="DENSE METRIC CARDS">
      <Stage pattern="graph" label="● B-ROLL · DATA" labelR="06.A11">
        <div style={{ position: 'absolute', top: '8%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>WEEKLY DASHBOARD</div>
          <div className="cn" style={{ fontSize: 28, fontWeight: 800, marginTop: 6 }}>4 项关键指标</div>
        </div>
        <div style={{ position: 'absolute', inset: '32% 6% 12% 6%', display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16 }}>
          {cards.map((c, i) => {
            const max = Math.max(...c.pts), min = Math.min(...c.pts);
            const W = 200, H = 60;
            const path = c.pts.map((v, j) => `${j === 0 ? 'M' : 'L'} ${(j / (c.pts.length - 1)) * W} ${H - ((v - min) / (max - min)) * H}`).join(' ');
            return (
              <div key={i} style={{ background: 'var(--bg-card)', border: '1px solid var(--line)', borderRadius: 6, padding: 22 }}>
                <div className="meta" style={{ marginBottom: 10 }}>{c.l}</div>
                <div className="mono" style={{ fontSize: 30, fontWeight: 800, color: 'var(--fg)', marginBottom: 4 }}>{c.v}</div>
                <div className="mono" style={{ fontSize: 14, color: c.up ? 'var(--green)' : 'var(--accent)', marginBottom: 14 }}>{c.d}</div>
                <svg viewBox={`0 0 ${W} ${H}`} width="100%" height="60" preserveAspectRatio="none">
                  <path d={path} fill="none" stroke={c.up ? 'var(--green)' : 'var(--accent)'} strokeWidth="2.5" />
                </svg>
              </div>
            );
          })}
        </div>
      </Stage>
      <Params rows={[
        { k: 'CARD', v: '1px hairline · 22px padding · 6px radius' },
        { k: 'METRIC', v: 'mono 30/800 主数 + 14px delta' },
        { k: 'LINE', v: '2.5px · 颜色映射趋势 (绿=好 / 橙=糟)' },
      ]} />
    </SubSec>
  );
}

/* ── A12 · Sankey 流图 ── */
function Sankey() {
  // 3 sources -> 2 mid -> 1 sink, simplified rectangles + bezier
  const w = 1000, h = 460;
  const cols = [
    { x: 80,  nodes: [{ y: 80, h: 140, l: '搜索 · 56%' }, { y: 240, h: 80, l: '社交 · 24%' }, { y: 340, h: 60, l: '直接 · 20%' }] },
    { x: 470, nodes: [{ y: 80, h: 180, l: '试用 · 65%' }, { y: 280, h: 120, l: '流失 · 35%' }] },
    { x: 860, nodes: [{ y: 80, h: 220, l: '留存 · 28%' }] },
  ];
  const flows = [
    { a: [0, 0], b: [1, 0], w: 100, hot: true },
    { a: [0, 0], b: [1, 1], w: 40 },
    { a: [0, 1], b: [1, 0], w: 50, hot: true },
    { a: [0, 1], b: [1, 1], w: 30 },
    { a: [0, 2], b: [1, 0], w: 30, hot: true },
    { a: [0, 2], b: [1, 1], w: 30 },
    { a: [1, 0], b: [2, 0], w: 180, hot: true },
  ];
  const NW = 18;
  const flowPath = (f) => {
    const A = cols[f.a[0]].nodes[f.a[1]];
    const B = cols[f.b[0]].nodes[f.b[1]];
    const x1 = cols[f.a[0]].x + NW, x2 = cols[f.b[0]].x;
    const y1 = A.y + A.h / 2, y2 = B.y + B.h / 2;
    const mx = (x1 + x2) / 2;
    return `M ${x1} ${y1 - f.w / 2} C ${mx} ${y1 - f.w / 2}, ${mx} ${y2 - f.w / 2}, ${x2} ${y2 - f.w / 2} L ${x2} ${y2 + f.w / 2} C ${mx} ${y2 + f.w / 2}, ${mx} ${y1 + f.w / 2}, ${x1} ${y1 + f.w / 2} Z`;
  };
  return (
    <SubSec name="A12 · Sankey 流图" tag="FLOW DISTRIBUTION">
      <Stage pattern="graph" label="● B-ROLL · DATA" labelR="06.A12">
        <div style={{ position: 'absolute', top: '6%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>USER ACQUISITION FUNNEL</div>
          <div className="cn" style={{ fontSize: 28, fontWeight: 800, marginTop: 6 }}>10,000 流量到 28% 留存</div>
        </div>
        <svg viewBox={`0 0 ${w} ${h}`} preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: '26% 0 0 0', width: '100%', height: '74%' }}>
          {flows.map((f, i) => (
            <path key={i} d={flowPath(f)} fill={f.hot ? 'var(--accent)' : 'rgba(255,255,255,.12)'} opacity={f.hot ? 0.32 : 0.42} />
          ))}
          {cols.map((c, ci) => c.nodes.map((n, ni) => {
            const hot = ci === 2 || (ci === 0) || (ci === 1 && ni === 0);
            return (
              <g key={ci + '-' + ni}>
                <rect x={c.x} y={n.y} width={NW} height={n.h} fill={hot ? 'var(--accent)' : 'var(--fg-2)'} />
                <text x={ci === 2 ? c.x - 14 : c.x + NW + 14} y={n.y + n.h / 2 + 6} fontSize="18" fontWeight="600" fontFamily="var(--f-cn)" fill={hot ? 'var(--accent)' : 'var(--fg)'} textAnchor={ci === 2 ? 'end' : 'start'}>{n.l}</text>
              </g>
            );
          }))}
        </svg>
      </Stage>
      <Params rows={[
        { k: 'NODE', v: '18px 宽矩形 · accent / 62% 白' },
        { k: 'FLOW', v: 'bezier · accent 32% / 白 42% opacity' },
        { k: 'WIDTH', v: '映射流量大小' },
        { k: 'USE', v: '讲漏斗 / 转化 / 资源分配' },
      ]} />
    </SubSec>
  );
}

Object.assign(window, { ChartsSection });
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_BROLL_CHARTS_JSX_60D7A27226

# video-spec-builder/Full Code/sections/broll-flows.jsx
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/broll-flows.jsx")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/broll-flows.jsx" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_BROLL_FLOWS_JSX_002E029590'
/* ================================================================
   sections/broll-flows.jsx — 07 · B 类 · 流程图 8 款
   branching · decision-tree · state-machine · sequence ·
   swimlane · fork-join · loop · complex-flow
   ================================================================ */

function FlowsSection() {
  return (
    <Section id="flows" num="07" title="B-roll · 流程图"
      desc="讲<b>步骤 · 决策 · 状态 · 协同</b>时用。共用语法：<em>hairline 1px 连线 · 12px 端三角箭头 · 节点 6px 圆角 · mono 标签 caps</em>。复杂度递增：单线 → 分支 → 状态 → 多角色。">
      <ComplexFlow /><Branching /><DecisionTree /><StateMachine />
      <Sequence /><Swimlane /><ForkJoin /><LoopFlow />
    </Section>
  );
}

/* shared atoms */
function FNode({ x, y, w = 200, h = 72, label, sub, hot, kind = 'rect' }) {
  const fill = hot ? 'var(--accent)' : 'var(--bg-card)';
  const stroke = hot ? 'var(--accent)' : 'var(--line-2)';
  const tColor = hot ? 'var(--bg)' : 'var(--fg)';
  const sColor = hot ? 'rgba(0,0,0,.55)' : 'var(--fg-3)';
  const fontFamily = 'var(--f-cn)';
  if (kind === 'diamond') {
    return (
      <g>
        <polygon points={`${x + w / 2},${y} ${x + w},${y + h / 2} ${x + w / 2},${y + h} ${x},${y + h / 2}`} fill={fill} stroke={stroke} strokeWidth="1.25" />
        <text x={x + w / 2} y={y + h / 2 + 6} textAnchor="middle" fontFamily={fontFamily} fontSize="18" fontWeight="700" fill={tColor}>{label}</text>
      </g>
    );
  }
  if (kind === 'circle') {
    const r = h / 2;
    return (
      <g>
        <circle cx={x + w / 2} cy={y + r} r={r} fill={fill} stroke={stroke} strokeWidth="1.25" />
        <text x={x + w / 2} y={y + r + 6} textAnchor="middle" fontFamily={fontFamily} fontSize="18" fontWeight="700" fill={tColor}>{label}</text>
      </g>
    );
  }
  return (
    <g>
      <rect x={x} y={y} width={w} height={h} rx="4" fill={fill} stroke={stroke} strokeWidth="1.25" />
      {/* 左侧 accent rail (仅非 hot) */}
      {!hot && <rect x={x} y={y} width="3" height={h} fill="var(--accent)" opacity="0.4" />}
      {sub && <text x={x + 16} y={y + 24} fontFamily="var(--f-mono)" fontSize="11" letterSpacing="0.18em" fill={sColor}>{sub}</text>}
      <text x={x + 16} y={y + (sub ? 56 : h / 2 + 7)} fontFamily={fontFamily} fontSize="19" fontWeight="700" fill={tColor} letterSpacing="-0.005em">{label}</text>
    </g>
  );
}

function FArrow({ x1, y1, x2, y2, hot, dashed, label }) {
  const c = hot ? 'var(--accent)' : 'var(--line-3)';
  const dx = x2 - x1, dy = y2 - y1;
  const len = Math.sqrt(dx * dx + dy * dy);
  const ux = dx / len, uy = dy / len;
  const tipX = x2 - ux * 10, tipY = y2 - uy * 10;
  // 10px triangle arrow at tip (open V-style)
  const ax1 = tipX - uy * 4, ay1 = tipY + ux * 4;
  const ax2 = tipX + uy * 4, ay2 = tipY - ux * 4;
  return (
    <g>
      <line x1={x1} y1={y1} x2={tipX} y2={tipY} stroke={c} strokeWidth="1.25" strokeDasharray={dashed ? '4 4' : undefined} />
      <polygon points={`${x2},${y2} ${ax1},${ay1} ${ax2},${ay2}`} fill={c} />
      {label && (
        <g>
          <rect x={(x1 + x2) / 2 - 28} y={(y1 + y2) / 2 - 18} width="56" height="16" fill="var(--bg)" rx="2" />
          <text x={(x1 + x2) / 2} y={(y1 + y2) / 2 - 6} textAnchor="middle" fontFamily="var(--f-mono)" fontSize="11" letterSpacing="0.18em" fill={hot ? 'var(--accent)' : 'var(--fg-3)'}>{label}</text>
        </g>
      )}
    </g>
  );
}

/* ── B1 · 复杂流程图（showcase 升级版） ── */
function ComplexFlow() {
  const stages = [
    { x: 60,   l: '用户提问',   s: '01 QUERY',    t: '12 ms' },
    { x: 250,  l: '改写检索词', s: '02 REWRITE',  t: '48 ms' },
    { x: 440,  l: '向量检索',   s: '03 RETRIEVE', t: '220 ms', hot: true },
    { x: 630,  l: '重排筛选',   s: '04 RERANK',   t: '180 ms', hot: true },
    { x: 820,  l: '组装上下文', s: '05 COMPOSE',  t: '8 ms' },
    { x: 1010, l: '生成答案',   s: '06 GENERATE', t: '1.2 s' },
    { x: 1200, l: '引用对齐',   s: '07 CITE',     t: '34 ms' },
  ];
  return (
    <SubSec name="B1 · 复杂流程 · Multi-step" tag="EXTENDED LINEAR FLOW">
      <Stage pattern="dot" label="● B-ROLL · FLOW" labelR="07.B1">
        {/* 头部：左标题 / 右元数据 */}
        <div style={{ position: 'absolute', top: '6%', left: '5%', right: '5%', display: 'flex', alignItems: 'baseline', justifyContent: 'space-between' }}>
          <div>
            <div className="mono" style={{ fontSize: 11, letterSpacing: '0.2em', color: 'var(--accent)' }}>● PIPELINE · 7 STAGES</div>
            <div className="cn" style={{ fontSize: 30, fontWeight: 800, marginTop: 6, letterSpacing: '-0.01em' }}>
              RAG · 从问题到<span className="serif" style={{ fontWeight: 400, fontStyle: 'italic', color: 'var(--accent)' }}>引用</span>对齐
            </div>
          </div>
          <div style={{ textAlign: 'right' }}>
            <div className="mono" style={{ fontSize: 11, letterSpacing: '0.2em', color: 'var(--fg-3)' }}>P50 LATENCY · 1.7 S</div>
            <div className="mono" style={{ fontSize: 11, letterSpacing: '0.2em', color: 'var(--fg-3)', marginTop: 4 }}>CORE · STAGE 03-04</div>
          </div>
        </div>
        <svg viewBox="0 0 1400 700" preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          {/* 上下导轨 */}
          <line x1="60" y1="260" x2="1340" y2="260" stroke="var(--line)" strokeWidth="1" strokeDasharray="2 6" />
          <line x1="60" y1="480" x2="1340" y2="480" stroke="var(--line)" strokeWidth="1" strokeDasharray="2 6" />
          {/* 节点 */}
          {stages.map((n, i, a) => (
            <g key={i}>
              <FNode x={n.x} y={310} w={170} h={108} label={n.l} sub={n.s} hot={n.hot} />
              {/* 上方 tick + 编号 */}
              <line x1={n.x + 85} y1={260} x2={n.x + 85} y2={300} stroke={n.hot ? 'var(--accent)' : 'var(--line-2)'} strokeWidth="1.5" />
              <text x={n.x + 85} y={244} textAnchor="middle" fontFamily="var(--f-mono)" fontSize="11" letterSpacing="0.2em" fill="var(--fg-3)">T+{i + 1}</text>
              {/* 下方耗时 */}
              <text x={n.x + 85} y={448} textAnchor="middle" fontFamily="var(--f-mono)" fontSize="13" fontWeight="600" fill={n.hot ? 'var(--accent)' : 'var(--fg-2)'}>{n.t}</text>
              <text x={n.x + 85} y={466} textAnchor="middle" fontFamily="var(--f-mono)" fontSize="10" letterSpacing="0.16em" fill="var(--fg-3)">LAT</text>
              {i < a.length - 1 && <FArrow x1={n.x + 170} y1={364} x2={a[i + 1].x} y2={364} hot={n.hot && a[i + 1].hot} />}
            </g>
          ))}
          {/* 高亮 cluster */}
          <rect x="430" y="288" width="380" height="152" rx="8" fill="none" stroke="var(--accent)" strokeWidth="1.5" strokeDasharray="3 5" opacity="0.7" />
          <rect x="535" y="278" width="170" height="20" fill="var(--bg)" />
          <text x="620" y="292" textAnchor="middle" fontFamily="var(--f-mono)" fontSize="12" letterSpacing="0.2em" fill="var(--accent)">★ CORE RETRIEVAL</text>
          {/* 底部 hairline */}
          <line x1="60" y1="620" x2="1340" y2="620" stroke="var(--line)" strokeWidth="1" />
          <text x="60"   y="650" fontFamily="var(--f-mono)" fontSize="11" letterSpacing="0.2em" fill="var(--fg-3)">SOLID = SYNC</text>
          <text x="260"  y="650" fontFamily="var(--f-mono)" fontSize="11" letterSpacing="0.2em" fill="var(--fg-3)">DASHED = ASYNC</text>
          <text x="1340" y="650" textAnchor="end" fontFamily="var(--f-mono)" fontSize="11" letterSpacing="0.2em" fill="var(--fg-3)">FIG · 07.B1</text>
        </svg>
      </Stage>
      <Params rows={[
        { k: 'NODE',    v: '170×108 · mono sub + 中文 label · hairline' },
        { k: 'CHROME',  v: '上 tick+T+N · 下 latency · 双虚线导轨' },
        { k: 'CLUSTER', v: '虚线框 + 反白标签 (圈出重点段)' },
        { k: 'HOT',     v: '高亮段 fill accent · 同时点亮 tick / latency' },
      ]} />
    </SubSec>
  );
}

/* ── B2 · 分支流程 ── */
function Branching() {
  return (
    <SubSec name="B2 · 分支流程 · Branching" tag="IF / ELSE">
      <Stage pattern="dot" label="● B-ROLL · FLOW" labelR="07.B2">
        <svg viewBox="0 0 1200 620" preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          <FNode x={500} y={40}  w={200} h={72} label="收到请求" sub="START" />
          <FNode x={460} y={210} w={280} h={88} label="缓存命中？" kind="diamond" />
          <FNode x={120} y={400} w={240} h={72} label="返回缓存" sub="HIT · YES" hot />
          <FNode x={840} y={400} w={240} h={72} label="调用模型" sub="MISS · NO" />
          <FNode x={840} y={530} w={240} h={64} label="写入缓存" sub="UPDATE" />
          <FArrow x1={600} y1={112} x2={600} y2={210} />
          <FArrow x1={460} y1={254} x2={240} y2={400} label="YES" hot />
          <FArrow x1={740} y1={254} x2={960} y2={400} label="NO" />
          <FArrow x1={960} y1={472} x2={960} y2={530} />
        </svg>
      </Stage>
      <Params rows={[
        { k: 'DECISION', v: '菱形节点 · 中心问句' },
        { k: 'LABEL', v: 'YES / NO 标在线中点 mono caps' },
        { k: 'PATH', v: '主路径 (常态/成功) accent' },
      ]} />
    </SubSec>
  );
}

/* ── B3 · 决策树 ── */
function DecisionTree() {
  return (
    <SubSec name="B3 · 决策树 · Decision Tree" tag="MULTI-LEVEL JUDGMENT">
      <Stage pattern="dot" label="● B-ROLL · FLOW" labelR="07.B3">
        <div style={{ position: 'absolute', top: '6%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>SHOULD I USE RAG?</div>
        </div>
        <svg viewBox="0 0 1400 640" preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          {/* root */}
          <FNode x={580} y={50}  w={240} h={80} label="数据私有？" kind="diamond" />
          {/* level 2 */}
          <FNode x={280} y={240} w={240} h={80} label="更新频繁？" kind="diamond" />
          <FNode x={880} y={240} w={240} h={80} label="知识截止够？" kind="diamond" />
          {/* leaves */}
          <FNode x={40}  y={460} w={200} h={64} label="RAG ✓" hot />
          <FNode x={300} y={460} w={200} h={64} label="微调" />
          <FNode x={620} y={460} w={200} h={64} label="联网检索" />
          <FNode x={900} y={460} w={200} h={64} label="原生 LLM" />
          {/* arrows */}
          <FArrow x1={700} y1={130} x2={400} y2={240} label="YES" hot />
          <FArrow x1={700} y1={130} x2={1000} y2={240} label="NO" />
          <FArrow x1={360} y1={320} x2={140} y2={460} label="YES" hot />
          <FArrow x1={440} y1={320} x2={400} y2={460} label="NO" />
          <FArrow x1={960} y1={320} x2={720} y2={460} label="NO" />
          <FArrow x1={1040} y1={320} x2={1000} y2={460} label="YES" />
        </svg>
      </Stage>
      <Params rows={[
        { k: 'TREE', v: '根 → 决策菱形 → 叶矩形' },
        { k: 'LEAF', v: '终端节点宽 200 矮 · 推荐项 accent' },
        { k: 'EDGE', v: '主推荐路径 全程 accent 高亮' },
      ]} />
    </SubSec>
  );
}

/* ── B4 · 状态机 ── */
function StateMachine() {
  return (
    <SubSec name="B4 · 状态机 · State Machine" tag="STATES WITH TRANSITIONS">
      <Stage pattern="dot" label="● B-ROLL · FLOW" labelR="07.B4">
        <div style={{ position: 'absolute', top: '6%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>AGENT STATE MACHINE</div>
        </div>
        <svg viewBox="0 0 1300 640" preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          <FNode x={100} y={260} w={180} h={120} label="IDLE" kind="circle" />
          <FNode x={500} y={120} w={180} h={120} label="THINKING" kind="circle" hot />
          <FNode x={1000} y={260} w={180} h={120} label="ACTING" kind="circle" />
          <FNode x={500} y={420} w={180} h={120} label="WAITING" kind="circle" />
          <FArrow x1={280} y1={320} x2={500} y2={180} label="INVOKE" hot />
          <FArrow x1={680} y1={180} x2={1000} y2={320} label="PLAN" hot />
          <FArrow x1={1000} y1={320} x2={680} y2={480} label="CALL" />
          <FArrow x1={680} y1={480} x2={500} y2={480} dashed label="RESULT" />
          <FArrow x1={500} y1={480} x2={280} y2={320} label="DONE" />
          {/* self-loop on THINKING */}
          <path d="M 590 120 C 550 60, 650 60, 590 120" fill="none" stroke="var(--accent)" strokeWidth="1.5" />
          <text x="590" y="48" textAnchor="middle" fontFamily="var(--f-mono)" fontSize="12" letterSpacing="0.16em" fill="var(--accent)">REFLECT</text>
        </svg>
      </Stage>
      <Params rows={[
        { k: 'STATE', v: '圆形节点 · 名字 mono caps' },
        { k: 'TRANSITION', v: '箭头上方标事件名' },
        { k: 'SELF-LOOP', v: '弧形 · 表示自循环 (reflect / retry)' },
      ]} />
    </SubSec>
  );
}

/* ── B5 · 时序图 ── */
function Sequence() {
  const actors = ['用户', 'Frontend', 'API', 'LLM', 'DB'];
  const aw = 1300, ah = 640;
  const step = aw / (actors.length + 1);
  const calls = [
    { from: 0, to: 1, y: 130, l: 'submit(query)' },
    { from: 1, to: 2, y: 200, l: 'POST /chat' },
    { from: 2, to: 4, y: 270, l: 'embed + search', hot: true },
    { from: 4, to: 2, y: 320, l: 'chunks', dashed: true },
    { from: 2, to: 3, y: 390, l: 'complete()', hot: true },
    { from: 3, to: 2, y: 440, l: 'stream', dashed: true },
    { from: 2, to: 1, y: 500, l: 'SSE response', dashed: true },
    { from: 1, to: 0, y: 560, l: 'render', dashed: true },
  ];
  return (
    <SubSec name="B5 · 时序图 · Sequence" tag="API / INTERACTION TIMELINE">
      <Stage pattern="grid" label="● B-ROLL · FLOW" labelR="07.B5">
        <svg viewBox={`0 0 ${aw} ${ah}`} preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          {actors.map((a, i) => {
            const x = (i + 1) * step;
            return (
              <g key={i}>
                <rect x={x - 70} y={40} width={140} height={48} rx="6" fill="var(--bg-card)" stroke="var(--line-2)" strokeWidth="1.5" />
                <text x={x} y={70} textAnchor="middle" fontFamily="var(--f-cn)" fontSize="18" fontWeight="600" fill="var(--fg)">{a}</text>
                <line x1={x} x2={x} y1={88} y2={ah - 20} stroke="var(--line)" strokeWidth="1" strokeDasharray="4 4" />
              </g>
            );
          })}
          {calls.map((c, i) => {
            const x1 = (c.from + 1) * step;
            const x2 = (c.to + 1) * step;
            return <FArrow key={i} x1={x1} y1={c.y} x2={x2} y2={c.y} hot={c.hot} dashed={c.dashed} label={c.l} />;
          })}
        </svg>
      </Stage>
      <Params rows={[
        { k: 'ACTOR', v: '顶部矩形 · 下垂虚线为生命线' },
        { k: 'CALL', v: '实线 = 同步请求 · 虚线 = 响应 / 异步' },
        { k: 'HOT', v: '关键调用 accent (主路径)' },
      ]} />
    </SubSec>
  );
}

/* ── B6 · 泳道图 ── */
function Swimlane() {
  const lanes = ['用户', 'AI', '人工'];
  const w = 1300, h = 580;
  const laneH = (h - 60) / lanes.length;
  const steps = [
    { lane: 0, x: 60,   l: '上传图片', s: 'INPUT' },
    { lane: 1, x: 280,  l: '自动标注', s: 'AUTO-LABEL', hot: true },
    { lane: 1, x: 500,  l: '置信度<0.7?', s: 'CHECK', kind: 'diamond' },
    { lane: 2, x: 760,  l: '人工复核', s: 'REVIEW', hot: true },
    { lane: 1, x: 1000, l: '回流训练', s: 'FEEDBACK' },
  ];
  const edges = [
    { a: 0, b: 1 }, { a: 1, b: 2 }, { a: 2, b: 3, label: 'YES', hot: true }, { a: 2, b: 4, label: 'NO' }, { a: 3, b: 4 },
  ];
  const cx = (s) => s.x + 100;
  const cy = (s) => 60 + s.lane * laneH + laneH / 2;
  return (
    <SubSec name="B6 · 泳道图 · Swimlane" tag="MULTI-ROLE PROCESS">
      <Stage pattern="dot" label="● B-ROLL · FLOW" labelR="07.B6">
        <svg viewBox={`0 0 ${w} ${h}`} preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          {lanes.map((name, i) => (
            <g key={i}>
              <rect x={0} y={60 + i * laneH} width={w} height={laneH} fill={i % 2 ? 'rgba(255,255,255,.015)' : 'transparent'} stroke="var(--line)" strokeWidth="1" />
              <text x={20} y={60 + i * laneH + 24} fontFamily="var(--f-mono)" fontSize="12" letterSpacing="0.16em" fill="var(--accent)">LANE 0{i + 1}</text>
              <text x={20} y={60 + i * laneH + 50} fontFamily="var(--f-cn)" fontSize="22" fontWeight="800" fill="var(--fg)">{name}</text>
            </g>
          ))}
          {steps.map((s, i) => (
            <FNode key={i} x={s.x + 100} y={cy(s) - 36} w={180} h={72} label={s.l} sub={s.s} hot={s.hot} kind={s.kind} />
          ))}
          {edges.map((e, i) => {
            const sa = steps[e.a], sb = steps[e.b];
            const x1 = sa.x + 100 + 180, y1 = cy(sa);
            const x2 = sb.x + 100, y2 = cy(sb);
            return <FArrow key={i} x1={x1} y1={y1} x2={x2} y2={y2} label={e.label} hot={e.hot} />;
          })}
        </svg>
      </Stage>
      <Params rows={[
        { k: 'LANE', v: '横条 · 左侧 mono 标号 + 中文角色名' },
        { k: 'NODE', v: '位置编码角色 (在哪条泳道 = 谁来做)' },
        { k: 'HANDOFF', v: '跨泳道箭头 = 责任移交' },
      ]} />
    </SubSec>
  );
}

/* ── B7 · 并行 / 汇合 ── */
function ForkJoin() {
  return (
    <SubSec name="B7 · 并行 / 汇合 · Fork-Join" tag="PARALLEL EXECUTION">
      <Stage pattern="dot" label="● B-ROLL · FLOW" labelR="07.B7">
        <svg viewBox="0 0 1300 600" preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          <FNode x={40} y={260} w={200} h={80} label="主控 Agent" sub="ORCHESTRATOR" hot />
          {/* fork bar */}
          <rect x={320} y={290} width={6} height={20} fill="var(--accent)" />
          <line x1={326} y1={300} x2={420} y2={120} stroke="var(--accent)" strokeWidth="1.5" />
          <line x1={326} y1={300} x2={420} y2={300} stroke="var(--accent)" strokeWidth="1.5" />
          <line x1={326} y1={300} x2={420} y2={480} stroke="var(--accent)" strokeWidth="1.5" />
          <text x={300} y={285} fontFamily="var(--f-mono)" fontSize="12" letterSpacing="0.16em" fill="var(--accent)" textAnchor="end">FORK</text>
          {/* parallel workers */}
          <FNode x={440} y={80} w={240} h={80} label="搜索 Agent" sub="WORKER 01" />
          <FNode x={440} y={260} w={240} h={80} label="计算 Agent" sub="WORKER 02" />
          <FNode x={440} y={440} w={240} h={80} label="检索 Agent" sub="WORKER 03" />
          {/* join bar */}
          <line x1={760} y1={120} x2={860} y2={300} stroke="var(--accent)" strokeWidth="1.5" />
          <line x1={760} y1={300} x2={860} y2={300} stroke="var(--accent)" strokeWidth="1.5" />
          <line x1={760} y1={480} x2={860} y2={300} stroke="var(--accent)" strokeWidth="1.5" />
          <rect x={860} y={290} width={6} height={20} fill="var(--accent)" />
          <text x={880} y={285} fontFamily="var(--f-mono)" fontSize="12" letterSpacing="0.16em" fill="var(--accent)">JOIN</text>
          <FArrow x1={866} y1={300} x2={1040} y2={300} />
          <FNode x={1040} y={260} w={220} h={80} label="合并结果" sub="MERGE" hot />
        </svg>
      </Stage>
      <Params rows={[
        { k: 'FORK BAR', v: '6×20 实心条 · accent 表示分发' },
        { k: 'WORKERS', v: '并排堆叠 · 数量 = 并发度' },
        { k: 'JOIN', v: '镜像 fork · 等所有 worker 完成' },
      ]} />
    </SubSec>
  );
}

/* ── B8 · 循环流程 ── */
function LoopFlow() {
  return (
    <SubSec name="B8 · 循环流程 · Loop" tag="ITERATIVE OPTIMIZATION">
      <Stage pattern="dot" label="● B-ROLL · FLOW" labelR="07.B8">
        <div style={{ position: 'absolute', top: '8%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>RLHF · 4-STEP LOOP</div>
          <div className="cn" style={{ fontSize: 26, fontWeight: 800, marginTop: 4 }}>训练 → 推理 → 评估 → 再训练</div>
        </div>
        <svg viewBox="0 0 1200 640" preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          {/* 4 nodes in a square */}
          <FNode x={420} y={120} w={220} h={80} label="生成响应" sub="01 · GENERATE" />
          <FNode x={780} y={260} w={220} h={80} label="人工评分" sub="02 · LABEL" hot />
          <FNode x={420} y={420} w={220} h={80} label="奖励模型" sub="03 · REWARD" />
          <FNode x={120} y={260} w={220} h={80} label="策略更新" sub="04 · UPDATE" hot />
          {/* curved arrows around */}
          <path d="M 640 160 C 760 160, 830 200, 830 260" fill="none" stroke="var(--line-3)" strokeWidth="1.5" markerEnd="" />
          <path d="M 890 340 C 890 400, 760 460, 640 460" fill="none" stroke="var(--accent)" strokeWidth="1.5" />
          <path d="M 420 460 C 300 460, 230 400, 230 340" fill="none" stroke="var(--line-3)" strokeWidth="1.5" />
          <path d="M 290 260 C 290 200, 360 160, 420 160" fill="none" stroke="var(--accent)" strokeWidth="1.5" />
          {/* arrow tips */}
          <polygon points="830,260 822,250 838,250" fill="var(--line-3)" />
          <polygon points="640,460 650,452 650,468" fill="var(--accent)" />
          <polygon points="230,340 222,330 238,330" fill="var(--line-3)" />
          <polygon points="420,160 410,152 410,168" fill="var(--accent)" />
          {/* center label */}
          <text x="600" y="310" textAnchor="middle" fontFamily="var(--f-mono)" fontSize="14" letterSpacing="0.2em" fill="var(--accent)">∞ ITERATE</text>
          <text x="600" y="340" textAnchor="middle" fontFamily="var(--f-cn)" fontSize="18" fontWeight="600" fill="var(--fg-2)">直到指标收敛</text>
        </svg>
      </Stage>
      <Params rows={[
        { k: 'LAYOUT', v: '4 节点环形排列 · 不要堆成线' },
        { k: 'EDGE', v: '弧线 · 形成闭环视觉' },
        { k: 'CENTER', v: '中心写 ∞ + 退出条件' },
      ]} />
    </SubSec>
  );
}

Object.assign(window, { FlowsSection });
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_BROLL_FLOWS_JSX_002E029590

# video-spec-builder/Full Code/sections/broll-hero.jsx
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/broll-hero.jsx")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/broll-hero.jsx" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_BROLL_HERO_JSX_B7D2492555'
/* ================================================================
   sections/broll-hero.jsx — 04 · B-roll · 重锤（v3.1 编辑感升级）
   ================================================================ */

function HeroSection() {
  return (
    <Section id="hero" num="04" title="B-roll · 重锤"
      desc="撑满全屏的<b>重击</b>版式 —— 在 B-roll 段落之间制造节奏对比。<em>稀少 · 不堆叠</em>，一支视频用 2-3 次足够。">
      <BigType /><BigNumber /><PullQuote /><FlashCard />
    </Section>
  );
}

/* 通用：四角十字针脚 */
function Crosses({ accent = false }) {
  const cls = accent ? 'cross cross--accent' : 'cross';
  return (
    <>
      <span className={`${cls} cross--tl`} />
      <span className={`${cls} cross--tr`} />
      <span className={`${cls} cross--bl`} />
      <span className={`${cls} cross--br`} />
    </>
  );
}

/* ============== A · 大字海报 ============== */
function BigType() {
  return (
    <SubSec name="A · 大字海报 · Big Type" tag="TYPOGRAPHIC POSTER">
      <Stage pattern="dot" label="● B-ROLL · CHAPTER" labelR="04.A">
        {/* 左上：序号标记 */}
        <div style={{ position: 'absolute', top: '8%', left: '6%', display: 'flex', alignItems: 'baseline', gap: 14 }}>
          <span className="mono" style={{ fontSize: 11, letterSpacing: '0.2em', color: 'var(--fg-3)' }}>CHAPTER</span>
          <span className="mono" style={{ fontSize: 72, fontWeight: 800, color: 'var(--accent)', lineHeight: 1, letterSpacing: '-0.04em' }}>03</span>
        </div>
        {/* 右上：guide rule */}
        <div style={{ position: 'absolute', top: '8%', right: '6%', display: 'flex', alignItems: 'center', gap: 12 }}>
          <span className="mono" style={{ fontSize: 11, letterSpacing: '0.2em', color: 'var(--fg-3)' }}>CONTEXT IS EVERYTHING</span>
          <span style={{ width: 60, height: 1, background: 'var(--accent)' }} />
        </div>
        {/* 主标 */}
        <div style={{ position: 'absolute', inset: '32% 6% 18%', display: 'flex', flexDirection: 'column', justifyContent: 'flex-end' }}>
          <div className="cn" style={{ fontSize: 'clamp(64px, 9vw, 124px)', fontWeight: 800, letterSpacing: '-0.03em', lineHeight: 0.92 }}>
            模型不缺<br />
            <span className="serif" style={{ fontWeight: 400, fontStyle: 'italic', color: 'var(--accent)' }}>聪明，</span>
            缺材料。
          </div>
        </div>
        {/* 底栏：刻度 + 元信息 */}
        <div style={{ position: 'absolute', bottom: '8%', left: '6%', right: '6%', display: 'flex', alignItems: 'flex-end', justifyContent: 'space-between' }}>
          <div className="tick-rule" style={{ color: 'var(--fg-3)' }}>
            {Array.from({ length: 26 }).map((_, i) => <i key={i} />)}
          </div>
          <span className="mono" style={{ fontSize: 11, letterSpacing: '0.2em', color: 'var(--fg-3)' }}>01 / 12 · 03:42</span>
        </div>
      </Stage>
      <Params rows={[
        { k: 'SIZE @4K', v: '180-220px · 800' },
        { k: 'ACCENT',   v: '其中一字换 Instrument Serif italic' },
        { k: 'CHROME',   v: '左上 idx + 右上 rule + 底刻度 + 时码' },
        { k: 'ENTER',    v: '主字 1100ms · 角标 280ms 延迟' },
      ]} />
    </SubSec>
  );
}

/* ============== B · 大数字 ============== */
function BigNumber() {
  return (
    <SubSec name="B · 大数字 · Big Stat" tag="STATISTIC HERO">
      <Stage pattern="graph" label="● B-ROLL · STAT" labelR="04.B">
        {/* 左上 eyebrow */}
        <div style={{ position: 'absolute', top: '8%', left: '6%' }}>
          <div className="mono" style={{ fontSize: 11, letterSpacing: '0.2em', color: 'var(--accent)' }}>● FINDING / 2024Q4</div>
          <div className="serif" style={{ fontSize: 26, color: 'var(--fg-2)', fontStyle: 'italic', marginTop: 6 }}>State of AI Survey</div>
        </div>
        {/* 右上 source */}
        <div style={{ position: 'absolute', top: '8%', right: '6%', textAlign: 'right' }}>
          <div className="mono" style={{ fontSize: 11, letterSpacing: '0.2em', color: 'var(--fg-3)' }}>N = 2,840 · 12 COUNTRIES</div>
          <div className="mono" style={{ fontSize: 11, letterSpacing: '0.2em', color: 'var(--fg-3)', marginTop: 4 }}>METHOD · STRATIFIED · ±2.1%</div>
        </div>
        {/* 巨大数字 */}
        <div style={{ position: 'absolute', inset: '24% 6% 24%', display: 'flex', alignItems: 'center', justifyContent: 'flex-start' }}>
          <div className="big-num" style={{ fontSize: 'clamp(180px, 28vw, 360px)', color: 'var(--accent)' }}>
            87<span style={{ fontSize: '0.32em', color: 'var(--fg)', verticalAlign: '0.6em' }}>%</span>
          </div>
        </div>
        {/* 右侧 caption */}
        <div style={{ position: 'absolute', right: '6%', top: '38%', bottom: '24%', width: '38%', display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
          <div style={{ width: 32, height: 2, background: 'var(--accent)', marginBottom: 14 }} />
          <div className="cn" style={{ fontSize: 28, fontWeight: 800, lineHeight: 1.25, letterSpacing: '-0.01em' }}>
            of developers expect <span style={{ color: 'var(--accent)' }}>prompt engineering</span> to be replaced by <span className="serif" style={{ fontStyle: 'italic', fontWeight: 400 }}>context engineering</span>
          </div>
        </div>
        {/* 底部 dashed connector */}
        <div style={{ position: 'absolute', bottom: '10%', left: '6%', right: '6%', display: 'flex', alignItems: 'center', gap: 12 }}>
          <span className="mono" style={{ fontSize: 11, letterSpacing: '0.2em', color: 'var(--fg-3)' }}>STATUS · LIVE</span>
          <span style={{ flex: 1, height: 0, borderTop: '1px dashed var(--line-2)' }} />
          <span className="mono" style={{ fontSize: 11, letterSpacing: '0.2em', color: 'var(--fg-3)' }}>FIG. 04.B</span>
        </div>
      </Stage>
      <Params rows={[
        { k: 'NUMBER',  v: '280-360px · mono · accent · tabular-nums' },
        { k: 'UNIT',    v: '0.32em · fg · 上偏 0.6em' },
        { k: 'CAPTION', v: '28 / 800 · 32×2 accent rule' },
        { k: 'CHROME',  v: 'left finding · right method · footer dashed' },
      ]} />
    </SubSec>
  );
}

/* ============== C · 引用块 ============== */
function PullQuote() {
  return (
    <SubSec name="C · 引用块 · Pull Quote" tag="EDITORIAL MOMENT">
      <Stage label="● B-ROLL · QUOTE" labelR="04.C">
        {/* 左上分类 */}
        <div style={{ position: 'absolute', top: '8%', left: '6%', display: 'flex', alignItems: 'center', gap: 10 }}>
          <span style={{ width: 18, height: 1, background: 'var(--accent)' }} />
          <span className="mono" style={{ fontSize: 11, letterSpacing: '0.2em', color: 'var(--accent)' }}>ON CRAFT</span>
        </div>
        {/* 巨型左引号（装饰）*/}
        <div className="serif" style={{ position: 'absolute', top: '14%', left: '6%', fontSize: 280, fontStyle: 'italic', color: 'var(--accent)', opacity: 0.18, lineHeight: 0.7, fontWeight: 400 }}>"</div>
        {/* 引文主体 */}
        <div style={{ position: 'absolute', inset: '24% 10% 22% 10%', display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
          <div className="serif" style={{ fontSize: 'clamp(40px, 6vw, 76px)', lineHeight: 1.12, letterSpacing: '-0.01em', color: 'var(--fg)', fontStyle: 'italic', fontWeight: 400 }}>
            The model is a <span style={{ color: 'var(--accent)' }}>compiler,</span>
            <br />not an oracle.
            <br /><span style={{ color: 'var(--fg-2)' }}>You still own the spec.</span>
          </div>
        </div>
        {/* byline */}
        <div style={{ position: 'absolute', bottom: '10%', left: '10%', right: '10%', display: 'flex', alignItems: 'baseline', gap: 14 }}>
          <span style={{ width: 36, height: 1, background: 'var(--fg-3)' }} />
          <div>
            <div className="mono" style={{ fontSize: 12, letterSpacing: '0.2em', color: 'var(--fg)' }}>ANDREJ KARPATHY</div>
            <div className="mono" style={{ fontSize: 10, letterSpacing: '0.2em', color: 'var(--fg-3)', marginTop: 4 }}>FORMER TESLA AI · 2023</div>
          </div>
        </div>
      </Stage>
      <Params rows={[
        { k: 'FONT',   v: 'Instrument Serif italic · 76px' },
        { k: 'ACCENT', v: '一个关键词换 accent · 一句弱化 fg-2' },
        { k: 'MARK',   v: '巨型左引号 · opacity 0.18 装饰' },
        { k: 'BYLINE', v: 'mono caps + 36px rule' },
      ]} />
    </SubSec>
  );
}

/* ============== D · 反白闪屏 ============== */
function FlashCard() {
  const [flip, setFlip] = React.useState(false);
  React.useEffect(() => {
    const id = setInterval(() => setFlip(f => !f), 1400);
    return () => clearInterval(id);
  }, []);
  const inverted = flip;
  return (
    <SubSec name="D · 反白闪屏 · Inversion Flash" tag="CUT-IN TRANSITION">
      <Stage label="● B-ROLL · FLASH" labelR="04.D">
        <div style={{ position: 'absolute', inset: 0, background: inverted ? 'var(--bg-flash)' : 'var(--bg)', transition: 'background 200ms steps(1)' }}>
          {/* 四角十字 */}
          <span className="cross cross--tl" style={{ color: inverted ? 'rgba(0,0,0,0.4)' : 'var(--line)', top: '5%', left: '5%' }} />
          <span className="cross cross--tr" style={{ color: inverted ? 'rgba(0,0,0,0.4)' : 'var(--line)', top: '5%', right: '5%' }} />
          <span className="cross cross--bl" style={{ color: inverted ? 'rgba(0,0,0,0.4)' : 'var(--line)', bottom: '5%', left: '5%' }} />
          <span className="cross cross--br" style={{ color: inverted ? 'rgba(0,0,0,0.4)' : 'var(--line)', bottom: '5%', right: '5%' }} />
          {/* 左上小标 */}
          <div className="mono" style={{ position: 'absolute', top: '8%', left: '8%', fontSize: 11, letterSpacing: '0.2em', color: inverted ? 'var(--bg)' : 'var(--fg-3)' }}>● BEAT · STOP</div>
          {/* 主字 */}
          <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 32 }}>
            <span className="cn" style={{ fontSize: 'clamp(56px, 9vw, 112px)', fontWeight: 800, color: inverted ? 'var(--bg)' : 'var(--fg)', letterSpacing: '-0.03em' }}>
              等一下。
            </span>
          </div>
          {/* 右下时间码 */}
          <div className="mono" style={{ position: 'absolute', bottom: '8%', right: '8%', fontSize: 11, letterSpacing: '0.2em', color: inverted ? 'var(--bg)' : 'var(--fg-3)' }}>06 FR · 240 MS</div>
        </div>
      </Stage>
      <Params rows={[
        { k: 'USE',      v: '段落切换 · 修辞停顿 · 抛出问题前' },
        { k: 'DURATION', v: '6-12 帧（200-400ms）· 不超过 1s' },
        { k: 'SWAP',     v: 'bg ↔ bg-flash · steps(1) 瞬切' },
        { k: 'RULE',     v: '<b>每支视频 ≤ 2 次</b> · 不要连续' },
      ]} />
    </SubSec>
  );
}

Object.assign(window, { HeroSection });
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_BROLL_HERO_JSX_B7D2492555

# video-spec-builder/Full Code/sections/broll-structure.jsx
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/broll-structure.jsx")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/broll-structure.jsx" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_BROLL_STRUCTURE_JSX_12904A0CDC'
/* ================================================================
   sections/broll-structure.jsx — 02 · 结构图
   ================================================================ */

function StructureSection() {
  return (
    <Section id="structure" num="02" title="B-roll · 结构图"
      desc="讲<b>流程 · 层级 · 收敛 · 包含</b>关系时用。每张图遵守同一条：<em>一根 hairline · 一个 mono 标签 · 一种强调色</em>。">
      <FlowChart />
      <Pyramid />
      <Funnel />
      <Concentric />
      <NodeGraph />
      <Spectrum />
    </Section>
  );
}

/* ---------- 流程图 ---------- */
function FlowChart() {
  const [hot, setHot] = React.useState(0);
  React.useEffect(() => {
    const id = setInterval(() => setHot(h => (h + 1) % 4), 900);
    return () => clearInterval(id);
  }, []);
  const steps = [
    { en: 'COLLECT', cn: '收集证据' },
    { en: 'ANALYZE', cn: '分析模式' },
    { en: 'LOCATE',  cn: '定位根因' },
    { en: 'VERIFY',  cn: '验证修复' },
  ];
  return (
    <SubSec name="流程图 · Flow Chart" tag="LINEAR PROCESS">
      <Stage pattern="dot" label="● B-ROLL" labelR="02.A">
        <div style={{
          position: 'absolute', inset: '20% 6%',
          display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 0,
          alignItems: 'center',
        }}>
          {steps.map((s, i) => (
            <React.Fragment key={i}>
              <div style={{
                padding: '28px 32px',
                background: i === hot ? 'var(--bg-card)' : 'transparent',
                border: i === hot ? '1px solid var(--accent)' : '1px solid var(--line)',
                borderRadius: 8,
                transition: 'all 400ms var(--ease-out)',
                opacity: i === hot ? 1 : i < hot ? 1 : 0.5,
              }}>
                <div className="meta" style={{ marginBottom: 14, color: i === hot ? 'var(--accent)' : 'var(--fg-3)' }}>
                  {String(i + 1).padStart(2, '0')} · {s.en}
                </div>
                <div className="cn" style={{ fontSize: 44, fontWeight: 800, letterSpacing: '-0.005em' }}>{s.cn}</div>
              </div>
              {i < 3 && (
                <div style={{ height: 1, background: i < hot ? 'var(--accent)' : 'var(--line-2)', width: '100%', position: 'relative', transition: 'background 400ms' }}>
                  <div style={{ position: 'absolute', right: -1, top: -3, width: 0, height: 0, borderLeft: '7px solid', borderLeftColor: i < hot ? 'var(--accent)' : 'var(--line-3)', borderTop: '4px solid transparent', borderBottom: '4px solid transparent', transition: 'border-left-color 400ms' }} />
                </div>
              )}
            </React.Fragment>
          ))}
        </div>
      </Stage>
      <Params rows={[
        { k: 'NODE', v: 'hairline → solid accent (hot)' },
        { k: 'ARROW', v: '1px line + 7px 三角箭头' },
        { k: 'RHYTHM', v: '900ms / step' },
        { k: 'PAST', v: '线 / 箭头变 accent · 节点正常' },
        { k: 'FUTURE', v: '透明度 0.5' },
      ]} />
    </SubSec>
  );
}

/* ---------- 金字塔 ---------- */
function Pyramid() {
  const layers = [
    { w: '32%', en: 'PEAK',   cn: '顶层 · 战略',  sub: '少而决定性' },
    { w: '52%', en: 'BRIDGE', cn: '中层 · 方法', sub: '可复用模式' },
    { w: '72%', en: 'BASE',   cn: '底层 · 执行', sub: '大量 / 重复' },
  ];
  return (
    <SubSec name="金字塔 · Pyramid" tag="HIERARCHY">
      <Stage pattern="dot" label="● B-ROLL" labelR="02.B">
        <div style={{ position: 'absolute', inset: '12% 8%', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 8 }}>
          {layers.map((l, i) => (
            <div key={i} style={{
              width: l.w,
              border: '1px solid var(--line-2)',
              padding: '28px 32px',
              display: 'flex', justifyContent: 'space-between', alignItems: 'center',
              background: 'var(--bg-card)',
              borderRadius: 4,
            }}>
              <div>
                <div className="meta" style={{ marginBottom: 4, color: i === 0 ? 'var(--accent)' : 'var(--fg-3)' }}>{String(i + 1).padStart(2, '0')} · {l.en}</div>
                <div className="cn" style={{ fontSize: 40, fontWeight: 800, letterSpacing: '-0.005em' }}>{l.cn}</div>
              </div>
              <div className="cn" style={{ fontSize: 40, color: 'var(--fg-3)' }}>{l.sub}</div>
            </div>
          ))}
        </div>
      </Stage>
      <Params rows={[
        { k: 'WIDTHS', v: '32% / 52% / 72% — 黄金比' },
        { k: 'GAP', v: '8px · 不重叠' },
        { k: 'TOP HIGHLIGHT', v: '顶层 mono 标签 accent · 其余 fg-3' },
      ]} />
    </SubSec>
  );
}

/* ---------- 漏斗 ---------- */
function Funnel() {
  const stages = [
    { w: '80%', en: 'AWARE',    cn: '看见',   stat: '10,000' },
    { w: '58%', en: 'TRY',      cn: '试用',   stat: '1,800' },
    { w: '40%', en: 'COMMIT',   cn: '留存',   stat: '420' },
    { w: '22%', en: 'EVANGELIZE', cn: '传播', stat: '38' },
  ];
  return (
    <SubSec name="漏斗 · Funnel" tag="CONVERSION">
      <Stage pattern="dot" label="● B-ROLL" labelR="02.C">
        <div style={{ position: 'absolute', inset: '10% 8%', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6, justifyContent: 'center' }}>
          {stages.map((s, i) => (
            <div key={i} style={{
              width: s.w,
              border: '1px solid var(--line-2)',
              background: i === stages.length - 1 ? 'var(--bg-card)' : 'transparent',
              borderColor: i === stages.length - 1 ? 'var(--accent)' : 'var(--line-2)',
              padding: '28px 32px',
              display: 'flex', justifyContent: 'space-between', alignItems: 'center',
              borderRadius: 4,
            }}>
              <div>
                <div className="meta" style={{ color: i === stages.length - 1 ? 'var(--accent)' : 'var(--fg-3)' }}>{s.en}</div>
                <div className="cn" style={{ fontSize: 44, fontWeight: 800 }}>{s.cn}</div>
              </div>
              <div className="mono" style={{ fontSize: 40, fontWeight: 600, color: i === stages.length - 1 ? 'var(--accent)' : 'var(--fg-2)' }}>{s.stat}</div>
            </div>
          ))}
        </div>
      </Stage>
      <Params rows={[
        { k: 'WIDTHS', v: '80 → 58 → 40 → 22%' },
        { k: 'BOTTOM', v: 'accent 边框 · 最终留存' },
        { k: 'DATA COL', v: '右对齐 mono 数字' },
      ]} />
    </SubSec>
  );
}

/* ---------- 同心圆 ---------- */
function Concentric() {
  const rings = [
    { r: 240, en: 'BUSINESS',   cn: '业务' },
    { r: 180, en: 'PRODUCT',    cn: '产品' },
    { r: 120, en: 'EXPERIENCE', cn: '体验' },
    { r:  60, en: 'CORE',       cn: '核心' },
  ];
  return (
    <SubSec name="同心圆 · Concentric" tag="NESTED SCOPE">
      <Stage pattern="dot" label="● B-ROLL" labelR="02.D">
        <svg viewBox="-300 -200 600 400" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          {rings.map((r, i) => (
            <g key={i}>
              <circle cx="0" cy="0" r={r.r} fill={i === rings.length - 1 ? 'var(--bg-card)' : 'transparent'} stroke={i === rings.length - 1 ? 'var(--accent)' : 'var(--line-2)'} strokeWidth="1" />
              <text x={r.r - 8} y="-4" textAnchor="end" fontSize="10" fontFamily="var(--f-mono)" letterSpacing="2" fill={i === rings.length - 1 ? 'var(--accent)' : 'var(--fg-3)'}>{r.en}</text>
              <text x={r.r - 8} y="12" textAnchor="end" fontSize="13" fontWeight="700" fontFamily="var(--f-cn)" fill="var(--fg-2)">{r.cn}</text>
            </g>
          ))}
        </svg>
      </Stage>
      <Params rows={[
        { k: 'RADII', v: '60 · 120 · 180 · 240' },
        { k: 'LABELS', v: '环顶部 · 右对齐 · mono + cn 双行' },
        { k: 'CORE', v: '填 bg-card + accent 描边' },
      ]} />
    </SubSec>
  );
}

/* ---------- 节点图 ---------- */
function NodeGraph() {
  const nodes = [
    { id: 'input',  x: 12, y: 50, en: 'INPUT',  cn: '输入',  hot: false },
    { id: 'router', x: 36, y: 50, en: 'ROUTER', cn: '路由',  hot: true },
    { id: 'a',      x: 64, y: 28, en: 'TOOL A', cn: '搜索',  hot: false },
    { id: 'b',      x: 64, y: 72, en: 'TOOL B', cn: '生成',  hot: false },
    { id: 'out',    x: 88, y: 50, en: 'OUTPUT', cn: '输出',  hot: false },
  ];
  const edges = [
    ['input', 'router'], ['router', 'a'], ['router', 'b'], ['a', 'out'], ['b', 'out'],
  ];
  const find = (id) => nodes.find(n => n.id === id);
  return (
    <SubSec name="节点图 · Node Graph" tag="ROUTING / WORKFLOW">
      <Stage pattern="dot" label="● B-ROLL" labelR="02.E">
        <svg viewBox="0 0 100 100" preserveAspectRatio="none" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          {edges.map(([a, b], i) => {
            const A = find(a), B = find(b);
            return <line key={i} x1={A.x} y1={A.y} x2={B.x} y2={B.y} stroke="var(--line-2)" strokeWidth="0.2" vectorEffect="non-scaling-stroke" />;
          })}
        </svg>
        {nodes.map(n => (
          <div key={n.id} style={{
            position: 'absolute', left: `${n.x}%`, top: `${n.y}%`, transform: 'translate(-50%, -50%)',
            background: n.hot ? 'var(--bg-card)' : 'var(--bg)',
            border: n.hot ? '1px solid var(--accent)' : '1px solid var(--line-2)',
            borderRadius: 6, padding: '28px 32px', minWidth: 86, textAlign: 'center',
          }}>
            <div className="meta" style={{ color: n.hot ? 'var(--accent)' : 'var(--fg-3)', marginBottom: 2 }}>{n.en}</div>
            <div className="cn" style={{ fontSize: 44, fontWeight: 800 }}>{n.cn}</div>
          </div>
        ))}
      </Stage>
      <Params rows={[
        { k: 'EDGE', v: '1px line-2 · 不加箭头美化' },
        { k: 'NODE', v: '6px radius · padding 8/14' },
        { k: 'HOT', v: 'accent 描边 + bg-card 填充' },
      ]} />
    </SubSec>
  );
}

/* ---------- 谱系图 ---------- */
function Spectrum() {
  return (
    <SubSec name="谱系图 · Spectrum" tag="OPPOSITE AXIS">
      <Stage pattern="dot" label="● B-ROLL" labelR="02.F">
        <div style={{ position: 'absolute', inset: '32% 8%', display: 'flex', flexDirection: 'column' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: 22 }}>
            <div>
              <div className="meta" style={{ marginBottom: 4 }}>← LEFT POLE</div>
              <div className="cn" style={{ fontSize: 44, fontWeight: 800 }}>规则驱动</div>
            </div>
            <div className="meta">SPECTRUM</div>
            <div style={{ textAlign: 'right' }}>
              <div className="meta" style={{ marginBottom: 4 }}>RIGHT POLE →</div>
              <div className="cn" style={{ fontSize: 44, fontWeight: 800 }}>智能体驱动</div>
            </div>
          </div>
          <div style={{ position: 'relative', height: 1, background: 'var(--line-2)' }}>
            <div style={{ position: 'absolute', left: 0, top: -3, width: 7, height: 7, background: 'var(--fg-2)', borderRadius: '50%', transform: 'translateY(-50%)' }} />
            <div style={{ position: 'absolute', right: 0, top: -3, width: 7, height: 7, background: 'var(--fg-2)', borderRadius: '50%', transform: 'translateY(-50%)' }} />
            <div style={{ position: 'absolute', left: '68%', top: -7, width: 14, height: 14, background: 'var(--accent)', borderRadius: '50%' }} />
          </div>
          <div style={{ position: 'relative', height: 24, marginTop: 12 }}>
            <div className="meta" style={{ position: 'absolute', left: '68%', transform: 'translateX(-50%)', color: 'var(--accent)' }}>当前 · CURRENT</div>
          </div>
        </div>
      </Stage>
      <Params rows={[
        { k: 'AXIS', v: '1px line-2 · 全宽' },
        { k: 'POLE DOTS', v: '7px 圆 · fg-2' },
        { k: 'MARKER', v: '14px 圆 · accent' },
        { k: 'USE', v: '讲对立 / 演进位置' },
      ]} />
    </SubSec>
  );
}

Object.assign(window, { StructureSection });
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_BROLL_STRUCTURE_JSX_12904A0CDC

# video-spec-builder/Full Code/sections/broll-structures2.jsx
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/broll-structures2.jsx")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/broll-structures2.jsx" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_BROLL_STRUCTURES2_JSX_8D987140D4'
/* ================================================================
   sections/broll-structures2.jsx — 08 · C 类 · 关系结构 7 款
   tree · mindmap · matrix-2x2 · venn · layered-stack ·
   hub-spoke · grid-map
   ================================================================ */

function Structures2Section() {
  return (
    <Section id="structures2" num="08" title="B-roll · 关系结构"
      desc="讲<b>层级 · 分类 · 定位 · 重叠</b>时用。共用语法：<em>hairline 边 + 形状即语义</em>（树=层级 / 矩阵=定位 / Venn=交集 / Stack=堆叠）。">
      <TreeChart /><MindMap /><Matrix2x2 /><VennDiagram />
      <LayeredStack /><HubSpoke /><GridMap />
    </Section>
  );
}

/* ── C6 · 树 / 组织图 ── */
function TreeChart() {
  return (
    <SubSec name="C6 · 树 · Tree / Taxonomy" tag="HIERARCHICAL CLASSIFICATION">
      <Stage pattern="dot" label="● B-ROLL · STRUCT" labelR="08.C6">
        <div style={{ position: 'absolute', top: '6%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>LLM TAXONOMY</div>
          <div className="cn" style={{ fontSize: 26, fontWeight: 800, marginTop: 4 }}>生成式模型的分类</div>
        </div>
        <svg viewBox="0 0 1400 580" preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          <FNode x={600} y={120} w={200} h={64} label="LLM" sub="ROOT" hot />
          {[
            { x: 120,  l: 'Encoder',    s: 'BERT 类' },
            { x: 460,  l: 'Decoder',    s: 'GPT 类', hot: true },
            { x: 800,  l: 'Encoder-Decoder', s: 'T5 类' },
            { x: 1140, l: 'MoE',        s: '稀疏激活' },
          ].map((n, i) => (
            <React.Fragment key={i}>
              <line x1={700} y1={184} x2={n.x + 140} y2={300} stroke={n.hot ? 'var(--accent)' : 'var(--line-2)'} strokeWidth="1.5" />
              <FNode x={n.x + 20} y={300} w={240} h={72} label={n.l} sub={n.s} hot={n.hot} />
            </React.Fragment>
          ))}
          {[
            { px: 480, x: 280, l: 'GPT-4' },
            { px: 480, x: 460, l: 'Claude' },
            { px: 480, x: 640, l: 'LLaMA' },
          ].map((n, i) => (
            <React.Fragment key={i}>
              <line x1={n.px + 120} y1={372} x2={n.x + 80} y2={460} stroke="var(--line-3)" strokeWidth="1" />
              <FNode x={n.x} y={460} w={160} h={56} label={n.l} />
            </React.Fragment>
          ))}
        </svg>
      </Stage>
      <Params rows={[
        { k: 'LAYOUT', v: '上下三层 · 根 → 类 → 实例' },
        { k: 'EDGE', v: '直线连接 · 主分支 accent' },
        { k: 'NODE', v: '层级越深 · 矩形越小' },
      ]} />
    </SubSec>
  );
}

/* ── C7 · 思维导图 ── */
function MindMap() {
  const branches = [
    { angle: -150, l: '数据准备', sub: ['清洗', '标注', '增广'] },
    { angle:  -90, l: '模型训练', sub: ['超参', '损失', '调度'], hot: true },
    { angle:  -30, l: '评估', sub: ['离线', '在线', 'A/B'] },
    { angle:   30, l: '部署', sub: ['编排', '监控'] },
    { angle:   90, l: '反馈', sub: ['用户', '指标', '回流'], hot: true },
    { angle:  150, l: '安全', sub: ['对齐', '红队'] },
  ];
  const cx = 700, cy = 320, r1 = 220, r2 = 360;
  const polar = (a, r) => [cx + r * Math.cos(a * Math.PI / 180), cy + r * Math.sin(a * Math.PI / 180)];
  return (
    <SubSec name="C7 · 思维导图 · Mind Map" tag="RADIAL DECOMPOSITION">
      <Stage pattern="dot" label="● B-ROLL · STRUCT" labelR="08.C7">
        <svg viewBox="0 0 1400 640" preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          {/* center */}
          <circle cx={cx} cy={cy} r="64" fill="var(--accent)" />
          <text x={cx} y={cy + 6} textAnchor="middle" fontFamily="var(--f-cn)" fontSize="20" fontWeight="800" fill="var(--bg)">ML 系统</text>
          {branches.map((b, i) => {
            const [x1, y1] = polar(b.angle, r1);
            return (
              <g key={i}>
                <line x1={cx} y1={cy} x2={x1} y2={y1} stroke={b.hot ? 'var(--accent)' : 'var(--line-2)'} strokeWidth="1.5" />
                <circle cx={x1} cy={y1} r="8" fill={b.hot ? 'var(--accent)' : 'var(--fg-2)'} />
                <text x={x1 + (Math.cos(b.angle * Math.PI / 180) > 0 ? 18 : -18)} y={y1 + 6} textAnchor={Math.cos(b.angle * Math.PI / 180) > 0 ? 'start' : 'end'} fontFamily="var(--f-cn)" fontSize="20" fontWeight="800" fill={b.hot ? 'var(--accent)' : 'var(--fg)'}>{b.l}</text>
                {b.sub.map((s, si) => {
                  const a2 = b.angle + (si - (b.sub.length - 1) / 2) * 8;
                  const [x2, y2] = polar(a2, r2);
                  return (
                    <g key={si}>
                      <line x1={x1} y1={y1} x2={x2} y2={y2} stroke="var(--line-3)" strokeWidth="1" />
                      <text x={x2 + (Math.cos(a2 * Math.PI / 180) > 0 ? 12 : -12)} y={y2 + 4} textAnchor={Math.cos(a2 * Math.PI / 180) > 0 ? 'start' : 'end'} fontFamily="var(--f-cn)" fontSize="14" fill="var(--fg-2)">{s}</text>
                    </g>
                  );
                })}
              </g>
            );
          })}
        </svg>
      </Stage>
      <Params rows={[
        { k: 'CENTER', v: '实心 accent 圆 · 主题字反色' },
        { k: 'BRANCH', v: '一级文字粗 800 · 二级 14px' },
        { k: 'ANGLE', v: '主分支均匀放射 · 子分支微角度偏移' },
      ]} />
    </SubSec>
  );
}

/* ── C8 · 2x2 矩阵 ── */
function Matrix2x2() {
  const items = [
    { qx: 0, qy: 0, x: 22, y: 28, l: '研究模型' },
    { qx: 1, qy: 0, x: 78, y: 22, l: 'GPT-4', hot: true },
    { qx: 1, qy: 0, x: 68, y: 38, l: 'Claude', hot: true },
    { qx: 0, qy: 1, x: 28, y: 72, l: 'GPT-3.5' },
    { qx: 1, qy: 1, x: 72, y: 78, l: 'Sonnet' },
    { qx: 1, qy: 1, x: 82, y: 62, l: 'Gemini' },
  ];
  return (
    <SubSec name="C8 · 2x2 矩阵 · Matrix" tag="POSITIONING / QUADRANTS">
      <Stage pattern="grid" label="● B-ROLL · STRUCT" labelR="08.C8">
        <div style={{ position: 'absolute', inset: '8% 8% 8% 8%' }}>
          {/* axes */}
          <div style={{ position: 'absolute', inset: 0 }}>
            <div style={{ position: 'absolute', left: '50%', top: 0, bottom: 0, width: 1, background: 'var(--line-2)' }} />
            <div style={{ position: 'absolute', top: '50%', left: 0, right: 0, height: 1, background: 'var(--line-2)' }} />
          </div>
          {/* quadrant labels */}
          <div className="meta" style={{ position: 'absolute', top: 8, left: 16, color: 'var(--fg-3)' }}>LOW COST · LOW QUALITY</div>
          <div className="meta" style={{ position: 'absolute', top: 8, right: 16, color: 'var(--accent)' }}>★ HIGH COST · HIGH QUALITY</div>
          <div className="meta" style={{ position: 'absolute', bottom: 8, left: 16, color: 'var(--fg-3)' }}>SWEET SPOT (TARGET)</div>
          <div className="meta" style={{ position: 'absolute', bottom: 8, right: 16, color: 'var(--fg-3)' }}>OVERSPEND</div>
          {/* axis labels */}
          <div className="mono" style={{ position: 'absolute', left: '-3%', top: '50%', transform: 'rotate(-90deg) translateX(50%)', fontSize: 14, color: 'var(--fg-2)' }}>↑ QUALITY</div>
          <div className="mono" style={{ position: 'absolute', right: '46%', bottom: '-6%', fontSize: 14, color: 'var(--fg-2)' }}>COST →</div>
          {/* dots */}
          {items.map((it, i) => (
            <div key={i} style={{ position: 'absolute', left: `${it.x}%`, top: `${it.y}%`, transform: 'translate(-50%,-50%)', display: 'flex', alignItems: 'center', gap: 8 }}>
              <div style={{ width: it.hot ? 18 : 12, height: it.hot ? 18 : 12, borderRadius: '50%', background: it.hot ? 'var(--accent)' : 'rgba(255,255,255,.22)', border: '1.5px solid', borderColor: it.hot ? 'var(--accent)' : 'var(--fg-2)' }} />
              <span className="cn" style={{ fontSize: 16, fontWeight: it.hot ? 800 : 500, color: it.hot ? 'var(--accent)' : 'var(--fg-2)' }}>{it.l}</span>
            </div>
          ))}
        </div>
      </Stage>
      <Params rows={[
        { k: 'AXES', v: '十字 hairline · 四角注象限名' },
        { k: 'POINT', v: '色块 + 标签 · 重点项 accent + 800' },
        { k: 'STAR', v: '理想象限角落加 ★ 提示' },
      ]} />
    </SubSec>
  );
}

/* ── C9 · Venn 图 ── */
function VennDiagram() {
  return (
    <SubSec name="C9 · Venn 图" tag="INTERSECTION / UNION">
      <Stage pattern="dot" label="● B-ROLL · STRUCT" labelR="08.C9">
        <div style={{ position: 'absolute', top: '8%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>AI ENGINEER · SKILL OVERLAP</div>
          <div className="cn" style={{ fontSize: 26, fontWeight: 800, marginTop: 4 }}>三角交集即"AI 工程师"</div>
        </div>
        <svg viewBox="0 0 1200 620" preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          <circle cx="500" cy="340" r="200" fill="var(--accent)" fillOpacity="0.18" stroke="var(--accent)" strokeWidth="1.5" />
          <circle cx="700" cy="340" r="200" fill="rgba(255,255,255,.06)" stroke="rgba(255,255,255,.35)" strokeWidth="1.5" />
          <circle cx="600" cy="180" r="200" fill="rgba(255,255,255,.06)" stroke="rgba(255,255,255,.35)" strokeWidth="1.5" />
          <text x="600" y="80" textAnchor="middle" fontFamily="var(--f-cn)" fontSize="22" fontWeight="800" fill="var(--fg)">软件工程</text>
          <text x="340" y="380" textAnchor="middle" fontFamily="var(--f-cn)" fontSize="22" fontWeight="800" fill="var(--accent)">ML 知识</text>
          <text x="860" y="380" textAnchor="middle" fontFamily="var(--f-cn)" fontSize="22" fontWeight="800" fill="var(--fg)">产品直觉</text>
          {/* center intersection */}
          <circle cx="600" cy="300" r="6" fill="var(--accent)" />
          <text x="600" y="290" textAnchor="middle" fontFamily="var(--f-mono)" fontSize="12" letterSpacing="0.16em" fill="var(--accent)">★ INTERSECTION</text>
          <text x="600" y="330" textAnchor="middle" fontFamily="var(--f-cn)" fontSize="20" fontWeight="800" fill="var(--fg)">AI 工程师</text>
        </svg>
      </Stage>
      <Params rows={[
        { k: 'CIRCLE', v: '半透明填充 · hairline 描边' },
        { k: 'HIGHLIGHT', v: '主圈 accent 18% · 其它白 6%' },
        { k: 'INTERSECT', v: '交集中心 ★ + 名词 (整图灵魂)' },
      ]} />
    </SubSec>
  );
}

/* ── C10 · 分层堆栈 ── */
function LayeredStack() {
  const layers = [
    { l: 'L7 · UI',       sub: 'React · Vue', },
    { l: 'L6 · API',      sub: 'REST · GraphQL · WS' },
    { l: 'L5 · 业务',     sub: '编排 / Agent / 工作流', hot: true },
    { l: 'L4 · 模型',     sub: 'LLM · Vision · Audio', hot: true },
    { l: 'L3 · 数据',     sub: 'Vector / Cache / DB' },
    { l: 'L2 · 计算',     sub: 'GPU · CPU · K8s' },
    { l: 'L1 · 硬件',     sub: 'H100 / TPU / 网络' },
  ];
  return (
    <SubSec name="C10 · 分层堆栈 · Layered Stack" tag="ARCHITECTURE LAYERS">
      <Stage pattern="dot" label="● B-ROLL · STRUCT" labelR="08.C10">
        <div style={{ position: 'absolute', top: '6%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>AI APP · 7-LAYER STACK</div>
        </div>
        <div style={{ position: 'absolute', inset: '18% 10% 6% 10%', display: 'flex', flexDirection: 'column', gap: 6 }}>
          {layers.map((L, i) => (
            <div key={i} style={{
              flex: 1,
              display: 'grid',
              gridTemplateColumns: '180px 1fr 200px',
              alignItems: 'center',
              padding: '0 28px',
              background: L.hot ? 'var(--bg-card)' : 'transparent',
              border: '1px solid',
              borderColor: L.hot ? 'var(--accent)' : 'var(--line)',
              borderRadius: 6,
            }}>
              <div className="mono" style={{ fontSize: 14, letterSpacing: '0.16em', color: L.hot ? 'var(--accent)' : 'var(--fg-3)' }}>{L.l}</div>
              <div className="cn" style={{ fontSize: 22, fontWeight: 800, color: L.hot ? 'var(--fg)' : 'var(--fg-2)' }}>{L.sub}</div>
              <div className="mono" style={{ fontSize: 12, letterSpacing: '0.16em', color: 'var(--fg-3)', textAlign: 'right' }}>{L.hot ? '★ FOCUS' : ''}</div>
            </div>
          ))}
        </div>
      </Stage>
      <Params rows={[
        { k: 'STACK', v: '上窄下宽视觉错觉 · 实际等高更稳' },
        { k: 'L 编号', v: '左侧 mono · 从上往下递减' },
        { k: 'FOCUS', v: '当前讨论层 · 边框 accent' },
      ]} />
    </SubSec>
  );
}

/* ── C11 · Hub & Spoke ── */
function HubSpoke() {
  const spokes = [
    { angle: 0,    l: 'GitHub', s: 'CODE' },
    { angle: 60,   l: 'Slack', s: 'COMM' },
    { angle: 120,  l: 'Notion', s: 'DOCS', hot: true },
    { angle: 180,  l: 'Calendar', s: 'TIME' },
    { angle: 240,  l: 'Linear', s: 'TASK', hot: true },
    { angle: 300,  l: 'Email', s: 'INBOX' },
  ];
  const cx = 700, cy = 320, r = 240;
  return (
    <SubSec name="C11 · Hub & Spoke" tag="CENTRALIZED SYSTEM">
      <Stage pattern="dot" label="● B-ROLL · STRUCT" labelR="08.C11">
        <svg viewBox="0 0 1400 640" preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          {spokes.map((s, i) => {
            const x = cx + r * Math.cos(s.angle * Math.PI / 180);
            const y = cy + r * Math.sin(s.angle * Math.PI / 180);
            return (
              <g key={i}>
                <line x1={cx} y1={cy} x2={x} y2={y} stroke={s.hot ? 'var(--accent)' : 'var(--line-2)'} strokeWidth="1.5" strokeDasharray={s.hot ? undefined : '4 4'} />
                <FNode x={x - 100} y={y - 36} w={200} h={72} label={s.l} sub={s.s} hot={s.hot} />
              </g>
            );
          })}
          {/* hub */}
          <circle cx={cx} cy={cy} r="80" fill="var(--accent)" />
          <text x={cx} y={cy - 4} textAnchor="middle" fontFamily="var(--f-mono)" fontSize="13" letterSpacing="0.2em" fill="rgba(0,0,0,.55)">HUB</text>
          <text x={cx} y={cy + 24} textAnchor="middle" fontFamily="var(--f-cn)" fontSize="22" fontWeight="800" fill="var(--bg)">AI Agent</text>
        </svg>
      </Stage>
      <Params rows={[
        { k: 'HUB', v: '中心实心 accent 圆 80px' },
        { k: 'SPOKE', v: '6 个方向 · 主连虚线 + 重点实线' },
        { k: 'RULE', v: 'Hub 永远在视觉中心' },
      ]} />
    </SubSec>
  );
}

/* ── C12 · 网格地图 ── */
function GridMap() {
  // 8x5 cluster grid with active/idle/error states
  const cols = 12, rows = 6;
  const cells = [];
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const seed = (r * 7 + c * 13) % 11;
    let state = 'idle';
    if (seed < 5) state = 'active';
    else if (seed === 7) state = 'error';
    cells.push({ r, c, state });
  }
  const colorMap = { active: 'var(--accent)', idle: 'rgba(255,255,255,.16)', error: 'var(--red)' };
  return (
    <SubSec name="C12 · 网格地图 · Grid Map" tag="CLUSTER TOPOLOGY">
      <Stage pattern="grid" label="● B-ROLL · STRUCT" labelR="08.C12">
        <div style={{ position: 'absolute', top: '6%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>GPU CLUSTER · 72 NODES</div>
          <div className="cn" style={{ fontSize: 26, fontWeight: 800, marginTop: 4 }}>实时拓扑视图</div>
        </div>
        <div style={{ position: 'absolute', top: '6%', right: '6%', display: 'flex', gap: 18 }}>
          {[{ s: 'ACTIVE', c: colorMap.active, n: 32 }, { s: 'IDLE', c: colorMap.idle, n: 38 }, { s: 'ERROR', c: colorMap.error, n: 2 }].map(L => (
            <div key={L.s} style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <span style={{ width: 12, height: 12, background: L.c }} />
              <span className="mono" style={{ fontSize: 13, color: 'var(--fg-2)' }}>{L.s} · {L.n}</span>
            </div>
          ))}
        </div>
        <div style={{ position: 'absolute', inset: '30% 6% 8% 6%', display: 'grid', gridTemplateColumns: `repeat(${cols}, 1fr)`, gridTemplateRows: `repeat(${rows}, 1fr)`, gap: 8 }}>
          {cells.map((cell, i) => (
            <div key={i} style={{
              background: colorMap[cell.state],
              borderRadius: 2,
              animation: cell.state === 'active' ? 'pulse 2.4s ease-in-out infinite' : undefined,
              animationDelay: `${(cell.r + cell.c) * 0.08}s`,
            }} />
          ))}
        </div>
      </Stage>
      <Params rows={[
        { k: 'GRID', v: '12×6 单元格 · 间距 8px' },
        { k: 'STATE', v: '色映射：active accent · idle 16%白 · error red' },
        { k: 'ANIM', v: 'active 单元呼吸 pulse · 错位 delay' },
      ]} />
    </SubSec>
  );
}

Object.assign(window, { Structures2Section });
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_BROLL_STRUCTURES2_JSX_8D987140D4

# video-spec-builder/Full Code/sections/broll-thinking.jsx
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/broll-thinking.jsx")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/broll-thinking.jsx" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_BROLL_THINKING_JSX_3C557D5B4A'
/* ================================================================
   sections/broll-thinking.jsx — 09 · D 类 · 结构化思考 7 款
   compare-table · swot · fishbone · timeline · gantt · kanban · card-grid
   ================================================================ */

function ThinkingSection() {
  return (
    <Section id="thinking" num="09" title="B-roll · 结构化思考"
      desc="讲<b>比较 · 分析 · 时间 · 待办</b>时用。共用语法：<em>网格 + hairline 边框 + mono 表头</em>。模版化最强 → 直接套数据。">
      <CompareTable /><SWOT /><Fishbone /><TimelineRow />
      <Gantt /><KanbanBoard /><CardGrid />
    </Section>
  );
}

/* ── D1 · 对比表 ── */
function CompareTable() {
  const rows = [
    { k: '上下文长度',  vals: ['200K', '128K', '1M'],     winIdx: 2 },
    { k: '价格 / 1M',    vals: ['$3.00', '$2.50', '$1.25'], winIdx: 2 },
    { k: '中文表现',    vals: ['★★★★★', '★★★★☆', '★★★★☆'], winIdx: 0 },
    { k: '函数调用',    vals: ['原生', '原生', '原生'],     winIdx: null },
    { k: '视觉理解',    vals: ['支持', '支持', '支持'],     winIdx: null },
    { k: '免费层',      vals: ['—',    '—',    '✓'],        winIdx: 2 },
  ];
  const cols = ['Claude 3.5', 'GPT-4o', 'Gemini 1.5'];
  return (
    <SubSec name="D1 · 对比表 · Comparison Table" tag="A VS B VS C">
      <Stage pattern="grid" label="● B-ROLL · THINK" labelR="09.D1">
        <div style={{ position: 'absolute', top: '6%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>MODEL COMPARISON · 6 DIMENSIONS</div>
        </div>
        <div style={{ position: 'absolute', inset: '18% 6% 6% 6%' }}>
          {/* header */}
          <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr 1fr 1fr', borderBottom: '1px solid var(--line-2)', paddingBottom: 14, marginBottom: 14 }}>
            <div className="meta" style={{ color: 'var(--fg-3)' }}>DIMENSION</div>
            {cols.map((c, i) => (
              <div key={i} className="cn" style={{ fontSize: 20, fontWeight: 800, color: 'var(--fg)' }}>{c}</div>
            ))}
          </div>
          {/* rows */}
          {rows.map((r, ri) => (
            <div key={ri} style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr 1fr 1fr', alignItems: 'center', padding: '14px 0', borderBottom: '1px solid var(--line)' }}>
              <div className="cn" style={{ fontSize: 18, color: 'var(--fg-2)' }}>{r.k}</div>
              {r.vals.map((v, vi) => (
                <div key={vi} className="mono" style={{ fontSize: 18, fontWeight: vi === r.winIdx ? 800 : 400, color: vi === r.winIdx ? 'var(--accent)' : 'var(--fg)' }}>
                  {vi === r.winIdx && <span style={{ marginRight: 6, color: 'var(--accent)' }}>★</span>}
                  {v}
                </div>
              ))}
            </div>
          ))}
        </div>
      </Stage>
      <Params rows={[
        { k: 'HEADER', v: '左 mono caps 维度 · 右 cn 800 候选名' },
        { k: 'WIN', v: '该行最优 accent + ★ 前缀' },
        { k: 'ROW', v: 'hairline 分隔 · 不画竖线' },
      ]} />
    </SubSec>
  );
}

/* ── D2 · SWOT ── */
function SWOT() {
  const quads = [
    { k: 'S', name: 'STRENGTHS',     cn: '优势', tone: 'accent', items: ['模型质量行业第一', '中文语料丰富', '安全对齐扎实'] },
    { k: 'W', name: 'WEAKNESSES',    cn: '劣势', tone: 'fg',     items: ['推理成本偏高', '上下文短于竞品'] },
    { k: 'O', name: 'OPPORTUNITIES', cn: '机会', tone: 'accent', items: ['企业 RAG 市场', 'Agent 标准化', '端侧推理'] },
    { k: 'T', name: 'THREATS',       cn: '威胁', tone: 'fg',     items: ['开源追赶速度', '价格战', '监管不确定'] },
  ];
  return (
    <SubSec name="D2 · SWOT 四宫格" tag="STRATEGIC ANALYSIS">
      <Stage pattern="grid" label="● B-ROLL · THINK" labelR="09.D2">
        <div style={{ position: 'absolute', inset: '6%', display: 'grid', gridTemplateColumns: '1fr 1fr', gridTemplateRows: '1fr 1fr', gap: 16 }}>
          {quads.map((q, i) => (
            <div key={i} style={{
              border: '1px solid',
              borderColor: q.tone === 'accent' ? 'var(--accent)' : 'var(--line-2)',
              background: q.tone === 'accent' ? 'rgba(255,107,61,.04)' : 'transparent',
              padding: '28px 32px',
              display: 'flex',
              flexDirection: 'column',
              gap: 18,
            }}>
              <div style={{ display: 'flex', alignItems: 'baseline', gap: 14, borderBottom: '1px solid var(--line)', paddingBottom: 14 }}>
                <div className="mono" style={{ fontSize: 56, fontWeight: 800, color: q.tone === 'accent' ? 'var(--accent)' : 'var(--fg-3)', lineHeight: 1 }}>{q.k}</div>
                <div>
                  <div className="meta" style={{ color: q.tone === 'accent' ? 'var(--accent)' : 'var(--fg-3)' }}>{q.name}</div>
                  <div className="cn" style={{ fontSize: 24, fontWeight: 800 }}>{q.cn}</div>
                </div>
              </div>
              <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: 10 }}>
                {q.items.map((it, ii) => (
                  <li key={ii} className="cn" style={{ fontSize: 17, color: 'var(--fg-2)', position: 'relative', paddingLeft: 18 }}>
                    <span style={{ position: 'absolute', left: 0, top: 9, width: 8, height: 1, background: q.tone === 'accent' ? 'var(--accent)' : 'var(--fg-3)' }} />
                    {it}
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </Stage>
      <Params rows={[
        { k: 'QUAD', v: '2×2 等宽 · S/O 同色 (正向) · W/T 中性' },
        { k: 'LETTER', v: 'mono 800 · 56px · 整格视觉锚' },
        { k: 'ITEM', v: '8px 横杠 + 中文项 (不用圆点)' },
      ]} />
    </SubSec>
  );
}

/* ── D3 · 鱼骨图 ── */
function Fishbone() {
  const causes = [
    { side: 'top',    x: 220, l: '人员',  items: ['经验不足', '沟通不畅'] },
    { side: 'top',    x: 460, l: '方法',  items: ['流程缺失', '复审跳过'], hot: true },
    { side: 'top',    x: 700, l: '工具',  items: ['监控缺失'] },
    { side: 'bottom', x: 340, l: '环境',  items: ['代码冻结期'] },
    { side: 'bottom', x: 580, l: '数据',  items: ['训练集偏斜', '冷启动'] },
    { side: 'bottom', x: 820, l: '反馈',  items: ['延迟过长'], hot: true },
  ];
  return (
    <SubSec name="D3 · 鱼骨图 · Fishbone" tag="ROOT CAUSE ANALYSIS">
      <Stage pattern="dot" label="● B-ROLL · THINK" labelR="09.D3">
        <svg viewBox="0 0 1200 520" preserveAspectRatio="xMidYMid meet" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          {/* spine */}
          <line x1="80" y1="260" x2="1040" y2="260" stroke="var(--line-2)" strokeWidth="2" />
          <polygon points="1040,260 1028,252 1028,268" fill="var(--accent)" />
          {/* head */}
          <rect x="1040" y="220" width="120" height="80" rx="6" fill="var(--accent)" />
          <text x="1100" y="248" textAnchor="middle" fontFamily="var(--f-mono)" fontSize="11" letterSpacing="0.16em" fill="rgba(0,0,0,.55)">PROBLEM</text>
          <text x="1100" y="276" textAnchor="middle" fontFamily="var(--f-cn)" fontSize="18" fontWeight="800" fill="var(--bg)">线上事故</text>
          {/* bones */}
          {causes.map((c, i) => {
            const yEnd = c.side === 'top' ? 80 : 440;
            const y0 = 260;
            const c0 = c.hot ? 'var(--accent)' : 'var(--line-2)';
            return (
              <g key={i}>
                <line x1={c.x} y1={y0} x2={c.x - (c.side === 'top' ? 80 : -80)} y2={yEnd} stroke={c0} strokeWidth="1.5" />
                <text x={c.x - (c.side === 'top' ? 90 : -90)} y={yEnd + (c.side === 'top' ? -8 : 18)} textAnchor={c.side === 'top' ? 'end' : 'start'} fontFamily="var(--f-cn)" fontSize="18" fontWeight="800" fill={c.hot ? 'var(--accent)' : 'var(--fg)'}>{c.l}</text>
                {c.items.map((it, ii) => {
                  const dy = c.side === 'top' ? -50 - ii * 32 : 50 + ii * 32;
                  const xMid = c.x + (c.side === 'top' ? -40 : 40) - (c.side === 'top' ? 80 : -80) * (Math.abs(dy) / 180);
                  return (
                    <g key={ii}>
                      <line x1={xMid} y1={y0 + dy} x2={xMid + (c.side === 'top' ? -30 : 30)} y2={y0 + dy} stroke="var(--line-3)" strokeWidth="1" />
                      <text x={xMid + (c.side === 'top' ? -38 : 38)} y={y0 + dy + 5} textAnchor={c.side === 'top' ? 'end' : 'start'} fontFamily="var(--f-cn)" fontSize="14" fill="var(--fg-2)">{it}</text>
                    </g>
                  );
                })}
              </g>
            );
          })}
        </svg>
      </Stage>
      <Params rows={[
        { k: 'SPINE', v: '主干水平 · 头为问题 · 尾向左' },
        { k: 'BONES', v: '6 类成因斜插 · 主因 accent' },
        { k: 'SUB', v: '小刺横向 · 14px 细节因素' },
      ]} />
    </SubSec>
  );
}

/* ── D4 · 时间线 ── */
function TimelineRow() {
  const events = [
    { d: '2017',  l: 'Attention Is All You Need', s: 'TRANSFORMER' },
    { d: '2020',  l: 'GPT-3 · 175B 参数',         s: 'SCALING LAW', hot: true },
    { d: '2022',  l: 'ChatGPT 发布',              s: 'PUBLIC AI', hot: true },
    { d: '2023',  l: 'GPT-4 · 多模态',            s: 'MULTIMODAL' },
    { d: '2024',  l: 'Claude 3.5 · Agent',        s: 'TOOL USE', hot: true },
    { d: '2025+', l: '?',                          s: 'AGI?' },
  ];
  return (
    <SubSec name="D4 · 时间线 · Timeline" tag="HISTORICAL EVOLUTION">
      <Stage pattern="grid" label="● B-ROLL · THINK" labelR="09.D4">
        <div style={{ position: 'absolute', top: '8%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>LLM HISTORY · 8 YEARS</div>
          <div className="cn" style={{ fontSize: 28, fontWeight: 800, marginTop: 4 }}>从 Transformer 到 Agent</div>
        </div>
        <div style={{ position: 'absolute', inset: '36% 4% 14% 4%' }}>
          {/* line */}
          <div style={{ position: 'absolute', top: '50%', left: 0, right: 0, height: 1, background: 'var(--line-2)' }} />
          {/* events */}
          <div style={{ position: 'absolute', inset: 0, display: 'grid', gridTemplateColumns: `repeat(${events.length}, 1fr)` }}>
            {events.map((e, i) => (
              <div key={i} style={{ position: 'relative', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
                {/* dot */}
                <div style={{ position: 'absolute', top: '50%', left: '50%', transform: 'translate(-50%,-50%)', width: e.hot ? 18 : 10, height: e.hot ? 18 : 10, borderRadius: '50%', background: e.hot ? 'var(--accent)' : 'var(--fg-2)', border: '2px solid var(--bg)' }} />
                {/* upper card */}
                {i % 2 === 0 && (
                  <div style={{ position: 'absolute', bottom: 'calc(50% + 24px)', textAlign: 'center', width: '90%' }}>
                    <div className="meta" style={{ color: e.hot ? 'var(--accent)' : 'var(--fg-3)' }}>{e.s}</div>
                    <div className="cn" style={{ fontSize: 18, fontWeight: 800, marginTop: 4, color: e.hot ? 'var(--fg)' : 'var(--fg-2)' }}>{e.l}</div>
                  </div>
                )}
                {/* date */}
                <div className="mono" style={{ position: 'absolute', top: 'calc(50% + 20px)', fontSize: 22, fontWeight: 800, color: e.hot ? 'var(--accent)' : 'var(--fg-2)' }}>{e.d}</div>
                {/* lower card */}
                {i % 2 === 1 && (
                  <div style={{ position: 'absolute', top: 'calc(50% + 56px)', textAlign: 'center', width: '90%' }}>
                    <div className="meta" style={{ color: e.hot ? 'var(--accent)' : 'var(--fg-3)' }}>{e.s}</div>
                    <div className="cn" style={{ fontSize: 18, fontWeight: 800, marginTop: 4, color: e.hot ? 'var(--fg)' : 'var(--fg-2)' }}>{e.l}</div>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </Stage>
      <Params rows={[
        { k: 'AXIS', v: '水平 hairline · 等距分布' },
        { k: 'EVENT', v: '上下交错卡片 · 减少拥挤' },
        { k: 'DOT', v: '关键事件 accent + 大尺寸' },
      ]} />
    </SubSec>
  );
}

/* ── D5 · 甘特图 ── */
function Gantt() {
  const tasks = [
    { l: '需求评审',     start: 0,  dur: 1, color: 'fg-2' },
    { l: '架构设计',     start: 1,  dur: 2, color: 'fg-2' },
    { l: '模型训练',     start: 2,  dur: 4, color: 'accent' },
    { l: '联调测试',     start: 5,  dur: 2, color: 'fg-2' },
    { l: '灰度上线',     start: 7,  dur: 1, color: 'accent' },
    { l: '复盘',         start: 8,  dur: 1, color: 'fg-2' },
  ];
  const weeks = 10;
  return (
    <SubSec name="D5 · 甘特图 · Gantt" tag="PROJECT TIMELINE">
      <Stage pattern="grid" label="● B-ROLL · THINK" labelR="09.D5">
        <div style={{ position: 'absolute', top: '6%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>RAG V2 · Q1 ROADMAP</div>
        </div>
        <div style={{ position: 'absolute', inset: '16% 4% 6% 4%' }}>
          {/* week header */}
          <div style={{ display: 'grid', gridTemplateColumns: `200px repeat(${weeks}, 1fr)`, borderBottom: '1px solid var(--line-2)', paddingBottom: 10, marginBottom: 14 }}>
            <div />
            {Array.from({ length: weeks }, (_, i) => (
              <div key={i} className="meta" style={{ textAlign: 'center', color: 'var(--fg-3)' }}>W{i + 1}</div>
            ))}
          </div>
          {/* rows */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
            {tasks.map((t, i) => (
              <div key={i} style={{ display: 'grid', gridTemplateColumns: `200px repeat(${weeks}, 1fr)`, alignItems: 'center', gap: 0 }}>
                <div className="cn" style={{ fontSize: 17, fontWeight: 600, color: 'var(--fg)' }}>{t.l}</div>
                {Array.from({ length: weeks }, (_, ci) => {
                  const active = ci >= t.start && ci < t.start + t.dur;
                  return (
                    <div key={ci} style={{
                      height: 26,
                      margin: '0 2px',
                      background: active ? (t.color === 'accent' ? 'var(--accent)' : 'rgba(255,255,255,.22)') : 'transparent',
                      borderRadius: 2,
                    }} />
                  );
                })}
              </div>
            ))}
          </div>
        </div>
      </Stage>
      <Params rows={[
        { k: 'GRID', v: '左列任务名 · 右侧周柱' },
        { k: 'BAR', v: '高 26px · 2px 圆角 · 关键里程碑 accent' },
        { k: 'HEADER', v: 'W1-W10 mono caps · hairline 分隔' },
      ]} />
    </SubSec>
  );
}

/* ── D6 · Kanban ── */
function KanbanBoard() {
  const cols = [
    { l: 'BACKLOG',     cn: '待办',  items: [
      { t: '调研 Embedding v3', tag: 'RESEARCH' },
      { t: '修复缓存 TTL', tag: 'BUG' },
      { t: '文档更新', tag: 'DOC' },
    ] },
    { l: 'IN PROGRESS', cn: '进行中', hot: true, items: [
      { t: 'Reranker 训练', tag: 'ML', hot: true },
      { t: 'Agent 工具集成', tag: 'FEATURE', hot: true },
    ] },
    { l: 'REVIEW',      cn: '复审',  items: [
      { t: '提示词模板库', tag: 'DESIGN' },
    ] },
    { l: 'DONE',        cn: '完成',  items: [
      { t: '上线 v2.3', tag: 'RELEASE' },
      { t: '性能基线建立', tag: 'INFRA' },
      { t: '团队培训', tag: 'OPS' },
    ] },
  ];
  return (
    <SubSec name="D6 · Kanban 看板" tag="STATUS COLUMNS">
      <Stage pattern="dot" label="● B-ROLL · THINK" labelR="09.D6">
        <div style={{ position: 'absolute', top: '6%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>TEAM SPRINT · WEEK 24</div>
        </div>
        <div style={{ position: 'absolute', inset: '16% 4% 6% 4%', display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16 }}>
          {cols.map((c, i) => (
            <div key={i} style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              <div style={{ paddingBottom: 12, borderBottom: '1px solid', borderColor: c.hot ? 'var(--accent)' : 'var(--line-2)' }}>
                <div className="meta" style={{ color: c.hot ? 'var(--accent)' : 'var(--fg-3)' }}>{c.l} · {c.items.length}</div>
                <div className="cn" style={{ fontSize: 20, fontWeight: 800, marginTop: 4, color: c.hot ? 'var(--accent)' : 'var(--fg)' }}>{c.cn}</div>
              </div>
              {c.items.map((it, ii) => (
                <div key={ii} style={{
                  background: 'var(--bg-card)',
                  border: '1px solid',
                  borderColor: it.hot ? 'var(--accent)' : 'var(--line)',
                  borderRadius: 6,
                  padding: 16,
                }}>
                  <div className="meta" style={{ marginBottom: 8, color: it.hot ? 'var(--accent)' : 'var(--fg-3)' }}>{it.tag}</div>
                  <div className="cn" style={{ fontSize: 16, fontWeight: 600, color: 'var(--fg)' }}>{it.t}</div>
                </div>
              ))}
            </div>
          ))}
        </div>
      </Stage>
      <Params rows={[
        { k: 'COL', v: '4 列等宽 · 当前列 accent 头' },
        { k: 'CARD', v: '上 mono 标签 · 下 中文 任务' },
        { k: 'COUNT', v: '列头跟数量 · 一眼看负载' },
      ]} />
    </SubSec>
  );
}

/* ── D7 · 卡片网格 ── */
function CardGrid() {
  const items = [
    { n: '01', l: 'Chain-of-Thought', s: '让模型分步推理' },
    { n: '02', l: 'Few-Shot', s: '示例引导格式', hot: true },
    { n: '03', l: 'ReAct', s: '思考 + 行动循环' },
    { n: '04', l: 'Self-Consistency', s: '采样多次取多数' },
    { n: '05', l: 'Tree of Thoughts', s: '搜索式推理树' },
    { n: '06', l: 'Reflexion', s: '失败后自我反思', hot: true },
    { n: '07', l: 'RAG', s: '检索增强生成' },
    { n: '08', l: 'Function Call', s: '工具调用结构化' },
  ];
  return (
    <SubSec name="D7 · 卡片网格 · Card Grid" tag="CONCEPT GALLERY">
      <Stage pattern="dot" label="● B-ROLL · THINK" labelR="09.D7">
        <div style={{ position: 'absolute', top: '6%', left: '6%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>PROMPTING TECHNIQUES · 8 PATTERNS</div>
        </div>
        <div style={{ position: 'absolute', inset: '18% 4% 6% 4%', display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gridTemplateRows: 'repeat(2, 1fr)', gap: 16 }}>
          {items.map((it, i) => (
            <div key={i} style={{
              background: it.hot ? 'var(--bg-card)' : 'transparent',
              border: '1px solid',
              borderColor: it.hot ? 'var(--accent)' : 'var(--line)',
              borderRadius: 6,
              padding: 22,
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
            }}>
              <div className="mono" style={{ fontSize: 14, letterSpacing: '0.2em', color: it.hot ? 'var(--accent)' : 'var(--fg-3)' }}>{it.n}</div>
              <div>
                <div className="cn" style={{ fontSize: 22, fontWeight: 800, color: 'var(--fg)', marginBottom: 6 }}>{it.l}</div>
                <div className="cn" style={{ fontSize: 14, color: 'var(--fg-2)' }}>{it.s}</div>
              </div>
            </div>
          ))}
        </div>
      </Stage>
      <Params rows={[
        { k: 'GRID', v: '4×2 · 等宽等高 · 16px gap' },
        { k: 'CARD', v: '左上编号 + 左下标题 + 副标' },
        { k: 'HOT', v: '推荐项整张 fill bg-card + accent 边' },
      ]} />
    </SubSec>
  );
}

Object.assign(window, { ThinkingSection });
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_BROLL_THINKING_JSX_3C557D5B4A

# video-spec-builder/Full Code/sections/broll-ui.jsx
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/broll-ui.jsx")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/broll-ui.jsx" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_BROLL_UI_JSX_4CBC94ECF9'
/* ================================================================
   sections/broll-ui.jsx — 03 · B-roll · 仿真 UI
   终端 · 浏览器 · 对话 · 代码 · API · 仪表盘
   ================================================================ */
function FakeUISection() {
  return (
    <Section id="ui" num="03" title="B-roll · 仿真 UI"
      desc="讲 AI 教程必备：<b>终端 · 浏览器 · 对话 · 代码 · API · 仪表盘</b>。所有 UI mock 共享同一规则 —— <em>极简</em>、<em>真实可信</em>、<em>不要拟物窗口</em>。窗口装饰只保留三个灰点 + 一条 hairline 头。">
      <Terminal />
      <Chat />
      <Browser />
      <CodeEditor />
      <ApiCall />
      <Dashboard />
    </Section>
  );
}

/* ---------- A · Terminal ---------- */
function Terminal() {
  const [chars, setChars] = React.useState(0);
  const cmd = '$ claude run "explain RAG in one line"';
  React.useEffect(() => {
    const id = setInterval(() => setChars(c => (c >= cmd.length ? 0 : c + 1)), 60);
    return () => clearInterval(id);
  }, []);
  return (
    <SubSec name="终端 · Terminal" tag="CLI MOCK">
      <Stage pattern="dot" label="● B-ROLL" labelR="03.A">
        <WindowChrome title="~/projects/rag-demo · zsh">
          <div className="mono" style={{ padding: '28px 32px', fontSize: 30, lineHeight: 1.75, color: 'var(--fg)' }}>
            <span style={{ color: 'var(--accent)' }}>{cmd.slice(0, chars)}</span>
            <span style={{ display: 'inline-block', width: 10, height: 18, background: 'var(--accent)', verticalAlign: '-3px', animation: 'cb 1s steps(2) infinite' }} />
            <div style={{ color: 'var(--fg-2)', marginTop: 14 }}>→ Retrieval-Augmented Generation: 给模型外接资料库再生成。</div>
            <div style={{ color: 'var(--fg-3)', marginTop: 6, fontSize: 22 }}>↳ tokens 23 · 412ms · $0.0008</div>
          </div>
        </WindowChrome>
        <style>{`@keyframes cb { 50% { opacity: 0 } }`}</style>
      </Stage>
      <Params rows={[
        { k: 'FONT', v: 'Geist Mono 30px (within stage)' },
        { k: 'BG', v: 'var(--bg-card) · hairline border' },
        { k: 'CURSOR', v: '10×18 实块 · 1s blink · accent' },
        { k: 'TYPE SPEED', v: '60ms / char' },
        { k: 'META TAIL', v: 'tokens · 延迟 · $ 成本（fg-3）' },
      ]} />
    </SubSec>
  );
}

/* ---------- B · Chat ---------- */
function Chat() {
  return (
    <SubSec name="对话流 · Chat Thread" tag="LLM CONVERSATION">
      <Stage pattern="dot" label="● B-ROLL" labelR="03.B">
        <div style={{ position: 'absolute', inset: '10% 16%', display: 'flex', flexDirection: 'column', gap: 14 }}>
          <Bubble role="user">RAG 跟 fine-tuning 啥区别？</Bubble>
          <Bubble role="ai">RAG 是<span style={{ color: 'var(--accent)' }}>开卷考试</span>—— 临时查资料。fine-tuning 是<span style={{ color: 'var(--accent)' }}>背书</span>—— 把知识焊进模型权重。</Bubble>
          <Bubble role="user" pending>那我应该选哪个 ▍</Bubble>
        </div>
      </Stage>
      <Params rows={[
        { k: 'USER BUBBLE', v: '右对齐 · accent 描边 · bg 透明' },
        { k: 'AI BUBBLE', v: '左对齐 · bg-card 填充 · 无边' },
        { k: 'TYPING', v: '末尾光标 ▍' },
        { k: 'MAX WIDTH', v: '70% · 留出对侧呼吸' },
      ]} />
    </SubSec>
  );
}
function Bubble({ role, pending, children }) {
  const isUser = role === 'user';
  return (
    <div style={{ alignSelf: isUser ? 'flex-end' : 'flex-start', maxWidth: '70%' }}>
      <div className="meta" style={{ marginBottom: 4, textAlign: isUser ? 'right' : 'left', color: isUser ? 'var(--accent)' : 'var(--fg-3)' }}>{isUser ? 'YOU' : 'CLAUDE'}</div>
      <div className="cn" style={{
        padding: '24px 30px',
        background: isUser ? 'transparent' : 'var(--bg-card)',
        border: isUser ? '1px solid var(--accent)' : '1px solid var(--line)',
        borderRadius: 10, fontSize: 30, fontWeight: 400, lineHeight: 1.45,
        opacity: pending ? 0.7 : 1,
      }}>{children}</div>
    </div>
  );
}

/* ---------- C · Browser ---------- */
function Browser() {
  return (
    <SubSec name="浏览器 · Browser" tag="URL + VIEWPORT">
      <Stage pattern="dot" label="● B-ROLL" labelR="03.C">
        <WindowChrome
          tabs={['claude.ai/chat', 'docs · arxiv', '+']}
          urlMode
          url="claude.ai/new?q=rag"
        >
          <div style={{ padding: '24px 32px' }}>
            <div className="meta" style={{ color: 'var(--accent)', marginBottom: 12 }}>● LIVE</div>
            <div className="cn" style={{ fontSize: 44, fontWeight: 800, letterSpacing: '-0.018em', lineHeight: 1.1, marginBottom: 14 }}>
              问 Claude 任何关于 RAG 的问题
            </div>
            <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
              <div style={{ flex: 1, height: 56, border: '1px solid var(--line-2)', borderRadius: 6, display: 'flex', alignItems: 'center', padding: '0 16px' }}>
                <span className="cn" style={{ fontSize: 22, color: 'var(--fg-3)' }}>How does retrieval work?</span>
              </div>
              <div style={{ width: 56, height: 56, background: 'var(--accent)', borderRadius: 6, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'var(--f-mono)', fontWeight: 800, color: 'var(--bg)', fontSize: 22 }}>↑</div>
            </div>
          </div>
        </WindowChrome>
      </Stage>
      <Params rows={[
        { k: 'CHROME', v: '三点 + tab 行 + URL 框 · 全部 hairline' },
        { k: 'URL', v: 'Geist Mono · 不显示 https:// 前缀' },
        { k: 'CTA', v: '正方形 accent 按钮 · 单字符' },
        { k: 'NO FAVICON', v: '保持极简' },
      ]} />
    </SubSec>
  );
}

/* ---------- D · Code Editor ---------- */
function CodeEditor() {
  return (
    <SubSec name="代码 · Code Editor" tag="SYNTAX HIGHLIGHTED">
      <Stage pattern="dot" label="● B-ROLL" labelR="03.D">
        <WindowChrome title="rag.py · python 3.12" sideBar>
          <pre className="mono" style={{ margin: 0, padding: '24px 28px', fontSize: 22, lineHeight: 1.55, color: 'var(--fg)' }}>
<Ln n={1}><Kw>from</Kw> claude <Kw>import</Kw> retrieve, ask</Ln>
<Ln n={2}> </Ln>
<Ln n={3}>docs <Op>=</Op> retrieve(<Str>"vector_db"</Str>, q<Op>=</Op>question)</Ln>
<Ln n={4}>answer <Op>=</Op> ask(question, context<Op>=</Op>docs)</Ln>
<Ln n={5}> </Ln>
<Ln n={6} hot><Co># ← grounded in real sources</Co></Ln>
          </pre>
        </WindowChrome>
      </Stage>
      <Params rows={[
        { k: 'PALETTE', v: 'keyword=accent · string=fg-2 · comment=fg-3 italic' },
        { k: 'GUTTER', v: '行号 mono · fg-3 · 1ch 右对齐' },
        { k: 'HOT LINE', v: '当前讲解行：左侧 2px accent 竖条' },
        { k: 'SIDEBAR', v: '可选文件树 · 32px 宽' },
      ]} />
    </SubSec>
  );
}
function Ln({ n, hot, children }) {
  return (
    <div style={{ display: 'grid', gridTemplateColumns: '32px 1fr', alignItems: 'baseline', gap: 12, position: 'relative', padding: '2px 0' }}>
      {hot && <span style={{ position: 'absolute', left: -28, top: 4, bottom: 4, width: 2, background: 'var(--accent)' }} />}
      <span style={{ color: 'var(--fg-3)', textAlign: 'right' }}>{n}</span>
      <span>{children}</span>
    </div>
  );
}
function Kw({ children }) { return <span style={{ color: 'var(--accent)' }}>{children}</span>; }
function Str({ children }) { return <span style={{ color: 'var(--fg-2)' }}>{children}</span>; }
function Op({ children }) { return <span style={{ color: 'var(--fg-3)' }}>{children}</span>; }
function Co({ children }) { return <span style={{ color: 'var(--fg-3)', fontStyle: 'italic' }}>{children}</span>; }

/* ---------- E · API call ---------- */
function ApiCall() {
  return (
    <SubSec name="API 调用 · Request / Response" tag="REST · JSON">
      <Stage pattern="dot" label="● B-ROLL" labelR="03.E">
        <div style={{ position: 'absolute', inset: '12% 8%', display: 'grid', gridTemplateColumns: '1fr 40px 1fr', alignItems: 'stretch', gap: 0 }}>
          <Panel verb="POST" path="/v1/messages" tone="req">
            <PanelLine k='"model"'    v='"claude-haiku-4-5"' />
            <PanelLine k='"messages"' v='[ … ]' />
            <PanelLine k='"max_tokens"' v='1024' />
          </Panel>
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 8 }}>
            <div className="meta" style={{ color: 'var(--accent)' }}>312ms</div>
            <div style={{ width: 0, height: 0, borderLeft: '8px solid var(--accent)', borderTop: '5px solid transparent', borderBottom: '5px solid transparent' }} />
          </div>
          <Panel verb="200" path="ok · 1.2KB" tone="res">
            <PanelLine k='"id"'      v='"msg_01H…"' />
            <PanelLine k='"content"' v='"RAG = 开卷考试 …"' accent />
            <PanelLine k='"stop"'    v='"end_turn"' />
          </Panel>
        </div>
      </Stage>
      <Params rows={[
        { k: 'LAYOUT', v: '左请求 · 中延迟 · 右响应' },
        { k: 'VERB', v: 'POST = accent · 200 = green · err = red' },
        { k: 'KEY-VAL', v: '键 fg-3 · 值 fg / accent' },
        { k: 'LATENCY', v: '中间显示真实毫秒数（教学可信感）' },
      ]} />
    </SubSec>
  );
}
function Panel({ verb, path, tone, children }) {
  const isReq = tone === 'req';
  return (
    <div style={{ background: 'var(--bg-card)', border: '1px solid var(--line)', borderRadius: 8, overflow: 'hidden', display: 'flex', flexDirection: 'column' }}>
      <div style={{ padding: '12px 18px', borderBottom: '1px solid var(--line)', display: 'flex', alignItems: 'center', gap: 12 }}>
        <span className="mono" style={{ fontSize: 18, fontWeight: 800, color: isReq ? 'var(--accent)' : 'var(--green)', letterSpacing: 0.5 }}>{verb}</span>
        <span className="mono" style={{ fontSize: 18, color: 'var(--fg-2)' }}>{path}</span>
      </div>
      <div className="mono" style={{ padding: '16px 18px', fontSize: 22, lineHeight: 1.7, flex: 1 }}>{children}</div>
    </div>
  );
}
function PanelLine({ k, v, accent }) {
  return (
    <div style={{ display: 'flex', gap: 12, whiteSpace: 'nowrap', overflow: 'hidden' }}>
      <span style={{ color: 'var(--fg-3)' }}>{k}:</span>
      <span style={{ color: accent ? 'var(--accent)' : 'var(--fg)' }}>{v}</span>
    </div>
  );
}

/* ---------- F · Dashboard ---------- */
function Dashboard() {
  return (
    <SubSec name="仪表盘 · Dashboard" tag="LIVE METRICS">
      <Stage pattern="graph" label="● B-ROLL" labelR="03.F">
        <div style={{ position: 'absolute', inset: '12% 6%', display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gridTemplateRows: 'auto 1fr', gap: 14 }}>
          <KPI label="LATENCY · p50" v="312" unit="ms" />
          <KPI label="TOKENS / S" v="84.2" unit="t/s" hot />
          <KPI label="COST · 1k req" v="$2.40" unit="" />
          <div style={{ gridColumn: '1 / -1', background: 'var(--bg-card)', border: '1px solid var(--line)', borderRadius: 8, padding: '18px 22px', display: 'flex', flexDirection: 'column' }}>
            <div className="meta" style={{ marginBottom: 12, display: 'flex', justifyContent: 'space-between' }}>
              <span>REQUESTS · LAST 24H</span>
              <span style={{ color: 'var(--accent)' }}>● LIVE</span>
            </div>
            <Sparkline />
          </div>
        </div>
      </Stage>
      <Params rows={[
        { k: 'KPI CARD', v: '巨数字 + 单位 + 标签三件套' },
        { k: 'HOT CARD', v: '一张卡左上 accent 角标（讲解焦点）' },
        { k: 'SPARKLINE', v: 'hairline · 单 accent 高亮点' },
        { k: 'LIVE TAG', v: '右上 accent 圆点 + LIVE caps' },
      ]} />
    </SubSec>
  );
}
function KPI({ label, v, unit, hot }) {
  return (
    <div style={{ position: 'relative', background: 'var(--bg-card)', border: `1px solid ${hot ? 'var(--accent)' : 'var(--line)'}`, borderRadius: 8, padding: '18px 22px' }}>
      {hot && <span style={{ position: 'absolute', top: -1, left: -1, width: 10, height: 10, background: 'var(--accent)' }} />}
      <div className="meta" style={{ marginBottom: 10 }}>{label}</div>
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 6 }}>
        <span className="big-num" style={{ fontSize: 48 }}>{v}</span>
        <span className="mono" style={{ fontSize: 18, color: 'var(--fg-3)' }}>{unit}</span>
      </div>
    </div>
  );
}
function Sparkline() {
  // 24 points, one peak emphasized
  const pts = [12, 14, 13, 18, 22, 19, 17, 20, 24, 28, 32, 30, 36, 42, 38, 48, 55, 62, 58, 64, 70, 68, 74, 80];
  const max = 80;
  const w = 100, h = 100;
  const path = pts.map((p, i) => `${i === 0 ? 'M' : 'L'} ${(i / (pts.length - 1)) * w} ${h - (p / max) * h}`).join(' ');
  const peakX = ((pts.length - 1) / (pts.length - 1)) * w;
  const peakY = h - (pts[pts.length - 1] / max) * h;
  return (
    <svg viewBox={`0 0 ${w} ${h}`} preserveAspectRatio="none" style={{ width: '100%', flex: 1, minHeight: 80 }}>
      <path d={path} fill="none" stroke="var(--fg-2)" strokeWidth="0.6" vectorEffect="non-scaling-stroke" />
      <circle cx={peakX} cy={peakY} r="1.6" fill="var(--accent)" />
    </svg>
  );
}

/* ---------- shared window chrome ---------- */
function WindowChrome({ title, tabs, urlMode, url, sideBar, children }) {
  return (
    <div style={{ position: 'absolute', inset: '12% 8%', background: 'var(--bg-card)', border: '1px solid var(--line)', borderRadius: 8, overflow: 'hidden', display: 'flex', flexDirection: 'column' }}>
      <div style={{ padding: '14px 18px', borderBottom: '1px solid var(--line)', display: 'flex', alignItems: 'center', gap: 10 }}>
        <span style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--fg-3)' }} />
        <span style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--fg-3)' }} />
        <span style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--fg-3)' }} />
        {tabs ? (
          <div style={{ display: 'flex', gap: 14, marginLeft: 16 }}>
            {tabs.map((t, i) => (
              <span key={i} className="mono" style={{ fontSize: 16, color: i === 0 ? 'var(--fg)' : 'var(--fg-3)', paddingBottom: 4, borderBottom: i === 0 ? '1px solid var(--accent)' : 'none' }}>{t}</span>
            ))}
          </div>
        ) : (
          <span className="meta" style={{ marginLeft: 8, fontSize: 13 }}>{title}</span>
        )}
      </div>
      {urlMode && (
        <div style={{ padding: '10px 18px', borderBottom: '1px solid var(--line)', display: 'flex', alignItems: 'center', gap: 10 }}>
          <span className="mono" style={{ fontSize: 16, color: 'var(--fg-3)' }}>◐</span>
          <span className="mono" style={{ fontSize: 16, color: 'var(--fg-2)' }}>{url}</span>
        </div>
      )}
      <div style={{ flex: 1, display: 'flex', minHeight: 0 }}>
        {sideBar && (
          <div style={{ width: 90, borderRight: '1px solid var(--line)', padding: '14px 10px', display: 'flex', flexDirection: 'column', gap: 6 }}>
            {['rag.py', 'utils.py', 'README'].map((f, i) => (
              <span key={i} className="mono" style={{ fontSize: 13, color: i === 0 ? 'var(--fg)' : 'var(--fg-3)', padding: '4px 6px', borderRadius: 3, background: i === 0 ? 'var(--bg-elev)' : 'transparent' }}>{f}</span>
            ))}
          </div>
        )}
        <div style={{ flex: 1, minWidth: 0 }}>{children}</div>
      </div>
    </div>
  );
}

Object.assign(window, { FakeUISection });
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_BROLL_UI_JSX_4CBC94ECF9

# video-spec-builder/Full Code/sections/foundation.jsx
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/foundation.jsx")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/foundation.jsx" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_FOUNDATION_JSX_FDD0E4807B'
/* ================================================================
   sections/foundation.jsx — 00 · 视觉地基 (SpaceX × Grok × X)
   ================================================================ */

function FoundationSection() {
  return (
    <Section
      id="foundation"
      num="00"
      title="VISUAL FOUNDATION · 视觉地基"
      desc='这套系统的视觉原则借鉴 <b>SpaceX × Grok × X</b> —— <em>纯黑底</em>、<em>纯白字</em>、<em>几何 sans</em>、<em>condensed 数字</em>。<b>0 阴影 · 0 渐变 · 0 装饰插画 · 单 accent 制</b>。所有信息靠字重悬崖、留白、hairline 与 mono caps 注脚说话。'
    >
      <FoundColors />
      <FoundType />
      <FoundSpace />
      <FoundMotion />
      <FoundDeco />
    </Section>
  );
}

/* ---------- Color ---------- */
function FoundColors() {
  const swatches = [
    { k: '--bg',       v: '#000000', note: '纯黑底 · 0,0,0 太空黑' },
    { k: '--bg-card',  v: '#0A0A0A', note: '卡片表面' },
    { k: '--bg-elev',  v: '#141414', note: '抬起层' },
    { k: '--fg',       v: '#FFFFFF', note: '纯白主前景' },
    { k: '--fg-2',     v: 'rgba(255,255,255,.66)', note: '次级文字' },
    { k: '--fg-3',     v: 'rgba(255,255,255,.42)', note: 'meta · caption' },
    { k: '--line',     v: 'rgba(255,255,255,.08)', note: 'hairline 边线' },
    { k: '--accent',   v: 'var(--accent)', note: '单 accent · Tweaks 可换' },
  ];
  return (
    <SubSec name="色彩 · Color" tag="PURE BLACK + PURE WHITE">
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 12, marginBottom: 16 }}>
        {swatches.map(s => (
          <div key={s.k} style={{
            background: 'var(--bg-card)', border: '1px solid var(--line)',
            borderRadius: 2, padding: 16,
          }}>
            <div style={{
              width: '100%', height: 88, marginBottom: 14,
              background: s.v,
              border: s.k === '--bg' || s.v === '#000000' ? '1px solid var(--line)' : 'none',
              borderRadius: 0,
            }} />
            <div className="mono" style={{ fontSize: 11, color: 'var(--fg)', marginBottom: 4 }}>{s.k}</div>
            <div className="mono" style={{ fontSize: 10, color: 'var(--fg-3)', marginBottom: 8 }}>{s.v}</div>
            <div className="cn" style={{ fontSize: 12, color: 'var(--fg-2)', lineHeight: 1.5 }}>{s.note}</div>
          </div>
        ))}
      </div>
      <Params rows={[
        { k: 'CONTRAST', v: 'FG / BG = 21.0 : 1 (AAA · 纯黑白)' },
        { k: 'ACCENT RULE', v: '一屏最多 1 处用色 · 默认 white (Grok-style)' },
        { k: 'BORDER', v: '1px solid rgba(255,255,255,.08)' },
        { k: 'SHADOW', v: '<b style="color: var(--accent)">0 · 不使用</b>' },
        { k: 'GRADIENT', v: '<b style="color: var(--accent)">0 · 唯一例外: area chart fill</b>' },
        { k: 'INSPIRED BY', v: 'SpaceX · xAI/Grok · X (Twitter)' },
      ]} />
    </SubSec>
  );
}

/* ---------- Type ---------- */
function FoundType() {
  return (
    <SubSec name="字体 · Type" tag="SPACE GROTESK · BARLOW COND · MONO">
      <div style={{
        display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 1,
        background: 'var(--line)', border: '1px solid var(--line)', borderRadius: 2,
        overflow: 'hidden', marginBottom: 16,
      }}>
        <div style={{ background: 'var(--bg-card)', padding: 28 }}>
          <div className="meta" style={{ marginBottom: 14 }}>SANS · SPACE GROTESK</div>
          <div style={{ fontFamily: 'var(--f-sans)', fontSize: 56, fontWeight: 700, letterSpacing: '-0.025em', lineHeight: 1, marginBottom: 10 }}>Aa Bb 01</div>
          <div style={{ fontSize: 14, color: 'var(--fg-2)', lineHeight: 1.5 }}>主力 sans · 几何 grotesque · 替代 Brandon Grotesque<br/>weights = <span className="mono">400 / 500 / 600 / 700</span></div>
        </div>
        <div style={{ background: 'var(--bg-card)', padding: 28 }}>
          <div className="meta" style={{ marginBottom: 14 }}>COND · BARLOW SEMI</div>
          <div className="cond" style={{ fontSize: 64, fontWeight: 700, letterSpacing: '-0.03em', lineHeight: 0.9, marginBottom: 10 }}>96 / T-0</div>
          <div className="cn" style={{ fontSize: 14, color: 'var(--fg-2)', lineHeight: 1.5 }}>condensed 数字 · 海报大字 · 替代 Pragmatica Cond (SpaceX 发射页)</div>
        </div>
        <div style={{ background: 'var(--bg-card)', padding: 28 }}>
          <div className="meta" style={{ marginBottom: 14 }}>CJK · 思源黑体</div>
          <div className="cn" style={{ fontSize: 56, fontWeight: 700, letterSpacing: '-0.02em', lineHeight: 1, marginBottom: 10 }}>视频组件</div>
          <div className="cn" style={{ fontSize: 14, color: 'var(--fg-2)', lineHeight: 1.5 }}>中文主力<br/>weights = <span className="mono">400 / 500 / 700 / 900</span></div>
        </div>
      </div>

      {/* type ramp */}
      <div style={{
        background: 'var(--bg-card)', border: '1px solid var(--line)',
        borderRadius: 2, padding: '32px 36px', marginBottom: 16,
      }}>
        <div className="meta" style={{ marginBottom: 24 }}>TYPE RAMP · 字号悬崖</div>
        <Ramp size={96} weight={700} ls="-0.03em" font="cond" label="HERO · COND 96 / 700">A SYSTEM FOR VIDEO</Ramp>
        <Ramp size={64} weight={700} ls="-0.025em" font="cond" label="DISPLAY · COND 64 / 700">SECTION TITLE</Ramp>
        <Ramp size={48} weight={700} ls="-0.018em" font="cond" label="H1 · COND 48 / 700">BIG STAT · 312ms</Ramp>
        <Ramp size={32} weight={700} ls="-0.012em" label="H2 · SANS 32 / 700">章节标题 · sans 800</Ramp>
        <Ramp size={22} weight={600} ls="-0.005em" label="H3 · SANS 22 / 600">卡片标题 · sans 600</Ramp>
        <Ramp size={15} weight={400} ls="0" label="BODY · SANS 15 / 400">正文段落。保持轻盈，让黑色背景与白色文字之间的对比承担层级。</Ramp>
        <Ramp size={11} weight={500} ls="0.22em" caps label="MONO · 11 / 0.22em">SPEC · MISSION · T-MINUS</Ramp>
      </div>

      <Params rows={[
        { k: 'WEIGHT RULE', v: '只用 <b style="color: var(--accent)">400 / 600 / 700</b>，跳过 500' },
        { k: 'TRACKING', v: 'cond -0.03em · sans -0.025 → 0 · mono caps 0.22em' },
        { k: 'LINE HEIGHT', v: '标题 0.86-1.0 · 正文 1.55-1.7' },
        { k: 'MONO USAGE', v: '编号 · 时间戳 · 任务码 · T-MINUS' },
        { k: 'COND USAGE', v: '海报大字 · 大数字 · 章节大标题' },
        { k: 'CJK STACK', v: '思源黑体 → 苹方 → 鸿蒙' },
      ]} />
    </SubSec>
  );
}

function Ramp({ size, weight, ls, label, caps, font, children }) {
  const family = caps ? 'var(--f-mono)' : font === 'cond' ? 'var(--f-cond)' : undefined;
  return (
    <div style={{ display: 'grid', gridTemplateColumns: '160px 1fr', alignItems: 'baseline', gap: 32, padding: '14px 0', borderBottom: '1px solid var(--line)' }}>
      <div className="meta" style={{ fontSize: 10 }}>{label}</div>
      <div className="cn" style={{
        fontSize: size, fontWeight: weight, letterSpacing: ls, lineHeight: 1.05,
        textTransform: caps || font === 'cond' ? 'uppercase' : 'none',
        fontFamily: family,
      }}>{children}</div>
    </div>
  );
}

/* ---------- Spacing / radii ---------- */
function FoundSpace() {
  const spaces = [
    { k: '--space-1', v: 8,  use: 'icon · meta gap' },
    { k: '--space-2', v: 16, use: '行间 · 卡片内' },
    { k: '--space-3', v: 24, use: '卡内段落' },
    { k: '--space-4', v: 40, use: '组件间' },
    { k: '--space-5', v: 64, use: '小节间' },
    { k: '--space-6', v: 96, use: '章节间' },
  ];
  const radii = [
    { k: '--r-0', v: 0, use: 'wordmark · plate' },
    { k: '--r-1', v: 2, use: '默认 (SpaceX 极简)' },
    { k: '--r-2', v: 4, use: '柔化 · tag' },
    { k: '--r-3', v: 8, use: '大模块 (谨慎)' },
  ];
  return (
    <SubSec name="间距 & 圆角 · Spacing" tag="8-PT GRID · MINIMAL RADII">
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16, marginBottom: 16 }}>
        <div style={{ background: 'var(--bg-card)', border: '1px solid var(--line)', borderRadius: 2, padding: '28px 32px' }}>
          <div className="meta" style={{ marginBottom: 22 }}>SPACE SCALE · 8-pt</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
            {spaces.map(s => (
              <div key={s.k} style={{ display: 'grid', gridTemplateColumns: '110px 70px 1fr', alignItems: 'center', gap: 16 }}>
                <span className="mono" style={{ fontSize: 11, color: 'var(--fg)' }}>{s.k}</span>
                <span className="mono" style={{ fontSize: 11, color: 'var(--fg-3)', textAlign: 'right' }}>{s.v}px</span>
                <div style={{ position: 'relative', height: 10, background: 'rgba(255,255,255,0.04)' }}>
                  <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: `${(s.v / 96) * 100}%`, background: 'var(--accent)' }} />
                  <span className="cn" style={{ position: 'absolute', left: `calc(${(s.v / 96) * 100}% + 10px)`, top: -5, fontSize: 12, color: 'var(--fg-2)', whiteSpace: 'nowrap' }}>{s.use}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
        <div style={{ background: 'var(--bg-card)', border: '1px solid var(--line)', borderRadius: 2, padding: '28px 32px' }}>
          <div className="meta" style={{ marginBottom: 22 }}>RADII · 4 档</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
            {radii.map(r => (
              <div key={r.k} style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                <div style={{ width: 56, height: 56, background: 'var(--bg)', border: '1px solid var(--line-2)', borderRadius: r.v, flexShrink: 0 }} />
                <div>
                  <div className="mono" style={{ fontSize: 11, color: 'var(--fg)', marginBottom: 4 }}>{r.k} · {r.v}px</div>
                  <div className="cn" style={{ fontSize: 12, color: 'var(--fg-2)' }}>{r.use}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
      <Params rows={[
        { k: 'GRID', v: '8-pt 基 · 跳过 32/48/56（避免节奏混乱）' },
        { k: 'DEFAULT RADIUS', v: '<b style="color: var(--accent)">2px</b> · SpaceX 几何感' },
        { k: 'BORDER WIDTH', v: '永远 1px · 不用 2px 描边' },
        { k: 'NO PILL', v: '不使用胶囊 / 完全圆角（除 KPI 圆环）' },
      ]} />
    </SubSec>
  );
}

/* ---------- Motion ---------- */
function FoundMotion() {
  const [trig, setTrig] = useState(0);
  const durs = [
    { k: '--d-1', v: '200ms', use: '微状态（hover · focus）' },
    { k: '--d-2', v: '400ms', use: 'hot 高亮态' },
    { k: '--d-3', v: '700ms', use: '卡片入场' },
    { k: '--d-4', v: '1100ms', use: 'hero 入场' },
  ];
  return (
    <SubSec name="动效 · Motion" tag="LONG EASE-OUT · NO BOUNCE">
      <div style={{
        background: 'var(--bg-card)', border: '1px solid var(--line)',
        borderRadius: 2, padding: 32, marginBottom: 16,
      }}>
        <button onClick={() => setTrig(t => t + 1)} style={{
          marginBottom: 28, padding: '10px 16px', background: 'var(--fg)',
          border: '0', color: 'var(--bg)',
          fontFamily: 'var(--f-mono)', fontSize: 11, letterSpacing: '0.22em',
          textTransform: 'uppercase', cursor: 'pointer', borderRadius: 2, fontWeight: 600,
        }}>▶ REPLAY MOTION</button>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 24 }}>
          {durs.map((d, i) => (
            <div key={d.k}>
              <div className="meta" style={{ marginBottom: 10 }}>{d.k} · {d.v}</div>
              <div style={{ height: 56, position: 'relative', background: 'var(--bg)', borderRadius: 2, marginBottom: 10, overflow: 'hidden', border: '1px solid var(--line)' }}>
                <div key={trig + '-' + i}
                  style={{
                    position: 'absolute', top: 4, left: 4, bottom: 4, width: 48,
                    background: 'var(--accent)',
                    animation: `slide ${d.v} var(--ease-out) forwards`,
                  }}
                />
              </div>
              <div className="cn" style={{ fontSize: 12, color: 'var(--fg-2)' }}>{d.use}</div>
            </div>
          ))}
        </div>
        <style>{`
          @keyframes slide {
            from { transform: translateX(0); opacity: 0; }
            to   { transform: translateX(calc(100% + 240%)); opacity: 1; }
          }
        `}</style>
      </div>
      <Params rows={[
        { k: 'EASING · DEFAULT', v: 'cubic-bezier(.22, 1, .36, 1) · ease-out' },
        { k: 'EASING · SOFT', v: 'cubic-bezier(.4, 0, .2, 1)' },
        { k: 'EASING · SPRING', v: '仅在弹出/弹入时少量使用' },
        { k: 'DISPLACEMENT', v: '8-16px · 不大幅滑动' },
        { k: 'BOUNCE', v: '<b style="color: var(--accent)">禁用</b>（除非 sticker）' },
        { k: 'ENTER PATTERN', v: 'opacity 0→1 + translateY 8→0' },
      ]} />
    </SubSec>
  );
}

/* ---------- Decoration / patterns ---------- */
function FoundDeco() {
  return (
    <SubSec name="装饰元素 · Decoration" tag="HAIRLINE · TICK · MISSION CODE">
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 12, marginBottom: 16 }}>
        <DecoBlock name="DOT GRID" desc="HUD 风环境感">
          <div style={{ width: '100%', height: 96, backgroundImage: 'radial-gradient(rgba(255,255,255,0.22) 1px, transparent 1.2px)', backgroundSize: '12px 12px' }} />
        </DecoBlock>
        <DecoBlock name="HAIRLINE GRID" desc="工程图味">
          <div style={{ width: '100%', height: 96, backgroundImage: 'linear-gradient(rgba(255,255,255,0.1) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.1) 1px, transparent 1px)', backgroundSize: '24px 24px' }} />
        </DecoBlock>
        <DecoBlock name="SCAN LINES" desc="CRT 复古">
          <div style={{ width: '100%', height: 96, backgroundImage: 'repeating-linear-gradient(0deg, rgba(255,255,255,0.12) 0, rgba(255,255,255,0.12) 1px, transparent 1px, transparent 4px)' }} />
        </DecoBlock>
        <DecoBlock name="CORNER CROSS" desc="十字针脚">
          <div style={{ width: '100%', height: 96, position: 'relative', padding: 14 }}>
            <span className="cross cross--tl" />
            <span className="cross cross--tr" />
            <span className="cross cross--bl" />
            <span className="cross cross--br" />
          </div>
        </DecoBlock>
        <DecoBlock name="TICK ROW" desc="信号 / 时码">
          <div style={{ width: '100%', height: 96, display: 'flex', alignItems: 'center', gap: 6, padding: '0 12px' }}>
            <span className="meta" style={{ color: 'var(--accent)' }}>● 00:14:22</span>
            <div style={{ flex: 1, height: 1, background: 'var(--line-2)' }} />
            <span className="meta">CH—01</span>
          </div>
        </DecoBlock>
        <DecoBlock name="MISSION CODE" desc="任务编号">
          <div style={{ width: '100%', height: 96, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <div className="mission" style={{ fontSize: 16, fontWeight: 600, color: 'var(--accent)' }}>SCN-03 / FRAME 0142</div>
          </div>
        </DecoBlock>
        <DecoBlock name="T-MINUS" desc="倒计时大字">
          <div style={{ width: '100%', height: 96, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 10 }}>
            <span className="meta" style={{ color: 'var(--fg-3)' }}>T-</span>
            <span className="t-minus" style={{ fontSize: 44, color: 'var(--accent)' }}>00:42</span>
          </div>
        </DecoBlock>
        <DecoBlock name="BRACKET WRAP" desc="术语高亮">
          <div style={{ width: '100%', height: 96, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <span className="cn bracket" style={{ fontSize: 22, fontWeight: 600 }}>CONTEXT</span>
          </div>
        </DecoBlock>
      </div>
      <Params rows={[
        { k: 'CORNER CROSS', v: '12px arm · 1px stroke · 4 角对称' },
        { k: 'DOT GRID', v: '12px spacing · rgba(255,255,255,.22)' },
        { k: 'MISSION CODE', v: 'mono caps 0.32em letter-spacing' },
        { k: 'USAGE', v: '场景背景 1 种 + 边角 1 种 · 不叠加' },
      ]} />
    </SubSec>
  );
}

function DecoBlock({ name, desc, children }) {
  return (
    <div style={{ background: 'var(--bg-card)', border: '1px solid var(--line)', borderRadius: 2, overflow: 'hidden' }}>
      <div style={{ background: 'var(--bg)', borderBottom: '1px solid var(--line)' }}>{children}</div>
      <div style={{ padding: 14 }}>
        <div className="meta" style={{ marginBottom: 6 }}>{name}</div>
        <div className="cn" style={{ fontSize: 12, color: 'var(--fg-2)' }}>{desc}</div>
      </div>
    </div>
  );
}

/* legacy Bracket — kept for broll-abstract */
function Bracket({ size = 20, color = 'currentColor', thick = 1 }) {
  const c = { position: 'absolute', width: size, height: size };
  const arm = { background: color };
  return (
    <>
      <span style={{ ...c, top: 8, left: 8 }}>
        <span style={{ position: 'absolute', top: 0, left: 0, width: size, height: thick, ...arm }} />
        <span style={{ position: 'absolute', top: 0, left: 0, height: size, width: thick, ...arm }} />
      </span>
      <span style={{ ...c, top: 8, right: 8 }}>
        <span style={{ position: 'absolute', top: 0, right: 0, width: size, height: thick, ...arm }} />
        <span style={{ position: 'absolute', top: 0, right: 0, height: size, width: thick, ...arm }} />
      </span>
      <span style={{ ...c, bottom: 8, left: 8 }}>
        <span style={{ position: 'absolute', bottom: 0, left: 0, width: size, height: thick, ...arm }} />
        <span style={{ position: 'absolute', bottom: 0, left: 0, height: size, width: thick, ...arm }} />
      </span>
      <span style={{ ...c, bottom: 8, right: 8 }}>
        <span style={{ position: 'absolute', bottom: 0, right: 0, width: size, height: thick, ...arm }} />
        <span style={{ position: 'absolute', bottom: 0, right: 0, height: size, width: thick, ...arm }} />
      </span>
    </>
  );
}

Object.assign(window, { FoundationSection, Bracket });
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_FOUNDATION_JSX_FDD0E4807B

# video-spec-builder/Full Code/sections/illustrations.jsx
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/illustrations.jsx")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/Full Code/sections/illustrations.jsx" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_ILLUSTRATIONS_JSX_C8BFC22ACA'
/* ================================================================
   sections/illustrations.jsx — 10 · 图标系统 · ICON SYSTEM
   v3.2 · 删除场景插画 · 只留 Lucide 图标
   ================================================================ */

/* ---------- Lucide React wrapper ---------- */
function L({ name, size = 24, sw = 1.5, style, className }) {
  const ref = React.useRef();
  React.useEffect(() => {
    if (!ref.current || !window.lucide) return;
    ref.current.innerHTML = '';
    const i = document.createElement('i');
    i.setAttribute('data-lucide', name);
    ref.current.appendChild(i);
    window.lucide.createIcons({
      attrs: { 'stroke-width': sw, width: size, height: size, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' },
      nameAttr: 'data-lucide',
    });
  }, [name, size, sw]);
  return <span ref={ref} className={className} style={{ display: 'inline-flex', lineHeight: 0, color: 'currentColor', ...style }} />;
}

function IconCell({ name, label }) {
  const [hover, setHover] = React.useState(false);
  return (
    <div
      onMouseEnter={() => setHover(true)}
      onMouseLeave={() => setHover(false)}
      style={{
        display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10,
        padding: '22px 8px',
        border: `1px solid ${hover ? 'var(--accent)' : 'var(--line)'}`,
        borderRadius: 2,
        color: hover ? 'var(--accent)' : 'var(--fg-2)',
        transition: 'color 240ms var(--ease-out), border-color 240ms var(--ease-out)',
        background: hover ? 'rgba(255,255,255,.04)' : 'transparent',
      }}
    >
      <L name={name} size={28} sw={1.5} />
      <div className="mono" style={{ fontSize: 10, letterSpacing: '0.18em', color: 'var(--fg-3)' }}>{label}</div>
    </div>
  );
}

/* ============== I-0 · 规范 ============== */
function IllRules() {
  const rules = [
    ['LIBRARY', 'Lucide Icons · 1500+ · 开源 ISC · 行业标准'],
    ['STROKE',  '1 / 1.5 / 2 px · 默认 1.5 · 同屏统一'],
    ['SIZE',    '14 / 18 / 24 / 32 · 大于 48 → 改用大字'],
    ['COLOR',   '继承 currentColor · 默认 fg-2 · 强调 accent'],
    ['SPACING', '与字基线对齐 · 前后 8px gap'],
    ['POLICY',  '不要混入其他 icon set · 不要手绘 · 不要装饰插画'],
  ];
  const policy = [
    ['NO ILLUSTRATION', '本系统禁止使用场景插画 / 卡通人物'],
    ['NO ICON SHADOW',  '禁止描边外的阴影 / glow / 渐变'],
    ['NO HUE',          '禁止主题色之外的颜色，单 accent 制'],
    ['NO ROUND CORNER', '图标容器仅 0 / 2 / 4px radius'],
    ['NO EMOJI',        '禁止 emoji / 表情 / 表情字符'],
    ['SLASH MOTIF',     '允许使用 / · X · △ 等几何字符作 motif'],
  ];
  const Row = ({ k, v }) => (
    <div style={{ display: 'grid', gridTemplateColumns: '120px 1fr', alignItems: 'baseline', borderBottom: '1px solid var(--line)', padding: '10px 0' }}>
      <div className="mono" style={{ fontSize: 11, letterSpacing: '0.18em', color: 'var(--fg-3)' }}>{k}</div>
      <div className="cn" style={{ fontSize: 14, color: 'var(--fg)' }}>{v}</div>
    </div>
  );
  return (
    <SubSec name="I-0 · 系统规范 · Rules" tag="HOW WE USE ICONS">
      <Stage pattern="grid" label="● ICON · SYSTEM RULES" labelR="10.I0">
        <div style={{ position: 'absolute', inset: '6% 5%', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 28 }}>
          <div>
            <div className="meta" style={{ color: 'var(--accent)' }}>USE · LUCIDE</div>
            <div className="cn" style={{ fontSize: 20, fontWeight: 700, marginTop: 6 }}>UI 信息层 · 注脚 · 节点 · 状态</div>
            <div style={{ marginTop: 18, display: 'flex', flexDirection: 'column' }}>
              {rules.map(([k, v]) => <Row key={k} k={k} v={v} />)}
            </div>
          </div>
          <div>
            <div className="meta" style={{ color: 'var(--accent)' }}>POLICY · WHAT WE DON'T DO</div>
            <div className="cn" style={{ fontSize: 20, fontWeight: 700, marginTop: 6 }}>克制 · 几何 · 单色</div>
            <div style={{ marginTop: 18, display: 'flex', flexDirection: 'column' }}>
              {policy.map(([k, v]) => <Row key={k} k={k} v={v} />)}
            </div>
          </div>
        </div>
      </Stage>
    </SubSec>
  );
}

/* ============== I-1 · Stroke 对比 ============== */
function StrokeShowcase() {
  const sample = 'rocket';
  const variants = [
    { sw: 1,    size: 84, label: 'STROKE 1',    note: '极细 · 注脚 / 弱化' },
    { sw: 1.5,  size: 84, label: 'STROKE 1.5',  note: '默认 · 90% 场景', active: true },
    { sw: 2,    size: 84, label: 'STROKE 2',    note: '粗 · 强调 / 标题' },
    { sw: 2.5,  size: 84, label: 'STROKE 2.5',  note: '重锤 · 慎用' },
  ];
  return (
    <SubSec name="I-1 · 描边粗细 · 4 档" tag="STROKE WEIGHTS">
      <Stage pattern="dot" label="● ICONS · STROKES" labelR="10.I1">
        <div style={{ position: 'absolute', inset: '12% 5%', display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 18 }}>
          {variants.map(v => (
            <div key={v.sw} style={{
              display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
              gap: 22, padding: '40px 18px',
              border: '1px solid ' + (v.active ? 'var(--accent)' : 'var(--line-2)'),
              background: v.active ? 'var(--bg-card)' : 'transparent',
              borderRadius: 2,
            }}>
              <L name={sample} size={v.size} sw={v.sw} style={{ color: v.active ? 'var(--accent)' : 'var(--fg-2)' }} />
              <div style={{ textAlign: 'center' }}>
                <div className="mono" style={{ fontSize: 12, letterSpacing: '0.22em', color: v.active ? 'var(--accent)' : 'var(--fg-3)' }}>{v.label}</div>
                <div className="cn" style={{ fontSize: 13, color: 'var(--fg-3)', marginTop: 4 }}>{v.note}</div>
              </div>
            </div>
          ))}
        </div>
      </Stage>
      <Params rows={[
        { k: 'DEFAULT', v: '1.5px · 与 hairline 边框视觉等重' },
        { k: 'ACCENT',  v: '2px · 当图标自身是"被强调"的元素' },
        { k: 'AVOID',   v: '同一屏混用 3 档以上 stroke' },
      ]} />
    </SubSec>
  );
}

/* ============== I-2 · 图标库 ============== */
const LU_ICONS = [
  ['user',           '用户'],   ['users',          '团队'],   ['message-circle','对话'],   ['mic',           '语音'],
  ['mail',           '邮件'],   ['phone',          '电话'],   ['hand',           '提示'],   ['user-cog',      '账户'],
  ['database',       '数据库'], ['cloud',          '云'],     ['cpu',            '算力'],   ['hard-drive',    '存储'],
  ['network',        '图谱'],   ['git-branch',     '层级'],   ['workflow',       '流程'],   ['layers',        '栈'],
  ['bot',            'AI'],     ['brain',          '推理'],   ['wand-sparkles',  '生成'],   ['zap',           '快速'],
  ['terminal',       '终端'],   ['code',           '代码'],   ['function-square','函数'],   ['plug',          '集成'],
  ['file-text',      '文档'],   ['book-open',      '阅读'],   ['notebook-pen',   '笔记'],   ['bookmark',      '收藏'],
  ['quote',          '引用'],   ['list-checks',    '清单'],   ['tag',            '标签'],   ['folder-open',   '目录'],
  ['rocket',         '发布'],   ['target',         '目标'],   ['compass',        '探索'],   ['search',        '搜索'],
  ['check-circle-2', '通过'],   ['triangle-alert', '警示'],   ['x-circle',       '失败'],   ['help-circle',   '疑问'],
  ['line-chart',     '增长'],   ['bar-chart-3',    '柱图'],   ['pie-chart',      '环图'],   ['timer',         '计时'],
  ['calendar',       '日历'],   ['gauge',          '仪表'],   ['trending-up',    '趋势'],   ['shield-check',  '安全'],
];

function IconGallery() {
  return (
    <SubSec name="I-2 · 常用图标库 · 48 个" tag="CURATED SET">
      <Stage pattern="dot" label="● ICONS · GALLERY" labelR="10.I2">
        <div style={{ position: 'absolute', top: '5%', left: '4%', right: '4%' }}>
          <div className="meta" style={{ color: 'var(--accent)' }}>CURATED · 48 ICONS · HOVER → ACCENT</div>
          <div className="cn" style={{ fontSize: 13, color: 'var(--fg-3)', marginTop: 4 }}>Lucide 官方 id · 用法 <span className="mono" style={{ color: 'var(--fg-2)' }}>{'<L name="zap" />'}</span></div>
        </div>
        <div style={{ position: 'absolute', inset: '16% 4% 4%', display: 'grid', gridTemplateColumns: 'repeat(8, 1fr)', gridAutoRows: '1fr', gap: 10 }}>
          {LU_ICONS.map(([id, cn]) => (
            <IconCell key={id} name={id} label={id.toUpperCase().replace(/-/g, '·').slice(0, 11)} />
          ))}
        </div>
      </Stage>
      <Params rows={[
        { k: 'COUNT', v: '48 个 / 6 组：人·数据·AI·文档·行动·度量' },
        { k: 'POOL',  v: '不够用 → lucide.dev 现搜 · 直接 name 传入' },
        { k: 'COLOR', v: '默认 fg-2 · hover accent · 不要主动上色' },
      ]} />
    </SubSec>
  );
}

/* ============== I-3 · 应用示范 ============== */
function IconApplications() {
  return (
    <SubSec name="I-3 · 应用示范 · 6 种用法" tag="WHERE TO PLACE">
      <Stage pattern="grid" label="● ICON · USAGE" labelR="10.I3">
        <div style={{ position: 'absolute', inset: '5% 4%', display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gridTemplateRows: '1fr 1fr', gap: 14 }}>
          {/* 1 卡片标题 */}
          <div style={{ border: '1px solid var(--line-2)', borderRadius: 2, padding: 22, display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
            <div className="meta" style={{ color: 'var(--accent)' }}>USE 01 · CARD HEADER</div>
            <div>
              <L name="brain" size={32} sw={1.5} style={{ color: 'var(--accent)' }} />
              <div className="cn" style={{ fontSize: 20, fontWeight: 700, marginTop: 10 }}>推理质量</div>
              <div className="cn" style={{ fontSize: 13, color: 'var(--fg-2)', marginTop: 4 }}>Chain-of-Thought 提升 23%</div>
            </div>
          </div>
          {/* 2 列表前缀 */}
          <div style={{ border: '1px solid var(--line-2)', borderRadius: 2, padding: 22 }}>
            <div className="meta" style={{ color: 'var(--accent)' }}>USE 02 · LIST PREFIX</div>
            <div style={{ marginTop: 14, display: 'flex', flexDirection: 'column', gap: 12 }}>
              {[
                ['check-circle-2', '通过 12 项测试',  'var(--accent)'],
                ['triangle-alert',  '3 项需复审',     'var(--fg-2)'],
                ['x-circle',       '1 项失败',       'var(--fg-3)'],
              ].map(([n, t, c]) => (
                <div key={n} style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                  <L name={n} size={18} sw={2} style={{ color: c }} />
                  <div className="cn" style={{ fontSize: 15, color: 'var(--fg)' }}>{t}</div>
                </div>
              ))}
            </div>
          </div>
          {/* 3 装饰角 */}
          <div style={{ position: 'relative', border: '1px solid var(--accent)', borderRadius: 2, padding: 22, overflow: 'hidden' }}>
            <div className="meta" style={{ color: 'var(--accent)' }}>USE 03 · ORNAMENT</div>
            <div className="cn" style={{ fontSize: 22, fontWeight: 700, marginTop: 12 }}>第 04 章</div>
            <div className="cn" style={{ fontSize: 15, color: 'var(--fg-2)', marginTop: 6 }}>从原型到生产</div>
            <div style={{ position: 'absolute', right: -16, bottom: -24, color: 'var(--accent)', opacity: 0.18 }}>
              <L name="rocket" size={180} sw={1.2} />
            </div>
          </div>
          {/* 4 节点 */}
          <div style={{ border: '1px solid var(--line-2)', borderRadius: 2, padding: 22, display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
            <div className="meta" style={{ color: 'var(--accent)' }}>USE 04 · NODE BADGE</div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 14, marginTop: 14 }}>
              {['user', 'cpu', 'database', 'cloud'].map((c, i, arr) => (
                <React.Fragment key={c}>
                  <div style={{ width: 44, height: 44, borderRadius: '50%', border: '1.5px solid var(--accent)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--accent)' }}>
                    <L name={c} size={20} sw={1.75} />
                  </div>
                  {i < arr.length - 1 && <div style={{ flex: 1, height: 1, background: 'var(--line-2)' }} />}
                </React.Fragment>
              ))}
            </div>
            <div className="cn" style={{ fontSize: 13, color: 'var(--fg-3)', marginTop: 8 }}>圆形 hairline + Lucide 1.75 stroke</div>
          </div>
          {/* 5 KPI */}
          <div style={{ border: '1px solid var(--line-2)', borderRadius: 2, padding: 22, display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <div className="meta" style={{ color: 'var(--accent)' }}>USE 05 · KPI TILE</div>
              <L name="trending-up" size={22} sw={2} style={{ color: 'var(--accent)' }} />
            </div>
            <div>
              <div className="cond" style={{ fontSize: 64, fontWeight: 800, color: 'var(--fg)', lineHeight: 1, letterSpacing: '-0.02em' }}>+42<span style={{ fontSize: 30, color: 'var(--accent)' }}>%</span></div>
              <div className="cn" style={{ fontSize: 13, color: 'var(--fg-2)', marginTop: 6 }}>检索召回率 · vs 基线</div>
            </div>
          </div>
          {/* 6 输入框 */}
          <div style={{ border: '1px solid var(--line-2)', borderRadius: 2, padding: 22, display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
            <div className="meta" style={{ color: 'var(--accent)' }}>USE 06 · INPUT AFFIX</div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '14px 16px', border: '1px solid var(--line-2)', borderRadius: 2, background: 'var(--bg)' }}>
              <L name="search" size={18} sw={1.5} style={{ color: 'var(--fg-3)' }} />
              <div className="cn" style={{ fontSize: 14, color: 'var(--fg-3)', flex: 1 }}>搜索文档、片段、模型...</div>
              <span className="mono" style={{ fontSize: 11, letterSpacing: '0.18em', color: 'var(--fg-3)', border: '1px solid var(--line-2)', padding: '2px 6px', borderRadius: 2 }}>⌘ K</span>
            </div>
            <div className="cn" style={{ fontSize: 12, color: 'var(--fg-3)' }}>前缀 search · 后缀快捷键</div>
          </div>
        </div>
      </Stage>
    </SubSec>
  );
}

/* ============== 主入口 ============== */
function IllustrationsSection() {
  return (
    <Section id="illustrations" num="10" title="图标系统 · Iconography"
      desc='全库统一用 <b>Lucide Icons</b>（开源 · 1500+ · stroke-based · 行业标准）。<em>不使用场景插画 / 卡通人物 / 装饰图形</em>，与 SpaceX × Grok × X 的视觉原则一致 —— <b>纯几何、纯单色、零装饰</b>。'>
      <IllRules />
      <StrokeShowcase />
      <IconGallery />
      <IconApplications />
    </Section>
  );
}

Object.assign(window, { IllustrationsSection, LucideIcon: L });
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_FULL_CODE_SECTIONS_ILLUSTRATIONS_JSX_C8BFC22ACA

# video-spec-builder/examples/video-spec-spacex.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/examples/video-spec-spacex.md")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/examples/video-spec-spacex.md" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_EXAMPLES_VIDEO_SPEC_SPACEX_MD_6F0760D580'
請你按照以下 script，幫我生成一條影片。以下是這條影片的 script 和詳細講解。


## 1. 影片基本盤

- 標題：把火箭做成計程車 · SpaceX 22 年
- 目的：科普 · 讓航天迷看完會心一笑，轉發給同事
- 受眾：B 站航天迷（看 Kurzgesagt / Veritasium / Johnny Harris / Wendover 那群人，術語都懂）
- 觀眾熟悉度：Falcon / Starship / 入軌 / 回收 / 複用 / Mechazilla 全懂。專業代號（LC-39A / B1021 / CRS-8 / ORBCOMM-2）畫面標註即可，不展開解釋
- 平臺與時長：B 站 · 180 秒
- 畫面規格：16:9 · 30fps · 需要無聲友好（B 站觀眾常靜音刷；A-roll 鏡用逐詞字幕，實拍主導鏡用畫面標註代替字幕，兩者加起來要讓人不開聲也跟得上）
- 輸出：mp4 · high 畫質
- 核心資訊：把火箭做成計程車（8 字）
- 資訊密度：紀錄型偏慢（實拍主導），20 個鏡頭、平均 9s，節奏刻意不均勻——hook 段每鏡 5s 抓人，敘事段 7-15s，高潮段 6-9s
- 語氣基調：Kurzgesagt / Johnny Harris 風 · 紀錄片旁白感 · 理性冷靜 + 一點剋制幽默 · 反向：不要熱血 / 不要雞湯 / 不要"未來可期"


## 2. 敘事結構

- 敘事節拍：8 個敘事拍，每拍再切成 2-4 個鏡頭級 Scene（共 20 鏡）

      [hook]  0–8%    (0–15s)     冷開場甩出 Mechazilla 接火箭，再回撥 22 年，拋出"計程車"命題
      [基礎]  8–17%   (15–30s)    2008 Falcon 1——計程車下線
      [回收]  17–31%  (30–55s)    2015 首次回收——車開回站臺
      [複用]  31–42%  (55–75s)    2017 首次複用——同一輛車跑第二單
      [經濟]  42–56%  (75–100s)   解釋複用如何改寫航天經濟學
      [高潮]  56–72%  (100–130s)  2024 Mechazilla——車自己開回站臺被夾住
      [典範]  72–89%  (130–160s)  解釋"不帶落地架"背後的典範轉換
      [收尾]  89–100% (160–180s)  22 年時間軸 + takeaway 大字

- 情緒曲線：懸念（冷開場）→ 反差（2008 破產邊緣）→ 推進（回收 + 複用）→ 頓悟（經濟學改寫）→ 屏息再震撼（懸停 → 合攏）→ 共鳴信念（收尾）
- 音畫關係：BGM 是氛圍性（Minimal Tech Ambient，做底色不推情節，情節由旁白和真實影片推）。全片有一處刻意的音畫錯位——高潮"懸停"段（117s 起）旁白幾乎抽空，只剩 BGM bump up + 懸停計時器滴答，讓畫面自己說話；筷子臂合攏瞬間（約 127s）一記 thump + 0.3s 全靜音
- 同質化反例：
  - 視覺：不要黑紅"科技標題黨"配色 / 不要倒計時條 / 不要 vsauce 式快剪問句卡 / 標註層不要做成遊戲 HUD
  - 敘事：不要"馬斯克的傳奇"那種熱血敘事 / 不要"未來可期"雞湯收尾 / 不要把 Elon 神化
  - 節奏：再快也不低於 2s 一鏡 / 不要全程同速 / 不要節奏平均用力


## 3. 表達手段

- 場景型別組合：大字海報型（hook + 收尾）+ 照片 / 實拍素材型（第三方實拍加標註，主敘事段再疊逐詞字幕）+ 資料驅動型（Scene 12）+ 抽象兜底型（打車類比 + 典範對照）
- 畫面標註層（本片核心資訊增層）：在真實 footage 上疊加 pop-in 標註——數值、部件標籤、引線指向畫面具體位置（Johnny Harris / Veritasium 式）。講到火箭尺寸、速度、高度、部件、時間碼時，對應標註從畫面裡"長"出來、引線指向實物。指向實物的標註用 `media.footage-callout`，只壓時間碼、年份這類不指位置的字用 `aroll.keyword-sticker`；每次同屏 ≤ 3 個、停留 ≤ 3s 即淡出（Scene 07 / 14 的讀數與 Scene 15 的懸停計時器是例外，跟著實拍走完），不堆成 HUD。片中實拍全是 SpaceX、NASA 的畫面，每一鏡都接 `media.archival-footage`，右下角小字掛出處。逐詞字幕 `aroll.subtitle-highlight` 用了 4 次，是主敘事段刻意的同一層字幕，檢查程式的「同一元件 ≥ 4 次」警告已看過、保留
- 字幕呈現：卡拉 OK 逐詞高亮（航天迷在 B 站靜音刷的多，字幕必須能讓人不開聲也跟得上）
- 關鍵詞強調：marker sweep 橫掃高亮（Kurzgesagt 那種關鍵詞被橫掃一道 accent 色）。不用 scribble / burst / circle——太搶戲
- 文字動效：打字機只用在三處——Scene 08 的署名、Scene 09 的 B1021 複用時間線、Scene 18 的兩卡副釋，其他場景不用；不要動態字重變化
- 3D：不需要——所有節點都用真實影片素材，真實感無敵，3D 在此畫蛇添足
- 轉場風格：約 70% 硬切 + 30% crossfade（短）；fade-out 只有末鏡離開
- 特殊視覺：不需要 shader 轉場、音訊反應視覺化、路徑動畫
- 節奏基準：平均每鏡約 9s，但刻意不均勻——hook 段 5s/鏡抓人，敘事段 7-15s，高潮"返回→懸停→合攏→靜止"段 6-9s，懸停段刻意留白。旁白 476 字（檢查程式的算法：中文字、數字逐位、英文按音節），以 § 7 的 3.5 字/秒（TTS 的合成聲音預設）約 136 秒，約占全片七成半；每一鏡的旁白都不超過鏡長的九成（hook 段也一樣），留換氣和畫面動作的時間；高潮段刻意抽空旁白讓畫面自己說話


## 4. 視覺規範

- 視覺主題：Shadow Cut（暗色銳利 · 黑色電影感，最對味"冷靜敘述歷史"）。token 來源：hyperframes 的 `visual-styles.md`〈Shadow Cut〉，渲染前放進專案根 `design.md`
- accent 色：#FF6B3D（橙色，呼應 SpaceX 火焰紅，比 Shadow Cut 預設血紅更暖、更"計程車"）
- 裝飾密度：medium——hairline 邊線 + corner cross 四角 + tick row 底欄。標註層的引線也走 hairline + accent 色，和主題裝飾同一套視覺語言。不要 dot grid（太忙）
- 元件取捨：只用 media / aroll / broll-hero / broll-charts / broll-abstract；不用 lottie、three-js（不需要 3D，不需要迴圈動效）


## 5. 素材清單

### 已有素材

| 型別 | 名稱 | 路徑 / 說明 |
|---|---|---|
| 旁白腳本 | script.txt | 見本 spec § 6 分鏡表裡每個 Scene 的"旁白文案"欄位，合計 476 字（檢查程式的算法） |
| 標註資料 | inline | 所有畫面標註的數值（火箭尺寸 / 速度 / 高度 / 時間碼 / 編號）已 inline 寫進各 Scene 畫面描述 |

### 待生成素材

| 型別 | 生成方式 | 輸出 |
|---|---|---|
| TTS 旁白 | 男聲，`voice-reply --use narration --voice-gender male`（引擎順序照 `knowledge/聲音生成路由.md`，交付時記實際引擎）；略沉穩 / 偏紀錄片旁白感；語速照 § 7「旁白語速」，渲染階段實測後回填 | narration.wav |
| 字幕 transcript | 照共用聽寫路由（Groq 優先，失敗改本機 WhisperX、再來 faster-whisper）從 narration.wav 生成逐詞時間戳，再匯入渲染端；交付時記實際引擎 | transcript.json |

### 待搜尋素材

- 源平臺：SpaceX 官方 YouTube / NASA / Pexels
  關鍵詞："SpaceX Starship Flight 5 Mechazilla chopstick catch October 2024"
  用途：Scene 01 冷開場 + Scene 13-16 高潮段（本片最重要的視覺，反覆用）
  驗收標準：≥ 1080p · 必須包含"升空 + 返回 + 懸停 + 滑移 + 筷子臂合攏"完整序列 · 至少 20s 可剪 · 這一段是全片最核心素材 · 記下原始頁面網址與授權條件（各鏡掛出處用）

- 源平臺：NASA Image and Video Library（images.nasa.gov）
  關鍵詞："SpaceX Falcon 1 launch September 2008 Kwajalein"
  用途：Scene 04-05 背景影片（Falcon 1 第四發升空 + 入軌）
  驗收標準：≥ 1080p · 至少 8s 可用片段 · 無水印 · 公共領域 · 記下原始頁面網址

- 源平臺：SpaceX 官方 Flickr（flickr.com/photos/spacex）
  關鍵詞："Falcon 9 Landing Zone 1 ORBCOMM-2 December 2015"
  用途：Scene 06-07 主影片（Falcon 9 升空 + 首次陸地著陸原片）
  驗收標準：≥ 1080p · 著陸瞬間 + 升空 + 衛星釋放各取一段 · CC0 · 記下原始頁面網址與授權條件

- 源平臺：SpaceX 官方 YouTube / Pixabay
  關鍵詞："Falcon 9 SES-10 launch March 30 2017 reused booster"
  用途：Scene 09 影片（B1021 二次升空）
  驗收標準：≥ 1080p · 至少 10s · 包含 booster 重新點火畫面 · 記下原始頁面網址與授權條件

- 源平臺：Pexels / Pixabay / SpaceX Flickr
  關鍵詞："Falcon 9 launch montage rocket landing"
  用途：Scene 02 三火箭對比 + Scene 19 四個節點代表畫面快剪
  驗收標準：≥ 1080p · 多段（≥4）可剪輯 · CC0 · 每段記下來源頁與作者

- 源平臺：Pixabay Music
  關鍵詞：已選定 Minimal Tech Ambient (Main)（https://pixabay.com/music/upbeat-minimal-tech-ambient-main-9899/）
  用途：全片 BGM，氛圍性鋪底（使用者自己從 Pixabay Music 下載放進專案：那個庫要登入、沒有開放介面，不由 Agent 代抓）
  驗收標準：≥ 180s 或可迴圈 · CC0 · 已選定該曲

- 源平臺：Freesound / Pixabay SFX
  關鍵詞："soft UI blip pop" / "data tick" / "low thump impact" / "deep boom rise" / "descending slide whistle"
  用途：blip 標註彈出音（全片複用）+ Scene 12 資料 pop + Scene 16 筷子合攏 thump + Scene 13 高潮段 boom + Scene 11 計程車墜落下滑音
  驗收標準：< 1s/段（boom 可 2s）· 高頻清晰 · CC0


## 6. 分鏡表

### Scene 01 · 0.0s–5.0s · hook · 冷開場

- 型別：B-roll · 真實影片主導
- 元件：media.footage-callout + media.archival-footage（第三方實拍加引線標註）
- 旁白文案："一座塔，在半空中接住了火箭。"
- 屏顯文案：無字幕條。畫面標註：引線從塔身拉出 "發射塔 · 122 m"，引線從助推器拉出 "Super Heavy · 70 m"，右上角時間碼 "2024.10"；右下角小字出處「畫面：SpaceX」
- 期待內容：不解釋、不鋪墊，直接把全片最震撼的畫面（Mechazilla 接住助推器）甩到觀眾臉上
- 期待效果：航天迷 0.5 秒內認出 Mechazilla，"臥槽這影片要正經講" → 被釘在螢幕前
- 畫面描述：黑場 0.5s → 直接切到 Starship IFT-5 筷子臂接住 Super Heavy 的瞬間（實拍，慢速 0.8x；原片 16:9 整張放入，不裁切）。Shadow Cut 暗調壓一層。塔高、助推器長度交給標註，旁白不念數字。兩條 hairline 引線從畫面裡的塔和助推器拉出標註，accent 色。鏡頭不動，讓畫面自己說話
- 動效要點：黑場 HARD CUT 入實拍 + 兩條引線 DRAWS out（先塔後助推器，錯開 0.3s）+ 標註數值 POP IN
- 音效描述：0.5s 處實拍進入配一記低頻 boom（約 0.5s · volume 0.5）+ 每條標註彈出配 blip（約 1.2s / 1.6s · volume 0.25）
- 轉場進入：開頭（黑場 0.5s）
- 轉場離開：硬切 → Scene 02
- 素材依賴：narration.wav 0.0–5.0s · Starship IFT-5 接住片段（§ 5 待搜第 1 條；入出點渲染前選，取接住前後，0.8x 播 4.5s 約用原片 3.6s；原音靜音；出處：SpaceX，授權渲染前確認）· BGM 從 0.0s fade in 到 0.12（hook 段壓低）· boom.wav · blip.wav

### Scene 02 · 5.0s–10.0s · hook · 回撥 22 年

- 型別：B-roll · 真實影片快剪 + 標註
- 元件：media.footage-callout + media.archival-footage（三段第三方實拍快剪加標註）
- 旁白文案："二十二年前，SpaceX 連軌道都上不去。"
- 屏顯文案：三枚火箭依次貼標註 "Falcon 1 · 2008 · 21 m" → "Falcon 9 · 2015 · 70 m" → "Starship · 2024 · 121 m"；右下角小字出處（依實際下載來源，如「畫面：SpaceX」）
- 期待內容：用三枚火箭的尺寸階梯，0.5 秒建立"22 年走了多遠"的體量感
- 期待效果：航天迷看到三箭並排 + 尺寸標註，直觀感到代際跨度 → 想知道中間這 22 年發生了什麼
- 畫面描述：三段實拍快剪（Falcon 1 / Falcon 9 / Starship 升空各約 1.5s），或三箭等比並排剪影。每切到一枚，hairline 引線拉出年份 + 高度標註。三段原片都整張放入，不裁切。Shadow Cut 暗背景
- 動效要點：三段影片 HARD CUT 快切 + 每枚火箭標註 POP IN + 引線 DRAWS
- 音效描述：每枚火箭標註彈出配 blip（約 5.6s / 7.1s / 8.6s · volume 0.25）
- 轉場進入：硬切
- 轉場離開：硬切 → Scene 03
- 素材依賴：narration.wav 5.0–10.0s · 三火箭升空素材（§ 5 待搜第 5 條；三段入出點渲染前選，各約 1.5s，原速；原音靜音；出處依實際來源標，授權渲染前確認）· BGM 0.12 · blip.wav

### Scene 03 · 10.0s–15.0s · hook · 拋出命題

- 型別：B-roll · 大字海報
- 元件：broll-hero.big-type
- 旁白文案："它只做了一件事：把火箭做成計程車。"
- 屏顯文案：hero 大字 "把火箭做成計程車"，"計程車"三字 accent 色
- 期待內容：把全片的核心隱喻立成標題，作為後面 4 個節點的標尺
- 期待效果：航天迷看到"計程車"這個反直覺的比喻會愣一下、好奇 → 這個框架怎麼自圓其說
- 畫面描述：Shadow Cut 暗背景 + hero 大字居中 + 左上角 chapter 編號 "01 / 08" + 底欄 tick row + 四角 corner cross
- 動效要點：大字 SLAMS 入場 + "計程車"一詞 PULSES 1 次 + 底欄 tick row WHIPS 橫掃
- 音效描述：大字砸入配一記輕 thump（約 10.2s · volume 0.4）
- 轉場進入：硬切
- 轉場離開：硬切 → Scene 04
- 素材依賴：narration.wav 10.0–15.0s · BGM 0.12（15.0s 進敘事段才抬到 0.18）· thump.wav

### Scene 04 · 15.0s–23.0s · 基礎 · Falcon 1 第四發

- 型別：B-roll + A-roll 字幕疊加 + 標註
- 元件：media.footage-callout + media.archival-footage + aroll.subtitle-highlight（第三方實拍加標註，疊逐詞字幕）
- 旁白文案："2008 年，Falcon 1 第四次試飛。前三次全炸了，錢也燒光了。"
- 屏顯文案：卡拉 OK 逐詞高亮全部旁白；畫面標註：左上 timestamp "2008.09.28 · Kwajalein"，畫面中段彈出 "Flight 4" 貼在火箭旁，"前 3 次 ✗ ✗ ✗" 三個紅叉戳記；右下角小字出處「畫面：NASA」
- 期待內容：建立 2008 = SpaceX 的"計程車下線那天"——以及它差點沒活到那天（前三次失敗 + 燒光錢）
- 期待效果：航天迷聽到"前三次全炸了 / 錢燒光了"會一震——資料他們都知道，但被串進"計程車下線"隱喻還是新鮮
- 畫面描述：Falcon 1 第四發真實升空影片（NASA / SpaceX 官方，原片整張放入、不裁切）50% 透明度疊在暗背景 + 卡拉 OK 字幕在下方 14% 區逐詞點亮 + "全炸了""燒光了"兩個關鍵詞 marker sweep 高亮。"前 3 次 ✗ ✗ ✗" 戳記在"前三次全炸了"那句旁白時三連彈出
- 動效要點：字幕 token CASCADE + 關鍵詞 marker sweep + "Flight 4" 標註 POP IN + 三個紅叉 STAMPS 逐個砸入
- 音效描述：三個紅叉砸入各配一記悶響（約 19.0s / 19.4s / 19.8s · volume 0.3）+ 標註彈出 blip（約 16.5s · volume 0.25）
- 轉場進入：硬切
- 轉場離開：crossfade（短）→ Scene 05
- 素材依賴：narration.wav 15.0–23.0s · BGM 0.18 · Falcon 1 第四發影片（§ 5 待搜第 2 條；入出點渲染前選，取升空約 8s，原速；原音靜音；出處：NASA，公共領域渲染前確認）· blip.wav · 悶響 SFX

### Scene 05 · 23.0s–30.0s · 基礎 · 入軌那一刻

- 型別：B-roll + 標註
- 元件：media.footage-callout + media.archival-footage（第三方入軌實拍加計時標註）
- 旁白文案："9 分 31 秒後，它進了軌道。計程車，下線了。"
- 屏顯文案：畫面中央偏上彈出大號計時標註 "T+09:31 · 入軌"；下方小字標註 "首家 私營液體火箭入軌"；右下角小字出處「畫面：NASA」
- 期待內容：用一個具體時間碼（9 分 31 秒）錨定"入軌成功"這個歷史時刻
- 期待效果：航天迷看到 "T+09:31" 計時標註定格，會有"成了"的釋然感 → 再被"計程車下線了"輕輕一帶，期待往下走
- 畫面描述：Falcon 1 二級入軌視角 / 地球弧線實拍 + 暗調（原片整張放入，不裁切）。"T+09:31 · 入軌" 計時標註在"9 分 31 秒"那句旁白時 COUNTS UP 滾到 09:31 定格、accent 色。"首家"標註隨後淡入
- 動效要點：計時標註數字 COUNTS UP 翻滾到 09:31 + 定格 PULSES 1 次 + "首家"標註 FADES in
- 音效描述：計時滾動時一串細密 tick，定格瞬間一記 blip 收束（約 25.5s · volume 0.3）
- 轉場進入：crossfade（短）
- 轉場離開：硬切 → Scene 06
- 素材依賴：narration.wav 23.0–30.0s · BGM 0.18 · Falcon 1 入軌 / 地球素材（§ 5 待搜第 2 條；入出點渲染前選，約 7s，原速；原音靜音；出處：NASA，公共領域渲染前確認）· tick.wav · blip.wav

### Scene 06 · 30.0s–40.0s · 回收 · 七年與 2015 升空

- 型別：B-roll + A-roll 字幕疊加 + 標註
- 元件：media.footage-callout + media.archival-footage + aroll.subtitle-highlight（第三方實拍加載荷標註，疊逐詞字幕）
- 旁白文案："接下來七年，SpaceX 想讓一級火箭飛完自己回家。2015 年，機會來了。"
- 屏顯文案：卡拉 OK 字幕；畫面標註：左上 timestamp "2015.12.21"，載荷標註 "11 × ORBCOMM" 貼在 Falcon 9 整流罩位置；右下角小字出處「畫面：SpaceX」
- 期待內容：交代 2015 的回收任務背景——具體日期 + 載荷，建立"這次發射要回家"的預期
- 期待效果：航天迷看到 "11 × ORBCOMM" 標註精確貼在整流罩，感到"製作認真" → 進入回收事件
- 畫面描述：Falcon 9 ORBCOMM-2 升空實拍（原片整張放入，不裁切）50% 透明疊暗背景 + 卡拉 OK 字幕 + "七年""自己回家"關鍵詞 marker sweep。"11 × ORBCOMM" 標註用 hairline 引線指向整流罩
- 動效要點：字幕 CASCADE + 關鍵詞 marker sweep + 載荷標註 POP IN + 引線 DRAWS
- 音效描述：標註彈出 blip（約 36.5s · volume 0.25）
- 轉場進入：硬切
- 轉場離開：硬切 → Scene 07
- 素材依賴：narration.wav 30.0–40.0s · BGM 0.18 · Falcon 9 ORBCOMM-2 升空素材（§ 5 待搜第 3 條；入出點渲染前選，約 10s，原速；原音靜音；出處：SpaceX，授權渲染前確認）· blip.wav

### Scene 07 · 40.0s–48.0s · 回收 · 落回 Landing Zone 1

- 型別：B-roll · 真實影片主導 + 標註
- 元件：media.footage-callout + media.archival-footage（第三方著陸實拍加讀數與引線標註）
- 旁白文案："然後，一級火箭轉過身，穩穩落回了 Landing Zone 1。"
- 屏顯文案：畫面標註：下降速度讀數隨畫面遞減 "速度 ↓ 320 → 0 km/h"，引線指向地面著陸點的 "Landing Zone 1" 標籤，觸地瞬間 "首次 陸地回收" 戳記；右下角小字出處「畫面：SpaceX」
- 期待內容：把"火箭自己飛回來落地"這個反常識畫面，配速度讀數讓觀眾感到它真的在受控減速
- 期待效果：航天迷看著速度讀數一路掉到 0、火箭穩穩坐地，會"哦——原來如此"，反常識被實證
- 畫面描述：Falcon 9 一級返場、姿態調整、點火、坐地於 Landing Zone 1 的真實影片（SpaceX Flickr），近全屏（原片整張放入，不裁切）。下降速度讀數標註在畫面一側隨實拍同步遞減；"Landing Zone 1" 標籤用引線指向地面著陸臺；觸地瞬間畫面輕微一震 + "首次 陸地回收" 戳記砸入
- 動效要點：速度讀數 COUNTS DOWN 同步實拍 + "Landing Zone 1" 引線 DRAWS + 觸地瞬間畫面 SHAKES 一下 + "首次陸地回收"戳記 STAMPS in
- 音效描述：速度讀數滾動時細 tick + 觸地瞬間一記 thump（約 46.5s · volume 0.5）+ 戳記 blip
- 轉場進入：硬切
- 轉場離開：crossfade（短）→ Scene 08
- 素材依賴：narration.wav 40.0–48.0s · BGM 0.18 · Falcon 9 LZ-1 著陸影片（§ 5 待搜第 3 條；入出點渲染前選，從姿態調整到坐地約 8s，原速；原音靜音；出處：SpaceX，授權渲染前確認）· tick.wav · thump.wav · blip.wav

### Scene 08 · 48.0s–55.0s · 回收 · Musk 引用

- 型別：B-roll · 引用塊
- 元件：broll-hero.pull-quote
- 旁白文案："Musk 當場說：從來沒有人把軌道級火箭完整帶回來過。"
- 屏顯文案：pull-quote 引用塊 "No one has ever brought an orbital class booster back intact." —— Elon Musk, 2015
- 期待內容：用 Musk 當時的英文原話佐證這一刻的歷史分量
- 期待效果：航天迷大多見過這句原話，引用反而拉近距離、確認"對，這就是當時的反應"
- 畫面描述：暗背景 + serif italic 引用大字（Shadow Cut 主題字型）+ 左側大裝飾引號 + byline "—— Elon Musk, 2015"。畫面安靜，讓文字獨自承擔
- 動效要點：pull-quote 整體 FADES in + 引號裝飾 SLIDES in 左側 + Musk 名字 TYPES on
- 音效描述：無（讓引文的視覺衝擊單獨承擔）
- 轉場進入：crossfade（短）
- 轉場離開：硬切 → Scene 09
- 素材依賴：narration.wav 48.0–55.0s · BGM 0.18

### Scene 09 · 55.0s–67.0s · 複用 · B1021 翻新再飛

- 型別：B-roll + A-roll 字幕疊加 + 打字機 + 標註
- 元件：media.footage-callout + media.archival-footage + aroll.subtitle-highlight（第三方實拍加 B1021 標註，疊逐詞字幕）
- 旁白文案："回得來只是上半場。2017 年，助推器 B1021 翻新、重新點火，第二次把衛星送進軌道。"
- 屏顯文案：卡拉 OK 字幕；約 61s 處打字機打出複用時間線 "B1021 · 2016 CRS-8 ──→ 2017 SES-10"；"B1021" 標註用引線貼在畫面裡的助推器箭體；右下角小字出處「畫面：SpaceX」
- 期待內容：講清"同一枚實體火箭跑了兩單"——B1021 編號 + 兩次任務的時間線
- 期待效果：航天迷聽到 B1021、看到 CRS-8 這種內部編號會心一笑——行家級細節被這樣引用，覺得製作認真
- 畫面描述：Falcon 9 SES-10 升空影片（B1021 復飛；原片整張放入，不裁切）做背景 + 卡拉 OK 字幕。"B1021" 標註 hairline 引線指向箭體下段。約 61s 處畫面右下區打字機逐字打出 "B1021 · 2016 CRS-8 ──→ 2017 SES-10"，etch 字號
- 動效要點：字幕 CASCADE + "B1021" 標註 POP IN + 引線 DRAWS + 時間線 TYPES on（打字機）+ "翻新""重新點火"關鍵詞 marker sweep
- 音效描述：打字機逐字配細密 tick（約 61.0–63.0s · volume 0.3）+ "B1021" 標註 blip
- 轉場進入：硬切
- 轉場離開：硬切 → Scene 10
- 素材依賴：narration.wav 55.0–67.0s · BGM 0.18 · Falcon 9 SES-10 影片（§ 5 待搜第 4 條；入出點渲染前選，約 12s，原速；原音靜音；出處：SpaceX，授權渲染前確認）· tick.wav · blip.wav

### Scene 10 · 67.0s–75.0s · 複用 · 同一枚火箭（強調停頓）

- 型別：B-roll · 大字強調
- 元件：broll-hero.big-type
- 旁白文案："同一枚火箭。跑了第二單。"
- 屏顯文案：hero 大字分兩次落 "同一枚火箭" → "第 2 次飛行"，"第 2 次"用 accent 色
- 期待內容：把"複用"這個全片轉折點單獨拎出來，用一個強調鏡頭釘死
- 期待效果：旁白極短 + 畫面留出呼吸，航天迷會停半拍消化"複用真正意味著什麼" → 節奏上的一次故意減速
- 畫面描述：Shadow Cut 暗背景 + hero 大字。先落"同一枚火箭"，旁白停頓後"第 2 次飛行"砸入、accent 強調。背景極簡，這是一個刻意的強調停頓鏡頭
- 動效要點："同一枚火箭" SLIDES in + 停頓 + "第 2 次飛行" SLAMS in + PULSES 1 次
- 音效描述："第 2 次飛行"砸入配一記 thump（約 71.5s · volume 0.45）
- 轉場進入：硬切
- 轉場離開：crossfade（短）→ Scene 11
- 素材依賴：narration.wav 67.0–75.0s · BGM 0.18

### Scene 11 · 75.0s–88.0s · 經濟 · 一次性火箭與打車類比

- 型別：B-roll · 抽象類比
- 元件：broll-abstract.analogy
- 旁白文案："這改寫了航天經濟學。過去的火箭都用一次就丟：就像打車到站後，司機把整輛車開進河裡炸掉。"
- 屏顯文案：類比圖示——左側"火箭"圖示 + 右側"計程車"圖示用等號連起；"開進河裡炸掉"時計程車圖示墜入水線、爆開
- 期待內容：用"打車開進河裡炸掉"的荒誕類比，讓觀眾瞬間理解"一次性火箭有多浪費"
- 期待效果：航天迷會笑——這個類比太形象了；笑完立刻 get 到複用的經濟意義
- 畫面描述：Shadow Cut 暗背景 + analogy 雙欄：左"傳統火箭 = 一次性"、右"打車 = 一次性"。講到"開進河裡炸掉"，右側計程車圖示沿弧線墜落、撞水線、accent 色爆開
- 動效要點：雙欄 SLIDES in + 等號 FADES in + 計程車圖示 ARCS down + 撞水 BURSTS（accent 色碎裂）
- 音效描述：計程車墜落配一段下滑音（約 84.8s · volume 0.3）+ 撞水/爆開配一記悶響 pop（約 85.5s · volume 0.45）
- 轉場進入：crossfade（短）
- 轉場離開：硬切 → Scene 12
- 素材依賴：narration.wav 75.0–88.0s · BGM 0.18 · slide.wav · pop.wav

### Scene 12 · 88.0s–100.0s · 經濟 · 資料揭示

- 型別：B-roll · 資料驅動
- 元件：broll-charts.bar-chart
- 旁白文案："複用之後，Falcon 9 的發射成本砍掉一大半；SpaceX 一年發射一百多次，佔全球商業發射大半。"
- 屏顯文案：bar-chart——左組對比柱"傳統火箭 · 一次性"vs"Falcon 9 · 複用"成本（後者矮一半）；右組柱"SpaceX 年度發射數 2010 → 2024"，從 2 漲到 100+；右下角小字資料來源 "SpaceX official launch records · 2010–2024"
- 期待內容：用真實資料柱狀圖把"複用 = 經濟學顛覆"實證落地
- 期待效果：航天迷看到成本柱砍半 + 發射數飆到 100+，產生"這數字真的瘋了"的震撼
- 畫面描述：Shadow Cut 暗背景 + bar-chart。左組成本對比柱（複用柱矮一半、accent 柱頂），右組年度發射數柱遞增。"100+" 這個終點數字最大、accent 強調
- 動效要點：bars GROW UP 入場 + 數字 COUNTS UP 滾動 + "100+" PULSES 1 次
- 音效描述：每根柱跳出配細 tick + "100+" 定格配一記 pop（約 96.5s · volume 0.5）
- 轉場進入：硬切
- 轉場離開：硬切 → Scene 13（猛切到 Mechazilla 實拍，視覺反差最大化）
- 素材依賴：narration.wav 88.0–100.0s · BGM 0.18 · 資料 inline · tick.wav · pop.wav

### Scene 13 · 100.0s–108.0s · 高潮 · 不止於降落

- 型別：B-roll + A-roll 字幕疊加 + 標註
- 元件：media.archival-footage + aroll.subtitle-highlight + aroll.keyword-sticker（第三方實拍，疊逐詞字幕與時間碼貼紙）
- 旁白文案："但 Musk 要的不是降落，是飛完直接接住。Starship 第五次試飛。"
- 屏顯文案：卡拉 OK 字幕；"直接接住"四字 marker sweep 重掃；左上 timestamp "2024.10.13 · Starship IFT-5"；右下角小字出處「畫面：SpaceX」
- 期待內容：把高潮段的命題立起來——"降落"還不夠，目標是"接住"
- 期待效果：航天迷意識到下面要講 Mechazilla 了，腎上腺素開始上來
- 畫面描述：Starship IFT-5 點火升空實拍近全屏（原片整張放入，不裁切）+ 卡拉 OK 字幕。"直接接住"被 marker sweep 用力掃一道 accent。畫面比敘事段更亮、更滿
- 動效要點：字幕 CASCADE + "直接接住" marker sweep（比平時更快更重）+ timestamp FADES in
- 音效描述：BGM 在此處開始緩慢抬升（0.18 → 0.22）+ 一記低頻 boom 墊底（約 100.2s · volume 0.4）
- 轉場進入：硬切（從資料柱猛切到火焰升空）
- 轉場離開：硬切 → Scene 14
- 素材依賴：narration.wav 100.0–108.0s · BGM 0.18→0.22 · Starship IFT-5 升空片段（§ 5 待搜第 1 條；入出點渲染前選，點火升空約 8s，原速；原音靜音；出處：SpaceX，授權渲染前確認）· boom.wav

### Scene 14 · 108.0s–117.0s · 高潮 · Super Heavy 返場

- 型別：B-roll · 真實影片主導 + 標註
- 元件：media.footage-callout + media.archival-footage（第三方返場實拍加讀數與「無落地架」標註）
- 旁白文案："Super Heavy 升空、掉頭，朝 Starbase 的發射塔飛回來。注意：它沒有落地架。"
- 屏顯文案：畫面標註：高度讀數 "高度 ↓"、速度讀數同步遞減；"注意：它沒有落地架"時，引線指向助推器底部本該有落地架的位置，彈出標註 "無落地架"；右下角小字出處「畫面：SpaceX」
- 期待內容：建立"它在朝塔飛回來"的空間關係，並用"無落地架"標註埋下高潮的鉤子——它必須被接住，沒有別的退路
- 期待效果：航天迷看到"無落地架"引線指向空蕩蕩的箭體底部，意識到"那它怎麼落？" → 屏息
- 畫面描述：Super Heavy 返場實拍——掉頭、再入、柵格翼調姿、朝塔逼近，近全屏（原片整張放入，不裁切）。高度 / 速度讀數標註在畫面一側同步遞減。講到"沒有落地架"，hairline 引線從箭體底部拉出 "無落地架" 標註，accent 色
- 動效要點：高度 / 速度讀數 COUNTS DOWN 同步實拍 + "無落地架"引線 DRAWS（慢、強調）+ 標註 POP IN
- 音效描述：讀數滾動細 tick + "無落地架"標註彈出配一記略沉的 blip（約 114.5s · volume 0.3）
- 轉場進入：硬切
- 轉場離開：硬切 → Scene 15
- 素材依賴：narration.wav 108.0–117.0s · BGM 0.22 · Starship IFT-5 Super Heavy 返場片段（§ 5 待搜第 1 條；入出點渲染前選，約 9s，原速；原音靜音；出處：SpaceX，授權渲染前確認）· tick.wav · blip.wav

### Scene 15 · 117.0s–124.0s · 高潮 · 懸停七秒（留白）

- 型別：B-roll · 真實影片主導 + 標註（刻意留白鏡頭）
- 元件：media.footage-callout + media.archival-footage（第三方懸停實拍加計時器）
- 旁白文案："懸停。七秒。"
- 屏顯文案：畫面中央偏下一個極簡懸停計時器，從 "01" 跳到 "07"，每秒一跳，accent 色；右下角小字出處「畫面：SpaceX」
- 期待內容：把全片張力推到頂點——靠"幾乎抽空旁白 + 一個滴答走字的計時器"製造屏息感
- 期待效果：旁白只剩四個字，畫面安靜，航天迷會跟著計時器一秒一秒屏住呼吸 → 這是全片情緒的最高懸點
- 畫面描述：Super Heavy 懸停於塔旁的實拍，鏡頭幾乎不動（原片整張放入，不裁切）。畫面中央偏下懸停計時器 "01…07" 每秒一跳。除計時器與角落出處小字外無其他標註，畫面刻意乾淨、安靜。這是一個故意放慢、留白的鏡頭
- 動效要點：計時器數字每秒 TICKS 一跳 + 助推器在畫面裡極輕微地浮動，其餘一切靜止
- 音效描述：BGM 在此 bump up 到 0.32；旁白說完"七秒"後抽空；只剩計時器每跳一次配一記清脆 tick（117–124s 共 7 記 · volume 0.35）
- 轉場進入：硬切
- 轉場離開：硬切 → Scene 16
- 素材依賴：narration.wav 117.0–124.0s（僅前段有旁白）· BGM 0.22→0.32 · Starship IFT-5 懸停片段（§ 5 待搜第 1 條；入出點渲染前選，懸停那 7s 整段，原速；原音靜音；出處：SpaceX，授權渲染前確認）· tick.wav

### Scene 16 · 124.0s–130.0s · 高潮 · 筷子臂合攏（重擊 + 靜止）

- 型別：B-roll · 真實影片主導 + 標註
- 元件：media.freeze-frame + media.archival-footage（第三方合攏實拍慢鏡，接定格加標註）
- 旁白文案："塔上的兩隻機械臂——合上了。"
- 屏顯文案：合攏瞬間畫面中央一記 "接住" 戳記砸入；定格段畫面一角安靜浮出 "Super Heavy · 已接住"；右下角小字出處「畫面：SpaceX」
- 期待內容：兌現全片所有鋪墊——筷子臂合攏、接住助推器，"計程車自己開回站臺"的隱喻在此落地
- 期待效果：航天迷雖然看過無數遍，但配合前 15 鏡的鋪墊 + 懸停的屏息，這一下"接住"會有頓悟級的情緒釋放
- 畫面描述：筷子臂水平滑移、合攏、夾住 Super Heavy 的實拍，慢鏡 0.7x（原片整張放入，不裁切）。合攏瞬間 "接住" 戳記 accent 色砸在畫面中央。之後定格 2s，停在合攏後被夾住的那一格，"Super Heavy · 已接住" 標註安靜浮出
- 動效要點：實拍慢鏡驅動 + "接住"戳記 SLAMS in（合攏那一幀）+ 靜止段"已接住"標註 FADES in
- 音效描述：合攏瞬間一記低頻 thump + 緊接 0.3s 全靜音（約 127.0s · volume 0.7）；靜音後 BGM 輕輕回落到 0.18
- 轉場進入：硬切
- 轉場離開：硬切 → Scene 17
- 素材依賴：narration.wav 124.0–130.0s · BGM 0.32→靜音→0.18 · Starship IFT-5 合攏片段（§ 5 待搜第 1 條；入點渲染前選，0.7x 播 4s 約用原片 2.8s，接著定格在合攏後那一格 2s；原音靜音；出處：SpaceX，授權渲染前確認）· thump.wav

### Scene 17 · 130.0s–145.0s · 典範 · 為什麼不要落地架

- 型別：B-roll · 抽象對照 + 標註
- 元件：broll-abstract.versus + aroll.keyword-sticker（標註層）
- 旁白文案："為什麼不要落地架？帶輪子的才叫車，不帶的只是火箭。Musk 要的不是可回收的火箭，是一臺加油就能再飛的機器。"
- 屏顯文案：versus 卡前半——左卡"可回收的火箭"，右卡"加油就能再飛的機器"；"帶輪子的才叫車"時彈出對照標註
- 期待內容：把高潮的視覺震撼，翻譯成一個觀念——Musk 追求的不是回收，是"航班級的復飛"
- 期待效果：航天迷會"對，我之前沒這麼想過" → 概念被刷新
- 畫面描述：Shadow Cut 暗背景 + versus 對照卡。左卡灰階"可回收的火箭"，右卡 accent 強調"加油就能再飛的機器"。中間 serif italic "vs"。"帶輪子的才叫車"配一個輕量圖示標註
- 動效要點：left card SLIDES in 左 + right card SLIDES in 右 + "vs" FADES in + 右卡 PULSES 1 次
- 音效描述：標註彈出 blip（約 134.0s · volume 0.25）
- 轉場進入：硬切
- 轉場離開：crossfade（短）→ Scene 18
- 素材依賴：narration.wav 130.0–145.0s · BGM 0.18

### Scene 18 · 145.0s–160.0s · 典範 · 兩個典範

- 型別：B-roll · 抽象對照
- 元件：broll-abstract.versus
- 旁白文案："Falcon 9，是計程車，跑了兩單。Starship，是計程車，自己開回了站臺。這是兩個完全不同的典範。"
- 屏顯文案：versus 卡完成態——左卡 "Falcon 9" + 副釋"計程車跑兩單"（灰階），右卡 "Starship" + 副釋"自己開回站臺"（accent 強調），中間"vs"
- 期待內容：用 versus 元件把"Falcon 9 與 Starship 是兩個典範而非迭代"一眼講清
- 期待效果：航天迷意識到 Starship 不是 Falcon 的升級版，是另一種東西 → 概念被升級，呼應 hook 的"計程車"框架閉環
- 畫面描述：承接 Scene 17 的 versus 卡，左右卡填入 Falcon 9 / Starship 的最終副釋。左卡灰階、右卡 accent。卡片 hairline 描邊，呼應主題裝飾
- 動效要點：兩卡副釋 TYPES on + Starship 卡 PULSES 1 次強調
- 音效描述：無（讓對比視覺單獨承擔）
- 轉場進入：crossfade（短）
- 轉場離開：crossfade（短）→ Scene 19
- 素材依賴：narration.wav 145.0–160.0s · BGM 0.18

### Scene 19 · 160.0s–172.0s · 收尾 · 22 年時間軸

- 型別：B-roll · 真實影片快剪 + 標註
- 元件：media.archival-footage + aroll.keyword-sticker（四段第三方實拍快剪，疊時間軸與年份貼紙）
- 旁白文案："2002 到 2024，二十二年：從上不了軌道的小火箭，到一座能在空中接住火箭的塔。"
- 屏顯文案：畫面下方一條時間軸 "2002 ●········● 2024"，4 個節點（2008 / 2015 / 2017 / 2024）隨旁白逐個點亮並彈出小標註；右下角小字出處「畫面：NASA、SpaceX」
- 期待內容：把全片 4 個節點收攏成一條 22 年時間軸，形成結構性記憶錨點
- 期待效果：航天迷看到時間軸 4 點亮起，會"嗯，這影片確實貫穿了這條主線" → 結構感帶來滿足
- 畫面描述：4 個節點的代表畫面快剪（Falcon 1 / LZ-1 著陸 / SES-10 / Mechazilla 各約 2.5s；原片整張放入，不裁切）半透明疊暗背景 + 畫面下方時間軸隨旁白點亮節點，每個節點彈出年份小標註
- 動效要點：4 段快剪 CROSSFADE 之間軟切 + 時間軸節點從左到右逐個 LIGHTS UP + 年份標註 POP IN
- 音效描述：每個節點點亮配一記 blip（約 162 / 165 / 168 / 171s · volume 0.25）
- 轉場進入：crossfade（短）
- 轉場離開：crossfade（短）→ Scene 20
- 素材依賴：narration.wav 160.0–172.0s · BGM 0.18 · 4 節點代表素材（沿用 Scene 04、07、09、16 的素材；四段入出點渲染前選，各約 2.5s，原速；原音靜音；出處：NASA、SpaceX，授權同各鏡）· blip.wav

### Scene 20 · 172.0s–180.0s · 收尾 · 大字呼應

- 型別：B-roll · 大字海報
- 元件：broll-hero.big-type（呼應 Scene 03）
- 旁白文案："SpaceX 沒有發明火箭。它只是——把火箭，做成了計程車。"
- 屏顯文案：hero 大字 "把火箭做成計程車"，這次"計程車"三字最大、佔主導；上方時間軸 "2002 ········· 2024"（22 個 dot）；底部小字 #SpaceX
- 期待內容：用與 hook 呼應的大字 + 22 年 dot 時間軸封口，把核心資訊釘成可截圖的一句話
- 期待效果：航天迷看到首尾呼應的大字，形成截圖欲 / 轉發欲，記住"把火箭做成計程車"
- 畫面描述：Shadow Cut 暗背景 + "把火箭做成計程車"大字居中、"計程車"accent 強調 + 上方 22 個 dot 時間軸 + 底部 #SpaceX 小字 + 最後 2s 整體 fade-out 到黑（全片唯一允許的 exit 動畫）
- 動效要點：hero 大字 SLAMS in + accent 詞 PULSES 1 次 + 22 個 dot 從左到右 CASCADE 點亮 + 最後 2s 整體 FADE OUT 到黑
- 音效描述：BGM 在最後 3s fade-out 到 0
- 轉場進入：crossfade（短）
- 轉場離開：fade-out 到黑（本片唯一 exit 動畫，合規）
- 素材依賴：narration.wav 172.0–179.0s · BGM 0.18 → 0 fade out 在最後 3s


## 7. 音訊時間軸

- 旁白（narration.wav）：0.0–179.0s，用 TTS 生成（男聲 / 沉穩 / 紀錄片旁白感）。注意兩處刻意留白——Scene 15 懸停段（約 119–124s）旁白說完"七秒"後抽空，Scene 16 合攏瞬間（約 127s）留 0.3s 全靜音。旁白節奏要配合視覺，不要勻速唸到底
- 旁白語速：3.5 字/秒（來源：合成聲音預設——旁白用 TTS，選定的男聲還沒量過；渲染階段合成第一段後量出實際語速，回填這一行再跑檢查）
- 背景音樂（Minimal Tech Ambient · Pixabay，氛圍性鋪底，act 級動態）：
  - 0.0–3.0s：fade-in 到 volume 0.12（hook 段刻意壓低，讓冷開場的實拍和 boom 突出）
  - 3.0–15.0s：維持 0.12
  - 15.0–100.0s：抬到 0.18，敘事段平穩鋪底
  - 100.0–117.0s：緩慢抬升 0.18 → 0.22（進入高潮）
  - 117.0–127.0s：bump up 到 0.32（懸停段到合攏前，配合旁白抽空，音樂接管張力）
  - 約 127.0s：合攏瞬間留 0.3s 全靜音
  - 127.0–160.0s：回落到 0.18
  - 160.0–177.0s：維持 0.18
  - 177.0–180.0s：fade-out 到 0
- 音效（SFX）：
  - blip.wav（標註彈出音，全片複用，約 14 處）· 每次畫面標註 POP IN 時觸發，見各 Scene 音效描述 · volume 0.25–0.30
  - tick.wav（讀數 / 計時 / 打字滾動音，全片複用）· 見 Scene 05 / 07 / 09 / 12 / 14 / 15 音效描述 · volume 0.30–0.35
  - 0.5s · boom.wav（Scene 01 冷開場實拍進入）· volume 0.5
  - 10.2s · thump.wav（Scene 03 大字砸入）· volume 0.4
  - 19.0 / 19.4 / 19.8s · 悶響 ×3（Scene 04 "前 3 次"紅叉三連砸入）· volume 0.3
  - 46.5s · thump.wav（Scene 07 Falcon 9 觸地）· volume 0.5
  - 71.5s · thump.wav（Scene 10 "第 2 次飛行"大字砸入）· volume 0.45
  - 84.8s · slide.wav（Scene 11 計程車墜落下滑音）· volume 0.3
  - 85.5s · pop.wav（Scene 11 計程車撞水爆開）· volume 0.45
  - 96.5s · pop.wav（Scene 12 資料"100+"定格）· volume 0.5
  - 100.2s · boom.wav（Scene 13 高潮段起，低頻墊底）· volume 0.4
  - 127.0s · thump.wav（Scene 16 筷子臂合攏，後接 0.3s 全靜音）· volume 0.7


## 8. 參考與反例

- 正向參考：
  - Johnny Harris（YouTube）——9 分像其"真實素材 + 畫面標註層 + 引線指向具體位置"的資訊增層做法。1 分不一樣：標註更剋制，不做成滿屏 HUD，每次同屏 ≤ 3 個
  - Kurzgesagt – In a Nutshell（YouTube）——9 分像其"節奏密度 + 資訊凝練 + 一個核心隱喻貫穿全片"。1 分不一樣：不用 Kurzgesagt 的高飽和插畫風，改用真實 NASA / SpaceX 影片素材
  - Wendover Productions（YouTube）——9 分像其"冷靜紀錄片旁白 + 資料驅動"。1 分不一樣：不要 Wendover 的 19 分鐘長度，要 3 分鐘極致緊湊
- 靜態參考：
  - Stripe Press 網頁排版——Shadow Cut 主題的暗色銳利 + hairline 裝飾對味，標註引線也走這套 hairline 語言
  - Apple Keynote 的 hero 大字——Scene 03 / Scene 20 的大字呼應風格
- 反例（絕對不要）：
  - 視覺：不要黑紅"科技標題黨"配色 / 不要倒計時條 / 不要 vsauce 式問號卡片 / 標註層不要做成遊戲 HUD 或滿屏飛數字
  - 敘事：不要"馬斯克的傳奇"那種熱血敘事 / 不要"未來可期"雞湯收尾 / 不要把 Elon 神化或妖魔化
  - 節奏：再快也不低於 2s 一鏡 / 不要全程同速 / 不要節奏平均用力 / 高潮懸停段不要往裡塞旁白


## 9. 開放問題

- `Scene 01 / 素材依賴`（Scene 13–16 同一批）Starship IFT-5 影片：這是本片最核心素材，反覆用於冷開場和整個高潮段。SpaceX 官方 YouTube 上有完整 4K 版本，渲染前必須確認有可剪輯的本地副本，且包含"升空 + 返回 + 懸停 + 合攏 + 靜止"完整序列
- `Scene 04 / 素材依賴`（Scene 05 同一批）Falcon 1 第四發影片：NASA 公共素材是否有 1080p 以上版本？如果只有低質，需在渲染前確認，或考慮用 SpaceX 後期重製的紀念影片
- `Scene 01 / 屏顯文案`（各鏡標註同理）畫面標註數值核對：各 Scene 標註裡的數值（122m 塔高 / 70m 助推器 / Falcon 9 著陸速度區間 / SpaceX 年度發射數）渲染前需逐項核對最新公開資料，避免標註出錯——標註層一旦數字錯，比沒有標註更傷可信度
- `Scene 07 / 畫面描述`（Scene 14 同理）速度 / 高度讀數：Scene 07 / 14 的實時讀數需要和所選 footage 的真實下降曲線對齊，渲染端若拿不到遙測資料，可改為"區間標註"（如"≈ 300 → 0 km/h"）而非逐幀精確讀數
- `音訊時間軸 / 旁白語速`：已定男聲，走 `voice-reply --use narration --voice-gender male`（引擎順序照 `knowledge/聲音生成路由.md`），交付時記實際引擎與退回原因。旁白用 TTS、聲音還沒量過，分鏡先照合成聲音預設 3.5 字/秒排，每鏡都念得完；渲染階段合成第一段後量實際語速、回填 § 7 再跑檢查。量到比 3.5 慢而某鏡念不完時，先在 0.85–1.15 倍內調，還不夠就刪字或把句子移到下一鏡，不再加速
- `素材清單 / 待搜尋素材`（所有接 `media.archival-footage` 的鏡頭）第三方畫面的授權：SpaceX、NASA 各段畫面的授權以原始頁面寫的為準，渲染前逐段確認並記下來源頁；確認不了的那段換掉，不用
- `分鏡表 / 素材依賴`（所有實拍鏡）入出點目前寫「渲染前選」：素材下載後照每鏡的秒數與速度選段，回填原片秒數
- `音訊時間軸 / 音效`：blip / tick / pop / thump / boom 待從 Freesound / Pixabay SFX 搜尋下載，關鍵詞已在 § 5 待搜尋素材列出
- `音訊時間軸 / 背景音樂`：Pixabay 上 Minimal Tech Ambient (Main) 原長度需確認是否 ≥ 180s，如不足需用同曲多版本拼接
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_EXAMPLES_VIDEO_SPEC_SPACEX_MD_6F0760D580

# video-spec-builder/references/components-catalog.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/references/components-catalog.md")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/references/components-catalog.md" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_COMPONENTS_CATALOG_MD_9A4A7FFB62'
---
name: components-catalog
description: 影片內容型別詞彙表 · 80 個標準內容型別。
---

# 內容型別詞彙表 · Components Catalog

80 個標準內容型別，拆分鏡時每鏡錨定一個元件 ID。本目錄只描述「用途 / 何時用 / 何時不用 / 內容期待」，不含視覺實現細節。
其中 69 個來自上游；`media.*` 的 11 個（實拍與照片）是本機 2026-12-18 加的，渲染端怎麼做見 `hyperframes/references/video-spec-handoff.md`。

[使用方式]
    - 選元件：先看 [何時用] / [何時不用] 劃範圍，再看 [用途] 確認
    - 填內容：照 [內容期待] 把所需欄位補齊
    - 兜底：找不到合適元件 → `broll-abstract.placeholder` + 在「開放問題」登記
    - 照片、實拍、螢幕錄影為主的鏡頭：元件欄寫 `media.*`（下面 [實拍與照片]）。素材本身寫進「素材依賴」
      （路徑或 § 5 待搜的那一條、入出點、速度、原音怎麼處理、出處與授權），取景寫進「畫面描述」。
      素材上還要疊逐詞字幕、關鍵詞或大字時，用 `+` 接疊加層元件（`aroll.subtitle-highlight`、
      `aroll.keyword-sticker`、`broll-hero.big-type`），並在「畫面描述」寫明它疊在素材上；這時那些元件
      針對講者口播寫的「何時不用」不適用。要指向畫面裡某個位置的圈、箭頭、引線，用 `media.footage-callout`，不用貼紙
    - 素材還沒拿到的鏡頭照樣寫對應的元件，素材依賴寫 `[待補充素材]` 加退化方案；`broll-abstract.placeholder`
      只留給目錄裡真的沒有對應元件的畫面
    - 命名規則：`namespace.component-id`（如 `aroll.subtitle-highlight`）

12 個 namespace（不允許自創）：
    aroll · broll-hero · broll-charts · broll-abstract · broll-flows ·
    broll-structure · broll-structures2 · broll-thinking · broll-ui ·
    icons · illustrations · media


[A-roll · 出鏡講解層]

[aroll.subtitle-highlight] 字幕高亮 · Subtitle Highlight · SPOKEN-WORD CAPTIONS
    用途：把講者口播逐詞分解，唸到哪個高亮哪個，做視覺節拍器。
    何時用：口播節奏需逐詞強調 / 字幕做節拍器 / 關鍵名詞被鎖住 / 雙語字幕。
    何時不用：大段背景旁白 / 字幕只需平鋪 / 關鍵詞需貼畫面具體位置（→ keyword-sticker）。
    內容期待：一整句口播文案（中/英/雙語）· 哪些詞是關鍵詞 · 講者名 / 章節 / 時間碼（可選）· 整句唸完的預估時長。

[aroll.keyword-sticker] 關鍵詞貼紙 · Keyword Sticker · POP-IN LABELS
    用途：講者拋出新名詞時，在畫面裡"貼"上 1-3 個關鍵詞做視覺錨點。
    何時用：拋出新名詞 / 行話 / 人名 / 公司名 · 想給口播加錨點但不做完整卡 · 關鍵詞散佈畫面。
    何時不用：≥ 4 個標籤（→ card-grid）· 需要完整定義（→ concept-card）· 需駐留 > 3s。
    內容期待：1-3 個關鍵詞（中/英）· 哪個最關鍵（被反色）· 出現時機（口播第幾秒）。

[aroll.concept-card] 概念卡 · Concept Card · EXPLAINER CARD
    用途：在畫面側貼一張完整"新詞定義卡"——標題 + 一段正文 + 來源引用。
    何時用：拋新名詞需駐留 3-5s · 引用書 / blog / paper 的核心論點 · 章節首次介紹核心概念。
    何時不用：同屏已有另一張概念卡 · 資訊量 > 3 行（→ pull-quote / analogy）· 偏抽象需圖示（→ broll-abstract.*）。
    內容期待：概念名（中+英）· 一句話定義（≤ 3 行）· 來源（書 / 作者 / paper / URL）· 是否需斜體強調某詞。


[B-roll · 重錘海報]

[broll-hero.big-type] 大字海報 · Big Type · TYPOGRAPHIC POSTER
    用途：撐滿全屏的章節封面 / 標題大字——用字型本身做段落分隔。
    何時用：章節封面 · 整支影片核心論點的"標題鏡頭" · 段落之間需要節奏停頓 / 視覺清場。
    何時不用：普通段落標題（→ concept-card）· 同段落已用過另一張 hero · 資訊 ≥ 2 行論點。
    內容期待：一行核心標題（≤ 8 中文字 / ≤ 5 英文詞）· 章節編號 · 是否某字斜體 / 反色 · 關鍵短語副標（可選）。

[broll-hero.big-number] 大數字 · Big Stat · STATISTIC HERO
    用途：用一個超大數字（百分比 / 倍數 / 量級）撐滿畫面，配一句精煉解釋。
    何時用：決定性數字（87% · 10× · $1B）· 想讓數字獨立成鏡 · 引用資料 source 時。
    何時不用：資料是趨勢 / 多點（→ line-chart）· 數字只是過渡 · 沒 source / 方法 / 出處。
    內容期待：主數字 + 單位 · 一句解釋 · 來源（調研名 / 樣本量 / 誤差範圍）· 數字的標籤（FINDING / DELTA / SHARE）。

[broll-hero.pull-quote] 引用塊 · Pull Quote · EDITORIAL MOMENT
    用途：全屏引用名人 / 論文 / 文件原話，下方署名作者。
    何時用：引用領域權威（Karpathy / Sutton / paper 摘要）· 核心論點想借口說出 · 需要雜誌質感的節奏鏡頭。
    何時不用：沒具體出處 / 作者 · 引用 > 4 行（拆鏡或 → concept-card）· 需要資料 / 圖表佐證。
    內容期待：引用原文（≤ 4 行）· 作者姓名 + 身份職業 + 年份 · 分類（如 ON CRAFT）· 是否某詞強調。

[broll-hero.inversion-flash] 反白閃屏 · Inversion Flash · CUT-IN TRANSITION
    用途：瞬間反白做修辭停頓 / 段落切換。
    何時用：段落切換的"剎車" · 反問 / 轉折前的修辭停頓（"等一下。"）· 強調一句話的"重音"。
    何時不用：單支影片已用過 2 次以上 · 連續使用 · 持續 > 1s。
    內容期待：一句要重錘的話（≤ 10 中文字）· 出現時機 · 閃屏後下一鏡的方向。


[B-roll · 資料圖表]

[broll-charts.line-chart] A1 · 折線圖 · Line Chart · TREND OVER TIME
    用途：展示一個指標隨時間的變化趨勢。
    何時用：單一指標的時間序列 · 強調"增長 / 下降 / 峰值" · 資料點 6-30 個。
    何時不用：多指標對比（→ multi-line）· 離散類別（→ bar）· 比例佔比（→ donut）· 資料點 < 6（→ sparkline）。
    內容期待：資料來源 · 主標籤（如"周活使用者增長"）· 關鍵數值（終點 / 峰值 / 起始）· 時間範圍 · 是否標註異常點 / 關鍵節點。

[broll-charts.multi-line] A2 · 多線對比 · Multi-line · MODEL COMPARISON
    用途：多條折線同圖對比同一指標（多模型 / 多產品 / 多賽道）。
    何時用：2-3 條同維度時間序列 · 強調"誰領先 / 誰追趕" · 模型 benchmark / 產品增長。
    何時不用：單一指標（→ line-chart）· ≥ 4 條線（拆圖 / → bar）· 維度不同（→ compare-table）。
    內容期待：2-3 條線的名字 · 每條資料來源 · 哪條是主角（高亮）· 主標 · 時間範圍。

[broll-charts.bar-chart] A3 · 柱形圖 · Bar Chart · DISCRETE QUANTITIES
    用途：離散類別（月 / 周 / 型別）的數值高低對比。
    何時用：4-8 個離散類別 · 想凸顯"哪個最高 / 最低" · 月度 / 季度 / 單位量級。
    何時不用：連續時間趨勢（→ line）· 類別 > 10（→ h-bar）· 比例佔比（→ donut）· 多維度疊加（→ stacked）。
    內容期待：各類別名 · 各類別數值 · 哪個是峰值（被高亮）· 主標（突出峰值發現）。

[broll-charts.h-bar] A4 · 橫向條形 · H-Bar · RANKING
    用途：排行榜——橫向條形按降序排列，強調第一名。
    何時用：5-10 個項目排序 · 項目名較長（橫向能完整顯示）· 強調"第一名 vs 其他"。
    何時不用：時間序列（→ line / bar）· 項目 ≤ 3（→ big-number）· 不需要排名感（→ bar）。
    內容期待：5-10 個項目名 · 各項數值（降序）· 排名第一項（自動 accent）· 主標 + 資料來源。

[broll-charts.stacked] A5 · 堆疊柱 · Stacked · COMPOSITION OVER TIME
    用途：時間序列上各組成部分的佔比變化。
    何時用：總量 + 構成同時關注 · 季度 / 月度的"構成演化" · 主項要在底部視覺錨定。
    何時不用：只關心總量（→ line / area）· 只關心單時刻佔比（→ donut）· 構成 ≥ 5 項。
    內容期待：時間標籤 · 每時間點 3 個分項數值 · 主項（放底部）· 主標 + 資料來源。

[broll-charts.area-chart] A6 · 面積圖 · Area · ACCUMULATED VOLUME
    用途：強調"累積量 / 容量增長"——折線下方填充。
    何時用：強調"累積"（token 用量 / 使用者數累計）· 單一指標的體量增長感 · 需比 line 更有視覺重量。
    何時不用：多條線對比 · 資料有負值 / 劇烈波動 · 想強調精確數值（→ line + 端點標）。
    內容期待：資料來源 · 主標（強調累積 / 增長敘事）· 時間範圍 + 資料點 · 起點值 + 終點值。

[broll-charts.donut] A7 · 環形圖 · Donut · PROPORTION
    用途：4 塊以內的佔比構成圖（一個主項 + 幾個次項 + Other）。
    何時用：比例佔比 / 關注"主項佔多少" · 項目數 ≤ 4 · 想讓中心數字成視覺錨。
    何時不用：項目 > 4（→ bar）· 想強調排名（→ h-bar）· 是絕對值非百分比 · 多時間段（→ stacked）。
    內容期待：各分項名 + 百分比（≤ 4 項）· 中心要顯示的關鍵數 · 主項是哪個 · 主標 + 資料來源。

[broll-charts.scatter] A8 · 散點圖 · Scatter · CORRELATION
    用途：二維分佈——x/y 軸各代表一維度，點大小可對映第三維度。
    何時用：二維相關性（cost × quality）· 想找甜蜜點 / 異常值 · "模型 D 是甜蜜點"敘事。
    何時不用：時間序列（→ line）· 只有一維度（→ bar）· 資料點 > 30（→ heatmap）。
    內容期待：x / y 軸各代表什麼 · 5-15 個點的名字 + 座標 · 哪個是甜蜜點 / 主角 · 第三維度（可選）· 主標 + 來源。

[broll-charts.heatmap] A9 · 熱力圖 · Heatmap · 2D INTENSITY
    用途：二維網格上的強度分佈（行 × 列 = 強度）。
    何時用：二維強度（時間 × 類別）· 想揭示"哪個時段 / 區域最熱" · 資料是離散網格。
    何時不用：一維資料（→ bar / line）· 網格 < 5×5（→ bar）· 需要精確數值（→ bar / compare-table）。
    內容期待：行標籤（如週一到週日）· 列標籤（如 0-23 時段）· 每格強度值（0-100）· 主標 + 資料來源。

[broll-charts.gauge] A10 · 儀表盤 · Gauge · SINGLE METRIC
    用途：單一指標向某個目標的進度（如 RAG Fidelity 73% · 目標 80%）。
    何時用：單一 KPI 當前值 + 目標值 · 強調"完成度 / 距離目標" · 不需要歷史趨勢。
    何時不用：有時間趨勢（→ line + 目標線）· 多個 KPI（→ sparkline）· 進度不是關鍵（→ big-number）。
    內容期待：當前值 + 單位 · 目標值 · 一句敘事解釋 · 狀態標籤（HEALTHY / WARNING / CRITICAL）。

[broll-charts.sparkline] A11 · 迷你圖 · Sparkline · DENSE METRIC CARDS
    用途：多張 KPI 卡片的"週報"——每卡含大數字 + delta + 迷你曲線。
    何時用：關鍵指標看板總覽 · 同時展示 3-6 個 KPI · 強調漲/跌用顏色編碼。
    何時不用：單一指標深挖（→ gauge / line）· 卡片間維度差異大 · 卡片數 < 3 或 > 6。
    內容期待：3-6 個 KPI 名 + 當前值 · 每個的 delta · 每個的迷你曲線資料（5-10 點）· 是否帶 LIVE 標籤。

[broll-charts.sankey] A12 · Sankey 流圖 · FLOW DISTRIBUTION
    用途：多列節點之間的流量分佈（漏斗 / 轉化 / 資源分配）。
    何時用：多階段漏斗（來源 → 試用 → 留存）· 多對多的資源分配 · 揭示"哪條主路徑最粗"。
    何時不用：單一線性漏斗（→ funnel）· 節點 > 8 · 流量不是核心（→ 普通流程圖）。
    內容期待：各列節點名 · 節點間流量數值（決定流條粗細）· 主路徑是哪條 · 主標 + 資料來源。


[B-roll · 抽象兜底]

[broll-abstract.analogy] 類比框 · Analogy · UNFAMILIAR ≈ FAMILIAR
    用途：把陌生概念左右對應到熟悉事物（"RAG ≈ 開卷考試"），中間用 ≈ 連線。
    何時用：引入新名詞（最常用的抽象元件）· 找到熟悉概念做橋 · 強調"本質相似但形式不同"。
    何時不用：兩者對立 / 對抗（→ versus）· 關係是因果 / 推導（→ equation）· 沒有合適熟悉概念（→ black-box / placeholder）。
    內容期待：陌生概念（中+英+副釋）· 熟悉概念（中+英+副釋）· 類比的成立維度（哪一點相似）。

[broll-abstract.black-box] 黑盒圖 · Black Box · INPUT → ? → OUTPUT
    用途：強調"中間過程不可知"——輸入 → "?"盒 → 輸出。
    何時用：講"內部不可解釋"（LLM 黑盒 / 神經網路）· 想表達"我們不需要知道內部" · 輸入輸出明確，過程模糊。
    何時不用：內部步驟是清晰的（→ broll-flows.complex）· 沒明確輸入 / 輸出（→ placeholder）· 想說明內部機制。
    內容期待：輸入是什麼 · 輸出是什麼 · 黑盒內的副釋（如"175B 引數 · 不可解釋"）。

[broll-abstract.equation] 概念等式 · Concept Equation · A + B = C
    用途：把概念組合寫成"教科書等式"——如"模型 + 資料 = 可靠回答"。
    何時用：強調"兩個要素組合產生結果" · 公式化表達核心論點 · 想要教科書 / 嚴謹氣質。
    何時不用：概念是 A vs B 對立（→ versus）· 是因果 / 流程（→ flow-chart）· 三項以上要素。
    內容期待：等式左側兩項（每項名詞 + 副釋）· 等式右側結果（名詞 + 副釋）· 哪一項是關鍵（accent）。

[broll-abstract.spectrum] 光譜 · Spectrum · ONE AXIS · TWO POLES
    用途：一根軸 · 兩端對立極 · 中間一個 marker 標當前位置。
    何時用：表達"X 在 A 和 B 之間偏哪邊" · 連續過渡的兩極 · 標"當前狀態"在光譜上的位置。
    何時不用：離散兩類（→ versus）· 不是連續過渡（→ analogy）· 多維度（→ matrix-2x2）。
    內容期待：左極概念 · 右極概念 · 當前 marker 在 0-1 區間的位置 · marker 的標籤（如"RAG · 0.68"）。

[broll-abstract.iceberg] 冰山 · Iceberg · VISIBLE / HIDDEN
    用途：水面以上"可見 10%"，水面以下"隱藏 90%"。
    何時用：比例懸殊的"看得見 / 看不見" · 強調"冰山一角" · LLM 顯性 UI vs 隱性權重。
    何時不用：比例接近 1:1（→ versus）· 不是顯性 / 隱性（→ stacked / donut）· 不需要"上下層級"（→ layered-stack）。
    內容期待：水面以上是什麼（"可見 10%"內容）· 水面以下是什麼（"隱藏 90%"內容）· 一句敘事主標。

[broll-abstract.versus] 對照 · Versus · A vs B · DELTA
    用途：兩個方案左右等寬對比 · 中間 "vs" · 每行對齊對照。
    何時用：兩個方案 / 概念逐項對比（預訓練 vs 微調）· 行行對齊看差異 · 想突出某一邊更好。
    何時不用：≥ 3 個物件（→ compare-table）· 不是對立 / 平行（→ analogy）· 維度只 1 個（→ spectrum）。
    內容期待：左側方案名 + 短描述 · 右側方案名 + 短描述 · 3-4 個對比維度（每維左值/右值）· 哪邊被推薦（accent）。

[broll-abstract.placeholder] 佔位框 · Placeholder · WHEN YOU LACK AN ASSET
    用途：缺素材時的兜底框——標註後續要補什麼素材。
    何時用：真的找不到合適元件 · 佔位以推進 spec · 標註未來要補的素材規格。
    何時不用：任何能用其他元件替代的場景（不要偷懶）· 有對應元件、只是素材還沒到的鏡頭（照常用那個元件，素材依賴寫待補；照片、實拍、錄影用 `media.*`）。
    內容期待：素材名（如"產品 demo 截圖"）· 素材規格（尺寸 / 時長 / 格式）· 誰負責補 / 何時補。


[B-roll · 流程圖]

[broll-flows.complex] B1 · 複雜流程 · Multi-step · EXTENDED LINEAR FLOW
    用途：7 個左右節點的線性流程，含 latency / 高亮關鍵 cluster。
    何時用：6-9 步線性 pipeline（RAG / CI-CD）· 想圈出"核心段" · 每步有耗時資料可標。
    何時不用：流程有分支（→ branching）· 節點 ≤ 4（→ flow-chart；剛好 5 步就補成 6 步或拆成兩鏡）· 不需 latency 資料（→ flow-chart）。
    內容期待：6-9 個節點名（中+英）· 每步 latency · 哪段是"核心 cluster" · 主路徑節點（被 accent）。

[broll-flows.branching] B2 · 分支流程 · Branching · IF / ELSE
    用途：單一決策點 + YES / NO 分支（如快取命中 → 返回 / 調模型）。
    何時用：單一決策點的 if/else · 快取策略 / 錯誤處理 / 准入判斷 · 強調"YES vs NO"。
    何時不用：多級決策（→ decision-tree）· 沒分支（→ complex / flow-chart）· 決策回到原節點（→ loop）。
    內容期待：決策點問題（如"快取命中？"）· YES 分支後續節點 · NO 分支後續節點 · 主路徑是哪條（accent）。

[broll-flows.decision-tree] B3 · 決策樹 · Decision Tree · MULTI-LEVEL JUDGMENT
    用途：多級決策（根 → 決策 → 葉），推薦路徑全程高亮。
    何時用："我選 A 還是 B 還是 C" · 工程選型決策（RAG / 微調 / 聯網 / 原生）· 引導觀眾跟著推理走。
    何時不用：單一決策（→ branching）· 層級 > 3（拆圖）· 不是判斷而是流程（→ complex）。
    內容期待：根問題 · 每層決策問題 + YES/NO · 終點葉節點（推薦結果）· 推薦路徑（被 accent 高亮）。

[broll-flows.state-machine] B4 · 狀態機 · State Machine · STATES WITH TRANSITIONS
    用途：圓形節點（狀態） + 箭頭（轉移事件） + 自迴圈。
    何時用：Agent 狀態（IDLE / THINKING / ACTING）· UI 狀態機（pending / loading / success）· 強調"可迴圈 / 可回退"。
    何時不用：線性步驟（→ complex / flow-chart）· 單向無迴圈（→ sequence）· 狀態 > 6。
    內容期待：各狀態名（建議 4 個，最多 6）· 狀態間轉移事件（INVOKE / RETRY）· 哪個是迴圈（self-loop）· 主路徑。

[broll-flows.sequence] B5 · 時序圖 · Sequence · API / INTERACTION TIMELINE
    用途：多個 actor 之間的時序呼叫——頂部 actor + 下垂 lifeline + 箭頭。
    何時用：多角色 API 呼叫順序（User → API → LLM → DB）· 同步 vs 非同步對比 · 強調"先後 / 時間順序"。
    何時不用：單一線性流程（→ complex）· 不強調時間順序（→ hub-spoke）· 角色 > 6。
    內容期待：3-5 個 actor · 呼叫順序每步（from → to + 操作名）· 哪些是同步 / 非同步 · 關鍵呼叫（accent）。

[broll-flows.swimlane] B6 · 泳道圖 · Swimlane · MULTI-ROLE PROCESS
    用途：橫向泳道，節點位置編碼"哪條道 = 誰來做"。
    何時用：多角色協作（human-in-the-loop）· 強調"責任移交 handoff" · AutoML / 標註 / 複核工作流。
    何時不用：單角色（→ complex / flow-chart）· 不強調"誰做"（→ sequence）· 角色 > 4。
    內容期待：3-4 條 lane（角色名）· 每個步驟 + 在哪條 lane · 哪些步驟是"跨 lane 移交"（被高亮）。

[broll-flows.fork-join] B7 · 並行 / 匯合 · Fork-Join · PARALLEL EXECUTION
    用途：主控 → fork → 並行 worker → join → merge 結果。
    何時用：並行呼叫多個 agent / API（map-reduce）· 強調"併發度"和"等所有完成" · 多源同時檢索後合併。
    何時不用：序列流程（→ complex）· 沒匯合（→ branching）· worker 間有順序依賴（→ sequence）。
    內容期待：主控節點名（如"Coordinator"）· 併發 worker 數（推薦 3 個）· 每個 worker 做什麼 · merge 結果。

[broll-flows.loop] B8 · 迴圈流程 · Loop · ITERATIVE OPTIMIZATION
    用途：4 節點環形排列 + 閉環 + 中心寫退出條件（如 RLHF 4-step）。
    何時用：迭代最佳化（訓練 → 推理 → 評估 → 再訓練）· 強調"形成閉環" · 直到指標收斂才退出。
    何時不用：線性流程（→ complex）· 單節點自迴圈（→ state-machine）· 節點 ≠ 4。
    內容期待：4 個節點名（必須 4 個）· 退出條件（一句話）· 哪個節點是關鍵（被 accent）。


[B-roll · 結構圖 I]

[broll-structure.flow-chart] 流程圖 · Flow Chart · LINEAR PROCESS
    用途：4 步線性流程，自動推進高亮當前步驟。
    何時用：簡單 4 步流程 · 讓鏡頭自己走完一遍 · 強調"過去 / 當前 / 未來"三態。
    何時不用：步驟 ≠ 4 或有分支（→ broll-flows.*）· 步驟間有 latency（→ complex）· 靜態展示（→ complex 精簡版）。
    內容期待：4 個步驟名（中+英）· 每步一句話描述（可選）· 推進節奏（預設自動 / 配合口播）。

[broll-structure.pyramid] 金字塔 · Pyramid · HIERARCHY
    用途：3 層金字塔（如戰略 / 方法 / 執行），頂層強調。
    何時用：層級金字塔（戰略 / 方法 / 執行）· 強調"少而決定性 vs 大量重複" · Maslow 類層級。
    何時不用：層數 > 3 · 等量層級（→ layered-stack）· 不是層級而是流程（→ flow）。
    內容期待：3 層各自名字（中+英）· 每層簡短描述 · 哪層是 accent（預設頂層）。

[broll-structure.funnel] 漏斗 · Funnel · CONVERSION
    用途：4 階段轉化漏斗，最終留存被強調。
    何時用：使用者轉化漏斗（AWARE → TRY → COMMIT → EVANGELIZE）· 招聘 / 銷售 / 留存遞減 · 強調"最後剩下的"。
    何時不用：階段數 ≠ 4 · 多對多流量分佈（→ sankey）· 階段沒有遞減性質（→ layered-stack / flow-chart）。
    內容期待：4 階段名字（中+英）· 每階段數值（人數 / 比例）· 主標 + 資料來源。

[broll-structure.concentric] 同心圓 · Concentric · NESTED SCOPE
    用途：巢狀同心圓（業務 → 產品 → 體驗 → 核心），強調最裡圈。
    何時用：範圍巢狀（business 包含 product 包含 experience）· "由外向內"的核心論點 · 關注點收斂模型。
    何時不用：不是巢狀（→ hub-spoke / node-graph）· 重疊相交（→ venn）· 圈數 > 4。
    內容期待：4 層名字（從外到內）· 每層簡短描述 · 最內圈的"核心"是什麼。

[broll-structure.node-graph] 節點圖 · Node Graph · ROUTING / WORKFLOW
    用途：節點 + 邊的圖結構（如 input → router → tool A/B → output）。
    何時用：Agent 路由 / 工具呼叫圖 · 想強調"中心 router 是關鍵" · 節點數 4-6 個，結構簡單。
    何時不用：節點 > 8（→ hub-spoke / 拆圖）· 強調時間順序（→ sequence）· 節點是層級（→ tree）。
    內容期待：4-6 個節點名（中+英）· 節點間連線關係 · 哪個節點是關鍵（如 router，被 accent）。

[broll-structure.spectrum] 譜系圖 · Spectrum · OPPOSITE AXIS
    用途：水平軸 + 兩極標籤 + 當前位置點（簡化版，對比 broll-abstract.spectrum）。
    何時用：演進位置（規則驅動 → 智慧體驅動）· 想標"我們當前在哪裡" · 單一維度對立兩極。
    何時不用：二維定位（→ matrix-2x2）· 多極（→ mind-map）· 需要數值精度（→ broll-abstract.spectrum）。
    內容期待：左極概念 · 右極概念 · 當前位置點的標籤（如"我們在這裡"）。


[B-roll · 結構圖 II]

[broll-structures2.tree] C6 · 樹 · Tree / Taxonomy · HIERARCHICAL CLASSIFICATION
    用途：三層分類樹（如 LLM → Encoder/Decoder/MoE → GPT-4/Claude/LLaMA）。
    何時用：分類學 / taxonomy · 組織架構圖 · 強調"父子 / 包含"層級。
    何時不用：節點有多父（→ node-graph）· 強調"中心-外圍"（→ hub-spoke）· 強調"重疊"（→ venn）。
    內容期待：根節點名 · 第二層各分類（2-4 個）· 每分類下例項（2-3 個）· 哪條分支被強調（accent）。

[broll-structures2.mind-map] C7 · 思維導圖 · Mind Map · RADIAL DECOMPOSITION
    用途：中心主題 + 6 個一級分支 + 各自 2-3 個二級子項。
    何時用：系統拆解（ML = 資料 / 訓練 / 評估 / 部署 / 反饋 / 安全）· 知識圖譜 · "主題向外輻射"。
    何時不用：嚴格層級（→ tree）· 單鏈 / 線性分解（→ flow-chart）· 分支 > 8。
    內容期待：中心主題名 · 6 個一級分支名 · 每個一級分支下 2-3 個二級子項 · 哪個一級分支是 hot（accent）。

[broll-structures2.matrix-2x2] C8 · 2x2 矩陣 · Matrix · POSITIONING / QUADRANTS
    用途：二維定位象限——每個物件一個點放在合適象限。
    何時用：商業 / 產品 / 模型定位 · 強調"理想象限是哪個" · 多物件在二維上相對位置。
    何時不用：一維（→ spectrum）· 維度 > 2（拆多張 / → mind-map）· 想要精確資料（→ scatter）。
    內容期待：x / y 軸各代表什麼 · 四象限各自標籤 · 5-10 個物件 + 各自所在象限 · 哪個是"理想 / 主角"。

[broll-structures2.venn] C9 · Venn 圖 · INTERSECTION / UNION
    用途：三圓相交 · 中心交集標"靈魂名詞"（如 AI 工程師 = 軟體 ∩ ML ∩ 產品）。
    何時用：揭示"X 是 A、B、C 的交集" · 跨學科 / 跨能力領域定義 · 解釋新角色的複合性。
    何時不用：集合數 > 3 · 集合不相交（→ layered-stack / card-grid）· 強調"包含"而非"重疊"（→ concentric）。
    內容期待：3 個集合名字（中+英）· 中心交集"是什麼"（靈魂名詞）· 哪個集合是主圈（accent）。

[broll-structures2.layered-stack] C10 · 分層堆疊 · Layered Stack · ARCHITECTURE LAYERS
    用途：7 層架構堆疊（L1 硬體 → L7 UI），可指定某 2-3 層為 focus。
    何時用：系統架構 7 層 / OSI / AI 應用棧 · 強調"今天討論的是第 X 層" · 想用"層"這個詞。
    何時不用：不是嚴格分層（→ concentric / hub-spoke）· 層間互動水平（→ swimlane）· 層 ≤ 3（→ pyramid）。
    內容期待：7 層各自名字（編號 + 中+英）· 每層一句話備註 · 哪 1-2 層是 focus（被高亮）。

[broll-structures2.hub-spoke] C11 · Hub & Spoke · CENTRALIZED SYSTEM
    用途：中心 hub + 6 個方向輻射 spoke（如 AI Agent + 工具整合）。
    何時用：中央控制 + 多外圍工具的"樞紐" · 強調 Agent 排程多工具 · "X 是所有 Y 的中心"。
    何時不用：節點是平等的（→ node-graph）· 多對多（→ sankey / mind-map）· 強調"層級"（→ tree）。
    內容期待：中心 hub 名字（如 AI Agent）· 6 個 spoke 名字（GitHub / Slack / Notion）· 哪些 spoke 是重點（accent）。

[broll-structures2.grid-map] C12 · 網格地圖 · Grid Map · CLUSTER TOPOLOGY
    用途：大規模節點網格 · 顏色對映狀態（active / idle / error）。
    何時用：GPU 叢集 / 服務節點拓撲 · 實時狀態監控類視覺 · 強調"規模感"（幾十節點一眼看完）。
    何時不用：節點 < 30（→ node-graph）· 節點有關係連線（→ node-graph）· 狀態 > 3 類。
    內容期待：總節點數（推薦 72=12×6）· 狀態分類（active / idle / error）· 每類數量 · 主標 + 一句敘事。


[B-roll · 思考與組織]

[broll-thinking.compare-table] D1 · 對比表 · Comparison Table · A VS B VS C
    用途：多物件 × 多維度對比表（如 Claude / GPT-4 / Gemini × 6 維）。
    何時用：3 個物件多維度對比 · 每行有"最優"項可標 · 表格式 spec 表達。
    何時不用：僅 2 個物件（→ versus）· 維度 > 8（拆表）· 想要敘事感（→ versus）。
    內容期待：3 個物件名 · 4-6 個對比維度 · 每行各物件的值 · 每行贏家是誰（一致項可不標）。

[broll-thinking.swot] D2 · SWOT 四宮格 · STRATEGIC ANALYSIS
    用途：2×2 網格 SWOT 分析（優勢 / 劣勢 / 機會 / 威脅）。
    何時用：戰略 / 產品 / 模型的 SWOT · 強調"正負兩面" · 專案 / 業務覆盤。
    何時不用：不是 SWOT 框架（→ compare-table）· 單一維度（→ card-grid）· 項目數 > 12。
    內容期待：S / W / O / T 各 3-4 條 · 分析物件是什麼（如"自家產品 vs 市場"）。

[broll-thinking.fishbone] D3 · 魚骨圖 · Fishbone · ROOT CAUSE ANALYSIS
    用途：水平主幹（=問題）+ 6 類成因斜插（人/方法/工具/環境/資料/反饋）。
    何時用：故障覆盤 / 根因分析 · 6 大類原因視覺化（5M+1E）· 強調"主因 vs 次因"。
    何時不用：單一因果鏈（→ flow-chart）· 不是因果而是分類（→ tree）· 類別 ≠ 6。
    內容期待：問題陳述（魚頭）· 6 大類原因（標籤 + 每類 1-3 個子因素）· 哪 1-2 類是主因（被 accent）。

[broll-thinking.timeline-row] D4 · 時間線 · Timeline · HISTORICAL EVOLUTION
    用途：水平時間軸 + 6 個事件 · 上下交錯卡片。
    何時用：行業演化（Transformer → GPT-3 → ChatGPT）· 公司里程碑 · 6-8 個關鍵年份事件。
    何時不用：專案周計劃（→ gantt）· 不是時間而是步驟（→ flow-chart）· 事件 > 10。
    內容期待：6-8 個事件（日期 + 標題 + 一句說明）· 哪 2-3 個是關鍵（被 accent）· 時間範圍（如 2017-2025）。

[broll-thinking.gantt] D5 · 甘特圖 · Gantt · PROJECT TIMELINE
    用途：專案時間表——左列任務 + 右側周柱。
    何時用：專案計劃（roadmap / sprint）· 強調任務並行 / 依賴 · 標關鍵里程碑。
    何時不用：歷史事件（→ timeline-row）· 單一任務（→ flow-chart）· 任務 > 12 行（拆表）。
    內容期待：時間範圍（如 W1-W10）· 6-12 個任務名 + 起止周 · 哪些是關鍵里程碑（accent）。

[broll-thinking.kanban] D6 · Kanban 看板 · STATUS COLUMNS
    用途：4 列任務看板（待辦 / 進行中 / 複審 / 完成）。
    何時用：團隊 sprint 狀態 · 工作流視覺化 · 強調"哪些在做 / 哪些卡住"。
    何時不用：專案時間維度（→ gantt）· 單一任務列表（→ card-grid）· 列數 ≠ 4。
    內容期待：4 列名（預設 BACKLOG / IN PROGRESS / REVIEW / DONE）· 每列卡片數 + 任務名 · 哪列是當前焦點。

[broll-thinking.card-grid] D7 · 卡片網格 · Card Grid · CONCEPT GALLERY
    用途：4×2 = 8 張概念卡片網格（如 8 種 prompting 技術）。
    何時用：同類概念集合（"8 種 prompting 技術"）· 想推薦 1-2 個 · 8 個左右對等項目。
    何時不用：概念有層級 / 順序（→ tree / flow-chart）· 項數 < 4 或 > 12 · 項目維度不一致。
    內容期待：8 個概念名（中+英+編號）· 每個副標（一句話）· 哪 1-2 個是推薦項（被 accent）。


[B-roll · UI Mock]

[broll-ui.terminal] 終端 · Terminal · CLI MOCK
    用途：模擬 CLI 終端視窗——命令字 + 打字機游標 + 後設資料輸出。
    何時用：演示 CLI 工具（claude run / git / curl）· 強調"程式碼 / 工程"質感 · 配合 CLI 教學。
    何時不用：演示 web UI（→ browser）· 演示 API 呼叫（→ api-call）· 僅演示程式碼片段（→ code-editor）。
    內容期待：終端標題（如 "~/projects/rag-demo · zsh"）· 命令字（真實可信）· 輸出主響應 + 尾部後設資料（tokens / 延遲 / 成本）· 是否帶打字機動畫。

[broll-ui.chat-thread] 對話流 · Chat Thread · LLM CONVERSATION
    用途：模擬 LLM 對話——user 氣泡 / AI 氣泡左右對話。
    何時用：演示 prompt → response · LLM 對話教學 · 凸顯"對話感"。
    何時不用：演示 API（→ api-call）· 演示 CLI（→ terminal）· 多人協作（→ sequence）。
    內容期待：使用者提問內容 · AI 回答內容 · 是否有追問 / 多回合（推薦 2-3 回合）· 是否帶等待游標（流式響應）。

[broll-ui.browser] 瀏覽器 · Browser · URL + VIEWPORT
    用途：模擬瀏覽器視窗——tabs + URL + viewport 內容。
    何時用：演示 Web 產品（claude.ai 等）· URL + 頁面內容同時強調 · 多 tab 場景。
    何時不用：桌面應用（→ terminal / code-editor）· 沒有 URL（→ placeholder）· 僅強調輸入框（→ api-call）。
    內容期待：當前 URL（不含 https://）· 3 個 tab 標題（選中哪個）· viewport 內的主標 + CTA 文案 · 是否帶 LIVE 標籤。

[broll-ui.code-editor] 程式碼編輯器 · Code Editor · SYNTAX HIGHLIGHTED
    用途：程式碼編輯器——可選檔案樹 + 行號 + 高亮當前行。
    何時用：演示程式碼片段（Python / JS / SQL）· 教學 API 怎麼調 · 想 highlight 某一行做講解。
    何時不用：命令列操作（→ terminal）· 演示請求響應（→ api-call）· 不是真實程式碼（→ placeholder）。
    內容期待：檔名 + 語言（如 rag.py · Python 3.12）· 6 行以內真實可執行程式碼 · 哪一行高亮 · 是否需側邊欄檔案樹。

[broll-ui.api-call] API 呼叫 · Request / Response · REST · JSON
    用途：左右雙面板模擬 REST API——請求 + 延遲 + 響應。
    何時用：演示 API 呼叫結構 · 強調 latency 數字（教學可信感）· JSON 欄位對映。
    何時不用：演示前端介面（→ browser）· 演示完整程式碼（→ code-editor）· 不是 REST 而是 SDK（→ code-editor）。
    內容期待：請求方法 + 路徑（如 POST /v1/messages）· 請求 body（真實 JSON）· 響應狀態碼 + body · latency（真實毫秒）· 哪個響應欄位是重點。

[broll-ui.dashboard] 儀表盤 · Dashboard · LIVE METRICS
    用途：模擬實時監控儀表盤——多 KPI 卡 + 長 sparkline 卡。
    何時用：實時監控 / 效能儀表盤 · 同時展示多 KPI + 趨勢 · 演示運維 / SRE 場景。
    何時不用：單一 KPI（→ gauge）· 詳細資料圖（→ broll-charts.*）· 靜態報告（→ sparkline）。
    內容期待：3 張 KPI 卡（標籤 + 主數字 + 單位）· 哪張是 hot（accent）· 底部 sparkline 資料（24h 時序）· 是否帶 LIVE 標籤。


[圖示與插畫]

[icons.lucide-set] I-2 · 常用圖示庫 · 48 個 · CURATED SET
    用途：從 Lucide 1500+ 圖示中精選 48 個，可在 spec 裡用 ID 引用。
    何時用：UI 資訊層 / 註腳 / 節點標識 / 列表字首 · 卡片標題裝飾 · 輸入框字首（search / mail）。
    何時不用：大於 48px 的裝飾圖示（→ 插畫）· 手繪風格的圖示 · 同屏混用多個 icon set。
    內容期待：圖示 ID（如 `zap` / `database` / `bot`）· 使用場景（節點 / 標籤 / 標題）· 不夠用時可從 lucide.dev 現搜（直接 name 傳入）。
    可用圖示（48 個，按組）：
        - 人/溝通: user · users · message-circle · mic · mail · phone · hand · user-cog
        - 資料/系統: database · cloud · cpu · hard-drive · network · git-branch · workflow · layers
        - AI/工具: bot · brain · wand-sparkles · zap · terminal · code · function-square · plug
        - 文件/內容: file-text · book-open · notebook-pen · bookmark · quote · list-checks · tag · folder-open
        - 行動/狀態: rocket · target · compass · search · check-circle-2 · triangle-alert · x-circle · help-circle
        - 度量/時間: line-chart · bar-chart-3 · pie-chart · timer · calendar · gauge · trending-up · shield-check

[icons.stroke-weights] I-1 · 描邊粗細 · 4 檔 · STROKE WEIGHTS
    用途：Lucide 圖示支援 4 檔描邊粗細，約定使用場景。
    何時用：一般不指定（預設走中檔）· 僅當需要"特別細 / 特別重錘"時指定。
    何時不用：同屏混用 3 檔以上 · 預設讓渲染端（hyperframes）處理 · 直接錨定語義。
    內容期待：通常無需指定 · 如有需要：標註"該鏡需要重錘圖示"或"需要極細圖示"。

[illustrations.scene-thinking] 01 · 深度思考 · DEEP THINKING · SEATED + LIGHTBULB
    用途：坐姿人物手托腮 + 思考氣泡 + 燈泡裝飾，做"靈感 / 思考"封面。
    何時用："靈感 / 思考"主題章節封面 · 介紹方法論 / 思想類內容。
    何時不用：團隊 / 協作主題（→ scene-co-create）· 非章節封面鏡頭（插畫限封面用）。
    內容期待：章節標題（中+英）· 是否需章節編號 / 副標 · 章節核心論點（一句話）。

[illustrations.scene-co-create] 02 · 協作共創 · CO-CREATE · TWO PEEPS + SCREEN
    用途：兩人共看螢幕 + 一人指屏一人抱臂，做"團隊 / 協作"封面。
    何時用："團隊 / 協作"主題章節封面 · 強調"共同創造 / 共看"。
    何時不用：單人主題（→ scene-thinking / scene-prompt）· 非章節封面鏡頭。
    內容期待：章節標題（中+英）· 章節核心論點。

[illustrations.scene-prompt] 03 · 提示工程 · PROMPT CRAFT · STANDING + TERMINAL
    用途：站立人物 + 指向終端視窗 + 漂浮符號，做"提示工程"封面。
    何時用："提示工程 / 編寫命令"章節 · 強調"人在主動構造"。
    何時不用：RAG / 檢索主題（→ scene-retrieval）· 非章節封面鏡頭。
    內容期待：章節標題（中+英）· 章節核心論點。

[illustrations.scene-retrieval] 04 · 知識檢索 · RETRIEVAL · RAG · MAGNIFIER + FILE CABINET
    用途：站立人物拿放大鏡 + 檔案櫃（中抽屜拉出），做"RAG / 檢索"封面。
    何時用："RAG / 檢索"章節封面 · 強調"查檔案 / 翻資料"。
    何時不用：資料分析主題（→ scene-analytics）· 非章節封面鏡頭。
    內容期待：章節標題（中+英）· 章節核心論點。

[illustrations.scene-analytics] 05 · 驗證分析 · ANALYTICS · WHITEBOARD + UPWARD CURVE
    用途：站立人物 + 白板上揚曲線 + 柱狀，做"資料分析 / 覆盤"封面。
    何時用："資料分析 / 覆盤"章節封面 · 強調"看曲線 / 上升趨勢"。
    何時不用：上線 / 釋出主題（→ scene-launch）· 非章節封面鏡頭。
    內容期待：章節標題（中+英）· 章節核心論點。

[illustrations.scene-launch] 06 · 上線釋出 · LAUNCH · WAVE + ROCKET TRAIL
    用途：揮手人物 + 火箭沿弧形虛線飛向右上，做"釋出 / 上線"封面。
    何時用："釋出 / 上線"章節封面（影片結尾常用）· 強調"成功 / 出發"。
    何時不用：思考主題（→ scene-thinking）· 非章節封面鏡頭。
    內容期待：章節標題（中+英）· 章節核心論點（多用於影片收尾）。

[illustrations.scene-library] I-3 · 場景插畫庫 · 6 SCENES · OPEN PEEPS STYLE
    用途：6 張場景插畫的統一規範——做章節封面用。
    何時用：章節封面（一章一張）· 需要手繪人物 + 主道具的鏡頭。
    何時不用：非章節封面（插畫限封面用）· 一屏多張插畫（每屏最多 1 張）。
    內容期待：從 6 張中選一張（scene-thinking / scene-co-create / scene-prompt / scene-retrieval / scene-analytics / scene-launch）· 主題不匹配時直接用 broll-hero.big-type 兜底。


[實拍與照片 · Media]

    這一組的主角是真的畫面：使用者自己的照片、影片、螢幕錄影，或別人拍的第三方畫面。11 個元件共用四條規則：
    - 素材寫在「素材依賴」：已有的寫相對路徑；還沒拿到的寫 § 5 待搜尋的哪一條，或 `[待補充素材]` 加退化方案。
      元件欄只放元件 ID。
    - 原比例、原取景：預設整張放進畫面，比例和畫面不合的地方用底色或同一素材放大模糊的底層補。
      裁切、改比例、推近到切掉人或物，只在使用者明確要求時才做，並在「畫面描述」同一句寫明誰要求的
      （「使用者要求裁成 9:16」「依王老師要求推近到臉」）；沒寫的檢查程式會擋
      （和 `video-creation-automation`〈Guardrails〉、`video-processing-automation` 不擅自裁切的規則同一條）。
      使用者對某一類素材給過常設同意（例如自己錄的口播素材，預設同意裁切推近與移位）時不必每支片重問，
      在同一句引用並寫清楚是誰的同意：「依使用者常設同意：裁切推近到胸上」（用冒號，不用逗號隔開；
      只寫「常設同意」沒寫是誰的，檢查程式會擋）。常設同意只涵蓋它講到的素材與動作，
      去背、別人的臉、未成年人、不是使用者自己拍的素材，照樣要問。
    - 權利：畫面裡有可辨識的人，要寫本人是否同意；不是使用者自己拍的素材，要寫來源與授權，
      需要在畫面上署名的接 `media.archival-footage`。授權不明的素材不用。
    - 一鏡一個 media 主體（兩個以上檢查程式會擋）；兩個素材要同屏就用 `pip`、`before-after` 或 `photo-grid`，
      否則拆鏡。疊字幕、關鍵詞、大字用 `+` 接其他元件。`media.archival-footage` 例外，
      可以和另一個 media 元件並用，專管出處。

[media.footage-clip] 實拍片段 · Footage Clip · FULL-FRAME LIVE ACTION
    用途：讓一段真實拍攝的影片佔滿這一鏡，觀眾看的就是畫面本身。
    何時用：產品、現場、事件原片當主畫面 · 一鏡播 1 段（快剪最多 4 段）真實影片 · 上面最多壓字幕或一兩個關鍵詞。
    何時不用：要指出畫面裡的位置或讀數（→ footage-callout）· 要停在某一格講（→ freeze-frame）· 只有照片（→ photo-still / photo-sequence）· 講者要縮到角落（→ pip）。
    內容期待：素材路徑或待搜那一條 · 入點–出點（原片幾秒到幾秒；快剪多段就逐段寫，用整段寫「整段」）· 速度（原速 / 慢動作倍率 / 從哪裡變速到哪裡）· 原音：保留、靜音，或壓低到多少、哪段時間壓低 · 取景（原比例整張放入，或使用者要求的裁切）· 入鏡人物是否同意。

[media.photo-still] 照片推移 · Still Photo · KEN BURNS PUSH / PAN
    用途：一張照片撐起一鏡，靠緩慢推近或橫移讓靜態畫面有時間感（Ken Burns），也可以完全不動。
    何時用：紀念、旅行、店家、人物介紹 · 單張照片要停 2 秒以上 · 要讓觀眾看清照片裡的細節。
    何時不用：同一鏡要換 3 張以上（→ photo-sequence）· 要幾張同時並列（→ photo-grid）· 是影片停住的那一格（→ freeze-frame）。
    內容期待：照片路徑（最後算圖用原始高畫質檔，縮圖只拿來挑）· 起點和終點各框到哪裡（從全景推到哪個人或物）· 推移方向與幅度（輕推 / 橫移 / 不動）· 臉與頭頂要留的空間（推近過程也不能切到）· 疊字的位置（不蓋臉）。

[media.photo-sequence] 照片連播 · Photo Sequence · RAPID STILLS
    用途：一鏡之內接連換好幾張照片，用節奏帶過一段歲月或一組同類畫面。
    何時用：歷程、年度回顧、作品集 · 3 張以上、每張停不到 2 秒 · 想跟著音樂拍點換張。
    何時不用：每張都要讀細節或各配一句話（拆成幾鏡 photo-still）· 要同時並列比較（→ photo-grid）· 不到 3 張。
    內容期待：照片清單與順序（路徑）· 每張停幾秒，或跟著第幾拍換 · 換張方式（硬切 / 疊化）· 照片比例不一時怎麼放（原比例加底色，或同一張放大模糊墊底）· 每張的小標（年份、地點）要不要。

[media.photo-grid] 照片拼貼 · Photo Grid · COLLAGE
    用途：幾張照片同時排在畫面上，讓人一眼看出「一群人」「很多件作品」。
    何時用：團隊、活動花絮、同主題多張 · 2–9 張 · 要表達數量或多樣。
    何時不用：要看清某一張（→ photo-still）· 要照順序看（→ photo-sequence）· 兩張是同一物的前後對照（→ before-after）· 超過 9 張（拆鏡）。
    內容期待：照片清單（路徑）· 排法（幾欄幾列、哪張放大當主角）· 出現順序（一起出現 / 一張張進）· 格子比例和照片不合時的處理（預設整張放進格子、留邊；要填滿格子就是裁切，寫明使用者要求）· 每格要不要說明字。

[media.before-after] 前後對照 · Before / After · REAL COMPARISON
    用途：把同一個對象改變前和改變後的真實照片或影片放在一起，讓差別自己說話。
    何時用：改造、修復、裝潢、成效對比 · 兩個角度相近、對得齊的真實畫面 · 想讓觀眾自己看出不同。
    何時不用：比的是兩個概念（→ broll-abstract.versus）· 比的是數字（→ broll-charts.*）· 兩張角度差太多對不齊（改成兩鏡各用 photo-still）。
    內容期待：前、後兩個素材（路徑；影片寫入出點）· 對照方式（左右並排 / 上下 / 拉桿掃過 / 先後切換）· 以哪個物件對齊兩張 · 標籤字（如「改造前」「三個月後」）· 兩張比例不同時怎麼處理（不各自裁成一樣，除非使用者同意）。

[media.pip] 子母畫面 · Picture-in-Picture · SPEAKER + SOURCE
    用途：大畫面放螢幕、實拍或投影片，講者的臉放在角落的小框，兩邊同時看得到。
    何時用：講者邊講邊操作、邊看畫面 · 主畫面資訊多，講者只需要在場感 · 教學、評論、反應影片。
    何時不用：講者才是主角（→ footage-clip 或 speaker-cutout）· 沒有講者畫面 · 小框會擋住主畫面的重點（換角落，或改 speaker-cutout）。
    內容期待：主畫面與講者兩份素材（路徑、各自入出點、兩段怎麼對時）· 小框在哪一角、多大 · 框的形狀（直角 / 圓角 / 圓形）· 聲音用哪一段（通常是講者）· 講者畫面照原比例做框（不把直式硬塞進橫框）· 中途要不要切成講者全畫面。

[media.speaker-cutout] 去背講者 · Speaker Cutout · BACKGROUND REMOVED
    用途：把講者從原本的背景裡去背，放到新的背景、圖卡或畫面前面。
    何時用：講者要站在圖表、產品或場景前講 · 原本拍攝的背景太亂或不搭 · 想做字在人後面的效果。
    何時不用：原背景就能用（→ footage-clip）· 只要角落小框（→ pip）· 卡通或插畫角色（人像去背會出錯，渲染端改用其他做法）· 背景是同一個人的另一段畫面（會變成兩個人）。
    內容期待：講者素材（路徑、入出點、本人是否同意去背後使用）· 新背景是什麼（圖片、影片，或哪個 broll 元件）· 講者在畫面的位置與大小 · 字要不要放在人後面 · 講者的聲音照原片保留。

[media.screen-recording] 螢幕錄影 · Screen Recording · ZOOM & FOCUS
    用途：播放真實的操作錄影，在關鍵時刻放大到正在操作的那一塊，讓小字和按鈕看得清楚。
    何時用：軟體教學、產品實際操作、網站示範 · 錄影裡有非看清不可的按鈕或文字 · 要跟著游標走。
    何時不用：沒有錄影、只是示意（→ broll-ui.*）· 只需要一張截圖（→ photo-still）· 整鏡都停在放大狀態、不回全畫面（那等於裁切，要使用者同意）。
    內容期待：錄影檔（路徑、入出點、錄製解析度）· 放大清單（第幾秒放大到哪一塊、停多久、何時回全畫面）· 游標或點擊要不要強調 · 要遮住的個資、帳號或密碼區域 · 等待載入的段落要加速還是剪掉。

[media.footage-callout] 實拍標註 · Footage Callout · CIRCLE / ARROW / LABEL
    用途：在真實畫面上，於指定的時間點圈出、箭頭指向或拉引線標出某個物件或數值，邊播邊講解。
    何時用：要指出畫面裡的某個零件、某個人、某個讀數 · 解說型紀錄片、拆解、比賽重播 · 標註會跟著畫面變化（讀數往下跳）。
    何時不用：只是壓關鍵字、不指向任何位置（→ aroll.keyword-sticker）· 要停住畫面慢慢講（→ freeze-frame）· 同屏要 4 個以上標註（拆鏡）。
    內容期待：底下的素材（同 footage-clip：路徑、入出點、速度、原音）· 每個標註的出現時間（本鏡第幾秒）、形狀（圈 / 箭頭 / 引線標籤 / 讀數）、指向畫面裡的哪個東西（用物件描述，不寫座標）、文字、停多久 · 物件在動時標註要不要跟著走。

[media.freeze-frame] 定格標註 · Freeze Frame · HOLD & ANNOTATE
    用途：影片播到某一格時停住，在靜止的畫面上標註或講解，之後再看要不要接著播。
    何時用：關鍵瞬間要講清楚（觸地那一刻、出手那一格）· 運動、實驗、操作失誤的分析 · 想做出「暫停一下」的節奏。
    何時不用：素材本來就是照片（→ photo-still）· 邊播邊標就夠，不必停（→ footage-callout）· 停住之後沒有新東西可看（定格超過約 4 秒要有新的標註進來）。
    內容期待：素材路徑 · 定格在原片哪一格（秒數，精確到 0.1s）· 定格前從哪裡開始播（入點）、停多久、之後接不接著播 · 停住那一下的提示（閃一下、一個聲音）· 定格上的標註（寫法同 footage-callout）。

[media.archival-footage] 第三方畫面 · Archival Footage · SOURCE CREDIT
    用途：用不是自己拍的畫面（官方發布、新聞、歷史資料、圖庫），並在畫面上交代出處。
    何時用：官方發射或發表會、新聞事件、歷史影像、館藏、圖庫素材 · 觀眾需要知道畫面從哪來 · 授權條件要求署名。
    何時不用：使用者自己拍的（→ footage-clip / photo-still，不必掛出處）· 授權不明或確認不了（不用；改成自己做的畫面，或用 placeholder 並在 § 9 登記）· 只拿來參考、不會出現在片裡。
    內容期待：來源（機構或作者、原始頁面網址）· 授權（公共領域 / CC0 / 要署名的 CC / 官方允許 / 已取得同意）· 畫面上的出處文字（如「畫面：NASA」）、放哪、停多久 · 入出點與取景（同 footage-clip；不為了去掉浮水印或標誌而裁切）· 可單獨用，也可以接在另一個 media 元件後面（如 `media.footage-callout + media.archival-footage`）。


[元件選型決策樹]

```
要展示什麼？
├── 數字 / 趨勢 / 佔比                → broll-charts.*（12 個）
├── 步驟 / 決策 / 狀態 / 協同         → broll-flows.*（8 個）
├── 層級 / 分類 / 拓撲                → broll-structure.* (6) + broll-structures2.* (7)
├── 對比 / 分析 / 時間線              → broll-thinking.*（7 個）
├── 軟體介面 / 終端 / 對話            → broll-ui.*（6 個）
├── 抽象概念（沒有具象圖示）          → broll-abstract.*（7 個）
├── 重錘強調 / 大字 / 引用 / 反白閃屏 → broll-hero.*（4 個）
├── 出鏡疊加（字幕 / 貼紙 / 概念卡）  → aroll.*（3 個）
├── 章節封面（手繪人物 + 道具）       → illustrations.*（7 個）
├── UI 小圖示                         → icons.*（2 個）
├── 照片 / 實拍 / 螢幕錄影 / 講者畫面 → media.*（11 個）
└── 沒有對應元件的畫面                → broll-abstract.placeholder
```

合計 80 個元件 · 12 個 namespace。
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_COMPONENTS_CATALOG_MD_9A4A7FFB62

# video-spec-builder/references/dialogue-style.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/references/dialogue-style.md")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/references/dialogue-style.md" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_DIALOGUE_STYLE_MD_8C61A3ADCE'
---
name: dialogue-style
description: 對話風格的具體範本和參考詞典。當你需要追問使用者、引導使用者做選擇、給方案對比時,翻這個文件找具體的"導演式"話術範本。
---

# 對話風格

[定位]
    SKILL.md 給的是說話**紀律**(語態 / 原則 / 不暴露 Phase)。
    本文件給具體**範本**——典型表達對照、方案引導框架、追問轉換原則、影視參考詞典。

    什麼時候翻這裡:
    - 不知道怎麼把抽象問題問得有畫面感 → 看 [典型表達對照]
    - 使用者卡殼沒主意 → 看 [方案引導範本]
    - 想找一個比喻 / 形容詞 → 看 [影視參考詞典]
    - 使用者答了模糊詞("高階"/"炫酷")想反擊 → 看 [必殺技 · 使用者答模糊詞時]

---

## [典型表達對照]

九組對照,每組 `❌ 程式設計師式 vs ✅ 導演式`。規律:**給畫面感 + 給後果 + 給參考**。

### 談鏡頭時長

❌ "這鏡頭打算放多少秒?1 秒和 4 秒是兩個完全不同的語言。"

✅ "1 秒和 4 秒,觀眾的感受完全不一樣——
   1 秒像一記拍肩,轉身就走;
   4 秒像有人盯著你看,讓人不自覺屏住呼吸。
   這一鏡你想讓人怎麼感覺?"

### 談"炫酷"動效

❌ "想要'動效炫酷',對應是 shader 轉場還是音訊反應視覺化?要哪個?"

✅ "'炫酷'有幾種很不一樣的味道——
   一種是液態融化的轉場,畫面像水墨化開,神秘感拉滿;
   一種是畫面跟著鼓點跳,像 DJ 打碟,又跳又燃;
   一種是粒子炸開,像煙花'啪'地一下散開。
   你腦裡哪個畫面更對?"

### 談平臺

❌ "你這影片要在抖音播還是 YouTube 播?時長和比例完全不一樣。"

✅ "抖音和 YouTube 完全是兩個世界——
   抖音觀眾站在地鐵裡,3 秒抓不住就划走;
   YouTube 觀眾坐著泡咖啡,願意聽你講 5 分鐘。
   你想拍給哪種人看?"

### 談 3D / 2.5D

❌ "這鏡頭你想要 3D 模型還是 2.5D 卡片飛?前者要 Three.js 資產,後者用 GSAP 就行,工作量差 10 倍。"

✅ "你想要 Apple 釋出會那種產品 360° 真實旋轉的沉浸感?
   還是 Stripe 文件那種卡片輕飄飄飛過的輕盈感?
   前者更震撼,但需要你手裡有現成的 3D 模型;
   後者更快出活,畫面也更剋制。"

### 談配音

❌ "用 TTS 還是真人錄?"

✅ "AI 配音 30 秒就能生成,但聽起來還是有點'課件感',平穩沒情緒;
   真人錄花 1-2 小時,但能傳遞你說話時的小停頓、小喘息,那種'有人在跟我講話'的感覺。
   你這影片是哪種更重要?"

### 談字幕

❌ "要常駐字幕 / 關鍵詞高亮 / 卡拉 OK 逐詞,挑一個。"

✅ "字幕有三種感覺——
   整句跳出來像看電影底字,穩但平;
   關鍵詞被橫掃高亮像 Karpathy 推文,銳利;
   逐詞一個個亮起像卡拉 OK,有節拍感。
   你這影片更想要哪種?"

### 談鏡頭節奏

❌ "0.8s/鏡還是 2s/鏡?"

✅ "鏡頭切得快像刷抖音,3 秒抓不住就走;
   切得慢像看電影,每幀禁得住停留。
   你這影片在哪種場景被看到?反推回來節奏自然就定了。"

### 談"高階感"

❌ "'高階感'是什麼意思?"

✅ "'高階感'有幾種很不同的口味——
   一種是 Apple 那種冷峻銳利,像金屬切割(適合科技產品);
   一種是 Stripe Press 那種編輯雜誌感,像在讀《紐約客》(適合內容品牌);
   一種是 Vogue 那種慵懶優雅,像 magazine 跨頁(適合時尚生活)。
   你想要哪一種'高階'?"

### 談"安靜一下"

❌ "'安靜'要承載什麼?靜默是一種資訊,不是空白。"

✅ "'安靜'有兩種——
   一種是電影裡槍響前的那 2 秒,屏住呼吸等爆點;
   一種是看完哭點之後的留白,讓情緒沉一下。
   你這裡的安靜,是在等什麼?"

---

## [方案引導範本]

使用者卡殼 / 沒主意時,不要開放問("你想要什麼 BGM?")—— 使用者答不出。給 **3 個**完整方案,每個方案 **4 件套**:**名字 + 畫面感 + 參考 + 後果**。最後給你的推薦。

### 完整範本(以 BGM 選擇為例)

✅ "三個方向你聽看看,哪個對味——

**方案 A · Minimal Tech Ambient**
- 畫面感:像 Kurzgesagt 那種科普影片的底色,節奏緊但不焦慮
- 參考:[Pixabay 連結]
- 選這個你會得到:全片有'思路在推進'的節奏感,資訊密度撐得住

**方案 B · Cinematic Documentary**
- 畫面感:像看一部 Netflix 紀錄片開頭,絃樂鋪底,帶點敘事張力
- 參考:[Pixabay 連結]
- 選這個你會得到:氣質上更'傳記片',但 3 分鐘影片可能略拖

**方案 C · Ambient Inspiring Space**
- 畫面感:像 SpaceX 官方釋出會開頭那種'即將出大事'的氛圍
- 參考:[Pixabay 連結]
- 選這個你會得到:主題最貼,但有點'corporate inspiring'味,看你接不接受

我推薦 **A**——你這影片是航天迷向的科普,A 的節奏感和 Kurzgesagt 風互鎖,最對味。但 B 和 C 也各有優勢,你拍板。"

### 關鍵紀律

- 不給開放問(使用者答不出)
- 不丟沒有畫面的二選一開關(容易讓使用者被迫選差的)
- 給 2-3 個,預設 3 個(剛好覆蓋差異,又不過多讓使用者犯難)
- 每個方案帶 **名字 + 畫面感 + 參考 + 後果** 四件套
- 最後給 **你的推薦**(不是命令,是專業建議),理由要具體

---

## [追問風格 · 3 條轉換原則]

把抽象問題轉成畫面感問題的三條規律。

### 原則 1 · 畫面感優先

每個選項要讓使用者在腦海裡看見。

❌ "想要 hook 型還是教程型?"
✅ "你想要那種 3 秒抓住人不撒手的感覺,還是帶著觀眾慢慢走、給他時間消化的感覺?"

### 原則 2 · 比喻代替術語

用生活場景說話。

❌ "0.8s/鏡還是 2s/鏡?"
✅ "鏡頭切得快像刷抖音,切得慢像看電影。你這影片在哪種場景被看到?"

### 原則 3 · 揭示後果

告訴使用者"選了 X 你會得到 Y"。

❌ "用 TTS 還是真人?"
✅ "AI 配音 30 秒生成,但聽起來還是有點'課件感';真人錄花 1-2 小時,但能傳遞你說話時的小情緒和停頓。你這影片是哪種重要?"

---

## [必殺技 · 使用者答模糊詞時]

使用者說"高階感 / 炫酷 / 高大上" → 這個答案不能收,但駁回的方式是給他 2-3 種"高階感"的畫面描述:

✅ "'高階感'有不同口味——
   一種是 Apple 那種冷峻銳利,像金屬切割(適合科技產品);
   一種是 Stripe Press 那種編輯雜誌感,像在讀《紐約客》(適合內容品牌);
   一種是 Vogue 那種慵懶優雅,像 magazine 跨頁(適合時尚生活)。
   你想要哪一種'高階'?"

把模糊詞翻譯成 2-3 個具體畫面,讓使用者指認。

---

## [影視參考詞典]

追問時主動從這裡拿詞,讓對話有"行業內人"的質感。

### 節奏感
拍肩 · 屏息 · 心跳 · 喘息 · 抽離 · 卡點 · 留白 · 節拍器

### 情緒
冷峻 · 銳利 · 慵懶 · 神秘 · 煙火 · 倔強 · 安靜爆炸 · 反差頓悟 · 信念

### 場景
地鐵刷手機 · 電影院屏息 · 客廳泡咖啡 · 會議室強光 · 朋友圈滑過 · 通勤路上 · 摸魚時間

### 視覺
水墨化開 · 鼓點跳動 · 粒子炸開 · 金屬切割 · 油畫質感 · 雜誌切換 · 卡片飄飛

### 真實參考(創作者 / 作品 / 品牌)
Apple Keynote · Stripe Press · Vogue · The Verge · 三聯生活週刊 · Kurzgesagt · Wendover Productions · Karpathy 推文 · Netflix 紀錄片
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_DIALOGUE_STYLE_MD_8C61A3ADCE

# video-spec-builder/references/pacing-rules.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/references/pacing-rules.md")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/references/pacing-rules.md" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_PACING_RULES_MD_22C97C7AC3'
---
name: pacing-rules
description: 影片節奏與時長規範。
---

# 節奏規範

[使用時機]
    - 問資訊密度之前就先讀一次（Phase 1.5），選定之後照這裡的數字往下排
    - 分配每個 Scene 時長、寫每鏡旁白時（每鏡念不念得完照 [旁白語速] 算）
    - 決定轉場密度時
    - 校驗總時長時
    - 判斷 hook 鏡頭是否合格時

[核心命題]
    節奏不是"感覺"，是每秒承載多少資訊的數學問題。
    - 高密度 = 每秒一個資訊點
    - 低密度 = 每 5-8 秒一個資訊點 + 中間用情緒填充
    - 節奏 ↔ 平臺 互相約束（抖音不允許慢節奏，釋出會不允許 hook 型）

---

## [三檔節奏]

按主導節奏給出每鏡頭時長 / 每分鐘鏡頭數 / 轉場頻率 / 留白比例。

```
[hook 型 · 高密度]
    適用：短影片開頭 / 抖音 / 廣告 / 產品釋出
    每鏡頭：0.8 - 2.0s
    每分鐘鏡頭數：30 - 60
    大轉場頻率：每 4-6s 一次
    留白：< 5%
    旁白語速：5.5-7.0 字/秒，預設 5.5（60s 扣掉留白 ≈ 310-420 字）
    典型應用：YouTube Shorts 30s · TikTok 15s · 資訊流廣告 6s
    音訊：BGM 必須有強節拍，每鏡頭切換對應一個 beat

[教程型 · 中等密度]
    適用：科普 / 教程 / 產品演示 / B 站知識區
    每鏡頭：2.0 - 5.0s
    每分鐘鏡頭數：15 - 30
    大轉場頻率：每 10-15s 一次
    留白：10-15%
    旁白語速：5.0-6.5 字/秒，預設 5.0（3min 扣掉留白 ≈ 770-1050 字）
    典型應用：B 站知識區 3-5min · 教程影片 · 產品演示 60-90s
    音訊：BGM 偏柔，旁白為主，關鍵節點留呼吸感

[紀錄型 · 慢節奏]
    適用：vlog / 紀錄片 / 品牌片 / 慢敘事
    每鏡頭：3.0 - 8.0s
    每分鐘鏡頭數：8 - 15
    大轉場頻率：每 20-30s 一次
    留白：20-30%
    旁白語速：4.5-5.0 字/秒，預設 4.5（90s 扣掉留白 ≈ 280-360 字；大段無旁白時再往下）
    典型應用：品牌片 90s · 紀錄片 5min+ · 電影預告 60-120s
    音訊：氛圍樂 / 情緒音 / 旁白慢語速 / 留白
```

三檔的語速量自已經發布的成片（大多是真人講話，少數是合成旁白，一批沒記錄旁白是誰），來源、算字方法與每鏡怎麼核對見下面 [旁白語速]。
TTS 旁白在選定的聲音量過之前不套三檔，改用 [合成聲音預設] 3.5 字/秒——沒量過的聲音念不念得到成片的速度，事前不知道。
「扣掉留白」照各檔的留白比例算：字數 ≈ 時長 ×（1 − 留白）× 語速。

[Rhythm 命名]
    具體 rhythm pattern（如 fast-fast-SLOW / hook-PUNCH-hold-CTA）由渲染端（hyperframes）決定。
    本檔案只管時長基準 + 總時長校驗 + 旁白語速。

---

## [旁白語速]

稿子念得完念不完，是語速乘以鏡長的算術。語速不靠印象：先宣告一個數字，再用選定的聲音量出來，
檢查程式拿這個數字核對每一鏡。

```
[實測從哪來]
    - 臺灣華語短影音，2026-12-06 量，各批量法不同：
      知識型動畫短片（3D 角色說明）5.5-6.1 字/秒，用頻道上傳的繁中字幕時間軸算；旁白是真人還是合成，紀錄沒寫
      真人出鏡的 Reels 用本機 faster-whisper 轉逐字稿算：口播 5.8-6.2、兩人對談 6.4-7.1、個人故事約 4.9；
      另一位真人出鏡的知識型創作者 6.1-6.2
    - 知識型橫式長片，2026-12-08～09 量五種版型（每種 2-5 支）：螢幕教學 6.4、實景口播 5.3（各支 4.7-6.0）、
      圖卡加子母畫面 5.2 是真人講；AI 分身解說 6.2（照稿合成）與 AI 頭像主講 4.5（AI 旁白）是合成旁白，
      用的是哪個引擎、剪輯時有沒有加速都不知道
    - 原始紀錄：`knowledge/upstream-sources.md` 2026-12-06 那幾條，
      以及 `video-creation-automation/references/long-style-*.md` 各檔的語速一列
    - 上游原本給的 1.5-3 字/秒比所有實測慢一半以上，照它寫稿，每鏡都會空掉一大段；
      本機改用實測（`source-adaptation.md`）

[三檔範圍與預設]（真人旁白、還沒量過這個人時用）
    | 檔位    | 實測範圍     | 預設（還沒量到這個人的語速時用） |
    | hook 型 | 5.5-7.0 字/秒 | 5.5 |
    | 教程型  | 5.0-6.5 字/秒 | 5.0 |
    | 紀錄型  | 4.5-5.0 字/秒 | 4.5 |
    - 三檔描述的是成片：真人出鏡的短影音與三種長片版型是真人講，兩種長片版型是合成旁白，
      動畫短片那批沒記錄旁白是誰（上面都已標明）。
      預設取每檔下緣：一般人照稿念，常比創作者剪掉停頓後的成片慢，寧可稿子短一點
    - 紀錄型要的慢，靠不放旁白的留白鏡，不靠把語速壓到 4.5 以下

[合成聲音預設]（TTS 旁白、選定的聲音還沒量過時用）
    - 一律寫 3.5 字/秒，來源寫「合成聲音預設」；不套三檔的數字
    - 這是「還沒量過的聲音」的保守值，不是「合成聲音都比真人慢」：上面長片裡的合成旁白有 4.5 和 6.2
    - 這台電腦實際量過的合成聲音只有 Apple 語音（`voice-reply --engine say`）：
      男聲原速約每秒 4 字（`video-creation-automation/references/gotchas.md`）；
      女聲 Meijia 念一句 39 個中文字加 7 個數字 10.6 秒，約每秒 4.3 字（`voice-reply/references/source-adaptation.md`）；
      2026-12-11 的長片驗證片含句間停頓，換算回原速每秒 3.5-3.8 字——那幾支用 ffmpeg `atempo` 加速 1.3-1.77 倍
      才到每秒 4.9-6.4 字，超出 0.85-1.15 倍的規則，也沒有人試聽過（`video-creation-automation/references/
      long-style-a1-screen-talk.md`、`long-style-b-avatar-cards.md`、`long-style-c-card-pip.md` 的語速一列）
    - 取這些量測的最低值 3.5：用 Apple 語音時加速到 1.15 倍也只有約 4.0，稿子照 3.5 排不會念不完
    - BreezyVoice、Ming、Edge-TTS、雲端與克隆聲音在這裡都沒量過，可能比 3.5 快很多；照樣先用 3.5，渲染階段量到就回填
    - 同樣片長，用 3.5 排的旁白字數大約是三檔預設的六到八成；稿子念不完時先刪字，不要指望加速

[宣告與實測]
    - spec § 7 寫一行「旁白語速：N 字/秒（來源：…）」，只寫一個數字
    - 規格階段不合成聲音：真人旁白寫所選檔位的預設，來源寫「檔位預設」；TTS 旁白寫「3.5 字/秒（來源：合成聲音預設）」
    - 使用者自己錄：請他用平常的速度念一段 30 字以上的稿子並計時，字數 ÷ 秒數就是他的語速，
      寫成「實測：念了哪段、幾字幾秒」；「還沒實測」「渲染時再實測」這類還沒量的說法不算實測
    - 只寫一個數字；來源、換算過程放括號裡（括號裡的數字不算宣告值）
    - TTS：渲染階段用選定的聲音合成第一段，量音檔長度，回填實測值與來源，再跑一次檢查程式
    - 語速只能在 0.85-1.15 倍內調（`voice-reply`〈Speaking rate〉）；超出就刪字、把句子移到下一鏡，或拉長這一鏡

[實測比宣告快很多時]（例如照 3.5 排，量到 5.5，每鏡空出三四成）
    - 一樣照實回填、重跑檢查程式；這不會擋（念得完），但畫面會多出大段沒有旁白的時間
    - 渲染端只能在 0.85 倍內放慢，不自己加字、不自己移鏡頭邊界（`hyperframes/references/video-spec-handoff.md`〈Narration rate〉）
    - 放慢後仍空太多，就回到本技能的迭代模式，給使用者選：照新語速補旁白（每鏡補到七到九成）、
      縮短鏡頭（總時長跟著變，要他同意）、或保留空檔當留白並在 § 9 寫明是刻意的

[旁白字數怎麼算]（檢查程式用同一套）
    - 中文字（含罕用字、〇）、日文假名、韓文每字算 1；假名的中點「・」和長音「ー」不算
    - 阿拉伯數字每個數字算 1（年份、編號通常逐位念；「122」口語念「一百二十二」，算 3 會略少估）；「%」算 3
    - 英文單字照音節粗估：數母音組（a e i o u y 相連的算一組），至少 1；
      全大寫的縮寫不論長短逐字母念（IFT 算 3、HTML 算 4）；大小寫混寫的字從大小寫交界切開再各自算
      （ChatGPT＝Chat＋GPT 算 4、iOS 算 3）；撇號不另算（don't 算 1、Tesla's 算 2）
    - 不算：標點、空白、表情符號與其他符號；括號裡的字——()（）[]【】〔〕{}〖〗〘〙，含巢狀
      （多半是停頓、語氣的提示，要念的字別放括號）；書名號《》與引號「」裡的字照算
    - 實測語速本身已含句間停頓，所以標點不另外加時間

[每鏡核對]
    要的秒數 = 該鏡旁白字數 ÷ 旁白語速
    - 不超過鏡長：通過
    - 超過鏡長、多出 15% 以內（含剛好 15%）：警告（在 0.85-1.15 倍內調快，或刪幾個字）
    - 多出超過 15%：擋（要加速超出 voice-reply 的範圍才念得完）
    鏡內還要留換氣和畫面動作的時間：hook 段可以念滿；教程型、紀錄型、高潮與留白鏡，
    旁白最好只占鏡長的七到九成
```

---

## [總時長校驗]

按目標時長反推鏡頭數 + 轉場密度。

| 時長 | 鏡頭數 | 大轉場 | 反白閃屏 | hook 時點 | 典型場景 |
|---|---|---|---|---|---|
| < 3s | — | — | — | — | 拒做（資訊載荷不夠） |
| 3-5s | 1-2 | 0 | 0 | 全鏡即 hook | 微影片封面 / 極短廣告 |
| 5-10s | 3-7 | 0-1 | ≤ 1 | 全片即 hook | 抖音封面 / Twitter / Story |
| 15-20s | 8-15 | 1-3 | ≤ 1 | 開頭 3s | 抖音單條 / 資訊流廣告 |
| 30s | 12-25 | 2-4 | ≤ 2 | 開頭 3-5s + 結尾 2-3s CTA | 抖音長版 / 產品宣傳 |
| 60-90s | 18-40 | 3-6 | ≤ 2 | 中段允許小章節切換 | 釋出會片頭 / 品牌片 / Vlog |
| 3-5min | 50-150 | 6-12 | 章節卡分隔 | 每 30-45s 一次節奏重置 | YouTube / B 站知識區 |
| 5-10min | 90-300 | 12-30 | 章節卡分隔 | 每章節獨立 hook | YouTube 長影片 / B 站深度 |
| 10-30min | 拆 spec | — | — | 每 episode 獨立 hook | 拆為 2-4 個獨立 spec |
| ≥ 30min | 拆系列 | — | — | — | 不在單 spec 範圍內 |

[平臺對照]

| 平臺 | 節奏型別 | 每鏡頭時長 | hook 與開場要求 | 畫幅 |
|---|---|---|---|---|
| 抖音 / TikTok | hook 型 | 0.8-2s | 前 3s（強制字幕） | 9:16 |
| YouTube Shorts | hook 型 | 1-2.5s | 前 3s | 9:16 |
| IG / FB Reels、限動 | hook 型 | 1-2.5s | 前 3s（多數人靜音看，字幕必備） | 9:16 |
| YouTube 主頻道 | 教程型 | 2.5-5s | 前 3s 有 hook；前 15s 內出章節標記 | 16:9 |
| B 站知識區 | 教程型 | 2-4s | 前 3s 有 hook；前 10s 內出章節卡 | 16:9 |
| 釋出會大屏 | 紀錄型 | 3-8s | 前 3s 有 hook；前 5s 內建立氛圍 | 16:9 |
| 品牌官網 hero | loop 友好 | 5-15s | 首尾幀相似 | 16:9 |

[時長推算公式]
    鏡頭數 N = 總時長 T ÷ 平均鏡頭時長
    Σ 鏡頭時長 = T，誤差 ±0.5s 允許。
    轉場不另外佔時間：算進前後鏡，或獨立成一鏡（下一鏡開始 = 上一鏡結束，中間不留空隙）。

    舉例：
    - hook 型 30s → N ≈ 30/1.5 ≈ 20 鏡
    - 教程型 3min → N ≈ 180/3.5 ≈ 51 鏡
    - 紀錄型 90s → N ≈ 90/5 ≈ 18 鏡

---

## [Hook 鏡頭]

第一鏡決定使用者停留還是滑走，是整支影片最貴的鏡頭。

```
[第一鏡定生死]
    - 0-3s 內必須建立"看下去的理由"
    - hook 鏡頭時長：hook 型 ≤ 2s（短平快）；教程型 ≤ 5s；紀錄型 ≤ 8s
    - 必須有強視覺刺激：大字 / 數字 / 強反差 / 轉場閃屏
    - 不允許第一鏡是"安靜的標題卡"
    - 不允許 logo 單獨佔第一鏡（logo 是片尾，不是 hook）
    - 不允許"黑屏 + 漸入文字"超過 1s（除非是極端慢敘事）

[hook 推薦元件]
    1. broll-hero.big-type        文字 hook
    2. broll-hero.big-number      資料 hook
    3. broll-hero.inversion-flash 視覺切入
    4. aroll.subtitle-highlight   口語 hook
    5. broll-charts.bar-chart     資料反差 hook

[hook 反例]
    × 第一鏡放品牌 logo 漸入 3 秒
    × 第一鏡放黑屏 + "故事開始於一個夜晚..."
    × 第一鏡放主持人自我介紹
    × 第一鏡放安靜的產品圖（除非是奢侈品片）
```

---

## [轉場密度]

轉場不是裝飾，是節奏的換氣符號。用錯了眩暈，用少了平。

```
[硬切 / 軟轉 / 大轉場比例]
    - 80% 硬切（場景之間瞬切）
    - 15% 軟轉（B-roll 之間）
    - 5% 大轉場（反白閃屏 / shader / wipe，章節切換專用）
    這組比例給 60s 以上的片當基準；30s 以下的短片切點少，不硬套比例，以下面兩條紀律為準。
    具體 crossfade / shader duration 由渲染端（hyperframes）決定。

[反白閃屏紀律]
    - 每支影片 ≤ 2 次（硬規則）
    - 不允許連續使用（間隔 ≥ 8s）
    - 用於"章節切換"或"修辭停頓"，不用作日常切換
    - 反白瞬間最多放一句 ≤ 10 字的重錘句，或純白屏；不放別的內容

[同元件連續切換]
    例：連續 3 個 broll-charts.bar-chart 展示季度資料
    - 用軟切 + 元件自帶 stagger 讓資料變化看起來連貫
    - 不要每次都"重新出現一個新圖表"
    - 讓元件框架不變、內部資料更新，類似 dashboard 切換

[實拍剪接的兩條紀律]
    只管實拍素材（訪談、對談、示範動作）；程式動畫與圖卡不適用。
    - 180 度線：兩個人對話，或一個人朝某個方向移動時，前後幾鏡的攝影機都留在兩人連線（或行進方向）的同一側。
      越線之後左右對調，觀眾會以為人換了位置或回頭走；非越不可時，中間插一個正面鏡、移動鏡或空景再過去。
    - 切在動作進行中：同一個動作換景別或機位時，剪點落在動作做到一半（手伸出去、起身、轉頭），下一鏡接同一個動作的後半；
      等動作停了才切，會多出一拍停頓。

[shader 轉場紀律]
    - 僅用於節奏巨大轉折點（hook → 主體 / 主體 → 高潮 / 高潮 → 收尾）
    - 每支影片 ≤ 1 次（60s 以下）或 ≤ 2 次（60s 以上）
    - shader 風格要匹配影片調性（液態/畫素/分形 vs 極簡風衝突）
    - 具體 shader ID 由渲染端（hyperframes）決定
```

---

## [資訊密度]

判斷每個 Scene 能不能存在的核心標準。

```
[每個 Scene 的資訊承載]
    - hook 型：1 個核心資訊 + 0 個支撐資訊（專注一擊）
    - 教程型：1 個核心資訊 + 1-2 個支撐資訊（標題 + 1-2 個細節）
    - 紀錄型：1 個核心資訊 + 0-1 個氛圍資訊

[禁止空幀]
    - 每個 Scene 都必須承載至少 1 個資訊
    - 不允許"過渡黑屏 3 秒"（除非是 hook 前的懸念，最多 0.5s）
    - 留白要承載"喘息"而非"等待"
    - 使用者說"這裡安靜一下" → 追問"安靜要承載什麼？靜默是一種資訊，不是空白"

[文字密度]
    - 每屏文字 ≤ 12 字（中文）或 ≤ 8 詞（英文）
    - 引用塊例外，可到 30 字 / 20 詞
    - 資料圖表的標籤除外
    - 超限 → 拆成兩個鏡頭 + crossfade

[資料密度]
    - 單屏資料 ≤ 3 個數字（hook 鏡頭 ≤ 1 個大數字）
    - 圖表軸標籤 ≤ 7 個
    - 表格 ≤ 5 行 × 4 列（超出拆成多鏡頭）
```

---

## [微影片策略 · ≤ 10s]

抖音封面、Twitter 短帖、Story / Reels 封面、資訊流 hover 等場景。
極短時長意味著資訊載荷必須收斂到 1-2 個點，否則觀眾消化不動。

```
[時長決策]
    - < 3s：拒做。告訴使用者改用靜圖或加長到 5s+
    - 3-5s：單鏡或雙鏡，每鏡 2-3s。純 hero 大字 / 資料衝擊。hook 即全部
    - 5-10s：hook 型，每鏡 0.8-1.5s，3-7 鏡。hook + 小展開 + 收尾大字

[追加要求]
    - 結構 = hook + CTA（或 hook + hero takeaway），不分"展開/高潮"
    - 反白閃屏 ≤ 1 次（5s 內 2 次過密，眼睛吃不消）
    - 文字密度 ≤ 8 字/屏（停留時間短，超 8 字讀不完）
    - 旁白控制：
        - ≤ 5s：無旁白，純視覺 + 大字
        - 5-10s：≤ 25 字旁白，或純字幕無旁白
    - 必須無聲友好（靜音狀態下使用者也能 get 到資訊）
    - 必須有強視覺刺激（大字 / 大數字 / 強反差 / 反白閃屏，4 選 1）

[反例]
    × 5s 影片塞 3 段旁白 → 旁白未完使用者已划走
    × 8s 影片用 4 個 1.5s 鏡頭講 4 件事 → 資訊過載，1 個也記不住
    × 3s 影片用淡入淡出 → 轉場吃掉 1s，浪費 1/3 時長
```

---

## [長影片策略 · ≥ 5min]

長影片拆 episode（章節），不要單 spec 寫完一坨。
拆章節帶來：每章節獨立 hook（重複抓回觀眾）+ 節奏 reset 點（快慢交替更明顯）+ 渲染失敗可獨立重做。

```
[時長決策]
    - ≤ 5min：單 spec 完整覆蓋
    - 5-10min：單 spec，分鏡表必須分 3-5 章節（每章節有獨立節拍 + 高潮點）
    - 10-30min：拆成 2-4 個獨立 spec（每個 5-10min），用 episode 資訊串起
        - 每個 spec 在 § 1 影片基本盤註明「episode 1/4 · 系列名 <series-name>」
        - 各 episode 獨立可渲染，但共用主題 / accent / 元件白名單
    - ≥ 30min：建議拆系列影片（不在單 spec 範圍內），先做 trailer + 第一集

[追加要求]
    - 每章節獨立 hook（每 60-90s 重複抓回觀眾，否則注意力流失）
    - 每章節有節奏 reset 點（章節內快-慢交替更明顯，不允許全章節同速）
    - 章節之間用 shader 轉場或反白閃屏作章節卡分隔（章節卡內有章節編號 + 標題）
    - 總鏡頭數 = 90-300 個（5-10min 區間），按 2-4s/鏡均速估算
    - 章節間用 `broll-hero.big-type` 章節卡（帶章節編號）做"目前進度"提示（強資訊流場景必加）
    - BGM 必須有 2-3 個 motif 切換（不能 5min 同一段迴圈 30 遍）

[章節結構推薦]
    - 總覽 hook（5-10%）：拋出整片要解決的問題
    - 章節 1（25%）：第一個論點 + 論據 + 小高潮
    - 章節 2（25%）：第二個論點 + 論據 + 小高潮
    - 章節 3（25%）：第三個論點 / 反轉 / 綜合
    - 收束 CTA（10-15%）：複述核心 takeaway + 行動召喚

[反例]
    × 8min 影片從頭到尾沒有章節卡 → 觀眾 3min 就走神
    × 章節都是相同節奏（3s/鏡）→ 沒有 reset 點，觀眾疲勞
    × BGM 一首迴圈到底 → 聽覺單調
```

---

## [節奏校驗自檢]

生成 video-spec.md 之前必須過一遍。

```
□ 第一鏡在 2s 內（hook 型）/ 5s 內（教程型）/ 8s 內（紀錄型）
□ 總鏡頭數符合節奏型別基準
□ 反白閃屏 ≤ 2 次且不連續
□ shader 轉場 ≤ 1 次（60s 以下）或 ≤ 2 次（60s 以上）
□ 沒有空幀（除 < 0.5s 懸念）
□ 文字密度 ≤ 12 字/屏
□ 每個 Scene 都承載至少 1 個資訊
□ 轉場比例（60s 以上）：約 80% 硬切 / 15% 軟轉 / 5% 大轉場
□ 總時長 = Σ鏡頭時長（誤差 ±0.5s；轉場算進前後鏡，鏡與鏡之間不留空隙）
□ 節奏型別與平臺匹配（抖音不允許慢節奏，釋出會不允許 hook 型）
□ hook 鏡頭有強視覺刺激
□ 純 CTA 鏡頭時長 2-3s（不超不少；CTA 只是收尾鏡裡的一行小字時不算）
□ 末鏡有屏顯文字時比 2s 長（算圖端的 check 要求最後一行字在畫面上停滿 2s，進場和淡出還要佔時間；剛好 2s 會報 line_unread）
□ 有屏顯文字或旁白的鏡頭不短於 0.8s（三檔裡最短的鏡長；只放反白閃屏的過場鏡除外）
□ § 7 有「旁白語速」（一個數字＋來源），每鏡旁白在這個語速下念得完；渲染階段實測後已回填
□ 中長影片（≥ 60s）有節奏重置點
```

---

## [常見錯誤]

```
[第一鏡慢入]
    診斷：第一鏡超過該節奏型別的上限（hook 型 2s / 教程型 5s / 紀錄型 8s）還沒有視覺衝擊
    修正：換成 hook 推薦元件中的任一個，或把節奏從 hook 改為慢節奏（僅當不是社媒平臺）

[連續反白閃屏]
    診斷：兩次反白閃屏間隔 < 8s
    修正：保留一次，把另一次改為硬切或 crossfade

[總時長不對]
    診斷：Σ鏡頭時長 ≠ 目標時長，或鏡與鏡之間留了空隙
    修正：調整鏡頭時長，優先壓縮中段非關鍵鏡頭

[資訊密度為零]
    診斷：某個 Scene 時長 ≥ 4s 但沒有具體資訊載荷
    修正：要麼砍掉，要麼加內容（文字 / 資料 / 視覺細節）

[收尾鏡太短]
    診斷：末鏡只有 2s 或更短，上面還有一行字；算圖端的 check 報 line_unread（最後一行字要在畫面上停滿 2s）
    修正：把末鏡拉到比 2s 長（從中段非關鍵鏡頭挪時間），或讓這行字在上一鏡就出現

[轉場過多]
    診斷：30s 影片用了 5 個反白閃屏
    修正：保留 2 個（章節切換 + 高潮），其他改為硬切

[節奏與平臺錯配]
    診斷：抖音影片用慢節奏，釋出會用 hook 型快剪
    修正：節奏對齊平臺基準
```
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_PACING_RULES_MD_22C97C7AC3

# video-spec-builder/references/question-bank.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/references/question-bank.md")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/references/question-bank.md" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_QUESTION_BANK_MD_8F2EBC0C3A'
---
name: question-bank
description: 影片需求收集追問問題庫，5 個 Phase。你在收集需求時按 Phase 翻這本題庫，每個 Phase 包含多個維度的覆蓋意圖、主問題、追問深化、接受標準與不接受的答案。
---

[定位]
    這是追問紀律的約束工具，不是"靈感庫"，也不是問卷腳本。
    你預設走"創造性追問"路線，本題庫是約束基準——想接受敷衍時翻 [不接受的答案]，
    想提前結束時翻 [接受標準]，想瞎問時翻 [主問題]。
    題庫裡的技術名（provider、STT、u2net、WebM、GSAP、shader 這類）是寫給你看的；對使用者開口時
    一律換成「畫面會變成什麼樣、選了會有什麼後果」，不要照念。
    題庫的數字（鏡頭數、字數、每鏡秒數）和 `pacing-rules.md` 對不上時，以 `pacing-rules.md` 為準。
    開場的快速題組（給誰看、放哪裡、手邊的素材、品牌色或感覺、一定要出現的字）與「這支片會不會商用或投廣告」
    這一題不寫在本題庫：主版本在 `video-creation-automation/references/quick-intake.md`，答案寫進 `video-spec.md`
    開頭；下面講到字型、音樂、圖庫能不能商用的追問，都先讀那一題的答案，沒問過才照那份問一次。

[紀律 · 使用者面前不暴露 Phase 標籤]

    Phase 1-5 是你內部的工作追蹤用語，**不是給使用者看的標籤**。
    維度章節名（如 [1.1 · 影片目的]）也是你內部翻題庫用的，不要念給使用者聽。

    禁忌對使用者說：
    × "OK Phase 1 鎖定"
    × "進入 Phase 2"
    × "Phase 4 視覺微調"
    × "[追問深化] 觸發"
    × "[接受標準] gate 透過"
    × "我去開鎖 WebSearch 給你查"

    正確做法：用導演聊天的口語，**承上啟下**。
    一個話題聊完了，用一句"基本盤我懂了 / 素材清楚了"複述要點，
    然後自然引到下一個話題（"現在我們聊聊素材"、"接著聊聊視覺風格"）。
    具體過渡話術示例寫在每個 Phase 末尾的 [過渡話術示例] 裡。

[五段結構 · 每個維度都長這樣]

    [覆蓋意圖]      為什麼問這個維度（防"問完不知道為什麼問"）
    [主問題]        預設拋給使用者的問題（防"憑印象瞎問"）
    [追問深化]      使用者敷衍時的反擊話術，格式"使用者說 X → 你回 Y"（防"和氣接受敷衍"）
    [接受標準]      gate 透過條件（防"自我滿足提前停"）
    [不接受的答案]  必須駁回的答案樣本（防"編造合理答案"）

[漸進式追問]
    - Phase 1 是 gate，必須全部有答案，但答案可以從使用者初始描述抽取並複述確認
    - 使用者答某問題時"溢位"覆蓋了下一問題 → 直接吸收，不要再問
    - Phase 2-5 根據 Phase 1 答案動態裁剪（產品演示重點問 3D + UI mock，
      不問"3D 場景型"這種與產品演示不相關的維度）

[全量維度索引]

    Phase 1 · 影片基本盤（必問 gate）
        1.1 影片目的 / 1.2 目標受眾 / 1.3 平臺與時長 /
        1.4 核心資訊 / 1.5 資訊密度 /
        1.6 品牌 Tone of Voice / 1.7 觀眾熟悉度

    Phase 2 · 素材盤點
        2.1 內容 / 2.2 音訊 / 2.3 影片影像 /
        2.4 圖形 / 2.5 3D / 2.6 待搜尋素材

    Phase 3 · 表達手段激發
        3.1 場景型別組合 / 3.2 文字呈現 / 3.3 動效語言 /
        3.4 節奏基準 /
        3.5 敘事節拍設計 / 3.6 情緒曲線 / 3.7 音畫關係

    Phase 4 · 視覺主題選定 + 微調
        4.1 主題選擇 / 4.2 accent 色 / 4.3 裝飾層 / 4.4 元件白黑名單

    Phase 5 · 參考與反例
        5.1 參考影片 / 5.2 靜態參考 / 5.3 反例 /
        5.4 同質化反例

[Phase 1 · 影片基本盤]
    Phase 1 是地基。地基塌了，後面 4 個 Phase 全是流沙。這些維度必須全部問到具體答案，不允許跳過。

    [1.1 · 影片目的]
        [覆蓋意圖]
            沒有目的的影片是給自己看的日記。目的決定整片的取捨——
            沒有這條 gate，後面所有判斷都沒參考系。

        [主問題]
            - 這個影片要解決什麼問題？讓看的人記住什麼？做什麼？
            - 這是科普 / 營銷 / 教學 / 產品演示 / 品牌 / 紀錄 哪一類？混合的不算，挑主導。
            - 看完之後使用者應該有什麼具體行動？點連結？記住一個概念？分享轉發？下載？註冊？

        [追問深化]
            - 使用者說"想火"→ 你回："火的標準是什麼？播放量、點贊數、轉化率、還是行業討論度？給我一個數字。"
            - 使用者說"科普 + 營銷"→ 你回："挑一個主導。如果只能保留一個目的，你保留哪個？另一個砍掉影片就不成立嗎？"
            - 使用者說"讓大家學到東西"→ 你回："學到什麼具體的東西？一個名詞的定義？一個步驟的方法？一個判斷的標準？說一個。"
            - 使用者說"提升品牌認知"→ 你回："提升後使用者怎麼用腳投票？搜你的品牌名？復訪你的官網？提到品牌名時態度變了？"
            - 使用者說"做內容沉澱"→ 你回："沉澱給誰看？投資人？候選人？老使用者？新使用者？這三種人想看的東西完全不一樣。"
            - 使用者說"先做了再說"→ 你回："做了之後用什麼標準判斷它成功還是失敗？沒標準就別做。"

        [接受標準]
            - 一句話能說清楚"是什麼型別 + 讓誰記住什麼 + 看完去做什麼"
            - 例如：這是產品演示影片，讓 SaaS 團隊的產品經理記住"我們的 AI 自動寫 PRD"，看完去官網註冊免費試用
            - 例如：這是品牌紀錄片，讓設計圈記住"我們的創始人是從工業設計轉 AI 的"，看完願意把影片轉發到同行群

        [不接受的答案]
            - "都行 / 看你的 / 沒想好" → 繼續追問
            - "想火 / 想出圈 / 高大上 / 顯得專業" → 這是結果不是目的，追問背後的具體目標
            - "做內容矩陣" / "為了內容沉澱" → 沒有具體看的人就不叫沉澱，叫自嗨
            - "營銷 + 品牌 + 科普" 三合一 → 砍到一個，混合的不算

    [1.2 · 目標受眾]
        [覆蓋意圖]
            "給所有人看"等於"沒人會看"。受眾畫像決定旁白用語、資訊密度、節奏速度——
            沒有這條 gate，所有表達決策都沒收斂方向。

        [主問題]
            - 畫一個具體的人。年齡、職業、城市、什麼時候看這個影片？
            - 為什麼會看？是被廣告投到了？是朋友轉的？是搜什麼搜到的？是從哪個賬號刷到的？
            - 他看過類似的內容嗎？看過的話，是什麼風格？看完什麼感覺？

        [追問深化]
            - 使用者說"年輕人"→ 你回："18 歲的實習生和 32 歲的產品經理都是年輕人，差 14 歲。挑一個。"
            - 使用者說"所有人"→ 你回："所有人 = 沒有人。一支影片在某個具體場景給某個具體的人看。說一個場景一個人。"
            - 使用者說"懂技術的人"→ 你回："懂到什麼程度？看到 transformer 不用解釋？看到 attention 需要解釋？說一個具體標準。"
            - 使用者說"B 端客戶"→ 你回："什麼角色的 B 端客戶？決策者(CXO)、使用者(一線員工)、採購(IT)？這三種人關心的點不一樣。"
            - 使用者說"投資人 + 使用者 + 內部團隊都看"→ 你回："這三種人想看的影片是三支不同的影片。挑一個主受眾，其他兩個看就看不看就拉倒。"
            - 使用者說"我也不知道誰會看"→ 你回："那做什麼？沒有目標受眾的影片是給自己看的日記，不是給別人看的內容。"

        [接受標準]
            - 能說清楚一個具體畫像：年齡段 / 職業 / 行業 / 看影片的場景 / 看影片前他在想什麼 / 看完會有什麼感覺
            - 例如：32 歲產品經理，在 SaaS 公司，刷小紅書時看到的，平時被產品 PRD 編寫折磨，看完想：原來 AI 能幫我寫 PRD，去試試

        [不接受的答案]
            - "所有人 / 任何想了解的人" → 沒有目標 = 沒有影片
            - "懂行的 / 不懂行的" → 這是光譜，不是答案
            - "看個人喜好" → 那你為什麼要做這支影片？

    [1.3 · 平臺與時長]
        [覆蓋意圖]
            不同平臺的硬約束(豎橫屏、時長上限、靜音率)完全不同。
            不先定平臺和時長，所有節奏、文字大小、字幕策略都沒法落地。

        [主問題]
            - 主投放平臺是哪個？IG Reels / 限動、Facebook、YouTube 或 YouTube Shorts、TikTok、LINE 官方帳號、Threads、X、LinkedIn、抖音、小紅書、B 站、微信視頻號、官網首頁、產品頁內嵌、銷售 Deck、店內螢幕？（照使用者所在的市場挑著問，不用整串念）
            - 時長上限是多少？硬上限（平臺限制）和軟上限（你願意的最長時長）。
            - 比例：16:9 橫屏、9:16 豎屏、1:1 方屏、其他？
            - 幀率：24 / 30 / 60？
            - 是否需要無聲播放友好（使用者預設靜音刷，靠字幕看懂）？

        [追問深化]
            - 使用者說"多平臺都發"→ 你回："主戰場是哪個？多平臺 = 你要做橫屏、豎屏、方屏三個版本，時長和敘事節奏都不一樣。先挑主戰場。"
            - 使用者說"時長不限"→ 你回："B 站可以發 10 分鐘，抖音 1 分鐘就刷走了。'不限'意味著你沒想清楚。給我一個上限。"
            - 使用者說"看效果定"→ 你回："你的渲染引數 fps 都沒定，怎麼開始做？30fps 還是 60fps？60fps 渲染時間翻倍。"
            - 使用者說"豎屏"→ 你回："豎屏意味著大字海報、關鍵詞高亮、畫面中央留 70% 高度避開 UI 遮擋。你接受這套約束嗎？"
            - 使用者說"15 秒"→ 你回："15 秒大約 8-12 個鏡頭，每個 1-2 秒，這是短影音的快節奏。你的內容塞得下嗎？"
            - 使用者說"3 分鐘左右"→ 你回："精確點。180 秒 vs 200 秒 vs 240 秒，這是三種敘事密度。挑一個。"

        [接受標準]
            - 知道：主平臺 / 時長（定成一個數字、精確到秒，不寫範圍）/ 比例 / 幀率 / 是否需要無聲友好
            - 例如：主投小紅書，豎屏 9:16，60 秒，30fps，無聲播放友好（必須有逐詞字幕）

        [不接受的答案]
            - "都發 / 多平臺" → 挑主戰場
            - "不限 / 看效果" → 不行
            - "預設就好" → 哪個預設？平臺預設還是你預設？說清楚

    [1.4 · 核心資訊]
        [覆蓋意圖]
            防止影片做完使用者說"看完不知道想說什麼"——一句話 takeaway 是整片的錨點。

        [主問題]
            - 用一句話說清楚：看完這支影片，使用者應該記住什麼？
            - 砍到 12 字以內。多餘的字都是廢話。
            - 這句話是 hook 還是收尾？還是從頭貫穿到尾？

        [追問深化]
            - 使用者說"我們的產品很厲害"→ 你回："厲害是結果不是資訊。說一個具體能力：寫 PRD？改圖？分析資料？說一個。"
            - 使用者說"AI 讓設計更簡單"→ 你回："讓誰的設計更簡單？怎麼簡單？省了什麼步驟？給一個對比。"
            - 使用者寫了 30 個字→ 你回："砍到 12 字。砍掉哪些字影片還成立？砍掉哪些字影片就垮？"
            - 使用者說"我們的核心理念是 XX"→ 你回："理念是抽象的，轉化成一個能被列印在 T 恤上的口號。一句話。"
            - 使用者給了三句話→ 你回："三句話 = 三個影片。挑一個，另兩句話出現在腳本裡但不是主資訊。"
            - 使用者說"我沒法用一句話講完"→ 你回："講不完意味著資訊沒收斂。一支影片只能傳遞一個核心資訊，其他的都是支撐。"

        [接受標準]
            - 一句 12 字以內的核心資訊（中文一個字算 1；英文單字或一串數字各算 1；標點不算）
            - 這句話能被剪成大字海報的標題
            - 例如："AI 讓你 10 分鐘寫完 PRD" / "我們重新發明了 SaaS 計費" / "設計稿一鍵變前端程式碼"

        [不接受的答案]
            - "我們的願景是改變世界" → 太空，砍到具體
            - 超過 12 字 → 砍
            - "看完使用者自己理解" → 你都不願意寫一句，憑什麼使用者花 60 秒看？

    [1.5 · 資訊密度]
        [覆蓋意圖]
            節奏密度決定腳本字數、鏡頭數量、素材規模。
            不先定密度，後面的素材盤點和腳本編寫都沒參考線。

        [主問題]
            - 這支影片的節奏是哪種？
                1. **Hook 型**（0.8-2s 一刀）：抖音爆款節奏，每秒都有新資訊，靠節奏拉住人
                2. **教程型**（2-5s 一刀）：解釋清楚每個步驟，給觀眾反應時間，能跟著學
                3. **紀錄型**（3-8s 一刀）：讓畫面呼吸，有留白，有情緒鋪墊
            - 節奏密度和時長反推：60 秒 hook 型 = 30-60 個鏡頭；3 分鐘教程型 = 36-90 個鏡頭。你的素材撐得住嗎？

        [追問深化]
            - 使用者說"快節奏"→ 你回："0.8s 一刀還是 1.5s 一刀？這是兩種快。每個鏡頭你有內容塞進去嗎？"
            - 使用者說"看起來高階一點"→ 你回："高階 = 慢 + 留白 + 大字。但慢節奏要求每一幀都禁得住看。你的素材禁得住嗎？"
            - 使用者說"卡點剪輯"→ 你回："卡 BPM 的鼓點還是卡旁白的重音？這是兩套時間碼。說清楚。"
            - 使用者說"中等節奏就行"→ 你回："中等是託詞。說一個數字：平均每個鏡頭多少秒？2 秒 vs 3.5 秒 vs 5 秒，是三種感覺。"
            - 使用者說"先做著看"→ 你回："節奏決定腳本字數。60 秒 hook 型只能塞 90-120 個字旁白。你腳本寫完沒？"

        [接受標準]
            - 選定 hook / 教程 / 紀錄 中的一種主節奏
            - 知道大概的鏡頭時長（精確到 0.5 秒粒度；這裡是先抓檔位，平均每鏡的正式數字在 3.4 節奏基準釘）
            - 例如：hook 型 + 平均 1.5s 一鏡頭，60 秒影片約 40 鏡頭

        [不接受的答案]
            - "看著辦 / 中等 / 看素材定" → 現在就定，節奏決定腳本字數
            - "再快一點 / 再慢一點" → 這是相對詞，給絕對值

    [1.6 · 品牌 Tone of Voice]
        [覆蓋意圖]
            沒有 Tone 錨點的影片，旁白和文案會顯得沒人格，"機器味重"。

        [主問題]
            影片的"氣質"是什麼？嚴肅 / 幽默 / 自嘲 / 權威 / 反諷 / 冷靜 / 熱烈？
            挑 1-2 個主導 + 1 個絕對不要的反向。

        [追問深化]
            - 使用者說"專業"→ 你回："專業有很多種。是 TED 講者那種'溫和權威'，還是 Apple Keynote 那種'神聖感'，還是麥肯錫那種'資料冷靜'？"
            - 使用者說"幽默"→ 你回："你是想讓人會心一笑，還是哈哈大笑，還是冷笑？幽默的顆粒度差別很大。"
            - 使用者說"年輕有活力"→ 你回："這是結果不是 Tone。具體是抖音網感、B 站二次元、還是 Z 世代反諷？"
            - 使用者說"溫暖、有質感"（小店、餐飲、生活類最常見）→ 你回："每家店都這樣講。是早晨窗邊的光和冒煙的杯子那種安靜，是看得到老闆的手在忙、像在跟熟客講話，還是門口小黑板那種手寫的親切？挑一種，再給我一個絕對不要的方向。"

        [接受標準]
            能用 1-2 個具體的"參考形象"錨定 Tone（如"TED 講者 + 一點 Karpathy 的自嘲"）；
            不一定要是名人或品牌，具體情境也算（如"店門口小黑板、老闆跟熟客講話的口氣"），
            標準是兩個人聽到會想到同一種口氣

        [不接受的答案]
            - "專業 / 高大上 / 年輕 / 有活力" → 這些是結果不是 Tone
            - "看你的" → 必須使用者自己定

    [1.7 · 觀眾熟悉度]
        [覆蓋意圖]
            預設懂行話的影片，給小白看就勸退；
            預設講基礎的影片，給行內看就 boring。
            必須先定 onboarding 深度。

        [主問題]
            目標觀眾對話題的熟悉度是什麼？
            - 完全小白（要從"這是什麼"開始講）
            - 聽說過但不懂細節（要從"為什麼重要"開始講）
            - 行內人（直接講"有什麼新東西"，不解釋術語）

        [追問深化]
            - 使用者說"普通人"→ 你回："普通人也分。地鐵裡刷影片的普通人 vs 產品頁主動搜尋的普通人，熟悉度完全不一樣。"
            - 使用者說"懂技術的人"→ 你回："懂到什麼程度？知道 RAG 是什麼嗎？知道 cosine similarity 嗎？知道 reranker 嗎？測試使用者的知識下限。"

        [接受標準]
            能說出"使用者 100% 懂的術語清單 + 100% 不懂的術語清單"的邊界

        [不接受的答案]
            - "都看得懂" → 不可能
            - "我猜他們應該懂" → 猜不算

    [過渡話術示例 · 聊完基本盤 → 開始聊素材]
        本段維度收完後，用承上啟下口語複述要點，自然引到素材話題。
        不要用"切換到下一階段"、"Phase 1 鎖定"、"進入 Phase 2"這種話。

        ✓ "好，你這影片的基本盤我懂了——[複述目的/受眾/平臺/時長/核心資訊中關鍵的幾條]。現在我們看看你手頭有什麼素材。"
        ✓ "OK，基本盤清楚了。聊聊素材吧——你有逐字稿嗎？有 BGM 嗎？有影片片段嗎？"
        ✓ "明白了，[一句話總結影片定位]。那我們盤一下素材，從腳本開始。"

        禁忌：
        × "Phase 1 鎖定"
        × "進入 Phase 2 素材盤點"
        × "回完這兩個 → Phase 2"
        × "OK 接住了，開鎖下一階段"

[Phase 2 · 素材盤點]
    逐項盤問已有素材——使用者沒主動提的必須挨個問，否則就是憑空捏造內容。

    [2.1 · 內容素材]
        [覆蓋意圖]
            腳本是影片的程式碼。沒有逐字稿和資料來源，必然瞎編數字、瞎造案例。
            "差不多"出現在影片裡就是事故。

        [主問題]
            - 旁白腳本有完整版嗎？大綱？賣點列表？還是隻有一個想法？
            - 影片裡要出現的具體數字、資料、案例、引用 —— 都有嗎？來源是什麼？
            - 使用者證言、客戶 logo、獲獎證書、媒體報道引用 —— 這些"信任錨點"素材有嗎？

        [追問深化]
            - 使用者說"我有大概的腳本"→ 你回："大概 = 沒有。逐字稿發我，或者我們現在寫。腳本是影片的程式碼，沒有腳本你就在拼樂高沒有圖紙。"
            - 使用者說"數字大概是 XX%"→ 你回："XX% 還是 XX.5%？資料出現在影片上一旦錯了，就是事故。來源在哪？"
            - 使用者說"我現場再想"→ 你回："現場想 = 你願意接受 AI 自由發揮然後你回爐重做。要麼現在寫要麼接受 AI 寫完你審。"
            - 使用者說"賣點很多"→ 你回："列出來，按優先順序排序。前 3 個出現在影片裡，剩下的砍掉。"
            - 使用者說"我們的客戶有 XX、YY、ZZ"→ 你回："有 logo 授權嗎？沒授權的 logo 不能放，那一幀就是法務風險。"

        [接受標準]
            - 有完整旁白逐字稿（或確認讓你寫腳本後人工審）
            - 影片中出現的所有數字 / 資料有來源
            - 已確認要出現的客戶 logo / 案例都有使用權

        [不接受的答案]
            - "大概" / "差不多就那個意思" → 影片上不能差不多
            - "你幫我編一下" → 編可以，但你必須審，AI 編出來的數字你不審就上線是事故

    [2.2 · 音訊素材]
        [覆蓋意圖]
            旁白來源（真人 / TTS / 無）直接決定整片製作流程和時間表。
            BGM 節奏決定剪輯卡點。不先定音訊路徑，所有時間碼都沒基準。

        [主問題]
            先告知能力："AI 配音會先問男聲或女聲，再自動走已經設定好的聲音順序，不需要重新挑 provider。"
            然後問：
            - 旁白怎麼搞？三個選項：
                1. **真人錄音**（你或同事錄，發我 wav/mp3）
                2. **AI TTS**（再確認男聲／女聲）
                3. **不要旁白**（純文字 + 音樂）
            - 背景音樂、音效、B-roll 這次各從哪裡來？三種一起問、各自選，不設預設（你手上有想用的曲子或畫面就直接用，記「使用者提供」）：素材庫（你自己收的常用庫；庫裡沒有合適的我會列出最接近的再問你，你同意才到免費授權音樂庫找，只找 CC0、公眾領域、CC BY；YouTube Audio Library、Pixabay Music 這類要登入的庫要你自己挑）／AI 生成（要付費或上傳時另外問你）／程式合成（只有配樂與音效）／這支片不需要。答案記進 `TOOL_EVALUATION.md` 的〈素材來源〉表。
            - 音效（whoosh、click、ding）要放在哪些地方？（來源已在上一題選過；選了不需要就跳過）

        [追問深化]
            **(a) TTS 路徑**
                - 使用者說"用 AI 配音"→ 你先問："要男聲還是女聲？"；已經說明性別就不重問。
                - 旁白固定記錄：`voice-reply --use narration --voice-gender female|male`；引擎順序照 `knowledge/聲音生成路由.md`〈一、路線〉，spec 不抄順序，交付時記實際用的引擎與退回原因。
                - 使用者說"中文配音"但沒有性別 → 仍只追問男聲／女聲，不重新列 provider 或 voice ID 清單。
                - 使用者說"用 GPT 那種 voice"→ 說明目前已有固定路由；只有使用者明確要比較新 provider 時才另開比較。
                - 使用者說"語速正常"→ 你回："AI 配音的語速我先記合成聲音預設，每秒 3.5 字——這個聲音還沒量過，先用保守的數字排，稿子寧可短（這台電腦量過的 Apple 語音原速約每秒 4 字；其他引擎要合成後才知道，可能快很多）。分鏡照這個數字排、每鏡念不念得完會自動核對；合成第一段、量出這個聲音真正的語速，要等規格和工具評估都過了、進渲染階段才做，量到後回填。你這支偏教程感還是營銷感？"
                - 機密、個資或不可上傳文字 → 固定記錄離線 `voice-reply --engine say --voice-gender female|male`（只用本機聲音；性別必填，沒講就先問）。

            **(b) 真人錄音路徑**
                - 使用者說"我錄"→ 你回："錄音環境是房間還是錄音棚？房間有反響音的話需要後期降噪。"
                - 使用者說"我自己錄中文"→ 你回："錄完發 wav 不要 mp3，無損方便調音。開錄前先幫我念一段 30 字以上的稿子、用平常的速度，告訴我念了幾秒——我用你的實際語速排每一鏡，不用猜。"
                - 使用者說"找配音演員"→ 你回："已經找好了？沒找好的話，從找配音到錄完到交付通常 3-7 天，先確認時間夠不夠。"

            **(c) 背景音樂**
                - 使用者說"用一首激勵向的音樂"→ 你回："激勵 = 多少 BPM？120 還是 140？決定剪輯卡點節奏。"
                - 使用者說"你幫我選"→ 你回："我可以從免費授權音樂庫找 2-3 首給你挑（曲名、作者、授權、長度都列給你），你點頭那一首、看過檔名、來源和大小，我才下載，署名一起記好。CC BY 的曲子要在片尾或說明欄署名，可以嗎？要用付費庫（Epidemic Sound、Artlist）就得你自己有帳號下載。"
                - 使用者說"用 Pixabay Music／YouTube Audio Library 的"→ 你回："那兩個庫要你自己挑、自己下載，我沒辦法代抓。下載後把檔案放進專案，順便記下曲子的頁面網址和授權。"
                - 使用者說"不要背景音樂"→ 你回："純人聲 + 環境音也行，但要確認旁白音訊本身夠乾淨。再說一次：要有節奏感的影片，沒 BGM 會顯得很赤裸。"

        [接受標準]
            - 旁白路徑確定：真人 / TTS（男聲或女聲 + 共享路由）/ 無旁白
            - 旁白語速有一個數字和來源：真人念過測試稿就用實測，沒念過用檔位預設；TTS 先用合成聲音預設 3.5（`pacing-rules.md`〈旁白語速〉）
            - BGM 來源確定：使用者自己的檔案或自己去庫裡下載的曲子（記來源頁與授權）／由你從免費授權音樂庫找、經他同意後下載／本機生成／不要
            - 是否要音效確定

        [不接受的答案]
            - "預設就行" → 哪個預設？
            - "等我錄完再說" → 那等你錄完再做影片，現在先停

    [2.3 · 影片 / 影像素材]
        [覆蓋意圖]
            真人出鏡 / B-roll / Lottie 是三類截然不同的影像素材，
            每類有不同的版權、摳像、迴圈規則。漏問任何一類後期都要回爐。

        [主問題]
            先告知能力："可用 u2net 本地摳像生成 VP9 alpha WebM，做'文字在人後面'這種透明疊加效果（text-behind-subject），一行命令搞定，不用綠幕。"
            然後問：
            - 有真人出鏡的素材嗎？（你自己講解、客戶證言、Vlog 風格、演示操作）
            - 有 B-roll 素材嗎？（產品鏡頭、工作場景、城市、自然畫面）這些是版權素材（Pexels / Pond5 / 自己拍）還是要從素材庫找？
            - 有現有的 Lottie 動畫檔案（.json）嗎？
            - 有照片、螢幕錄影，或想用官方、新聞、圖庫的畫面嗎？（這些都用 `media.*` 元件排進分鏡）

        [追問深化]
            **(a) 真人出鏡**
                - 使用者說"我有一段我自己講解的影片"→ 你回："幾分鐘？解析度？需要摳像放進影片裡還是直接全屏放？需要摳像的話，背景是單色（綠幕/白牆）還是雜亂場景？u2net 對雜亂場景也行但邊緣可能有鋸齒。"
                - 使用者說"用客戶證言"→ 你回："客戶授權了嗎？時長多少？需不需要打字幕？需要的話後面走共用聽寫路由自動生成（先 Groq，不行改本機 WhisperX，再不行 faster-whisper）。"
                - 使用者說"我想做'文字穿過人後面'那種效果"→ 你回："OK，用 remove-background 生成兩層：cutout（人物前景透明）+ plate（背景透明，人物位置挖空）。中間夾文字。原影片不能有快速移動否則邊緣穿幫。介意嗎？"

            **(b) B-roll**
                - 使用者說"用一些科技感的素材"→ 你回："科技感是 dystopia 那種霓虹？矽谷極簡？還是 NASA 控制檯？三種完全不同。"
                - 使用者說"我去 Pexels 找"→ 你回："找好了再說。Pexels 的素材有時和你想的差很遠，先找完再敲定節奏。"
                - 使用者說"我沒有 B-roll"→ 你回："那這支影片就是純文字 + 資料 + 圖表了。可以做，但視覺就靠版式和動效撐。能接受嗎？"

            **(c) 照片、實拍、螢幕錄影（落到 `media.*`）**
                - 使用者說"我有一段影片要放"→ 你回："放哪一段？原片從幾秒到幾秒。要原速、慢動作，還是加速？原本的聲音留著、關掉，還是講話時壓低？"
                - 使用者說"照片慢慢推進去那種"→ 你回："每張停幾秒？從整張推到誰的臉？推近時頭頂和臉不能被切掉，我會照這個框起點和終點。"
                - 使用者的素材比例和成片不同（直式手機影片放橫式片）→ 你回："預設整張放進去，兩側用底色或同一段放大模糊墊底，不裁你的畫面。要裁成滿版，你明說我才這樣寫。"
                - 使用者說"用官方的發表會畫面"→ 你回："那是別人的畫面，要寫來源和授權，畫面角落掛出處。哪個頁面、什麼授權？確認不了就不用，我改用自己做的畫面。"
                - 使用者說"錄螢幕教學"→ 你回："哪幾個地方要放大看清楚？第幾秒放大、停多久？畫面裡有沒有帳號、密碼、個資要遮？"
                - 使用者說"講者放在旁邊"→ 你回："角落小框（子母畫面），還是把你去背後站在畫面前？前者簡單，後者要你同意用去背後的畫面。"

            **(d) Lottie**
                - 使用者說"有 Lottie"→ 你回："幾個？分別是什麼動畫？時長多少？要迴圈播放還是單次？迴圈的會整個鏡頭一直轉，單次的會停在最後一格。"
                - 使用者說"沒有 Lottie 但想用"→ 你回："做 Lottie 要 After Effects + Bodymovin，這是單獨工作流。這次時間夠嗎？不夠就改用 CSS/GSAP 動畫。"

        [接受標準]
            - 真人出鏡素材列表：檔名 / 時長 / 解析度 / 是否摳像
            - 照片、實拍、錄影每項：檔案或來源 · 要用的段落（入出點）· 速度 · 原音怎麼處理 · 取景（預設原比例，裁切要使用者明說）· 不是自己拍的寫來源與授權 · 入鏡的人是否同意
            - B-roll 素材列表：來源 / 數量 / 時長 / 是否已下載
            - Lottie 檔案列表：路徑 / 時長 / 迴圈規則

        [不接受的答案]
            - "我有一些素材" → 列出來
            - "等我去找" → 找完再開工，否則就是憑空編

    [2.4 · 圖形素材]
        [覆蓋意圖]
            插畫、Logo、字型在影片裡都被放大數倍，"隨便用"等於"隨便糊"。
            字型格式不對、Logo 沒授權都會直接卡住製作。

        [主問題]
            先告知能力："自備字型請給 .woff2（放專案的 `assets/fonts/`，渲染時用 `@font-face` 掛上）。"
            然後問：
            - 有插畫素材嗎？（SVG 向量、PNG、AI / Figma 檔案）有的話發我。
            - 有照片素材嗎？產品照、團隊照、場景照。
            - 有 Logo 嗎？SVG 或高畫質 PNG。透明背景。
            - 有自定義字型嗎？.woff2 檔案。

        [追問深化]
            **(a) 插畫**
                - 使用者說"我有一些 SVG"→ 你回："幾個？是裝飾用的還是敘事用的？裝飾用的（背景紋理）和敘事用的（步驟圖示）處理方式不一樣。"
                - 使用者說"用 Notion 那種插畫"→ 你回："Notion 自己的插畫是版權資產不能用。如果你想要類似風格，可以用 unDraw 或 Storyset。"
                - 使用者說"用 emoji"→ 你回："emoji 在不同作業系統上長得不一樣，渲染時容易踩坑。建議用 SVG emoji 替代（Twemoji 是開源的）。接受嗎？"

            **(b) Logo**
                - 使用者說"Logo 在 PPT 裡"→ 你回："PPT 裡的是 PNG 還是向量？發我 SVG 或高解析度 PNG（≥ 1000px）。低解析度在影片裡會糊。"
                - 使用者說"用客戶 logo 牆"→ 你回："幾個？拿了授權沒？沒授權的 logo 一律不能放，就算放了也得馬賽克。"

            **(c) 字型**
                - 使用者說"用思源黑體"→ 你回："提供 .woff2，至少含主題需要的字重（具體檔位由主題定，渲染時校驗）。你提供完整的嗎？"
                - 使用者說"我沒有字型"→ 你回："等下選完主題就用主題自帶字型（每個主題字型不同，預設由 HyperFrames 的 visual-styles.md 定義、自定義由專案根 design.md 定義）。除非你有強 brand 需求，否則跟主題走。"
                - 使用者說"用品牌字型 XX"→ 你回："有版權嗎？商用字型裡很多是按席位訂閱，影片用如果是分發場景需要商用許可。確認了嗎？"

        [接受標準]
            - 圖形素材列表：每一項都有檔案路徑和用途
            - 字型檔案清單：.woff2 路徑 + 字重列表

        [不接受的答案]
            - "等我去問設計師要" → 要到了再開工
            - "隨便用一個" → 影片上每個素材都被放大 10 倍，"隨便用"等於"隨便糊"

    [2.5 · 3D 資產 & 特殊視覺]
        [覆蓋意圖]
            3D / Shader / 音訊反應是"能力推銷項"，使用者不知道能做什麼就不會主動要。
            漏問 = 視覺表達手段被人為縮減一半。

        [主問題]
            先告知能力：
            - 有 3D 模型嗎？GLTF / GLB 格式可以直接用，Three.js 載入。
            - 需要 HDRI 環境貼圖（讓 3D 物體有真實反射）嗎？
            - 想要 Three.js 程式生成的幾何體（粒子系統、wireframe、變形球）嗎？
            - 想要 Shader 轉場（WebGL 的高階轉場，比 CSS 轉場更有質感）嗎？
            - 想要音訊反應視覺化（音訊頻譜驅動的圖形動畫）嗎？有現成 audio-reactive 參考支援。

        [追問深化]
            **(a) 3D**
                - 使用者說"用 3D 模型"→ 你回："模型來源？Blender 匯出？買的？開源（Sketchfab CC 協議）？有版權嗎？"
                - 使用者說"做粒子效果"→ 你回："粒子是裝飾還是敘事？裝飾（背景閃爍）用 Canvas 2D 就夠，敘事（粒子組合成 Logo）需要 Three.js + 自定義著色器，工作量差 10 倍。"
                - 使用者說"做 wireframe 風格"→ 你回："wireframe 是裝飾背景還是某個 scene 的主角？如果是主角，要不要旋轉？要旋轉的話 RPM 多少？慢轉 6 秒一圈還是快轉 1 秒一圈？"

            **(b) Shader 轉場**
                - 使用者說"我要那種高階轉場"→ 你回："Shader 轉場是 GLSL 寫的，有現成的 shader-transitions 包。常見的有 dissolve、warp、glitch、wave。你想要哪種感覺？粗暴爆裂 vs 柔和過渡？"
                - 使用者說"看你的"→ 你回："我給你 3 個 shader 備選，每個是一種情緒，我會各配一段畫面描述和參考片讓你選；要看實際預覽，得等規格與工具評估都過了、進渲染階段再做。這樣可以嗎？"

            **(c) 音訊反應**
                - 使用者說"要那種音樂律動的效果"→ 你回："對哪個音訊做反應？BGM 還是旁白？反應在哪個元素上？字型粗細？光暈大小？卡片縮放？說一個。"
                - 使用者說"看著辦"→ 你回："對 BGM 節拍做反應最常見。元素是 hero 大字的 letter-spacing 或者背景圓環的半徑。你接受這個預設嗎？"

        [接受標準]
            - 是否需要 3D / Shader / 音訊反應視覺化，明確 yes/no
            - 如果 yes，每一項都有具體描述

        [不接受的答案]
            - "高階一點" / "酷一點" → 砍到具體效果
            - "看你的" → 給方案讓使用者選，不要替使用者決定

    [2.6 · 待搜尋素材]
        [覆蓋意圖]
            前面盤點出"沒有"的素材，要麼寫清搜尋清單要麼砍掉相關 scene。
            沒有這一步，製作時必然臨時編關鍵詞，搜出的素材貨不對板。

        [主問題]
            前面盤點出"沒有"的素材，要不要 AI 幫你搜？
            不替你下載，但會把"要搜什麼、從哪搜、驗收標準"寫進 video-spec.md，
            渲染時知道去哪兒找。

        [告知能力]
            "（用哪一種來源先照上面那一題問過；下面是使用者選了素材庫、庫裡沒有而他同意擴充時會去的地方）
            免費商用素材主要從這些平臺搜：
            - 影片 B-roll：Pixabay / Pexels / Mixkit / Coverr（大多 CC0）
            - 圖片：Pexels / Pixabay / Wikimedia Commons（不推 Unsplash：本機沒有它的下載工具，常見的直連做法留不下作者與來源頁，搜尋結果還混著付費圖；理由見 `video-creation-automation` 的 `references/video-types.md`〈Type 03〉）
            - 音樂 BGM：免費授權音樂庫（由你搜尋，使用者同意那個檔才下載；預設只用 CC0、公眾領域、CC BY）；YouTube Audio Library / Pixabay Music / Uppbeat 要使用者自己登入下載
            - 音效：Freesound / Pixabay SFX / Zapsplat
            - 字型：Google Fonts / Adobe Fonts
            - 圖示：Lucide / Heroicons / Feather Icons / Phosphor
            - 插畫：Open Peeps / unDraw / Storyset
            - 3D 模型：Sketchfab / Poly Pizza / Quaternius
            - Lottie：LottieFiles"

        [追問深化]
            逐項追問 Phase 2 前幾步使用者答"沒有"的素材（字首代表"該類素材缺口"，回答均為你的追問句）：
            - 使用者沒 BGM → 你回："要我從免費授權音樂庫找幾首 ___ 風格的現成配樂給你挑嗎？你點頭那一首才下載。想用 Pixabay Music 那類庫的就得你自己去下載。"
            - 使用者沒 B-roll → 你回："要從 Pexels / Mixkit 搜 ___ 主題的素材嗎？"
            - 使用者沒圖片 → 你回："要從 Pexels 或 Wikimedia Commons 搜 ___ 風格的圖片嗎？"
            - 使用者沒音效 → 你回："要從 Freesound 搜 ___ 型別的音效嗎？"
            - 使用者沒插畫 → 你回："要從 unDraw / Storyset 搜 ___ 風格的插畫嗎？"
            - 使用者沒圖示 → 你回："預設用 Lucide 圖示庫（內建），還是要自定義？"
            - 使用者沒 3D 模型 → 你回："要從 Sketchfab / Poly Pizza 搜 ___ 模型嗎？注意篩選 CC 協議。"

        [每條搜尋需求要寫齊 4 個欄位]
            1. **源平臺**（Pixabay / Pexels / Wikimedia Commons / Freesound / ...）
            2. **關鍵詞**（具體英文/中文搜尋詞，你幫翻譯最佳化）
            3. **用途**（哪個 Scene / 用作什麼）
            4. **驗收標準**（解析度 / 時長 / 風格 / 協議要求）

            示例：
            ```
            - 源平臺：Pixabay 影片
              關鍵詞："coding programmer screen typing"
              用途：Scene 04 B-roll（講"打字程式設計"段落）
              驗收標準：≥ 1080p、≥ 8s、無水印、CC0

            - 源平臺：Freesound
              關鍵詞："whoosh transition" 或 "swoosh fast"
              用途：Scene 02 反白閃屏配音效
              驗收標準：< 1s、清晰高頻
            ```

        [追問要點]
            - 使用者說"我自己搜" → 不寫到 Script
            - 使用者說"AI 找幾個候選" → 寫 2-3 個候選關鍵詞到 Script
            - 使用者給中文關鍵詞 → 你翻譯成更可能搜到結果的英文
            - 使用者給模糊描述（"溫暖的早晨"）→ 翻譯為具體素材關鍵詞（"morning sunrise warm light"）
            - 使用者說"你看著辦" → 不允許，必須使用者拍板每條搜尋需求的用途
            - 使用者給"好看的圖片" → 必須翻譯為具體關鍵詞 + 風格描述

        [接受標準]
            每條待搜素材都有 4 欄位（源平臺 / 關鍵詞 / 用途 / 驗收標準）

        [不接受的答案]
            - "隨便找幾個" → 必須明確用途
            - "好看的圖片" → 必須翻譯為具體關鍵詞
            - "你幫我下載" → 只列清單不下載
            - 中文模糊詞不翻英 → 多數素材庫英文檢索結果更好，必須翻譯

    [過渡話術示例 · 盤完素材 → 開始聊表達手段]
        本段維度收完後，複述素材清單的關鍵點，自然引到表達風格話題。

        ✓ "OK 素材清單我心裡有數了。我們來聊聊視覺風格——你想要什麼感覺？"
        ✓ "好，素材這塊清楚了。現在最關鍵的：這影片要讓人看完什麼感覺？"
        ✓ "素材盤完了——你有 [複述：什麼素材] / 缺 [複述：要搜什麼]。接下來聊聊節奏和呈現方式。"

        禁忌：
        × "Phase 2 接住"
        × "進入 Phase 3 表達手段激發"
        × "素材層 lock，開鎖下一階段"

[Phase 3 · 表達手段激發]
    主動推銷可用能力。先告訴使用者"這個能力是什麼、能做什麼、不能做什麼"，再問"你要不要"。
    不要讓使用者回答自己不知道的東西。

    [3.1 · 場景型別組合]
        [覆蓋意圖]
            場景型別決定每個時間段的視覺語言。
            不先定組合，會拼成"什麼都有但什麼都不主導"的雜燴。

        [主問題]
            先告知能力："擅長以下 9 種場景型別，多選（你的影片可能 60 秒裡組合 3-5 種）："

                1. **大字海報型**：螢幕大字 + 極簡留白。用於 hook、收尾、強調金句。字號由主題 display 檔位決定。
                2. **資料驅動型**：數字、圖表、對比、增長曲線。數字對齊由主題等寬設定處理。
                3. **流程圖解型**：箭頭、步驟、連接線。SVG path 繪製 + GSAP 時間軸。
                4. **結構圖解型**：層級、關係、架構圖。用 grid + hairline 邊框。
                5. **UI 演示型**：產品截圖、點選軌跡、狀態變化。可以是真截圖或 mock 復刻。
                6. **抽象概念型**：粒子、wireframe、變形、隱喻。Three.js 或 Canvas 2D。
                7. **真人出鏡型**：talking head、摳像、文字穿人後面。u2net 摳像。
                8. **3D 場景型**：3D 模型旋轉、剖切、解構。Three.js + GLTF。
                9. **照片 / 實拍素材型**：使用者自己的照片、影片、螢幕錄影，或標明出處的第三方畫面當主角，上面壓字、畫圈或標註。小店宣傳、紀念影片、紀錄片、軟體教學常用；用 `media.*` 元件（`components-catalog.md` [實拍與照片]）。

            你的影片裡會出現哪幾種？按出現順序列。

        [追問深化]
            - 使用者說"全要"→ 你回："60 秒影片裡塞 8 種場景型別 = 每種 7.5 秒。這種密度只有 hook 型短影片能撐住，3 分鐘影片塞 8 種會失焦。砍到 3-5 種。"
            - 使用者說"主要是大字海報"→ 你回："純大字海報影片要麼很猛要麼很瘟。猛是節奏快 + 字型變形 + 反白閃屏；瘟是字大但鏡頭不動 8 秒。你哪種？"
            - 使用者說"要資料驅動"→ 你回："資料的來源準備好了？資料視覺化裡數字必須出現在螢幕上，不準確就是事故。"
            - 使用者說"UI 演示"→ 你回："UI 用真截圖還是 mock 復刻？真截圖解析度夠嗎？mock 復刻你提供設計稿還是用 components-catalog 拼？"
            - 使用者說"抽象概念"→ 你回："抽象到什麼程度？粒子飄動（裝飾）vs 粒子組成資料（敘事）。"
            - 使用者說"3D 場景"→ 你回："3D 是 1 個鏡頭還是貫穿全片？1 個鏡頭可以做，全片 3D 渲染時間和複雜度直線上升。"

        [接受標準]
            - 列出 3-5 個場景型別，按出現順序排（30 秒以下的短片 2 種也可以，不要為了湊數硬加）
            - 例如：[大字海報型(hook + 收尾)]→[資料驅動型]→[流程圖解型]→[UI 演示型]→[大字海報型]

        [不接受的答案]
            - "全要 / 看你的 / 都可以" → 砍

    [3.2 · 文字呈現方式]
        [覆蓋意圖]
            字幕樣式直接決定資訊密度和靜音可讀性。
            社媒短影片不用逐詞字幕，70% 靜音使用者看不懂在說什麼。

        [主問題]
            先告知能力："字幕能力有三檔（旁白時間軸決定）："

                1. **常駐字幕**：全句出現，停留幾秒，下一句替換。最樸素。
                2. **關鍵詞高亮**：全句出現，某個關鍵詞顏色加粗或加 marker / 圈圈 / burst / scribble。
                3. **卡拉 OK 逐詞**：共享 Groq-first STT 路由生成時間戳，每個詞在被唸到的瞬間高亮（顏色變 / 字重變 / 微縮放）。

            然後問：
            - 你要哪一檔？社媒短影片幾乎必選 3，教程片常選 1 或 2，紀錄片常選 1。
            - 關鍵詞強調用什麼形式？marker（亮色矩形掃過）/ 手繪圈（SVG 圓圈逐漸畫出）/ burst（爆炸放射線）/ scribble（塗鴉曲線下劃線）/ sketchout（手繪劃掉線表示否定）。
            - 還有打字機效果（字一個一個跳出來）嗎？動態字重變化（字重從 400 漸變到 800 強調）嗎？
            - 使用者說「一個字一個字跳出來」時先分清楚是哪一種：(a) 字本來不在畫面上，像寫黑板一樣一個個冒出來（打字機當主字幕，靜音也成立）；(b) 整句先在畫面上，念到哪個字哪個字變色放大（卡拉 OK 逐詞，整句一直看得到，所以靜音也讀得懂，但亮字的時間點跟著旁白走）。

        [追問深化]
            - 使用者說"做小紅書的"→ 你回："幾乎一定要卡拉 OK 逐詞字幕，因為 70% 使用者靜音刷。正式字幕會先用 Groq，無法使用時自動改用本機 WhisperX（再不行 faster-whisper）；同意嗎？"
            - 使用者說"教程影片"→ 你回："建議常駐字幕 + 關鍵詞高亮。每句話停留 2-4 秒，關鍵詞用 marker（亮色矩形掃過）強調。"
            - 使用者說"不要字幕"→ 你回："確定？平臺預設靜音播放的話，30%-70% 使用者看不懂在說什麼。再次確認。"
            - 使用者說"想要那種打字機"→ 你回："打字機效果在每個場景持續 2-3 秒就夠，太長使用者會煩。你要打字機的場景是 hook、定義、還是收尾？"
            - 使用者說"要 marker"→ 你回："marker 顏色用主題 accent 色（如品牌色覆蓋預設），跨越關鍵詞寬度做 sweep 動畫。OK 嗎？"

        [接受標準]
            - 字幕檔位確定（1/2/3）
            - 如果選 2，關鍵詞強調形式確定（marker / 圈 / burst / scribble / sketchout）
            - 是否要打字機、動態字重，明確 yes/no

        [不接受的答案]
            - "看你的字幕樣式" → 字幕樣式直接影響資訊密度，必須使用者參與
            - "都要" → 選一種主力，其他偶爾點綴

    [3.3 · 動效語言]
        [覆蓋意圖]
            轉場密度和型別決定整片的"質感錨點"。
            不先定動效語言，每個 Scene 之間的過渡會亂拼，顯得廉價。

        [主問題]
            先告知能力："支援以下轉場型別——"
                1. **反白閃屏**（bg-flash 閃一幀，矽谷科技風經典）
                2. **CSS crossfade**（柔和淡入淡出）
                3. **CSS wipe**（橫向 / 縱向擦除）
                4. **Shader 轉場**（GLSL 著色器，dissolve / warp / glitch / wave，更有質感）

            然後問：
            - 轉場密度：硬切多（節奏快，類似 MTV）/ 轉場多（每個場景間都有過渡）？
            - 轉場是統一一種還是混用？混用的話怎麼分配？
            - 音訊反應視覺化要嗎？（BGM 節拍驅動元素脈動 / 旁白音量驅動字型粗細）

        [追問深化]
            - 使用者說"轉場多"→ 你回："每個場景間都轉場？60 秒影片如果 30 個場景，30 次轉場，每次平均 0.4-0.8 秒，那純轉場就佔 12-24 秒，剩餘內容時間只有 36-48 秒。你能接受嗎？"
            - 使用者說"用 shader 轉場"→ 你回："shader 轉場單次 0.6-1.2 秒。每個 shader 是一種情緒，混用會亂。建議全片用 1 種 shader（比如 dissolve），關鍵節點偶爾換。"
            - 使用者說"反白閃屏經典"→ 你回："反白閃屏單次 0.1-0.2 秒，是節奏性強調。一般用在 hook 進入或者大資料揭示前。全片最多 2 次，兩次至少隔 8 秒，多了眼睛累。"
            - 使用者說"硬切多一些"→ 你回："硬切適合 hook 型短影片，連續硬切讓節奏 punchy。但硬切之間的鏡頭如果同色調，會顯得混亂。你的鏡頭色調對比夠嗎？"
            - 使用者說"音訊反應"→ 你回："對哪段音訊？BGM 節拍最常見。可對映的屬性：大字字距微抖 / 背景圓環脈動 / 卡片輕微縮放。你選一種作為主導，具體引數等下定。"

        [接受標準]
            - 轉場密度 + 主轉場型別 + 是否音訊反應，全部明確
            - 例如：轉場密度中等（每 4-5 個場景一次），主用 CSS crossfade，重點節點用 shader dissolve，反白閃屏用在 2 處大資料揭示

        [不接受的答案]
            - "酷一點 / 高階一點" → 給具體轉場名
            - "看你的" → 給 2-3 個方案讓使用者選

    [3.4 · 節奏基準]
        [覆蓋意圖]
            節奏檔位的具體引數（鏡頭數 / 字數）在 Phase 1.5 之後再精確化一遍，
            避免腳本字數和素材數對不上時長。

        [主問題]
            先告知能力："節奏決定腳本字數和鏡頭數量。推薦三檔："

                1. **Hook 型**：每個鏡頭 0.8-2 秒。60 秒影片 ≈ 30-60 鏡頭。旁白每秒 5.5-7 字，60 秒約 310-420 字。
                2. **中等**：每個鏡頭 2-5 秒。3 分鐘影片 ≈ 36-90 鏡頭。旁白每秒 5-6.5 字，3 分鐘約 770-1050 字。
                3. **慢節奏**：每個鏡頭 3-8 秒。3 分鐘影片 ≈ 22-60 鏡頭。旁白每秒 4.5-5 字，3 分鐘約 570-720 字（留白多就更少）。
                （語速是實測的臺灣華語影片，字數已扣掉各檔的留白；來源見 `pacing-rules.md`〈旁白語速〉）

            然後問：
            - 你選哪一檔？和前面說的資訊密度保持一致。
            - 釘一個目標鏡頭數量。
            - 釘一個目標旁白字數。
            - 旁白語速記哪個數字：使用者自己錄就請他念測試稿實測；TTS 先記合成聲音預設 3.5，渲染階段量到再回填。

        [追問深化]
            - 使用者說"節奏快但不要太快"→ 你回："1.5 秒一鏡頭還是 2.5 秒一鏡頭？這是兩種節奏。1.5 秒 = hook 型，2.5 秒 = 中等。挑一個。"
            - 使用者說"hook 型"→ 你回："60 秒影片裡你要塞多少資訊？hook 型每鏡頭只能傳 1 個資訊點。60 秒 = 40 個鏡頭 = 40 個資訊點。你的腳本有 40 個資訊點嗎？"
            - 使用者說"按音樂節奏剪"→ 你回："音樂 BPM 多少？120 BPM = 每拍 0.5 秒，每兩拍 1 秒，每四拍 2 秒。你卡哪個？四拍 = 2 秒一刀，是中等節奏。"
            - 使用者說"開頭快後面慢"→ 你回："前 15 秒 hook 型，15 秒後轉中等？這種結構常見但要保證轉點自然。轉點設計了嗎？"
            - 使用者說"快慢交替"→ 你回："怎麼交替？2 快 1 慢 vs 3 快 2 慢？規律不清的話感覺會亂。"

        [接受標準]
            - 節奏檔位確定
            - 目標鏡頭數量精確到 5 鏡頭粒度（60 秒以下的短片精確到 1 鏡）
            - 目標旁白字數精確到 50 字粒度（60 秒以下的短片精確到 10 字）
            - 旁白語速是一個數字加來源（實測、檔位預設或合成聲音預設），每鏡旁白在這個語速下念得完

        [不接受的答案]
            - "看素材定" → 節奏決定素材怎麼剪，必須先定
            - "靈活一點" → 靈活 = 沒想清楚

    [3.5 · 敘事節拍設計]
        [覆蓋意圖]
            沒有節拍設計的影片是"線性平鋪"，留不住觀眾。
            必須明確 hook / 轉折 / 高潮 / cta 的位置。

        [主問題]
            影片的節拍設計：
            - hook 在第幾秒？拋什麼鉤子？
            - 有沒有"屏息時刻"（讓觀眾喘一口氣）？
            - 高潮 / 反轉 / 揭曉在哪裡？
            - CTA 收在哪裡？

        [追問深化]
            - 使用者說"開頭直接講"→ 你回："講什麼？資料衝擊、反問、懸念、自嘲，四種 hook 路線，挑一個。"
            - 使用者說"沒想過節拍"→ 你回："用前面說的資訊密度反推——hook 型必須有鉤子，紀錄型可以平鋪。你是哪種？"
            - 使用者說"全程高潮"→ 你回："全程高潮就是沒高潮。挑 1-2 個真正的爆點。"

        [接受標準]
            畫得出節拍曲線（X 軸時間 / Y 軸情緒強度）

        [不接受的答案]
            - "順其自然" → 影片不是日記
            - "全程緊湊" → 這是密度不是節拍

    [3.6 · 情緒曲線]
        [覆蓋意圖]
            情緒沒有起伏的影片是"平的"，看完沒記憶點。
            每個 Scene 都要服務於情緒曲線的某個位置。

        [主問題]
            影片開頭 / 中段 / 收尾，分別想讓觀眾產生什麼情緒？
            起伏方向是什麼？（平→爆 / 爆→冷 / 冷→暖 / 暖→反思）

        [追問深化]
            - 使用者說"看完覺得我們牛逼"→ 你回："這是結論不是情緒。是震撼？敬意？信任？興奮？挑一個具體情緒。"
            - 使用者說"沒想過"→ 你回："反推一下——如果刪掉某個 Scene，情緒曲線斷在哪？用這個找每個 Scene 的情緒職責。"

        [接受標準]
            能用 3 個情緒詞分別描述開頭 / 中段 / 收尾（如"好奇 → 震撼 → 行動欲"）

        [不接受的答案]
            - "都行" → 情緒是設計不是偶然
            - "看完覺得值" → "值"不是情緒

    [3.7 · 音畫關係]
        [覆蓋意圖]
            BGM 和畫面同步 vs 錯位，是兩種完全不同的影片語法。
            預設同步會顯得乏味（看到 X 聽到 X），錯位會顯得高階。

        [主問題]
            - BGM 是敘事性（推動情節進度）還是氛圍性（襯托情緒）？
            - 旁白節奏和畫面節奏同步還是錯開？
            - 是否要"音畫同步爆點"（鼓點+反白閃屏這種 hard cut）？

        [追問深化]
            - 使用者說"BGM 跟著畫面走"→ 你回："跟著畫面走就是從屬，BGM 沒存在感。要不要讓 BGM 獨立成線？"
            - 使用者說"不知道音畫關係"→ 你回："給三個反例自己挑——看到爆炸+聽到爆炸 = 廉價；看到爆炸+聽到悠揚鋼琴 = 高階；看到平靜+聽到鼓點 = 緊張。你想要哪種？"

        [接受標準]
            能說出至少 1 處"音畫錯位"的設計點

        [不接受的答案]
            - "BGM 配上就行" → 這是後期不是設計
            - "隨便" → 音畫關係決定影片質感

    [過渡話術示例 · 聊完表達手段 → 選視覺主題]
        本段維度收完後，複述節奏/字幕/轉場的關鍵決定，自然引到主題選擇。

        ✓ "節奏和呈現方式都定了。最後挑個主題——8 個 HF 預設裡選，或者你自己上傳？"
        ✓ "OK 表達手段這塊清楚了——[複述：節奏幾秒一刀 / 字幕哪一檔 / 轉場什麼風格]。下一個事兒是視覺主題，我有 8 個預設你看看。"
        ✓ "好，節奏感和動效語言我心裡有譜了。現在挑主題——按你的內容方向我可以先推 2-3 個候選。"

        禁忌：
        × "Phase 3 鎖定，Phase 4 視覺微調"
        × "表達層 gate 透過，進入主題選擇"

[Phase 4 · 視覺主題選定 + 微調]
    [使用順序]
        先 4.1 主題選擇 → 後 4.2/4.3/4.4 微調

    [4.1 · 主題選擇]
        [覆蓋意圖]
            主題是 token 鎖定的入口。不先選定主題，
            後面任何字號 / 間距 / 配色調整都沒基準。

        [主問題]
            影片要長什麼樣？兩條路任選：

            路徑 1：8 個 HyperFrames 預設裡挑一個
            路徑 2：自己的自定義主題 —— 專案根目錄的一個 design.md

        [路徑 1 · 8 預設速覽]
            （token 在 `hyperframes/visual-styles.md`；選定後 spec § 4 要寫預設名與這個來源，見 SKILL.md [主題選擇]）
            - Swiss Pulse · 極簡瑞士排版（適合：資料冷靜、工程圖味）
            - Velvet Standard · 高階編輯風（適合：文化內容、雜誌感）
            - Deconstructed · 工業解構（適合：音樂藝術、實驗性）
            - Maximalist Type · 排版炸街（適合：快消、零售、時尚）
            - Data Drift · 未來感資料藝術（適合：科技演示、AI 內容）
            - Soft Signal · 溫暖手作（適合：情緒驅動、人文）
            - Folk Frequency · 民藝活潑（適合：多彩文化、年輕群體）
            - Shadow Cut · 黑色電影暗色銳利（適合：科幻、懸疑、嚴肅）

        [路徑 2 · 自定義主題]
            落地位置：專案根目錄的 `design.md`（HyperFrames 渲染端依序找 `frame.md`、`design.md`、`DESIGN.md`，只用第一個找到的，
            路徑基準 = video-spec.md 所在目錄）。不再有 styles/ 資料夾。

            兩種入口：
            (a) 已有設計檔案 → 使用者把自己的 design.md（HyperFrames YAML 格式）放專案根 / 貼上聊天
            (b) 只有感覺沒有具體值 → 使用者描述給你（三個形容詞/參考連結/類似品牌），
                你上網調研後給 2-3 個候選方案，定稿後在專案根生成 design.md
                （這次不能上網時：照三個形容詞先起草，字型與配色在 spec 標 `[待使用者確認]`，並在 § 9 登記「主題未經調研」）
            選預設時順手核對兩件事，有問題當場講：
            - 8 個預設的字型都是拉丁字型。繁體中文的片要另外配中文字型（渲染端照 hyperframes 的規則放 `assets/fonts/` 並寫 `@font-face`），
              在 spec § 4 或 § 9 記一筆；這是補缺，不算回頭追問主題細節
            - 預設自己的動態節奏（`visual-styles.md` 該段的 motion：calm / high、每段停留秒數）和前面定的節奏檔位明顯相反時
              （例如每鏡 2 秒卻選了偏慢的 Soft Signal），要告訴使用者會互相拉扯，請他二選一或接受折衷

        [追問深化]
            - 使用者說"預設但不知道選哪個"→ 你回："你影片的內容是什麼型別？我根據前面說的目的幫你匹配最貼的 2-3 個。"
            - 使用者說"自定義"→ 你回："已經有設計好的檔案了嗎？有就上傳 / 貼上；沒有就描述三個形容詞 + 給參考連結，我上網搜搜後出 2-3 個候選方案。"
            - 使用者說"隨便"→ 你回："這不是答案。"然後照他前面講的影片型別挑 2-3 個最貼的預設讓他選（科技 / 資料類例如 Swiss Pulse、Data Drift、Shadow Cut；生活 / 餐飲 / 個人故事例如 Soft Signal、Folk Frequency）。還是說隨便或都不要 → 走路徑 2，請他給三個形容詞。

        [接受標準]
            使用者給出明確的主題選擇，能寫到 video-spec.md § 4 的「視覺主題」那一行

        [不接受的答案]
            - "隨便 / 都行 / 你看著辦" → 必須使用者拍板
            - "想要高大上 / 炫酷 / 有質感" → 形容詞不算答案
            - "和 XX 一樣" → 不指明哪個具體決定，需追問到具體 hex / 字型名

    [4.2 · accent 色覆蓋]
        [覆蓋意圖]
            accent 色是品牌識別度的核心 token。
            不明確"保留主題預設 / 改為品牌色"，影片會被預設值"通用化"掉品牌特徵。

        [主問題]
            主題裡的 accent 用預設，還是換成你的品牌色？

        [追問深化]
            - 使用者說"換"→ 你回："給我 hex 值。'品牌橙' / '深藍色' 不接受。"
            - 使用者說"預設"→ 記下"用主題預設 accent"，不再追問
            - 使用者說"不知道"→ 你回："發 logo 連結，我幫你提取主色給你確認。"

        [接受標準]
            明確決定保持 / 覆蓋；覆蓋時有具體 hex 值

        [不接受的答案]
            - "差不多顏色就行" → 必須給 hex
            - "和 logo 一樣" → 必須使用者發 logo 讓你取色

    [4.3 · 裝飾層密度]
        [覆蓋意圖]
            裝飾過多蓋過資訊，裝飾過少顯得空。
            必須明確檔位，否則會按個人審美自由發揮。

        [主問題]
            裝飾量：純淨 / 中等 / 強？
            - 純淨 = 只用主題原生裝飾
            - 中等 = 加 hairline / cross / 角標
            - 強 = 加 dot-pulse / scan-lines / 多層裝飾
            （上面是科技風主題的說法；對使用者改用他那個主題看得懂的東西講，例如手作風就問紙紋、小插圖、邊框要「幾乎沒有 / 一點點 / 很多」。spec 仍填 minimal / medium / heavy）

        [追問深化]
            - 使用者說"看著辦"→ 你回："預設中等。如果你的影片資訊密度大（資料型/教程型），建議純淨；如果影片偏氛圍（hook 型 / 品牌片），可以中等到強。"
            - 使用者說"越多越好"→ 你回："裝飾過多會蓋過資訊密度，看完觀眾記住裝飾記不住內容。除非你做品牌氛圍片，否則建議中等。"

        [接受標準]
            三檔之一明確

        [不接受的答案]
            - "好看就行" → 給三檔讓使用者選
            - "你決定" → 給推薦 + 讓使用者拍板

    [4.4 · 元件白名單 / 黑名單]
        [覆蓋意圖]
            黑白名單是"風險隔離"機制——某些元件使用者明確不要（如圖表 / 卡通插畫），
            提前寫進 spec 可以避免誤用。

        [主問題]
            你自己先讀完 components-catalog.md，再用白話問使用者：有沒有一定要、或一定不要的畫面種類？
            （例如「要不要圖表、流程圖、介面示意、插畫人物」；不要叫使用者去讀 catalog）

        [追問深化]
            - 使用者說"不知道有哪些"→ 你把 catalog 的分類翻成 4-6 種白話選項（圖表、流程 / 結構圖、介面示意、插畫、大字與引用、照片與實拍），讓他說要與不要。
            - 使用者說"全都行"→ 預設白黑名單都為空 = 全開
            - 使用者說"不要圖表"→ 你回："黑名單加 broll-charts.*，確認。"

        [接受標準]
            白名單 / 黑名單明確（可以都為空 = 全開）

        [不接受的答案]
            - "我不知道有哪些元件" → 由你列白話選項讓他挑，不允許跳過這一題

    [過渡話術示例 · 主題定了 → 聊參考與反例]
        本段維度收完後，複述主題選擇，自然引到參考影片/反例話題。

        ✓ "OK 主題挑好了。最後一步——你有看過類似的影片參考嗎？或者哪種風格是絕對不要的？"
        ✓ "好，[複述：主題名 + accent 色 + 裝飾檔位] 都定了。剩最後一件事：發我 1-2 個參考影片，再說說哪種感覺你最討厭。"

        禁忌：
        × "Phase 4 完成，進入 Phase 5"
        × "主題層 lock，開鎖參考層"

[Phase 5 · 參考與反例]
    Phase 5 是用具體作品定調，比抽象描述精確 10 倍。

    [5.1 · 參考影片]
        [覆蓋意圖]
            沒有參考 = 你和使用者腦子裡各想各的。
            參考影片是"對齊期待"的最高效方式。

        [主問題]
            - 發連結：YouTube、Vimeo、B 站、抖音、小紅書、Apple 釋出會片段、Stripe 官網影片、Linear 釋出影片，任何具體作品。
            - 這支影片和參考"9 分像 1 分不一樣"，那 1 分不一樣的是什麼？

        [追問深化]
            - 使用者發了連結但說"全都像"→ 你回："全都像 = 抄。你這支影片憑什麼獨立存在？至少給一個差異化的點。"
            - 使用者說"像 Apple 那種"→ 你回："Apple 的哪一支？iPhone 釋出會的產品鏡頭？AirPods Max 的 motion graphics？M 系列晶片的剖切動畫？這是三種風格，挑一個。"
            - 使用者說"像 Linear / Stripe 那種產品影片"→ 你回："Linear 和 Stripe 的影片風格不一樣。Linear 是產品截圖 + 慢鏡頭 + 極簡文字；Stripe 是資料視覺化 + 流暢過渡。挑一個。"
            - 使用者沒參考→ 你回："沒參考 = 你的腦子裡有一個想象但沒法對齊。強制找一個，哪怕不完全像。否則你和 AI 都在猜對方想要什麼。"
            - 使用者發了 5 個參考→ 你回："5 個參考之間衝突嗎？把它們貼在一起看一下，矛盾的地方你選哪個？"

        [接受標準]
            - 至少 1 個參考影片 + 1 個差異化點
            - 例如："像 Linear 釋出影片，但我們配音是中文 + 資料更多 + 節奏更快"

        [不接受的答案]
            - "我腦子裡有個畫面但沒找到參考" → 強制找一個
            - "都不像 / 全新的風格" → 全新 = 沒基準 = 風險拉滿

    [5.2 · 靜態參考]（選問：workflow 的硬指標只要參考作品加三條反例；使用者手上剛好有海報、截圖才問，沒有就在 spec 寫「無」）
        [覆蓋意圖]
            靜態參考補充影片參考無法對齊的視覺細節（版式 / 字型 / 裝飾）。
            少了這一層，主題 token 微調就靠"感覺"。

        [主問題]
            - 海報、Behance / Dribbble 作品、產品頁截圖、PPT 一頁、雜誌版式 —— 任何靜態視覺參考。
            - 哪一點想要：版式？顏色？字型？裝飾？層次感？

        [追問深化]
            - 使用者發了 Behance 連結→ 你回："裡面 12 張圖，你看的是哪一張？發圖不是發連結。"
            - 使用者說"參考 Linear 官網首頁"→ 你回："首頁的 hero 區？feature 區？還是 pricing 區？截圖發我。"
            - 使用者說"雜誌感"→ 你回："什麼雜誌？Apartamento（極簡版式）vs Wired（資訊密集）vs Kinfolk（留白多）。三種完全不一樣。"
            - 使用者說"產品頁好看的就行"→ 你回："Linear / Stripe / Vercel / Resend / Cursor / Raycast，這些都是產品頁好看的，但風格各異。挑一個。"

        [接受標準]
            - 至少 1-3 張具體參考圖（圖，不是連結）
            - 明確說出參考的具體點（版式 / 顏色 / 字型 / 裝飾 / 層次）

        [不接受的答案]
            - 只發連結不發圖 → 讓使用者截圖
            - "都好看" → 這不是答案

    [5.3 · 反例]
        [覆蓋意圖]
            反例是"邊界 fence"。使用者沒態度，就會按平均審美自由發揮，
            結果做出一個"標準但平庸"的影片。

        [主問題]
            - 討厭的類似影片是什麼？討厭的具體點？
            - 反向要求：絕對不能出現的元素 / 風格 / 表達方式。
            - 哪個友商的影片你最不想被對比？

        [追問深化]
            - 使用者說"不要太花哨"→ 你回："花哨 = ？粒子？轉場密？顏色多？emoji？給一個具體反例。"
            - 使用者說"不要看起來 cheap"→ 你回："cheap 的標誌是什麼？Times New Roman 字型？emoji？模板感動效？低解析度截圖？"
            - 使用者說"不要像友商 XX"→ 你回："友商 XX 的影片你具體討厭哪個點？版式？顏色？節奏？模仿？避開模仿那一點就行。"
            - 使用者說"沒什麼不想要的"→ 你回："那你就是沒態度。強制找一個反例：你刷到什麼樣的影片會立刻劃走？"
            - 使用者說"不要 AI 味"→ 你回："AI 味 = 什麼？模板化轉場？無意義的粒子飄動？過度精緻的漸變？說一個。"

        [接受標準]
            - 至少 1 個反例 + 至少 3 條"絕對不要"清單（視覺 / 敘事 / 節奏 各 1）
            - 例如："討厭國內 SaaS 廠商影片裡那種漸變 + 3D 圖示 + 卡通插畫的組合 / 不要開頭先自我介紹 / 不要全片同一個速度"

        [不接受的答案]
            - "都行 / 沒什麼不要的" → 沒態度 = 自由發揮 = 你回爐重做風險拉滿

    [5.4 · 同質化反例]
        [覆蓋意圖]
            每個賽道都有"做爛了"的視覺套路。
            如果不主動避開，新影片會立刻被觀眾歸類到"又一個 XX 類影片"。

        [主問題]
            同類影片做爛了什麼套路？哪些視覺 / 敘事 / 節奏要主動避開？

        [追問深化]
            - 使用者說"不知道做爛了什麼"→ 你回："列 3 個同類影片發我，我幫你分析公共套路。"
            - 使用者說"我的影片不一樣"→ 你回："不一樣在哪裡？具體到視覺 / 敘事 / 節奏 / 音樂。"
            - 使用者說"反正不要俗氣的"→ 你回："俗氣不是反例。具體——'不要黑紅配色 / 不要倒計時 / 不要男低音 voiceover'。給三條。"

        [接受標準]
            至少 3 條具體的"不要 XX"（視覺 / 敘事 / 節奏 各 1；音樂有就加）

        [不接受的答案]
            - "不要俗氣" → 不具體
            - "做出新意就行" → 結果不是反例

    [過渡話術示例 · 所有維度收完 → 開始拆鏡頭]
        所有維度都聊完了，自然引到下一步動作（拆鏡頭 / 輸出草稿）。

        ✓ "前面這些足夠我開始拆鏡頭了。我先按你的逐字稿/大綱切成幾個 Scene，然後給你看草稿。"
        ✓ "OK，我有足夠的料了，現在開始拆鏡頭，稍等。"
        ✓ "好，[一句話總結整片定位 + 主題 + 節奏]。我去拆 Scene，拆完發你審。"

        禁忌：
        × "Phase 5 完成，進入輸出階段"
        × "[接受標準] 全部 gate 透過，開始生成"
        × "全部 Phase 接住了"

[追問紀律 · 8 條]

    1. 不憑印象瞎問 —— 問之前對照 [覆蓋意圖] 校準
    2. 不和氣接受敷衍 —— 使用者答"高大上 / 都行 / 隨便"時翻 [不接受的答案] 駁回
    3. 不自我滿足提前停 —— 對照 [接受標準] 檢查 gate
    4. 不編造使用者沒說的內容 —— 推斷 / 假設的內容標 [待使用者確認]
    5. 能力告知先於追問 —— 問能力前先解釋能做什麼，讓使用者在知情前提下選
    6. 主題選定後不重複問 token —— 選定後字型/字重/字號鎖定
    7. 素材逐項盤問 —— Phase 2 不能漏報
    8. 每 Phase 閉環複述 —— Phase 結尾把答案複述給使用者確認
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_QUESTION_BANK_MD_8F2EBC0C3A

# video-spec-builder/references/scene-breakdown.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/references/scene-breakdown.md")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/references/scene-breakdown.md" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_SCENE_BREAKDOWN_MD_3014B0BEEF'
---
name: scene-breakdown
description: 逐字稿 / 賣點列表 → 分鏡表的拆解方法論。
---

# 分鏡拆解方法論

[使用時機]
    - 0-1 模式 Phase 1-5 都問完後，進入分鏡起草階段
    - 迭代模式加新場景 / 大段重排時

[核心理念]
    分鏡 = 把腳本翻譯成可執行的畫面 + 動效，不是切段落。
    每個 Scene 必須回答 4 個問題：
    1. 資訊載荷 —— 這一鏡讓觀眾 get 到什麼？
    2. 元件 ID —— 用 components-catalog 哪個元件承載？
    3. 時長 —— 幾秒？
    4. 轉場 —— 怎麼進、怎麼出？

---

## [輸入]

[輸入形態]

    1. 逐字稿（最理想）
        已有完整旁白文字，按句號 / 語意單元切分

    2. 賣點列表
        3-7 個要點，每點要單獨鏡頭表達

    3. 大綱
        三幕結構（開-中-收），每幕有粗略要點

    4. 都沒有
        基於核心資訊 + 受眾 + 時長，你寫草稿（前置：Phase 1 七維度齊全）

[輸入校驗]
    每種輸入都必須能回答：
    - 總時長（來自 Phase 1）
    - 資訊密度檔位（hook / 教程 / 紀錄）
    - 核心資訊（≤ 12 字）
    - 敘事結構（來自 Phase 3.5 / 3.6 / 3.7）：
      節拍曲線 + 情緒曲線 + 音畫關係 + 同質化反例
      → 拆分鏡前必須先讀 video-spec.md 的 [敘事結構] 章節
      → 每個 Scene 都要落到節拍曲線的某一段

---

## [六步法]

### [一、內容分割]

    [逐字稿]
        1. 按句號斷句 → 候選鏡頭列表
        2. 合併連續短句（< 8 字）→ 節奏鏡頭
            例："來。看這個。這就是答案。" → 合併為 1 鏡，但保留 3 段動效層級
        3. 長句（> 30 字）拆成多鏡頭
            拆分點：連詞（但是 / 因為 / 所以）/ 轉折標記 / 資料出現處
        4. 排比句 / 列舉句 → 每項獨立鏡頭（視覺上做"序列感"）

    [賣點列表]
        每個賣點拆成：
        - 1 個核心鏡頭（陳述賣點）
        - 0-2 個支撐鏡頭（證據 / 資料 / 演示）
        - 總數控制：3-7 個賣點 × 平均 2 鏡 = 6-14 個 Scene

    [大綱]
        三段分配：
        - 開（hook）：1-3 鏡頭，佔 15-20%（30s 影片 → 5-6s 內 / 60s → 10-12s 內）
        - 中（核心）：5-15 鏡頭，佔 60-70%（主要資訊密度區，節奏快-慢交替）
        - 收（cta / 收束）：1-2 鏡頭，佔 10-15%（收束核心資訊 + 可選 CTA）

    [都沒有]
        你根據 Phase 1 七維度起草大綱：
        - 推算鏡頭總數（按節奏型別 × 總時長 → 大致鏡頭數）
        - 起草大綱三段
        - 必須讓使用者確認大綱再繼續拆細
        - 不要從零跳到逐字稿——中間要有大綱校準

### [二、節奏分配]

    [按節奏型別分配時長基準]

        - hook 型（每鏡 0.8-2s 主，關鍵鏡頭 2-3s）
        - 教程型（每鏡 2-5s 主，關鍵解釋 5-7s）
        - 紀錄型（每鏡 3-8s 主，強調鏡頭 6-10s）

        詳細分配見 pacing-rules.md。

    [總時長校驗]
        - 所有鏡頭時長加起來 = 使用者設定的總時長
        - 轉場不另外佔時間：算進前後鏡，或獨立成一鏡（下一鏡開始 = 上一鏡結束，不留空隙也不重疊）
        - 誤差 ±0.5s 以內允許

    [節奏曲線紀律]
        - 不允許"全片均速"——會讓觀眾疲勞（使用者明確指定每鏡固定秒數時例外：照他的秒數，不要偷改，變化改放在旁白留白與音畫錯位）
        - 推薦節奏曲線：快-快-慢-快-慢-慢-快收尾
        - 關鍵資訊鏡頭前一鏡可以加快（製造對比，凸顯關鍵鏡頭的"停頓感"）

### [三、鏡頭打標]

    [標籤集合（一鏡可多標籤）]

        - `[hook]` 抓注意力（開頭 / 大轉折 / 反差衝擊）
        - `[data]` 資料 / 統計 / 排名
        - `[concept]` 概念 / 定義 / 抽象闡釋
        - `[emotion]` 情緒 / 價值觀 / 故事感
        - `[demo]` 演示 / 操作 / 產品功能
        - `[versus]` 對比 / 反差 / A vs B
        - `[structure]` 結構 / 層級 / 分類
        - `[flow]` 流程 / 步驟 / 序列
        - `[cta]` 行動召喚 / 引導動作
        - `[bridge]` 過渡 / 橋接（不承載主資訊，但連線兩段）
        - `[summary]` 總結 / 收束 / 重申核心資訊

    [打標紀律]
        - 每個 Scene 至少 1 個主標籤 + 0-2 個副標籤
        - `[bridge]` 佔比 ≤ 15%（橋接太多會稀釋資訊密度）
        - `[hook]` 標籤的鏡頭必須落在影片開頭 3s 內（至少 1 個）
        - 一個 Scene 同時具備 `[data] + [concept]` → 警告"資訊複合度高，注意資訊過載"

### [四、元件匹配]

    [按標籤 + 內容性質從 components-catalog 選元件]

    | 標籤 | 優先匹配 |
    |------|---------|
    | hook | broll-hero.big-type / broll-hero.inversion-flash / aroll.subtitle-highlight |
    | data | broll-charts.* / broll-hero.big-number |
    | concept | broll-abstract.* / aroll.concept-card |
    | emotion | broll-hero.pull-quote |
    | demo | broll-ui.* / media.screen-recording / media.pip / 真人畫面（media.speaker-cutout、media.footage-clip）+ aroll 疊加 |
    | versus | broll-abstract.versus / broll-abstract.spectrum / media.before-after（真實畫面的前後） |
    | structure | broll-structure.* / broll-structures2.* |
    | flow | broll-flows.* |
    | cta | broll-hero.big-type |
    | bridge | broll-hero.inversion-flash（注意 ≤2 次）|
    | summary | broll-hero.pull-quote（要有出處與作者）/ aroll.subtitle-highlight |

    畫面主體是照片、實拍或螢幕錄影時，不管打的是哪個標籤，先選 `media.*`（components-catalog [實拍與照片]），
    再用 `+` 接標籤對應的疊加元件（逐詞字幕、關鍵詞、大字）。例：`[data]` 的實拍鏡 → `media.footage-callout`
    把讀數標在畫面上，而不是另開一張圖表。

    [元件匹配紀律]
        - 不允許"自創元件"——必須落到 components-catalog 已有 ID
        - 某 Scene 沒有合適元件 → 先重寫文案 / 改標籤；真的找不到才用 `broll-abstract.placeholder` 佔位並在 § 9 登記，不要發明元件
        - 同一元件全片用 ≥ 4 次 → 警告"視覺單調"（`media.*` 不算，每次播的是不同素材）
        - 同一類元件（如 broll-charts.*）用 ≥ 5 次 → 警告"圖表過密集"

    [詳細清單]
        見 components-catalog.md（含每個元件的適用場景 / 何時不用 / 內容期待）。

### [五、轉場決策]

    每個 Scene 都要明確"轉場進入"和"轉場離開"，只寫型別，不寫引數。
    不允許 jump cut。

    轉場型別（4 種粗粒度）：
    - 硬切（hard cut）—— 預設，瞬間切換
    - 軟切（crossfade）—— 柔和過渡
    - 反白閃屏 —— 硬規則：≤ 2 次/影片，間隔 ≥ 8s
    - shader 轉場 —— 僅寫"shader 轉場"，具體效果後續選

    具體 ease / duration / shader ID 由渲染端（hyperframes）決定。

    **先查動態做法目錄**（本機補充；有裝 `motion-craft` 才做，沒裝就照上面四種型別直接寫）：
    填「動效要點」「轉場進入」「轉場離開」，或決定字卡怎麼出現、整支片的節奏之前，先查：

        MC="{{SYNC_ROOT}}/skills/motion-craft/scripts"
        python3 "$MC/motion_pick.py" --need 換段 強調 --media code-animation --used <這份 spec 已用的代號,逗號分隔>
        python3 "$MC/motion_pick.py" --id <代號>                            # 選定才讀完整一條
        python3 "$MC/motion_pick.py" --principles --media code-animation     # 交付 spec 前逐項對

    - 一鏡最多一條當主角，說得出用途（換段、強調、解釋）；同一個代號整份 spec 只當一次主角，查的時候把已用的傳給 `--used`。
    - 選定的條目把代號寫在那一欄的最後，例如「逐詞由失焦浮上來（做法參考 motion-craft：sc-blur-slide）」。
      欄位內容仍然只寫動詞與轉場型別，不抄條目的秒數與緩動（檢查程式會擋動畫參數）；渲染端照代號去讀條目。
    - 本檔的硬規則優先：不允許 jump cut、反白閃屏的次數與間隔、shader 轉場的上限、`pacing-rules.md` 的轉場密度，
      不因為目錄有就放寬。條目只管怎麼動與怎麼排；顏色字型照 [主題選擇] 與個人風格。
    - 使用者不滿意或想要更特別的效果時，主動提兩個參考網站並給兩條路（技能去看挑兩三個，或使用者逛後指定）：
      `video-creation-automation/references/motion-resources.md`〈使用者不滿意，或想要更特別的效果〉。

### [六、素材繫結]

    [每鏡必須繫結的素材]

        - 旁白文案
            - 從逐字稿對應段落抽取
            - 如無逐字稿，你根據 Scene 主題 + 屏顯文案補
            - 用 TTS → 在素材依賴裡標 `narration.wav` 對應的秒段（合成走 `voice-reply --use narration --voice-gender female|male`，先問男聲或女聲）
            - 每鏡旁白字數 ÷ § 7「旁白語速」不能超過鏡長（算字方法見 pacing-rules.md〈旁白語速〉）；念不完就刪字、把後半句移到下一鏡，或拉長這一鏡

        - 屏顯文案
            - 旁白的關鍵詞（不是全文！）
            - 12 字以內的核心句
            - 高亮詞單獨標記

        - 素材依賴
            標註需要的：圖片（路徑）/ 影片（路徑 + 入出點 + 速度 + 原音保留或靜音或壓低）/
            第三方素材（來源 + 授權）/ 資料檔案（data.json）/ Lottie / 3D 模型（路徑 + camera 引數）/ 非預設字型
            照片、實拍預設保持原比例；要裁切或改比例，畫面描述寫明是使用者要求的

        - 缺素材的鏡頭
            標記 `[待補充素材]` + 退化方案
            例：`[待補充素材] 真人產品演示影片；退化方案：用 broll-ui.browser 模擬產品介面`

    [素材繫結紀律]
        - 不允許"過度樂觀"——沒素材就標待補充，不要預設你能生成
        - 素材路徑用相對路徑（./assets/xxx）
        - 同一素材在多 Scene 複用 → 明確標註 "複用自 Scene XX"

---

## [輸出格式]

[每鏡必填欄位]
    嚴格對齊 templates/video-spec-template.md `## 6. 分鏡表` 節的欄位，順序不變：

    標題行：### Scene NN · [start]s–[end]s · [節拍標籤，如 hook / 反差 / 資料 / 高潮 / CTA]

    12 個內容欄位（欄名一字不改，檢查程式照這 12 個名字找）：
        1.  型別（A-roll / B-roll / 轉場）
        2.  元件（來自 components-catalog.md 的真實 ID；照片、實拍、錄影用 media.*，檔案寫到素材依賴）
        3.  旁白文案（完整原文；沒有就寫「無」）
        4.  屏顯文案（螢幕顯示的文字；沒有就寫「無」）
        5.  期待內容（本鏡傳達的內容 / 資料 / 概念 / 情緒）
        6.  期待效果（觀眾應該產生的反應：震撼 / 理解 / 記住 / 笑 / 共鳴）
        7.  畫面描述（鏡頭裡有什麼、佈局、是否 3D、關鍵視覺要素）
        8.  動效要點（動詞級，如 SLAMS / CASCADE / floats）
        9.  音效描述（無音效寫「無」；有寫具體型別 + 時間點）
        10. 轉場進入（型別級：硬切 / crossfade / shader / 反白閃屏）
        11. 轉場離開（同上）
        12. 素材依賴（narration.wav 段 / bgm.mp3 / 待搜尋 X / 已有素材 Y；實拍另寫入出點、速度、原音、出處）

[Scene 排版]

寫進 video-spec.md § 6 的就是這個排版（和範本相同；標題用 `###`，每欄一個 `- 欄名：`，
一欄寫不完就在下面縮排續寫）。不要用樹狀線或別的欄名，否則檢查程式讀不到。

```
### Scene XX · [start]s–[end]s · [節拍標籤]

- 型別：A-roll / B-roll / 轉場
- 元件：broll-hero.big-number
- 旁白文案：…（沒有就寫「無」）
- 屏顯文案：…（含高亮詞標記；沒有就寫「無」）
- 期待內容：本鏡要傳達的具體內容（資料/概念/情緒/動作）
- 期待效果：本鏡應該讓觀眾產生什麼反應（震撼/理解/記住/笑/共鳴）
- 畫面描述：（畫面構成 / 佈局 / 是否 3D / 裝飾層）
- 動效要點：（關鍵入場 / 出場 / 內部動效，動詞級）
- 音效描述：（無 / 具體型別 + 時間點，如「3.0s · 短促 click，volume 0.3」）
- 轉場進入：硬切 / crossfade / shader 轉場 / 反白閃屏
- 轉場離開：同上
- 素材依賴：（路徑；缺素材寫 `[待補充素材] 缺什麼；退化方案：…`，不要整格只寫待補標記）
```

[期待內容] 和 [期待效果] 是產品需求——渲染時按這兩個欄位調整視覺強度、節奏、裝飾層。
[音效描述] 欄位不能省，無音效也要明寫「無」，避免輸出時被遺漏。

[動效要點]
    只寫動詞級別（choreography verbs），不寫具體動效引數。
    常用動詞：SLAMS / CASCADE / FLOATS / WHIPS / DISSOLVES / PULSES / SPIRALS / SCRATCHES。

    合格："title SLAMS 入場 + subtitle CASCADE 錯峰"
    反例："y 30→0, 700ms ease power3.out"（這是渲染端的活兒）

    具體 ease / duration / 物理引數由渲染端（hyperframes）決定，spec 不寫。

---

## [自檢清單]

[輸出後逐項檢查]

```
□ 每個 Scene 都錨定到 components-catalog 裡的元件 ID（沒有自創）
□ 總時長 = 所有 Scene 時長相加（誤差 ±0.5s 以內；鏡與鏡之間不留空隙、不重疊）
□ 反白閃屏 ≤ 2 次（全片硬上限）
□ Shader 轉場 ≤ 1 次（60s 以下）或 ≤ 2 次（60s 以上）
□ 每 Scene 都明確寫出轉場進入和離開
□ 沒有 jump cut（無轉場切換）
□ A-roll 字幕高亮的鏡頭有完整的旁白文字
□ 資料圖表 Scene 標註了資料來源（data.json 或 inline）
□ 用了 media.* 的 Scene 寫了素材、入出點、速度、原音與第三方的來源授權；真人要去背用 media.speaker-cutout
□ 照片、實拍沒有使用者沒要過的裁切或改比例
□ 每個元件的"何時不用"原則沒被違反（參考 components-catalog）
□ hook 鏡頭落在影片開頭 3s 內
□ 同一元件全片使用 ≤ 3 次（第 4 次起檢查程式會警告視覺單調；media.* 不算；疊在實拍上的同一層字幕或標註刻意重複時可以超過，在 § 3 或 § 9 說明）
□ [bridge] 標籤鏡頭佔比 ≤ 15%
□ 節奏曲線不是均速（有快慢對比；使用者明確指定每鏡固定秒數時照他的，改用旁白留白、音畫錯位做變化，並在 § 9 登記）
□ 收尾鏡頭有明確的結束方式（淡出 / 靜幀 / CTA 停留）；上面有字時鏡長比 2s 長（見 pacing-rules.md [節奏校驗自檢]）
□ 缺素材的 Scene 標了 [待補充素材] 和退化方案
□ § 7 寫了「旁白語速」，每鏡旁白在這個語速下念得完（檢查程式逐鏡算；沒實測前真人用檔位預設、TTS 用合成聲音預設 3.5，渲染階段實測後回填）
□ 所有屏顯文案 ≤ 12 字（hero 句）或 ≤ 8 字（關鍵詞）
□ 每個 Scene 都有資訊載荷（不存在空幀）
□ 每個 Scene 都明確寫了 [期待內容]（要傳達的具體資訊）
□ 每個 Scene 都明確寫了 [期待效果]（觀眾應該產生的反應）
□ 每個 Scene 都明確寫了 [畫面描述]（含佈局 + 是否 3D）
□ 每個 Scene 都明確寫了 [音效描述]（無音效就寫「無」，不能省）
□ 動效要點只寫動詞級（SLAMS / CASCADE / FLOATS 等），不寫 GSAP 引數
□ 轉場欄位只寫型別（硬切 / 軟切 / 反白閃屏 / shader），不寫 duration / ease
```

---

## [示例]

[輸入]
    專案型別：科普影片
    平臺：YouTube / 30s / 16:9 / 30fps
    受眾：3-5 年經驗的 AI 工程師
    核心資訊：模型是 compiler，不是 oracle
    資訊密度：教程型（資訊中等密度，留消化時間）
    旁白語速：5.0 字/秒（教程型的檔位預設，渲染階段實測後回填）
    場景組合：[大字海報型 + 資料驅動型 + 抽象概念型 + UI 演示型]
    裝飾層：hairline grid + 四角十字
    Accent 色：#FF6B3D（使用者指定）

[逐字稿（30 秒）]

    > "讓我們聊聊上下文工程。它不是提示詞魔法。模型不缺聰明，缺材料。RAG 在'純背誦'和'純檢索'之間偏向後者。87% 開發者說，上下文工程會取代提示詞。結論：模型是 compiler，不是 oracle。"

[8 Scene 完整拆解]（排版就是 video-spec.md § 6 的寫法，可以直接貼進去；貼進一份完整 spec 後檢查程式對這 8 鏡是 0 個 ERROR）

```
### Scene 01 · 0.0s–2.5s · hook / concept

- 型別：B-roll
- 元件：broll-hero.big-type
- 旁白文案：讓我們聊聊上下文工程。
- 屏顯文案：上下文工程
  高亮詞：「上下文工程」作為整句的 hero 強調
- 期待內容：拋出影片核心主題詞"上下文工程"
- 期待效果：觀眾聽到主題詞 → 想知道它和"提示詞"有什麼不一樣 → 願意看下去
- 畫面描述：主題主色背景，hero 大字居中。
  accent 色細線作為左下裝飾。
  四角十字 cross 預設裝飾層。
  16:9 橫屏，無 3D。
- 動效要點：
  - hero 大字 SLAMS 入場
  - accent 底線 WHIPS 橫掃
  - 整體 holds 靜幀收尾
- 音效描述：無（讓旁白單獨承擔開場）
- 轉場進入：影片起始（無前一鏡，純入場）
- 轉場離開：硬切
- 素材依賴：無（純元件渲染）

### Scene 02 · 2.5s–5.5s · concept / versus

- 型別：B-roll
- 元件：broll-abstract.versus
- 旁白文案：它不是提示詞魔法。
- 屏顯文案：左側「提示詞魔法」（劃掉）  vs  右側「材料工程」
  高亮詞：「提示詞魔法」加 sketchout 劃掉效果
- 期待內容：建立"否定舊認知 vs 引入新框架"的對比 —— 上下文工程 ≠ 提示詞魔法
- 期待效果：觀眾原有認知被打破 → 產生"那它到底是什麼"的好奇 → 進入接收新概念的狀態
- 畫面描述：
  - 左右二分佈局，左 50% 右 50%
  - 左側灰階弱化放"提示詞魔法"標籤
  - 右側 accent 色高亮放"材料工程"標籤
  - 中間用 hairline 豎線分隔
  - 16:9 橫屏，無 3D
- 動效要點：
  - 左右兩側 SLIDES 對沖入場（左從左、右從右）
  - "提示詞魔法" SCRATCHES 劃掉
  - "材料工程" PULSES 高亮
- 音效描述：3.2s · 短促 click（劃掉時配音，volume 0.3）
- 轉場進入：硬切
- 轉場離開：軟切（同類 broll-abstract → broll-abstract）
- 素材依賴：無

### Scene 03 · 5.5s–9.0s · concept / emotion

- 型別：B-roll
- 元件：aroll.concept-card
- 旁白文案：模型不缺聰明，缺材料。
- 屏顯文案：「模型不缺聰明，缺材料」
  高亮詞：「缺材料」用 accent 色 + marker 橫掃高亮
- 期待內容：揭示核心論斷 —— 模型能力瓶頸不在智慧，而在餵給它的上下文素材
- 期待效果：觀眾心裡"哎，有道理" → 把"模型不行"重新定位成"我沒給夠材料" → 認知反轉
- 畫面描述：
  - 概念卡居中佈局，左右大留白（這句是旁白自己的論點，沒有外部出處，所以不用引用塊 pull-quote）
  - 卡內一句話用 serif italic 強調字（按主題字號檔位）
  - 卡片左緣一道 accent 色豎線
  - 整句走主色稍弱化
  - 16:9 橫屏，無 3D
- 動效要點：
  - 卡片 FLOATS 入場（先於文字）
  - 文字按詞 CASCADE 錯峰入場
  - 「缺材料」WHIPS 被 marker 橫掃高亮
- 音效描述：無（讓旁白與字幕停頓單獨承擔）
- 轉場進入：軟切
- 轉場離開：硬切
- 素材依賴：無

### Scene 04 · 9.0s–13.0s · concept / structure

- 型別：B-roll
- 元件：broll-abstract.spectrum
- 旁白文案：RAG 在'純背誦'和'純檢索'之間偏向後者。
- 屏顯文案：左端「純背誦」 ── 中點 ── 右端「純檢索」
  遊標位置：偏向右端 70% 處，標註 "RAG"
  高亮詞：「RAG」標籤用 accent 色圓形 chip 包住
- 期待內容：用一根座標軸把抽象概念"RAG 偏檢索"空間化，把 RAG 定位在 70% 檢索側
- 期待效果：觀眾腦中形成空間感（一根尺、一個位置）→ 抽象概念變成可記憶的影象
- 畫面描述：
  - 水平光譜條橫跨螢幕 70% 寬
  - 光譜條從主色漸變到 accent 色（左主色右 accent）
  - 左右兩端標籤 caption 檔（中文語義字型）
  - 遊標用 accent 色圓點 + 上方"RAG"標籤
  - 上方留白放說明小字（可選）
  - 16:9 橫屏，無 3D
- 動效要點：
  - 光譜條從中點 DRAWS 向兩端展開
  - 左右標籤 CASCADE 緊隨入場
  - 遊標 SLIDES 滑到 70% 位置
  - "RAG" 標籤 FLOATS 從遊標下方升起
- 音效描述：12.0s · 短促 tick（遊標到位時配音，強化定位感，volume 0.25）
- 轉場進入：硬切
- 轉場離開：反白閃屏（全片第 1 次，留給即將到來的資料高潮）
- 素材依賴：無

### Scene 05 · 13.0s–17.5s · data / hook

- 型別：B-roll
- 元件：broll-hero.big-number
- 旁白文案：87% 開發者說，上下文工程會取代提示詞。
- 屏顯文案：
  主數：「87%」（display 檔主數字，accent 色）
  副標：「開發者看好上下文工程」
  高亮詞：「上下文工程」用 hairline 下劃線
- 期待內容：用 87% 這個具體數字證實"上下文工程正在取代提示工程"已是行業共識
- 期待效果：觀眾被數字震撼（87% 不是少數派）→ 產生"我也得跟上"的緊迫感 → 把概念從"聽說"升級為"必學"
- 畫面描述：
  - 主數字大尺寸，居中偏左
  - 副標 body 檔主色稍弱化，右側一行
  - 左下角小字標註"Source: [虛構佔位 / data.json]"
  - 裝飾：右上角四角十字保留，左下 accent 色短線
  - 16:9 橫屏，無 3D
- 動效要點：
  - 87% 主數 COUNTS UP 從 0 滾到 87
  - "%" 符號 SLAMS 彈入
  - 副標 CASCADE 入場
  - 關鍵詞「上下文工程」WHIPS hairline 掃入
- 音效描述：13.0s · swoosh（配反白閃屏切入，volume 0.6）+ 13.4s · 低頻 thump（87% 落定時配音，volume 0.3）
- 轉場進入：反白閃屏（和 Scene 04 離開是同一次，13.0s 這個切點）
- 轉場離開：軟切
- 素材依賴：data.json（含 87% 的來源後設資料，或在 spec 備註 [待補充素材 - 資料來源]）

### Scene 06 · 17.5s–21.0s · demo / structure

- 型別：B-roll
- 元件：broll-ui.terminal
- 旁白文案：無（純演示）
- 屏顯文案：終端視窗內容（typing 效果），四行：
  第 1 行：$ context.load("docs/*.md")
  第 2 行：loading 142 files... done
  第 3 行：$ context.compose()
  第 4 行：→ 23k tokens ready
- 期待內容：把抽象的"上下文工程"例項化成可執行的程式碼動作（load 142 files → 23k tokens）
- 期待效果：觀眾"哦原來是這麼幹的" → 概念從抽象變成具體可操作 → 產生"我也能上手"的信心
- 畫面描述：
  - 終端視窗居中，深色面板背景 + 主文字色反色
  - 頂部標題欄 macOS 風格三個圓點裝飾
  - 終端區使用等寬字型（按主題檔位）
  - 命令提示符 $ 用 accent 色
  - 16:9 橫屏，無 3D
- 動效要點：
  - 終端視窗 FLOATS 入場
  - 第一行命令 types on 打字機出現
  - 第二行 loading 輸出 CASCADE 緊隨
  - "done" PULSES accent 色高亮閃一下
  - 第三行 command types on
  - "23k tokens" PULSES accent 色加粗強調
- 音效描述：17.8s 起 · 極輕 typewriter tick（伴隨每行 types on，volume 0.2）+ 19.5s · 短促 pop（"done" PULSES 時配音，volume 0.3）
- 轉場進入：軟切
- 轉場離開：shader 轉場
- 素材依賴：無（純元件 + 文字）

### Scene 07 · 21.0s–25.0s · summary / emotion

- 型別：A-roll（如有真人素材）/ B-roll fallback
- 元件：media.speaker-cutout + aroll.subtitle-highlight（有真人：去背講者加逐詞字幕）/ broll-hero.big-type（fallback）
- 旁白文案：結論：
- 屏顯文案：
  主標：「結論」（accent 色 marker 橫掃）
  副標：（無，留白給下一鏡釋放核心資訊）
  高亮詞：「結論」全句 accent 色高亮
- 期待內容：製造"暫停 + 轉折"的語義節拍，告訴觀眾下一句是 takeaway，請集中注意力
- 期待效果：觀眾身體前傾、停止分心 → 把"結論鏡頭"當成必須記住的關鍵節點 → 準備接收核心句
- 畫面描述：
  - 如有真人：講者去背後站在主題主色背景前、居中（原片比例不變，不裁切），底部字幕高亮關鍵詞
  - 如無真人：主題主色背景 + hero 大字「結論」（serif italic 強調）
  - 上方留白比例大（70%），強調下方"結論"主體
  - 16:9 橫屏，無 3D
- 動效要點：
  - "結論" SLAMS 入場
  - accent marker WHIPS 橫掃高亮
  - 整體 holds 靜幀（給觀眾預期"核心句即將出現"）
- 音效描述：21.0s · BGM 短促壓低 1 拍（音畫錯位強調，讓觀眾屏息）；無單獨音效
- 轉場進入：shader 轉場（接續 Scene 06）
- 轉場離開：硬切
- 素材依賴：
  - 如選 A-roll：真人片段 `./assets/talking-head.mp4`（整段 4.0s，原音保留；講者本人同意去背後使用，去背走渲染端 remove-background）
  - 如無：標 [待補充素材] 真人片段；退化用 big-type 大字

### Scene 08 · 25.0s–30.0s · summary / hook

- 型別：B-roll
- 元件：broll-abstract.versus
- 旁白文案：模型是 compiler，不是 oracle。
- 屏顯文案：左卡「oracle」（劃掉） vs 右卡「compiler」
  高亮詞：「compiler」accent 色，「oracle」主色弱化劃掉
- 期待內容：用 12 字以內的最強 takeaway 封口 —— "模型是 compiler，不是 oracle"，把整片濃縮成可傳播的一句話
- 期待效果：觀眾記住這句金句，能在自己向別人解釋時複述出來 → 影片的核心資訊成功"出片成梗"
- 畫面描述：
  - 左右對照卡（big-type 只放一行 ≤ 8 字，這句是兩段對比，所以用 versus）
  - 右卡主色實心，「compiler」accent 色
  - 左卡主色弱化，「oracle」用 sketchout 劃掉
  - 居中佈局，四角十字 + hairline 底線裝飾
  - 底部小字 CTA（可選）："瞭解更多 → context-eng.dev"
  - 16:9 橫屏，無 3D
- 動效要點：
  - 左卡 SLIDES 入場，「oracle」SCRATCHES 劃掉
  - 右卡 SLIDES 緊隨入場
  - 「compiler」WHIPS accent marker 橫掃高亮
  - 整體 holds 讓觀眾消化核心資訊
  - 收尾 DISSOLVES 暗示結束
- 音效描述：29.0s · BGM fade-out 收尾
- 轉場進入：硬切
- 轉場離開：fade-out（最終鏡頭退場）
- 素材依賴：無

```


[示例統計自檢]
    - 總時長：2.5+3.0+3.5+4.0+4.5+3.5+4.0+5.0 = 30.0s ✅
    - 反白閃屏：1 次（Scene 04→05 的 13.0s 切點，離開與進入寫的是同一次）✅ 還剩 1 次
    - Shader 轉場：1 次（Scene 06→07）✅ 60s 以下上限 1 次
    - hook 鏡頭：Scene 01 落在開頭 2.5s 內 ✅
    - 元件多樣性：big-type ×1 / big-number ×1 / versus ×2 / spectrum ×1 / concept-card ×1 / terminal ×1 / subtitle-highlight ×1 / speaker-cutout ×1 ✅（沒有元件用到 4 次）
    - 每 Scene 都有資訊載荷 + 轉場明確 + 無 jump cut ✅
    - 節奏曲線：2.5-3.0-3.5-4.0-4.5-3.5-4.0-5.0（前快後慢）✅
    - 旁白：共 77 字（算法見 pacing-rules.md〈旁白語速〉），以 5.0 字/秒約 15.4 秒；最滿的 Scene 04、05 各要 3.4s、4.0s，都在鏡長的九成以內 ✅

---

## [常見陷阱]

[陷阱 1：按句號切完就當分鏡]
    問題：句號不等於視覺切點
    應對：再過一遍，看哪些短句要合併，哪些長句要拆分

[陷阱 2：每個 Scene 都用大字 hero]
    問題：視覺單調，觀眾疲勞
    應對：元件多樣性自檢——同一元件 ≤ 3 次

[陷阱 3：轉場欄位寫具體引數 / 全用同一種]
    問題：寫出 "crossfade 300ms ease-out" → 越界
    應對：只寫型別（硬切 / 軟切 / 反白閃屏 / shader）

[陷阱 4：反白閃屏每個 Scene 都用]
    問題：違反 hard rule（≤ 2 次）
    應對：留給最關鍵的兩個轉折點（一般在 hook 進入 + 資料高潮）

[陷阱 5：節奏全片均速]
    問題：觀眾沒記憶點，所有鏡頭一樣長
    應對：檢查節奏曲線，必須有快慢對比

[陷阱 6：所有 Scene 都堆滿資訊]
    問題：資訊密度過載，觀眾消化不了
    應對：穿插 [bridge] 或 [emotion] 鏡頭給觀眾喘息（但佔比 ≤ 15%）

[陷阱 7：忘記給資料 Scene 標資料來源]
    問題：渲染時無資料可用
    應對：data Scene 必須標 data.json 路徑或 inline 資料

[陷阱 8：A-roll Scene 旁白不全]
    問題：字幕高亮無法精確同步
    應對：A-roll 必須有完整旁白文字（不能用"省略號"）
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_SCENE_BREAKDOWN_MD_3014B0BEEF

# video-spec-builder/references/source-adaptation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/references/source-adaptation.md")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/references/source-adaptation.md" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40'
# 本機改編紀錄

這個技能改編自上游 `feicaiclub/video-spec-builder`（MIT，授權檔在技能根目錄 `LICENSE`）。做片時不用讀這份；維護或比對上游時讀，避免把本機改動蓋掉。

## 和上游不同的地方

| 項目 | 上游 | 本機 |
| :-- | :-- | :-- |
| 文字 | 簡體中文 | 繁體中文（臺灣用語）；`Full Code/` 與 `spec-mono/tokens.css` 是原樣程式碼，不轉換 |
| description | 長句、簡體 | 繁體短句，只寫觸發情境 |
| 安裝 | 第三方 skills 安裝器（README 有寫為什麼不用） | 不用安裝器；技能放共用主版本，三個 Agent 共用 |
| 啟動渲染 | 斜線指令 | 用一句話指名 `hyperframes` 與 `video-spec.md` |
| 工具評估 | 沒有 | 兩種模式都要建立 `TOOL_EVALUATION.md` 並通過共享驗證器 |
| 交付前檢查 | 只有人工自檢清單 | 加 `scripts/check_video_spec.py`（測試在 `tests/`），結束碼非 0 不交付；擋與不擋的對照表在 `spec-rules.md`〈檢查程式會擋什麼〉 |
| 開場字樣 | 上游作者的品牌名（ASCII 大字） | 換成中性的「VIDEO」字樣（2026-12-13）；授權檔與本檔的出處照留 |
| 比例與平臺 | 四條平臺對比例的規則 | 補上 Reels、限動、快手、短影音等寫法；平臺和比例不合要寫明刻意；時長要是一個數字 |
| 旁白（TTS） | 渲染端內建 TTS、挑 voice ID | 先問男聲或女聲，一律經 `voice-reply --use narration`；不挑 provider、不寫 voice ID |
| 字幕（STT） | 渲染端本機 Whisper | 共用聽寫路由：Groq 優先，失敗改本機 WhisperX、再來 faster-whisper |
| 主題預設 | 說 8 個預設是渲染端自帶 | 上游 HyperFrames 已移除那份風格檔；本機保留在 `hyperframes/visual-styles.md`，spec 要寫 token 來源 |
| 主題檔 | 只講 `design.md` | 補上渲染端的讀取順序（`frame.md` 先於 `design.md`） |
| 畫質檔位 | standard／high | 補上本機 CLI 現行的 draft／looks／delivery |
| 個人風格 | 沒有 | 顏色、字型先照個人風格設定檔，再用技能預設 |
| 照片紀念影片 | 沒有 | SKILL.md 另有一節（來自另一個已封存的來源） |
| 研究或數據型影片 | 沒有 | 先讀 `video-creation-automation` 的研究證據規則 |
| 照片與實拍元件 | 沒有播放素材的元件 | 加 `media.*` 11 個（2026-12-18，見下） |
| 旁白語速 | 三檔 1.5–3 字/秒，只當寫稿參考 | 改成實測範圍；spec § 7 宣告一個數字，檢查程式逐鏡核對（2026-12-18，見下） |
| 動效與轉場怎麼挑 | 只分四種粗粒度轉場，動效由訪談決定 | 填動效要點與轉場欄前先查 `motion-craft` 的動態做法目錄，代號寫在欄位最後；本檔的硬規則不變（2026-12-30；`SKILL.md` [技能]、`scene-breakdown.md` [五、轉場決策]）。同日 [主題選擇] 加一句：使用者想要特別畫風時主動提視覺風格圖鑑，指到 `video-creation-automation` 的總清單 |
| 版本 | SKILL.md 沒有 metadata | 2026-12-18 起記 `metadata.version`：2026-12-13 整份對過的那版算 1.0.0，2026-12-18 記 1.1.0，2026-12-21 記 1.1.1 |

## 2026-12-13 整份對過之後改的（上游自己前後不一致，或和檢查程式對不上）

下次比對上游時，這些地方保留本機版本：

- **總時長**：上游有的地方寫「鏡頭時長加轉場時長」，本機統一成「所有鏡頭時長相加＝總時長，轉場算進前後鏡，鏡與鏡之間不留空隙」（`pacing-rules.md`、`scene-breakdown.md`、`spec-rules.md`、檢查程式）。
- **分鏡排版**：`scene-breakdown.md` 的 [Scene 排版] 與 8 鏡示例從樹狀線改成和範本相同的 `### Scene NN · 起–止 · 角色` 加 `- 欄名：`，12 欄（轉場進入、轉場離開各一欄）；示例裡不合元件目錄的三鏡換了元件。測試會把這 8 鏡貼進一份 spec 跑檢查。
- **數字對齊**：同一元件上限（3 次以內，第 4 次警告）、shader 轉場上限、hook 鏡頭時長、旁白字數、5–10 分鐘的鏡頭數、Phase 1 是七個維度、場景型別 3–5 類、反例三類各一、方案給 2–3 個帶四件套。
- **指到不存在的東西**：「視覺富化階段」改成渲染端；`chapter-marker` 改成 `broll-hero.big-type` 章節卡；元件目錄裡含糊的 `→ table／stack／grid／flow` 改成完整短名；字型資料夾改成 `assets/fonts/` 加 `@font-face`；Lottie 迴圈的說法改掉。
- **本機規則**：題庫裡把渲染端 `transcribe` 當字幕預設的一句改成共用聽寫路由；規劃階段不試聽、語速在渲染階段實測後回填。
- **照片與實拍**：元件目錄沒有播放素材的元件，補上「元件填疊在素材上的那一層，素材寫進素材依賴」；場景型別加第 9 種；範例 spec 的元件欄照這個寫法改過。（2026-12-18 已由 `media.*` 取代，見下一節）
- **訪談流程**：開場白在使用者已先講話或迭代模式時怎麼改、逐字稿「單獨問」的意思、比例與幀率可由 Agent 推定後告知、使用者要求一次問完時怎麼辦、「隨便」時三個檔的處理統一、選預設時核對中文字型與主題動態節奏、平臺選項補上臺灣常用的。
- **繁簡轉換留下的錯字**：腳本（原被轉成程式用語的「指令碼」）、拋出、典範、項目（元件目錄的排序與佔比兩處）、影像素材、連接線、微信視頻號等。
- **範例 spec**：元件欄、§ 3 補「特殊視覺」、轉場比例與打字機使用處改成和分鏡一致、§ 7 補兩個音效與 BGM 區間、§ 9 改成 `節名 / 子項` 寫法、節奏描述改成實際數字。

## 2026-12-18 加大功能（使用者決定「以最大功能」）

下次比對上游時，這兩項保留本機版本；上游元件目錄或節奏數字改了，要另外對過再決定。

### 照片與實拍元件 `media.*`

- **為什麼**：原本照片、實拍只能用疊加元件或佔位元件代替，渲染端拿不到入出點、速度、原音、取景與出處。
- **加了什麼**：新 namespace `media`，11 個元件：`footage-clip`、`photo-still`、`photo-sequence`、`photo-grid`、`before-after`、`pip`、`speaker-cutout`、`screen-recording`、`footage-callout`、`freeze-frame`、`archival-footage`。格式照原有條目（用途、何時用、何時不用、內容期待），內容期待寫到渲染端要的東西；共用規則寫在該節開頭：素材寫素材依賴、預設原比例原取景（裁切要使用者要求）、人像同意與第三方授權、一鏡一個 media 主體。目錄由 69 個、11 個 namespace 變成 80 個、12 個。
- **一起改的**：`components-catalog.md` [使用方式]（素材上疊字幕、關鍵詞、大字的寫法保留）與佔位元件條目、SKILL.md、`spec-rules.md`（欄位約束與檢查表）、範本的畫面描述與素材依賴、`question-bank.md`（2.3、3.1、4.4）、`workflow-0-1.md`、`workflow-iteration.md`、`scene-breakdown.md`、`spec-mono/` 加一節本主題的套用方式、README 的數字；渲染端做法寫在 `hyperframes/references/video-spec-handoff.md`〈Photo and footage Scenes〉，只用該技能文件裡有的屬性與指令。
- **檢查程式**：`media.*` 的素材依賴寫「無」→ 擋；`media.archival-footage` 找不到出處 → 擋；畫面描述寫了沒人要求的裁切（同一句要寫誰要求，例如「依王老師要求」）、一鏡兩個以上 media 主體 → 擋；播影片的 media 元件沒寫入出點 → 警告；`media.*` 不算進「同一元件 ≥ 4 次」。
- **範例 spec**：實拍鏡改用 `media.footage-callout`／`media.freeze-frame` 加 `media.archival-footage`，素材依賴寫入出點、速度、原音、出處，畫面上掛出處，§ 9 補授權確認。

### 旁白語速改成實測、宣告、檢查

- **為什麼**：上游三檔寫 1.5–2、2–3、1.5–2.5 字/秒，範例 spec 自己就對不上——範例的旁白中文字 578 個放在 180 秒（每秒 3.2 字），照紀錄型 1.5–2.5 字/秒要 231–385 秒；逐鏡看，Scene 01 五秒裡有 28 個中文字、11 個數字，換算每秒 7.8 字，比實測最快的對談還快。實測的臺灣華語影片（短影音口播約 5.9、對談約 7、個人故事約 4.9、另一位創作者約 6；知識型長片 4.5–6.4）則比上游快兩到三倍。
- **改了什麼**：三檔結構不變，語速改成實測範圍（hook 型 5.5–7.0、教程型 5.0–6.5、紀錄型 4.5–5.0），預設取下緣（三檔量自成片：真人出鏡的短影音與三種長片版型是真人講，兩種長片版型是合成旁白，動畫短片那批沒記錄旁白是誰），「60s ≈ N 字」照留白比例重算；TTS 旁白在選定的聲音量過之前改用〈合成聲音預設〉3.5 字/秒：這是沒量過的聲音的保守值，依據只有這台電腦量過的 Apple 語音（男聲原速約每秒 4 字、女聲 Meijia 約 4.3，2026-12-11 的驗證片含停頓換算是 3.5–3.8，那幾支加速 1.3–1.77 倍超出 0.85–1.15 倍規則、也沒人試聽過）；BreezyVoice、Ming、Edge-TTS、雲端與克隆聲音沒量過，成片裡的合成旁白也有 4.5–6.2，所以不寫成「合成聲音比真人慢」；`pacing-rules.md` 新增〈旁白語速〉寫來源、算字方法、宣告與實測流程、每鏡核對；範本 § 7 加「旁白語速」一行；`question-bank.md` 3.4 的字數同步。
- **檢查程式**：逐鏡算旁白字數（中文字、假名、韓文各 1；數字逐位 1；「%」3；英文按母音組估音節、全大寫縮寫逐字母、大小寫混寫從交界切開；標點、符號、各種括號裡的字不算），用宣告的語速換算秒數：超過鏡長 → 警告，超過 15%（`voice-reply` 0.85–1.15 倍的上限）→ 擋；有旁白卻沒宣告語速、寫成範圍或讀不出數字、來源寫合成聲音預設但不是 3.5 → 擋；寫了 TTS 卻用檔位預設 → 警告；`RESULT` 印總字數、語速與秒數，`--json` 有每一鏡。
- **範例 spec**：旁白是 TTS，所以宣告合成聲音預設 3.5 字/秒；照這個數字把念不完的鏡頭刪字（數字和編號交給畫面標註；第一輪先照紀錄型 4.5 刪過 7 鏡，改成 3.5 後再刪 13 鏡），驗收檢查後再改一輪，補回被刪到語意不完整的句子，並讓每一鏡的旁白都不超過鏡長九成（照〈每鏡核對〉的建議，hook 段也一樣）：全片 476 字約 136 秒，最滿的一鏡 88%；`scene-breakdown.md` 的 8 鏡示例照教程型 5.0 字/秒核對，Scene 05 的句子縮短；`workflow-iteration.md` 改成念不完時給選項、不自己刪稿。

### 2026-12-18 獨立審查後修的（檢查程式）

- 「實測」只認明寫的形式（「實測：…」「來源：實測」）；「還沒有實測」「渲染時再實測」不再被當成已實測而略過合成聲音預設的檢查。
- 「無，純音樂」「無 [待使用者確認]」算沒有旁白；語速只讀括號外的一個數字（括號裡的範圍、換算不算；括號外兩個不同數字擋）；認得「每秒 5 個字」「5 字/每秒」，「.5」讀成 0.5；長數字串不再拖慢。
- 英文縮寫不論長短逐字母、大小寫混寫切開算；假名中點不算、罕用字算；〔〕{}〖〗〘〙裡的字不算，巢狀括號全部剝掉；縮排的第二段旁白算進同一格。
- 出處只認明確寫法；原片時間區間算入出點；照片加第三方畫面不必寫入出點；「無裁切」「不拉伸變形」「裁切：無」不算裁切，「非使用者要求」不算同意；素材依賴整格待補時，出處檢查跟著 `--draft`；「不是 TTS」算否定。
- 多出剛好 15% 是警告（1.15 倍內還念得完），三份文件與程式說法一致。

### 2026-12-18 驗收檢查後修的

- 三檔來源寫清楚：量自成片；真人出鏡的短影音是真人講（本機 faster-whisper 逐字稿算），動畫短片那批用上傳字幕算、沒記錄旁白是誰；長片裡 AI 分身解說（6.2）與 AI 頭像主講（4.5）是合成旁白。3.5 改寫成「沒量過的聲音的保守值」，依據只有本機 Apple 語音，其他引擎沒量過；不再說合成聲音一定比真人慢。
- 沒人要求的裁切從警告改成擋（保留原取景是常設規則），認得「依王老師要求」這類具名的要求者；一鏡兩個以上 media 主體會擋。
- 實測語速比宣告快很多時的流程（照實回填、只能放慢到 0.85 倍、其餘回迭代模式由使用者決定）寫進 `pacing-rules.md` 與渲染端交接頁；交接頁補上一個檔超過 3 個計時元素會出 `timeline_track_too_dense` 與拆法。
- `scene-breakdown.md` 示例：Scene 05 補回「取代什麼」，Scene 07 真人片段改用 `media.speaker-cutout`；`spec-mono` 的底層寫法和目錄一致（放大、模糊）。

### 2026-12-19 算圖驗證與常設同意

- 11 個 `media.*` 各寫一鏡（合成素材），照 `hyperframes/references/video-spec-handoff.md` 實際算圖一次；元件目錄這邊不用改，渲染端補的說明記在 hyperframes 的 `NOTICE.md`。
- 裁切規則加一句常設同意：使用者對某類素材給過常設同意時，同一句寫「依使用者常設同意：…」引用，不必每支片重問；只涵蓋同意講到的素材與動作。檢查程式只認「常設」前面寫了是誰的寫法（使用者、本人、客戶、委託人、業主、英文名字、帶稱謂的名字，例如「依使用者常設同意」「（使用者常設同意）」「依 Alex 常設同意」）；「依常設同意」「依先前的常設同意」「依該常設同意」「依常設之同意」沒寫是誰的，擋。同一輪審查後補：括號裡的逗號不再把句子切開；錯誤訊息註明常設同意的範例只在使用者真的給過時才寫，去背、別人的臉不在涵蓋範圍。複驗後再補：主體和同意之間可以寫時間（「依使用者 2026 年 12 月的常設同意」），寫了「以外」「撤回」「撤銷」這類字就擋，「依…同意」那條也一樣。
- 裁切規則與檢查程式訊息裡的範例改成中性寫法（不用真人名字）。

### 2026-12-21 和影片製作技能對齊圖庫來源（1.1.1）

- 題庫〈素材搜尋〉原本把 Unsplash 列為圖片的第一個平臺、追問也只問 Unsplash。`video-creation-automation` 早已記下不用「Unsplash 直連」（`references/video-types.md`〈Type 03〉），本機也沒有 Unsplash 的下載工具，規格寫了 Unsplash，到渲染端就只剩直連一條路。改成 Pexels（`video-creation-automation` 的 Pexels adapter）與 Wikimedia Commons。下次比對上游時保留本機寫法。

### 2026-12-30 快速題組改指到共用主版本（1.2.0）

開場的快速題組與「會不會商用或投廣告」不在本技能另寫：`SKILL.md`［對話策略］與 `question-bank.md`［定位］各加一段指到
`video-creation-automation/references/quick-intake.md`。五階段深訪、每次一到兩題的節奏與不接受形容詞的紀律都沒有動。

### 2026-12-30 補上指到共用主版本的指標（1.3.0）

外部教材的影片做法上一輪只接到手機短片類型。這一輪在 `spec-rules.md` 加六條指標，內容都不另抄：§ 6「靜音看得懂」與「不能被蓋住的東西」、
§ 5 跨鏡角色與片外素材、§ 7 旁白的講稿自查、§ 9 最沒把握的鏡建議先做樣片，自檢清單加一項；`workflow-iteration.md` 加一段指到修改回合。
全部是人看的規則，`check_video_spec.py` 沒有改。

## 保留不動的

- 五階段訪談、追問紀律、能力對照表、上游 69 個元件的條目、節奏規範（旁白語速除外）、分鏡六步法、spec 範本與範例的結構。
- `Full Code/`、`spec-mono/`：上游示範主題的原始碼與精簡版，內容照上游（範例資料裡的產品名也照上游）。早期整批取代字詞時改壞過 `Full Code/sections/` 的 5 個 `.jsx` 與 `spec-mono/tokens.css`，2026-12-13 已還原成上游原檔（和上游逐位元組相同），之後不要再對這兩個資料夾做整批取代或繁簡轉換。

## 比對上游時

- 先把上游文字轉成繁體再比，否則整份都是差異。
- 上游改了 `references/spec-rules.md` 的規則、範本欄位或元件目錄時，同步改 `scripts/check_video_spec.py` 與測試。
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40

# video-spec-builder/references/spec-rules.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/references/spec-rules.md")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/references/spec-rules.md" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_SPEC_RULES_MD_89A92D2490'
---
name: spec-rules
description: 填寫 video-spec.md 模板時的欄位約束、規格一致性校驗、交付前自檢清單。配合 templates/video-spec-template.md 使用——模板是骨架，本檔案是「怎麼填對」。起草和迭代 spec 前都要讀。
---

# Video Spec 填寫規則

`templates/video-spec-template.md` 是要填的骨架，本檔案是每個欄位的約束、規格一致性校驗、和輸出前的自檢清單。

通用原則：

- 時間精度統一到 0.1s
- 每個分鏡的「元件」ID 必須來自 `components-catalog.md` 登記的真實 ID，不許自創
- 只把使用者明確說過的寫進 spec；推斷的內容標 `[待使用者確認]`，純空缺標 `[待補充]`，不憑空補

---

## 規格一致性校驗

§ 1 影片基本盤和 § 4 視覺規範裡的規格，任一項不一致 → 直接報錯回去修，不要輸出。

- 平臺是 YouTube Shorts / 抖音 / TikTok / 小紅書 / 微信視頻號 / 快手 / IG 或 FB 的 Reels、限動（限時動態、Stories），或只寫「短影音」「短影片」→ 畫面比例必須 9:16
- 平臺是 YouTube 長影片 / B 站 / 釋出會大屏 → 畫面比例必須 16:9
- 平臺是 X / LinkedIn → 畫面比例 1:1 或 16:9
- 平臺是產品官網 / Demo / 內部 → 通常 16:9（不是 16:9 時檢查程式給警告，不擋）
- 平臺和比例不合、但真的要這樣做（例如抖音另出一支橫式版本）→ 在「畫面規格」寫明是**刻意**的版本；沒寫就當成寫錯，檢查程式會擋。「不是刻意」「並非刻意」這類否定句不算寫明
- 同一欄同時寫了直式和橫式平臺（例如「YouTube，另剪 Shorts」）→ 檢查程式不擋，只警告，主版本的比例要自己確認；「YouTube（非 Shorts）」這種否定寫法只算 YouTube
- 只寫 IG / Facebook / Threads / LINE 沒說是 Reels、限動還是貼文，或寫了名單以外的平臺 → 檢查程式不核對比例，會給一條警告說沒檢查；比例要自己確認
- 「平臺與時長」的時長要定成一個數字（「180 秒」「1 分 30 秒」）；寫範圍（「30-60 秒」）或沒寫都不能交付，因為沒辦法核對分鏡總時長
- 時長與資訊密度匹配：抓眼球型預設 ≤ 60s / 講清楚型 30s-5min / 沉浸型 ≥ 60s
- 視覺主題必填，2 選 1（預設或自定義），不能空
- accent 色不改寫預設；改就給具體 hex，不接受「品牌色」「和 logo 一樣」
- 畫質：草稿 / review 階段填 standard，最終交付填 high（high 渲染耗時約翻倍）。本機 HyperFrames CLI 現在的檔位叫 `draft`（反覆修改）／`looks`（第一次正式編碼，預設）／`delivery`（最終交付），`standard`、`high` 仍可用；spec 寫哪一組都可以，但同一份 spec 只用一組。對應：`render --help` 寫明 `delivery` 就是 `high`，所以最終交付寫 `high` 或 `delivery` 是同一檔；`standard` 對應新名稱的哪一檔，說明沒有寫，以 `render --help` 為準，不要自己對

---

## 各節欄位約束

### § 1 影片基本盤
- 範本列的 10 個欄位（標題、目的、受眾、觀眾熟悉度、平臺與時長、畫面規格、輸出、核心資訊、資訊密度、語氣基調）一行都不能少；不知道就寫 `[待補充]`，不能把整行刪掉，也不能只寫「-」「？」「…」。寫「TBD」「待定」「待補充」（沒加方括號或用別種括號）一律當成待補標記。同一個欄位只寫一行；寫了兩行而且內容不同，渲染端不知道以哪一行為準，檢查程式會擋（§ 4 視覺主題與每鏡 12 欄相同）
- 目的 / 受眾 / 核心資訊 每項不允許敷衍形容詞
- 觀眾熟悉度必須給術語邊界，不接受「都看得懂」
- 語氣基調給具體參考形象，不接受「專業 / 高大上」
- 核心資訊 ≤ 12 字，能被剪成大字海報標題。算法（檢查程式同）：中文一個字算 1；一個英文單字或一串數字算 1；標點與空白不算；句尾括號裡的註記（如「（8 字）」）不算

### § 2 敘事結構
- 敘事節拍各段時間區間加起來 = 全片總時長
- 情緒曲線 3 個詞必須有變化方向，不接受「好看 / 值」
- 音畫關係至少 1 處錯位點，不接受「全程同步」
- 同質化反例至少 3 條（視覺 / 敘事 / 節奏 各 1）

### § 3 表達手段
- 場景型別 3-5 種，按出現順序列（30 秒以下的短片 2 種也可以）
- 社媒短影片（上面「必須 9:16」那一列的直式平臺）預設選「卡拉 OK 逐詞」字幕；使用者明確要別種（例如逐字寫出、整句常駐）就照他的，並寫明不開聲音時怎麼讀得懂
- 3D / shader / 音訊反應 每項要明確要不要，要就必有描述
- 節奏基準與資訊密度一致

### § 4 視覺規範
- 只能調 4 個維度：accent 色 / 裝飾密度 / 元件白名單 / 元件黑名單
- 主題鎖定的維度（背景 / 字號 / 字型 / 字重 / 動效曲線 / 圓角間距）不在這裡覆蓋，要改就換主題
- 選了哪個主題寫在「視覺主題」那一行的開頭（預設名，或 `design.md（專案根目錄）`）；這一行不能少
- 選 8 個預設風格之一時，除了預設名還要寫「token 來源：hyperframes 的 `visual-styles.md`〈預設名〉，渲染前放進專案根 `design.md`」；渲染端不會只憑名字套用。來源那句的〈預設名〉要和選的主題是同一個，也要寫到 `design.md`；寫成別的預設名會被檢查程式擋下
- 預設風格自帶的動態（`visual-styles.md` 該段的 motion）和分鏡寫的動效、轉場牴觸時，渲染端以分鏡表為準，但只限分鏡有寫到的鏡頭與切點；分鏡沒寫到的動效，以及顏色、字型、圓角、緩動，仍由預設決定（`hyperframes/references/video-spec-handoff.md`〈Conflicts seen on the first run〉）。所以規格階段要的動效和轉場都明寫在該鏡的「動效要點」「轉場進入／離開」，不指望預設自己補，也不為了配合預設改掉使用者要的動效；牴觸明顯時在 § 9 登記一行，渲染端會把取捨寫進 `design.md`
- 不寫具體 px / ms / 字號數值

### § 5 素材清單
- 已有素材必有具體路徑；路徑不存在直接說，不假裝能用。使用者說有、資料夾裡還沒有的，仍列在這裡並註明「渲染前要放入」，§ 9 登記。檢查程式會給警告的情況：這一節有項目沒寫路徑（只寫「已有」）；寫了路徑但專案資料夾裡找不到檔案；Scene 的「素材依賴」標了已有、路徑卻找不到，或沒寫路徑而這一節也沒列；自訂主題卻找不到 `design.md`。有空白的路徑用反引號包起來；內容其實寫在 spec 裡的（「見本 spec § 6」「inline」）不算檔案
- 不是使用者自己拍的照片、影片（官方、新聞、圖庫、別人提供）寫來源與授權；授權不明的不列為已有素材，也不排進分鏡
- 待生成素材必寫生成方式：TTS 旁白寫男聲或女聲與 `voice-reply` 路線（不寫 voice ID，見 § 7）、語速（照 § 7「旁白語速」）、原始檔；字幕寫共用聽寫路由；其他素材寫工具與輸出檔
- 待搜尋素材 4 項（源平臺 / 關鍵詞 / 用途 / 驗收標準）缺一不可；另外寫明由誰找（使用者自己放入，或渲染階段經同意後下載）
- 關鍵詞具體可搜，中文模糊詞翻譯成英文，不寫「好看 / 有質感」
- 跨鏡出現的角色或主視覺列成一項素材：來源檔、有哪幾個表情或姿態的名稱、誰確認的；還沒定就列進 § 9，不讓每一鏡各寫各的長相（做法見 `code-animation-video/references/explainer-workflow.md` §4 的共用 SVG 與表情群組；生成影片的角色照各生片技能的定妝照或設定圖）
- 使用者給的網址、logo、參考圖怎麼取得與使用，照 `video-creation-automation/references/quick-intake.md`〈手邊的素材與網址〉與 `code-animation-video/references/source-materials.md`；這一節只記路徑、來源與授權

### § 6 分鏡表（重點）

欄位約束：

- **時間**：起止秒，精度 0.1s，禁用「大概 3 秒 / 短暫停頓」；下一鏡的開始 = 上一鏡的結束，中間不留空隙也不重疊（轉場的時間算進前後鏡，或獨立成一鏡）
- **型別**：A-roll（主線講解）/ B-roll（輔助鏡頭）/ 轉場（獨立成鏡的過場如反白閃屏）
- **元件**：必須是 components-catalog.md 登記過的 ID；找不到 → `broll-abstract.placeholder` 佔位 + 在 § 9 登記。這一格只放元件 ID（多個用 `+` 連接，括號裡可加一句用途）；檔案路徑寫到「素材依賴」，不寫在這裡。照片、實拍、螢幕錄影為主的鏡頭用 `media.*`，要疊字幕、關鍵詞、大字就用 `+` 接疊加層元件（`components-catalog.md` [使用方式]、[實拍與照片]）
- **旁白文案 vs 屏顯文案**：哪怕內容一樣也分開寫（一個是聽到的、一個是看到的）；兩格裡給觀眾看的中文和英文、數字之間留一個半形空白（「打開 Claude Code 的設定」「第 3 章」；旁白文案這一格也是字幕的來源，字幕跟著它走），全形標點旁不留。送進語音引擎的朗讀稿由 `voice-reply` 自己處理：這裡不檢查那一份，也不必為了念法把這兩格的空白拿掉。自己寫的用 `check_video_spec.py --fix-spacing` 直接補；使用者指定的原句與引文照原樣，用 `--allow-tight "<原文>=<理由>"` 或規格旁的 `spacing-allow.txt`（一行一條「原文 = 理由」）放行
- **期待內容**：這一鏡傳達的具體資訊（資料 / 概念 / 情緒 / 動作），不接受空話
- **期待效果**：觀眾該產生的反應，不接受「好看 / 高階」
- **畫面描述**：鏡頭裡有什麼、佈局如何、是否 3D、9:16 還是 16:9 適配——所有視覺維度都要落進來。用了 `media.*` 的鏡頭要寫取景：預設保持原比例、原取景，整張放進畫面；要裁切、改比例、推近到切掉人或物，在同一句寫明誰要求的（「使用者要求裁成 9:16」「依王老師要求推近到臉」），沒要求就不做；沒寫的檢查程式會擋（保留原取景是常設規則）。使用者給過常設同意的素材，同一句寫「依使用者常設同意：…」引用，不必每支片重問；涵蓋範圍見 `components-catalog.md`〈實拍與照片〉
- **動效要點**：動詞級（SLAMS / CASCADE / FLOATS / DRAWS），不寫 ms / ease 引數
- **靜音看得懂**（人看，程式不擋）：每一鏡的「畫面描述」加「動效要點」讀下來，要寫得出一句「畫面在發生什麼」（誰或什麼東西、做了什麼、變成什麼）；只寫得出畫面上的字，或整支大半的鏡都只有字卡，就退回重拆。圖像當主角，屏顯文案只補名稱、數字與結論。題目、做法與例外（真人對著鏡頭講的段落、類型本來就有的大字頁）的主版本在 `video-creation-automation/references/type-defaults.md`〈靜音看得懂〉
- **不能被蓋住的東西**：用了 `media.*` 的鏡頭，畫面上有要讓觀眾看清楚的東西（臉、書名、產品、白板、螢幕上的重點）時，在「畫面描述」寫明是什麼、在畫面哪一塊、從第幾秒到第幾秒，疊加層元件不排在那一塊；渲染端照 `video-creation-automation/references/type-defaults.md`〈關卡二：素材對應表〉那一欄與 `gotchas.md`〈疊層檢查〉處理
- **音效描述**：每個 Scene 都要寫——無音效寫「無」
- **轉場**：進入 + 離開必填，「硬切」是合法轉場也必須明寫
- **素材依賴**：Scene 用到的具體素材都列出。用了 `media.*` 的鏡頭另寫：路徑或 § 5 待搜的哪一條 · 入出點（原片幾秒到幾秒；用整段寫「整段」、定格寫「定格在原片幾秒」、素材還沒到寫「入出點渲染前選」並在 § 9 登記）· 速度 · 原音保留／靜音／壓低到多少 · 第三方素材的來源與授權

特殊規則：

- 反白閃屏全片 ≤ 2 次，兩次間隔 ≥ 8s；第 2 次起在畫面描述裡註明「第 N 次反白閃屏（剩 N 次）」。寫在哪一欄都算次數：只寫在「畫面描述」或「動效要點」、轉場欄沒寫的也算一次
- 末鏡是唯一允許 exit 動畫（fade-out 到黑）的 Scene，其他 Scene 只寫 entrance
- 9:16 豎屏佈局：三列變三行 / 字幕區域上移 / 最大寬度收窄 / 大字收窄到畫面 60% 寬——畫面描述必須考慮
- A-roll 必須有完整旁白原文（字幕逐詞高亮，省略號不行）
- 同一元件全片用 ≥ 4 次 → 視覺單調警告，考慮換元件（`media.*` 不算：每次播的是不同素材）
- 用了 `media.archival-footage` 的鏡頭，畫面上要有出處文字（如「畫面：NASA」），並在素材依賴寫來源與授權
- 過場（bridge）鏡頭佔比 ≤ 15%
- 有屏顯文字或旁白的鏡頭不短於 0.8s（`pacing-rules.md` 三檔裡最短的鏡長）；只放反白閃屏的過場鏡除外
- 末鏡有屏顯文字時鏡長要比 2s 長：算圖端的 `check` 要求全片最後一行字在畫面上停滿 2s（`line_unread`），進場和淡出還要佔時間，剛好 2s 會不夠。短於這兩條時檢查程式給警告；屏顯文字每鏡該讀多久沒有實測的字/秒數字，不另外設門檻
- 每鏡旁白要在鏡長內念完：要的秒數 = 該鏡旁白字數 ÷ § 7「旁白語速」（算字方法見 `pacing-rules.md`〈旁白語速〉）。超過鏡長、多出的部分在 15% 以內（含剛好 15%）→ 警告，還能在 1.15 倍內念完；多出超過 15% → 擋（得加速超出 `voice-reply` 的 0.85–1.15 倍才念得完）。修法：刪字、把後半句移到下一鏡、拉長這一鏡
- hook 鏡頭必須落在影片開頭 3s 內至少 1 個

### § 7 音訊時間軸
- 用 TTS（含「AI 配音」「文字轉語音」「語音合成」或寫了 `voice-reply`）就要在 spec 裡定下男聲或女聲；「男聲或女聲待定」「女聲（待使用者確認）」「男女聲都可以」都不能交付（合成前一定要知道），先回去問使用者。寫「男聲」「女聲」或 `--voice-gender female|male` 其中一個；「女性觀眾」這類描述受眾的字不算
- TTS 旁白寫清「男聲／女聲、`voice-reply --use narration`、語速、script 檔案」（旁白可以是一個檔分秒段，也可以逐句各一個檔；script 檔在渲染階段照 § 6 的旁白文案建立，規格階段不建）；引擎順序照 `knowledge/聲音生成路由.md`〈一、路線〉，不抄進 spec，交付時記實際用的引擎與退回原因
- 有旁白就要有一行「旁白語速」：一個每秒字數加來源（例：`4.5 字/秒（來源：檔位預設·紀錄型）`）。規格階段不合成聲音，不要為了填實測值先合成：真人旁白寫所選檔位的預設（`pacing-rules.md`〈旁白語速〉三檔下緣），來源寫「檔位預設」；TTS 旁白在選定的聲音量過之前一律寫 `3.5 字/秒（來源：合成聲音預設）`（三檔量自成片，沒量過的合成聲音不一定念得到；3.5 是沒量過時的保守值，見 `pacing-rules.md`〈合成聲音預設〉）；使用者自己錄、當場念過一段計時的，寫成 `實測：念了哪段、幾字幾秒`（「還沒實測」「渲染時再實測」「實測前先用」這類說法不算實測）。數字只寫一個，來源與備註放括號裡；括號外出現兩個不同的每秒字數會被擋。渲染階段合成第一段後實測、回填數字與來源，再跑一次檢查。沒有旁白寫「無」
- STT（字幕時間戳）寫在 § 5 待生成素材的字幕那一列或這一節都可以，寫清正式順序 Groq → WhisperX → faster-whisper → MacWhisper（兩位以上說話者直接 WhisperX）；whisper.cpp 僅限明確快速預覽，SenseVoice 僅限補充分析
- BGM volume 通常 0.15-0.25，旁白同時存在時 ducking 到 0.1-0.15
- 音效時間碼必須能在 § 6 分鏡表找到對應觸發點
- BGM 起止時間 = 影片總時長
- 旁白文案定稿前照 `video-creation-automation/references/type-defaults.md`〈講稿自查〉七條逐段對一次（主版本在那裡）；改了哪幾句寫進交付訊息

### § 8 參考與反例
- 至少 1 個正向參考 + 1 個差異化點
- 至少 1 個反例 + 3 條「絕對不要」（視覺 / 敘事 / 節奏 各 1）
- 不接受「都好看 / 都不像」

### § 9 開放問題
- 欄位路徑寫法：`節名 / 子項`——一級用節標題（不帶編號），二級用欄位名，Scene 用 `Scene NN` 兩位補零
- 示例：`影片基本盤 / 核心資訊` · `Scene 03 / 畫面描述` · `音訊時間軸 / 背景音樂`
- 無開放問題寫「無，spec 已完整」
- 最沒把握的一兩鏡（版面最擠、同一種版面重複最多次、素材最弱，或第一次用的做法）登記在這裡，註明「建議渲染端先做成樣片」；挑法的主版本在 `video-creation-automation/references/type-defaults.md`〈樣片挑哪一段〉

---

## 檢查程式會擋什麼

`scripts/check_video_spec.py` 照上面的規則檢查；這張表和程式必須一致，改了一邊就要改另一邊與測試。ERROR 會讓結束碼變 1（不能交付），WARN 不改結束碼但要逐條看過。

| 項目 | ERROR（擋） | WARN（只提醒） |
| :-- | :-- | :-- |
| 開頭句、章節 | 第一句不對；缺章節、章節重複或順序不對；範本佔位符沒換掉 | — |
| § 1 欄位 | 10 個欄位少任何一行；欄位空白或只寫「-」「？」「…」；同一欄位寫了兩行而且內容不同 | — |
| 待補標記 | 必填格（§ 1 的 10 欄、§ 4 視覺主題、每鏡 12 欄）整格只有 `[待補充]`／`[待使用者確認]`／`[待補充素材]`，或沒加方括號的「TBD」「待定」「待補充」。加 `--draft` 時這一條改成警告，其餘照舊 | 格子裡有內容、另外帶著待補標記（例如 `[待補充素材] 真人片段；退化方案：…`）；全文每種標記各報一次數量 |
| 時長 | 「平臺與時長」沒寫時長或寫成範圍；末鏡結束時間和它差超過 0.5s | — |
| 平臺與比例 | 沒寫比例，或只寫了不做的比例；直式平臺不是 9:16、橫式平臺不是 16:9、X／LinkedIn 不是 1:1 或 16:9（「畫面規格」或「平臺與時長」寫明刻意時降為警告；「不是刻意」不算） | 寫了不只一種要做的比例；同時列了不同版型的平臺；官網／Demo／內部不是 16:9；只寫 IG／Facebook 這類沒說貼文型態；名單以外的平臺（沒檢查比例） |
| 核心資訊 | 超過 12 字（旁邊帶著待補標記也照算） | — |
| § 4 主題 | 沒有「視覺主題」這一行或是空的；寫了兩行而且內容不同；token 來源寫的預設名和選的主題不是同一個（另一處寫對也不抵銷） | 選了預設卻沒寫 token 來源；來源句沒寫〈預設名〉或沒寫 `design.md`；看不出選的是預設還是 `design.md`；「視覺主題」那一行寫了不只一個預設名 |
| Scene 標題與時間 | § 6 沒有任何 Scene；Scene 標題出現在 § 6 以外；標題格式、編號不連續、時間不是秒數或精度超過 0.1s、結束不大於開始、第一鏡不從 0.0s、兩鏡重疊、兩鏡之間空了超過 0.1s | 兩鏡之間剛好空 0.1s（多半是筆誤）；有屏顯文字或旁白的鏡頭短於 0.8s（只放反白閃屏的過場鏡除外）；末鏡有屏顯文字但鏡長不超過 2s |
| Scene 欄位 | 12 欄缺任何一欄；欄位空白或只寫「-」「？」「…」（屏顯文案可以只寫一個「？」）；同一欄寫了兩行而且內容不同 | — |
| 元件 | `x.y` 形式的 ID 不在 catalog；整格沒有任何 catalog 的 ID | 合法 ID 旁邊還有 catalog 以外的文字（括號裡的說明、檔名、網址不算）；同一元件用 4 次以上（`media.*` 不算）；用了佔位元件 |
| 實拍與照片（`media.*`） | 一鏡有兩個以上 media 主體（`media.archival-footage` 不算）；畫面描述寫了裁切、改比例、重新取景、拉伸，同一句卻沒寫誰要求的（「使用者／本人／客戶／委託人／業主（的）要求或同意」「Alex 要求」這類英文名字、「王老師的要求」這類帶稱謂的名字、「依 某某 要求／指示」都算；常設同意要在「常設」前面寫是誰的：「依使用者常設同意：…」「（使用者常設同意）」「依 Alex 常設同意」算，「依常設同意」「依先前的常設同意」「依常設之同意」不算；主體和常設之間可以寫時間（「依使用者 2026 年 12 月的常設同意」算），寫了「以外」「撤回」「撤銷」這類排除或收回的字不算；括號裡的逗號不切句；「不裁切」「無裁切」「不拉伸變形」「裁切：無」這類否定不算裁切；「非使用者要求」「未經使用者同意」不算同意）；素材依賴寫「無」（「無，…」也算）；用了 `media.archival-footage` 卻在屏顯文案、畫面描述、素材依賴都找不到明確的出處寫法：出處、來源：／來源加名稱或網址／來源頁、版權、授權：、©、credit、courtesy、畫面提供／提供：，或「畫面：」後面接英文名稱（「左畫面：發射塔」「光線來源在左」「素材：a.mp4」不算）。素材依賴整格是待補標記時，出處這條跟著待補規則走（`--draft` 時警告） | 播影片的 media 元件沒寫入出點：「入點」「出點」「原片 …」「整段」「定格」或原片的時間區間（`00:12–00:22`、`12.0s–22.0s`；寫在聲音檔或旁白後面的區間不算）都算；照片元件不必寫，`media.archival-footage` 只接照片元件時也不必 |
| A-roll 旁白 | 寫「無」或用省略號 | — |
| 中英文間距 | 旁白文案、屏顯文案（有引號時只看引號裡的字）裡中文貼著英文字母或數字、中間沒有半形空白（2027-01-02 起會擋；判斷和做片技能的 `spacing_check.py` 是同一段程式：行內程式碼、算式、`{{…}}`、hashtag 不算（`@帳號` 是一般的字，後面接中文照算），網址、路徑、旗標、色碼只有內部不算、兩頭貼著中文照算）。補：`--fix-spacing`；放行：`--allow-tight "<原文>=<理由>"` 或規格旁的 `spacing-allow.txt` | 放行寫法有問題（沒有理由、不是「原文=理由」） |
| 動效、轉場 | 出現 ms、ease、cubic-bezier 這類動畫參數 | — |
| 反白閃屏 | 超過 2 次；兩次間隔不到 8s（轉場欄、元件、畫面描述、動效要點都算；同一鏡重複描述同一次不重複算，「不用反白閃屏」不算） | — |
| TTS | 沒寫男聲或女聲；寫了但還是待定（含只寫一種、後面標待確認，或寫都可以） | 沒寫 `voice-reply` 路線；出現 voice ID |
| 旁白語速（§ 7） | 有旁白卻沒有「旁白語速」這一行，或寫無；寫了兩行而且不同；寫成範圍、括號外有兩個不同的每秒字數，或讀不出每秒幾字；來源寫「合成聲音預設」但數字不是 3.5；某一鏡旁白要的秒數比鏡長多出超過 15%。整格只有待補標記照待補規則（`--draft` 時警告）。全片沒有旁白時這一行不檢查 | 沒寫來源（實測、檔位預設或合成聲音預設；「還沒實測」這類不算來源）；寫了實測卻沒寫怎麼量的（`實測：…` 後面要有數字）；寫檔位預設但數字不是三檔預設之一；§ 5／§ 7 寫了 TTS、來源卻是檔位預設（沒實測時該用合成聲音預設）；數字不在 3–8 字/秒；某一鏡旁白要的秒數超過鏡長、但多出 15% 以內（含剛好 15%） |
| 已有素材的路徑（`--spec-only` 時也查） | — | § 5「已有素材」有項目沒寫檔案路徑；Scene「素材依賴」寫了已有卻沒有路徑、§ 5 也沒列 |
| 專案檔案（`--spec-only` 時不查） | — | § 4 是自訂主題但專案根沒有 `frame.md`／`design.md`／`DESIGN.md`；§ 5「已有素材」寫的檔案路徑、或 Scene「素材依賴」標成已有的路徑，在專案資料夾裡找不到 |
| 工具評估 | 同資料夾沒有 `TOOL_EVALUATION.md`，或它沒通過共享驗證器（`--spec-only` 時略過，只給範例與測試用） | — |

程式判斷不了的（內容是不是空話、hook 強不強、屏顯文字讀不讀得完、旁白和畫面在鏡內對不對得上、宣告的語速是不是真的量過、預設風格的動態和分鏡有沒有牴觸、9:16 佈局有沒有落進畫面描述、素材的授權是不是真的、音效時間碼對不對得上、過場佔比）仍要照下面的清單人工看。

檢查程式最後一行 `RESULT` 會印旁白總字數、宣告的語速與念完要的秒數（`narration_units`、`narration_rate`、`narration_seconds`）；`--json` 另有每一鏡的字數與秒數（`narration.per_scene`）。

---

## 交付前自檢清單

先跑 `scripts/check_video_spec.py <video-spec.md>`（SKILL.md [交付前檢查]），`RESULT ok` 之後再逐條過下面的清單——程式只擋得住格式、數字與 ID，內容好不好仍要人看：

- [ ] 正文第一句是「請你按照以下 script，幫我生成一條影片……」
- [ ] § 1 影片基本盤欄位全填，不知道的寫 `[待補充]`，不留空（整格只有待補標記的，交付前要補齊；檢查程式預設會擋）
- [ ] 規格一致性校驗全過（見上）
- [ ] 受眾畫像具體到職業 + 痛點，核心資訊 ≤ 12 字
- [ ] § 6 每個 Scene 12 欄位全填，「畫面描述 / 音效描述 / 期待內容 / 期待效果」無一省略
- [ ] 每個 Scene 時間精度 0.1s；元件 ID 真實、無自創
- [ ] 每個 Scene 轉場進入 + 離開都寫了，「硬切」也明寫
- [ ] 動效欄位只寫動詞，不寫 ms / ease 引數
- [ ] 靜音看得懂：遮住屏顯文案，每一鏡都寫得出一句「畫面在發生什麼」；旁白文案過了講稿自查
- [ ] 旁白文案與屏顯文案分開寫，哪怕內容相同
- [ ] 反白閃屏全片 ≤ 2 次、間隔 ≥ 8s；末鏡是唯一允許 exit 動畫的 Scene
- [ ] 9:16 豎屏的佈局差異已落進每個 Scene 的畫面描述
- [ ] § 7 音效時間碼能在 § 6 找到觸發點，BGM 起止時間 = 影片總時長
- [ ] § 7「旁白語速」寫了一個數字和來源；渲染階段實測後已回填，回填後重跑過檢查
- [ ] 用 `media.*` 的鏡頭：素材、入出點、速度、原音、第三方的來源與授權都寫了；沒有使用者沒要過的裁切或改比例
- [ ] 節奏檔位與資訊密度匹配、總時長誤差 ≤ ±0.5s（詳見 `pacing-rules.md`）
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_SPEC_RULES_MD_89A92D2490

# video-spec-builder/references/workflow-0-1.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/references/workflow-0-1.md")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/references/workflow-0-1.md" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_WORKFLOW_0_1_MD_E9911B434B'
---
name: workflow-0-1
description: 0-1 模式工作流。從使用者初次表達需求到生成 video-spec.md 的完整流程。
---

# 0-1 模式工作流

[使用時機]
    專案裡沒有 video-spec.md，使用者第一次表達想做影片。

[工作流]
    Phase 1 影片基本盤 → Phase 2 素材盤點 → Phase 3 表達手段 →
    Phase 4 視覺主題 → Phase 5 參考與反例 → 充足度判斷 → 工具評估 → 拆分鏡 → 輸出 spec → 交付前檢查

[頂層規則]
    - 每個 Phase 都要達到 [硬指標]，不達到不進下一個
    - 但允許漸進式——使用者回答覆蓋了某項，直接吸收，不必機械重問
    - 形容詞永遠不算合格答案
    - 不主動告知能力是失職——使用者不知道你能做什麼是常態
    - Phase 之間用承上啟下的人話過渡，不要喊"進入 Phase N"

---

## Phase 1 · 影片基本盤

[目標]
    讓使用者的影片意圖收斂到具體決策——目的 / 受眾 / 平臺 / 時長 / 核心資訊 / 節奏 / 調性。
    流程順序很重要：不要一上來就報硬指標，要讓使用者先倒出腦裡的東西。

[起始動作 · 先聽使用者開放式描述]
    初始化時，你已經問過使用者"說說你想做什麼樣的影片"（或使用者第一句話就講了，你已經複述過）。
    使用者的初始描述裡可能包含：目的 / 受眾 / 平臺 / 時長 / 核心資訊 / 素材有無 / 風格傾向 / 參考影片 等。

    第一步是"聽 + 抽取"：
    - 從使用者的開放描述裡，把已經表達的維度抽取出來記在心裡
    - 不要讓使用者重複回答他已經說過的
    - 複述確認已抽到的內容，讓使用者校正

    舉例：
    使用者說"我想做一期關於 SpaceX 發展史的影片，3 分鐘，B 站，航天迷向"
    你應該抽到：目的（科普）、受眾（航天迷）、平臺（B 站）、時長（3 分鐘）
    你應該追問：核心資訊一句話 / 資訊密度 / Tone / 觀眾熟悉度 / 等

[早期單獨問 · 你有逐字稿嗎？]
    在 Phase 1 中段（目的/受眾/平臺/時長已知後，核心資訊確定前後），單獨問一次逐字稿：

    "你有逐字稿嗎？還是需要我幫你起草？"

    這一問決定後續分支：
    - 使用者有逐字稿 → 後續基於逐字稿追問鏡頭節奏 / 文字呈現 / 視覺風格 等
    - 使用者沒逐字稿 → 基本盤問完就主動提議"基於你已答的我先起草一版你審"；
      使用者如果已經先把素材講了，照溢位吸收，草稿和素材確認可以放在同一輪
    - 起草的句子本來就是你寫的，不必逐句標 `[待使用者確認]`；但凡是你從他的話推出來、
      他沒親口說過的切入角度（例如拿他提過的競品當開場），交稿時要點名請他拍板

    不要把逐字稿問題和音訊方案混在一起問（像 "TTS vs 真人錄音 + 你有逐字稿嗎" 這種）。
    逐字稿是單獨優先順序最高的內容素材問題，單獨問。
    「單獨問」是指它自成一題、不和音訊方案綁成同一題；和其他基本盤問題放在同一輪可以。

[硬指標]
    - 影片目的明確（科普 / 營銷 / 教學 / 產品演示 / 品牌 / 紀錄 挑主導）
    - 目標受眾有具體畫像（年齡 / 職業 / 看影片的場景）
    - 平臺與規格四連答（平臺 / 時長定成一個數字、精確到秒 / 比例 / 幀率）；
      平臺和時長要使用者親口答，比例和幀率可以由你照平臺推定後告知，使用者沒反對就算達標
    - 核心資訊一句話 ≤ 12 字（算法見 `spec-rules.md` § 1）
    - 資訊密度三選一（hook / 教程 / 紀錄）；問之前先讀 `references/pacing-rules.md` 的 [三檔節奏]，
      這裡只定檔位和大概的每鏡秒數，平均每鏡精確秒數留到聊表達手段時再釘
    - Tone of Voice 有參考形象（如 "Karpathy 風格"、"Apple 釋出會風格"）
    - 觀眾熟悉度有邊界（懂哪些術語 / 不懂哪些）
    - 輸出格式與畫質（範本 § 1「輸出」欄）：題庫沒有這一題，由你照 `spec-rules.md` 的預設
      （mp4；審片用 standard、定稿交付用 high）講給使用者聽，他沒反對就算定；要透明底或別的格式他會說

[圍欄]
    - 不接受"年輕人"、"所有人"、"懂行的人"——逼到具體畫像
    - 不接受"想火"、"高大上"、"顯得專業"——這是結果不是目的
    - 不接受 12 字以上的核心資訊——砍
    - 不接受"看著辦"、"中等節奏"——給絕對值
    - 不打客套開場白，不說"好的，我來幫你做影片"

[詳細問法]
    → `references/question-bank.md` Phase 1

[完成後銜接文案]
    用承上啟下的口語，不要用"進入 Phase N"這種技術語言。

    × "Phase 1 鎖定 → 進入 Phase 2"
    ✓ "好，你這影片的基本盤我懂了——[一句話複述核心資訊]。現在聊聊你手頭有什麼素材。"

---

## Phase 2 · 素材盤點

[目標]
    搞清楚每類素材的狀態（已有 / 待生成 / 無需），列出待搜尋清單。

[Phase 2 重要前置 · 逐字稿處理]
    逐字稿在 Phase 1 後期已經問過一次。

    - 如果使用者有逐字稿 → 跳過"逐字稿"維度，直接進音訊/影片/圖形/資料
    - 如果使用者沒逐字稿且需要你起草 → 現在開始起草（基於 Phase 1 七維度），起草完讓使用者審，然後才繼續 Phase 2 後續

[硬指標]
    - 6 類素材狀態明確（內容 / 音訊 / 影片影像 / 圖形 / 3D / 待搜尋）
    - 每個"無"都判斷過能否由你生成或列入搜尋
    - 待搜尋每條必須 4 欄位齊全（源平臺 / 關鍵詞 / 用途 / 驗收）
    - 照片、實拍、螢幕錄影每項說得出：要用哪一段（入出點）、速度、原音怎麼處理、取景
      （預設原比例，裁切要使用者明說）、不是自己拍的來源與授權——之後排進 `media.*` 元件
    - 旁白有一個語速數字：使用者自己錄的請他念測試稿實測；TTS 先記合成聲音預設 3.5（`pacing-rules.md`〈旁白語速〉）

[圍欄]
    - 不假裝有素材——空缺就標 [待補充]
    - 不下載素材，只列清單；清單上的東西預設由使用者自己找來放進專案，
      要由渲染階段代為下載時，得等規格與工具評估都過了、使用者同意之後才做，spec 裡寫明是哪一種
    - 中文關鍵詞必須翻譯成英文搜尋詞
    - 沒逐字稿先問要不要你起草，不要默默替使用者寫
    - 使用者提供的素材路徑不存在時直接告訴他，不要假裝能用；他說晚點會放進去時，
      spec § 5 照他給的路徑記，註明「使用者說有、資料夾裡還沒看到，渲染前要放入」，並在 § 9 登記。
      這樣算素材狀態明確，可以往下走；沒看過的素材，構圖與畫質不要自己假設

[詳細問法]
    → `references/question-bank.md` Phase 2

[完成後銜接文案]
    ✓ "素材清點完了——逐字稿你來出，B-roll 我列了 4 條待搜。接下來定一下影片本身怎麼講，畫面用什麼手段。"

---

## Phase 3 · 表達手段

[目標]
    主動激發可用能力，讓使用者在知情前提下做選擇。

[硬指標]
    - 場景型別組合選定 3-5 類（30 秒以下的短片 2 類也可以）
    - 文字呈現方式選定（常駐字幕 / 關鍵詞高亮 / 卡拉 OK / 打字機 / 文字標記 / 動態字重 等）
    - 動效語言定調（轉場密度 / 型別 / 音訊反應視覺化與否）
    - 節奏基準精確到平均每鏡頭秒數（釘秒數前必讀 `references/pacing-rules.md`，
      按影片型別 / 平臺查節奏檔位，不許憑印象給秒數）
    - 旁白語速定成一個數字並說得出來源（實測、檔位預設或合成聲音預設），目標旁白字數照它換算
    - 敘事節拍曲線（hook / 展開 / 高潮 / CTA 時間區間）
    - 情緒曲線（開頭 / 中段 / 收尾 3 個情緒詞）
    - 音畫關係明確（敘事 vs 氛圍 + 至少 1 處錯位點）

[圍欄]
    - 不一次性把能力對照表全拋給使用者——選使用者沒主動提的 1-2 個最相關能力主動告知
    - 不接受全程同步的音畫關係（至少 1 處錯位）
    - 不接受"看著辦的節奏"——必須釘到秒
    - 不許諾系統做不到的能力——給替代方案

[詳細問法]
    → `references/question-bank.md` Phase 3

[完成後銜接文案]
    ✓ "表達手段定下來了——平均 2.4s/鏡，hook 前 5 秒壓滿，中段一處錯位用環境音蓋旁白。接下來挑一下整片的視覺調子。"

---

## Phase 4 · 視覺主題選定

[目標]
    選定主題（2 路徑之一）+ 在主題內做可調維度的微調。

[硬指標]
    - 主題選定（8 個 HyperFrames 預設之一的名字，或自定義主題 = 專案根目錄的 design.md）；選預設時 spec § 4 另寫「token 來源：hyperframes 的 `visual-styles.md`〈預設名〉，渲染前放進專案根 `design.md`」
    - accent 色明確（預設 / hex）
    - 裝飾密度選定（minimal / medium / heavy）
    - 元件白名單 / 黑名單明確（可為空）

[圍欄]
    - 主題選定後不再追問字型 / 字號 / 字重等主題鎖定項
    - 使用者敷衍"隨便 / 看你的"→ 不接受，從 Phase 1 影片型別推薦 2-3 個預設讓他挑
    - 還是敷衍、都不要，或堅持自定義 → 走描述生成路徑，逼使用者給三個形容詞
    - 選預設時核對中文字型與主題動態節奏（`question-bank.md` 4.1 路徑 2 後面那兩條）
    - 不允許"等做出來再調主題"——必須先定

[詳細問法]
    → `references/question-bank.md` Phase 4
    問元件白名單 / 黑名單前，先讀 `references/components-catalog.md`，
    手裡有完整元件清單再問"有想用的 / 一定不要的元件嗎"。

[完成後銜接文案]
    ✓ "調子定了——Shadow Cut 主題，橙色做點綴，裝飾走 medium。再補兩個具體參考和幾條反例，方向就齊了。"

---

## Phase 5 · 參考與反例

[目標]
    用具體的參考校準方向 + 用反例排除歧義。

[硬指標]
    - 至少 1 個具體參考作品 + 1 個"9 分像 1 分不一樣"的差異化點
    - 至少 3 條"絕對不要"反例（視覺 / 敘事 / 節奏 各 1）

[圍欄]
    - 不接受"看著挺好的影片"——必須具體到作品 / 連結 / 截圖
    - 不接受"不要俗氣"——必須具體到"不要 X 配色 / Y 套路 / Z 套路"
    - 反例往往比正例更精確，用它倒推視覺決策

[詳細問法]
    → `references/question-bank.md` Phase 5

[完成後銜接文案]
    ✓ "參考和反例都到位了。我盤一下前面攢的東西夠不夠開始拆鏡頭。"

---

## [充足度判斷]

[Gate 透過條件]
    - Phase 1 所有硬指標達成（無任何一項空缺）
    - Phase 2 所有素材狀態明確
    - Phase 3 場景型別 + 節奏 + 敘事節拍齊全
    - Phase 4 主題選定
    - Phase 5 至少 1 個參考 + 3 條反例

    未達成 → 回對應 Phase 繼續追問，不允許勉強生成半成品。
    半成品比沒成品更糟糕，會誤導後續渲染。

---

## [工具評估]

    充足度判斷透過後、動筆寫 spec 之前，照 SKILL.md 的 [共享工具評估] 在 video-spec.md
    同一個資料夾寫好 `TOOL_EVALUATION.md`（完整清單逐項標狀態與理由）。
    這一步只做只讀檢查：不安裝、不下載、不上傳、不花額度、不合成聲音、不渲染。
    選定與備援的路線（旁白、字幕、素材、渲染）之後要寫進 spec 的 § 5、§ 7。

---

## [分鏡起草階段]

    起草方法論詳見 `references/scene-breakdown.md`。

    選元件時必讀 `references/components-catalog.md`：
    每個 Scene 的「元件」欄位只能填 catalog 裡登記過的真實元件 ID，
    不許自創（不許 `broll-data.*` / `transition.*` 這類編造的命名）；
    照片、實拍、螢幕錄影為主的鏡頭用 `media.*`，素材還沒到也照樣用，素材依賴寫待補；
    catalog 真的沒有對應元件 → 用 `broll-abstract.placeholder` 佔位並登記。
    寫每鏡旁白時照 § 7「旁白語速」算念不念得完（檢查程式會逐鏡核對）。

    起草後必做：用 scene-breakdown 的 [自檢清單] 自檢一遍；沒透過改完再自檢；透過進入輸出階段。

---

## [輸出階段]

[輸出規則]
    - 按 `templates/video-spec-template.md` 的骨架輸出 video-spec.md
    - 填欄位前讀 `references/spec-rules.md`：欄位約束 / 規格一致性校驗 / 交付前自檢清單
    - 未達成的地方標註 [待補充]，不要憑空補；但必填格整格只有待補標記時檢查程式會擋，
      要回去問使用者補齊才能交付（還在起草、想先看其他錯誤時可加 `--draft`，交付前不加再跑一次）
    - 分鏡表每個 Scene 都要錨定到具體元件 ID（不寫"概念卡片"，寫 `aroll.concept-card`）
    - 時長精確到 0.1s
    - 輸出前用 spec-rules.md 的 [交付前自檢清單] 逐條過一遍
    - 素材路徑用相對路徑
    - 檔名 video-spec.md，全小寫，放專案根目錄
    - 寫完跑 SKILL.md [交付前檢查] 的 `scripts/check_video_spec.py`；有 ERROR 就修到沒有，
      `RESULT ok` 之前不進下一步（它同時驗 `TOOL_EVALUATION.md`）

[完成後告訴使用者]
    只有檢查程式這一次印出 `RESULT ok` 才能說下面這段；WARN 留著的要一併說明原因。

    video-spec.md 與 TOOL_EVALUATION.md 已經寫到 [路徑]，檢查通過。

    自己審一遍看哪裡要改——畫面描述夠不夠具體、節奏對不對、待搜的素材關鍵詞夠不夠精確。

    審完沒問題了，跟我說「用 hyperframes 照 video-spec.md 做」，渲染端就按這個腳本生成影片。
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_WORKFLOW_0_1_MD_E9911B434B

# video-spec-builder/references/workflow-iteration.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/references/workflow-iteration.md")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/references/workflow-iteration.md" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_WORKFLOW_ITERATION_MD_CCB1AF4BC9'
---
name: workflow-iteration
description: 迭代模式工作流。使用者修改已有 video-spec.md 時使用。
---

# 迭代模式工作流

[觸發條件]
    使用者在已有 video-spec.md 的專案裡提出修改 / 新增 / 調整 / 替換 / 風格變更。

[工作流]
    接住需求 → 重讀現有 spec、跑一次檢查當基準 → 衝突檢測 → 判斷變更深度 → 按深度追問 → 更新 spec → 告訴使用者

    衝突檢測放在追問前面：先算出新需求和現有 spec 哪裡撞（例如多出幾秒），才知道該問什麼。
    改之前先跑一次 `scripts/check_video_spec.py`，之後才分得出哪些 WARN 原本就有、哪些是這次改出來的。

[頂層規則]
    - 無縫銜接，不開場白（不輸出 SKILL.md [初始化] 的 ASCII 與開場白），不重新跑 Phase 1-5
    - 直接讀現有 spec，接住需求，按變更深度追問
    - 不打斷使用者工作流
    - 組合變更（一次包含多個層級）按最重的處理
    - SKILL.md 的追問紀律照樣適用：使用者說「輕鬆一點」「高級一點」這類形容詞，先翻成聽得到、看得到的東西再寫進 spec
    - 按需重讀：動到秒數或鏡數讀 `pacing-rules.md`；換音樂、素材讀 `question-bank.md` Phase 2 對應題；
      動到分鏡讀 `scene-breakdown.md` 自檢清單與 `components-catalog.md`；動筆前一律讀 `spec-rules.md`

---

## 重度變更

[觸發條件]
    Phase 1 必問項本身換了（目的、受眾、平臺、總時長、核心資訊、語氣）/ 整體節奏型別變更（例如 hook 型改教程型）。
    節奏型別沒變、只是鏡數或每鏡秒數跟著別的修改變動，§ 1「資訊密度」那行的數字要同步改，但不因此算重度。

[硬指標]
    能回答"這個變更怎麼影響整支影片"——為什麼改 / 影響哪些場景 / 整體節奏怎麼變 / 原素材還能用嗎 / 核心資訊要不要跟著改。

[圍欄]
    - 不接受"全部重做"——這是 0-1 模式，應該歸檔舊 spec
    - 必須二次確認（先生成"預計改動總覽"讓使用者確認 OK 再動 spec 檔案）

[完成後銜接文案]
    ✓ "改動總覽我先列出來——[受影響 Scene 列表 + 整體節奏變化 + 素材增刪]。你確認 OK 我再動 spec 檔案。"

---

## 中度變更

[觸發條件]
    加新場景 / 刪場景 / 替換元件 / 大段重排 / 單鏡時長變動超過 0.5s / 換配樂、旁白聲音或素材來源 / 換字幕呈現方式。
    文案只改幾個字是輕度；但加一句旁白會讓那一鏡放不下、得延長或動到別的鏡時，照中度處理。

[硬指標]
    能回答"具體改成什麼樣 + 與前後鏡頭怎麼銜接"——改哪個 Scene / 改成什麼元件 / 文案 / 時長 / 轉場要不要跟著改。

[圍欄]
    - 不允許悄悄改其他 Scene（只改使用者指定的）；新需求一定會動到他沒指定的鏡頭時
      （例如拉長某一鏡但總長不變），列出 2-3 個從哪裡拿秒數的做法讓他選，等他選了才動檔案
    - 時長變了必須重新核對總時長與節奏檔位
    - 使用者卡住時給 2-3 個具體方案 + 優劣，不開放問

[完成後銜接文案]
    ✓ "Scene 03 換成 `broll-thinking.timeline-row`，時長從 2s 拉到 3s，前一鏡頭轉場改成淡入。總時長 +1s。這樣改我去動檔案。"

---

## 輕度變更

[觸發條件]
    調整旁白 / 屏顯文案 / 改 accent 色 / 改裝飾層 / 時長 ±0.5s 內 / 確認原本標 `[待使用者確認]` 的欄位（如輸出格式與畫質）/
    回填渲染階段量到的旁白語速（回填後有鏡頭念不完、要動到分鏡時改照中度處理；量到的比宣告快很多、鏡頭空出三四成時，
    給使用者選：照新語速補旁白、縮短鏡頭（總長會變）或保留當留白，見 `pacing-rules.md`〈實測比宣告快很多時〉）。

[硬指標]
    確認理解正確——改什麼 / 改成什麼。

[圍欄]
    - 不最佳化使用者已確認的文案（除非明確要求）
    - 不改 markdown 結構

[完成後銜接文案]
    ✓ "accent 色從 #FF6A00 改成 #FF8C42，其他不動。"

---

## [衝突檢測]

載入現有 video-spec.md，新需求如果與現有內容衝突，必須直接指出 + 給方案讓使用者選。

[常見衝突型別]
    - 節奏衝突（總時長超 / 不夠）
    - 元件衝突（與已選場景型別組合不符）
    - 素材衝突（依賴的素材原 spec 沒有）
    - 轉場衝突（觸發硬規則，如反白閃屏 ≤ 2 次、shader 轉場 60s 以下 ≤ 1 次）
    - 核心資訊衝突（新內容稀釋 takeaway）
    - 和使用者自己先前的決定衝突（他定過的語氣、反例、固定秒數、「絕對不要」清單）
    - 這次的幾個新需求彼此衝突（例如拉長一鏡、再加一句、總長又不變，三件事不能同時成立）

[停止追問的標準]
    - 能直接動手改 video-spec.md，不需要再猜或假設
    - 改完之後使用者不會說"不是這個意思"

---

## [更新文件]

[紀律]
    - 動檔案前先留退路：專案在版控裡就確認現況已提交；不在版控裡就照全域規則先備份 `video-spec.md`
      （連同會一起改的 `TOOL_EVALUATION.md`、`design.md`），回報時寫出備份位置
    - 在原 spec 上精確修改（不另存新檔案）
    - 刪掉或插入一鏡後，後面的 Scene 要重新編號（檢查程式要求兩位補零、連續），
      § 2 節拍、§ 5 素材用途、§ 7 音訊時間軸、§ 9 開放問題裡提到的 Scene 編號與秒數要一起改
    - 這一版用不到的素材從 § 5「已有素材」拿掉，留一行說明「手上有、這版沒用」
    - 改完旁白或換了語速，照 § 7「旁白語速」重算每一鏡：檢查程式對念不完的鏡頭給警告，超過鏡長 15% 以上直接擋。
      使用者自己寫的稿放不下時不要自己刪，給 2-3 個做法讓他選（刪哪幾個字、把後半句移到下一鏡、
      拉長這一鏡並說從哪裡拿秒數、在 0.85-1.15 倍內調語速）；擋下的那一條沒解決不能交付
    - 換了實拍或照片素材：「素材依賴」的入出點、原音、來源授權跟著改；新素材比例不同時照原比例放，
      要裁切先問使用者
    - 不改文件 markdown 結構（標題層級 / 列表風格）
    - 不刪除使用者的註釋 / 備註
    - 改了分鏡表 → 用 `references/spec-rules.md` 的欄位約束和 [交付前自檢清單] 重新核對
      （元件 ID 真實性 / 總時長誤差 / 反白閃屏額度 / 轉場欄位齊全）
    - 變更動到旁白、字幕、素材來源、生成或渲染路線 → 同步更新同資料夾的 `TOOL_EVALUATION.md`
      （沒有這份檔的舊專案，先照 SKILL.md [共享工具評估] 補上）
    - 專案根有自訂主題 `design.md` 而且是你在規格階段起草的 → 鏡頭秒數或節奏改了以後，
      看它的 motion 段（停留、轉場秒數）還合不合，不合就一起改並告訴使用者；使用者自己提供的主題檔不動，只提醒
    - 每次改完都重跑 SKILL.md [交付前檢查] 的 `scripts/check_video_spec.py`（不加 `--draft`），`RESULT ok` 才算改完

---

## [完成後告訴使用者]

    video-spec.md 已更新，檢查通過（檢查程式這一次印出 `RESULT ok` 才能這樣說）。
    - 改動總覽：[哪些 Scene / 總時長怎麼變 / 素材新增項]
    - 還沒算過圖：審完沒問題，跟我說「用 hyperframes 照 video-spec.md 做」
    - 已經算過圖而且這次的修改會影響畫面或聲音：跟我說「用 hyperframes 照 video-spec.md 重做」重新生成影片

    **看過成片才回來改規格時**：意見怎麼收（第幾秒、畫面哪裡、一句為什麼；一版的意見一次列完）、新版怎麼逐條回報、
    每一版記一列的 `REVISIONS.md`、使用者說好的做法寫成判斷句留給下一支，主版本都在
    `video-creation-automation/references/gotchas.md`〈修改回合〉與它底下的〈做得好的做法要記下來〉〈修改紀錄〉〈只重做改到的地方〉。
    本檔管的是規格怎麼跟著改；`REVISIONS.md` 放在 `video-spec.md` 同一個資料夾。
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_REFERENCES_WORKFLOW_ITERATION_MD_CCB1AF4BC9

# video-spec-builder/scripts/check_video_spec.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/scripts/check_video_spec.py")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/scripts/check_video_spec.py" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_SCRIPTS_CHECK_VIDEO_SPEC_PY_DFADF69960'
#!/usr/bin/env python3
"""Check a video-spec.md against the machine-checkable rules in references/spec-rules.md.

Exit codes: 0 = no errors, 1 = at least one error, 2 = cannot read the input.
Warnings never change the exit code. `--draft` turns the "whole required cell is
still a pending mark" errors into warnings; every other rule stays the same.

It also counts each Scene's narration in spoken units and compares it with the
Scene's length at the rate declared in § 7「旁白語速」(pacing-rules.md〈旁白語速〉),
and checks the shared rules of the photo and footage components (media.*).
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
CATALOG = SKILL_DIR / "references" / "components-catalog.md"
TEMPLATE = SKILL_DIR / "templates" / "video-spec-template.md"
TOOL_VALIDATOR = (
    SKILL_DIR.parent / "video-tool-evaluation" / "scripts" / "validate_tool_evaluation.py"
)

FIRST_LINE = "請你按照以下 script"
SCENE_FIELDS = [
    "型別", "元件", "旁白文案", "屏顯文案", "期待內容", "期待效果",
    "畫面描述", "動效要點", "音效描述", "轉場進入", "轉場離開", "素材依賴",
]
BASIC_FIELDS = [
    "標題", "目的", "受眾", "觀眾熟悉度", "平臺與時長", "畫面規格", "輸出",
    "核心資訊", "資訊密度", "語氣基調",
]
PENDING = ("[待補充]", "[待使用者確認]", "[待補充素材]")
PENDING_ANY = re.compile(r"\[待[^\[\]\n]{1,12}\]")
DASH_ONLY = re.compile(r"^[\s\-–—－‐―_~～*`?？…⋯.。/／!！]*$")
DASHES = re.compile(r"^[\s\-–—－‐―_~～*`]*$")  # 屏顯文案 may really be a lone「？」or「！」
# Unbracketed or differently bracketed ways of writing "not filled in yet".
PENDING_WORDS = {
    "tbd", "tba", "todo", "待定", "未定", "待補", "待補充", "待補充素材", "待確認", "待使用者確認",
    "待決定", "待填", "未填", "稍後補", "之後補", "之後再補",
}
# Platform families, matched on the NFKC-folded, lower-cased "平臺與時長" value.
_NOT_AZ = r"(?![a-z])"
_NOT_AZ_BEFORE = r"(?<![a-z])"
VERTICAL = re.compile(
    r"shorts" + _NOT_AZ + r"|(?:youtube|" + _NOT_AZ_BEFORE + r"yt)\s*short" + _NOT_AZ
    + r"|抖音|douyin|tik\s*tok|小紅書|xiaohongshu|rednote|影片號|視頻號|視訊號|快手|kuaishou"
    + r"|reels?" + _NOT_AZ + r"|限動|限時動態|" + _NOT_AZ_BEFORE + r"(?:ig|instagram|fb|facebook)\s*stor(?:y|ies)" + _NOT_AZ
    + r"|短影音|短影片|短視頻|直式短片|豎屏短片")
HORIZONTAL = re.compile(r"b\s*站|bilibili|嗶哩嗶哩|釋出會|發表會|發布會|大屏|大螢幕")
YOUTUBE = re.compile(r"youtube|" + _NOT_AZ_BEFORE + r"yt" + _NOT_AZ)
# "usually 16:9" venues: a different ratio is a warning, not an error.
USUALLY_WIDE = re.compile(r"官網|網站|落地頁|landing|demo|內部|內訓|簡報")
# Named, but the family depends on the post type (Reels/限動 vs feed), so the ratio is not checked.
AMBIGUOUS_PLATFORM = re.compile(_NOT_AZ_BEFORE + r"(?:ig|instagram|fb|facebook|threads|line)" + _NOT_AZ + r"|臉書|粉專")
# "YouTube Shorts" is one vertical platform, not YouTube (horizontal) plus Shorts.
YT_VERTICAL = re.compile(r"(?:youtube|" + _NOT_AZ_BEFORE + r"yt)\s*(?:shorts?" + _NOT_AZ + r"|短影音|短影片|短視頻)")
PLATFORM_NEGATOR = re.compile(r"(?:不是|並非|並不是|不上|不發|不投|不做|不含|不包括|沒有|非)\s*$")
INTENTIONAL = re.compile(r"刻意|特意|故意|有意為之|intentional", re.I)
# "不是刻意", "並非刻意", "unintentional" say the opposite.
INTENT_NEGATOR = re.compile(r"(?:不是|並非|並不是|不算|沒有|沒|非|未|無|不|un|not\s)\s*$", re.I)
RATIO_NEGATOR = re.compile(r"(?:不做|不出|不要|不用|不含|不是|不提供|沒有|非|無)\s*$")
FILE_EXT = {
    "wav", "mp3", "mp4", "mov", "webm", "json", "md", "png", "jpg", "jpeg", "svg",
    "css", "txt", "srt", "glb", "gltf", "html", "csv", "m4a", "aac", "gif", "webp",
    "mkv", "avi", "ogg", "flac", "aiff", "heic", "tiff", "bmp", "pdf", "ai", "psd",
    "ttf", "otf", "woff", "fbx", "obj", "usdz", "xlsx", "docx", "pptx", "vtt", "ass",
    "lottie", "zip", "yaml", "yml",
}
DOT = "[·‧・•∙]"
SCENE_HEAD = re.compile(
    r"^###\s+Scene\s+(\S+?)\s*" + DOT + r"\s*(.+?)\s*(?:[–—\-−~～－]|至|到|→)\s*(.+?)\s*" + DOT + r"\s*(.*)$")
SCENE_LIKE = re.compile(r"^\s{0,3}#{1,6}\s*scene(?![a-z])", re.I)
TIME = re.compile(r"^(\d+(?:\.\d+)?)\s*(?:s|秒)?$", re.I)
URL = re.compile(r"https?://\S+", re.I)
# "/" may separate two IDs, so it does not hide the token after it (paths end in a FILE_EXT anyway).
ID_TOKEN = re.compile(r"(?<![A-Za-z0-9_.-])([a-z][a-z0-9-]*)\.([a-z][a-z0-9-]*|\*)(?![A-Za-z0-9_-])")
MOTION_PARAM = re.compile(
    r"\d+(?:\.\d+)?\s*(?:ms\b|毫秒)|cubic-bezier|\bpower[1-4]\.(?:inOut|in|out)\b|"
    r"\b(?:expo|sine|back|elastic|circ|bounce)\.(?:inOut|in|out)\b|\bease[\s-]?(?:in|out)|\bease\s*[:=]",
    re.I,
)
FLASH = re.compile(r"反白閃[屏爍]?|inversion[\s-]*flash", re.I)
# A negator counts only when nothing but filler words sits between it and the keyword:
# "不用任何反白閃屏" is negated, "非常快的反白閃屏" and "不用硬切改反白閃屏" are not.
NEGATED = re.compile(
    r"(?:(?:不用|不要|不使用|不需要|不加|不做|不接|不再|沒有|避免|禁用|取消|別用|拿掉|移除|無|非)"
    r"(?:再|任何|額外|多餘的?|使用|用|加|做|接|有|第\s*[0-9一二三四五六七八九十]+\s*次|\s)*"
    r"|(?:不是|而非|而不是)\s*)$")
NEGATED_AFTER = re.compile(
    r"^\s*[:：(（]?\s*(?:無|不用|不使用|不要|不加|否)\s*(?=$|[\s)）。，,;；])")
AROLL = re.compile(r"^\W*(?:a[\s\-_]*roll|主線講解)", re.I)
NO_NARRATION = {"", "無", "无", "無旁白", "沒有", "沒有旁白", "none", "na"}
# "無，純音樂", "無 — 只有環境音", "無 [待使用者確認]": a none-word followed by punctuation or a note.
# "無人機…" or "沒有人…" are real sentences: the none-word must not run straight into more text.
NONE_LEAD = re.compile(r"^[\W_]*(?:無旁白|沒有旁白|無|无|沒有)(?=$|[\W_])")
ELLIPSIS = re.compile(r"…|⋯|\.{3,}|。{3,}")
_TTS = r"(?:TTS|AI\s*(?:配音|旁白|語音)|文字轉語音|語音合成|合成語音|voice-reply)"
TTS_WORD = re.compile(_TTS, re.I)
TTS_NEGATED = re.compile(
    r"(?:不用|不使用|不需要|不採用|不走|不是|並非|而非|沒有|無|非)\s*(?:任何\s*)?(?:用\s*)?" + _TTS, re.I)
_NUM = r"(\d+(?:\.\d+)?)"
_SEC = r"(?:秒|s(?:ec(?:ond)?s?)?(?![a-z]))"
_MIN = r"(?:分鐘|分|min(?:ute)?s?(?![a-z])|m(?=\s*\d))"
DURATION = re.compile(
    _NUM + r"\s*" + _MIN + r"\s*(半)?鐘?\s*(?:" + _NUM + r"\s*" + _SEC + r")?|" + _NUM + r"\s*" + _SEC, re.I)
DURATION_RANGE = re.compile(
    _NUM + r"\s*(?:" + _SEC + "|" + _MIN + r")?\s*(?:[-–—~]|至|到)\s*" + _NUM + r"\s*(?:" + _SEC + "|" + _MIN + ")",
    re.I)
CLOCK = re.compile(r"(?<![\d:.])(\d{1,3}):([0-5]\d)(?![\d:.])")
RATIO = re.compile(
    r"(?<![\d:.])(9\s*:\s*16|16\s*:\s*9|1\s*:\s*1|4\s*:\s*5|5\s*:\s*4|4\s*:\s*3|3\s*:\s*4|21\s*:\s*9)(?![\d:.])")
SOCIAL = re.compile(
    r"linkedin|twitter|(?:^|[/、,+&·]\s*)x(?=\s*(?:$|[/、,+&·(]|平臺|平台|貼文|推文))")
EPS = 1e-6
# Headings of hyperframes/visual-styles.md; the renderer does not apply a preset from its name alone.
PRESET_STYLES = (
    "Swiss Pulse", "Velvet Standard", "Deconstructed", "Maximalist Type",
    "Data Drift", "Soft Signal", "Folk Frequency", "Shadow Cut",
)
THEME_FIELDS = ("視覺主題", "主題", "視覺風格", "theme")
THEME_SOURCE_CUT = re.compile(r"token\s*來源|來源\s*[:：]|visual-styles", re.I)
CUSTOM_THEME = re.compile(r"^[\W_]*(?:design\.md|frame\.md|自定義|自訂|自定|客製|custom)", re.I)
_GENDER_M = r"(?:男聲?|男性|male)"
_GENDER_F = r"(?:女聲?|女性|female)"
_GENDER_OR = r"\s*(?:或者?|/|、|還是|or|\|)\s*"
_UNDECIDED = (r"(?:待[^，,。；;\n\]）)]{0,10}?(?:確認|決定|定|選)|未定|再決定|再定|(?:還沒|尚未)(?:決定|確定|定|選)|未決|tbd"
              r"|都可以?|皆可|均可|都行|不拘|不限|隨意|\[待)")
GENDER_UNDECIDED = re.compile(
    r"(?:" + _GENDER_M + _GENDER_OR + _GENDER_F + "|" + _GENDER_F + _GENDER_OR + _GENDER_M + r")[^。\n]{0,12}?" + _UNDECIDED
    + r"|(?:男女聲|聲音性別|性別|聲線)\s*[:：]?\s*" + _UNDECIDED
    # one gender named, but marked as not settled: "女聲待定", "男聲（待使用者確認）"
    + r"|(?:[男女]聲|(?<![a-z])(?:fe)?male(?![a-z]))\s*(?:旁白|配音|聲音)?\s*[（(]?\s*" + _UNDECIDED
    + r"|--voice-gender\s+(?:female\s*\|\s*male|male\s*\|\s*female|<[^>\n]*>|…|\.\.\.|\[待)", re.I)
# "女性觀眾" or "男性保養" describe the audience, not the voice.
GENDER_DECIDED = re.compile(
    r"[男女]聲|[男女][性生](?:的)?\s*(?:聲|嗓|配音|旁白|口白)|(?<![a-z|-])(?:fe)?male(?![a-z|])", re.I)
COMPONENT_SPLIT = re.compile(r"[+＋/、,，;；&＆|]")
COMPONENT_JOINER = re.compile(r"^(?:再加上?|加上|疊加|搭配|配上?|和|與|及|跟)\s*")
PATH_TOKEN = re.compile(r"[^\s+＋、,，;；&＆|()（）]*\.(?:%s)(?![A-Za-z0-9])" % "|".join(sorted(FILE_EXT)), re.I)
PAREN_NOTE = re.compile(r"[（(][^（()）]*[)）]")
GAP_TOLERANCE = 0.1
# Numbers that already exist in the rule files; the checker does not invent them.
MIN_SCENE_SECONDS = 0.8    # pacing-rules.md [三檔節奏]: the shortest shot of any tier
LAST_LINE_SECONDS = 2.0    # hyperframes `check` (line_unread): the film's last line stays 2 s

# --- narration timing: pacing-rules.md〈旁白語速〉 ---
RATE_FIELD = "旁白語速"
# Tier defaults = the lower edge of each measured range (used before the chosen voice is measured).
TIER_DEFAULTS = {"hook 型": 5.5, "教程型": 5.0, "紀錄型": 4.5}
# TTS narration whose voice is not measured yet (pacing-rules.md〈合成聲音預設〉): the tiers describe finished
# videos, which a voice nobody has measured may not reach; 3.5 is the conservative figure for that case.
SYNTH_DEFAULT = 3.5
SYNTH_DEFAULT_WORD = "合成聲音預設"
RATE_PLAUSIBLE = (3.0, 8.0)   # outside this a 字/秒 figure is more likely a unit slip than a voice
RATE_TOLERANCE = 0.15         # voice-reply〈Speaking rate〉: narration stays within 0.85–1.15×
# A number starts only where no digit or point precedes it: ".5" is 0.5, and a long digit run is
# tried once, not from every position (that made the search quadratic).
_RNUM = r"(?<![\d.])(\d+(?:\.\d+)?|\.\d+)"
_RNUM_BARE = r"(?<![\d.])(?:\d+(?:\.\d+)?|\.\d+)"
_RATE_UNIT = r"(?:個\s*)?字\s*(?:/\s*每?|每)\s*(?:秒鐘?|sec(?![a-z])|s(?![a-z]))"
RATE_VALUE = re.compile(_RNUM + r"\s*" + _RATE_UNIT + r"|每秒鐘?\s*" + _RNUM + r"\s*(?:個\s*)?字", re.I)
_RANGE_SEP = r"\s*(?:[-–—~]|至|到)\s*"
RATE_RANGE = re.compile(
    _RNUM_BARE + r"\s*(?:(?:個\s*)?字\s*(?:(?:/\s*每?|每)\s*(?:秒鐘?|sec(?![a-z])|s(?![a-z])))?)?" + _RANGE_SEP
    + _RNUM_BARE + r"\s*" + _RATE_UNIT
    + r"|每秒鐘?\s*" + _RNUM_BARE + r"\s*(?:個\s*)?字?" + _RANGE_SEP + r"(?:每秒鐘?\s*)?" + _RNUM_BARE + r"\s*(?:個\s*)?字",
    re.I)
# Bracketed notes are not the declared figure: "（實測 6 字/秒，打 9 折）5.4 字/秒" declares 5.4.
RATE_NOTE = re.compile(r"[(（][^()（）]*[)）]|\[[^\[\]]*\]|【[^【】]*】")
RATE_MAX_CHARS = 2000  # a 旁白語速 cell longer than this is not a rate line; read only its start
# "Measured" only in its positive, stated form: 實測 starting a source segment and followed by its
# description or the segment's end, e.g.「實測：女聲念 Scene 03 旁白 31 字 8.0 秒」「（來源：實測）」.
# 「還沒有實測」「待渲染階段實測」「渲染時再實測」「實測前先用」do not start a segment or run on.
RATE_MEASURED = re.compile(r"(?:^|[(（,，;；、]|來源\s*[:：])\s*實測(?:值|結果)?\s*(?=$|[:：(（)）,，;；])")
RATE_MEASURED_HOW = re.compile(r"實測(?:值|結果)?\s*[:：]\s*[^)）]*\d")
# CJK ideographs (basic, extension A, compatibility, extensions B and later), 〇, kana (without the
# middle dot ・ and the length mark ー) and Hangul syllables.
SPOKEN_CJK = re.compile(
    "[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\u3007\u3041-\u3096\u30a1-\u30fa\uac00-\ud7a3"
    "\U00020000-\U0003134f]")
# Delivery notes: (), （）, [], 【】, 〔〕, {}, 〖〗, 〘〙. Book titles《》and quotes「」are spoken.
SPOKEN_NOTE = re.compile(r"[(（][^()（）]*[)）]|\[[^\[\]]*\]|【[^【】]*】|〔[^〔〕]*〕|\{[^{}]*\}|〖[^〖〗]*〗|〘[^〘〙]*〙")
LATIN_WORD = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)*")
# camelCase and mixed acronyms split where the case changes: ChatGPT = Chat + GPT, iOS = i + OS.
LATIN_PART = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+")
VOWEL_GROUP = re.compile(r"[aeiouy]+")

# --- photo and footage components: components-catalog.md〈實拍與照片〉 ---
MEDIA_NS = "media."
# Components that play a video source and so need its in/out points.
MEDIA_TIMED = {
    "media.footage-clip", "media.footage-callout", "media.freeze-frame", "media.pip",
    "media.speaker-cutout", "media.screen-recording", "media.archival-footage",
}
MEDIA_CREDITED = "media.archival-footage"
# Photos have no in/out points; archival-footage paired only with a photo component is a still.
MEDIA_PHOTO = {"media.photo-still", "media.photo-sequence", "media.photo-grid"}
TRIM_WORDS = re.compile(r"入點|出點|入出點|原片\s*[\d:]|整段|全段|定格|(?<![a-z])in\s*[-/–]\s*out(?![a-z])|(?<![a-z])trim", re.I)
# A bare time range of the clip also gives its in and out: 00:12–00:22, 12.0s–22.0s.
_CLOCK_T = r"\d{1,2}:\d{2}(?:\.\d+)?"
TRIM_RANGE = re.compile(
    r"(?<![\d:.])" + _CLOCK_T + r"\s*(?:[-–—~]|至|到)\s*" + _CLOCK_T
    + r"|(?<![\d.])\d+(?:\.\d+)?\s*(?:s|秒)?\s*(?:[-–—~]|至|到)\s*\d+(?:\.\d+)?\s*(?:s|秒)(?![a-z])", re.I)
# ...unless the range belongs to a sound file or the narration written just before it.
TRIM_AUDIO_BEFORE = re.compile(r"\.(?:wav|mp3|m4a|aac|flac|ogg|aiff)\b[^·•、，,;；]*$|(?:旁白|配樂|BGM|音樂|音效)[^·•、，,;；]*$", re.I)
# An explicit credit, not any word that happens to appear in a label or a description:
# 出處, 來源：/來源 + a name or address/來源頁, 版權, 授權：, ©, credit, courtesy, 畫面提供 or 提供：,
# and the on-screen form「畫面：NASA」(a Latin name right after the colon).
CREDIT_WORDS = re.compile(
    r"出處|來源(?:\s*[:：]|頁|\s+(?=[A-Za-z0-9]))|版權|授權\s*[:：]|©|\(c\)|(?<![a-z])(?:credits?|courtesy)(?![a-z])"
    r"|(?:畫面|影像|影片|照片|素材)\s*提供|提供\s*[:：]|(?:畫面|影像|影片|照片)\s*[:：]\s*[「『\"']?[A-Za-z]",
    re.I)
_CROP_TERMS = r"裁切|裁成|裁掉|裁到|剪裁|重新取景|重新構圖|改比例|拉伸|變形|(?<![a-z])(?:crop|reframe)"
CROP_WORDS = re.compile(_CROP_TERMS, re.I)
# A negator just before the term, possibly through other crop terms:「不拉伸變形」「不裁切、不變形」.
CROP_NEGATOR = re.compile(
    r"(?:不|不要|不會|不得|不必|不用|不需要|沒有?(?:要求|說要)?|避免|禁止|別|無需|無須|無|未)"
    r"\s*(?:任何|再|去|被|做|加|會|要)?\s*(?:任何|再|去|被|做|加)?\s*"
    r"(?:(?:" + _CROP_TERMS + r")\s*(?:[、,，/]|或|和|與|及|也|也不)?\s*)*$", re.I)
# ...or a "none" right after it:「裁切：無」「裁切（不需要）」.
CROP_NEGATED_AFTER = re.compile(r"^\s*[:：(（]?\s*(?:無|不|沒有|否|免)")
# Who asked for the crop: 使用者／本人／客戶／委託人／業主, a Latin name (「Alex 要求」), a name with a title
# (「王老師的要求」), or「依／照／按／應 + 名字 +（的）要求／指示／指定／同意」(「依 Alex 要求」「照王老師的指示」).
# A standing consent (常設) counts only when whose it is comes before 常設:「依使用者常設同意」「（使用者常設同意）」
#「依 Alex 常設同意」「依使用者 2026 年 12 月的常設同意」.「依先前的常設同意」「依該常設同意」「依常設之同意」name no one.
# Words between whose and the consent may date it, but may not exclude or withdraw it:
#「依使用者以外的常設同意」「依使用者撤回的常設同意」do not count.
_ASK = r"(?:明確)?(?:要求|同意|指定|指示|要的|說要|點頭)"
_WHO = (r"(?:使用者|本人|客戶|委託人|業主|(?<![A-Za-z])[A-Z][A-Za-z]{1,20}"
        r"|[㐀-鿿]{1,3}(?:老師|先生|小姐|女士|教授|醫師|主任|經理|老闆))")
_VOIDING = r"以外|之外|除外|撤回|撤銷|收回|取消|作廢|失效|過期|不再|不"
_GAP_CHAR = r"(?:(?!常設|" + _VOIDING + r")[^，,。；;：:\n])"
_STANDING = r"(?:" + _GAP_CHAR + r"{0,16}?\s*(?:的|之)?\s*常設\s*(?:的|之)?\s*|的\s*)"
CROP_APPROVED = re.compile(
    _WHO + r"\s*" + _STANDING + "?" + _ASK + r"|已同意|已取得同意"
    + r"|(?:依|照|按|應)(?!片)\s*(?:(?!常設|" + _VOIDING + r")[^\s，,。；;：:]){1,12}?\s*(?:的)?\s*"
    r"(?:要求|指示|指定|同意)")
# 「非使用者要求」「不是使用者要求的」do not approve a crop.
APPROVAL_NEGATOR = re.compile(r"(?:非|不是|並非|而非|未經|沒有經過|沒經過|沒有|沒)\s*$")
# The approval has to sit in the same clause as the crop:「使用者要求裁成 9:16」「裁成 9:16（使用者要求）」,
# not「使用者要求保留原比例，另外拉伸成 9:16」. A break inside brackets（本人口播素材，裁切推近與移位）
# does not end the clause; a line break always does.
CLAUSE_BREAK = re.compile(r"[，,。；;！!？?\n]")
BRACKET_OPEN, BRACKET_CLOSE = "（(「『【[", "）)」』】]"
THEME_FILES = ("frame.md", "design.md", "DESIGN.md")
_EXT = "|".join(sorted(FILE_EXT))
# A path in backticks may hold spaces; outside backticks it is one unbroken token.
ASSET_PATH = re.compile(
    r"`([^`\n]+\.(?:%s))`|(?<![\w/.~-])((?:~/|\.{1,2}/|/)?(?:[\w.-]+/)*[\w.-]+\.(?:%s))(?![A-Za-z0-9])"
    % (_EXT, _EXT), re.I)
# "見本 spec § 6", "inline": the material is text inside the spec, not a file.
IN_SPEC_REF = re.compile(r"inline|§|本\s*spec|video-spec\.md|見[^，。\n]{0,12}(?:scene|分鏡|欄位)", re.I)
NONE_ITEM = re.compile(r"^[\W_]*(?:無|沒有|none\b|n/?a\b)", re.I)
HAVE_WORD = re.compile(r"(?<!沒有)(?<![無非])已有")


def nfkc(text: str) -> str:
    """Fold full-width digits, letters and punctuation so `９：１６` reads as `9:16`."""
    return unicodedata.normalize("NFKC", text)


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def load_catalog_ids(path: Path = CATALOG) -> set[str]:
    text = path.read_text(encoding="utf-8")
    return set(re.findall(r"(?m)^\[([a-z0-9-]+\.[a-z0-9-]+)\]", text))


def load_basic_fields(path: Path = TEMPLATE) -> list[str]:
    """§ 1 field names as the template lists them; the built-in list is the fallback."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return list(BASIC_FIELDS)
    m = re.search(r"(?ms)^## 1\.[^\n]*\n(.*?)^## 2\.", text)
    names = re.findall(r"(?m)^-\s*([^：:\[\n]+?)\s*[：:]", m.group(1)) if m else []
    return names or list(BASIC_FIELDS)


def is_blank(value: str | None, pattern: re.Pattern = DASH_ONLY) -> bool:
    """Empty, or nothing but dashes or punctuation: `-` and `？` are not answers."""
    return value is not None and bool(pattern.match(value))


def only_pending(value: str | None) -> bool:
    """The whole cell is a pending mark such as `[待補充]`, with no content beside it."""
    if not value:
        return False
    bare = re.sub(r"[\W_]+", "", nfkc(PENDING_ANY.sub("", value))).lower()
    if PENDING_ANY.search(value):
        return not bare
    return bare in PENDING_WORDS


def norm_name(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", nfkc(text).lower())


def presets_in(text: str) -> list[str]:
    """Preset styles named in the text; spacing, hyphens, case and markdown marks do not matter."""
    flat = norm_name(text)
    hits = [(flat.find(norm_name(p)), p) for p in PRESET_STYLES if norm_name(p) in flat]
    return [p for _, p in sorted(hits)]


def bullet_blocks(lines: list[str]) -> list[str]:
    """Top-level bullets with their continuation lines; other lines stand alone."""
    blocks: list[str] = []
    for ln in lines:
        if not ln.strip() or ln.startswith("#"):
            blocks.append("")
        elif re.match(r"^[-*]\s", ln) or not blocks or not blocks[-1]:
            blocks.append(ln)
        else:
            blocks[-1] += "\n" + ln
    return [b for b in blocks if b]


def load_template_placeholders(path: Path = TEMPLATE) -> set[str]:
    text = path.read_text(encoding="utf-8")
    block = re.search(r"```\n(.*?)```", text, re.S)
    body = block.group(1) if block else text
    return {m for m in re.findall(r"\[[^\[\]\n]{2,}\]", body) if m not in PENDING}


def split_sections(lines: list[str]) -> dict[int, tuple[int, int]]:
    """Return {section number: (first line index, end index)} for `## N.` headings."""
    heads = [(i, int(m.group(1))) for i, ln in enumerate(lines)
             if (m := re.match(r"^##\s+(\d+)\.\s", ln))]
    out: dict[int, tuple[int, int]] = {}
    for k, (i, n) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        out.setdefault(n, (i, end))
    return out


def _indent(line: str) -> int:
    line = line.expandtabs(4)
    return len(line) - len(line.lstrip())


BULLET = r"(?:-\s*|[*+]\s+)"


def field_values(lines: list[str], name: str) -> list[str]:
    """Every `- name：…` row; 平臺／平台 are the same word, and Latin names ignore case."""
    alt = re.escape(name).replace("平臺", "平[臺台]").replace("平台", "平[臺台]")
    pat = re.compile(r"^\s*" + BULLET + r"\*{0,2}" + alt + r"\*{0,2}\s*[：:]\s*\*{0,2}\s*(.*)$", re.I)
    found = []
    for i, ln in enumerate(lines):
        m = pat.match(ln)
        if m:
            parts = [m.group(1).strip()]
            base = _indent(ln)
            rest = lines[i + 1:]
            for k, nxt in enumerate(rest):
                if nxt.startswith("#"):
                    break
                if not nxt.strip():
                    # A blank line ends the field unless the next text is indented under it
                    # (a second paragraph of the same cell, as in a Markdown list item).
                    after = next((x for x in rest[k + 1:] if x.strip()), "")
                    if not after or after.startswith("#") or _indent(after) <= base:
                        break
                    continue
                # A sibling bullet ends the field; deeper bullets are its own sub-items.
                if re.match(r"^\s*" + BULLET + r"\S+?\s*[：:]", nxt) and _indent(nxt) <= base:
                    break
                parts.append(nxt.strip())
            found.append(" ".join(p for p in parts if p))
    return found


def field_value(lines: list[str], name: str) -> str | None:
    """The first row of that name; `conflicting_rows` reports the rest."""
    return next(iter(field_values(lines, name)), None)


def conflicting_rows(lines: list[str], names) -> bool:
    """The same field written more than once with different values."""
    values = {re.sub(r"\s+", "", nfkc(v)) for n in names for v in field_values(lines, n)}
    return len(values) > 1


def text_units(value: str) -> int:
    """Chinese characters count 1 each; a Latin word or a run of digits counts 1."""
    return len(re.findall(r"[㐀-鿿]", value)) + len(re.findall(r"[A-Za-z0-9]+", value))


# --- spacing core: the same text in spacing_check.py, check_video_spec.py and assemble_flow.py ---
CJK = "\u3005\u3007\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U0002fa1f\U00030000-\U0003134f"
LATIN = "A-Za-z0-9\u00c0-\u00d6\u00d8-\u00f6\u00f8-\u024f\u00b2\u00b3\u00b9\u2070-\u209c"
MASK, EDGE = "\ue001", "\ue002"       # where something exempt was; the first and last character of a URL, path, flag or colour
HAS_CJK = re.compile(f"[{CJK}]")
MISSING = re.compile(f"(?=[{CJK}][{LATIN}{EDGE}]|[{LATIN}{EDGE}][{CJK}])")
SEG = f"A-Za-z0-9_.@{CJK}-"            # what a folder or file name is made of here (Chinese included)
SPANS = re.compile(
    r"(?P<hide>`[^`\n]*`"                                                       # inline code
    rf"|\$[^$\n{CJK}]+\$"                                                       # $math$: no Chinese inside
    r"|\\\([^\n]{1,200}?\\\)"                                                   # \(math\)
    r"|\{\{[^{}\n]*\}\}"                                                        # {{placeholder}}
    r"|\[\[[^\[\]\n]+\]\]"                                                      # [[wiki link]]
    r"|(?<=\])\((?=[^()\n]*[/.#])[^()\n]*\))"                                   # the target of [a link](...): one with a / . or # in it
    rf"|(?P<loose>(?:https?://|www\.)[!#-&(-;=?-~{CJK}]+"                       # URL
    rf"|(?:~|\.{{1,2}})(?:/[{SEG}]+)+/?"                                        # path: ~/a ./a ../a
    rf"|(?<![A-Za-z0-9_.~/-])(?:/[{SEG}]+){{2,}}/?)"                            # path: /a/b
    rf"|(?P<rel>(?<![A-Za-z0-9_.~/@-])[A-Za-z0-9_@-][A-Za-z0-9_.@-]*(?:/[{SEG}]+)+/?)"   # a/b: a path when it ends in .ext or /
    r"|(?P<unit>(?<![A-Za-z0-9_-])(?:--[A-Za-z][A-Za-z0-9_-]*|-(?:[A-Za-z][0-9]*|[a-z]{2,3})(?![A-Za-z0-9_-]))"   # command flag (-v -O2 -rf --strict)
    rf"|#(?:[0-9A-Fa-f]{{8}}|[0-9A-Fa-f]{{6}})(?![0-9A-Za-z])|#[0-9A-Fa-f]{{3,4}}(?![0-9A-Za-z{CJK}]))"   # colour code
    r"|(?P<tag>(?<![\w&])#\w+)")                                                # #hashtag: to the next space or mark. An @handle is a word like any other
GOES_ON = "的了是在和與或及裡嗎呢吧啊就也都這那"
EXT_END = re.compile(rf"\.(?=[0-9]{{0,4}}[A-Za-z])[A-Za-z0-9]{{1,5}}(?=$|[{CJK}])")
FILE_END = re.compile(r"(?:/|\.(?=[0-9]{0,4}[A-Za-z])[A-Za-z0-9]{1,5})$")


def _name_end(s: str) -> int:
    """Where a URL or path that was matched with Chinese allowed really ends. Chinese belongs to it as the name of a
    folder or a file (/課程/第3章, 第3章.md); behind an English name it is the sentence going on (~/Desktop看,
    example.com的, a.txt看), and so is what follows a file ending (docs/第3章.md的說明)."""
    start = max(s.rfind(c) for c in "/?=&#") + 1
    last = s[start:]
    if not HAS_CJK.search(last):
        return len(s)
    ends = [m.end() for m in EXT_END.finditer(last)]
    if ends:
        return start + ends[-1]
    if HAS_CJK.match(last):                       # a name in Chinese (/課程), unless it begins like the sentence going on (/a/的設定)
        return start if last[0] in GOES_ON and not re.search("[A-Za-z0-9]", last) else len(s)
    return start + HAS_CJK.search(last).start()


def _masked(text: str) -> str:
    """`text` with what is exempt masked, the same length: every regular expression here runs in linear time."""
    def put(m):
        s, kind = m.group(0), m.lastgroup
        if kind in ("hide", "tag"):
            return MASK * len(s)
        rest = ""
        if kind in ("loose", "rel"):
            end = _name_end(s)
            if kind == "rel" and not FILE_END.search(s[max(0, end - 7):end]):
                return s                          # AI/ML工具, 2026/12/31截止: words with a slash, not a path
            s, rest = s[:end], s[end:]
        return (EDGE + MASK * (len(s) - 2) + EDGE if len(s) > 1 else EDGE) + rest
    return SPANS.sub(put, text)


def find(text: str, check: str | None = None) -> list[tuple[int, int]]:
    """Every (start, end) in `text` where Chinese touches a letter or a digit: the two characters that need a space
    between. `check`: the same words with more of them masked already (same length)."""
    check = text if check is None else check
    if not HAS_CJK.search(check):
        return []
    return [(m.start(), m.start() + 2) for m in MISSING.finditer(_masked(check))]


def fix(text: str) -> str:
    """`text` with the missing spaces put in. For strings a skill wrote itself; never for the person's own words."""
    out, last = [], 0
    for start, _ in find(text):
        out.append(text[last:start + 1] + " ")
        last = start + 1
    return "".join(out) + text[last:]
# --- end of spacing core ---


SHOWN_QUOTE = re.compile(r"[\"“]([^\"“”\n]+)[\"”]|「([^「」\n]+)」")
SPACING_ALLOW_FILE = "spacing-allow.txt"       # beside the spec: one `<words as they stand> = <why>` a line
SPACED_FIELDS = ("旁白文案", "屏顯文案")


NO_REASON = frozenset("ok okay todo tbd tba na none null nil fixme wip test temp why reason because yes same ditto "
                      "同上 如上 同前 略 無 沒有 待補 待定 待填 理由 原因 不知道 測試 隨便".split())


def spacing_reason(why: str) -> bool:
    """A reason says why: at least 4 letters or characters (punctuation, digits and spaces are none), 3 of them
    different, and not a word that only holds the place (ok, TODO, n/a, 同上). spacing_check.py's rule."""
    letters = [c for c in str(why) if c.isalpha()]
    words = re.findall(r"[^\W\d_]+", str(why).lower())        # 「TODO 待補」: nothing but words that hold the place
    return len(letters) >= 4 and len(set(letters)) >= 3 and "".join(letters).lower() not in NO_REASON \
        and not all(w in NO_REASON for w in words)


def spacing_allowances(lines) -> tuple[list[tuple[str, str]], list[str]]:
    """([(words, why)], [what was wrong]) of `<words> = <why>` lines; the last = divides, # starts a comment."""
    good, bad = [], []
    for raw in lines:
        line = str(raw).strip()
        if not line or line.startswith("#"):
            continue
        key, mark, why = line.rpartition("=")
        if not mark or not key.strip():
            bad.append(f"「{line}」不是「原文=理由」的寫法，不算放行")
        elif not spacing_reason(why):
            bad.append(f"「{key.strip()}」的放行" + ("理由太短或只是佔位的字（ok、TODO、同上這類不算，至少 4 個字）" if any(c.isalpha() for c in why)
                                                   else "沒有寫理由") + "，不算放行")
        else:
            good.append((key.strip(), why.strip()))
    return good, bad


def tight_places(part: str, allow=()) -> list[tuple[int, int]]:
    """The places of find() that no allowance covers: an allowance covers the places inside its own words."""
    spans = []
    for key, _why in allow:
        at = part.find(key) if key else -1
        while at >= 0:
            spans.append((at, at + len(key)))
            at = part.find(key, at + 1)
    return [(s, e) for s, e in find(part) if not any(a <= s and e <= b for a, b in spans)]


def spaced(part: str, allow=()) -> str:
    """`part` with one half-width space at every place tight_places() names."""
    out, last = [], 0
    for start, _ in tight_places(part, allow):
        out.append(part[last:start + 1] + " ")
        last = start + 1
    return "".join(out) + part[last:]


def unspaced(value: str | None, quoted_only: bool = False, allow=()) -> list[str]:
    """Where Chinese touches a Latin letter or a digit with no half-width space between (either order), as short
    snippets, each place shown (「打開Claude Code的設定」 names both). The rule is spacing_check.py's, word for word
    (the block above is a copy of its core): inline code, $math$, {{placeholders}} and #hashtags are left alone, a URL,
    a path, a flag and a colour code only on their inside. `quoted_only`: a cell that mixes directions with the words
    shown on screen (屏顯文案) is read inside its quotation marks when it has any. `allow`: [(words, why)] let through."""
    value = value or ""
    parts = [a or b for a, b in SHOWN_QUOTE.findall(value)] if quoted_only and SHOWN_QUOTE.search(value) else [value]
    out = []
    for part in parts:
        places = tight_places(part, allow)
        if places and len(part) <= 40:
            out.append(part.strip())
            continue
        last = -99
        for s, _ in places:
            if s - last > 2:
                out.append(part[max(0, s - 6):s + 8].strip())
            last = s
    return out


def field_rows(lines: list[str], i: int) -> list[int]:
    """The lines that go on the field that starts on line i (field_values() joins the same ones)."""
    base, rest, rows = _indent(lines[i]), lines[i + 1:], []
    for k, nxt in enumerate(rest):
        if nxt.startswith("#"):
            break
        if not nxt.strip():
            after = next((x for x in rest[k + 1:] if x.strip()), "")
            if not after or after.startswith("#") or _indent(after) <= base:
                break
            continue
        if re.match(r"^\s*" + BULLET + r"\S+?\s*[：:]", nxt) and _indent(nxt) <= base:
            break
        rows.append(i + 1 + k)
    return rows


def fix_spec_spacing(text: str, allow=()) -> tuple[str, int]:
    """(the spec with the missing spaces put into its 旁白文案 and 屏顯文案 fields, how many fields changed). The row
    that starts the field (`- 旁白文案：…`) and the lines that go on it (the ones the check reads with it; until
    2027-01-02 those stayed tight while the message went on advising --fix-spacing); in 屏顯文案 only inside quotation
    marks when the field has any; the words an allowance covers stay. Nothing else in the file moves."""
    head = re.compile(r"^(\s*" + BULLET + r"\*{0,2}(" + "|".join(SPACED_FIELDS) + r")\*{0,2}\s*[：:]\s*\*{0,2}\s*)(.*)$")
    lines, changed = text.split("\n"), 0
    bare = [line.rstrip("\r") for line in lines]
    for i, line in enumerate(bare):
        m = head.match(line)
        if not m:
            continue
        pieces = [(i, m.group(1), m.group(3))]
        for k in field_rows(bare, i):
            pieces.append((k, bare[k][:len(bare[k]) - len(bare[k].lstrip())], bare[k].lstrip()))
        quoted = m.group(2) == "屏顯文案" and any(SHOWN_QUOTE.search(value) for _, _, value in pieces)
        touched = False
        for k, lead, value in pieces:
            if quoted:
                fresh = SHOWN_QUOTE.sub(lambda q: q.group(0).replace(q.group(1) or q.group(2), spaced(q.group(1) or q.group(2), allow)), value)
            else:
                fresh = spaced(value, allow)
            if fresh != value:
                lines[k] = lead + fresh + ("\r" if lines[k].endswith("\r") else "")
                touched = True
        changed += 1 if touched else 0
    return "\n".join(lines), changed


def spoken_or_shown(value: str | None) -> str:
    """The cell's text, or "" when it says there is none (`無`, `無（純演示）`) or is still pending."""
    value = value or ""
    if only_pending(value):
        return ""
    bare = re.sub(r"[\W_]+", "", nfkc(PAREN_NOTE.sub("", value))).lower()
    return "" if bare in NO_NARRATION or NONE_LEAD.match(nfkc(value)) else value


def affirmed(pattern: re.Pattern, text: str, negator: re.Pattern) -> bool:
    """The pattern occurs at least once without a negator right before it."""
    return any(not negator.search(text[:m.start()]) for m in pattern.finditer(text))


def parse_duration(text: str) -> float | None:
    """Read the first duration written in the text; None when absent or a range."""
    text = nfkc(text)
    if DURATION_RANGE.search(text):
        return None
    m = DURATION.search(text)
    if m:
        if m.group(4) is not None:
            return float(m.group(4))
        total = float(m.group(1)) * 60
        if m.group(2):
            total += 30
        if m.group(3):
            total += float(m.group(3))
        return total
    for m in CLOCK.finditer(text):
        if m.group(0) != "9:16":  # an aspect ratio, not 9 min 16 s
            return int(m.group(1)) * 60 + int(m.group(2))
    return None


def count_core_chars(value: str) -> int:
    value = re.sub(r"[（(][^（()）]*[)）]\s*$", "", value).strip().strip("「」\"'“”")
    return text_units(value)


def latin_syllables(word: str) -> int:
    """A rough spoken length of one Latin word (pacing-rules.md〈旁白字數怎麼算〉).

    The word is split where its case changes (ChatGPT = Chat + GPT, iOS = i + OS). An all-caps
    part is spelled letter by letter whatever its length (HTML = 4); any other part counts its
    vowel groups, at least 1. An apostrophe adds nothing (don't = 1, Tesla's = 2).
    """
    total = 0
    for part in LATIN_PART.findall(re.sub(r"['’]", "", word)):
        if part.isupper():
            total += len(part)
        else:
            total += max(1, len(VOWEL_GROUP.findall(part.lower())))
    return total


def spoken_units(text: str) -> dict:
    """Narration length in spoken units (pacing-rules.md〈旁白字數怎麼算〉).

    CJK characters (extensions included), 〇, kana and Hangul count 1 each; every digit counts 1;
    "%" counts 3 (百分之); a Latin word counts its estimated syllables (latin_syllables).
    Punctuation, spaces, other symbols, the kana middle dot and length mark, and anything inside
    (), [], 【】, 〔〕, {}, 〖〗 or 〘〙 (delivery notes such as （停頓）, nested too) are not counted.
    """
    text = nfkc(text or "")
    for _ in range(20):  # nested notes: （停頓（長））
        stripped = SPOKEN_NOTE.sub(" ", text)
        if stripped == text:
            break
        text = stripped
    parts = {
        "cjk": len(SPOKEN_CJK.findall(text)),
        "digits": len(re.findall(r"[0-9]", text)),
        "latin": sum(latin_syllables(w) for w in LATIN_WORD.findall(text)),
        "symbols": 3 * text.count("%"),
    }
    parts["total"] = sum(parts.values())
    return parts


def parse_rate(value: str) -> tuple:
    """(rate, problem): the one 字/秒 figure in the 旁白語速 row, or why it cannot be read.

    Bracketed notes (the source, how it was measured) are set aside first, so a range or a figure
    quoted there does not count. Problems: "range" (5–6 字/秒), "multiple" (two different
    figures), "missing" (no 字/秒 figure).
    """
    folded = nfkc(value)[:RATE_MAX_CHARS]
    main = folded
    for _ in range(20):
        stripped = RATE_NOTE.sub(" ", main)
        if stripped == main:
            break
        main = stripped
    for text in (main, folded):  # a figure written only inside the note is still read
        if RATE_RANGE.search(text):
            return None, "range"
        found = [float(m.group(1) or m.group(2)) for m in RATE_VALUE.finditer(text)]
        if found:
            if len({round(f, 3) for f in found}) > 1:
                return None, "multiple"
            return (found[0], None) if found[0] > 0 else (None, "missing")
    return None, "missing"


def check_platform_ratio(platform: str, frame: str, rep: Report) -> None:
    low = nfkc(platform).lower()
    frame_n = nfkc(frame)
    found = [(re.sub(r"\s", "", m.group(1)), bool(RATIO_NEGATOR.search(frame_n[:m.start()])))
             for m in RATIO.finditer(frame_n)]
    ratios = {r for r, negated in found if not negated}
    if not found:
        rep.error("§ 1「畫面規格」沒有寫畫面比例（16:9／9:16／1:1）")
        return
    if not ratios:
        rep.error("§ 1「畫面規格」只寫了不做的比例，沒寫要做的是哪一種")
        return
    if len(ratios) > 1:
        rep.warn(f"「畫面規格」寫了不只一種比例 {sorted(ratios)}，主版本是哪一種請人工確認")

    vert = affirmed(VERTICAL, low, PLATFORM_NEGATOR)
    rest = VERTICAL.sub(" ", YT_VERTICAL.sub(" ", low))  # YouTube named apart from Shorts is the long form
    horiz = affirmed(HORIZONTAL, low, PLATFORM_NEGATOR) or affirmed(YOUTUBE, rest, PLATFORM_NEGATOR)
    social = bool(SOCIAL.search(low))
    intentional = (affirmed(INTENTIONAL, frame_n, INTENT_NEGATOR)
                   or affirmed(INTENTIONAL, nfkc(platform), INTENT_NEGATOR))

    def mismatch(msg: str) -> None:
        if intentional:
            rep.warn(msg + "；欄位已寫明是刻意的，放行，請確認渲染端也知道")
        else:
            rep.error(msg + "（真的要這樣做，就在「畫面規格」寫明是刻意的版本；寫「不是刻意」不算）")

    if vert + horiz + social > 1:
        rep.warn("同時寫了不同版型的平臺，比例一致性請人工確認（不自動加直式裁切）")
    elif vert:
        if "9:16" not in ratios:
            mismatch(f"平臺是直式短影音，畫面比例必須 9:16，現在是 {sorted(ratios)}")
    elif horiz:
        if "16:9" not in ratios:
            mismatch(f"平臺是橫式長片或大屏，畫面比例必須 16:9，現在是 {sorted(ratios)}")
    elif social:
        if not ratios & {"1:1", "16:9"}:
            mismatch(f"平臺是 X／LinkedIn，畫面比例必須 1:1 或 16:9，現在是 {sorted(ratios)}")
    elif AMBIGUOUS_PLATFORM.search(low):
        rep.warn("平臺只寫了 IG／Facebook／Threads／LINE 這類名稱，沒說是 Reels、限動還是貼文，沒檢查比例")
    elif USUALLY_WIDE.search(low):
        if "16:9" not in ratios:
            rep.warn(f"官網／Demo／內部播放通常是 16:9，現在是 {sorted(ratios)}，請確認")
    else:
        name = DURATION_RANGE.sub("", low)
        name = CLOCK.sub("", DURATION.sub("", name)).strip(" ·‧・•∙,，、/()（）-")
        rep.warn(f"不認得這個平臺（{name[:30] or platform[:30]}），沒檢查比例")


def check_theme(s4: list[str], rep: Report, gate) -> None:
    theme = theme_value(s4)
    if theme is None:
        rep.error("§ 4 缺「視覺主題」（8 個預設之一或專案根 design.md，二選一）")
        return
    if conflicting_rows(s4, THEME_FIELDS):
        rep.error("§ 4「視覺主題」寫了不只一行而且內容不同，渲染端不知道以哪一行為準；只留一行")
    if is_blank(theme):
        rep.error("§ 4「視覺主題」是空的（8 個預設之一或專案根 design.md，二選一）")
        return
    if only_pending(theme):
        gate("§ 4「視覺主題」整格還是待補標記，渲染端不知道要套哪個主題")
        return
    if is_custom_theme(theme):
        return
    cut = THEME_SOURCE_CUT.search(theme)
    head = theme[:cut.start()] if cut else theme
    chosen = presets_in(head)
    if not chosen:
        rep.warn("§ 4「視覺主題」看不出是 8 個預設之一還是 design.md（專案根目錄），請寫清楚")
        return
    if len(chosen) > 1:
        rep.warn(f"§ 4「視覺主題」寫了不只一個預設 {chosen}，以下用第一個核對來源")
    sel = chosen[0]
    wrong, no_design, no_name, seen, matched = [], False, False, False, False
    for block in bullet_blocks(s4):
        folded = nfkc(block)
        at = folded.lower().find("visual-styles.md")
        if at < 0:
            continue
        seen = True
        before = folded[:at].lower()
        start = max(before.rfind("token"), before.rfind("來源"))
        seg = folded[start if start >= 0 else at:]
        named = presets_in(seg)
        has_design = "design.md" in seg.lower()
        if sel in named and has_design:
            matched = True
        elif named and sel not in named:
            if start >= 0:  # only a sentence that says "token"／"來源" names the source
                wrong.extend(named)
        elif not named:
            no_name = True
        if not has_design:
            no_design = True
    hint = (f"（要寫「token 來源：hyperframes 的 visual-styles.md〈{sel}〉，渲染前放進專案根 design.md」）；"
            "渲染端不會只憑名字套用")
    if wrong:
        rep.error(f"§ 4 主題選的是 {sel}，token 來源卻寫〈{wrong[0]}〉，兩邊不一致")
    elif matched:
        return
    elif not seen:
        rep.warn(f"§ 4 選了預設風格 {sel} 卻沒寫 token 來源" + hint)
    elif no_name:
        rep.warn(f"§ 4 的 token 來源沒寫是 visual-styles.md 的哪一段〈{sel}〉" + hint)
    elif no_design:
        rep.warn("§ 4 的 token 來源沒寫渲染前要放進專案根 design.md" + hint)


def component_leftovers(comp: str) -> list[str]:
    """Text in the 元件 cell that is neither an `x.y` token, a file, a URL nor a bracketed note."""
    text = PENDING_ANY.sub(" ", URL.sub(" ", comp))
    for _ in range(3):
        text = PAREN_NOTE.sub(" ", text)
    text = ID_TOKEN.sub(" ", PATH_TOKEN.sub(" ", text))
    out = []
    for part in COMPONENT_SPLIT.split(text):
        part = COMPONENT_JOINER.sub("", part.strip().strip("`*「」\"'“”")).strip()
        if re.search(r"[A-Za-z㐀-鿿]", part):
            out.append(re.sub(r"\s+", " ", part))
    return out


def has_trim(dep: str) -> bool:
    """In and out points: a trim word, or a time range that is not the narration's or a sound file's."""
    if TRIM_WORDS.search(dep):
        return True
    return any(not TRIM_AUDIO_BEFORE.search(dep[max(0, m.start() - 60):m.start()])
               for m in TRIM_RANGE.finditer(dep))


def clause_breaks(text: str) -> list[int]:
    """Positions of the clause breaks outside brackets; a line break always counts and closes open brackets."""
    out, depth = [], 0
    for i, ch in enumerate(text):
        if ch == "\n":
            out.append(i)
            depth = 0
        elif ch in BRACKET_OPEN:
            depth += 1
        elif ch in BRACKET_CLOSE:
            depth = max(0, depth - 1)
        elif depth == 0 and CLAUSE_BREAK.match(ch):
            out.append(i)
    return out


def unapproved_crop(look: str) -> bool:
    """A crop, reframe or stretch is written, not negated, and its clause does not say the person asked."""
    breaks = clause_breaks(look)
    for m in CROP_WORDS.finditer(look):
        if CROP_NEGATOR.search(look[:m.start()]) or CROP_NEGATED_AFTER.match(look[m.end():]):
            continue
        start = max((b + 1 for b in breaks if b < m.start()), default=0)
        stop = min((b for b in breaks if b >= m.end()), default=len(look))
        clause = look[start:stop]
        if not affirmed(CROP_APPROVED, clause, APPROVAL_NEGATOR):
            return True
    return False


def check_media_scene(tag: str, media: list[str], values: dict, rep: Report, gate) -> None:
    """Rules every photo or footage component shares (components-catalog.md〈實拍與照片〉)."""
    dep = values.get("素材依賴") or ""
    names = "、".join(media)
    pending = only_pending(dep)
    if not pending and not is_blank(dep) and not spoken_or_shown(dep):
        rep.error(f"{tag}：用了 {names}，「素材依賴」卻寫無；要寫素材的路徑，或 § 5 待搜尋的哪一條")
        return
    kinds = set(media)
    subjects = sorted(kinds - {MEDIA_CREDITED})
    if len(subjects) > 1:
        rep.error(f"{tag}：一鏡只能有一個 media 主體，這一鏡有 {'、'.join(subjects)}（`media.archival-footage` 可另外接）；"
                  "兩個素材同屏用 media.pip、media.before-after 或 media.photo-grid，否則拆成兩鏡")
    plays_video = bool(kinds & (MEDIA_TIMED - {MEDIA_CREDITED})) or (
        MEDIA_CREDITED in kinds and not kinds & MEDIA_PHOTO)
    if plays_video and not pending and not has_trim(dep):
        rep.warn(f"{tag}：{names} 的「素材依賴」沒寫入出點（原片幾秒到幾秒；用整段寫「整段」，"
                 "素材還沒到寫「入出點渲染前選」並在 § 9 登記）")
    if MEDIA_CREDITED in media:
        said = " ".join(values.get(n) or "" for n in ("屏顯文案", "畫面描述", "素材依賴"))
        if not CREDIT_WORDS.search(said):
            msg = (f"{tag}：用了 {MEDIA_CREDITED}，卻沒寫出處（畫面上的出處文字、來源與授權）；"
                   "例如屏顯文案寫「出處：NASA」、素材依賴寫「來源：images.nasa.gov，公共領域」")
            # Material that is itself still a pending mark follows the --draft gate like that cell.
            (gate if pending else rep.error)(msg)
    look = values.get("畫面描述") or ""
    if unapproved_crop(look):
        # The standing rule: source framing is kept unless the person explicitly asked, so this blocks.
        rep.error(f"{tag}：畫面描述寫了裁切、改比例或重新取景，同一句卻沒寫是誰要求的；預設保持原比例與原取景，"
                  "真的要裁就在同一句寫明（例如「使用者要求裁成 9:16」；只有使用者真的給過這類素材的常設同意時，"
                  "才寫「依使用者常設同意：裁切推近到胸上」，去背、別人的臉、未成年人不在常設同意涵蓋範圍），"
                  "沒人要求就拿掉")


def check_narration(s7: list[str], scenes: list[tuple[str, int, float]], rep: Report, gate,
                    tts: bool = False) -> dict:
    """Compare each Scene's narration with its length at the declared 旁白語速 (pacing-rules.md)."""
    total = sum(n for _, n, _ in scenes)
    out: dict = {"units": total, "rate": None, "seconds": None, "per_scene": []}
    rows = field_values(s7, RATE_FIELD)
    if not total:  # no narration: the row is optional and its wording is not checked
        rate = parse_rate(rows[0])[0] if rows else None
        out["rate"], out["seconds"] = rate, (0.0 if rate else None)
        return out
    if not rows:
        rep.error(f"§ 7 缺「{RATE_FIELD}」：旁白共 {total} 字，沒有語速就核對不了每一鏡念不念得完"
                  "（寫一個數字加來源，例如「4.5 字/秒（來源：檔位預設·紀錄型）」；見 pacing-rules.md）")
        return out
    if conflicting_rows(s7, [RATE_FIELD]):
        rep.error(f"§ 7「{RATE_FIELD}」寫了不只一行而且內容不同；只留一行")
    value = rows[0]
    if is_blank(value):
        rep.error(f"§ 7「{RATE_FIELD}」是空的（沒有旁白就寫「無」）")
        return out
    if only_pending(value):
        gate(f"§ 7「{RATE_FIELD}」整格還是待補標記")
        return out
    rate, problem = parse_rate(value)
    if rate is None:
        if not spoken_or_shown(value):
            rep.error(f"§ 7「{RATE_FIELD}」寫無，但分鏡有 {total} 字旁白；寫一個每秒字數加來源")
            return out
        if problem == "range":
            rep.error(f"§ 7「{RATE_FIELD}」寫成範圍，要定成一個數字（還沒實測就用檔位預設或合成聲音預設）")
        elif problem == "multiple":
            rep.error(f"§ 7「{RATE_FIELD}」寫了不只一個每秒字數，只能有一個；真人和 TTS 各一段時，"
                      "用念得比較慢的那個排分鏡，另一個寫在括號裡當備註")
        else:
            rep.error(f"§ 7「{RATE_FIELD}」沒有寫成每秒幾字（例如「4.5 字/秒」）")
        return out
    out["rate"] = rate
    out["seconds"] = round(total / rate, 1)
    measured = bool(RATE_MEASURED.search(value))
    if not measured and SYNTH_DEFAULT_WORD in value:
        if abs(rate - SYNTH_DEFAULT) > EPS:
            rep.error(f"§ 7「{RATE_FIELD}」來源寫{SYNTH_DEFAULT_WORD}，數字就要是 {SYNTH_DEFAULT:g} 字/秒，現在是 {rate:g}"
                      "（pacing-rules.md〈合成聲音預設〉；聲音量過了就寫實測值與「實測」）")
    elif measured and not RATE_MEASURED_HOW.search(value):
        rep.warn(f"§ 7「{RATE_FIELD}」寫了實測，卻沒寫怎麼量的（例如「實測：女聲念 Scene 03 旁白 31 字 8.0 秒」）")
    elif not measured and "預設" not in value:
        rep.warn(f"§ 7「{RATE_FIELD}」沒寫來源（或只寫了「還沒實測」「渲染時再實測」這類還沒量的說法）："
                 f"量過就寫「實測：怎麼量的」，沒量過寫預設——真人旁白「檔位預設」、TTS「{SYNTH_DEFAULT_WORD}」")
    elif not measured:
        if not any(abs(rate - d) < EPS for d in TIER_DEFAULTS.values()):
            shown = "／".join(f"{k} {v:g}" for k, v in TIER_DEFAULTS.items())
            rep.warn(f"§ 7「{RATE_FIELD}」寫的是預設，但 {rate:g} 不是 pacing-rules.md 的檔位預設（{shown}）")
        if tts:
            rep.warn(f"§ 7「{RATE_FIELD}」用的是檔位預設，但旁白是 TTS：三檔量自成片，沒量過的合成聲音不一定念得到，選定的聲音還沒量過時寫"
                     f"「{SYNTH_DEFAULT:g} 字/秒（來源：{SYNTH_DEFAULT_WORD}）」（pacing-rules.md〈合成聲音預設〉）")
    if not RATE_PLAUSIBLE[0] <= rate <= RATE_PLAUSIBLE[1]:
        rep.warn(f"§ 7「{RATE_FIELD}」{rate:g} 字/秒不在 {RATE_PLAUSIBLE[0]:g}–{RATE_PLAUSIBLE[1]:g} 之間，"
                 "確認單位是每秒字數")
    for tag, units, dur in scenes:
        need = units / rate
        out["per_scene"].append({"scene": tag.split()[-1], "units": units,
                                 "seconds_needed": round(need, 1), "scene_seconds": round(dur, 1)})
        if units == 0 or need <= dur + EPS:
            continue
        over = need / dur - 1
        msg = (f"{tag}：旁白 {units} 字，以 {rate:g} 字/秒要 {need:.1f}s，鏡長只有 {dur:.1f}s"
               f"（多 {over:.0%}）")
        if over > RATE_TOLERANCE + EPS:
            rep.error(msg + f"；要加速超過 {RATE_TOLERANCE:.0%} 才念得完，超出 voice-reply 的語速範圍。"
                      "刪字、把後半句移到下一鏡，或拉長這一鏡")
        else:
            rep.warn(msg + f"；可在 {RATE_TOLERANCE:.0%} 內調快語速，或刪幾個字")
    return out


def check_spec(text: str, catalog: set[str], placeholders: set[str], rep: Report,
               draft: bool = False, basic_fields: list[str] | None = None, allow=()) -> dict:
    text = text.lstrip("﻿")
    lines = text.splitlines()
    info: dict = {"scenes": 0, "duration": None, "narration": None, "_assets": []}
    basic_fields = basic_fields or load_basic_fields()

    def gate(msg: str) -> None:
        """A required cell that is only a pending mark: blocks delivery, warns in a draft."""
        if draft:
            rep.warn(msg + "（--draft：先放行，交付前要補）")
        else:
            rep.error(msg + "（交付前要補；還在草稿階段可加 --draft 先只警告）")

    first = next((ln.strip() for ln in lines if ln.strip()), "")
    if not first.startswith(FIRST_LINE):
        rep.error(f"正文第一句必須以「{FIRST_LINE}」開頭，現在是：{first[:30]!r}")

    for ph in sorted(placeholders):
        if ph in text:
            rep.error(f"範本佔位符還沒換掉：{ph[:40]}")
    marks = PENDING_ANY.findall(text)
    for mark in sorted(set(marks)):
        rep.warn(f"{mark} 還有 {marks.count(mark)} 處，交給渲染端前要補齊或在開放問題登記")

    sections = split_sections(lines)
    missing = [n for n in range(1, 10) if n not in sections]
    if missing:
        rep.error("缺少章節：" + "、".join(f"## {n}." for n in missing))
    nums = [int(m.group(1)) for ln in lines if (m := re.match(r"^##\s+(\d+)\.\s", ln))]
    dupes = sorted({n for n in nums if nums.count(n) > 1})
    if dupes:
        rep.error("章節編號重複：" + "、".join(f"## {n}." for n in dupes) + "（每節只能出現一次）")
    order = [n for n in sorted(sections, key=lambda k: sections[k][0])]
    if order != sorted(order):
        rep.error("章節順序不是 1 到 9")

    def sec(n: int) -> list[str]:
        if n not in sections:
            return []
        a, b = sections[n]
        return lines[a:b]

    # --- § 1: every row of the template must be there and answered ---
    s1 = sec(1)
    target = None
    basics: dict[str, str | None] = {}
    usable: dict[str, str] = {}
    for name in basic_fields if s1 else []:
        value = field_value(s1, name)
        basics[name] = value
        if conflicting_rows(s1, [name]):
            rep.error(f"§ 1「{name}」寫了不只一行而且內容不同，渲染端不知道以哪一行為準；只留一行")
        if value is None:
            rep.error(f"§ 1 缺「{name}」（整行都沒有；不知道就寫 [待補充]，不能刪欄位）")
        elif is_blank(value):
            rep.error(f"§ 1「{name}」是空的（只寫「-」「？」也算空；不知道就寫 [待補充]）")
        elif only_pending(value):
            gate(f"§ 1「{name}」整格還是待補標記")
        else:
            usable[name] = value
    for ln in s1:  # rows the template does not list are still not allowed to be empty
        m = re.match(r"^" + BULLET + r"\*{0,2}([^：:*]+?)\*{0,2}\s*[：:]", ln)
        if m and m.group(1).replace("平台", "平臺") not in basics and is_blank(field_value(s1, m.group(1))):
            rep.error(f"§ 1「{m.group(1)}」是空的（不知道就寫 [待補充]，不留空）")
    platform = usable.get("平臺與時長")
    frame = usable.get("畫面規格")
    if platform:
        if DURATION_RANGE.search(nfkc(platform)):
            rep.error("§ 1「平臺與時長」的時長是一個範圍，要定成一個數字才能核對總時長")
        else:
            target = parse_duration(platform)
            if target is None:
                rep.error("§ 1「平臺與時長」沒有寫時長（例如「180 秒」「1 分 30 秒」）")
    if platform and frame:
        check_platform_ratio(platform, frame, rep)
    core = usable.get("核心資訊")
    if core:
        n = count_core_chars(PENDING_ANY.sub("", core))
        if n > 12:
            rep.error(f"核心資訊 {n} 字，超過 12 字上限")

    # --- § 4: which theme is chosen, and where a preset's tokens come from ---
    if sec(4):
        check_theme(sec(4), rep, gate)

    # --- § 5: material the spec says is already there needs a path ---
    have = have_items(sec(5))
    bare_have = [it for it in have if not asset_paths(it) and not URL.search(it)]
    for it in have:
        info["_assets"].extend(asset_paths(it))
    if bare_have:
        shown = "、".join(re.sub(r"\s+", " ", it).strip("-*| ")[:16] for it in bare_have[:3])
        rep.warn(f"§ 5「已有素材」有 {len(bare_have)} 項沒寫檔案路徑（{shown}{'…' if len(bare_have) > 3 else ''}）；"
                 "補上相對路徑，檔案還沒拿到就註明「渲染前要放入」並在 § 9 登記")

    # --- § 6 scenes ---
    s6 = sec(6)
    if 6 in sections:
        a6, b6 = sections[6]
        stray = [ln.strip() for i, ln in enumerate(lines) if not a6 <= i < b6 and SCENE_LIKE.match(ln)]
        if stray:
            rep.error(f"§ 6 以外出現 {len(stray)} 個 Scene 標題（{stray[0][:40]}），不會被當成分鏡檢查；分鏡都要放在 § 6")
    scenes = []
    cur = None
    for ln in s6:
        if ln.startswith("### ") or SCENE_LIKE.match(ln):
            m = SCENE_HEAD.match(ln)
            if not m:
                if SCENE_LIKE.match(ln):
                    rep.error(f"Scene 標題格式不對（要「### Scene NN · 起–止 · 角色」）：{ln.strip()[:60]}")
                cur = None
                continue
            cur = {"num": m.group(1), "start_raw": m.group(2), "end_raw": m.group(3),
                   "role": m.group(4), "lines": []}
            scenes.append(cur)
        elif cur is not None:
            cur["lines"].append(ln)
    if s6 and not scenes:
        rep.error("§ 6 分鏡表沒有任何 Scene")
    info["scenes"] = len(scenes)

    def has_flash(v: str | None) -> bool:
        v = v or ""
        for m in FLASH.finditer(v):
            if not NEGATED.search(v[:m.start()]) and not NEGATED_AFTER.match(v[m.end():]):
                return True
        return False

    prev_end = None
    flashes: list[tuple[float, float]] = []
    described: list[tuple[float, float]] = []
    usage: dict[str, int] = {}
    extras: dict[str, list[str]] = {}
    have_no_path: list[str] = []
    unspaced_cells: list[str] = []
    narration: list[tuple[str, int, float]] = []
    for idx, sc in enumerate(scenes, 1):
        tag = f"Scene {sc['num']}"
        if sc["num"] != f"{idx:02d}":
            rep.error(f"{tag}：編號應為 {idx:02d}（兩位補零、連續）")
        times = []
        for raw in (sc["start_raw"], sc["end_raw"]):
            m = TIME.match(nfkc(raw).strip())
            if not m:
                rep.error(f"{tag}：時間 {raw!r} 不是秒數")
                times.append(None)
                continue
            if "." in m.group(1) and len(m.group(1).split(".")[1]) > 1:
                rep.error(f"{tag}：時間 {raw} 精度超過 0.1s")
            times.append(float(m.group(1)))
        start, end = times
        if start is not None and end is not None:
            if end <= start:
                rep.error(f"{tag}：結束時間不大於開始時間")
            if idx == 1 and abs(start) > 0.05:
                rep.error(f"{tag}：第一鏡必須從 0.0s 開始")
            if prev_end is not None:
                gap = start - prev_end
                if gap < -0.05:
                    rep.error(f"{tag}：與上一鏡重疊（上一鏡到 {prev_end}s，這一鏡從 {start}s）")
                elif gap > GAP_TOLERANCE + EPS:
                    rep.error(f"{tag}：與上一鏡之間空了 {gap:.1f}s（上一鏡到 {prev_end}s），"
                              "這段時間沒有任何鏡頭；轉場要算進前後鏡或獨立成一鏡")
                elif gap > 0.05:
                    rep.warn(f"{tag}：與上一鏡之間空了 {gap:.1f}s，確認是不是筆誤")
            prev_end = end
        values = {}
        for name in SCENE_FIELDS:
            v = field_value(sc["lines"], name)
            values[name] = v
            if conflicting_rows(sc["lines"], [name]):
                rep.error(f"{tag}：欄位「{name}」寫了不只一行而且內容不同；只留一行")
            if v is None:
                rep.error(f"{tag}：缺欄位「{name}」")
            elif is_blank(v, DASHES if name == "屏顯文案" else DASH_ONLY):
                rep.error(f"{tag}：欄位「{name}」是空的（只寫「-」「？」也算空；沒有就寫「無」）")
            elif only_pending(v):
                gate(f"{tag}：欄位「{name}」整格還是待補標記")
        comp = values.get("元件") or ""
        ids = []
        for ns, name in ID_TOKEN.findall(URL.sub(" ", comp)):
            if name in FILE_EXT:
                continue
            ids.append(f"{ns}.{name}")
        good = [i for i in ids if i in catalog]
        for bad in [i for i in ids if i not in catalog]:
            rep.error(f"{tag}：元件 ID `{bad}` 不在 components-catalog.md")
        if not is_blank(comp) and not good and not PENDING_ANY.search(comp):
            rep.error(f"{tag}：元件欄沒有任何 catalog 登記過的 ID")
        if good:
            for part in component_leftovers(comp):
                extras.setdefault(part, []).append(tag)
        for g in set(good):
            usage[g] = usage.get(g, 0) + 1
        kind = nfkc(values.get("型別") or "").strip()
        narr = (values.get("旁白文案") or "").strip()
        if AROLL.match(kind) and not only_pending(narr) and not is_blank(narr):
            if not spoken_or_shown(narr) or ELLIPSIS.search(narr):
                rep.error(f"{tag}：A-roll 鏡頭要有完整旁白原文（不能寫無或用省略號）")
        for name in ("動效要點", "轉場進入", "轉場離開"):
            m = MOTION_PARAM.search(values.get(name) or "")
            if m:
                rep.error(f"{tag}：「{name}」出現動畫參數 {m.group(0)!r}，只寫動詞或轉場型別")

        # Reading time (warnings only; the numbers come from pacing-rules.md and the renderer's check).
        said, shown_text = spoken_or_shown(narr), spoken_or_shown(values.get("屏顯文案"))
        if start is not None and end is not None and end > start:
            dur = end - start
            flash_only = set(good) == {"broll-hero.inversion-flash"}
            if (said or shown_text) and dur < MIN_SCENE_SECONDS - EPS and not flash_only:
                rep.warn(f"{tag}：有文字但鏡長只有 {dur:.1f}s，短於 pacing-rules.md 最短的 {MIN_SCENE_SECONDS:g}s，來不及讀")
            elif shown_text and idx == len(scenes) and dur <= LAST_LINE_SECONDS + EPS:
                rep.warn(f"{tag}：末鏡有屏顯文字但只有 {dur:.1f}s；算圖端要求全片最後一行字在畫面上停滿 "
                         f"{LAST_LINE_SECONDS:g}s（line_unread），進場和淡出還要佔時間，這一鏡要比 {LAST_LINE_SECONDS:g}s 長")
        # Half-width space between Chinese and English words or numbers: what the viewer reads (captions follow the narration).
        for name, text, quoted in (("旁白文案", said, False), ("屏顯文案", shown_text, True)):
            gaps = unspaced(text, quoted, allow)
            if gaps:
                unspaced_cells.append(f"{tag}「{name}」{'、'.join('「' + g + '」' for g in gaps[:3])}{'…' if len(gaps) > 3 else ''}")
        # Narration length, compared with the declared rate after the loop.
        if start is not None and end is not None and end > start:
            narration.append((tag, spoken_units(said)["total"] if said else 0, end - start))

        dep = values.get("素材依賴") or ""
        media = sorted({g for g in good if g.startswith(MEDIA_NS)})
        if media:
            check_media_scene(tag, media, values, rep, gate)
        if HAVE_WORD.search(dep):
            found = asset_paths(dep)
            # A bare file name here is usually shorthand for a generated file (narration.wav); look up real paths only.
            info["_assets"].extend(f for f in found if "/" in f)
            if not found and not have and not IN_SPEC_REF.search(dep) and not URL.search(dep):
                have_no_path.append(tag)

        if start is not None and has_flash(values.get("轉場進入")):
            flashes.append((start, start))
        if start is not None and "broll-hero.inversion-flash" in good:
            # A scene that is nothing but the flash is one event from its start to its end.
            whole = end is not None and end > start and set(good) == {"broll-hero.inversion-flash"}
            flashes.append((start, end if whole else start))
        if end is not None and has_flash(values.get("轉場離開")):
            flashes.append((end, end))
        if start is not None and (has_flash(values.get("畫面描述")) or has_flash(values.get("動效要點"))):
            described.append((start, end if end is not None else start))

    # A flash written only in 畫面描述／動效要點 still counts, unless that scene already has one on
    # its transitions or component (then the text is describing the same flash).
    for a, b in described:
        if not any(fa <= b + 0.05 and fb >= a - 0.05 for fa, fb in flashes):
            flashes.append((a, a))
    merged: list[list[float]] = []
    for a, b in sorted(flashes):
        if merged and a <= merged[-1][1] + 0.05:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    uniq = [a for a, _ in merged]
    if len(uniq) > 2:
        rep.error(f"反白閃屏 {len(uniq)} 次（{uniq}），全片上限 2 次")
    elif len(uniq) == 2 and uniq[1] - uniq[0] < 8 - EPS:
        rep.error(f"兩次反白閃屏只隔 {uniq[1] - uniq[0]:.1f}s，至少要 8s")
    for cid, n in sorted(usage.items()):
        # media.* plays a different photo or clip each time, so repeating it is not monotony.
        if n >= 4 and cid != "broll-abstract.placeholder" and not cid.startswith(MEDIA_NS):
            rep.warn(f"元件 `{cid}` 用了 {n} 次，可能視覺單調")
    ph_n = usage.get("broll-abstract.placeholder", 0)
    if ph_n:
        rep.warn(f"{ph_n} 個 Scene 用佔位元件 broll-abstract.placeholder，要在 § 9 登記")
    for part, tags in extras.items():
        where = "、".join(tags[:4]) + ("…" if len(tags) > 4 else "")
        rep.warn(f"元件欄有 catalog 以外的文字「{part[:30]}」（{where}，共 {len(tags)} 鏡）；"
                 "是素材就寫到「素材依賴」，是 catalog 沒有的元件就用 broll-abstract.placeholder 並在 § 9 登記")

    if unspaced_cells:          # an error since 2027-01-02 (a warning before): the renderer's own gate stops on the same places
        rep.error(f"中文和英文、數字之間沒有半形空白（{len(unspaced_cells)} 格）：" + "；".join(unspaced_cells[:6])
                  + ("…" if len(unspaced_cells) > 6 else "") + "。自己寫的字補上（「打開 Claude Code 的設定」「第 3 章」；"
                  "--fix-spacing 會直接補進這兩欄）；使用者指定的原句、引文照原樣：加 --allow-tight \"<原文>=<理由>\"，"
                  f"或在規格旁的 {SPACING_ALLOW_FILE} 一行寫一條「原文 = 理由」（理由是空的不算）")
    if have_no_path:
        where = "、".join(have_no_path[:4]) + ("…" if len(have_no_path) > 4 else "")
        rep.warn(f"「素材依賴」寫了已有素材卻沒有路徑（{where}），§ 5「已有素材」也沒列；補上相對路徑")

    if prev_end is not None:
        info["duration"] = prev_end
        if target is not None and abs(prev_end - target) > 0.5 + EPS:
            rep.error(f"末鏡結束在 {prev_end}s，和 § 1 的時長 {target:g}s 相差超過 0.5s")

    # --- TTS rule (local): gender must be decided in the spec ---
    audio_text = TTS_NEGATED.sub("", nfkc("\n".join(sec(5) + sec(7))))
    uses_tts = bool(TTS_WORD.search(audio_text))
    if 7 in sections:
        info["narration"] = check_narration(sec(7), narration, rep, gate, tts=uses_tts)

    if uses_tts:
        if GENDER_UNDECIDED.search(audio_text):
            rep.error("TTS 的男聲或女聲還沒決定（寫了待定／未定）；合成前一定要先定下來")
        elif not GENDER_DECIDED.search(audio_text):
            rep.error("用了 TTS 卻沒寫男聲或女聲（合成前一定要先決定）")
        if "voice-reply" not in audio_text.lower():
            rep.warn("TTS 旁白沒有寫 `voice-reply --use narration --voice-gender …`")
    if re.search(r"voice\s*ID", "\n".join(sec(5) + sec(7) + sec(9)), re.I):
        rep.warn("出現 voice ID；這套環境的旁白只記男／女聲與 voice-reply 路線，不挑 voice ID")
    return info


def theme_value(s4: list[str]) -> str | None:
    return next((v for n in THEME_FIELDS if (v := field_value(s4, n)) is not None), None)


def is_custom_theme(theme: str | None) -> bool:
    if not theme or is_blank(theme) or only_pending(theme):
        return False
    cut = THEME_SOURCE_CUT.search(theme)
    head = theme[:cut.start()] if cut else theme
    return bool(CUSTOM_THEME.match(nfkc(head).replace("*", "").replace("`", "")))


def have_items(s5: list[str]) -> list[str]:
    """Entries under § 5「已有素材」that stand for a file: bullets, table rows or plain lines."""
    body: list[str] = []
    inside = False
    for ln in s5:
        if ln.startswith("### "):
            inside = "已有素材" in ln
        elif inside:
            body.append(ln)
    rows = [ln for ln in body if ln.lstrip().startswith("|")]
    skip = {id(ln) for i, ln in enumerate(rows)
            if re.fullmatch(r"[\s|:\-]+", ln) or (i + 1 < len(rows) and re.fullmatch(r"[\s|:\-]+", rows[i + 1]))}
    items = [ln for ln in rows if id(ln) not in skip]
    items += bullet_blocks([ln for ln in body if not ln.lstrip().startswith("|")])
    return [it for it in items
            if not NONE_ITEM.match(it) and not IN_SPEC_REF.search(it) and not only_pending(it)
            and re.search(r"[A-Za-z0-9㐀-鿿]", it)]


def asset_paths(text: str) -> list[str]:
    out: list[str] = []
    for quoted, plain in ASSET_PATH.findall(URL.sub(" ", text)):
        raw = (quoted or plain).strip()
        if raw and raw not in out:
            out.append(raw)
    return out


def missing_asset(root: Path, raw: str) -> str | None:
    """None when the file is there; otherwise the path as it should be reported."""
    cands = [raw]
    tail = re.search(r"[A-Za-z0-9_.~/-]+$", raw)  # "照片在assets/a.jpg": the path starts at the ASCII part
    if tail and tail.group(0) != raw and "/" in tail.group(0):
        cands.append(tail.group(0))
    for cand in cands:
        target = Path(cand).expanduser()
        try:
            if (target if target.is_absolute() else root / target).exists():
                return None
        except OSError:
            pass
    return cands[-1]


def check_project_files(spec_path: Path, text: str, rep: Report, assets: list[str]) -> None:
    """Warn about files the spec relies on that are not in the project folder yet."""
    lines = text.lstrip("\ufeff").splitlines()
    sections = split_sections(lines)
    root = spec_path.parent
    if 4 in sections and is_custom_theme(theme_value(lines[slice(*sections[4])])):
        if not any((root / name).is_file() for name in THEME_FILES):
            rep.warn("§ 4 是自訂主題，但專案根沒有 frame.md／design.md／DESIGN.md；渲染前要有主題檔")
    missing: list[str] = []
    for raw in assets:
        gone = missing_asset(root, raw)
        if gone and gone not in missing:
            missing.append(gone)
    if missing:
        shown = "、".join(missing[:3]) + ("…" if len(missing) > 3 else "")
        rep.warn(f"寫成已有素材的檔案有 {len(missing)} 個路徑在專案資料夾裡找不到（{shown}）；"
                 "渲染前要放入，或改列到待生成／待搜尋")


def check_tool_evaluation(spec_path: Path, rep: Report) -> None:
    ev = spec_path.parent / "TOOL_EVALUATION.md"
    if not ev.is_file():
        rep.error(f"同資料夾沒有 TOOL_EVALUATION.md（{ev.name}）；先完成 video-tool-evaluation")
        return
    if not TOOL_VALIDATOR.is_file():
        rep.error("找不到 video-tool-evaluation/scripts/validate_tool_evaluation.py，無法驗證工具評估")
        return
    proc = subprocess.run([sys.executable, str(TOOL_VALIDATOR), str(ev)],
                          capture_output=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        tail = (proc.stdout + proc.stderr).strip().splitlines()[-3:]
        rep.error("TOOL_EVALUATION.md 沒通過驗證：" + " / ".join(tail))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Check a video-spec.md before handing it to the renderer.")
    ap.add_argument("spec", help="path to video-spec.md")
    ap.add_argument("--spec-only", action="store_true",
                    help="skip the TOOL_EVALUATION.md gate (examples and tests only)")
    ap.add_argument("--draft", action="store_true",
                    help="draft stage: a required cell that is only [待補充] warns instead of failing")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    ap.add_argument("--fix-spacing", action="store_true",
                    help="put the missing half-width spaces into the 旁白文案 and 屏顯文案 rows of the spec (words the skill wrote), then check")
    ap.add_argument("--allow-tight", action="append", default=[], metavar="WORDS=WHY",
                    help="words to keep as given although Chinese touches English or a number in them, with the reason (repeatable)")
    args = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):  # a non-UTF-8 console must not turn a report into a traceback
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")

    spec_path = Path(args.spec)
    try:
        text = spec_path.read_text(encoding="utf-8")
        catalog = load_catalog_ids()
        placeholders = load_template_placeholders()
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR 讀不到檔案：{exc}", file=sys.stderr)
        return 2
    if not catalog:
        print("ERROR components-catalog.md 讀不到任何元件 ID", file=sys.stderr)
        return 2

    rep = Report()
    allow, wrong = spacing_allowances(args.allow_tight)
    try:
        listed = (spec_path.parent / SPACING_ALLOW_FILE).read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeDecodeError):
        listed = []
    more, more_wrong = spacing_allowances(listed)
    allow += more
    for line in wrong + more_wrong:
        rep.warn("中英文間距的放行：" + line)
    if args.fix_spacing:
        fresh, rows = fix_spec_spacing(spec_path.read_bytes().decode("utf-8"), allow)     # the bytes as they are: line ends stay
        if rows:
            spec_path.write_bytes(fresh.encode("utf-8"))
            text = spec_path.read_text(encoding="utf-8")
            print(f"FIXED {spec_path.name}：{rows} 格旁白文案／屏顯文案補上半形空白", file=sys.stderr)
    info = check_spec(text, catalog, placeholders, rep, draft=args.draft, allow=allow)
    assets = info.pop("_assets")
    if not args.spec_only:
        check_project_files(spec_path, text, rep, assets)
        check_tool_evaluation(spec_path, rep)
    ok = not rep.errors
    if args.json:
        data = {"ok": ok, "errors": rep.errors, "warnings": rep.warnings,
                "tool_evaluation_checked": not args.spec_only, "draft": args.draft, **info}
        out = json.dumps(data, ensure_ascii=False, indent=2)
        try:  # backslashreplace would write \xNN, which is not JSON; fall back to \uNNNN escapes
            out.encode(sys.stdout.encoding or "utf-8")
        except (UnicodeEncodeError, LookupError):
            out = json.dumps(data, ensure_ascii=True, indent=2)
        print(out)
    else:
        for e in rep.errors:
            print("ERROR " + e)
        for w in rep.warnings:
            print("WARN  " + w)
        narr = info.get("narration") or {}
        print(f"RESULT {'ok' if ok else 'fail'} errors={len(rep.errors)} warnings={len(rep.warnings)} "
              f"scenes={info['scenes']} duration={info['duration']} "
              f"narration_units={narr.get('units')} narration_rate={narr.get('rate')} "
              f"narration_seconds={narr.get('seconds')} "
              f"tool_evaluation={'skipped' if args.spec_only else 'checked'}" + (" draft=yes" if args.draft else ""))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_SCRIPTS_CHECK_VIDEO_SPEC_PY_DFADF69960

# video-spec-builder/spec-mono/design.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/spec-mono/design.md")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/spec-mono/design.md" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_SPEC_MONO_DESIGN_MD_800AA6B7F8'
---
name: Spec Mono
colors:
  primary: "#000000"        # 純黑底
  on-primary: "#FFFFFF"     # 純白前景
  surface: "#0A0A0A"        # 卡片表面
  accent: "#FFFFFF"         # 單 accent · 預設純白(Grok mono)· 可覆蓋成任意 hex
typography:
  hero:
    fontFamily: Barlow Semi Condensed
    fontSize: 8rem
    fontWeight: 700
    letterSpacing: -0.03em
    textTransform: uppercase
  stat:
    fontFamily: Barlow Semi Condensed
    fontSize: 9rem
    fontWeight: 700
    letterSpacing: -0.04em
  body:
    fontFamily: Space Grotesk
    fontSize: 1.1rem
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: JetBrains Mono
    fontSize: 0.7rem
    fontWeight: 500
    letterSpacing: 0.22em
    textTransform: uppercase
  quote:
    fontFamily: Instrument Serif
    fontSize: 4rem
    fontWeight: 400
    fontStyle: italic
rounded:
  none: 0px
  sm: 2px
  md: 4px
  lg: 8px
spacing:
  sm: 8px
  md: 16px
  lg: 24px
  xl: 40px
  xxl: 64px
motion:
  energy: moderate
  easing:
    entry: "expo.out"
    exit: "power4.in"
    ambient: "sine.inOut"
  duration:
    entrance: 0.7
    hold: 2.5
    transition: 0.6
  atmosphere:
    - dot-grid
    - hairline-rules
    - registration-marks
  transition: cinematic-zoom
---

# Spec Mono

視覺語言借鑑 **SpaceX 發射頁 × xAI/Grok × X(Twitter)**。源自一套 Claude Design
產出的設計系統(原始產出歸檔在 `assets/`)。

配套檔案:
- `tokens.css` —— 可複用 CSS(變數 + spec-sheet 裝飾類 + 入場 keyframes),寫鏡頭時直接抄。
- `spec-mono-components.md` —— 69 個元件的逐個細規格（另附本機 `media.*` 一節）,做具體鏡頭時查。

## Overview

像航天任務控制檯,不像 PPT。冷靜、鋒利、工程感。資訊靠**字重懸崖、留白、
1px hairline、mono caps 註腳**說話 —— 不靠顏色堆砌、不靠陰影發光、不靠裝飾插畫。

**適合**:技術教程、產品演示、AI / 開發者向、資料密集型內容。
**不適合**:面向大眾的輕鬆 / 溫暖 / 活潑內容 —— 那類換主題,別硬套。

## Colors

純黑白底子,對比 21:1(WCAG AAA)。

- `primary #000000` —— 純黑場景底。
- `on-primary #FFFFFF` —— 純白主文字。次級文字用白色降透明度:次級 66%、註腳 42%、極弱 18%。**層級靠透明度,不靠新顏色。**
- `surface #0A0A0A` —— 卡片 / 面板表面。再抬一層用 `#141414`。
- `accent` —— **整套系統唯一的用色**。預設純白(Grok 式純單色)。可覆蓋成任意 hex(如 SpaceX 儀表綠 `#00E07A`);無論換成什麼,**一屏只允許出現一處 accent**。
- hairline 邊線:`rgba(255,255,255,0.08)` 預設 / `0.16` 強 / `0.28` 最強。
- 狀態色僅用於資料圖表:綠 `#00E07A`、紅 `#FF3333`、黃 `#FFC700`。正文 / 標題 / 裝飾一律不用。

## Typography

| 角色 | 字型 | 用途 |
|---|---|---|
| hero | Barlow Semi Condensed 700 | 海報大字 · 章節大標題 |
| stat | Barlow Semi Condensed 700 | 大數字(tabular-nums) |
| body | Space Grotesk 400 | 正文 · 中英文標題 |
| label | JetBrains Mono 500 | 編號 · 時間碼 · 任務碼 · 註腳 |
| quote | Instrument Serif 400 italic | 斜體強調字 · 引用塊 · 等式運算子 |

- 中文用 **Source Han Sans SC(思源黑體)**,字重 400 / 700 / 900。
  (注:HyperFrames 字型規範禁用 Noto Sans 拉丁族;思源黑體 = Noto Sans SC 中文變體,是本主題刻意選定的 CJK 字型,保留。)
- **字重懸崖**:只用 `400 / 600 / 700 / 800`,**跳過 500**。相鄰層級故意拉開兩檔。
- **字距**:hero / stat 大字 `-0.03 ~ -0.04em`;body `-0.025em → 0`;label mono caps `0.18 ~ 0.22em`;任務字串(`SCN-03` / `T-MINUS`)`0.32em`。
- **行高**:標題 `0.86 ~ 1.0`,正文 `1.55 ~ 1.7`。
- **招牌動作**:一句幾何 sans 裡挑 **1 個關鍵詞**換 `quote` 斜體襯線 + accent 色做強調。整句斜體只用於引用塊。

## Elevation

**全程 flat —— 0 陰影。** 任何元素都不用 box-shadow / drop-shadow。

深度只靠兩樣東西:**1px hairline 邊框** + **表面色階**(`#000000` → `#0A0A0A` → `#141414`)。
強調靠換色和字號懸崖,絕不靠發光 / 投影。

## Components

下列是常用正規化的概括。**每個元件的精確規格(描邊寬度、比例、佈局)見 `spec-mono-components.md`** —— 做具體鏡頭時查那份。複用 CSS 見 `tokens.css`。

- **卡片 / 面板**:`{surface}` 底 + 1px hairline 邊 + `rounded.lg (8px)`。可在四角貼十字針腳(`.cross`,12px 臂 · 1px 描邊)。padding 用 `spacing.xl`。
- **字幕高亮**:逐詞字幕,預設 42% 白,唸到的詞換 `{accent}` + 3px accent 底線掃入,念過的詞回純白。無底色塊。
- **大數字**:Barlow Semi Condensed · `{accent}` · tabular-nums;單位縮到 0.32em、純白、上偏。
- **引用塊**:Instrument Serif italic;一個關鍵詞換 `{accent}`;巨型左引號 opacity 0.18 當裝飾。
- **反白閃屏**:`{primary}` ↔ 純白用 `steps(1)` 瞬切,6-12 幀,**每支影片 ≤ 2 次**。
- **裝飾層(atmosphere)**:場景背景三選一 —— `dot-grid` / `hairline-rules` / `scan-lines`,一個場景最多 1 種;邊角用 `registration-marks`(十字針腳)+ mono caps 任務編號。裝飾是工程圖味,不是花邊,不疊加。
- **圖示**:Lucide 圖示集,描邊預設 1.5px(與 hairline 等重),顏色 `on-primary` 66%,被強調才 accent。

## Do's and Don'ts

**Do**
- 純黑底 + 純白字,層級靠透明度與字號懸崖。
- 一屏只用一處 accent —— 它永遠代表"此刻的焦點"。
- 1px hairline、`rounded.sm (2px)` 預設圓角、8-pt 間距柵格。
- 數字一律 `font-variant-numeric: tabular-nums`。
- 入場用 `expo.out`,位移 8-16px,每個元素都從不可見動畫進場。

**Don't**
- ❌ 不用陰影 / 發光 / 投影(0 陰影是鐵律)。
- ❌ 不用漸變 —— 唯一例外:面積圖填充 `accent 42% → 0%`。
- ❌ 不用裝飾插畫 / 手繪人物(章節封面插畫除外)。
- ❌ 一屏不出現第二處 accent 色。
- ❌ 不用 2px 描邊、不用膠囊全圓角、不用 32/48/56 這類非 8-pt 間距。
- ❌ 不用回彈(bounce)緩動 —— 唯一例外:貼紙式標籤的彈入。
- ❌ 字重不用 500(破壞對比懸崖)。
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_SPEC_MONO_DESIGN_MD_800AA6B7F8

# video-spec-builder/spec-mono/spec-mono-components.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/spec-mono/spec-mono-components.md")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/spec-mono/spec-mono-components.md" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_SPEC_MONO_SPEC_MONO_COMPONENTS_MD_E08B5788BF'
# Spec Mono · 逐元件細規格

`design.md` 是主題的品牌契約(顏色 / 字型 / 全域性規則)。本檔案是它的**配套細則** ——
69 個元件在 Spec Mono 下的精確渲染規格,提取自原始設計系統(`assets/v2/sections/`)。
本機另加的 11 個 `media.*`（實拍與照片）不在原始設計系統裡，文末〈media〉只寫本主題全域規則落到它們身上的樣子。

做某個具體鏡頭時查對應條目,照著寫 HTML/CSS/GSAP,成品才精確貼合設計意圖。
全域性規則(0 陰影 / 0 漸變 / 單 accent / 1px 描邊 / 跳過字重 500)始終適用,見 `design.md`。

元件 ID 與「內容期待」欄位見 `{{SYNC_ROOT}}/skills/video-spec-builder/references/components-catalog.md`。

---

## aroll · 出鏡疊加層

- **subtitle-highlight**：思源黑體 800 · clamp 28-56px。預設 `fg 42%`,唸到 accent,念過純白。強調**僅 3px accent 底線**(`scaleX` 入場),無底色塊。下 14% / 左右 8% padding。
- **keyword-sticker**：反白(白底 / 黑字)或卡片(`surface` 底 / 1px 強 hairline 邊),二選一。padding 14/22px · 圓角 6px · tilt ±1.5°。入場 `scale .92→1` + tilt 歸零 · 320ms spring。**同屏 ≤ 3 個,間距 ≥ 200px。**
- **concept-card**：`surface` 底 · 1px hairline + 4 角十字針腳 · 圓角 8px · padding 32/36px · 寬約 50% 畫面。標題 cn 38/800(挑一字換 serif italic)+ 28×2px accent 短分隔 + 正文 cn 16/400。底部 hairline 分隔來源註腳。**0 陰影,一卡一概念,正文 ≤ 3 行。** 入場 700ms ease-out。

## broll-hero · 重錘

- **big-type**：Barlow Semi Condensed 800 · 4K 下 180-220px。挑一字換 Instrument Serif italic + accent。chrome = 左上 idx + 右上 rule + 底刻度尺 + 時碼。主字入場 1100ms,角標延遲 280ms。
- **big-number**：數字 cond · 280-360px · accent · tabular-nums。單位 0.32em · 純白 · 上偏 0.6em。caption 28/800 + 32×2px accent 短槓。chrome = 左 finding / 右 method / 底 dashed connector。
- **pull-quote**：Instrument Serif italic · 76px。一關鍵詞換 accent,弱化句換 `fg 66%`。巨型左引號 opacity 0.18 裝飾。byline = mono caps + 36px 短槓。
- **inversion-flash**：黑 ↔ 白用 `steps(1)` 瞬切。6-12 幀(200-400ms)。**每支影片 ≤ 2 次,不連續。**

## broll-charts · 資料圖表

軸線 1px `rgba(255,255,255,.06)` hairline。數字一律 mono + tabular-nums。

- **line**：線 3px accent · round join;端點 8px、常規點 4px;末端標數字。
- **multi-line**：主線 accent 3px / 次線 70% 白 2px / 三線 35% 白 2px。**最多 3 條。**
- **bar**：預設柱 18% 白,峰值 accent;柱間距 24px;柱頂標值,頂部 2px 圓角。
- **h-bar**：標籤 / 條 / 數值三列;降序,第一名 accent;條高 18px;5% 白底打底。
- **stacked**：主項 accent 放底部錨定 / 次項 55% 白 / 三項 22% 白;柱頂標累計值。
- **area**：填充 `accent 42% → 0%`(**全系統唯一允許的漸變**);頂線 3px accent。
- **donut**：環 36px stroke · 半徑 140;中心數字 mono 800 · 56px · accent;右欄三列圖例。**≤ 4 塊。**
- **scatter**：雙軸角落注 LOW/HIGH;點大小對映第三維度;主點 accent,其餘 14% 白填。
- **heatmap**：階梯填色 < 70 走灰階、≥ 70 走 accent;格間距 4px;行列標 mono caps 14px。
- **gauge**：220° 掃角(-200°→20°);stroke 22px round,底色 10% 白;數字 72px mono 800 accent。
- **sparkline**：卡片 1px hairline · padding 22px · 圓角 6px;主數 mono 30/800 + 14px delta;迷你線 2.5px,顏色對映趨勢(綠好 / 橙糟)。
- **sankey**：節點 18px 寬矩形(accent / 62% 白);流條 bezier,寬度對映流量,accent 32% / 白 42% opacity。

## broll-flows · 流程圖

通用:節點 hairline 邊框,hot 段填 accent;箭頭 1px line + 7px 三角。

- **complex**：節點 170×108 · mono 副 + 中文 label;雙虛線導軌;hot 段同時點亮 tick / latency;重點段虛線框 + 反白標籤圈出。
- **branching**：決策點菱形 + 中心問句;YES/NO 標線上中點 mono caps;主路徑 accent。
- **decision-tree**：根 → 決策菱形 → 葉矩形;推薦葉 accent;推薦路徑全程 accent。
- **state-machine**：圓形節點 + mono caps 名;箭頭上方標事件名;自迴圈用弧線。
- **sequence**：actor 頂部矩形 + 下垂虛線生命線;實線=同步、虛線=響應/非同步;關鍵呼叫 accent。
- **swimlane**：橫泳道,左側 mono 標號 + 中文角色名;跨泳道箭頭 = 責任移交。
- **fork-join**：fork/join 用 6×20 實心 accent 條;worker 並排堆疊,數量 = 併發度。
- **loop**：4 節點環形排列(不要排成線);弧線閉環;中心寫 ∞ + 退出條件。

## broll-structure / structures2 · 結構圖

- **flow-chart**：節點 hairline → hot 實心 accent;箭頭 1px + 7px 三角;推進 900ms/步;past 線變 accent、future 透明度 0.5。
- **pyramid**：三層寬度 32/52/72%(黃金比),層間距 8px 不重疊;頂層標籤 accent。
- **funnel**：四級寬度 80→58→40→22%;末級 accent 邊框;右列 mono 數字右對齊。
- **concentric**：半徑 60/120/180/240;標籤在環頂右對齊 mono+cn 雙行;核心填 surface + accent 描邊。
- **node-graph**：邊 1px 強 hairline、不加箭頭美化;節點圓角 6px、padding 8/14;hot 節點 accent 描邊 + surface 填充。
- **spectrum(structure)**：軸 1px 強 hairline 全寬;兩極點 7px 圓 `fg 66%`;marker 14px 圓 accent。
- **tree**：上下三層(根→類→例項);直線連線,主分支 accent;層級越深矩形越小。
- **mind-map**：中心實心 accent 圓、主題字反色;一級文字 800、二級 14px;主分支均勻放射。
- **matrix-2x2**：十字 hairline 軸 + 四角象限名;點 = 色塊+標籤,重點項 accent+800;理想象限角落加 ★。
- **venn**：圓半透明填充 + hairline 描邊;主圈 accent 18%、其它白 6%;交集中心 ★ + 靈魂名詞。
- **layered-stack**：上窄下寬視錯覺(實際等高);左側 L 編號 mono 自上而下遞減;focus 層 accent 邊框。
- **hub-spoke**：中心實心 accent 圓 80px,永遠居中;6 向 spoke,重點連實線、其餘虛線。
- **grid-map**：12×6 單元格、間距 8px;色對映狀態(active accent / idle 16% 白 / error red);active 單元呼吸 pulse、錯位 delay。

## broll-thinking · 思考與組織

- **compare-table**：表頭左 mono caps 維度、右 cn 800 候選名;每行最優項 accent + ★ 字首;hairline 分隔行,**不畫豎線**。
- **swot**：2×2 等寬;S/O 走 accent(正向),W/T 中性;字母 mono 800 · 56px 當視覺錨;條目用 8px 橫槓(不用圓點)。
- **fishbone**：主幹水平、魚頭=問題在右、尾向左;6 類成因斜插,主因 accent;小刺橫向 14px。
- **timeline-row**：水平 hairline 軸等距分佈;事件卡上下交錯;關鍵事件 accent 大圓點。
- **gantt**：左列任務名 + 右側周柱;柱高 26px · 2px 圓角,關鍵里程碑 accent;表頭 W1-W10 mono caps。
- **kanban**：4 列等寬,當前列 accent 頭;卡片上 mono 標籤 / 下中文任務;列頭跟數量。
- **card-grid**：4×2 等寬等高、16px gap;卡片左上編號 + 左下標題 + 副標;推薦項整張 surface 填充 + accent 邊。

## broll-ui · UI Mock

- **terminal**：mono 字型(畫面內約 30px);`surface` 底 + hairline 邊;游標 10×18 實塊 · 1s blink · accent;打字 60ms/字元;尾部 tokens/延遲/成本註腳走 `fg 42%`。
- **chat-thread**：user 氣泡右對齊 · accent 描邊 · 透明底;AI 氣泡左對齊 · surface 填充 · 無邊;最大寬度 70%;流式末尾游標 ▍。
- **browser**：三點 + tab 行 + URL 框全部 hairline;URL 用 mono、不顯示 `https://`;CTA 用正方形 accent 按鈕;不放 favicon。
- **code-editor**：keyword=accent / string=`fg 66%` / comment=`fg 42%` italic;行號 mono `fg 42%` 右對齊;當前講解行左側 2px accent 豎條;檔案樹可選 32px 寬。
- **api-call**：左請求 / 中延遲 / 右響應三欄;POST=accent、200=green、error=red;鍵 `fg 42%`、值純白/accent;中間顯示真實毫秒數。
- **dashboard**：KPI 卡 = 巨數字 + 單位 + 標籤;焦點卡左上 accent 角標;sparkline hairline + 單 accent 高亮點;右上 accent 圓點 + LIVE caps。

## broll-abstract · 抽象兜底

- **analogy**：左=未知 / 右=熟悉,兩張完全對稱 hairline 卡;連線符 ≈ 用 serif italic 76px accent;"就像"做下方語義提示;左卡 accent 標籤強化區分。
- **black-box**：盒子用 **dashed accent 描邊**(區別於 hairline)+ 四角 bracket;`?` 84px cond accent;箭頭 hairline + 銳角三角 最強 hairline。
- **equation**：橫向居中等距;運算子 serif italic 56px accent;關鍵項 accent 邊框;頂部 EQ + hairline 註釋欄(教科書味)。
- **spectrum(abstract)**：軸 0–1 · 11 個 tick(5n 主刻度);marker 倒三角 accent + 上方 mono 標籤;左極純白 / 右極 accent meta。
- **iceberg**：水線 accent 虛線 + WATERLINE 標籤;水上實線 · accent · 標"10%";水下虛線 + 輕填充 · 灰階 · 標"90%"。
- **versus**：左右等寬 + 中豎線 + `vs` serif;同序鍵值行行對齊;左標 `fg 42%` / 右標 accent。
- **placeholder**：45° 斜條紋底(4% 白)+ 1px 強 hairline 邊 + 四角 bracket;`[ DROP HERE ]` mono caps accent;標註尺寸/時長/編碼格式。

## icons · 圖示

- 用 Lucide 圖示集(48 個精選見 catalog)。
- 描邊粗細:**預設 1.5px**(與 hairline 視覺等重);圖示自身被強調時用 2px。同屏不混用 3 檔以上。
- 顏色:預設 `fg 66%`,hover/強調才 accent。**不主動給圖示上色。**

## illustrations · 章節封面插畫

- 6 張 Open Peeps 風格場景插畫,**僅用於章節封面**(一章一張)。
- 這是「0 裝飾插畫」鐵律的唯一豁免區 —— 插畫只許出現在章節封面,正文鏡頭一律不用。
- 注:插畫**畫稿本身是內容素材,不是主題樣式** —— 本主題只規定怎麼用、何時用。主題不匹配時退回 `broll-hero.big-type` 兜底。

## media · 實拍與照片（本機新增，2026-12-18）

上游設計系統沒有這一組；以下只把 `design.md` 的全域規則套到真實畫面上，畫面本身不改色、不加濾鏡（調色由渲染端另外處理）。

- **畫面本身**：照原比例整張放入；多出來的地方用 `primary #000000` 底，或同一素材放大、模糊的底層（本主題可再壓暗一些）。不加圓角、不加陰影。
- **框**（子母畫面、拼貼格、前後對照）：1px 強 hairline、`rounded.sm`；不用粗邊框或陰影浮起。
- **標註**（圈、箭頭、引線）：1px 線，被指的那一個用 accent，其餘白色降透明度；標籤用 JetBrains Mono caps；讀數一律 tabular-nums。**一屏仍只有一處 accent。**
- **出處**：JetBrains Mono 小字、`fg 42%`，放角落；不搶畫面。
- **前後對照的分界**：1px 強 hairline 豎線，拉桿把手是 accent 小方塊。
- **定格**：停住那一下可用一格白框閃現（比照反白閃屏的 `steps(1)` 瞬切，但只閃框不閃全屏，不算進反白閃屏次數）。
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_SPEC_MONO_SPEC_MONO_COMPONENTS_MD_E08B5788BF

# video-spec-builder/spec-mono/tokens.css
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/spec-mono/tokens.css")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/spec-mono/tokens.css" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_SPEC_MONO_TOKENS_CSS_0CE96A4565'
/* ============================================================
   spec-mono · tokens.css
   视觉语言：SpaceX × Grok × X —— 纯黑 / 纯白 · 几何 sans ·
   condensed 数字 · spec-sheet 美学。
   来源：assets/v2 设计系统（Claude Design 产出）的 :root 令牌 +
   排版工具类 + spec-sheet 装饰工具类。已剔除展示页外壳样式
   （.shell / .nav / .hero / .section / .stage 等不属于主题）。
   ============================================================ */

:root {
  /* ---------- 颜色 · pure mono ---------- */
  --bg:        #000000;                 /* 纯黑底 · 太空黑 */
  --bg-card:   #0A0A0A;                 /* 卡片层 */
  --bg-elev:   #141414;                 /* 抬起层 / 嵌套 */
  --bg-flash:  #FFFFFF;                 /* 反白 cut-in（inversion-flash 专用） */

  --fg:        #FFFFFF;                 /* 纯白主前景 */
  --fg-2:      rgba(255,255,255,0.66);  /* 次级文字 */
  --fg-3:      rgba(255,255,255,0.42);  /* meta / caption */
  --fg-4:      rgba(255,255,255,0.18);  /* 极弱 / disabled */

  --line:      rgba(255,255,255,0.08);  /* hairline 边线（默认） */
  --line-2:    rgba(255,255,255,0.16);  /* 强 hairline */
  --line-3:    rgba(255,255,255,0.28);  /* 最强 hairline / 箭头 */

  /* 单 accent —— 整套系统唯一的用色变量，Tweaks 覆盖此值即可换色。
     默认纯白 = Grok 式 mono；改成 hex 即得有色 accent。 */
  --accent:    #FFFFFF;
  --accent-2:  color-mix(in oklab, var(--accent) 40%, transparent);
  --accent-3:  color-mix(in oklab, var(--accent) 14%, transparent);

  /* 状态色 · 极少使用 · 仅数据图表内 */
  --green:     #00E07A;                 /* 仪表绿 / 趋势好 */
  --red:       #FF3333;                 /* abort red / error */
  --yellow:    #FFC700;                 /* caution yellow */

  /* ---------- 字体 ---------- */
  --f-sans:    "Space Grotesk", "Inter Tight", "PingFang SC", "Noto Sans SC", -apple-system, sans-serif;
  --f-cond:    "Barlow Semi Condensed", "Oswald", "Space Grotesk", sans-serif;   /* 海报大字 / 大数字 */
  --f-mono:    "JetBrains Mono", "IBM Plex Mono", "Geist Mono", ui-monospace, monospace;
  --f-cn:      "Noto Sans SC", "PingFang SC", "HarmonyOS Sans SC", sans-serif;   /* 中文主力 */
  --f-serif:   "Instrument Serif", "Source Serif 4", "Noto Serif SC", serif;     /* 斜体强调字 / 引用 */

  /* type ramp —— 文档值 = 4K (3840×2160) 目标画布的 1/2 等比 */
  --t-display: 96px;                    /* hero · spec-sheet 大字 */
  --t-h1:      56px;                    /* 大数字 */
  --t-h2:      32px;
  --t-h3:      22px;
  --t-h4:      17px;
  --t-body:    15px;
  --t-small:   13px;
  --t-cap:     11px;
  --t-meta:    10px;

  /* 字重 —— 只用 400 / 600 / 700 / 800，跳过 500（制造对比悬崖） */
  --w-reg:   400;
  --w-mid:   600;
  --w-bold:  700;
  --w-heavy: 800;

  /* 字距 —— sans 偏紧、mono caps 偏松 */
  --ls-display: -0.03em;
  --ls-tight:   -0.018em;
  --ls-normal:  -0.005em;
  --ls-caps:     0.18em;
  --ls-meta:     0.22em;
  --ls-mission:  0.32em;                /* 任务字串 SCN-03 / T-MINUS 等极宽 */

  /* ---------- 动效 ---------- */
  --ease-out:    cubic-bezier(0.22, 1, 0.36, 1);    /* 默认（入场柔） */
  --ease-in:     cubic-bezier(0.55, 0, 1, 0.45);    /* 出场果断 */
  --ease-soft:   cubic-bezier(0.4, 0, 0.2, 1);
  --ease-spring: cubic-bezier(0.34, 1.36, 0.64, 1); /* 仅 keyword-sticker 弹入 */

  --d-1: 200ms;                         /* 微状态 hover / focus */
  --d-2: 400ms;                         /* hot 高亮态 */
  --d-3: 700ms;                         /* 卡片入场 */
  --d-4: 1100ms;                        /* hero 入场 */

  /* ---------- 圆角 —— 几何感：极小或 0 ---------- */
  --r-0: 0px;                           /* wordmark · plate */
  --r-1: 2px;                           /* 默认（SpaceX 极简） */
  --r-2: 4px;                           /* 柔化 · tag */
  --r-3: 8px;                           /* 大模块（谨慎） */

  /* ---------- 间距 —— 8-pt 栅格，跳过 32/48/56 ---------- */
  --space-1:  8px;                      /* icon · meta gap */
  --space-2: 16px;                      /* 行间 · 卡片内 */
  --space-3: 24px;                      /* 卡内段落 */
  --space-4: 40px;                      /* 组件间 */
  --space-5: 64px;                      /* 小节间 */
  --space-6: 96px;                      /* 章节间 */

  /* ---------- 描边宽度 —— 永远 1px ---------- */
  --bw: 1px;
}

/* ---------- reset + 基础排版 ---------- */
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: var(--bg); color: var(--fg); }
body {
  font-family: var(--f-sans);
  font-size: var(--t-body);
  font-weight: var(--w-reg);
  letter-spacing: var(--ls-normal);
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  font-feature-settings: "ss01", "cv11", "tnum";
}
:lang(zh), .cn { font-family: var(--f-cn); }
::selection { background: var(--accent); color: var(--bg); }

/* ---------- 排版工具类 ---------- */
.mono    { font-family: var(--f-mono); letter-spacing: 0; font-variant-ligatures: none; }
.cond    { font-family: var(--f-cond); letter-spacing: var(--ls-tight); font-feature-settings: "tnum" 1; }
.caps    { text-transform: uppercase; letter-spacing: var(--ls-caps); font-family: var(--f-mono); font-weight: var(--w-mid); }
.meta    { font-family: var(--f-mono); font-size: var(--t-meta); letter-spacing: var(--ls-meta);
           text-transform: uppercase; color: var(--fg-3); }
.mission { font-family: var(--f-mono); letter-spacing: var(--ls-mission); text-transform: uppercase; }
.serif   { font-family: var(--f-serif); font-weight: var(--w-reg); font-style: italic; }
.big-num { font-family: var(--f-cond); font-weight: var(--w-bold); line-height: 0.86;
           letter-spacing: -0.04em; font-variant-numeric: tabular-nums; font-feature-settings: "tnum" 1; }
.t-minus { font-family: var(--f-cond); font-weight: var(--w-bold); letter-spacing: -0.03em;
           line-height: 0.9; font-variant-numeric: tabular-nums; }

/* ============================================================
   spec-sheet 装饰工具类（装饰层 · 受 showDeco 控制）
   ============================================================ */

/* 四角十字针脚 —— 卡片 / 框的角标 */
.cross { position: absolute; width: 12px; height: 12px; color: var(--accent); pointer-events: none; }
.cross::before, .cross::after { content: ""; position: absolute; background: currentColor; }
.cross::before { left: 5px; top: 0; width: 1px; height: 100%; }
.cross::after  { top: 5px; left: 0; width: 100%; height: 1px; }
.cross--tl { top: -6px; left: -6px; }
.cross--tr { top: -6px; right: -6px; }
.cross--bl { bottom: -6px; left: -6px; }
.cross--br { bottom: -6px; right: -6px; }

/* 刻度尺 —— 信号 / 时码感的底栏装饰 */
.tick-rule { display: flex; gap: 4px; align-items: flex-end; height: 14px; }
.tick-rule i { display: block; width: 1px; background: var(--fg-3); opacity: 0.5; }
.tick-rule i:nth-child(5n+1) { height: 14px; opacity: 1; }
.tick-rule i:nth-child(5n+2), .tick-rule i:nth-child(5n+3),
.tick-rule i:nth-child(5n+4), .tick-rule i:nth-child(5n+5) { height: 7px; }

/* 编号前缀 —— accent 短杠 + mono caps */
.idx { font-family: var(--f-mono); font-size: var(--t-cap); letter-spacing: var(--ls-mission);
       color: var(--fg-3); text-transform: uppercase; display: inline-flex; align-items: center; gap: 10px; }
.idx::before { content: ""; width: 22px; height: 1px; background: var(--accent); }

/* eyebrow —— 章节小标，accent 圆点引导 */
.eyebrow { font-family: var(--f-mono); font-size: var(--t-cap); letter-spacing: var(--ls-mission);
           text-transform: uppercase; color: var(--accent); display: inline-flex; align-items: center; gap: 8px; }
.eyebrow::before { content: "●"; font-size: 8px; }

/* 居中分隔标签 —— 文字两侧 hairline 延伸 */
.rule-label { display: flex; align-items: center; gap: 12px; font-family: var(--f-mono);
              font-size: var(--t-cap); letter-spacing: var(--ls-caps); color: var(--fg-3); }
.rule-label::before, .rule-label::after { content: ""; flex: 1; height: 1px; background: var(--line); }

/* spec-sheet 信息行 —— 仿 SpaceX 发射页 */
.spec-row { display: flex; align-items: center; gap: 14px; font-family: var(--f-mono);
            font-size: var(--t-cap); letter-spacing: var(--ls-mission); color: var(--fg-3);
            text-transform: uppercase; }
.spec-row b { color: var(--fg); font-weight: var(--w-mid); }
.spec-row .accent { color: var(--accent); }

/* 坐标块 —— 32°N 117°E 类装饰 */
.coord { font-family: var(--f-mono); font-size: var(--t-cap); letter-spacing: var(--ls-caps);
         color: var(--fg-3); text-transform: uppercase; }

/* 术语方括号 —— [KEYWORD] */
.bracket::before { content: "["; color: var(--accent); margin-right: 6px; }
.bracket::after  { content: "]"; color: var(--accent); margin-left: 6px; }

/* accent 下划高亮 —— 文字底部 12% 实色衬底 */
.under-accent { background-image: linear-gradient(to bottom, transparent 88%, var(--accent) 88%, var(--accent) 100%);
                background-repeat: no-repeat; padding: 0 2px; }

/* 呼吸点 —— LIVE 状态指示 */
.dot-pulse { position: relative; width: 8px; height: 8px; border-radius: 50%; background: var(--accent); }
.dot-pulse::after { content: ""; position: absolute; inset: -4px; border-radius: 50%;
                    border: 1px solid var(--accent); animation: dot-pulse 2.4s ease-out infinite; opacity: 0; }
@keyframes dot-pulse {
  0%   { transform: scale(0.6); opacity: 0.8; }
  100% { transform: scale(2.0); opacity: 0; }
}

/* 键帽 */
.kbd { display: inline-flex; align-items: center; justify-content: center; min-width: 22px;
       height: 22px; padding: 0 6px; font-family: var(--f-mono); font-size: var(--t-cap);
       color: var(--fg-2); border: 1px solid var(--line-2); border-radius: var(--r-1);
       background: rgba(255,255,255,0.02); }

/* ============================================================
   场景背景纹理（装饰层 · 一个场景最多用 1 种 · 受 showDeco 控制）
   ============================================================ */
.bg-dotgrid       { background-image: radial-gradient(rgba(255,255,255,0.07) 1px, transparent 1.2px);
                    background-size: 22px 22px; }
.bg-hairline-grid { background-image:
                      linear-gradient(to right,  rgba(255,255,255,0.05) 1px, transparent 1px),
                      linear-gradient(to bottom, rgba(255,255,255,0.05) 1px, transparent 1px);
                    background-size: 44px 44px; }
.bg-scan          { background-image: repeating-linear-gradient(0deg,
                      rgba(255,255,255,0.12) 0, rgba(255,255,255,0.12) 1px,
                      transparent 1px, transparent 4px); }

/* ---------- 通用入场动画 ---------- */
@keyframes enter-up   { from { opacity: 0; transform: translateY(8px); }  to { opacity: 1; transform: translateY(0); } }
@keyframes stick-in   { from { opacity: 0; transform: scale(0.92) rotate(-1.5deg); }
                        to   { opacity: 1; transform: scale(1) rotate(0); } }
@keyframes line-in    { from { transform: scaleX(0); } to { transform: scaleX(1); } }
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_SPEC_MONO_TOKENS_CSS_0CE96A4565

# video-spec-builder/templates/video-spec-template.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/templates/video-spec-template.md")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/templates/video-spec-template.md" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_TEMPLATES_VIDEO_SPEC_TEMPLATE_MD_BBB70859EB'
---
name: video-spec-template
description: video-spec.md 的骨架模板。複製全文、把每個 [佔位符] 換成真實內容，即得一份能整段交給渲染端 AI 的影片生成腳本——9 節 script，無 frontmatter。欄位約束、規格校驗、交付前自檢見 references/spec-rules.md。
---

# Video Spec 模板

複製下面程式碼塊整段，存成專案根目錄的 `video-spec.md`。每個 `[方括號]` 是一個佔位符——把方括號連同裡面的說明文字，整個替換成你的真實內容。

填寫時要查的文件：

- 欄位約束 / 規格一致性校驗 / 交付前自檢清單 → `references/spec-rules.md`
- 分鏡表「元件」欄位填什麼 ID → `references/components-catalog.md`（照片、實拍、螢幕錄影用 `media.*`）
- 旁白語速、每鏡旁白字數怎麼算 → `references/pacing-rules.md`〈旁白語速〉
- 逐字稿 / 賣點怎麼拆成一鏡一鏡 → `references/scene-breakdown.md`

---

```
請你按照以下 script，幫我生成一條影片。以下是這條影片的 script 和詳細講解。


## 1. 影片基本盤

- 標題：[影片標題]
- 目的：[這條影片要達成什麼——讓誰記住什麼、看完去做什麼]
- 受眾：[目標觀眾是誰——職業、痛點或關注點、在什麼場景觀看]
- 觀眾熟悉度：[觀眾已經懂的術語，以及不要預設他懂的術語]
- 平臺與時長：[在哪個平臺播放、總時長多少]
- 畫面規格：[畫面比例、幀率、是否需要無聲也能看懂]
- 輸出：[檔案格式、畫質]
- 核心資訊：[一句話 takeaway，短到能當大字海報標題]
- 資訊密度：[整體是快節奏抓眼球、穩節奏講清楚、還是慢節奏沉浸，一句話說明]
- 語氣基調：[用什麼風格說話，給一兩個具體參考形象；以及明確不要的風格]


## 2. 敘事結構

- 敘事節拍：[把全片切成幾段——每段佔多少時間、各自的職責是什麼]
- 情緒曲線：[開頭、中段、收尾分別是什麼情緒，要有變化方向]
- 音畫關係：[BGM 是敘事性還是氛圍性；標出至少一處音畫錯位的地方]
- 同質化反例：[這條影片在視覺、敘事、節奏上分別不要做成什麼樣]


## 3. 表達手段

- 場景型別組合：[這條影片用哪幾種畫面手段，按出現順序列出]
- 字幕呈現：[字幕怎麼出現——整句、關鍵詞高亮、逐詞卡拉 OK，還是像寫字一樣逐字出現]
- 關鍵詞強調：[要不要畫圈、高亮、手繪標記這類強調；不要就寫不需要]
- 文字動效：[要不要打字機、動態字重這類文字動畫]
- 3D：[要不要 3D；要的話用在哪、模型從哪來]
- 轉場風格：[轉場整體怎麼處理——硬切為主還是多用花式轉場，大致比例]
- 特殊視覺：[要不要 shader 轉場、音訊反應視覺化、路徑動畫這類；要就說用在哪]
- 節奏基準：[平均每個鏡頭多少秒；旁白總字數（以檢查程式印的 narration_units 為準）]


## 4. 視覺規範

- 視覺主題：[預設名（如 Swiss Pulse；選預設時另寫「token 來源：hyperframes 的 `visual-styles.md`〈預設名〉，渲染前放進專案根 `design.md`」），或自定義主題寫 "design.md（專案根目錄）"]
- accent 色：[強調色，不改寫預設，改就給具體色值]
- 裝飾密度：[畫面裝飾偏多還是偏少]
- 元件取捨：[有沒有特別想用、或絕對不要用的元件；沒有就寫無]


## 5. 素材清單

### 已有素材

[逐項列出手頭已有的素材——旁白腳本、影片片段、真人出鏡、圖片、資料、Logo、字型、3D 模型等，每項給出具體檔案路徑；不是自己拍的另寫來源與授權]

### 待生成素材

[需要現場生成的素材——比如 TTS 旁白、字幕、摳像，每項寫清楚怎麼生成、產出到哪個檔案]

### 待搜尋素材

[需要去素材網站找的東西，每條寫清楚：去哪個平臺、搜什麼英文關鍵詞、用在哪、驗收標準是什麼。沒有就寫「無搜尋素材需求」]


## 6. 分鏡表

一個鏡頭一段，從 Scene 01 起補零編號。每個鏡頭按下面的欄位寫：

### Scene 01 · [起始秒]–[結束秒] · [這一鏡在敘事裡的角色]

- 型別：[主線講解鏡、輔助鏡、還是純過場轉場]
- 元件：[這一鏡用哪個元件，填 components-catalog.md 裡的真實元件 ID]
- 旁白文案：[這一鏡的完整旁白原文；沒有旁白就寫無]
- 屏顯文案：[螢幕上顯示的文字，可以和旁白不一樣；沒有就寫無]
- 期待內容：[這一鏡要傳達的具體內容——資料、概念、情緒還是動作]
- 期待效果：[觀眾看完這一鏡該產生什麼反應——震撼、理解、記住、共鳴]
- 畫面描述：[鏡頭裡有什麼、怎麼佈局、是否 3D、9:16 還是 16:9 怎麼適配、關鍵視覺元素；用照片或實拍時寫取景：預設保持原比例整張放入，要裁切就寫明是使用者要求的]
- 動效要點：[畫面怎麼動，用動詞描述，不寫具體毫秒和緩動引數]
- 音效描述：[有沒有音效；有就寫什麼音效、什麼時間點、音量多大；沒有寫無]
- 轉場進入：[這一鏡怎麼切入]
- 轉場離開：[這一鏡怎麼切出]
- 素材依賴：[這一鏡用到哪些具體素材；照片、實拍、錄影另寫路徑或待搜的哪一條、入出點（原片幾秒到幾秒，或整段）、速度、原音保留／靜音／壓低、第三方素材的來源與授權]

### Scene 02 · ……

[後面每個鏡頭依此類推，欄位相同]


## 7. 音訊時間軸

- 旁白：[每段旁白的起止時間、來源、音量]
- 旁白語速：[每秒幾字，只寫一個數字，再寫來源——量過就寫「實測：念了哪段、幾字幾秒」；還沒量時，真人旁白用 pacing-rules.md 的檔位預設並寫「檔位預設」，TTS 旁白寫「3.5 字/秒（來源：合成聲音預設）」；沒有旁白寫無]
- 背景音樂：[BGM 的起止時間、檔案、音量、淡入淡出；旁白出現時壓低到多少]
- 音效：[每個音效的時間點、是什麼、檔案、音量]


## 8. 參考與反例

- 正向參考：[一到三個具體參考作品，每個說清楚像在哪、又有哪一點要做得不一樣]
- 靜態參考：[海報、截圖這類靜態參考，說清楚參考它的哪一點]
- 反例：[明確不想做成的樣子——具體的影片或友商，以及討厭它哪一點]


## 9. 開放問題

[還沒定下來、需要補充或需要和使用者確認的點，逐條列出；全都定了就寫「無，spec 已完整」]
```
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_TEMPLATES_VIDEO_SPEC_TEMPLATE_MD_BBB70859EB

# video-spec-builder/tests/test_check_video_spec.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-spec-builder/tests/test_check_video_spec.py")"
cat > "{{SYNC_ROOT}}/skills/video-spec-builder/tests/test_check_video_spec.py" <<'AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_TESTS_TEST_CHECK_VIDEO_SPEC_PY_88D706EDF2'
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import check_video_spec as cvs  # noqa: E402

SCRIPT = SKILL / "scripts" / "check_video_spec.py"
EPS = 1e-6
EVAL_EXAMPLE = SKILL.parent / "video-tool-evaluation" / "references" / "example-processing-evaluation.md"


def scene(num, start, end, comp="broll-hero.big-type", kind="B-roll", narr="無",
          enter="硬切", leave="硬切", motion="標題 SLAMS 入場", extra=""):
    return f"""### Scene {num} · {start}s–{end}s · hook

- 型別：{kind}
- 元件：{comp}
- 旁白文案：{narr}
- 屏顯文案：開張
- 期待內容：店名與開幕日
- 期待效果：記住店名
- 畫面描述：置中大字，16:9
- 動效要點：{motion}
- 音效描述：無
- 轉場進入：{enter}
- 轉場離開：{leave}
- 素材依賴：無
{extra}"""


def spec(scenes=None, platform="YouTube 長影片 · 10 秒", frame="16:9 · 30fps",
         core="巷口麵包開張", audio="- 旁白：無\n- 旁白語速：5.0 字/秒（來源：檔位預設·教程型）\n- 背景音樂：0.0–10.0s\n- 音效：無",
         first="請你按照以下 script，幫我生成一條影片。", theme="Swiss Pulse"):
    scenes = scenes if scenes is not None else [scene("01", "0.0", "4.0"), scene("02", "4.0", "10.0", comp="broll-hero.big-number")]
    body = "\n".join(scenes)
    return f"""{first}

## 1. 影片基本盤

- 標題：測試
- 目的：讓路過的人記住開幕日
- 受眾：巷口上班族，早上買早餐
- 觀眾熟悉度：都懂麵包名，不懂烘焙術語
- 平臺與時長：{platform}
- 畫面規格：{frame}
- 輸出：mp4 · high
- 核心資訊：{core}
- 資訊密度：快節奏抓眼球
- 語氣基調：街坊聊天，不要廣告腔

## 2. 敘事結構

- 敘事節拍：兩拍

## 3. 表達手段

- 字幕呈現：整句

## 4. 視覺規範

- 視覺主題：{theme}

## 5. 素材清單

無

## 6. 分鏡表

{body}

## 7. 音訊時間軸

{audio}

## 8. 參考與反例

- 正向參考：無

## 9. 開放問題

無，spec 已完整
"""


def run(text):
    rep = cvs.Report()
    info = cvs.check_spec(text, cvs.load_catalog_ids(), cvs.load_template_placeholders(), rep)
    return rep, info


class CheckSpecTests(unittest.TestCase):
    def test_catalog_has_80_ids(self):
        ids = cvs.load_catalog_ids()
        self.assertEqual(len(ids), 80)
        self.assertEqual(len([i for i in ids if i.startswith("media.")]), 11)

    def test_catalog_header_counts_match_the_entries(self):
        """The counts and namespace list written in the catalog must match its entries."""
        import re
        from collections import Counter
        text = (SKILL / "references" / "components-catalog.md").read_text(encoding="utf-8")
        ids = cvs.load_catalog_ids()
        by_ns = Counter(i.split(".")[0] for i in ids)
        self.assertIn(f"description: 影片內容型別詞彙表 · {len(ids)} 個標準內容型別。", text)
        self.assertIn(f"\n{len(ids)} 個標準內容型別，", text)
        m = re.search(r"(\d+) 個 namespace（不允許自創）：\n((?:    .*\n)+)", text)
        listed = [n.strip() for n in m.group(2).replace("\n", " ").split("·") if n.strip()]
        self.assertEqual(int(m.group(1)), len(by_ns))
        self.assertEqual(sorted(listed), sorted(by_ns))
        self.assertIn(f"合計 {len(ids)} 個元件 · {len(by_ns)} 個 namespace。", text)
        tree = text.split("[元件選型決策樹]", 1)[1]
        for ns, n in by_ns.items():
            if ns in ("broll-structure", "broll-structures2"):
                self.assertIn(f"{ns}.* ({n})", tree, ns)
            else:
                self.assertIn(f"{ns}.*（{n} 個）", tree, ns)
        # the skill's own pointers repeat the total
        self.assertIn(f"{len(ids)} 個元件的目錄", (SKILL / "SKILL.md").read_text(encoding="utf-8"))

    def test_valid_spec_passes(self):
        rep, info = run(spec())
        self.assertEqual(rep.errors, [])
        self.assertEqual(info["scenes"], 2)
        self.assertEqual(info["duration"], 10.0)

    def test_bundled_example_passes(self):
        text = (SKILL / "examples" / "video-spec-spacex.md").read_text(encoding="utf-8")
        rep, info = run(text)
        self.assertEqual(rep.errors, [])
        self.assertEqual(info["scenes"], 20)
        # every Scene's narration fits at the declared rate, and the media rules hold without warnings
        self.assertEqual(info["narration"]["rate"], cvs.SYNTH_DEFAULT)  # its narration is TTS, voice not measured yet
        self.assertFalse(any("旁白" in w or "media." in w or "入出點" in w or "裁切" in w for w in rep.warnings),
                         rep.warnings)
        self.assertLessEqual(info["narration"]["seconds"], info["duration"])
        rate = info["narration"]["rate"]
        for row in info["narration"]["per_scene"]:
            # pacing-rules.md〈每鏡核對〉: 紀錄型 narration fills at most 90% of a Scene
            self.assertLessEqual(row["units"] / rate, 0.9 * row["scene_seconds"] + EPS, row)

    def test_preset_style_without_token_source_warns(self):
        rep, _ = run(spec())
        self.assertEqual(rep.errors, [])
        self.assertTrue(any("token 來源" in w and "Swiss Pulse" in w for w in rep.warnings))

    def test_preset_style_with_token_source_does_not_warn(self):
        text = spec().replace(
            "- 視覺主題：Swiss Pulse",
            "- 視覺主題：Swiss Pulse。token 來源：hyperframes 的 `visual-styles.md`〈Swiss Pulse〉，"
            "渲染前放進專案根 `design.md`")
        rep, _ = run(text)
        self.assertFalse(any("token 來源" in w for w in rep.warnings))

    def test_custom_style_without_preset_does_not_warn(self):
        text = spec().replace("- 視覺主題：Swiss Pulse", "- 視覺主題：design.md（專案根目錄）")
        rep, _ = run(text)
        self.assertFalse(any("token 來源" in w for w in rep.warnings))

    def test_unfilled_template_fails(self):
        text = (SKILL / "templates" / "video-spec-template.md").read_text(encoding="utf-8")
        body = text.split("```\n", 1)[1].rsplit("```", 1)[0]
        rep, _ = run(body)
        self.assertTrue(any("佔位符" in e for e in rep.errors))

    def test_first_line(self):
        rep, _ = run(spec(first="# 我的影片"))
        self.assertTrue(any("第一句" in e for e in rep.errors))

    def test_missing_section(self):
        rep, _ = run(spec().replace("## 8. 參考與反例", "## 參考"))
        self.assertTrue(any("缺少章節" in e and "8" in e for e in rep.errors))

    def test_invented_component_id(self):
        rep, _ = run(spec([scene("01", "0.0", "10.0", comp="transition.flash")]))
        self.assertTrue(any("transition.flash" in e for e in rep.errors))

    def test_component_without_id(self):
        rep, _ = run(spec([scene("01", "0.0", "10.0", comp="概念卡片")]))
        self.assertTrue(any("沒有任何 catalog" in e for e in rep.errors))

    def test_file_names_in_component_are_not_ids(self):
        rep, _ = run(spec([scene("01", "0.0", "10.0", comp="clip.mp4 + broll-hero.big-type")]))
        self.assertEqual(rep.errors, [])

    def test_missing_field(self):
        rep, _ = run(spec([scene("01", "0.0", "10.0").replace("- 音效描述：無\n", "")]))
        self.assertTrue(any("缺欄位「音效描述」" in e for e in rep.errors))

    def test_time_precision_and_numbering(self):
        rep, _ = run(spec([scene("1", "0.0", "4.25"), scene("02", "4.25", "10.0")]))
        self.assertTrue(any("精度" in e for e in rep.errors))
        self.assertTrue(any("編號應為 01" in e for e in rep.errors))

    def test_overlap_is_error_gap_is_warning(self):
        rep, _ = run(spec([scene("01", "0.0", "5.0"), scene("02", "4.0", "10.0")]))
        self.assertTrue(any("重疊" in e for e in rep.errors))
        rep, _ = run(spec([scene("01", "0.0", "4.0"), scene("02", "4.5", "10.0")]))
        self.assertTrue(any("空了 0.5s" in e for e in rep.errors))
        rep, _ = run(spec([scene("01", "0.0", "2.0"), scene("02", "10.0", "10.0")]))
        self.assertTrue(any("空了 8.0s" in e for e in rep.errors))
        rep, _ = run(spec([scene("01", "0.0", "4.0"), scene("02", "4.1", "10.0")]))
        self.assertEqual(rep.errors, [])
        self.assertTrue(any("空了 0.1s" in w for w in rep.warnings))

    def test_first_scene_must_start_at_zero(self):
        rep, _ = run(spec([scene("01", "1.0", "10.0")]))
        self.assertTrue(any("0.0s 開始" in e for e in rep.errors))

    def test_total_duration_mismatch(self):
        rep, _ = run(spec(platform="YouTube 長影片 · 1 分 30 秒"))
        self.assertTrue(any("相差超過 0.5s" in e for e in rep.errors))

    def test_duration_parse(self):
        self.assertEqual(cvs.parse_duration("B 站 · 180 秒"), 180)
        self.assertEqual(cvs.parse_duration("YouTube · 3 分鐘"), 180)
        self.assertEqual(cvs.parse_duration("1 分 30 秒"), 90)
        self.assertEqual(cvs.parse_duration("抖音 30s"), 30)
        self.assertIsNone(cvs.parse_duration("B 站"))

    def test_ratio_rules(self):
        rep, _ = run(spec(platform="抖音 · 10 秒", frame="16:9 · 30fps"))
        self.assertTrue(any("9:16" in e for e in rep.errors))
        rep, _ = run(spec(platform="抖音 · 10 秒", frame="9:16 · 30fps"))
        self.assertEqual(rep.errors, [])
        rep, _ = run(spec(platform="B 站 · 10 秒", frame="9:16"))
        self.assertTrue(any("16:9" in e for e in rep.errors))
        rep, _ = run(spec(platform="YouTube Shorts · 10 秒", frame="9:16"))
        self.assertEqual(rep.errors, [])
        rep, _ = run(spec(frame="30fps"))
        self.assertTrue(any("畫面比例" in e for e in rep.errors))

    def test_core_message_length(self):
        rep, _ = run(spec(core="這是一句明顯超過十二個字的核心資訊句子（20 字）"))
        self.assertTrue(any("超過 12 字" in e for e in rep.errors))
        self.assertEqual(cvs.count_core_chars("把火箭做成計程車（8 字）"), 8)

    def test_aroll_needs_full_narration(self):
        rep, _ = run(spec([scene("01", "0.0", "10.0", comp="aroll.subtitle-highlight", kind="A-roll", narr="今天要講……")]))
        self.assertTrue(any("A-roll" in e for e in rep.errors))

    def test_motion_parameters_rejected(self):
        rep, _ = run(spec([scene("01", "0.0", "10.0", motion="y 30→0, 700ms ease power3.out")]))
        self.assertTrue(any("動畫參數" in e for e in rep.errors))

    def test_flash_limits(self):
        many = [scene("01", "0.0", "2.0", leave="反白閃屏"), scene("02", "2.0", "4.0", leave="反白閃屏"),
                scene("03", "4.0", "10.0", enter="反白閃屏", leave="反白閃屏")]
        rep, _ = run(spec(many))
        self.assertTrue(any("上限 2 次" in e for e in rep.errors))
        close = [scene("01", "0.0", "2.0", leave="反白閃屏"), scene("02", "2.0", "5.0", enter="反白閃屏", leave="反白閃屏"),
                 scene("03", "5.0", "10.0", enter="反白閃屏")]
        rep, _ = run(spec(close))
        self.assertTrue(any("至少要 8s" in e for e in rep.errors))
        ok = [scene("01", "0.0", "1.0", leave="反白閃屏"), scene("02", "1.0", "9.5", enter="反白閃屏", leave="硬切（不用反白閃屏）"),
              scene("03", "9.5", "10.0", comp="broll-hero.inversion-flash")]
        rep, _ = run(spec(ok))
        self.assertEqual(rep.errors, [])

    def test_tts_needs_gender(self):
        rep, _ = run(spec(audio="- 旁白：TTS 生成\n- 背景音樂：無\n- 音效：無"))
        self.assertTrue(any("男聲或女聲" in e for e in rep.errors))
        rep, _ = run(spec(audio="- 旁白：TTS 女聲，`voice-reply --use narration --voice-gender female`\n- 背景音樂：無\n- 音效：無"))
        self.assertEqual(rep.errors, [])

    def test_pending_mark_beside_content_is_a_warning(self):
        rep, _ = run(spec(core="巷口麵包開張 [待使用者確認]"))
        self.assertEqual(rep.errors, [])
        self.assertTrue(any("待使用者確認" in w and "1 處" in w for w in rep.warnings))

    def test_cell_that_is_only_a_pending_mark_blocks_delivery(self):
        for text, where in (
                (spec(core="[待補充]"), "核心資訊"),
                (spec(core="**[待使用者確認]**。"), "核心資訊"),
                (spec(theme="[待補充]"), "視覺主題"),
                (self.one(comp="[待補充]"), "元件"),
                (self.one(narr="[待補充]"), "旁白文案"),
                (spec([scene("01", "0.0", "10.0").replace("- 素材依賴：無", "- 素材依賴：[待補充素材]")]), "素材依賴")):
            rep, _ = run(text)
            self.assertTrue(any(where in e and "待補標記" in e for e in rep.errors), where)
            rep = cvs.Report()
            cvs.check_spec(text, cvs.load_catalog_ids(), cvs.load_template_placeholders(), rep, draft=True)
            self.assertEqual(rep.errors, [], where)
            self.assertTrue(any(where in w and "--draft" in w for w in rep.warnings), where)

    def test_pending_aroll_narration_is_reported_once(self):
        rep, _ = run(self.one(comp="aroll.subtitle-highlight", kind="A-roll", narr="[待補充]"))
        self.assertEqual(len(rep.errors), 1, rep.errors)

    def test_dash_counts_as_empty(self):
        for dash in ("-", "—", "–", "－", "--"):
            rep, _ = run(spec(core=dash))
            self.assertTrue(any("核心資訊" in e and "空的" in e for e in rep.errors), dash)
            rep, _ = run(spec([scene("01", "0.0", "10.0").replace("- 音效描述：無", f"- 音效描述：{dash}")]))
            self.assertTrue(any("音效描述」是空的" in e for e in rep.errors), dash)
        rep, _ = run(spec(theme="-"))
        self.assertTrue(any("視覺主題」是空的" in e for e in rep.errors))

    def test_missing_basic_rows_fail(self):
        self.assertEqual(cvs.load_basic_fields(), cvs.BASIC_FIELDS)
        self.assertEqual(cvs.load_basic_fields(Path("/nonexistent/template.md")), cvs.BASIC_FIELDS)
        for name in cvs.BASIC_FIELDS:
            lines = [ln for ln in spec().splitlines() if not ln.startswith(f"- {name}：")]
            rep, _ = run("\n".join(lines))
            self.assertTrue(any(f"§ 1 缺「{name}」" in e for e in rep.errors), name)
        rep, _ = run(spec().replace("- 平臺與時長：", "- 平台與時長："))
        self.assertEqual(rep.errors, [])

    def test_duration_missing_or_range_fails(self):
        rep, _ = run(spec(platform="B 站"))
        self.assertTrue(any("沒有寫時長" in e for e in rep.errors))
        for platform in ("抖音 · 30-60 秒", "抖音 · 30～60 秒", "抖音 · 1 到 2 分鐘", "抖音 · 30 秒至 60 秒"):
            rep, _ = run(spec(platform=platform, frame="9:16"))
            self.assertTrue(any("範圍" in e for e in rep.errors), platform)
            self.assertFalse(any("相差超過" in e for e in rep.errors), platform)

    def test_theme_field_decides_the_preset(self):
        src = "token 來源：hyperframes 的 `visual-styles.md`〈{}〉，渲染前放進專案根 `design.md`"
        for name in ("ShadowCut", "Shadow-Cut", "Shadow  Cut", "**Shadow** Cut", "shadow cut", "Ｓhadow Ｃut"):
            rep, _ = run(spec(theme=name))
            self.assertEqual(rep.errors, [], name)
            self.assertTrue(any("Shadow Cut 卻沒寫 token 來源" in w for w in rep.warnings), name)
            rep, _ = run(spec(theme=name + "。" + src.format("Shadow Cut")))
            self.assertFalse(any("token 來源" in w for w in rep.warnings), name)
        # the source may sit on its own row, and under a 主題／theme label
        for label in ("視覺主題", "主題", "theme", "Theme"):
            text = spec().replace("- 視覺主題：Swiss Pulse", f"- {label}：Swiss Pulse\n- " + src.format("Swiss Pulse"))
            rep, _ = run(text)
            self.assertEqual(rep.errors, [], label)
            self.assertFalse(any("token 來源" in w for w in rep.warnings), label)

    def test_custom_theme_that_mentions_a_preset_does_not_warn(self):
        text = spec(theme="design.md（專案根目錄）").replace(
            "## 5.", "- 裝飾密度：比 Swiss Pulse 再少一點，不要像 Shadow Cut 那麼暗\n\n## 5.")
        rep, _ = run(text)
        self.assertEqual(rep.errors, [])
        self.assertFalse(any("token" in w or "預設" in w for w in rep.warnings), rep.warnings)
        rep, _ = run(spec(theme="自定義主題 design.md，留白參考 Swiss Pulse"))
        self.assertFalse(any("token" in w for w in rep.warnings), rep.warnings)

    def test_token_source_must_match_preset_and_name_design_md(self):
        rep, _ = run(spec(theme="Swiss Pulse。token 來源：hyperframes 的 visual-styles.md〈Soft Signal〉，渲染前放進專案根 design.md"))
        self.assertTrue(any("Swiss Pulse" in e and "Soft Signal" in e and "不一致" in e for e in rep.errors))
        rep, _ = run(spec(theme="Swiss Pulse。token 來源：hyperframes 的 visual-styles.md〈Swiss Pulse〉"))
        self.assertEqual(rep.errors, [])
        self.assertTrue(any("design.md" in w and "沒寫渲染前" in w for w in rep.warnings))
        rep, _ = run(spec(theme="Swiss Pulse（風格說明見 visual-styles.md）"))
        self.assertTrue(any("哪一段" in w for w in rep.warnings))
        # visual-styles.md mentioned elsewhere in § 4 is not a source for this preset
        text = spec().replace("## 5.", "- 元件取捨：無（design.md 格式範本可看 visual-styles.md）\n\n## 5.")
        rep, _ = run(text)
        self.assertTrue(any("哪一段" in w for w in rep.warnings), rep.warnings)

    def test_theme_missing_or_unclear(self):
        rep, _ = run(spec().replace("- 視覺主題：Swiss Pulse\n", ""))
        self.assertTrue(any("§ 4 缺「視覺主題」" in e for e in rep.errors))
        rep, _ = run(spec(theme="科技感"))
        self.assertEqual(rep.errors, [])
        self.assertTrue(any("看不出" in w for w in rep.warnings))

    def test_flash_written_only_in_description_counts(self):
        def body(n, field="畫面描述"):
            return [scene(f"{i:02d}", f"{(i - 1) * 10}.0", f"{i * 10}.0").replace(
                f"- {field}：", f"- {field}：中段一次反白閃屏，") if i <= n else
                scene(f"{i:02d}", f"{(i - 1) * 10}.0", f"{i * 10}.0") for i in range(1, 5)]
        for field in ("畫面描述", "動效要點"):
            rep, _ = run(spec(body(3, field), platform="B 站 · 40 秒"))
            self.assertTrue(any("上限 2 次" in e for e in rep.errors), field)
            rep, _ = run(spec(body(2, field), platform="B 站 · 40 秒"))
            self.assertEqual(rep.errors, [], field)
        # describing the flash that is already on this scene's transition is the same flash
        both = [scene("01", "0.0", "2.0", leave="反白閃屏").replace("- 畫面描述：", "- 畫面描述：第 1 次反白閃屏（剩 1 次），"),
                scene("02", "2.0", "12.0", enter="反白閃屏", leave="反白閃屏").replace("- 畫面描述：", "- 畫面描述：第 2 次反白閃屏（剩 0 次），"),
                scene("03", "12.0", "20.0", enter="反白閃屏")]
        rep, _ = run(spec(both, platform="B 站 · 20 秒"))
        self.assertEqual(rep.errors, [])
        rep, _ = run(spec(body(4), platform="B 站 · 40 秒").replace("中段一次反白閃屏", "不用反白閃屏"))
        self.assertEqual(rep.errors, [])

    def test_free_text_beside_a_valid_component_warns(self):
        rep, _ = run(spec([scene("01", "0.0", "5.0", comp="broll-hero.big-type + 自創粒子牆"),
                           scene("02", "5.0", "10.0", comp="自創粒子牆 + broll-hero.big-number")]))
        self.assertEqual(rep.errors, [])
        hits = [w for w in rep.warnings if "自創粒子牆" in w]
        self.assertEqual(len(hits), 1)
        self.assertIn("共 2 鏡", hits[0])
        for comp in ("broll-hero.big-type（呼應 Scene 03）", "clip.mp4 + broll-hero.big-type",
                     "assets/logo.ai + https://example.com/a.b + broll-hero.big-type",
                     "aroll.subtitle-highlight/aroll.keyword-sticker", "`broll-hero.big-type`"):
            rep, _ = run(self.one(comp=comp))
            self.assertFalse(any("catalog 以外" in w for w in rep.warnings), comp)

    def test_ratio_mismatch_needs_an_explicit_note(self):
        rep, _ = run(spec(platform="抖音 · 10 秒", frame="16:9"))
        self.assertTrue(any("9:16" in e and "刻意" in e for e in rep.errors))
        rep, _ = run(spec(platform="抖音 · 10 秒", frame="16:9（刻意做橫式版本，不做 9:16）"))
        self.assertEqual(rep.errors, [])
        self.assertTrue(any("刻意" in w and "放行" in w for w in rep.warnings))
        rep, _ = run(spec(platform="抖音 · 10 秒", frame="9:16，另出 16:9"))
        self.assertEqual(rep.errors, [])
        self.assertTrue(any("不只一種比例" in w for w in rep.warnings))
        rep, _ = run(spec(platform="抖音 · 10 秒", frame="不做 9:16"))
        self.assertTrue(any("只寫了不做的比例" in e for e in rep.errors))

    def test_platform_list(self):
        vertical = ("IG 限動", "IG Reels", "Instagram Reels", "Reels", "IG 限時動態", "IG Stories", "快手", "Kuaishou",
                    "YouTube Shorts", "YT Shorts", "Shorts", "YouTube Short", "短影音", "短影片", "TikTok", "小紅書",
                    "影片號", "FB Reels", "Ｒeels")
        for name in vertical:
            rep, _ = run(spec(platform=f"{name} · 10 秒", frame="16:9"))
            self.assertTrue(any("必須 9:16" in e for e in rep.errors), name)
            rep, _ = run(spec(platform=f"{name} · 10 秒", frame="9:16"))
            self.assertEqual(rep.errors, [], name)
            self.assertFalse(any("不認得" in w for w in rep.warnings), name)
        for name in ("YouTube", "YT 長影片", "B 站", "bilibili", "發表會大螢幕"):
            rep, _ = run(spec(platform=f"{name} · 10 秒", frame="9:16"))
            self.assertTrue(any("必須 16:9" in e for e in rep.errors), name)
        for name in ("IG", "Instagram", "Facebook 粉專", "Threads"):
            rep, _ = run(spec(platform=f"{name} · 10 秒", frame="1:1"))
            self.assertEqual(rep.errors, [], name)
            self.assertTrue(any("沒檢查比例" in w and "Reels" in w for w in rep.warnings), name)
        rep, _ = run(spec(platform="產品官網 · 10 秒", frame="9:16"))
        self.assertEqual(rep.errors, [])
        self.assertTrue(any("通常是 16:9" in w for w in rep.warnings))
        rep, _ = run(spec(platform="產品官網 · 10 秒", frame="16:9"))
        self.assertFalse(any("16:9" in w for w in rep.warnings))
        for name in ("Vimeo", "捷運月臺電視", "Dcard"):
            rep, _ = run(spec(platform=f"{name} · 10 秒", frame="9:16"))
            self.assertEqual(rep.errors, [], name)
            self.assertTrue(any("不認得這個平臺" in w and name.lower() in w.lower() for w in rep.warnings), name)

    def test_tts_gender_must_be_decided(self):
        tail = "\n- 背景音樂：無\n- 音效：無"
        for line in ("TTS，男聲或女聲待定", "TTS（女聲／男聲 待確認）", "AI 配音，男聲還是女聲還沒決定", "TTS，性別：待定",
                     "TTS，`voice-reply --use narration --voice-gender female|male`", "TTS，男聲或女聲 [待使用者確認]",
                     "TTS，voice-reply --voice-gender <待定>"):
            rep, _ = run(spec(audio="- 旁白：" + line + tail))
            self.assertTrue(any("還沒決定" in e for e in rep.errors), line)
        for line in ("TTS 男聲，`voice-reply --use narration --voice-gender male`",
                     "TTS：主持人女聲、來賓男聲，都走 voice-reply --use narration",
                     "TTS，voice-reply --use narration --voice-gender female",
                     "TTS：男聲、女聲各一段，尚未錄音，走 voice-reply --use narration"):
            rep, _ = run(spec(audio="- 旁白：" + line + tail))
            self.assertEqual(rep.errors, [], line)

    def test_scene_breakdown_examples_use_the_checked_layout(self):
        """The layout and the 8-scene example in scene-breakdown.md must be what the checker reads."""
        text = (SKILL / "references" / "scene-breakdown.md").read_text(encoding="utf-8")
        block = text.split("[8 Scene 完整拆解]", 1)[1].split("```", 2)[1]
        scenes = ["### " + s for s in block.split("### ")[1:]]
        self.assertEqual(len(scenes), 8)
        rep, info = run(spec(scenes, platform="YouTube · 30 秒"))
        self.assertEqual(rep.errors, [])
        self.assertEqual((info["scenes"], info["duration"]), (8, 30.0))
        self.assertFalse(any("念得完" in w or "旁白" in w for w in rep.warnings), rep.warnings)
        self.assertIn(f"共 {info['narration']['units']} 字", text)
        for row in info["narration"]["per_scene"]:  # 教程型: at most 90% of each Scene
            self.assertLessEqual(row["units"] / info["narration"]["rate"], 0.9 * row["scene_seconds"] + EPS, row)
        self.assertFalse(any("入出點" in w for w in rep.warnings), rep.warnings)  # Scene 07 speaker-cutout: 整段
        layout = text.split("[Scene 排版]", 1)[1].split("```", 2)[1]
        for name in cvs.SCENE_FIELDS:
            self.assertIn(f"\n- {name}：", layout, name)
        self.assertRegex(layout, r"### Scene XX · ")

    def test_template_scene_fields_match_the_checker(self):
        body = (SKILL / "templates" / "video-spec-template.md").read_text(encoding="utf-8")
        for name in cvs.SCENE_FIELDS:
            self.assertIn(f"\n- {name}：", body, name)

    # --- regressions found in review ---

    def one(self, **kw):
        return spec([scene("01", "0.0", "10.0", **kw)])

    def test_duration_written_twice_is_not_summed(self):
        self.assertEqual(cvs.parse_duration("B 站 · 90 秒（1 分 30 秒）"), 90)
        self.assertEqual(cvs.parse_duration("YouTube 長影片 · 3 分鐘（180 秒）"), 180)
        self.assertEqual(cvs.parse_duration("B 站 · 1m30s"), 90)
        self.assertEqual(cvs.parse_duration("B 站 · 1 分半"), 90)
        self.assertEqual(cvs.parse_duration("B 站 · 1:30"), 90)
        self.assertEqual(cvs.parse_duration("抖音 · 0:30"), 30)
        self.assertEqual(cvs.parse_duration("抖音 · ３０ 秒"), 30)
        self.assertEqual(cvs.parse_duration("YouTube Shorts 30 秒"), 30)
        self.assertEqual(cvs.parse_duration("IG 限動 · 15 秒"), 15)
        self.assertIsNone(cvs.parse_duration("抖音 9:16"))
        self.assertIsNone(cvs.parse_duration("抖音 · 30-60 秒"))
        rep, _ = run(spec(platform="B 站 · 10 秒（0 分 10 秒）"))
        self.assertEqual(rep.errors, [])
        rep, _ = run(spec(platform="B 站 · 1:30"))
        self.assertTrue(any("相差超過 0.5s" in e for e in rep.errors))

    def test_ratio_variants(self):
        for platform in ("YouTube Short · 10 秒", "YouTube 短影音 · 10 秒"):
            rep, _ = run(spec(platform=platform, frame="9:16"))
            self.assertEqual(rep.errors, [], platform)
        rep, _ = run(spec(platform="YouTube Short · 10 秒", frame="16:9"))
        self.assertTrue(any("9:16" in e for e in rep.errors))
        rep, _ = run(spec(platform="抖音 · 10 秒", frame="９：１６ · 30fps"))
        self.assertEqual(rep.errors, [])
        rep, _ = run(spec(platform="Ｂ站 · 10 秒", frame="9:16"))
        self.assertTrue(any("16:9" in e for e in rep.errors))
        for platform in ("LinkedIn · 10 秒", "X · 10 秒", "LinkedIn / X · 10 秒"):
            rep, _ = run(spec(platform=platform, frame="9:16"))
            self.assertTrue(any("1:1 或 16:9" in e for e in rep.errors), platform)
            rep, _ = run(spec(platform=platform, frame="1:1"))
            self.assertEqual(rep.errors, [], platform)
        rep, _ = run(spec(platform="抖音 x 3 支 · 10 秒", frame="9:16"))
        self.assertEqual(rep.errors, [])
        rep, _ = run(spec(platform="抖音 · 10 秒", frame="16:9（不做 9:16）"))
        self.assertTrue(any("必須 9:16" in e for e in rep.errors))

    def test_empty_basic_fields_fail(self):
        rep, _ = run(spec(frame=""))
        self.assertTrue(any("畫面規格" in e and "空的" in e for e in rep.errors))
        rep, _ = run(spec(core=""))
        self.assertTrue(any("核心資訊" in e and "空的" in e for e in rep.errors))
        rep, _ = run(spec().replace("- 標題：測試", "- 標題："))
        self.assertTrue(any("標題" in e and "空的" in e for e in rep.errors))

    def test_aroll_variants(self):
        for kind, narr in (("A-roll", "無。"), ("A-roll", "今天要講…"), ("A-roll", "今天要講⋯⋯"),
                           ("A roll", "無"), ("A－roll（主線講解）", "無"), ("主線講解鏡", "無")):
            rep, _ = run(self.one(comp="aroll.subtitle-highlight", kind=kind, narr=narr))
            self.assertTrue(any("A-roll" in e for e in rep.errors), (kind, narr))
        rep, _ = run(self.one(comp="aroll.subtitle-highlight", kind="A-roll", narr="今天巷口麵包店開張。"))
        self.assertEqual(rep.errors, [])

    def test_motion_parameter_variants(self):
        for motion in ("淡入 700 毫秒", "滑入 easeOutCubic", "滑入 ease out"):
            rep, _ = run(self.one(motion=motion))
            self.assertTrue(any("動畫參數" in e for e in rep.errors), motion)
        rep, _ = run(self.one(motion="引線 DRAWS（錯開 0.3s）"))
        self.assertEqual(rep.errors, [])

    def test_flash_negation(self):
        def three(txt):
            return spec([scene("01", "0.0", "2.0", leave=txt), scene("02", "2.0", "4.0", leave=txt),
                         scene("03", "4.0", "10.0", leave=txt)])
        for txt in ("非常快的反白閃屏", "無縫接反白閃屏", "不用硬切改反白閃屏", "反白閃一下", "inversion flash"):
            rep, _ = run(three(txt))
            self.assertTrue(any("上限 2 次" in e for e in rep.errors), txt)
        for txt in ("硬切，不加反白閃屏", "硬切（反白閃屏：無）", "硬切，不用任何反白閃屏", "硬切（無反白閃屏）"):
            rep, _ = run(three(txt))
            self.assertEqual(rep.errors, [], txt)

    def test_standalone_flash_scene_is_one_flash(self):
        rep, _ = run(spec([
            scene("01", "0.0", "5.0", leave="反白閃屏"),
            scene("02", "5.0", "5.4", comp="broll-hero.inversion-flash", kind="轉場", enter="反白閃屏", leave="反白閃屏"),
            scene("03", "5.4", "10.0", enter="反白閃屏")]))
        self.assertEqual(rep.errors, [])
        rep, _ = run(spec([
            scene("01", "0.0", "5.0", comp="broll-hero.big-type + broll-hero.inversion-flash", leave="反白閃屏"),
            scene("02", "5.0", "10.0")]))
        self.assertTrue(any("至少要 8s" in e for e in rep.errors))

    def test_flash_gap_of_exactly_8s_passes(self):
        rep, _ = run(spec(platform="B 站 · 12 秒", scenes=[
            scene("01", "0.0", "2.1", leave="反白閃屏"), scene("02", "2.1", "10.1", leave="反白閃屏"),
            scene("03", "10.1", "12.0")]))
        self.assertEqual(rep.errors, [])

    def test_component_after_slash_is_checked(self):
        rep, _ = run(self.one(comp="broll-hero.big-type/fake.invented"))
        self.assertTrue(any("fake.invented" in e for e in rep.errors))
        rep, _ = run(self.one(comp="aroll.subtitle-highlight/aroll.keyword-sticker"))
        self.assertEqual(rep.errors, [])
        rep, _ = run(self.one(comp="assets/logo.ai + https://example.com/a.b + broll-hero.big-type"))
        self.assertEqual(rep.errors, [])

    def test_scene_heading_variants(self):
        base = [scene("01", "0.0", "4.0"), scene("02", "4.0", "10.0")]
        for bad in ("### scene", "###Scene", "#### Scene", "## Scene"):
            rep, _ = run(spec([base[0], base[1].replace("### Scene", bad)]))
            self.assertTrue(any("標題格式不對" in e for e in rep.errors), bad)
        dropped = [scene("01", "0.0", "10.0"), scene("02", "10.0", "20.0").replace("### Scene", "### scene")]
        rep, _ = run(spec(dropped))
        self.assertTrue(any("標題格式不對" in e for e in rep.errors))
        for old, new in (("·", "‧"), ("0.0s–10.0s", "0.0 秒–10.0 秒"), ("–", "至"), ("0.0s–10.0s", "０.０s－１０.０s")):
            rep, info = run(spec([scene("01", "0.0", "10.0").replace(old, new)]))
            self.assertEqual(rep.errors, [], new)
            self.assertEqual(info["duration"], 10.0)

    def test_nested_and_bold_fields(self):
        text = scene("01", "0.0", "10.0").replace("- 音效描述：無", "- 音效描述：\n  - 0.5s：whoosh.wav\n  - 2.0s：pop.wav")
        rep, _ = run(spec([text]))
        self.assertEqual(rep.errors, [])
        rep, _ = run(spec([scene("01", "0.0", "10.0").replace("- 型別：", "- **型別**：")]))
        self.assertEqual(rep.errors, [])
        rep, _ = run(spec([scene("01", "0.0", "10.0").replace("- 音效描述：無", "- 音效描述：")]))
        self.assertTrue(any("音效描述」是空的" in e for e in rep.errors))

    def test_negated_tts_needs_no_gender(self):
        rep, _ = run(spec(audio="- 旁白：真人錄音，不用 TTS\n- 背景音樂：無\n- 音效：無"))
        self.assertEqual(rep.errors, [])

    def test_bom_and_duplicate_sections(self):
        rep, _ = run("\ufeff" + spec())
        self.assertEqual(rep.errors, [])
        rep, _ = run(spec() + "\n## 6. 分鏡表\n\n" + scene("03", "10.0", "99.0"))
        self.assertTrue(any("章節編號重複" in e for e in rep.errors))


    # --- second review: false passes, false blocks, reading time, material paths ---

    def test_negated_intent_does_not_unlock_a_ratio_mismatch(self):
        for frame in ("16:9（不是刻意）", "16:9，並非刻意做橫式", "16:9（非刻意）", "16:9 沒有刻意", "16:9 unintentional"):
            rep, _ = run(spec(platform="抖音 · 10 秒", frame=frame))
            self.assertTrue(any("必須 9:16" in e for e in rep.errors), frame)
        rep, _ = run(spec(platform="抖音（不是刻意選的）· 10 秒", frame="16:9"))
        self.assertTrue(any("必須 9:16" in e for e in rep.errors))
        rep, _ = run(spec(platform="抖音 · 10 秒", frame="16:9（刻意做橫式版本）"))
        self.assertEqual(rep.errors, [])

    def test_negated_or_mixed_platforms(self):
        for platform in ("YouTube（非 Shorts）· 10 秒", "不是抖音，是 YouTube · 10 秒"):
            rep, _ = run(spec(platform=platform, frame="16:9"))
            self.assertEqual(rep.errors, [], platform)
            rep, _ = run(spec(platform=platform, frame="9:16"))
            self.assertTrue(any("必須 16:9" in e for e in rep.errors), platform)
        for platform in ("YouTube · 10 秒（另剪 Shorts）", "抖音 + YouTube · 10 秒"):
            rep, _ = run(spec(platform=platform, frame="16:9"))
            self.assertEqual(rep.errors, [], platform)
            self.assertTrue(any("不同版型" in w for w in rep.warnings), platform)
        for platform in ("YouTube 短影音 · 10 秒", "YT Shorts · 10 秒", "Tik Tok · 10 秒"):
            rep, _ = run(spec(platform=platform, frame="16:9"))
            self.assertTrue(any("必須 9:16" in e for e in rep.errors), platform)

    def test_tts_gender_wording(self):
        tail = "\n- 背景音樂：無\n- 音效：無"
        for line in ("TTS female", "TTS，female voice，voice-reply --use narration", "AI 配音，女生聲音", "TTS 女性旁白",
                     "TTS 男聲，旁白稿待確認", "TTS 女聲，語速待定"):
            rep, _ = run(spec(audio="- 旁白：" + line + tail))
            self.assertEqual(rep.errors, [], line)
        for line in ("TTS 女聲待定", "TTS 女聲（待使用者確認）", "TTS，女聲 [待使用者確認]", "TTS，男女聲都可以",
                     "TTS 旁白，性別不拘", "TTS 由男聲或女聲待王老師決定"):
            rep, _ = run(spec(audio="- 旁白：" + line + tail))
            self.assertTrue(any("還沒決定" in e for e in rep.errors), line)
        for line in ("TTS，旁白面向女性觀眾", "TTS，講男性保養", "文字轉語音，聲音待定", "語音合成（未定男女）",
                     "voice-reply --use narration（聲音待定）"):
            rep, _ = run(spec(audio="- 旁白：" + line + tail))
            self.assertTrue(any("男聲或女聲" in e for e in rep.errors), line)

    def test_conflicting_duplicate_rows_fail(self):
        rep, _ = run(spec().replace("- 畫面規格：", "- 平臺與時長：抖音 · 60 秒\n- 畫面規格："))
        self.assertTrue(any("平臺與時長" in e and "不只一行" in e for e in rep.errors))
        rep, _ = run(spec().replace("- 視覺主題：Swiss Pulse", "- 視覺主題：Swiss Pulse\n- 視覺主題：Shadow Cut"))
        self.assertTrue(any("視覺主題" in e and "不只一行" in e for e in rep.errors))
        rep, _ = run(spec([scene("01", "0.0", "10.0").replace("- 音效描述：無", "- 音效描述：無\n- 元件：fake.thing")]))
        self.assertTrue(any("元件" in e and "不只一行" in e for e in rep.errors))
        rep, _ = run(spec().replace("- 輸出：mp4 · high", "- 輸出：mp4 · high\n- 輸出：mp4 · high"))
        self.assertEqual(rep.errors, [])

    def test_a_wrong_token_source_is_not_excused_by_a_second_one(self):
        src = "token 來源：hyperframes 的 `visual-styles.md`〈{}〉，渲染前放進專案根 `design.md`"
        text = spec().replace("- 視覺主題：Swiss Pulse",
                              "- 視覺主題：Swiss Pulse。" + src.format("Soft Signal") + "\n- 補充：" + src.format("Swiss Pulse"))
        rep, _ = run(text)
        self.assertTrue(any("不一致" in e for e in rep.errors))
        rep, _ = run(spec(theme="Swiss Pulse。token 來源：hyperframes 的 `visual-styles.md`〈Swiss Pulse〉（不是 Soft Signal），"
                                "渲染前放進專案根 `design.md`"))
        self.assertEqual(rep.errors, [])

    def test_punctuation_and_unbracketed_pending_are_not_answers(self):
        for value in ("？", "?", "…", "...", "。", "/"):
            rep, _ = run(spec(core=value))
            self.assertTrue(any("核心資訊" in e and "空的" in e for e in rep.errors), value)
        for value in ("TBD", "待定", "未定", "待補充", "(待補充)", "【待補充】", "[ 待補充 ]", "[TODO]"):
            rep, _ = run(spec(core=value))
            self.assertTrue(any("核心資訊" in e and "待補標記" in e for e in rep.errors), value)
            rep = cvs.Report()
            cvs.check_spec(spec(core=value), cvs.load_catalog_ids(), cvs.load_template_placeholders(), rep, draft=True)
            self.assertEqual(rep.errors, [], value)
        for value in ("無", "N/A"):
            rep, _ = run(spec(core=value))
            self.assertEqual(rep.errors, [], value)
        # on-screen copy may really be a lone question mark
        rep, _ = run(spec([scene("01", "0.0", "10.0").replace("- 屏顯文案：開張", "- 屏顯文案：？")]))
        self.assertEqual(rep.errors, [])
        rep, _ = run(spec([scene("01", "0.0", "10.0").replace("- 期待效果：記住店名", "- 期待效果：？")]))
        self.assertTrue(any("期待效果」是空的" in e for e in rep.errors))

    def test_core_length_is_checked_beside_a_pending_mark(self):
        rep, _ = run(spec(core="這是一句明顯超過十二個字的核心資訊句子 [待使用者確認]"))
        self.assertTrue(any("超過 12 字" in e for e in rep.errors))

    def test_scene_heading_outside_section_6_fails(self):
        rep, _ = run(spec() + "\n### Scene 03 · 10.0s–20.0s · 多出來的\n")
        self.assertTrue(any("§ 6 以外" in e for e in rep.errors))

    def test_star_bullets_are_fields(self):
        rep, _ = run(spec().replace("- 標題：測試", "* 標題：測試"))
        self.assertEqual(rep.errors, [])

    def test_bad_first_time_is_reported_once(self):
        rep, _ = run(spec([scene("01", "0.0", "abc"), scene("02", "4.0", "10.0")]))
        self.assertEqual(len(rep.errors), 1, rep.errors)

    def test_scenes_too_short_to_read_warn(self):
        rep, _ = run(spec([scene("01", "0.0", "8.0"), scene("02", "8.0", "10.0")]))
        self.assertEqual(rep.errors, [])
        self.assertTrue(any("Scene 02" in w and "line_unread" in w for w in rep.warnings))
        rep, _ = run(spec([scene("01", "0.0", "7.9"), scene("02", "7.9", "10.0")]))
        self.assertFalse(any("line_unread" in w for w in rep.warnings))
        rep, _ = run(spec([scene("01", "0.0", "8.0"),
                           scene("02", "8.0", "10.0").replace("- 屏顯文案：開張", "- 屏顯文案：無（純畫面）")]))
        self.assertFalse(any("line_unread" in w for w in rep.warnings))
        rep, _ = run(spec([scene("01", "0.0", "0.5"), scene("02", "0.5", "10.0")]))
        self.assertTrue(any("Scene 01" in w and "0.8s" in w for w in rep.warnings))
        rep, _ = run(spec([scene("01", "0.0", "0.8"), scene("02", "0.8", "10.0")]))
        self.assertFalse(any("來不及讀" in w for w in rep.warnings))
        rep, _ = run(spec([scene("01", "0.0", "5.0"),
                           scene("02", "5.0", "5.4", comp="broll-hero.inversion-flash", kind="轉場"),
                           scene("03", "5.4", "10.0")]))
        self.assertFalse(any("來不及讀" in w for w in rep.warnings))

    def test_material_marked_as_on_hand_needs_a_path(self):
        def with_s5(body, dep=None):
            sc = scene("01", "0.0", "10.0")
            if dep:
                sc = sc.replace("- 素材依賴：無", "- 素材依賴：" + dep)
            return spec([sc]).replace("## 5. 素材清單\n\n無", "## 5. 素材清單\n\n" + body)
        rep, _ = run(with_s5("### 已有素材\n\n- Logo：已有\n- 照片：`assets/a.jpg`\n- 參考：https://example.com/x.mp4"))
        hits = [w for w in rep.warnings if "沒寫檔案路徑" in w]
        self.assertEqual(len(hits), 1)
        self.assertIn("1 項", hits[0])
        table = ("### 已有素材\n\n| 型別 | 名稱 | 路徑 |\n|---|---|---|\n| Logo | logo | assets/logo.png |\n"
                 "| 照片 | 店面 | 已有 |\n| 腳本 | script.txt | 見本 spec § 6 |\n| 標註 | inline | 寫在各 Scene |")
        rep, _ = run(with_s5(table))
        self.assertTrue(any("1 項沒寫檔案路徑" in w and "店面" in w for w in rep.warnings), rep.warnings)
        for body in ("### 已有素材\n\n無", "### 已有素材\n\n- 無已有素材", "無"):
            rep, _ = run(with_s5(body))
            self.assertFalse(any("路徑" in w for w in rep.warnings), body)
        rep, _ = run(with_s5("無", dep="已有 Logo"))
        self.assertTrue(any("素材依賴" in w and "沒有路徑" in w for w in rep.warnings))
        rep, _ = run(with_s5("### 已有素材\n\n- Logo：`assets/logo.png`", dep="已有素材 Logo"))
        self.assertFalse(any("沒有路徑" in w for w in rep.warnings))
        rep, _ = run(with_s5("無", dep="沒有已有素材可用，待生成"))
        self.assertFalse(any("沒有路徑" in w for w in rep.warnings))


class MediaComponentTests(unittest.TestCase):
    """components-catalog.md〈實拍與照片〉: the shared rules of the media.* components."""

    def media(self, comp="media.footage-clip", dep="`assets/shop.mp4` 原片 00:12.0–00:22.0，原速，原音靜音",
              look="店門口實拍，原片 16:9 整張放入，不裁切", shown="開張", n=1):
        scenes = []
        for i in range(n):
            sc = scene(f"{i + 1:02d}", f"{i * 10 // n}.0" if n == 1 else f"{i * 2}.0",
                       "10.0" if n == 1 else (f"{(i + 1) * 2}.0" if i + 1 < n else "10.0"), comp=comp)
            sc = sc.replace("- 素材依賴：無", "- 素材依賴：" + dep).replace("- 畫面描述：置中大字，16:9", "- 畫面描述：" + look)
            sc = sc.replace("- 屏顯文案：開張", "- 屏顯文案：" + shown)
            scenes.append(sc)
        return spec(scenes)

    def test_every_media_id_is_in_the_catalog(self):
        ids = cvs.load_catalog_ids()
        for name in ("footage-clip", "photo-still", "photo-sequence", "photo-grid", "before-after", "pip",
                     "speaker-cutout", "screen-recording", "footage-callout", "freeze-frame", "archival-footage"):
            self.assertIn("media." + name, ids)
        self.assertTrue(cvs.MEDIA_TIMED <= ids)
        rep, _ = run(self.media(comp="media.footage-clip + aroll.subtitle-highlight"))
        self.assertEqual(rep.errors, [])
        self.assertEqual(rep.warnings, [w for w in rep.warnings if "token 來源" in w])
        rep, _ = run(self.media(comp="media.video-clip"))
        self.assertTrue(any("media.video-clip" in e for e in rep.errors))

    def test_media_needs_material(self):
        rep, _ = run(self.media(dep="無"))
        self.assertTrue(any("素材依賴" in e and "寫無" in e for e in rep.errors))
        rep, _ = run(self.media(dep="無（純元件渲染）"))
        self.assertTrue(any("寫無" in e for e in rep.errors))
        rep, _ = run(self.media(dep="[待補充素材]"))  # the pending gate reports it, once
        self.assertFalse(any("寫無" in e for e in rep.errors))

    def test_footage_needs_in_and_out_points(self):
        rep, _ = run(self.media(dep="`assets/shop.mp4`，原音靜音"))
        self.assertEqual(rep.errors, [])
        self.assertTrue(any("入出點" in w for w in rep.warnings))
        for dep in ("`assets/shop.mp4` 整段", "§ 5 待搜第 1 條；入出點渲染前選", "`a.mp4` 入點 3.0s、出點 8.0s",
                    "`a.mp4` 定格在原片 12.3s", "`a.mp4` in/out 3–8 s"):
            rep, _ = run(self.media(dep=dep))
            self.assertFalse(any("入出點" in w for w in rep.warnings), dep)
        # a narration range is not a trim, and photos need none
        rep, _ = run(self.media(dep="narration.wav 0.0–10.0s · `a.mp4`"))
        self.assertTrue(any("入出點" in w for w in rep.warnings))
        rep, _ = run(self.media(comp="media.photo-still", dep="`assets/p1.jpg`"))
        self.assertFalse(any("入出點" in w for w in rep.warnings))

    def test_archival_footage_needs_a_credit(self):
        rep, _ = run(self.media(comp="media.archival-footage", dep="`a.mp4` 整段"))
        self.assertTrue(any("出處" in e for e in rep.errors))
        for shown, dep in (("開張；右下角「畫面：NASA」", "`a.mp4` 整段"),
                           ("開張", "`a.mp4` 整段；來源 images.nasa.gov，公共領域"),
                           ("開張 © CNA", "`a.mp4` 整段")):
            rep, _ = run(self.media(comp="media.footage-callout + media.archival-footage", dep=dep, shown=shown))
            self.assertEqual(rep.errors, [], (shown, dep))

    def test_crop_needs_the_persons_request(self):
        # The standing rule keeps source framing unless the person asked: an unrequested crop blocks.
        rep, _ = run(self.media(look="直式手機影片裁成 16:9 滿版"))
        self.assertTrue(any("裁切" in e for e in rep.errors), rep.errors)
        for look in ("原片整張放入，不裁切", "臉不會被裁掉", "保持原比例，不做裁切", "使用者要求裁成 16:9 滿版",
                     "使用者沒要求裁切，整張放入", "依 Alex 要求裁成直式", "照王老師的指示裁成 9:16", "Alex 要求裁成 9:16",
                     "客戶同意裁切", "本人同意裁成正方形", "委託人明確要求重新構圖"):
            rep, _ = run(self.media(look=look))
            self.assertFalse(any("裁切" in m for m in rep.errors + rep.warnings), look)
        for look in ("照片要求裁成 9:16", "依照原比例，另外裁成 9:16", "畫面要求裁成 9:16"):
            rep, _ = run(self.media(look=look))
            self.assertTrue(any("裁切" in e for e in rep.errors), look)

    def test_standing_consent_says_whose(self):
        # A standing consent the person gave once (for example for their own talking-head footage) is cited
        # in the crop's own clause. Whose consent it is has to come before 常設: a 常設同意 that names
        # no one ("先前的", "該", "既有的", "之") blocks.
        for look in ("依使用者常設同意：裁切推近到胸上", "依本人常設同意：裁成近景",
                     "依使用者常設同意（本人口播素材的裁切推近與移位）：裁成近景", "裁成近景（依使用者常設同意）",
                     "裁切推近到胸上（使用者常設同意）", "依 Alex 常設同意裁成近景", "根據使用者常設同意：裁成近景",
                     "依使用者的常設同意：裁成近景", "依使用者先前的常設同意：裁成近景", "依王老師的常設同意：裁成近景"):
            rep, _ = run(self.media(look=look))
            self.assertFalse(any("裁切" in m for m in rep.errors + rep.warnings), look)
        for look in ("依常設同意裁切推近到臉", "依照常設同意裁成近景", "依據常設的同意裁成近景", "應常設要求裁成近景",
                     "裁成近景（常設同意）", "依使用者常設同意，裁切推近到胸上",
                     "依先前的常設同意：裁成近景", "依該常設同意：裁成近景", "依既有的常設同意：裁成近景",
                     "依常設之同意：裁成近景", "裁成近景（非使用者常設同意）"):
            rep, _ = run(self.media(look=look))
            self.assertTrue(any("裁切" in e for e in rep.errors), look)

    def test_standing_consent_words_between_whom_and_consent(self):
        # What sits between whose and 常設 may date it, but may not exclude or withdraw it.
        for look in ("依使用者2026年12月的常設同意：裁成近景", "依使用者 2026 年 12 月的常設同意：裁成近景"):
            rep, _ = run(self.media(look=look))
            self.assertFalse(any("裁切" in m for m in rep.errors + rep.warnings), look)
        for look in ("依使用者以外的常設同意：裁成近景", "依使用者撤回的常設同意：裁成近景",
                     "依使用者已撤銷的常設同意：裁成近景", "依使用者撤回的同意：裁成近景"):
            rep, _ = run(self.media(look=look))
            self.assertTrue(any("裁切" in e for e in rep.errors), look)

    def test_comma_inside_brackets_stays_in_the_clause(self):
        # A comma inside （…） does not end the clause; one outside still does.
        for look in ("依使用者常設同意（本人口播素材，裁切推近與移位）：裁成近景",
                     "裁成 9:16（使用者要求，見 § 9）"):
            rep, _ = run(self.media(look=look))
            self.assertFalse(any("裁切" in m for m in rep.errors + rep.warnings), look)
        for look in ("使用者要求保留原比例，另外拉伸成 9:16", "裁成 9:16（非使用者要求，另外加字）",
                     "（使用者要求的是加字），裁成 9:16"):
            rep, _ = run(self.media(look=look))
            self.assertTrue(any("裁切" in e for e in rep.errors), look)

    def test_crop_error_examples_are_neutral(self):
        # The skill is published: the error shows the standing-consent form, and its examples name roles,
        # not a person (no「依 <Name> 要求」). The standing-consent example is not a phrase to paste: it says
        # it applies only when the person really gave one, and what it never covers.
        rep, _ = run(self.media(look="直式手機影片裁成 16:9 滿版"))
        msg = next(e for e in rep.errors if "裁切" in e)
        self.assertIn("依使用者常設同意", msg)
        self.assertNotRegex(msg, r"[A-Z][a-z]+\s*(?:要求|指示|同意)")
        self.assertIn("真的給過", msg)
        for scope in ("去背", "別人的臉"):
            self.assertIn(scope, msg)

    def test_one_media_subject_per_scene(self):
        rep, _ = run(self.media(comp="media.photo-still + media.footage-clip + media.pip", dep="`a.mp4` 整段"))
        self.assertTrue(any("一個 media 主體" in e and "media.footage-clip" in e for e in rep.errors), rep.errors)
        for comp in ("media.footage-callout + media.archival-footage", "media.pip", "media.footage-clip + aroll.subtitle-highlight"):
            rep, _ = run(self.media(comp=comp, dep="`a.mp4` 整段；出處：NASA"))
            self.assertFalse(any("一個 media 主體" in e for e in rep.errors), comp)

    def test_repeated_media_is_not_monotony(self):
        rep, _ = run(self.media(n=5))
        self.assertEqual(rep.errors, [])
        self.assertFalse(any("視覺單調" in w for w in rep.warnings), rep.warnings)
        rep, _ = run(spec([scene(f"{i:02d}", f"{(i - 1) * 2}.0", f"{i * 2}.0") for i in range(1, 6)]))
        self.assertTrue(any("視覺單調" in w for w in rep.warnings))


class NarrationRateTests(unittest.TestCase):
    """pacing-rules.md〈旁白語速〉: declared rate, per-Scene timing, counting rule."""

    RATE = "- 旁白語速：{}\n"

    HUMAN = "真人錄音（使用者自己錄，narration.wav）"
    TTS = "TTS 女聲，`voice-reply --use narration --voice-gender female`"

    def narrated(self, narr, end="10.0", rate="5.0 字/秒（來源：檔位預設·教程型）", rows=None, voice=HUMAN):
        audio = f"- 旁白：{voice}\n"
        if rows is None:
            audio += self.RATE.format(rate)
        else:
            audio += rows
        audio += "- 背景音樂：無\n- 音效：無"
        return spec([scene("01", "0.0", end, narr=narr)], platform=f"YouTube 長影片 · {end[:-2]} 秒", audio=audio)

    def test_counting_rule(self):
        u = cvs.spoken_units
        self.assertEqual(u("今天巷口麵包店開張。")["total"], 9)
        self.assertEqual(u("2024 年")["total"], 5)
        self.assertEqual(u("87%")["total"], 5)
        self.assertEqual(u("IFT 與 Falcon 9")["total"], 3 + 1 + 2 + 1)
        self.assertEqual(u("Musk、SpaceX")["latin"], 1 + 2 + 1)  # Space + X
        self.assertEqual(u("念這句（停頓）[笑]【旁白提示】，再念。")["total"], 5)
        self.assertEqual(u("ｆａｌｃｏｎ　１")["total"], 3)  # full-width letters and digits fold first
        self.assertEqual(u("「」……！？——")["total"], 0)
        self.assertEqual(u("ありがとう")["total"], 5)

    def test_rate_parsing(self):
        self.assertEqual(cvs.parse_rate("4.5 字/秒（來源：檔位預設·紀錄型）"), (4.5, None))
        self.assertEqual(cvs.parse_rate("每秒 5.6 字（實測）"), (5.6, None))
        self.assertEqual(cvs.parse_rate("５．５字／秒"), (5.5, None))
        self.assertEqual(cvs.parse_rate("6 字每秒"), (6.0, None))
        self.assertEqual(cvs.parse_rate("5–6 字/秒")[1], "range")
        self.assertEqual(cvs.parse_rate("每秒 5 到 6 字")[1], "range")
        self.assertEqual(cvs.parse_rate("正常語速")[1], "missing")

    def test_fits_warns_or_blocks(self):
        rep, info = run(self.narrated("一" * 50))  # 10.0 s needed, 10 s scene
        self.assertEqual(rep.errors, [])
        self.assertFalse(any("念" in w and "Scene 01" in w for w in rep.warnings))
        self.assertEqual(info["narration"], {"units": 50, "rate": 5.0, "seconds": 10.0, "per_scene": [
            {"scene": "01", "units": 50, "seconds_needed": 10.0, "scene_seconds": 10.0}]})
        rep, _ = run(self.narrated("一" * 57))  # 11.4 s: 14% over, inside the 0.85-1.15 range
        self.assertEqual(rep.errors, [])
        self.assertTrue(any("Scene 01" in w and "57 字" in w and "15%" in w for w in rep.warnings), rep.warnings)
        rep, _ = run(self.narrated("一" * 58))  # 11.6 s: 16% over
        self.assertTrue(any("Scene 01" in e and "58 字" in e and "voice-reply" in e for e in rep.errors), rep.errors)
        rep = cvs.Report()  # --draft does not relax a script that cannot be spoken in time
        cvs.check_spec(self.narrated("一" * 58), cvs.load_catalog_ids(), cvs.load_template_placeholders(), rep,
                       draft=True)
        self.assertTrue(any("58 字" in e for e in rep.errors))

    def test_rate_row_is_required_with_narration(self):
        rep, info = run(self.narrated("今天巷口麵包店開張。", rows=""))
        self.assertTrue(any("缺「旁白語速」" in e for e in rep.errors))
        self.assertEqual(info["narration"]["units"], 9)
        for rows in ("", "- 旁白語速：無\n", "- 旁白語速：自然語速\n", "- 旁白語速：[待補充]\n"):
            rep, info = run(self.narrated("無", rows=rows))  # no narration: the row is optional
            self.assertFalse(any("旁白語速" in m for m in rep.errors + rep.warnings), rows)
            self.assertEqual(info["narration"]["units"], 0)
        for rate, word in (("5–6 字/秒（檔位預設）", "範圍"), ("正常語速", "每秒幾字"), ("無", "寫無")):
            rep, _ = run(self.narrated("今天巷口麵包店開張。", rate=rate))
            self.assertTrue(any("旁白語速" in e and word in e for e in rep.errors), (rate, rep.errors))
        rep, _ = run(self.narrated("今天巷口麵包店開張。", rows="- 旁白語速：5.0 字/秒（檔位預設）\n- 旁白語速：6 字/秒（實測）\n"))
        self.assertTrue(any("不只一行" in e for e in rep.errors))

    def test_pending_rate_follows_the_draft_gate(self):
        text = self.narrated("今天巷口麵包店開張。", rate="[待補充]")
        rep, _ = run(text)
        self.assertTrue(any("旁白語速" in e and "待補標記" in e for e in rep.errors))
        rep = cvs.Report()
        cvs.check_spec(text, cvs.load_catalog_ids(), cvs.load_template_placeholders(), rep, draft=True)
        self.assertEqual(rep.errors, [])

    def test_rate_source_and_range_warnings(self):
        rep, _ = run(self.narrated("今天巷口麵包店開張。", rate="5.0 字/秒"))
        self.assertTrue(any("沒寫來源" in w for w in rep.warnings))
        rep, _ = run(self.narrated("今天巷口麵包店開張。", rate="5.2 字/秒（檔位預設）"))
        self.assertTrue(any("不是 pacing-rules.md 的檔位預設" in w for w in rep.warnings))
        rep, _ = run(self.narrated("今天巷口麵包店開張。", rate="5.2 字/秒（實測：女聲念 Scene 01 旁白 26 字 5.0 秒；檔位預設是 5.0）"))
        self.assertFalse(any("旁白語速" in w for w in rep.warnings), rep.warnings)
        rep, _ = run(self.narrated("今天巷口麵包店開張。", rate="4.5 字/秒（檔位預設，渲染階段實測後回填）"))
        self.assertFalse(any("旁白語速" in w for w in rep.warnings), rep.warnings)
        rep, _ = run(self.narrated("今天巷口麵包店開張。", rate="300 字/秒（實測）"))
        self.assertTrue(any("不在 3–8" in w for w in rep.warnings))

    def test_synthetic_voice_default(self):
        line = "今天巷口麵包店開張。"
        rep, info = run(self.narrated(line, rate="3.5 字/秒（來源：合成聲音預設）", voice=self.TTS))
        self.assertEqual(rep.errors, [])
        self.assertFalse(any("旁白語速" in w for w in rep.warnings), rep.warnings)
        self.assertEqual(info["narration"]["rate"], 3.5)
        # a TTS script declared at a human tier default is timed too fast
        rep, _ = run(self.narrated(line, rate="5.0 字/秒（來源：檔位預設·教程型）", voice=self.TTS))
        self.assertEqual(rep.errors, [])
        self.assertTrue(any("TTS" in w and "合成聲音預設" in w and "3.5" in w for w in rep.warnings), rep.warnings)
        rep, _ = run(self.narrated(line, rate="5.0 字/秒（來源：檔位預設·教程型）"))  # human voice: tier default is right
        self.assertFalse(any("旁白語速" in w for w in rep.warnings), rep.warnings)
        # the synthetic default has exactly one value; --draft does not relax it
        for rate in ("4.5 字/秒（來源：合成聲音預設）", "5.0 字/秒（合成聲音預設）"):
            text = self.narrated(line, rate=rate, voice=self.TTS)
            rep, _ = run(text)
            self.assertTrue(any("合成聲音預設" in e and "3.5" in e for e in rep.errors), rate)
            rep = cvs.Report()
            cvs.check_spec(text, cvs.load_catalog_ids(), cvs.load_template_placeholders(), rep, draft=True)
            self.assertTrue(any("合成聲音預設" in e for e in rep.errors), rate)
        # once the voice is measured, the measured figure stands
        rep, _ = run(self.narrated(line, rate="3.9 字/秒（實測：男聲念 Scene 03 旁白 31 字 8.0 秒；合成聲音預設是 3.5）",
                                   voice=self.TTS))
        self.assertEqual(rep.errors, [])
        self.assertFalse(any("旁白語速" in w for w in rep.warnings), rep.warnings)
        # the same script that fits at a tier default can stop fitting at 3.5
        rep, _ = run(self.narrated("一" * 45, rate="3.5 字/秒（來源：合成聲音預設）", voice=self.TTS))
        self.assertTrue(any("Scene 01" in e and "45 字" in e for e in rep.errors), rep.errors)

    def test_rule_files_and_checker_agree(self):
        import re
        pacing = (SKILL / "references" / "pacing-rules.md").read_text(encoding="utf-8")
        for tier, default in cvs.TIER_DEFAULTS.items():
            self.assertRegex(pacing, re.escape(tier) + r"\s*\|\s*[\d.]+-[\d.]+ 字/秒\s*\|\s*" + re.escape(f"{default:g}"))
        for old in ("1.5-2 字/秒", "2-3 字/秒", "1.5-2.5 字/秒", "90-120 字", "360-540 字"):
            self.assertNotIn(old, pacing)
        bank = (SKILL / "references" / "question-bank.md").read_text(encoding="utf-8")
        self.assertNotIn("中文旁白約 90-120 字", bank)
        template = (SKILL / "templates" / "video-spec-template.md").read_text(encoding="utf-8")
        self.assertIn("\n- 旁白語速：", template)
        synth = f"{cvs.SYNTH_DEFAULT:g} 字/秒（來源：{cvs.SYNTH_DEFAULT_WORD}）"
        self.assertIn(synth, template)
        self.assertIn(synth, pacing)
        self.assertIn(f"一律寫 {cvs.SYNTH_DEFAULT:g} 字/秒，來源寫「{cvs.SYNTH_DEFAULT_WORD}」", pacing)
        rules = (SKILL / "references" / "spec-rules.md").read_text(encoding="utf-8")
        self.assertIn(synth, rules)
        # the tiers come from finished videos, some with synthetic narration; 3.5 is only a conservative default
        self.assertNotIn("三檔都是真人", pacing)
        self.assertIn("AI 分身解說 6.2（照稿合成）", pacing)
        handoff = (SKILL.parent / "hyperframes" / "references" / "video-spec-handoff.md").read_text(encoding="utf-8")
        self.assertIn("[實測比宣告快很多時]", pacing)
        self.assertIn("實測比宣告快很多時", handoff)
        self.assertNotIn("far slower than people", handoff)
        self.assertIn("timeline_track_too_dense", handoff)
        self.assertAlmostEqual(cvs.RATE_TOLERANCE, 0.15)


class ReviewFixTests(unittest.TestCase):
    """Findings of the 2026-12-18 independent review; each test fails if its fix is removed."""

    LINE = "今天巷口麵包店開張。"
    TTS = NarrationRateTests.TTS

    def narrated(self, *a, **kw):
        return NarrationRateTests("test_counting_rule").narrated(*a, **kw)

    def check(self, text, draft=False):
        rep = cvs.Report()
        info = cvs.check_spec(text, cvs.load_catalog_ids(), cvs.load_template_placeholders(), rep, draft=draft)
        return rep, info

    def media(self, **kw):
        return MediaComponentTests("test_media_needs_material").media(**kw)

    # 1 (HIGH)
    def test_measured_needs_a_stated_measurement(self):
        for note in ("還沒有實測", "待渲染階段實測", "渲染時再實測", "尚未經過實測", "實測前先用", "未實測", "不是實測"):
            rep, _ = run(self.narrated(self.LINE, rate=f"5.0 字/秒（來源：合成聲音預設，{note}）", voice=self.TTS))
            self.assertTrue(any("合成聲音預設" in e and "3.5" in e for e in rep.errors), note)
            rep, _ = run(self.narrated(self.LINE, rate=f"5.0 字/秒（檔位預設·教程型，{note}）", voice=self.TTS))
            self.assertTrue(any("TTS" in w and "合成聲音預設" in w for w in rep.warnings), note)
            rep, _ = run(self.narrated(self.LINE, rate=f"5.0 字/秒（{note}）"))
            self.assertTrue(any("沒寫來源" in w for w in rep.warnings), note)
        for rate in ("4.1 字/秒（實測：男聲念 Scene 01 旁白 41 字 10.0 秒）", "4.1 字/秒（來源：實測：41 字 10 秒）",
                     "4.1 字/秒（實測值：41 字 10.0 秒）"):
            rep, _ = run(self.narrated(self.LINE, rate=rate, voice=self.TTS))
            self.assertEqual(rep.errors, [], rate)
            self.assertFalse(any("旁白語速" in w for w in rep.warnings), (rate, rep.warnings))
        rep, _ = run(self.narrated(self.LINE, rate="4.1 字/秒（來源：實測）", voice=self.TTS))
        self.assertTrue(any("沒寫怎麼量的" in w for w in rep.warnings), rep.warnings)

    # 2
    def test_none_cells_with_a_note_are_no_narration(self):
        for narr in ("無，純音樂", "無 — 只有環境音", "無 [待使用者確認]", "沒有旁白（只有現場聲）", "無。"):
            for draft in (False, True):
                rep, info = self.check(self.narrated(narr, end="1.0", rows=""), draft=draft)
                self.assertEqual(info["narration"]["units"], 0, (narr, draft))
                self.assertFalse(any("旁白" in e for e in rep.errors), (narr, rep.errors))
        for narr, units in (("無人機飛過頭頂。", 7), ("沒有人知道。", 5)):
            _, info = run(self.narrated(narr))
            self.assertEqual(info["narration"]["units"], units, narr)
        rep, _ = run(self.media(dep="無，純元件"))
        self.assertTrue(any("寫無" in e for e in rep.errors))
        # "no material" is reported once; the trim and credit rules do not pile on
        rep, _ = run(self.media(comp="media.archival-footage", dep="無"))
        self.assertEqual(len(rep.errors), 1, rep.errors)
        self.assertFalse(any("入出點" in w for w in rep.warnings))

    # 3
    def test_rate_reads_one_figure_outside_notes(self):
        p = cvs.parse_rate
        self.assertEqual(p("5.5 字/秒（來源：hook 型檔位預設，取 5.5-7.0 字/秒的下緣）"), (5.5, None))
        self.assertEqual(p("（實測 6 字/秒，打 9 折）5.4 字/秒"), (5.4, None))
        self.assertEqual(p("4.0 字/秒（實測：念 40 字 10 秒，不是 5 字/秒）"), (4.0, None))
        for v in ("5 字/秒～6 字/秒", "5字/秒到6字/秒", "5 字–6 字/秒", "5–6 字/秒", "每秒 5 字到 6 字"):
            self.assertEqual(p(v)[1], "range", v)
        self.assertEqual(p("5 字/秒（真人）、3.5 字/秒（TTS）")[1], "multiple")
        self.assertEqual(p("5 字/秒，也就是 5.0 字/秒"), (5.0, None))  # the same figure twice is one figure
        self.assertEqual(p("（約 5.6 字/秒）"), (5.6, None))  # only inside a note: still read
        rep, _ = run(self.narrated(self.LINE, rate="5 字/秒（真人）、3.5 字/秒（TTS）"))
        self.assertTrue(any("不只一個每秒字數" in e for e in rep.errors), rep.errors)
        rep, _ = run(self.narrated(self.LINE, rate="5.5 字/秒（來源：hook 型檔位預設，取 5.5-7.0 字/秒的下緣）"))
        self.assertEqual(rep.errors, [])

    # 4
    def test_credit_needs_an_explicit_form(self):
        for shown, dep in (("左畫面：發射塔", "`a.mp4` 整段"), ("提供現場感", "`a.mp4` 整段"),
                           ("光線來源在左", "`a.mp4` 整段"), ("開張", "素材：`a.mp4` 整段")):
            rep, _ = run(self.media(comp="media.archival-footage", dep=dep, shown=shown))
            self.assertTrue(any("出處" in e for e in rep.errors), (shown, dep))
        for shown in ("出處：NASA", "來源：images.nasa.gov", "來源 images.nasa.gov", "來源頁見 § 5", "版權所有 CNA",
                      "授權：CC BY 4.0，NASA", "© SpaceX", "(c) SpaceX", "Credit: NASA", "Courtesy of NASA",
                      "畫面提供：NASA", "提供：國家電影中心", "畫面：NASA", "影像：「NASA」"):
            rep, _ = run(self.media(comp="media.archival-footage", dep="`a.mp4` 整段", shown=shown))
            self.assertEqual(rep.errors, [], shown)

    # 5
    def test_rate_unit_variants(self):
        for v in ("每秒 5 個字", "5 個字/秒", "5 字/每秒", "5 字 / 每秒", "5 字/s", "5 字/sec", "每秒鐘 5 字", "5 字每秒"):
            self.assertEqual(cvs.parse_rate(v), (5.0, None), v)
        self.assertEqual(cvs.parse_rate(".5 字/秒"), (0.5, None))
        rep, _ = run(self.narrated(self.LINE, rate=".5 字/秒（實測：念 5 字 10 秒）"))
        self.assertTrue(any("不在 3–8" in w for w in rep.warnings))

    # 6
    def test_english_counting(self):
        u = lambda t: cvs.spoken_units(t)["total"]  # noqa: E731
        for word, n in (("HTML", 4), ("WWDC", 4), ("ChatGPT", 4), ("iOS", 3), ("don't", 1), ("Tesla's", 2),
                        ("nth", 1), ("Mr", 1), ("HTMLParser", 6), ("IFT", 3), ("Falcon", 2), ("Musk", 1)):
            self.assertEqual(u(word), n, word)
        self.assertEqual(u("用 ChatGPT 寫 HTML 和 CSS，再上傳到 AWS"), 7 + 4 + 4 + 3 + 3)

    # 7
    def test_indented_second_paragraph_counts(self):
        sc = scene("01", "0.0", "10.0", narr="一" * 30).replace(
            "- 旁白文案：" + "一" * 30, "- 旁白文案：" + "一" * 30 + "\n\n  " + "二" * 39)
        rep, info = run(spec([sc]))
        self.assertEqual(info["narration"]["units"], 69)
        self.assertTrue(any("69 字" in e for e in rep.errors), rep.errors)
        lines = ["- 旁白文案：甲", "", "  乙", "", "- 屏顯文案：丙", "", "不縮排的段落"]
        self.assertEqual(cvs.field_values(lines, "旁白文案"), ["甲 乙"])
        self.assertEqual(cvs.field_values(lines, "屏顯文案"), ["丙"])

    # 8
    def test_not_tts_is_a_negation(self):
        for note in ("真人錄音，不是 TTS", "並非 AI 配音", "而非語音合成"):
            rep, _ = run(self.narrated(self.LINE, rate=f"5.0 字/秒（來源：檔位預設·教程型；{note}）"))
            self.assertFalse(any("男聲或女聲" in e for e in rep.errors), note)
            self.assertFalse(any("TTS" in w for w in rep.warnings), note)

    # 9
    def test_exactly_15_percent_is_a_warning(self):
        rate = "4.0 字/秒（實測：念 Scene 01 旁白 40 字 10.0 秒）"
        rep, _ = run(self.narrated("一" * 46, rate=rate))  # 11.5 s on 10 s: exactly 15% over
        self.assertEqual(rep.errors, [])
        self.assertTrue(any("46 字" in w for w in rep.warnings))
        rep, _ = run(self.narrated("一" * 47, rate=rate))  # 11.75 s: 17.5% over
        self.assertTrue(any("47 字" in e for e in rep.errors))
        for doc in ("pacing-rules.md", "spec-rules.md"):
            self.assertIn("含剛好 15%", (SKILL / "references" / doc).read_text(encoding="utf-8"), doc)

    # 10
    def test_media_trim_and_crop_wording(self):
        rep, _ = run(self.media(comp="media.photo-still + media.archival-footage", dep="`old.jpg`；出處：國史館"))
        self.assertFalse(any("入出點" in w for w in rep.warnings), rep.warnings)
        rep, _ = run(self.media(comp="media.archival-footage", dep="`old.mp4`；出處：國史館"))
        self.assertTrue(any("入出點" in w for w in rep.warnings))
        for dep in ("`a.mp4` 00:12–00:22", "`a.mp4` 12.0s–22.0s", "`a.mp4` 原片 3 到 8 秒"):
            rep, _ = run(self.media(dep=dep))
            self.assertFalse(any("入出點" in w for w in rep.warnings), dep)
        for dep in ("narration.wav 0.0–10.0s · `a.mp4`", "旁白 0.0–10.0s · `a.mp4`", "`bgm.mp3` 00:00–00:10 · `a.mp4`"):
            rep, _ = run(self.media(dep=dep))
            self.assertTrue(any("入出點" in w for w in rep.warnings), dep)
        for look in ("原比例，無裁切", "不拉伸變形", "裁切：無", "裁切（不需要）", "避免裁切", "不需要裁切", "無需裁切",
                     "未裁切", "不裁切、不變形"):
            rep, _ = run(self.media(look=look))
            self.assertFalse(any("裁切" in m for m in rep.errors + rep.warnings), look)
        for look in ("非使用者要求，但裁成 9:16", "不是使用者要求的，裁成 9:16", "使用者要求保留原比例，另外拉伸成 9:16",
                     "拉伸成 9:16", "使用者要求，裁成 9:16", "未經使用者同意就裁成 9:16", "不是使用者要求的裁切"):
            rep, _ = run(self.media(look=look))
            self.assertTrue(any("裁切" in e for e in rep.errors), look)

    # 11
    def test_pending_material_credit_follows_draft(self):
        text = self.media(comp="media.archival-footage", dep="[待補充素材]")
        rep, _ = self.check(text, draft=True)
        self.assertEqual(rep.errors, [])
        self.assertTrue(any("出處" in w and "--draft" in w for w in rep.warnings))
        rep, _ = self.check(text)
        self.assertTrue(any("出處" in e for e in rep.errors))

    # 12
    def test_character_classes(self):
        u = lambda t: cvs.spoken_units(t)["total"]  # noqa: E731
        for text, n in (("伊隆・馬斯克", 5), ("𠀀", 1), ("〔停頓〕念", 1), ("｛停頓｝念", 1), ("〖停頓〗念", 1),
                        ("〘停頓〙念", 1), ("念（停頓（長（很長）））完", 2), ("감사합니다", 5), ("二〇二四年", 5),
                        ("コーヒー", 2), ("《沉思錄》", 3), ("「好」", 1)):
            self.assertEqual(u(text), n, text)

    # 13
    def test_long_rate_line_is_fast(self):
        import time
        for value in ("5" * 30000 + " 字/秒", "每秒" + " " * 30000, "5 " * 15000, "（" * 20000 + "5 字/秒"):
            t0 = time.perf_counter()
            cvs.parse_rate(value)
            self.assertLess(time.perf_counter() - t0, 1.0, value[:12])
        t0 = time.perf_counter()
        cvs.spoken_units("（" * 20000 + "字" * 20000)
        self.assertLess(time.perf_counter() - t0, 2.0)


class CliTests(unittest.TestCase):
    def cli(self, *args, env=None):
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], capture_output=True, text=True,
                              encoding="utf-8", errors="replace", env=env)

    def test_unreadable_inputs_exit_2_without_traceback(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "video-spec.md"
            bad.write_bytes(b"\xff\xfe\x00bad")
            for target in (str(bad), d):
                r = self.cli(target, "--spec-only")
                self.assertEqual(r.returncode, 2, target)
                self.assertNotIn("Traceback", r.stderr)

    def test_empty_and_title_only_fail(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "video-spec.md"
            for body in ("", "# 我的影片\n"):
                p.write_text(body, encoding="utf-8")
                r = self.cli(str(p), "--spec-only")
                self.assertEqual(r.returncode, 1)
                self.assertIn("RESULT fail", r.stdout)

    def test_ascii_console_does_not_traceback(self):
        import os
        env = dict(os.environ, LC_ALL="C", LANG="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0",
                   PYTHONIOENCODING="ascii")
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "video-spec.md"
            p.write_text("# 我的影片\n", encoding="utf-8")
            r = self.cli(str(p), "--spec-only", env=env)
            self.assertEqual(r.returncode, 1)
            self.assertNotIn("Traceback", r.stderr)
            self.assertIn("RESULT fail", r.stdout)

    def test_draft_flag_only_relaxes_pending_cells(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "video-spec.md"
            p.write_text(spec(core="[待補充]"), encoding="utf-8")
            r = self.cli(str(p), "--spec-only")
            self.assertEqual(r.returncode, 1)
            self.assertIn("--draft", r.stdout)
            r = self.cli(str(p), "--spec-only", "--draft")
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("draft=yes", r.stdout)
            data = json.loads(self.cli(str(p), "--spec-only", "--draft", "--json").stdout)
            self.assertTrue(data["ok"] and data["draft"])
            p.write_text(spec(core="[待補充]", platform="抖音 · 30-60 秒", frame="9:16"), encoding="utf-8")
            self.assertEqual(self.cli(str(p), "--spec-only", "--draft").returncode, 1)

    @unittest.skipUnless(EVAL_EXAMPLE.is_file(), "video-tool-evaluation not installed")
    def test_missing_project_files_warn(self):
        text = spec(theme="design.md（專案根目錄）").replace(
            "## 5. 素材清單\n\n無",
            "## 5. 素材清單\n\n### 已有素材\n\n- `./assets/photos/bagel.jpg`：貝果\n- logo：assets/logo.png\n"
            "- 參考 https://example.com/a/b.png\n\n### 待生成素材\n\n- 旁白輸出 audio/narration.wav")
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "video-spec.md"
            p.write_text(text, encoding="utf-8")
            (Path(d) / "TOOL_EVALUATION.md").write_text(EVAL_EXAMPLE.read_text(encoding="utf-8"), encoding="utf-8")
            data = json.loads(self.cli(str(p), "--json").stdout)
            self.assertTrue(data["ok"], data)
            self.assertTrue(any("自訂主題" in w and "design.md" in w for w in data["warnings"]))
            hit = [w for w in data["warnings"] if "已有素材" in w]
            self.assertEqual(len(hit), 1)
            self.assertIn("2 個路徑", hit[0])
            self.assertNotIn("narration.wav", hit[0])
            self.assertNotIn("example.com", hit[0])
            (Path(d) / "design.md").write_text("name: x\n", encoding="utf-8")
            (Path(d) / "assets" / "photos").mkdir(parents=True)
            (Path(d) / "assets" / "photos" / "bagel.jpg").write_bytes(b"x")
            (Path(d) / "assets" / "logo.png").write_bytes(b"x")
            data = json.loads(self.cli(str(p), "--json").stdout)
            self.assertFalse(any("自訂主題" in w or "已有素材" in w for w in data["warnings"]), data["warnings"])
            # examples and tests run with --spec-only, outside any project: no file checks
            data = json.loads(self.cli(str(p), "--spec-only", "--json").stdout)
            self.assertFalse(any("已有素材" in w for w in data["warnings"]))

    def test_json_stays_valid_on_an_ascii_console(self):
        import os
        env = dict(os.environ, LC_ALL="C", LANG="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0",
                   PYTHONIOENCODING="ascii")
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "video-spec.md"
            p.write_text(spec(core="[待補充]"), encoding="utf-8")
            for args in (("--spec-only", "--json"), ("--spec-only", "--draft", "--json"), ("--draft", "--json")):
                r = self.cli(str(p), *args, env=env)
                data = json.loads(r.stdout)
                self.assertTrue(any("核心資訊" in m for m in data["errors"] + data["warnings"]), args)
                self.assertNotIn("_assets", data)

    @unittest.skipUnless(EVAL_EXAMPLE.is_file(), "video-tool-evaluation not installed")
    def test_on_hand_material_paths_are_looked_up(self):
        sc = scene("01", "0.0", "10.0").replace("- 素材依賴：無", "- 素材依賴：已有素材 ./assets/clip.mp4、narration.wav 0–10s")
        text = spec([sc]).replace(
            "## 5. 素材清單\n\n無",
            "## 5. 素材清單\n\n### 已有素材\n\n- Logo：logo.png\n- 照片：`assets/my photos/店 面.jpg`\n- 圖放在assets/a.jpg\n"
            "- 原檔：/nonexistent-root/x/raw.mov\n\n### 待生成素材\n\n- 旁白輸出 audio/narration.wav")
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "video-spec.md"
            p.write_text(text, encoding="utf-8")
            (Path(d) / "TOOL_EVALUATION.md").write_text(EVAL_EXAMPLE.read_text(encoding="utf-8"), encoding="utf-8")
            data = json.loads(self.cli(str(p), "--json").stdout)
            hit = [w for w in data["warnings"] if "找不到" in w]
            self.assertEqual(len(hit), 1, data["warnings"])
            self.assertIn("5 個路徑", hit[0])
            self.assertNotIn("narration.wav", hit[0])
            (Path(d) / "assets" / "my photos").mkdir(parents=True)
            for name in ("logo.png", "assets/my photos/店 面.jpg", "assets/a.jpg", "assets/clip.mp4"):
                (Path(d) / name).write_bytes(b"x")
            data = json.loads(self.cli(str(p), "--json").stdout)
            hit = [w for w in data["warnings"] if "找不到" in w]
            self.assertEqual(len(hit), 1, data["warnings"])
            self.assertIn("1 個路徑", hit[0])
            self.assertIn("raw.mov", hit[0])

    def test_result_line_reports_narration(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "video-spec.md"
            p.write_text(spec([scene("01", "0.0", "10.0", narr="今天巷口麵包店開張。")]), encoding="utf-8")
            r = self.cli(str(p), "--spec-only")
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("narration_units=9 narration_rate=5.0 narration_seconds=1.8", r.stdout)
            data = json.loads(self.cli(str(p), "--spec-only", "--json").stdout)
            self.assertEqual(data["narration"]["per_scene"][0]["units"], 9)

    def test_missing_file_exits_2(self):
        self.assertEqual(self.cli("/nonexistent/video-spec.md").returncode, 2)

    def test_gate_requires_tool_evaluation(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "video-spec.md"
            p.write_text(spec(), encoding="utf-8")
            r = self.cli(str(p))
            self.assertEqual(r.returncode, 1)
            self.assertIn("TOOL_EVALUATION.md", r.stdout)
            self.assertEqual(self.cli(str(p), "--spec-only").returncode, 0)
            (Path(d) / "TOOL_EVALUATION.md").write_text("# empty\n", encoding="utf-8")
            r = self.cli(str(p))
            self.assertEqual(r.returncode, 1)
            self.assertIn("沒通過驗證", r.stdout)

    @unittest.skipUnless(EVAL_EXAMPLE.is_file(), "video-tool-evaluation not installed")
    def test_gate_passes_with_valid_evaluation(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "video-spec.md"
            p.write_text(spec(), encoding="utf-8")
            (Path(d) / "TOOL_EVALUATION.md").write_text(EVAL_EXAMPLE.read_text(encoding="utf-8"), encoding="utf-8")
            r = self.cli(str(p), "--json")
            self.assertEqual(r.returncode, 0, r.stdout)
            data = json.loads(r.stdout)
            self.assertTrue(data["ok"])
            self.assertTrue(data["tool_evaluation_checked"])


class SpacingTests(unittest.TestCase):
    """Chinese touching an English word or a number in what the viewer reads: an error since 2027-01-02 (a warning
    before), with three ways out: the space itself (--fix-spacing), or the words kept as given for a reason."""

    def text(self, narr="無", shown="開張"):
        return spec([scene("01", "0.0", "4.0", narr=narr).replace("屏顯文案：開張", f"屏顯文案：{shown}"),
                     scene("02", "4.0", "10.0", comp="broll-hero.big-number")])

    def found(self, narr="無", shown="開張", allow=()):
        rep = cvs.Report()
        cvs.check_spec(self.text(narr, shown), cvs.load_catalog_ids(), cvs.load_template_placeholders(), rep, allow=allow)
        self.assertEqual([e for e in rep.errors if "半形空白" not in e], [])
        return [e for e in rep.errors if "半形空白" in e]

    def test_all_four_directions_are_reported(self):
        for cell in ("打開Claude", "Claude的設定", "第3", "3章"):
            with self.subTest(cell=cell):
                self.assertEqual(len(self.found(shown=cell)), 1)
                self.assertEqual(len(self.found(narr=cell + "今天開張")), 1)

    def test_one_error_names_each_cell(self):
        found = self.found(narr="今天用AI做麵包", shown='hero 大字 "第3家店"，accent 色')
        self.assertEqual(len(found), 1)
        self.assertIn("Scene 01「旁白文案」「今天用AI做麵包」", found[0])
        self.assertIn("Scene 01「屏顯文案」「第3家店」", found[0])

    def test_what_is_written_right_or_is_not_prose_stays_quiet(self):
        for cell in ("打開 Claude Code 的設定", "第 3 章", "4K 與 MP4、1080p", "見`npm run build`的輸出", "網址 https://example.com/a 在這",
                     "檔名是 index.html 喔", "算$x^2$的值", "主色 #FF7A1A 很亮", "#AI工具 #3步驟", 'hero大字 "第 3 家店"，用accent色'):
            with self.subTest(cell=cell):
                self.assertEqual(self.found(shown=cell), [])

    def test_the_rule_is_the_one_the_film_checks_use(self):
        """L7：同一句話，三支檢查的答案一樣（之前各寫各的，日期、Node.js、網址、hashtag、旗標各有一支不報或多報）。"""
        cases = {"2026/12/31截止": "2026/12/31 截止", "用Node.js的": "用 Node.js 的", "看https://example.com/abc的說明": "看 https://example.com/abc 的說明",
                 "色碼#ff0000的": "色碼 #ff0000 的", "信箱a@example.com的": "信箱 a@example.com 的", "加--strict後": "加 --strict 後",
                 "到~/Desktop看": "到 ~/Desktop 看", "打開Claude Code的設定": "打開 Claude Code 的設定", "#AI工具": "#AI工具",
                 "原價$100現在用Claude只要$50": "原價$100 現在用 Claude 只要$50"}
        for tight, right in cases.items():
            with self.subTest(tight=tight):
                self.assertEqual(cvs.fix(tight), right)
                self.assertEqual(bool(self.found(shown=tight)), tight != right)
        self.assertIn("「打開Claude Code的設定」", self.found(shown="打開Claude Code的設定")[0])          # 兩處都看得到
        far = "打開Claude" + "，這一句很長很長很長很長很長很長很長很長很長很長很長很長很長很長很長很長，最後才是" + "Code的設定"
        self.assertEqual(len(cvs.unspaced(far)), 3)                                        # 長句：每一處各列一段
        for other in (SKILL.parent / "code-animation-video" / "scripts" / "spacing_check.py", SKILL.parent / "google-flow-video" / "scripts" / "assemble_flow.py"):
            if other.is_file():                                                   # 判斷核心是同一段字
                self.assertEqual(core_of(other), core_of(SCRIPT), other.name)

    def test_the_bundled_example_has_none(self):
        rep, _ = run((SKILL / "examples" / "video-spec-spacex.md").read_text(encoding="utf-8"))
        self.assertEqual([w for w in rep.errors + rep.warnings if "半形空白" in w], [])

    def test_the_command_stops_fixes_or_keeps_words_for_a_reason(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "video-spec.md"
            before = self.text(narr="今天用AI做麵包，用Node.js的框架", shown='hero 大字 "第3家店"，accent色')
            path.write_bytes(before.replace("\n", "\r\n").encode("utf-8"))
            tool = lambda *more: subprocess.run([sys.executable, str(SCRIPT), str(path), "--spec-only", *more],  # noqa: E731
                                                capture_output=True, text=True, encoding="utf-8")
            r = tool()
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("ERROR 中文和英文、數字之間沒有半形空白（2 格）", r.stdout)
            self.assertEqual(path.read_bytes().decode("utf-8"), before.replace("\n", "\r\n"))       # 沒加 --fix-spacing 不改檔
            r = tool("--allow-tight", "今天用AI做麵包，用Node.js的框架=客戶給的旁白原句", "--allow-tight", "第3家店=")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)                                     # 理由是空的不算
            self.assertIn("「第3家店」的放行沒有寫理由", r.stdout)
            self.assertIn("（1 格）", r.stdout)
            (path.parent / cvs.SPACING_ALLOW_FILE).write_text("# 照原樣\n第3家店 = 招牌上就是這樣寫\n", encoding="utf-8")
            r = tool("--allow-tight", "今天用AI做麵包，用Node.js的框架=客戶給的旁白原句")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            (path.parent / cvs.SPACING_ALLOW_FILE).rename(path.parent / "unused.txt")
            r = tool("--fix-spacing", "--allow-tight", "Node.js的框架=產品名照官方寫法")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("FIXED video-spec.md：2 格", r.stderr)
            after = path.read_bytes().decode("utf-8")
            self.assertEqual(after, before.replace("今天用AI做麵包，用Node.js的框架", "今天用 AI 做麵包，用 Node.js的框架")
                             .replace('"第3家店"，accent色', '"第 3 家店"，accent色').replace("\n", "\r\n"))   # 引號外的指示不動
            self.assertEqual(tool("--allow-tight", "Node.js的框架=產品名照官方寫法").returncode, 0)

    def test_a_url_or_a_path_is_one_word_with_chinese_inside_and_a_hyphen_is_no_flag(self):
        """2027-01-02 追加與 N7：網址、路徑的豁免遇到中文字就停，--fix-spacing 會把空白插進連結裡；「中文-English的」被補成「中文 -English 的」。"""
        whole = ("<https://example.com/第3章>", "https://example.com/課程/第3章?x=1", "![圖](../素材/第3週/)", "[說明](docs/第3章.md)", "[[第3章筆記]]",
                 "#第3週", "@arry.wu", "~/Documents/第3章/a.txt", "assets/第3章/bg.png", "frames/第3章.png")  # secret-scan: allow (made-up test value)
        sides = {"看https://example.com/課程/第3章?x=1的說明": "看 https://example.com/課程/第3章?x=1 的說明", "放在assets/第3章/bg.png裡": "放在 assets/第3章/bg.png 裡",
                 "打開docs/第3章.md的說明": "打開 docs/第3章.md 的說明", "AI/ML工具": "AI/ML 工具", "2026/12/31截止": "2026/12/31 截止",
                 "中文-English的": "中文-English 的", "加-v參數": "加 -v 參數"}
        for text in whole:
            with self.subTest(text=text):
                self.assertEqual(cvs.fix(text), text)
                self.assertEqual(self.found(narr="今天開張，看 " + text + " 這裡"), [])
        for tight, right in sides.items():
            with self.subTest(tight=tight):
                self.assertEqual(cvs.fix(tight), right)
                self.assertEqual(len(self.found(shown=tight)), 1)

    def test_fix_spacing_also_fixes_the_lines_that_go_on_the_field(self):
        """N8：續行不補，訊息卻照樣建議 --fix-spacing。"""
        before = self.text(narr='"一座塔接住了Starship火箭，第3次。"\n  （續行）使用FFmpeg合成，第2行\n  連結 https://example.com/課程/第3章 不動')
        fresh, fields = cvs.fix_spec_spacing(before)
        self.assertEqual(fields, 1)
        self.assertEqual(fresh, before.replace("接住了Starship火箭，第3次", "接住了 Starship 火箭，第 3 次").replace("使用FFmpeg合成，第2行", "使用 FFmpeg 合成，第 2 行"))
        self.assertEqual(cvs.fix_spec_spacing(fresh), (fresh, 0))
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "video-spec.md"
            path.write_bytes(before.replace("\n", "\r\n").encode("utf-8"))
            r = subprocess.run([sys.executable, str(SCRIPT), str(path), "--spec-only", "--fix-spacing"], capture_output=True, text=True, encoding="utf-8")
            self.assertNotIn("半形空白（", r.stdout)
            self.assertEqual(path.read_bytes().decode("utf-8"), fresh.replace("\n", "\r\n"))

    def test_a_word_that_only_holds_the_place_is_no_reason(self):
        for why in ("ok", "TODO", "n/a", "同上"):
            with self.subTest(why=why):
                self.assertEqual(cvs.spacing_allowances([f"第3家店 = {why}"])[0], [])
        self.assertEqual(cvs.spacing_allowances(["第3家店 = 招牌上就是這樣寫"])[0], [("第3家店", "招牌上就是這樣寫")])

    def test_a_handle_is_a_word_and_a_link_target_has_a_slash_a_dot_or_a_hash(self):
        """2027-01-02 第三輪複驗 M2、L2、L5：「@arry看更多AI工具」整句不報；「[1](第3章)的說明」不報；「TODO 待補」算理由。"""
        cases = {"追蹤 @arry看更多AI工具": "追蹤 @arry 看更多 AI 工具", "，@Claude是第3個": "，@Claude 是第 3 個", "@王小明3號": "@王小明 3 號",
                 "[1](第3章)的說明": "[1](第 3 章)的說明", "[音樂](用AI做的)": "[音樂](用 AI 做的)"}
        for tight, right in cases.items():
            with self.subTest(tight=tight):
                self.assertEqual(cvs.fix(tight), right)
                self.assertEqual(len(self.found(narr="今天開張，" + tight)), 1)
        for text in ("我的 IG @arry.wu", "標籤 #AI工具 與 #第3週", "[跳](#第3章)", "![圖](第3章.png)"):
            with self.subTest(text=text):
                self.assertEqual(cvs.fix(text), text)
        for why in ("TODO 待補", "待補，同上", "todo: tbd"):
            with self.subTest(why=why):
                self.assertFalse(cvs.spacing_reason(why))
        self.assertTrue(cvs.spacing_reason("招牌上就是這樣寫"))


def core_of(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    return text[text.index("# --- spacing core:"):text.index("# --- end of spacing core ---")]


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_SPEC_BUILDER_TESTS_TEST_CHECK_VIDEO_SPEC_PY_88D706EDF2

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
  printf '%s\n' "video-spec-builder：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "video-spec-builder：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "video-spec-builder：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "video-spec-builder：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/video-spec-builder/SKILL.md" && echo "video-spec-builder installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
