# 68-Google Flow Video Skill 安裝

> 2026-12-07 建立。同日晚上 0.2.0：作者帳號實拍兩鏡（素材模式講話鏡＋影格模式特寫，Omni 1.2 Flash、720p、4 秒，各 12 點），依實測改寫 `references/flow-ui.md`（設定面板位置、點數規則、確認框不一定出現、@ 標記只是文字、素材切換會被帶走、下載選單與檔名規則），組裝改成以講話鏡為響度基準。2026-12-08 0.2.1：登入說明補上原理（登入資料加密存在專用設定檔，macOS 的金鑰在鑰匙圈「Chrome Safe Storage」）與做法（第一次登入時讓 Chrome 儲存密碼，過期時點一下帳號；Agent 不讀鑰匙圈、不代填密碼）。2026-12-23 0.3.0：三支腳本和 [[69-Muse-Video-Skill-安裝]] 共用；`assemble_flow.py` 可混用 Flow 與 Muse 的鏡頭，新增選填欄位 `trim_start_s`、`trim_s`、`voice_wav`、`clip_sound_db`、`audio_mode: silent` 與 1:1 輸出；`flow_stage.py collect` 新增 `--expect-aspect`、`gate` 新增 `--route`。既有分鏡檔不用改。0.3.1：專用視窗的檔案存到自己的 `downloads` 資料夾（macOS 會擋 Agent 讀 `~/Downloads`），已經開著的視窗要 `chrome --stop` 後重開。
>
> 把一套公開的「純雲端 Google Flow 製片」流程接進 Codex、Claude、AntiGravity：定妝照、首幀、影片與角色聲音都在 Google Flow（`flow.google.com`）生成，Agent 經官方 chrome-devtools MCP 操作一個 Flow 專用的 Chrome 視窗，一鏡一鏡送出與下載，最後在本機用 ffmpeg 組成 16:9 或 9:16 的成片。不需要顯卡、不下載模型。

## 這個 Item 解決什麼

上游的拍片技能只寫給單一 Agent、用 Windows PowerShell 指令，而且要 Agent 連使用者平常的 Chrome。本 Item 安裝 `google-flow-video` skill，負責：

- 一支腳本裝好三個 Agent 的 chrome-devtools MCP、Flow 專用 Chrome 視窗與上游參考副本（`flow_setup.py`）。
- 分鏡檢查、送出前的工具評估關卡、上傳暫存、下載驗證與歸檔（`flow_stage.py`）。
- 16:9 與 9:16 的成片組裝：字幕自動換行、有台詞的鏡與只有環境音的鏡分開調響度、1fps 審查總表（`assemble_flow.py`）。
- 人工關卡（劇本、角色與聲音、首幀總覽、成片）、每鏡點數都先問、遇驗證碼停手。

同時在共用的 `video-tool-evaluation` 新增選填列 `paid-google-flow`（舊的評估檔不用改）。

## 必要相依

- Google AI Pro 或 Ultra 帳號（影片要扣 Flow 點數；免費帳號能用的模型與畫質較少）。
- Google Chrome 144 以上、Node.js 20 以上（含 `npx`）、ffmpeg／ffprobe、git、Python 3.9 以上。
- [[16-Codex-全域-Skills-跨裝置同步]]：三個 Agent 的 skills 入口。
- 選用：[[37-Voice-Reply-Skill-安裝]]（成片台詞的交付前驗證 `verify_voice_delivery.py`）、[[34-Python-Tools-全域工具包安裝]]（跑上游審查工具 `preflight.py` 需要的 numpy）。

## 這個 Item 不解決什麼

| 項目 | 說明 |
| :-- | :-- |
| Google 帳號與點數 | 使用者自己準備、自己登入；Agent 不輸入密碼、不買點數 |
| 驗證碼與帳號驗證 | 出現就停手，由使用者在 Chrome 自己處理 |
| 本機或 Colab 的 MiniMax H3 短劇 | 用 [[50-Local-AI-Short-Film-Skill-安裝]] |
| 商業使用 | 說明文字改寫自 CC BY-NC 4.0 文件，本 skill 只限非商業使用；Flow 生成的影片照 Google 條款並標示 AI 生成 |

## 安裝方式

1. 依 README 的設定表填好共享主版本路徑 {{SYNC_ROOT}}。
2. 複製文末「內建 Skill 完整安裝內容」中的整段腳本執行。它寫入 `{{SYNC_ROOT}}/skills/google-flow-video` 與 `{{SYNC_ROOT}}/skills/video-tool-evaluation`。
3. 安裝 MCP 與上游參考副本（先看預演）：

   ```bash
   S="{{SYNC_ROOT}}/skills/google-flow-video/scripts"
   python3 "$S/flow_setup.py" install --dry-run
   python3 "$S/flow_setup.py" install
   ```

   它幫還沒有 `chrome-devtools` MCP 的 Agent 註冊（Codex 與 Claude 用各自的 `mcp add`，AntiGravity 寫 `{{GEMINI_CONFIG}}/mcp_config.json`），參數是 `-y chrome-devtools-mcp@latest --browserUrl http://127.0.0.1:9334 --no-usage-statistics --no-performance-crux`（9333 常被其他自動化用的專用 Chrome 佔用，所以預設 9334；`GOOGLE_FLOW_CHROME_PORT` 可改）；上游參考副本 clone 到 `$AGENT_DATA_HOME/google-flow-video/upstream`（沒設時 `~/.local/share/agent-tools/google-flow-video/upstream`）。已經有同名設定時不改，加 `--fix-connect` 才改成上面的連線方式，改之前在同一個資料夾留一份權限 600 的備份。
4. 開 Flow 專用的 Chrome 視窗，在裡面自己登入 Google（只登入製片用的帳號，Agent 不輸入密碼），打開 `flow.google.com`。每台電腦只要登入這一次：設定檔會記住登入，之後關掉再開還是登入狀態，只有登入過期或 Google 要求重新驗證時才要再登入。設定檔放在 `$AGENT_DATA_HOME/google-flow-video/chrome-profile`（含登入狀態，腳本拒絕放在雲端同步或 git 資料夾）；停在 Google 登入頁時指令以 3 結束。做完片用 `chrome --stop` 關掉：

   ```bash
   python3 "$S/flow_setup.py" chrome
   python3 "$S/flow_setup.py" chrome --check
   python3 "$S/flow_setup.py" chrome --stop
   ```

5. 重開三個 Agent（或開新對話）讓 MCP 出現；AntiGravity 到 Settings 的 Customizations 在已安裝的 MCP 清單按 Refresh。

想改連平常開的 Chrome 時，用 `--connect auto`（`--autoConnect`，要在 `chrome://inspect/#remote-debugging` 勾允許）。macOS 會擋住 Agent 讀 Chrome 資料夾裡的 `DevToolsActivePort`，這條在 macOS 常連不上，所以預設用專用視窗。

## 驗證

- `python3 "$S/flow_setup.py" check` 最後一行 `RESULT ready=yes`，`MCP` 行三個 Agent 都是 `ready`，`CHROME` 行是 `state=up owner=flow`（`owner=other` 代表埠被別的 Chrome 設定檔佔用）。
- 在任一 Agent 的新對話請它呼叫 chrome-devtools 的 `list_pages`（Codex 要指名 `chrome_devtools`），列得出 Flow 專用視窗的分頁。
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s "{{SYNC_ROOT}}/skills/google-flow-video/tests"` 全部 OK（離線，用 ffmpeg 合成的假片，不連網、不開瀏覽器）。
- `python3 "{{SYNC_ROOT}}/skills/video-tool-evaluation/scripts/validate_tool_evaluation.py" --self-test` 通過。

作者電腦 2026-12-07 實測：`install` 後三個 Agent 都是 `ready`；改用 9334 埠後，`claude -p` 與 `codex exec` 都經 chrome-devtools 讀到專用視窗裡的 Flow 分頁；AntiGravity 的 `agy mcp list` 看得到 `chrome-devtools` 為 enabled（無人值守模式不能回答 MCP 權限詢問，第一次在互動模式使用時允許）。用上游 4 鏡範例分鏡與合成假片跑完 `plan`、`collect`、`assemble_flow.py`，成片 1920×1080、全片 −16.0 LUFS。在專用視窗登入一次後，`chrome --stop` 關掉再 `chrome` 重開，Claude 與 Codex 經 chrome-devtools 看到的都是登入後的 Flow 首頁（「Google 帳戶」按鈕、專案清單、「新增專案」）。

## 使用方式

對 Agent 說「用 Google Flow 做一支短片」「用 Omni Flash 拍這個分鏡」，或用 `$google-flow-video`。流程、人工關卡、提示詞寫法與自審清單都在 skill 裡。

## 踩坑

完整清單在內嵌的 `references/pitfalls.md`（每條附出處），最常碰到的是：@語音只有 Omni 1.2 Flash 的素材模式能掛、影格模式要拆鏡；數量每次都要鎖 `x 1`；一次只送一鏡；4 秒鏡約 12 字；上傳本機圖片要先 `stage`；macOS 讓 `--autoConnect` 連不上，改用專用視窗。

## 授權與來源

說明文字改寫自「山獅霸的多重宇宙」（`https://github.com/mathruffian-dot`）的 `shanshiba-workflow-pure-flow` 文件（CC BY-NC 4.0，條款 `creativecommons.org/licenses/by-nc/4.0`），已改寫、重組並加上三 Agent adapter 與關卡，本 skill 文字同樣只限非商業使用。`scripts/` 與 `tests/` 由本 skill 作者撰寫；上游程式碼為 MIT，不內嵌於本 Item，由 `flow_setup.py install` 取得參考副本。`chrome-devtools-mcp` 為 Apache-2.0。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`video-tool-evaluation`、`google-flow-video`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- video-tool-evaluation ----
mkdir -p "{{SYNC_ROOT}}/skills/video-tool-evaluation"
# video-tool-evaluation/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-tool-evaluation/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/video-tool-evaluation/SKILL.md" <<'AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_SKILL_MD_0E95F5A366'
---
name: video-tool-evaluation
description: "規劃影片工作流、選影片工具或 provider、寫 VideoSpec 或 storyboard 時使用。先驗證 TOOL_EVALUATION.md。"
metadata:
  version: "0.4.6"
  last-updated: "2026-12-27"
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
  `remotion-to-hyperframes`, or `code-animation-video` reaches its planning gate.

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
| audio-score-generation | media-asset-kit MiniMax Music 3 score, synth_score.py fallback | not-needed | The user already supplied an approved instrumental BGM file. | If no licensed music is available later, follow the music-options list before generating a bed. |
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
| `voice-breeze-blue` | Cloud step of the narration route through `voice-reply --use narration` (the id keeps its old name so existing evaluations stay valid): Fish Audio (female 詩涵, male 承翰) where it is set up, then the Breeze Blue public voice (female 海島晨語, male 海島長街); write which one spoke. Assess key, Fish's free model being meant for testing and development, Breeze's hand-claimed daily credits, cloud text upload, and same-gender voice clashes in multi-character work. |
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
| `audio-score-generation` | An instrumental music bed when the user has none: `media-asset-kit` MiniMax Music 3 (`media_kit.py score`, Apple Silicon 32 GB+, local; three takes, keep the one with the least vocal residue) first, `code-animation-video/scripts/synth_score.py` chord bed as the licence-free fallback. This row only generates music; a ready-made free-licence track is `asset-music-library` when the agent finds and downloads it through Openverse, or `asset-user-provided` when the person downloads it from a library with no open API (YouTube Audio Library, Pixabay Music, Uppbeat). Follow the person's music-options list before choosing; anything paid or credit-based needs a confirmed price. When the bed must match a measured reference style, the style file's `synth_score.py` recipe (mood, BPM, ffmpeg EQ, optional `sfx_synth.py` shaker layer) matched tempo and brightness better in the 2026-12-06 tests than single Music 3 takes, which ignored the requested BPM and swung 16–22 dB in level. |
| `caption-srt` | Timed SRT derived from the actual narration or human recording, with vocabulary cleanup and validation. |
| `caption-libass-drawtext` | FFmpeg Full `subtitles`/`ass` and `drawtext` burn-in or text overlay. |
| `caption-opencv-pillow` | OpenCV/Pillow subtitle burner only when FFmpeg Full/libass is unavailable. |
| `caption-hyperframes-dynamic` | HyperFrames timed, word-highlighted, karaoke, or other animated captions. |

### Verification and packaging

| route_id | Tool or decision to assess |
|---|---|
| `verify-hyperframes` | HyperFrames `lint` while writing and `check --json` as the gate (lint, runtime, layout, motion, contrast and craft warnings such as `line_unread`, `dead_stretch`, `film_silent`, `blank_span`), `snapshot --review` sheets with `REVIEW.md`, `keyframes --json` for motion, first/last-frame and playback review; `validate`, `inspect` and `layout` are deprecated aliases of `check`. `snapshot` keeps frames local unless `--describe` is passed (older releases also uploaded whenever `GEMINI_API_KEY` was set), so never pass `--describe` for private or unpublished material without approval; `code-animation-video`'s `preview_frames.py` also drops the keys, or pull single frames from the render with `ffmpeg -ss <s> -i <mp4> -frames:v 1`. An output folder with no `descriptions.md` confirms nothing was sent. |
| `verify-ffprobe` | Final resolution, duration, aspect ratio, frame rate, codec, video stream, and audio stream verification. |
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

test -f "{{SYNC_ROOT}}/skills/video-tool-evaluation/SKILL.md" && echo "video-tool-evaluation installed for Codex, Claude, and AntiGravity"

# ---- google-flow-video ----
mkdir -p "{{SYNC_ROOT}}/skills/google-flow-video"
# google-flow-video/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/google-flow-video/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/google-flow-video/SKILL.md" <<'AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_SKILL_MD_0E95F5A366'
---
name: google-flow-video
description: "觸發：用 Google Flow 做片、flow.google.com、Omni Flash 或 Veo 生片、Flow 生圖配音後剪成片。"
metadata:
  short-description: "在使用者已登入的 Chrome 操作 Google Flow 生成定妝照、首幀、影片與角色聲音，再用 ffmpeg 組成 16:9 或 9:16 短片"
  version: "0.3.1"
  last-updated: "2026-12-23"
---

# Google Flow 雲端拍片

一支 1–3 分鐘的短片，圖片、影片、角色聲音全部在 Google Flow（`https://flow.google.com/`）生成：Agent 透過瀏覽器工具操作一個 Flow 專用、使用者已登入的 Chrome 視窗，一鏡一鏡送出、下載，最後在本機用 ffmpeg 組成成片。不需要顯卡、不下載模型。出處與授權見文末〈授權〉。

## 什麼時候用

- 使用者要用 Google Flow 做短片、教學短劇、說明片，或指名 Omni Flash、Veo、Flow 的角色語音。
- 使用者有 Google AI Pro 或 Ultra（影片要扣 Flow 點數），電腦沒有顯卡也想做 AI 短片。
- 接手用這套流程做到一半的片：補鏡、重抽、重組、做封面與上架包。

## 什麼時候不要用

- 要在本機或 Colab 跑 MiniMax H3 的 AI 短劇：用 `local-ai-short-film`。只要幾個雲端 API 鏡頭（MiniMax、Kie.ai）：用 `media-asset-kit`。
- 動態圖文、HTML 動畫、程式動畫：用 `video-creation-automation`、`code-animation-video`。已經有拍好的影片要剪：用 `video-processing-automation`。
- 指名 Muse（muse.ai）或要單鏡超過 15 秒：用 `muse-video`。它共用本技能的專用視窗、`flow_stage.py` 與 `assemble_flow.py`，改這三支時兩個技能的測試都要跑；兩邊的鏡頭可以混在同一支片。
- 使用者沒有 Flow 可用的 Google 帳號，或不願意讓提示詞與參考圖上傳到 Google。
- 要讓真實人物（含學生、同事）出現在片裡卻沒有本人同意；要把別人的聲音做進片裡。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。本技能用得到的是字幕字型、字色、底框（`assemble_flow.py --font --sub-color --sub-box-color`）與首幀的色調描述。

## 需要的輸入

題目或劇本、片長、比例（16:9 或 9:16）、每個說話角色的外觀、年齡與**性別**（選聲音前一定要知道，不猜）、有沒有畫外旁白、是否營利（營利片不能用上游的片尾範本與印章圖，那些是 CC BY-NC 素材；Google 對生成內容的使用條款由使用者自己確認）、要發布在哪裡（決定比例、字幕位置與上架包）、使用者的 Google AI 方案（Pro／Ultra／免費，決定點數與能下載的畫質）。缺哪一項就問哪一項，一次一題；畫面風格放到劇本關卡一起確認。

## 安裝與檢查

三個 Agent 共用同一支腳本，只用 Python 標準函式庫：

```bash
S="{{SYNC_ROOT}}/skills/google-flow-video/scripts"
python3 "$S/flow_setup.py" check                  # 唯讀：Node、ffmpeg、Chrome、三個 Agent 的 MCP、Flow 專用視窗、上游副本
python3 "$S/flow_setup.py" install --dry-run      # 看會做什麼
python3 "$S/flow_setup.py" install                # clone 上游參考副本＋幫沒有的 Agent 註冊 chrome-devtools MCP
python3 "$S/flow_setup.py" install --fix-connect  # 既有 chrome-devtools 設定改成下面的連線方式（先備份）
python3 "$S/flow_setup.py" chrome                 # 開 Flow 專用 Chrome（已開就不重開）；停在登入頁時以 3 結束
python3 "$S/flow_setup.py" chrome --check         # 只看：埠有沒有回應、是不是本工具的設定檔、登入狀態
python3 "$S/flow_setup.py" chrome --stop          # 做完關掉專用視窗（只關這個設定檔的 Chrome）
```

- MCP 是官方 `chrome-devtools-mcp`（安裝當下抓最新版），關掉使用統計與 CrUX 網址回傳。預設連線方式 `--connect port`：Flow 專用的 Chrome 設定檔放在 `GOOGLE_FLOW_VIDEO_HOME/chrome-profile`，用本機固定埠開遠端偵錯（預設 9334，避開其他自動化常用的 9333；`GOOGLE_FLOW_CHROME_PORT` 可改），MCP 帶 `--browserUrl http://127.0.0.1:9334`。Agent 只看得到這個視窗，看不到平常的分頁；每台電腦只要第一次由使用者在這個視窗自己登入 Google（只登入製片帳號，Agent 不輸入密碼）；設定檔會記住登入（Chrome 把登入資料加密存在設定檔裡，macOS 上的加密金鑰放在鑰匙圈的「Chrome Safe Storage」），之後關掉再開還是登入狀態，只有 Google 讓登入過期或要求重新驗證時，`chrome` 才會停在登入頁（結束碼 3）。第一次登入時 Chrome 問要不要儲存密碼，請使用者按「儲存」，之後登入過期只要點一下記住的帳號，不用打字；Agent 不從鑰匙圈讀密碼、也不代填。不用時 `chrome --stop`。設定檔含登入狀態，腳本拒絕放在雲端同步或 git 資料夾。埠上若是別的設定檔的 Chrome，`check` 印 `owner=other`，先關掉它。
- `--connect auto` 改連平常的 Chrome（`--autoConnect`，Chrome 144 以上，要在 `chrome://inspect/#remote-debugging` 勾允許）。macOS 的隱私保護不讓 Agent 讀 Chrome 資料夾裡的 `DevToolsActivePort`，這時 `check` 會印 `remote_debugging=blocked-by-os`，auto 連不上，用 port。
- 上游參考副本放在 `GOOGLE_FLOW_VIDEO_HOME/upstream`（預設 `$AGENT_DATA_HOME/google-flow-video/upstream`，macOS／Linux 沒設時是 `~/.local/share/agent-tools/google-flow-video/upstream`）。裡面的編劇與上架包子技能、審查工具、CC0 音效與片尾範本，做片時直接讀或執行，不另外複製成全域 skill。它是每台機器可重生的資料，不放雲端硬碟。
- 裝完重開 Agent 或開新對話，MCP 才會出現。`check` 最後一行是 `RESULT ready=yes|no …`。

## 做片流程

0. 先把下面 1–10 步列成清單，每做完一步勾一步；跳過的步驟留在清單上並寫原因。
1. **工具評估**：照 `video-tool-evaluation` 在片資料夾寫 `TOOL_EVALUATION.md` 並通過驗證。要用 Flow 就在選填列 `paid-google-flow` 寫 `selected`（使用者同意方案與點數之後）。
2. **劇本與分鏡**：照上游副本 `agent/skills/shanshiba-drama/`（Flow 版）寫劇本，產出 `shots.json`（欄位見 [references/production-flow.md](references/production-flow.md)〈shots.json〉）。每鏡標 `video_mode`：講話或畫外旁白用 `ingredients`（素材），控構圖或轉場用 `frames`（影格）。同一鏡又要鎖構圖又要講話時預設拆兩鏡；使用者堅持一鏡，就用素材模式並把運鏡寫進提示詞，先講清楚開頭構圖不保證。上游副本的 `agent/skills/flow-video/` 已改寫進本技能，不必另讀。跑 `python3 "$S/flow_stage.py" plan shots.json`，要 `errors=0`，WARN 逐條處理或說明。**人工關卡：使用者確認劇本。**
3. **角色與聲音**：在 Flow 的「角色」建角色定妝照（模型預設是 Nano Banana 2.1，改成 `Nano Banana Pro`；不要按「格式」，它會用 AI 改寫提示詞）；第一次上傳照片會跳「這張圖像的使用權」同意框，要使用者授權才按。每個說話角色先問清楚男聲或女聲、年齡，再從「選取語音」的清單（只有名字、性別、特色、音高）挑 2–3 支候選給使用者，使用者能聽就請他按「試聽」，**由使用者選定**後才「新增至角色」。畫外旁白也固定一支聲音。**人工關卡：角色外觀與聲音。**
4. **首幀與尾幀**：切「圖片」模式，比例跟片子一樣、數量 `x 1`，掛上角色生成各鏡首幀（轉場鏡另生尾幀）；設定面板寫 0 點才直接生成，不是 0 點照影片先問（數量預設 x 2，改成 x 1）。本機圖片先 `flow_stage.py stage <圖片>` 再上傳。逐張檢查手指、分割畫面、亂碼字、服裝與光線是否一致。**人工關卡：首幀總覽。**
5. **送出前檢查**：`python3 "$S/flow_stage.py" gate --start <片資料夾>` 要通過（結束代碼 6 是工具評估沒過，照它印的列補上）。
6. **逐鏡生片**：一次一鏡。照 `plan` 印的設定切到「影片 → 素材」或「影片 → 影格」，模型、比例、片長、數量 `x 1` 都核對一次。`@角色`、`@語音`、參考圖用左下「+ 新增素材」點選加入，`fill` 只填提示詞文字；第一次做時 `take_snapshot` 確認素材格裡看得到它們（寫法見 production-flow〈提示詞〉）。**按「開始生成」前，把設定面板寫的「生成內容會使用 X 點」告訴使用者，得到同意才按**（實測影片不一定跳確認框，按下就開始扣）；有確認框時數字一致才按單次「核准」，不按「一律核准」。可以一次報好幾鏡的點數、一次取得同意，但仍一鏡一鏡送。介面操作與等待訊號見 [references/flow-ui.md](references/flow-ui.md)。
7. **下載與歸檔**：照模型與方案選畫質下載，一鏡下載完才做下一鏡；`flow_stage.py latest-download` 找檔，`flow_stage.py collect --file <下載檔> --out work/<shot_id>/flow_raw.mp4 --expect-seconds <秒數>`（應該有聲音的鏡，台詞或環境音都算，加 `--expect-audio`）。打開來看；有台詞的鏡把那一句存成文字檔，對 `work/<shot_id>/flow_raw.mp4` 跑 `voice-reply` 的 `verify_voice_delivery.py --media … --script <那一句> --engine flow --allow-cloud`，念錯或被切掉就在這一鏡重抽，不要等全片組完才發現（後面幾鏡的點數就白花了）。**重抽也要再問一次點數**。
8. **組裝與自審**：`python3 "$S/assemble_flow.py" shots.json --out-dir cut --work-dir work`（字型、字色照〈個人風格優先序〉傳參數）。看 `review_1fps*.jpg` 每一格、整片看一次（Agent 聽不到聲音：聲音交給下面的驗證與第 9 步的使用者）；有台詞就照 `voice-reply`〈Verify Before Delivery〉做第 3–5 項（`--engine flow --allow-cloud`，Flow 的聲音是合成聲音），`RESULT PASS` 才往下。可再跑上游 `tools/preflight.py` 與退件清單（production-flow〈自審〉）。後製另加的旁白（不是 Flow 片裡的聲音）走 `voice-reply --use narration`，先問男聲或女聲。
9. **人工關卡：使用者看成片。** 要改的鏡回第 6 步重抽，其他鏡不動。
10. **封面與上架包**：封面在 Flow 圖片模式（`x 1`）出 3 張候選給使用者選。上 YouTube 時照上游副本 `agent/skills/upload-pack/` 做，跑它的 `check_pack.py`（字幕用 `assemble_flow.py` 輸出的 `.srt`）；IG、FB 等其他平台不跑 `check_pack.py`（它只認 YouTube 規格），照平台規定與交付表。片尾或說明欄標示 AI 生成與使用的工具（Google Flow 與模型名），平台有 AI 標籤就勾。要配樂另外做（有 `knowledge/music-generation-options.md` 就先讀），混音交給 `video-processing-automation`。

## Gotchas

- **Flow 用專用 Chrome 視窗，不連平常的 Chrome**：macOS 不讓 Agent 讀 Chrome 資料夾，`--autoConnect` 會連不上；專用視窗也讓 Agent 看不到你的網銀與信箱分頁。開工先 `flow_setup.py chrome`。
- **網址是 `flow.google.com`**：舊網址 `labs.google/fx/tools/flow` 和綁舊網址、英文介面的第三方 Flow MCP 都不要用（上游實測會卡在登入逾時）。
- **@語音只有 Omni 1.2 Flash 的「素材」模式能掛**。「影格」模式掛不了聲音，Veo 3.1 Lite 的素材模式也沒有 @語音。同一鏡又要鎖首尾構圖又要講話，就拆成兩鏡。
- **數量一律 `x 1`**：圖片模式常預設 `x 2` 或 `x 4`，每次切模式都要再看一次。多出來的結果就是多扣的點數。
- **一次只送一鏡**，等它生完、下載完才送下一鏡；同時送很多或同時升畫質，容易觸發驗證碼或「異常活動」暫停。
- **4 秒鏡最多約 12 個字**（約每秒 3 字）；超過的句子尾巴會被切掉。`plan`／`check-lines` 只算字數，念得對不對要聽。
- **上傳本機圖片要先 `stage`**：chrome-devtools-mcp 預設只讓上傳系統暫存資料夾裡的檔案，直接給專案路徑會被拒絕。
- **上傳或生成後要在素材清單點一下新檔**：媒體庫有舊圖時，右側預覽常停在舊圖，直接「新增至提示詞」會掛錯圖。
- **展開的下拉選單會擋住其他按鈕**：先按 Escape 或點關閉再操作。
- **影格鏡要寫明沒有人說話**（`nobody speaks, no spoken dialogue`），否則常自己冒出含糊人聲；每鏡都加 `no new people appear, no extra text, no cuts`；角色中途入鏡時改寫成 `no people other than @角色`。
- **首幀只畫動作開始前的單一姿勢**：寫兩個時間點的動作會生成上下或左右分割的拼貼圖。
- **畫面上要清楚的中文字，不交給 Flow 畫**：黑板寫明「上面沒有字」，字用字幕或後製字卡；提示詞加 `no text, no watermark`。
- **`collect` 不會檢查念得對不對**：它只確認影像、長度與音軌數，沒音軌的鏡預設也會收（應有聲的鏡加 `--expect-audio`）。
- **點數以設定面板為準，不要等確認框**：實測圖片 0 點、Omni 1.2 Flash 720p 每秒 3 點（4 秒 12 點）；確認框不一定出現，按下「開始生成」就扣。每日額度與價格隨時會改，每次送出前讀面板上的數字。
- **提示詞裡的 `@角色`、`@Voice` 只是文字**：素材與聲音要從「+ 新增素材」掛（聲音綁在角色上就會一起帶入）；切換素材／影格模式時素材會被自動帶來帶去，每次切完逐格確認。
- **聲音不自己挑**：Flow 的聲音清單沒有口音資訊，提示詞寫「台灣口音國語」也可能跑掉；一定讓使用者選。念錯照 `voice-reply`〈Misread Words〉換寫法重抽，記進 `knowledge/讀音換字表.md`（引擎欄寫 `flow`）。

更多踩坑與出處：[references/pitfalls.md](references/pitfalls.md)。

## 停止條件

- `flow_setup.py check` 不是 `ready=yes`；Flow 專用視窗沒開（`flow_setup.py chrome --check` 是 `down`，先 `flow_setup.py chrome`），或瀏覽器工具的 `list_pages` 失敗。
- Flow 頁面出現登入、reCAPTCHA、帳號驗證或「異常活動」：立刻停手，請使用者在 Flow 專用視窗自己處理，不嘗試繞過。使用者處理完，先 `take_snapshot` 確認那一鏡是不是已經生成或扣點，再決定要不要重送。
- `flow_stage.py gate` 沒過，或這一鏡的點數使用者還沒同意。要刪除 Flow 專案前：刪除是永久的（沒有垃圾桶），先把要留的檔下載好，並告訴使用者救不回來、得到同意才刪。Flow 跳出購買點數、升級方案或同意條款的畫面也停下，交給使用者。
- 說話角色的性別或聲音還沒由使用者確認；片中真實人物沒有本人同意。
- 劇本、角色與聲音、首幀總覽三個人工關卡任何一個沒通過，不進下一步。

## 驗收

- 安裝：`flow_setup.py check` 印出 `RESULT ready=yes`、`CHROME … state=up`；三個 Agent 的新對話都看得到 chrome-devtools 工具，`list_pages` 列得出 Flow 專用視窗的分頁。
- 一支片：`TOOL_EVALUATION.md` 通過驗證且 `paid-google-flow` 是 `selected`；`plan` 是 `errors=0`；每鏡 `collect` 都有 `[ok]` 行；`assemble_flow.py` 印出 `RESULT`、`assemble_report.json` 沒有未處理的 WARN、全片響度在 −16 ± 1 LUFS；有台詞時 `verify_voice_delivery.py` 是 `RESULT PASS`；三個人工關卡與成片都有使用者確認；上 YouTube 時上架包 `check_pack.py` 通過；片尾有 AI 生成標示。
- 回報寫清楚：每鏡用的模式與模型、實際扣的點數、重抽次數、聲音驗證的 STT 引擎、成片與上架包的完整路徑。
- 維護回歸：`PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s "{{SYNC_ROOT}}/skills/google-flow-video/tests"`（離線，用 ffmpeg 合成的假片，不連網、不開瀏覽器）。

## 三 Agent adapter

- 共用步驟：三個 Agent 都用同一支 `flow_setup.py`、`flow_stage.py`、`assemble_flow.py`，同一份 `shots.json` 與 `TOOL_EVALUATION.md`；瀏覽器操作一律是 Flow 專用的 Chrome 視窗（`flow_setup.py chrome` 開），經 chrome-devtools MCP（`list_pages`、`new_page`、`take_snapshot`、`click`、`fill`、`upload_file`、`press_key`、`list_network_requests`）。
- Codex adapter：MCP 名稱沿用既有的 `chrome_devtools` 或新註冊的 `chrome-devtools`（`install --fix-connect` 把連線改好）。Codex 另有自己的瀏覽器工具，呼叫時要指名這個 MCP，否則它可能去用別的瀏覽器（2026-12-07 實測）。sandbox 要能連 `127.0.0.1:9334`、寫片資料夾、專用視窗的下載資料夾（`chrome` 印的 `downloads=`；`collect` 會把檔案搬走）與系統暫存資料夾。等生成時隔 30–45 秒看一次畫面，不寫忙等迴圈。
- Claude adapter：用 chrome-devtools MCP（`claude mcp add --scope user`，由 `install` 處理）。chrome-devtools MCP 不能用時才改用 Claude in Chrome：它操作的是使用者平常的 Chrome，違背專用視窗的用意，所以要先講清楚並得到使用者同意，只動 Flow 分頁；上傳用它的檔案上傳工具。等待：隔 30–45 秒再 `take_snapshot`，中間不在前景跑 `sleep`（Claude Code 會擋），要等更久用背景指令或 Monitor。
- AntiGravity adapter：MCP 寫在 `{{GEMINI_CONFIG}}/mcp_config.json`（`install` 處理），改完到 Settings 的 Customizations，在已安裝的 MCP 清單按 Refresh。無人值守的 `agy -p` 不能回答 MCP 權限詢問，Flow 操作只在互動模式做。互動模式的自動執行設定是 EAGER 時，chrome-devtools 的呼叫不會跳允許，直接執行（2026-12-12 實測）。AntiGravity 的終端機會設 `HTTP_PROXY`；`flow_setup.py` 0.2.2 起連本機偵錯埠不走代理，自己用 `curl` 檢查時要加 `--noproxy '*'`。
- Fallback：Agent 沒有可用的瀏覽器工具時，使用者照 `flow_stage.py plan` 印的逐鏡設定自己在 Flow 操作、下載，Agent 只負責 `collect`、組裝與自審。
- 驗證：`flow_setup.py check` 的 `MCP` 行三個都是 `ready`、`CHROME` 行是 `state=up`；`--connect auto` 第一次連線時 Chrome 會跳允許提示，由使用者按允許。

## 授權

`scripts/` 與 `tests/` 由本 skill 作者撰寫。流程與踩坑說明改寫自 YouTube 頻道「山獅霸的多重宇宙」（GitHub 帳號 mathruffian-dot，<https://github.com/mathruffian-dot>）的 `shanshiba-workflow-pure-flow` 文件。那些文件以姓名標示－非商業性條款釋出（CC BY-NC 4.0，條款見 `creativecommons.org/licenses/by-nc/4.0`）；本 skill 已改寫、重組，並加上三 Agent adapter、點數與工具評估關卡、9:16 組裝與響度規則，因此同樣只限非商業使用。上游程式碼為 MIT，不收進本 skill，由 `flow_setup.py install` 取得參考副本；`chrome-devtools-mcp` 為 Apache-2.0。用 Flow 做出來的影片要遵守 Google 的服務條款，並依平台規定標示 AI 生成。
AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_SKILL_MD_0E95F5A366

# google-flow-video/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/google-flow-video/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/google-flow-video/agents/openai.yaml" <<'AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "Google Flow 雲端拍片"
  short_description: "在已登入的 Chrome 操作 Google Flow 生成首幀、影片與角色聲音，再用 ffmpeg 組成短片"
  default_prompt: "用 $google-flow-video 先檢查安裝，再把這個題目規劃成 Google Flow 短片的分鏡。"
AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_AGENTS_OPENAI_YAML_DEB9755D27

# google-flow-video/references/flow-ui.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/google-flow-video/references/flow-ui.md")"
cat > "{{SYNC_ROOT}}/skills/google-flow-video/references/flow-ui.md" <<'AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_REFERENCES_FLOW_UI_MD_86B847AB0D'
# Google Flow 介面與設定

按鈕名稱照繁體中文介面寫；介面會改版，以當下畫面為準，對不上時先 `take_snapshot` 看實際標籤，不憑本檔猜。

實測：2026-12-07 作者電腦（Google AI Pro 帳號、繁體中文介面）用 chrome-devtools MCP 實拍兩鏡。標「上游」的是 `shanshiba-workflow-pure-flow` 初版的寫法、這次沒測到的。

## 入口與工作區

| 項目 | 內容 |
| :-- | :-- |
| 網址 | `https://flow.google.com/`；專案 `…/project/<uuid>`；點開一張圖或一支影片是 `…/project/<uuid>/edit/<id>`；角色頁 `…/character` |
| 帳號 | Google AI Pro 或 Ultra；免費帳號能用的模型與畫質較少（上游） |
| 連線 | 先 `flow_setup.py chrome` 開 Flow 專用視窗；`list_pages` 找 Flow 分頁，沒有就 `new_page` 開入口網址 |
| 登入判讀 | 未登入：首頁有「使用 Google Flow 建立」。已登入：右上「Google 帳戶」按鈕、專案清單、「新增專案」。`flow_setup.py chrome` 在首頁印 `login=unknown` 是正常的，要看畫面 |
| 專案 | 「新增專案」建一個，名稱預設是日期，點標題文字框可改名 |
| 左側選單 | 所有媒體、圖像、角色、場景、上傳項目、媒體庫、工具、垃圾桶 |
| 浮層 | 下拉選單與面板會攔住外面的點擊；要點別的按鈕先 `press_key Escape` 或點關閉 |

## 設定面板（所有生成共用）

工作區底部的模型膠囊（平常顯示像「Nano Banana 2.1 ▭ x 2」，無障礙名稱是「設定觸發條件」）點開就是設定面板：

- 「圖片」或「影片」；影片再分「素材」「影格」。
- 「顯示比例」（16:9、9:16 等）。
- 「選取模型系列」：圖片有 Nano Banana Pro、2 Lite、2.1；影片有 Omni 1.2 Flash、Veo 3.1 - Lite（Omni 1.1 Flash、Veo 3.1 - Fast／Quality 標「即將於 12月7日停用」）。無障礙名稱一直是「選取模型系列」，看不出目前選了哪個，要看截圖或面板上的字。
- 數量 x 1～x 4，**預設 x 2**，每次都改回 x 1。
- 影片：畫質 360p／720p（預設 720p）、片長滑桿 3～15 秒（每格 1 秒，**預設 8 秒**）。
- 「思考程度」低／中／高：只有 Nano Banana 2.1 有。
- 面板最下面寫**「生成內容會使用 X 點」**：這是送出前唯一一定看得到的點數。

| 生成 | 點數（2026-12-07 實測） |
| :-- | :-- |
| 圖片、角色定妝照 | 0 點 |
| 影片 Omni 1.2 Flash、720p、x 1（素材或影格都一樣） | 每秒 3 點：3 秒 9、4 秒 12、8 秒 24、9 秒 27、15 秒 60 |

每次切模式都重看：比例、模型、片長、數量 x 1、點數。`shots.json` 的 `duration_s` 要和面板上的片長一致，`plan` 依它算台詞字數上限。

## 角色與聲音

- 左側「角色」直接進新角色頁（有 6 張範例卡、上方「返回」「完成」）。輸入區有「描述你的角色…」、「+ 新增素材」、「格式」、開始生成箭頭，下方「上傳」「從專案新增」。
- **模型預設是 Nano Banana 2.1**，從「選取模型系列」改成 Nano Banana Pro。角色頁**沒有數量設定**，一次出 1 張。
- **「格式」不是比例**：它是用 AI 改寫提示詞（會改成英文、加白背景、拿掉「臉要和參考照一樣」）。不要按；誤按就在生成前改回原文。
- 第一次上傳圖片會跳「這張圖像的使用權」（確認你有權利、遵守 Google 使用限制政策，按鈕「取消」「我同意」）。這是同意條款：沒有使用者明確授權就停下。
- 生成後用「編輯名稱」（鉛筆）命名，再按「完成」存檔。角色的主圖是上傳的第一張照片，生成的定妝照在角色的生成記錄裡。其他按鈕：「肖像」「製作身體」「重新生成」「下載圖像」。
- **選取語音**：一份有名字的聲音清單（2026-12-07 共 30 支：男 16、女 13、無性別 1），每支只寫性別、特色、音高，**沒有語言或口音欄位**；每支有「試聽」。選一支按「新增至角色」，角色頁的聲音欄就會顯示名字。中文台詞實測可用（Achird 念「大家好，歡迎來到我的頻道！」，聽寫一字不差）。
- 清單很長時要捲動才讀得到後半段。

## 影片的兩種模式

| | 素材（Ingredients） | 影格（Frames） |
| :-- | :-- | :-- |
| 用在 | 人物開口講話、畫外旁白（要固定聲音） | 鎖死開頭構圖、兩張定稿圖之間的轉場、沒有對白的空景與動作特寫 |
| 掛什麼 | 「+ 新增素材」：分頁「全部、圖像、影片、語音、角色、虛擬化身、上傳的項目」，點項目、右邊出預覽、再按「新增至提示詞」。可同時掛角色與參考圖（實測掛角色＋首幀）。綁了聲音的角色掛上去時，素材格顯示「1 項圖像參考資料」「1 項音訊參考資料」，聲音就一起帶入 | 提示詞上方「開始」「結束」兩格，中間「交換初始和結束影格」。點空格開「選取畫面圖像」視窗，點圖就放進去 |
| 聲音 | 能帶聲音（只限 `Omni 1.2 Flash`） | 不能掛聲音；只寫環境音並註明沒有人說話 |
| 片長 | 3～15 秒；上游建議 4 秒（台詞約 12 字以內） | 同左 |
| 限制 | `Veo 3.1 - Lite` 的素材模式只有 8 秒、沒有聲音（上游） | `Veo 3.1 - Lite` 影格只有 4／6／8 秒（上游） |

- **提示詞裡的 `@角色`、`@Voice` 只是文字**：`fill` 填進去不會變成連到素材的標記，素材一定要從「+ 新增素材」掛。
- **切換素材／影格時素材會被帶來帶去**：素材切到影格，第一張圖自動放進「開始」、角色被拿掉；切回素材，「開始」那張又變成素材。每次切完逐格懸停確認。
- **點已經掛上的素材格或已放圖的「開始」格，會直接移除**，不會先問。
- **「選取畫面圖像」預設選中最近用過的圖**，不是你要的那張，一定要改選。
- 送出後提示詞與素材格會被清空，下一鏡要重新設。
- 工作區另有「Flow 代理」開關，本技能不用。

## 送出與點數

1. 按「開始生成」前，把設定面板的「生成內容會使用 X 點」告訴使用者，同意才按。
2. **確認框不一定會出現**：2026-12-07 實測兩鏡影片都沒有確認框，按下就開始（帳號的「生成前需確認」大概不是「一律」）。有確認框時：數字和使用者同意的一樣才按單次「核准」，不同就取消再問；絕不按「一律核准」。「生成前需確認」是帳號設定，要改先問使用者。
3. 圖片與角色是 0 點，照常生成。
4. 實際扣多少，請使用者在帳戶的點數頁核對（實測沒查餘額）。

## 等生成

- 生成中的格子顯示百分比（例如 32%）；完成時變成帶播放圖示的縮圖，點進去是 `/edit/<id>`。實測 4 秒影片約 1～1.5 分鐘。
- 沒有出現上游寫的「在編輯器中開啟影片」。
- 隔 30–45 秒 `take_snapshot`（或用 chrome-devtools 的 `wait_for`）看一次，不要用 shell 的 sleep 迴圈或很密的輪詢。

## 下載

- 影片頁「下載媒體」選單（實測）：「270p GIF 動畫」「720p 原始大小」「1080p 已提升畫質」「4K 已提升畫質」（4K 停用、旁邊有「升級」）。
- 選「1080p 已提升畫質」會先升畫質再自動下載（實測不到 1 分鐘、沒有標示扣點），提示寫「請勿同時進行多項畫質提升」：一次一支。
- 檔名規則：`<Flow 自動取的英文標題，空白改底線>_<影片 ID 前 8 碼>_1080p.mp4`，存到專用視窗自己的下載資料夾（0.3.1 起；`flow_setup.py chrome` 印的 `downloads=`，舊視窗要關掉重開才生效）。16:9 的 1080p 實測是 1920×1080、24fps；設 4 秒的影片實際 3.92 秒（`collect --expect-seconds 4` 照樣通過）。直式 1080p 的實際尺寸還沒測，`collect` 會印出寬高。
- Veo 3.1 Lite 是原生 720p（上游）。按了沒反應時用 `list_network_requests`（media 類型）看有沒有在傳。
- 下載完用 `flow_stage.py latest-download` 找檔，再 `collect` 搬進鏡頭資料夾。

## 刪除

- **刪除專案是永久的**：首頁專案卡片的「刪除專案」跳出「確定要刪除這項專案嗎？」「你所有的短片、素材和提示詞將永久刪除。」，按「刪除專案」就沒了（2026-12-07 實測）。
- 沒有帳號層級的垃圾桶（`flow.google.com/trash` 是 404）；垃圾桶在各專案左側選單裡，專案刪掉後連它的垃圾桶也打不開。角色與上傳照片跟著專案走，專案刪掉就一起不見。
- 首頁「更多選項」還有「刪除所有專案」。
- 刪除前一定先把要留的影片、圖片下載到本機，並把「這是永久刪除、救不回來」講給使用者聽，得到同意才按。

## 上傳本機圖片

1. `python3 <skill>/scripts/flow_stage.py stage <圖片> --name S01.png`，印出暫存路徑。
2. 用瀏覽器工具的 `upload_file` 傳那個暫存路徑（chrome-devtools-mcp 預設只收系統暫存資料夾；`--workspace` 參數可以另外開放資料夾，本技能不開）。也可以從「+」選單的「上傳媒體」。
3. 傳完在素材清單點一下新檔名，確認預覽換成新圖（角色頁點檔名就直接掛上；工作區還要再按「新增至提示詞」）。
4. 整支片做完 `flow_stage.py clean`。
AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_REFERENCES_FLOW_UI_MD_86B847AB0D

# google-flow-video/references/pitfalls.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/google-flow-video/references/pitfalls.md")"
cat > "{{SYNC_ROOT}}/skills/google-flow-video/references/pitfalls.md" <<'AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_REFERENCES_PITFALLS_MD_5871A3759E'
# 踩坑紀錄

每條都寫「怎麼避開」與出處。出處「上游」指 `mathruffian-dot/shanshiba-workflow-pure-flow` 的實測（2026-12）；「本技能」指整合時在作者電腦上實測或查證的結果。

## 連線與瀏覽器

| 坑 | 怎麼避開 | 出處 |
| :-- | :-- | :-- |
| 第三方 Flow MCP 寫死舊網址與英文按鈕，在繁中介面卡在登入逾時 | 只用官方 `chrome-devtools-mcp` 操作 `flow.google.com` | 上游 |
| chrome-devtools-mcp 不加連線參數時會自己開一個自動化 Chrome，那個 Chrome 沒登入，Google 登入也常被擋 | 一定帶連線參數：本技能預設 `--browserUrl` 連 Flow 專用視窗；上游用 `--autoConnect` | 上游＋本技能（作者電腦的 Codex 設定原本兩個都沒帶） |
| macOS 的隱私保護不讓 Agent（含 Agent 開的終端機）讀 `~/Library/Application Support/Google/Chrome/DevToolsActivePort`，`--autoConnect` 報「macOS denied permission to read DevToolsActivePort」 | 改用 Flow 專用設定檔＋固定本機埠（`flow_setup.py chrome`、`--connect port`），不必給 Agent 完整磁碟取用權限。平常的 Chrome 從 chrome://inspect 開的遠端偵錯（實測在 9222）不回應 `/json/version`，所以也不能改用 `--browserUrl` 連它 | 本技能（2026-12-07 Mac mini、Chrome 158 實測） |
| 專用設定檔要用自己的 `--user-data-dir`：Chrome 不讓預設設定檔用 `--remote-debugging-port` | `flow_setup.py chrome` 把設定檔放在 `GOOGLE_FLOW_VIDEO_HOME/chrome-profile` | 本技能（Chrome 158 實測，專用設定檔的 `/json/version` 正常回應） |
| Codex 有自己的瀏覽器工具，叫它「列出分頁」時可能沒用 chrome-devtools | 指名 MCP 伺服器 `chrome_devtools` | 本技能（2026-12-07 `codex exec` 實測，第一次回報的是另一個瀏覽器） |
| 實拍時影片沒有跳點數確認框，按「開始生成」就開始扣 | 按之前先把設定面板的「生成內容會使用 X 點」告訴使用者並取得同意 | 本技能（2026-12-07 實拍兩鏡） |
| 提示詞裡打 `@Arry`、`@Voice` 不會變成標記 | 角色、參考圖、聲音一律從「+ 新增素材」掛；聲音綁在角色上會一起帶入 | 本技能（實拍） |
| 切換素材／影格模式，素材格被自動帶過去（角色消失、首幀跑進「開始」） | 每次切完逐格懸停確認；「選取畫面圖像」預設選最近用過的圖，要改選 | 本技能（實拍） |
| 角色頁的「格式」按鈕看起來像比例，其實是 AI 改寫提示詞 | 不要按；誤按就在生成前改回原文 | 本技能（實拍） |
| 角色頁模型預設 Nano Banana 2.1、數量面板預設 x 2、片長預設 8 秒 | 每次都改成 Pro、x 1、分鏡寫的秒數 | 本技能（實拍） |
| 第一次上傳照片會跳「這張圖像的使用權」同意框 | 使用者授權才按「我同意」 | 本技能（實拍） |
| 專用視窗開了 Chrome 同步，平常裝的擴充功能（例如 Grammarly）也跟著進來，讀得到提示詞 | 這個視窗不開同步，或停用擴充功能 | 本技能（實拍） |
| 有台詞的片硬把整片推到 −16 LUFS，環境音鏡把平均拉低，限制器把講話壓扁 | 有台詞時以講話鏡為準，整片只過限制器；報告看 `dialogue_lufs` | 本技能（實拍兩鏡：修正前全片 −17.4，修正後講話鏡 −16.0） |
| 以為刪除 Flow 專案會先進垃圾桶，跟使用者說「可以救回」，結果是永久刪除 | 刪除確認框寫「將永久刪除」，帳號層級沒有垃圾桶；刪之前先下載要留的檔、講清楚救不回來、得到同意才按，讀到「永久」就停下再問 | 本技能（2026-12-07 清除實拍資料時犯錯） |
| 以為每次開專用視窗都要重新登入 | 不用：每台電腦登入一次，設定檔會記住；`chrome --stop` 關掉再開仍是登入狀態，Claude 與 Codex 都讀到登入後的首頁 | 本技能（2026-12-07 作者電腦實測） |
| 想讓 Agent 從鑰匙圈讀出密碼、自己填進 Google 登入頁 | 不做：代輸入密碼本來就不允許，Google 也會擋被程式控制的瀏覽器登入，密碼讀出來還會變成明文。改成第一次登入時讓 Chrome 儲存密碼（加密金鑰本來就在鑰匙圈），過期時使用者點一下帳號 | 本技能（2026-12-07 和作者討論後定案） |
| 其他自動化工具的專用 Chrome 常用 9333，兩個一起開會搶埠、MCP 連錯視窗 | Flow 預設用 9334；`check` 與 `chrome` 會看埠上 Chrome 的 `--user-data-dir`，是別的設定檔就停下（`owner=other`） | 本技能 |
| chrome://inspect 開的遠端偵錯每次新連線都要使用者按允許 | 用專用設定檔的 `--remote-debugging-port`，不會跳允許 | 作者電腦實測（Chrome 156） |
| 遠端偵錯會讓 Agent 看到那個 Chrome 的所有分頁 | 用只登入製片帳號的專用設定檔，不和網銀、信箱混用 | 上游 |
| chrome-devtools-mcp 預設會送使用統計，效能工具還會把網址送去 CrUX | 安裝時加 `--no-usage-statistics --no-performance-crux` | 本技能（讀 1.15.0 的 `--help`） |
| `upload_file` 給專案路徑被拒（Access denied） | 先 `flow_stage.py stage` 複製到系統暫存資料夾再上傳 | 上游 |
| 第一次連線 Chrome 會跳允許提示 | 請使用者按允許，Agent 不代按 | 上游 |
| AntiGravity 無人值守模式（`agy -p`）不能回答 MCP 權限詢問 | Flow 只在互動模式操作 | 本技能（沿用 LazyPack Item 02 Blender MCP 的實測） |

## Flow 介面

| 坑 | 怎麼避開 | 出處 |
| :-- | :-- | :-- |
| 圖片模式預設 `x 2`／`x 4` | 每次切模式都把數量改回 `x 1` | 上游 |
| 下拉選單展開後點不到其他按鈕 | 先按 Escape 或點關閉 | 上游 |
| 上傳新圖後預覽還停在舊圖，掛錯首幀 | 在素材清單點新檔名，看預覽換了才新增至提示詞 | 上游 |
| 「一律核准」之後就不會再問點數 | 只按單次「核准」，每鏡都先問使用者 | 上游 |
| 多鏡同時送、同時升畫質，觸發 reCAPTCHA 或 `PUBLIC_ERROR_UNUSUAL_ACTIVITY` 暫停 | 一次一鏡，生完下載完再送下一鏡；跳驗證就停手交給使用者 | 上游 |
| 按下載沒反應 | 用 `list_network_requests` 看 media 請求確認有沒有在傳 | 上游 |
| 等生成時用 shell sleep 卡住 Agent | 隔 30–45 秒看一次畫面 | 上游 |

## 影片與聲音

| 坑 | 怎麼避開 | 出處 |
| :-- | :-- | :-- |
| 影格模式掛 @語音會報錯 | 講話與旁白用素材模式；又要鎖構圖又要講話就拆成兩鏡 | 上游 |
| Veo 3.1 Lite 素材模式沒有 @語音、只有 8 秒 | 講話鏡用 Omni 1.2 Flash | 上游 |
| 4 秒鏡台詞太長，句尾被切 | 4 秒約 12 字；`plan`／`check-lines` 先算 | 上游 |
| 沒掛 @語音，每鏡聲音不一樣 | 每個角色在角色頁綁一支聲音，講話鏡一定掛 @Voice；旁白也固定一支 | 上游 |
| 口音跑成大陸腔、句尾突然斷掉 | 提示詞寫台灣口音國語、說完輕輕閉嘴停一下；仍不行就換寫法重抽 | 上游 |
| 影格鏡自己冒出含糊人聲 | 寫 `nobody speaks, no spoken dialogue` | 上游 |
| 短鏡裡自己切鏡、冒出路人 | 加 `no new people appear, no extra text, no cuts` | 上游 |
| 首幀寫兩個時間點的動作，生成分割拼貼 | 只畫動作開始前的單一姿勢 | 上游 |
| 黑板、牆面出現亂碼字 | 寫 `nothing written on it`、`no text, no watermark`；要清楚的字用字幕或後製 | 上游 |
| 免費方案 Omni 最高只有 720p | 成片仍組成 1080p（放大）；畫質要求高時告知使用者方案限制 | 上游 |

## 下載與組裝

| 坑 | 怎麼避開 | 出處 |
| :-- | :-- | :-- |
| macOS 不讓 Agent 讀 `~/Downloads`，`latest-download` 卡住後報 `Interrupted system call` | 專用視窗改存到自己的下載資料夾，不必開放整個下載資料夾給 Agent | 本技能（2026-12-23） |
| 沒音軌的鏡也被收進來 | 應有聲的鏡 `collect` 加 `--expect-audio` | 上游（本技能加了這個參數） |
| 下載到別鏡的檔案 | `collect --expect-seconds` 檢查長度 | 本技能 |
| 重抽後的新檔蓋掉舊版 | `collect` 預設不覆寫；`--replace` 把舊檔改名 `flow_raw.prev-*.mp4` 留著 | 本技能 |
| 上游組裝腳本只出 16:9，9:16 素材會被加黑邊塞進橫式畫面 | 本技能的 `assemble_flow.py` 依 `aspect_ratio` 出 1080×1920 | 本技能 |
| 上游逐鏡用 loudnorm 動態模式，只有環境音的鏡也被拉到 −16 LUFS，粉筆聲和講話一樣大 | 有台詞的鏡拉到 −16、只有環境音的鏡 −24，用固定增益；全片再補一次增益與限制器 | 本技能（和 `local-ai-short-film` 記過的 loudnorm 兩段式會退回動態模式同一件事） |
| Windows 的 ffmpeg drawtext 吃到中文絕對路徑會當掉 | 字型與字幕文字檔複製到暫存資料夾、用英數相對檔名 | 上游（本技能沿用） |
| 長台詞字幕超出畫面 | 自動換行；報告列出超過兩行的鏡 | 本技能 |
| 上游 `preflight.py` 的直式規格寫死 1088×1904，9:16 成片的 `spec` 一項會不通過 | 規格看 `assemble_report.json` 與 ffprobe；preflight 只用響度、頓挫與實播簽核 | 本技能（讀上游 `tools/preflight.py`） |
| 審查總表最後多一列黑格 | 已修：照整秒數算格數 | 本技能 |
| 某一鏡聲音比畫面短（Flow 偶爾會），接片後後面每一鏡的聲音都提早，程式還不報錯 | 每鏡以畫面長度為準：聲音起點歸零（`aresample` 的 `first_pts=0`）、太短用 `apad` 補、太長截掉；報告用實際封包長度比對成片聲音與畫面 | 本技能（獨立稽核實測；上游組裝腳本一樣有這個問題） |
| 一鏡寫多人台詞陣列，字幕與 `.srt` 變成程式碼字串 | `plan` 判錯誤、組裝拒絕；一鏡一人說話 | 本技能（獨立稽核實測） |
| 直式片混進橫式的鏡會默默補黑邊 | 組裝報告列出比例不同的鏡 | 本技能（獨立稽核實測） |
| 上游自審清單的 `stutter.py check <資料夾>`、`blurcheck.py --clips <資料夾>` 照寫會失敗 | 逐檔給 `work/*/flow_raw.mp4` | 上游寫錯（讀上游 `tools/stutter.py`、`blurcheck.py`） |
| `gate` 印的建議列原樣貼上就能過驗證 | 理由欄改成 `<…>` 空格，沒改寫就會被擋 | 本技能（獨立稽核實測） |
| 直式字幕放太低，被 Reels／Shorts 下方的說明文字與按鈕蓋住 | 直式預設離底部 20%，`--sub-bottom` 可調 | 本技能（保留題測試） |
| 上架包自查 `check_pack.py` 只認 YouTube（橫式封面、一定要 srt），IG 直式片照做會卡住 | 上 YouTube 才跑它；`assemble_flow.py` 會輸出 `.srt` | 本技能（保留題測試） |
| 每鏡都寫 `no new people appear`，角色中途入鏡時互相衝突 | 改寫成 `no people other than @角色` | 本技能（保留題測試） |
| 上游片尾範本與印章圖是 CC BY-NC 素材 | 營利片不用 | 本技能（讀上游 `LICENSE-docs.md`） |
AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_REFERENCES_PITFALLS_MD_5871A3759E

# google-flow-video/references/production-flow.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/google-flow-video/references/production-flow.md")"
cat > "{{SYNC_ROOT}}/skills/google-flow-video/references/production-flow.md" <<'AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_REFERENCES_PRODUCTION_FLOW_MD_88063F63FE'
# 製作細節

`SKILL.md`〈做片流程〉每一步要用到的格式、提示詞寫法、自審清單與上游副本裡的東西。`<skill>` 指本技能資料夾，`<up>` 指上游參考副本（`flow_setup.py check` 印的 `UPSTREAM path=`）。

## 片資料夾

```text
<片>/
├── TOOL_EVALUATION.md        video-tool-evaluation 產出，paid-google-flow = selected
├── 劇本.md
├── shots.json
├── first/                    本機留存的首幀、尾幀（Flow 媒體庫裡也有）
├── work/<shot_id>/flow_raw.mp4   collect 收進來的各鏡原檔（重抽時舊版改名 flow_raw.prev-*.mp4）
├── cut/                      assemble_flow.py 的輸出
└── youtube/                  上架包
```

專案入口檔照三 Agent 寫法：根目錄 `AGENTS.md`（可由 `<up>/agent/CLAUDE.md範本.md` 改寫，把裡面的路徑換成本技能的指令），旁邊放只含 `@AGENTS.md` 的薄 `CLAUDE.md`。使用者退件或糾正過的做法寫進這份 `AGENTS.md` 最上面，下一鏡、下一支片照做；不要改上游副本（改了以後 `flow_setup.py install` 的 `git pull --ff-only` 會停下）。

## shots.json

```json
{
  "project": "chalk_demo",
  "aspect_ratio": "16:9",
  "model": "Omni 1.2 Flash",
  "outputs": 1,
  "shots": [
    {"shot_id": "S01", "video_mode": "ingredients", "duration_s": 4, "first_frame": "first/S01.png",
     "dialogue": "同學們，這題其實很簡單！", "audio_mode": "flow_voice_ingredients",
     "first_frame_prompt": "…", "prompt": "…@teacher … @Voice …「同學們，這題其實很簡單！」…"},
    {"shot_id": "S02", "video_mode": "frames", "duration_s": 4, "first_frame": "first/S02.png",
     "dialogue": "", "audio_mode": "flow_ambient_only", "prompt": "… nobody speaks, no spoken dialogue …"}
  ]
}
```

| 欄位 | 說明 |
| :-- | :-- |
| `aspect_ratio` | `16:9` 或 `9:16`；`assemble_flow.py` 依它輸出 1920×1080 或 1080×1920（它另外支援 `1:1`，給 Muse 片用） |
| `model` | 預設模型；單鏡可另寫 `model` |
| `outputs` | 一定是 1 |
| `shot_id` | 單一安全名稱（會變成資料夾名） |
| `video_mode` | `ingredients`（素材，講話與旁白）或 `frames`（影格，要有 `first_frame`、不能有台詞） |
| `duration_s` | 秒數，預設 4；台詞上限照比例（8 秒約 24 字） |
| `dialogue` | 這鏡要念的話；會燒成字幕、寫進 `.srt`，也要一字不差寫進 `prompt` |
| `audio_mode` | 記錄用：`flow_voice_ingredients`（角色開口）、`flow_voice_offscreen_ingredients`（畫外旁白）、`flow_ambient_only` |
| `first_frame`、`first_frame_prompt` | 首幀檔與生成首幀的提示詞 |
| `trim_start_s`、`trim_s`、`voice_wav`、`clip_sound_db` | 選填，只影響 `assemble_flow.py`：用原檔的哪一段、換成外接旁白（檔案放鏡頭資料夾）、旁白底下留多少原聲（-14 是比旁白低 14 LU）。有 `voice_wav` 的鏡，`plan` 不要求台詞寫進 `prompt` |
| `source` | 和 Muse 混用時，每一鏡都寫 `flow` 或 `muse`；`plan` 會略過 Muse 鏡 |

`flow_stage.py plan` 檢查的錯誤：模式不對、影格鏡有台詞或沒首幀、Veo 掛台詞、多個結果、shot_id 重複或不安全。WARN：台詞沒寫進 prompt、講話鏡沒掛 @Voice、影格鏡沒寫沒有人說話、台詞超過字數。

## 提示詞

只寫結構，不照抄固定段落；畫面風格先照使用者指示與個人風格，沒有才用上游的暖色電影感（黃金時刻窗光、85mm 大光圈淺景深、暖調底片色）。

- **角色定妝照**：胸上或中近景單張人像（不要三視圖拼貼）；寫死年齡、臉型、髮型、眼鏡框、上衣顏色材質；結尾 `no text, no watermark`。
- **首幀**：引用角色；動作鏡只寫動作開始前的那一個姿勢；黑板要寫明是乾淨的（例如 `chalkboard is completely blank`）；結尾 `no text, no watermark`。
- **素材鏡（講話）**：（`@角色`、`@Voice` 寫在提示詞裡只是文字，方便人讀；角色與聲音一定要從「+ 新增素材」掛上）角色用固定的聲音說「台詞原文」、台灣口音國語、表情與一個手勢、說完輕輕閉嘴停一下；景別與運鏡（固定機位或很慢的推近）；`no new people appear, no extra text, no cuts`。
- **素材鏡（畫外旁白）**：掛場景參考圖與 `@Voice`，畫面寫「沒有人入鏡」，旁白者在畫面外說「台詞原文」。
- **影格鏡**：描述開始畫格到結束畫格之間的動作或運鏡，寫出要的環境音或動作音，加 `no cuts, no extra text, nobody speaks, no spoken dialogue`。

## 寫劇本

讀 `<up>/agent/skills/shanshiba-drama/SKILL.md` 與它的 `references/`（九個階段、主題錨點、入戲檢查、讀本試映、審稿清單；Flow 版已對齊 4 秒鏡）。另外照上游的規則：

- 開寫前先問齊人物、場景、走向、風格與禁則。
- 一鏡一人說話；動作寫看得見的行為，反轉要能從前面的線索回頭看懂。
- 避開多人混戰與複雜快打；校園片的學生角色不拿手機、老師不碰學生。
- 文字讀本試映（選用）：只跑 `<up>/tools/assemble_read.py <shots.json>`（直式加 `--vertical`），先用純文字時間軸看節奏。上游讀本說明第 1 步的草圖工具（`make_storyboard.py`、`img25.py`）Flow 版沒有，略過。
- 上游審稿清單（`references/checklists.md`）裡 H3、Veda、`voice_ref`、Seedance 的條目是本機 H3 版留下的，不適用 Flow，照 Flow 的規則判斷。

上游子技能預設寫給單一 Agent、資料夾結構也不同：三 Agent 的入口與本技能的指令以 `SKILL.md` 為準。

## 自審

`assemble_flow.py` 已產出 1fps 審查總表與 `assemble_report.json`（每鏡響度、增益、字幕行數、講話鏡響度 `dialogue_lufs`、全片響度與峰值）。有台詞的片以講話鏡 −16 LUFS 為準，全片平均會被環境音鏡拉低，是正常的。再做：

1. 逐格看 `review_1fps*.jpg`、整片看一次；聲音由第 2 項的驗證與使用者的成片關卡把關（Agent 聽不到）。
2. 有台詞：`voice-reply`〈Verify Before Delivery〉第 3–5 項，例如
   `python-tools-python {{SYNC_ROOT}}/skills/voice-reply/scripts/verify_voice_delivery.py --media cut/<片名>_1080p.mp4 --script <台詞稿.txt> --engine flow --loudness -16 --allow-cloud`。
3. 上游審查工具（選用，需要 numpy，用 `python-tools-python` 跑）：`<up>/tools/preflight.py check <成片>`（規格、響度、頓挫、整片實播簽核）、`framecheck.py <成片>`、`stutter.py check work/*/flow_raw.mp4`、`blurcheck.py work/*/flow_raw.mp4`（兩支都要逐檔給影片；`blurcheck.py --clips` 找的是 H3 的 `h3/<鏡>/clip.mp4`，Flow 片沒有這個結構；它們的門檻是為 H3 的頓挫與糊邊訂的，Flow 片只當參考）、`split_frame_check.py <首幀資料夾>`。9:16 成片的 `spec` 一項會不通過（見 pitfalls），規格改看 `assemble_report.json`。
4. 退件清單，逐格人工看：多手多腳或手指變形；路人突然出現或消失；主角換臉、換衣服或髮型；牆面、衣服、黑板出現亂碼字；台詞被切掉、念錯、口音跑掉或雜音太大；鏡頭自己跳切；字幕錯字或擋到重點；剪接點明暗跳動、動作不連貫。

不合格就回 Flow 重抽那一鏡（點數再問一次），用成片時間碼加鏡號回報；合格的鏡不重拍，也不靠硬剪藏穿幫。

## 片尾、音效與封面

- 片尾範本：`<up>/templates/ending/`（`render_ending.py` 與設定範例），要的話接在成片後面再組一次。範本與 `templates/seals/` 的圖是 CC BY-NC 素材，營利片不要用。
- 音效：`<up>/sfx/` 58 個 Freesound CC0 音效（清單在 `sfx/manifest.json`），補 Flow 沒生出來的動作音。
- 封面與上架包：`<up>/agent/skills/upload-pack/`，封面用 Flow 圖片模式（`x 1`）出 3 張候選；自查用它 `scripts/` 裡的 `check_pack.py`，對 `<片>/youtube` 跑。

## 外部審核（選用）

`<up>/agent/skills/codex-review/` 說明怎麼叫 Codex CLI 審劇本、成片或要公開的內容；命令列 Codex 的模型照 `core-rules.md`〈跨環境與腳本執行一致性規範〉第 4 點。
AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_REFERENCES_PRODUCTION_FLOW_MD_88063F63FE

# google-flow-video/scripts/assemble_flow.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/google-flow-video/scripts/assemble_flow.py")"
cat > "{{SYNC_ROOT}}/skills/google-flow-video/scripts/assemble_flow.py" <<'AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_SCRIPTS_ASSEMBLE_FLOW_PY_F35DE91B38'
#!/usr/bin/env python3
"""把 Google Flow 或 Muse 下載的各鏡影片（<work-dir>/<shot_id>/flow_raw.mp4 或 muse_raw.mp4）組成成片，只用
ffmpeg／ffprobe。兩種來源可以混在同一支片。

做的事：
  - 每鏡統一畫面：16:9 → 1920x1080，9:16 → 1080x1920，1:1 → 1080x1080（比例不同就補黑邊，不裁切）、24 fps、yuv420p
  - 台詞燒成字幕（自動換行；字型、字色、底框可用參數換成個人風格）
  - 響度：先量每鏡的整合響度，用固定增益拉到目標（有台詞的鏡 -16 LUFS、只有環境音的鏡 -24 LUFS）。
    有台詞的片以講話鏡為準，接完只用限制器壓峰值，不再整片加增益（環境音鏡會把整片平均拉低，硬推回 -16
    會讓限制器壓扁講話）；沒有台詞的片才把整片補到目標。不用 loudnorm 的動態模式，鏡與鏡之間的相對大小不變
  - 沒有音軌的鏡補上靜音軌，接片時不會錯位
  - 每鏡選填欄位：`trim_start_s`、`trim_s`（只用原檔的一段）；`voice_wav`（鏡頭資料夾裡的旁白檔，換掉原聲；旁白比
    畫面長時先多用原檔，不夠才把最後一格停住）；`clip_sound_db`（有旁白時保留原聲當底，例如 -14 表示比旁白低
    14 LU）；`audio_mode: "silent"`（不要原聲）；`caption`（只上字幕、沒有人念，和 `dialogue` 二選一）；
    `target_lufs`（這一鏡自己的響度）
  - `continue_from` 接起來的幾鏡，環境音用同一個增益：有人講話就跟第一個講話的鏡，
    沒有就跟旁白底下的原聲，再沒有就跟第一鏡；接點不會忽大忽小
  - 輸出資料夾已經有成片時，上一版整組移到 <out-dir>/prev-<時間>/
  - 輸出 <片名>_1080p.mp4、<片名>_720p.mp4、<片名>.srt（有台詞時；上架包用）、review_1fps*.jpg（每秒一格的審查總表）、
    assemble_report.json
  - 直式字幕預設離底部 20%，避開 Reels／Shorts 下方的說明文字與按鈕（--sub-bottom 可改）

用法：
  python3 assemble_flow.py shots.json --out-dir cut --work-dir work [--title 片名] [--font 字型檔]
結束代碼：0 完成，1 失敗，2 用法或輸入錯
"""
from __future__ import annotations
from pathlib import Path
import argparse, json, math, os, re, shutil, subprocess, sys, tempfile, time

SOURCES = {"flow": "flow_raw.mp4", "muse": "muse_raw.mp4"}
SIZES = {"16:9": ((1920, 1080), (1280, 720)), "9:16": ((1080, 1920), (720, 1280)), "1:1": ((1080, 1080), (720, 720))}
CLOSING = "，、；：。！？」』）》〉…,.!?;:)"       # never at the start of a subtitle line
LOUD_ENOUGH = 2.0        # LU a talking shot may sit away from the target before it is worth a warning
ROOM_TOO_LOW = -35.0     # LUFS a wordless shot can fall to before its sound is as good as gone
BED_TOO_LOW = 10.0       # LU a bed may end up below what was asked for
BED_TOO_LOUD = -8.0      # dB under the narrator; above this the clip competes with the voice
JOINT_STEP = 3.0          # dB between two clips that continue each other; the room tone audibly jumps above this
LONG_FREEZE = 1.0         # seconds of held last frame that already looks like a stall
DEVICE_NAMES = frozenset("CON PRN AUX NUL".split()) | {f"{kind}{n}" for kind in ("COM", "LPT") for n in range(1, 10)}
SILENCE_FLOOR = -60.0     # integrated loudness at or below this counts as silent
FONT_CANDIDATES = (
    "~/Library/Fonts/NotoSansTC-Bold.otf",
    "~/Library/Fonts/NotoSansTC[wght].ttf",
    "~/Library/Fonts/GenSekiGothic2TW-B.otf",
    "/Library/Fonts/NotoSansTC-Bold.otf",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "C:/Windows/Fonts/msjhbd.ttc",
    "C:/Windows/Fonts/msjh.ttc",
) + tuple(str(Path("/usr/share/fonts") / sub / "NotoSansCJK-Bold.ttc") for sub in ("noto-cjk", "opentype/noto"))


class AssembleError(Exception):
    pass


def run(command: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    done = subprocess.run(command, cwd=None if cwd is None else str(cwd), capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        tail = "\n".join(done.stderr.strip().splitlines()[-12:])
        raise AssembleError(f"指令失敗（{done.returncode}）：{' '.join(command[:6])} …\n{tail}")
    return done


def probe(path: Path) -> dict:
    res = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format",
               "-show_entries", "stream=codec_type,width,height,r_frame_rate", str(path)])
    return json.loads(res.stdout or "{}")


def duration(path: Path) -> float:
    try:
        return float(probe(path).get("format", {}).get("duration") or 0)
    except (AssembleError, ValueError):
        return 0.0


def stream_seconds(path: Path) -> tuple[float, float]:
    """(video, audio) seconds actually carried, summed from the packets: a container's stream duration still reads
    full length when the audio has a hole in it (the sound-drift bug), the packet sum does not. 0.0 when unknown."""
    def total(selector: str) -> float:
        try:
            out = run(["ffprobe", "-v", "error", "-select_streams", selector, "-show_entries", "packet=duration_time",
                       "-of", "csv=p=0", str(path)]).stdout
        except AssembleError:
            return 0.0
        return sum(float(x) for x in out.split() if re.fullmatch(r"[0-9.]+", x))
    return total("v:0"), total("a:0")


def dialogue_text(shot: dict) -> str:
    """Same rule as flow_stage.py: `dialogue` wins whenever the key exists; `line` only without it; strings only."""
    value = shot["dialogue"] if "dialogue" in shot else shot.get("line")
    if value is None:
        return ""
    if not isinstance(value, str):
        raise AssembleError("台詞要寫成字串，多句用換行分開；先跑分鏡檢查（plan）")
    return re.sub(r"\s*\n\s*", "\n", value.strip())      # a blank line would end the .srt cue early


def picture_size(path: Path) -> tuple[int, int]:
    """(width, height) as stored; (0, 0) when there is no picture."""
    for track in probe(path).get("streams", []):
        if track.get("codec_type") == "video":
            return int(track.get("width") or 0), int(track.get("height") or 0)
    return 0, 0


def has_audio(path: Path) -> bool:
    return any(s.get("codec_type") == "audio" for s in probe(path).get("streams", []))


def measure_lufs(path: Path, start: float = 0.0, length: float | None = None) -> tuple[float, float]:
    """(integrated LUFS, true peak dBTP) of the first audio stream, or of one stretch of it; (-inf, -inf) when silent
    or unmeasurable."""
    part = (["-ss", f"{start:.3f}"] if start else []) + (["-t", f"{length:.3f}"] if length else [])
    cmd = ["ffmpeg", "-hide_banner", "-nostats", *part, "-i", str(path), "-map", "0:a:0",
           "-af", "loudnorm=print_format=json", "-f", "null", "-"]
    log = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace").stderr
    found = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", log, re.S)
    if not found:
        return float("-inf"), float("-inf")
    data = json.loads(found[-1])
    try:
        i, tp = float(data["input_i"]), float(data["input_tp"])
    except (KeyError, ValueError, TypeError):
        return float("-inf"), float("-inf")
    return (i if math.isfinite(i) else float("-inf")), (tp if math.isfinite(tp) else float("-inf"))


def safe_name(name: str, label: str) -> str:
    if (not name or name != name.strip() or name in {".", ".."} or name.endswith(".")
            or re.search(r'[<>:"/\\|?*\x00-\x1f]', name) or Path(name).name != name
            or name.split(".")[0].upper() in DEVICE_NAMES):
        raise AssembleError(f"{label} 不能用：{name!r}（只能是單一名稱，不含資料夾或特殊符號）")
    return name


def raw_clip(folder: Path, sid: str, source: object = None) -> Path:
    """The one downloaded clip of this shot. Two sources in one folder is for the shot list to settle, not to guess."""
    if source is not None and source not in SOURCES:
        raise AssembleError(f"{sid}：source 要是 {' 或 '.join(SOURCES)}（現在是 {source!r}）")
    names = [SOURCES[source]] if source else list(SOURCES.values())
    found = [folder / n for n in names if (folder / n).is_file()]
    if not found:
        raise AssembleError(f"{sid}：{folder} 裡找不到 {' 或 '.join(names)}（先用 flow_stage.py collect 收進來）")
    if len(found) > 1:
        raise AssembleError(f"{sid}：{folder} 同時有 {' 和 '.join(p.name for p in found)}，在分鏡寫 source: flow 或 muse")
    return found[0]


def number(shot: dict, key: str, sid: str, *, positive: bool) -> float | None:
    value = shot.get(key)
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise AssembleError(f"{sid}：{key} 要是數字（現在是 {value!r}）")
    if positive and value <= 0:
        raise AssembleError(f"{sid}：{key} 要大於 0（現在是 {value}）")
    return float(value)


def find_font(given: str | None) -> Path | None:
    if given:
        p = Path(given).expanduser()
        if not p.is_file():
            raise AssembleError(f"找不到 --font 指定的字型：{given}")
        return p.resolve()
    for cand in [os.environ.get("FLOW_SUB_FONT", "")] + list(FONT_CANDIDATES):
        if cand:
            p = Path(cand).expanduser()
            if p.is_file():
                return p.resolve()
    return None


def units(text: str) -> float:
    return sum(0.55 if ord(ch) < 0x2E80 else 1.0 for ch in text)


def break_at(line: str, coming: str) -> int:
    """Where to cut a full line: after punctuation in its second half when there is some, and never so that the next
    line starts with a closing mark."""
    cut = max(line.rfind(p) for p in "，、；：。！？,;:!? ")
    if cut >= len(line) // 2:
        while cut < len(line) - 1 and line[cut + 1] in CLOSING:
            cut += 1
        if cut < len(line) - 1 or coming not in CLOSING:
            return cut + 1
    if coming not in CLOSING:
        return len(line)
    keep = len(line)
    while keep and line[keep - 1] in CLOSING:
        keep -= 1
    return keep - 1 if keep > 1 else len(line)       # carry the last character over together with the mark


def wrap(text: str, max_units: float) -> str:
    """Break a subtitle by display width (CJK = 1, Latin = 0.55). One closing mark may hang past the limit; two lines
    are advice, not enforced: long text gets as many lines as it needs and the report flags them."""
    lines = []
    for part in text.split("\n"):
        cur = ""
        for ch in part:
            if cur and units(cur + ch) > max_units + (1.0 if ch in CLOSING else 0.0):
                at = break_at(cur, ch)
                lines.append(cur[:at].rstrip())
                cur = cur[at:].lstrip()
            cur += ch
        if cur.strip():
            lines.append(cur.strip())
    return "\n".join(lines)


def subtitle_size(size: tuple[int, int], given: int | None = None) -> tuple[int, float]:
    """(font size, line width in units) for this canvas."""
    w, h = size
    fontsize = given or (round(h * 0.040) if h > w else round(h * 0.048))
    return fontsize, (w * 0.86) / fontsize


def drawtext_supports_align() -> bool:
    help_text = subprocess.run(["ffmpeg", "-hide_banner", "-h", "filter=drawtext"], capture_output=True,
                               encoding="utf-8", errors="replace").stdout
    return "text_align" in help_text


def shot_name(shot: dict, idx: int) -> str:
    return safe_name(str(shot.get("shot_id") or shot.get("id") or "S%02d" % idx), "shot_id")


def screen_text(shot: dict) -> str:
    """What the subtitle shows: the spoken line, or a caption nobody says."""
    line, caption = dialogue_text(shot), dialogue_text({"dialogue": shot.get("caption")})
    if line and caption:
        raise AssembleError("dialogue（有人念）和 caption（只上字幕）只能寫一個")
    return line or caption


def kept_window(shot: dict, sid: str, raw: Path) -> tuple[float, float, float | None, float]:
    """(start, seconds left from there, seconds asked for, seconds kept) of the clip."""
    picture, _sound = stream_seconds(raw)
    total = picture or duration(raw)        # the shot lasts as long as its picture: longer sound is cut, shorter padded
    if total <= 0:
        raise AssembleError(f"{sid}：{raw} 讀不出長度")
    begin = number(shot, "trim_start_s", sid, positive=False) or 0.0
    if not 0 <= begin < total:
        raise AssembleError(f"{sid}：trim_start_s 是 {begin:g}，原檔只有 {total:.2f} 秒")
    wanted = number(shot, "trim_s", sid, positive=True)
    return begin, total - begin, wanted, min(total - begin, wanted or total)


def uses_clip_sound(shot: dict) -> bool:
    return not shot.get("voice_wav") and str(shot.get("audio_mode") or "").strip().lower() != "silent"


def level_gain(target: float, measured: float) -> float:
    return max(-30.0, min(30.0, target - measured))


def joined_gains(shots: list[dict], args) -> dict[str, tuple[float, str]]:
    """{shot_id: (gain, the narrated shot that set it, or "")} for the room tone in each run of clips that grow out of each other. It is one sound all the way
    through, so the whole run gets one gain, set by the first of these the run has: a talking shot's own gain, the
    quietest bed asked for under a narrator, the first wordless shot's gain."""
    runs: list[list[tuple[str, dict]]] = []
    home: dict[str, list] = {}
    for idx, shot in enumerate(shots, 1):
        sid = shot_name(shot, idx)
        run_of = home.get(str(shot.get("continue_from") or ""))
        if run_of is None:
            run_of = []
            runs.append(run_of)
        run_of.append((sid, shot))
        home[sid] = run_of
    shared: dict[str, tuple[float, str]] = {}
    for members in (r for r in runs if len(r) > 1):
        talking, beds, wordless, follow = [], [], [], []
        for sid, shot in members:
            raw = raw_clip(args.work_dir / sid, sid, shot.get("source"))
            muted = str(shot.get("audio_mode") or "").strip().lower() == "silent"
            under = number(shot, "clip_sound_db", sid, positive=False) if shot.get("voice_wav") and not muted else None
            if not (uses_clip_sound(shot) or under is not None) or not has_audio(raw):
                continue
            begin, _left, _wanted, secs = kept_window(shot, sid, raw)
            loud = measure_lufs(raw, begin, secs)[0]
            if loud <= SILENCE_FLOOR:
                continue
            own = number(shot, "target_lufs", sid, positive=False)
            if under is not None:
                beds.append((level_gain((args.lufs if own is None else own) + under, loud), sid))
                follow.append(sid)
            elif dialogue_text(shot):
                talking.append((level_gain(args.lufs if own is None else own, loud), ""))      # the room behind speech is right as it is
            else:
                wordless.append((level_gain(args.ambient_lufs if own is None else own, loud), ""))
                if own is None:
                    follow.append(sid)
        pick = talking[:1] or ([min(beds)] if beds else []) or wordless[:1]
        shared.update({sid: pick[0] for sid in follow if pick})
    return shared


def blame(sid: str) -> str:
    return f"先看 {sid} 的 clip_sound_db 是不是寫得太低（通常 -14），是就調高；不是的話，是它的原聲太大，換掉它或不要接續"


def build_shot(idx: int, shot: dict, args, size: tuple[int, int], tmp: Path, font_name: str | None,
               align_ok: bool, shared: dict[str, tuple[float, str]]) -> tuple[Path, dict]:
    sid = shot_name(shot, idx)
    raw = raw_clip(args.work_dir / sid, sid, shot.get("source"))
    try:
        line, shown = dialogue_text(shot), screen_text(shot)
    except AssembleError as exc:
        raise AssembleError(f"{sid}：{exc}")
    w, h = size
    begin, usable, wanted, secs = kept_window(shot, sid, raw)
    own_target = number(shot, "target_lufs", sid, positive=False)
    notes = []
    if wanted and wanted > usable + 1 / args.fps:
        notes.append(f"trim_s 要 {wanted:g} 秒，原檔從 {begin:g} 秒起只剩 {usable:.2f} 秒")
    voice = None
    freeze = 0.0
    if shot.get("voice_wav"):
        voice = args.work_dir / sid / safe_name(str(shot["voice_wav"]), f"{sid} 的 voice_wav")
        voice_secs = (stream_seconds(voice)[1] or duration(voice)) if voice.is_file() else 0.0   # packets: MP3 headers lie
        if voice_secs <= 0:
            raise AssembleError(f"{sid}：旁白檔 {voice} 不存在或讀不出長度")
        if voice_secs > secs:                  # more of the clip first, a held last frame only for what is still missing
            longer = min(usable, voice_secs)
            if wanted and longer > wanted + 1 / args.fps:
                notes.append(f"旁白比 trim_s 長，多用了 {longer - secs:.1f} 秒原檔；看一下多出來的畫面能不能用")
            freeze = voice_secs - longer
            secs = longer + freeze
    # Whole frames, so sound and picture end together at every joint; rounded up when a voice sets the length.
    frames = max(1, math.ceil(secs * args.fps - 1e-3) if voice and voice_secs >= secs - 1e-6 else round(secs * args.fps))
    secs = frames / args.fps
    clip_db = number(shot, "clip_sound_db", sid, positive=False)
    keep_clip_sound = str(shot.get("audio_mode") or "").strip().lower() != "silent" and (voice is None or clip_db is not None)
    vf = [f"scale={w}:{h}:force_original_aspect_ratio=decrease", f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black",
          f"fps={args.fps}", "setsar=1", "format=yuv420p"]
    vf.append(f"tpad=stop_mode=clone:stop_duration={freeze + 0.2:.3f}")         # -frames:v below cuts it to length
    info = {"shot_id": sid, "seconds": round(secs, 3), "dialogue": line, "source": raw.name, "notes": notes}
    if shown and not line:
        info["caption"] = shown
    if voice:
        info["voice_wav"] = voice.name
    if freeze > 0:
        info["frozen_tail_s"] = round(freeze, 2)
    sw, sh = picture_size(raw)
    if sw and sh:
        info["source_size"] = f"{sw}x{sh}"
        if abs((sw / sh) / (w / h) - 1) > 0.02:
            info["aspect_mismatch"] = True
    if shown and font_name and not args.no_subs:
        portrait = h > w
        fontsize, line_units = subtitle_size(size, args.sub_size)
        text = wrap(shown, line_units)
        (tmp / f"{sid}_sub.txt").write_bytes(text.encode("utf-8"))      # Windows text mode would double each line break
        bottom = args.sub_bottom if args.sub_bottom is not None else (0.20 if portrait else 0.06)
        margin = round(h * bottom)
        opts = [f"fontfile='{font_name}'", f"textfile='{sid}_sub.txt'", "expansion=none", f"fontsize={fontsize}",
                f"fontcolor={args.sub_color}", f"borderw={max(2, fontsize // 14)}", f"bordercolor={args.sub_border_color}",
                "box=1", f"boxcolor={args.sub_box_color}", f"boxborderw={max(8, fontsize // 4)}",
                f"line_spacing={fontsize // 5}", "x=(w-text_w)/2", f"y=h-text_h-{margin}"]
        if align_ok:
            opts.append("text_align=C")
        vf.append("drawtext=" + ":".join(opts))
        info["subtitle_lines"] = text.count("\n") + 1
    seg = tmp / f"{idx:03d}_{sid}.mov"
    cut = ["-frames:v", str(frames), "-t", f"{secs + 0.5 / args.fps:.6f}", seg.name]     # the sound is trimmed exactly in its filter
    common_v = ["-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(args.fps)]
    common_a = ["-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]     # AAC per shot adds a few ms at each joint
    fill = f"apad,atrim=end={secs:.6f}"
    seek = ["-ss", f"{begin:.3f}"] if begin else []
    to_stereo = "aresample=48000:async=1:first_pts=0,aformat=channel_layouts=stereo"
    if voice:
        said, _tp = measure_lufs(voice)
        if said <= SILENCE_FLOOR:
            raise AssembleError(f"{sid}：旁白檔 {voice.name} 沒有聲音")
        target = args.lufs if own_target is None else own_target
        gain = level_gain(target, said)
        info.update(measured_lufs=round(said, 2), gain_db=round(gain, 2), target_lufs=target)
        graph = f"[0:v:0]{','.join(vf)}[v];[1:a:0]{to_stereo},volume={gain:.2f}dB,{fill}[say]"
        under = measure_lufs(raw, begin, secs)[0] if keep_clip_sound and has_audio(raw) else float("-inf")
        if under > SILENCE_FLOOR:
            asked = level_gain(target + clip_db, under)
            run_gain, setter = shared.get(sid, (asked, ""))
            bed = min(asked, run_gain)
            info["clip_sound_db"] = clip_db
            if setter and asked - bed > BED_TOO_LOW:
                notes.append(f"原聲比要求的再小 {asked - bed:.0f} LU，因為接續的一整串跟著 {setter} 壓低。{blame(setter)}")
            info["clip_sound_gain_db"] = round(bed, 2)
            graph += (f";[0:a:0]{to_stereo},volume={bed:.2f}dB,{fill}[bed]"
                      ";[say][bed]amix=inputs=2:duration=longest:normalize=0[a]")
        else:
            graph += ";[say]anull[a]"
        run(["ffmpeg", "-y", "-hide_banner", *seek, "-i", str(raw), "-i", str(voice), "-filter_complex", graph,
             "-map", "[v]", "-map", "[a]", *common_v, *common_a, *cut], cwd=tmp)
    elif keep_clip_sound and has_audio(raw):
        lufs, _tp = measure_lufs(raw, begin, secs)       # only the stretch that is kept
        info["measured_lufs"] = None if lufs == float("-inf") else round(lufs, 2)
        if lufs <= SILENCE_FLOOR:
            af = f"{to_stereo},{fill}"
            info["gain_db"] = 0.0
        else:
            target = own_target if own_target is not None else args.lufs if line else args.ambient_lufs
            gain = level_gain(target, lufs)
            if sid in shared:
                gain, setter = shared[sid]
                target = round(lufs + gain, 2)
                info["gain_shared_in_run"] = True
                if setter and target < ROOM_TOO_LOW:
                    notes.append(f"環境音只剩 {target} LUFS，幾乎聽不見，因為接續的一整串跟著 {setter} 壓低。{blame(setter)}，或給這一鏡 target_lufs")
                if target > args.lufs + 1:
                    notes.append(f"接續鏡的聲音 {target} LUFS，比講話還大；用 target_lufs 壓低，或在這裡換鏡")
            af = f"{to_stereo},volume={gain:.2f}dB,{fill}"
            info["gain_db"] = round(gain, 2)
            info["target_lufs"] = target
        run(["ffmpeg", "-y", "-hide_banner", *seek, "-i", str(raw), "-map", "0:v:0", "-map", "0:a:0",
             "-vf", ",".join(vf), "-af", af, *common_v, *common_a, *cut], cwd=tmp)
    else:
        info["audio"] = "none (silence added)"
        if line and str(shot.get("audio_mode") or "").strip().lower() != "silent":
            notes.append("有台詞，但原檔沒有聲音；重新下載、重抽，或配旁白")
        run(["ffmpeg", "-y", "-hide_banner", *seek, "-i", str(raw), "-f", "lavfi",
             "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v:0", "-map", "1:a:0", "-vf", ",".join(vf),
             "-af", f"atrim=end={secs:.6f}", *common_v, *common_a, *cut], cwd=tmp)
    return seg, info


def srt_time(sec: float) -> str:
    ms = int(round(sec * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_srt(shots: list[dict], path: Path) -> str | None:
    """One cue per shot with dialogue, spanning that shot (times from the measured clip lengths)."""
    cues, clock = [], 0.0
    for info in shots:
        start, clock = clock, clock + float(info.get("seconds") or 0)
        words = info.get("dialogue") or info.get("caption")
        if words:
            cues.append(f"{len(cues) + 1}\n{srt_time(start)} --> {srt_time(max(start, clock - 0.05))}\n{words}\n")
    if not cues:
        return None
    path.write_text("\n".join(cues), encoding="utf-8")
    return path.name


def review_sheets(film: Path, out_dir: Path, portrait: bool) -> list[str]:
    total = max(1, int(duration(film) + 0.5))          # what fps=1 yields; one more would add a black tile
    cols, per_page, thumb = (6, 48, 180) if portrait else (4, 48, 384)
    for old in out_dir.glob("review_1fps*.jpg"):
        old.unlink()
    names = []
    pages = math.ceil(total / per_page)
    for page in range(pages):
        start = page * per_page
        count = min(per_page, total - start)
        rows = math.ceil(count / cols)
        name = "review_1fps.jpg" if pages == 1 else f"review_1fps_{page + 1:02d}.jpg"
        run(["ffmpeg", "-y", "-hide_banner", "-ss", str(start), "-t", str(count), "-i", str(film),
             "-vf", f"fps=1,scale={thumb}:-2,tile={cols}x{rows}", "-frames:v", "1", "-q:v", "3", str(out_dir / name)])
        names.append(name)
    return names


def keep_previous(out_dir: Path, title: str) -> None:
    """Move the last version of this film aside as a set, so a new cut never overwrites the one the user approved."""
    names = {f"{title}_1080p.mp4", f"{title}_720p.mp4", f"{title}.srt", "assemble_report.json"}
    try:                                          # the last film here may have had another title
        names |= {str(n) for n in json.loads((out_dir / "assemble_report.json").read_text(encoding="utf-8"))["outputs"]}
    except (OSError, ValueError, KeyError, TypeError):
        pass
    old = sorted({out_dir / Path(n).name for n in names if (out_dir / Path(n).name).is_file()} | set(out_dir.glob("review_1fps*.jpg")))
    if not old:
        return
    stamp = time.strftime("prev-%Y%m%d-%H%M%S")
    folder, n = out_dir / stamp, 1
    while folder.exists():
        n += 1
        folder = out_dir / f"{stamp}-{n}"
    folder.mkdir(parents=True)
    for p in old:
        p.replace(folder / p.name)
    print(f"[note] 上一版移到 {folder}")


def joint_advice(before: dict, here: dict, room: list[float]) -> str:
    """What to change so the room tone meets at the joint, or that nothing in the shot list can do it."""
    cover = "加配樂蓋過，或不要用接續"
    for shot, own, other in ((here, room[1], room[0]), (before, room[0], room[1])):
        if shot.get("voice_wav"):
            value = round(shot["clip_sound_db"] + other - own)
            return (f"把 {shot['shot_id']} 的 clip_sound_db 改成 {value}" if value <= BED_TOO_LOUD
                    else f"{shot['shot_id']} 的原聲本來就大，調到一樣會蓋過旁白，所以{cover}")
    if before.get("dialogue") and here.get("dialogue"):
        return f"兩鏡都在講話，音量要照講話調，所以{cover}"
    return "拿掉或調近 target_lufs，或" + cover


def assemble(args) -> dict:
    raw_spec = args.shots_json.read_text(encoding="utf-8-sig")
    spec = json.loads(raw_spec)
    shots = spec.get("shots") if isinstance(spec, dict) else spec
    if not shots:
        raise AssembleError("分鏡檔沒有任何鏡頭")
    aspect = args.aspect or (spec.get("aspect_ratio") if isinstance(spec, dict) else None) or "16:9"
    if aspect not in SIZES:
        raise AssembleError(f"比例只能是 {'、'.join(SIZES)}（現在是 {aspect}）")
    title = safe_name(str(args.title or (spec.get("project") if isinstance(spec, dict) else "") or args.shots_json.stem),
                      "片名（--title 或 project）")
    (big, small) = SIZES[aspect]
    needs_subs = any(screen_text(s) for s in shots) and not args.no_subs
    shared = joined_gains(shots, args)
    font = find_font(args.font)
    if needs_subs and not font:
        raise AssembleError("找不到中文字型；用 --font 指定字型檔，或確定不要字幕時加 --no-subs")
    args.out_dir.mkdir(parents=True, exist_ok=True)
    report = {"title": title, "aspect": aspect, "fps": args.fps, "font": str(font) if font else None,
              "target_lufs": args.lufs, "ambient_lufs": args.ambient_lufs, "shots": []}
    with tempfile.TemporaryDirectory(prefix="flow_assemble_") as tmp_s:
        tmp = Path(tmp_s)
        font_name = None
        if font and needs_subs:
            font_name = f"subfont{font.suffix.lower()}"
            shutil.copyfile(font, tmp / font_name)   # ASCII relative name: avoids drawtext path issues on Windows
        align_ok = drawtext_supports_align()
        segs = []
        spoken: list[tuple[float, float]] = []      # (seconds, LUFS) of each finished dialogue segment
        for idx, shot in enumerate(shots, 1):
            seg, info = build_shot(idx, shot, args, big, tmp, font_name, align_ok, shared)
            segs.append(seg)
            if info.get("dialogue") or info.get("voice_wav"):
                seg_lufs, _ = measure_lufs(seg)
                if seg_lufs > SILENCE_FLOOR:
                    info["out_lufs"] = round(seg_lufs, 2)
                    spoken.append((info["seconds"], seg_lufs))
            report["shots"].append(info)
        (tmp / "list.txt").write_bytes("".join(f"file '{s.name}'\n" for s in segs).encode("utf-8"))
        joined = tmp / "joined.mov"
        run(["ffmpeg", "-y", "-hide_banner", "-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", joined.name],
            cwd=tmp)
        lufs, _tp = measure_lufs(joined)
        keep_previous(args.out_dir, title)
        out_big = args.out_dir / f"{title}_1080p.mp4"
        limit = 10 ** (args.true_peak / 20)
        limiter = f"alimiter=limit={limit:.4f}:level=0:attack=5:release=50"
        if spoken:
            total = sum(sec for sec, _ in spoken)
            report["dialogue_lufs"] = round(10 * math.log10(sum(sec * 10 ** (l / 10) for sec, l in spoken) / total), 2)
            af = limiter                                  # speech is already on target; only catch peaks
            report["final_gain_db"] = 0.0
        elif lufs <= SILENCE_FLOOR:
            af = "anull"
            report["final_gain_db"] = 0.0
        else:
            gain = max(-20.0, min(20.0, args.lufs - lufs))
            af = f"volume={gain:.2f}dB,{limiter}"
            report["final_gain_db"] = round(gain, 2)
        run(["ffmpeg", "-y", "-hide_banner", "-i", str(joined), "-map", "0:v:0", "-map", "0:a:0", "-c:v", "copy",
             "-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out_big)])
    out_small = args.out_dir / f"{title}_720p.mp4"
    run(["ffmpeg", "-y", "-hide_banner", "-i", str(out_big), "-vf", f"scale={small[0]}:{small[1]}",
         "-c:v", "libx264", "-crf", "22", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
         "-movflags", "+faststart", str(out_small)])
    final_i, final_tp = measure_lufs(out_big)
    report["final_lufs"] = None if final_i == float("-inf") else round(final_i, 2)
    report["final_true_peak"] = None if final_tp == float("-inf") else round(final_tp, 2)
    report["seconds"] = round(duration(out_big), 3)
    srt_name = write_srt(report["shots"], args.out_dir / f"{title}.srt")
    report["outputs"] = ([out_big.name, out_small.name] + ([srt_name] if srt_name else [])
                         + review_sheets(out_big, args.out_dir, big[1] > big[0]))
    report["warnings"] = [f"{s['shot_id']}：字幕 {s['subtitle_lines']} 行，太長，考慮縮短或拆鏡"
                          for s in report["shots"] if s.get("subtitle_lines", 0) > 2]
    report["warnings"] += [f"{s['shot_id']}：來源 {s['source_size']} 和成片比例 {aspect} 不同，補了黑邊；確認是不是下載錯比例"
                           for s in report["shots"] if s.get("aspect_mismatch")]
    report["warnings"] += [f"{s['shot_id']}：{n}" for s in report["shots"] for n in s.pop("notes")]
    report["warnings"] += [f"{s['shot_id']}：講話響度 {s['out_lufs']} LUFS，離目標 {s.get('target_lufs', args.lufs):g} 超過 {LOUD_ENOUGH:g} LU，聽一下這一鏡"
                           for s in report["shots"] if "out_lufs" in s and abs(s["out_lufs"] - s.get("target_lufs", args.lufs)) > LOUD_ENOUGH]
    by_id = {s["shot_id"]: s for s in report["shots"]}
    order = [shot_name(shot, idx) for idx, shot in enumerate(shots, 1)]
    for idx in range(1, len(shots)):
        here, before = by_id[order[idx]], by_id[order[idx - 1]]
        if shots[idx].get("continue_from") != order[idx - 1]:      # not joined on screen, so nothing to hear
            continue
        room = [s.get("clip_sound_gain_db") if s.get("voice_wav") else s.get("gain_db") for s in (before, here)]
        joint = f"{before['shot_id']}→{here['shot_id']}：接續的兩鏡"
        chosen = any(str(shots[k].get("audio_mode") or "").strip().lower() == "silent" for k in (idx - 1, idx))
        if (room[0] is None) != (room[1] is None) and not chosen:
            report["warnings"].append(joint + "只有一邊留原聲，底噪會突然出現或消失；旁白鏡加 clip_sound_db，或加配樂蓋過")
        if None not in room and abs(room[1] - room[0]) > JOINT_STEP:
            report["warnings"].append(f"{joint}原聲各調了 {room[0]} 和 {room[1]} dB，接點的環境音會跳一下；" + joint_advice(before, here, room))
    report["warnings"] += [f"{s['shot_id']}：旁白比畫面長，最後一格停了 {s['frozen_tail_s']} 秒；縮短旁白或換長一點的鏡"
                           for s in report["shots"] if s.get("frozen_tail_s", 0) > LONG_FREEZE]
    v_len, a_len = stream_seconds(out_big)
    if v_len and a_len and abs(v_len - a_len) > 0.1:
        report["warnings"].append(f"成片聲音 {a_len:.2f} 秒和畫面 {v_len:.2f} 秒差超過 0.1 秒，聲音可能錯位")
    if "dialogue_lufs" in report:
        if not any(s.get("target_lufs") is not None for s in shots) and abs(report["dialogue_lufs"] - args.lufs) > 1.0:
            report["warnings"].append(f"講話鏡響度 {report['dialogue_lufs']} LUFS，離目標 {args.lufs} 超過 1 LU，先聽再決定")
    elif report["final_lufs"] is not None and abs(report["final_lufs"] - args.lufs) > 1.0:
        report["warnings"].append(f"全片響度 {report['final_lufs']} LUFS，離目標 {args.lufs} 超過 1 LU（限制器壓了很多峰值時會這樣，先聽再決定）")
    report_text = json.dumps(report, indent=2, ensure_ascii=False)
    (args.out_dir / "assemble_report.json").write_text(report_text + "\n", encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(prog="assemble_flow.py", description="把 Google Flow 或 Muse 的各鏡影片接成成片，只用 ffmpeg")
    p.add_argument("shots_json", type=Path)
    p.add_argument("--work-dir", required=True, type=Path, help="放 <shot_id>/flow_raw.mp4 或 muse_raw.mp4 的資料夾")
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--title", help="片名（預設 shots.json 的 project）")
    p.add_argument("--aspect", choices=sorted(SIZES), help="覆寫 shots.json 的 aspect_ratio")
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--lufs", type=float, default=-16.0, help="全片與有台詞鏡的目標響度（預設 -16）")
    p.add_argument("--ambient-lufs", type=float, default=-24.0, help="只有環境音的鏡（預設 -24）")
    p.add_argument("--true-peak", type=float, default=-1.5, help="限制器上限 dBFS（預設 -1.5）")
    p.add_argument("--font", help="字幕字型檔（預設找 Noto Sans TC、源石黑體、黑體）；也可設環境變數 FLOW_SUB_FONT")
    p.add_argument("--sub-size", type=int, help="字幕字級（預設依畫面高度）")
    p.add_argument("--sub-color", default="white")
    p.add_argument("--sub-border-color", default="black@0.85")
    p.add_argument("--sub-box-color", default="black@0.45", help="字幕底框，例如 0x33251D@0.85")
    p.add_argument("--sub-bottom", type=float, help="字幕離底部的高度比例（預設直式 0.20、橫式 0.06）")
    p.add_argument("--no-subs", action="store_true", help="不燒字幕（.srt 照樣輸出）")
    args = p.parse_args(argv)
    args.shots_json = args.shots_json.expanduser().resolve()
    args.work_dir = args.work_dir.expanduser().resolve()
    args.out_dir = args.out_dir.expanduser().resolve()
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            print(f"[error] 找不到 {tool}；先安裝 ffmpeg", file=sys.stderr)
            return 2
    if not args.shots_json.is_file():
        print(f"[error] 找不到分鏡檔：{args.shots_json}", file=sys.stderr)
        return 2
    try:
        report = assemble(args)
    except (AssembleError, json.JSONDecodeError, OSError) as problem:
        sys.stderr.write(f"[error] {problem}\n")
        return 1
    for name in report["outputs"]:
        print(f"[ok] {args.out_dir / name}")
    for w in report["warnings"]:
        print(f"[WARN] {w}")
    print(f"RESULT seconds={report['seconds']} lufs={report['final_lufs']} dialogue_lufs={report.get('dialogue_lufs')} "
          f"true_peak={report['final_true_peak']} "
          f"aspect={report['aspect']} shots={len(report['shots'])} warnings={len(report['warnings'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_SCRIPTS_ASSEMBLE_FLOW_PY_F35DE91B38

# google-flow-video/scripts/flow_setup.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/google-flow-video/scripts/flow_setup.py")"
cat > "{{SYNC_ROOT}}/skills/google-flow-video/scripts/flow_setup.py" <<'AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_SCRIPTS_FLOW_SETUP_PY_7C28FECA18'
#!/usr/bin/env python3
"""google-flow-video 的安裝與檢查（只用 Python 標準函式庫；Windows、macOS、Linux 共用）。

子指令：
  check [--connect port|auto] [--skip-upstream]
                                唯讀：前置軟體、Chrome、三個 Agent 的 chrome-devtools MCP、上游參考副本（只用 Muse 的人
                                不需要副本，加 --skip-upstream 就不算進 ready）
  status                        check 再多查上游有沒有新 commit
  install [--dry-run]           clone／更新上游參考副本，幫還沒有的 Agent 註冊 chrome-devtools MCP
          [--agent A] [--connect port|auto] [--fix-connect] [--skip-mcp] [--skip-upstream]
  chrome [--url U]              開 Flow 專用的 Chrome 視窗（已開就不重開，只補開 U 的分頁），再看是否停在登入頁
                                `muse-video` 共用這個視窗：--url https://muse.ai/（登入狀態要看畫面）
  chrome --check | --stop       只看狀態（埠、是不是本工具的設定檔、登入）／關掉專用視窗

連線方式（--connect）：
  port（預設）：Flow 專用的 Chrome 設定檔放在 GOOGLE_FLOW_VIDEO_HOME/chrome-profile，用固定的本機埠開遠端偵錯
        （預設 9334，GOOGLE_FLOW_CHROME_PORT 可改；避開其他自動化專用 Chrome 常用的 9333）；MCP 帶
        --browserUrl http://127.0.0.1:<埠>。Agent 只看得到這個視窗，看不到使用者平常的分頁。每台電腦由使用者在這個
        視窗自己登入一次 Google（Agent 不輸入密碼），設定檔會記住；登入過期時 chrome 停在登入頁並以 3 結束。設定檔含登入狀態，只能放在本機，
        不能放在雲端同步資料夾或 git 裡。macOS 的隱私保護會擋住 Agent 讀 Chrome 資料夾裡的 DevToolsActivePort，
        而 chrome://inspect 開的遠端偵錯每次連線都要使用者按允許，所以 auto 在 macOS 常連不上，port 不受影響。
  auto：連使用者平常開的 Chrome（--autoConnect，Chrome 144 以上，要在 chrome://inspect/#remote-debugging 勾允許）。
MCP 一律是官方 chrome-devtools-mcp（Apache-2.0，安裝當下抓最新版），並關掉使用統計與 CrUX 網址回傳。既有設定只在
加 --fix-connect 時改成指定的連線方式；改設定檔前在同一個資料夾留一份權限 600 的備份。這個埠只綁本機，但本機其他程式
也能控制那個視窗：只登入製片用的帳號，不用時關掉視窗。上游副本只當參考資料，本腳本不執行上游的任何程式。

最後一行固定是 RESULT。結束代碼：0 就緒或完成，1 有項目沒就緒或失敗，2 用法錯，3 專用視窗停在登入頁
"""
from __future__ import annotations
from pathlib import Path
import argparse, json, os, re, shutil, signal, subprocess, sys, time
import datetime as _dt
import urllib.parse
import urllib.request

UPSTREAM_REPO = "mathruffian-dot/shanshiba-workflow-pure-flow"
UPSTREAM_URL = f"https://github.com/{UPSTREAM_REPO}.git"
FLOW_URL = "https://flow.google.com/"
MCP_NAME = "chrome-devtools"
CODEX_NAMES = ("chrome_devtools", "chrome-devtools")
PACKAGE = "chrome-devtools-mcp@latest"
PRIVACY_FLAGS = ("--no-usage-statistics", "--no-performance-crux")
CONNECT_FLAGS_WITH_VALUE = ("--browserUrl", "--browser-url", "-u", "--wsEndpoint", "--ws-endpoint", "-w")
CONNECT_FLAGS_ALONE = ("--autoConnect", "--auto-connect")
DEFAULT_PORT = 9334            # 9333 is often taken by another automation's dedicated Chrome
CLOUD_PARTS = ("CloudStorage", "GoogleDrive", "Google Drive", "Dropbox", "OneDrive", "Mobile Documents", ".git")
SIGN_IN = re.compile(r"accounts\.google\.com/(?:v\d/)?(?:signin|ServiceLogin|AccountChooser|InteractiveLogin)", re.I)
EXIT_LOGIN = 3
MIN_CHROME = 144
MIN_NODE = 20
AGENTS = ("codex", "claude", "antigravity")


def say(msg: str) -> None:
    print(msg, flush=True)


def run(cmd: list[str], timeout: int = 60, cwd: Path | None = None) -> subprocess.CompletedProcess:
    folder = None if cwd is None else str(cwd)
    cmd = [shutil.which(cmd[0]) or cmd[0], *cmd[1:]]      # npm installs codex and claude as .cmd files on Windows
    return subprocess.run(cmd, cwd=folder, timeout=timeout, capture_output=True, encoding="utf-8", errors="replace")


# ---------------------------------------------------------------- paths and connection

def flow_home() -> Path:
    given = os.environ.get("GOOGLE_FLOW_VIDEO_HOME")
    if given:
        return Path(given).expanduser()
    data = os.environ.get("AGENT_DATA_HOME")
    if data:
        return Path(data).expanduser() / "google-flow-video"
    if os.name == "nt":
        return Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "agent-tools" / "google-flow-video"
    return Path.home() / ".local" / "share" / "agent-tools" / "google-flow-video"


def upstream_dir() -> Path:
    return flow_home() / "upstream"


def profile_dir() -> Path:
    return Path(os.environ.get("GOOGLE_FLOW_CHROME_PROFILE") or flow_home() / "chrome-profile").expanduser()


def download_dir() -> Path:
    """Where the dedicated window saves files. Its own folder, because macOS keeps agents out of ~/Downloads until the
    user allows it, and because an agent has no business seeing what else is in there (2026-12-23)."""
    return Path(os.environ.get("GOOGLE_FLOW_DOWNLOADS") or flow_home() / "downloads").expanduser()


def set_download_dir(prof: Path) -> str:
    """Point the closed profile at download_dir(); Chrome rewrites this file while it runs, so never call it then."""
    target = download_dir()
    target.mkdir(parents=True, exist_ok=True)
    prefs = prof / "Default" / "Preferences"
    try:
        data = json.loads(prefs.read_text(encoding="utf-8")) if prefs.is_file() else {}
    except (OSError, ValueError):
        return "unreadable"             # leave a file we cannot parse alone
    want = {"default_directory": str(target), "prompt_for_download": False}
    if all((data.get("download") or {}).get(k) == v for k, v in want.items()):
        return "unchanged"
    data["download"] = {**(data.get("download") or {}), **want, "directory_upgrade": True}
    data["savefile"] = {**(data.get("savefile") or {}), "default_directory": str(target)}
    prefs.parent.mkdir(parents=True, exist_ok=True)
    fresh = prefs.with_name("Preferences.new")
    fresh.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    fresh.replace(prefs)
    return "set"


def profile_problem(prof: Path) -> str | None:
    """The profile holds the Google login: refuse folders that sync to the cloud or sit in a repo."""
    text = str(prof.resolve())
    hit = next((part for part in CLOUD_PARTS if part in text), None)
    return f"{prof} 在雲端同步或 git 資料夾裡（{hit}），設定檔含登入狀態，只能放本機" if hit else None


def flow_port() -> int:
    try:
        port = int(os.environ.get("GOOGLE_FLOW_CHROME_PORT", str(DEFAULT_PORT)))
    except ValueError:
        return DEFAULT_PORT
    return port if 1024 <= port <= 65535 else DEFAULT_PORT


def browser_url() -> str:
    return f"http://127.0.0.1:{flow_port()}"


def gemini_mcp_config() -> Path:
    base = os.environ.get("GEMINI_CONFIG")
    return (Path(base).expanduser() if base else Path.home() / ".gemini" / "config") / "mcp_config.json"


def codex_config() -> Path:
    return Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))).expanduser() / "config.toml"


def connect_args(mode: str) -> list[str]:
    return ["--browserUrl", browser_url()] if mode == "port" else ["--autoConnect"]


def npx_command() -> list[str]:
    """How an agent starts npx. On Windows npx is a .cmd file, which most launchers can only run through cmd."""
    return ["cmd", "/c", "npx"] if os.name == "nt" else ["npx"]


def mcp_args(mode: str) -> list[str]:
    return ["-y", PACKAGE, *connect_args(mode), *PRIVACY_FLAGS]


# ---------------------------------------------------------------- prerequisites

def parse_major(text: str) -> int | None:
    m = re.search(r"(\d+)\.\d+", text or "")
    return int(m.group(1)) if m else None


def chrome_executable() -> list[str] | None:
    """How to start Chrome with extra arguments on this OS, or None."""
    if sys.platform == "darwin":
        for base in ("/Applications", str(Path.home() / "Applications")):
            if (Path(base) / "Google Chrome.app").exists():
                return ["open", "-na", str(Path(base) / "Google Chrome.app"), "--args"]
        return None
    if os.name == "nt":
        roots = [os.environ.get(k) for k in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")]
        for root in filter(None, roots):
            exe = Path(root) / "Google" / "Chrome" / "Application" / "chrome.exe"
            if exe.is_file():
                return [str(exe)]
        return None
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        if shutil.which(name):
            return [name]
    return None


def chrome_major() -> int | None:
    cands: list[list[str]] = []
    if sys.platform == "darwin":
        for base in ("/Applications", str(Path.home() / "Applications")):
            exe = Path(base) / "Google Chrome.app/Contents/MacOS/Google Chrome"
            if exe.exists():
                cands.append([str(exe), "--version"])
    elif os.name == "nt":
        for hive in ("HKCU", "HKLM"):
            cands.append(["reg", "query", rf"{hive}\Software\Google\Chrome\BLBeacon", "/v", "version"])
    else:
        for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
            if shutil.which(name):
                cands.append([name, "--version"])
    for cmd in cands:
        try:
            out = run(cmd, timeout=20)
        except (OSError, subprocess.TimeoutExpired):
            continue
        major = parse_major(out.stdout + out.stderr)
        if major:
            return major
    return None


def main_chrome_port_file() -> Path:
    if sys.platform == "darwin":
        base = Path.home() / "Library/Application Support/Google/Chrome"
    elif os.name == "nt":
        base = Path(os.environ.get("LOCALAPPDATA") or "") / "Google" / "Chrome" / "User Data"
    else:
        base = Path.home() / ".config/google-chrome"
    return base / "DevToolsActivePort"


def autoconnect_state() -> str:
    """For --connect auto: on / off-or-unknown / blocked-by-os (the file exists but this process may not read it)."""
    f = main_chrome_port_file()
    try:
        if not f.is_file():
            return "off-or-unknown"
        with f.open("rb") as handle:
            handle.read(1)
        return "on"
    except PermissionError:
        return "blocked-by-os"
    except OSError:
        return "off-or-unknown"


# The debugging port is on this machine, so never ask a proxy for it. A sandboxed agent terminal
# (AntiGravity's sets HTTP_PROXY) otherwise sends 127.0.0.1 to the proxy, gets HTTP 400 and reports a
# running Chrome as down (2026-12-12). An explicit empty ProxyHandler ignores the proxy variables.
_LOOPBACK = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def probe_port(port: int | None = None, timeout: float = 2.0) -> str | None:
    """The Chrome version string when a debuggable Chrome answers on 127.0.0.1:<port>, else None."""
    url = f"http://127.0.0.1:{port or flow_port()}/json/version"
    try:
        with _LOOPBACK.open(url, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
    except (OSError, ValueError):
        return None
    ws = str(data.get("webSocketDebuggerUrl") or "")
    return str(data.get("Browser") or "Chrome") if ws.startswith("ws://") else None


def list_targets(port: int | None = None) -> list[dict]:
    try:
        with _LOOPBACK.open(f"http://127.0.0.1:{port or flow_port()}/json/list", timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
    except (OSError, ValueError):
        return []
    return [d for d in data if isinstance(d, dict) and d.get("type") == "page"]


def site_of(url: str) -> str:
    host = urllib.parse.urlsplit(url).netloc.lower()
    return host[4:] if host.startswith("www.") else host


def open_tab(url: str) -> bool:
    """Open `url` in the running window unless a tab of that site (or, for Flow, its Google sign-in) is already there."""
    urls = [str(p.get("url") or "") for p in list_targets()]
    if any(site_of(u) == site_of(url) for u in urls) or (site_of(url) == site_of(FLOW_URL) and any(map(SIGN_IN.search, urls))):
        return True
    ask = urllib.request.Request(f"{browser_url()}/json/new?{urllib.parse.quote(url, safe=':/')}", method="PUT")
    try:
        with _LOOPBACK.open(ask, timeout=5):
            return True
    except OSError:
        return False


def login_state(pages: list[dict]) -> str:
    """required: a Google sign-in tab and no Flow project tab; ok: a Flow project is open; unknown otherwise."""
    urls = [str(p.get("url") or "") for p in pages]
    if any("flow.google.com/project/" in u for u in urls):
        return "ok"
    if any(SIGN_IN.search(u) for u in urls):
        return "required"
    return "unknown"


def chrome_processes() -> list[tuple[int, str]]:
    """(pid, command line) of main Chrome processes (no --type=) on POSIX; [] where ps is not available."""
    if os.name == "nt" or not shutil.which("ps"):
        return []
    try:
        out = run(["ps", "-axo", "pid=,command="], timeout=15).stdout
    except (OSError, subprocess.TimeoutExpired):
        return []
    found = []
    for line in out.splitlines():
        pid, _, cmd = line.strip().partition(" ")
        if "--remote-debugging-port=" in cmd and "--type=" not in cmd and pid.isdigit():
            found.append((int(pid), cmd))
    return found


def port_owner(port: int | None = None) -> str:
    """flow / other / unknown: whose Chrome answers on the port, judged from its --user-data-dir."""
    port = port or flow_port()
    mine = f"--user-data-dir={profile_dir()}"
    for _pid, cmd in chrome_processes():
        if f"--remote-debugging-port={port}" in cmd:
            return "flow" if mine in cmd else "other"
    return "unknown"


def tool_version(cmd: list[str]) -> str | None:
    if not shutil.which(cmd[0]):
        return None
    try:
        out = run(cmd, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return None
    text = (out.stdout or out.stderr).strip().splitlines()
    return text[0] if text else ""


def prereqs() -> tuple[dict, bool]:
    node = tool_version(["node", "--version"])
    node_major = parse_major(node or "")
    chrome = chrome_major()
    info = {
        "python": f"{sys.version_info.major}.{sys.version_info.minor}",
        "node": node or "missing",
        "npx": "ok" if shutil.which("npx") or shutil.which("npx.cmd") else "missing",
        "ffmpeg": "ok" if shutil.which("ffmpeg") else "missing",
        "ffprobe": "ok" if shutil.which("ffprobe") else "missing",
        "git": "ok" if shutil.which("git") else "missing",
        "chrome": str(chrome) if chrome else "missing",
    }
    ok = (sys.version_info >= (3, 9) and node_major is not None and node_major >= MIN_NODE and info["npx"] == "ok"
          and info["ffmpeg"] == "ok" and info["ffprobe"] == "ok" and chrome is not None and chrome >= MIN_CHROME)
    return info, ok


# ---------------------------------------------------------------- MCP args

def connection_of(args: list[str]) -> str | None:
    """'port:<url>' / 'ws' / 'auto' / None (the MCP would launch its own automated Chrome)."""
    for i, a in enumerate(args):
        key, _, inline = a.partition("=")
        if key in ("--browserUrl", "--browser-url", "-u"):
            value = inline or (args[i + 1] if i + 1 < len(args) else "")
            return f"port:{value.rstrip('/')}"
        if key in ("--wsEndpoint", "--ws-endpoint", "-w"):
            return "ws"
        if key in CONNECT_FLAGS_ALONE:
            return "auto"
    return None


def classify(args: list[str], want: str = "port") -> str:
    if "chrome-devtools-mcp" not in " ".join(args):
        return "conflict"
    have = connection_of(args)
    if have is None:
        return "no-connect"
    if want == "port":
        return "ready" if have == f"port:{browser_url()}" else "wrong-mode"
    return "ready" if have == "auto" else "wrong-mode"


def rewrite_args(args: list[str], want: str) -> list[str]:
    """Drop every connection flag, put the wanted one right after the package name, add missing privacy flags."""
    kept: list[str] = []
    skip = False
    for a in args:
        if skip:
            skip = False
            continue
        key = a.partition("=")[0]
        if key in CONNECT_FLAGS_ALONE:
            continue
        if key in CONNECT_FLAGS_WITH_VALUE:
            skip = "=" not in a
            continue
        kept.append(a)
    at = next((i + 1 for i, a in enumerate(kept) if "chrome-devtools-mcp" in a), len(kept))
    kept[at:at] = connect_args(want)
    return kept + [f for f in PRIVACY_FLAGS if f not in kept]


# ---------------------------------------------------------------- MCP state per agent

def codex_state(want: str) -> tuple[str, str | None, list[str]]:
    if not shutil.which("codex"):
        return "cli-missing", None, []
    for name in CODEX_NAMES:
        out = run(["codex", "mcp", "get", name, "--json"], timeout=45)
        if out.returncode != 0:
            continue
        try:
            data = json.loads(out.stdout)
        except json.JSONDecodeError:
            return "unknown", name, []
        args = list((data.get("transport") or {}).get("args") or [])
        state = classify(args, want) if data.get("enabled", True) else "disabled"
        return state, name, args
    return "missing", None, []


def claude_state(want: str) -> tuple[str, str | None, list[str]]:
    if not shutil.which("claude"):
        return "cli-missing", None, []
    out = run(["claude", "mcp", "get", MCP_NAME], timeout=90)
    text = out.stdout + out.stderr
    if out.returncode != 0:
        return ("missing" if "No MCP server" in text else "unknown"), None, []
    m = re.search(r"^\s*Args:\s*(.*)$", text, re.M)
    args = m.group(1).split() if m else []
    scope = re.search(r"-s\s+(\w+)", text)
    return classify(args, want), (scope.group(1) if scope else None), args


def antigravity_installed() -> bool:
    if gemini_mcp_config().exists() or shutil.which("agy") or shutil.which("antigravity"):
        return True
    apps = [Path("/Applications"), Path.home() / "Applications"]
    if os.name == "nt":
        apps = [Path(os.environ[k]) / "Programs" for k in ("LOCALAPPDATA",) if os.environ.get(k)]
        apps += [Path(os.environ[k]) for k in ("PROGRAMFILES",) if os.environ.get(k)]
    return any(a.is_dir() and any(a.glob("[Aa]ntigravity*")) for a in apps)


def antigravity_state(want: str) -> tuple[str, str | None, list[str]]:
    if not antigravity_installed():
        return "cli-missing", None, []
    cfg = gemini_mcp_config()
    if not cfg.exists():
        return "missing", None, []
    try:
        data = json.loads(cfg.read_text(encoding="utf-8") or "{}")
    except json.JSONDecodeError:
        return "unknown", None, []
    entry = (data.get("mcpServers") or {}).get(MCP_NAME)
    if not entry:
        return "missing", None, []
    args = list(entry.get("args") or [])
    return ("disabled" if entry.get("disabled") else classify(args, want)), MCP_NAME, args


STATE_FUNCS = {"codex": codex_state, "claude": claude_state, "antigravity": antigravity_state}
FIXABLE = ("wrong-mode", "no-connect")


# ---------------------------------------------------------------- MCP changes

def backup(path: Path) -> Path:
    stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    dst = path.with_name(f"{path.name}.bak-google-flow-{stamp}")
    shutil.copyfile(path, dst)
    os.chmod(dst, 0o600)
    return dst


def patch_codex_toml(text: str, name: str, want: str) -> str:
    """Rewrite `args = [...]` of [mcp_servers.<name>] for the wanted connection; the array must sit on one line."""
    head = re.search(rf"^\[mcp_servers\.{re.escape(name)}\]\s*$", text, re.M)
    if not head:
        raise ValueError(f"config.toml 沒有 [mcp_servers.{name}]")
    nxt = re.search(r"^\[", text[head.end():], re.M)
    end = head.end() + (nxt.start() if nxt else len(text) - head.end())
    body = text[head.end():end]
    m = re.search(r"^(\s*args\s*=\s*)(\[.*\])\s*$", body, re.M)
    if not m:
        raise ValueError("args 不在同一行，請照 SKILL.md〈安裝與檢查〉手動改")
    current = json.loads(m.group(2))
    if not all(isinstance(a, str) for a in current):
        raise ValueError("args 不是字串陣列")
    new_line = m.group(1) + json.dumps(rewrite_args(current, want), ensure_ascii=False)
    body = body[: m.start()] + new_line + body[m.end():]
    return text[: head.end()] + body + text[end:]


def install_codex(state: str, name: str | None, want: str, fix: bool, dry: bool) -> str:
    if state == "missing":
        cmd = ["codex", "mcp", "add", MCP_NAME, "--", *npx_command(), *mcp_args(want)]
        if dry:
            return "would-add: " + " ".join(cmd)
        out = run(cmd, timeout=60)
        return "added" if out.returncode == 0 else f"add-failed: {out.stderr.strip()[:200]}"
    if state in FIXABLE and fix and name:
        cfg = codex_config()
        new = patch_codex_toml(cfg.read_text(encoding="utf-8"), name, want)
        if dry:
            return f"would-patch {cfg} [mcp_servers.{name}] -> {want}"
        saved = backup(cfg)
        cfg.write_text(new, encoding="utf-8")
        return f"patched (backup {saved})"
    return "unchanged"


def install_claude(state: str, scope: str | None, want: str, fix: bool, dry: bool) -> str:
    add = ["claude", "mcp", "add", "--scope", "user", MCP_NAME, "--", *npx_command(), *mcp_args(want)]
    if state == "missing":
        if dry:
            return "would-add: " + " ".join(add)
        out = run(add, timeout=90)
        return "added" if out.returncode == 0 else f"add-failed: {out.stderr.strip()[:200]}"
    if state in FIXABLE and fix:
        if scope and scope != "user":
            return f"unchanged: 既有設定在 {scope} 範圍，請在那裡手動改"
        remove = ["claude", "mcp", "remove", MCP_NAME, "-s", "user"]
        user_cfg = claude_user_config()
        if dry:
            return (f"would-replace (backup {user_cfg} first): " + " ".join(remove) + " && " + " ".join(add))
        saved = backup(user_cfg) if user_cfg.is_file() else None
        out = run(remove, timeout=60)
        if out.returncode != 0:
            return f"remove-failed: {out.stderr.strip()[:200]}"
        out = run(add, timeout=90)
        note = f" (backup {saved})" if saved else ""
        return ("replaced" + note) if out.returncode == 0 else \
            f"add-failed: {out.stderr.strip()[:200]}（原設定已移除，請重跑 install；備份 {saved}）"
    return "unchanged"


def claude_user_config() -> Path:
    """Where Claude Code keeps user-scope MCP servers: $CLAUDE_CONFIG_DIR/.claude.json when set, else ~/.claude.json."""
    base = os.environ.get("CLAUDE_CONFIG_DIR")
    return (Path(base).expanduser() if base else Path.home()) / ".claude.json"


def install_antigravity(state: str, want: str, fix: bool, dry: bool) -> str:
    cfg = gemini_mcp_config()
    if state != "missing" and not (state in FIXABLE and fix):
        return "unchanged"
    data = json.loads(cfg.read_text(encoding="utf-8") or "{}") if cfg.exists() else {}
    servers = data.setdefault("mcpServers", {})
    if state == "missing":
        first, *rest = npx_command()
        servers[MCP_NAME] = {"command": shutil.which(first) or first, "args": [*rest, *mcp_args(want)]}
    else:
        servers[MCP_NAME]["args"] = rewrite_args(list(servers[MCP_NAME].get("args") or []), want)
    if dry:
        return f"would-write {cfg} mcpServers.{MCP_NAME} = " + json.dumps(servers[MCP_NAME], ensure_ascii=False)
    cfg.parent.mkdir(parents=True, exist_ok=True)
    saved = backup(cfg) if cfg.exists() else None
    cfg.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return "written" + (f" (backup {saved})" if saved else "")


# ---------------------------------------------------------------- Flow Chrome window

def start_flow_chrome(url: str, dry: bool) -> str:
    prof = profile_dir()
    problem = profile_problem(prof)
    if problem:
        return f"failed: {problem}"
    if prof.is_dir() and os.name != "nt" and not dry:
        os.chmod(prof, 0o700)   # also when the window is already open
    if probe_port():
        owner = port_owner()
        if owner == "other":
            return (f"failed: 埠 {flow_port()} 被別的 Chrome 設定檔佔用（例如其他自動化用的專用 Chrome）；"
                    "關掉那個視窗，或用 GOOGLE_FLOW_CHROME_PORT 換埠並重跑 install --fix-connect")
        return "running"
    launcher = chrome_executable()
    if not launcher:
        return "failed: 找不到 Google Chrome"
    cmd = launcher + [f"--user-data-dir={prof}", f"--remote-debugging-port={flow_port()}",
                      "--no-first-run", "--no-default-browser-check", url]
    if dry:
        return "would-start: " + " ".join(cmd)
    prof.mkdir(parents=True, exist_ok=True, mode=0o700)
    if os.name != "nt":
        os.chmod(prof, 0o700)   # mkdir's mode does nothing for a folder that already exists
    if set_download_dir(prof) == "unreadable":
        say(f"[note] 讀不懂專用視窗的設定，下載位置沒有改；檔案會存到平常的下載資料夾")
    if launcher[0] == "open":
        run(cmd, timeout=30)
    else:
        kwargs = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
        if os.name == "nt":
            kwargs["creationflags"] = getattr(subprocess, "DETACHED_PROCESS", 0)
        else:
            kwargs["start_new_session"] = True
        subprocess.Popen(cmd, **kwargs)
    for _ in range(20):
        if probe_port():
            return "started"
        time.sleep(0.75)
    return "failed: Chrome 開了但埠沒有回應（同一個設定檔可能已經開著卻沒開遠端偵錯：關掉那個視窗再試）"


def stop_flow_chrome() -> str:
    if not probe_port():
        return "stopped"
    mine = f"--user-data-dir={profile_dir()}"
    pids = [pid for pid, cmd in chrome_processes() if mine in cmd]
    if not pids:
        return "failed: 找不到這個設定檔的 Chrome 程序（Windows 請自己關掉 Flow 專用視窗）；不關別的 Chrome"
    for pid in pids:
        os.kill(pid, signal.SIGTERM)
    for _ in range(40):
        if not probe_port():
            return "stopped"
        time.sleep(0.25)
    return "failed: 送出關閉訊號後埠仍有回應，請手動關掉 Flow 專用視窗"


# ---------------------------------------------------------------- upstream copy

def upstream_state(remote: bool = False) -> dict:
    d = upstream_dir()
    info = {"path": str(d), "state": "missing", "commit": None}
    if not (d / ".git").is_dir():
        if d.exists() and any(d.iterdir()):
            info["state"] = "occupied"
        return info
    out = run(["git", "-C", str(d), "rev-parse", "HEAD"], timeout=20)
    url = run(["git", "-C", str(d), "remote", "get-url", "origin"], timeout=20).stdout.strip()
    if out.returncode != 0 or UPSTREAM_REPO not in url:
        info["state"] = "occupied"
        return info
    info["commit"] = out.stdout.strip()
    info["state"] = "ok"
    if remote:
        ls = run(["git", "ls-remote", UPSTREAM_URL, "HEAD"], timeout=45)
        head = ls.stdout.split()[0] if ls.returncode == 0 and ls.stdout else None
        info["remote_head"] = head
        if head and head != info["commit"]:
            info["state"] = "behind"
    return info


def install_upstream(dry: bool) -> str:
    d = upstream_dir()
    st = upstream_state()
    if st["state"] == "occupied":
        return f"STOP：{d} 已經有別的東西，不覆蓋；換 GOOGLE_FLOW_VIDEO_HOME 或自己清空"
    if st["state"] == "missing":
        cmd = ["git", "clone", "--quiet", UPSTREAM_URL, str(d)]
        if dry:
            return "would-clone: " + " ".join(cmd)
        d.parent.mkdir(parents=True, exist_ok=True)
        out = run(cmd, timeout=600)
        return "cloned" if out.returncode == 0 else f"clone-failed: {out.stderr.strip()[:200]}"
    cmd = ["git", "-C", str(d), "pull", "--ff-only", "--quiet"]
    if dry:
        return "would-pull: " + " ".join(cmd)
    out = run(cmd, timeout=300)
    return "updated" if out.returncode == 0 else f"STOP：git pull --ff-only 失敗（副本被改過？）{out.stderr.strip()[:200]}"


# ---------------------------------------------------------------- commands

def selected_agents(ns: argparse.Namespace) -> tuple[str, ...]:
    return AGENTS if ns.agent == "all" else (ns.agent,)


def connection_line(want: str) -> str:
    if want == "port":
        if not probe_port():
            return f"CHROME mode=port url={browser_url()} state=down profile={profile_dir()}"
        return (f"CHROME mode=port url={browser_url()} state=up owner={port_owner()} "
                f"login={login_state(list_targets())} profile={profile_dir()}")
    return f"CHROME mode=auto remote_debugging={autoconnect_state()}"


def cmd_check(ns: argparse.Namespace, remote: bool = False) -> int:
    info, pre_ok = prereqs()
    say("PREREQ " + " ".join(f"{k}={v}" for k, v in info.items()))
    states: dict[str, str] = {}
    for agent in selected_agents(ns):
        try:
            state = STATE_FUNCS[agent](ns.connect)[0]
        except (OSError, subprocess.TimeoutExpired) as exc:
            state = f"unknown({type(exc).__name__})"
        states[agent] = state
    # An agent that is not on this machine is not something to fix; one that is there has to be ready.
    mcp_ok = "ready" in states.values() and all(s in ("ready", "cli-missing") for s in states.values())
    say("MCP " + " ".join(f"{a}={s}" for a, s in states.items()) + f" (connect={ns.connect})")
    line = connection_line(ns.connect)
    say(line)
    if "state=down" in line:
        say("[note] Flow 專用 Chrome 沒開：要拍片時跑 flow_setup.py chrome（第一次要在那個視窗登入：用 Flow 登入 Google，用 Muse 加 --url https://muse.ai/ 登入 Muse）")
    if "owner=other" in line:
        say(f"[note] 埠 {flow_port()} 上是別的 Chrome 設定檔，MCP 會連錯視窗：關掉它，或換 GOOGLE_FLOW_CHROME_PORT")
    if "login=required" in line:
        say("[note] Flow 專用視窗停在 Google 登入頁：請使用者在那個視窗自己登入")
    if "blocked-by-os" in line:
        say("[note] 作業系統不讓這個程式讀 Chrome 的 DevToolsActivePort（macOS 隱私保護），--autoConnect 會連不上；"
            "改用預設的 --connect port")
    up = upstream_state(remote=remote)
    say(f"UPSTREAM state={up['state']} commit={(up['commit'] or '-')[:12]} path={up['path']}"
        + (f" remote_head={(up.get('remote_head') or '-')[:12]}" if remote else ""))
    ready = pre_ok and mcp_ok and (ns.skip_upstream or up["state"] in ("ok", "behind"))
    say(f"RESULT ready={'yes' if ready else 'no'} prereq={'ok' if pre_ok else 'missing'} "
        f"mcp={'ok' if mcp_ok else 'not-ready'} upstream={up['state']}")
    return 0 if ready else 1


def cmd_install(ns: argparse.Namespace) -> int:
    info, pre_ok = prereqs()
    say("PREREQ " + " ".join(f"{k}={v}" for k, v in info.items()))
    failed = False
    if not ns.skip_upstream:
        res = install_upstream(ns.dry_run)
        say(f"UPSTREAM {res}")
        failed |= res.startswith(("STOP", "clone-failed"))
    if not ns.skip_mcp:
        for agent in selected_agents(ns):
            state = "unknown"
            try:
                state, name, _a = STATE_FUNCS[agent](ns.connect)
                if state == "cli-missing":
                    res = "skipped: 這台電腦沒裝"
                elif agent == "codex":
                    res = install_codex(state, name, ns.connect, ns.fix_connect, ns.dry_run)
                elif agent == "claude":
                    res = install_claude(state, name, ns.connect, ns.fix_connect, ns.dry_run)
                else:
                    res = install_antigravity(state, ns.connect, ns.fix_connect, ns.dry_run)
            except (OSError, ValueError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
                res = f"failed: {exc}"
            if state in FIXABLE and not ns.fix_connect:
                res += f"（既有設定不是 {ns.connect} 連線；確定要改就加 --fix-connect）"
            say(f"MCP {agent}: {state} -> {res}")
            failed |= res.startswith(("failed", "add-failed", "remove-failed"))
    if not pre_ok:
        say("[note] 前置軟體不齊：Node.js 20 以上（含 npx）、ffmpeg、Chrome 144 以上")
    if not ns.dry_run:
        nxt = ("跑 flow_setup.py chrome 開專用視窗登入 Google（只用 Muse 就加 --url https://muse.ai/，登入 Muse）" if ns.connect == "port"
               else "在 Chrome 開 chrome://inspect/#remote-debugging 勾允許，登入 flow.google.com")
        say(f"[next] 重開 Agent（或開新對話）讓 MCP 生效；{nxt}")
    say(f"RESULT install={'dry-run' if ns.dry_run else ('failed' if failed else 'done')} prereq={'ok' if pre_ok else 'missing'}")
    return 1 if failed else 0


def cmd_chrome(ns: argparse.Namespace) -> int:
    if ns.stop:
        res = stop_flow_chrome()
        if res.startswith("failed"):
            say(res)
        say(f"RESULT chrome={res.split(':')[0]} url={browser_url()}")
        return 1 if res.startswith("failed") else 0
    if ns.check:
        ver = probe_port()
        extra = f" owner={port_owner()} login={login_state(list_targets())}" if ver else ""
        say(f"RESULT chrome={'up' if ver else 'down'}{extra} url={browser_url()} profile={profile_dir()}")
        return 0 if ver else 1
    res = start_flow_chrome(ns.url, ns.dry_run)
    if res.startswith(("failed", "would-start")):
        say(res)
    login = "unknown"
    if res == "running" and not ns.dry_run and not open_tab(ns.url):
        say(f"[note] 視窗開著，但開不了 {ns.url} 的分頁；請 Agent 用 new_page 開")
    if res in ("started", "running") and site_of(ns.url) == site_of(FLOW_URL):     # a Google sign-in tab says nothing about other sites
        for _ in range(12):
            login = login_state(list_targets())
            if login != "unknown":
                break
            time.sleep(0.5)
        if login == "required":
            say("flow_login=required：Flow 專用視窗停在 Google 登入頁。請使用者在那個視窗自己登入（Agent 不輸入密碼），再重跑這個指令")
    say(f"RESULT chrome={res.split(':')[0]} login={login} url={browser_url()} profile={profile_dir()} downloads={download_dir()}")
    if res.startswith("failed"):
        return 1
    return EXIT_LOGIN if login == "required" else 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="flow_setup.py", description="安裝並檢查 google-flow-video")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("check", "status", "install"):
        s = sub.add_parser(name)
        s.add_argument("--agent", choices=("all", *AGENTS), default="all")
        s.add_argument("--connect", choices=("port", "auto"), default="port",
                       help="port：Flow 專用 Chrome＋固定本機埠（預設）；auto：連平常的 Chrome（--autoConnect）")
        s.add_argument("--skip-upstream", action="store_true", help="不管 Flow 的上游參考副本（只用 muse-video 時）")
        if name == "install":
            s.add_argument("--dry-run", action="store_true")
            s.add_argument("--skip-mcp", action="store_true")
            s.add_argument("--fix-connect", action="store_true", help="既有 chrome-devtools 設定改成 --connect 的方式（先備份）")
    s = sub.add_parser("chrome", help="開 Flow 專用的 Chrome 視窗（已開就不重開）")
    s.add_argument("--check", action="store_true", help="只看狀態：埠、是不是本工具的設定檔、登入")
    s.add_argument("--stop", action="store_true", help="關掉 Flow 專用視窗（只關這個設定檔的 Chrome）")
    s.add_argument("--url", default=FLOW_URL)
    s.add_argument("--dry-run", action="store_true")
    ns = p.parse_args(argv)
    if ns.cmd == "install":
        return cmd_install(ns)
    if ns.cmd == "chrome":
        return cmd_chrome(ns)
    return cmd_check(ns, remote=ns.cmd == "status")


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_SCRIPTS_FLOW_SETUP_PY_7C28FECA18

# google-flow-video/scripts/flow_stage.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/google-flow-video/scripts/flow_stage.py")"
cat > "{{SYNC_ROOT}}/skills/google-flow-video/scripts/flow_stage.py" <<'AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_SCRIPTS_FLOW_STAGE_PY_BEEB1AF197'
#!/usr/bin/env python3
"""Google Flow 拍片的本機輔助指令（只用 Python 標準函式庫與 ffprobe）。`plan` 與 `check-lines` 是 Flow 專用；
其他子指令 `muse-video` 也共用（gate 要加 --route paid-muse-video）。

子指令：
  plan <shots.json>          檢查分鏡檔，逐鏡印出要在 Flow 設定的模式、模型、片長與檢查項目
  check-lines <shots.json|txt>  只檢查台詞字數（約每秒 3 字；4 秒鏡 12 字）
  gate [--route R] [--tool-evaluation P]
                             送出會扣點或扣用量的影片前，確認 TOOL_EVALUATION.md 通過驗證，且這條路線（預設
                             paid-google-flow）是 selected 或 fallback
  stage <檔案> [--name N]     把要上傳的圖片（Muse 還可以有聲音、影片）複製到系統暫存資料夾，給瀏覽器工具上傳
                              （chrome-devtools-mcp 預設只收暫存資料夾）；同名但內容不同會停下，--replace 才換掉
  clean                       清掉 stage 建的暫存資料夾
  latest-download [--images]  列出專用視窗的下載資料夾裡最近完成的影片或圖片（唯讀）；視窗是舊版開的、檔案跑到
                              ~/Downloads 時加 --dir
  collect --file F --out O    驗證下載的影片後搬進鏡頭資料夾；預設不覆寫，--replace 會把舊檔改名保留

結束代碼：0 通過，1 錯誤，2 用法錯，6 是 gate 的工具評估沒過
"""
from __future__ import annotations
from pathlib import Path
import argparse, errno, json, os, re, shutil, subprocess, sys, tempfile
import datetime as _dt
import importlib.util

HERE = Path(__file__).resolve().parent
STAGE_DIR = Path(tempfile.gettempdir()) / "google_flow_upload"
ROUTE_ID = "paid-google-flow"
ROUTES = {      # route -> (tool cell, project_reason template, boundary cell) of the row the user has to fill in
    ROUTE_ID: ("Google Flow（flow.google.com）經瀏覽器操作", "<為什麼這支片用 Flow：哪幾鏡、使用者的方案>",
               "每鏡送出前回報 Flow 顯示的點數並取得同意；循序送件、x 1；遇驗證碼交給使用者"),
    "paid-muse-video": ("Muse（muse.ai）的 Muse Video 2 經瀏覽器操作", "<為什麼這支片用 Muse：哪幾鏡、使用者的方案>",
                        "每鏡送出前說明內容並取得同意；一次一鏡、不自動重抽；遇登入或驗證交給使用者"),
}
EVAL_NAME = "TOOL_EVALUATION.md"
EXIT_GATE = 6
CHARS_PER_SECOND = 3.0          # 4 s -> 12 characters, the upstream rule of thumb
DEFAULT_SECONDS = 4.0
MIN_VIDEO_BYTES = 50_000
PARTIAL_SUFFIXES = (".crdownload", ".part", ".download", ".tmp")
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}
UPLOAD_SUFFIXES = IMAGE_SUFFIXES | {".wav", ".mp3", ".mp4", ".mov"}
VIDEO_MODES = {"ingredients", "frames"}
DEVICE_NAMES = frozenset("CON PRN AUX NUL".split()) | {f"{kind}{n}" for kind in ("COM", "LPT") for n in range(1, 10)}
NO_SPEECH_HINTS = ("nobody speaks", "no spoken dialogue", "no dialogue", "沒有人說話", "無對白")
PUNCT = re.compile(r"[\s，。！？、；：「」『』（）《》〈〉…—\-–,.!?;:'\"()\[\]~～]")


def say(msg: str) -> None:
    print(msg, flush=True)


def err(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def safe_name(name: str, label: str) -> str:
    """One plain file name: no folders, no control or reserved characters, no Windows device names."""
    if (not name or name != name.strip() or name in {".", ".."} or name.endswith(".")
            or re.search(r'[<>:"/\\|?*\x00-\x1f]', name) or Path(name).name != name
            or name.split(".")[0].upper() in DEVICE_NAMES):
        raise SystemExit(f"[error] {label} 不能用：{name!r}（只能是單一檔名，不含資料夾、特殊符號或系統保留名）")
    return name


def spoken_chars(text: str) -> int:
    return len(PUNCT.sub("", text or ""))


def char_limit(seconds: float, max_chars_4s: int) -> int:
    return max(1, int(max_chars_4s * seconds / DEFAULT_SECONDS))


# ---------------------------------------------------------------- shots.json

def load_shots(path: Path) -> tuple[dict, list[dict]]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(data, list):
        return {}, data
    if not isinstance(data, dict):
        raise ValueError("分鏡檔要是 JSON 物件或陣列")
    shots = data.get("shots")
    if not isinstance(shots, list):
        raise ValueError("分鏡檔沒有 shots 陣列")
    return data, shots


class DialogueError(ValueError):
    pass


def dialogue_text(shot: dict) -> str:
    """The shot's line. `dialogue` wins whenever the key exists (even empty); `line` is read only without it.
    assemble_flow.py reads lines the same way, so the plan, the burned subtitles and the .srt always agree."""
    value = shot["dialogue"] if "dialogue" in shot else shot.get("line")
    if value is None:
        return ""
    if not isinstance(value, str):
        raise DialogueError("台詞要寫成一句字串；一鏡一人說話（多人或物件格式要拆鏡），Flow 一鏡只掛一支 @語音")
    return value.strip()


def shot_seconds(shot: dict, spec: dict) -> float:
    for key in ("duration_s", "seconds", "duration"):
        val = shot.get(key, spec.get(key) if key == "duration_s" else None)
        if isinstance(val, (int, float)) and val > 0:
            return float(val)
    return DEFAULT_SECONDS


def cmd_check_lines(ns: argparse.Namespace) -> int:
    lines_file = Path(ns.input).expanduser()
    if not lines_file.is_file():
        err(f"[error] 找不到檔案：{lines_file}")
        return 1
    rows: list[tuple[str, str, float]] = []
    bad_rows = 0
    if lines_file.suffix.lower() == ".json":
        try:
            spec, shots = load_shots(lines_file)
        except (ValueError, json.JSONDecodeError) as exc:
            err(f"[error] {lines_file} 讀不懂：{exc}")
            return 1
        for i, shot in enumerate(shots, 1):
            sid = str(shot.get("shot_id") or shot.get("id") or f"S{i:02d}")
            try:
                rows.append((sid, dialogue_text(shot), shot_seconds(shot, spec)))
            except DialogueError as exc:
                err(f"[error] {sid}：{exc}")
                bad_rows += 1
    else:
        for i, raw in enumerate(lines_file.read_text(encoding="utf-8").splitlines(), 1):
            text = raw.strip()
            if text and not text.startswith("#"):
                rows.append((f"L{i:02d}", text, DEFAULT_SECONDS))
    over = 0
    for sid, text, secs in rows:
        n, limit = spoken_chars(text), char_limit(secs, ns.max_chars)
        flag = "OVER" if n > limit else "OK"
        over += n > limit
        say(f"[{flag}] {sid}：{n} 字／上限 {limit}（{secs:g} 秒）｜{text}")
    say(f"RESULT lines={len(rows)} over={over} invalid={bad_rows} max_chars_4s={ns.max_chars}")
    if bad_rows:
        return 1
    return 1 if (ns.strict and over) else 0


def cmd_plan(args: argparse.Namespace) -> int:
    src = Path(args.shots).expanduser()
    try:
        spec, shots = load_shots(src)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        err(f"[error] {src} 讀不懂：{exc}")
        return 1
    errors: list[str] = []
    warns: list[str] = []
    aspect = str(spec.get("aspect_ratio") or "16:9")
    if aspect not in {"16:9", "9:16"}:
        errors.append(f"aspect_ratio 只能是 16:9 或 9:16（現在是 {aspect}）")
    outputs = spec.get("outputs", 1)
    if outputs != 1:
        errors.append(f"outputs 要是 1（Flow 每次只生 1 個結果；現在是 {outputs}）")
    default_model = str(spec.get("model") or "Omni 1.2 Flash")
    seen: set[str] = set()
    say(f"分鏡：{src}｜比例 {aspect}｜預設模型 {default_model}｜每次結果數 x 1")
    for i, shot in enumerate(shots, 1):
        sid = str(shot.get("shot_id") or shot.get("id") or f"S{i:02d}")
        tag = f"{sid}："
        try:
            safe_name(sid, "shot_id")
        except SystemExit as exc:
            errors.append(tag + str(exc).replace("[error] ", ""))
        if sid in seen:
            errors.append(tag + "shot_id 重複")
        seen.add(sid)
        if shot.get("source") == "muse":
            say(f"  {sid}｜Muse 鏡，這裡不檢查（用 muse-video 的 muse_stage.py plan）")
            continue
        mode = str(shot.get("video_mode") or "").lower()
        model = str(shot.get("model") or default_model)
        try:
            line = dialogue_text(shot)
        except DialogueError as exc:
            errors.append(tag + str(exc))
            line = ""
        narrated = bool(shot.get("voice_wav"))      # an outside voice reads the line: Flow itself has nothing to say
        said, line = line, "" if narrated else line
        secs = shot_seconds(shot, spec)
        prompt = str(shot.get("prompt") or "")
        low = prompt.lower()
        if mode not in VIDEO_MODES:
            errors.append(tag + f"video_mode 要寫 ingredients（素材）或 frames（影格），現在是 {mode or '空的'}")
        if not prompt.strip():
            errors.append(tag + "prompt 是空的")
        if re.search(r"\bx\s*[2-9]\b|\b[2-9]\s*(videos|images|outputs)\b", low):
            errors.append(tag + "prompt 寫了多個結果；Flow 一律鎖 x 1")
        if mode == "frames":
            if line:
                errors.append(tag + "影格模式掛不了 @語音，有台詞的話拆成兩鏡：影格鏡控畫面、素材鏡講台詞")
            if not any(h in low for h in NO_SPEECH_HINTS):
                warns.append(tag + "影格鏡的 prompt 沒寫 nobody speaks／no spoken dialogue，模型可能自己加人聲")
        if "veo" in model.lower():
            if mode == "frames" and secs not in (4.0, 6.0, 8.0):
                warns.append(tag + f"{model} 的影格模式只有 4／6／8 秒，duration_s 是 {secs:g}")
            if mode == "ingredients" and secs != 8.0:
                warns.append(tag + f"{model} 的素材模式只有 8 秒，duration_s 是 {secs:g}")
        if mode == "ingredients" and line:
            if "veo" in model.lower():
                errors.append(tag + f"{model} 的素材模式沒有 @語音；講話鏡改用 Omni 1.2 Flash")
            if line not in prompt:
                warns.append(tag + "台詞沒有一字不差寫進 prompt")
        limit = char_limit(secs, args.max_chars)
        n = spoken_chars(said)
        if n > limit:
            warns.append(tag + f"台詞 {n} 字超過 {secs:g} 秒鏡的上限 {limit} 字，容易被切掉；縮短或拆鏡")
        frame = shot.get("first_frame")
        frame_note = "不用首幀"
        if frame:
            fp = (src.parent / str(frame)).expanduser()
            frame_note = f"首幀 {frame}" + ("" if fp.is_file() else "（本機沒有，要在 Flow 媒體庫裡選，或先生成）")
            if fp.is_file() and fp.suffix.lower() not in IMAGE_SUFFIXES:
                warns.append(tag + f"首幀 {frame} 不是 png／jpg／webp")
        elif mode == "frames":
            errors.append(tag + "影格模式要有 first_frame（開始畫格）")
        offscreen = "offscreen" in str(shot.get("audio_mode") or "").lower()
        if narrated:
            voice = "後製旁白（voice_wav），Flow 不出人聲"
        elif mode == "ingredients" and line:
            voice = "掛場景參考圖＋@語音（畫外旁白）" if offscreen else "掛 @角色＋@語音（說話）"
        else:
            voice = "無人聲，只有環境音" if mode == "frames" else "素材模式、無台詞"
        say(f"  {sid}｜{ {'ingredients': '影片→素材', 'frames': '影片→影格'}.get(mode, mode) }｜{model}｜{secs:g} 秒｜x 1｜{voice}｜{frame_note}"
            + (f"｜台詞 {n}/{limit} 字" if said else ""))
    for w in warns:
        say(f"[WARN] {w}")
    for e in errors:
        say(f"[ERROR] {e}")
    say(f"RESULT shots={len(shots)} errors={len(errors)} warnings={len(warns)}")
    if errors:
        return 1
    return 1 if (args.strict and warns) else 0


# ---------------------------------------------------------------- tool evaluation gate

def validator_path() -> Path:
    given = os.environ.get("VIDEO_TOOL_EVALUATION_VALIDATOR")
    if given:
        return Path(given).expanduser()
    return HERE.parents[1] / "video-tool-evaluation" / "scripts" / "validate_tool_evaluation.py"


def find_evaluation(starts: list[Path]) -> Path | None:
    """Nearest TOOL_EVALUATION.md walking up from each start, stopping at a project root and never at home or above."""
    home = Path.home().resolve()
    for start in starts:
        folder = start.expanduser().resolve()
        if folder.is_file():
            folder = folder.parent
        for _ in range(8):
            if folder == home or folder in home.parents:
                break
            if (folder / EVAL_NAME).is_file():
                return folder / EVAL_NAME
            if any((folder / m).exists() for m in ("AGENTS.md", ".git", "HANDOFF.md")) or folder.parent == folder:
                break
            folder = folder.parent
    return None


def cmd_gate(args: argparse.Namespace) -> int:
    path = Path(args.tool_evaluation).expanduser().resolve() if args.tool_evaluation else find_evaluation(
        [Path(p) for p in (args.start or [os.getcwd()])])
    if path and path.is_dir():
        path = path / EVAL_NAME
    route = args.route
    tool, why, boundary = ROUTES[route]
    row = f"| {route} | {tool} | selected | {why} | {boundary} |"
    if not path or not path.is_file():
        say(f"STOP：找不到 {EVAL_NAME}。送出會扣點或扣用量的影片前，先照 video-tool-evaluation 寫好並通過驗證；"
            f"表格要有這一列（理由改成這支片的實際情況）：\n{row}")
        return EXIT_GATE
    vpath = validator_path()
    if not vpath.is_file():
        say(f"STOP：找不到共用驗證腳本 {vpath}，無法確認工具評估。")
        return EXIT_GATE
    spec = importlib.util.spec_from_file_location("validate_tool_evaluation", vpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    try:
        table_text = path.read_text(encoding="utf-8")
        rows = mod.parse_rows(table_text)
    except (ValueError, UnicodeDecodeError, OSError) as exc:
        say(f"STOP：{path} 驗證沒過：{exc}")
        return EXIT_GATE
    problems = mod.validate_rows(rows)
    if problems:
        say(f"STOP：{path} 驗證沒過：" + "；".join(problems[:5]))
        return EXIT_GATE
    if route not in getattr(mod, "REQUIRED_ROUTE_IDS", ()) and route not in getattr(mod, "OPTIONAL_ROUTE_IDS", ()):
        say(f"STOP：這版 video-tool-evaluation 還不認得 `{route}`，先更新共用技能。")
        return EXIT_GATE
    status = rows.get(route, ("", "excluded"))[1]
    if status not in ("selected", "fallback"):
        say(f"STOP：{path} 的 `{route}` 是 `{status}`（選填列沒寫就算 excluded）。使用者同意用這條路線後，"
            f"把那一列加上或改成 selected 再驗證：\n{row}")
        return EXIT_GATE
    say(f"[ok] 工具評估 {path} 通過驗證，`{route}` 是 {status}。")
    return 0


# ---------------------------------------------------------------- upload staging

def cmd_stage(ns: argparse.Namespace) -> int:
    picture = Path(ns.image).expanduser().resolve()
    if not picture.is_file():
        err(f"[error] 找不到檔案：{picture}")
        return 1
    ext = picture.suffix.lower()
    if ext not in UPLOAD_SUFFIXES:
        err(f"[error] 只收 png／jpg／webp 圖片，和 wav／mp3／mp4／mov：{picture.name}")
        return 1
    staged_name = safe_name(ns.name or picture.name, "--name")
    if Path(staged_name).suffix.lower() != ext:
        staged_name += ext
    STAGE_DIR.mkdir(parents=True, exist_ok=True)
    staged = STAGE_DIR / staged_name
    if staged.exists() and not ns.replace and staged.read_bytes() != picture.read_bytes():
        err(f"[error] 暫存資料夾已經有另一個 {staged_name}；兩個都要用就加 --name 取不同名字，要換掉就加 --replace")
        return 1
    shutil.copyfile(picture, staged)
    say(str(staged))
    return 0


def cmd_clean(_ns: argparse.Namespace) -> int:
    if not STAGE_DIR.exists():
        say(f"[ok] 沒有暫存資料夾：{STAGE_DIR}")
        return 0
    if STAGE_DIR.is_symlink() or STAGE_DIR.parent.resolve() != Path(tempfile.gettempdir()).resolve():
        err(f"[error] {STAGE_DIR} 不是本工具建立的暫存資料夾，不刪")
        return 1
    shutil.rmtree(STAGE_DIR)
    say(f"[ok] 已清掉暫存資料夾：{STAGE_DIR}")
    return 0


# ---------------------------------------------------------------- downloads

def downloads_dir(given: str | None) -> Path:
    if given:
        return Path(given).expanduser()
    import flow_setup          # same folder; it decides where the dedicated window saves
    return flow_setup.download_dir()


def partial_exists(path: Path) -> bool:
    return any(Path(str(path) + s).exists() or path.with_suffix(s).exists() for s in PARTIAL_SUFFIXES)


def cmd_latest_download(args: argparse.Namespace) -> int:
    folder = downloads_dir(args.dir)
    if not folder.is_dir():
        err(f"[error] 找不到下載資料夾：{folder}（先用 flow_setup.py chrome 開專用視窗）")
        return 1
    try:
        listing = list(folder.iterdir())
    except OSError as exc:
        err(f"[error] 作業系統不讓這個程式讀 {folder}（{exc.strerror}）；關掉專用視窗再用 flow_setup.py chrome 重開，之後會存到 {downloads_dir(None)}")
        return 1
    cutoff = _dt.datetime.now().timestamp() - args.minutes * 60
    wanted = IMAGE_SUFFIXES if args.images else {".mp4"}
    found = []
    for p in listing:
        if p.is_file() and p.suffix.lower() in wanted and p.stat().st_mtime >= cutoff and not partial_exists(p):
            found.append(p)
    found.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    for p in found[: args.limit]:
        st = p.stat()
        when = _dt.datetime.fromtimestamp(st.st_mtime).strftime("%H:%M:%S")
        say(f"{when}\t{st.st_size}\t{p}")
    say(f"RESULT found={len(found)} minutes={args.minutes} dir={folder}")
    return 0 if found else 1


def ffprobe(path: Path) -> dict:
    fields = "stream=codec_type,width,height,codec_name,r_frame_rate"
    cmd = ["ffprobe", "-v", "error", "-show_format", "-show_entries", fields, "-print_format", "json", str(path)]
    out = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace")
    if out.returncode:
        raise RuntimeError(out.stderr.strip() or "ffprobe 失敗")
    return json.loads(out.stdout or "{}")


COPY_INSTEAD_OF_LINK = {errno.EACCES, errno.EMLINK, errno.ENOTSUP, errno.EPERM, errno.EXDEV}


def _exclusive_copy(source: Path, target: Path) -> None:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    flags |= getattr(os, "O_BINARY", 0)   # Windows: no newline translation
    handle = os.open(target, flags, 0o644)
    try:
        with os.fdopen(handle, "wb") as sink, source.open("rb") as feed:
            shutil.copyfileobj(feed, sink, 1 << 20)
    except BaseException:
        target.unlink(missing_ok=True)
        raise


def move_no_clobber(source: Path, target: Path) -> None:
    """Hard link then unlink (atomic, refuses an existing target); across volumes, exclusive-create copy then unlink."""
    try:
        os.link(source, target)
    except OSError as problem:
        if isinstance(problem, FileExistsError) or problem.errno not in COPY_INSTEAD_OF_LINK:
            raise
        _exclusive_copy(source, target)
    source.unlink()


def cmd_collect(ns: argparse.Namespace) -> int:
    wanted = (ns.out or "").strip()
    if not wanted or wanted[-1] in "/\\":
        err(f"[error] --out 要是檔案路徑，不是資料夾：{ns.out!r}")
        return 2
    dst = Path(wanted).expanduser().resolve()
    if dst.is_dir():
        err(f"[error] --out 指到一個資料夾：{dst}")
        return 2
    safe_name(dst.name, "--out 的檔名")
    src = Path(ns.file).expanduser().resolve()
    if not src.is_file():
        err(f"[error] 找不到下載的檔案：{src}")
        return 1
    if src == dst:
        err("[error] --file 和 --out 是同一個檔案")
        return 2
    if partial_exists(src):
        err(f"[error] 還在下載（看到暫存檔），等下載完再收：{src}")
        return 1
    size = src.stat().st_size
    if size < MIN_VIDEO_BYTES:
        err(f"[error] 檔案只有 {size} bytes，可能沒下載完整：{src}")
        return 1
    try:
        info = ffprobe(src)
    except (RuntimeError, OSError, json.JSONDecodeError) as exc:
        err(f"[error] ffprobe 讀不了 {src}：{exc}")
        return 1
    streams = info.get("streams", [])
    video = [s for s in streams if s.get("codec_type") == "video"]
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    try:
        secs = float(info.get("format", {}).get("duration") or 0)
    except ValueError:
        secs = 0.0
    if not video or secs <= 0:
        err(f"[error] 沒有可用的影像軌，沒搬：{src}")
        return 1
    if ns.expect_audio and not audio:
        err(f"[error] 這鏡應該有聲音，但檔案沒有音軌，沒搬（重新下載或重抽）：{src}")
        return 1
    expect = ns.expect_seconds
    if expect and abs(secs - expect) > max(1.0, expect * 0.1):
        err(f"[error] 長度 {secs:.2f} 秒，和預期的 {expect:g} 秒差太多，沒搬（是不是下載到別鏡？）")
        return 1
    if ns.expect_aspect:
        want_w, want_h = (int(x) for x in ns.expect_aspect.split(":"))
        w, h = int(video[0].get("width") or 0), int(video[0].get("height") or 0)
        if not w or not h or abs((w / h) / (want_w / want_h) - 1) > 0.03:
            err(f"[error] 畫面是 {w}x{h}，不是要的 {ns.expect_aspect}，沒搬（比例跑掉就重抽；確定要用才拿掉 --expect-aspect）")
            return 1
    dst.parent.mkdir(parents=True, exist_ok=True)
    kept = ""
    if dst.exists():
        if not ns.replace:
            err(f"[error] {dst} 已經有了，不覆寫；要換成新的一版就加 --replace（舊檔會改名留著）")
            return 1
        stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        old = dst.with_name(f"{dst.stem}.prev-{stamp}{dst.suffix}")
        dst.rename(old)
        kept = f"｜舊檔改名為 {old.name}"
    try:
        move_no_clobber(src, dst)
    except FileExistsError:
        err(f"[error] {dst} 剛好被別的程式建立，沒搬")
        return 1
    v = video[0]
    say(f"[ok] {dst}｜{size} bytes｜{v.get('width')}x{v.get('height')} @ {v.get('r_frame_rate')}｜{secs:.2f} 秒"
        f"｜audio_streams={len(audio)}{kept}")
    if not audio:
        say("[note] 沒有音軌：這鏡如果應該有對白或環境音，回原網站重新下載或重抽")
    return 0


# ---------------------------------------------------------------- main

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="flow_stage.py", description="Google Flow 拍片的本機輔助指令")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("plan", help="檢查分鏡檔並逐鏡列出 Flow 設定")
    s.add_argument("shots")
    s.add_argument("--max-chars", default=12, type=int, help="4 秒鏡的台詞上限（預設 12，其他片長照比例）")
    s.add_argument("--strict", action="store_true", help="有 WARN 也算失敗")
    s.set_defaults(func=cmd_plan)

    s = sub.add_parser("check-lines", help="只檢查台詞字數")
    s.add_argument("input")
    s.add_argument("--max-chars", type=int, default=12)
    s.add_argument("--strict", action="store_true", help="有超過的句子就以 1 結束")
    s.set_defaults(func=cmd_check_lines)

    s = sub.add_parser("gate", help="送出扣點影片前的工具評估檢查")
    s.add_argument("--route", choices=sorted(ROUTES), default=ROUTE_ID, help="要檢查的路線（預設 paid-google-flow）")
    s.add_argument("--tool-evaluation", help="TOOL_EVALUATION.md 路徑；不給就從 --start（預設目前資料夾）往上找")
    s.add_argument("--start", action="append", help="往上找的起點（可給多個，例如片資料夾）")
    s.set_defaults(func=cmd_gate)

    s = sub.add_parser("stage", help="把本機圖片放進系統暫存資料夾供上傳")
    s.add_argument("image")
    s.add_argument("--name")
    s.add_argument("--replace", action="store_true", help="同名但內容不同時換成這一個")
    s.set_defaults(func=cmd_stage)

    s = sub.add_parser("clean", help="清掉上傳暫存資料夾")
    s.set_defaults(func=cmd_clean)

    s = sub.add_parser("latest-download", help="列出下載資料夾最近完成的 mp4（唯讀）")
    s.add_argument("--dir", help="下載資料夾（預設是專用視窗自己的那個）")
    s.add_argument("--minutes", type=float, default=30, help="只看最近幾分鐘（預設 30）")
    s.add_argument("--limit", type=int, default=5)
    s.add_argument("--images", action="store_true", help="改找圖片（png、jpg、webp）")
    s.set_defaults(func=cmd_latest_download)

    s = sub.add_parser("collect", help="驗證下載的影片並搬進鏡頭資料夾")
    s.add_argument("--file", required=True, help="下載好的 mp4")
    s.add_argument("--out", required=True, help="目的檔，例如 work/S01/flow_raw.mp4 或 work/S01/muse_raw.mp4")
    s.add_argument("--replace", action="store_true", help="目的檔已存在時換成新的一版，舊檔改名保留")
    s.add_argument("--expect-audio", action="store_true", help="這鏡應該有聲音；沒有音軌就不搬")
    s.add_argument("--expect-seconds", type=float, help="預期長度；差太多就不搬")
    s.add_argument("--expect-aspect", choices=("16:9", "9:16", "1:1", "4:3", "3:4", "21:9"), help="預期比例；不符就不搬")
    s.set_defaults(func=cmd_collect)
    return p


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ns = build_parser().parse_args(argv)
    return ns.func(ns)


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_SCRIPTS_FLOW_STAGE_PY_BEEB1AF197

# google-flow-video/tests/test_assemble_flow.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/google-flow-video/tests/test_assemble_flow.py")"
cat > "{{SYNC_ROOT}}/skills/google-flow-video/tests/test_assemble_flow.py" <<'AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_TESTS_TEST_ASSEMBLE_FLOW_PY_0CF1C8460B'
"""Offline tests for assemble_flow.py: synthetic Flow clips, both aspect ratios, loudness and subtitles."""
from __future__ import annotations

from pathlib import Path
import array, json, shutil, subprocess, sys, tempfile, unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import assemble_flow  # noqa: E402

HAVE_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
FONT = assemble_flow.find_font(None) if HAVE_FFMPEG else None


def clip(path: Path, size: str, audio: str | None, secs: int = 3):
    path.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=s={size}:r=24:d={secs}"]
    if audio:
        cmd += ["-f", "lavfi", "-i", audio, "-c:a", "aac", "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)]
    subprocess.run(cmd, check=True)


def dims(path: Path):
    probe = ["ffprobe", "-hide_banner", "-loglevel", "error", "-of", "csv=p=0", "-show_entries",
             "stream=width,height", "-select_streams", "v:0", str(path)]
    out = subprocess.run(probe, text=True, capture_output=True, check=True).stdout.strip()
    return tuple(int(x) for x in out.split(","))


@unittest.skipUnless(HAVE_FFMPEG, "ffmpeg not installed")
class AssembleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def make(self, aspect, size, dialogue_long=False):
        work = self.tmp / "work"
        clip(work / "S01" / "flow_raw.mp4", size, "sine=f=220:d=3")
        clip(work / "S02" / "flow_raw.mp4", size, "anoisesrc=d=3:c=pink:a=0.3")
        clip(work / "S03" / "flow_raw.mp4", size, None)
        line = "這是一句很長很長的台詞，用來測試直式畫面的字幕會不會自動換行" if dialogue_long else "大家好"
        spec = {"project": "demo", "aspect_ratio": aspect, "shots": [
            {"shot_id": "S01", "video_mode": "ingredients", "dialogue": line},
            {"shot_id": "S02", "video_mode": "frames", "dialogue": ""},
            {"shot_id": "S03", "video_mode": "ingredients", "dialogue": "最後一句"}]}
        shots = self.tmp / "shots.json"
        shots.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
        return shots, work

    @unittest.skipUnless(FONT, "no CJK font found")
    def test_landscape(self):
        shots, work = self.make("16:9", "1280x720")
        out = self.tmp / "cut"
        code = assemble_flow.main([str(shots), "--work-dir", str(work), "--out-dir", str(out)])
        self.assertEqual(code, 0)
        self.assertEqual(dims(out / "demo_1080p.mp4"), (1920, 1080))
        self.assertEqual(dims(out / "demo_720p.mp4"), (1280, 720))
        report = json.loads((out / "assemble_report.json").read_text(encoding="utf-8"))
        self.assertAlmostEqual(report["dialogue_lufs"], -16.0, delta=1.0)   # speech is the anchor
        self.assertEqual(report["final_gain_db"], 0.0)                     # no whole-film push when lines exist
        self.assertLessEqual(report["final_true_peak"], -1.0)
        self.assertEqual([w[:3] for w in report["warnings"]], ["S03"])     # it has a line but its clip has no sound
        by_id = {s["shot_id"]: s for s in report["shots"]}
        self.assertEqual(by_id["S02"]["target_lufs"], -24.0)      # ambient-only shot stays quieter
        self.assertIn("silence", by_id["S03"]["audio"])
        self.assertAlmostEqual(report["seconds"], 9.0, delta=0.3)
        self.assertTrue((out / "review_1fps.jpg").is_file())
        srt = (out / "demo.srt").read_text(encoding="utf-8")
        self.assertIn("00:00:00,000 --> 00:00:02,950\n大家好", srt)
        self.assertIn("00:00:06,000 --> 00:00:08,950\n最後一句", srt)    # the ambient shot S02 gets no cue

    @unittest.skipUnless(FONT, "no CJK font found")
    def test_portrait_wraps_long_line(self):
        shots, work = self.make("9:16", "720x1280", dialogue_long=True)
        out = self.tmp / "cut"
        self.assertEqual(assemble_flow.main([str(shots), "--work-dir", str(work), "--out-dir", str(out)]), 0)
        self.assertEqual(dims(out / "demo_1080p.mp4"), (1080, 1920))
        self.assertEqual(dims(out / "demo_720p.mp4"), (720, 1280))
        report = json.loads((out / "assemble_report.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(report["shots"][0]["subtitle_lines"], 2)

    def test_short_audio_is_padded_and_aspect_mismatch_is_reported(self):
        work = self.tmp / "work"
        first = work / "S01" / "flow_raw.mp4"                                         # picture 3 s, sound stops at 1.5 s
        first.parent.mkdir(parents=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=24:d=3", "-f", "lavfi",
                        "-i", "sine=f=220:d=1.5", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(first)],
                       check=True)
        clip(work / "S02" / "flow_raw.mp4", "360x640", "sine=f=440:d=3", secs=3)      # portrait clip in a 16:9 film
        shots = self.tmp / "s.json"
        shots.write_text(json.dumps({"project": "pad", "shots": [{"shot_id": "S01"}, {"shot_id": "S02"}]}), encoding="utf-8")
        out = self.tmp / "cut"
        self.assertEqual(assemble_flow.main([str(shots), "--work-dir", str(work), "--out-dir", str(out)]), 0)
        v_len, a_len = assemble_flow.stream_seconds(out / "pad_1080p.mp4")
        self.assertAlmostEqual(a_len, v_len, delta=0.1)
        wav = self.tmp / "a.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "pad_1080p.mp4"), "-vn", str(wav)], check=True)
        self.assertAlmostEqual(assemble_flow.duration(wav), 6.0, delta=0.15)   # S02's sound starts at 3 s, not 1.5 s
        report = json.loads((out / "assemble_report.json").read_text(encoding="utf-8"))
        self.assertTrue(any("S02：來源 360x640" in w for w in report["warnings"]))

    def test_late_and_long_sound_stay_in_step(self):
        work = self.tmp / "work"
        late = work / "S01" / "flow_raw.mp4"          # picture 3 s, sound starts at 0.5 s
        late.parent.mkdir(parents=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=24:d=3",
                        "-itsoffset", "0.5", "-f", "lavfi", "-i", "sine=f=220:d=2.5", "-map", "0:v", "-map", "1:a",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(late)], check=True)
        long_ = work / "S02" / "flow_raw.mp4"         # picture 3 s, sound 3.6 s
        long_.parent.mkdir(parents=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=24:d=3", "-f", "lavfi",
                        "-i", "sine=f=440:d=3.6", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(long_)],
                       check=True)
        clip(work / "S03" / "flow_raw.mp4", "640x360", "sine=f=660:d=3")
        shots = self.tmp / "s.json"
        shots.write_text(json.dumps({"project": "sync", "shots": [{"shot_id": f"S0{i}"} for i in (1, 2, 3)]}),
                         encoding="utf-8")
        out = self.tmp / "cut"
        self.assertEqual(assemble_flow.main([str(shots), "--work-dir", str(work), "--out-dir", str(out)]), 0)
        v_len, a_len = assemble_flow.stream_seconds(out / "sync_1080p.mp4")
        self.assertAlmostEqual(v_len, 9.0, delta=0.15)      # no frozen picture from the long sound
        self.assertAlmostEqual(a_len, v_len, delta=0.15)
        report = json.loads((out / "assemble_report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["warnings"], [])

    def test_packet_lengths_see_a_hole_in_the_sound(self):
        short = self.tmp / "short.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=24:d=3", "-f", "lavfi",
                        "-i", "sine=f=220:d=1.5", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(short)],
                       check=True)
        v_len, a_len = assemble_flow.stream_seconds(short)
        self.assertAlmostEqual(v_len, 3.0, delta=0.1)
        self.assertLess(a_len, 2.0)

    def test_line_field_gets_subtitles_like_dialogue(self):
        work = self.tmp / "work"
        clip(work / "S01" / "flow_raw.mp4", "640x360", "sine=f=220:d=3")
        shots = self.tmp / "s.json"
        shots.write_text(json.dumps({"project": "ln", "shots": [{"shot_id": "S01", "line": "你好"}]}), encoding="utf-8")
        out = self.tmp / "cut"
        self.assertEqual(assemble_flow.main([str(shots), "--work-dir", str(work), "--out-dir", str(out)]), 0)
        report = json.loads((out / "assemble_report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["shots"][0].get("subtitle_lines"), 1)
        self.assertIn("你好", (out / "ln.srt").read_text(encoding="utf-8"))

    def test_object_dialogue_is_refused(self):
        work = self.tmp / "work"
        clip(work / "S01" / "flow_raw.mp4", "640x360", "sine=f=220:d=3")
        shots = self.tmp / "s.json"
        shots.write_text(json.dumps({"shots": [{"shot_id": "S01", "dialogue": {"who": "A", "line": "你好"}}]}),
                         encoding="utf-8")
        self.assertEqual(assemble_flow.main([str(shots), "--work-dir", str(work), "--out-dir", str(self.tmp / "c")]), 1)

    def test_multi_speaker_array_is_refused(self):
        work = self.tmp / "work"
        clip(work / "S01" / "flow_raw.mp4", "640x360", "sine=f=220:d=3")
        shots = self.tmp / "s.json"
        shots.write_text(json.dumps({"shots": [{"shot_id": "S01", "dialogue": [{"who": "A", "line": "你好"}]}]}),
                         encoding="utf-8")
        self.assertEqual(assemble_flow.main([str(shots), "--work-dir", str(work), "--out-dir", str(self.tmp / "c"),
                                             "--no-subs"]), 1)

    def test_film_without_lines_is_brought_to_target(self):
        work = self.tmp / "work"
        clip(work / "S01" / "flow_raw.mp4", "640x360", "anoisesrc=d=3:c=pink:a=0.05")
        shots = self.tmp / "s.json"
        shots.write_text(json.dumps({"project": "amb", "shots": [{"shot_id": "S01"}]}), encoding="utf-8")
        out = self.tmp / "cut"
        self.assertEqual(assemble_flow.main([str(shots), "--work-dir", str(work), "--out-dir", str(out), "--no-subs"]), 0)
        report = json.loads((out / "assemble_report.json").read_text(encoding="utf-8"))
        self.assertNotIn("dialogue_lufs", report)
        self.assertAlmostEqual(report["final_lufs"], -16.0, delta=1.0)

    def test_missing_clip_and_bad_title(self):
        shots, work = self.make("16:9", "640x360")
        (work / "S02" / "flow_raw.mp4").unlink()
        self.assertEqual(assemble_flow.main([str(shots), "--work-dir", str(work), "--out-dir", str(self.tmp / "c"),
                                             "--no-subs"]), 1)
        self.assertEqual(assemble_flow.main([str(shots), "--work-dir", str(work), "--out-dir", str(self.tmp / "c"),
                                             "--title", "../x", "--no-subs"]), 1)

    def test_missing_font_is_an_error_unless_no_subs(self):
        shots, work = self.make("16:9", "640x360")
        self.assertEqual(assemble_flow.main([str(shots), "--work-dir", str(work), "--out-dir", str(self.tmp / "c"),
                                             "--font", str(self.tmp / "nope.otf")]), 1)


class SrtTests(unittest.TestCase):
    def test_srt_times_and_skips_silent_shots(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            shots = [{"shot_id": "S01", "seconds": 4.0, "dialogue": "一"}, {"shot_id": "S02", "seconds": 3.5, "dialogue": ""},
                     {"shot_id": "S03", "seconds": 61.2, "dialogue": "三"}]
            self.assertEqual(assemble_flow.write_srt(shots, tmp / "a.srt"), "a.srt")
            text = (tmp / "a.srt").read_text(encoding="utf-8")
            self.assertIn("2\n00:00:07,500 --> 00:01:08,650\n三", text)
            self.assertIsNone(assemble_flow.write_srt([{"seconds": 2, "dialogue": ""}], tmp / "b.srt"))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class WrapTests(unittest.TestCase):
    def test_wrap_prefers_punctuation(self):
        text = assemble_flow.wrap("今天我們來看一個問題，它其實很簡單", 12)
        self.assertEqual(text.split("\n")[0], "今天我們來看一個問題，")

    def test_short_line_unchanged(self):
        self.assertEqual(assemble_flow.wrap("大家好", 12), "大家好")


def level(path: Path, start: float, length: float, freq: int) -> float:
    """Mean level in dB of a narrow band around `freq` in one stretch of the film."""
    cmd = ["ffmpeg", "-hide_banner", "-ss", str(start), "-t", str(length), "-i", str(path), "-vn",
           "-af", f"bandpass=f={freq}:width_type=h:w=40,volumedetect", "-f", "null", "-"]
    log = subprocess.run(cmd, text=True, capture_output=True).stderr
    return float(log.split("mean_volume:")[1].split("dB")[0])


class WrapTests(unittest.TestCase):
    def test_closing_punctuation_stays_with_its_line(self):
        for text in ("一二三四五六七八九十，甲乙丙", "一二三四五六七八九十？」甲乙丙", "為什麼要顛倒相乘呢？切披薩就知道！"):
            lines = assemble_flow.wrap(text, 10).split("\n")
            self.assertGreater(len(lines), 1)
            self.assertFalse([l for l in lines if l[0] in assemble_flow.CLOSING], lines)
            self.assertEqual("".join(lines), text)

    def test_no_line_outgrows_the_frame(self):
        for text in ("我真的不知道該怎麼說才好……！", "好！！！！！！！！！！！！！！！！", "一二三四五六七八九十甲乙……？！」』", "a" * 90 + "."):
            for line in assemble_flow.wrap(text, 12).split("\n"):
                self.assertLessEqual(assemble_flow.units(line), 13.01, (text, line))


@unittest.skipUnless(HAVE_FFMPEG, "ffmpeg not installed")
class MuseClipTests(unittest.TestCase):
    """Fields added for Muse clips: another source name, trimming, an outside voice, square films."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.work = self.tmp / "work"

    def tone(self, sid: str, secs: float, freq: int = 880):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"sine=f={freq}:d={secs}",
                        str(self.work / sid / "voice.wav")], check=True)

    def build(self, *shots, aspect="16:9"):
        spec = self.tmp / "s.json"
        spec.write_text(json.dumps({"project": "m", "aspect_ratio": aspect, "shots": list(shots)}), encoding="utf-8")
        out = self.tmp / "cut"
        code = assemble_flow.main([str(spec), "--work-dir", str(self.work), "--out-dir", str(out), "--no-subs"])
        report = json.loads((out / "assemble_report.json").read_text(encoding="utf-8")) if code == 0 else None
        return code, report, out / "m_1080p.mp4"

    def test_both_sources_in_one_film(self):
        clip(self.work / "S01" / "flow_raw.mp4", "640x360", "sine=f=220:d=2", 2)
        clip(self.work / "S02" / "muse_raw.mp4", "640x360", "sine=f=220:d=2", 2)
        code, report, _ = self.build({"shot_id": "S01"}, {"shot_id": "S02"})
        self.assertEqual(code, 0)
        self.assertEqual([s["source"] for s in report["shots"]], ["flow_raw.mp4", "muse_raw.mp4"])
        clip(self.work / "S01" / "muse_raw.mp4", "640x360", None, 2)
        self.assertEqual(self.build({"shot_id": "S01"})[0], 1)          # two candidates: stop, do not pick one
        self.assertEqual(self.build({"shot_id": "S01", "source": "muse"})[1]["shots"][0]["source"], "muse_raw.mp4")
        self.assertEqual(self.build({"shot_id": "S02", "source": "flow"})[0], 1)

    def test_trim_keeps_the_asked_stretch_of_picture_and_sound(self):
        clip(self.work / "S01" / "muse_raw.mp4", "640x360",
             "aevalsrc='sin(2*PI*if(lt(t\\,3)\\,220\\,1760)*t)*0.3':d=6", 6)
        code, report, film = self.build({"shot_id": "S01", "trim_start_s": 3.5, "trim_s": 2})
        self.assertEqual(code, 0)
        self.assertAlmostEqual(report["seconds"], 2.0, delta=0.1)
        self.assertGreater(level(film, 0.2, 1.5, 1760), level(film, 0.2, 1.5, 220) + 20)
        for bad in ({"trim_start_s": 6}, {"trim_start_s": -1}, {"trim_s": 0}, {"trim_s": "2"}, {"trim_s": True}):
            self.assertEqual(self.build({"shot_id": "S01", **bad})[0], 1, bad)

    def test_loudness_follows_the_kept_stretch_not_the_whole_file(self):
        clip(self.work / "S01" / "muse_raw.mp4", "320x180", "aevalsrc='sin(2*PI*220*t)*if(lt(t\\,4)\\,0.01\\,0.5)':d=8", 8)
        code, report, _ = self.build({"shot_id": "S01", "trim_s": 3, "dialogue": "小聲的那一段"})
        self.assertEqual(code, 0)
        self.assertAlmostEqual(report["shots"][0]["out_lufs"], -16.0, delta=1.0)
        self.tone("S01", 2)
        code, report, film = self.build({"shot_id": "S01", "trim_s": 3, "voice_wav": "voice.wav", "clip_sound_db": -6})
        self.assertEqual(code, 0)
        self.assertGreater(level(film, 2.2, 0.7, 220), -40)            # the quiet stretch is lifted to its place as a bed

    def test_room_tone_does_not_jump_where_one_clip_continues_another(self):
        hum = "aevalsrc='0.004*sin(2*PI*220*t)+{}*sin(2*PI*880*t)':d=3"
        clip(self.work / "S01" / "muse_raw.mp4", "320x180", hum.format("0.3*lt(t\\,2)"), 3)       # talks, then only the room
        clip(self.work / "S02" / "muse_raw.mp4", "320x180", hum.format("0"), 3)
        chain = [{"shot_id": "S01", "dialogue": "講話"}, {"shot_id": "S02", "continue_from": "S01"}]
        code, report, film = self.build(*chain)
        self.assertEqual(code, 0)
        self.assertEqual(report["shots"][0]["gain_db"], report["shots"][1]["gain_db"])
        self.assertAlmostEqual(level(film, 2.2, 0.6, 220), level(film, 3.2, 0.6, 220), delta=1.5)
        self.assertEqual(report["warnings"], [])
        self.tone("S02", 2.5, 1760)
        code, report, film = self.build(chain[0], {**chain[1], "voice_wav": "voice.wav", "clip_sound_db": -14})
        self.assertEqual(report["shots"][1]["clip_sound_gain_db"], report["shots"][0]["gain_db"])
        self.assertAlmostEqual(level(film, 2.2, 0.35, 220), level(film, 5.6, 0.35, 220), delta=1.5)     # measured after the voice
        self.assertEqual(report["warnings"], [])
        code, report, _ = self.build({"shot_id": "S01", "dialogue": "講話", "target_lufs": -20}, chain[1])
        self.assertEqual(report["warnings"], [])                          # an asked-for level is not a mistake
        self.assertEqual(report["shots"][0]["gain_db"], report["shots"][1]["gain_db"])
        code, report, _ = self.build(chain[0], {**chain[1], "target_lufs": -24})
        self.assertTrue(any("接點的環境音會跳" in w for w in report["warnings"]))
        code, report, _ = self.build(chain[0], {"shot_id": "S02"})                              # not joined: the usual level
        self.assertEqual(report["shots"][1]["target_lufs"], -24.0)
        self.assertEqual(report["warnings"], [])

    def test_one_room_gain_for_every_kind_of_run(self):
        for sid in ("S01", "S02", "S03"):
            clip(self.work / sid / "muse_raw.mp4", "160x90", "aevalsrc='0.01*sin(2*PI*220*t)':d=2", 2)
            self.tone(sid, 1.5, 1760)
        said = {"voice_wav": "voice.wav", "clip_sound_db": -14}
        for kinds in (("said", ""), ("", "said"), ("said", "said", ""), ("", "", "said")):
            shots = [{"shot_id": f"S0{i}", **(said if k else {}), **({"continue_from": f"S0{i - 1}"} if i > 1 else {})}
                     for i, k in enumerate(kinds, 1)]
            code, report, _ = self.build(*shots)
            self.assertEqual(code, 0)
            gains = {s.get("clip_sound_gain_db", s["gain_db"]) for s in report["shots"]}
            self.assertEqual(len(gains), 1, (kinds, gains))
            self.assertEqual(report["warnings"], [], kinds)

    def test_joint_warning_names_the_field_that_helps(self):
        for sid in ("S01", "S02", "S03"):
            clip(self.work / sid / "muse_raw.mp4", "160x90", "aevalsrc='0.01*sin(2*PI*220*t)':d=2", 2)
        self.tone("S02", 1.5, 1760)
        first = {"shot_id": "S01", "target_lufs": -40}
        nxt = {"shot_id": "S02", "continue_from": "S01"}
        found = self.build(first, {**nxt, "voice_wav": "voice.wav", "clip_sound_db": -14})[1]["warnings"]
        self.assertTrue(any("的 clip_sound_db 改成 -" in w and "target_lufs" not in w for w in found), found)
        found = self.build(first, {**nxt, "target_lufs": -24})[1]["warnings"]
        self.assertTrue(any("target_lufs" in w for w in found), found)
        far = {"shot_id": "S03", "continue_from": "S01", "target_lufs": -24}
        self.assertFalse(any("接點" in w for w in self.build(first, {"shot_id": "S02"}, far)[1]["warnings"]))      # S02 sits between them

    def test_a_loud_clip_under_the_narrator(self):
        def room(sid, loud):
            clip(self.work / sid / "muse_raw.mp4", "160x90", f"aevalsrc='{loud}*sin(2*PI*220*t)':d=2", 2)
        for sid, loud in (("S01", 0.01), ("S02", 0.1)):
            room(sid, loud)
        self.tone("S02", 1.5, 1760)
        said = {"shot_id": "S02", "continue_from": "S01", "voice_wav": "voice.wav", "clip_sound_db": -14}
        # Nobody talks on screen: the whole run follows the loud clip down, and the film says which one did it.
        found = self.build({"shot_id": "S01"}, said)[1]["warnings"]
        self.assertTrue(any("S01：環境音只剩" in w and "跟著 S02" in w for w in found), found)
        # The first shot talks: matching the joint would drown the narrator, so that is not what gets advised.
        clip(self.work / "S01" / "muse_raw.mp4", "160x90", "aevalsrc='0.01*sin(2*PI*220*t)+0.15*sin(2*PI*880*t)':d=2", 2)
        found = self.build({"shot_id": "S01", "dialogue": "講話"}, said)[1]["warnings"]
        self.assertTrue(any("會蓋過旁白" in w for w in found), found)
        found = self.build({"shot_id": "S01", "dialogue": "講話"}, {**said, "clip_sound_db": None})[1]["warnings"]
        self.assertTrue(any("只有一邊留原聲" in w for w in found), found)
        found = self.build({"shot_id": "S01", "dialogue": "講話"}, {"shot_id": "S02", "continue_from": "S01", "audio_mode": "silent"})[1]["warnings"]
        self.assertEqual(found, [])                                      # silence that was asked for

    def test_caption_is_drawn_but_does_not_count_as_speech(self):
        clip(self.work / "S01" / "muse_raw.mp4", "320x180", "anoisesrc=d=2:c=pink:a=0.2", 2)
        code, report, _ = self.build({"shot_id": "S01", "caption": "只有字幕"})
        self.assertEqual(code, 0)
        self.assertEqual(report["shots"][0]["target_lufs"], -24.0)
        self.assertIn("只有字幕", (self.tmp / "cut" / "m.srt").read_text(encoding="utf-8"))
        self.assertEqual(self.build({"shot_id": "S01", "caption": "一", "dialogue": "二"})[0], 1)

    def test_a_new_cut_keeps_the_last_one(self):
        clip(self.work / "S01" / "muse_raw.mp4", "320x180", None, 2)
        _, _, film = self.build({"shot_id": "S01"})
        first = film.read_bytes()
        self.build({"shot_id": "S01", "trim_s": 1})
        kept = list((self.tmp / "cut").glob("prev-*/m_1080p.mp4"))
        self.assertEqual([p.read_bytes() for p in kept], [first])
        self.assertTrue((kept[0].parent / "review_1fps.jpg").is_file())
        spec = self.tmp / "s.json"
        code = assemble_flow.main([str(spec), "--work-dir", str(self.work), "--out-dir", str(self.tmp / "cut"), "--no-subs", "--title", "other"])
        self.assertEqual(code, 0)
        self.assertFalse((self.tmp / "cut" / "m_1080p.mp4").exists())     # moved aside with its own report and sheet
        self.assertEqual(len(list((self.tmp / "cut").glob("prev-*/assemble_report.json"))), 2)

    def test_review_sheet_has_no_empty_row(self):
        clip(self.work / "S01" / "muse_raw.mp4", "320x180", None, 5)
        self.build({"shot_id": "S01", "trim_s": 4.2})
        self.assertEqual(dims(self.tmp / "cut" / "review_1fps.jpg"), (4 * 384, 216))

    def test_shortfalls_are_reported(self):
        clip(self.work / "S01" / "muse_raw.mp4", "320x180", None, 3)
        code, report, _ = self.build({"shot_id": "S01", "trim_s": 8, "dialogue": "有台詞"})
        self.assertEqual(code, 0)
        self.assertTrue(any("只剩 3.00 秒" in w for w in report["warnings"]))
        self.assertTrue(any("原檔沒有聲音" in w for w in report["warnings"]))
        self.tone("S01", 2.5)
        code, report, _ = self.build({"shot_id": "S01", "trim_s": 1, "voice_wav": "voice.wav"})
        self.assertTrue(any("多用了 1.5 秒原檔" in w for w in report["warnings"]))

    @unittest.skipUnless(FONT, "no CJK font found")
    def test_percent_and_backslash_in_a_line(self):
        clip(self.work / "S01" / "muse_raw.mp4", "320x180", "sine=f=220:d=1", 1)
        spec = self.tmp / "s.json"
        spec.write_text("\ufeff" + json.dumps({"project": "m", "shots": [{"shot_id": "S01", "dialogue": "進步 20% \\n\n\n第二行"}]}), encoding="utf-8")
        out = self.tmp / "cut"
        self.assertEqual(assemble_flow.main([str(spec), "--work-dir", str(self.work), "--out-dir", str(out)]), 0)
        self.assertIn("進步 20% \\n\n第二行\n", (out / "m.srt").read_text(encoding="utf-8"))

    def test_voice_replaces_the_clip_sound_unless_a_bed_is_asked_for(self):
        clip(self.work / "S01" / "muse_raw.mp4", "640x360", "sine=f=220:d=4", 4)
        self.tone("S01", 3)
        base = {"shot_id": "S01", "voice_wav": "voice.wav"}
        code, report, film = self.build(base)
        self.assertEqual(code, 0)
        self.assertAlmostEqual(report["dialogue_lufs"], -16.0, delta=1.0)
        alone = level(film, 0.5, 2, 880) - level(film, 0.5, 2, 220)
        code, report, film = self.build({**base, "clip_sound_db": -14})
        self.assertEqual(code, 0)
        self.assertAlmostEqual(report["seconds"], 4.0, delta=0.1)       # the picture is not cut to the voice
        mixed = level(film, 0.5, 2, 880) - level(film, 0.5, 2, 220)
        self.assertGreater(alone, mixed + 10)                           # the band filter itself leaks at about -26 dB
        self.assertGreater(mixed, 6)                                    # the voice still leads

    def test_long_voice_uses_more_clip_first_then_holds_the_last_frame(self):
        clip(self.work / "S01" / "muse_raw.mp4", "640x360", None, 4)
        self.tone("S01", 3.5)
        code, report, _ = self.build({"shot_id": "S01", "trim_s": 2, "voice_wav": "voice.wav"})
        self.assertEqual(code, 0)
        self.assertAlmostEqual(report["seconds"], 3.5, delta=0.1)
        self.assertNotIn("frozen_tail_s", report["shots"][0])
        self.tone("S01", 6)
        code, report, film = self.build({"shot_id": "S01", "voice_wav": "voice.wav"})
        self.assertEqual(code, 0)
        self.assertAlmostEqual(report["shots"][0]["frozen_tail_s"], 2.0, delta=0.1)
        self.assertTrue(any("最後一格停了" in w for w in report["warnings"]))
        v_len, a_len = assemble_flow.stream_seconds(film)
        self.assertAlmostEqual(v_len, 6.0, delta=0.1)
        self.assertAlmostEqual(a_len, 6.0, delta=0.1)

    def test_sound_does_not_slip_a_little_more_at_every_joint(self):
        # Real case: each joint added a few ms, so sound pulled out of the film ran 0.1 s late by the fourth shot.
        shots = []
        for i in range(1, 9):
            sid = f"S{i:02d}"
            clip(self.work / sid / "muse_raw.mp4", "320x180", "sine=f=220:d=2", 2)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=880:d=0.2", "-af", "apad=whole_dur=1",
                            str(self.work / sid / "voice.wav")], check=True)
            shots.append({"shot_id": sid, "voice_wav": "voice.wav", "trim_s": 1.53})        # not a whole number of frames
        code, report, film = self.build(*shots)
        self.assertEqual(code, 0)
        self.assertAlmostEqual(report["shots"][0]["seconds"], 37 / 24, places=3)
        wav = self.tmp / "film.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(film), "-vn", "-ac", "1", "-ar", "8000", "-f", "s16le",
                        str(wav)], check=True)
        pcm = array.array("h", wav.read_bytes())
        loud = [i / 8000 for i in range(1, len(pcm)) if abs(pcm[i]) > 1500 and max(map(abs, pcm[max(0, i - 800):i])) <= 1500]
        self.assertEqual(len(loud), 8)
        late = [t - i * 37 / 24 for i, t in enumerate(loud)]
        self.assertLess(max(late) - min(late), 0.01, late)

    def test_missing_or_silent_voice_stops(self):
        clip(self.work / "S01" / "muse_raw.mp4", "640x360", None, 2)
        shot = {"shot_id": "S01", "voice_wav": "voice.wav"}
        self.assertEqual(self.build(shot)[0], 1)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=d=2",
                        str(self.work / "S01" / "voice.wav")], check=True)
        self.assertEqual(self.build(shot)[0], 1)
        self.assertEqual(self.build({"shot_id": "S01", "voice_wav": "../S01/voice.wav"})[0], 1)

    def test_silent_shot_and_square_film(self):
        clip(self.work / "S01" / "muse_raw.mp4", "480x480", "sine=f=220:d=2", 2)
        code, report, film = self.build({"shot_id": "S01", "audio_mode": "silent"}, aspect="1:1")
        self.assertEqual(code, 0)
        self.assertEqual(dims(film), (1080, 1080))
        self.assertIsNone(report["final_lufs"])
        self.assertEqual(report["warnings"], [])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_TESTS_TEST_ASSEMBLE_FLOW_PY_0CF1C8460B

# google-flow-video/tests/test_flow_setup.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/google-flow-video/tests/test_flow_setup.py")"
cat > "{{SYNC_ROOT}}/skills/google-flow-video/tests/test_flow_setup.py" <<'AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_TESTS_TEST_FLOW_SETUP_PY_6E3CFAE879'
"""Offline tests for flow_setup.py: config edits on temp copies only, never the real agent configs."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock
import json, os, shutil, sys, tempfile, threading, unittest, urllib.request

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import flow_setup  # noqa: E402

TOML = """model = "x"

[mcp_servers.chrome_devtools]
command = "npx"
args = ["-y", "chrome-devtools-mcp", "--autoConnect"]
startup_timeout_sec = 60.0

[mcp_servers.other]
command = "foo"
args = ["--keep"]
"""
PORT_URL = "http://127.0.0.1:9333"


class ArgsTests(unittest.TestCase):
    def setUp(self):
        self.env = mock.patch.dict(os.environ, {"GOOGLE_FLOW_CHROME_PORT": "9333"})
        self.env.start()

    def tearDown(self):
        self.env.stop()

    def test_classify_modes(self):
        port = ["-y", "chrome-devtools-mcp@latest", "--browserUrl", PORT_URL]
        auto = ["-y", "chrome-devtools-mcp@latest", "--autoConnect"]
        self.assertEqual(flow_setup.classify(port, "port"), "ready")
        self.assertEqual(flow_setup.classify(auto, "port"), "wrong-mode")
        self.assertEqual(flow_setup.classify(auto, "auto"), "ready")
        self.assertEqual(flow_setup.classify(["-y", "chrome-devtools-mcp"], "port"), "no-connect")
        self.assertEqual(flow_setup.classify(["-y", "chrome-devtools-mcp", "--browser-url=http://127.0.0.1:9222"]),
                         "wrong-mode")
        self.assertEqual(flow_setup.classify(["something-else"]), "conflict")

    def test_rewrite_switches_mode_and_keeps_other_flags(self):
        start = ["-y", "chrome-devtools-mcp", "--autoConnect", "--headless", "--browserUrl", "http://x:1"]
        out = flow_setup.rewrite_args(start, "port")
        self.assertEqual(out, ["-y", "chrome-devtools-mcp", "--browserUrl", PORT_URL, "--headless",
                               "--no-usage-statistics", "--no-performance-crux"])
        self.assertEqual(flow_setup.rewrite_args(out, "port"), out)          # idempotent
        back = flow_setup.rewrite_args(out, "auto")
        self.assertIn("--autoConnect", back)
        self.assertNotIn("--browserUrl", back)

    def test_patch_toml_only_touches_target_section(self):
        new = flow_setup.patch_codex_toml(TOML, "chrome_devtools", "port")
        self.assertIn(f'"--browserUrl", "{PORT_URL}"', new)
        self.assertNotIn('"--autoConnect"', new)
        self.assertIn('args = ["--keep"]', new)
        self.assertIn("startup_timeout_sec = 60.0", new)
        self.assertEqual(flow_setup.patch_codex_toml(new, "chrome_devtools", "port"), new)
        try:
            import tomllib
        except ImportError:
            return
        self.assertIn(PORT_URL, tomllib.loads(new)["mcp_servers"]["chrome_devtools"]["args"])

    def test_patch_refuses_multiline_args(self):
        with self.assertRaises(ValueError):
            flow_setup.patch_codex_toml('[mcp_servers.chrome_devtools]\nargs = [\n  "-y",\n]\n', "chrome_devtools", "port")

    def test_parse_major(self):
        self.assertEqual(flow_setup.parse_major("Google Chrome 158.0.8127.108"), 158)
        self.assertEqual(flow_setup.parse_major("    version    REG_SZ    146.0.1.2"), 146)
        self.assertIsNone(flow_setup.parse_major("nothing"))


class AntigravityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.env = mock.patch.dict(os.environ, {"GEMINI_CONFIG": str(self.tmp), "GOOGLE_FLOW_CHROME_PORT": "9333"})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_adds_entry_and_keeps_others(self):
        cfg = self.tmp / "mcp_config.json"
        cfg.write_text(json.dumps({"mcpServers": {"blender": {"command": "uvx", "args": ["mcp-for-blender"]}}}))
        state = flow_setup.antigravity_state("port")[0]
        self.assertEqual(state, "missing")
        self.assertTrue(flow_setup.install_antigravity(state, "port", False, dry=True).startswith("would-write"))
        self.assertNotIn("chrome-devtools", cfg.read_text())
        self.assertTrue(flow_setup.install_antigravity(state, "port", False, dry=False).startswith("written"))
        data = json.loads(cfg.read_text())
        self.assertIn("blender", data["mcpServers"])
        self.assertIn(PORT_URL, data["mcpServers"]["chrome-devtools"]["args"])
        self.assertEqual(flow_setup.antigravity_state("port")[0], "ready")
        backups = list(self.tmp.glob("mcp_config.json.bak-google-flow-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].stat().st_mode & 0o777, 0o600)

    def test_existing_auto_entry_needs_fix_flag(self):
        cfg = self.tmp / "mcp_config.json"
        cfg.write_text(json.dumps({"mcpServers": {"chrome-devtools": {
            "command": "npx", "args": ["-y", "chrome-devtools-mcp@latest", "--autoConnect"]}}}))
        self.assertEqual(flow_setup.antigravity_state("port")[0], "wrong-mode")
        self.assertEqual(flow_setup.install_antigravity("wrong-mode", "port", False, dry=False), "unchanged")
        flow_setup.install_antigravity("wrong-mode", "port", True, dry=False)
        self.assertEqual(flow_setup.antigravity_state("port")[0], "ready")


class _FakeChrome(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/json/list":
            body = json.dumps([{"type": "page", "url": "https://flow.google.com/"}])
        else:
            body = json.dumps({"Browser": "Chrome/999.0", "webSocketDebuggerUrl": "ws://127.0.0.1/devtools/browser/x"})
        self.send_response(200 if self.path in ("/json/version", "/json/list") else 404)
        self.end_headers()
        self.wfile.write(body.encode())

    def do_PUT(self):
        self.server.opened.append(self.path)
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        pass


class PartialMachineTests(unittest.TestCase):
    def check(self, **states):
        funcs = {a: (lambda want, s=s: (s, a, [])) for a, s in states.items()}
        with mock.patch.object(flow_setup, "prereqs", return_value=({}, True)), mock.patch.object(flow_setup, "STATE_FUNCS", funcs), \
                mock.patch.object(flow_setup, "probe_port", return_value=None):
            return flow_setup.main(["check", "--skip-upstream"])

    def test_agents_that_are_not_installed_do_not_block(self):
        self.assertEqual(self.check(codex="cli-missing", claude="ready", antigravity="ready"), 0)
        self.assertEqual(self.check(codex="cli-missing", claude="missing", antigravity="ready"), 1)
        self.assertEqual(self.check(codex="cli-missing", claude="cli-missing", antigravity="missing"), 1)

    def test_a_machine_without_antigravity(self):
        home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, home, True)
        env = {k: v for k, v in os.environ.items() if k != "GEMINI_CONFIG"}
        real = Path.is_dir
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(flow_setup.Path, "home", return_value=home), \
                mock.patch.object(flow_setup.shutil, "which", return_value=None), \
                mock.patch.object(flow_setup.Path, "is_dir", lambda p: False if str(p) == "/Applications" else real(p)):
            self.assertEqual(flow_setup.antigravity_state("port")[0], "cli-missing")
            (home / "Applications" / "Antigravity.app").mkdir(parents=True)
            self.assertEqual(flow_setup.antigravity_state("port")[0], "missing")

    def test_commands_run_by_their_full_path(self):
        with mock.patch.object(flow_setup.shutil, "which", return_value="C:/npm/codex.cmd"), \
                mock.patch.object(flow_setup.subprocess, "run") as ran:
            flow_setup.run(["codex", "mcp", "list"])
        self.assertEqual(ran.call_args.args[0], ["C:/npm/codex.cmd", "mcp", "list"])

    def test_npx_goes_through_cmd_on_windows(self):
        with mock.patch.object(flow_setup.os, "name", "nt"):
            self.assertEqual(flow_setup.npx_command(), ["cmd", "/c", "npx"])
        with mock.patch.object(flow_setup.os, "name", "posix"):
            self.assertEqual(flow_setup.npx_command(), ["npx"])


class DownloadFolderTests(unittest.TestCase):
    def test_the_window_saves_into_its_own_folder_and_keeps_other_settings(self):
        home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, home, True)
        prof = home / "chrome-profile"
        prefs = prof / "Default" / "Preferences"
        prefs.parent.mkdir(parents=True)
        prefs.write_text(json.dumps({"profile": {"name": "x"}, "download": {"extensions_to_open": "pdf"}}), encoding="utf-8")
        with mock.patch.dict(os.environ, {"GOOGLE_FLOW_VIDEO_HOME": str(home)}):
            self.assertEqual(flow_setup.set_download_dir(prof), "set")
            self.assertEqual(flow_setup.set_download_dir(prof), "unchanged")
            data = json.loads(prefs.read_text(encoding="utf-8"))
            self.assertEqual(data["download"]["default_directory"], str(home / "downloads"))
            self.assertEqual((data["profile"], data["download"]["extensions_to_open"]), ({"name": "x"}, "pdf"))
            self.assertTrue((home / "downloads").is_dir())
            prefs.write_text("{broken", encoding="utf-8")
            self.assertEqual(flow_setup.set_download_dir(prof), "unreadable")
            self.assertEqual(prefs.read_text(encoding="utf-8"), "{broken")
            self.assertEqual(flow_setup.set_download_dir(home / "new-profile"), "set")


class SkipUpstreamTests(unittest.TestCase):
    def test_check_can_ignore_the_reference_copy(self):
        missing = {"state": "missing", "commit": None, "path": "x"}
        ready = {a: (lambda want: ("ready", a, [])) for a in flow_setup.AGENTS}
        with mock.patch.object(flow_setup, "prereqs", return_value=({}, True)), mock.patch.object(flow_setup, "STATE_FUNCS", ready), \
                mock.patch.object(flow_setup, "probe_port", return_value=None), \
                mock.patch.object(flow_setup, "upstream_state", return_value=missing):
            self.assertEqual(flow_setup.main(["check"]), 1)
            self.assertEqual(flow_setup.main(["check", "--skip-upstream"]), 0)


class SecondSiteTests(unittest.TestCase):
    """muse-video shares the window: its tab is opened in the running Chrome, and Google's login says nothing about it."""

    def setUp(self):
        self.server = HTTPServer(("127.0.0.1", 0), _FakeChrome)
        self.server.opened = []
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        patch = mock.patch.dict(os.environ, {"GOOGLE_FLOW_CHROME_PORT": str(self.server.server_port)})
        patch.start()
        self.addCleanup(patch.stop)

    def test_opens_a_tab_only_when_that_site_has_none(self):
        self.assertTrue(flow_setup.open_tab("https://flow.google.com/project/x"))
        self.assertEqual(self.server.opened, [])
        self.assertTrue(flow_setup.open_tab("https://muse.ai/"))
        self.assertEqual(self.server.opened, ["/json/new?https://muse.ai/"])

    def test_google_sign_in_tab_does_not_block_another_site(self):
        sign_in = [{"url": "https://accounts.google.com/v3/signin/identifier?continue=x"}]
        with mock.patch.object(flow_setup, "start_flow_chrome", return_value="running"), \
                mock.patch.object(flow_setup, "list_targets", return_value=sign_in):
            self.assertEqual(flow_setup.main(["chrome", "--url", "https://muse.ai/"]), 0)
            self.assertEqual(flow_setup.main(["chrome"]), 3)
            self.assertEqual(self.server.opened, ["/json/new?https://muse.ai/"])     # the sign-in tab is the Flow tab
            self.assertEqual(flow_setup.main(["chrome", "--url", "https://muse.ai/", "--dry-run"]), 0)
            self.assertEqual(len(self.server.opened), 1)


class ChromeProbeTests(unittest.TestCase):
    def test_probe_sees_a_debuggable_browser_and_nothing_else(self):
        server = HTTPServer(("127.0.0.1", 0), _FakeChrome)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            self.assertEqual(flow_setup.probe_port(server.server_port), "Chrome/999.0")
        finally:
            server.shutdown()
            server.server_close()
        self.assertIsNone(flow_setup.probe_port(server.server_port, timeout=0.5))

    def test_loopback_probe_ignores_proxy_variables(self):
        # AntiGravity's sandboxed terminal sets HTTP_PROXY; the probe must still reach 127.0.0.1 directly.
        server = HTTPServer(("127.0.0.1", 0), _FakeChrome)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        dead_proxy = "http://127.0.0.1:9"  # nothing listens here, so a proxied request fails
        env = {k: v for k, v in os.environ.items() if k.lower() not in ("no_proxy", "http_proxy", "https_proxy", "all_proxy")}
        env.update({"HTTP_PROXY": dead_proxy, "http_proxy": dead_proxy, "ALL_PROXY": dead_proxy})
        try:
            with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(urllib.request, "_opener", None):
                self.assertEqual(flow_setup.probe_port(server.server_port), "Chrome/999.0")
                self.assertEqual([p["url"] for p in flow_setup.list_targets(server.server_port)], ["https://flow.google.com/"])
        finally:
            server.shutdown()
            server.server_close()

    def test_chrome_check_reports_down(self):
        with mock.patch.object(flow_setup, "probe_port", return_value=None):
            self.assertEqual(flow_setup.main(["chrome", "--check"]), 1)


class GuardTests(unittest.TestCase):
    def test_profile_refuses_cloud_and_git_folders(self):
        self.assertIsNotNone(flow_setup.profile_problem(Path("/home/someone/Library/CloudStorage/SomeDrive/b/profile")))
        self.assertIsNotNone(flow_setup.profile_problem(Path("/tmp/repo/.git/profile")))
        self.assertIsNone(flow_setup.profile_problem(Path(tempfile.gettempdir()) / "flow-profile"))

    def test_login_state(self):
        sign_in = [{"url": "https://accounts.google.com/v3/signin/identifier?continue=x"}]
        self.assertEqual(flow_setup.login_state(sign_in), "required")
        self.assertEqual(flow_setup.login_state(sign_in + [{"url": "https://flow.google.com/project/abc"}]), "ok")
        self.assertEqual(flow_setup.login_state([{"url": "https://flow.google.com/"}]), "unknown")

    def test_port_owner_reads_user_data_dir(self):
        prof = flow_setup.profile_dir()
        ps = (f" 101 /Applications/Chrome --user-data-dir={prof} --remote-debugging-port=9334 --no-first-run\n"
              " 102 /Applications/Chrome --user-data-dir=/x/other --remote-debugging-port=9333\n"
              f" 103 /Applications/Chrome Helper --type=renderer --user-data-dir={prof} --remote-debugging-port=9334\n")
        fake = mock.Mock(stdout=ps)
        with mock.patch.object(flow_setup, "run", return_value=fake), mock.patch.object(flow_setup.os, "name", "posix"), \
                mock.patch.object(flow_setup.shutil, "which", return_value="/bin/ps"):
            self.assertEqual([pid for pid, _ in flow_setup.chrome_processes()], [101, 102])
            self.assertEqual(flow_setup.port_owner(9334), "flow")
            self.assertEqual(flow_setup.port_owner(9333), "other")
            self.assertEqual(flow_setup.port_owner(9400), "unknown")

    def test_start_refuses_a_port_held_by_another_profile(self):
        with mock.patch.object(flow_setup, "probe_port", return_value="Chrome/1"), \
                mock.patch.object(flow_setup, "port_owner", return_value="other"), \
                mock.patch.object(flow_setup, "profile_problem", return_value=None):
            self.assertTrue(flow_setup.start_flow_chrome("https://flow.google.com/", dry=True).startswith("failed"))

    def test_stop_never_signals_other_profiles(self):
        with mock.patch.object(flow_setup, "probe_port", return_value="Chrome/1"), \
                mock.patch.object(flow_setup, "chrome_processes", return_value=[(102, "--user-data-dir=/x/other")]), \
                mock.patch.object(flow_setup.os, "kill") as kill:
            self.assertTrue(flow_setup.stop_flow_chrome().startswith("failed"))
            kill.assert_not_called()


class ClaudeReplaceTests(unittest.TestCase):
    def test_backs_up_the_config_named_by_claude_config_dir_before_removing(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / ".claude.json").write_text('{"mcpServers": {}}')
            calls = []

            def fake_run(cmd, timeout=60, cwd=None):
                calls.append((cmd[:3], sorted(p.name for p in tmp.iterdir())))
                return mock.Mock(returncode=0, stdout="", stderr="")
            with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": str(tmp)}), \
                    mock.patch.object(flow_setup, "run", side_effect=fake_run):
                self.assertIn(str(tmp / ".claude.json"), flow_setup.install_claude("wrong-mode", "user", "port", True, dry=True))
                self.assertEqual(calls, [])
                res = flow_setup.install_claude("wrong-mode", "user", "port", True, dry=False)
            self.assertTrue(res.startswith("replaced (backup "))
            first_cmd, files_then = calls[0]
            self.assertEqual(first_cmd, ["claude", "mcp", "remove"])
            self.assertTrue(any(n.startswith(".claude.json.bak-google-flow-") for n in files_then))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class UpstreamTests(unittest.TestCase):
    def test_occupied_folder_is_not_touched(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / "upstream").mkdir()
            (tmp / "upstream" / "mine.txt").write_text("keep")
            with mock.patch.dict(os.environ, {"GOOGLE_FLOW_VIDEO_HOME": str(tmp)}):
                self.assertEqual(flow_setup.upstream_state()["state"], "occupied")
                self.assertTrue(flow_setup.install_upstream(dry=False).startswith("STOP"))
            self.assertTrue((tmp / "upstream" / "mine.txt").is_file())
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_TESTS_TEST_FLOW_SETUP_PY_6E3CFAE879

# google-flow-video/tests/test_flow_stage.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/google-flow-video/tests/test_flow_stage.py")"
cat > "{{SYNC_ROOT}}/skills/google-flow-video/tests/test_flow_stage.py" <<'AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_TESTS_TEST_FLOW_STAGE_PY_1EFC5E1523'
"""Offline tests for flow_stage.py (synthetic clips made with ffmpeg; no network, no browser)."""
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
import io, json, os, shutil, subprocess, sys, tempfile, unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import flow_stage  # noqa: E402

HAVE_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


def call(*argv):
    out, errs = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(errs):
        try:
            code = flow_stage.main(list(argv))
        except SystemExit as exc:
            code = exc.code if isinstance(exc.code, int) else 2
    return code, out.getvalue(), errs.getvalue()


def clip(path: Path, audio: bool = True, secs: int = 4):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=s=640x360:r=24:d={secs}"]
    if audio:
        cmd += ["-f", "lavfi", "-i", f"sine=f=300:d={secs}", "-c:a", "aac", "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)]
    subprocess.run(cmd, check=True)


class PlanTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, spec):
        p = self.tmp / "shots.json"
        p.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
        return p

    def test_frames_shot_with_dialogue_is_an_error(self):
        p = self.write({"aspect_ratio": "16:9", "shots": [
            {"shot_id": "S01", "video_mode": "frames", "first_frame": "a.png", "dialogue": "大家好",
             "prompt": "camera pushes in, nobody speaks"}]})
        code, out, _ = call("plan", str(p))
        self.assertEqual(code, 1)
        self.assertIn("拆成兩鏡", out)

    def test_veo_cannot_carry_voice(self):
        p = self.write({"shots": [{"shot_id": "S01", "video_mode": "ingredients", "model": "Veo 3.1 - Lite",
                                   "dialogue": "你好", "prompt": "@teacher says 你好 with @Voice"}]})
        code, out, _ = call("plan", str(p))
        self.assertEqual(code, 1)
        self.assertIn("Omni 1.2 Flash", out)

    def test_multiple_outputs_rejected(self):
        p = self.write({"outputs": 2, "shots": [{"shot_id": "S01", "video_mode": "frames", "first_frame": "a.png",
                                                 "prompt": "nobody speaks"}]})
        code, out, _ = call("plan", str(p))
        self.assertEqual(code, 1)
        self.assertIn("x 1", out)

    def test_warnings_and_strict(self):
        p = self.write({"shots": [{"shot_id": "S01", "video_mode": "ingredients",
                                   "dialogue": "這一句台詞實在是太長了根本講不完的啦", "prompt": "a teacher talks"}]})
        code, out, _ = call("plan", str(p))
        self.assertEqual(code, 0)
        self.assertIn("一字不差", out)
        self.assertIn("超過", out)
        self.assertEqual(call("plan", str(p), "--strict")[0], 1)

    def test_longer_shot_allows_more_characters(self):
        p = self.write({"shots": [{"shot_id": "S01", "video_mode": "ingredients", "duration_s": 8,
                                   "dialogue": "這一句台詞有十八個字左右沒問題吧好嗎", "prompt": "x"}]})
        code, out, _ = call("check-lines", str(p), "--strict")
        self.assertEqual(code, 0, out)
        self.assertIn("上限 24", out)

    def test_multi_speaker_array_is_an_error(self):
        p = self.write({"shots": [{"shot_id": "S01", "video_mode": "ingredients", "prompt": "x @Voice",
                                   "dialogue": [{"who": "A", "line": "你好"}, {"who": "B", "line": "再見"}]}]})
        code, out, _ = call("plan", str(p))
        self.assertEqual(code, 1)
        self.assertIn("一鏡一人說話", out)

    def test_dialogue_and_line_fields_read_the_same_way(self):
        p = self.write({"shots": [
            {"shot_id": "S01", "video_mode": "ingredients", "line": "你好", "prompt": "@Voice 你好"},
            {"shot_id": "S02", "video_mode": "ingredients", "dialogue": "", "line": "不算", "prompt": "x"},
            {"shot_id": "S03", "video_mode": "ingredients", "dialogue": {"who": "A", "line": "嗨"}, "prompt": "x"}]})
        code, out, _ = call("plan", str(p))
        self.assertEqual(code, 1)
        self.assertIn("S01｜影片→素材｜Omni 1.2 Flash｜4 秒｜x 1｜掛 @角色＋@語音（說話）", out)
        self.assertIn("S02｜影片→素材｜Omni 1.2 Flash｜4 秒｜x 1｜素材模式、無台詞", out)
        self.assertIn("S03：台詞要寫成一句字串", out)
        code, out, errs = call("check-lines", str(p))
        self.assertEqual(code, 1)
        self.assertIn("invalid=1", out)
        self.assertIn("S03", errs)

    def test_veo_duration_warnings(self):
        p = self.write({"shots": [
            {"shot_id": "S01", "video_mode": "frames", "model": "Veo 3.1 - Lite", "duration_s": 5,
             "first_frame": "a.png", "prompt": "nobody speaks"},
            {"shot_id": "S02", "video_mode": "frames", "model": "Veo 3.1 - Lite", "duration_s": 6,
             "first_frame": "a.png", "prompt": "nobody speaks"}]})
        code, out, _ = call("plan", str(p))
        self.assertEqual(code, 0)
        self.assertIn("S01：Veo 3.1 - Lite 的影格模式只有 4／6／8 秒", out)
        self.assertNotIn("S02：Veo", out)

    def test_unsafe_shot_id(self):
        p = self.write({"shots": [{"shot_id": "../S01", "video_mode": "frames", "first_frame": "a.png",
                                   "prompt": "nobody speaks"}]})
        self.assertEqual(call("plan", str(p))[0], 1)

    def test_upstream_example_passes(self):
        example = {"aspect_ratio": "16:9", "outputs": 1, "model": "Omni 1.2 Flash", "shots": [
            {"shot_id": "S01", "video_mode": "ingredients", "dialogue": "同學們，這題其實很簡單！",
             "prompt": "@teacher speaking with @Voice: 「同學們，這題其實很簡單！」"},
            {"video_mode": "frames", "shot_id": "S07", "first_frame": "frames/close.png",
             "prompt": "chalk sound only, nobody speaks, no spoken dialogue"}]}
        code, out, _ = call("plan", str(self.write(example)))
        self.assertEqual(code, 0, out)
        self.assertIn("errors=0 warnings=0", out)


class MixedFilmTests(unittest.TestCase):
    def test_muse_shots_and_outside_narration(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        spec = {"shots": [{"shot_id": "S01", "source": "muse", "duration_s": 12, "prompt": "x"},
                          {"shot_id": "S02", "video_mode": "frames", "first_frame": "a.png", "dialogue": "旁白在後製配", "voice_wav": "voice.wav",
                           "prompt": "nobody speaks, no spoken dialogue"}]}
        (tmp / "s.json").write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
        code, out, _ = call("plan", str(tmp / "s.json"))
        self.assertEqual(code, 0, out)
        self.assertIn("S01｜Muse 鏡", out)
        self.assertIn("後製旁白", out)


class GateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "AGENTS.md").write_text("x", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def evaluation(self, extra_row=None):
        sys.path.insert(0, str(Path(flow_stage.validator_path()).parent))
        import validate_tool_evaluation as v  # noqa: E402
        rows = [f"| {r} | tool | not-needed | reason long enough here | boundary long enough here |"
                for r in v.REQUIRED_ROUTE_IDS]
        if extra_row:
            rows.append(extra_row)
        text = "| route_id | tool_or_route | status | project_reason | boundary_and_fallback |\n|---|---|---|---|---|\n"
        (self.tmp / "TOOL_EVALUATION.md").write_text(text + "\n".join(rows) + "\n", encoding="utf-8")

    @unittest.skipUnless(flow_stage.validator_path().is_file(), "shared validator not installed")
    def test_missing_file_stops(self):
        code, out, _ = call("gate", "--start", str(self.tmp))
        self.assertEqual(code, 6)
        self.assertIn("paid-google-flow", out)

    @unittest.skipUnless(flow_stage.validator_path().is_file(), "shared validator not installed")
    def test_row_missing_counts_as_excluded(self):
        self.evaluation()
        code, out, _ = call("gate", "--start", str(self.tmp))
        self.assertEqual(code, 6)
        self.assertIn("excluded", out)

    @unittest.skipUnless(flow_stage.validator_path().is_file(), "shared validator not installed")
    def test_printed_row_cannot_pass_unedited(self):
        code, out, _ = call("gate", "--start", str(self.tmp))
        printed = next(l for l in out.splitlines() if l.startswith("| paid-google-flow |"))
        self.evaluation(printed)
        self.assertEqual(call("gate", "--start", str(self.tmp))[0], 6)

    @unittest.skipUnless(flow_stage.validator_path().is_file(), "shared validator not installed")
    def test_selected_row_passes(self):
        self.evaluation("| paid-google-flow | Google Flow via browser | selected | teacher clip needs Flow voices |"
                        " approve each shot's points, sequential, x 1 |")
        code, out, _ = call("gate", "--start", str(self.tmp))
        self.assertEqual(code, 0, out)


    @unittest.skipUnless(flow_stage.validator_path().is_file(), "shared validator not installed")
    def test_each_route_needs_its_own_row(self):
        self.evaluation("| paid-google-flow | Google Flow via browser | selected | teacher clip needs Flow voices |"
                        " approve each shot's points, sequential, x 1 |")
        code, out, _ = call("gate", "--route", "paid-muse-video", "--start", str(self.tmp))
        self.assertEqual(code, 6)
        self.assertIn("| paid-muse-video |", out)
        self.evaluation("| paid-muse-video | Muse via browser | selected | the desk shots need Muse sound |"
                        " approve each shot first, one at a time |")
        self.assertEqual(call("gate", "--route", "paid-muse-video", "--start", str(self.tmp))[0], 0)
        self.assertEqual(call("gate", "--start", str(self.tmp))[0], 6)


class StageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.old_stage = flow_stage.STAGE_DIR
        flow_stage.STAGE_DIR = Path(tempfile.gettempdir()) / f"google_flow_upload_test_{os.getpid()}"

    def tearDown(self):
        shutil.rmtree(flow_stage.STAGE_DIR, ignore_errors=True)
        flow_stage.STAGE_DIR = self.old_stage
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_stage_and_clean(self):
        img = self.tmp / "first.png"
        img.write_bytes(b"\x89PNG fake")
        code, out, _ = call("stage", str(img), "--name", "S01")
        self.assertEqual(code, 0)
        staged = Path(out.strip())
        self.assertEqual(staged.name, "S01.png")
        self.assertTrue(staged.is_file())
        self.assertEqual(call("clean")[0], 0)
        self.assertFalse(flow_stage.STAGE_DIR.exists())

    def test_stage_never_swaps_one_file_for_another_silently(self):
        for who in ("lin", "bo"):
            (self.tmp / who).mkdir()
            (self.tmp / who / "sheet.png").write_bytes(who.encode())
        lin, bo = (str(self.tmp / who / "sheet.png") for who in ("lin", "bo"))
        self.assertEqual(call("stage", lin)[0], 0)
        self.assertEqual(call("stage", lin)[0], 0)              # the same file again is fine
        self.assertEqual(call("stage", bo)[0], 1)
        self.assertEqual((flow_stage.STAGE_DIR / "sheet.png").read_bytes(), b"lin")
        self.assertEqual(call("stage", bo, "--name", "bo")[0], 0)
        self.assertEqual(call("stage", bo, "--replace")[0], 0)
        voice = self.tmp / "v.wav"
        voice.write_bytes(b"x")
        self.assertEqual(call("stage", str(voice))[0], 0)       # Muse takes voice samples too

    def test_stage_rejects_paths_and_non_images(self):
        img = self.tmp / "first.png"
        img.write_bytes(b"x")
        self.assertNotEqual(call("stage", str(img), "--name", "../evil.png")[0], 0)
        doc = self.tmp / "a.txt"
        doc.write_text("x")
        self.assertEqual(call("stage", str(doc))[0], 1)


@unittest.skipUnless(HAVE_FFMPEG, "ffmpeg not installed")
class CollectTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_collect_moves_and_refuses_overwrite(self):
        src = self.tmp / "dl.mp4"
        clip(src)
        out = self.tmp / "work" / "S01" / "flow_raw.mp4"
        code, text, _ = call("collect", "--file", str(src), "--out", str(out), "--expect-audio", "--expect-seconds", "4")
        self.assertEqual(code, 0, text)
        self.assertTrue(out.is_file())
        self.assertFalse(src.exists())
        self.assertIn("audio_streams=1", text)
        clip(src)
        self.assertEqual(call("collect", "--file", str(src), "--out", str(out))[0], 1)
        self.assertTrue(src.exists())
        code, text, _ = call("collect", "--file", str(src), "--out", str(out), "--replace")
        self.assertEqual(code, 0)
        self.assertEqual(len(list(out.parent.glob("flow_raw.prev-*.mp4"))), 1)

    def test_collect_checks(self):
        silent = self.tmp / "silent.mp4"
        clip(silent, audio=False)
        out = self.tmp / "S02" / "flow_raw.mp4"
        self.assertEqual(call("collect", "--file", str(silent), "--out", str(out), "--expect-audio")[0], 1)
        self.assertEqual(call("collect", "--file", str(silent), "--out", str(out), "--expect-seconds", "8")[0], 1)
        for wrong in ("1:1", "9:16", "4:3"):
            self.assertEqual(call("collect", "--file", str(silent), "--out", str(out), "--expect-aspect", wrong)[0], 1, wrong)
        self.assertTrue(silent.exists())
        Path(str(silent) + ".crdownload").write_bytes(b"x")
        self.assertEqual(call("collect", "--file", str(silent), "--out", str(out))[0], 1)
        self.assertTrue(silent.exists())
        tiny = self.tmp / "tiny.mp4"
        tiny.write_bytes(b"0" * 100)
        self.assertEqual(call("collect", "--file", str(tiny), "--out", str(out))[0], 1)
        self.assertEqual(call("collect", "--file", str(silent), "--out", str(self.tmp) + "/")[0], 2)

    def test_latest_download_lists_finished_files_only(self):
        dl = self.tmp / "dl"
        dl.mkdir()
        clip(dl / "done.mp4")
        clip(dl / "busy.mp4")
        (dl / "busy.mp4.crdownload").write_bytes(b"x")
        code, out, _ = call("latest-download", "--dir", str(dl))
        self.assertEqual(code, 0)
        self.assertIn("done.mp4", out)
        self.assertNotIn("busy.mp4\n", out)
        self.assertIn("found=1", out)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_GOOGLE_FLOW_VIDEO_TESTS_TEST_FLOW_STAGE_PY_1EFC5E1523

test -f "{{SYNC_ROOT}}/skills/google-flow-video/SKILL.md" && echo "google-flow-video installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
