# 29-Video-Processing-Automation-Skill-安裝

> 版本：2026-07-29 三 Agent 共用版
> 用途：安裝 `video-processing-automation` 全域 skill，把原始影片處理成上架包，包含 Auto-Editor 智能剪輯、FFmpeg Full 字幕／混音、多種本機或雲端 STT、文字稿、標題、封面與 metadata；不預設直式或 9:16 裁切。
> 成品：下載者可直接使用本文文末「內建 Skill 完整安裝內容」建立 `video-tool-evaluation` 與 `video-processing-automation` 兩個共用 Skills。

## 來源與歷史紀錄

- 初次同步日期：2026-06-03。
- 來源 repo：https://github.com/mathruffian-dot/2026-YouTube
- 來源 commit：`a0171ce`。
- 2026-06-04 已補入 Groq Python SDK 安裝、Groq Google 登入建立 API key、安全複製與 `{{SECRETS_DIR}}/groq_api_key` 保存流程。
- 2026-06-29 依實際重跑影片後製流程，補入 `espeakng-loader` 檢查、專案詞彙表 `200_Reference/vocabulary.md`、CFR source 保留、SRT 清理順序與 ffprobe 驗收。
- 2026-07-28 補入官方 Auto-Editor、FFmpeg Full、ImageMagick、
  faster-whisper、whisper.cpp、SenseVoice、MacWhisper、BGM ducking 與
  FFmpeg/libass 字幕 routes；本機模型與 binary 由內建 optional tools
  installer 重建。
- 2026-07-29 新增 `transcribe_preferred.py` 統一入口：正式 STT 固定
  Groq → faster-whisper → MacWhisper，whisper.cpp 只供明確快速預覽，
  SenseVoice 只供中文／粵語、情緒與聲音事件補充分析。
- 2026-07-29 接入 `video-tool-evaluation`：多步驟處理在 smart cut、雲端
  上傳或其他素材異動前，先完成 55-route `TOOL_EVALUATION.md`。
- Codex 全域 skill：`{{SYNC_ROOT}}/skills/video-processing-automation/SKILL.md`。

## Codex 相容化調整

- 保留來源 repo 的影片生產線核心：smart cut、Groq Whisper STT、SRT 重切、字幕清理、標題候選、封面提示、metadata、短片候選與切片腳本；另加入 faster-whisper、whisper.cpp、SenseVoice、MacWhisper、FFmpeg Full 字幕與混音選項。
- 將來源工具專屬入口、設定資料夾、handoff 狀態與 agent 路由改寫為共用工作流與 Codex／Claude／AntiGravity adapter；個人頻道範例與品牌素材改為專案輸入。
- 封面圖預設使用當前 Agent 的原生影像生成能力、已核准 API／CLI fallback，或使用者提供的圖像流程，不依賴來源 repo 的本機生圖腳本。
- 頻道名稱、人物照、色票、專有詞彙與輸出路徑都改成專案輸入，不寫死在全域 skill。
- 不內嵌 API key、OAuth token、影片素材、成品影片或個人圖片。

## 前置條件

- LazyPack Item 34 的共用 Python 3.12 runtime、Auto-Editor（安裝時取最新版）、
  FFmpeg Full、ImageMagick、Groq／ElevenLabs／OpenCC packages。
- 執行本 Skill 的
  `scripts/install_optional_video_tools.sh`，安裝 whisper.cpp 模型、
  SenseVoice native runtime／模型與選用 MacWhisper。
- 正式 STT 第二順位 WhisperX：執行本 Skill 的 `scripts/install_whisperx.sh`，在
  `{{CODEX_HOME}}/whisperx/.venv` 用 uv 建 Python 3.12 venv（whisperx 還不支援 3.14），裝安裝當下最新版
  whisperx（連帶 torch、pyannote，約 1 GB），並把 `whisperx-python` 寫進 Item 34 的共用 bin；
  `--check` 只讀檢查。第一次轉錄另下載中文對齊模型約 1.2 GB。venv 每台電腦各自重建。
- 兩位以上說話者（`--speakers on`）要用 pyannote 說話者分辨：在 Hugging Face 同意
  `pyannote/speaker-diarization-community-1` 的使用條款，建立 read token 存到
  `{{SECRETS_DIR}}/huggingface_api_key`（權限 600，不貼進對話或 repo）。
- 若使用 faster-whisper（第三順位），另安裝 Item 33 `audio-to-md` runtime。
- Groq STT 路線需要 `GROQ_API_KEY` 或 `{{SECRETS_DIR}}/groq_api_key`。
- Pexels 與 ElevenLabs 是 creation-side optional adapters；Pexels API
  免費但需要 key，ElevenLabs 有免費 credits 且超額／特定功能付費。
- Codex sandbox 若在 Python 語法檢查時擋住 `~/Library/Caches/com.apple.python`，將該路徑加入 writable roots；本機已補入 `{{HOME}}/Library/Caches/com.apple.python`。

## Groq 帳號與 API key

Groq Whisper STT 會把音訊送到 Groq。只有在使用者同意雲端 STT 路線時才建立或使用 API key。

建立流程：

1. 開啟 `https://console.groq.com/keys`。
2. 使用 `Continue with Google` 登入或註冊 Groq。
3. Google 帳號選擇、授權、密碼或一次性驗證碼都由使用者本人在瀏覽器完成。
4. 在 API Keys 頁點 `Create API Key`。
5. Display Name 建議使用用途名稱，例如 `codex-video-processing-automation`。
6. 送出後停在一次性 key 顯示畫面；不要把 key 貼進對話、repo、LazyPack、Obsidian 或截圖。
7. 可按頁面 `Copy` 讓 key 進入使用者剪貼簿，但不要讀取或輸出 key。
8. 由使用者保存到本機秘密檔：

```bash
mkdir -p {{SECRETS_DIR}}
chmod 700 {{SECRETS_DIR}}
pbpaste > {{SECRETS_DIR}}/groq_api_key
chmod 600 {{SECRETS_DIR}}/groq_api_key
```

若 key 曾貼到對話、log、截圖或 repo，先到 Groq Console revoke，再重新建立新 key。

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/video-tool-evaluation/SKILL.md" && echo "video-tool-evaluation SKILL.md ok"
python3 "{{SYNC_ROOT}}/skills/video-tool-evaluation/scripts/validate_tool_evaluation.py" --self-test
python-tools-python --version
ffmpeg -version
ffprobe -version
auto-editor --version
magick -version
python-tools-python -c "import groq, elevenlabs, opencc; print('provider adapters ok')"
ffmpeg -hide_banner -filters | grep -E 'subtitles|ass|drawtext'
bash "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/install_whisperx.sh" --check
whisper-cli --help
sensevoice-cli --help
macwhisper-cli --help
python3 -c "import os, pathlib; p=pathlib.Path('{{SECRETS_DIR}}/groq_api_key').expanduser(); print('Groq key:', 'ok' if os.getenv('GROQ_API_KEY') or p.exists() else 'missing')"
test -f "{{SYNC_ROOT}}/skills/video-processing-automation/SKILL.md" && echo "video-processing-automation SKILL.md ok"
test -d "{{SYNC_ROOT}}/skills/video-processing-automation/references" && echo "references ok"
test -d "{{SYNC_ROOT}}/skills/video-processing-automation/scripts" && echo "scripts ok"
```

## 使用方式

- 「使用 video-processing-automation 處理這支影片」
- 「幫我把 raw 裡的新影片做成 YouTube 上架包」
- 「幫我自動剪口播、轉字幕、寫 metadata」
- 「從這支長片剪 3 個 short 候選」
- 「把精華片段列成剪輯清單，出一頁讓我逐段勾要不要」（清單是 JSON，可驗證、可依目標長度自動排段；回饋頁是離線 HTML）
- 「幫我產 YouTube 標題、封面 prompt、SEO 標籤」
- 「保留原比例，用 Groq-first 共用路由產字幕／逐字稿」
- 「用 FFmpeg Full 硬燒字幕並做背景音樂 ducking」

## 踩坑

- 先剪片再轉字幕；不要先對 raw 影片轉字幕，否則時間碼會錯位。
- Groq 會上傳音訊到第三方服務；敏感素材要先確認使用者同意或改本地路線。
- Groq API key 只顯示一次；建立後讓使用者自行複製保存，或只按 Copy 不讀取內容。
- 若 Groq API key 曾外洩到對話或文件，必須 revoke 後重建。
- 正式 STT 依序 Groq → WhisperX → faster-whisper → MacWhisper（2026-12-15 起）：
  Groq 缺少或無效 key、API／網路／額度／模型／上傳失敗時改 WhisperX；素材要求
  local-only 時加 `--local-only`，從 WhisperX 開始；WhisperX 沒裝或失敗才改
  faster-whisper。兩位以上說話者加 `--speakers on`，不經過 Groq，WhisperX 一次完成
  轉錄與說話者分辨。明確要求快速預覽時用 whisper.cpp；MacWhisper 列為 Whisper 最後選項。
- WhisperX 載入模型時會先上 Hugging Face 查版本，斷網時即使模型已下載也會失敗；
  `transcribe_whisperx.py` 連不到時自動設 `HF_HUB_OFFLINE=1` 改用本機快取。
- WhisperX 中文逐字對齊會把「，」「。」對到句後的停頓上，吃掉字幕的靜音留白；
  腳本把標點改成緊貼前一個字、不佔時間，句尾標點也跟著前一位說話者。
- WhisperX 轉錄在 Apple 晶片預設走 CTranslate2 的 MPS 後端（float16，實驗性）：
  33 分鐘真人影片實測約 21 倍速、字錯率和 CPU int8 相同；出錯會自動改 CPU 重跑。
- SenseVoice 用於中文／粵語校對、情緒與聲音事件，其 pinned native
  runtime 目前只交付 TXT，不在 Whisper 優先序內，也不冒充可輸出時間碼
  的 SRT route。
- 官方 Python `openai-whisper` 與 faster-whisper 功能重複，且會加入
  PyTorch 與另一份大型模型，已從本工作流移除。
- MacWhisper 的 `mw` CLI 已實測可用；每次安裝或升級後，以及不同授權，都需先驗證 `macwhisper-cli --help`，其 SRT 仍要做繁中與時間碼驗證。
- Homebrew `ffmpeg-full` 是 keg-only；必須經 Item 34 共用 wrapper，
  不能只看 `/opt/homebrew/bin/ffmpeg`。
- `resegment.py` 需要 word-level JSON；本地 Whisper segment-only SRT 不適合重切。
- 清理 SRT 時只能改文字，不能改段號、時間碼或段落數。
- `apply_vocab.py` 必須等 `resegment.py` 產出 raw SRT 後再跑；不要把兩步平行化。
- 專有名詞誤辨不要只靠手動記憶，應寫入專案 `200_Reference/vocabulary.md`，格式為 `錯誤辨識=>正確詞彙`。
- 若原始 `.mov` 不在 repo，但已有保留的 normalized CFR source，例如 `100_Todo/drafts/<name>/input_cfr.mp4`，可用它重跑並在駕駛艙註明來源。
- 最終交付前用 `ffprobe` 檢查 MP4 影音 stream、解析度、duration 與 codec。
- 影片素材與輸出成品通常不進 git。

## 最終檢查清單

- [ ] `video-tool-evaluation` 已安裝，且 55-route validator self-test 通過。
- [ ] 多步驟處理在 smart cut 或雲端上傳前已有通過驗證的 `TOOL_EVALUATION.md`。
- [ ] `{{SYNC_ROOT}}/skills/video-processing-automation/SKILL.md` 存在。
- [ ] references / scripts 依本文內嵌 package 完整安裝。
- [ ] 若使用 Groq STT，`python-tools-python -c "import groq"` 可執行，且 `GROQ_API_KEY` 或 `{{SECRETS_DIR}}/groq_api_key` 存在。
- [ ] `install_whisperx.sh --check` 回報 0 problem(s)；要分辨說話者時，Hugging Face token
  檔存在，且 `--speakers on` 實際產出帶「說話者 A：」的 SRT 與 `.speakers.json`。
- [ ] 若使用本機 STT，選定 route 已實際產出 SRT／TXT；繁中 SRT 已
  經 OpenCC adapter 或後續字幕清理。
- [ ] FFmpeg Full 已列出 `subtitles`、`ass`、`drawtext`，且字幕硬燒後
  解析度與來源一致。
- [ ] 若專案有專有名詞，`200_Reference/vocabulary.md` 已建立並已用 `apply_vocab.py --vocab` 套用。
- [ ] 最終 MP4 已用 `ffprobe` 驗證影音 stream；字幕已用 `validate_srt.py` 驗證。
- [ ] 沒有把 API key、OAuth token、影片素材、個人照片或成品影片寫進 repo。
- [ ] Codex、Claude、AntiGravity 重載後，都可用 `video-processing-automation` 或影片自動化相關語句觸發。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`video-tool-evaluation`、`video-processing-automation`。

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
  version: "0.4.1"
  last-updated: "2026-12-19"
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

Four catalog rows are optional (`OPTIONAL_ROUTE_IDS` in the validator):
`paid-seedance-kie`, `paid-magi2-kie` and `paid-google-flow`, marked 需付費、需帳號
or 需訂閱、需帳號, and `stt-whisperx` (added 2026-12-15 as the second formal STT
route). A missing row
counts as `excluded`, so evaluations written before they existed stay valid;
a present row is validated like any other. Write the ID exactly (lower case, no
backticks, five cells): a row that only looks like one of them is rejected, not
read as missing. `media-asset-kit`'s
`kie_video.py submit --yes` runs only when the project's evaluation has the
row written as `selected` (missing or `excluded` stops with exit 6 and prints
the row to add); `google-flow-video`'s `flow_stage.py gate` checks
`paid-google-flow` before the first Flow video that spends credits and lets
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
| `voice-breeze-blue` | Breeze Blue public voice (female 海島晨語, male 海島長街) in the narration route through `voice-reply --use narration`; assess key, hand-claimed daily credits, cloud text upload, and same-gender voice clashes in multi-character work. |
| `voice-elevenlabs-anna` | ElevenLabs in the narration route (the id keeps its old name so existing evaluations stay valid): `voice-reply` stops with exit 3 and the user picks the website (library voice), the API Default voice or skip; assess plan, quota/credits, cloud text upload, and batch size. |
| `voice-edge-hsiaochen` | Edge-TTS `zh-TW-HsiaoChenNeural`, female reply default and narration fallback. |
| `voice-edge-yunjhe` | Edge-TTS `zh-TW-YunJheNeural`, male reply default and narration fallback. |
| `voice-macos-say` | Local Apple voices (neural Shufen/Chenghan, then `say` Meijia for female) as the last fallback and for private content. |
| `voice-voxcpm2` | Authorized cloned voice via `voice-reply --breeze-profile` (clone order in `knowledge/聲音生成路由.md`; local VoxCPM2 is its last engine); Fish Audio / ElevenLabs clones only when named; confidential text adds `--engine say`, which skips the Breeze Blue cloud clone; direct VoxCPM2 use only for creating or recording a profile, or designing a `local-ai-short-film` character reference voice. Explicit request and consent only. |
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
| `audio-song-generation` | A sung song with lyrics when the user has none: with a paid Suno plan (a free plan cannot download, so it counts as no Suno), Kie.ai's Suno API via `media-asset-kit/scripts/kie_suno.py` when `key-check` says `KEY_OK` (quote credits, `--yes` only after consent), otherwise the agent drives the Suno web Custom mode in the user's signed-in browser (no other Suno relay services); without Suno, `media-asset-kit` `references/song-vocals.md` routes non-commercial work to YuE2 (CC BY-NC 4.0) and commercial or unsure use to ACE-Step 1.5 XL (MIT), both via the `local-ai-short-film` upstream copy on an NVIDIA machine with the upstream runtime (Colab-only machines can run YuE2 only inside a `rap-battle` film folder); an Apple Silicon Mac with 32 GB or more unified memory runs both locally through `media_kit.py song --engine yue2|acestep` (YuE2 through the community MLX port mlx-Yue with upstream's v14 settings; `install yue2` and `install acestep` only list the about 10 GB and 30-38 GB downloads until `--yes`), and non-commercial work on a machine that cannot run YuE2 switches to ACE-Step with the reason recorded; assess the commercial-use answer, the model licence, the ACE-Step download size, and that a person listened before choosing. Pure instrumental scores are not this route; MiniMax Music 3 is used only for those, the upstream way (on an Apple Silicon Mac `media_kit.py score`: 3 takes, least vocal residue wins; anything published must be disclosed as AI-generated, and commercial work also credits "MiniMax-Music3"). `code-animation-video` tries Music 3 first for a video with no audio and falls back to its own `synth_score.py` only when Music 3 cannot run; mark this row not-needed then and name the score source in the reason. |
| `audio-sfx-synth` | `code-animation-video/scripts/sfx_synth.py` (generators in `sfx_engine/`, MIT): offline, seeded UI and motion sounds — `whoosh`, `pop`, `click`, `blip`, `chime`, `riser`, `impact`, a `pad` bed — one at a time or from a JSON cue sheet mastered to -14 LUFS; covers cuts, pop-ins, sliding bars and stickers that the CC0 recordings do not. Place cues from the cut list and caption beats; keep effects clear of clause starts (`sfx_timing.py` rules: about 0.3 s lead, about 6 dB quieter under speech). |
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
`flow_stage.py gate` before the first video that spends Flow credits
(`selected` or `fallback` passes).

| route_id | Tool or decision to assess |
|---|---|
| `paid-seedance-kie` | 需付費、需帳號（Kie.ai）. Seedance 2.5 (`bytedance/seedance-2-5`) through `media-asset-kit/scripts/kie_video.py` for the complex-action shots local H3 renders badly (catching or throwing, prying, carrying while walking, fighting), as upstream's drama workflow allows after the user agrees: one take per shot, split into shorter shots (4 s or more) instead of resending, a dialogue shot needs the speaker's reference voice and the line is re-spoken (transcribe again), no locked last frame, one speaker per shot. Needs a Kie.ai account with credits and an API key in `{{CODEX_HOME}}/secrets/kie_api_key`; the first frame and reference voice are uploaded to Kie.ai. Optional row: left out it counts as `excluded`. To use it show `kie_video.py estimate` (seconds, credits, US$; check https://kie.ai/seedance-2-5 and https://kie.ai/pricing first), get a yes, then add this row as `selected` before `submit --yes` (missing, `excluded` or `fallback` stop with exit 6). `submit --dry-run` prints the requests with no key and no network. |
| `paid-magi2-kie` | 需付費、需帳號（Kie.ai）. MAGI-2 (1080p 25 fps only) as upstream's cloud fallback for shots H3 cannot fix: upstream measured weaker voice likeness and drifting faces while talking, clearer dance and fast chases, and poor two-person prop fights. No adapter: upstream ships no code, and on 2026-12-07 Kie.ai's MAGI-2 documentation pages returned 404 and kie.ai/pricing listed no price, so `kie_video.py submit --route magi2` stops. Optional row: left out it counts as `excluded`; record `unavailable` when it would help, and re-check the official docs and price before anyone writes an adapter. Output would need converting to 24 fps and a width that is a multiple of 16. |
| `paid-google-flow` | 需訂閱、需帳號（Google AI Pro 或 Ultra）. Google Flow (flow.google.com) driven by `google-flow-video` in a dedicated Chrome profile the user signs in to once (`flow_setup.py chrome`, fixed loopback port, the official chrome-devtools MCP with `--browserUrl`; `--autoConnect` to the everyday Chrome is only an option and macOS blocks it; Claude in Chrome is a last resort with the user's consent): character sheets, first and last frames and the cover as Flow images (Nano Banana Pro, 0 credits at the time of writing, count locked to x 1), then each shot as a Flow video (Omni 1.2 Flash Ingredients with `@character` + `@Voice` for on-screen speech and off-screen narration; Frames with start or start+end frames for composition and transitions, no voice possible there; Veo 3.1 Lite only for Frames), one shot at a time, 4 s and at most about 12 Chinese characters per line, assembled with ffmpeg by `assemble_flow.py` (16:9 or 9:16). Spends Flow credits per video and uploads prompts and reference images to Google; the user picks each character's voice by ear and approves the credits Flow shows before every video; reCAPTCHA or unusual-activity prompts stop the run for the user. Optional row: left out it counts as `excluded`; `flow_stage.py gate` needs it `selected` (or `fallback`). Not for local or Colab H3 films (`gen-local-ai-film`, `gen-colab-ai-film`). |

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

# ---- video-processing-automation ----
mkdir -p "{{SYNC_ROOT}}/skills/video-processing-automation"
# video-processing-automation/LICENSE
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/LICENSE")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/LICENSE" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_LICENSE_C693279643'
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
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_LICENSE_C693279643

# video-processing-automation/NOTICE.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/NOTICE.md")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/NOTICE.md" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_NOTICE_MD_53337BF7EA'
# 第三方來源說明

## 改寫來源

本技能有幾支腳本以下列兩個 repo 的程式為底再改寫，兩者都是 MIT License，
Copyright (c) 2026 mathruffian-dot；授權全文見同資料夾的 `LICENSE`。

- [mathruffian-dot/audio-to-srt](https://github.com/mathruffian-dot/audio-to-srt)：
  `scripts/transcribe_groq.py`、`scripts/resegment.py`、`scripts/apply_vocab.py`、
  `scripts/validate_srt.py`、`scripts/srt_to_txt.py`。
- [mathruffian-dot/claude-code-youtube-workflow](https://github.com/mathruffian-dot/claude-code-youtube-workflow)
  （與 `chatgpt-codex-youtube-workflow` 的腳本相同）：`scripts/smart_cut.py`、`scripts/clip_cut.py`、
  `scripts/make_vertical.py`，以及 `scripts/apply_vocab.py` 的跨段替換做法。

`semantic_subtitles.py`、`burn_subtitles_ffmpeg.py` 與 `references/` 的流程文字只參考上游的想法，
程式與文字都是本機自己寫的。另一個參考來源 `mathruffian-dot/2026-YouTube` 沒有授權檔，
只取工作流程與踩坑的想法，沒有搬它的程式或文字。

## 本機和上游的差別

- 聽寫：Groq 失敗或素材只能留在本機時改走 WhisperX、再來 faster-whisper（2026-12-15 起），
  多人講者直接用 WhisperX 分辨說話者；結束代碼分得出額度、伺服器、
  請求格式與網路問題；key 只讀環境變數與 `~/.codex/secrets/groq_api_key`。
- 剪輯：可變幀率用分數精確比對、先寫本機暫存再複製、黑畫面閘門、試剪樣本、沒有音軌就停、
  剪掉超過一半時提醒查證；轉直式的模糊背景可以取自沒燒字幕的那支。
- 字幕：靜音留白只往後挪下一段的開始、每段的結束時間不往前縮；詞彙替換防重複、分大小寫，英文規則
  改到更長英文字時列出來；驗證可對照成片長度。
- 不做：頻道專屬詞表、人物照與封面風格、預設直式裁切、短片的燒字幕橫式版與結尾字卡。
- `tests/` 與 `edit_plan.py`、`plan_review.py`、`subtitle_layout.py`、`probe_media.py`、
  `font_widths.py`、`font_check.py` 等是本機新增。
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_NOTICE_MD_53337BF7EA

# video-processing-automation/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/SKILL.md" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SKILL_MD_0E95F5A366'
---
name: video-processing-automation
description: "已有影片檔要處理成可上架影片包時使用：剪接、去靜音、字幕、BGM、封面、精華短片、打包。"
metadata:
  short-description: YouTube/video processing automation workflow
  version: "1.2.6"
  last-updated: "2026-12-19"
---

# Video Processing Automation

Use this skill to turn raw talking-head or tutorial video into a packaged video
deliverable with edited video, subtitles, transcript, cover image, metadata, SEO
tags, optional background-music mixing, and optional short highlight versions.
Preserve the source aspect ratio and framing unless the user explicitly asks
for another format. 預設不做 9:16 直式版，是因為多數上架包只需要原比例，
不是因為一定要裁切：使用者明確要直式版時，用 `scripts/make_vertical.py`
做模糊背景填充，原畫面完整保留、不裁掉任何內容。

使用者交來自己錄的口播、對談或故事素材，要做成有固定風格的直式短片
（Reels、Shorts、手機短片，會用到裁切推近、強調字、子母畫面）時，不在這裡做：
改走 `video-creation-automation` 的 Type 04 真人出鏡版，成片的樣子照它的
`references/short-video-styles.md` 裡選定的風格；那條路線只借本技能的 `smart_cut.py` 與
`transcribe_preferred.py`。長片上架包裡順手切的精華短片照第 12 步。
同樣的素材要做成有指定風格的橫式講者片（角落口播鏡頭、章節卡、指名某套風格）時，
改走同一個技能的 Type 05（`references/long-video-styles.md`）；只要剪掉停頓、上字幕、
做上架包的長片，仍在這裡做。

One shared package serves Codex, Claude, and AntiGravity. Project identity,
vocabulary, and assets remain project inputs rather than global defaults.

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。

## Output Contract

In a standard four-box project that has `100_Todo/`, use the project structure
as the source of truth:

- Process files and temporary subtitles go in `100_Todo/drafts/<video-id>/`.
- Final packages go directly in `100_Todo/projects/<video-id>/`.
- Do not create project-root `working/` or `output/` folders when those
  `100_Todo/` routes exist.

For a long-form video, produce or prepare these files under the routed draft and
project folders:

- `100_Todo/drafts/<video-id>/TOOL_EVALUATION.md`
- `100_Todo/drafts/<video-id>/<video-id>.cut.mp4`
- `100_Todo/drafts/<video-id>/<video-id>.srt`
- `100_Todo/drafts/<video-id>/<video-id>.txt`
- `100_Todo/drafts/<video-id>/titles.md`
- `100_Todo/projects/<video-id>/`
  - `<chosen-title>.mp4`
  - `<chosen-title>.srt`
  - `<chosen-title>.txt`
  - `cover.png` or `cover-prompt.md`
  - `metadata.md`

For a short highlight version, produce:

- `100_Todo/drafts/<video-id>/shorts-candidates.md`
- `100_Todo/drafts/<video-id>/short-tmp/short.mp4`
- `100_Todo/drafts/<video-id>/short-tmp/short.srt`
- `100_Todo/drafts/<video-id>/short-tmp/short.txt`
- `100_Todo/projects/<video-id>/short/`
  - `<short-title>.mp4`
  - `<short-title>.srt`
  - `<short-title>.txt`
  - `cover.png` or `cover-prompt.md`
  - `metadata.md`

When user choice is needed, pause at title selection and short-candidate
selection instead of guessing silently.

### 非互動執行（被其他 Agent 呼叫時）

由 `codex exec`、`claude -p` 或 `agy -p` 叫起來時，沒有人能即時回答；分不清是不是
這種情況時也照這裡做（寫檔後停，比自己往下選安全）。遇到要使用者選的步驟（標題、
精華短片候選、專有名詞確認、試剪參數）：

- 把候選寫進對應檔案就停：標題寫 `titles.md`，短片候選寫
  `shorts-candidates.md`，專有名詞寫 `term-review.md`，試剪結果寫明
  `<video-id>.cut.trial.mp4` 的位置；
- 結束訊息寫清楚「請在哪個檔案的哪一欄填入選擇，填完再叫我接續」，
  不自己替使用者挑；
- 轉錄路由因沙盒擋網路而改走本機時，照實回報 `fallback=` 那行的原因
  （例如 `groq-network-blocked-by-agent-sandbox`），不要只寫「Groq 失敗」；
- 接續時先檢查使用者填的選擇：欄位空白或不在候選裡，就再停一次，不自己補；
  `term-review.md` 用 `review_subtitle_terms.py --check` 判讀，勾了「全部無誤
  （no_changes）」就算確認完成，可以直接往下；
- 使用者明確授權「你自己選」時才代選，並把選擇寫回 `titles.md` 等檔案、標明
  「Agent 自選，未經人工確認」，結束訊息也照寫；
- 選錯之後的收拾：標題選錯就整個交付資料夾依新標題重建（檔名都含標題），
  專有名詞錯用 `段號:原文=>新文` 修，再重跑 `validate_srt.py`。

使用者中途改需求時，停在目前這一步，照新的指示接續；不要為了趕進度越過標題、
精華短片候選、專有名詞這三道確認關卡。

For projects without `100_Todo/`, choose the closest existing project-local
draft and final folders and document the route before writing files.

## Workflow

0. Evaluate the complete shared video tool catalog:
   - invoke `video-tool-evaluation` and read its
     `references/tool-catalog.md`;
   - create `100_Todo/drafts/<video-id>/TOOL_EVALUATION.md` when the project
     has `100_Todo/`, otherwise place it in the routed project-local draft
     folder;
   - assess every shared route, including tools that are not needed for this
     processing job, with a project-specific reason and real fallback;
   - run
     `video-tool-evaluation/scripts/validate_tool_evaluation.py` and fix every
     missing or placeholder row;
   - perform read-only readiness checks only at this stage. Do not smart-cut,
     upload media, download a model/asset, spend credits, or generate output
     before the evaluation is valid;
   - if the user asked only for a processing plan, stop after delivering the
     validated evaluation and workflow plan.
1. Check environment and Groq readiness:
   - read `references/setup.md`;
   - verify `ffmpeg`, `ffprobe`, `auto-editor --version`, and that a Groq key
     is available without printing it:
     `python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_groq.py" --check-key`
     （只讀格式、不連網、key 遮成前 4 碼；空值、多行沒有 `GROQ_API_KEY=` 那行、含空白換行都以
     結束代碼 5 停下。腳本只用 urllib 呼叫 API，不需要 `groq` 套件）；
   - if the Groq key is missing or invalid, do not block the current job:
     the router falls back to WhisperX (then faster-whisper); offer Groq key
     setup separately. `bash "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/install_whisperx.sh" --check`
     reports whether the shared WhisperX runtime (`whisperx-python`) is ready.
2. Inspect input:
   - locate `raw/<video-id>/` or the user-provided video path，**先確認這次只有
     一支輸入影片**：資料夾裡有好幾支、或使用者給了多個檔案時，停下來問要處理
     哪一支（或要不要先合併），不自己挑；
   - create `100_Todo/drafts/<video-id>/` when `100_Todo/` exists;
   - 用 `python3 scripts/probe_media.py "<input>"` 量原片，向使用者回報原長
     （`HH:MM:SS`）、解析度、幀率、有沒有音軌。解析度照它印的「畫面」那行報：
     手機直拍的檔案存成橫的再記旋轉，只看 ffprobe 的 width／height 會把直片報成橫片；
   - 沒有音軌（「音軌：沒有」）就不進第 3 步：去靜音靠聲音判斷，
     `smart_cut.py` 也會以結束代碼 4 停下。說明原因，問使用者要改手動剪接，
     還是換一支有聲音的檔；
   - honor an existing user/project Groq upload decision; if none exists,
     confirm once before the first cloud upload. The router itself does not
     ask: with no flag it uploads to Groq whenever audio-to-md's standing
     consent file (`~/.codex/audio-to-md/cloud-upload-approved`) exists or
     `STT_ALLOW_CLOUD=1` is set, so pass `--local-only` for anything that must
     stay on this machine;
3. Smart cut:
   - 使用者說影片已經自己剪好、不要去靜音時跳過這一步：先確認這支就是定稿、之後不會再剪，
     複製成 `<video-id>.cut.mp4` 照常往下（字幕時間軸必須對成片；之後又剪就要重新轉錄）；
   - read `references/smart-cut.md`;
   - run `scripts/smart_cut.py` on the raw video;
   - the script checks frame timestamps and stream order, normalizing only
     when required; an unreadable probe or failed conversion stops before editing;
     `avg_frame_rate` 與 `r_frame_rate` 用 `Fraction` 精確比對，差一點點也算可變
     幀率（螢幕錄影常見，轉一次固定幀率會比較慢，這是刻意的）。加 `--force-cfr`
     （或給 `--cfr-fps`）就一律先轉；
   - 來源沒有音軌時腳本以結束代碼 4 停下，不硬跑；暫存預設在系統暫存區，
     `--temp-dir` 只在系統碟空間不夠時指到另一顆本機磁碟，不可指到雲端同步
     資料夾（腳本會拒絕）；
   - default threshold is `0.04`; raise toward `0.06` for noisy footage;
   - 先加 `--trial` 剪一段 45 秒樣本（預設取全片約三分之一處），請使用者試聽
     確認 `--threshold`／`--margin` 後才剪全片；使用者明說「直接跑完」才略過；
   - 腳本先寫本機暫存檔、驗證時長與串流後才複製到 `--out`，並用
     `blackdetect` 掃黑畫面：有黑段就拒絕交付（結束代碼 3），先加
     `--force-cfr` 重跑；轉了固定幀率仍有黑段，再查原片，確認原片本來就有黑
     畫面時才加 `--allow-black`；
   - 時長一律印成 `HH:MM:SS`；剪掉超過一半時腳本會印 `[CHECK]`，照它說的試聽三處、
     轉錄後比對每分鐘字數，確認不是剪過頭才往下。
4. Subtitle and transcript:
   - extract 16 kHz mono audio from the cut video with `ffmpeg`;
   - read `references/audio-subtitle.md`;
   - read `references/stt-route-guide.md` when choosing or explaining a local
     speech-to-text route;
   - use Groq `whisper-large-v3-turbo` for formal transcription whenever the
     user/project has accepted cloud upload and the key is usable;
   - if the key is missing/invalid, the API/network/quota/model/upload fails, or
     the media requires local-only handling (`--local-only`), the router goes to
     WhisperX (`transcribe_whisperx.py` through `whisperx-python`; Apple silicon
     MPS, word alignment), then faster-whisper (`transcribe_local.py`), for the
     final SRT;
   - two or more speakers (interview, podcast, meeting): `--speakers on` skips
     Groq and lets WhisperX transcribe and label speakers in one run (SRT lines
     start with「說話者 A：」, turns in `<out>.speakers.json`; needs the Hugging
     Face token); `--speakers auto` probes first and is deny-by-default: only
     one main speaker follows the usual order (and may upload to Groq); a
     probe that could not run (no WhisperX, no Hugging Face token; since
     2026-12-19), a failed diarization, no speaker heard, a crash or a signal
     stops with nothing uploaded. The default stays `--speakers off`.
     A main speaker talks for at least max(1 s, min(3% of all speech,
     30 s)), the same rule as audio-to-md; `--dry-run` prints
     `speakers_auto_plan=`.
     Burned-in subtitles usually want `--speakers off`;
   - when the user explicitly asks for a fast preview, use whisper.cpp
     (`transcribe_whisper_cli.py`) instead of the formal route;
   - use SenseVoice (`transcribe_sensevoice.py`) only as a Chinese/Cantonese
     cross-check or for emotion/audio-event tags;
   - keep MacWhisper (`transcribe_macwhisper.py`) as the last Whisper option or
     GUI/manual comparison after Groq, WhisperX and faster-whisper (the router's
     own order; whisper.cpp is only the fast preview above, not a step in it);
   - do not download a local model without confirming the roughly 1.5 GB first
     download (WhisperX also fetches a 1.2 GB Chinese alignment model once);
   - 有較多人名、產品名時，把名詞清單寫成短文字檔，給路由器
     `--prompt-file`；長檔案壓縮後仍超過 Groq 上限會改走本機 WhisperX
     （再不行 faster-whisper）；
   - report the actual engine used and every fallback reason（`fallback=` 那幾行照抄；
     429 是額度用完或太頻繁、5xx 是 Groq 伺服器端錯誤，兩者原因字串不同；
     WhisperX 失敗另有 `whisperx-…` 原因）。
5. Clean transcript:
   - both formal engines retain word JSON and use `scripts/resegment.py`;
     路由器預設把轉錄的那支輸入檔當 `--audio` 傳給它做靜音留白（Arry
     2026-11-28 決定照上游每次都帶；另一支檔要用 `--audio` 指定，必須是同一條
     時間軸；診斷時才加 `--no-silence-align`）：一段講完後的真實停頓裡不先跳出
     下一段，等聲音回來才出現；每段的結束時間不往前縮，句中換氣不理，沒有逐字時間時不做；
   - when punctuation-poor speech still splits words or phrases badly, use
     `scripts/semantic_subtitles.py` before establishing the raw SRT; it requires
     exact text concatenation and rejects cuts inside a timestamped word;
   - apply project vocabulary mechanically first, using
     `200_Reference/vocabulary.md` when the project has one; replacements may
     span adjacent subtitle blocks while preserving block count, numbering,
     and timecodes; then edit only subtitle text. 內建替換清單是空的，範例在
     `references/vocabulary.example.md`；跑完會列出被切在兩段之間的英文詞，以及英文
     規則改到更長英文字的地方（例如 `Cloud=>Claude` 改到 Cloudflare），逐條看過；
   - **字幕檔名流向固定**（都在 `_subtitles/`，每一步寫新檔、不覆寫上一步，
     清字結果才不會被蓋掉）：`<video-id>.raw.srt` →詞彙表→
     `<video-id>.vocab.srt` →清字→ `<video-id>.cleaned.srt` →專有名詞確認後
     `apply_vocab.py --replace` 讀 cleaned 寫→ `<video-id>.clean.srt`；驗證一律
     `validate_srt.py --raw <video-id>.vocab.srt --clean <video-id>.clean.srt --video <video-id>.cut.mp4`（成片前面接了片頭時先用 `shift_srt.py` 整段往後移、再加 `--intro <片頭秒數>` 驗，見 `references/audio-subtitle.md` 第 6 步），
     段數與時間碼以 vocab 為基準；
   - 依 `references/audio-subtitle.md`〈清字規則〉整理文字，寫成
     `<video-id>.cleaned.srt`：不動段數、段號與時間碼，補全形標點，刪口頭禪，
     清完變空的段保留原文不刪；突兀的中文名詞先想是不是英文詞被聽成同音字；
   - **專有名詞確認是必要關卡**：逐段列出人名、產品名、數字與組織名（不只是
     詞彙表已有的詞），對 `cleaned.srt` 寫成 `term-review.md` 交給使用者，
     等使用者改完才能燒字幕或交付；`review_subtitle_terms.py --auto` 只能幫忙
     抓英文、數字、和前面幾段一字不差的重複段（A、B、A、B 交錯也抓），以及從上一段結束起
     好幾秒只有一兩個字的稀疏段；
   - 確認表頂端有一格「全部無誤（no_changes）」：使用者每一列都不用改時，
     請他把 `[ ]` 改成 `[x]` 就好，不必逐列填；有要改的就不勾，只填那幾列的
     「確認後文字」。接續前跑 `review_subtitle_terms.py --check term-review.md`：
     `review_decision=no_changes` 就把 `cleaned.srt` 複製成 `clean.srt` 繼續；
     `has_changes` 照填的列用 `apply_vocab.py --replace` 產生 `clean.srt`；
     `unfilled`、`conflict`（勾了又填修正）、`not-run` 會以結束代碼 3 結束，
     停下來問。非互動執行時看到這格勾了（`no_changes`）就直接繼續；
   - when the narration was voiced by TTS with pronunciation swaps (recorded in
     `{{SYNC_ROOT}}/knowledge/讀音換字表.md`), fix the transcript as `voice-reply`
     〈Misread Words〉 step 5 says;
   - use `scripts/review_subtitle_terms.py` for a project-vocabulary review
     table when terms are ambiguous; an empty term list means not reviewed;
     apply confirmed segment-specific corrections with `apply_vocab.py --replace`
     (input `cleaned.srt`, output `clean.srt`);
   - 直播素材要刪抖內、喊名這類段落時，照 `references/audio-subtitle.md`
     〈直播素材〉的順序：先驗證通過、再刪段重新編號、再以刪段後的檔當基準重驗；
   - validate with `scripts/validate_srt.py`：基準是 vocab 那份，比對要交付的 clean 那份，
     `--video` 給剪好的成片（擋得下字幕比片子長的情況，最常見是對剪接前的原片轉錄；長度差不多
     的錯位它看不出來，仍要抽查畫面對字幕）；
   - convert clean SRT to TXT with `scripts/srt_to_txt.py`（印 `[CHECK]` 段落過長時回去補標點）.
6. Title selection:
   - generate 10 long-form title candidates in Traditional Chinese unless the
     user requests another language;
   - write them to `100_Todo/drafts/<video-id>/titles.md` when `100_Todo/`
     exists;
   - stop and ask the user to pick one（非互動執行時寫完檔就停，說明要在
     `titles.md` 標記哪一個）。
7. Package final output:
   - sanitize the chosen title for file and folder names: 把
     `/ \ : * ? " < > |` 換成對應全形字（`／＼：＊？＂＜＞｜`）或刪除，
     去掉開頭與結尾的空白，以及結尾的半形句點 `.`；
   - copy/rename the cut video, clean SRT, and TXT into
     `100_Todo/projects/<video-id>/` when `100_Todo/` exists.
8. 交付自檢（逐項實際確認，不憑印象打勾；有一項不過就照實回報，不說「做完了」）：
   影片、SRT、TXT 進交付資料夾後先勾長片清單第 2 到 4 項；封面與 metadata（第 9、10
   步）做完再勾其餘項目與 metadata 清單；做了精華短片（第 12 步）就再跑短片清單。
   全部勾完才回報交付，回報時附上實際量到的數字。
   回報時給成片（有做精華短片就連短片）的完整絕對路徑，並替使用者打開它（各系統的寫法見
   `video-creation-automation/references/type-defaults.md`〈Type 04〉〈每一版交片時〉）；非互動執行、沒有桌面或指令失敗時只給路徑並說明沒有打開。
   - 長片（`100_Todo/projects/<video-id>/`）：
     - [ ] 影片、SRT、TXT、`cover.png`（或 `cover-prompt.md`）、`metadata.md` 都在，每個都打開過；
     - [ ] 影片、SRT、TXT 的主檔名就是使用者選的標題（已照第 7 步換掉不能用的字元）；
     - [ ] 用 ffprobe 量的影片時長和第 3 步回報的新長一致；開頭、中段、結尾各抽一個時間點看過，有畫面也有聲音；
     - [ ] 交付的 SRT 就是最後一次 `validate_srt.py --video <成片>` 通過的那份 `clean.srt`，`term-review.md` 已經由使用者確認（填了修正或勾了全部無誤）；
     - [ ] 封面實際打開看過：寬高量過、字逐字校過；有人物時和基準照一致，沒有照片就寫明是虛構人物；
     - [ ] 資料夾裡只剩定稿的 `cover.png`，沒有落選或暫存圖；
     - [ ] 回報寫了實際轉錄引擎，以及 Groq 改走本機時的原因。
   - 短片（`100_Todo/projects/<video-id>/short/`）：
     - [ ] 短片、SRT、TXT、封面（或封面提示）、`metadata.md` 都在，每個都打開過；
     - [ ] 總長不超過 120 秒（以 60 秒為目標），開場鉤子在 5 秒內講完；
     - [ ] 每個切點都落在字幕段落邊界，第二段之後的開頭沒有上一句的殘字；
     - [ ] 有做 9:16 版就抽一張有字幕的畫面看過：1080×1920、畫面沒被裁、字幕沒有方框字、
           模糊背景裡沒有放大的字幕殘影，燒字幕前 `subtitle_layout.py vertical-check` 通過
           （字幕在平台安全區內）；
     - [ ] 短片標題 40 字以內；
     - [ ] 不交 16:9 燒字幕版、不加結尾字卡（Arry 2026-11-28 決定）；要 9:16 時先燒的字幕版只是中間檔，留在 `short-tmp/`。
   - metadata（長片與短片各一份）：
     - [ ] 標題候選長片 10 個、短片 3 個，混了不同類型，使用者已經選定；
     - [ ] 說明照「前兩行 Hook、3 個重點、CTA」三段，長片 300 字內、短片 150 字內；主要關鍵字在長片前 100 字、短片前 50 字內；
     - [ ] 社群貼文沒有 emoji、內文沒有連結、每段不超過 3 行、長片每則 150–200 字，結尾有一個互動問題；
     - [ ] SEO 標籤四組都有，最後一行是半形逗號的一次貼上版；短片含 `#Shorts`，一次貼上版結尾是 `Shorts,短影片`；
     - [ ] 長片的章節時間碼和字幕對得上；短片不放章節；
     - [ ] 每一句宣稱都能在 SRT／TXT 找到出處；影片裡說「放在說明欄」的連結都放了，或列為待補。
9. Cover:
   - read `references/cover-style.md`;
   - use `image-generator` with the active Agent adapter or the user-provided image workflow;
   - if image generation cannot use a reference image, state the limitation and
     provide a strong `cover-prompt.md`.
10. Metadata:
   - read `references/metadata-template.md`;
   - create YouTube description, chapters, social posts, SEO keywords, copyable
     tag field, and upload checklist.
11. Optional enhancement:
   - read `references/optional-tools.md`;
   - use `scripts/mix_audio.py` for BGM ducking without changing framing;
   - use `scripts/burn_subtitles_ffmpeg.py` for the preferred FFmpeg Full/libass
     subtitle route; keep the OpenCV/Pillow burner as a fallback. 字型經
     fontconfig 依名稱找（PingFang TC、Noto Sans TC…），燒完抽一張
     `<srt 主檔名>.burn-check.png` 檢查有沒有方框字；有缺字就不交付燒錄版，
     改交外掛 SRT（ffmpeg 缺字時仍回傳成功，不能只看結束代碼）；
   - 兩支燒錄腳本燒之前會檢查字幕有沒有超出畫面，有就以結束代碼 5 停下並列出
     段號：先把那幾段拆短再燒，不加 `--allow-overflow` 硬燒（兩支都有這個旗標；
     OpenCV 路線只看文字本身、不算底色卡片的留白，原因見
     `references/audio-subtitle.md`〈Subtitle Burning〉）；
   - libass 路線的字寬依字型而定：檢查前會先在本機把這次要燒的字型實際量一次
     （`scripts/font_widths.py`），量不到才用保守值並印警告。換字型時
     `subtitle_layout.py` 也要給同一個 `--font-name`，量過哪些字型見
     `references/audio-subtitle.md`〈字寬依字型實量〉；
   - prepare local title cards, gender-gated narration through `voice-reply`,
     or Pexels stock media when requested;
   - the narration runs `voice-reply --use narration --voice-gender female|male`
     (engine order: `knowledge/聲音生成路由.md`).
12. Optional short highlight:
   - read `references/short-video.md`;
   - produce 3 highlight candidates and pause for selection;
   - 選定後把要留的片段寫成 `short-tmp/edit-plan.json`（欄位與指令見
     `references/edit-plan.md`）：`edit_plan.py check` 通過才往下（超過 `limit_seconds`
     算不合格）；總長超過目標就跑 `edit_plan.py fit`；片段多或使用者要看畫面決定時，用
     `plan_review.py page` 出離線回饋頁（先在清單寫 `overall_advice`，2–3 句整體建議；給了 `--video` 卻抽不到任何畫面會以代碼 2 停下、
     不出頁），`edit-feedback.json` 從瀏覽器的下載資料夾搬回 `short-tmp/` 後
     `plan_review.py apply`，留言由 Agent 讀完處理；
   - run `scripts/clip_cut.py --plan <清單>`（使用者直接給時間碼時才用 `--segments`；
     時間不是數字、負數、`nan`、`inf` 或結束早於開始，會在呼叫 ffmpeg 前以代碼 2 停下）;
   - keep the source aspect ratio unless the user explicitly requests another
     output format；明確要 9:16 時，順序是 `subtitle_layout.py vertical-check`
     通過 → 燒字幕 → `scripts/make_vertical.py <燒好的> --background <燒字幕前的>`
     （模糊背景填充，內容不裁切；背景取自沒燒字幕的那支，才不會有字幕殘影）。

## Safety And Portability

- Do not commit or print API keys, OAuth tokens, model credentials, or auth
  files.
- If a Groq API key appears in chat, screenshots, logs, or a repo file, tell the
  user to revoke it in Groq Console and create a new key before continuing.
- When creating a Groq key through the browser, leave the one-time key display
  open for the user or copy it to the user's clipboard without reading it back.
  Store it only in a local secret location such as `~/.codex/secrets/groq_api_key` with mode
  `600`, or use a shell session variable for the current run.
- Do not upload audio/video to cloud STT services unless the user has accepted
  that route or the user/project already documents Groq-first. If no decision
  exists, confirm once before the first upload. `transcribe_preferred.py` treats
  the standing consent file `~/.codex/audio-to-md/cloud-upload-approved` and
  `STT_ALLOW_CLOUD=1` as that decision and uploads without asking; use
  `--local-only` when the media must not leave the machine.
- Narration goes through `voice-reply --use narration`; engine order lives only
  in `knowledge/聲音生成路由.md`. Reaching ElevenLabs stops and asks the user
  first (exit 3); reconfirm before an unexpectedly large paid batch. Pexels API
  is free but still requires a key and source tracking.
- Do not crop or reframe source footage by default. 使用者要 9:16 時用
  `make_vertical.py`，前景完整保留，只有模糊背景層被放大。
- 發布、上傳到任何平台（YouTube、社群）每次都要使用者確認，不因前一次
  同意就自動上傳。
- Do not skip or shorten the shared full-catalog evaluation before a multi-step
  processing run. `not-needed` is valid only with a project-specific reason.
- Keep raw videos and final rendered media out of git unless the user explicitly
  requests otherwise. 人物參考照、含逐字稿的草稿（`_subtitles/`、`*.groq.json`）
  也預設不進 git。
- Keep this global skill portable: all reusable instructions live in this skill
  package; project-specific channel names, persona photos, brand palettes,
  vocabulary, and output folders belong in the project.
- Use `image-generator` and its native Agent adapter for covers by default. Do
  not enable a paid or key-based route without user approval.
- 封面要放人物參考照時，照片會上傳到雲端生圖服務：第一次生封面前先告訴使用者
  這件事，同意了才送；不同意就改用不含人物照的版本或 `cover-prompt.md`。
- Avoid copying source repo sample outputs, personal channel assets, or
  project-local handoff files into new projects.

## When To Read References

- Read `references/source-adaptation.md` before modifying this skill.
- Read `references/setup.md` for prerequisites and environment checks.
- Read `references/smart-cut.md` before silence removal.
- Read `references/audio-subtitle.md` before transcription or SRT cleanup.
- Read `references/optional-tools.md` before BGM mixing, local Whisper, title
  cards, cloud TTS, or stock-media acquisition.
- Read `references/short-video.md` before creating short highlight versions.
- Read `references/edit-plan.md` before writing an edit plan, fitting it to a
  target length, or producing the review page.
- Read `references/cover-style.md` before cover image prompting.
- Read `references/metadata-template.md` before writing metadata.
- Copy `references/vocabulary.example.md` into the project when it has no
  vocabulary file yet.

## Common Commands

```bash
# 先試剪 45 秒樣本，使用者確認參數後再拿掉 --trial 剪全片
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/smart_cut.py" \
  "raw/<video-id>/input.mp4" \
  --out "100_Todo/drafts/<video-id>/<video-id>.cut.mp4" --trial

python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/smart_cut.py" \
  "raw/<video-id>/input.mp4" \
  --out "100_Todo/drafts/<video-id>/<video-id>.cut.mp4"

ffmpeg -y -i "100_Todo/drafts/<video-id>/<video-id>.cut.mp4" \
  -vn -ac 1 -ar 16000 "100_Todo/drafts/<video-id>/<video-id>.wav"

python-tools-python \
  "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_preferred.py" \
  "100_Todo/drafts/<video-id>/<video-id>.wav" \
  --out "100_Todo/drafts/<video-id>/_subtitles/<video-id>.raw.srt" \
  --raw-json "100_Todo/drafts/<video-id>/_subtitles/<video-id>.groq.json" \
  --allow-cloud --language auto --traditional

python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/apply_vocab.py" \
  "100_Todo/drafts/<video-id>/_subtitles/<video-id>.raw.srt" \
  --out "100_Todo/drafts/<video-id>/_subtitles/<video-id>.vocab.srt" \
  --vocab "200_Reference/vocabulary.md"

# 清字結果寫成 <video-id>.cleaned.srt（不覆寫 vocab.srt），再列專有名詞確認表
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/review_subtitle_terms.py" \
  "100_Todo/drafts/<video-id>/_subtitles/<video-id>.cleaned.srt" --auto \
  --out "100_Todo/drafts/<video-id>/term-review.md"

# 使用者填完後判讀；no_changes 就把 cleaned.srt 複製成 clean.srt，has_changes 才跑下一行
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/review_subtitle_terms.py" \
  --check "100_Todo/drafts/<video-id>/term-review.md"

python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/apply_vocab.py" \
  "100_Todo/drafts/<video-id>/_subtitles/<video-id>.cleaned.srt" \
  --replace "12:原文=>確認後文字" \
  --out "100_Todo/drafts/<video-id>/_subtitles/<video-id>.clean.srt"

python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/validate_srt.py" \
  --raw "100_Todo/drafts/<video-id>/_subtitles/<video-id>.vocab.srt" \
  --clean "100_Todo/drafts/<video-id>/_subtitles/<video-id>.clean.srt" \
  --video "100_Todo/drafts/<video-id>/<video-id>.cut.mp4"

python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/mix_audio.py" \
  "100_Todo/drafts/<video-id>/<video-id>.cut.mp4" \
  "100_Todo/drafts/<video-id>/assets/background-music.mp3" \
  --out "100_Todo/drafts/<video-id>/<video-id>.mixed.mp4"
```

## Agent Execution Notes

- Shared steps: all three Agents run the same scripts, folder routes, title
  selection gates, shared tool catalog/validator, subtitle rules, metadata
  templates, and ffprobe checks.
- Codex adapter: use the available terminal and native image tool; Codex sandbox
  permission differences belong in the execution note, not a separate workflow.
- Claude adapter: run the same scripts through the available terminal and use
  the native image tool or approved shared cover route.
- AntiGravity adapter: run the same scripts through the available terminal and
  use the native image tool or approved shared cover route.
- Fallback: if a native image tool is absent, use the authorized shared
  CLI/API/browser route from `image-generator`; STT provider choice remains the
  same explicit privacy/cost decision in every Agent.
- Verification: require the same SRT validation, ffprobe media checks, package
  file list, and user-selected title/short candidate.

## Verification

- `TOOL_EVALUATION.md` contains every shared route ID and passes
  `video-tool-evaluation/scripts/validate_tool_evaluation.py` before smart cut
  or cloud upload.
- `ffmpeg -version` works.
- `ffprobe -version` works.
- `auto-editor --version` reports the maintained shared binary.
- A Groq key is available (`transcribe_groq.py --check-key`, as in step 1) when
  using Groq STT.
- `install_whisperx.sh --check` reports the shared WhisperX runtime ready
  (`whisperx-python` and its installed whisperx) for the second formal route.
- `audio-to-md-python -c "import faster_whisper"` works for faster-whisper.
- `whisper-cli` and its local model work for whisper.cpp SRT.
- `sensevoice-cli` and its two local GGUF models work for fast Chinese-focused
  transcripts.
- `macwhisper-cli --help` works when MacWhisper is installed with CLI access.
- FFmpeg reports `subtitles`, `ass`, and `drawtext` filters. Homebrew 一般的
  `ffmpeg` 沒有 `drawtext`／`subtitles`，要用 `ffmpeg-full`。
- `fc-list :lang=zh-tw family` 至少列出一個繁中字型（`:lang=zh` 會連簡中一起
  列），`scripts/font_check.py` 印出 `cjk_font=`。
- 剪輯結果通過 `blackdetect`（`smart_cut.py` 沒有回報黑段）。
- 第 8 步交付自檢的長片、短片（有做的話）與 metadata 清單逐項確認過，回報附上
  實際量到的時長與檔案清單。
- `GROQ_API_KEY` or `~/.codex/secrets/groq_api_key` exists before cloud STT.
- Run the cross-agent exclusion-word audit before packaging or syncing; the scan
  should have no hits.
- Run `python3 -m unittest discover -s tests -v` from this package after changing
  timestamp, vocabulary, routing, frame-rate, edit-plan, or subtitle-layout helpers. The suite uses no API or
  speech model; FFmpeg exercises synthetic media when installed.
- 回饋頁的瀏覽器測試（`tests/test_review_page_browser.py`）要用裝有 Playwright 的 Python 跑
  （`python-tools-python -m unittest discover -s tests`），同一組在 Chromium、WebKit、Firefox
  各跑一次；沒有 Playwright 或某個瀏覽器起不來時那一組顯示 skipped，回報時寫明實際跑了哪幾組。
  字寬對照測試（`tests/test_font_widths.py`）需要有 `subtitles` 濾鏡的 ffmpeg 與 fontconfig。
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SKILL_MD_0E95F5A366

# video-processing-automation/references/audio-subtitle.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/references/audio-subtitle.md")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/references/audio-subtitle.md" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_AUDIO_SUBTITLE_MD_CBD5910BE8'
# Audio To Subtitle

Use this reference to create clean SRT and TXT transcripts.

## Core Rule

During cleanup, never change:

- SRT block count
- block indexes
- timecode lines
- timecode order

Only subtitle text may be edited.

## 清字規則

逐段處理，每段只改第三行之後的文字：

- **段數、段號、時間碼一律不動**：不合併、不拆段，也不把一句話搬到上一段
  或下一段。發現 Whisper 斷錯位置時保持原樣，時間碼正確比斷句漂亮重要。
- **補全形標點**：段內缺逗號、句號、問號的地方補上全形「，。？！」，
  不改字序，不加原本沒說的轉折詞。
- **刪口頭禪**：重複又不帶資訊的「那個那個」「然後然後」「對對對」只留一個
  或刪掉；有語氣作用的保留。
- **清完變空的段要保留**：刪掉口頭禪後如果整段沒字，就保留原文，不刪段、
  不留空白段。
- 不增減語意：不補講者沒說的內容，不刪有資訊的句子。
- **突兀的中文名詞先想是不是英文**：聽寫常把英文詞換成同音中文（例如 Gem 被整批寫成
  「券」），讀起來不通的名詞先對照上下文還原；發音相同但指不同東西的詞（Groq 免費 API 與
  xAI 的 Grok）也看上下文決定，不要整份一律替換。
- **重複段與稀疏段**：Whisper 卡住時會把同一句往後複製好幾次，斷句後常變成 A、B、A、B
  交錯；也會出現好幾秒只有一兩個字的段落（常是被拆開的英文詞或代號，例如「D」與下一段合起來
  才是 DeepSeek）。這兩種不能清成空白段（驗證會擋），也不把別段的話搬過來；列進專有名詞
  確認表，由使用者決定保留哪一句、怎麼補回被拆開的詞。`review_subtitle_terms.py --auto` 會先
  標出「重複:和第 N 段相同」（往前比 6 段，隔段比對時至少 4 個字）與「稀疏:」（從上一段結束算到
  這段結束 4 秒以上、只有兩個字以內；從上一段結束起算，靜音留白挪過開始時間也照樣抓得到）。

## 專有名詞確認（必要關卡）

詞彙表替換完、清字之後，交付或燒字幕之前，一定要跑這一關：

1. 逐段讀過字幕，把出現的**人名、產品名、數字（金額、日期、版本、數量）、
   組織名**全部列出來，不只列詞彙表裡已經有的詞。可以先用
   `review_subtitle_terms.py --auto` 抓英文字詞與數字，再由 Agent 補上人名、
   組織名與中文產品名。
2. 寫成 `100_Todo/drafts/<video-id>/term-review.md`，每列包含段號、時間碼、
   原文、待確認的詞、留空的「確認後文字」欄。
3. 交給使用者確認，**等使用者回覆修正後**才用 `apply_vocab.py --replace`
   套用、跑 `validate_srt.py`、轉 TXT、燒字幕或打包。非互動執行時寫完
   `term-review.md` 就停，說明請使用者填哪一欄。
4. 反覆出錯的詞寫回專案 `200_Reference/vocabulary.md`，下次自動修正。

## Routing Priority

1. Formal transcription uses Groq Whisper first.
2. If Groq is unavailable because the key is missing or invalid, the API,
   network, quota, model, or upload fails, or the source is explicitly
   local-only (`--local-only`), fall back immediately to WhisperX, then to
   faster-whisper when WhisperX is not installed or fails.
   Two or more speakers: `--speakers on` skips Groq and lets WhisperX
   transcribe and label speakers in one run (`--speakers auto` probes first;
   only one main speaker follows the usual order, anything else — including
   a probe that could not run: no WhisperX, no Hugging Face token — stops
   without uploading; rule and exit codes in `stt-route-guide.md`).
   Burned-in subtitles usually keep the default `--speakers off`.
3. Use whisper.cpp when the user explicitly asks for a fast preview.
4. MacWhisper is the last Whisper option and its timestamps must be validated.
5. SenseVoice is a supplementary language, emotion, and sound-event check. It
   is not part of the Whisper fallback order and its TXT must not be presented
   as a timed SRT.

Reuse an existing user or project decision that permits Groq uploads. If no
cloud-upload decision exists, confirm once before the first Groq run. The
router does not ask by itself: with no flag it uploads whenever audio-to-md's
standing consent file (`~/.codex/audio-to-md/cloud-upload-approved`) exists or
`STT_ALLOW_CLOUD=1` is set, so pass `--local-only` when the media must stay on
this machine. Do not
repeatedly retry Groq after a qualifying failure; report the reason and the
engine actually used.

For normal execution, call the shared router instead of manually selecting one
of the adapters below:

```bash
python-tools-python \
  "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_preferred.py" \
  "<audio-or-video>" \
  --out "<subtitle.srt>" \
  --raw-json "<subtitle.groq.json>" \
  --allow-cloud --language auto --traditional
```

路由器預設把輸入檔當 `--audio` 傳給 `resegment.py` 做靜音留白（Arry
2026-11-28 決定照上游每次都帶）。輸入是 16 kHz wav 時，它和剪好的影片是同一條
時間軸，不用另外指定；要用別的檔對齊才加 `--audio <檔>`，診斷比對時才加
`--no-silence-align` 關掉。做法見下面 3. Resegment 後面那段。

The provider-specific sections below are for diagnostics, explicit comparison,
or maintenance only.

## Groq Route

1. Extract audio from the cut video:

```bash
ffmpeg -y -i "100_Todo/drafts/<video-id>/<video-id>.cut.mp4" \
  -vn -ac 1 -ar 16000 "100_Todo/drafts/<video-id>/<video-id>.wav"
```

2. Transcribe:

```bash
mkdir -p "100_Todo/drafts/<video-id>/_subtitles"
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_groq.py" \
  "100_Todo/drafts/<video-id>/<video-id>.wav" \
  --out "100_Todo/drafts/<video-id>/_subtitles/<video-id>.groq.json" \
  --language zh
```

長檔案：`transcribe_groq.py` 會先把超過 24 MB 的音訊壓成 16 kHz 單聲道
32 kbps；壓完仍超過上限時以結束代碼 3 停止，路由器改走本機 WhisperX
（再不行 faster-whisper），回報原因 `groq-file-too-large-after-compression`。
要維持 Groq，就先把音訊切段再分批上傳。

Groq 回 HTTP 429（請求太頻繁或免費額度用完）時結束代碼 7，路由器回報
`groq-rate-limit-or-quota-http-429`；回 5xx（Groq 伺服器端出錯）時結束代碼 8，
回報 `groq-server-error-http-5xx`。兩種都照全域路由改走本機 WhisperX（再來 faster-whisper）；
回報時照抄這個原因，使用者才分得出是額度問題（等額度恢復或升級方案）還是
對方暫時故障（晚點再跑就好）。

免費方案超過每小時音訊秒數（ASPH）時，Groq 回的是 HTTP 413 而不是 429
（錯誤內容 `error.code` 為 `rate_limit_exceeded`、`type` 為 `seconds`）。
`transcribe_groq.py` 遇到 413 會先看錯誤內容：是額度錯誤就照 429 處理（結束代碼 7、
原因 `groq-rate-limit-or-quota-http-429`），stderr 另印一行
`Groq 額度用完：每小時音訊秒數（ASPH），Limit …, Requested …`；
不是額度錯誤或讀不到內容，才當成檔案太大（結束代碼 3）。

專有名詞提示：把人名、產品名寫進一個 UTF-8 純文字檔，給路由器
`--prompt-file <檔案>`，會傳給 Groq（`prompt`）、WhisperX 與 faster-whisper
（`initial_prompt`）與 whisper.cpp（`--prompt`）；MacWhisper 介面沒有這個
選項，會印出 `prompt_file=ignored`。沒給就維持各引擎原本的行為。提示檔保持
簡短（一兩行名詞清單），太長會被引擎截斷。

Use `--language en` for English, or `--language auto` when the source language
is not known. The 2026-07-29 benchmark verified that `auto` handled the fixed
Traditional Chinese, English, and mixed-language samples. Explicit language
remains preferable when it is already known.

3. Resegment:

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/resegment.py" \
  "100_Todo/drafts/<video-id>/_subtitles/<video-id>.groq.json" \
  --audio "100_Todo/drafts/<video-id>/<video-id>.wav" \
  --out "100_Todo/drafts/<video-id>/_subtitles/<video-id>.raw.srt"
```

預設常數是照中文調的（每段 15 字、3 秒）。英文內容先用
`--max-chars 21 --soft-chars 14 --max-dur 4`（英數字一個算半字，21 約等於
42 個字母）試切，看過再調。句首發語詞清單除了中文的「好、嗯、對…」，也收了
英文的 so、well、okay、right（大寫開頭也算），後面帶逗號時當成下一句的開頭，
不會被當成上一句的殘尾搬過去。半形句點不在標點集裡，英文斷句仍以逗號、
問號、驚嘆號與 segment 邊界為主。JSON 沒有逐字時間時，`resegment.py` 會印 WARN 並
照原本的 segment 輸出，段落偏長：要逐字時間就重跑聽寫。

Both formal engines save compatible `words` and `segments` JSON and enter the
same resegmentation step. The local route requests actual word timestamps;
it does not infer character-level timing from segment duration.

Silence detection runs by default through the router (`--audio` = the
transcribed input); call `resegment.py` directly with `--audio` as above.
`--audio` must reference the same timeline used for transcription, normally the
cut video's extracted audio.

靜音留白怎麼做（2026-12-14 起；之前的版本只修剪顯示延長的部分，正常流程裡從來
不會改到任何時間碼）：Whisper 的逐字時間常把停頓算進下一句的第一個字，字幕就在
還沒開口時先跳出來。`resegment.py` 用 ffmpeg `silencedetect`（預設 −35 dB、
0.25 秒）找真實靜音，只用「上一段講完、下一段開口前」的停頓：靜音起點最晚到下一段
開始後 0.05 秒；起點早於上一段的結束時（Whisper 常把尾字多算 0.1–0.3 秒），最多早 0.35 秒，
而且靜音的大半要落在結束之後。大半落在那段裡面、或在那段裡面就結束的是句中換氣，不算。

- 下一段改從靜音結束才出現，但靜音結束要早於下一段第一個字的結束、挪完還剩至少
  0.3 秒；靜音一路蓋過第一個字，代表 ffmpeg 和 Whisper 對哪裡開口看法不同（常是
  小聲的字被當成靜音），這時時間碼不動。
- 上一段的結束不會往前縮；靜音起點離它 0.35 秒以內才往後延到靜音起點，離得更遠（中間是
  音樂、環境音）就不延，免得字幕掛著蓋過整段音樂。句子中間的換氣停頓一律不理。
- 兩段字幕之間有好幾段靜音時逐段看，沒有造成調整的那段不算數；下一段挪好就停。
- 片頭的靜音蓋過第一段的開始時，第一段也等聲音出來才出現（同樣的第一個字與 0.3 秒保護）。
- JSON 沒有逐字時間（只有 segment）時不做，印一行說明：段落時間太粗，挪了可能讓下一段幾乎看不到。
- `semantic_subtitles.py` 加 `--audio <同一檔>` 時用同一套做法，先留白再補顯示時間；不加就沒有留白。
- 結果列印「N 段字幕改成等聲音回來才出現」。找不到檔、偵測失敗都保留原時間。十段以上的字幕
  卻一段靜音都沒找到時印 `[WARN]`：背景噪音比門檻大聲，或 ffmpeg 的輸出格式改了（偵測靠讀它的
  文字輸出），這次等於沒做；噪音大的素材對同一份 word JSON 直接重跑 `resegment.py --audio <同一檔>
  --silence-db -30`（路由器不轉傳這個參數）。
- 超過 0.6 秒的停頓本來就會讓斷句在那裡切開，孤兒殘尾也不會跨停頓搬字。

For punctuation-poor speech, repair segmentation before freezing the raw SRT:

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/semantic_subtitles.py" \
  "<word-json>" --dump --out "<draft>/semantic-plan.json"
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/semantic_subtitles.py" \
  "<word-json>" --segments "<draft>/segments.json" --out "<draft>/semantic.raw.srt" \
  --audio "<轉錄用的同一支音訊>"
```

`--dump` lists the full text and valid word-end character offsets. 同一份輸出另有
`reading_aid`：明顯停頓標成「⏸秒數⏸」、短停頓標成「·」，每個切點也附
`pause_after`，照停頓與語意決定切在哪；記號只給人看，`segments.json` 不能含它們。
逐字時間常把半秒以下的停頓算進下一個字（2026-12-14 實測：0.45 秒的停頓沒有標出來，3.9 秒的有），
沒有記號的地方仍要靠語意判斷。
Write
`segments.json` as a JSON string array whose concatenation is exactly the full
text, including spaces and punctuation. A cut inside a multi-character word is
rejected because that word has only one start/end pair. This operation creates
a new raw baseline; it is never applied to an already approved clean SRT.

寫出 SRT 前會補顯示時間：字幕顯示太短讀不完時，依字數給最短顯示時間（預設每秒
7 字，英數字一個算半字，至少 0.8 秒；`--rate`、`--min-display` 可調），只延長到
下一句開始前 0.05 秒為止，不縮短、不重疊；最後一段最多往後延 1 秒。結果列的
`extended=` 是延長了幾段，要照 word 時間原樣輸出就加 `--no-extend`。

4. Apply vocabulary:

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/apply_vocab.py" \
  "100_Todo/drafts/<video-id>/_subtitles/<video-id>.raw.srt" \
  --out "100_Todo/drafts/<video-id>/_subtitles/<video-id>.vocab.srt" \
  --vocab "200_Reference/vocabulary.md"
```

If the project does not have `200_Reference/vocabulary.md`, omit `--vocab`.
內建替換清單是空的，沒有詞彙表就不會替換任何字；可先把
`references/vocabulary.example.md` 複製成專案的詞彙表再增修。
正確寫法本身包含聽錯的字時（例如 `Agen=>Agent`），命中處已經是正確寫法就
跳過，不會變成 `Agentt`。替換完會印出 `[CHECK]` 清單，列出前一段以英文結尾、
下一段以英文或數字開頭的交界，請人工確認是不是一個詞被切開；英文規則改到同一段裡更長的
英文字或英數混合字（`Cloud=>Claude` 把 Cloudflare 改成 Claudeflare、`Gem=>Gems` 把 Gemini 改成
Gemsini、`GPT=>GPT-5` 把 GPT4o 改成 GPT-54o）也會列在 `[CHECK]`（段尾和下一段開頭碰在一起不算），規則照樣執行，看過後在詞彙表後面補一條還原規則，或把
規則改成更長、更特定的寫法（例如 `Cloud Code=>Claude Code`）。
Vocabulary matching spans adjacent subtitle text bodies, so a term split by a
segment boundary can be corrected. The script keeps the original number of SRT
blocks, indices, and timecodes; if a replacement would empty one of several
affected blocks, it leaves that match unchanged rather than producing a blank
subtitle.

5. Clean text manually or with the active Agent, preserving all SRT structure. If Groq
   repeatedly misrecognizes a project term, add the correction to
   `200_Reference/vocabulary.md` before rerunning instead of relying on memory.

清字結果一律另存 `cleaned.srt`，不覆寫 `vocab.srt`：`vocab.srt` 要留著當驗證
的段數與時間碼基準。確認表對 `cleaned.srt` 產生，確認後的修正讀 `cleaned.srt`、
寫成 `clean.srt`，這樣清字結果不會被蓋掉：

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/review_subtitle_terms.py" \
  "<draft>/_subtitles/cleaned.srt" --vocab "200_Reference/vocabulary.md" --auto \
  --out "<draft>/term-review.md"
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/review_subtitle_terms.py" \
  --check "<draft>/term-review.md"
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/apply_vocab.py" \
  "<draft>/_subtitles/cleaned.srt" --replace "12:original=>confirmed" \
  --out "<draft>/_subtitles/clean.srt"
```

確認表頂端有「全部無誤（no_changes）」一格，使用者每一列都不用改時只要把
`[ ]` 改成 `[x]`。`--check` 印 `review_decision=`：`no_changes` 時把
`cleaned.srt` 原樣複製成 `clean.srt`；`has_changes` 時照填好的列跑上面的
`--replace`；`unfilled`、`conflict`、`not-run` 結束代碼 3，停下來問使用者。

The review table matches only the supplied project vocabulary or repeated
`--term` inputs. No vocabulary means `not-run`, not a clean bill. Confirm each
ambiguous term from its context. Segment-specific rules are case-sensitive and
stop without writing if the segment or original text is missing. The same
`12:original=>confirmed` syntax may be stored in the project vocabulary; it
does not affect any other segment. Always run the existing SRT validator after
the edit to prove numbering, block count, and timecodes remain identical.
6. Validate:

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/validate_srt.py" \
  --raw "100_Todo/drafts/<video-id>/_subtitles/<video-id>.vocab.srt" \
  --clean "100_Todo/drafts/<video-id>/_subtitles/<video-id>.clean.srt" \
  --video "100_Todo/drafts/<video-id>/<video-id>.cut.mp4"
```

   `--video` 檢查最後一段字幕沒有超出成片長度（容許 1.5 秒，最後一段的顯示時間可能
   延長約 1 秒），讀不到影片長度也算不通過。抓得到的：對剪接前的原片轉錄、再配剪好的
   影片（段數與時間碼前後完全一致，其他檢查都會過，字幕越後面錯得越多）。抓不到的：
   字幕和影片長度差不多、只是中間錯位（例如換了一組去靜音參數重剪卻沒重轉），這種仍要
   在開頭、中段、結尾抽查畫面對字幕。
   驗證不過就停止交付，把差異回報給使用者。段數不符時它會先停在那一項，其他錯誤
   會被蓋住：修好段數之後要再跑一次，直到完全通過。`--raw` 一律給
   `vocab.srt`（清字前最後一份機器產生的字幕），`--clean` 給最後要交付的
   `clean.srt`，中間的 `cleaned.srt` 不拿來當基準。
   成片前面接了片頭（精華快剪、開場卡）時：先照上面對剪好的正片驗過，接好片頭後用
   `scripts/shift_srt.py <clean.srt> --shift <片頭秒數> --out <clean.shifted.srt>` 把字幕整段往後移
   （另存新檔，段號重排、文字不動），再跑 `validate_srt.py --raw <clean.shifted.srt> --clean <clean.shifted.srt>
   --video <接好片頭的成片> --intro <片頭秒數>`：第一段早於片頭結束（忘了移）會以 1 停下。`--intro` 只用在
   位移後、併入片頭字幕之前的那份；已經併好的檔帶 `--intro` 也會以 1 停下，這時不要再位移（會移兩次）。片頭自己有字幕時，
   驗過之後再加 `--prepend <片頭字幕>` 重跑一次 `shift_srt.py` 產生交付用的整份 SRT；片頭字幕超出片頭會以 2 停下
   （超出 0.25 秒以內的當成剪接重新編碼的誤差，截到片頭結束；`--intro-tolerance <秒>` 可調，超過時訊息會寫明
   片頭字幕比片頭長多少）。併好之後不帶 `--intro` 再跑一次 `validate_srt.py --raw <整份 SRT>
   --clean <整份 SRT> --video <接好片頭的成片>`，交付的就是那份。
   沒給 `--intro` 時，最後一段字幕之後還有超過 25 秒的影片會印 WARN（不改結束代碼）：YouTube
   片尾畫面最長 20 秒，再留約 5 秒給結語畫面或收尾配樂，一般片尾不會碰到；碰到多半是接了片頭卻沒移。

7. Convert to TXT:

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/srt_to_txt.py" \
  "100_Todo/drafts/<video-id>/_subtitles/<video-id>.clean.srt" \
  --out "100_Todo/drafts/<video-id>/<video-id>.txt"
```

純文字只在 `。！？` 這類句末標點換段；有一段超過 500 字時印 `[CHECK]`，多半是清字
時沒補標點，回去補完再轉。

Copy the clean SRT to `100_Todo/drafts/<video-id>/<video-id>.srt`.

## 直播素材

直播重播常有抖內、贊助、喊觀眾名字的段落，交付前要刪掉。刪段會改變段數與段號，
所以順序固定，不能和清字混在一起做：

1. 照一般流程做完 `vocab.srt` → `cleaned.srt` → `clean.srt`，先跑一次
   `validate_srt.py --raw vocab.srt --clean clean.srt`，**通過了才往下**。
2. 從 `clean.srt` 另存 `clean.trimmed.srt`：整段刪掉要拿掉的字幕（不改其他段的
   時間碼與文字），再從 1 開始重新編號。影片不動，那幾秒只是沒有字幕；連畫面
   也要剪掉時，先剪影片再重新轉錄，不要手動挪時間碼。
3. 從此以 `clean.trimmed.srt` 當新的基準：之後任何修字都另存新檔，再跑
   `validate_srt.py --raw clean.trimmed.srt --clean <修字後的檔>`。不要再拿刪段前的
   `vocab.srt` 比，段數一定不同，驗證永遠過不了。
4. 回報時列出刪了哪幾段（原段號、時間碼、內容摘要），讓使用者確認沒有刪錯。

## Vocabulary

The bundled `apply_vocab.py` has no built-in replacements. For a real project,
put replacements in the project vocabulary file（範例見
`references/vocabulary.example.md`）:

- channel name
- speaker names
- product names
- recurring technical terms
- common ASR mistakes found in the first transcript

Keep vocabulary mechanical. Do not change meaning.

- 只認兩種寫法：`聽錯=>正確` 或 Tab 分隔；看不懂的行 `apply_vocab.py` 會印出行號並略過，指定的 `--vocab` 不存在就直接停。
- 替換沒有詞界、照檔案由上往下執行：長詞與特定詞放前面；不要寫只有一兩個英文字母的全域規則，會誤傷其他單字。
- 被切在兩段之間的詞會依字數比例分回兩段；新舊字數差很多時斷點會不自然，這種詞改用 `段號:原文=>新文` 只修那一段。
- **替換分大小寫**：`github=>GitHub` 只會改到全小寫的 `github`，字幕裡的 `Github`、`GITHUB` 都不會動。聽寫常出現的大小寫錯法要各寫一條，長的、特定的放前面：

  ```text
  Git Hub=>GitHub
  Github=>GitHub
  github=>GitHub
  ```

  寫完拿第一份字幕實際跑一次，看結果印出的「N 段有替換」；漏網的大小寫再補一條，不要改成不分大小寫的寫法，免得誤傷其他英文字。

Project vocabulary file format:

```text
# 200_Reference/vocabulary.md
wrong term=>correct term
wrong term<TAB>correct term
```

Example:

```text
金石學習法=>精實學習法
```

Run `apply_vocab.py` only after `resegment.py` has produced the raw SRT. Do not
start vocabulary replacement in parallel with resegmentation, because the raw
SRT file may not exist yet.

## Local Fallback and Preview Routes

Groq unavailable or local-only material: the router goes to WhisperX
(`transcribe_whisperx.py` through the shared `whisperx-python` runtime from
`scripts/install_whisperx.sh`), then to faster-whisper. Prefer the router with
`--local-only` (or `--engine whisperx` / `--engine faster-whisper` for one
engine) over calling an engine script directly. Use the other local routes
only for their explicit roles below.

### faster-whisper

Reuse the Item 33 `audio-to-md` runtime:

```bash
audio-to-md-python \
  "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_local.py" \
  "100_Todo/drafts/<video-id>/<video-id>.wav" \
  --out "100_Todo/drafts/<video-id>/_subtitles/<video-id>.local.srt"

python-tools-python \
  "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/convert_srt_traditional.py" \
  "100_Todo/drafts/<video-id>/_subtitles/<video-id>.local.srt" \
  --out "100_Todo/drafts/<video-id>/_subtitles/<video-id>.raw.srt"
```

The first `large-v3-turbo` run may download about 1.5 GB; confirm before the
download. The OpenCC adapter changes only recognized text and preserves
indexes, timecodes, and block boundaries. `transcribe_local.py` already cuts
with the same `resegment` code internally (word JSON saved next to it as
`.local.json`), so do not run `resegment.py` again; run `apply_vocab.py`, clean
only text, validate, and convert to TXT. The preferred route
(`transcribe_preferred.py`) does the same for both engines and also passes the
audio for silence alignment; running `transcribe_local.py` by itself skips that
step, so prefer the router (or rerun `resegment.py --audio` on the word JSON).

本機聽寫預設會把前一段辨識出的文字帶進下一段（faster-whisper 的
`condition_on_previous_text` 預設開）。逐字稿出現同一句一路往後重複、或某處聽錯之後
整段跟著錯時，加 `--fresh-context` 重跑（走路由器時是 `--local-fresh-context`）。
代價是 `--prompt-file` 的名詞提示只對開頭那個音訊視窗有效，而且後面的段落幾乎不會有
標點，所以不當預設；開了之後專有名詞確認表與斷句都要看得更仔細。

#### 實測：要不要預設不帶前一段文字（2026-12-12）

- 樣本：**合成語音，不是真人**。本機沒有可用的真人中文語音範例，改用
  `voice-reply --engine say --voice-gender female` 合成一段 74.5 秒的中文（241 個字，含 8 段
  1.3–4 秒的停頓，以及「只寫三行」「回頭看一次」「放在同一個地方」這幾句刻意重複的話），
  轉成 16 kHz 單聲道 WAV。
- 設定：`transcribe_local.py`，模型 `large-v3-turbo`、CPU、`int8`、`beam-size 5`，其餘預設；
  兩種設定各跑三次、交錯執行，三次的輸出逐位元組相同。

| 比較項目 | 預設（帶前一段文字） | `--fresh-context` |
|---|---|---|
| 文字和原稿的差異（不計標點、簡繁、數字寫法） | 0 字 | 0 字 |
| 重複句幻覺（多出來的重複） | 0 | 0 |
| 漏段 | 0 | 0 |
| 停頓後第一個字的起點和實際出聲的差距（平均） | 0.28 秒 | 0.29 秒 |
| 跨過停頓的字幕段 | 0 | 0 |
| 標點數 | 35 | 18（第一個音訊視窗之後幾乎沒有） |
| 切出來的字幕 | 22 段，都斷在標點 | 25 段，出現「…15分鐘很／短可是…」「…變多／了」這種斷在詞中間的段落 |
| 耗時（含載入模型，三次） | 18.4、18.5、18.5 秒 | 18.5、18.3、17.5 秒 |

  關掉 VAD（`--no-vad`）再比一次：文字一樣都是 0 差異、0 重複；標點 35 對 16；耗時預設
  22.7、23.2、23.4 秒，`--fresh-context` 17.4、18.0、18.0 秒（快約兩成）。VAD 預設是開的，
  這個差距在正常流程裡不會出現。
- 結論：**維持現狀，不改預設**。不帶前文沒有哪一項明顯變好（這段樣本兩種設定都沒有出現
  重複句幻覺，耗時在預設流程下相同），標點與斷句卻明顯變差。它仍然只在逐字稿真的出現
  重複句往後複製時才開。
- 這次沒驗到的事：乾淨的合成語音沒有口吃、背景聲與長時間靜音，引不出真人錄音常見的重複句
  幻覺，所以「不帶前文能不能止住幻覺」這次沒有量到；有真人樣本（願意放進技能當範例的
  錄音）時要重比。

### whisper.cpp CLI

The optional video-tools installer provides `whisper-cli` 1.9.1 and the
`large-v3-turbo-q5_0` model:

```bash
python-tools-python \
  "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_whisper_cli.py" \
  "100_Todo/drafts/<video-id>/<video-id>.wav" \
  --out "100_Todo/drafts/<video-id>/_subtitles/<video-id>.raw.srt" \
  --traditional
```

This is the fast-preview route. It is a local standalone SRT route and does not
use the faster-whisper runtime. It preserves the engine's segments by default.
`--max-chars` is available for previews, but forced character limits can split
a Chinese word across two subtitle blocks, so do not use that output as final
without review.

### SenseVoice

SenseVoice is a fast local choice for Mandarin, Cantonese, English, Japanese,
and Korean, plus emotion/audio-event tags. The current pinned native runtime
does not emit subtitle timestamps, so use it for TXT transcripts or quick
cross-checking, not as the final SRT source:

```bash
python-tools-python \
  "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_sensevoice.py" \
  "100_Todo/drafts/<video-id>/<video-id>.wav" \
  --out "100_Todo/drafts/<video-id>/<video-id>.sensevoice.txt" \
  --traditional
```

### MacWhisper

MacWhisper is the last Whisper option. MacWhisper exposes a working `mw` CLI
(re-verify after every upgrade). Treat this as an installation-dependent option and
verify it instead of assuming a license tier:

```bash
python-tools-python \
  "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_macwhisper.py" \
  "100_Todo/drafts/<video-id>/<video-id>.wav" \
  --out "100_Todo/drafts/<video-id>/_subtitles/<video-id>.macwhisper.srt" \
  --traditional
```

The 2026-07-28 smoke test found a timestamp gap in MacWhisper's SRT, so always
run `validate_srt.py` and compare segment timing before promoting it to final.

Speaker names: without `--no-speakers` the `mw` CLI follows the app's own
speaker-detection setting, and with it on every subtitle line starts with a
speaker name. The script reads `mw transcribe --help` first and passes
`--no-speakers` when it is listed, spelled either `--speakers/--no-speakers`
(the current `mw`) or `--[no-]speakers` (2026-12-19). When the CLI has no such option,
or its help cannot be read, it prints a warning and the run continues: look for
speaker names in the SRT before using it.

Where the CLI is looked for: `~/.codex/python-tools/bin/macwhisper-cli`, the
app's own `/Applications/MacWhisper.app/Contents/MacOS/mw`, then `macwhisper-cli`
or `mw` on PATH; every one of these starts the real app. Two variables take over:
`MACWHISPER_DISABLE=1` makes MacWhisper unavailable (exit 2, nothing runs), and
`MACWHISPER_APP_BINARY=<path>` uses only that file (a missing path means
unavailable; nothing else is searched). Every test module sets
`MACWHISPER_DISABLE=1`, and the tests that need a CLI point
`MACWHISPER_APP_BINARY` at a fake one, so no test run can start the real app.
The transcription runs with stdin closed; a CLI killed by a signal makes the
script exit with 128 + the signal number.

For a plain-language comparison of Whisper, CLI, MacWhisper, and SenseVoice,
plus the measured M2 smoke comparison, read `stt-route-guide.md`.

---

## 🎬 Subtitle Burning (硬燒錄中文字幕)

優先使用共用 `ffmpeg-full`，它包含 `subtitles`、`ass` 與 `drawtext`：

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/burn_subtitles_ffmpeg.py" \
  "100_Todo/drafts/<video-id>/<video-id>.cut.mp4" \
  "100_Todo/drafts/<video-id>/<video-id>.srt" \
  --out "100_Todo/projects/<video-id>/<chosen-title>.mp4"
```

兩支燒錄腳本都沒有「單段幾行」的上限，也不會主動截字，但字幕太大時畫面外的部分
就是看不到，而且 ffmpeg 照樣回傳成功（2026-12-12 實測）：

- libass 路線會自動折行、往上疊。1280×720 上 12 行還在畫面內，15 行時最上面兩行
  已經在畫面外。
- OpenCV 路線不折行，一行比畫面寬時左右兩邊直接被切掉。

所以兩支腳本燒之前都先檢查：估出（OpenCV 路線是用實際字型量出）有段落會超出畫面，
就以結束代碼 5 停下、列出段號，不產生影片。先把那幾段拆短（`resegment.py` 或
`semantic_subtitles.py`）再燒。libass 路線另外會對超過 `--max-lines`（預設 2）的段落
印警告但照燒。兩支腳本都有 `--allow-overflow`：libass 路線確定是誤判才加，OpenCV 路線
加了就是接受超出的字被切掉。只想先看結果、不燒：
`python3 scripts/subtitle_layout.py burn-check <影片> <SRT>`（OpenCV 路線加 `--route opencv`）。

- OpenCV 路線只看文字本身有沒有超出畫面。文字還在畫面內、只是後面那張底色卡片左右的
  留白碰到邊，不算超出，照常燒（1280×720 上 47 個全形字實量 1269 px，可以燒；48 個才擋）。
- libass 路線的字寬依字型實量（見下一小節）；沒有空白的一長串半形字不會折行，比畫面寬就
  判成超出。折成多行時各行不會剛好一樣寬（實量 45 個全形字折成 23＋22），估寬度時已經
  多算一小段；字的外框（左右各 2 個腳本單位）也算在寬度裡。

### 字寬依字型實量

libass 的 `FontSize` 指的是一行的高度，不是字的寬度。同樣的字級，每個字型的字有多寬差很多，
只用一組固定比例會在換字型時把寬度估窄、該擋的字幕沒擋到。所以：

- `burn_subtitles_ffmpeg.py` 與 `subtitle_layout.py`（libass 路線）檢查前，先用
  `scripts/font_widths.py` 把這次要用的字型在本機 libass 實際燒一次、量出每個字的字距
  （一次 ffmpeg，不到一秒，不產生檔案）。`subtitle_layout.py` 用 `--font-name` 指定字型，
  和燒錄時給同一個值；不給就找燒錄腳本預設會用的那個。
- 找不到字型、沒有 ffmpeg 或量測失敗時，改用保守值（量過的字型裡每一類最寬的值），會印
  `[WARN]`，結果可能多報但不會少報。指定的字型本機沒有時也算量測失敗：libass 會默默換成別的
  字型，量到的是別人的字寬，所以量之前先用 fontconfig 確認字型存在，不存在就不量
  （`font_widths.py` 回傳 2）。
- 字型名稱會原樣放進 ffmpeg 的濾鏡字串，所以含 `'`、`,`、`:`、`\`、`=`、`[`、`]`、`;`、換行或
  其他控制字元的名稱，量測與燒錄（`--font-name`）都直接拒絕，不會呼叫 ffmpeg。
- 量測畫布寬 2880，放得下全形字距是行高 2.3 倍的字型；測試字碰到畫布邊緣時那次量測作廢、
  改用保守值。保守值的全形字距是行高 1.00 倍，字距比這更寬的字型（本機沒有）在量不到時仍
  可能被估窄。
- 換了字型、或在新機器上想先看一眼：`python3 scripts/font_widths.py --font-name "<字型>"`，
  `--all` 會量 fontconfig 列出的每個繁中字型。

2026-12-12 在本機（1280×720、字級 20）量過 26 個繁中字型名稱，全形字距占行高的倍數：

| 全形字距（行高的倍數） | 字型 |
|---|---|
| 0.69 | Noto Sans TC（思源黑體）、Noto Serif TC |
| 0.72 | 蘋方（PingFang TC／HK／MO）、標楷體（BiauKaiTC／BiauKaiHK） |
| 0.75–0.76 | Arial Unicode MS、微軟正黑體、霞鶩文楷 TC、魏碑-繁 |
| 0.84–0.90 | 蘭亭黑-繁、冬青黑體簡體中文、雅痞-繁、源石黑體 |
| 0.96–1.00 | Apple LiGothic、娃娃體-繁、Apple LiSung、黑體-繁（Heiti TC）、黑體-簡、細明體／新細明體、儷黑 Pro、儷宋 Pro |

凌慧體-繁的漢字只有 0.50，但它的全形標點是 0.77（量的時候取最寬的）。半形字的落差更大：
蘋方最寬的半形字是 0.69（`%`），黑體-繁的 `W` 是 0.96。

- 舊的固定比例（全形 0.75）只對蘋方與 Noto Sans TC 夠寬；其餘字型都有字會被估窄，
  黑體-繁、細明體、儷黑 Pro 的全形字實際寬了三成。它現在只留作程式內沒指定字寬表時的
  參考值，命令列與燒錄腳本不會用到。
- 這 26 個字型另外各燒 15 句（純中文、會折行的長句、中英混排、全形標點、網址這類不能折的
  長字串），在 1280×720 與 720×1280 上比對：實量字寬表與保守值估出來的寬度都不比實際窄；
  沒被判成超出的句子，行數也都不比實際少。`tests/test_font_widths.py` 用其中 13 句，對本機
  有的候選字型（蘋方、Noto Sans TC、黑體-繁、標楷體、新細明體、微軟正黑體等）重跑這個比對。
- 沒驗到的事：燒錄時缺字、由別的字型補上的字（日文假名、罕用字）照「全形字」的寬度算，
  沒有逐字量；SRT 裡的 `\N`（強制換行）與 `{…}` 樣式標記沒有另外處理。

這條路徑使用 libass 並保留原始畫面尺寸，不做裁切。只有在其他平台的
`ffmpeg` 仍缺少這些濾鏡時，才使用 OpenCV + Pillow 跨平台 fallback。

### 依賴安裝

`opencv-python-headless` 與 Pillow 由 LazyPack Item 34 的
`install_python_tools.sh` 裝進三個 Agent 共用的 Python runtime，不用系統
`python3` 另外 `pip install`。先確認：

```bash
python-tools-python -c "import cv2, PIL; print(cv2.__version__)"
```

匯入失敗就重跑 Item 34 的安裝腳本。

### OpenCV Fallback 執行燒錄
```bash
python-tools-python "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/burn_subtitles.py" \
  "100_Todo/drafts/<video-id>/<video-id>.cut.mp4" \
  "100_Todo/drafts/<video-id>/<video-id>.srt" \
  "100_Todo/projects/<video-id>/<chosen-title>.mp4"
```

### 字型與方框字檢查

- **字型不寫死路徑**：新版 macOS 的蘋方已不在 `/System/Library/Fonts`，
  兩支燒錄腳本都用 fontconfig 依名稱找字型，順序是 PingFang TC、
  Noto Sans TC、Noto Sans CJK TC、Source Han Sans TC、Heiti TC，最後取
  `fc-list :lang=zh-tw` 的第一個。手動確認：`fc-match "PingFang TC"` 或
  `python3 scripts/font_check.py`。找不到繁中字型就停止，不燒方框字。
- **ffmpeg 缺字也會回傳成功**，所以燒完：libass 路線會掃「找不到後備字型」
  訊息；OpenCV 路線燒前先逐字確認字型畫得出來。兩條路線都會抽一張含中文
  字幕的畫面到 `<srt 主檔名>.burn-check.png`（可用 `--check-frame` 改位置），
  交付前一定要打開看。
- **看到方框字就改交外掛 SRT**：不交付燒錄版，把 `.srt` 跟影片一起交，
  在平台上傳字幕檔；或安裝 Noto Sans TC 後重燒。
- 燒錄結果先寫本機暫存檔，檢查通過才複製到輸出位置。

### 設計細節與自訂
- **樣式**：在影片底部 12% 高度處，以 75% 不透明度的深灰色背景圓角卡片包覆暖白色文字，以確保不論背景明暗皆具備極高的可讀性。
- **音軌保留**：腳本會自動將原影片的音軌以 `copy` 模式無損打包回最終輸出檔，畫質與音軌均保持一致。
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_AUDIO_SUBTITLE_MD_CBD5910BE8

# video-processing-automation/references/cover-style.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/references/cover-style.md")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/references/cover-style.md" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_COVER_STYLE_MD_4DE92A2DF6'
# Cover Style

This is a portable cover-prompt checklist. Replace project-specific brand,
persona, and palette details with the user's actual channel style.

## Inputs To Request Or Locate

- Channel or series name
- Existing thumbnail references, if any
- Persona/reference photo, if the user wants consistent human likeness
- Brand colors
- Main title and optional subtitle
- Topic visual, such as app UI, workflow, chart, or object

## Prompt Structure

```text
YouTube thumbnail, 16:9, high-contrast educational technology style.

Background: <brand background>, subtle grid/data-flow/light effects.
Main subject: <persona or topic visual>, clear face or clear object silhouette.
Title text: "<short cover title>", huge bold Traditional Chinese, high contrast,
black stroke or shadow, readable on mobile.
Supporting visual: <icons/UI/workflow/object relevant to topic>.
Composition: title occupies left or top area, main subject occupies the opposite
side, no clutter, strong focal hierarchy.
Mood: useful, practical, energetic, not generic stock.
Avoid: tiny text, excessive words, low contrast, random logos, distorted hands,
unrelated background objects.
```

## 開始前先檢查

- **先找有沒有現成封面**：看 `100_Todo/projects/<video-id>/` 與草稿資料夾是否
  已有 `cover.png`、`cover-*.png` 或使用者給的封面；有就先問要沿用、修改還是
  重做，不直接覆蓋。
- **人物照會送到雲端生圖服務**：要把講者照片當參考圖時，先告訴使用者照片會
  上傳到生圖服務那一端，同意了才送；不同意就改用不放人物照的構圖，或只交
  `cover-prompt.md`。

## Rules

- Cover title should be shorter than the YouTube title.
- **沒有本人照片就不宣稱「像某個真人」**：使用者沒提供參考照片時，提示詞
  與回報都不能寫「長得像講者」或「維持本人樣貌」，人物一律當作虛構角色；
  有照片才談相似度。
- **比例要量過才寫 16:9**：生圖工具不一定照指定比例輸出。交付前用
  `ffprobe -v error -show_entries stream=width,height -of csv=p=0 cover.png`
  或 `sips -g pixelWidth -g pixelHeight cover.png` 量尺寸，寬高比是 16:9
  才寫 16:9；不是就照實寫出尺寸，並說明要裁切或重生。
- **讀圖校字**：產生的封面要實際打開來看，逐字核對標題有沒有錯字、漏字、
  亂碼或筆畫錯誤；有錯就重生或改用無字背景加後製文字，不能沒看就交付。
- Use real text in the generated image only when the image model can handle it;
  otherwise generate a text-free background and add title text in a design tool.
- **有參考照時，提示詞只寫位置、姿勢、表情與場景**，不再描述五官、髮型、服裝顏色這些照片已經有的特徵；文字和照片衝突時模型常照文字畫，臉就不像了。
- 主標建議 8–14 字、分兩行；超過約 16 字就得縮小字級，手機上讀不到。
- 主要顏色不超過四種；交付前把封面縮到 320×180 看一次，主標仍要讀得出來。
- 要裁成 1280×720 時，主標和臉離上下邊緣留空間，裁不下就改用補邊，不硬裁。
- 參考頻道只拿來決定色票與構圖，頻道名不寫進提示詞。
- 封面要放某個產品或服務的 logo 時，不讓生圖模型自己畫（常畫錯）：提示詞裡留一塊乾淨的
  空位，生完再用官方 logo 檔合成上去，深色底要先確認 logo 看得清楚；使用前照該品牌的使用規範。
- 系列封面固定用同一張人物基準照（角色設定接 `image-generator` 的個人資產索引）；主視覺定案後，每集只換文字與背景。
- 定稿後交付資料夾只留 `cover.png`，落選候選與暫存圖移出或刪掉，免得上傳錯張。
- Do not reuse an old generated cover as a likeness source. Use the original
  reference image when a persona must remain consistent.
- If Codex image generation cannot accept a reference image in the current
  session, say so and provide the prompt plus a fallback plan.
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_COVER_STYLE_MD_4DE92A2DF6

# video-processing-automation/references/edit-plan.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/references/edit-plan.md")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/references/edit-plan.md" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_EDIT_PLAN_MD_D15E914908'
# 剪輯清單與回饋頁

精華短片或任何「挑幾段接起來」的剪接，在使用者選定方向之後，把要留的片段寫成
`edit-plan.json`。之後的檢查、排長度、回饋頁、實際剪片都讀這一份，不再靠對話裡的
時間碼。放在 `100_Todo/drafts/<video-id>/short-tmp/`。

`shorts-candidates.md` 仍然是給人看的候選說明；清單只在使用者選定之後才寫。

## 清單長什麼樣

```json
{
  "format": "edit-plan/1",
  "title": "短片暫定標題",
  "overall_advice": "先丟結論再補示範，所以開場用 hook。主體只有一段，怕太短可以放回 spare-1。",
  "video_seconds": 754.2,
  "target_seconds": 60,
  "limit_seconds": 120,
  "play_order": "timeline",
  "clips": [
    {"key": "hook", "start": "00:00:08.500", "end": "00:00:13.200",
     "weight": 5, "locked": true, "text": "這段字幕的文字"},
    {"key": "point-1", "start": 45.1, "end": 62.0, "weight": 3, "text": "…"},
    {"key": "spare-1", "start": 301.0, "end": 312.4, "weight": 2, "keep": false,
     "text": "…", "remark": "主體太短時可以補這段"}
  ]
}
```

最外層：

| 欄位 | 必要 | 說明 |
|---|---|---|
| `format` | 是 | 固定寫 `edit-plan/1` |
| `clips` | 是 | 片段陣列，至少一段的 `keep` 是 true |
| `play_order` | 否 | `timeline`（預設）照時間先後接；`listed` 照 `clips` 寫的順序接，倒敘開頭用這個 |
| `video_seconds` | 否 | 剪好那支影片的片長；有寫就檢查片段有沒有超出 |
| `target_seconds` | 否 | 想要的成片長度，`fit` 以它為準；超過只提醒，不擋 |
| `limit_seconds` | 否 | 硬上限：留下的片段總長超過它，`check` 判不合格，`clip_cut.py --plan` 也不剪 |
| `title` | 否 | 回饋頁的標題 |
| `overall_advice` | 否 | 要出回饋頁時寫：2–3 句給使用者看的整體建議（為什麼這樣排、最該先決定哪一件事），顯示在回饋頁標題下面。只能是文字；沒寫就不顯示這一塊 |

每個片段：

| 欄位 | 必要 | 說明 |
|---|---|---|
| `key` | 是 | 這段的代號，整份清單不能重複；回饋檔靠它對應 |
| `start`、`end` | 是 | 秒數，或 `HH:MM:SS.mmm`／`MM:SS` 字串（格式見下面〈時間怎麼寫〉）；對的是剪好那支影片的時間軸，切點對齊字幕段落起訖。一段至少 0.1 秒 |
| `weight` | 否 | 1 到 5 的整數，數字越大越該留；沒寫當 3 |
| `keep` | 否 | false 代表先不放、留著當備用；沒寫當 true |
| `locked` | 否 | true 代表排長度時不能拿掉（開場鉤子、收尾） |
| `text` | 否 | 這段在講什麼，回饋頁會顯示 |
| `remark` | 否 | 給使用者看的提醒 |

程式會自己寫入的欄位：`dropped_by`（`fit` 或 `review`）、`review_comment`。

### 時間怎麼寫

清單裡的時間、`clip_cut.py --segments`、`smart_cut.py --keep`，以及各腳本收秒數的參數
（`--target`、`--max-duration`、`--audio-fade`、`--trial-start`、`--trial-seconds`、
`--black-min-duration`、`--silence-dur`、`--max-dur`、`--min-dur`、`--min-display`）都是同一套
規則，由同一個函式（`edit_plan.to_seconds`）解析：

| 寫法 | 例子 | 收不收 |
|---|---|---|
| 秒數 | `5`、`5.5`、`.5`、`5.` | 收 |
| 分:秒、時:分:秒，最後一節可帶小數，小數點也可以寫成逗號 | `1:30`、`00:01:02.5`、`00:00:08,500` | 收 |
| JSON 裡直接寫數字 | `45.1` | 收（要是非負的有限數字） |
| 正負號 | `-5`、`+5`、`-0` | 不收 |
| 科學記號、底線、十六進位 | `1e3`、`1_000`、`0x10` | 不收 |
| 全形或其他文字的數字 | `５`、`٥` | 不收 |
| `nan`、`inf`，或帶單位、空白夾在中間 | `nan`、`5s`、`1 0` | 不收 |

冒號前的每一節只能是整數（`1.5:30` 不收）。不是秒數的數值參數（`mix_audio.py` 的
`--music-volume`／`--target-lufs`、`make_vertical.py --blur`、`resegment.py` 的
`--max-chars`／`--soft-chars`、`semantic_subtitles.py --rate`）可以是負數，但同樣只收一般寫法的
有限數字。不合規則的參數由 argparse 以代碼 2 擋下，不會走到 ffmpeg。

## 檢查

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/edit_plan.py" \
  check "100_Todo/drafts/<video-id>/short-tmp/edit-plan.json" \
  --video "100_Todo/drafts/<video-id>/<video-id>.cut.mp4"
```

查這幾件事，任一項不過就回傳 1 並逐條列出：

- 欄位型別、`key` 重複、`weight` 範圍；同一個物件裡同名欄位寫了兩次也算（不會默默取後面那個）；
- 文字裡有壞掉的字（落單的代理字元，例如切成一半的 emoji），它存不成 UTF-8；
- 每段的結束要晚於開始、長度至少 0.1 秒，而且不超出片長（給 `--video` 就量實際片長）；
- 任兩段時間不能重疊，備用片段也算在內，之後放回成片才不會撞到；
- `play_order` 是 `timeline` 時，`clips` 要照開始時間由早到晚寫；
- 留下的片段總長不能超過 `limit_seconds`。只超過 `target_seconds` 是提醒，照樣通過。

通過時印出留幾段、總長與清單指紋。清單檔不是 UTF-8、`--video` 找不到或不是影片屬於
檔案問題，回傳 2，和「清單內容不合格」分開。

## 依目標長度排段

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/edit_plan.py" \
  fit "100_Todo/drafts/<video-id>/short-tmp/edit-plan.json" \
  --out "100_Todo/drafts/<video-id>/short-tmp/edit-plan.fit.json"
```

留下的片段總長超過 `target_seconds`（或 `--target`）時：

1. 從沒鎖定的片段裡找 `weight` 最低的；
2. 同分時，有哪一段單獨拿掉就夠，就拿其中最短的；都不夠就拿最長的；
3. 重複到總長不超過目標。

被拿掉的片段只是 `keep` 改成 false 並記 `dropped_by: "fit"`，不會從清單消失，回饋頁
上可以放回成片。結果寫到新檔，不覆寫原清單（`--out` 指到原清單會被拒絕，檔名只差
大小寫也一樣）。只剩鎖定片段仍超過目標時回傳 3，而且不寫出 `--out`：停下來問使用者要
解鎖哪一段或放寬長度，不自己決定。超過 `limit_seconds` 的清單可以直接拿來跑 `fit`。

`weight` 由 Agent 依候選說明給分，給分理由寫在 `shorts-candidates.md`，使用者才看得懂
為什麼某段被拿掉。

## 回饋頁

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/plan_review.py" \
  page "100_Todo/drafts/<video-id>/short-tmp/edit-plan.fit.json" \
  --video "100_Todo/drafts/<video-id>/<video-id>.cut.mp4" \
  --out "100_Todo/drafts/<video-id>/short-tmp/edit-review.html"
```

- 產出一個 HTML 檔，直接用瀏覽器打開。頁面不連網、不載入任何外部檔案；給了
  `--video` 會每段抽一張小圖嵌進去。
- 每段有「保留／這段不要」（備用片段是「維持不放／放進成片」）與一格留言，最下面有
  整體意見。頁面上方即時顯示目前選了幾段、約幾秒，超過上限時變色提醒。
- 清單有寫 `overall_advice` 時，它排在頁面最上面，使用者先知道 Agent 的整體判斷再逐段看。
  跑過 `fit` 或改過片段之後再出頁，先把這幾句改成符合現在的清單；只改這一欄不影響指紋，
  已經填好的回饋檔照樣套得上。
- 使用者按「匯出回饋檔」會下載 `edit-feedback.json`；瀏覽器沒有跳出下載時，頁面最下面
  那格有同樣內容可以複製。一段都沒選時頁面不匯出，只提示至少留一段。
- 下載的檔案在瀏覽器的「下載」資料夾，不在專案裡。套回之前先把它搬到
  `100_Todo/drafts/<video-id>/short-tmp/edit-feedback.json`（使用者自己搬，或告訴 Agent
  檔案在哪、由 Agent 搬）；同名檔已存在時，瀏覽器會存成 `edit-feedback (1).json` 之類的
  名字，搬的時候認最新那一份。
- `--out` 不能和清單或 `--video` 是同一個檔，否則回傳 2、不寫檔。
- 給了 `--video` 卻一張畫面都抽不到（給的不是影片、檔案沒有影像軌、每一段的時間都超出
  片長，或找不到 ffmpeg），回傳 2、不寫頁面，不會出一頁「0 張畫面」的回饋頁。只有部分片段
  抽不到時照常出頁，並列出是哪幾段（那幾段在頁面上顯示序號）。不需要畫面就不要給 `--video`。
- 片段多或使用者想看畫面再決定時才出這一頁；只有三四段、使用者已在對話裡講清楚時
  可以略過。非互動執行時產生頁面後就停，說明請使用者填完把回饋檔放回 `short-tmp/`。

套回清單：

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/plan_review.py" \
  apply "100_Todo/drafts/<video-id>/short-tmp/edit-plan.fit.json" \
  "100_Todo/drafts/<video-id>/short-tmp/edit-feedback.json" \
  --out "100_Todo/drafts/<video-id>/short-tmp/edit-plan.reviewed.json"
```

下列情況整份拒絕（回傳 1、不寫檔）：格式標記不對、指紋和清單對不上（清單改過之後的
舊回饋）、片段代號不在清單裡或重複、選項和片段狀態矛盾（對備用片段選「這段不要」之類）、
留言不是文字、超過 2000 字或帶有換行與 tab 以外的控制字元或壞掉的字、套用後一段都不剩。回饋檔
不是 UTF-8、`--out` 指到清單或回饋檔本身則回傳 2。留言印到終端機時，控制字元一律顯示成
`\x1b` 這種跳脫寫法。

套用後要做的事：

- 腳本只會改 `keep` 並把留言記進清單。留言裡要求改起訖時間、換順序、改字的，由 Agent
  讀完逐則處理，改完重跑 `check`；
- 總長超過 `limit_seconds` 時腳本會警告，這份清單過不了 `check`、也剪不了：回頭問使用者，
  或再跑一次 `fit`；
- 什麼時候重出回饋頁：成片裡出現了使用者在上一頁沒看過的樣子就重出，也就是有片段被
  放回成片、有片段的起訖時間被改，或播放順序變了。只是拿掉幾段不必重出：剩下的每一段
  使用者都看過也點過頭，再出一頁只是多一道手續。

## 照清單剪

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/clip_cut.py" \
  --input-mp4 "100_Todo/drafts/<video-id>/<video-id>.cut.mp4" \
  --input-srt "100_Todo/drafts/<video-id>/<video-id>.srt" \
  --plan "100_Todo/drafts/<video-id>/short-tmp/edit-plan.reviewed.json" \
  --out-dir "100_Todo/drafts/<video-id>/short-tmp/"
```

`--plan` 和 `--segments` 擇一。清單不合格或總長超過 `limit_seconds` 就不剪；`play_order`
是 `listed` 時照清單順序接，不必另外加 `--keep-order`（加了也沒有作用，腳本會印一行
警告）。要看清單換成時間碼字串長什麼樣，用 `edit_plan.py args`。

`--segments` 的時間和清單的 `start`／`end` 是同一套規則（見上面〈時間怎麼寫〉）。時間不合
規則、結束沒有晚於開始、不到 0.1 秒、段落重疊，都在呼叫 ffmpeg 之前以代碼 2 停下，不建立
輸出資料夾。

## 結束代碼

各腳本的 0 都是成功，2 都是「輸入檔或參數有問題」（找不到檔、不是 UTF-8、不是影片、
參數格式或數值說不通）。其餘代碼各腳本意思不同：

| 腳本 | 1 | 3 | 4 | 5 |
|---|---|---|---|---|
| `edit_plan.py` | 清單內容不合格（含超過 `limit_seconds`） | `fit` 拿到只剩鎖定片段仍超過目標，沒寫檔 | — | — |
| `plan_review.py` | 清單或回饋檔內容不合格，沒寫檔 | — | — | — |
| `clip_cut.py` | `--plan` 的清單內容不合格、找不到輸入影片或 SRT、片段超出片長、缺 ffmpeg、短片沒交付 | — | — | — |
| `probe_media.py` | — | — | — | — |
| `subtitle_layout.py` | — | 有字幕落在直式安全區外 | — | 有字幕超出畫面 |
| `make_vertical.py` | 輸出的尺寸或片長不對、複製成品後大小不符 | — | — | — |
| `burn_subtitles_ffmpeg.py` | 複製成品後大小不符 | 找不到繁中字型 | libass 回報缺字 | 有字幕超出畫面 |
| `burn_subtitles.py` | 找不到輸入檔、字型或缺字、ffmpeg 合併失敗等一般錯誤 | — | — | 有字幕的文字超出畫面 |

`clip_cut.py`、`make_vertical.py` 與 `burn_subtitles_ffmpeg.py` 在 ffmpeg 本身失敗時，回傳的是 ffmpeg 的代碼。
`clip_cut.py` 的 2 只用在 `--plan` 的清單檔讀不到、`--segments` 讀不懂、參數寫錯，以及 `--out-dir`
裡的 `short.mp4`／`short.srt` 就是這次的輸入（會蓋掉原檔，換一個資料夾）；
`burn_subtitles.py` 沒有 2，輸入檔問題也是 1。
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_EDIT_PLAN_MD_D15E914908

# video-processing-automation/references/metadata-template.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/references/metadata-template.md")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/references/metadata-template.md" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_METADATA_TEMPLATE_MD_645E6628C2'
# Metadata Template

Use this structure for `metadata.md`.

## 寫作規則

- **只寫逐字稿真的講過的事**：功能、數字、步驟、承諾都要能在 SRT／TXT 找到
  出處；講者沒說的不要補，不確定就留待確認。
- **YouTube 說明**：300 字以內，主要關鍵字放在前 100 字內（搜尋結果與摺疊前
  只看得到開頭）。固定分三段：
  1. **前兩行 Hook**：直接講這支影片能幫觀眾解決什麼。YouTube 摺疊前只露出
     這兩行，要讓人想點「顯示更多」。
  2. **3 個重點**：條列影片裡真的講到的三件事。
  3. **CTA**：一句話請觀眾訂閱、留言，或點說明欄的連結。
  第一段的口氣跟著使用者選定的標題走：標題打痛點，Hook 就從那個痛點講起；
  標題是教學型，就先講學完會做什麼；標題是比較型，就先丟出比較的結論。標題
  很衝、說明卻從功能介紹慢慢講起，點進來的人會覺得被騙。
- **社群貼文**：每則 150–200 字，不放 emoji，內文不放連結（連結放留言或由
  使用者自己補），語氣依平台微調但內容一致。每段不超過 3 行、段與段之間空一
  行，手機上才讀得下去；結尾留一個跟影片內容有關的互動問題，引導留言。
- **語氣讀專案自己的設定**：貼文與說明的口吻先找專案的頻道設定（例如
  `200_Reference/` 下的頻道或品牌說明）；有寫「像誰對誰說話」就照著寫。專案
  沒有設定時先問使用者一句要什麼口吻，並建議寫進專案，下次直接讀；不要只用
  「專業」「親切」這類形容詞自己猜。
- **SEO 標籤分四組**：主題、方法／工具、目標觀眾、相關／競品，合計約 15–20 個；
  最後再給一行「一次貼上」版本，用半形逗號 `,` 分隔、不加空白，可直接貼進 YouTube
  標籤欄。
- **發布或上傳每次都要使用者確認**，這份檔案只準備內容，不代替使用者按發布。
- **英文內容的字數換算**：上面的字數都是中文字數，英文要改用單字數算，否則
  文案會短得不自然：

  | 項目 | 中文 | 英文 |
  |---|---|---|
  | 長片說明 | 300 字內 | 約 200 words 內 |
  | 社群貼文 | 150–200 字 | 約 80–120 words |
  | 短片說明 | 150 字內 | 約 90 words 內 |
  | 標題 | 長片無硬上限、短片 40 字內 | 60 個字元內（YouTube 以字元計，太長會被截斷） |

  主要關鍵字的位置規則照舊（長片前 100 字、短片前 50 字，英文改看前兩句）。
  非中文頻道的短片標籤結尾不用 `Shorts,短影片`，改成該語言的對應詞（例如
  `Shorts,short video`），或只留 `Shorts`。

```markdown
# <Video Title>

## YouTube Description

<前兩行 Hook，呼應選定標題的類型；前 100 字內出現主要關鍵字>

- <重點 1>
- <重點 2>
- <重點 3>

<CTA：訂閱、留言或點連結>

## Chapters

00:00 <Chapter 1>
00:00 <Chapter 2>
00:00 <Chapter 3>

## Social Posts

### Facebook

<150–200 字，無 emoji，內文無連結，每段不超過 3 行，結尾一個互動問題>

### Instagram

<150–200 字，無 emoji，內文無連結，每段不超過 3 行，結尾一個互動問題>

### Threads

<150–200 字，無 emoji，內文無連結，每段不超過 3 行，結尾一個互動問題>

## SEO Tags

### 主題

- <tag>

### 方法／工具

- <tag>

### 目標觀眾

- <tag>

### 相關／競品

- <tag>

### 一次貼上

<tag1,tag2,tag3,...>

## Upload Checklist

- [ ] Title chosen
- [ ] Cover readable on mobile（尺寸已量過、封面字已校對）
- [ ] SRT uploaded
- [ ] Description and chapters checked against the transcript
- [ ] 影片中說「連結放在說明欄」的每個連結都已放進說明，而且用沒登入的瀏覽器打得開（私人 repo、草稿頁觀眾會看到 404）
- [ ] 播放清單已選
- [ ] 社群貼文已排程或同步（發文前再問使用者一次）
- [ ] Tags copied
- [ ] End screen / cards planned
- [ ] 先以「私人」上傳，檢查畫面、字幕、說明與封面後才改公開或排程
- [ ] Visibility and publish time confirmed by the user
```

## Title Candidates

Generate candidates in several styles:

- pain point
- curiosity
- concrete promise
- tutorial / how-to
- result-first
- mistake-avoidance
- comparison

For long-form videos, provide 10 candidates and pause. For short videos, provide
3 tighter candidates and pause. 非互動執行時把候選寫進 `titles.md`（短片寫
`short-titles.md`）就停，說明請使用者在檔案裡標記選哪一個。
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_METADATA_TEMPLATE_MD_645E6628C2

# video-processing-automation/references/optional-tools.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/references/optional-tools.md")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/references/optional-tools.md" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_OPTIONAL_TOOLS_MD_8D7A91A409'
# Optional Processing Tools

These routes add choices to an existing-video workflow. They do not crop the
source or change its aspect ratio. 需要 9:16 直式版時另用
`scripts/make_vertical.py`（模糊背景填充、內容不裁切，見 `short-video.md`），
只在使用者明確要求時做。

## Background Music And Ducking

Use the bundled FFmpeg adapter to loop background music, lower it under speech,
and normalize the final mix:

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/mix_audio.py" \
  "100_Todo/drafts/<video-id>/<video-id>.cut.mp4" \
  "100_Todo/drafts/<video-id>/assets/background-music.mp3" \
  --out "100_Todo/drafts/<video-id>/<video-id>.mixed.mp4"
```

The default music level is `0.16`. Add `--no-duck` only when speech ducking is
not wanted. The video stream is copied without scaling, reframing, or cropping.

## Speech-To-Text Routes

| Route | Output | Cost/privacy | Best use |
|---|---|---|---|
| Groq Whisper | JSON with word + segment timestamps | Cloud; API quota/cost; uploads audio | Default formal route after upload consent |
| WhisperX | word JSON + SRT, optional speaker labels | Local; `install_whisperx.sh` runtime (`whisperx-python`); Apple silicon MPS | First fallback when Groq is unavailable or local-only; the only route for `--speakers on` |
| faster-whisper | SRT | Local; Item 33 runtime | Second fallback, after WhisperX |
| whisper.cpp `whisper-cli` | SRT | Local; standalone q5 model | Explicit fast Apple Silicon preview |
| SenseVoice | TXT + optional rich tags | Local; native q8 model | Chinese/Cantonese cross-check, emotion, and audio events |
| MacWhisper | SRT + manual exports | Local; installed build/license | Last Whisper option and GUI/manual review |

Use the shared router for normal work so a lower-level example cannot invert
the preference:

```bash
python-tools-python \
  "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_preferred.py" \
  "100_Todo/drafts/<video-id>/<video-id>.wav" \
  --out "100_Todo/drafts/<video-id>/_subtitles/<video-id>.raw.srt" \
  --raw-json "100_Todo/drafts/<video-id>/_subtitles/<video-id>.groq.json" \
  --allow-cloud --language auto --traditional
```

The router attempts Groq first, falls back to WhisperX, then faster-whisper,
and uses MacWhisper only if all three formal engines fail. Pass `--local-only`
for material that must stay on this machine (WhisperX, then faster-whisper);
pass `--speakers on` when two or more people speak (WhisperX with speaker
labels, no Groq). The default local model is about 1.5 GB and
may download on first use; confirm that download before starting it.

For the standalone whisper.cpp route:

```bash
python-tools-python \
  "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_preferred.py" \
  "100_Todo/drafts/<video-id>/<video-id>.wav" \
  --out "100_Todo/drafts/<video-id>/_subtitles/<video-id>.raw.srt" \
  --engine whisper.cpp --language auto --traditional
```

For a fast SenseVoice TXT cross-check:

```bash
python-tools-python \
  "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_sensevoice.py" \
  "100_Todo/drafts/<video-id>/<video-id>.wav" \
  --out "100_Todo/drafts/<video-id>/<video-id>.sensevoice.txt" \
  --traditional
```

Read `stt-route-guide.md` before treating these names as independent models:
CLI means a command-line interface, faster-whisper and whisper.cpp are two
engines for Whisper, and SenseVoice is a separate speech-understanding model.

For the installed MacWhisper CLI route:

```bash
python-tools-python \
  "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_macwhisper.py" \
  "100_Todo/drafts/<video-id>/<video-id>.wav" \
  --out "100_Todo/drafts/<video-id>/_subtitles/<video-id>.macwhisper.srt" \
  --traditional
```

## Title Cards, Voiceover, And Stock Media

The reusable adapters live in `video-creation-automation`:

- `make_title_card.py`: local ImageMagick title card.
- `voice-reply`: ask female/male, then use the selected conditional route.
- `pexels_media.py`: free Pexels API photo/video search and source download;
  the free key has usage limits.

Existing-video projects may call those adapters to prepare assets under
`100_Todo/drafts/<video-id>/assets/`. Inserting title cards or B-roll into a
timeline is a composition decision; use HyperFrames or another approved editor
and preserve the source framing unless the user asks for a change.

Before narration, ask female or male unless already specified:

```bash
voice-reply --voice-gender female --file narration.txt --out narration.mp3
voice-reply --voice-gender male --file narration.txt --out narration.mp3
```

Add `--use narration` for video narration (engine order: `knowledge/聲音生成路由.md`).
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_OPTIONAL_TOOLS_MD_8D7A91A409

# video-processing-automation/references/setup.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/references/setup.md")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/references/setup.md" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_SETUP_MD_1E0E7D7B42'
# Setup And Environment

## Required Tools

| Tool | Purpose | Check |
|---|---|---|
| Shared Python 3.12 | Run cloud/provider adapters | `python-tools-python --version` |
| ffmpeg / ffprobe | Audio/video processing | `ffmpeg -version` |
| auto-editor 31.4.0+ | Silence removal | `auto-editor --version` |
| Groq API key | Cloud Whisper STT（腳本用 urllib 直接呼叫 API，不需要 `groq` 套件） | 見下方〈Environment Checks〉的 key 檢查，不印出 key |
| First fallback WhisperX | Local final SRT with word alignment, optional speaker labels (`--speakers on`) | `bash scripts/install_whisperx.sh --check` |
| Second fallback faster-whisper | Local-only final SRT through the audio-to-md runtime | `audio-to-md-python -c "import faster_whisper"` |
| whisper.cpp CLI | Fast local preview SRT with a standalone q5 model | `whisper-cli --help` |
| SenseVoice | Chinese/Cantonese cross-check, emotion, and audio tags | `sensevoice-cli --help` |
| MacWhisper | Optional local GUI/CLI comparison; entitlement depends on installed build/license | `macwhisper-cli --help` |
| ImageMagick | Optional local title cards | `magick -version` |
| fontconfig＋繁中字型 | 燒字幕找字型、避免方框字 | `fc-list :lang=zh-tw family` 至少一行 |
| voice-reply | Gender-gated TTS; engine order in `knowledge/聲音生成路由.md` | `voice-reply --help` |
| ElevenLabs Python SDK | Used by `voice-reply` when the narration route reaches ElevenLabs and the user picks the API | `python-tools-python -c "import elevenlabs"` |

Install or repair the shared tools with LazyPack Item 34. Run
`scripts/install_optional_video_tools.sh` for FFmpeg Full, ImageMagick,
whisper.cpp（Homebrew `whisper-cpp` 與 q5 模型）, SenseVoice, and optional MacWhisper. 先跑 `--check` 唯讀看缺什麼（結束代碼 1
代表有缺；python-tools `bin` 裡的轉接指令 `ffmpeg`、`ffprobe`、`whisper-cli`、`sensevoice-cli`、`macwhisper-cli`
也算缺：該有卻不在的印 `missing`；不是一般檔案、沒有執行權限、讀不到、找不到 `exec "…"` 那一行，或指到自己、別的轉接、不存在或不能執行的程式，印 `broken`。不帶參數重跑安裝就會重寫；程式是自己移除的就把轉接刪掉。轉接也要指到安裝步驟會用的那支程式。ffmpeg 轉接壞掉時不跑濾鏡檢查；濾鏡檢查最多等 20 秒（`VIDEO_TOOLS_CHECK_TIMEOUT` 可改，只收 1 以上的整數秒，其他值印 warn 後照 20 秒），時間到連它開的子行程一起結束，程式或轉接繞回自己、等不到回應時記成 `broken`，不會一直卡住），`--help` 看用法；不帶參數才會真的安裝與下載，其他參數（含空字串、一次給兩個）一律以結束代碼 2 停下
（2026-12-14 以前任何參數都會直接開始跑 Homebrew）。 Install the `audio-to-md`
runtime with Item 33 when faster-whisper is needed, and run
`scripts/install_whisperx.sh` for the shared WhisperX runtime (`whisperx-python`,
`--check` is read-only). Do not create a project-local venv for these shared tools.

## Codex Sandbox Notes

macOS Python may write bytecode caches under
`~/Library/Caches/com.apple.python` during syntax checks such as
`python3 -m py_compile`. If Codex reports `Operation not permitted` for that
path, add this narrow writable root to the Codex sandbox config and open a new
Codex conversation:

```toml
"{{HOME}}/Library/Caches/com.apple.python",
```

For one-off verification before the new sandbox config is loaded, use a temp
cache path such as `PYTHONPYCACHEPREFIX=/private/tmp/python-pycache`.

- 長音檔要先壓縮才上傳 Groq，壓縮檔寫在系統暫存資料夾（`$TMPDIR`），所以沙盒必須讓它可寫。
  2026-12-14 用 codex-cli 0.177.3 的 `codex sandbox --permission-profile :workspace -C <資料夾> -- …`
  （不經模型）實測：工作區權限下 `$TMPDIR`（`/var/folders/…/T`）與 `/tmp` 都寫得進去，家目錄被擋
  （Operation not permitted）；Arry 本機的 Codex 預設權限是 `danger-full-access`，平常不會碰到這個限制。
  另外，壓縮失敗時 `transcribe_groq.py` 以結束代碼 6 停下（原因可能是沒有 ffmpeg、暫存資料夾寫不進去，或來源壞掉、沒有音軌，看它印的錯誤），路由回報 `groq-compress-failed-see-log` 並改走本機。
- 被沙盒擋住時，Agent 只回報需要哪一條設定（例如上面那行 writable root），改不改由使用者決定，不自己放寬權限。

## Groq API Key

Cloud transcription uses Groq Whisper. Accept either:

- environment variable: `GROQ_API_KEY`
- local key file: `~/.codex/secrets/groq_api_key`

Do not commit either value.

- secrets 檔裡只放 key 本身一行最穩。腳本也看得懂 `GROQ_API_KEY=…`、`export GROQ_API_KEY=…`、加引號、
  行尾 `# 註解`、BOM，整段 `.env` 時只取 `GROQ_API_KEY` 那行；分隔只認等號（`GROQ_API_KEY:…` 不收）。
  空檔、找不到那行、值裡有英數、底線、連字號、點以外的字元（空白、換行、引號、冒號…）、不是 `gsk_` 開頭，
  或不到 20 個字元（真的 key 是 56 個，只貼到前綴、被截斷都會短於 20），都會在送出前
  以結束代碼 5 停下，錯誤訊息只露出 key 前 4 碼（8 個字元以下的值整串遮成星號，只印長度）。改完用 `transcribe_groq.py --check-key` 確認。
- 環境變數優先於 secrets 檔。換了新 key 還是 401 時，先查 shell 有沒有殘留舊的 `GROQ_API_KEY`（`unset GROQ_API_KEY` 後重跑）。

Formal transcription is Groq-first after the user/project has accepted cloud
upload. If the key is missing/invalid or the API, network, quota, model, or
upload fails, immediately use WhisperX, then faster-whisper. Use whisper.cpp for an explicitly
requested fast preview and keep MacWhisper last. Do not download a missing local
model during fallback without confirming the download size.

### Create A Groq Key With Google Login

Use this route only when the user has asked to set up Groq cloud STT.

1. Open `https://console.groq.com/keys` in the user's browser.
2. Choose `Continue with Google`.
3. Let the user select the Google account and complete any consent, password, or
   verification challenge. Do not type passwords or one-time codes for them.
4. On the API Keys page, click `Create API Key`.
5. Use a purpose-specific display name such as `codex-video-processing-automation`.
6. Submit the form and stop at the one-time key display.
7. Do not read or print the key. Either leave the page open for the user to
   copy, or click the page's `Copy` button without reading clipboard contents.
8. Ask the user to save the copied key locally:

```bash
mkdir -p ~/.codex/secrets
chmod 700 ~/.codex/secrets
pbpaste > ~/.codex/secrets/groq_api_key
chmod 600 ~/.codex/secrets/groq_api_key
```

If the user accidentally pastes the key into chat, logs, screenshots, or a repo
file, tell them to revoke it in Groq Console and create a fresh key. Never write
the real key into this skill, LazyPack, Obsidian, Git, or project documentation.

## Suggested Project Layout

```text
project/
├── 100_Todo/
│   ├── drafts/<video-id>/     # raw copy, working files, subtitles, transcripts
│   └── projects/<video-id>/   # final package and publishable exports
└── 200_Reference/
    └── vocabulary.md
```

The layout is recommended, not mandatory. Work with the user's existing project
structure when it already exists. In initialized four-box projects, do not
create project-root `working/`, `output/`, or `assets/` folders; use
`100_Todo/drafts/<video-id>/` for working files and
`100_Todo/projects/<video-id>/` for final packages.

## Environment Checks

```bash
python-tools-python --version
python-tools-python "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_preferred.py" --help
ffmpeg -version
ffprobe -version
auto-editor --version
magick -version
python-tools-python -c "import elevenlabs; print('elevenlabs adapter ok')"  # 只有旁白走 ElevenLabs 才需要
bash "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/install_whisperx.sh" --check  # WhisperX route
audio-to-md-python -c "import faster_whisper; print('local whisper ok')"  # optional Item 33 route
whisper-cli --help
sensevoice-cli --help
macwhisper-cli --help
ffmpeg -hide_banner -filters | grep -E 'subtitles|drawtext'
fc-list :lang=zh-tw family | head -3   # 至少要有一個繁中字型；:lang=zh 會連簡中字型一起列
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/font_check.py"  # 印出 cjk_font=… 才算通過
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/font_widths.py"  # 量這個字型的字寬；量不到時燒字幕前的檢查會改用保守值
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_groq.py" --check-key  # 印 Groq key: ok 才算；空值或格式不對以結束代碼 5 停下
```

濾鏡檢查要同時看到 `subtitles` 與 `drawtext`。macOS 上一般的
`brew install ffmpeg` 沒有這兩個濾鏡，要用 `install_optional_video_tools.sh`
裝的 `ffmpeg-full`。字型檢查沒有輸出時，燒字幕會變方框字：安裝 Noto Sans TC，
或改交外掛 SRT。新版 macOS 的蘋方字型檔不在 `/System/Library/Fonts`，不要寫死
路徑，用 `fc-match "PingFang TC"` 確認 fontconfig 找得到即可。

The shared Auto-Editor wrapper uses the official standalone release rather than
the lagging PyPI build. If an older user-level `auto-editor` also exists, source
the Item 16 loader so the shared command directory stays first in `PATH`.

## Reproducible Repo Checklist

For a project that should be downloadable and runnable by another person:

- Keep reusable project vocabulary in `200_Reference/vocabulary.md`, one
  replacement per line, formatted as `wrong=>right` or `wrong<TAB>right`.
- Keep raw or normalized source video in the draft folder. If the original
  `.mov` is not stored, document that the reproducible source starts from the
  retained CFR file such as `input_cfr.mp4`.
- Keep final media ignored by Git unless the repo intentionally versions small
  media outputs. Text artifacts such as SRT/TXT/metadata can be committed when
  they are useful for reproducibility.
- Verify regenerated outputs with `ffprobe` for both video and audio streams
  before considering the package complete.
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_SETUP_MD_1E0E7D7B42

# video-processing-automation/references/short-video.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/references/short-video.md")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/references/short-video.md" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_SHORT_VIDEO_MD_D964795228'
# Short Highlight Video

Use this reference after a long video already has:

- `100_Todo/drafts/<video-id>/<video-id>.cut.mp4`
- `100_Todo/drafts/<video-id>/<video-id>.srt`

## 只要短片、不交長片時

上面兩個檔是「長片做完順手切短片」的前提。直播重播這類很長、只想切幾支短片的素材，
可以不剪全片、不清全片字幕：

- 直接對原片轉錄（字幕和原片在同一條時間軸），`clip_cut.py` 的 `--input-mp4`、
  `--input-srt` 都給原片那一組；挑段、三個候選、使用者選定照下面做。
- 清字與專有名詞確認只對切出來的 `short.srt` 做，步驟和長片一樣：`apply_vocab.py` 寫
  `short.vocab.srt` → 清字寫 `short.cleaned.srt` → 確認表給使用者 → `short.clean.srt`，
  再跑 `validate_srt.py --raw short.vocab.srt --clean short.clean.srt --video short.mp4`。
- 原片很長時音檔大，Groq 會先壓縮；壓完仍超過上限就改走本機 WhisperX（再不行 faster-whisper）。

## 完整教學片段（不是短影音）

使用者指定「把講某個主題的那一整段抽出來」，長度超過兩分鐘、要當獨立影片上架時，切法
照下面〈Cutting〉，但不套短片的規則：不設 120 秒上限（`clip_cut.py --max-duration` 給實際
長度或用剪輯清單的 `limit_seconds`）、不加 `#Shorts`、說明與章節照長片的 metadata 寫，交付
自檢用長片那份清單。中間要剪掉的直播互動（叫觀眾留言打字之類）照字幕段落邊界拿掉。

## Candidate Discovery

Scan the SRT for highlight segments. 整份字幕從頭讀到尾再挑，不要只看開頭或抽幾段，
亮點常在中後段的示範與結論裡：

| Hook type | Signal |
|---|---|
| Pain | "你還在..." / "最麻煩的是..." |
| Curiosity | "沒想到..." / "其實..." |
| Promise | "三步驟..." / "幾分鐘..." / "一鍵..." |
| Reveal | "結果..." / "關鍵是..." |
| Action | "你可以..." / "你只要..." |

Create 3 candidates:

- A: pain hook
- B: curiosity hook
- C: promise hook

每個候選照「開場鉤子→主體→收尾」三段配時：

| 段落 | 建議長度 | 內容 |
|---|---|---|
| 開場鉤子 | 5 秒內 | 一句話丟出痛點、反差或承諾，前面不留空白 |
| 主體 | 約 45–100 秒，3–6 個字幕段落（最多 8） | 支撐鉤子的說明或示範，段與段之間要接得上 |
| 收尾 | 5–15 秒 | 結論或行動呼籲，例如看完整影片 |

整支先以 60 秒為目標，上限 120 秒。每個切點都對齊字幕段落的起訖，
`shorts-candidates.md` 寫出三版的時間碼、每段文字與預估總長。

Write `100_Todo/drafts/<video-id>/shorts-candidates.md` and pause for the user to choose
A/B/C, ask for new candidates, or provide direct timecodes. 非互動執行時寫完
檔案就停，說明請使用者在檔案裡標記 A／B／C 或填入自訂時間碼。

## Cutting

使用者選定候選後，把要留的片段寫成 `short-tmp/edit-plan.json`，照
`references/edit-plan.md` 檢查、依目標長度排段、需要時出回饋頁，再用
`clip_cut.py --plan` 剪。使用者直接給時間碼、只有兩三段時，才用下面的 `--segments`：

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/clip_cut.py" \
  --input-mp4 "100_Todo/drafts/<video-id>/<video-id>.cut.mp4" \
  --input-srt "100_Todo/drafts/<video-id>/<video-id>.srt" \
  --segments "00:00:08.500-00:00:13.200,00:00:45.100-00:01:30.800" \
  --out-dir "100_Todo/drafts/<video-id>/short-tmp/"
```

Default max duration is 120 seconds. YouTube Shorts 自 2024-10 起可到 3 分鐘；
使用者要走 Shorts 時，長度照平台當下的規定，上傳前確認。

- 段落預設依時間排序再接起來。要做「先放結論」的倒敘開頭，加 `--keep-order`，
  影片和字幕都照 `--segments` 寫的順序接。
- 每段頭尾的聲音預設淡入淡出 0.03 秒，接點才不會「啪」一聲；確定要硬切才加
  `--audio-fade 0`。
- 要同時切出好幾個候選給人挑時，每個候選用不同的 `--out-dir`：輸出檔名固定是 `short.mp4`，同一個資料夾會互相覆蓋。

## 9:16 直式版（使用者明確要求才做）

預設交付原比例。使用者要直式版時，順序是：切片段 → 字幕安全區檢查 → 燒字幕 →
轉直式。字幕跟著前景畫面一起縮放，不必重燒。

順序維持先燒再轉，不改成先轉再燒：轉直式用的是模糊背景填充，前景整張縮進畫布、
沒有裁切，燒在前景上的字幕不會被切掉；先轉再燒的話，字幕的字級與邊距要另外為直式
畫布重調，等於多一套樣式。剩下的風險是字幕縮進畫布後落在平台介面蓋住的範圍，所以
燒之前先算一次：

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/subtitle_layout.py" \
  vertical-check "100_Todo/drafts/<video-id>/short-tmp/short.mp4" \
  "100_Todo/drafts/<video-id>/short-tmp/short.srt"
```

- 安全區預設是 1080×1920 上 x 120–888、y 288–1248，其中 y 840 以下右緣縮到 780（TikTok 的
  按鈕欄在那裡變寬；和 `hyperframes` 的 `references/types/vertical.md` 同一組數字），其他畫布
  尺寸照比例換算。字幕只要有一部分低於 y 840 就用 780；預設邊距下，橫片轉直式的
  字幕都屬於這種。
- 範圍不同時用 `--safe 左,上,右,下` 指定，整塊用同一個範圍。確定不投 TikTok、只投 Reels 或
  Shorts 時，給 `--safe 120,288,888,1248`，一行可以多放幾個字。
- 結束代碼 3 代表有字幕會被蓋到，訊息會列出段號與超出哪一邊，並給兩個調整方向：
  每行最多幾個全形字（太寬就把那幾段拆短）、`--margin-v` 至少多少（下緣太低就在燒字幕
  時把字往上移）。改完重跑到通過再燒；燒字幕改了 `--font-size`／`--margin-v`，這裡也
  給同樣的值。
- 16:9 的片子用預設樣式與蘋方，一行約 15 個全形字以內通常會過（字比較寬的字型放得更少，
  黑體-繁約 11 個，以檢查印出來的數字為準；不投 TikTok、照上面放寬時約 22 與 16 個）；
  接近方形的來源，字幕下緣容易掉到安全區下面。
- 位置是估算的：字寬用這次要燒的字型在本機實量（`--font-name` 和燒字幕時給同一個值，
  不給就找燒錄腳本預設的字型；量不到時改用保守值並印警告，細節見
  `references/audio-subtitle.md`〈字寬依字型實量〉）。通過之後仍要照下面〈Checks〉抽一張
  直式畫面看。
- 英文大寫與 W、M 這類寬字估得比小寫寬；沒有空白的一長串半形字（網址之類）不會折行，
  太長會直接判成超出。

檢查通過後燒字幕，產生中間檔 `short_subtitled.mp4`（只給下一步轉直式用，不交付）。
`--font-size`、`--margin-v` 有調整的話，和上面檢查時給的值要一樣：

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/burn_subtitles_ffmpeg.py" \
  "100_Todo/drafts/<video-id>/short-tmp/short.mp4" \
  "100_Todo/drafts/<video-id>/short-tmp/short.srt" \
  --out "100_Todo/drafts/<video-id>/short-tmp/short_subtitled.mp4"
```

燒完打開它印出的 `short.burn-check.png` 確認沒有方框字，再轉直式。`--background` 給燒字幕
之前的 `short.mp4`，模糊背景才會取自沒有字幕的畫面：

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/make_vertical.py" \
  "100_Todo/drafts/<video-id>/short-tmp/short_subtitled.mp4" \
  --background "100_Todo/drafts/<video-id>/short-tmp/short.mp4" \
  --out "100_Todo/drafts/<video-id>/short-tmp/short_9x16.mp4"
```

做法是模糊背景填充：原畫面等比縮進 1080×1920、完整保留（螢幕示範的介面
不會被裁掉），上下空白用同一畫面放大模糊後補滿。腳本會驗證輸出尺寸與時長，
先寫本機暫存檔再複製到 `--out`。

不給 `--background` 時背景取自輸入本身，燒上去的字會跟著放大，模糊之後仍認得出來；腳本會印
一行 WARN，但照樣轉完（輸入本來就沒有字幕時這樣用沒問題）。背景影片不存在、沒有影像軌、
畫面尺寸不同、畫面長度差超過 0.5 秒，或和輸入是同一個檔，都以代碼 2 停下、不寫檔。`--out` 是資料夾，
或其實就是輸入、背景影片（只差大小寫、硬連結都認得出來）時也一樣。

## Short Metadata

Short metadata differs from long-form metadata:

- short description under 150 Chinese characters when possible，主要關鍵字放在
  前 50 字內（Shorts 畫面上看得到的只有開頭幾行）；
- include `#Shorts` where relevant;
- provide compact IG Reels / TikTok / Threads copy;
- include a copyable tag list ending with `Shorts,短影片`;
- 片中或字卡說「完整版看留言／說明欄」時，提醒使用者在短片留言置頂長片連結；
- confirm title length, subtitles, cover, and publishing slot.

## Checks

- Timecodes must align to the cut video, not the raw video.
- Avoid cutting in the middle of a sentence.
- **每個切點都看一下該段的第一個字**：上一句的尾字常會殘留在下一段開頭（例如
  多出一個「上」「度」）。有殘字就把那段起點往後推約 0.3 秒，用新的
  `--segments` 重跑 `clip_cut.py`（`short.srt` 會依新起點重算時間），再打開
  `short.srt` 把該段開頭殘留的字刪掉，讓字幕和畫面一致；推完重新量總長。
- Keep 3-6 segments; too many fragments feel incoherent.
- 長片字幕事後又改字（使用者確認了存疑詞、或發現錯字）時，切自那幾段的短片字幕與純文字也要
  一起改，改完各自重跑 `validate_srt.py`；回報時列出改了哪幾支。
- Verify output duration with `ffprobe`.
- 直式版燒字幕前跑過 `subtitle_layout.py vertical-check` 且通過；轉完再實際抽一張
  畫面看，確認前景完整、字幕沒有被切到，也沒有落在平台介面會蓋住的位置，上下的模糊背景裡
  沒有放大的字幕殘影（挑有字幕的時間點抽；有殘影就是漏了 `--background`）。
- 不做 16:9 燒字幕版、不加結尾字卡（Arry 2026-11-28 決定）：短片交付原比例的
  乾淨版加外掛 SRT。要 9:16 時先燒的字幕版只是中間檔，留在 `short-tmp/`，不放進
  交付資料夾。交付前照 SKILL.md 第 8 步的短片清單逐項確認。
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_SHORT_VIDEO_MD_D964795228

# video-processing-automation/references/smart-cut.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/references/smart-cut.md")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/references/smart-cut.md" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_SMART_CUT_MD_CF9770A7B5'
# Smart Cut

Use smart cut when the user wants silence removal, talking-head cleanup, or a
first-pass edit before subtitle generation.

## Principle

Cut the raw video first, then transcribe the cut video. If subtitles are made
from the raw video before cutting, timestamps will no longer align.

## 幀率與串流順序

`smart_cut.py` 先用 ffprobe 檢查畫格時間戳、平均／名義幀率與視訊流索引。
只有可變幀率或視訊不在第一個 stream 時才建立 CFR 暫存檔，避免不必要轉碼。

- **可變幀率怎麼判斷**：`avg_frame_rate` 與 `r_frame_rate` 用 `Fraction` 精確
  比對，只要不相等就算可變幀率，不設容差；畫格間隔忽大忽小也算，兩者任一成立
  就先轉固定幀率。曾有螢幕錄影的平均幀率約 29.99999、名義 30，用 0.01 的容差
  比對就漏判，auto-editor 剪到中段開始只剩聲音、畫面全黑。螢幕錄影幾乎都會
  觸發這條，多一次全片重編碼比較慢，這是刻意的取捨，不要為了省時間放寬。
- **目標幀率**：兩個值相差 1% 以內取名義幀率（30.0001 對 30 就轉 30），差更多
  取平均幀率，不寫死 30 fps；需要指定時加 `--cfr-fps 24000/1001`。
- **`--force-cfr`**：不管偵測結果，一律先轉固定幀率再剪。給了 `--cfr-fps` 也
  一律轉。黑畫面閘門擋下時，第一步就是加 `--force-cfr` 重跑。

正規化明確先映射 video、再映射 audio，並將音訊編為 AAC 以兼容 MP4。

暫存檔由系統建立唯一資料夾並於成功或失敗後清理。來源保留不動；探測、
幀率或轉檔失敗時不啟動 auto-editor，也不把原始 VFR 當作成功的備援輸入。

**暫存位置不要指到雲端同步資料夾**：預設用系統暫存區。只有系統碟空間不夠時才
加 `--temp-dir`，而且要指到另一顆本機磁碟；指到 Google Drive、iCloud、
Dropbox、OneDrive 這類同步資料夾，「先寫本機再複製」的保護就沒了，同步程式
可能在寫入途中把檔案搬走或只留半個。腳本看到路徑裡有 `Library/CloudStorage`、
`Library/Mobile Documents` 或這些同步資料夾名稱時會拒絕執行。

**沒有音軌就停**：剪之前先查來源有沒有音訊串流。沒有就印出原因、以結束代碼 4
結束，不啟動 auto-editor：去靜音是靠聲音判斷哪裡沒人講話，沒聲音的素材改用
手動剪接。

## 先試剪再剪全片

整支長片直接用錯參數重剪很花時間，所以預設先試剪：

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/smart_cut.py" \
  "raw/<video-id>/input.mp4" \
  --out "100_Todo/drafts/<video-id>/<video-id>.cut.mp4" --trial
```

- 從全片約三分之一處切 45 秒（`--trial-start`、`--trial-seconds` 可改），
  套用同一組參數剪好，寫到 `<video-id>.cut.trial.mp4`。
- 請使用者試聽：字尾被吃掉就降 `--threshold` 或加大 `--margin`；停頓太鬆就
  反過來調。確認後拿掉 `--trial` 剪全片。
- 使用者明說「照預設直接跑完」才略過試剪。非互動執行時剪完樣本就停，
  回報樣本位置與要確認的參數。

## 交付保護

- **先寫本機、再複製**：auto-editor 的輸出先放在系統暫存資料夾，確認有畫面、
  有聲音（原片有的話）、時長不比來源長，才用 `shutil.copy2` 複製到 `--out`
  並核對檔案大小。`--out` 常在 Google Drive 同步資料夾，讓外部程式直接寫入
  曾經造成檔案不完整或消失。
- **黑畫面檢查**：剪完用 ffmpeg `blackdetect` 掃整支輸出（預設最短 0.05 秒，
  `--black-min-duration` 可調）。有黑段就印出時間、結束代碼 3、**不寫入**
  `--out`。錯誤訊息會提示下一步：還沒轉固定幀率的，先加 `--force-cfr` 重跑；
  已經轉過仍有黑段，再檢查原片那幾段，確認原片本來就有黑畫面才加
  `--allow-black`。
- 時長以 `HH:MM:SS` 顯示，超過一小時也不會印成「78:30」這種分鐘數。
- **檔案太大不好傳時另壓分享版**，原檔留著當母帶：
  `ffmpeg -i <剪好的檔> -c:v libx264 -crf 23 -preset medium -c:a aac -b:a 160k -movflags +faststart <名稱>_share.mp4`。

**素材要先完整落地**：剛從網路或另一台電腦下載、剛複製進雲端同步資料夾的大檔，先等下載或
同步完成（檔案大小隔幾秒不再變、`probe_media.py` 量到的片長和來源一致）再剪；長時間下載先存
本機資料夾，完成後再搬進專案，免得同步程式在寫入途中搬走半個檔。

## Default Command

```bash
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/smart_cut.py" \
  "raw/<video-id>/input.mp4" \
  --out "100_Todo/drafts/<video-id>/<video-id>.cut.mp4"
```

When the only retained source is already normalized CFR, for example
`100_Todo/drafts/<video-id>/input_cfr.mp4`, reuse that file as the smart-cut
input instead of looking for the original `.mov`. Record this in the project
cockpit so future runs know the reproducible starting point.

## Parameters

| Parameter | Default | Use |
|---|---:|---|
| `--threshold` | `0.04` | Audio volume threshold; higher cuts more |
| `--margin` | `0.2s` | Keep buffer around speech |
| `--cfr-fps` | 1% 內取名義幀率，否則取平均 | 指定固定幀率前處理的目標；有給就一律先轉 |
| `--force-cfr` | 關 | 不管偵測結果一律先轉固定幀率（黑畫面閘門擋下時加這個重跑） |
| `--temp-dir` | 系統暫存區 | 只在系統碟空間不夠時指到另一顆本機磁碟；雲端同步資料夾會被拒絕 |
| `--trial` | 關 | 只剪一段樣本給人試聽 |
| `--trial-seconds` | `45` | 試剪樣本長度 |
| `--trial-start` | 全片約 1/3 | 試剪起點秒數 |
| `--allow-black` | 關 | 確認原片本來有黑畫面時才放行 |
| `--black-min-duration` | `0.05` | 判定黑段的最短秒數 |
| `--keep 開始-結束` | 無 | 這段一律保留不剪（片頭片尾配樂、純音樂段）；可重複，秒數或 `HH:MM:SS`（負數、`nan`、`inf` 會被擋下）；試剪時自動換算成樣本裡的時間 |

Tuning:

- More pauses but natural speaking: `--margin 0.3s`
- Noisy room: raise threshold toward `0.06`
- Over-cut speech: lower threshold toward `0.03` or increase margin

## Checks

- Confirm `ffmpeg` and `ffprobe` are available.
- Confirm `auto-editor --version` resolves to the shared maintained release,
  not an older user-level Python installation.
- Confirm the output duration is shorter but still natural.
- **剪掉超過一半要先查證**：腳本會印 `[CHECK]`。比例高不一定是剪過頭，原片可能本來就有
  很多示範等待或換場空檔；也可能是門檻太高把小聲的字吃掉。先試聽開頭、中段、結尾，轉錄後
  算每分鐘字數，和這位講者其他片子比（同一人語速通常很穩定），句子完整、語速正常才往下。
  背景噪音高時 `silencedetect` 可能一段靜音都找不到，不能拿它來判斷，改用語速。
- 使用者已經自己剪好、不要去靜音時不跑這支：把定稿複製成 `<video-id>.cut.mp4` 照常往下，
  轉字幕一定要在影片不會再動之後。
- Confirm the output still has both video and audio streams:
  `ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,duration <file>`.
- Listen to the first 20-30 seconds before continuing to transcription when the
  source is noisy or has music.
- 來源沒有音軌時不要跑去靜音（auto-editor 靠聲音判斷），腳本會以結束代碼 4 停下；auto-editor 失敗時先查暫存資料夾所在磁碟的空間。
- 片頭片尾配樂、沒有人聲的純音樂段比較小聲時，會被當成安靜段剪掉：試剪時特別聽這幾段，要留就加 `--keep 開始-結束`。
- `smart_cut.py` 沒有回報黑段；有黑段時先加 `--force-cfr` 重跑，仍有黑段再查原片，不要直接加 `--allow-black` 重跑。
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_SMART_CUT_MD_CF9770A7B5

# video-processing-automation/references/source-adaptation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/references/source-adaptation.md")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/references/source-adaptation.md" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40'
# Source Adaptation

Detailed provenance and comparison commits are maintained in the private
upstream registry rather than the portable package. 改寫自 MIT 上游的腳本與授權全文
見技能根目錄的 `NOTICE.md`、`LICENSE`（2026-12-14 補上；之前少了這兩個檔）。

## Kept

- Raw video to YouTube-ready package workflow.
- Smart cut via auto-editor.
- Groq Whisper transcription with word-level timestamps.
- SRT resegmentation, vocabulary replacement, validation, and TXT export.
- Title-selection pause before final output packaging.
- Short highlight workflow with 3 candidate hooks.
- Cover prompt workflow and metadata structure.
- 2026-10-23 refresh: resegment orphan sentence tails, align subtitle
  boundaries with detected silence, and apply vocabulary corrections across
  adjacent subtitle blocks without changing SRT structure.

## Removed

- Source-tool-specific agent files and folders.
- Source-tool-specific skill routing and command paths.
- Personal channel identity, persona images, sample outputs, and project handoff
  state.
- Source repository scripts that require a non-portable local image-generation
  route.
- Any instruction to depend on another agent's configuration or files.
- Channel-specific vocabulary（含原本內建在 `apply_vocab.py` 的頻道專用誤聽詞，
  改成空清單＋`references/vocabulary.example.md`）and source-specific branding.
- 直式版不是預設步驟。上游的直式版其實不裁切內容，而是模糊背景填充；本 skill
  以 `make_vertical.py` 自行實作同一做法，只在使用者明確要求時使用。
- 不照上游：短片的 16:9 燒字幕版與結尾字卡都不做（Arry 2026-11-28 決定）。短片
  交付原比例乾淨版加外掛 SRT；9:16 版要先燒字幕，那份只是中間檔。

The local adaptation retains project-local vocabulary files; it does not import
the source repository's channel terms. 靜音留白原本是選用，2026-11-28 起照上游
每次都帶（Arry 決定）：路由器預設把轉錄的輸入檔當 `--audio` 傳給
`resegment.py`，只有加 `--no-silence-align` 才關掉。

2026-11-27 補強（依上游流程比對後以自己的寫法實作）：剪輯先寫本機再複製、
`blackdetect` 黑畫面閘門、45 秒試剪、`HH:MM:SS` 時長、Groq 超量改走本機與
`--prompt-file`、詞彙防重複替換與跨段英文提示、清字規則與專有名詞必要關卡、
fontconfig 找字型與方框字檢查、封面與 metadata 規則、非互動執行停點。

2026-11-28 補齊（同樣以自己的寫法實作）：可變幀率改成 `Fraction` 精確比對並加
`--force-cfr`、沒有音軌就停、`--temp-dir` 拒絕雲端同步資料夾、短片先寫本機再
複製、Groq 429／5xx 分開回報、轉錄預設帶 `--audio` 靜音留白、語意切段補顯示時間、
英文發語詞、專有名詞確認表的「全部無誤」欄、清字另存 `cleaned.srt` 不被覆寫、
第 2 步只收一支輸入並回報片長規格、交付自檢清單、短片切點殘字檢查、說明三段式與
貼文排版、英文字數換算、詞彙替換分大小寫、直播素材刪段順序、人物照上雲端先告知。

2026-12-12 新增（參考外部教材想解決的問題，程式與文件全部自己寫）：剪輯清單
`edit-plan.json` 與 `edit_plan.py`（檢查、依目標長度排段）、離線回饋頁與套回
（`plan_review.py`）、`clip_cut.py --plan`、算進旋轉的規格回報（`probe_media.py`）、
燒字幕前的超出畫面閘門與轉直式前的字幕安全區檢查（`subtitle_layout.py`）、本機聽寫
`--fresh-context` 開關（預設不開）。不跟的部分：本機聽寫優先、直式一律置中裁切、
它自己的字幕繪製與預覽伺服器。

2026-12-14 補齊（上游四個 repo 沒有新 commit，逐條核對流程有沒有真的執行）：靜音留白
原本只會修剪顯示延長的部分，正常流程裡從來不改時間碼，改成上游 2026-08-25 修正後的做法
（下一段等聲音回來才出現、結束時間不往前縮），另加「靜音不能蓋過下一段第一個字」的保護；
`validate_srt.py --video` 擋下對原片轉錄的字幕；英文規則改到更長英文字時列出來；確認表自動
標出重複段與稀疏段；`srt_to_txt.py` 段落過長提醒補標點；`smart_cut.py` 剪掉超過一半要查證；
`semantic_subtitles.py --dump` 附停頓記號；Groq key 檔誤寫成 `GROQ_API_KEY=…` 也能讀、HTTP 400
有自己的原因字串；影片已剪好時略過去靜音、只要短片時不剪全片的分支。
同日獨立審查後修正（1.1.1）：靜音留白容許 Whisper 尾字多算 0.35 秒內（靜音大半在結束之後才算）、
片頭靜音、沒有逐字時間時不做、`semantic_subtitles.py --audio` 同一套留白、`silencedetect` 起點終點配不上
就報錯；重複段改比前 6 段（抓 A、B、A、B）、稀疏段從上一段結束算起；英文規則誤傷提示逐段判斷且數字
也算；Groq key 只取一個合法值（整段 .env、export、引號、BOM），空白換行就停、所有錯誤訊息遮成前 4 碼，
新增 `--check-key`；本機聽寫後段失敗改走 MacWhisper 時移除失敗那一輪的 words JSON；安裝腳本每個參數都
檢查、安裝本體也裝 whisper.cpp。
第二次審查後（1.1.2）：上一段的結束最多只延 0.35 秒（背景音樂不再讓字幕掛到音樂結束）、同一交界
好幾段靜音逐段看；key 先處理引號（引號後面只能接 `#` 註解），沒有引號才去行尾註解，只收英數底線連字號點；讀 HTTP 錯誤內容斷線時照狀態碼
判斷；`GPT-4o`、`Node.js` 這種連字號點號名稱也提示；`--check` 不把自己的 whisper-cli 轉接當成已安裝；
本機後段失敗的原因字串不再寫成聽寫失敗；silencedetect 接受科學記號。
第三次驗證後（1.1.3）：`whisper-cli` 用 `-ef` 比對、沿 PATH 逐一找；Groq key 一定要 `gsk_` 開頭（別家服務的 key 不送出）；後段被訊號結束時結束碼記成 128＋訊號；以 `-`／`.` 起訖的詞彙規則也檢查誤傷；只認 silencedetect 自己的輸出行；找不到靜音時建議的門檻改成目前門檻＋5 dB；五支腳本補 `from __future__ import annotations`，macOS 內建 Python 3.9 也能啟動；`transcribe_preferred.py` 開跑時把上一次的逐字 JSON 改名成 `.prev.json` 留著，不刪；`validate_srt.py`、`resegment.py` 找不到輸入檔時印說明不印 traceback。
2026-12-14 晚上（Arry 指示修完當天所有問題，1.1.5）：實際跑 `install_optional_video_tools.sh --check` 重現，python-tools `bin` 裡的轉接指令壞掉（指到不存在的程式、沒有執行權限、整個不見）時仍回報 0 missing；改成逐一檢查安裝步驟會寫的五個轉接，壞掉或該有卻沒有都算缺（程式沒裝的轉接不算），轉接指到自己也算壞；ffmpeg-full 與 MacWhisper 的位置可用 `FFMPEG_FULL_BIN`、`MACWHISPER_MW` 覆寫以便測試。`mask_key` 對 8 個字元以下的值整串遮成星號並註明長度，不再露出前 4 碼（以前 4 個字元以下的值等於整串露出）。本機後段失敗刪 words JSON 改走 MacWhisper 的做法維持不變。同一晚再補（片頭接精華時字幕整段錯位、`--video` 只看片尾擋不下來）：新增 `shift_srt.py`（整段移幾秒另存新檔，`--prepend` 把片頭自己的字幕放在最前面）；`validate_srt.py` 加 `--intro <秒>`，第一段早於片頭結束就不通過；最後一段之後還有超過 25 秒的影片時印 WARN（YouTube 片尾畫面最長 20 秒加約 5 秒收尾，一般片尾不會誤報），不改結束代碼。獨立審查後（1 中 8 低）：`shift_srt.py` 用 `edit_plan.same_file` 擋下大小寫不同或硬連結的同一個檔、沒有字幕或移完超過 99 小時或寫不了檔都以 2 停下、片頭字幕超出 0.05 秒內的截到片頭結束（併好的檔才驗得過，文件補「併好之後不帶 `--intro` 再驗一次」）；`validate_srt.py` 給了 `--intro` 就不印片尾 WARN，兩支都補腳本資料夾的 `sys.path`，`python3 -I` 也能跑；`--check` 先檢查 ffmpeg 轉接，壞了就不跑濾鏡檢查（轉接指到自己或互指時不再卡住），轉接或目標不是一般檔案、空檔或沒有 `exec` 行、指到自己或別的轉接都算 broken，`write_wrappers` 不寫指到自己的轉接、改成寫好再搬進去（不會透過連結蓋掉真程式）；Groq key 少於 20 個字元不收（真的 key 是 56 個）；`setup.md` 的 missing／broken 說法照實際輸出改；`test_review_fixes.py`、`test_edit_plan_review.py` 改成 macOS 內建 Python 3.9 也能跑。第二輪審查後（1 中 7 低）：轉接位置本身是連結時不再被當成自己的轉接（會被換成正常轉接）；寫轉接先寫暫存檔、位置上的連結（含指到資料夾的）先拿掉再搬進去，搬不進去就刪暫存、說明、繼續寫其他的，最後結束碼非 0，權限固定 755；程式路徑含 `$`、反引號、反斜線、引號時不寫轉接，`--check` 也判 broken（`exec` 行要完全照寫出來的格式）；轉接要指到安裝步驟會用的那支程式；濾鏡檢查最多等 `VIDEO_TOOLS_CHECK_TIMEOUT`（預設 20）秒，用 bash 看門程式送 SIGKILL（macOS 沒有 `timeout`，bash 會擋掉 perl 的 alarm）；Groq key 改成 `gsk_` 後至少 16 個英數，並擋 6 個字母以上的範例詞（your、here 這種短詞會誤擋真的 key，不單獨比）；`--intro 0` 視同沒給，片尾 WARN 照常。第三輪審查後：濾鏡檢查的看門程式改成整個行程群組一起結束（`set -m`，開子行程或不用 exec 自我呼叫的程式也不會留下孤兒卡住）；`VIDEO_TOOLS_CHECK_TIMEOUT` 只收 1 以上的整數，其他值警告後用 20；轉接位置是真程式的硬連結時不再當成自己的轉接（只有有 exec 行的一般檔才算）；`find_whisper_cli` 改比資料夾，轉接連到真程式時仍找得到，安裝步驟找不到 whisper-cli 時結束碼改為非 0；`validate_srt.py --intro` 的訊息提醒已併入片頭字幕的檔不要帶 `--intro`、不要再位移；`shift_srt.py --prepend` 的容許值改成 0.25 秒（剪接重新編碼的誤差，`--intro-tolerance` 可調），超過時寫明片頭字幕比片頭長多少、怎麼處理。

2026-12-16（1.2.1）：用假素材實跑「燒字幕 → 轉直式」找到兩個自己的錯並修正。安全區檢查漏了
TikTok 在 y 840 以下較窄的右緣，改成上下兩段；`make_vertical.py` 的模糊背景會帶著放大的字幕，
加 `--background` 讓背景取自沒燒字幕的那支（沒給只印 WARN，不改結束代碼）。另外參考外部教材的
想法，剪輯清單多一個選填的 `overall_advice`，顯示在回饋頁最上面。

## Codex Adaptation

- The global skill name is `video-processing-automation`.
- The skill uses `{{SYNC_ROOT}}/skills` as the shared source, with native Codex, Claude, and AntiGravity entrypoints managed by Item 16.
- Cover images default to Codex image generation or user-supplied assets.
- Project-specific vocabulary, persona references, and brand guides are treated
  as project inputs instead of global defaults.
- Cloud transcription must be confirmed when privacy matters.
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40

# video-processing-automation/references/stt-route-guide.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/references/stt-route-guide.md")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/references/stt-route-guide.md" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_STT_ROUTE_GUIDE_MD_34B007D358'
# 語音轉文字路線說明

## 先釐清名稱

- **Whisper** 是 OpenAI 發布的語音辨識模型家族。
- **CLI** 是 command-line interface，意思是從終端機下指令；它不是另一個
  語音模型。
- 官方 Python **openai-whisper** 來自 OpenAI 的 `openai/whisper`；
  **faster-whisper** 來自 SYSTRAN 的 `SYSTRAN/faster-whisper`；
  **whisper.cpp** 來自 `ggml-org/whisper.cpp`。後兩者都是在本機執行
  Whisper 模型的替代引擎，可使用同系列模型，但程式、模型格式、速度與
  記憶體需求不同。
- **MacWhisper** 是包裝 Whisper 的 macOS 應用程式；已實測可使用
  內建 `mw` CLI，但每次升級或不同授權都需先跑 `mw --help`
  驗證，不由工作流猜測。
- **SenseVoice** 不是 Whisper。它是另一套語音理解模型，除了轉文字，也能
  判斷語言、情緒，以及音樂、笑聲、掌聲、咳嗽等聲音事件。
- **Groq Whisper** 是 Groq 雲端 API 執行的 Whisper，不是 xAI 的 Grok。

## 本工作流的保留路線

| 路線 | 主要輸出 | 優勢 | 限制 | 定位 |
| --- | --- | --- | --- | --- |
| Groq Whisper | JSON／SRT pipeline | 雲端速度快，可取得 word + segment timestamps | 音訊會上傳且受 API 價格／額度影響；免費方案每小時只有 1,800 秒音訊 | 正式轉錄第一順位 |
| WhisperX `large-v3-turbo` | word JSON（wav2vec2 逐字對齊）＋SRT；可加說話者 | Apple 晶片用 MPS 約 21 倍速、字錯率最低一級；同一次可做說話者分辨 | 共用 runtime 約 1 GB，第一次另下載中文對齊模型約 1.2 GB；說話者分辨要 Hugging Face token | Groq 無法使用或 local-only 時的第一備援；兩位以上說話者直接用它 |
| faster-whisper `large-v3-turbo` | SRT | 分段與時間碼適合正式字幕；沿用既有 audio-to-md runtime | 只用 CPU，約 4 倍速 | WhisperX 也失敗時的第二備援 |
| whisper.cpp `large-v3-turbo-q5_0` | SRT | Apple Silicon Metal 加速、啟動快、模型較小 | q5 量化可能有輕微精度損失 | 明確要求快速預覽時使用 |
| SenseVoice Small q8 | TXT + 語言／情緒／事件標籤 | 中文、粵語快，能做 Whisper 沒有的語音理解 | 目前 pinned native runtime 沒有可用的 SRT 時間碼 | 中文校對與內容分析 |
| MacWhisper | SRT／多種匯出 | GUI 與目前可用的 `mw` CLI | 授權依安裝狀態；本次時間碼需額外驗證 | Whisper 路線最後選項 |

官方 Python `openai-whisper` 經 2026-07-29 實裝與同場測試後沒有保留。
CPU 版與 faster-whisper 在三段測試音訊的文字幾乎相同，但轉錄明顯更慢；
MPS 版另有逐字時間碼失敗、英文空白與混合語言退化問題。它還會增加約
492 MiB PyTorch runtime 與另一份 1.507 GiB 模型，因此由 faster-whisper
取代，不列入正式或備援路線。

## 2026-07-29 官方版替代性實測

測試環境為 MacBook Air M2、8 GB。固定使用三段 macOS `say` 產生的清晰
語音：繁中 11.35 秒、英文 11.40 秒、中英混合 12.56 秒。除自動語言測試
外，正式準確率比較固定繁中／英文語言碼；全部 Whisper 路線使用
`large-v3-turbo` 系列，whisper.cpp 使用 q5_0 量化。繁中先以 OpenCC
轉為台灣繁體再算 CER；英文算 WER；混合語言另檢查五組英文專有詞。

| 路線 | 繁中 CER／耗時 | 英文 WER／耗時 | 混合 CER／英文詞／耗時 | 本機模型大小 |
| --- | ---: | ---: | ---: | ---: |
| Groq `whisper-large-v3-turbo` | 0%／0.93 秒 | 0%／0.68 秒 | 16.2%／80%／0.90 秒 | 0 |
| whisper.cpp q5_0 | 0%／3.43 秒 | 0%／2.39 秒 | 16.2%／80%／2.49 秒 | 0.535 GiB |
| MacWhisper WhisperKit large-v3 | 0%／7.54 秒 | 0%／2.11 秒 | 16.2%／80%／2.27 秒 | 1.511 GiB |
| faster-whisper CPU int8 | 0%／7.27 秒 | 0%／6.82 秒 | 16.2%／80%／7.07 秒 | 1.507 GiB |
| OpenAI 20250625 CPU | 0%／48.31 秒 | 0%／15.90 秒 | 16.2%／80%／21.51 秒 | 1.507 GiB |
| OpenAI 20250625 MPS | 0%／72.50 秒 | 100%／61.55 秒 | 113.2%／0%／77.41 秒 | 1.507 GiB |

完整跑完三段的牆鐘時間（含每次程式啟動與一次模型載入）為：Groq
2.61 秒、whisper.cpp 8.36 秒、MacWhisper 11.96 秒、faster-whisper
25.10 秒、官方 CPU 112.81 秒、官方 MPS 330.41 秒。官方模型首次
下載加載入為 61.88 秒，檔案 1,617,941,637 bytes，SHA-256
`aff26ae408abcba5fbf8813c21e62b0941638c5f6eebfb145be0c9839262a19a`，
與官方下載 URL 內的雜湊一致。

這組乾淨語料中，五條可用 Whisper 路線的文字結果實際上幾乎相同：

- 純繁中經繁體轉換後全對，但所有 Whisper 原始輸出都是簡體，不能省略
  OpenCC 或人工校對。
- 純英文全對。
- 混合語言共同把 `OpenAI Whisper` 聽成 `OpenEye Whisper`，並把中文
  日期轉成阿拉伯數字；五組英文詞命中四組。
- MacWhisper 的混合語言 SRT 再次出現 2.18 秒可疑空隙，內容正確不代表
  時間碼可直接交付。

自動語言判斷也以同一組音訊驗證：

- 官方 CPU：繁中判為 `zh` 99.83%，英文判為 `en` 99.97%；但模型載入
  26.39 秒，兩次判斷另花 9.52／3.17 秒。
- faster-whisper：繁中判為 `zh` 99.85%，英文判為 `en` 99.97%；載入
  2.88 秒，兩次判斷花 5.60／6.00 秒。
- whisper.cpp：`auto` 判繁中為 `zh` 99.85%、英文為 `en` 99.98%，
  且文字維持同樣準確。
- MacWhisper 與 Groq 的 `auto` 模式在三段音訊都轉錄正確；目前 adapter
  不把語言信心值寫入結果。

模型與本機占用補充：

- faster-whisper 模型 1,617,884,929 bytes（1.507 GiB）；既有共享
  `audio-to-md` venv 共約 231 MiB。
- whisper.cpp q5_0 模型 574,041,195 bytes（0.535 GiB）；Homebrew
  `whisper-cpp` 1.9.1 formula 約 8.2 MiB。
- MacWhisper WhisperKit 模型 1,622,295,995 bytes（1.511 GiB）；
  MacWhisper app 約 135 MiB。
- SenseVoice q8 模型 254,208,320 bytes（242.4 MiB），但它不是 Whisper，
  也不參與上表的 SRT 準確率排名。
- Groq 模型在雲端，本機模型占用為 0；代價是上傳音訊與 API 額度／費用。

本次的 CER／WER 是固定乾淨合成語料結果，不是對所有真人口音、噪音、
多人重疊或專有名詞的保證。正式選型仍應再取一段使用者自己的真人素材做回歸測試。

## 2026-07-28 本機 smoke comparison

測試環境為 MacBook Air M2、8 GB；輸入是 macOS `say` 產生的 20.7 秒
台灣中文清晰語音。結果只用來驗證本機執行特性，不代表所有真人、環境噪音與
專有名詞的通用準確率：

| 路線 | 耗時 | 觀察 |
| --- | ---: | --- |
| Groq Whisper API | 1.09 秒 | 繁中完整，2 個原始段落、69 個 word timestamps；既有 `resegment.py` 產出 6 段合理 SRT；音訊會上傳 |
| SenseVoice | 2.09 秒 | 中文與標點完整，並輸出 `zh`、`NEUTRAL`、`Speech` 標籤；沒有字幕時間碼 |
| whisper.cpp | 4.32–4.52 秒 | 內容正確；強制 28 字切段會拆開中文字詞，故預設保留原始長段，只作預覽 |
| MacWhisper | 冷啟動 37.80 秒；暖啟動 4.54–5.22 秒 | 內容正確但原始輸出為簡中，且本次第二段開始時間多出約 4 秒，正式使用前要驗證 |
| faster-whisper | 11.63–12.74 秒 | 內容正確，原生產生兩個合理時間段，最適合正式 SRT |

同一 Whisper 模型系列的準確率主要受模型大小、量化、音訊品質與解碼參數
影響，不應只用引擎名稱判斷。真正要回答「我的影片哪一個最好」，應取一段
有台灣口音、英文專有名詞與現場噪音的真人素材，建立人工校正稿，再比較錯字、
漏字、專有名詞、時間碼與耗時。

## 2026-12-15 真人素材實測與順序調整

一個 YouTube 字幕專案用 3 支有創作者手動字幕的影片（合計 33 分鐘）當標準答案，
四個引擎都用 large-v3-turbo、不給名詞提示：

| 引擎 | 倍速 | 字錯率 |
| --- | ---: | ---: |
| MacWhisper | 18.4× | 5.0% |
| WhisperX（Apple 晶片 MPS float16） | 21.3×（只算轉錄） | 5.1% |
| WhisperX（CPU int8） | 3.8× | 5.1% |
| faster-whisper（CPU int8） | 3.8× | 7.9% |
| Groq | 157×（單次） | 8.8% |

使用者因此把正式順序改成 Groq → WhisperX → faster-whisper → MacWhisper，並指定兩位以上
說話者時不經過 Groq，直接用 WhisperX 一次完成轉錄與說話者分辨（2026-12-15）。WhisperX
轉錄在 Apple 晶片預設走 CTranslate2 的 MPS 後端（實驗性，失敗自動改 CPU int8）；同 3 支影片
MPS 與 CPU 的字錯率相同（5.06% 對 5.08%），速度快約 5.6 倍。

## 選擇規則

1. 正式轉錄一律先用 Groq Whisper；既有使用者／專案雲端上傳同意可沿用，
   沒有既有決定時只確認一次。路由器自己不會問：有 audio-to-md 的常駐同意檔
   （`~/.codex/audio-to-md/cloud-upload-approved`）或 `STT_ALLOW_CLOUD=1` 時，不加任何旗標就直接上傳；
   不能上傳的素材一律加 `--local-only`。
2. Groq 因缺少或無效 key、API／網路／額度／模型／上傳失敗而無法使用，
   或素材明確要求 local-only（`--local-only`）時，立即改用 WhisperX；
   WhisperX 不能用（runtime 沒裝、對齊模型沒有這個語言、轉錄失敗）再改
   faster-whisper，最後才是 MacWhisper。結果都會轉繁中；不要反覆重試 Groq。
   斷網時 WhisperX 自動改用本機快取的模型（`HF_HUB_OFFLINE=1`）。
3. 兩位以上說話者（訪談、對談、會議、Podcast）：`--speakers on` 不經過 Groq，
   WhisperX 同一次做轉錄與說話者分辨，SRT 每段前加「說話者 A：」，說話者時間段另存
   `<輸出>.speakers.json`；WhisperX 失敗就停下回報，不改走沒有說話者的引擎。
   不確定有幾位時用 `--speakers auto`：先只做說話者分辨（約音訊長度的 7%），
   有兩位以上主要說話者才照 `on` 走。主要說話者＝說話時間 ≥ max(1 秒, min(總說話時間 × 3%, 30 秒))，
   和 audio-to-md 同一條規則（2026-12-19 第二輪審查後改；以前的 10 秒門檻會把 12＋8 秒、
   110＋9 秒的兩人對話判成單人送去 Groq；第三輪加 30 秒上限，一小時訪談裡只講 100 秒的
   訪問者也算一位）。`auto` 是預設擋下：只有單人照一般順序，有上傳同意時會先送 Groq；
   探測根本沒跑起來（沒裝 WhisperX、沒有 Hugging Face token；2026-12-19 使用者決定，以前照一般順序）、
   說話者分辨失敗、一位都沒聽到、被訊號結束、當掉、回 0 卻沒寫 JSON，
   一律印 `speakers_probe=stopped reason=…` 停下、不上傳（`--local-only` 時也一樣）。
   `--speakers` 預設維持 `off`（同日決定），多人素材由 Agent 加 `on` 或 `auto`。`--min-speakers` 大於 `--max-speakers`，
   或 `auto` 配 `--max-speakers 1` 時結束碼 2；`--dry-run` 印 `speakers_auto_plan=` 說明每一種結果。
   子程序被訊號結束時，路由器以 128＋訊號編號結束，原因寫 `<引擎>-killed-by-signal-<N>`；
   MacWhisper 經過 `transcribe_macwhisper.py`，CLI 被訊號結束時那支也回 128＋N，原因寫
   `macwhisper-exit-<128＋N>`。單一引擎（`--engine …`、`--speakers on`）或最後的 MacWhisper
   也失敗時印 `engine_failed=<引擎> reason=<原因>`。引擎自己回 127 這類 ≥100 的代碼（例如包裝檔
   找不到 venv 的 python）照順序改走下一個，不會被當成「後段失敗」。路由器收到 SIGTERM／SIGHUP／
   SIGINT 時把訊號轉給正在跑的引擎（引擎留在 router 的程序群組裡，整組被 SIGKILL 時也一起結束），等它停下再以 128＋N 結束；輸出逐行送出。
   探測失敗不留 `.probe.json`。
   燒進畫面的字幕通常不要說話者前綴，用預設 `--speakers off`。
4. 明確要求快速預覽時使用 whisper.cpp；它不是正式轉錄失敗後取代
   WhisperX、faster-whisper 的一般路線。
5. 要中文／粵語交叉校對、情緒或聲音事件時另跑 SenseVoice；它是補充分析，
   不在 Whisper 優先序內，也不要把其 TXT 冒充 SRT。
6. MacWhisper 是 Whisper 路線的最後選項。使用前驗證本機 `mw --help`，
   輸出仍須做繁中轉換與時間碼驗證。
7. 每次交付都記錄實際引擎；若發生 fallback，同時記錄每一段的失敗原因
   （`fallback=` 那幾行）。

## 檢查工具改用 WhisperX（`whisperx_client.py`）

程式裡直接 `from faster_whisper import WhisperModel` 做檢查的工具（挑配音、自審、唱詞核對），用 `scripts/whisperx_client.py`
換成 WhisperX，不必在那個環境安裝 WhisperX：`WhisperXFirst(建立 faster-whisper 的函式)` 的 `transcribe()` 呼叫方式不變，
WhisperX 不能用時改走 faster-whisper 並印 `[asr] fallback=faster-whisper reason=…`；worker 回了不是 JSON、缺欄位或和請求對不上
（錯位）的東西也一樣（原因寫 `whisperx-protocol-error: …`，那支 worker 會關掉，下次重開）。改用 faster-whisper 之後，
WhisperX worker 也會關掉，不讓兩個模型同時佔記憶體。目前用在 `media-asset-kit`
（`film_mac`、`vc_swap_mac.py`）與 `local-ai-short-film`（`groq_pick.py`）。換之前先確認三件事，有一項就不換：

- 用到逐字機率（`word.probability`）、`no_speech_prob` 當門檻：WhisperX 沒有這些值。
- 照最後一個字的結束時間裁音檔：WhisperX 給的偏早。
- 把模型物件交給 stable-ts 之類的工具做對齊。

換完用同一批有原稿的音檔（含念錯、漏字、純配樂）比過與不過，再相信原本的門檻。

## WhisperX 共用 runtime

- 安裝與檢查：`bash scripts/install_whisperx.sh`（建立 `{{CODEX_HOME}}/whisperx/.venv`，Python 3.12
  ——whisperx 還不支援 3.14，這是相容上限——裝安裝當下最新版 whisperx，連帶 torch 與 pyannote；
  寫入 `whisperx-python` 到共用 python-tools bin）；`--check` 只讀檢查、印出實際版本。
  WhisperX 改版後若轉錄或說話者分辨壞掉，路由會自動退到 faster-whisper（`--speakers on` 則停下回報）。venv 每台電腦各自重建，不進 Drive、chezmoi、Git 或 LazyPack。
- 模型第一次用時下載到 Hugging Face 快取：large-v3-turbo（和 faster-whisper 共用）、該語言的
  wav2vec2 對齊模型（中文約 1.2 GB）、說話者分辨 `pyannote/speaker-diarization-community-1`
  （要先在 Hugging Face 同意條款）。token 只讀 `HF_TOKEN` 或 `{{CODEX_HOME}}/secrets/huggingface_api_key`，不印出。
- `whisperx-python` 會關掉 pyannote 的匿名使用統計（`PYANNOTE_METRICS_ENABLED=0`）。
- 啟動時會印 torchcodec 找不到 FFmpeg 動態函式庫的警告：WhisperX 用 ffmpeg 指令解碼後把波形交給
  pyannote，不經 torchcodec，可以忽略。
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_STT_ROUTE_GUIDE_MD_34B007D358

# video-processing-automation/references/vocabulary.example.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/references/vocabulary.example.md")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/references/vocabulary.example.md" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_VOCABULARY_EXAMPLE_MD_405F45C5F8'
# 專案詞彙表範例

# 這是範例，不會自動套用。複製到專案的 200_Reference/vocabulary.md，
# 刪掉用不到的行，再補上自己的人名、產品名與常被聽錯的詞。
# 格式：一行一條，「聽錯的字=>正確的字」或用 Tab 分隔；以 # 開頭的行會被略過。
# 只針對某一段的修正寫成「段號:原文=>新文」，例如 12:蘋果=>Apple，不會影響其他段。
# 正確寫法若包含聽錯的字（例如 Agen 改成 Agent），已經寫對的地方不會被重複替換。
# 由上往下依序套用：長詞、特定詞放前面，短的通用詞放最後，免得短詞先把長詞改壞。
# 替換分大小寫：github=>GitHub 不會改到 Github 或 GITHUB。大小寫錯的寫法要各寫一條，
# 例如下面 GitHub 的三行；跑完第一份字幕看還有沒有漏網的寫法再補。
# 規則沒有詞界：Cloud=>Claude 會把 Cloudflare 改成 Claudeflare。跑完 apply_vocab.py 會在
# [CHECK] 列出這種改到更長英文字的地方；真的改錯就在下面補一條還原（Claudeflare=>Cloudflare），
# 或把規則寫成更長、更特定的詞（Cloud Code=>Claude Code）。

# 工具與產品名（聽寫常拆字或拆成兩個詞；依你的領域增刪）
Git Hub=>GitHub
Github=>GitHub
github=>GitHub
Chat GPT=>ChatGPT
Notebook LM=>NotebookLM
Code X=>Codex
You Tube=>YouTube
Power Point=>PowerPoint

# 同音或近音誤字
翻例=>範例
原始黑體=>思源黑體
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_REFERENCES_VOCABULARY_EXAMPLE_MD_405F45C5F8

# video-processing-automation/scripts/apply_vocab.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/apply_vocab.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/apply_vocab.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_APPLY_VOCAB_PY_5FD98DDBE6'
#!/usr/bin/env python3
"""對 SRT 做機械式詞彙替換（只動文字行，時間碼與段號原封不動）。

內建清單預設是空的；誤聽詞一律寫在專案詞彙表。可攜範例見
references/vocabulary.example.md，可複製到專案的 200_Reference/vocabulary.md 再改。
用法：
  python3 apply_vocab.py <in.srt> --out <out.srt>
  python3 apply_vocab.py <in.srt> --out <out.srt> --vocab 200_Reference/vocabulary.md

替換後會列出「英文詞可能被切在兩段之間」的位置，供人工確認；不自動合併。
英文規則命中在同一段裡更長的英文字或英數混合字裡（例如 Cloud=>Claude 改到 Cloudflare、
GPT=>GPT-5 改到 GPT4o，連字號或點號連起來的 GPT-4o、Node.js 也算）也會列出來：規則沒有詞界，這種誤傷不會報錯，要人工看過再決定補一條還原
規則或改寫成更長的詞。只看同一段，段尾和下一段開頭碰在一起不算。
"""
from __future__ import annotations
import argparse
import re
import sys
from pathlib import Path

# 內建替換刻意留空：頻道、課程或個人的專有詞屬於專案輸入，不放進全域 skill。
DEFAULT_REPLACEMENTS: list[tuple[str, str]] = []


def already_correct(text: str, match_at: int, old: str, new: str) -> bool:
    """命中處的上下文若已經是正確寫法就跳過，避免 Agen=>Agent 把 Agent 變成 Agentt。"""
    if old not in new:
        return False
    offset = new.find(old)
    while offset != -1:
        start = match_at - offset
        if start >= 0 and text[start:start + len(new)] == new:
            return True
        offset = new.find(old, offset + 1)
    return False


def replace_guarded(text: str, old: str, new: str) -> str:
    if not old:
        return text
    parts = []
    cursor = 0
    match_at = text.find(old)
    while match_at != -1:
        parts.append(text[cursor:match_at])
        parts.append(old if already_correct(text, match_at, old, new) else new)
        cursor = match_at + len(old)
        match_at = text.find(old, cursor)
    parts.append(text[cursor:])
    return "".join(parts)


def load_project_replacements(vocab_path: Path | None, src: Path) -> list[tuple[str, str]]:
    candidates: list[Path] = []
    if vocab_path is not None:
        candidates.append(vocab_path)
    else:
        candidates.append(Path("200_Reference/vocabulary.md"))
        candidates.append(src.parent / "vocabulary.md")

    if vocab_path is not None and not vocab_path.exists():
        raise SystemExit(f"[ERR] 指定的詞彙表不存在：{vocab_path}（路徑以目前工作資料夾為準），未寫入輸出")
    replacements: list[tuple[str, str]] = []
    for candidate in candidates:
        if not candidate.exists():
            continue
        print(f"[INFO] 詞彙表：{candidate.resolve()}")
        skipped = []
        for number, raw_line in enumerate(candidate.read_text(encoding="utf-8-sig").splitlines(), 1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if "=>" in line:
                old, new = line.split("=>", 1)
            elif "\t" in line:
                old, new = line.split("\t", 1)
            else:
                skipped.append(number)
                continue
            old = old.strip()
            new = new.strip()
            if old and new:
                replacements.append((old, new))
            else:
                skipped.append(number)
        if skipped:
            print(f"[WARN] {candidate.name} 第 {'、'.join(map(str, skipped))} 行看不懂，已略過：只認「聽錯=>正確」或 Tab 分隔")
    if vocab_path is None and not any(c.exists() for c in candidates):
        print("[INFO] 沒有找到專案詞彙表（200_Reference/vocabulary.md 或字幕旁的 vocabulary.md），只套內建清單")
    return replacements


def apply(text: str, replacements: list[tuple[str, str]]) -> str:
    for old, new in replacements:
        text = replace_guarded(text, old, new)
    return text


def _owner_runs(owners: list[int]) -> list[tuple[int, int]]:
    runs: list[list[int]] = []
    for owner_index in owners:
        if runs and runs[-1][0] == owner_index:
            runs[-1][1] += 1
        else:
            runs.append([owner_index, 1])
    return [(owner_index, count) for owner_index, count in runs]


def _split_replacement(new_text: str, owner_runs: list[tuple[int, int]]) -> list[tuple[int, str]]:
    if len(owner_runs) == 1:
        return [(owner_runs[0][0], new_text)]
    if not new_text:
        return [(owner_index, "") for owner_index, _ in owner_runs]

    total = sum(count for _, count in owner_runs)
    exact_sizes = [len(new_text) * count / total for _, count in owner_runs]
    sizes = [int(size) for size in exact_sizes]
    remainder = len(new_text) - sum(sizes)
    ranked = sorted(
        range(len(owner_runs)),
        key=lambda index: exact_sizes[index] - sizes[index],
        reverse=True,
    )
    for index in ranked[:remainder]:
        sizes[index] += 1

    if len(new_text) >= len(owner_runs):
        for index, size in enumerate(sizes):
            if size == 0:
                largest = max(range(len(sizes)), key=sizes.__getitem__)
                sizes[largest] -= 1
                sizes[index] += 1

    result = []
    offset = 0
    for (owner_index, _), size in zip(owner_runs, sizes):
        result.append((owner_index, new_text[offset:offset + size]))
        offset += size
    return result


def _is_word_char(character: str) -> bool:
    """英文字母與數字都算字的一部分（GPT4o 是一個字，GPT 規則改到它也要提醒）。"""
    return character.isascii() and character.isalnum()


NAME_JOINERS = "-."   # 夾在英數之間的連字號、點號把名稱連成一個（GPT-4o、Node.js）


def inside_longer_word(text: str, match_at: int, old: str, owners: list[int] | None = None) -> str | None:
    """英文規則的命中處和前後的英數字連在一起時，回傳整個名稱（Cloudflare、GPT4o、GPT-4o、Node.js），否則回傳 None。

    直接黏著英數字，或隔一個連字號／點號再接英數字，都算同一個名稱（句尾的點後面沒有英數字，不算）。
    owners 是每個字屬於第幾段：只看同一段裡的前後字，段尾的 Cloud 和下一段開頭的 Code 不算黏在一起。
    """
    end = match_at + len(old)

    def same_segment(index: int, anchor: int) -> bool:
        return owners is None or owners[index] == owners[anchor]

    def joined(index: int, step: int, anchor: int) -> bool:
        """text[index] 這一側是否接著同一段的英數字（可以隔一個連字號或點號）。"""
        if not (0 <= index < len(text)) or not same_segment(index, anchor):
            return False
        if _is_word_char(text[index]):
            return True
        beyond = index + step
        return (text[index] in NAME_JOINERS and 0 <= beyond < len(text)
                and same_segment(beyond, anchor) and _is_word_char(text[beyond]))

    def touches(index: int, anchor: int) -> bool:
        """A rule that itself starts or ends with - or . ("Node." => …) continues into the
        next word character on that side: Node.js is one name."""
        return (0 <= index < len(text) and same_segment(index, anchor) and _is_word_char(text[index]))

    left_joined = (joined(match_at - 1, -1, match_at) if _is_word_char(old[0])
                   else old[0] in NAME_JOINERS and touches(match_at - 1, match_at))
    right_joined = (joined(end, 1, end - 1) if _is_word_char(old[-1])
                    else old[-1] in NAME_JOINERS and touches(end, end - 1))
    if not (left_joined or right_joined):
        return None
    left, right = match_at, end
    while joined(left - 1, -1, match_at):
        left -= 1 if _is_word_char(text[left - 1]) else 2
    while joined(right, 1, end - 1):
        right += 1 if _is_word_char(text[right]) else 2
    return text[left:right]


def _replace_joined_text(
    joined_text: str,
    owners: list[int],
    replacements: list[tuple[str, str]],
    notes: list[tuple[int, str, str, str]] | None = None,
) -> tuple[str, list[int]]:
    """notes 給了 list 時，英文規則改到更長英文字的地方會記成 (段序號, 原本的整個字, 舊, 新)。"""
    for old, new in replacements:
        if not old:
            continue
        output_parts = []
        output_owners = []
        cursor = 0
        match_at = joined_text.find(old, cursor)
        while match_at != -1:
            output_parts.append(joined_text[cursor:match_at])
            output_owners.extend(owners[cursor:match_at])
            matched_owners = owners[match_at:match_at + len(old)]
            owner_runs = _owner_runs(matched_owners)
            if already_correct(joined_text, match_at, old, new) or (
                    len(owner_runs) > 1 and len(new) < len(owner_runs)):
                output_parts.append(old)
                output_owners.extend(matched_owners)
                cursor = match_at + len(old)
                match_at = joined_text.find(old, cursor)
                continue
            if notes is not None:
                longer_word = inside_longer_word(joined_text, match_at, old, owners)
                if longer_word:
                    notes.append((matched_owners[0], longer_word, old, new))
            for owner_index, part in _split_replacement(new, owner_runs):
                output_parts.append(part)
                output_owners.extend([owner_index] * len(part))
            cursor = match_at + len(old)
            match_at = joined_text.find(old, cursor)
        output_parts.append(joined_text[cursor:])
        output_owners.extend(owners[cursor:])
        joined_text = "".join(output_parts)
        owners = output_owners
    return joined_text, owners


def apply_across_blocks(bodies: list[str], replacements: list[tuple[str, str]],
                        notes: list[tuple[int, str, str, str]] | None = None) -> list[str]:
    joined_text = "".join(bodies)
    owners = [owner_index for owner_index, body in enumerate(bodies) for _ in body]
    joined_text, owners = _replace_joined_text(joined_text, owners, replacements, notes)

    updated_bodies = [[] for _ in bodies]
    for character, owner_index in zip(joined_text, owners):
        updated_bodies[owner_index].append(character)
    result = ["".join(parts) for parts in updated_bodies]
    for index, original in enumerate(bodies):
        if original and not result[index]:
            result[index] = original
    return result


TRAILING_LATIN = re.compile(r"([A-Za-z][A-Za-z0-9.+#'-]*)\s*$")
LEADING_LATIN = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9.+#'-]*)")


def split_english_fragments(identifiers: list[str], bodies: list[str]) -> list[tuple[str, str, str, str]]:
    """列出前一段以英文結尾、下一段以英文或數字開頭的交界，可能是一個詞被切開。"""
    findings = []
    for index in range(len(bodies) - 1):
        tail = TRAILING_LATIN.search(bodies[index])
        head = LEADING_LATIN.search(bodies[index + 1])
        if tail and head:
            findings.append((identifiers[index], identifiers[index + 1], tail[1], head[1]))
    return findings


def process_srt(src: Path, dst: Path, vocab_path: Path | None = None,
                scoped_rules: list[tuple[str, str, str]] | None = None) -> list[tuple[str, str, str, str]]:
    project_rules = load_project_replacements(vocab_path, src)
    scoped_rules = list(scoped_rules or [])
    replacements = []
    for old, new in project_rules:
        scoped_match = re.fullmatch(r"(\d+):(.+)", old)
        if scoped_match:
            scoped_rules.append((scoped_match[1], scoped_match[2], new))
        else:
            replacements.append((old, new))
    replacements.extend(DEFAULT_REPLACEMENTS)
    content = src.read_text(encoding="utf-8-sig")
    blocks = re.split(r"(\r?\n\r?\n)", content)  # 保留分隔符
    text_positions = []
    trailing = []
    headers = []
    bodies = []
    identifiers = []
    for block_index, block in enumerate(blocks):
        if not block.strip() or block.isspace() or "-->" not in block:
            continue
        lines = block.splitlines(keepends=False)
        if len(lines) < 3:
            continue
        text_positions.append(block_index)
        trailing.append(block[len(block.rstrip("\r\n")):])
        headers.append("\n".join(lines[:2]))
        bodies.append("\n".join(lines[2:]))
        identifiers.append(lines[0].strip())

    original_bodies = list(bodies)
    inside_notes: list[tuple[int, str, str, str]] = []
    updated_bodies = apply_across_blocks(bodies, replacements, inside_notes)
    for identifier, old, new in scoped_rules:
        if identifier not in identifiers:
            raise ValueError(f"段號 {identifier} 不存在，未寫入輸出")
        position = identifiers.index(identifier)
        if old not in updated_bodies[position]:
            raise ValueError(f"段號 {identifier} 找不到指定原字，未寫入輸出")
        updated_bodies[position] = replace_guarded(updated_bodies[position], old, new)
        if not updated_bodies[position].strip():
            raise ValueError(f"段號 {identifier} 的修正會清空字幕")

    n_replaced = sum(before != after for before, after in zip(original_bodies, updated_bodies))
    output = list(blocks)
    for index, block_position in enumerate(text_positions):
        output[block_position] = headers[index] + "\n" + updated_bodies[index] + trailing[index]

    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("".join(output), encoding="utf-8")
    print(f"[OK] 輸出 {dst}")
    print(f"     {n_replaced} 段有替換")
    if inside_notes:
        print(f"[CHECK] {len(inside_notes)} 處英文規則改到了更長的英文字裡，請人工確認（規則沒有詞界，"
              "改錯了就在後面補一條還原規則，或把規則改寫成更長、更特定的詞）：")
        for owner_index, longer_word, old, new in inside_notes:
            print(f"     段 {identifiers[owner_index]}：「{longer_word}」被規則 {old}=>{new} 改到")
    fragments = split_english_fragments(identifiers, updated_bodies)
    if fragments:
        print(f"[CHECK] {len(fragments)} 處英文可能被切在兩段之間，請人工確認（不自動合併）：")
        for left_id, right_id, tail, head in fragments:
            print(f"     段 {left_id}→{right_id}：「{tail}」｜「{head}」")
    return fragments


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--vocab", type=Path, default=None, help="專案詞彙表，格式為 old=>new 或 old<TAB>new")
    ap.add_argument("--replace", action="append", default=[], help="已確認的段落修正：段號:原文=>新文，大小寫敏感")
    args = ap.parse_args()
    scoped_rules = []
    for rule in args.replace:
        match = re.fullmatch(r"(\d+):(.+?)=>(.+)", rule)
        if not match:
            ap.error("--replace 格式必須是 段號:原文=>新文")
        scoped_rules.append(match.groups())
    try:
        process_srt(args.src, args.out, args.vocab, scoped_rules)
    except (OSError, ValueError) as exc:
        print(f"STOP：{exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_APPLY_VOCAB_PY_5FD98DDBE6
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/apply_vocab.py"

# video-processing-automation/scripts/burn_subtitles.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/burn_subtitles.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/burn_subtitles.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_BURN_SUBTITLES_PY_6ECF6BA5FF'
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
burn_subtitles.py — 使用 OpenCV & Pillow 將 SRT 字幕燒錄進影片中。
解決 ffmpeg 沒有 subtitles 濾鏡的問題。

字型由 fontconfig 依名稱尋找（font_check.py），不寫死蘋方檔案路徑。
Pillow 沒有後備字型，所以燒錄前先逐字確認字型畫得出來；有缺字就停下，
改交外掛 SRT。燒完抽一張檢查畫面（預設 <srt 主檔名>.burn-check.png）。
這條路線不會自動折行：一行比畫面寬時左右兩邊會被切掉，也不會報錯。所以燒錄前用實際字型
量每一行的文字寬度，有文字超出畫面的段落就以結束代碼 5 停下、列出段號。只看文字本身：
文字還在畫面內、只有後面那張底色卡片的留白碰到邊，照常燒。確定要硬燒時加 --allow-overflow。

用法：
  python-tools-python burn_subtitles.py <input_video> <input_srt> <output_video>
      [--check-frame 檢查.png] [--allow-overflow]
  （要 opencv-python-headless 與 Pillow：Item 34 的共用 python-tools 已裝）
"""
import argparse
import shutil
import subprocess
import sys
import re
import tempfile
import cv2
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

import edit_plan
import font_check
import subtitle_layout


def parse_time(tc_str: str) -> float:
    # 格式: 00:00:03,820
    h, m, rest = tc_str.split(":")
    s, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + float(s) + float(ms) / 1000.0


def parse_srt(srt_path: Path):
    content = srt_path.read_text(encoding="utf-8-sig")
    # 相容 Windows \r\n 與 \n\n 分隔
    blocks = re.split(r"\r?\n\r?\n", content.strip())
    subs = []
    for b in blocks:
        lines = b.strip().splitlines()
        if len(lines) >= 3:
            time_line = lines[1].strip()
            time_match = re.match(
                r"(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})",
                time_line,
            )
            if time_match:
                start = parse_time(time_match.group(1))
                end = parse_time(time_match.group(2))
                text = "\n".join(lines[2:]).strip()
                # 去除任何 HTML 標記，如 <span> 等
                text = re.sub(r"<[^>]+>", "", text)
                subs.append((start, end, text))
    return subs


def get_system_font() -> tuple[str, int]:
    """經 fontconfig 找繁中字型，回傳 (檔案, 字型索引)；找不到回傳 ("", 0)。"""
    found = font_check.find_cjk_font()
    if found:
        return found[1], found[2]
    # 沒有 fontconfig 時的最後備援（Windows 微軟正黑體、舊版 macOS 黑體）
    for candidate in ("C:/Windows/Fonts/msjh.ttc", "/System/Library/Fonts/STHeiti Medium.ttc",
                      "/System/Library/Fonts/STHeiti Light.ttc"):
        if Path(candidate).exists():
            return candidate, 0
    return "", 0


def clipped_cues(subs, width: int, height: int, measure) -> list[dict]:
    """文字本身會被畫面切掉的字幕段落。measure 是「一行字 → 像素寬」，燒錄時傳字型的 getlength。"""
    cues = [(number, text.splitlines()) for number, (_, _, text) in enumerate(subs, 1)]
    return subtitle_layout.burn_findings(cues, width, height, route="opencv",
                                         max_lines=10 ** 6, measure=measure)[0]


def main():
    parser = argparse.ArgumentParser(description="OpenCV + Pillow 字幕燒錄（FFmpeg 缺 subtitles 濾鏡時的備援）")
    parser.add_argument("input_video", type=Path)
    parser.add_argument("input_srt", type=Path)
    parser.add_argument("output_video", type=Path)
    parser.add_argument("--check-frame", type=Path, help="檢查用畫面，預設 <srt 主檔名>.burn-check.png")
    parser.add_argument("--allow-overflow", action="store_true",
                        help="有字幕的文字超出畫面時仍然燒（超出的字會被切掉；確定要這樣才用）")
    args = parser.parse_args()
    in_video, in_srt, out_video = args.input_video, args.input_srt, args.output_video

    if not in_video.exists():
        sys.exit(f"Input video not found: {in_video}")
    if not in_srt.exists():
        sys.exit(f"SRT not found: {in_srt}")
    if edit_plan.same_file(out_video, in_video) or edit_plan.same_file(out_video, in_srt):
        sys.exit("[ERR] 輸出不能覆寫輸入的影片或字幕")

    # 解析字幕
    subs = parse_srt(in_srt)
    print(f"[INFO] 載入 {len(subs)} 段字幕。")

    font_path, font_index = get_system_font()
    if not font_path:
        sys.exit("[STOP] 找不到可顯示繁體中文的字型；燒進去會變方框字。請改交外掛 SRT，或安裝 Noto Sans TC。")
    missing = font_check.missing_glyphs(font_path, font_index, "".join(text for _, _, text in subs))
    if missing:
        sys.exit(f"[STOP] 字型 {font_path} 畫不出 {len(missing)} 個字（例：{''.join(missing[:10])}），"
                 "燒進去會變方框字。請改交外掛 SRT，或換字型後重跑。")
    print(f"[INFO] 使用字體: {font_path}（索引 {font_index}）")

    # 開啟視訊
    cap = cv2.VideoCapture(str(in_video))
    if not cap.isOpened():
        sys.exit("Error opening video capture")

    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"[INFO] 影片屬性: {width}x{height}, FPS: {fps}, 總幀數: {total_frames}")

    font_size = int(height * subtitle_layout.CV_FONT_RATIO)  # 依高度決定字級（1080p 約 41px）
    font = ImageFont.truetype(font_path, font_size, index=font_index)
    outside = clipped_cues(subs, width, height, font.getlength)
    if outside and args.allow_overflow:
        subtitle_layout.print_findings("[WARN] 已加 --allow-overflow，照樣燒錄；文字會被切掉的字幕有",
                                       outside, sys.stderr)
    elif outside:
        cap.release()
        subtitle_layout.print_findings("[STOP] 會超出畫面、被切掉的字幕有", outside, sys.stderr)
        print("沒有開始燒錄。先把這幾段拆短（resegment.py 或 semantic_subtitles.py），"
              "或改用會自動折行的 burn_subtitles_ffmpeg.py；確定要硬燒才加 --allow-overflow。",
              file=sys.stderr)
        sys.exit(subtitle_layout.EXIT_OVERFLOW)

    # 設定寫入器 (使用 mp4v 編碼，暫時寫入無聲檔案)
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out_dir = out_video.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    # 暫存檔放本機，不放在可能是雲端同步的輸出資料夾
    work_dir = Path(tempfile.mkdtemp(prefix="subtitle-burn-cv-"))
    tmp_output = work_dir / f"silent{out_video.suffix or '.mp4'}"
    tmp_final = work_dir / f"final{out_video.suffix or '.mp4'}"
    writer = cv2.VideoWriter(str(tmp_output), fourcc, fps, (width, height))
    if not writer.isOpened():
        shutil.rmtree(work_dir, ignore_errors=True)
        sys.exit("Error opening video writer")

    frame_idx = 0

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        timestamp = frame_idx / fps

        # 尋找當前時間點的字幕
        current_text = ""
        for start, end, text in subs:
            if start <= timestamp <= end:
                current_text = text
                break

        if current_text:
            # 轉換影像格式 (BGR to RGB)
            img_pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            draw = ImageDraw.Draw(img_pil)

            lines = current_text.splitlines()

            # 定位距離底部 12% 高度
            bottom_margin = int(height * 0.12)
            y_start = height - bottom_margin - (len(lines) * (font_size + 10))

            for j, line in enumerate(lines):
                # 測量文字大小
                bbox = draw.textbbox((0, 0), line, font=font)
                text_w = bbox[2] - bbox[0]
                text_h = bbox[3] - bbox[1]

                x = (width - text_w) // 2
                y = y_start + j * (font_size + 15)

                # 繪製半透明圓角背景底色卡片
                pad_x = 24
                pad_y = 10
                draw.rounded_rectangle(
                    [x - pad_x, y - pad_y, x + text_w + pad_x, y + text_h + pad_y],
                    radius=12,
                    fill=(42, 42, 42, 192) # 75% 不透明度
                )

                # 繪製暖白文字
                draw.text((x, y - 2), line, font=font, fill=(253, 251, 247))

            frame = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)

        writer.write(frame)
        frame_idx += 1
        if frame_idx % 100 == 0:
            print(f"[INFO] 處理進度: {frame_idx}/{total_frames} 幀...")

    cap.release()
    writer.release()
    print("[INFO] 影像渲染完成，開始合併音軌...")

    # OpenCV 只能寫 mp4v（MPEG-4 Part 2），交付格式要 H.264＋yuv420p：合併音軌時順便重新編碼影像，音軌照原樣複製
    cmd = [
        "ffmpeg", "-y",
        "-i", str(tmp_output),
        "-i", str(in_video),
        "-map", "0:v",
        "-map", "1:a?",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
        "-c:a", "copy",
        "-movflags", "+faststart",
        str(tmp_final)
    ]

    print(f"[CMD] {' '.join(cmd)}")
    rc = subprocess.call(cmd)
    try:
        if rc != 0:
            sys.exit(f"[ERR] ffmpeg 合併音軌失敗，退出碼 {rc}")
        check_frame = args.check_frame or font_check.default_check_path(in_srt)
        try:
            seconds, _ = font_check.check_timestamp(in_srt)
            if font_check.extract_check_frame("ffmpeg", tmp_final, seconds, check_frame):
                print(f"[CHECK] 請打開 {check_frame} 確認沒有方框字；有方框就改交外掛 SRT。")
        except ValueError as exc:
            print(f"[WARN] 無法抽檢查畫面：{exc}")
        shutil.copy2(tmp_final, out_video)
        if out_video.stat().st_size != tmp_final.stat().st_size:
            sys.exit(f"[ERR] 複製到 {out_video} 後大小不符，請重跑")
        print(f"[OK] 字幕影片製作完成：{out_video}")
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_BURN_SUBTITLES_PY_6ECF6BA5FF
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/burn_subtitles.py"

# video-processing-automation/scripts/burn_subtitles_ffmpeg.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/burn_subtitles_ffmpeg.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/burn_subtitles_ffmpeg.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_BURN_SUBTITLES_FFMPEG_PY_7FBD172C8C'
#!/usr/bin/env python3
"""Burn SRT subtitles with the shared FFmpeg Full/libass build.

字型由 fontconfig 依名稱尋找（PingFang TC、Noto Sans TC…），不寫死檔案路徑。
ffmpeg 缺字時仍會回傳成功，所以燒完會：
1. 掃 libass 的「找不到後備字型」訊息，有就不交付；
2. 抽一張含中文字幕的畫面（預設 <srt 主檔名>.burn-check.png）給人或 Agent 看有沒有方框字。
燒錄先寫本機暫存檔，檢查通過才複製到 --out。

燒之前先估每段字幕的位置（subtitle_layout.py）：libass 沒有行數上限，太長的行會自動折行、
一路往上疊；疊到高過畫面時最上面幾行就看不到了，而且 ffmpeg 不會報錯。估出會超出畫面
就以結束代碼 5 停下；行數超過 --max-lines 只警告。
"""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import edit_plan
import font_check
import font_widths
import probe_media
import subtitle_layout

MISSING_GLYPH_MARKERS = ("failed to find any fallback",)
EXIT_FONT = 3
EXIT_GLYPHS = 4
EXIT_OVERFLOW = subtitle_layout.EXIT_OVERFLOW


def layout_gate(ffmpeg: str, video: Path, srt: Path, font_size: int, margin_v: int,
                max_lines: int, font_name: str | None = None) -> bool:
    """回傳 False 代表有字幕會超出畫面、不該燒。量不到畫面尺寸時只警告，不擋。

    font_name 是這次要燒的字型：先用同一個 ffmpeg 實際量它的字寬再估位置；沒給或量不到就用
    保守值（各字型裡最寬的），寧可多報。"""
    if font_name:
        widths, note = font_widths.for_font(font_name, ffmpeg)
    else:
        widths, note = subtitle_layout.WORST_WIDTHS, "[INFO] 字寬：沒有指定字型，用保守值"
    print(note, file=sys.stderr if note.startswith("[WARN]") else sys.stdout)
    ffprobe = Path(ffmpeg).with_name("ffprobe")
    try:
        facts = probe_media.summarize(
            probe_media.read_probe(video, str(ffprobe) if ffprobe.is_file() else "ffprobe"))
        cues = subtitle_layout.read_cues(srt)
    except Exception as exc:  # 量不到就交給燒完的抽圖檢查
        print(f"[WARN] 無法預先檢查字幕位置：{exc}", file=sys.stderr)
        return True
    outside, crowded = subtitle_layout.burn_findings(
        cues, facts["shown_width"], facts["shown_height"], "libass", font_size, margin_v, max_lines,
        widths=widths)
    if crowded:
        subtitle_layout.print_findings(f"[WARN] 行數超過 {max_lines} 行的字幕有", crowded, sys.stderr)
    if outside:
        subtitle_layout.print_findings("[STOP] 會超出畫面、看不到完整字幕的有", outside, sys.stderr)
        return False
    return True


def ffmpeg_command() -> str | None:
    candidates = (
        Path.home() / ".codex" / "python-tools" / "bin" / "ffmpeg",
        Path("/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"),
    )
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return shutil.which("ffmpeg")


def supports_subtitles(ffmpeg: str) -> bool:
    completed = subprocess.run(
        [ffmpeg, "-hide_banner", "-filters"],
        check=False,
        capture_output=True,
        text=True,
    )
    return any(
        line.split()[1:2] == ["subtitles"]
        for line in completed.stdout.splitlines()
        if line.strip()
    )


def resolve_font(requested: str | None) -> tuple[str | None, str]:
    """回傳 (字型名稱, 說明)。名稱為 None 代表確定找不到繁中字型，或名稱不能放進濾鏡字串。"""
    if requested is not None:
        trouble = font_check.font_name_problem(requested)
        if trouble:
            return None, f"--font-name 不能用：{trouble}"
    if not font_check.fontconfig_available():
        name = requested or "PingFang TC"
        return name, f"fc-match 不在 PATH，無法預先確認字型，直接交給 libass：{name}"
    found = font_check.find_cjk_font(requested)
    if not found:
        target = requested or "任何繁中字型"
        return None, f"fontconfig 找不到 {target}"
    family, font_file, index = found
    trouble = font_check.font_name_problem(family)
    if trouble:
        return None, f"找到的字型 {family!r} 不能用：{trouble}"
    return family, f"{family}（{font_file}，索引 {index}）"


def run_and_scan(command: list[str]) -> tuple[int, list[str]]:
    """執行 ffmpeg，照常顯示訊息，同時收集 libass 缺字訊息。"""
    hits: list[str] = []
    process = subprocess.Popen(command, stderr=subprocess.PIPE, text=True, errors="replace")
    assert process.stderr is not None
    for line in process.stderr:
        sys.stderr.write(line)
        if any(marker in line for marker in MISSING_GLYPH_MARKERS):
            hits.append(line.strip())
    return process.wait(), hits


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Burn SRT with FFmpeg Full while preserving source dimensions."
    )
    parser.add_argument("video", type=Path)
    parser.add_argument("srt", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--font-name", help="字型名稱；預設依序找 PingFang TC、Noto Sans TC 等繁中字型")
    parser.add_argument("--font-size", type=int, default=20)
    parser.add_argument("--margin-v", type=int, default=42)
    parser.add_argument("--crf", type=int, default=18)
    parser.add_argument("--preset", default="medium")
    parser.add_argument("--max-lines", type=int, default=2,
                        help="單段字幕估計行數超過這個數就警告（預設 2）")
    parser.add_argument("--allow-overflow", action="store_true",
                        help="估出字幕會超出畫面時仍然燒（確定是誤判才用）")
    parser.add_argument("--check-frame", type=Path,
                        help="檢查用畫面輸出位置，預設 <srt 主檔名>.burn-check.png")
    args = parser.parse_args()

    ffmpeg = ffmpeg_command()
    if not ffmpeg:
        print("ffmpeg is unavailable.", file=sys.stderr)
        return 2
    if not supports_subtitles(ffmpeg):
        print(
            "This ffmpeg build lacks the subtitles filter. Run install_optional_video_tools.sh.",
            file=sys.stderr,
        )
        return 2
    for path in (args.video, args.srt):
        if not path.is_file():
            print(f"Input file does not exist: {path}", file=sys.stderr)
            return 2
        if edit_plan.same_file(args.out, path):
            print(f"[ERR] 輸出不能覆寫輸入檔 {path}", file=sys.stderr)
            return 2

    font_name, font_note = resolve_font(args.font_name)
    if font_name is None:
        print(f"[STOP] {font_note}；燒進去會變方框字。請改交外掛 SRT，"
              "或安裝 Noto Sans TC 後重跑。", file=sys.stderr)
        return EXIT_FONT
    print(f"[INFO] 字型：{font_note}")

    if not layout_gate(ffmpeg, args.video, args.srt, args.font_size, args.margin_v, args.max_lines,
                       font_name):
        if not args.allow_overflow:
            print(f"未寫入 {args.out}。先把這幾段拆短（resegment.py 或 semantic_subtitles.py）再燒；"
                  "確定是誤判才加 --allow-overflow。", file=sys.stderr)
            return EXIT_OVERFLOW
        print("[WARN] 已加 --allow-overflow，照樣燒錄。", file=sys.stderr)

    check_frame = args.check_frame or font_check.default_check_path(args.srt)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="subtitle-burn-") as temp_dir:
        subtitle = Path(temp_dir) / "subtitles.srt"
        temp_output = Path(temp_dir) / f"burned{args.out.suffix or '.mp4'}"
        shutil.copy2(args.srt, subtitle)
        style = (
            f"FontName={font_name},FontSize={args.font_size},"
            "PrimaryColour=&H00F9FAFB,OutlineColour=&H80000000,"
            f"BorderStyle=1,Outline=2,Shadow=0,MarginV={args.margin_v},Alignment=2"
        )
        video_filter = f"subtitles={subtitle}:force_style='{style}'"
        command = [
            ffmpeg,
            "-y",
            "-i",
            str(args.video),
            "-vf",
            video_filter,
            "-map",
            "0:v:0",
            "-map",
            "0:a?",
            "-c:v",
            "libx264",
            "-crf",
            str(args.crf),
            "-preset",
            args.preset,
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            str(temp_output),
        ]
        returncode, glyph_errors = run_and_scan(command)
        if returncode:
            return returncode
        if glyph_errors:
            print(f"[STOP] libass 回報 {len(glyph_errors)} 筆缺字（例：{glyph_errors[0]}）。"
                  f"未寫入 {args.out}；請改交外掛 SRT。", file=sys.stderr)
            return EXIT_GLYPHS
        try:
            seconds, sample_text = font_check.check_timestamp(args.srt)
        except ValueError as exc:
            print(f"[WARN] 無法挑檢查畫面：{exc}", file=sys.stderr)
        else:
            if font_check.extract_check_frame(ffmpeg, temp_output, seconds, check_frame):
                print(f"[CHECK] 請打開 {check_frame}（{seconds:.1f}s，字幕「{sample_text[:20]}」）"
                      "確認沒有方框字；有方框就不要交付燒錄版，改交外掛 SRT。")
            else:
                print("[WARN] 抽檢查畫面失敗，交付前請手動播放確認字幕字型。", file=sys.stderr)
        shutil.copy2(temp_output, args.out)
        if args.out.stat().st_size != temp_output.stat().st_size:
            print(f"[ERR] 複製到 {args.out} 後大小不符，請重跑。", file=sys.stderr)
            return 1
    print(f"Wrote FFmpeg/libass subtitle burn without cropping: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_BURN_SUBTITLES_FFMPEG_PY_7FBD172C8C
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/burn_subtitles_ffmpeg.py"

# video-processing-automation/scripts/clip_cut.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/clip_cut.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/clip_cut.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_CLIP_CUT_PY_337F3C1870'
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
clip_cut.py — 從長片切多段 + 組片 + 重編 SRT

用法：
  python3 clip_cut.py \
    --input-mp4 working/<id>/<id>.cut.mp4 \
    --input-srt working/<id>/<id>.srt \
    --segments "00:00:08.500-00:00:13.200,00:00:45.100-00:01:30.800" \
    --out-dir working/<id>/short-tmp/

  也可以不寫 --segments，改給剪輯清單：--plan short-tmp/edit-plan.json
  （清單先過 edit_plan.py 的檢查；只剪 keep 為 true 的片段，順序照清單的 play_order；
    清單內容不合格或總長超過 limit_seconds 回傳 1，清單檔讀不到或不是 UTF-8 回傳 2）

每一段最短 0.1 秒：再短的話 ffmpeg 收到的 -t 會是 0.000，等於沒有限制長度。
--segments 的時間和剪輯清單同一套規則：秒數或 HH:MM:SS(.mmm)，不是數字、負數、nan、inf、
結束沒有晚於開始，都在呼叫 ffmpeg 之前以代碼 2 停下；--max-duration、--audio-fade 也只收
非負的有限秒數。

選項：
  --keep-order    照 --segments 寫的順序接（先放結論的倒敘開頭）；預設依時間排序。
                  搭 --plan 時沒有作用（順序看清單的 play_order），會印一行警告
  --audio-fade S  每段頭尾的音訊淡入淡出秒數，避免接點爆音（預設 0.03，0＝不淡）

輸出：
  short.mp4 — ffmpeg trim+concat（重新編碼確保乾淨切點）；先寫本機暫存檔，
              確認有內容後才 shutil.copy2 到 --out-dir 並核對大小（--out-dir 常在
              雲端同步資料夾，讓 ffmpeg 直接寫進去可能留下不完整的檔案）
  short.srt — 依新時間軸重編
  short.txt — 純文字稿
"""
import argparse
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import edit_plan

SHORTEST_SEGMENT = edit_plan.SHORTEST_CLIP


def time_to_seconds(t: str) -> float:
    """支援 HH:MM:SS、HH:MM:SS.mmm、HH:MM:SS,mmm、MM:SS、SS."""
    t = t.strip().replace(',', '.')
    parts = t.split(':')
    if len(parts) == 3:
        h, m, s = parts
        return int(h) * 3600 + int(m) * 60 + float(s)
    if len(parts) == 2:
        m, s = parts
        return int(m) * 60 + float(s)
    return float(parts[0])


def seconds_to_srt_time(s: float) -> str:
    if s < 0:
        s = 0
    h = int(s // 3600)
    m = int((s % 3600) // 60)
    sec = s - h * 3600 - m * 60
    return f"{h:02d}:{m:02d}:{sec:06.3f}".replace('.', ',')


def segment_time(text: str, piece: str) -> float:
    """--segments 裡的一個時間。規則和剪輯清單的 start／end 相同（edit_plan.to_seconds）：
    只收數字與冒號，nan、inf、負號、科學記號都不收，才不會把說不通的時間交給 ffmpeg。"""
    try:
        return edit_plan.to_seconds(text)
    except ValueError as exc:
        raise ValueError(f"段 {piece[:60]!r} 的時間讀不懂（{exc}）；"
                         "時間要寫成秒數或 HH:MM:SS(.mmm)，不能是負數、nan 或 inf") from None


def parse_segments(seg_str: str, keep_order: bool = False):
    """'A-B,C-D' → [(A_sec, B_sec), (C_sec, D_sec)]，預設按起始時間排序（keep_order 時照寫的順序），並驗證不重疊。
    時間不是數字、是負數、nan 或 inf，或結束沒有晚於開始，都丟 ValueError。"""
    segs = []
    for piece in seg_str.split(','):
        piece = piece.strip()
        if not piece:
            continue
        if '-' not in piece:
            raise ValueError(f"段格式錯誤（缺少 '-'）：{piece}")
        a, b = piece.split('-', 1)
        sa, sb = segment_time(a, piece), segment_time(b, piece)
        if not sb > sa:
            raise ValueError(f"段結束 ≤ 開始：{piece}")
        if sb - sa < SHORTEST_SEGMENT - 1e-9:
            raise ValueError(f"段太短（不到 {SHORTEST_SEGMENT:g} 秒）：{piece}")
        segs.append((sa, sb))
    if not segs:
        raise ValueError("沒有任何一段")
    ordered = sorted(segs)
    for i in range(1, len(ordered)):
        if ordered[i][0] < ordered[i - 1][1]:
            raise ValueError(f"段重疊：{ordered[i - 1]} 與 {ordered[i]}")
    return segs if keep_order else ordered


def segments_from_plan(plan_path: Path):
    """讀剪輯清單，回傳要剪的 [(起, 訖), ...]。清單內容不合格（含超過 limit_seconds）印出問題並以
    代碼 1 結束；清單檔讀不到或不是 UTF-8 以代碼 2 結束。"""
    try:
        plan = edit_plan.load(plan_path)
        edit_plan.require_valid(plan)
        too_long = edit_plan.over_limit(plan)
        if too_long:
            raise edit_plan.PlanError([f"{too_long}；先跑 edit_plan.py fit，或請使用者決定拿掉哪幾段"])
    except edit_plan.PlanError as exc:
        print("[ERR] 剪輯清單不合格，沒有開始剪：", file=sys.stderr)
        for problem in exc.problems:
            print(f"  - {edit_plan.for_terminal(problem)}", file=sys.stderr)
        sys.exit(1)
    except (OSError, ValueError) as exc:
        print(f"[ERR] 讀不到剪輯清單：{edit_plan.for_terminal(exc)}", file=sys.stderr)
        sys.exit(2)
    print(f"[INFO] 剪輯清單 {plan_path.name}：{edit_plan.describe(plan)}")
    return [edit_plan.span(clip) for clip in edit_plan.kept_clips(plan)]


def check_deps():
    if shutil.which('ffmpeg') is None:
        print("[ERR] 找不到 ffmpeg。", file=sys.stderr)
        sys.exit(1)
    if shutil.which('ffprobe') is None:
        print("[ERR] 找不到 ffprobe。", file=sys.stderr)
        sys.exit(1)


def get_duration(path: Path) -> float:
    out = subprocess.check_output([
        'ffprobe', '-v', 'error',
        '-show_entries', 'format=duration',
        '-of', 'default=noprint_wrappers=1:nokey=1',
        str(path),
    ], text=True).strip()
    return float(out)


def build_filter(segments, fade: float = 0.03) -> str:
    """concat 的 filter_complex：第 i 段是第 i 個輸入（cut_video 用 -ss／-t 各開一次來源），所以段落順序怎麼排
    都不必把前面的畫面整段解碼暫存在記憶體；每段音訊頭尾淡入淡出 fade 秒（段長不到 4 倍 fade 的不淡），接點才不會爆音。"""
    parts = []
    for i, (a, b) in enumerate(segments):
        parts.append(f"[{i}:v]setpts=PTS-STARTPTS[v{i}]")
        audio = f"[{i}:a]asetpts=PTS-STARTPTS"
        if fade > 0 and (b - a) >= 4 * fade:
            audio += f",afade=t=in:st=0:d={fade},afade=t=out:st={b - a - fade:.3f}:d={fade}"
        parts.append(f"{audio}[a{i}]")
    concat_inputs = ''.join(f"[v{i}][a{i}]" for i in range(len(segments)))
    parts.append(f"{concat_inputs}concat=n={len(segments)}:v=1:a=1[v][a]")
    return '; '.join(parts)


def cut_video(input_mp4: Path, segments, out_mp4: Path, fade: float = 0.03):
    """以 filter_complex trim+concat，重新編碼。"""
    filter_complex = build_filter(segments, fade)

    inputs = []
    for a, b in segments:
        if not (math.isfinite(a) and math.isfinite(b) and a >= 0):
            raise ValueError(f"段 {a}-{b} 不是非負的有限秒數，不剪")
        if not b - a >= SHORTEST_SEGMENT - 1e-9:   # -t 0.000 會被 ffmpeg 當成不限長度，整支片接進來
            raise ValueError(f"段 {a:.3f}-{b:.3f} 不到 {SHORTEST_SEGMENT:g} 秒，不剪")
    for a, b in segments:   # input seeking + re-encoding stays frame-accurate (ffmpeg's accurate_seek)
        inputs += ['-ss', f"{a:.3f}", '-t', f"{b - a:.3f}", '-i', str(input_mp4)]
    cmd = [
        'ffmpeg', '-y',
        *inputs,
        '-filter_complex', filter_complex,
        '-map', '[v]', '-map', '[a]',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
        '-ac', '2', '-c:a', 'aac', '-b:a', '192k',  # 單聲道＋192k 會讓 ffmpeg 9.1 的 aac 卡住
        '-movflags', '+faststart',
        str(out_mp4),
    ]
    print(f"[CMD] ffmpeg 分段輸入＋concat → {out_mp4}")
    rc = subprocess.call(cmd)
    if rc != 0:
        print(f"[ERR] ffmpeg 失敗，rc={rc}", file=sys.stderr)
        sys.exit(rc)


def deliver(temp_output: Path, destination: Path) -> None:
    """本機暫存檔確認有內容後才複製到目的地，並核對檔案大小。"""
    if not temp_output.is_file() or not temp_output.stat().st_size:
        raise ValueError("ffmpeg 沒有產生有效的短片")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(temp_output, destination)
    if destination.stat().st_size != temp_output.stat().st_size:
        raise ValueError(f"複製到 {destination} 後大小不符，請重跑")


# ===== SRT 處理 =====
SRT_TIME_RE = re.compile(r'(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})')


def parse_srt(srt_path: Path):
    """回傳 [(idx, start_sec, end_sec, text_lines), ...]"""
    raw = srt_path.read_text(encoding='utf-8-sig').strip()   # utf-8-sig: a BOM would hide the first cue
    blocks = re.split(r'\n\s*\n', raw)
    entries = []
    for block in blocks:
        lines = [ln for ln in block.splitlines() if ln.strip() != '']
        if len(lines) < 2:
            continue
        try:
            idx = int(lines[0].strip())
        except ValueError:
            continue
        m = SRT_TIME_RE.search(lines[1])
        if not m:
            continue
        s_start = time_to_seconds(m.group(1))
        s_end = time_to_seconds(m.group(2))
        text_lines = lines[2:]
        entries.append((idx, s_start, s_end, text_lines))
    return entries


def cut_srt(input_srt: Path, segments, out_srt: Path):
    """把原 SRT 中落在 segments 內的字幕保留，並依新時間軸（cumulative）位移。"""
    entries = parse_srt(input_srt)

    # 計算每段的時間軸偏移（offset on new timeline）
    new_blocks = []
    cumulative = 0.0
    new_idx = 1
    for (a, b) in segments:
        seg_dur = b - a
        for (orig_idx, s, e, txt) in entries:
            # 字幕條目與該段完全沒有交集 → 跳過
            if e <= a or s >= b:
                continue
            # 截到段邊界
            ns = max(s, a) - a + cumulative
            ne = min(e, b) - a + cumulative
            if ne <= ns:
                continue
            new_blocks.append((new_idx, ns, ne, txt))
            new_idx += 1
        cumulative += seg_dur

    out_lines = []
    for (i, s, e, txt) in new_blocks:
        out_lines.append(str(i))
        out_lines.append(f"{seconds_to_srt_time(s)} --> {seconds_to_srt_time(e)}")
        out_lines.extend(txt)
        out_lines.append('')

    out_srt.write_text('\n'.join(out_lines), encoding='utf-8')
    print(f"[OK] {out_srt}（{len(new_blocks)} 段）")


def srt_to_txt(srt_path: Path, txt_path: Path):
    entries = parse_srt(srt_path)
    paragraphs = []
    cur = []
    for (_, _, _, txt) in entries:
        for line in txt:
            line = line.strip()
            if not line:
                continue
            cur.append(line)
            if line.endswith(('。', '！', '？', '.', '!', '?')):
                paragraphs.append(''.join(cur))
                cur = []
    if cur:
        paragraphs.append(''.join(cur))
    txt_path.write_text('\n\n'.join(paragraphs), encoding='utf-8')
    print(f"[OK] {txt_path}（{len(paragraphs)} 段、{sum(len(p) for p in paragraphs)} 字）")


def main():
    ap = argparse.ArgumentParser(description='從長片切多段 + 組片 + SRT 重編')
    ap.add_argument('--input-mp4', type=Path, required=True)
    ap.add_argument('--input-srt', type=Path, required=True)
    source = ap.add_mutually_exclusive_group(required=True)
    source.add_argument('--segments',
                        help='例：00:00:05.000-00:00:10.500,00:01:23-00:01:38')
    source.add_argument('--plan', type=Path,
                        help='剪輯清單 edit-plan.json；和 --segments 擇一')
    ap.add_argument('--out-dir', type=Path, required=True)
    ap.add_argument('--max-duration', type=edit_plan.seconds_argument, default=120.0,
                    help='短片最長秒數（超過會警告但不阻擋）')
    ap.add_argument('--keep-order', action='store_true',
                    help='照 --segments 寫的順序接（倒敘開頭用）；預設依時間排序')
    ap.add_argument('--audio-fade', type=edit_plan.seconds_argument, default=0.03,
                    help='每段頭尾音訊淡入淡出秒數（預設 0.03；0＝不淡）')
    args = ap.parse_args()

    check_deps()

    if not args.input_mp4.exists():
        print(f"[ERR] 找不到 {args.input_mp4}", file=sys.stderr)
        sys.exit(1)
    if not args.input_srt.exists():
        print(f"[ERR] 找不到 {args.input_srt}", file=sys.stderr)
        sys.exit(1)

    if args.plan is not None:
        if args.keep_order:
            print("[WARN] --keep-order 搭 --plan 沒有作用：順序照清單的 play_order"
                  "（要照清單寫的順序接，把 play_order 設成 listed）", file=sys.stderr)
        segments = segments_from_plan(args.plan)
    else:
        try:
            segments = parse_segments(args.segments, keep_order=args.keep_order)
        except ValueError as exc:
            print(f"[ERR] --segments 讀不懂：{exc}", file=sys.stderr)
            sys.exit(2)
    total = sum(b - a for a, b in segments)
    print(f"[INFO] 段數 {len(segments)}、總時長 {total:.2f}s")
    if total > args.max_duration:
        print(f"[WARN] 短片總長 {total:.1f}s > {args.max_duration}s，建議減少段落")

    # 驗證所有時間碼都在影片範圍內
    full_dur = get_duration(args.input_mp4)
    for a, b in segments:
        if b > full_dur + 0.5:
            print(f"[ERR] 段 {a:.2f}-{b:.2f} 超出影片總長 {full_dur:.2f}", file=sys.stderr)
            sys.exit(1)

    out_mp4 = args.out_dir / 'short.mp4'
    out_srt = args.out_dir / 'short.srt'
    out_txt = args.out_dir / 'short.txt'
    if edit_plan.same_file(out_mp4, args.input_mp4) or edit_plan.same_file(out_srt, args.input_srt):
        print(f"[ERR] 輸出會覆寫輸入：{args.out_dir} 裡的 short.mp4／short.srt 就是這次的輸入，請換一個 --out-dir",
              file=sys.stderr)
        sys.exit(2)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="clip-cut-") as temp_directory:
        temp_mp4 = Path(temp_directory) / "short.mp4"
        cut_video(args.input_mp4, segments, temp_mp4, fade=max(0.0, args.audio_fade))
        try:
            deliver(temp_mp4, out_mp4)
        except (OSError, ValueError) as exc:
            print(f"[ERR] 短片未交付：{exc}", file=sys.stderr)
            sys.exit(1)
    cut_srt(args.input_srt, segments, out_srt)
    srt_to_txt(out_srt, out_txt)

    new_dur = get_duration(out_mp4)
    print(f"\n[DONE] 短片時長 {new_dur:.2f}s（{len(segments)} 段）")
    print(f"  - {out_mp4}")
    print(f"  - {out_srt}")
    print(f"  - {out_txt}")


if __name__ == '__main__':
    main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_CLIP_CUT_PY_337F3C1870
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/clip_cut.py"

# video-processing-automation/scripts/convert_json_traditional.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/convert_json_traditional.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/convert_json_traditional.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_CONVERT_JSON_TRADITIONAL_PY_93EFF4494C'
#!/usr/bin/env python3
"""Convert transcript text fields in Whisper-compatible JSON to Traditional Chinese."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

try:
    from opencc import OpenCC
except ImportError as exc:
    raise SystemExit(
        "OpenCC is unavailable. Reinstall LazyPack Item 34 and run with "
        "python-tools-python."
    ) from exc


TEXT_KEYS = {"text", "word"}


def convert_value(value: object, converter: OpenCC) -> object:
    if isinstance(value, dict):
        return {
            key: (
                converter.convert(item)
                if key in TEXT_KEYS and isinstance(item, str)
                else convert_value(item, converter)
            )
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [convert_value(item, converter) for item in value]
    return value


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Convert Whisper/OpenAI-compatible transcript JSON text fields to "
            "Traditional Chinese without changing timestamps."
        )
    )
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--config", default="s2twp")
    args = parser.parse_args()

    if not args.input.is_file():
        print(f"Input transcript JSON does not exist: {args.input}", file=sys.stderr)
        return 2

    source = json.loads(args.input.read_text(encoding="utf-8"))
    converted = convert_value(source, OpenCC(args.config))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(converted, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Converted transcript JSON to Traditional Chinese: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_CONVERT_JSON_TRADITIONAL_PY_93EFF4494C
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/convert_json_traditional.py"

# video-processing-automation/scripts/convert_srt_traditional.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/convert_srt_traditional.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/convert_srt_traditional.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_CONVERT_SRT_TRADITIONAL_PY_14C99C9682'
#!/usr/bin/env python3
"""Convert only SRT subtitle text to Traditional Chinese with OpenCC."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

try:
    from opencc import OpenCC
except ImportError as exc:
    raise SystemExit(
        "OpenCC is unavailable. Reinstall LazyPack Item 34 and run with python-tools-python."
    ) from exc


INDEX_LINE = re.compile(r"^\d+$")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert SRT text to Traditional Chinese without changing indexes or timecodes."
    )
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--config", default="s2twp")
    args = parser.parse_args()

    if not args.input.is_file():
        print(f"Input SRT does not exist: {args.input}", file=sys.stderr)
        return 2

    converter = OpenCC(args.config)
    source_lines = args.input.read_text(encoding="utf-8-sig").splitlines()
    converted_lines = []
    changed = 0
    for line in source_lines:
        if not line or INDEX_LINE.fullmatch(line) or "-->" in line:
            converted_lines.append(line)
            continue
        converted = converter.convert(line)
        converted_lines.append(converted)
        changed += converted != line

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(converted_lines) + "\n", encoding="utf-8")
    print(f"Converted {changed} subtitle line(s) to Traditional Chinese: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_CONVERT_SRT_TRADITIONAL_PY_14C99C9682
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/convert_srt_traditional.py"

# video-processing-automation/scripts/edit_plan.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/edit_plan.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/edit_plan.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_EDIT_PLAN_PY_1928D12F65'
#!/usr/bin/env python3
"""剪輯清單（edit-plan.json）：把「要留哪幾段」寫成固定欄位的檔案，再由程式檢查與排長度。

子指令：
  check  清單.json [--video 影片.mp4]      檢查欄位、時間、重疊、順序、硬上限；有問題回傳 1
  fit    清單.json --out 新清單.json        留下的片段總長超過目標時，從分數低的開始拿掉
         [--target 秒數]
  args   清單.json                          印出 clip_cut.py 用的 --segments 字串

欄位說明見 references/edit-plan.md。時間一律對剪好的那支影片（<video-id>.cut.mp4）。
結束代碼：0 通過；1 清單內容不合格（含總長超過 limit_seconds）；2 檔案讀不到、不是 UTF-8
或參數有問題；3 拿到只剩鎖定片段仍超過目標（這時不寫 --out）。
"""

from __future__ import annotations

from pathlib import Path
import argparse
import copy
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import unicodedata

FORMAT = "edit-plan/1"
ORDERS = ("timeline", "listed")
EXIT_INVALID = 1
EXIT_USAGE = 2
EXIT_CANNOT_FIT = 3
TOLERANCE = 0.05
# ffmpeg 的 -t 只帶到毫秒，太短的片段會變成 -t 0.000，被當成「不限長度」。
SHORTEST_CLIP = 0.1
CLOCK_HEAD = re.compile(r"[0-9]{1,6}")
CLOCK_TAIL = re.compile(r"[0-9]{1,9}(?:\.[0-9]{0,6})?|\.[0-9]{1,6}")
PLAIN_NUMBER = re.compile(r"[+-]?(?:[0-9]{1,12}(?:\.[0-9]{0,9})?|\.[0-9]{1,9})")
BIDI_MARKS = frozenset("\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")


class PlanError(ValueError):
    """清單不合格；problems 是給人看的逐條說明。"""

    def __init__(self, problems: list[str]):
        super().__init__("；".join(problems))
        self.problems = problems


def to_seconds(value) -> float:
    """接受秒數（數字）或 HH:MM:SS(.mmm)、MM:SS(.mmm) 字串。"""
    if isinstance(value, bool):
        raise ValueError(f"不是時間：{value!r}")
    if isinstance(value, (int, float)):
        try:
            seconds = float(value)
        except OverflowError:
            raise ValueError("數字大到無法當成時間") from None
    elif isinstance(value, str) and value.strip():
        pieces = value.strip().replace(",", ".").split(":")
        # 冒號前的每一節只能是半形數字，最後一節可以帶小數（5、5.5、.5、5. 都收）；
        # 正負號（含 -0）、底線、科學記號、全形或其他文字的數字都不收。
        if len(pieces) > 3 or not CLOCK_TAIL.fullmatch(pieces[-1]) \
                or not all(CLOCK_HEAD.fullmatch(piece) for piece in pieces[:-1]):
            raise ValueError(f"不是時間：{value[:40]!r}")
        seconds = 0.0
        for piece in pieces:
            seconds = seconds * 60 + float(piece)
    else:
        raise ValueError(f"不是時間：{str(value)[:40]!r}")
    if not math.isfinite(seconds) or seconds < 0 or math.copysign(1.0, seconds) < 0:
        raise ValueError(f"時間必須是非負的有限數字：{str(value)[:40]!r}")
    return seconds


def seconds_argument(text: str) -> float:
    """argparse 的 type：命令列上的秒數。規則就是 to_seconds（和清單、--segments 同一套）。

    float() 會把 nan、inf 當成合法數字，之後的大小比較全部不成立，錯的值就一路走到 ffmpeg。
    在解析參數時擋下，argparse 會印出是哪個參數並以代碼 2 結束。
    """
    try:
        return to_seconds(text)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"要是非負的秒數（5、5.5、.5 或 HH:MM:SS.mmm），收到 {text[:40]!r}") from None


def finite_argument(text: str) -> float:
    """argparse 的 type：不是秒數的數值參數（音量、響度、模糊強度、字數）。可以是負數，
    但只收一般寫法的有限數字：nan、inf、科學記號、底線、全形數字都不收。"""
    if not PLAIN_NUMBER.fullmatch(text.strip()):
        raise argparse.ArgumentTypeError(f"要是一般寫法的數字（例：-16、0.16），收到 {text[:40]!r}")
    return float(text)


def is_unsafe_char(char: str) -> bool:
    """會讓終端機游標亂跳或文字方向反轉的字元（控制字元、行／段分隔符、雙向控制符），
    以及寫不成 UTF-8 的落單代理字元。"""
    return unicodedata.category(char) in ("Cc", "Cs", "Zl", "Zp") or char in BIDI_MARKS


def has_half_character(value) -> bool:
    r"""文字裡有沒有落單的代理字元（JSON 的 "\ud83d"，多半是切壞的 emoji）。它讀得進來，
    但寫不成 UTF-8，之後存清單或出頁面都會失敗。物件與陣列會一路往裡面找。"""
    waiting = [value]
    while waiting:
        item = waiting.pop()
        if isinstance(item, str):
            if any("\ud800" <= char <= "\udfff" for char in item):
                return True
        elif isinstance(item, dict):
            waiting.extend(item)
            waiting.extend(item.values())
        elif isinstance(item, list):
            waiting.extend(item)
    return False


def for_terminal(text) -> str:
    """清單與回饋檔裡的文字要印到終端機前先過這裡：危險字元換成看得見的跳脫寫法。"""
    return "".join(char.encode("unicode_escape").decode("ascii") if is_unsafe_char(char) else char
                   for char in str(text))


def same_file(first: Path, second: Path) -> bool:
    """兩個路徑是不是同一個檔。檔案都在時問檔案系統（大小寫不同、硬連結都認得出來）。"""
    try:
        if first.exists() and second.exists():
            return os.path.samefile(first, second)
    except OSError:
        pass
    return first.resolve() == second.resolve()


def to_clock(seconds: float) -> str:
    whole_ms = int(round(seconds * 1000))
    hours, rest = divmod(whole_ms, 3_600_000)
    minutes, rest = divmod(rest, 60_000)
    return f"{hours:02d}:{minutes:02d}:{rest / 1000:06.3f}"


def span(clip: dict) -> tuple[float, float]:
    return to_seconds(clip["start"]), to_seconds(clip["end"])


def is_kept(clip: dict) -> bool:
    return clip.get("keep", True) is True


def kept_clips(plan: dict) -> list[dict]:
    """要剪進成片的片段，已照播放順序排好。"""
    chosen = [clip for clip in plan["clips"] if is_kept(clip)]
    if plan.get("play_order", "timeline") == "timeline":
        chosen.sort(key=lambda clip: span(clip)[0])
    return chosen


def kept_seconds(plan: dict) -> float:
    return sum(end - start for start, end in map(span, kept_clips(plan)))


def digest(plan: dict) -> str:
    """片段內容的指紋：回饋檔帶著它，清單改過之後舊回饋就套不上去。"""
    core = [[clip.get("key"), clip.get("start"), clip.get("end"), is_kept(clip)]
            for clip in plan.get("clips", [])]
    packed = json.dumps([plan.get("play_order", "timeline"), core],
                        ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(packed.encode("utf-8")).hexdigest()[:16]


def find_problems(plan, video_seconds: float | None = None) -> list[str]:
    """回傳所有問題；空清單代表合格。video_seconds 給了就以它為片長，否則用清單裡的。"""
    if not isinstance(plan, dict):
        return ["最外層必須是物件"]
    problems: list[str] = []
    if plan.get("format") != FORMAT:
        problems.append(f"format 必須是 {FORMAT!r}")
    order = plan.get("play_order", "timeline")
    if order not in ORDERS:
        problems.append(f"play_order 只能是 {'、'.join(ORDERS)}")
    length = video_seconds
    if length is None and plan.get("video_seconds") is not None:
        try:
            length = to_seconds(plan["video_seconds"])
        except ValueError as exc:
            problems.append(f"video_seconds：{exc}")
    for field in ("target_seconds", "limit_seconds"):
        if plan.get(field) is not None:
            try:
                if to_seconds(plan[field]) <= 0:
                    problems.append(f"{field} 必須大於 0")
            except ValueError as exc:
                problems.append(f"{field}：{exc}")
    if plan.get("overall_advice") is not None and not isinstance(plan["overall_advice"], str):
        problems.append("overall_advice 要是文字（給使用者看的 2–3 句整體建議）")
    problems += [f"{name} 裡有壞掉的字（半個 emoji 之類），存不成 UTF-8，請重打那一段"
                 for name, value in plan.items() if name != "clips" and has_half_character([name, value])]
    clips = plan.get("clips")
    if not isinstance(clips, list) or not clips:
        problems.append("clips 必須是至少一個片段的陣列")
        return problems

    seen: set[str] = set()
    timed: list[tuple[float, float, str]] = []
    for position, clip in enumerate(clips, 1):
        label = f"第 {position} 個片段"
        if not isinstance(clip, dict):
            problems.append(f"{label}不是物件")
            continue
        key = clip.get("key")
        if not isinstance(key, str) or not key.strip():
            problems.append(f"{label}缺 key")
        elif key in seen:
            problems.append(f"key 重複：{key}")
        else:
            seen.add(key)
            label = f"片段 {key}"
        if has_half_character(clip):
            problems.append(f"{label}裡有壞掉的字（半個 emoji 之類），存不成 UTF-8，請重打那一段")
        if "keep" in clip and not isinstance(clip["keep"], bool):
            problems.append(f"{label}的 keep 只能是 true 或 false")
        if "locked" in clip and not isinstance(clip["locked"], bool):
            problems.append(f"{label}的 locked 只能是 true 或 false")
        weight = clip.get("weight", 3)
        if isinstance(weight, bool) or not isinstance(weight, int) or not 1 <= weight <= 5:
            problems.append(f"{label}的 weight 要是 1 到 5 的整數")
        try:
            start, end = span(clip)
        except (KeyError, ValueError) as exc:
            problems.append(f"{label}的 start／end 讀不懂：{exc}")
            continue
        if end <= start:
            problems.append(f"{label}的 end 沒有比 start 晚")
            continue
        if end - start < SHORTEST_CLIP - 1e-9:
            problems.append(f"{label}只有 {end - start:.4f} 秒，片段最短 {SHORTEST_CLIP:g} 秒")
            continue
        if length is not None and end > length + TOLERANCE:
            problems.append(f"{label}結束在 {to_clock(end)}，超出片長 {to_clock(length)}")
        timed.append((start, end, label))

    by_time = sorted(timed)
    for earlier, later in zip(by_time, by_time[1:]):
        if later[0] < earlier[1] - 1e-6:
            problems.append(f"{earlier[2]}與{later[2]}的時間重疊")
    if order == "timeline":
        starts = [start for start, _, _ in timed]
        if starts != sorted(starts):
            problems.append("play_order 是 timeline，clips 要照開始時間由早到晚寫；"
                            "要倒敘就把 play_order 改成 listed")
    if not any(isinstance(clip, dict) and is_kept(clip) for clip in clips):
        problems.append("沒有任何片段的 keep 是 true")
    return problems


def require_valid(plan, video_seconds: float | None = None) -> None:
    problems = find_problems(plan, video_seconds)
    if problems:
        raise PlanError(problems)


class RepeatedField(ValueError):
    pass


def unique_fields(pairs: list[tuple[str, object]]) -> dict:
    """json 的 object_pairs_hook：同一個物件裡欄位寫兩次就擋下，不默默取後面那個。"""
    fields: dict = {}
    for name, value in pairs:
        if name in fields:
            raise RepeatedField(name)
        fields[name] = value
    return fields


def read_json(path: Path, what: str = "清單"):
    """讀 JSON 檔。讀不到或不是 UTF-8 丟 ValueError／OSError（代碼 2）；內容不是合法 JSON、
    數字大到解析不了或欄位重複丟 PlanError（代碼 1）。"""
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError(f"{what} {path.name} 不是 UTF-8 文字檔，請另存成 UTF-8 再跑") from None
    try:
        return json.loads(text, object_pairs_hook=unique_fields)
    except RepeatedField as exc:
        raise PlanError([f"{path.name} 有重複的欄位：{exc}"]) from None
    except RecursionError:
        raise PlanError([f"{path.name} 的巢狀層數太深"]) from None
    except ValueError as exc:   # JSONDecodeError，以及位數多到 Python 不肯轉的整數
        raise PlanError([f"{path.name} 不是合法的 JSON：{exc}"]) from None


def load(path: Path) -> dict:
    plan = read_json(path)
    if not isinstance(plan, dict):
        raise PlanError(["最外層必須是物件"])
    return plan


def save(plan: dict, path: Path) -> None:
    data = (json.dumps(plan, ensure_ascii=False, indent=2) + "\n").encode("utf-8")   # 先編碼：失敗時原檔還在
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def pick_to_remove(candidates: list[dict], excess: float) -> dict:
    """同分的片段裡：有單獨拿掉就夠的，挑其中最短的；沒有就挑最長的，少拿幾段。"""
    lengths = [(span(clip)[1] - span(clip)[0], index) for index, clip in enumerate(candidates)]
    enough = [item for item in lengths if item[0] >= excess - 1e-6]
    chosen = min(enough) if enough else max(lengths, key=lambda item: (item[0], -item[1]))
    return candidates[chosen[1]]


def fit_to_target(plan: dict, target: float | None = None) -> tuple[dict, list[dict], bool]:
    """回傳 (新清單, 被拿掉的片段, 是否已符合目標)。不改傳入的清單。

    每一輪從還留著、沒鎖定的片段裡找 weight 最低的拿掉一段，直到總長不超過目標。
    被拿掉的片段 keep 改成 false 並記 dropped_by="fit"，之後仍可在回饋頁放回成片。
    """
    require_valid(plan)
    result = copy.deepcopy(plan)
    goal = to_seconds(target if target is not None else result.get("target_seconds"))
    if goal <= 0:
        raise PlanError(["目標長度必須大於 0"])
    removed: list[dict] = []
    while kept_seconds(result) > goal + TOLERANCE:
        movable = [clip for clip in result["clips"] if is_kept(clip) and not clip.get("locked", False)]
        if not movable or len(kept_clips(result)) == 1:
            return result, removed, False
        lowest = min(clip.get("weight", 3) for clip in movable)
        tied = [clip for clip in movable if clip.get("weight", 3) == lowest]
        victim = pick_to_remove(tied, kept_seconds(result) - goal)
        victim["keep"] = False
        victim["dropped_by"] = "fit"
        removed.append(victim)
    return result, removed, True


def cut_arguments(plan: dict) -> tuple[str, bool]:
    """回傳 (clip_cut.py 的 --segments 字串, 是否要加 --keep-order)。"""
    require_valid(plan)
    pieces = [f"{to_clock(start)}-{to_clock(end)}" for start, end in map(span, kept_clips(plan))]
    return ",".join(pieces), plan.get("play_order", "timeline") == "listed"


def describe(plan: dict) -> str:
    total = kept_seconds(plan)
    kept = kept_clips(plan)
    line = f"留 {len(kept)} 段，共 {total:.1f} 秒"
    if plan.get("target_seconds") is not None:
        line += f"（目標 {to_seconds(plan['target_seconds']):g} 秒"
        if plan.get("limit_seconds") is not None:
            line += f"、上限 {to_seconds(plan['limit_seconds']):g} 秒"
        line += "）"
    return line


def over_limit(plan: dict) -> str | None:
    """留下的片段總長超過 limit_seconds 時回傳一句說明；沒設上限或沒超過回傳 None。

    limit_seconds 是硬上限：check 與 clip_cut.py --plan 遇到就不放行。它不放進 find_problems，
    因為 fit 和回饋頁正是用來把超長的清單修短的，那兩步要能讀超長的清單。
    """
    if plan.get("limit_seconds") is None:
        return None
    limit, total = to_seconds(plan["limit_seconds"]), kept_seconds(plan)
    if total <= limit + TOLERANCE:
        return None
    return f"留下的片段共 {total:.1f} 秒，超過 limit_seconds 的 {limit:g} 秒"


def probe_seconds(video: Path) -> float:
    import probe_media

    if not video.is_file():
        raise ValueError(f"找不到影片：{video}")
    try:
        seconds = probe_media.measure(video)["seconds"]
    except (subprocess.SubprocessError, OSError, ValueError) as exc:
        reason = exc if isinstance(exc, ValueError) and not isinstance(exc, json.JSONDecodeError) \
            else "ffprobe 讀不懂這個檔"
        raise ValueError(f"{video} 不是可讀的影片（{reason}）") from None
    if seconds is None:
        raise ValueError(f"讀不到 {video} 的片長")
    return seconds


def report_problems(problems: list[str]) -> int:
    print(f"[STOP] 剪輯清單有 {len(problems)} 個問題：", file=sys.stderr)
    for problem in problems:
        print(f"  - {for_terminal(problem)}", file=sys.stderr)
    return EXIT_INVALID


def command_check(args) -> int:
    plan = load(args.plan)
    length = probe_seconds(args.video) if args.video else None
    problems = find_problems(plan, length)
    if problems:
        return report_problems(problems)
    too_long = over_limit(plan)
    if too_long:
        return report_problems([f"{too_long}；先跑 fit，或請使用者決定拿掉哪幾段"])
    print(f"[OK] {args.plan.name}：{describe(plan)}，指紋 {digest(plan)}")
    if plan.get("target_seconds") is not None and \
            kept_seconds(plan) > to_seconds(plan["target_seconds"]) + TOLERANCE:
        print("[INFO] 總長超過目標（還在上限內），可跑 fit 自動拿掉分數低的片段")
    return 0


def command_fit(args) -> int:
    plan = load(args.plan)
    if args.target is None and plan.get("target_seconds") is None:
        print("[ERR] 清單沒有 target_seconds，請加 --target", file=sys.stderr)
        return EXIT_USAGE
    if same_file(args.out, args.plan):
        print("[ERR] --out 不能覆寫原清單，請寫到新檔", file=sys.stderr)
        return EXIT_USAGE
    if args.target is not None and not (math.isfinite(args.target) and args.target > 0):
        print("[ERR] --target 要是大於 0 的秒數", file=sys.stderr)
        return EXIT_USAGE
    result, removed, reached = fit_to_target(plan, args.target)
    if args.target is not None:
        result["target_seconds"] = args.target
    for clip in removed:
        start, end = span(clip)
        print(f"[FIT] 拿掉 {for_terminal(clip['key'])}（weight {clip.get('weight', 3)}，{end - start:.1f} 秒）")
    if not removed:
        print("[FIT] 原本就沒超過目標，沒有拿掉任何片段")
    if not reached:
        print(f"[STOP] 能拿的都拿了還是 {kept_seconds(result):.1f} 秒：剩下的片段都鎖定了（或只剩一段）。"
              f"沒有寫出 {args.out}；請使用者決定要解鎖哪一段，或放寬目標長度", file=sys.stderr)
        return EXIT_CANNOT_FIT
    save(result, args.out)
    print(f"[OK] {args.out}：{describe(result)}")
    return 0


def command_args(args) -> int:
    plan = load(args.plan)
    segments, listed = cut_arguments(plan)
    print(f"--segments \"{segments}\"" + (" --keep-order" if listed else ""))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="剪輯清單：檢查、依目標長度排段")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="檢查清單")
    check.add_argument("plan", type=Path)
    check.add_argument("--video", type=Path, help="用這支影片的實際片長檢查，蓋過清單裡的 video_seconds")
    check.set_defaults(run=command_check)
    fit = commands.add_parser("fit", help="總長超過目標時，從分數低的片段開始拿掉")
    fit.add_argument("plan", type=Path)
    fit.add_argument("--target", type=seconds_argument, help="目標秒數；不給就用清單的 target_seconds")
    fit.add_argument("--out", type=Path, required=True)
    fit.set_defaults(run=command_fit)
    show = commands.add_parser("args", help="印出 clip_cut.py 的 --segments 參數")
    show.add_argument("plan", type=Path)
    show.set_defaults(run=command_args)
    args = parser.parse_args()
    if not args.plan.is_file():
        print(f"[ERR] 找不到清單：{args.plan}", file=sys.stderr)
        return EXIT_USAGE
    try:
        return args.run(args)
    except PlanError as exc:
        return report_problems(exc.problems)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"[ERR] {for_terminal(exc)}", file=sys.stderr)
        return EXIT_USAGE


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_EDIT_PLAN_PY_1928D12F65

# video-processing-automation/scripts/font_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/font_check.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/font_check.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_FONT_CHECK_PY_32059E9F09'
#!/usr/bin/env python3
"""用 fontconfig 找能顯示繁體中文的字型，並在燒字幕後抽一張畫面檢查方框字。

不寫死字型檔路徑：新版 macOS 的蘋方已不在 /System/Library/Fonts，
改由 fontconfig 依字型名稱查詢。直接執行本檔可當環境檢查：

  python3 font_check.py            # 印出找到的字型，找不到時結束代碼 1
  python3 font_check.py --family "Noto Sans TC"
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

PREFERRED_FAMILIES = (
    "PingFang TC",
    "Noto Sans TC",
    "Noto Sans CJK TC",
    "Source Han Sans TC",
    "Heiti TC",
)
CJK_CHARACTER = re.compile(r"[㐀-鿿豈-﫿]")
TIMECODE = re.compile(r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})")


# 字型名稱會原樣放進 ffmpeg 的濾鏡字串（subtitles=…:force_style='FontName=…'）。這些字元在那裡
# 有語法意義，放進去可以把濾鏡串改成別的東西，所以一律不收。
FILTER_SYNTAX_CHARS = frozenset("',:\\=[];")


def font_name_problem(name) -> str | None:
    """字型名稱能不能安全地放進 ffmpeg 濾鏡字串；不能就回傳一句原因。"""
    if not isinstance(name, str) or not name.strip():
        return "字型名稱是空的"
    if len(name) > 120:
        return "字型名稱太長"
    bad = sorted({char for char in name if char in FILTER_SYNTAX_CHARS or ord(char) < 32 or ord(char) == 127})
    if bad:
        shown = " ".join(repr(char)[1:-1] for char in bad)
        return f"字型名稱不能含這些字元：{shown}（ffmpeg 濾鏡語法會用到）"
    return None


def fontconfig_available() -> bool:
    return shutil.which("fc-match") is not None


def fc_match(family: str) -> tuple[str, str, int] | None:
    """回傳 (字型名稱, 檔案, 字型索引)；fontconfig 換成別的字型時視為找不到。"""
    if not fontconfig_available():
        return None
    result = subprocess.run(
        ["fc-match", "-f", "%{family}|%{file}|%{index}", f"{family}:lang=zh-tw"],
        capture_output=True, text=True, errors="replace", check=False,
    )
    if result.returncode or result.stdout.count("|") < 2:
        return None
    families, font_file, index = result.stdout.rsplit("|", 2)
    names = [name.strip().replace("\\", "") for name in families.split(",")]
    if family.casefold() not in {name.casefold() for name in names}:
        return None
    if not Path(font_file).is_file() or not covers_traditional_chinese(family):
        return None
    return family, font_file, int(index or 0)


def covers_traditional_chinese(family: str) -> bool:
    """fc-match 只比名稱；再用 fc-list 確認這個字型真的涵蓋繁體中文。"""
    if shutil.which("fc-list") is None:
        return True
    result = subprocess.run(
        ["fc-list", f"{family}:lang=zh-tw", "file"],
        capture_output=True, text=True, errors="replace", check=False,
    )
    return bool(result.stdout.strip())


def first_listed_cjk_font() -> tuple[str, str, int] | None:
    if shutil.which("fc-list") is None:
        return None
    result = subprocess.run(
        ["fc-list", ":lang=zh-tw", "-f", "%{family[0]}|%{file}|%{index}\n"],
        capture_output=True, text=True, errors="replace", check=False,
    )
    for line in sorted(result.stdout.splitlines()):
        if line.count("|") < 2:
            continue
        family, font_file, index = line.rsplit("|", 2)
        if Path(font_file).is_file():
            return family.replace("\\", ""), font_file, int(index or 0)
    return None


def find_cjk_font(preferred: str | None = None) -> tuple[str, str, int] | None:
    """依序找指定字型、常見繁中字型，最後取 fc-list 第一個繁中字型。"""
    if preferred:
        return fc_match(preferred)
    for family in PREFERRED_FAMILIES:
        found = fc_match(family)
        if found:
            return found
    return first_listed_cjk_font()


def _seconds(groups: tuple[str, ...]) -> float:
    hours, minutes, seconds, millis = (int(value) for value in groups)
    return hours * 3600 + minutes * 60 + seconds + millis / 1000


def check_timestamp(srt_path: Path) -> tuple[float, str]:
    """挑第一段含中文字的字幕，回傳其中點秒數與文字；沒有中文就取第一段。"""
    content = srt_path.read_text(encoding="utf-8-sig")
    fallback: tuple[float, str] | None = None
    for block in re.split(r"\r?\n\s*\r?\n", content):
        lines = block.strip().splitlines()
        if len(lines) < 3:
            continue
        match = TIMECODE.search(lines[1])
        if not match:
            continue
        start, end = _seconds(match.groups()[:4]), _seconds(match.groups()[4:])
        text = " ".join(lines[2:])
        candidate = ((start + end) / 2, text)
        if CJK_CHARACTER.search(text):
            return candidate
        fallback = fallback or candidate
    if fallback is None:
        raise ValueError(f"{srt_path} 沒有可讀的字幕段")
    return fallback


def default_check_path(srt_path: Path) -> Path:
    return srt_path.with_suffix(".burn-check.png")


def extract_check_frame(ffmpeg: str, video: Path, seconds: float, out_png: Path) -> bool:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
         "-ss", f"{seconds:.3f}", "-i", str(video), "-frames:v", "1", str(out_png)],
        check=False,
    )
    return result.returncode == 0 and out_png.is_file() and out_png.stat().st_size > 0


def missing_glyphs(font_file: str, index: int, text: str) -> list[str]:
    """用 Pillow 比對每個字與 .notdef 方框的繪製結果，回傳字型畫不出來的字。"""
    from PIL import Image, ImageDraw, ImageFont

    font = ImageFont.truetype(font_file, 48, index=index)

    def render(character: str) -> bytes:
        image = Image.new("L", (72, 72))
        ImageDraw.Draw(image).text((6, 6), character, font=font, fill=255)
        return image.tobytes()

    notdef = render("\U0010FFFD")
    return sorted({character for character in text
                   if not character.isspace() and render(character) == notdef})


def main() -> int:
    parser = argparse.ArgumentParser(description="檢查 fontconfig 能否找到繁體中文字型")
    parser.add_argument("--family", help="指定要檢查的字型名稱，例如 \"PingFang TC\"")
    args = parser.parse_args()
    if not fontconfig_available():
        print("fontconfig 的 fc-match 不在 PATH；macOS 可用 brew install fontconfig", file=sys.stderr)
        return 1
    found = find_cjk_font(args.family)
    if not found:
        print("找不到可顯示繁體中文的字型；燒字幕會出現方框字，請改交外掛 SRT 或安裝 Noto Sans TC",
              file=sys.stderr)
        return 1
    family, font_file, index = found
    print(f"cjk_font={family} index={index} file={font_file}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_FONT_CHECK_PY_32059E9F09

# video-processing-automation/scripts/font_widths.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/font_widths.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/font_widths.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_FONT_WIDTHS_PY_3DF8CE711F'
#!/usr/bin/env python3
"""用本機的 libass 實際量一個字型的字寬，給 subtitle_layout.py 估字幕位置用。

為什麼要量：libass 的 FontSize 指的是「一行的高度」，同樣的字級，每個字型的字有多寬差很多
（實量全形字的字距從行高的 0.69 倍到 1.00 倍都有）。只用一組固定比例，換了字型就可能把寬度
估窄，該擋的字幕沒擋到。

做法：用 ffmpeg 的 subtitles 濾鏡把一批測試字燒在黑底上，bbox 濾鏡讀出每一格的墨跡寬度，
兩種長度相減除以字數，得到每個字的字距。一個字型跑一次 ffmpeg，不產生任何檔案、不連網。

  python3 font_widths.py                          # 量燒字幕預設會用的那個字型
  python3 font_widths.py --font-name "Heiti TC"   # 量指定字型，可重複
  python3 font_widths.py --all                    # 量 fontconfig 列出的每個繁中字型

輸出每個字型的全形字距（行高的幾倍）、最寬的半形字，以及固定參考值會不會把它估窄。
結束代碼：0 量到了；2 找不到 ffmpeg／字型或量測失敗（指定的字型本機沒有、名稱含 ffmpeg 濾鏡
語法字元、字寬到超出量測畫布，都算量測失敗，不會拿替代字型的數字充數）。
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
import argparse
import re
import shutil
import string
import subprocess
import sys
import tempfile

import font_check
import subtitle_layout

# 畫布要放得下最長的那一行測試字（24 個全形字）。高 720、字級 20 時一行高 50 px，寬 2880 可以量到
# 全形字距是行高 2.3 倍的字型（本機量到最寬的是 1.00 倍）；再寬的字會碰到畫布邊緣，那次量測作廢。
CANVAS_WIDTH, CANVAS_HEIGHT, FONT_SIZE = 2880, 720, 20
LINE_PX = FONT_SIZE * CANVAS_HEIGHT / subtitle_layout.SCRIPT_HEIGHT
# 全形字不一定每個都一樣寬（有的字型缺字時由別的字型補上），多量幾種取最寬與最窄。
FULLWIDTH_PROBES = "字的，。！「Ａあ"
HALFWIDTH_PROBES = "".join(char for char in string.printable if char.isprintable())
SHORT_RUN, LONG_RUN, HALF_RUN = 8, 24, 16
BBOX_LINE = re.compile(r"n:\d+ pts:\S+ pts_time:(\S+)(?: x1:(\d+) x2:(\d+))?")
WIDEST_MEASURABLE = (CANVAS_WIDTH - 4 * subtitle_layout.OUTLINE * CANVAS_HEIGHT / subtitle_layout.SCRIPT_HEIGHT) \
    / (24 * LINE_PX)


class MeasureError(RuntimeError):
    pass


def probe_lines() -> list[str]:
    lines = []
    for char in FULLWIDTH_PROBES:
        lines += [char * SHORT_RUN, char * LONG_RUN]
    lines.append("字字")
    lines += ["字" + char * HALF_RUN + "字" for char in HALFWIDTH_PROBES]
    return lines


def cue_clock(second: int, millis: int) -> str:
    return f"{second // 3600:02d}:{second % 3600 // 60:02d}:{second % 60:02d},{millis:03d}"


def read_widths(log: str) -> dict[int, int | None]:
    """bbox 濾鏡每一格印一行；整格全黑（那一段字幕沒畫出東西）時沒有 x1／x2。"""
    found: dict[int, int | None] = {}
    for match in BBOX_LINE.finditer(log):
        second = int(round(float(match.group(1))))
        found[second] = int(match.group(3)) - int(match.group(2)) + 1 if match.group(2) else None
    return found


def touches_canvas_edge(log: str, canvas_width: int = CANVAS_WIDTH) -> bool:
    """有任何一格的墨跡碰到畫布左右邊：字被切掉了，量到的寬度會偏窄，不能用。"""
    return any(match.group(2) and (int(match.group(2)) <= 0 or int(match.group(3)) >= canvas_width - 1)
               for match in BBOX_LINE.finditer(log))


def require_font(font_name: str) -> None:
    """量之前確認這個字型真的裝在本機。libass 找不到指定的字型會默默換成別的，量到的就是別人的字寬。"""
    trouble = font_check.font_name_problem(font_name)
    if trouble:
        raise MeasureError(trouble)
    if not font_check.fontconfig_available():
        raise MeasureError("沒有 fontconfig（fc-match），無法確認字型存在")
    if font_check.fc_match(font_name) is None:
        raise MeasureError(f"本機沒有名稱是 {font_name!r} 的繁中字型（fontconfig 會換成別的字型）")


def ratios_from(widths: dict[int, int | None]) -> dict:
    """把每一格的墨跡寬度換成「字距是行高的幾倍」。"""
    def width(index: int) -> int:
        value = widths.get(index)
        if value is None:
            raise MeasureError("有測試字沒有畫出來（字型缺字，或 ffmpeg 的 subtitles 濾鏡沒有作用）")
        return value

    full = [(width(2 * number + 1) - width(2 * number)) / (LONG_RUN - SHORT_RUN) / LINE_PX
            for number in range(len(FULLWIDTH_PROBES))]
    base_index = 2 * len(FULLWIDTH_PROBES)
    base = width(base_index)
    glyphs = {}
    for offset, char in enumerate(HALFWIDTH_PROBES, 1):
        value = widths.get(base_index + offset)
        if value is not None:
            glyphs[char] = max(0.0, (value - base) / HALF_RUN / LINE_PX)
    if min(full) <= 0 or len(glyphs) < len(HALFWIDTH_PROBES) // 2:
        raise MeasureError("量到的寬度不合理")
    return {"full_wide": max(full), "full_lean": min(full), "glyphs": glyphs}


def measure(font_name: str, ffmpeg: str = "ffmpeg") -> dict:
    """回傳 {"full_wide", "full_lean", "glyphs": {字: 倍數}}；量不到丟 MeasureError。

    字型不存在、名稱含濾鏡語法字元、字寬到碰到畫布邊緣，都算量不到。"""
    require_font(font_name)
    lines = probe_lines()
    with tempfile.TemporaryDirectory(prefix="font-widths-") as folder:
        srt = Path(folder) / "probe.srt"
        srt.write_text("".join(f"{number + 1}\n{cue_clock(number, 0)} --> {cue_clock(number, 999)}\n{line}\n\n"
                               for number, line in enumerate(lines)), encoding="utf-8")
        style = (f"FontName={font_name},FontSize={FONT_SIZE},PrimaryColour=&H00FFFFFF,"
                 "OutlineColour=&H00FFFFFF,BorderStyle=1,Outline=2,Shadow=0,Alignment=2,WrapStyle=2")
        command = [ffmpeg, "-hide_banner", "-nostdin", "-f", "lavfi", "-i",
                   f"color=c=black:s={CANVAS_WIDTH}x{CANVAS_HEIGHT}:r=1:d={len(lines)}",
                   "-vf", f"subtitles={srt}:force_style='{style}',bbox=min_val=60", "-f", "null", "-"]
        try:
            completed = subprocess.run(command, capture_output=True, text=True, errors="replace", check=False)
        except OSError as exc:
            raise MeasureError(f"ffmpeg 跑不起來：{exc}") from None
    if completed.returncode:
        tail = (completed.stderr.strip().splitlines() or ["沒有訊息"])[-1]
        raise MeasureError(f"ffmpeg 量測失敗（多半是缺 subtitles 或 bbox 濾鏡）：{tail[:200]}")
    if touches_canvas_edge(completed.stderr):
        raise MeasureError(f"測試字碰到量測畫布的邊緣：這個字型的字距超過行高的 {WIDEST_MEASURABLE:.1f} 倍，量不準")
    return ratios_from(read_widths(completed.stderr))


@lru_cache(maxsize=None)
def measured_widths(font_name: str, ffmpeg: str = "ffmpeg") -> subtitle_layout.GlyphWidths:
    facts = measure(font_name, ffmpeg)
    return subtitle_layout.measured_widths(f"{font_name} 實量", facts["full_wide"], facts["full_lean"],
                                           facts["glyphs"])


def default_ffmpeg() -> str | None:
    import burn_subtitles_ffmpeg     # 放在函式裡：那支腳本也會匯入本檔

    return burn_subtitles_ffmpeg.ffmpeg_command()


def for_font(font_name: str | None, ffmpeg: str | None = None) -> tuple[subtitle_layout.GlyphWidths, str]:
    """回傳 (字寬表, 一句說明)。font_name 是 None 就找燒字幕預設會用的字型。

    找不到字型或量不到時改用 WORST_WIDTHS（本機量過的字型裡最寬的值），寧可多報。
    """
    family = font_name
    if family is not None and font_check.font_name_problem(family):
        return subtitle_layout.WORST_WIDTHS, (f"[WARN] 字型名稱不能用（{font_check.font_name_problem(family)}），"
                                              "字寬改用保守值（最寬的估法，可能多報）")
    if family is None:
        found = font_check.find_cjk_font(None)
        family = found[0] if found else None
    if family is None:
        return subtitle_layout.WORST_WIDTHS, "[WARN] 找不到繁中字型，字寬改用保守值（最寬的估法，可能多報）"
    ffmpeg = ffmpeg or default_ffmpeg()
    if ffmpeg is None:
        return subtitle_layout.WORST_WIDTHS, (f"[WARN] 找不到 ffmpeg，量不了 {family} 的字寬，"
                                              "改用保守值（最寬的估法，可能多報）")
    try:
        return measured_widths(family, ffmpeg), f"[INFO] 字寬：依 {family} 在本機 libass 實量"
    except MeasureError as exc:
        return subtitle_layout.WORST_WIDTHS, (f"[WARN] 量不到 {family} 的字寬（{exc}），"
                                              "改用保守值（最寬的估法，可能多報）")


def listed_families() -> list[str]:
    """fontconfig 列出的繁中字型，每個字型取第一個名稱；隱藏的系統介面字型（名稱以 . 開頭）不算。"""
    if shutil.which("fc-list") is None:
        return []
    result = subprocess.run(["fc-list", ":lang=zh-tw", "family"], capture_output=True, text=True,
                            errors="replace", check=False)
    names = {line.split(",")[0].replace("\\", "").strip() for line in result.stdout.splitlines()}
    return sorted(name for name in names if name and not name.startswith("."))


def narrower_than_measured(widths: subtitle_layout.GlyphWidths, facts: dict) -> list[str]:
    """這張字寬表會把哪些字估得比實量窄。"""
    short = ["全形字"] if widths.wide("字") < facts["full_wide"] - 1e-9 else []
    return short + [char for char, ratio in facts["glyphs"].items() if widths.wide(char) < ratio - 1e-9]


def main() -> int:
    parser = argparse.ArgumentParser(description="用本機 libass 量字型的字寬")
    parser.add_argument("--font-name", action="append", default=[], help="要量的字型名稱，可重複")
    parser.add_argument("--all", action="store_true", help="量 fontconfig 列出的每個繁中字型")
    args = parser.parse_args()
    ffmpeg = default_ffmpeg()
    if ffmpeg is None:
        print("[ERR] 找不到 ffmpeg", file=sys.stderr)
        return 2
    families = list(args.font_name)
    if args.all:
        families += [name for name in listed_families() if name not in families]
    if not families:
        found = font_check.find_cjk_font(None)
        if not found:
            print("[ERR] 找不到繁中字型", file=sys.stderr)
            return 2
        families = [found[0]]
    failed = 0
    print("字型｜全形字距（行高的幾倍，最窄–最寬）｜最寬的半形字｜固定參考值｜保守值")
    for family in families:
        try:
            facts = measure(family, ffmpeg)
        except MeasureError as exc:
            failed += 1
            print(f"{family}｜量不到：{exc}")
            continue
        broadest = max(facts["glyphs"], key=facts["glyphs"].get)
        by_reference = narrower_than_measured(subtitle_layout.REFERENCE_WIDTHS, facts)
        by_worst = narrower_than_measured(subtitle_layout.WORST_WIDTHS, facts)
        print(f"{family}｜{facts['full_lean']:.3f}–{facts['full_wide']:.3f}｜"
              f"{broadest!r} {facts['glyphs'][broadest]:.3f}｜"
              f"{'夠寬' if not by_reference else f'會估窄 {len(by_reference)} 個字'}｜"
              f"{'夠寬' if not by_worst else '會估窄：' + ' '.join(by_worst)[:60]}")
    return 2 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_FONT_WIDTHS_PY_3DF8CE711F

# video-processing-automation/scripts/install_optional_video_tools.sh
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/install_optional_video_tools.sh")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/install_optional_video_tools.sh" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_INSTALL_OPTIONAL_VIDEO_TOOLS_SH_D4398C6F8B'
#!/usr/bin/env bash
set -euo pipefail

CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
PYTHON_TOOLS_HOME="${PYTHON_TOOLS_HOME:-$CODEX_HOME/python-tools}"
SENSEVOICE_HOME="${SENSEVOICE_HOME:-$CODEX_HOME/sensevoice}"
WHISPER_CPP_HOME="${WHISPER_CPP_HOME:-$CODEX_HOME/whisper-cpp}"
INSTALL_MACWHISPER="${INSTALL_MACWHISPER:-1}"
FORCE_MACWHISPER_UPDATE="${FORCE_MACWHISPER_UPDATE:-0}"
SENSEVOICE_TAG_PREFIX="runtime-llamacpp-"
WHISPER_MODEL_NAME="ggml-large-v3-turbo-q5_0.bin"
WHISPER_CLI_BREW="${WHISPER_CLI_BREW:-/opt/homebrew/opt/whisper-cpp/bin/whisper-cli}"
# The next two can be overridden so the tests can point at fake programs.
FFMPEG_FULL_BIN="${FFMPEG_FULL_BIN:-/opt/homebrew/opt/ffmpeg-full/bin}"
MACWHISPER_MW="${MACWHISPER_MW:-/Applications/MacWhisper.app/Contents/MacOS/mw}"
# --check gives ffmpeg this many seconds to list its filters; a wrapper or program that keeps
# calling itself would otherwise never return.
VIDEO_TOOLS_CHECK_TIMEOUT="${VIDEO_TOOLS_CHECK_TIMEOUT:-20}"

log() {
  printf '[video-tools] %s\n' "$*"
}

# The real whisper-cli program: the Homebrew build, or another one on PATH that is not our own
# wrapper in $PYTHON_TOOLS_HOME/bin (that wrapper only forwards, so finding it proves nothing).
# Used by both --check and write_wrappers so they agree. Prints the path, or nothing.
find_whisper_cli() {
  if [ -x "$WHISPER_CLI_BREW" ]; then
    printf '%s\n' "$WHISPER_CLI_BREW"
    return
  fi
  # Every whisper-cli on PATH, in order, skipping anything in our wrapper folder however that folder
  # is spelled (-ef on the folders: ~/.local/share/agent-tools/python-tools is the same folder).
  # Comparing the files instead would also skip the real program when the wrapper path is a link to it.
  local candidate
  while IFS= read -r candidate; do
    [ -n "$candidate" ] || continue
    if [ -d "$PYTHON_TOOLS_HOME/bin" ] && [ "$(dirname "$candidate")" -ef "$PYTHON_TOOLS_HOME/bin" ]; then
      continue
    fi
    printf '%s\n' "$candidate"
    return
  done < <(type -ap whisper-cli 2>/dev/null || true)
}

# The program a wrapper written by write_wrappers forwards to. Only a line that is exactly
# `exec "<path>" "$@"` counts (no quote inside the path, nothing after it, no CR at the end).
# Prints the path, or nothing when the file has no such line. Call it on a regular, readable file.
wrapper_target() {
  local line path
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in
      exec\ \"*\"\ \"\$@\")
        path="${line#exec \"}"
        path="${path%\" \"\$@\"}"
        case "$path" in
          *\"*) ;;
          *) printf '%s\n' "$path"; return 0 ;;
        esac
        ;;
    esac
  done < "$1"
}

# True when a path cannot be written between double quotes in a wrapper as it is: bash would
# expand $ and ` and read \ and " as quoting, so the wrapper would run some other path.
unsafe_in_wrapper() {
  case "$1" in
    *'$'* | *'`'* | *'\'* | *'"'*) return 0 ;;
  esac
  return 1
}

# True when $1 is one of the wrappers this script writes (that path, or the same file reached
# another way). A wrapper that forwards to one of them calls itself or loops A -> B -> A forever.
# Reached another way only counts when the file at the wrapper path really is a wrapper (a plain
# file with an exec line): a symlink or hard link there to the real program would otherwise be
# mistaken for our wrapper, and the install step replaces such a link with a normal wrapper.
is_own_wrapper() {
  local own
  for own in ffmpeg ffprobe whisper-cli sensevoice-cli macwhisper-cli; do
    own="$PYTHON_TOOLS_HOME/bin/$own"
    if [ "$1" = "$own" ]; then return 0; fi
    if [ -L "$own" ] || [ ! -f "$own" ] || [ ! -r "$own" ]; then continue; fi
    if [ -e "$1" ] && [ "$1" -ef "$own" ] && [ -n "$(wrapper_target "$own")" ]; then return 0; fi
  done
  return 1
}

# --check for one wrapper in $PYTHON_TOOLS_HOME/bin. $1 is the command name, $2 is 1 when the
# install step writes this wrapper (its program is installed), $3 is the program the install step
# would point it at (empty when unknown). The scripts reach these names
# through PATH, so a wrapper that is missing, not executable, or forwards to a program that is
# gone breaks them even when the program itself is installed. Uses report/missing from check_tools
# and leaves ok, missing, absent or broken in wrapper_state.
check_wrapper() {
  local name="$1" expected="$2" wanted="${3:-}" wrapper target="" problem=""
  wrapper="$PYTHON_TOOLS_HOME/bin/$name"
  wrapper_state=ok
  if [ ! -e "$wrapper" ] && [ ! -L "$wrapper" ]; then
    if [ "$expected" = "1" ]; then
      report "wrapper $name (not in $PYTHON_TOOLS_HOME/bin)" missing
      wrapper_problems=$((wrapper_problems + 1))
      wrapper_state=missing
    else
      log "absent   wrapper $name (its program is not installed, not counted)"
      wrapper_state=absent
    fi
    return 0
  fi
  if [ ! -e "$wrapper" ]; then
    problem="symlink to a file that is gone: $wrapper"
  elif [ ! -f "$wrapper" ]; then
    problem="not a regular file: $wrapper"
  elif [ ! -x "$wrapper" ]; then
    problem="not executable: $wrapper"
  elif [ ! -r "$wrapper" ]; then
    problem="not readable: $wrapper"
  else
    target="$(wrapper_target "$wrapper")"
    if [ -z "$target" ]; then
      problem="no exec \"<program>\" \"\$@\" line (empty, or not a wrapper this script writes): $wrapper"
    elif unsafe_in_wrapper "$target"; then
      problem="the program path has \$, \`, \\ or a quote, so the wrapper runs a different path: $target"
    elif is_own_wrapper "$target"; then
      problem="forwards to itself or to another wrapper here, so it never reaches a program: $target"
    elif [ ! -e "$target" ]; then
      problem="forwards to a program that is gone: $target"
    elif [ ! -f "$target" ]; then
      problem="forwards to something that is not a file: $target"
    elif [ ! -x "$target" ]; then
      problem="forwards to a program that is not executable: $target"
    elif [ "$expected" = "1" ] && [ -n "$wanted" ] && [ -e "$wanted" ] && ! [ "$target" -ef "$wanted" ]; then
      problem="forwards to $target, but the install step points it at $wanted"
    fi
  fi
  if [ -n "$problem" ]; then
    log "broken   wrapper $name: $problem"
    missing=$((missing + 1))
    wrapper_problems=$((wrapper_problems + 1))
    wrapper_state=broken
  else
    report "wrapper $name -> $target" ok
  fi
}

usage() {
  cat <<'USAGE'
Usage: install_optional_video_tools.sh [--check | --help]

  (no option)  Install or update FFmpeg Full + ImageMagick + whisper.cpp (+ MacWhisper) with
               Homebrew, the SenseVoice runtime and model, the whisper.cpp q5 model, then write
               the command wrappers. Downloads several hundred MB the first time.
  --check      Read-only: report whether everything the install step provides is present,
               including the command wrappers it writes to $PYTHON_TOOLS_HOME/bin: a missing
               one shows as "missing"; one that is not a file, not executable, has no exec line,
               or forwards to itself, another wrapper or a program that is gone shows as
               "broken". Both count as missing.
               Installs nothing. Exit 0 when nothing is missing, 1 otherwise.
  --help, -h   Show this help.

Only one of these may be given. Anything else (an empty string, an unknown option, or a
second argument) stops with exit code 2 before anything is installed.
USAGE
}

# Run "$@" (after the seconds in $1) and kill it when it takes longer; exit 137 means the limit
# was hit. The command runs in its own process group (set -m), and the watcher sends SIGKILL to
# that whole group: wrappers that exec each other keep one id, and a program that starts children
# (or calls itself without exec) leaves nothing behind holding the output pipe. SIGKILL cannot be
# caught (bash resets an alarm or catches SIGALRM, so `perl alarm` was not enough). macOS has no
# `timeout`, so this is plain bash (3.2 and 5.x). The watcher writes nothing to the output, so a
# command substitution around this does not wait for it.
run_limited() {
  local seconds="$1" pid watcher status=0
  shift
  set -m
  "$@" </dev/null &
  pid=$!
  set +m
  ( sleep "$seconds" && kill -9 -- "-$pid" ) >/dev/null 2>&1 &
  watcher=$!
  wait "$pid" || status=$?
  pkill -P "$watcher" >/dev/null 2>&1 || true
  kill "$watcher" >/dev/null 2>&1 || true
  wait "$watcher" 2>/dev/null || true
  return "$status"
}

# Sets check_limit to the --check time limit: VIDEO_TOOLS_CHECK_TIMEOUT when it is a whole number
# of seconds above 0 (abc, -1 or 0 would switch the watcher off or fail a healthy ffmpeg), else 20
# with a warning.
set_check_limit() {
  check_limit=20
  case "$VIDEO_TOOLS_CHECK_TIMEOUT" in
    [1-9] | [1-9]*[0-9])
      case "$VIDEO_TOOLS_CHECK_TIMEOUT" in
        *[!0-9]*) ;;
        *) check_limit="$VIDEO_TOOLS_CHECK_TIMEOUT"; return 0 ;;
      esac
      ;;
  esac
  log "warn     VIDEO_TOOLS_CHECK_TIMEOUT='$VIDEO_TOOLS_CHECK_TIMEOUT' is not a whole number of seconds above 0; using 20"
}

check_tools() {
  missing=0
  wrapper_problems=0
  report() {
    if [ "$2" = "ok" ]; then log "ok       $1"; else log "missing  $1"; missing=$((missing + 1)); fi
  }
  # The ffmpeg wrappers come first: running ffmpeg for the filter check through a wrapper that
  # forwards to itself (or to the ffprobe wrapper and back) would never finish.
  ffmpeg_expected=0
  if [ -x "$FFMPEG_FULL_BIN/ffmpeg" ]; then ffmpeg_expected=1; fi
  check_wrapper ffmpeg "$ffmpeg_expected" "$FFMPEG_FULL_BIN/ffmpeg"
  ffmpeg_wrapper_state="$wrapper_state"
  check_wrapper ffprobe "$ffmpeg_expected" "$FFMPEG_FULL_BIN/ffprobe"
  if [ "$ffmpeg_wrapper_state" = "broken" ]; then
    log "skipped  ffmpeg filter check (the ffmpeg wrapper is broken; fix it, then run --check again)"
  else
    # read the whole list first: under pipefail, `ffmpeg | grep -q` fails when grep exits early
    filters=""
    filter_status=0
    set_check_limit
    if command -v ffmpeg >/dev/null 2>&1; then
      filters="$(run_limited "$check_limit" ffmpeg -hide_banner -filters 2>/dev/null)" || filter_status=$?
    fi
    if [ "$filter_status" -eq 137 ]; then
      log "broken   ffmpeg gave no filter list within $check_limit s (a wrapper or program that keeps calling itself?): $(command -v ffmpeg)"
      missing=$((missing + 1))
    elif grep -q ' subtitles ' <<<"$filters" && grep -q ' drawtext ' <<<"$filters"; then
      report "ffmpeg with subtitles + drawtext filters" ok
    else
      report "ffmpeg with subtitles + drawtext filters (FFmpeg Full)" missing
    fi
  fi
  if command -v magick >/dev/null 2>&1; then report "ImageMagick (magick)" ok; else report "ImageMagick (magick)" missing; fi
  if [ -n "$(find_whisper_cli)" ]; then
    report "whisper.cpp (whisper-cli)" ok
  else
    report "whisper.cpp (whisper-cli)" missing
  fi
  if [ -f "$WHISPER_CPP_HOME/models/$WHISPER_MODEL_NAME" ]; then report "whisper.cpp model $WHISPER_MODEL_NAME" ok
  else report "whisper.cpp model $WHISPER_MODEL_NAME" missing; fi
  if [ -x "$SENSEVOICE_HOME/bin/sensevoice-cli" ]; then report "SenseVoice runtime" ok; else report "SenseVoice runtime" missing; fi
  for model_file in sensevoice-small-q8.gguf fsmn-vad.gguf; do
    if [ -f "$SENSEVOICE_HOME/models/$model_file" ]; then report "SenseVoice model $model_file" ok
    else report "SenseVoice model $model_file" missing; fi
  done
  if [ -x "$MACWHISPER_MW" ]; then report "MacWhisper CLI (optional)" ok
  else log "absent   MacWhisper CLI (optional, not counted)"; fi
  # The other wrappers write_wrappers would write; each is expected only when its program is installed.
  whisper_path="$(find_whisper_cli)"
  if [ -n "$whisper_path" ]; then check_wrapper whisper-cli 1 "$whisper_path"; else check_wrapper whisper-cli 0; fi
  if [ -x "$SENSEVOICE_HOME/bin/sensevoice-cli" ]; then
    check_wrapper sensevoice-cli 1 "$SENSEVOICE_HOME/bin/sensevoice-cli"
  else check_wrapper sensevoice-cli 0; fi
  if [ -x "$MACWHISPER_MW" ]; then check_wrapper macwhisper-cli 1 "$MACWHISPER_MW"; else check_wrapper macwhisper-cli 0; fi
  if [ "$wrapper_problems" -gt 0 ]; then
    log "fix wrappers: run this script with no option to rewrite them; delete a wrapper whose program you removed on purpose"
  fi
  log "check done: $missing missing"
  [ "$missing" -eq 0 ]
}

if [ "$#" -gt 1 ]; then
  echo "Too many arguments: only one of --check or --help is allowed" >&2
  usage >&2
  exit 2
fi
if [ "$#" -eq 1 ]; then
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --check)
      if check_tools; then exit 0; else exit 1; fi
      ;;
    *)
      echo "Unknown option: '$1'" >&2
      usage >&2
      exit 2
      ;;
  esac
fi

sha256_check() {
  expected="$1"
  file="$2"
  if command -v shasum >/dev/null 2>&1; then
    printf '%s  %s\n' "$expected" "$file" | shasum -a 256 -c -
  elif command -v sha256sum >/dev/null 2>&1; then
    printf '%s  %s\n' "$expected" "$file" | sha256sum -c -
  else
    echo "A SHA-256 tool is required." >&2
    exit 1
  fi
}


# Newest stable release whose tag starts with a prefix, plus the asset's SHA-256.
# Prints "<download-url> <sha256> <tag>"; refuses to continue without a published digest.
github_latest_asset() {
  repo="$1"
  tag_prefix="$2"
  asset="$3"
  curl --http1.1 -fsSL --retry 5 --retry-delay 2 \
    -H "Accept: application/vnd.github+json" \
    "https://api.github.com/repos/$repo/releases?per_page=50" \
    | python3 -c '
import json, sys
prefix, asset = sys.argv[1], sys.argv[2]
for release in json.load(sys.stdin):
    if release.get("draft") or release.get("prerelease"):
        continue
    if not release.get("tag_name", "").startswith(prefix):
        continue
    for item in release.get("assets", []):
        if item.get("name") == asset:
            digest = (item.get("digest") or "").removeprefix("sha256:")
            if not digest:
                sys.exit("release asset has no published SHA-256 digest: " + asset)
            print(item["browser_download_url"], digest, release["tag_name"])
            sys.exit(0)
    sys.exit("asset missing from newest matching release: " + asset)
sys.exit("no stable release matches tag prefix: " + prefix)
' "$tag_prefix" "$asset"
}

# Current SHA-256 of a Hugging Face LFS file on the main branch.
hf_sha256() {
  repo="$1"
  file="$2"
  curl --http1.1 -fsSL --retry 5 --retry-delay 2 \
    "https://huggingface.co/api/models/$repo/tree/main" \
    | python3 -c '
import json, sys
name = sys.argv[1]
for item in json.load(sys.stdin):
    if item.get("path") == name:
        oid = (item.get("lfs") or {}).get("oid", "")
        if not oid:
            sys.exit("no LFS SHA-256 published for: " + name)
        print(oid)
        sys.exit(0)
sys.exit("file not found on main branch: " + name)
' "$file"
}
download_with_resume() {
  url="$1"
  target="$2"
  mkdir -p "$(dirname "$target")"
  expected_size="$(
    curl --http1.1 -fsIL "$url" \
      | tr -d '\r' \
      | awk 'tolower($1) == "content-length:" { size=$2 } END { print size }'
  )"
  if [ -n "$expected_size" ] && [ -f "$target" ]; then
    actual_size="$(wc -c < "$target" | tr -d ' ')"
    if [ "$actual_size" = "$expected_size" ]; then
      log "download already complete: $target"
      return
    fi
    if [ "$actual_size" -gt "$expected_size" ]; then
      rm "$target"
    fi
  fi
  curl --http1.1 -fL -C - --retry 5 --retry-delay 2 "$url" -o "$target"
}

install_macos_tools() {
  if ! command -v brew >/dev/null 2>&1; then
    echo "Homebrew is required on macOS." >&2
    exit 1
  fi
  brew install ffmpeg-full imagemagick whisper-cpp
  if [ "$INSTALL_MACWHISPER" = "1" ]; then
    if brew list --cask macwhisper >/dev/null 2>&1; then
      brew upgrade --cask macwhisper || true
    elif [ -d /Applications/MacWhisper.app ] && [ "$FORCE_MACWHISPER_UPDATE" != "1" ]; then
      log "MacWhisper exists outside Homebrew; set FORCE_MACWHISPER_UPDATE=1 to replace it."
    else
      if [ "$FORCE_MACWHISPER_UPDATE" = "1" ]; then
        brew install --cask --force macwhisper
      else
        brew install --cask macwhisper
      fi
    fi
  fi
}

install_sensevoice() {
  os="$(uname -s)"
  arch="$(uname -m)"
  case "$os/$arch" in
    Darwin/arm64) asset="funasr-llamacpp-macos-arm64.tar.gz" ;;
    Linux/aarch64|Linux/arm64) asset="funasr-llamacpp-linux-arm64.tar.gz" ;;
    Linux/x86_64) asset="funasr-llamacpp-linux-x64-avx2.tar.gz" ;;
    *)
      log "No official SenseVoice binary for $os/$arch; install the official runtime manually."
      return
      ;;
  esac

  read -r url digest tag < <(github_latest_asset "QwenAudio/SenseVoice" "$SENSEVOICE_TAG_PREFIX" "$asset")
  log "SenseVoice runtime latest release: $tag"
  temp_dir="$(mktemp -d)"
  trap 'rm -rf "$temp_dir"' EXIT
  archive="$temp_dir/$asset"
  download_with_resume "$url" "$archive"
  sha256_check "$digest" "$archive"
  tar -xzf "$archive" -C "$temp_dir"
  mkdir -p "$SENSEVOICE_HOME/bin" "$SENSEVOICE_HOME/models"
  install -m 755 "$temp_dir/llama-funasr-sensevoice" "$SENSEVOICE_HOME/bin/sensevoice-cli"

  sensevoice_model="$SENSEVOICE_HOME/models/sensevoice-small-q8.gguf"
  download_with_resume \
    "https://huggingface.co/FunAudioLLM/SenseVoiceSmall-GGUF/resolve/main/sensevoice-small-q8.gguf" \
    "$sensevoice_model"
  expected_digest="$(hf_sha256 FunAudioLLM/SenseVoiceSmall-GGUF sensevoice-small-q8.gguf)"
  sha256_check "$expected_digest" "$sensevoice_model"

  vad_model="$SENSEVOICE_HOME/models/fsmn-vad.gguf"
  download_with_resume \
    "https://huggingface.co/FunAudioLLM/fsmn-vad-GGUF/resolve/main/fsmn-vad.gguf" \
    "$vad_model"
  expected_digest="$(hf_sha256 FunAudioLLM/fsmn-vad-GGUF fsmn-vad.gguf)"
  sha256_check "$expected_digest" "$vad_model"
}

install_whisper_model() {
  model="$WHISPER_CPP_HOME/models/$WHISPER_MODEL_NAME"
  download_with_resume \
    "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/$WHISPER_MODEL_NAME" \
    "$model"
  expected_digest="$(hf_sha256 ggerganov/whisper.cpp "$WHISPER_MODEL_NAME")"
  sha256_check "$expected_digest" "$model"
}

# Write one wrapper, unless its target is itself or another of these wrappers (the same file
# reached another way included): that wrapper would call itself forever. The new file is written
# beside it and moved into place, so a symlink sitting at the wrapper's path (to the program, or to
# a folder) is replaced, never written through. A wrapper that cannot be written is reported and
# counted in wrapper_write_failures; the others are still written.
write_wrapper() {
  local name="$1" target="$2" path="$PYTHON_TOOLS_HOME/bin/$1" temp
  if unsafe_in_wrapper "$target"; then
    log "not writing wrapper $name: the program path has \$, \`, \\ or a quote, which a wrapper cannot run as written: $target"
    wrapper_write_failures=$((wrapper_write_failures + 1))
    return 0
  fi
  if is_own_wrapper "$target"; then
    log "not writing wrapper $name: its target $target is one of the wrappers in $PYTHON_TOOLS_HOME/bin"
    wrapper_write_failures=$((wrapper_write_failures + 1))
    return 0
  fi
  if [ -d "$path" ] && [ ! -L "$path" ]; then
    log "not writing wrapper $name: $path is a folder"
    wrapper_write_failures=$((wrapper_write_failures + 1))
    return 0
  fi
  temp="$PYTHON_TOOLS_HOME/bin/.$name.new.$$"
  if ! cat > "$temp" 2>/dev/null <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "$target" "\$@"
SH
  then
    rm -f "$temp"
    log "could not write wrapper $name: $PYTHON_TOOLS_HOME/bin is not writable"
    wrapper_write_failures=$((wrapper_write_failures + 1))
    return 0
  fi
  chmod 755 "$temp"
  # a symlink at the path (even one to a folder) is removed first, so mv puts the file there
  if [ -L "$path" ]; then rm -f "$path"; fi
  if ! mv -f "$temp" "$path" 2>/dev/null || [ ! -f "$path" ] || [ -L "$path" ]; then
    rm -f "$temp"
    log "could not write wrapper $name at $path (locked, or not a plain file afterwards)"
    wrapper_write_failures=$((wrapper_write_failures + 1))
  fi
}

# Returns non-zero when any wrapper could not be written (after trying all of them).
write_wrappers() {
  wrapper_write_failures=0
  mkdir -p "$PYTHON_TOOLS_HOME/bin"
  if [ -x "$FFMPEG_FULL_BIN/ffmpeg" ]; then
    for command_name in ffmpeg ffprobe; do
      write_wrapper "$command_name" "$FFMPEG_FULL_BIN/$command_name"
    done
  fi
  whisper_path="$(find_whisper_cli)"
  if [ -n "$whisper_path" ]; then
    write_wrapper whisper-cli "$whisper_path"
  else
    log "whisper-cli binary is unavailable; wrapper not created (install whisper.cpp, then run this again)."
    wrapper_write_failures=$((wrapper_write_failures + 1))
  fi
  if [ -x "$SENSEVOICE_HOME/bin/sensevoice-cli" ]; then
    write_wrapper sensevoice-cli "$SENSEVOICE_HOME/bin/sensevoice-cli"
  fi
  if [ -x "$MACWHISPER_MW" ]; then
    write_wrapper macwhisper-cli "$MACWHISPER_MW"
  fi
  if [ "$wrapper_write_failures" -gt 0 ]; then
    log "$wrapper_write_failures wrapper(s) were not written; see the lines above"
    return 1
  fi
}

case "$(uname -s)" in
  Darwin)
    install_macos_tools
    ;;
  *)
    log "Install ffmpeg-full/libass, ImageMagick, and whisper.cpp with the OS package manager."
    ;;
esac

install_sensevoice
install_whisper_model
if ! write_wrappers; then
  exit 1
fi
log "optional video tools installed"
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_INSTALL_OPTIONAL_VIDEO_TOOLS_SH_D4398C6F8B
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/install_optional_video_tools.sh"

# video-processing-automation/scripts/install_whisperx.sh
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/install_whisperx.sh")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/install_whisperx.sh" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_INSTALL_WHISPERX_SH_6ABACD0DC5'
#!/usr/bin/env bash
# Shared WhisperX runtime for Codex, Claude Code and AntiGravity: one local venv plus the
# `whisperx-python` wrapper in the shared python-tools bin, like audio-to-md-python.
# The venv is rebuilt on every computer and never goes into Google Drive, chezmoi, Git or LazyPack.
set -euo pipefail

CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
PYTHON_TOOLS_HOME="${PYTHON_TOOLS_HOME:-$CODEX_HOME/python-tools}"
WHISPERX_HOME="${WHISPERX_HOME:-$CODEX_HOME/whisperx}"
# The newest whisperx is installed (LazyPack installs never pin package versions).
WHISPERX_SPEC="${WHISPERX_SPEC:-whisperx}"
# Python compatibility ceiling: whisperx supports Python 3.10-3.13 (not 3.14 yet); 3.12 was tested on Apple silicon.
WHISPERX_PYTHON_SERIES="${WHISPERX_PYTHON_SERIES:-3.12}"
HF_TOKEN_FILE="${HF_TOKEN_FILE:-$CODEX_HOME/secrets/huggingface_api_key}"
VENV="$WHISPERX_HOME/.venv"
WRAPPER="$PYTHON_TOOLS_HOME/bin/whisperx-python"

log() {
  printf '[whisperx] %s\n' "$*"
}

usage() {
  cat <<'USAGE'
Usage: install_whisperx.sh [--check | --help]

  (no option)  Create or update $CODEX_HOME/whisperx/.venv with uv (Python 3.12), install or
               upgrade the newest whisperx (with torch and pyannote; about 1 GB), check the import,
               then write the whisperx-python wrapper to $PYTHON_TOOLS_HOME/bin.
  --check      Read-only: report the venv, the installed WhisperX version, the wrapper and whether
               the Hugging Face token file for speaker diarization exists (never its content).
               Exit 0 when the runtime and wrapper are ready, 1 otherwise.
  --help, -h   Show this help.

Models download on first use into the Hugging Face cache (~/.cache/huggingface):
large-v3-turbo (about 1.5 GB, shared with faster-whisper), the wav2vec2 alignment model of the
language (Chinese about 1.2 GB) and pyannote/speaker-diarization-community-1 (needs the token
and the model's terms accepted on huggingface.co).
USAGE
}

# Minor series ("3.12") recorded in the venv's pyvenv.cfg; empty when there is none.
venv_series() {
  local cfg="$VENV/pyvenv.cfg" line version
  [ -f "$cfg" ] || return 0
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in
      version_info*|version*)
        version="${line#*=}"
        version="${version// /}"
        printf '%s\n' "$(printf '%s' "$version" | cut -d. -f1-2)"
        return 0
        ;;
    esac
  done < "$cfg"
}

installed_version() {
  [ -x "$VENV/bin/python" ] || return 0
  "$VENV/bin/python" -c 'import importlib.metadata as m; print(m.version("whisperx"))' 2>/dev/null || true
}

wrapper_target() {
  local line path
  [ -f "$WRAPPER" ] || return 0
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in
      exec\ \"*\"\ \"\$@\")
        path="${line#exec \"}"
        path="${path%\" \"\$@\"}"
        printf '%s\n' "$path"
        return 0
        ;;
    esac
  done < "$WRAPPER"
}

check_runtime() {
  local problems=0 version target series
  series="$(venv_series)"
  if [ -x "$VENV/bin/python" ]; then
    log "ok       venv $VENV (Python ${series:-unknown})"
  else
    log "missing  venv $VENV"
    problems=$((problems + 1))
  fi
  version="$(installed_version)"
  if [ -n "$version" ]; then
    log "ok       whisperx $version"
  else
    log "missing  whisperx in $VENV"
    problems=$((problems + 1))
  fi
  target="$(wrapper_target)"
  if [ ! -e "$WRAPPER" ]; then
    log "missing  wrapper $WRAPPER"
    problems=$((problems + 1))
  elif [ ! -x "$WRAPPER" ]; then
    log "broken   wrapper is not executable: $WRAPPER"
    problems=$((problems + 1))
  elif [ -z "$target" ] || ! [ "$target" -ef "$VENV/bin/python" ]; then
    log "broken   wrapper forwards to '${target:-nothing}', expected $VENV/bin/python"
    problems=$((problems + 1))
  else
    log "ok       wrapper whisperx-python -> $target"
  fi
  if [ -s "$HF_TOKEN_FILE" ]; then
    log "ok       Hugging Face token file exists (speaker diarization)"
  else
    log "absent   Hugging Face token file $HF_TOKEN_FILE (only --speakers on|auto needs it, not counted)"
  fi
  log "check done: $problems problem(s)"
  [ "$problems" -eq 0 ]
}

write_wrapper() {
  local temp
  mkdir -p "$PYTHON_TOOLS_HOME/bin"
  case "$VENV" in
    *'$'* | *'`'* | *'\'* | *'"'*)
      log "not writing wrapper: the venv path has \$, \`, \\ or a quote: $VENV"
      return 1
      ;;
  esac
  temp="$PYTHON_TOOLS_HOME/bin/.whisperx-python.new.$$"
  cat > "$temp" <<SH
#!/usr/bin/env bash
set -euo pipefail
# pyannote sends anonymous usage metrics unless this is 0; keep diarization runs local.
export PYANNOTE_METRICS_ENABLED="\${PYANNOTE_METRICS_ENABLED:-0}"
export HF_HUB_DISABLE_TELEMETRY="\${HF_HUB_DISABLE_TELEMETRY:-1}"
exec "$VENV/bin/python" "\$@"
SH
  chmod 755 "$temp"
  if [ -L "$WRAPPER" ]; then rm -f "$WRAPPER"; fi
  mv -f "$temp" "$WRAPPER"
  log "wrapper written: $WRAPPER"
}

install_runtime() {
  local series
  if ! command -v uv >/dev/null 2>&1; then
    echo "uv is required (brew install uv, or LazyPack Item 34)." >&2
    exit 1
  fi
  series="$(venv_series)"
  if [ -n "$series" ] && [ "$series" != "$WHISPERX_PYTHON_SERIES" ]; then
    echo "$VENV was made with Python $series, not $WHISPERX_PYTHON_SERIES." >&2
    echo "Move it to the Trash first (trash \"$VENV\"), then run this script again." >&2
    exit 1
  fi
  uv python install "$WHISPERX_PYTHON_SERIES"
  mkdir -p "$WHISPERX_HOME"
  uv venv --python "$WHISPERX_PYTHON_SERIES" --allow-existing "$VENV"
  uv pip install --python "$VENV/bin/python" --upgrade "$WHISPERX_SPEC"
  # the import check hides the same known-harmless torchcodec warning that transcribe_whisperx.py hides
  PYANNOTE_METRICS_ENABLED=0 PYTHONWARNINGS="ignore::UserWarning" "$VENV/bin/python" -c '
import importlib.metadata as m
import torch, whisperx  # noqa: F401
from whisperx.diarize import DiarizationPipeline  # noqa: F401
print("import ok whisperx", m.version("whisperx"), "torch", torch.__version__,
      "mps", torch.backends.mps.is_available())
'
  write_wrapper
}

if [ "$#" -gt 1 ]; then
  echo "Too many arguments: only one of --check or --help is allowed" >&2
  usage >&2
  exit 2
fi
if [ "$#" -eq 1 ]; then
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --check) if check_runtime; then exit 0; else exit 1; fi ;;
    *) echo "Unknown option: '$1'" >&2; usage >&2; exit 2 ;;
  esac
fi

install_runtime
check_runtime
log "WhisperX runtime installed"
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_INSTALL_WHISPERX_SH_6ABACD0DC5
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/install_whisperx.sh"

# video-processing-automation/scripts/make_vertical.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/make_vertical.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/make_vertical.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_MAKE_VERTICAL_PY_8CED7658D1'
#!/usr/bin/env python3
"""把橫式影片做成 9:16 直式版：原畫面完整保留，上下空白用模糊放大的同一畫面填滿。

只在使用者明確要直式版時使用；預設流程維持原始比例。
前景畫面等比縮放、不裁切，螢幕示範的介面與已燒字幕都會完整留在畫面內；
被放大裁切的只有當背景的模糊層。輸出先寫本機暫存檔，驗證尺寸與時長後才複製到 --out。

輸入已經燒了字幕時，用 --background 給同一段、沒燒字幕的影片：背景改取自它。不給的話背景
取自輸入本身，燒上去的字也會被放大，模糊之後仍看得出殘影。

用法：
  python3 make_vertical.py 已燒字幕.mp4 --background 沒燒字幕.mp4 --out 輸出_9x16.mp4
  python3 make_vertical.py 沒有字幕的輸入.mp4 --out 輸出_9x16.mp4 [--width 1080 --height 1920]
結束代碼：0 成功；2 檔案或參數問題（含 --out 是資料夾或會蓋掉輸入與背景影片，背景影片不存在、
沒有影像軌、尺寸或長度和輸入不合）；其他非 0 是 ffmpeg 失敗或輸出驗證不過。
"""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import edit_plan
import probe_media

# 背景影片和輸入的畫面長度可以差多少秒：燒字幕重新編碼只差幾格，差更多多半是給錯檔。
BACKGROUND_DRIFT = 0.5


def build_filter(width: int, height: int, blur: float, background_from: float | None = None) -> str:
    """背景：放大到蓋滿畫布再模糊；前景：等比縮到畫布內，置中疊上去。

    給了 background_from 就代表背景取自第二個輸入，數字是第一個輸入的畫面從第幾秒開始（手機檔
    的畫面常比聲音晚一點）：背景的第一格對齊那一格，兩邊才不會一前一後。
    輸出的每一格仍照第一個輸入的時間走：先拿它鋪一層底定住節奏，再整面蓋上背景。
    - format：背景先去掉透明度，免得底下那層（有字幕的輸入）透出來。
    - shortest：背景比較長時，在輸入結束的地方停住，成片不會多一截。背景比較短時不用另外補：
      最後那層 overlay 會一直重複背景的最後一格，直到輸入結束。
    """
    cover = (f"scale={width}:{height}:force_original_aspect_ratio=increase,"
             f"crop={width}:{height},gblur=sigma={blur}")
    if background_from is not None:
        backdrop = (
            f"[0:v]split=2[pace][content];[pace]scale={width}:{height}[canvas];"
            f"[1:v]format=yuv420p,setpts=PTS-STARTPTS+{background_from:.6f}/TB,{cover}[cover];"
            "[canvas][cover]overlay=shortest=1[blurred]"
        )
    else:
        backdrop = f"[0:v]split=2[backdrop][content];[backdrop]{cover}[blurred]"
    return (
        f"{backdrop};"
        f"[content]scale={width}:{height}:force_original_aspect_ratio=decrease,"
        "scale=trunc(iw/2)*2:trunc(ih/2)*2[fitted];"
        "[blurred][fitted]overlay=(W-w)/2:(H-h)/2,setsar=1,format=yuv420p[vertical]"
    )


def picture_seconds(facts: dict) -> float | None:
    """畫面有多長。聲音可能比畫面長，所以先看影像軌；影像軌沒記長度（例如 mkv）才用整個檔的。"""
    return facts["seconds"] if facts["video_seconds"] is None else facts["video_seconds"]


def background_problem(source: Path, background: Path, out: Path) -> str | None:
    """--background 給的檔能不能用；可以用回傳 None，否則回傳一句原因。"""
    if not background.is_file():
        return f"找不到背景影片：{background}"
    if edit_plan.same_file(background, source):
        return "--background 和輸入是同一個檔，背景還是會有字幕；請給沒燒字幕的那一支"
    if edit_plan.same_file(background, out):
        return "輸出不能覆寫背景影片"
    facts = {}
    for label, path in (("輸入", source), ("背景影片", background)):
        try:
            facts[label] = probe_media.measure(path)
        except subprocess.SubprocessError:
            return f"{label} {path} 不是可讀的影片"
        except ValueError as exc:                     # 只有聲音、沒有畫面的檔
            return f"{label} {path} 不能用：{exc}"
        if picture_seconds(facts[label]) is None:
            return f"讀不到{label} {path} 的片長"
    sizes = [f"{item['shown_width']}x{item['shown_height']}" for item in facts.values()]
    if sizes[0] != sizes[1]:
        return f"背景影片是 {sizes[1]}、輸入是 {sizes[0]}，尺寸不同；請給燒字幕之前的同一段影片"
    lengths = [picture_seconds(item) for item in facts.values()]
    if abs(lengths[0] - lengths[1]) > BACKGROUND_DRIFT:
        return (f"背景影片的畫面長 {lengths[1]:.2f} 秒、輸入長 {lengths[0]:.2f} 秒，差超過 {BACKGROUND_DRIFT:g} 秒；"
                "請給燒字幕之前的同一段影片")
    return None


def probe(path: Path) -> tuple[int, int, float]:
    """回傳 (寬, 高, 秒數)。"""
    size = subprocess.run(
        ["ffprobe", "-loglevel", "error", "-of", "csv=p=0",
         "-show_entries", "stream=width,height", "-select_streams", "v:0", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout
    duration = subprocess.run(
        ["ffprobe", "-loglevel", "error", "-of", "csv=p=0", "-show_entries", "format=duration", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout
    for line in size.splitlines():
        fields = [field.strip() for field in line.split(",") if field.strip()]
        if len(fields) >= 2 and fields[0].isdigit() and fields[1].isdigit():
            return int(fields[0]), int(fields[1]), float(duration.strip())
    raise ValueError(f"讀不到 {path} 的畫面尺寸")


def main() -> int:
    parser = argparse.ArgumentParser(description="橫式影片轉 9:16（模糊背景填充，內容不裁切）")
    parser.add_argument("input", type=Path, help="輸入影片（要字幕就先用已燒字幕版）")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--background", type=Path,
                        help="同一段、沒燒字幕的影片，模糊背景改取自它；輸入已燒字幕時要給，背景才不會有字幕殘影")
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--blur", type=edit_plan.finite_argument, default=24.0, help="背景模糊強度（gblur sigma），預設 24")
    parser.add_argument("--crf", type=int, default=20)
    parser.add_argument("--preset", default="medium")
    args = parser.parse_args()

    if not args.input.is_file():
        print(f"[ERR] 找不到輸入檔：{args.input}", file=sys.stderr)
        return 2
    if args.width <= 0 or args.height <= 0 or args.width % 2 or args.height % 2:
        print("[ERR] --width／--height 必須是正偶數（H.264 限制）", file=sys.stderr)
        return 2
    if edit_plan.same_file(args.input, args.out):
        print("[ERR] 輸出不能覆寫輸入影片", file=sys.stderr)
        return 2
    if args.out.is_dir():
        print(f"[ERR] --out 要寫到檔名，{args.out} 是資料夾", file=sys.stderr)
        return 2
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        print("[ERR] 找不到 ffmpeg／ffprobe", file=sys.stderr)
        return 2

    background_from = None
    if args.background is None:
        print("[WARN] 沒給 --background，模糊背景取自輸入本身：輸入已燒字幕的話，背景會出現放大的字幕殘影，"
              "請加 --background <沒燒字幕的同一段影片> 重跑；輸入沒有字幕就不用管這一行", file=sys.stderr)
    else:
        problem = background_problem(args.input, args.background, args.out)
        if problem:
            print(f"[ERR] {problem}", file=sys.stderr)
            return 2
        background_from = probe_media.measure(args.input)["video_start"]

    try:
        source_duration = probe(args.input)[2]
    except (subprocess.SubprocessError, ValueError) as exc:
        print(f"[ERR] 無法讀取輸入：{exc}", file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory(prefix="vertical-") as temp_dir:
        temp_output = Path(temp_dir) / f"vertical{args.out.suffix or '.mp4'}"
        command = [
            "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(args.input), *(["-i", str(args.background)] if args.background else []),
            "-filter_complex", build_filter(args.width, args.height, args.blur, background_from),
            "-map", "[vertical]", "-map", "0:a?",
            "-c:v", "libx264", "-crf", str(args.crf), "-preset", args.preset,
            "-ac", "2", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",  # 單聲道＋192k 會讓 ffmpeg 9.1 的 aac 卡住
            str(temp_output),
        ]
        completed = subprocess.run(command, check=False)
        if completed.returncode:
            print(f"[ERR] ffmpeg 轉直式失敗，退出碼 {completed.returncode}", file=sys.stderr)
            return completed.returncode
        try:
            width, height, duration = probe(temp_output)
        except (subprocess.SubprocessError, ValueError) as exc:
            print(f"[ERR] 無法驗證輸出：{exc}", file=sys.stderr)
            return 1
        if (width, height) != (args.width, args.height):
            print(f"[ERR] 輸出尺寸 {width}x{height}，應為 {args.width}x{args.height}", file=sys.stderr)
            return 1
        if abs(duration - source_duration) > 1.0:
            print(f"[ERR] 輸出 {duration:.2f}s 與來源 {source_duration:.2f}s 差太多", file=sys.stderr)
            return 1
        args.out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(temp_output, args.out)
        if args.out.stat().st_size != temp_output.stat().st_size:
            print(f"[ERR] 複製到 {args.out} 後大小不符，請重跑", file=sys.stderr)
            return 1
    backdrop = f"模糊背景取自 {args.background.name}" if args.background else "模糊背景"
    print(f"[OK] 直式版 {args.width}x{args.height}（{backdrop}、內容未裁切）：{args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_MAKE_VERTICAL_PY_8CED7658D1

# video-processing-automation/scripts/mix_audio.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/mix_audio.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/mix_audio.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_MIX_AUDIO_PY_ED8F86FB64'
#!/usr/bin/env python3
"""Mix background music under an existing video's speech with FFmpeg."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

import edit_plan


def has_audio(path: Path) -> bool:
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a",
            "-show_entries",
            "stream=index",
            "-of",
            "json",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return bool(json.loads(result.stdout).get("streams"))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Mix looping BGM under speech without changing video framing."
    )
    parser.add_argument("video", type=Path)
    parser.add_argument("music", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--music-volume", type=edit_plan.finite_argument, default=0.16)
    parser.add_argument(
        "--no-duck",
        action="store_true",
        help="Use a constant music level instead of lowering it under speech.",
    )
    parser.add_argument("--target-lufs", type=edit_plan.finite_argument, default=-16.0)
    args = parser.parse_args()

    for tool in ("ffmpeg", "ffprobe"):
        if shutil.which(tool) is None:
            print(f"Required command is unavailable: {tool}", file=sys.stderr)
            return 2
    for path in (args.video, args.music):
        if not path.is_file():
            print(f"Input file does not exist: {path}", file=sys.stderr)
            return 2
        if edit_plan.same_file(args.out, path):
            print(f"[ERR] 輸出不能覆寫輸入檔 {path}", file=sys.stderr)
            return 2
    if not 0 < args.music_volume <= 1:
        print("--music-volume must be greater than 0 and at most 1.", file=sys.stderr)
        return 2
    if not has_audio(args.video):
        print("The source video has no audio stream to mix with.", file=sys.stderr)
        return 2
    if not has_audio(args.music):
        print("The music input has no audio stream.", file=sys.stderr)
        return 2

    args.out.parent.mkdir(parents=True, exist_ok=True)
    # True-peak target -2 dB: AAC encoding raises it by about 0.2 dB, so -1.5 landed
    # at about -1.3 and failed voice-reply's -1.5 delivery check (measured 2026-12-06).
    if args.no_duck:
        filter_complex = (
            f"[1:a:0]volume={args.music_volume}[music];"
            "[0:a:0][music]amix=inputs=2:duration=first:dropout_transition=2,"
            f"loudnorm=I={args.target_lufs}:TP=-2:LRA=11[mix]"
        )
    else:
        filter_complex = (
            f"[1:a:0]volume={args.music_volume}[music];"
            "[music][0:a:0]sidechaincompress="
            "threshold=0.025:ratio=10:attack=20:release=500[ducked];"
            "[0:a:0][ducked]amix=inputs=2:duration=first:dropout_transition=2,"
            f"loudnorm=I={args.target_lufs}:TP=-2:LRA=11[mix]"
        )

    command = [
        "ffmpeg",
        "-y",
        "-i",
        str(args.video),
        "-stream_loop",
        "-1",
        "-i",
        str(args.music),
        "-filter_complex",
        filter_complex,
        "-map",
        "0:v:0",
        "-map",
        "[mix]",
        "-c:v",
        "copy",
        "-ac",
        "2",  # 單聲道＋192k 會讓 ffmpeg 9.1 的 aac 卡住
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "48000",
        "-shortest",
        "-movflags",
        "+faststart",
        str(args.out),
    ]
    completed = subprocess.run(command, check=False)
    if completed.returncode:
        return completed.returncode
    print(f"Wrote mixed video without reframing or cropping: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_MIX_AUDIO_PY_ED8F86FB64
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/mix_audio.py"

# video-processing-automation/scripts/plan_review.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/plan_review.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/plan_review.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_PLAN_REVIEW_PY_0DB7F6AB22'
#!/usr/bin/env python3
"""剪輯清單的回饋頁：把清單做成一頁離線 HTML 給使用者逐段表態，再把匯出的回饋檔套回清單。

子指令：
  page   清單.json --out 回饋頁.html [--video 影片.mp4]
         產生單檔 HTML（不連網、不載入外部檔案）。給了 --video 就每段抽一張小圖嵌進頁面。
  apply  清單.json 回饋檔.json --out 新清單.json
         檢查回饋檔後套用；格式不對、對不上清單或內容矛盾就拒絕，不寫檔。

使用者在頁面上對每段選「保留／這段不要」（原本沒放的片段是「維持不放／放進成片」）、寫留言，
按鈕會下載 edit-feedback.json（瀏覽器存到「下載」資料夾，要先搬回 short-tmp/）。
留言只會被記進新清單，要怎麼改仍由 Agent 讀完再處理。
--out 不能和清單、回饋檔或 --video 是同一個檔。
給了 --video 卻一張畫面都抽不到（不是影片、沒有影像軌、找不到 ffmpeg）時回傳 2、不寫頁面；
只有部分片段抽不到時照常出頁並警告。
結束代碼：0 成功；1 清單或回饋檔內容不合格；2 檔案讀不到、不是 UTF-8 或參數有問題。
"""

from __future__ import annotations

from pathlib import Path
from shutil import which
import argparse
import base64
import copy
import html
import json
import subprocess
import sys

import edit_plan

FEEDBACK_FORMAT = "edit-feedback/1"
VERDICTS_FOR_KEPT = ("keep", "drop")
VERDICTS_FOR_SPARE = ("leave", "restore")
COMMENT_LIMIT = 2000
EXIT_INVALID = 1
EXIT_USAGE = 2


class FeedbackError(ValueError):
    def __init__(self, problems: list[str]):
        super().__init__("；".join(problems))
        self.problems = problems


PAGE_STYLE = """
:root{color-scheme:light dark;--line:#8886;--soft:#8882;--warn:#c52}
*{box-sizing:border-box}
body{margin:0 auto;max-width:60rem;padding:1.5rem 1rem 4rem;font:16px/1.6 system-ui,sans-serif}
h1{font-size:1.4rem;margin:0 0 .25rem}
.lead{margin:.25rem 0 1rem;opacity:.8}
#tally{position:sticky;top:0;padding:.6rem .8rem;border:1px solid var(--line);border-radius:.5rem;
  background:Canvas;z-index:1;font-weight:600}
#tally.over{border-color:var(--warn);color:var(--warn)}
.clip{display:grid;grid-template-columns:auto 1fr;gap:.8rem;margin:1rem 0;padding:.8rem;
  border:1px solid var(--line);border-radius:.5rem}
.clip.out{border-style:dashed;background:var(--soft)}
.clip.out .said{opacity:.55}
.clip>div{min-width:0}
.tag,.said,.hint,h1{overflow-wrap:anywhere}
.clip img{width:10rem;height:auto;border-radius:.3rem;display:block}
.tag{font-weight:700;margin-right:.5rem}
.when{opacity:.75;font-variant-numeric:tabular-nums}
.said{margin:.4rem 0;white-space:pre-wrap}
.hint{font-size:.9rem;opacity:.75;margin:.2rem 0}
fieldset{border:0;padding:0;margin:.4rem 0;display:flex;gap:1rem;flex-wrap:wrap}
label{cursor:pointer}
textarea{width:100%;min-height:2.6rem;padding:.4rem;font:inherit;border:1px solid var(--line);
  border-radius:.3rem;background:Field;color:FieldText}
button{font:inherit;padding:.6rem 1.2rem;border-radius:.4rem;border:1px solid var(--line);cursor:pointer}
#result{margin-top:1rem;min-height:9rem;font-family:ui-monospace,monospace;font-size:.85rem}
@media (max-width:40rem){.clip{grid-template-columns:1fr}}
"""

# 清單有寫 overall_advice 才加進頁面；沒寫時整頁和沒有這個欄位時完全一樣。
ADVICE_STYLE = """.advice{margin:.8rem 0;padding:.8rem;border:1px solid var(--line);border-radius:.5rem}
.advice h2{font-size:1rem;margin:0}
.advice p{margin:.25rem 0 0;white-space:pre-wrap;overflow-wrap:anywhere}
"""

PAGE_SCRIPT = r"""
(function () {
  var plan = JSON.parse(document.getElementById('plan-data').textContent);
  var list = document.getElementById('clips');
  var tally = document.getElementById('tally');
  var rows = [];

  function make(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function choice(name, value, text, checked) {
    var wrap = make('label');
    var input = document.createElement('input');
    input.type = 'radio'; input.name = name; input.value = value; input.checked = checked;
    wrap.appendChild(input);
    wrap.appendChild(document.createTextNode(' ' + text));
    return {wrap: wrap, input: input};
  }

  plan.clips.forEach(function (clip, index) {
    var card = make('section', 'clip');
    card.dataset.key = clip.key;
    var side = make('div');
    if (clip.thumb) {
      var img = document.createElement('img');
      img.src = clip.thumb; img.alt = clip.key + ' 的畫面';
      side.appendChild(img);
    } else {
      side.appendChild(make('span', 'tag', String(index + 1)));
    }
    card.appendChild(side);
    var main = make('div');
    var head = make('div');
    head.appendChild(make('span', 'tag', clip.key));
    head.appendChild(make('span', 'when', clip.from + ' → ' + clip.to + '（' + clip.seconds.toFixed(1) + ' 秒）'));
    main.appendChild(head);
    if (clip.text) main.appendChild(make('p', 'said', clip.text));
    if (clip.remark) main.appendChild(make('p', 'hint', '備註：' + clip.remark));
    if (!clip.kept && clip.dropped_by === 'fit') main.appendChild(make('p', 'hint', '排長度時自動拿掉的片段'));
    var group = make('fieldset');
    var name = 'verdict-' + index;
    var options = clip.kept
      ? [choice(name, 'keep', '保留', true), choice(name, 'drop', '這段不要', false)]
      : [choice(name, 'leave', '維持不放', true), choice(name, 'restore', '放進成片', false)];
    options.forEach(function (option) {
      group.appendChild(option.wrap);
      option.input.addEventListener('change', refresh);
    });
    main.appendChild(group);
    var note = document.createElement('textarea');
    note.maxLength = plan.comment_limit;
    note.placeholder = '想改什麼（選填）';
    note.setAttribute('aria-label', clip.key + ' 的留言');
    main.appendChild(note);
    card.appendChild(main);
    list.appendChild(card);
    rows.push({clip: clip, card: card, options: options, note: note});
  });

  function verdictOf(row) {
    for (var i = 0; i < row.options.length; i++) {
      if (row.options[i].input.checked) return row.options[i].input.value;
    }
    return row.clip.kept ? 'keep' : 'leave';
  }

  function chosen() {
    var total = 0, count = 0;
    rows.forEach(function (row) {
      var verdict = verdictOf(row);
      var inFilm = verdict === 'keep' || verdict === 'restore';
      row.card.classList.toggle('out', !inFilm);
      if (inFilm) { total += row.clip.seconds; count += 1; }
    });
    return {total: total, count: count};
  }

  function refresh() {
    var now = chosen();
    var text = '目前選了 ' + now.count + ' 段，約 ' + now.total.toFixed(1) + ' 秒';
    if (plan.target_seconds !== null) text += '（目標 ' + plan.target_seconds + ' 秒）';
    var cap = plan.limit_seconds !== null ? plan.limit_seconds : plan.target_seconds;
    var over = cap !== null && now.total > cap + 0.05;
    if (over) text += '，超過 ' + cap + ' 秒';
    tally.textContent = text;
    tally.classList.toggle('over', over);
  }

  function collect() {
    return {
      format: plan.feedback_format,
      plan_digest: plan.digest,
      exported_at: new Date().toISOString(),
      decisions: rows.map(function (row) {
        return {key: row.clip.key, verdict: verdictOf(row), comment: row.note.value.trim()};
      }),
      general_comment: document.getElementById('general').value.trim()
    };
  }

  document.getElementById('export').addEventListener('click', function () {
    if (chosen().count === 0) {
      document.getElementById('result').value = '';
      document.getElementById('done').textContent =
        '現在一段都沒選，成片會是空的，所以沒有匯出。請至少讓一段留在成片裡再按一次。';
      return;
    }
    var text = JSON.stringify(collect(), null, 2) + '\n';
    document.getElementById('result').value = text;
    var link = document.createElement('a');
    link.href = URL.createObjectURL(new Blob([text], {type: 'application/json'}));
    link.download = 'edit-feedback.json';
    document.body.appendChild(link);
    link.click();
    link.remove();
    document.getElementById('done').textContent =
      '已下載 edit-feedback.json，通常在「下載」資料夾，請把它交回來。沒有跳出下載時，把下面這格的內容全選複製，存成同名檔案。';
  });

  refresh();
})();
"""


def grab_thumbnail(video: Path, at_seconds: float, ffmpeg: str = "ffmpeg") -> str | None:
    """抽一張寬 320 的 JPEG，回傳 data URI；抽不到回傳 None，頁面改顯示序號。"""
    completed = subprocess.run(
        [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-ss", f"{at_seconds:.3f}",
         "-i", str(video), "-frames:v", "1", "-vf", "scale=320:-2", "-q:v", "6",
         "-f", "image2pipe", "-c:v", "mjpeg", "-"],
        capture_output=True, check=False,
    )
    if completed.returncode or not completed.stdout:
        return None
    return "data:image/jpeg;base64," + base64.b64encode(completed.stdout).decode("ascii")


def seconds_or_none(value) -> float | None:
    """清單裡的秒數可能寫成 "20" 或 "00:20"；頁面要拿來做加減比較，一律先換成數字。"""
    return None if value is None else round(edit_plan.to_seconds(value), 3)


def page_payload(plan: dict, thumbnails: dict[str, str] | None = None) -> dict:
    clips = []
    for clip in plan["clips"]:
        start, end = edit_plan.span(clip)
        clips.append({
            "key": clip["key"],
            "from": edit_plan.to_clock(start),
            "to": edit_plan.to_clock(end),
            "seconds": round(end - start, 3),
            "kept": edit_plan.is_kept(clip),
            "dropped_by": clip.get("dropped_by", ""),
            "text": str(clip.get("text", "")),
            "remark": str(clip.get("remark", "")),
            "thumb": (thumbnails or {}).get(clip["key"], ""),
        })
    return {
        "feedback_format": FEEDBACK_FORMAT,
        "digest": edit_plan.digest(plan),
        "target_seconds": seconds_or_none(plan.get("target_seconds")),
        "limit_seconds": seconds_or_none(plan.get("limit_seconds")),
        "comment_limit": COMMENT_LIMIT,
        "clips": clips,
    }


def render_page(plan: dict, thumbnails: dict[str, str] | None = None) -> str:
    """回傳整頁 HTML。片段資料以 JSON 嵌在頁面裡、用 textContent 放進畫面；標題與整體建議先跳脫再寫進 HTML。"""
    edit_plan.require_valid(plan)
    data = json.dumps(page_payload(plan, thumbnails), ensure_ascii=False)
    data = data.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    title = html.escape(str(plan.get("title") or "剪輯清單回饋"))
    advice = html.escape((plan.get("overall_advice") or "").strip())
    style = PAGE_STYLE + ADVICE_STYLE if advice else PAGE_STYLE
    advice_block = f'<section class="advice"><h2>整體建議</h2><p>{advice}</p></section>\n' if advice else ""
    policy = "default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'"
    return f"""<!doctype html>
<html lang="zh-Hant" dir="ltr">
<head>
<meta charset="utf-8">
<title>{title}</title>
<meta http-equiv="Content-Security-Policy" content="{policy}">
<meta name="viewport" content="initial-scale=1, width=device-width">
<style>{style}</style>
</head>
<body>
<h1>{title}</h1>
{advice_block}<p class="lead">每一段選要不要放進成片，想調整的地方寫在該段的留言。全部看完按最下面的按鈕，把下載的檔案交回來。</p>
<div id="tally" role="status"></div>
<div id="clips"></div>
<h2>整體意見</h2>
<textarea id="general" maxlength="{COMMENT_LIMIT}" placeholder="順序、長度、開場、漏掉的內容（選填）" aria-label="整體意見"></textarea>
<p><button id="export" type="button">匯出回饋檔</button></p>
<p id="done" role="status"></p>
<textarea id="result" readonly aria-label="回饋檔內容"></textarea>
<script id="plan-data" type="application/json">{data}</script>
<script>{PAGE_SCRIPT}</script>
</body>
</html>
"""


def comment_problem(value) -> str | None:
    """留言要是文字、不超過長度上限，而且除了換行與 tab 之外不帶控制字元。"""
    if not isinstance(value, str) or len(value) > COMMENT_LIMIT:
        return f"要是 {COMMENT_LIMIT} 字以內的文字"
    if any(edit_plan.is_unsafe_char(char) and char not in "\n\t" for char in value):
        return "含有換行與 tab 以外的控制字元，或壞掉的字（半個 emoji 之類），請刪掉再匯出"
    return None


def check_feedback(plan: dict, feedback) -> list[str]:
    """回傳回饋檔的所有問題；空清單代表可以套用。"""
    if not isinstance(feedback, dict):
        return ["回饋檔最外層必須是物件"]
    problems: list[str] = []
    if feedback.get("format") != FEEDBACK_FORMAT:
        problems.append(f"format 必須是 {FEEDBACK_FORMAT!r}")
    if feedback.get("plan_digest") != edit_plan.digest(plan):
        problems.append("plan_digest 和這份清單對不上：回饋是針對另一版清單填的，請用目前的清單重出回饋頁")
    trouble = comment_problem(feedback.get("general_comment", ""))
    if trouble:
        problems.append(f"general_comment {trouble}")
    decisions = feedback.get("decisions")
    if not isinstance(decisions, list):
        problems.append("decisions 必須是陣列")
        return problems
    by_key = {clip["key"]: clip for clip in plan["clips"]}
    seen: set[str] = set()
    for position, decision in enumerate(decisions, 1):
        if not isinstance(decision, dict):
            problems.append(f"第 {position} 筆決定不是物件")
            continue
        key = decision.get("key")
        if not isinstance(key, str) or key not in by_key:
            problems.append(f"第 {position} 筆決定的 key 不在清單裡：{key!r}")
            continue
        if key in seen:
            problems.append(f"片段 {key} 出現兩筆決定")
            continue
        seen.add(key)
        allowed = VERDICTS_FOR_KEPT if edit_plan.is_kept(by_key[key]) else VERDICTS_FOR_SPARE
        if decision.get("verdict") not in allowed:
            problems.append(f"片段 {key} 的 verdict 只能是 {'、'.join(allowed)}，收到 {decision.get('verdict')!r}")
        trouble = comment_problem(decision.get("comment", ""))
        if trouble:
            problems.append(f"片段 {key} 的 comment {trouble}")
    return problems


def apply_feedback(plan: dict, feedback) -> tuple[dict, dict]:
    """回傳 (新清單, 摘要)。不改傳入的清單；回饋檔不合格就丟 FeedbackError。"""
    edit_plan.require_valid(plan)
    problems = check_feedback(plan, feedback)
    if problems:
        raise FeedbackError(problems)
    result = copy.deepcopy(plan)
    by_key = {clip["key"]: clip for clip in result["clips"]}
    summary = {"dropped": [], "restored": [], "comments": [], "unanswered": []}
    for decision in feedback["decisions"]:
        clip = by_key[decision["key"]]
        verdict = decision["verdict"]
        if verdict == "drop":
            clip["keep"] = False
            clip["dropped_by"] = "review"
            summary["dropped"].append(clip["key"])
        elif verdict == "restore":
            clip["keep"] = True
            clip.pop("dropped_by", None)
            summary["restored"].append(clip["key"])
        comment = decision.get("comment", "").strip()
        if comment:
            clip["review_comment"] = comment
            summary["comments"].append((clip["key"], comment))
    answered = {decision["key"] for decision in feedback["decisions"]}
    summary["unanswered"] = [key for key in by_key if key not in answered]
    general = feedback.get("general_comment", "").strip()
    if general:
        result["review_comment"] = general
        summary["comments"].append(("整體", general))
    if not edit_plan.kept_clips(result):
        raise FeedbackError(["套用後沒有任何片段留下，請使用者至少保留一段"])
    edit_plan.require_valid(result)
    return result, summary


def command_page(args) -> int:
    for label, source in (("清單", args.plan), ("--video 的影片", args.video)):
        if source is not None and edit_plan.same_file(args.out, source):
            print(f"[ERR] --out 和{label}是同一個檔，回饋頁會把它蓋掉；請寫到新的 .html", file=sys.stderr)
            return EXIT_USAGE
    plan = edit_plan.load(args.plan)
    edit_plan.require_valid(plan)
    thumbnails: dict[str, str] = {}
    if args.video:
        if not args.video.is_file():
            print(f"[ERR] 找不到影片：{args.video}", file=sys.stderr)
            return EXIT_USAGE
        if which("ffmpeg") is None:
            print("[ERR] 找不到 ffmpeg，抽不了畫面；裝好 ffmpeg，或拿掉 --video 出一頁沒有畫面的回饋頁",
                  file=sys.stderr)
            return EXIT_USAGE
        missing = []
        for clip in plan["clips"]:
            start, end = edit_plan.span(clip)
            picture = grab_thumbnail(args.video, start + min(0.5, (end - start) / 2))
            if picture:
                thumbnails[clip["key"]] = picture
            else:
                missing.append(clip["key"])
        if not thumbnails:
            print(f"[ERR] 從 {edit_plan.for_terminal(args.video)} 抽不到任何畫面，沒有寫出回饋頁："
                  "它不是影片（或沒有影像軌），或每一段的時間都超出片長。"
                  "換成剪好的那支影片，或拿掉 --video", file=sys.stderr)
            return EXIT_USAGE
        if missing:
            print(f"[WARN] {len(missing)} 段抽不到畫面，頁面上改顯示序號："
                  f"{edit_plan.for_terminal('、'.join(missing))}（多半是時間超出片長，"
                  "用 edit_plan.py check --video 確認）", file=sys.stderr)
    page = render_page(plan, thumbnails).encode("utf-8")      # 先編碼再開檔：失敗時既有的頁面還在
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(page)
    print(f"[OK] 回饋頁：{args.out}（{len(plan['clips'])} 段，{len(thumbnails)} 張畫面，指紋 {edit_plan.digest(plan)}）")
    print("請使用者用瀏覽器打開，填完按「匯出回饋檔」。edit-feedback.json 會存到瀏覽器的下載資料夾，"
          "先搬到清單旁邊（short-tmp/）再跑 apply。")
    return 0


def command_apply(args) -> int:
    plan = edit_plan.load(args.plan)
    if not args.feedback.is_file():
        print(f"[ERR] 找不到回饋檔：{args.feedback}", file=sys.stderr)
        return EXIT_USAGE
    if edit_plan.same_file(args.out, args.plan) or edit_plan.same_file(args.out, args.feedback):
        print("[ERR] --out 不能覆寫原清單或回饋檔", file=sys.stderr)
        return EXIT_USAGE
    feedback = edit_plan.read_json(args.feedback, "回饋檔")
    result, summary = apply_feedback(plan, feedback)
    edit_plan.save(result, args.out)
    shown = edit_plan.for_terminal
    names = lambda keys: shown("、".join(keys) or "無")
    print(f"[OK] {args.out}：{edit_plan.describe(result)}")
    print(f"拿掉 {len(summary['dropped'])} 段：{names(summary['dropped'])}")
    print(f"放回 {len(summary['restored'])} 段：{names(summary['restored'])}")
    if summary["unanswered"]:
        print(f"[INFO] 回饋檔沒提到、維持原狀的片段：{names(summary['unanswered'])}")
    if summary["comments"]:
        print(f"[TODO] 有 {len(summary['comments'])} 則留言要讀完再處理（腳本只記錄，不會自動改時間或文字）：")
        for key, comment in summary["comments"]:
            print(f"  - {shown(key)}：{shown(comment)}")
    too_long = edit_plan.over_limit(result)
    target = result.get("target_seconds")
    if too_long:
        print(f"[WARN] 套用後{too_long}，照這份剪會被擋下；跑 edit_plan.py fit，或回頭問使用者")
    elif target is not None and \
            edit_plan.kept_seconds(result) > edit_plan.to_seconds(target) + edit_plan.TOLERANCE:
        print(f"[INFO] 套用後總長超過目標 {edit_plan.to_seconds(target):g} 秒；要不要再跑 fit 由使用者決定")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="剪輯清單回饋頁：產生頁面、套回回饋檔")
    commands = parser.add_subparsers(dest="command", required=True)
    page = commands.add_parser("page", help="產生離線回饋頁")
    page.add_argument("plan", type=Path)
    page.add_argument("--out", type=Path, required=True)
    page.add_argument("--video", type=Path, help="每段抽一張畫面嵌進頁面")
    page.set_defaults(run=command_page)
    apply_parser = commands.add_parser("apply", help="把回饋檔套回清單")
    apply_parser.add_argument("plan", type=Path)
    apply_parser.add_argument("feedback", type=Path)
    apply_parser.add_argument("--out", type=Path, required=True)
    apply_parser.set_defaults(run=command_apply)
    args = parser.parse_args()
    if not args.plan.is_file():
        print(f"[ERR] 找不到清單：{args.plan}", file=sys.stderr)
        return EXIT_USAGE
    try:
        return args.run(args)
    except (edit_plan.PlanError, FeedbackError) as exc:
        print(f"[STOP] 不合格，沒有寫檔（{len(exc.problems)} 個問題）：", file=sys.stderr)
        for problem in exc.problems:
            print(f"  - {edit_plan.for_terminal(problem)}", file=sys.stderr)
        return EXIT_INVALID
    except (OSError, ValueError) as exc:
        print(f"[ERR] {edit_plan.for_terminal(exc)}", file=sys.stderr)
        return EXIT_USAGE


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_PLAN_REVIEW_PY_0DB7F6AB22

# video-processing-automation/scripts/probe_media.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/probe_media.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/probe_media.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_PROBE_MEDIA_PY_A965233897'
#!/usr/bin/env python3
"""量一支影片給人看的規格：片長、畫面尺寸（已算進旋轉）、幀率、有沒有音軌。

手機直拍的檔案常把畫面存成橫的，另外記一筆「播放時轉 90 度」。只讀 ffprobe 的
width／height 會把直片報成橫片，所以這裡同時讀旋轉資訊，回報的是播放時看到的寬高。

用法：
  python3 probe_media.py 影片.mp4          # 印成幾行文字
  python3 probe_media.py 影片.mp4 --json   # 給程式讀

結束代碼：0 成功；2 找不到檔、找不到 ffprobe，或這個檔讀不出影像規格。
"""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
import argparse
import json
import shutil
import subprocess
import sys


def clock(seconds: float) -> str:
    whole = int(round(seconds))
    return f"{whole // 3600:02d}:{whole % 3600 // 60:02d}:{whole % 60:02d}"


def stream_rotation(stream: dict) -> int:
    """回傳 0／90／180／270。新檔寫在 side data 的 rotation，舊檔寫在 tags.rotate。"""
    found = None
    for item in stream.get("side_data_list") or []:
        if "rotation" in item:
            found = item["rotation"]
            break
    if found is None:
        found = (stream.get("tags") or {}).get("rotate")
    try:
        degrees = int(round(float(found))) if found is not None else 0
    except (TypeError, ValueError):
        degrees = 0
    return degrees % 360


def shown_size(stream: dict) -> tuple[int, int]:
    """播放時看到的 (寬, 高)：轉 90 或 270 度就把存檔的寬高對調。"""
    width, height = int(stream["width"]), int(stream["height"])
    if stream_rotation(stream) in (90, 270):
        return height, width
    return width, height


def frame_rate(stream: dict) -> float | None:
    for field in ("avg_frame_rate", "r_frame_rate"):
        text = stream.get(field) or ""
        try:
            value = Fraction(text)
        except (ValueError, ZeroDivisionError):
            continue
        if value > 0:
            return float(value)
    return None


def number_or_none(value) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def summarize(probe: dict) -> dict:
    """把 ffprobe 的 JSON 整理成回報用的欄位。沒有影像軌就丟 ValueError。"""
    streams = probe.get("streams") or []
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    if video is None or "width" not in video or "height" not in video:
        raise ValueError("找不到影像軌")
    width, height = shown_size(video)
    container = probe.get("format") or {}
    seconds = number_or_none(container.get("duration"))
    video_from, file_from = number_or_none(video.get("start_time")), number_or_none(container.get("start_time"))
    return {
        "shown_width": width,
        "shown_height": height,
        "stored_width": int(video["width"]),
        "stored_height": int(video["height"]),
        "rotation": stream_rotation(video),
        "shape": "直式" if height > width else ("方形" if height == width else "橫式"),
        "seconds": seconds,                                              # 整個檔（聲音比畫面長時算聲音）
        "video_seconds": number_or_none(video.get("duration")),          # 只算畫面；有些格式沒有記
        "video_start": max(0.0, (video_from or 0.0) - (file_from or 0.0)),   # 畫面比檔案開頭晚幾秒
        "fps": frame_rate(video),
        "has_audio": any(s.get("codec_type") == "audio" for s in streams),
    }


def read_probe(path: Path, ffprobe: str = "ffprobe") -> dict:
    wanted = ":".join((
        "format=duration,start_time",
        "stream=codec_type,width,height,avg_frame_rate,r_frame_rate,duration,start_time",
        "stream_tags=rotate",
        "stream_side_data=rotation",
    ))
    command = [ffprobe, "-loglevel", "error", "-print_format", "json", "-show_entries", wanted, str(path)]
    completed = subprocess.run(command, text=True, capture_output=True, check=True)
    return json.loads(completed.stdout or "{}")


def measure(path: Path) -> dict:
    return summarize(read_probe(path))


def main() -> int:
    parser = argparse.ArgumentParser(description="回報影片規格（畫面尺寸已算進旋轉）")
    parser.add_argument("video", type=Path)
    parser.add_argument("--json", action="store_true", help="輸出 JSON")
    args = parser.parse_args()
    if not args.video.is_file():
        print(f"[ERR] 找不到輸入檔：{args.video}", file=sys.stderr)
        return 2
    if shutil.which("ffprobe") is None:
        print("[ERR] 找不到 ffprobe", file=sys.stderr)
        return 2
    try:
        facts = measure(args.video)
    except subprocess.SubprocessError:
        print(f"[ERR] 無法讀取 {args.video}：ffprobe 讀不懂這個檔（不是影片，或檔案壞了）", file=sys.stderr)
        return 2
    except (OSError, ValueError) as exc:
        print(f"[ERR] 無法讀取 {args.video}：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(facts, ensure_ascii=False, indent=2))
        return 0
    length = clock(facts["seconds"]) if facts["seconds"] is not None else "讀不到"
    rate = f"{facts['fps']:.3f}".rstrip("0").rstrip(".") if facts["fps"] else "讀不到"
    print(f"片長：{length}")
    print(f"畫面：{facts['shown_width']}x{facts['shown_height']}（{facts['shape']}）")
    if facts["rotation"]:
        print(f"  存檔尺寸 {facts['stored_width']}x{facts['stored_height']}，"
              f"播放時旋轉 {facts['rotation']} 度；上面那行是轉正後的尺寸")
    print(f"幀率：{rate}")
    print(f"音軌：{'有' if facts['has_audio'] else '沒有'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_PROBE_MEDIA_PY_A965233897

# video-processing-automation/scripts/resegment.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/resegment.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/resegment.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_RESEGMENT_PY_185AC250E4'
#!/usr/bin/env python3
"""依 Groq JSON 重新切段，輸出 SRT。

核心策略：
  1. 以 **所有 words** 為基準做單趟掃描（不再按 segment 過濾，避免丟字）。
  2. segment.end 當作「偏好切點」提示（通常是 Whisper 判斷的自然句末）。
  3. 切點優先序：強標點 > segment 邊界 > 弱標點 > 硬切（往回找標點）。
  4. 給 --audio（同一條時間軸的音訊或影片）時用 ffmpeg silencedetect 做靜音留白：
     一段講完後的真實停頓裡不顯示下一段，等聲音回來才出現；每段的結束時間不往前縮。
     沒有逐字時間（只有 segment）時不做，避免把下一段挪到幾乎消失。
  5. words 帶 speaker（WhisperX 說話者分辨）時，換人一定換段；加 --speaker-labels 時每段字幕前面
     加上說話者（「說話者 A：…」），代號對照用 JSON 的 speaker_labels。
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import edit_plan

MAX_DUR = 3.0
MIN_DUR = 0.6
MAX_CHARS = 15
SOFT_CHARS = 10
STRONG_PUNCT = set("。！？!?…")
WEAK_PUNCT = set("，、；：,;:")
ALL_PUNCT = STRONG_PUNCT | WEAK_PUNCT
# 句首發語詞：後面帶標點時是下一句的開頭，不是上一句的殘尾（英文口播也有同樣的習慣）
FILLER_WORDS = {"好", "嗯", "欸", "誒", "對", "來", "喔", "哦", "OK", "Ok", "ok",
                "So", "so", "Well", "well", "Okay", "okay", "Right", "right"}
MAX_JOIN_GAP = 0.6


def speaker_changes(before, after) -> bool:
    """兩個 word 都帶 speaker 而且不同人：一定要換段。沒有 speaker 的 JSON 一律回 False。"""
    first, second = before.get("speaker"), after.get("speaker")
    return first is not None and second is not None and first != second


def ms_tc(s: float) -> str:
    ms = int(round(s * 1000))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    sec, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


def char_w(text: str) -> float:
    return sum(0.5 if c.isascii() else 1.0 for c in text if not c.isspace())


def is_cjk(ch: str) -> bool:
    return "\u4e00" <= ch <= "\u9fff"


def last_char(buf) -> str:
    text = "".join(x["word"] for x in buf).strip()
    return text[-1] if text else ""


def char_count(buf) -> float:
    return char_w("".join(x["word"] for x in buf))


def duration(buf) -> float:
    if not buf:
        return 0.0
    return buf[-1]["end"] - buf[0]["start"]


def find_back_punct(buf, max_back: int = 4) -> int:
    """從 buf 尾端往前找標點位置，回傳「含標點那個詞」的 index。找不到回 -1。"""
    start = max(0, len(buf) - max_back)
    for i in range(len(buf) - 1, start - 1, -1):
        word_text = buf[i]["word"].rstrip()
        if word_text and word_text[-1] in ALL_PUNCT:
            return i
    return -1


def near_seg_boundary(word_end: float, seg_ends: list, tol: float = 0.25) -> bool:
    """判斷這個 word 的結尾是否接近任一 segment 的結尾（=自然斷句）。"""
    return any(abs(word_end - se) <= tol for se in seg_ends)


def has_nearby_punctuation(words, index: int, lookahead: int = 2, max_extra: float = 4.0) -> bool:
    extra_chars = 0.0
    for offset in range(1, lookahead + 1):
        candidate_index = index + offset
        if candidate_index >= len(words):
            break
        if words[candidate_index]["start"] - words[candidate_index - 1]["end"] > MAX_JOIN_GAP:
            return False
        candidate = words[candidate_index]["word"].rstrip()
        extra_chars += char_w(candidate)
        if extra_chars > max_extra:
            return False
        if candidate and candidate[-1] in ALL_PUNCT:
            spoken_part = candidate[:-1].strip()
            return spoken_part not in FILLER_WORDS
    return False


def merge_orphan_sentence_tails(chunks):
    chunk_index = 1
    while chunk_index < len(chunks):
        current_chunk = chunks[chunk_index]
        if current_chunk[0]["start"] - chunks[chunk_index - 1][-1]["end"] > MAX_JOIN_GAP:
            chunk_index += 1
            continue
        if last_char(chunks[chunk_index - 1]) in ALL_PUNCT or speaker_changes(chunks[chunk_index - 1][-1], current_chunk[0]):
            chunk_index += 1
            continue

        move_count = 0
        lead_width = 0.0
        lead_text = ""
        for word_index, word in enumerate(current_chunk):
            word_text = word["word"].rstrip()
            if not word_text:
                continue
            if word_text[-1] in ALL_PUNCT:
                move_count = word_index + 1
                lead_width += char_w(word_text[:-1])
                lead_text += word_text[:-1].strip()
                break
            lead_width += char_w(word_text)
            lead_text += word_text
            if lead_width > 2:
                break

        if move_count and lead_width <= 2 and lead_text not in FILLER_WORDS:
            chunks[chunk_index - 1].extend(current_chunk[:move_count])
            remaining = current_chunk[move_count:]
            if remaining:
                chunks[chunk_index] = remaining
            else:
                del chunks[chunk_index]
                continue
        chunk_index += 1
    return chunks


def resegment(words, segments):
    """核心：掃描所有 words，依規則切段。"""
    seg_ends = [float(s["end"]) for s in segments]
    chunks = []
    buf = []

    i = 0
    while i < len(words):
        w = words[i]
        if buf and (w["start"] - buf[-1]["end"] > MAX_JOIN_GAP or speaker_changes(buf[-1], w)):
            chunks.append(buf)
            buf = []
        buf.append(w)
        chars = char_count(buf)
        dur = duration(buf)
        last = last_char(buf)
        at_seg_end = near_seg_boundary(w["end"], seg_ends)

        cut_here = False  # 是否在「當前 word 之後」切
        cut_back = -1  # 若 >=0，改在 buf[cut_back] 之後切（剩餘留下一段）

        # 1. 強標點 + 達最小時長 → 斷
        if last in STRONG_PUNCT and dur >= MIN_DUR:
            cut_here = True
        # 2. segment 邊界 + 有一定長度 → 斷（信任 Whisper 判斷的句末）
        elif at_seg_end and dur >= MIN_DUR and chars >= 4:
            cut_here = not has_nearby_punctuation(words, i)
        # 3. 軟上限 + 弱標點 → 斷
        elif chars >= SOFT_CHARS and last in WEAK_PUNCT and dur >= MIN_DUR:
            cut_here = True
        # 4. 超過上限但剛好在標點 → 斷
        elif (chars >= MAX_CHARS or dur >= MAX_DUR) and last in ALL_PUNCT:
            cut_here = True
        # 5. 硬超標 → 先往回找標點，否則只在安全邊界切
        elif dur >= MAX_DUR + 0.8 or chars >= MAX_CHARS + 3:
            back = find_back_punct(buf)
            if back >= 0 and back < len(buf) - 1:
                cut_back = back
            elif (
                has_nearby_punctuation(words, i)
                and chars <= MAX_CHARS + 6
                and dur < MAX_DUR + 2.5
            ):
                pass
            else:
                nxt_raw = words[i + 1]["word"] if i + 1 < len(words) else ""
                nxt_first = nxt_raw.lstrip()[:1] if nxt_raw else ""
                # 安全邊界：標點結尾、接空白、或 CJK↔非CJK 交界
                last_cjk = is_cjk(last) if last else False
                nxt_cjk = is_cjk(nxt_first) if nxt_first else False
                safe = (
                    not last
                    or last in ALL_PUNCT
                    or nxt_raw.startswith(" ")
                    or (last_cjk != nxt_cjk and nxt_first)
                )
                if safe:
                    cut_here = True
                # 極端超標：不得不切（接受可能切斷中文詞）
                elif dur >= MAX_DUR + 2.5 or chars >= MAX_CHARS + 8:
                    cut_here = True

        if cut_back >= 0:
            # 把 buf[:cut_back+1] 當一段；buf[cut_back+1:] 留給下一輪
            chunks.append(buf[: cut_back + 1])
            buf = buf[cut_back + 1:]
            # 注意：i 還在目前這個 word，下次 while 會重新處理它
            # 但因為我們已經 append(w) 了，要避免重複 → 把它留在 buf 繼續處理
        elif cut_here:
            chunks.append(buf)
            buf = []

        i += 1

    # 剩餘
    if buf:
        # 尾巴太短（<3 字）併入前一段
        if (chunks and char_count(buf) < 3 and buf[0]["start"] - chunks[-1][-1]["end"] <= MAX_JOIN_GAP
                and not speaker_changes(chunks[-1][-1], buf[0])):
            chunks[-1].extend(buf)
        else:
            chunks.append(buf)
    return merge_orphan_sentence_tails(chunks)


def chunk_to_entry(buf):
    text = "".join(w["word"] for w in buf).strip()
    return buf[0]["start"], buf[-1]["end"], text


# Only silencedetect's own lines ("[Parsed_silencedetect_0 @ 0x…] silence_start: 1.2"): a title or comment in
# the source's metadata that happens to read "silence_end: 2.5" is printed to the same log.
SILENCE_EVENT = re.compile(
    r"\[[^\]\n]*silencedetect[^\]\n]*\]\s*silence_(start|end): (-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)")


def parse_silences(ffmpeg_log: str):
    """把 silencedetect 的文字輸出依出現順序配成 (起點, 終點)；最後只有起點時終點記成無限大。

    起點、終點必須一前一後交錯出現，配不上（連續兩個起點、沒有起點的終點、終點早於起點）就丟
    RuntimeError，不要默默錯配。數字可能是負的（檔頭就是靜音時偶爾出現 -0.01 這種值），
    也可能是科學記號（6.25e-05）。
    """
    silences, pending = [], None
    for kind, value in SILENCE_EVENT.findall(ffmpeg_log):
        seconds = float(value)
        if kind == "start":
            if pending is not None:
                raise RuntimeError(f"silencedetect 連續兩個起點（{pending} 與 {seconds}），配不起來")
            pending = seconds
        else:
            if pending is None:
                raise RuntimeError(f"silencedetect 的終點 {seconds} 前面沒有起點，配不起來")
            if seconds < pending:
                raise RuntimeError(f"silencedetect 的終點 {seconds} 早於起點 {pending}")
            silences.append((pending, seconds))
            pending = None
    if pending is not None:
        silences.append((pending, float("inf")))
    return silences


def detect_silence(audio_path: Path, noise_db: int = -35, min_dur: float = 0.25):
    command = [
        "ffmpeg", "-hide_banner", "-i", str(audio_path), "-vn", "-af",
        f"silencedetect=noise={noise_db}dB:d={min_dur}", "-f", "null", "-",
    ]
    result = subprocess.run(command, capture_output=True, text=True, errors="replace", check=False)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"ffmpeg exit {result.returncode}")
    return parse_silences(result.stderr)


SILENCE_EDGE_TOLERANCE = 0.05   # 靜音起點落在上一段結束後這麼多秒內（或下一段開始後這麼多秒內）都算數
TAIL_OVERSHOOT = 0.35           # Whisper 常把最後一個字的結束算進停頓裡；靜音起點最多可以早這麼多秒
MAX_END_EXTENSION = 0.35        # 上一段的結束最多往後延這麼久；靜音離得更遠（中間是音樂、環境音）就不延
MIN_SHIFTED_DISPLAY = 0.3       # 往後挪之後至少還要顯示這麼久，不夠就不挪
NO_SILENCE_WARN_ENTRIES = 10    # 這麼多段字幕卻找不到任何靜音，多半是偵測沒作用


def is_boundary_pause(end: float, next_start: float, silence_start: float, silence_end: float) -> bool:
    """這段靜音是不是「上一段講完、下一段還沒開口」的停頓，而不是句子裡的換氣。

    - 起點最晚只能到下一段開始後 0.05 秒；
    - 起點早於這段的結束時，最多早 0.35 秒（Whisper 尾字常多算 0.1–0.3 秒），而且靜音的大半要
      落在結束之後：大半落在這段裡面、或在這段裡面就結束的，是句中換氣，不算。
    """
    if silence_start > next_start + SILENCE_EDGE_TOLERANCE:
        return False
    lead = end - silence_start
    if lead <= SILENCE_EDGE_TOLERANCE:
        return True
    return lead <= TAIL_OVERSHOOT and silence_end - end >= lead


def delayed_start(start: float, end: float, first_end: float, silence_end: float):
    """靜音結束早於這段第一個字的結束、挪完還剩至少 0.3 秒時，回傳新的開始時間；否則回傳 None。"""
    if (start < silence_end < float("inf") and silence_end < first_end
            and end - silence_end >= MIN_SHIFTED_DISPLAY):
        return silence_end
    return None


def adjust_entries_to_silence(entries, silence_periods, first_word_ends=None):
    """靜音留白：一段講完之後若真的有一段靜音，下一段字幕等到聲音回來才出現。

    Whisper 的 word 時間常把停頓算進下一句第一個字，字幕就會在還沒開口時先跳出來。做法：
    - 只用「上一段講完、下一段開口前」的停頓（判斷見 is_boundary_pause）；句子裡的換氣不理，
      每段的結束時間也絕不往前縮。
    - 下一段的開始挪到靜音結束，但只在靜音結束早於下一段第一個字的結束、而且挪完還剩
      至少 0.3 秒時才挪：靜音一路蓋過第一個字，代表 silencedetect 和 Whisper 對「從哪裡開口」
      看法不同（常是小聲的字被當成靜音），這時保留原時間。
    - 這段的結束可以往後延到靜音起點（停頓前還有尾音時字幕多留一下），最多延 0.35 秒、不超過
      下一段的開始；靜音離得更遠（中間是音樂或環境音）就不延，免得字幕掛著蓋過整段音樂。
    - 同一個交界有好幾段靜音時逐段看：沒有造成任何調整的那段不算數，繼續看下一段。
    - 第一段也一樣：片頭的靜音蓋過它的開始時，等聲音出來才出現。
    回傳 (調整後的清單, 往後挪的段數)。first_word_ends 是每段第一個字的結束時間；
    沒有逐字時間時傳 None，改用該段的結束時間當上限（resegment.py 本身在這種情況不呼叫它）。
    """
    adjusted = list(entries)
    if not adjusted or not silence_periods:
        return adjusted, 0
    if first_word_ends is not None and len(first_word_ends) != len(adjusted):
        raise ValueError("每段必須有對應的第一個字結束時間")

    def first_end_of(index):
        return first_word_ends[index] if first_word_ends is not None else adjusted[index][1]

    shifted = 0
    first_start, first_stop, first_text = adjusted[0]
    for silence_start, silence_end in silence_periods:
        if silence_start > first_start + SILENCE_EDGE_TOLERANCE:
            break
        moved = delayed_start(first_start, first_stop, first_end_of(0), silence_end)
        if moved is not None:
            adjusted[0] = (moved, first_stop, first_text)
            shifted += 1
            break
    for index in range(len(adjusted) - 1):
        start, end, text = adjusted[index]
        next_start, next_end, next_text = adjusted[index + 1]
        new_end, new_next_start = end, next_start
        for silence_start, silence_end in silence_periods:
            if not is_boundary_pause(end, next_start, silence_start, silence_end):
                continue
            if new_next_start == next_start:
                moved = delayed_start(next_start, next_end, first_end_of(index + 1), silence_end)
                if moved is not None:
                    new_next_start = moved
                    shifted += 1
            if new_end == end and silence_start - end <= MAX_END_EXTENSION:
                new_end = max(end, silence_start)
            if new_next_start != next_start:
                break                      # 下一段已經挪好，後面的靜音不用再看
        new_end = max(end, min(new_end, new_next_start))
        adjusted[index] = (start, new_end, text)
        adjusted[index + 1] = (new_next_start, next_end, next_text)
    return adjusted, shifted


def apply_silence_gaps(entries, first_word_ends, audio: Path, silence_db: int, silence_dur: float,
                       script_name: str = "resegment.py"):
    """resegment.py 與 semantic_subtitles.py 共用：偵測靜音並做留白，印出做了什麼。

    script_name 是呼叫它的那支腳本，零段靜音時的建議才會叫人重跑同一支。
    """
    if not audio.is_file():
        print(f"[WARN] 找不到音訊／影片 {audio}，略過靜音對齊")
        return entries
    if first_word_ends is None:
        print("[INFO] 沒有逐字時間（只有 segment），略過靜音留白：段落時間太粗，挪了可能讓下一段幾乎看不到")
        return entries
    try:
        silence_periods = detect_silence(audio, silence_db, silence_dur)
    except (OSError, RuntimeError) as exc:
        print(f"[WARN] 靜音偵測失敗，保留原時間碼：{exc}")
        return entries
    entries, shifted = adjust_entries_to_silence(entries, silence_periods, first_word_ends)
    print(f"[INFO] 偵測到 {len(silence_periods)} 段靜音，{shifted} 段字幕改成等聲音回來才出現")
    if not silence_periods and len(entries) >= NO_SILENCE_WARN_ENTRIES:
        # A higher threshold (closer to 0 dB) counts louder background noise as silence.
        hint = (f"噪音大的素材用同樣的輸入直接重跑 {script_name} 加 --silence-db {silence_db + 5}"
                if silence_db + 5 <= -20 else "門檻已經很高，先聽一下素材是不是整段都有音樂或噪音")
        print(f"[WARN] {len(entries)} 段字幕卻一段靜音都沒找到：背景噪音高過 {silence_db} dB，"
              f"或 ffmpeg 的輸出格式變了，這次沒有做靜音留白（字幕照逐字時間輸出）；{hint}")
    return entries


def chunk_speaker(buf):
    """一段字幕裡說最久的那位（換人就換段，所以通常只有一位）。"""
    totals = {}
    for word in buf:
        if word.get("speaker"):
            totals[word["speaker"]] = totals.get(word["speaker"], 0.0) + max(0.0, word["end"] - word["start"])
    return max(totals, key=totals.get) if totals else None


def speaker_label_names(speakers, labels=None):
    """代號 → 顯示名稱：JSON 有 speaker_labels 就照它，沒有就依出場順序取「說話者 A／B／C」。"""
    names = dict(labels or {})
    for speaker in speakers:
        if speaker and speaker not in names:
            names[speaker] = f"說話者 {chr(65 + len(names))}" if len(names) < 26 else f"說話者 {len(names) + 1}"
    return names


def with_speaker_prefix(text: str, name) -> str:
    if not name:
        return text
    separator = "：" if any(not ch.isascii() for ch in name) else ": "
    return f"{name}{separator}{text}"


def write_srt(entries, out: Path) -> None:
    """寫出 SRT，並對時間碼做單調化（避免段間重疊）。"""
    lines = []
    prev_end = 0.0
    for i, (start, end, text) in enumerate(entries, start=1):
        if start < prev_end:
            start = prev_end
        if end <= start:
            end = start + 0.3
        if end - start < 0.3:
            end = start + 0.3
        lines.append(str(i))
        lines.append(f"{ms_tc(start)} --> {ms_tc(end)}")
        lines.append(text)
        lines.append("")
        prev_end = end
    out.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    global MAX_CHARS, SOFT_CHARS, MAX_DUR, MIN_DUR
    ap = argparse.ArgumentParser()
    ap.add_argument("json_file", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--audio", type=Path,
                    help="送去轉錄的同一支音訊或影片，用來做靜音留白對齊（transcribe_preferred.py 預設會帶）")
    ap.add_argument("--silence-db", type=int, default=-35, help="靜音偵測音量門檻（dB）")
    ap.add_argument("--silence-dur", type=edit_plan.seconds_argument, default=0.25, help="最短靜音區間（秒）")
    ap.add_argument("--max-chars", type=edit_plan.finite_argument, default=MAX_CHARS,
                    help=f"每段字數上限（中文一字算 1、英數字算 0.5；預設 {MAX_CHARS}）")
    ap.add_argument("--soft-chars", type=edit_plan.finite_argument, default=SOFT_CHARS,
                    help=f"到這個字數遇到逗號就切（預設 {SOFT_CHARS}）")
    ap.add_argument("--max-dur", type=edit_plan.seconds_argument, default=MAX_DUR, help=f"每段最長秒數（預設 {MAX_DUR}）")
    ap.add_argument("--min-dur", type=edit_plan.seconds_argument, default=MIN_DUR, help=f"每段最短秒數（預設 {MIN_DUR}）")
    ap.add_argument("--speaker-labels", action="store_true",
                    help="每段字幕前加說話者（JSON 要有 WhisperX 說話者分辨的 speaker 欄位）")
    args = ap.parse_args()
    # the defaults are tuned for Chinese; English needs longer lines (references/audio-subtitle.md)
    MAX_CHARS, SOFT_CHARS, MAX_DUR, MIN_DUR = args.max_chars, args.soft_chars, args.max_dur, args.min_dur

    data = json.loads(args.json_file.read_text(encoding="utf-8"))
    words = data.get("words") or []
    segments = data.get("segments") or []

    first_word_ends = None
    if not words:
        if not segments:
            # 沒有口白（只有配樂或靜音）時，聽寫引擎回空結果是對的，不是錯誤。寫出空字幕檔並正常結束，
            # transcribe_preferred.py 才不會把它當成後段失敗、改走下一個會幻聽出字的引擎。
            args.out.parent.mkdir(parents=True, exist_ok=True)
            write_srt([], args.out)
            print(f"[OK] 輸出 {args.out}")
            print("     段數：0（逐字 JSON 沒有 words 也沒有 segments：音訊裡沒有可辨識的語音）")
            return 0
        print("[WARN] JSON 沒有逐字時間（words），只能照 Whisper 原本的 segment 輸出，段落會偏長、斷句較差；"
              "要逐字時間就重跑聽寫並要求 word 時間碼")
        entries = [
            (float(s["start"]), float(s["end"]), s["text"].strip()) for s in segments
        ]
        entry_speakers = [s.get("speaker") for s in segments]
    else:
        chunks = resegment(words, segments)
        entries = [chunk_to_entry(c) for c in chunks]
        first_word_ends = [float(chunk[0]["end"]) for chunk in chunks]
        entry_speakers = [chunk_speaker(chunk) for chunk in chunks]

    all_text_in = re.sub(r"\s+", "", "".join(word["word"] for word in words))
    all_text_out = re.sub(r"\s+", "", "".join(entry[2] for entry in entries))
    if words and all_text_in != all_text_out:
        print("[ERR] 切段前後文字不同，拒絕寫入字幕（逐字 JSON 的文字和段落對不上）", file=sys.stderr)
        return 1

    if args.speaker_labels:
        if not any(entry_speakers):
            print("[ERR] --speaker-labels 需要帶 speaker 的逐字 JSON（WhisperX 說話者分辨），這份沒有", file=sys.stderr)
            return 1
        names = speaker_label_names(entry_speakers, data.get("speaker_labels"))
        entries = [(start, end, with_speaker_prefix(text, names.get(speaker)))
                   for (start, end, text), speaker in zip(entries, entry_speakers)]

    if args.audio:
        entries = apply_silence_gaps(entries, first_word_ends, args.audio, args.silence_db, args.silence_dur)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    write_srt(entries, args.out)
    durs = [e - s for s, e, _ in entries]
    avg = sum(durs) / len(durs) if durs else 0
    max_d = max(durs) if durs else 0
    print(f"[OK] 輸出 {args.out}")
    print(f"     段數：{len(entries)}，平均 {avg:.2f}s/段，最長 {max_d:.2f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_RESEGMENT_PY_185AC250E4
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/resegment.py"

# video-processing-automation/scripts/review_subtitle_terms.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/review_subtitle_terms.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/review_subtitle_terms.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_REVIEW_SUBTITLE_TERMS_PY_FB64287DCF'
#!/usr/bin/env python3
"""以專案詞表列出待確認字幕，唯讀產生 Markdown，不自動判定錯字。

加 --auto 會另外逐段列出英文字詞與數字（產品名、版本、金額、日期常在這裡出錯），以及兩種聽寫怪象：
- 重複段：和前面 6 段內某一段一字不差（不算標點空白；隔段比對時至少 4 個字）。Whisper 卡住時會把
  同一句往後複製好幾次，被斷句切開後會變成 A、B、A、B 交錯出現，只比上一段抓不到。
- 稀疏段：從上一段結束到這段結束隔了 4 秒以上，這段卻只有兩個字以內（常是被拆開的英文詞或代號）。
  從上一段結束算起，靜音留白把開始時間往後挪之後照樣抓得到。
這兩種不能清成空段，要看前後文決定怎麼改。
人名、組織名與中文產品名機器抓不準，仍要由 Agent 逐段讀過補進表格，再交給使用者確認。

報表頂端有一格「全部無誤（no_changes）」：使用者看完覺得每一列都不用改時，把 [ ] 改成
[x] 就好，不必逐列填。用 --check <報表> 讀回使用者填好的結果：no_changes 或 has_changes
結束代碼 0（可以接續），沒填、勾了又填修正、或本次未審查結束代碼 3（要停下來問）。
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re

import edit_plan

LATIN_TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9.+#'-]*")
NUMBER_TOKEN = re.compile(r"\d[\d,.:/%]*|[零〇一二兩三四五六七八九十百千萬億]+(?=[個年月日號點元塊分秒歲倍成次位人台張%])")
NO_CHANGES_LABEL = "全部無誤（no_changes）"
NO_CHANGES_LINE = re.compile(r"^\s*- \[([ xX])\] " + re.escape(NO_CHANGES_LABEL), re.MULTILINE)
NOT_RUN_STATUS = "未載入詞表，本次未審查，不能判為沒有疑慮。"
EXIT_STOP = 3
TIMECODE = re.compile(r"(\d+):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d+):(\d{2}):(\d{2})[,.](\d{3})")
SPARSE_SECONDS = 4.0   # 從上一段結束到這段結束這麼久，卻只有兩個字以內，就列出來看
SPARSE_CHARS = 2
REPEAT_WINDOW = 6      # 重複段往前比對幾段
REPEAT_MIN_CHARS_APART = 4   # 不相鄰的重複至少要這麼多字才算，免得「對啊」這種短句一直被標
SPOKEN = re.compile(r"[\w]", re.UNICODE)


def spoken_text(body: str) -> str:
    """去掉空白與標點，只留字，用來比對重複段與計算字數。"""
    return "".join(SPOKEN.findall(body)).casefold()


def timecode_bounds(line: str) -> tuple[float, float] | None:
    match = TIMECODE.search(line)
    if not match:
        return None
    h1, m1, s1, ms1, h2, m2, s2, ms2 = (int(value) for value in match.groups())
    return (h1 * 3600 + m1 * 60 + s1 + ms1 / 1000), (h2 * 3600 + m2 * 60 + s2 + ms2 / 1000)


def repeated_from(spoken: str, recent: list[tuple[str, str]]) -> str | None:
    """在最近幾段裡找一字不差的同一句，回傳那一段的段號（找最近的）；沒有就回傳 None。"""
    if len(spoken) < 2:
        return None
    for distance, (number, earlier) in enumerate(reversed(recent), 1):
        if earlier == spoken and (distance == 1 or len(spoken) >= REPEAT_MIN_CHARS_APART):
            return number
    return None


def read_terms(path: Path | None, explicit: list[str]) -> list[str]:
    terms = list(explicit)
    if path:
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            pieces = re.split(r"=>|\t", line, maxsplit=1)
            terms.extend(re.sub(r"^\d+:", "", piece.strip()) for piece in pieces)
    return list(dict.fromkeys(term for term in terms if term))


def auto_candidates(body: str) -> list[str]:
    found = [f"英文:{token}" for token in LATIN_TOKEN.findall(body)]
    found += [f"數字:{token}" for token in NUMBER_TOKEN.findall(body)]
    return list(dict.fromkeys(found))


def review_rows(content: str, terms: list[str], auto: bool = False) -> list[tuple[str, str, str, list[str]]]:
    rows = []
    recent: list[tuple[str, str]] = []
    previous_end = None
    for block in re.split(r"\r?\n\s*\r?\n", content):
        lines = block.splitlines()
        if len(lines) < 3 or "-->" not in lines[1]:
            continue
        body = " ".join(lines[2:])
        matches = [term for term in terms if term.casefold() in body.casefold()]
        bounds = timecode_bounds(lines[1])
        if auto:
            matches += auto_candidates(body)
            spoken = spoken_text(body)
            earlier = repeated_from(spoken, recent)
            if earlier is not None:
                matches.append(f"重複:和第 {earlier} 段相同")
            if bounds is not None:
                slot_start = bounds[0] if previous_end is None else min(bounds[0], previous_end)
                slot = bounds[1] - slot_start
                if slot >= SPARSE_SECONDS and len(spoken) <= SPARSE_CHARS:
                    matches.append(f"稀疏:{slot:.1f} 秒只有 {len(spoken)} 字")
            recent = (recent + [(lines[0].strip(), spoken)])[-REPEAT_WINDOW:]
        if bounds is not None:
            previous_end = bounds[1]
        if matches:
            rows.append((lines[0], lines[1], body, matches))
    return rows


def markdown_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def table_rows(report: str) -> list[list[str]]:
    """讀回報表的資料列（略過表頭與分隔列），每列是去掉前後空白的儲存格。"""
    rows = []
    for line in report.splitlines():
        if not line.startswith("|") or line.startswith("| 段號") or set(line) <= set("|- "):
            continue
        cells = [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", line)[1:-1]]
        if cells:
            rows.append(cells)
    return rows


def review_decision(report: str) -> tuple[str, list[list[str]]]:
    """判讀使用者填好的報表，回傳 (狀態, 有填修正的列)。

    狀態：no_changes（只勾全部無誤）、has_changes（有填確認後文字、沒勾全部無誤）、
    conflict（勾了又填修正）、unfilled（都沒填）、not-run（沒審查也沒有任何列）。
    """
    rows = table_rows(report)
    changed = [row for row in rows if len(row) >= 5 and row[4]]
    match = NO_CHANGES_LINE.search(report)
    checked = bool(match and match.group(1) in "xX")
    if NOT_RUN_STATUS in report and not rows:
        return "not-run", changed
    if checked and changed:
        return "conflict", changed
    if checked:
        return "no_changes", changed
    if changed:
        return "has_changes", changed
    return "unfilled", changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src", type=Path, nargs="?")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--vocab", type=Path)
    parser.add_argument("--term", action="append", default=[])
    parser.add_argument("--auto", action="store_true",
                        help="另外逐段列出英文字詞、數字、重複段（和前 6 段一字不差）與稀疏段（從上一段結束起 4 秒以上只有兩個字以內）")
    parser.add_argument("--check", type=Path, metavar="REPORT",
                        help="讀回使用者填好的確認表，印出 review_decision=…（不產生新報表）")
    args = parser.parse_args()
    if args.check:
        status, changed = review_decision(args.check.read_text(encoding="utf-8-sig"))
        print(f"review_decision={status} changed_rows={len(changed)}")
        for row in changed:
            print(f"  段 {row[0]}：{row[2]} → {row[4]}")
        return 0 if status in {"no_changes", "has_changes"} else EXIT_STOP
    if args.src is None or args.out is None:
        parser.error("產生確認表時要給字幕檔與 --out")
    if any(edit_plan.same_file(args.out, source) for source in (args.src, args.vocab) if source):
        parser.error("報表不能覆寫字幕或詞表")
    terms = read_terms(args.vocab, args.term)
    rows = review_rows(args.src.read_text(encoding="utf-8-sig"), terms, args.auto)
    if terms or args.auto:
        status = "待人工確認；命中不代表錯誤。"
        if args.auto:
            status += ("自動候選只涵蓋英文、數字、重複段與稀疏段，人名、組織名、中文產品名仍要逐段補列。"
                       "重複段與稀疏段不能清成空白，用前後文決定保留哪一句或補回被拆開的詞。")
    else:
        status = NOT_RUN_STATUS
    output = ["# 字幕術語確認表", "", status, "",
              f"- [ ] {NO_CHANGES_LABEL}：每一列都不用改時，把 [ ] 改成 [x] 就好，下面的表格不必再填。",
              "  有任何一列要改，就不要勾這格，只在那一列的「確認後文字」填正確寫法。", "",
              "| 段號 | 時間碼 | 原文 | 命中詞 | 確認後文字 |", "| --- | --- | --- | --- | --- |"]
    for number, timecode, body, matches in rows:
        cells = [number, timecode, body, "、".join(matches), ""]
        output.append("| " + " | ".join(markdown_cell(cell) for cell in cells) + " |")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(output) + "\n", encoding="utf-8")
    print(f"review={'pending' if terms or args.auto else 'not-run'} terms={len(terms)} "
          f"auto={'on' if args.auto else 'off'} matched_segments={len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_REVIEW_SUBTITLE_TERMS_PY_FB64287DCF

# video-processing-automation/scripts/semantic_subtitles.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/semantic_subtitles.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/semantic_subtitles.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_SEMANTIC_SUBTITLES_PY_64D9391C93'
#!/usr/bin/env python3
"""以逐字相同的 JSON 字串陣列指定語意切點，只接受真實 word 邊界。

輸出前補顯示時間：太短的字幕依字數給最短顯示時間（預設每秒 7 字、至少 0.8 秒），
只往下一句開始前的空隙延長，不縮短、不跟下一句重疊。

給 --audio（轉錄用的同一支音訊或影片）時，先做和 resegment.py 同一套的靜音留白
（一段講完後的停頓裡不先跳出下一段、片頭靜音不讓第一段提早出現），再補顯示時間。
"""

import argparse
import json
import math
from pathlib import Path

import edit_plan

from resegment import ALL_PUNCT, apply_silence_gaps, char_w, ms_tc

READ_RATE = 7.0         # 每秒約讀幾個中文字（英數字一個算半字）
MIN_DISPLAY = 0.8       # 每段最短顯示秒數
NEXT_GAP = 0.05         # 延長時與下一句至少留的空隙
LAST_MAX_EXTEND = 1.0   # 最後一段最多往後延長幾秒（後面沒有下一句可以對照）
LONG_PAUSE = 0.6        # --dump 的閱讀稿裡，字和字之間停這麼久標成「⏸秒數⏸」
SHORT_PAUSE = 0.3       # 停這麼久標成「·」


def word_records(data: dict) -> list[dict]:
    words = data.get("words")
    if not isinstance(words, list) or not words:
        raise ValueError("需要非空的 word timestamps")
    previous_end = 0.0
    for word in words:
        text = word.get("word")
        start, end = word.get("start"), word.get("end")
        if not isinstance(text, str) or not text or "\n" in text or "\r" in text:
            raise ValueError("word 必須是非空單行文字")
        if not all(isinstance(value, (int, float)) and math.isfinite(value) for value in (start, end)):
            raise ValueError("word 時間必須是有限數值")
        if start < previous_end or end <= start:
            raise ValueError("word 時間重疊或非正時長，不能推斷字級時間")
        previous_end = end
    return words


def semantic_entries(words: list[dict], parts: list[str]) -> list[tuple[float, float, str]]:
    return [(words[first]["start"], words[last]["end"], part) for first, last, part in semantic_spans(words, parts)]


def semantic_first_word_ends(words: list[dict], parts: list[str]) -> list[float]:
    """每段第一個字的結束時間（靜音留白判斷「靜音有沒有蓋過第一個字」用）。"""
    return [words[first]["end"] for first, _, _ in semantic_spans(words, parts)]


def semantic_spans(words: list[dict], parts: list[str]) -> list[tuple[int, int, str]]:
    """每段的 (第一個 word 序號, 最後一個 word 序號, 文字)；切點必須落在 word 邊界。"""
    if not isinstance(parts, list) or not parts or any(not isinstance(part, str) or not part.strip() for part in parts):
        raise ValueError("切點檔必須是非空 JSON 字串陣列")
    original = "".join(word["word"] for word in words)
    if "".join(parts) != original:
        raise ValueError("切點串接與原始 words 不同，空白、標點也必須保留")
    boundaries = {}
    offset = 0
    for word_index, word in enumerate(words):
        offset += len(word["word"])
        boundaries[offset] = word_index
    entries = []
    offset, first_word = 0, 0
    for part in parts:
        offset += len(part)
        if offset not in boundaries:
            raise ValueError(f"切點 {offset} 落在一個 word 內；沒有字級時間，請移到 word 邊界")
        last_word = boundaries[offset]
        entries.append((first_word, last_word, part))
        first_word = last_word + 1
    return entries


def pause_marked_text(words: list[dict]) -> str:
    """給人決定切點用的閱讀稿：明顯停頓標「⏸秒數⏸」、短停頓標「·」。只供閱讀，切點檔不能含這些記號。"""
    pieces = []
    for index, word in enumerate(words):
        pieces.append(word["word"])
        if index + 1 < len(words):
            gap = words[index + 1]["start"] - word["end"]
            if gap >= LONG_PAUSE:
                pieces.append(f"⏸{gap:.1f}⏸")
            elif gap >= SHORT_PAUSE:
                pieces.append("·")
    return "".join(pieces)


def display_width(text: str) -> float:
    """讀字量：中文一字算 1、英數字算 0.5，空白與標點不算。"""
    return char_w("".join(ch for ch in text if ch not in ALL_PUNCT))


def extend_display(entries: list[tuple[float, float, str]], rate: float = READ_RATE,
                   min_display: float = MIN_DISPLAY) -> tuple[list[tuple[float, float, str]], int]:
    """太短的字幕往後延長到讀得完；只用到下一句開始前的空隙，絕不縮短、不重疊。回傳 (新清單, 延長段數)。"""
    if not (math.isfinite(rate) and rate > 0 and math.isfinite(min_display) and min_display >= 0):
        raise ValueError("--rate 必須是大於 0 的有限數字，--min-display 不能是負數、nan 或 inf")
    result, extended = [], 0
    for index, (start, end, text) in enumerate(entries):
        need = max(min_display, display_width(text) / rate)
        if index + 1 < len(entries):
            limit = entries[index + 1][0] - NEXT_GAP
        else:
            limit = end + LAST_MAX_EXTEND
        new_end = min(start + need, limit)
        if end - start < need and new_end > end:
            result.append((start, new_end, text))
            extended += 1
        else:
            result.append((start, end, text))
    return result, extended


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw_json", type=Path)
    parser.add_argument("--segments", type=Path, help="只新增切點、不改原字的 JSON 字串陣列")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--dump", action="store_true", help="輸出原文與可用字元切點，不生成 SRT")
    parser.add_argument("--rate", type=edit_plan.finite_argument, default=READ_RATE,
                        help=f"延長顯示時間的讀字速度，每秒幾字（預設 {READ_RATE:g}）")
    parser.add_argument("--min-display", type=edit_plan.seconds_argument, default=MIN_DISPLAY,
                        help=f"每段最短顯示秒數（預設 {MIN_DISPLAY:g}）")
    parser.add_argument("--no-extend", action="store_true", help="不延長顯示時間，照 word 時間原樣輸出")
    parser.add_argument("--audio", type=Path,
                        help="轉錄用的同一支音訊或影片；給了就先做靜音留白（和 resegment.py 同一套）")
    parser.add_argument("--silence-db", type=int, default=-35,
                        help="比這個音量（dB）小就當靜音，預設 -35；噪音大的素材可試 -30")
    parser.add_argument("--silence-dur", type=edit_plan.seconds_argument, default=0.25,
                        help="最短靜音區間（秒，預設 0.25）")
    args = parser.parse_args()
    try:
        if any(edit_plan.same_file(args.out, source) for source in (args.raw_json, args.segments) if source):
            raise ValueError("輸出不能覆寫原始 JSON 或切點檔")
        words = word_records(json.loads(args.raw_json.read_text(encoding="utf-8-sig")))
        args.out.parent.mkdir(parents=True, exist_ok=True)
        if args.dump:
            offset, cuts = 0, []
            for index, word in enumerate(words):
                offset += len(word["word"])
                pause = words[index + 1]["start"] - word["end"] if index + 1 < len(words) else None
                cuts.append({"offset": offset, "end": word["end"],
                             "pause_after": round(pause, 3) if pause is not None else None})
            record = {"segments": ["".join(word["word"] for word in words)], "word_boundaries": cuts,
                      "reading_aid": pause_marked_text(words),
                      "reading_aid_note": "⏸秒數⏸ 是明顯停頓、· 是短停頓，只給人看；segments.json 不能含這些記號"}
            args.out.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            return 0
        if not args.segments:
            parser.error("生成 SRT 時必須指定 --segments")
        parts = json.loads(args.segments.read_text(encoding="utf-8-sig"))
        entries = semantic_entries(words, parts)
        if args.audio:
            entries = apply_silence_gaps(entries, semantic_first_word_ends(words, parts), args.audio,
                                         args.silence_db, args.silence_dur, "semantic_subtitles.py")
        extended = 0
        if not args.no_extend:
            entries, extended = extend_display(entries, args.rate, args.min_display)
        text = "\n\n".join(f"{index}\n{ms_tc(start)} --> {ms_tc(end)}\n{body}"
                             for index, (start, end, body) in enumerate(entries, 1)) + "\n"
        args.out.write_text(text, encoding="utf-8")
        print(f"segments={len(entries)} exact_text=yes boundary=word extended={extended} output={args.out}")
        return 0
    except (OSError, ValueError, TypeError) as exc:
        print(f"STOP：{exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_SEMANTIC_SUBTITLES_PY_64D9391C93

# video-processing-automation/scripts/shift_srt.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/shift_srt.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/shift_srt.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_SHIFT_SRT_PY_CB21CE375B'
#!/usr/bin/env python3
"""把 SRT 整段往後移幾秒，另存新檔；成片前面接了片頭時用。

用法：
  python3 shift_srt.py 正片.srt --shift 12.5 --out 正片.shifted.srt
  python3 shift_srt.py 正片.srt --shift 12.5 --prepend 片頭.srt --out 成片.srt

--shift 是片頭的長度（秒或 HH:MM:SS.mmm，不收負數）。段號從 1 重排，文字不動。
--prepend 把片頭自己的字幕（例如 clip_cut.py 剪精華時產生的 SRT）放在最前面、時間不動；
片頭字幕超出片頭在 --intro-tolerance（預設 0.25 秒）以內的截到片頭結束，超過就停下（會和正片
第一段疊在一起）。
移完先跑 validate_srt.py --video <接好片頭的成片> --intro <片頭秒數> 驗（併入片頭字幕之前）；
併好之後不帶 --intro 再驗一次，交付的就是那份。
結束代碼：0 寫好了；2 參數不對、讀不到或寫不了檔、輸入沒有字幕、時間碼格式不對、移完超過
99:59:59,999，或片頭字幕超出片頭。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # python3 -I 不會自動加腳本自己的資料夾
from edit_plan import same_file, seconds_argument  # noqa: E402
from validate_srt import TIMECODE_RE, parse_srt, tc_to_ms  # noqa: E402

# 片頭字幕可以比量到的片頭長多少（秒）。精華片是好幾段剪下來再接起來重新編碼的：每個接點可能差
# 一格畫面（30 fps 約 0.033 秒）或一個 AAC 音框（約 0.021–0.046 秒），三到五段累積起來 ffprobe 量到的
# 長度可能比字幕短 0.1–0.2 秒。0.25 秒（約 7 格）以內當成量測誤差；超過就是 --shift 給錯或字幕真的太長。
DEFAULT_INTRO_TOLERANCE = 0.25


class ShiftError(Exception):
    pass


def ms_to_tc(ms: int) -> str:
    hours, rest = divmod(ms, 3_600_000)
    minutes, rest = divmod(rest, 60_000)
    seconds, millis = divmod(rest, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def cues(path: Path) -> list[tuple[int, int, str]]:
    """回傳 [(開始毫秒, 結束毫秒, 文字), ...]；讀不到、沒有字幕或時間碼格式不對就丟 ShiftError。"""
    try:
        blocks = parse_srt(path)
    except (OSError, UnicodeDecodeError) as exc:
        raise ShiftError(f"讀不到 {path}：{type(exc).__name__}") from None
    if not blocks:
        raise ShiftError(f"{path} 裡沒有任何字幕段")
    out = []
    for number, (idx, tc, text) in enumerate(blocks, start=1):
        match = TIMECODE_RE.match(tc)
        if not match:
            raise ShiftError(f"{path} 第 {number} 段（段號 {idx}）的時間碼格式不對：{tc}")
        out.append((tc_to_ms(match.group(1)), tc_to_ms(match.group(2)), text))
    return out


def render(items: list[tuple[int, int, str]]) -> str:
    blocks = []
    for n, (start, end, text) in enumerate(items, start=1):
        timecode = f"{ms_to_tc(start)} --> {ms_to_tc(end)}"
        if not TIMECODE_RE.match(timecode):   # 小時只有兩位：超過 99:59:59,999 寫不進 SRT
            raise ShiftError(f"移完第 {n} 段變成 {timecode}，超過 SRT 能寫的 99:59:59,999：確認 --shift 的秒數")
        blocks.append(f"{n}\n{timecode}\n{text}")
    return "\n\n".join(blocks) + "\n"


def build(source: Path, shift_seconds: float, prepend: Path | None = None,
          tolerance_seconds: float = DEFAULT_INTRO_TOLERANCE) -> tuple[str, int]:
    """回傳（新 SRT 的內容, 段數）。"""
    shift_ms = round(shift_seconds * 1000)
    tolerance_ms = round(tolerance_seconds * 1000)
    items = [(start + shift_ms, end + shift_ms, text) for start, end, text in cues(source)]
    if prepend is not None:
        intro = cues(prepend)
        for number, (start, end, _) in enumerate(intro, start=1):
            if start >= shift_ms:
                raise ShiftError(f"片頭字幕第 {number} 段從 {start / 1000:.3f} 秒開始，已經在片頭（{shift_seconds:g} 秒）"
                                 "之後：確認 --shift 是接好之後片頭的實際長度（ffprobe 量），或 --prepend 給錯檔")
            if end > shift_ms + tolerance_ms:
                raise ShiftError(f"片頭字幕第 {number} 段結束在 {end / 1000:.3f} 秒，比片頭（{shift_seconds:g} 秒）長 "
                                 f"{(end - shift_ms) / 1000:.3f} 秒，超過容許的 {tolerance_seconds:g} 秒，會和正片第一段疊在一起："
                                 "先確認 --shift 是接好之後片頭的實際長度（ffprobe 量）；字幕真的比片頭長就把那段"
                                 "結束時間改到片頭內；確定只是剪接編碼的誤差才加大 --intro-tolerance")
        # 容許範圍內超出一點的，截到片頭結束：不截的話併好的檔會在交界重疊，validate_srt 不會過
        intro = [(start, min(end, shift_ms), text) for start, end, text in intro]
        items = intro + items
    return render(items), len(items)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="把 SRT 整段往後移幾秒另存新檔（成片前面接了片頭時用），段號重排、文字不動")
    ap.add_argument("input", type=Path, help="要移的 SRT（正片字幕）")
    ap.add_argument("--shift", type=seconds_argument, required=True, metavar="SECONDS",
                    help="往後移幾秒（秒或 HH:MM:SS.mmm），通常是片頭的長度")
    ap.add_argument("--out", type=Path, required=True, help="輸出的 SRT，不能和輸入同一個檔")
    ap.add_argument("--prepend", type=Path, help="片頭自己的字幕，放在最前面、時間不動")
    ap.add_argument("--intro-tolerance", type=seconds_argument, default=DEFAULT_INTRO_TOLERANCE, metavar="SECONDS",
                    help=f"片頭字幕可以比片頭長多少秒，超出的截到片頭結束（預設 {DEFAULT_INTRO_TOLERANCE:g}：剪接重新編碼的誤差）")
    args = ap.parse_args(argv)
    missing = [str(p) for p in (args.input, args.prepend) if p is not None and not p.is_file()]
    if missing:
        print(f"[ERR] 找不到字幕檔：{'、'.join(missing)}", file=sys.stderr)
        return 2
    # same_file 問檔案系統：大小寫不同的路徑、硬連結也認得出是同一個檔
    if any(same_file(args.out, source) for source in (args.input, args.prepend) if source is not None):
        print("[ERR] --out 不能和輸入同一個檔：另存新檔，原檔留著對照", file=sys.stderr)
        return 2
    try:
        text, count = build(args.input, args.shift, args.prepend, args.intro_tolerance)
    except ShiftError as exc:
        print(f"[ERR] {exc}", file=sys.stderr)
        return 2
    try:
        args.out.write_text(text, encoding="utf-8")
    except OSError as exc:
        print(f"[ERR] 寫不了 {args.out}：{exc.strerror or type(exc).__name__}（資料夾在不在、能不能寫）", file=sys.stderr)
        return 2
    print(f"[OK] {args.out}（{count} 段，正片字幕移了 {args.shift:g} 秒）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_SHIFT_SRT_PY_CB21CE375B

# video-processing-automation/scripts/smart_cut.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/smart_cut.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/smart_cut.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_SMART_CUT_PY_5EC07F3E6C'
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
smart_cut.py — auto-editor 包裝腳本
偵測音量低於閾值的片段並剪掉，輸出只有人聲的影片。

交付前的保護：
- auto-editor 一律先寫進本機暫存資料夾，確認時長與串流正常後，才用
  shutil.copy2 複製到 --out。--out 常在 Google Drive 這類同步資料夾，
  讓外部程式直接寫進去，可能留下不完整或消失的檔案。
- 剪完用 ffmpeg blackdetect 掃一次黑畫面；有黑段就不交付，除非加
  --allow-black（只在確認原片本來就有黑畫面時使用）。
- --trial 只剪一段樣本（預設 45 秒）給人試聽，參數確認後再剪全片。
- 可變幀率判斷：avg_frame_rate 與 r_frame_rate 用 Fraction 精確比對，差一點點
  也算 VFR（容差比對曾漏判約 29.99999 fps 的螢幕錄影，剪到中段整片變黑）；
  畫格間隔不均也算。--force-cfr 或 --cfr-fps 一律先轉固定幀率。
- 來源沒有音軌就停（結束代碼 4）：去靜音靠聲音判斷，沒有聲音剪不出東西。
- --temp-dir 只在系統碟空間不夠時用，而且要指到本機磁碟；指到雲端同步資料夾
  就失去「先寫本機」的保護，腳本會拒絕。
"""
from __future__ import annotations
import argparse
from fractions import Fraction
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import edit_plan

EXIT_BLACK = 3
EXIT_NO_AUDIO = 4
HIGH_CUT_RATIO = 0.5   # 剪掉超過一半就提醒查證：可能剪到字，也可能原片本來就有很多空檔
# 雲端同步資料夾的路徑特徵（比對整段資料夾名稱，不比對子字串）；--temp-dir 指到這些地方就拒絕
CLOUD_SYNC_PARENTS = (("Library", "CloudStorage"), ("Library", "Mobile Documents"))
CLOUD_SYNC_FOLDERS = ("Dropbox", "OneDrive", "Google Drive", "iCloud Drive")


def check_deps() -> list[str]:
    """回傳 auto-editor 的呼叫前綴（CLI 或 python3 -m auto_editor）。"""
    if shutil.which("ffmpeg") is None:
        print("[ERR] 找不到 ffmpeg。請先安裝 ffmpeg 並加入 PATH。", file=sys.stderr)
        sys.exit(1)
    if shutil.which("auto-editor") is not None:
        return ["auto-editor"]
    # 退而用 python3 -m auto_editor
    try:
        subprocess.check_output([sys.executable, "-m", "auto_editor", "--version"], stderr=subprocess.STDOUT)
        return [sys.executable, "-m", "auto_editor"]
    except Exception:
        print("[ERR] 找不到 auto-editor。請先安裝：pip install auto-editor", file=sys.stderr)
        sys.exit(1)


def get_duration(path: Path) -> float:
    """用 ffprobe 取得影片秒數。"""
    out = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path),
    ], text=True).strip()
    return float(out)


def stream_types(path: Path) -> set[str]:
    """回傳檔案內的串流種類，例如 {"video", "audio"}。"""
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "stream=codec_type",
        "-of", "csv=p=0", str(path),
    ], text=True)
    return {line.strip().strip(",") for line in out.splitlines() if line.strip()}


def inspect_frame_timing(path: Path) -> tuple[bool, str]:
    result = subprocess.run([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_frames", "-show_streams",
        "-show_entries", "frame=best_effort_timestamp_time:stream=index,avg_frame_rate,r_frame_rate",
        "-of", "json", str(path),
    ], capture_output=True, text=True, check=True)
    data = json.loads(result.stdout)
    streams = data.get("streams") or []
    if not streams:
        raise ValueError("輸入沒有可讀取的視訊流")
    timestamps = [float(frame["best_effort_timestamp_time"]) for frame in data.get("frames", [])
                  if "best_effort_timestamp_time" in frame]
    intervals = [right - left for left, right in zip(timestamps, timestamps[1:])]
    if any(interval <= 0 or not math.isfinite(interval) for interval in intervals):
        raise ValueError("視訊時間戳未嚴格遞增")
    interval_variable = bool(intervals) and max(intervals) - min(intervals) > max(0.001, min(intervals) * 0.05)
    average = read_rate(streams[0], "avg_frame_rate")
    nominal = read_rate(streams[0], "r_frame_rate")
    # 精確比對，不設容差：0.01 fps 的容差曾讓 29.99999 fps 的螢幕錄影漏判，auto-editor 剪到中段開始全黑
    rate_variable = average is not None and nominal is not None and average != nominal
    target = pick_target_rate(average, nominal)
    return interval_variable or rate_variable or streams[0].get("index", 0) != 0, str(target)


def read_rate(stream: dict, key: str) -> Fraction | None:
    """讀 ffprobe 的幀率欄位；0/0、N/A 或非正值回傳 None（等於沒有資料）。"""
    try:
        rate = Fraction(str(stream.get(key, "0/1")))
    except (ValueError, ZeroDivisionError):
        return None
    return rate if rate > 0 else None


def pick_target_rate(average: Fraction | None, nominal: Fraction | None) -> Fraction:
    """選固定幀率前處理的目標：兩者相差 1% 內取名義幀率（例如 30.0001 對 30 就用 30），否則取平均幀率。"""
    sane = [rate for rate in (average, nominal) if rate is not None and rate <= 240]
    if not sane:
        raise ValueError("無法取得合理的目標幀率")
    if average in sane and nominal in sane and abs(average - nominal) <= nominal / 100:
        return nominal.limit_denominator(1001)
    return sane[0].limit_denominator(1001)


def convert_to_constant_rate(source: Path, output: Path, frame_rate: str) -> None:
    subprocess.run([
        "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(source), "-map", "0:v:0", "-map", "0:a?",
        "-fps_mode", "cfr", "-r", frame_rate,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-ac", "2", "-c:a", "aac", "-b:a", "192k", str(output),  # 單聲道＋192k 會讓 ffmpeg 9.1 的 aac 卡住
    ], check=True)
    if not output.is_file() or not output.stat().st_size:
        raise ValueError("固定幀率前處理未產生有效檔案")


def extract_sample(source: Path, output: Path, start: float, seconds: float, frame_rate: str) -> None:
    """切一段固定幀率樣本給 --trial 試剪用；重新編碼，避免關鍵影格造成起點偏移。"""
    subprocess.run([
        "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
        "-ss", f"{start:.3f}", "-i", str(source), "-t", f"{seconds:.3f}",
        "-map", "0:v:0", "-map", "0:a?",
        "-fps_mode", "cfr", "-r", frame_rate,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-ac", "2", "-c:a", "aac", "-b:a", "192k", str(output),  # 單聲道＋192k 會讓 ffmpeg 9.1 的 aac 卡住
    ], check=True)
    if not output.is_file() or not output.stat().st_size:
        raise ValueError("試剪樣本未產生有效檔案")


def trial_start(duration: float, seconds: float, requested: float | None) -> float:
    """沒指定起點時取全片約三分之一處；片子太短就從頭開始。"""
    if requested is not None:
        if not 0 <= requested < duration:   # 寫成這樣 nan 也會被擋下
            raise ValueError("--trial-start 必須介於 0 與影片長度之間")
        return requested
    if duration <= seconds * 1.5:
        return 0.0
    return min(duration / 3, duration - seconds)


def detect_black_segments(path: Path, min_duration: float = 0.05,
                          pixel_threshold: float = 0.10) -> list[tuple[float, float]]:
    """用 ffmpeg blackdetect 掃黑畫面，回傳 (開始秒, 結束秒) 清單。"""
    result = subprocess.run([
        "ffmpeg", "-nostdin", "-hide_banner", "-i", str(path),
        "-vf", f"blackdetect=d={min_duration}:pix_th={pixel_threshold}",
        "-an", "-f", "null", "-",
    ], capture_output=True, text=True, errors="replace")
    if result.returncode != 0:
        raise ValueError(f"blackdetect 執行失敗：{result.stderr[-300:]}")
    pattern = re.compile(r"black_start:\s*([0-9.]+)\s+black_end:\s*([0-9.]+)")
    return [(float(start), float(end)) for start, end in pattern.findall(result.stderr)]


def verify_cut(path: Path, reference_duration: float, need_audio: bool) -> float:
    """確認剪輯結果有畫面、有聲音（原片有的話），且時長合理。"""
    if not path.is_file() or not path.stat().st_size:
        raise ValueError("auto-editor 沒有產生輸出檔")
    duration = get_duration(path)
    if not duration > 0:
        raise ValueError("輸出時長為 0")
    if duration > reference_duration + 1.0:
        raise ValueError(f"輸出 {fmt(duration)} 比來源 {fmt(reference_duration)} 還長，判定異常")
    kinds = stream_types(path)
    if "video" not in kinds:
        raise ValueError("輸出沒有視訊串流")
    if need_audio and "audio" not in kinds:
        raise ValueError("來源有聲音但輸出沒有音訊串流")
    return duration


def deliver(temp_output: Path, destination: Path) -> None:
    """本機暫存檔驗證過後才複製到目的地，並核對檔案大小。"""
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(temp_output, destination)
    if destination.stat().st_size != temp_output.stat().st_size:
        raise ValueError(f"複製到 {destination} 後大小不符，請重跑")


def fmt(seconds: float) -> str:
    total = max(0, int(seconds))
    hours, rest = divmod(total, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def parse_keep(spec: str) -> tuple[float, float]:
    """'START-END'（秒數或 HH:MM:SS[.mmm]）→ (start, end) 秒。"""
    def secs(t: str) -> float:   # 和剪輯清單同一套規則：nan、inf、負數、科學記號都不收
        try:
            return edit_plan.to_seconds(t)
        except ValueError as exc:
            raise ValueError(f"--keep 的時間讀不懂：{spec[:60]}（{exc}）") from None
    if "-" not in spec:
        raise ValueError(f"--keep 要寫成 開始-結束：{spec}")
    a, b = spec.split("-", 1)
    start, end = secs(a), secs(b)
    if not end > start >= 0:
        raise ValueError(f"--keep 結束要大於開始：{spec}")
    return start, end


def high_cut_note(reference_duration: float, output_duration: float) -> str | None:
    """剪掉比例超過一半時回傳提醒文字，否則回傳 None。"""
    if not reference_duration > 0 or output_duration >= reference_duration:
        return None
    ratio = 1 - output_duration / reference_duration
    if ratio <= HIGH_CUT_RATIO:
        return None
    return (f"[CHECK] 剪掉 {ratio * 100:.1f}%，超過一半：先別往下做。試聽開頭、中段、結尾有沒有字被吃掉；"
            "轉錄後再用每分鐘字數對照這位講者平常的語速，句子完整、語速正常才代表原片本來就有很多空檔"
            "（示範等待、換場），不是剪過頭。剪到字就降 --threshold 或加大 --margin 重剪。")


def keep_args(ranges, offset=0.0, length=None):
    """auto-editor 的 --add-in 參數；試剪時換算成樣本裡的時間，樣本外的區段略過。"""
    out = []
    for start, end in ranges:
        a, b = start - offset, end - offset
        if length is not None:
            a, b = max(0.0, a), min(length, b)
        if b > a:
            out += ["--add-in", f"{a:.3f}s,{b:.3f}s"]
    return out


def trial_path(out: Path) -> Path:
    return out.with_name(f"{out.stem}.trial{out.suffix or '.mp4'}")


def cloud_sync_marker(path: Path) -> str | None:
    """路徑在雲端同步資料夾裡就回傳命中的資料夾名稱，否則回傳 None。"""
    parts = path.parts
    for left, right in zip(parts, parts[1:]):
        if (left, right) in CLOUD_SYNC_PARENTS:
            return f"{left}/{right}"
    for part in parts:
        for name in CLOUD_SYNC_FOLDERS:
            if part == name or part.startswith((f"{name}-", f"{name} (", f"{name} - ")):
                return part
    return None


def resolve_temp_root(temp_dir: Path | None) -> Path | None:
    """--temp-dir 只接受本機路徑；指到雲端同步資料夾會失去「先寫本機」的保護。"""
    if temp_dir is None:
        return None
    root = temp_dir.expanduser().resolve()
    marker = cloud_sync_marker(root)
    if marker:
        raise ValueError(f"--temp-dir 指到雲端同步資料夾（含「{marker}」）：{root}；請改指本機磁碟，或不加讓系統決定")
    root.mkdir(parents=True, exist_ok=True)
    return root


def black_hint(forced_cfr: bool) -> str:
    """黑畫面閘門擋下時的下一步建議。"""
    if forced_cfr:
        return "已經先轉固定幀率仍有黑段：檢查原片那幾段是不是本來就黑；確認是原片本來的黑畫面才加 --allow-black。"
    return ("先加 --force-cfr 重跑（一律先轉固定幀率，可變幀率漏判時常見這種黑段）；"
            "仍有黑段再檢查原片，確認原片本來就有黑畫面才加 --allow-black。")


def main() -> None:
    ap = argparse.ArgumentParser(description="智能剪口播：去除靜音片段")
    ap.add_argument("input", type=Path, help="輸入影片檔")
    ap.add_argument("--out", type=Path, required=True, help="輸出影片檔")
    ap.add_argument("--margin", default="0.2s", help="每段語音前後保留秒數，預設 0.2s")
    ap.add_argument("--threshold", default="0.04", help="音量門檻，預設 0.04")
    ap.add_argument("--cfr-fps", help="指定固定幀率前處理的目標幀率，例如 24000/1001；有給就一律先轉")
    ap.add_argument("--force-cfr", action="store_true",
                    help="不論偵測結果，一律先轉固定幀率再剪（黑畫面閘門擋下時加這個重跑）")
    ap.add_argument("--temp-dir", type=Path,
                    help="本機暫存根目錄，預設系統暫存區；只在系統碟空間不夠時用，不可指到雲端同步資料夾")
    ap.add_argument("--trial", action="store_true",
                    help="只剪一段樣本，寫到 <out 主檔名>.trial.mp4，給人試聽確認參數")
    ap.add_argument("--trial-seconds", type=edit_plan.seconds_argument, default=45.0, help="試剪樣本長度，預設 45 秒")
    ap.add_argument("--trial-start", type=edit_plan.seconds_argument, help="試剪起點秒數；預設取全片約三分之一處")
    ap.add_argument("--allow-black", action="store_true",
                    help="確認原片本來就有黑畫面時才使用；否則偵測到黑段會拒絕交付")
    ap.add_argument("--black-min-duration", type=edit_plan.seconds_argument, default=0.05,
                    help="blackdetect 判定黑段的最短秒數，預設 0.05")
    ap.add_argument("--keep", action="append", default=[], metavar="START-END",
                    help="這段一律保留不剪（片頭片尾配樂、純音樂段）；可重複，時間用秒數或 HH:MM:SS")
    args = ap.parse_args()

    ae = check_deps()

    if not args.input.exists():
        print(f"[ERR] 找不到輸入檔：{args.input}", file=sys.stderr)
        sys.exit(1)
    if args.trial and args.trial_seconds <= 0:
        raise SystemExit("--trial-seconds 必須大於 0")
    for name, text in (("--margin", args.margin), ("--threshold", args.threshold)):
        if re.search(r"nan|inf", str(text), re.IGNORECASE):   # 這兩個原樣交給 auto-editor，先擋掉說不通的值
            raise SystemExit(f"{name} 不能是 nan 或 inf：{text}")
    try:
        keep_ranges = [parse_keep(k) for k in args.keep]
    except ValueError as exc:
        raise SystemExit(str(exc))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    destination = trial_path(args.out) if args.trial else args.out
    if edit_plan.same_file(args.input, args.out) or edit_plan.same_file(args.input, destination):
        raise SystemExit("輸出不能覆寫輸入影片")
    force_cfr = args.force_cfr or bool(args.cfr_fps)
    phase = "暫存資料夾檢查"
    try:
        temp_root = resolve_temp_root(args.temp_dir)
        phase = "音軌檢查"
        need_audio = "audio" in stream_types(args.input)
        if not need_audio:
            print(f"[ERR] {args.input} 沒有音軌，停止：去靜音是靠聲音判斷哪裡沒人講話，沒有聲音就無從剪起。"
                  "這支素材請改用手動剪接，或先確認匯出時有沒有把聲音一起輸出。", file=sys.stderr)
            sys.exit(EXIT_NO_AUDIO)
        phase = "幀率檢查"
        variable_rate, target_rate = inspect_frame_timing(args.input)
        if args.cfr_fps:
            chosen_rate = Fraction(args.cfr_fps)
            if not 0 < chosen_rate <= 240:
                raise ValueError("目標幀率必須介於 0 與 240")
            target_rate = str(chosen_rate)
        dur_in = get_duration(args.input)
        with tempfile.TemporaryDirectory(prefix="video-cfr-", dir=temp_root) as temp_directory:
            temp = Path(temp_directory)
            editor_input = args.input
            reference_duration = dur_in
            keep = keep_args(keep_ranges)
            if args.trial:
                phase = "試剪樣本"
                start = trial_start(dur_in, args.trial_seconds, args.trial_start)
                editor_input = temp / "trial-source.mp4"
                print(f"[INFO] 試剪樣本：從 {fmt(start)} 起 {args.trial_seconds:g} 秒")
                extract_sample(args.input, editor_input, start, args.trial_seconds, target_rate)
                reference_duration = get_duration(editor_input)
                keep = keep_args(keep_ranges, offset=start, length=reference_duration)
            elif variable_rate or force_cfr:
                phase = "幀率前處理"
                editor_input = temp / "source.mp4"
                reason = "可變幀率" if variable_rate else "指定一律轉固定幀率"
                print(f"[INFO] {reason}前處理：目標 {target_rate} fps（在本機暫存區轉檔，會多花一次全片重編碼的時間）")
                convert_to_constant_rate(args.input, editor_input, target_rate)
            phase = "auto-editor 剪輯"
            temp_output = temp / f"cut{destination.suffix or '.mp4'}"
            cmd = [*ae, str(editor_input), "--margin", args.margin,
                   "--edit", f"audio:threshold={args.threshold}", *keep, "--no-open", "-o", str(temp_output)]
            print(f"[CMD] {' '.join(cmd)}")
            rc = subprocess.call(cmd)
            if rc != 0:
                print(f"[ERR] auto-editor 失敗，退出碼 {rc}；未寫入 {destination}", file=sys.stderr)
                sys.exit(rc)
            phase = "輸出驗證"
            dur_out = verify_cut(temp_output, reference_duration, need_audio)
            phase = "黑畫面檢查"
            print("[INFO] 用 blackdetect 掃描黑畫面…")
            blacks = detect_black_segments(temp_output, args.black_min_duration)
            if blacks:
                listed = "、".join(f"{fmt(start)}–{fmt(end)}" for start, end in blacks[:10])
                if not args.allow_black:
                    converted = args.trial or variable_rate or force_cfr
                    print(f"[ERR] 剪輯結果有 {len(blacks)} 段黑畫面（{listed}），拒絕交付，"
                          f"未寫入 {destination}。{black_hint(converted)}",
                          file=sys.stderr)
                    sys.exit(EXIT_BLACK)
                print(f"[WARN] 有 {len(blacks)} 段黑畫面（{listed}），因 --allow-black 仍交付")
            phase = "複製到目的地"
            deliver(temp_output, destination)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"[ERR] {phase}失敗，未交付：{exc}", file=sys.stderr)
        raise SystemExit(1) from exc

    if reference_duration > 0 and dur_out <= reference_duration:
        detail = f"剪掉 {(1 - dur_out / reference_duration) * 100:.1f}%"
    elif dur_out > reference_duration:
        detail = f"編碼尾幀差 +{dur_out - reference_duration:.2f}s"
    else:
        detail = "無可計算的時長差"
    print(f"[OK] 原長 {fmt(reference_duration)} → 新長 {fmt(dur_out)}（{detail}）：{destination}")
    note = high_cut_note(reference_duration, dur_out)
    if note:
        print(note)
    if args.trial:
        print("[TRIAL] 請試聽樣本，確認 --threshold／--margin 後，拿掉 --trial 再剪全片。")


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_SMART_CUT_PY_5EC07F3E6C
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/smart_cut.py"

# video-processing-automation/scripts/srt_to_txt.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/srt_to_txt.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/srt_to_txt.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_SRT_TO_TXT_PY_D1B61E765F'
#!/usr/bin/env python3
"""把清字後的 SRT 轉成可閱讀的純文字檔。

輸出格式：
  - 移除段號與時間碼
  - 同一句子的片段（沒以強標點結尾）會自動串接
  - 強標點（。！？）後換行，形成可讀段落
  - 適合做字幕貼文、影片描述、封面素材

用法：
  python3 srt_to_txt.py <in.srt> --out <out.txt>
"""
import argparse
import re
import sys
from pathlib import Path

STRONG_PUNCT = set("。！？!?…")
LONG_PARAGRAPH = 500   # 一段超過這麼多字，多半是清字時沒補句號、問號


def long_paragraphs(text: str, limit: int = LONG_PARAGRAPH) -> list[int]:
    """回傳超過 limit 字（不算空白）的段落長度：只在強標點換段，沒補標點就會整份黏成一段。"""
    sizes = [sum(1 for c in para if not c.isspace()) for para in text.split("\n\n")]
    return [size for size in sizes if size > limit]


def parse_srt(path: Path):
    content = path.read_text(encoding="utf-8-sig")
    blocks = re.split(r"\r?\n\r?\n", content.strip())
    texts = []
    for b in blocks:
        lines = b.strip().splitlines()
        if len(lines) < 3:
            continue
        # lines[0]=段號, lines[1]=時間碼, lines[2:]=文字
        text = " ".join(l.strip() for l in lines[2:] if l.strip())
        if text:
            texts.append(text)
    return texts


def join_to_paragraphs(segments) -> str:
    """把片段串成段落，遇強標點才換行。"""
    out = []
    buf = ""
    for seg in segments:
        # 中文之間直接相接，避免插空白
        if buf and buf[-1].isascii() and seg[:1].isascii():
            buf += " " + seg
        else:
            buf += seg
        if buf and buf[-1] in STRONG_PUNCT:
            out.append(buf)
            buf = ""
    if buf:
        out.append(buf)
    return "\n\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    segs = parse_srt(args.src)
    text = join_to_paragraphs(segs)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text + "\n", encoding="utf-8")

    n_chars = sum(1 for c in text if not c.isspace())
    n_paras = text.count("\n\n") + 1
    print(f"[OK] 輸出 {args.out}")
    print(f"     {n_paras} 段落，{n_chars} 字")
    too_long = long_paragraphs(text)
    if too_long:
        print(f"[CHECK] 有 {len(too_long)} 段超過 {LONG_PARAGRAPH} 字（最長 {max(too_long)} 字）："
              "純文字只在 。！？ 處換段，多半是清字時沒補標點；回到清字補上全形標點再轉一次")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_SRT_TO_TXT_PY_D1B61E765F
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/srt_to_txt.py"

# video-processing-automation/scripts/subtitle_layout.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/subtitle_layout.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/subtitle_layout.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_SUBTITLE_LAYOUT_PY_41415FCD23'
#!/usr/bin/env python3
"""估算燒進畫面的字幕會佔哪一塊，用來做兩種檢查。

  burn-check      燒字幕前：哪幾段會超出畫面（真的看不到字）、哪幾段行數太多。
  vertical-check  要轉 9:16 前：字幕跟著前景縮進直式畫布後，會不會落在平台介面蓋住的範圍。

兩種檢查都只算位置、不產生影片。libass 路線的字寬依字型而定：同樣的字級，各字型的全形字距
從行高的 0.69 倍到 1.00 倍都量到過（2026-12-12 本機 22 個繁中字型）。所以命令列與燒錄腳本會先用
font_widths.py 把要用的那個字型實際量一次；量不到才用保守值（量過的字型裡最寬的值，可能多報）。
結果仍是「可能超出」的提醒，燒完還是要看抽出來的那張畫面。OpenCV 路線燒錄時另外用實際字型量。
OpenCV 路線判斷「超出畫面」只看文字本身；文字後面那張底色卡片左右多出來的留白被切到不算，
轉直式的安全區檢查才把卡片算進去。
結束代碼：0 沒問題；2 檔案或參數問題（找不到檔、尺寸或字級不是正數、格式寫錯）；
3 有字幕落在直式安全區外；5 有字幕超出畫面。
"""

from __future__ import annotations

from pathlib import Path
import argparse
import math
import sys
import unicodedata

EXIT_USAGE = 2
EXIT_UNSAFE = 3
EXIT_OVERFLOW = 5

# libass 把 SRT 當成 384x288 的畫布排版：字高、底邊距都照畫面高度等比放大。
SCRIPT_HEIGHT = 288
SCRIPT_WIDTH = 384
SIDE_MARGIN = 10
# burn_subtitles_ffmpeg.py 的字有 2 個腳本單位的外框，左右各多這麼寬，一樣會被畫面切掉。
OUTLINE = 2
# 固定參考值：蘋方實測全形字的字距約為行高的 0.72 倍，估寬一點。只適用蘋方與思源黑體
# （Noto Sans TC）；黑體-繁、細明體、源石黑體等字型的字更寬，要用實量或保守值。
ADVANCE_RATIO = 0.75
# 半形字各占幾個全形字寬。2026-12-12 在本機用 libass＋蘋方逐字燒出來量，每一類取該類最寬的字
# 再往上進位：W、M、m、@、% 幾乎和全形字一樣寬（最寬 0.97）；其餘大寫與 w、& 最寬 0.77；
# 空白 0.34；小寫、數字、標點最寬 0.61。
BROAD_GLYPHS = frozenset("WMm@%")
BROAD_SHARE = 0.98
CAPITAL_EXTRAS = frozenset("w&")
CAPITAL_SHARE = 0.78
BLANK_SHARE = 0.35
SLIM_SHARE = 0.62
# 同一批實測裡各類最窄的字，往下取：全形字 0.95、那幾個寬字最窄 0.81、其餘半形最窄 0.22（l、I）。
# 用來判斷「這一行確定會折」：偏寬的估法說會折、偏窄的估法說不會時，實際可能是不折的一整行。
LEAN_FULLWIDTH_SHARE = 0.94
LEAN_BROAD_SHARE = 0.80
LEAN_HALFWIDTH_SHARE = 0.22

# OpenCV 路線（burn_subtitles.py）寫死的排版數字。
CV_FONT_RATIO = 0.038
CV_BOTTOM_RATIO = 0.12
CV_PAD_X = 24
CV_PAD_Y = 10

# 1080x1920 上三大短影音平台都不會蓋到的範圍，換成比例；出處見 references/short-video.md。
# 右緣分兩段：TikTok 的按鈕欄在 y 840 以下變寬，那裡只到 x 780。
SAFE_LEFT, SAFE_TOP, SAFE_RIGHT, SAFE_BOTTOM = 120 / 1080, 288 / 1920, 888 / 1080, 1248 / 1920
SAFE_NARROW_FROM, SAFE_NARROW_RIGHT = 840 / 1920, 780 / 1080


def is_fullwidth(char: str) -> bool:
    return unicodedata.east_asian_width(char) in ("W", "F")


def glyph_share(char: str) -> float:
    """這個字占幾個全形字寬。"""
    if is_fullwidth(char):
        return 1.0
    if char in BROAD_GLYPHS:
        return BROAD_SHARE
    if char.isupper() or char in CAPITAL_EXTRAS:
        return CAPITAL_SHARE
    if char.isspace():
        return BLANK_SHARE
    return SLIM_SHARE


def text_units(line: str) -> float:
    """一行字有幾個全形字寬：中日韓全形算 1，半形字依 glyph_share 的分類。"""
    return sum(glyph_share(char) for char in line)


def is_ambiguous(char: str) -> bool:
    """刪節號、破折號、彎引號這類字：Unicode 沒規定寬度，中文字型多半畫成全形（實量蘋方的
    「…」「—」和全形字一樣寬），也有畫成半形的。偏寬的估法當全形，偏窄的估法當最窄的半形。
    帶重音的拉丁字母、希臘與西里爾字母在 Unicode 裡也屬於這一類，但它們是字母、照半形算。"""
    return unicodedata.east_asian_width(char) == "A" and not unicodedata.category(char).startswith("L")


def glyph_class(char: str) -> str:
    if is_fullwidth(char):
        return "full"
    if is_ambiguous(char):
        return "ambiguous"
    if char in BROAD_GLYPHS:
        return "broad"
    if char.isupper() or char in CAPITAL_EXTRAS:
        return "capital"
    return "blank" if char.isspace() else "slim"


class GlyphWidths:
    """一張字寬表：每個字的字距是「一行字高」的幾倍（libass 的 FontSize 指的就是行高）。

    wide(字) 往寬的方向取，用來判斷會不會超出；lean(字) 往窄的方向取，用來判斷「確定會折行」。
    """

    def __init__(self, label: str, wide, lean):
        self.label, self.wide, self.lean = label, wide, lean

    def wide_units(self, line: str) -> float:
        return sum(self.wide(char) for char in line)

    def lean_units(self, line: str) -> float:
        return sum(self.lean(char) for char in line)


def class_widths(label: str, wide: dict[str, float], lean: dict[str, float]) -> GlyphWidths:
    """依字的類別（full／broad／capital／blank／slim）給固定倍數的字寬表。"""
    return GlyphWidths(label, lambda char: wide[glyph_class(char)], lambda char: lean[glyph_class(char)])


REFERENCE_WIDTHS = class_widths(
    "固定參考值（蘋方、思源黑體）",
    {"full": ADVANCE_RATIO, "ambiguous": ADVANCE_RATIO, "broad": BROAD_SHARE * ADVANCE_RATIO,
     "capital": CAPITAL_SHARE * ADVANCE_RATIO, "blank": BLANK_SHARE * ADVANCE_RATIO,
     "slim": SLIM_SHARE * ADVANCE_RATIO},
    {"full": LEAN_FULLWIDTH_SHARE * ADVANCE_RATIO, "broad": LEAN_BROAD_SHARE * ADVANCE_RATIO,
     "ambiguous": LEAN_HALFWIDTH_SHARE * ADVANCE_RATIO, "capital": LEAN_HALFWIDTH_SHARE * ADVANCE_RATIO,
     "blank": LEAN_HALFWIDTH_SHARE * ADVANCE_RATIO, "slim": LEAN_HALFWIDTH_SHARE * ADVANCE_RATIO})
# 保守值：2026-12-12 在本機量過的 22 個繁中字型裡，每一類最寬（wide）與最窄（lean）的字，再各留一點餘裕。
# 全形字最寬是行高的 1.00 倍（黑體-繁、細明體、儷黑 Pro）；半形最寬 0.96（黑體-繁的 W）。
WORST_WIDTHS = class_widths(
    "保守值（量過的字型裡最寬的）",
    {"full": 1.0, "ambiguous": 1.0, "broad": 0.98, "capital": 0.90, "blank": 0.52, "slim": 0.74},
    {"full": 0.48, "ambiguous": 0.11, "broad": 0.42, "capital": 0.11, "blank": 0.11, "slim": 0.11})
# 實量的數字再留 1% 當偏寬的估法、少 3% 當偏窄的估法（字距微調與取整的誤差）。
MEASURED_WIDE, MEASURED_LEAN = 1.01, 0.97


def measured_widths(label: str, full_wide: float, full_lean: float, glyphs: dict[str, float]) -> GlyphWidths:
    """font_widths.py 量出來的字寬表。glyphs 是 {半形字: 倍數}；沒量到的半形字用同類裡量到最寬／最窄的。"""
    by_class: dict[str, list[float]] = {}
    for char, ratio in glyphs.items():
        by_class.setdefault(glyph_class(char), []).append(ratio)
    everything = [ratio for ratios in by_class.values() for ratio in ratios] or [full_wide]

    def wide(char: str) -> float:
        if is_fullwidth(char) or is_ambiguous(char):
            return full_wide * MEASURED_WIDE
        if char in glyphs:
            return glyphs[char] * MEASURED_WIDE
        return max(by_class.get(glyph_class(char), everything)) * MEASURED_WIDE

    def lean(char: str) -> float:
        if is_fullwidth(char):
            return full_lean * MEASURED_LEAN
        if char in glyphs:
            return glyphs[char] * MEASURED_LEAN
        return min(by_class.get(glyph_class(char), everything)) * MEASURED_LEAN   # 寬度不明的字也走這裡

    return GlyphWidths(label, wide, lean)


def solid_runs(line: str) -> list[str]:
    """把一行切成「中間不能折行」的小段。實測 libass 只在空白、以及全形字的前後折行；
    一串連在一起的半形字（網址、沒有空白的英文）不會被拆開，太長就直接超出畫面。"""
    runs, current = [], ""
    for char in line:
        if char.isspace() or is_fullwidth(char):
            runs.extend(piece for piece in (current, char) if piece)
            current = ""
        else:
            current += char
    if current:
        runs.append(current)
    return runs


def greedy_lines(runs: list[str], unit_px, usable: float) -> int:
    """照順序一段一段往一行裡塞、塞不下就換行，會排成幾行。unit_px 是「一小段 → 像素寬」。

    行尾的空白不占寬度。用偏寬的字寬來塞，行數只會比實際多、不會少：光用總寬除以可用寬度會少算，
    因為每一行的尾巴都有塞不進下一小段而空著的地方（實量直式畫面上的中英混排，除出來 3 行、實際 4 行）。
    """
    count, used, gap = 1, 0.0, 0.0
    for run in runs:
        size = unit_px(run)
        if run.isspace():
            gap += size if used else 0.0
            continue
        if used and used + gap + size > usable:
            count, used = count + 1, size
        else:
            used += gap + size
        gap = 0.0
    return count


def libass_box(lines: list[str], width: int, height: int, font_size: int = 20, margin_v: int = 42,
               widths: GlyphWidths | None = None) -> dict:
    """回傳這段字幕在原畫面上的估計位置，行數與寬度都往大的方向估。

    widths 是字寬表；沒給就用 REFERENCE_WIDTHS，那組數字只對蘋方與思源黑體夠寬。要檢查實際
    會燒的字幕時，用 font_widths.for_font() 取該字型實量的表（命令列與燒錄腳本都這樣做）。

    太長的行 libass 會自動折行並把各行排得差不多寬，但只在折得開的地方折：折不開的那一小段
    有多寬，這一行至少就有多寬。行數用偏寬的字寬算（寧可多算一行）；寬度則只有在偏窄的字寬
    也超過可用寬度、確定會折時才除以行數，否則當成一整行沒折。折開的各行不會剛好一樣寬
    （實量 45 個全形字折成 23＋22），所以除完再加上最寬那一小段的寬度。左右另外各加外框的寬度。
    """
    widths = widths or REFERENCE_WIDTHS
    line_px = font_size * height / SCRIPT_HEIGHT
    usable = width * (1 - 2 * SIDE_MARGIN / SCRIPT_WIDTH)
    rendered = 0
    widest = 0.0
    for line in lines or [""]:
        length = widths.wide_units(line) * line_px
        runs = [run for run in solid_runs(line) if not run.isspace()]
        stiffest = max((widths.wide_units(run) for run in runs), default=0.0) * line_px
        rendered += greedy_lines(solid_runs(line), lambda run: widths.wide_units(run) * line_px, usable)
        sure_wraps = max(1, min(math.ceil(widths.lean_units(line) * line_px / usable), len(runs)))
        longest = length / sure_wraps + (stiffest if sure_wraps > 1 else 0.0)
        widest = max(widest, min(longest, usable), stiffest)
    if widest:
        widest += 2 * OUTLINE * height / SCRIPT_HEIGHT
    bottom = height - margin_v * height / SCRIPT_HEIGHT
    top = bottom - rendered * line_px
    return {"lines": rendered, "left": (width - widest) / 2, "right": (width + widest) / 2,
            "top": top, "bottom": bottom}


def opencv_box(lines: list[str], width: int, height: int, measure=None, with_card: bool = True) -> dict:
    """OpenCV 路線不折行。measure 是「一行字 → 像素寬」的函式；沒給就用字數估。

    with_card=True 回傳底色卡片的範圍（文字四周各多一圈留白），轉直式的安全區檢查用這個；
    False 只回傳文字本身的範圍，判斷「字有沒有被畫面切掉」用這個。
    """
    font_px = int(height * CV_FONT_RATIO)
    measure = measure or (lambda line: text_units(line) * font_px)
    count = max(1, len(lines))
    pad_x, pad_y = (CV_PAD_X, CV_PAD_Y) if with_card else (0, 0)
    widest = max((measure(line) for line in lines), default=0.0) + 2 * pad_x
    first_top = height - int(height * CV_BOTTOM_RATIO) - count * (font_px + 10)
    return {"lines": count, "left": (width - widest) / 2, "right": (width + widest) / 2,
            "top": first_top - pad_y,
            "bottom": first_top + (count - 1) * (font_px + 15) + font_px + pad_y}


def box_for(route: str, lines: list[str], width: int, height: int, font_size: int, margin_v: int,
            measure=None, with_card: bool = True, widths: GlyphWidths | None = None) -> dict:
    if route == "opencv":
        return opencv_box(lines, width, height, measure, with_card)
    return libass_box(lines, width, height, font_size, margin_v, widths)


def burn_findings(cues, width: int, height: int, route: str = "libass", font_size: int = 20,
                  margin_v: int = 42, max_lines: int = 2, measure=None,
                  widths: GlyphWidths | None = None) -> tuple[list[dict], list[dict]]:
    """cues 是 [(段號, 行清單), ...]。回傳 (超出畫面的, 行數超過上限的)。widths 見 libass_box。"""
    outside, crowded = [], []
    for number, lines in cues:
        box = box_for(route, lines, width, height, font_size, margin_v, measure, with_card=False,
                      widths=widths)
        reasons = []
        if box["top"] < 0 or box["bottom"] > height:
            reasons.append(f"{box['lines']} 行疊起來高過畫面")
        if box["left"] < 0 or box["right"] > width:
            reasons.append("單行比畫面寬")
        if reasons:
            outside.append({"cue": number, "why": "、".join(reasons), "text": "".join(lines)[:24]})
        elif box["lines"] > max_lines:
            crowded.append({"cue": number, "why": f"會排成 {box['lines']} 行", "text": "".join(lines)[:24]})
    return outside, crowded


def fitted_rect(width: int, height: int, canvas_w: int, canvas_h: int) -> tuple[float, float, float]:
    """前景等比縮進畫布後的 (縮放倍率, 左上角 x, 左上角 y)。和 make_vertical.py 的做法一致。"""
    scale = min(canvas_w / width, canvas_h / height)
    return scale, (canvas_w - width * scale) / 2, (canvas_h - height * scale) / 2


def safe_for(box_bottom: float, canvas_w: int, canvas_h: int,
             safe: tuple[float, float, float, float] | None = None) -> tuple[float, float, float, float]:
    """下緣在 box_bottom（畫布座標）的字幕要待在哪個 (左, 上, 右, 下) 裡。

    指定了 safe 就整塊照它。沒指定用預設的兩段：字幕只要有一部分低於 y 840，就用下半段較窄的右緣。
    """
    if safe:
        return safe
    narrow = box_bottom > SAFE_NARROW_FROM * canvas_h + 0.5
    return (SAFE_LEFT * canvas_w, SAFE_TOP * canvas_h,
            (SAFE_NARROW_RIGHT if narrow else SAFE_RIGHT) * canvas_w, SAFE_BOTTOM * canvas_h)


def vertical_findings(cues, width: int, height: int, canvas_w: int = 1080, canvas_h: int = 1920,
                      safe: tuple[float, float, float, float] | None = None, route: str = "libass",
                      font_size: int = 20, margin_v: int = 42,
                      widths: GlyphWidths | None = None) -> list[dict]:
    """字幕先燒在原畫面、再整張縮進直式畫布：回傳落在安全區外的段落。widths 見 libass_box。"""
    scale, offset_x, offset_y = fitted_rect(width, height, canvas_w, canvas_h)
    unsafe = []
    for number, lines in cues:
        box = box_for(route, lines, width, height, font_size, margin_v, widths=widths)
        placed = {"left": offset_x + box["left"] * scale, "right": offset_x + box["right"] * scale,
                  "top": offset_y + box["top"] * scale, "bottom": offset_y + box["bottom"] * scale}
        left, top, right, bottom = safe_for(placed["bottom"], canvas_w, canvas_h, safe)
        sides = []
        if placed["bottom"] > bottom + 0.5:
            sides.append(f"下緣 y={placed['bottom']:.0f} 低於 {bottom:.0f}")
        if placed["top"] < top - 0.5:
            sides.append(f"上緣 y={placed['top']:.0f} 高於 {top:.0f}")
        if placed["right"] > right + 0.5:
            sides.append(f"右緣 x={placed['right']:.0f} 超過 {right:.0f}")
        if placed["left"] < left - 0.5:
            sides.append(f"左緣 x={placed['left']:.0f} 小於 {left:.0f}")
        if sides:
            unsafe.append({"cue": number, "why": "、".join(sides), "text": "".join(lines)[:24]})
    return unsafe


def vertical_advice(width: int, height: int, canvas_w: int, canvas_h: int,
                    safe: tuple[float, float, float, float] | None = None,
                    font_size: int = 20, widths: GlyphWidths | None = None, margin_v: int = 42) -> dict:
    """libass 路線的調整建議：一行放得下幾個全形字、--margin-v 至少多少字幕才進得了安全區。

    margin_v 是目前的邊距；太低時字數照「改成建議的邊距之後」的位置算，兩個建議才能一起用。
    """
    scale, _, offset_y = fitted_rect(width, height, canvas_w, canvas_h)
    lowest = safe_for(canvas_h, canvas_w, canvas_h, safe)[3]
    needed = max(0, math.ceil((height - (lowest - offset_y) / scale) * SCRIPT_HEIGHT / height))
    text_bottom = offset_y + (height - max(margin_v, needed) * height / SCRIPT_HEIGHT) * scale
    left, _, right, _ = safe_for(text_bottom, canvas_w, canvas_h, safe)
    half = min(canvas_w / 2 - left, right - canvas_w / 2)
    line_px = font_size * height / SCRIPT_HEIGHT
    char_px = line_px * (widths or REFERENCE_WIDTHS).wide("字") * scale
    outline_px = 2 * OUTLINE * height / SCRIPT_HEIGHT * scale
    return {"fullwidth_per_line": max(0, int((2 * half - outline_px) // char_px)), "min_margin_v": needed}


def read_cues(srt: Path) -> list[tuple[int, list[str]]]:
    import clip_cut

    return [(index, lines) for index, _, _, lines in clip_cut.parse_srt(srt)]


def parse_pair(text: str, separator: str, count: int) -> tuple[float, ...]:
    """把 "1080x1920" 或 "左,上,右,下" 拆成數字；個數不對、不是數字、不是有限值都丟 ValueError。"""
    parts = text.lower().split(separator)
    if len(parts) != count:
        raise ValueError(f"格式不對：{text}")
    try:
        numbers = tuple(float(part) for part in parts)
    except ValueError:
        raise ValueError(f"格式不對：{text}") from None
    if not all(math.isfinite(number) for number in numbers):
        raise ValueError(f"格式不對：{text}")
    return numbers


def option_problems(args) -> list[str]:
    """參數本身說不通的地方（尺寸、字級不是正數之類）；有任何一條就不檢查、回傳代碼 2。"""
    problems = []
    if args.font_size < 1:
        problems.append("--font-size 要是 1 以上的整數")
    if args.margin_v < 0:
        problems.append("--margin-v 不能是負數")
    if getattr(args, "max_lines", 1) < 1:
        problems.append("--max-lines 要是 1 以上的整數")
    canvas = None
    if getattr(args, "canvas", None) is not None:
        try:
            canvas = parse_pair(args.canvas, "x", 2)
            if min(canvas) < 1 or any(side != int(side) for side in canvas):
                raise ValueError
        except ValueError:
            canvas = None
            problems.append(f"--canvas 要寫成 寬x高、兩個都是正整數（例：1080x1920），收到 {args.canvas}")
    if getattr(args, "safe", None):
        try:
            left, top, right, bottom = parse_pair(args.safe, ",", 4)
            if not (0 <= left < right and 0 <= top < bottom):
                raise ValueError
            if canvas and (right > canvas[0] or bottom > canvas[1]):
                raise ValueError
        except ValueError:
            problems.append(f"--safe 要寫成 左,上,右,下（畫布像素，左小於右、上小於下、不超出畫布），收到 {args.safe}")
    return problems


def print_findings(label: str, items: list[dict], stream=sys.stdout, limit: int = 15) -> None:
    print(f"{label} {len(items)} 段：", file=stream)
    for item in items[:limit]:
        print(f"  - 第 {item['cue']} 段（{item['why']}）：{item['text']}", file=stream)
    if len(items) > limit:
        print(f"  …其餘 {len(items) - limit} 段省略", file=stream)


def main() -> int:
    parser = argparse.ArgumentParser(description="字幕位置檢查：燒錄前的超出畫面、轉直式前的安全區")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("burn-check", "vertical-check"):
        sub = commands.add_parser(name)
        sub.add_argument("video", type=Path, help="要燒字幕的那支影片（只讀尺寸）")
        sub.add_argument("srt", type=Path)
        sub.add_argument("--route", choices=("libass", "opencv"), default="libass")
        sub.add_argument("--font-size", type=int, default=20, help="和 burn_subtitles_ffmpeg.py 用同一個值")
        sub.add_argument("--margin-v", type=int, default=42, help="和 burn_subtitles_ffmpeg.py 用同一個值")
        sub.add_argument("--font-name", help="和 burn_subtitles_ffmpeg.py 用同一個值；不給就找它預設會用的"
                                             "繁中字型。libass 路線會先在本機實際量這個字型的字寬")
        if name == "burn-check":
            sub.add_argument("--max-lines", type=int, default=2)
        else:
            sub.add_argument("--canvas", default="1080x1920", help="直式畫布，預設 1080x1920")
            sub.add_argument("--safe", help="安全區 左,上,右,下（畫布像素），整塊用同一個範圍；"
                                              "不給就用三大平台共同的範圍（右緣在下半段較窄）")
    args = parser.parse_args()
    for problem in option_problems(args):
        print(f"[ERR] {problem}", file=sys.stderr)
        return EXIT_USAGE
    for path in (args.video, args.srt):
        if not path.is_file():
            print(f"[ERR] 找不到 {path}", file=sys.stderr)
            return EXIT_USAGE
    import probe_media

    try:
        facts = probe_media.measure(args.video)
        cues = read_cues(args.srt)
        canvas = parse_pair(args.canvas, "x", 2) if args.command == "vertical-check" else None
        safe = parse_pair(args.safe, ",", 4) if getattr(args, "safe", None) else None
    except Exception as exc:  # ffprobe 失敗、SRT 讀不到、參數格式錯都在這裡回報
        print(f"[ERR] {exc}", file=sys.stderr)
        return EXIT_USAGE
    width, height = facts["shown_width"], facts["shown_height"]
    if not cues:
        print("[ERR] SRT 裡沒有字幕段落", file=sys.stderr)
        return EXIT_USAGE

    widths = None
    if args.route == "libass":
        import font_widths

        widths, note = font_widths.for_font(args.font_name)
        print(note, file=sys.stderr if note.startswith("[WARN]") else sys.stdout)

    if args.command == "burn-check":
        outside, crowded = burn_findings(cues, width, height, args.route, args.font_size,
                                         args.margin_v, args.max_lines, widths=widths)
        if crowded:
            print_findings(f"[WARN] 行數超過 {args.max_lines} 行的有", crowded)
        if outside:
            print_findings("[STOP] 會超出畫面、觀眾看不到完整字幕的有", outside, sys.stderr)
            print("先把這幾段拆短（resegment.py 或 semantic_subtitles.py）再燒。", file=sys.stderr)
            return EXIT_OVERFLOW
        print(f"[OK] {len(cues)} 段字幕都在 {width}x{height} 的畫面內")
        return 0

    canvas_w, canvas_h = int(canvas[0]), int(canvas[1])
    unsafe = vertical_findings(cues, width, height, canvas_w, canvas_h, safe, args.route,
                               args.font_size, args.margin_v, widths)
    if not unsafe:
        print(f"[OK] {len(cues)} 段字幕縮進 {canvas_w}x{canvas_h} 後都在安全區內")
        return 0
    print_findings("[STOP] 轉直式後會被平台介面蓋到的有", unsafe, sys.stderr)
    if args.route == "libass":
        advice = vertical_advice(width, height, canvas_w, canvas_h, safe, args.font_size, widths, args.margin_v)
        print(f"調整方向：每行不超過約 {advice['fullwidth_per_line']} 個全形字；"
              f"下緣超出時燒字幕加 --margin-v {advice['min_margin_v']} 以上。改完重跑這個檢查。",
              file=sys.stderr)
    return EXIT_UNSAFE


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_SUBTITLE_LAYOUT_PY_41415FCD23

# video-processing-automation/scripts/transcribe_groq.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_groq.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_groq.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_TRANSCRIBE_GROQ_PY_88CE6C2517'
#!/usr/bin/env python3
"""透過 Groq API 做 STT，產出 word-level 時間碼 JSON。

用法：
  python3 transcribe_groq.py <audio_file> [--out raw.json]
    [--model whisper-large-v3-turbo] [--language zh|en|auto]
    [--prompt-file 專有名詞.txt]
  python3 transcribe_groq.py --check-key     # 只檢查 key 讀不讀得到、格式對不對；不連網、不印出 key

輸出：verbose_json 格式，含 segments 與 words 時間碼。

結束代碼（給 transcribe_preferred.py 判斷改走本機的原因）：
  0 成功；1 其他錯誤；3 壓縮後仍超過上傳上限，或 HTTP 413 而錯誤內容不是額度錯誤（讀不到內容時也算這個）；
  4 連不到 Groq（離線或沙盒擋網路）；
  5 找不到 API key，或 key 無效（401／403）；6 大檔壓縮失敗（沒有 ffmpeg、暫存資料夾寫不進去，或檔案壞掉／沒有音軌）；
  7 HTTP 429，或 HTTP 413 但錯誤內容是額度錯誤（請求太頻繁或額度用完；免費方案超過每小時音訊秒數 ASPH 時
    Groq 回的是 413，stderr 會另印一行 Limit／Requested）；8 HTTP 5xx（Groq 伺服器端錯誤，通常稍後再試即可）；
  9 HTTP 400（請求被拒：--model 名稱、--language 語言碼、提示詞太長，或音檔解不開）。

key 只讀環境變數 GROQ_API_KEY 或 ~/.codex/secrets/groq_api_key。檔案可以只有 key 一行，也可以是
.env 寫法（GROQ_API_KEY=…、export GROQ_API_KEY=…、加引號、行尾 # 註解、有 BOM 都行，多行時只取
GROQ_API_KEY 那行；分隔只認等號，冒號寫法不收）；取出來的值除了英數、底線、連字號、點以外還有別的
字元（空白、換行、引號、冒號…）就停下、不送出。任何錯誤訊息都會把 key 遮成前 4 碼。
"""
from __future__ import annotations
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import urllib.request
import urllib.error

GROQ_URL = "https://api.groq.com/openai/v1/audio/transcriptions"
SIZE_LIMIT_MB = 24.0  # Groq 上限 25MB，留 1MB 緩衝
EXIT_TOO_LARGE = 3    # 壓縮後仍超過上傳上限，或 HTTP 413 而錯誤內容不是額度錯誤
EXIT_NETWORK = 4
EXIT_NO_KEY = 5
EXIT_COMPRESS = 6   # 壓縮失敗：沒有 ffmpeg、暫存資料夾寫不進去，或來源壞掉／沒有音軌
EXIT_RATE_LIMIT = 7   # HTTP 429，或 413 帶額度錯誤：請求太頻繁或免費額度用完
EXIT_SERVER = 8       # HTTP 5xx：Groq 伺服器端錯誤
EXIT_BAD_REQUEST = 9  # HTTP 400：模型名稱或語言碼不對


def groq_error_fields(body: str | None) -> dict:
    """Groq 的錯誤內容是 {"error": {"message", "type", "code"}}；不是這個形狀或讀不到就回空 dict。"""
    if not body:
        return {}
    try:
        data = json.loads(body)
    except ValueError:
        return {}
    error = data.get("error") if isinstance(data, dict) else None
    return error if isinstance(error, dict) else {}


def is_rate_limit_error(body: str | None) -> bool:
    """錯誤內容是不是額度錯誤：error.code 是 rate_limit_exceeded，或內容裡有 rate limit 字樣。

    Groq 免費方案超過每小時音訊秒數（ASPH）時回 413 而不是 429，只看狀態碼會誤判成檔案太大。"""
    if not body:
        return False
    if str(groq_error_fields(body).get("code", "")).lower() == "rate_limit_exceeded":
        return True
    return "rate limit" in body.lower()


QUOTA_NUMBER = re.compile(r"\b(Limit|Used|Requested)\s*:?\s*(\d+(?:[.,]\d+)*)", re.IGNORECASE)
RETRY_AFTER = re.compile(r"try again in\s+((?:\d+(?:\.\d+)?(?:ms|h|m|s))+)", re.IGNORECASE)


def rate_limit_summary(body: str | None) -> str:
    """額度錯誤的一行摘要：哪一種額度、Limit／Used／Requested、多久後可再試。只取這幾項，不帶整段訊息。"""
    error = groq_error_fields(body)
    message = str(error.get("message", "")) if error else (body or "")
    kind = str(error.get("type", "")).lower()
    if kind == "seconds" or "ASPH" in message:
        label = "每小時音訊秒數（ASPH）"
    elif kind:
        label = f"類型 {kind}"
    else:
        label = "類型不明"
    numbers = {name.lower(): value for name, value in QUOTA_NUMBER.findall(message)}
    counts = ", ".join(f"{name.capitalize()} {numbers[name]}" for name in ("limit", "used", "requested")
                       if name in numbers) or "訊息裡沒有 Limit／Requested 數字"
    retry = RETRY_AFTER.search(message)
    wait = f"；約 {retry.group(1)} 後可再試" if retry else ""
    return f"Groq 額度用完：{label}，{counts}{wait}"


def http_error_exit(code: int, body: str | None = None) -> int:
    """把 Groq 的 HTTP 錯誤碼換成結束代碼，讓路由器回報得出是額度還是伺服器問題。

    413 要看錯誤內容：額度錯誤（rate_limit_exceeded）算 EXIT_RATE_LIMIT，其餘（含讀不到內容）才算檔案太大。"""
    if code == 400:
        return EXIT_BAD_REQUEST
    if code == 413:
        return EXIT_RATE_LIMIT if is_rate_limit_error(body) else EXIT_TOO_LARGE
    if code in (401, 403):
        return EXIT_NO_KEY
    if code == 429:
        return EXIT_RATE_LIMIT
    if 500 <= code <= 599:
        return EXIT_SERVER
    return 1


def compress_audio(src: Path) -> Path:
    """用 ffmpeg 壓成 16kHz mono 32kbps，存到暫存檔回傳 Path。"""
    if not shutil.which("ffmpeg"):
        print("[ERR] 檔案太大需要 ffmpeg 壓縮，但找不到 ffmpeg", file=sys.stderr)
        sys.exit(EXIT_COMPRESS)
    tmp = Path(tempfile.gettempdir()) / f"audio-to-srt-{os.getpid()}.mp3"
    cmd = [
        "ffmpeg", "-i", str(src),
        "-ac", "1", "-ar", "16000", "-b:a", "32k",
        "-y", str(tmp),
    ]
    print(f"[INFO] 壓縮中（16kHz mono 32kbps）...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"[ERR] ffmpeg 壓縮失敗（來源要有音軌、暫存資料夾 {tmp.parent} 要可寫）：\n{result.stderr[-500:]}", file=sys.stderr)
        sys.exit(EXIT_COMPRESS)
    new_mb = tmp.stat().st_size / 1024 / 1024
    print(f"[INFO] 壓縮完成：{new_mb:.1f} MB")
    return tmp


KEY_LINE = re.compile(r"^\s*(?:export\s+)?GROQ_API_KEY\s*=\s*(.*)$")
OTHER_ASSIGNMENT = re.compile(r"^\s*(?:export\s+)?[A-Za-z_][A-Za-z0-9_]*\s*=")
SECRET_PATTERN = re.compile(r"gsk_[A-Za-z0-9_-]+")


class KeyFormatError(ValueError):
    """key 讀得到但格式不能用；訊息裡絕不放 key 本身。"""


# 真的 Groq key 是 gsk_ 加 52 個英文字母或數字。gsk_ 後面至少要 16 個英數（共 20 個字元以上）：
# 只貼到前綴、被截斷、或 gsk_ 後面是 . 和 - 的都擋下；門檻刻意遠低於 52，Groq 日後把 key 改短也不會
# 擋到真的 key。
GROQ_KEY_SHAPE = re.compile(r"gsk_[A-Za-z0-9]{16,}")
# 明顯的範例字樣（去掉 _ - . 後不分大小寫比對）。只收 6 個字母以上的詞：真的 key 是 52 個隨機英數，
# 碰巧含某個 6 字母詞的機率約千萬分之一；your、here 這種 4 個字母的詞單獨比會誤擋約萬分之一的真 key。
PLACEHOLDER_WORDS = ("yourapi", "yourkey", "yourgroq", "apikey", "keyhere", "placeholder", "example", "changeme",
                     "xxxxxx")
KEY_CHARACTERS = re.compile(r"[A-Za-z0-9_.-]+")   # Groq key 只會有這些字元（gsk_ 加英數）


def _unquote(value: str) -> str:
    """先處理引號（引號後面只能接空白與 # 註解），沒有引號就去掉空白後面的 # 註解。"""
    value = value.strip()
    if value[:1] in ("\"", "'"):
        close = value.find(value[0], 1)
        if close == -1:
            raise KeyFormatError("的引號沒有收尾")
        rest = value[close + 1:].strip()
        if rest and not rest.startswith("#"):
            raise KeyFormatError("的引號後面還有註解以外的內容")
        return value[1:close].strip()
    return re.sub(r"\s+#.*$", "", value).strip()


def extract_key(raw: str) -> str:
    """從環境變數或 secrets 檔的內容取出唯一一個 key 值；取不到或格式不對就丟 KeyFormatError。

    接受：只有 key 一行、GROQ_API_KEY=…、export GROQ_API_KEY=…、等號兩邊有空白、加引號、行尾 # 註解、
    有 BOM；多行（整段 .env）時只取 GROQ_API_KEY 那一行。分隔只認等號：GROQ_API_KEY:… 這種冒號寫法
    不拆開，整串會在字元檢查被擋下。取出的值有空白、換行、控制字元或非 ASCII 字元就不收（放進
    Authorization 標頭會讓 http.client 丟出含 key 原文的錯誤），也只收英數、底線、連字號、點：
    引號、冒號殘留代表寫法沒被認出來，不當成 key。
    """
    text = raw.replace("\ufeff", "")
    lines = [line for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")]
    assigned = [KEY_LINE.match(line).group(1) for line in lines if KEY_LINE.match(line)]
    if assigned:
        values = {_unquote(value) for value in assigned}
        if len(values) > 1:
            raise KeyFormatError("有好幾行 GROQ_API_KEY 而且值不一樣，不知道要用哪一個")
        value = values.pop()
    elif len(lines) == 1 and not OTHER_ASSIGNMENT.match(lines[0]):
        value = _unquote(lines[0])
    elif not lines:
        value = ""
    else:
        raise KeyFormatError("內容有好幾行（或是別的變數），裡面沒有 GROQ_API_KEY=… 這一行")
    if not value:
        raise KeyFormatError("是空的")
    if any(not (33 <= ord(character) <= 126) for character in value):
        raise KeyFormatError("含空白、換行、控制字元或非 ASCII 字元，不能放進請求標頭")
    if not KEY_CHARACTERS.fullmatch(value):
        raise KeyFormatError("含 key 不會有的字元（例如引號或冒號）；寫法只認 GROQ_API_KEY=… 或只放 key 本身")
    if not value.startswith("gsk_"):
        # A key of another service (sk-ant-…, sk-proj-…) must never go to api.groq.com as a Bearer token.
        raise KeyFormatError("不是 Groq 的 key（Groq 的 key 以 gsk_ 開頭）；別家服務的 key 不會送出")
    squeezed = re.sub(r"[-_.]", "", value).lower()
    if any(word in squeezed for word in PLACEHOLDER_WORDS):
        raise KeyFormatError("看起來是範例字樣（含 your、api key、example 這類字），不是真的 key")
    if not GROQ_KEY_SHAPE.fullmatch(value):
        raise KeyFormatError(f"不像 Groq 的 key（{len(value)} 個字元）：gsk_ 後面要接至少 16 個英文字母或數字，"
                             "真的 key 有 52 個；多半只貼到開頭或被截斷")
    return value


MASK_PREFIX = 4        # 長的 key 只留前 4 碼（真的 Groq key 就是 gsk_）
MASK_SHORT_LIMIT = 8   # 8 個字元以下的值整串遮掉，不留任何一碼


def mask_key(text: str, key: str | None = None) -> str:
    """把訊息裡的 key 遮成前 4 碼加「…」；8 個字元以下的值只印星號與長度，一碼都不露。
    也遮掉任何長得像 Groq key（gsk_ 開頭）的字串。"""
    if key:
        if len(key) <= MASK_SHORT_LIMIT:
            text = text.replace(key, f"***（{len(key)} 字元）")
        else:
            text = text.replace(key, key[:MASK_PREFIX] + "…")
    return SECRET_PATTERN.sub("gsk_…", text)


def load_api_key() -> str:
    """依序讀環境變數 GROQ_API_KEY、~/.codex/secrets/groq_api_key；讀不到或格式不對就以結束代碼 5 停下。"""
    sources = []
    env_value = os.environ.get("GROQ_API_KEY", "")
    if env_value.strip():
        sources.append(("環境變數 GROQ_API_KEY", env_value))
    else:
        key_file = Path.home() / ".codex" / "secrets" / "groq_api_key"
        if key_file.exists():
            try:
                sources.append((str(key_file), key_file.read_text(encoding="utf-8")))
            except (OSError, UnicodeDecodeError) as exc:
                print(f"[ERR] 讀不到 {key_file}：{type(exc).__name__}", file=sys.stderr)
                sys.exit(EXIT_NO_KEY)
    for label, raw in sources:
        try:
            return extract_key(raw)
        except KeyFormatError as exc:
            print(f"[ERR] Groq API Key（{label}）{exc}；沒有送出任何請求。secrets 檔只放 key 本身一行最穩。",
                  file=sys.stderr)
            sys.exit(EXIT_NO_KEY)
    print(
        "[ERR] 找不到 Groq API Key（環境變數 GROQ_API_KEY 或 "
        "~/.codex/secrets/groq_api_key）",
        file=sys.stderr,
    )
    sys.exit(EXIT_NO_KEY)


def build_multipart(
    audio_path: Path,
    model: str,
    prompt: str,
    language: str,
) -> tuple[bytes, str]:
    """手刻 multipart/form-data，避免依賴 requests。"""
    boundary = "----GroqBoundary7MA4YWxkTrZu0gW"
    crlf = b"\r\n"
    parts: list[bytes] = []

    def add_field(name: str, value: str) -> None:
        parts.append(f"--{boundary}".encode())
        parts.append(
            f'Content-Disposition: form-data; name="{name}"'.encode()
        )
        parts.append(b"")
        parts.append(value.encode("utf-8"))

    add_field("model", model)
    add_field("response_format", "verbose_json")
    add_field("timestamp_granularities[]", "word")
    add_field("timestamp_granularities[]", "segment")
    if language != "auto":
        add_field("language", language)
    if prompt:
        add_field("prompt", prompt)

    # Groq 認副檔名必須小寫；也避免中文檔名引發編碼問題
    safe_name = "audio" + audio_path.suffix.lower()
    parts.append(f"--{boundary}".encode())
    parts.append(
        (
            f'Content-Disposition: form-data; name="file"; '
            f'filename="{safe_name}"'
        ).encode("utf-8")
    )
    parts.append(b"Content-Type: audio/mpeg")
    parts.append(b"")
    parts.append(audio_path.read_bytes())

    parts.append(f"--{boundary}--".encode())
    parts.append(b"")

    body = crlf.join(parts)
    content_type = f"multipart/form-data; boundary={boundary}"
    return body, content_type


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("audio", type=Path, nargs="?")
    ap.add_argument("--check-key", action="store_true",
                    help="只檢查 key 讀不讀得到、格式對不對（不連網、不印出 key），結束代碼 0 或 5")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--model", default="whisper-large-v3-turbo")
    ap.add_argument(
        "--language",
        default="zh",
        help="ISO-639-1 語言碼；auto 表示交由模型自動判斷（預設：zh）",
    )
    ap.add_argument(
        "--prompt",
        default=(
            "以下為繁體中文口語內容。專有名詞：Codex、ChatGPT、OpenAI、"
            "NotebookLM、Gemini、Groq、Whisper、GitHub、Obsidian、"
            "Firebase、Netlify、Python、JavaScript。"
        ),
    )
    ap.add_argument(
        "--prompt-file",
        type=Path,
        help="專有名詞提示檔（UTF-8 純文字）；有給就取代 --prompt 的內建提示",
    )
    args = ap.parse_args()

    if args.check_key:
        key = load_api_key()
        print(f"Groq key: ok（{mask_key(key, key)}，只檢查格式，沒有連線驗證）")
        return 0
    if args.audio is None:
        ap.error("要給音訊檔，或只加 --check-key 檢查 key")
    if not args.audio.exists():
        sys.exit(f"[ERR] 找不到音訊檔：{args.audio}")
    if args.prompt_file is not None:
        if not args.prompt_file.is_file():
            sys.exit(f"[ERR] 找不到提示檔：{args.prompt_file}")
        args.prompt = args.prompt_file.read_text(encoding="utf-8-sig").strip()
        print(f"[INFO] 使用提示檔 {args.prompt_file}（{len(args.prompt)} 字）")

    out = args.out or args.audio.with_suffix(".groq.json")
    api_key = load_api_key()

    size_mb = args.audio.stat().st_size / 1024 / 1024
    print(f"[INFO] 檔案大小 {size_mb:.1f} MB，模型 {args.model}")

    # 自動壓縮：超過 24 MB 改用低 bitrate 版本（避免 Groq 502/413）
    upload_path = args.audio
    tmp_compressed: Path | None = None
    if size_mb > SIZE_LIMIT_MB:
        tmp_compressed = compress_audio(args.audio)
        upload_path = tmp_compressed
        new_mb = tmp_compressed.stat().st_size / 1024 / 1024
        if new_mb > SIZE_LIMIT_MB:
            tmp_compressed.unlink(missing_ok=True)
            print(
                f"[ERR] 壓縮後仍 {new_mb:.1f} MB，超過 {SIZE_LIMIT_MB} MB 上限；"
                "改用本機 faster-whisper（較慢），或手動切段再分批上傳。",
                file=sys.stderr,
            )
            return EXIT_TOO_LARGE

    body, content_type = build_multipart(
        upload_path,
        args.model,
        args.prompt,
        args.language,
    )
    req = urllib.request.Request(
        GROQ_URL,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": content_type,
            "User-Agent": "audio-to-srt/1.0 (+python-urllib)",
            "Accept": "application/json",
        },
        method="POST",
    )

    print("[INFO] 上傳中...")
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            err_body: str | None = e.read().decode("utf-8", errors="replace")
        except Exception:   # 讀錯誤內容時連線斷了：照狀態碼判斷就好（429 仍是額度問題，413 當檔案太大）
            err_body = None
        shown = err_body if err_body is not None else "（讀不到錯誤內容）"
        print(mask_key(f"[ERR] Groq API 錯誤 {e.code}：{shown}", api_key), file=sys.stderr)
        exit_code = http_error_exit(e.code, err_body)
        if exit_code == EXIT_RATE_LIMIT and err_body:
            print(mask_key(f"[ERR] {rate_limit_summary(err_body)}", api_key), file=sys.stderr)
        return exit_code
    except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
        print(
            mask_key(f"[ERR] 連不到 Groq：{e}（離線，或 Agent 沙盒擋住網路）", api_key),
            file=sys.stderr,
        )
        return EXIT_NETWORK
    except Exception as e:   # 例外訊息可能帶著請求標頭原文，一律遮掉 key 再印，不讓 traceback 外洩
        print(mask_key(f"[ERR] 呼叫 Groq 時出錯：{type(e).__name__}: {e}", api_key), file=sys.stderr)
        return 1
    finally:
        if tmp_compressed is not None and tmp_compressed.exists():
            try:
                tmp_compressed.unlink()
            except OSError:
                pass

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    n_words = len(data.get("words", []))
    n_segs = len(data.get("segments", []))
    dur = data.get("duration", 0)
    print(f"[OK] 輸出 {out}（{n_words} 詞 / {n_segs} 段 / {dur:.1f}s）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_TRANSCRIBE_GROQ_PY_88CE6C2517
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_groq.py"

# video-processing-automation/scripts/transcribe_local.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_local.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_local.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_TRANSCRIBE_LOCAL_PY_89ECA62982'
#!/usr/bin/env python3
"""Transcribe audio/video to SRT with the shared faster-whisper runtime."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from resegment import chunk_to_entry, resegment, write_srt


def collect_transcript(segments, info) -> dict:
    transcript_segments = []
    transcript_words = []
    for segment in segments:
        transcript_segments.append({"start": segment.start, "end": segment.end, "text": segment.text})
        for word in segment.words or []:
            transcript_words.append({"start": word.start, "end": word.end, "word": word.word})
    if transcript_segments and not transcript_words:
        raise ValueError("本機轉錄沒有 word timestamps，無法套用正式共用斷句")
    return {"segments": transcript_segments, "words": transcript_words,
            "language": info.language, "language_probability": info.language_probability,
            "engine": "faster-whisper"}


def context_options(fresh_context: bool) -> dict:
    """沒開 --fresh-context 就不傳參數，維持 faster-whisper 的預設（會參考前一段文字）。"""
    return {"condition_on_previous_text": False} if fresh_context else {}


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Use the shared faster-whisper runtime to create an SRT file."
    )
    parser.add_argument("input", type=Path, help="Input audio or video file")
    parser.add_argument("--out", type=Path, required=True, help="Output SRT path")
    parser.add_argument("--raw-json", type=Path, help="保存含 word timestamps 的共用 JSON")
    parser.add_argument("--json-only", action="store_true", help="只產生 JSON，讓共用路由完成繁中轉換與斷句")
    parser.add_argument("--model", default="large-v3-turbo")
    parser.add_argument("--language", default="zh")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--compute-type", default="int8")
    parser.add_argument("--beam-size", type=int, default=5)
    parser.add_argument(
        "--no-vad",
        action="store_true",
        help="Disable voice activity detection.",
    )
    parser.add_argument(
        "--prompt-file",
        type=Path,
        help="專有名詞提示檔（UTF-8 純文字），作為 faster-whisper 的 initial_prompt",
    )
    parser.add_argument(
        "--fresh-context",
        action="store_true",
        help="每個音訊視窗都不參考前一段辨識出的文字（condition_on_previous_text=False）。"
             "重複句一路往後複製時才開；開了之後 --prompt-file 的名詞只對開頭那個視窗有效",
    )
    args = parser.parse_args()

    if not args.input.is_file():
        print(f"Input file does not exist: {args.input}", file=sys.stderr)
        return 2
    extra_options = {}
    if args.prompt_file is not None:
        if not args.prompt_file.is_file():
            print(f"Prompt file does not exist: {args.prompt_file}", file=sys.stderr)
            return 2
        extra_options["initial_prompt"] = args.prompt_file.read_text(encoding="utf-8-sig").strip()

    extra_options.update(context_options(args.fresh_context))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise SystemExit("請使用已安裝 faster-whisper 的 audio-to-md-python 執行") from exc
    model = WhisperModel(
        args.model,
        device=args.device,
        compute_type=args.compute_type,
    )
    segments, info = model.transcribe(
        str(args.input),
        language=None if args.language == "auto" else args.language,
        beam_size=args.beam_size,
        vad_filter=not args.no_vad,
        word_timestamps=True,
        **extra_options,
    )
    data = collect_transcript(segments, info)
    raw_json = args.raw_json or args.out.with_suffix(".local.json")
    raw_json.parent.mkdir(parents=True, exist_ok=True)
    raw_json.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not args.json_only:
        entries = [chunk_to_entry(chunk) for chunk in resegment(data["words"], data["segments"])]
        write_srt(entries, args.out)
    print(f"engine=faster-whisper words={len(data['words'])} import_path={raw_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_TRANSCRIBE_LOCAL_PY_89ECA62982
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_local.py"

# video-processing-automation/scripts/transcribe_macwhisper.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_macwhisper.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_macwhisper.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_TRANSCRIBE_MACWHISPER_PY_E211B88715'
#!/usr/bin/env python3
"""Create SRT with the MacWhisper command-line interface.

Where the CLI is looked for, in order: ~/.codex/python-tools/bin/macwhisper-cli,
the app's own /Applications/MacWhisper.app/Contents/MacOS/mw, then macwhisper-cli
or mw on PATH (those wrappers start the real app too).

Two environment variables take over that search:
- MACWHISPER_DISABLE=1: MacWhisper is always unavailable (exit 2, nothing runs).
- MACWHISPER_APP_BINARY=<path>: use only this file; nothing else is looked for,
  so a path that does not exist means "unavailable".
Tests set one of them, so a test run can never start the real MacWhisper app.
A CLI killed by a signal is reported the shell way: exit 128 + the signal number.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


DEFAULT_BINARY = Path("/Applications/MacWhisper.app/Contents/MacOS/mw")
APP_BINARY_ENV = "MACWHISPER_APP_BINARY"
DISABLE_ENV = "MACWHISPER_DISABLE"
DEFAULT_MODEL = "whisperkit:openai_whisper-large-v3-v20240930"
TIMECODE_LINE = re.compile(
    r"(?m)^(\d{2}:\d{2}:\d{2},\d{3}\s+-->\s+"
    r"\d{2}:\d{2}:\d{2},\d{3})\r?\n\r?\n(?=\S)"
)
TIMECODE_VALUES = re.compile(
    r"(?m)^(\d{2}:\d{2}:\d{2},\d{3})\s+-->\s+"
    r"(\d{2}:\d{2}:\d{2},\d{3})$"
)


def timestamp_seconds(value: str) -> float:
    hours, minutes, remainder = value.split(":")
    seconds, milliseconds = remainder.split(",")
    return (
        int(hours) * 3600
        + int(minutes) * 60
        + int(seconds)
        + int(milliseconds) / 1000
    )


def app_binary() -> Path:
    """The app's own mw; MACWHISPER_APP_BINARY (read on every call) wins over DEFAULT_BINARY."""
    return Path(os.environ.get(APP_BINARY_ENV) or DEFAULT_BINARY)


def disabled() -> bool:
    return os.environ.get(DISABLE_ENV, "").strip().lower() in {"1", "true", "yes"}


def find_binary() -> str | None:
    if disabled():
        return None
    override = os.environ.get(APP_BINARY_ENV)
    if override:
        # Only this file: the shared macwhisper-cli and mw on PATH both start the real app
        return override if Path(override).is_file() else None
    shared = Path.home() / ".codex" / "python-tools" / "bin" / "macwhisper-cli"
    candidates = (shared, app_binary())
    for candidate in candidates:
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    found = shutil.which("macwhisper-cli") or shutil.which("mw")
    if found:
        return found
    # Present but not executable: return it so main() says so instead of "unavailable".
    return next((str(c) for c in candidates if c.is_file()), None)


# Help text spells the switch "--speakers/--no-speakers" (the current mw) or "--[no-]speakers" (other CLI styles)
NO_SPEAKERS_FLAG = re.compile(r"(?<![\w-])--(?:no-|\[no-\])speakers(?![\w-])")


def no_speakers_support(binary: str) -> str:
    """Whether this MacWhisper CLI accepts --no-speakers: "yes", "no" or "unknown".

    Without the flag the CLI follows the app's own setting: with speaker
    detection turned on in MacWhisper, every subtitle line gets a speaker
    name. Older builds without the flag reject unknown options, so ask
    `transcribe --help` first and only add it when it is listed. A help call
    that times out or fails says nothing either way ("unknown").
    """
    try:
        shown = subprocess.run(
            [binary, "transcribe", "--help"],
            check=False,
            capture_output=True,
            text=True,
            errors="replace",
            stdin=subprocess.DEVNULL,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"
    text = (shown.stdout or "") + (shown.stderr or "")
    if NO_SPEAKERS_FLAG.search(text):
        return "yes"
    return "no" if shown.returncode == 0 else "unknown"


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Create SRT through an installed MacWhisper CLI. Availability can "
            "depend on the installed MacWhisper build and license."
        )
    )
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--language", default="zh")
    parser.add_argument("--max-chars-per-line", type=int, default=28)
    parser.add_argument(
        "--traditional",
        action="store_true",
        help="Convert recognized Chinese text to Traditional Chinese with OpenCC.",
    )
    args = parser.parse_args()

    binary = find_binary()
    if not binary:
        if disabled():
            print(f"MacWhisper is turned off ({DISABLE_ENV}=1).", file=sys.stderr)
        else:
            print(
                "MacWhisper CLI is unavailable. Install MacWhisper and verify "
                "`mw --help` or `macwhisper-cli --help`.",
                file=sys.stderr,
            )
        return 2
    if not args.input.is_file():
        print(f"Input file does not exist: {args.input}", file=sys.stderr)
        return 2
    if not os.access(binary, os.X_OK):
        print(f"MacWhisper CLI is not executable: {binary}", file=sys.stderr)
        return 2

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="macwhisper-") as temp_dir:
        generated = Path(temp_dir) / "transcript.srt"
        command = [
            binary,
            "transcribe",
            "--model",
            args.model,
            "--language",
            args.language,
            "--format",
            "srt",
            "--style",
            "subtitles",
            "--max-chars-per-line",
            str(args.max_chars_per_line),
            "--output",
            str(generated),
            "--overwrite",
        ]
        support = no_speakers_support(binary)
        if support == "yes":
            command.append("--no-speakers")
        elif support == "no":
            print(
                "Warning: this MacWhisper CLI has no --no-speakers option; if "
                "speaker detection is on in the app, subtitle lines may carry "
                "speaker names. Check the SRT before delivery.",
                file=sys.stderr,
            )
        else:
            print(
                "Warning: could not read `transcribe --help` from the MacWhisper "
                "CLI, so speaker detection was left to the app setting; subtitle "
                "lines may carry speaker names. Check the SRT before delivery.",
                file=sys.stderr,
            )
        command.append(str(args.input))
        try:
            completed = subprocess.run(command, check=False, stdin=subprocess.DEVNULL)
        except OSError as exc:
            print(f"MacWhisper CLI could not be started: {exc}", file=sys.stderr)
            return 2
        if completed.returncode < 0:
            print(f"MacWhisper CLI was killed by signal {-completed.returncode}.", file=sys.stderr)
            return 128 - completed.returncode
        if completed.returncode:
            return completed.returncode
        if not generated.is_file():
            print("MacWhisper completed without producing SRT.", file=sys.stderr)
            return 1
        srt_text = generated.read_text(encoding="utf-8")

    srt_text = TIMECODE_LINE.sub(r"\1\n", srt_text)
    timecodes = TIMECODE_VALUES.findall(srt_text)
    for previous, current in zip(timecodes, timecodes[1:]):
        gap = timestamp_seconds(current[0]) - timestamp_seconds(previous[1])
        if gap > 2:
            print(
                f"Warning: MacWhisper SRT contains a {gap:.2f}s segment gap; "
                "compare it with the source before final delivery.",
                file=sys.stderr,
            )
    if args.traditional:
        try:
            from opencc import OpenCC
        except ImportError as exc:
            raise SystemExit(
                "--traditional requires opencc-python-reimplemented."
            ) from exc
        srt_text = OpenCC("s2twp").convert(srt_text)
    args.out.write_text(srt_text.rstrip() + "\n", encoding="utf-8")
    print(f"Wrote local MacWhisper SRT: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_TRANSCRIBE_MACWHISPER_PY_E211B88715
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_macwhisper.py"

# video-processing-automation/scripts/transcribe_preferred.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_preferred.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_preferred.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_TRANSCRIBE_PREFERRED_PY_BDE428C623'
#!/usr/bin/env python3
"""Create SRT with the preferred shared STT route and explicit preview overrides.

正式路線：Groq → WhisperX → faster-whisper → MacWhisper（2026-12-15 起）。
兩位以上說話者（--speakers on）不經過 Groq，直接用 WhisperX 一次完成轉錄與說話者分辨；
--speakers auto 先用 WhisperX 的說話者分辨探一次，有兩位以上主要說話者才這樣走。
--speakers auto 是預設擋下：只有「單人」照一般順序（有上傳同意時會先送 Groq）；探測根本沒跑起來（沒裝 WhisperX、
沒有 Hugging Face token；2026-12-19 使用者決定）、說話者分辨失敗、被訊號結束、當掉、沒寫 JSON、一位都沒聽到，
人數都沒定下來，一律停下、不上傳（2026-12-19 第二輪審查後）。
子程序被訊號結束時，結束代碼是 128＋訊號編號，原因寫 <引擎>-killed-by-signal-<n>（MacWhisper 經過
transcribe_macwhisper.py，CLI 被訊號結束時那支腳本也回 128＋N，原因寫 macwhisper-exit-<128＋N>）。
單一引擎（--engine、--speakers on）或最後的 MacWhisper 也失敗時印 engine_failed=<引擎> reason=<原因>。
router 自己收到 SIGTERM、SIGHUP、SIGINT 時，把訊號轉給正在跑的引擎本身（引擎留在 router 的程序群組裡，整組被停、包括 SIGKILL 時也一起結束），等它結束再以 128＋N 結束。
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import sys
import time


SCRIPT_DIR = Path(__file__).resolve().parent

for _console in (sys.stdout, sys.stderr):
    try:
        # 逐行送出（和 audio-to-md 的 router 一樣）：route=、fallback= 這幾行要早於子程序的輸出，
        # 用管線擷取、整組被停時也不會整段不見（第三輪審查第 3 條）
        _console.reconfigure(line_buffering=True, errors="replace", encoding="utf-8")
    except Exception:
        pass

# transcribe_groq.py 的結束代碼 → 改走本機時回報的原因
GROQ_EXIT_REASONS = {
    3: "groq-file-too-large-after-compression",
    5: "groq-key-missing-or-invalid",
    6: "groq-compress-failed-see-log",   # no ffmpeg, temp folder not writable, or a broken/silent source
    # 額度：請求太頻繁或免費額度用完。免費方案每小時音訊秒數（ASPH）用完時 Groq 回的是 413，
    # transcribe_groq.py 看錯誤內容後一樣回 7；原因字串沿用，下游已有紀錄用它
    7: "groq-rate-limit-or-quota-http-429",
    8: "groq-server-error-http-5xx",          # 伺服器：Groq 端暫時故障，稍後再試通常就好
    9: "groq-bad-request-http-400-check-model-language-prompt-or-audio",   # 模型名、語言碼、提示詞太長或音檔解不開
}


def exit_status(code: int) -> int:
    """被訊號結束的子程序回傳 -N；直接交給 SystemExit，shell 看到的是 256 - N（-9 變成 247）。
    改成 shell 的慣例：128＋訊號編號（和 audio-to-md 的 router 一致）。"""
    return 128 - code if code < 0 else code


def signal_reason(engine: str, code: int) -> str | None:
    return f"{engine}-killed-by-signal-{-code}" if code < 0 else None


def groq_failure_reason(code: int, env: dict[str, str] | None = None) -> str:
    """把 Groq 失敗代碼換成人看得懂的 fallback 原因；網路失敗時點明是否為沙盒擋網路。"""
    if code < 0:
        return signal_reason("groq", code)
    env = os.environ if env is None else env
    if code == 4:
        if env.get("CODEX_SANDBOX_NETWORK_DISABLED") == "1":
            return "groq-network-blocked-by-agent-sandbox"
        return "groq-network-unreachable-offline-or-sandbox-blocked"
    return GROQ_EXIT_REASONS.get(code, f"groq-exit-{code}")


# transcribe_whisperx.py 的結束代碼 → 改走下一個引擎時回報的原因
WHISPERX_EXIT_REASONS = {
    2: "whisperx-bad-input",
    3: "whisperx-runtime-missing-run-install_whisperx.sh",
    4: "whisperx-transcribe-failed",
    5: "whisperx-align-failed-no-align-model-for-language",
    6: "whisperx-hf-token-missing",
    7: "whisperx-diarize-failed-check-model-terms-or-network",
}
WHISPERX_RUNTIME_MISSING = 3
WHISPERX_NO_TOKEN = 6
# --speakers auto：這兩種代表「探測根本沒跑起來」（沒裝 WhisperX、沒有 Hugging Face token）。2026-12-19 以前會照
# 一般順序、可能上傳 Groq；使用者當天決定也要停下，只是提示不同（裝 WhisperX 或補 token）
PROBE_NOT_RUN = frozenset({WHISPERX_RUNTIME_MISSING, WHISPERX_NO_TOKEN})
PROBE_UNSETTLED = 1   # 探測回 0 卻沒寫可用的 JSON，或一位說話者都沒聽到：人數不明，停下
# 跟 install_whisperx.sh 寫的位置一致：PATH 沒載入共用 env loader 時也找得到
WHISPERX_PYTHON_FALLBACKS = (
    Path.home() / ".local" / "share" / "agent-tools" / "python-tools" / "bin" / "whisperx-python",
    Path.home() / ".codex" / "python-tools" / "bin" / "whisperx-python",
)
# --speakers auto：說話時間 ≥ max(1 秒, 總說話時間 × 3%) 才算一位主要說話者（和 audio-to-md 完全一致）
MAIN_SPEAKER_SHARE = 0.03
MAIN_SPEAKER_MIN_SECONDS = 1.0
MAIN_SPEAKER_SHARE_CAP_SECONDS = 30.0   # 3% 最多算到 30 秒：長訪談裡話少的訪問者也算一位


def whisperx_failure_reason(code: int) -> str:
    if code < 0:
        return signal_reason("whisperx", code)
    if is_post_step(code):
        return f"whisperx-ok-post-step-failed-exit-{code - POST_STEP_FAILED}"
    return WHISPERX_EXIT_REASONS.get(code, f"whisperx-exit-{code}")


def find_whisperx_python() -> str | None:
    found = shutil.which("whisperx-python")
    if found:
        return found
    return next((str(path) for path in WHISPERX_PYTHON_FALLBACKS if path.is_file() and os.access(path, os.X_OK)), None)


def main_speaker_count(turns: list[dict]) -> int:
    """主要說話者有幾位：說話時間 ≥ max(1 秒, min(總說話時間 × 3%, 30 秒)) 的說話者才算一位（只講一兩句的笑聲、
    片頭配音、分辨誤差不算）。沒有絕對秒數的斷崖：不會因為某人跨過 10 秒，另一位就突然不算；
    3% 最多算到 30 秒，一小時的訪談裡訪問者只講 100 秒也算一位（第三輪審查建議）。

    以前先用 10 秒絕對門檻，12＋8 秒、110＋9 秒的兩人對話都被當成單人送去 Groq（第二輪審查第 1 條）。
    和 audio-to-md 的 audio_to_md_whisperx.main_speaker_count 必須完全一致，兩邊的測試用同一組案例。"""
    totals: dict[str, float] = {}
    for turn in turns:
        totals[turn["speaker"]] = totals.get(turn["speaker"], 0.0) + max(0.0, float(turn["end"]) - float(turn["start"]))
    share = min(sum(totals.values()) * MAIN_SPEAKER_SHARE, MAIN_SPEAKER_SHARE_CAP_SECONDS)
    threshold = max(MAIN_SPEAKER_MIN_SECONDS, share)
    return sum(1 for seconds in totals.values() if seconds >= threshold)


def prompt_args(args: argparse.Namespace) -> list[str]:
    prompt_file = getattr(args, "prompt_file", None)
    return ["--prompt-file", str(prompt_file)] if prompt_file else []


def silence_audio_args(args: argparse.Namespace) -> list[str]:
    """給 resegment.py 做靜音留白的 --audio：預設就是送去轉錄的那支檔案（同一條時間軸）。"""
    if getattr(args, "no_silence_align", False):
        return []
    audio = getattr(args, "audio", None) or args.input
    return ["--audio", str(audio)]


def cloud_is_approved(args: argparse.Namespace) -> bool:
    if args.allow_cloud:
        return True
    if os.environ.get("STT_ALLOW_CLOUD", "").lower() in {"1", "true", "yes"}:
        return True
    approval_files = (
        Path.home() / ".codex" / "audio-to-md" / "cloud-upload-approved",
        Path.home() / ".audio-to-md" / "cloud-upload-approved",
    )
    return any(path.is_file() for path in approval_files)


def available_python(command_name: str, fallback: str) -> str:
    return shutil.which(command_name) or fallback


def run_command(command: list[str], dry_run: bool) -> int:
    if dry_run:
        print("dry-run command=" + shlex.join(command))
        return 0
    return start_child(command)[0]


# ── 停止訊號轉送（2026-12-19 第三輪審查第 2 條）────────────────────────────────
# router 被 SIGTERM／SIGHUP／SIGINT 結束時，正在跑的引擎（Groq 上傳、WhisperX……）要一起停：訊號轉給引擎
# 本身（Groq 上傳在引擎程序內，引擎一停上傳就斷）；等它結束後 router 以 128＋訊號編號結束。引擎留在 router
# 的程序群組裡（不開新群組），所以整組被 SIGKILL 時也會一起結束（第三輪驗收：開新群組會讓引擎在整組 SIGKILL
# 後脫離、把上傳做完）。限制：只對 router 送訊號時，引擎自己再開的子程序（ffmpeg 轉檔、whisperx-python）
# 要靠引擎轉送，本機處理，不涉及上傳。
# 引擎不理 SIGTERM 時，KILL_GRACE_SECONDS 秒後強制結束引擎本身（引擎再開的 ffmpeg、whisperx-python 是本機處理，靠引擎自己收尾；選檔視窗按停止時最多等 5 秒，所以要比它短）。
FORWARDED_SIGNALS = tuple(getattr(signal, name) for name in ("SIGTERM", "SIGHUP", "SIGINT") if hasattr(signal, name))
KILL_GRACE_SECONDS = 3.0
_CHILD = {"proc": None, "signalled": None}
_STOP = {"signum": None}


def _signal_child(proc, signum) -> None:
    try:
        if os.name == "nt":
            proc.terminate()
        else:
            os.kill(proc.pid, signum)
    except (ProcessLookupError, PermissionError, OSError):
        pass


def _on_stop_signal(signum, frame) -> None:
    _STOP["signum"] = signum
    proc = _CHILD["proc"]
    if proc is not None and proc.poll() is None:
        _signal_child(proc, signum)
        _CHILD["signalled"] = proc


def install_signal_forwarding() -> None:
    for signum in FORWARDED_SIGNALS:
        signal.signal(signum, _on_stop_signal)


def exit_if_stopped() -> None:
    signum = _STOP["signum"]
    if signum is not None:
        print(f"stopped_by_signal={signum} (the running engine got the same signal; nothing else runs)", flush=True)
        raise SystemExit(128 + signum)


def _wait_child(proc) -> str:
    """等引擎結束（有攔 stderr 就一起讀）；收到停止訊號後最多再等 KILL_GRACE_SECONDS 秒，之後強制結束。"""
    deadline = None
    while True:
        try:
            return proc.communicate(timeout=0.2)[1] or ""
        except subprocess.TimeoutExpired:
            signum = _STOP["signum"]
            if signum is None:
                continue
            if _CHILD["signalled"] is not proc:   # 訊號剛好在引擎開起來、還沒登記時到
                _signal_child(proc, signum)
                _CHILD["signalled"] = proc
            deadline = deadline or time.monotonic() + KILL_GRACE_SECONDS
            if time.monotonic() > deadline:
                if os.name == "nt":
                    proc.kill()
                else:
                    _signal_child(proc, signal.SIGKILL)


def start_child(command: list, capture_stderr: bool = False) -> tuple:
    """開一個引擎（留在 router 的程序群組、stdin 關閉），等它結束，回傳 (結束代碼, stderr)；被要求停止時直接結束 router。"""
    exit_if_stopped()
    proc = subprocess.Popen(command, stdin=subprocess.DEVNULL, stderr=subprocess.PIPE if capture_stderr else None,
                            text=True, encoding="utf-8", errors="replace")
    _CHILD["proc"] = proc
    try:
        stderr = _wait_child(proc)
    finally:
        _CHILD["proc"] = None
    if stderr:
        sys.stderr.write(stderr)
        sys.stderr.flush()
    exit_if_stopped()
    return proc.returncode, stderr


def convert_traditional(output: Path, dry_run: bool) -> int:
    python_tools = available_python("python-tools-python", sys.executable)
    return run_command(
        [
            python_tools,
            str(SCRIPT_DIR / "convert_srt_traditional.py"),
            str(output),
            "--out",
            str(output),
        ],
        dry_run,
    )


def convert_json_traditional(output: Path, dry_run: bool) -> int:
    python_tools = available_python("python-tools-python", sys.executable)
    return run_command(
        [
            python_tools,
            str(SCRIPT_DIR / "convert_json_traditional.py"),
            str(output),
            "--out",
            str(output),
        ],
        dry_run,
    )


def groq_route(args: argparse.Namespace) -> int:
    command = [
        sys.executable,
        str(SCRIPT_DIR / "transcribe_groq.py"),
        str(args.input),
        "--out",
        str(args.raw_json),
        "--model",
        args.groq_model,
        "--language",
        args.language,
        *prompt_args(args),
    ]
    result = run_command(command, args.dry_run)
    if result:
        return result
    post = resegment_route(args)
    if post:
        # Groq itself worked: a failure in the Traditional-Chinese or resegment step is not a reason to delete the
        # Groq JSON and transcribe again locally
        print(f"[ERR] Groq 聽寫成功，但後段（簡轉繁／斷句）失敗，結束碼 {post}；Groq 結果留在 {args.raw_json}，"
              "不改走本機，修好後對這個 JSON 重跑 resegment.py", file=sys.stderr)
        return post_step_failed(post)
    return 0


POST_STEP_FAILED = 100   # added to the post-processing exit code so main() can tell it from a Groq failure


class PostStepFailed(int):
    """「聽寫成功、只是後段（簡轉繁／斷句）失敗」的結束代碼（POST_STEP_FAILED＋後段代碼）。

    用型別標出來，不看數值範圍：引擎自己回 127（包裝檔 exec 不存在的 venv python）這類 ≥100 的代碼，
    以前被誤當成後段失敗，跳過 faster-whisper（第三輪審查第 1 條）。"""


def post_step_failed(post: int) -> PostStepFailed:
    return PostStepFailed(POST_STEP_FAILED + post_step_code(post))


def is_post_step(result: int) -> bool:
    return isinstance(result, PostStepFailed)


def post_step_code(post: int) -> int:
    """A post-step exit code that is safe to add to POST_STEP_FAILED: a step killed by a signal returns
    a negative code (-9), which would drop the sum below 100; report it the shell way (128 + signal)."""
    return post if post > 0 else 128 - post


def resegment_route(args: argparse.Namespace) -> int:
    if args.traditional:
        result = convert_json_traditional(args.raw_json, args.dry_run)
        if result:
            return result
    result = run_command(
        [
            sys.executable,
            str(SCRIPT_DIR / "resegment.py"),
            str(args.raw_json),
            "--out",
            str(args.out),
            *silence_audio_args(args),
            *(["--speaker-labels"] if getattr(args, "speakers", "off") == "on" else []),
        ],
        args.dry_run,
    )
    if result == 0 and args.traditional:
        result = convert_traditional(args.out, args.dry_run)
    return result


def faster_whisper_route(args: argparse.Namespace) -> int:
    local_python = available_python("audio-to-md-python", sys.executable)
    command = [
        local_python,
        str(SCRIPT_DIR / "transcribe_local.py"),
        str(args.input),
        "--out",
        str(args.out),
        "--raw-json",
        str(args.raw_json),
        "--json-only",
        "--model",
        args.local_model,
        "--language",
        args.language,
        *prompt_args(args),
        *(["--fresh-context"] if getattr(args, "local_fresh_context", False) else []),
    ]
    result = run_command(command, args.dry_run)
    if result:
        return result
    post = resegment_route(args)
    # 聽寫本身成功、只是後段（簡轉繁／斷句）失敗：標成 PostStepFailed，main() 才不會說成「聽寫失敗」
    return post_step_failed(post) if post else 0


def speaker_count_args(args: argparse.Namespace) -> list[str]:
    values = []
    if getattr(args, "min_speakers", None):
        values += ["--min-speakers", str(args.min_speakers)]
    if getattr(args, "max_speakers", None):
        values += ["--max-speakers", str(args.max_speakers)]
    return values


def whisperx_route(args: argparse.Namespace, turns_json: Path | None = None) -> int:
    """WhisperX 轉錄＋逐字對齊；--speakers on 時同一次做說話者分辨（turns_json 給了就沿用探測結果）。"""
    whisperx_python = find_whisperx_python()
    if whisperx_python is None:
        if not args.dry_run:
            print("[WARN] 找不到 whisperx-python：用 video-processing-automation/scripts/install_whisperx.sh 安裝",
                  file=sys.stderr)
            return WHISPERX_RUNTIME_MISSING
        whisperx_python = "whisperx-python"
    command = [
        whisperx_python,
        str(SCRIPT_DIR / "transcribe_whisperx.py"),
        str(args.input),
        "--out",
        str(args.raw_json),
        "--model",
        args.local_model,
        "--language",
        args.language,
        *prompt_args(args),
    ]
    if getattr(args, "speakers", "off") == "on":
        command += ["--diarize", "--speakers-json", str(args.speakers_json)]
        command += ["--turns-json", str(turns_json)] if turns_json else speaker_count_args(args)
    result = run_command(command, args.dry_run)
    if result:
        return result
    post = resegment_route(args)
    return post_step_failed(post) if post else 0


def probe_stopped(reason: str, code: int, not_run: bool = False) -> tuple[str, None, int]:
    print(f"speakers_probe=stopped reason={reason}")
    # 和 audio-to-md 一樣也印 engine_failed=，Agent 解析停下的原因時只要認一種格式（12-19 審查第 5 條）
    print(f"engine_failed=whisperx reason={reason}")
    if not_run:
        print(f"[ERR] --speakers auto 沒辦法數人數（沒裝 WhisperX 或沒有 Hugging Face token）：reason={reason}；"
              "沒有上傳任何東西。裝 WhisperX（install_whisperx.sh）或補 Hugging Face token；確定只有一個人講時改用 "
              "--speakers off，素材不能上傳時再加 --local-only", file=sys.stderr)
    else:
        print(f"[ERR] --speakers auto 在人數確定之前就停了：reason={reason}；沒有上傳任何東西。"
              "只要文字、不要說話者時改用 --speakers off，素材不能上傳時再加 --local-only", file=sys.stderr)
    return "stopped", None, code


def usual_route(args: argparse.Namespace) -> str:
    """--speakers off 時會走的順序（給 dry-run 的 speakers_auto_plan 用）。"""
    if args.engine == "whisperx":
        return "whisperx only"
    if args.local_only or not cloud_is_approved(args):
        return "whisperx, faster-whisper, macwhisper (no upload)"
    return "groq first (upload approved), then whisperx, faster-whisper, macwhisper"


def speakers_auto_plan(args: argparse.Namespace) -> str:
    """dry-run 時說清楚 --speakers auto 每一種探測結果會怎麼走；只有單人照一般順序，探測沒跑起來也停下（2026-12-19 使用者決定）。"""
    usual = usual_route(args)
    return ("probe first; two or more speakers -> whisperx only, never groq; "
            f"one speaker -> {usual}; "
            "probe could not run (no WhisperX, no Hugging Face token), diarization failed, no speaker heard, "
            "crash or signal -> stop, nothing uploaded")


def speaker_probe(args: argparse.Namespace) -> tuple[str, Path | None, int]:
    """--speakers auto：先只做說話者分辨（Apple 晶片約音訊長度的 7%），回傳 (判定, 時間段檔, 停下時的結束碼)。

    判定：multi（兩位以上，照 on 走）、single（一位，照一般順序）、planned（dry-run）、stopped（其他一切：
    探測根本沒跑起來〔沒裝 WhisperX、沒有 Hugging Face token；2026-12-19 使用者決定〕、說話者分辨失敗、被訊號結束、
    當掉、回 0 卻沒寫 JSON、一位都沒聽到；人數沒定下來，不上傳）。以前任何失敗都當成 skipped 照樣上傳 Groq
    （第二輪審查第 2、3、8 條），12-19 以前沒跑起來的探測也是。"""
    whisperx_python = find_whisperx_python()
    if whisperx_python is None and not args.dry_run:
        return probe_stopped("whisperx-runtime-missing", WHISPERX_RUNTIME_MISSING, not_run=True)
    probe_script = SCRIPT_DIR / "transcribe_whisperx.py"
    if not probe_script.is_file() and not args.dry_run:
        # 共用腳本不見了：和沒裝 WhisperX 一樣給安裝提示，不要被當成 2「輸入或參數」（12-19 審查第 2 條）
        return probe_stopped("whisperx-script-missing", WHISPERX_RUNTIME_MISSING, not_run=True)
    probe_json = args.speakers_json.with_name(args.speakers_json.stem + ".probe.json")
    command = [
        whisperx_python or "whisperx-python",
        str(probe_script),
        str(args.input),
        "--diarize-only",
        "--speakers-json",
        str(probe_json),
        *speaker_count_args(args),
    ]
    result = run_command(command, args.dry_run)
    if args.dry_run:
        print("speakers_probe=planned")
        return "planned", None, 0
    if result:
        probe_json.unlink(missing_ok=True)   # 探測失敗時不留半成品的 .probe.json（第三輪審查建議）
    if result in PROBE_NOT_RUN:
        return probe_stopped(whisperx_failure_reason(result), result, not_run=True)
    if result:
        return probe_stopped(whisperx_failure_reason(result), exit_status(result))
    try:
        count = main_speaker_count(json.loads(probe_json.read_text(encoding="utf-8")).get("turns") or [])
    except (OSError, ValueError, AttributeError, KeyError, TypeError) as exc:
        probe_json.unlink(missing_ok=True)
        return probe_stopped(f"whisperx-probe-exit-0-without-usable-speakers-json-{type(exc).__name__}",
                             PROBE_UNSETTLED)
    if count >= 2:
        print(f"speakers_probe=multi main_speakers={count}")
        return "multi", probe_json, 0
    probe_json.unlink(missing_ok=True)
    if count == 0:
        return probe_stopped("whisperx-probe-heard-no-speaker-count-unknown", PROBE_UNSETTLED)
    print(f"speakers_probe=single main_speakers={count}")
    return "single", None, 0


def local_failure_reason(result: int) -> str:
    """本機路線失敗的原因字串：分得出是 faster-whisper 本身失敗，還是聽寫成功但後段失敗。"""
    if result < 0:
        return signal_reason("faster-whisper", result)
    if is_post_step(result):
        return f"faster-whisper-ok-post-step-failed-exit-{result - POST_STEP_FAILED}"
    return f"faster-whisper-exit-{result}"


def whisper_cpp_route(args: argparse.Namespace) -> int:
    python_tools = available_python("python-tools-python", sys.executable)
    command = [
        python_tools,
        str(SCRIPT_DIR / "transcribe_whisper_cli.py"),
        str(args.input),
        "--out",
        str(args.out),
        "--language",
        args.language,
        *prompt_args(args),
    ]
    if args.traditional:
        command.append("--traditional")
    return run_command(command, args.dry_run)


def macwhisper_route(args: argparse.Namespace) -> int:
    if getattr(args, "prompt_file", None):
        print("prompt_file=ignored engine=macwhisper reason=adapter-has-no-prompt-option")
    python_tools = available_python("python-tools-python", sys.executable)
    command = [
        python_tools,
        str(SCRIPT_DIR / "transcribe_macwhisper.py"),
        str(args.input),
        "--out",
        str(args.out),
        "--language",
        args.language,
    ]
    if args.traditional:
        command.append("--traditional")
    return run_command(command, args.dry_run)


def discard_failed_words_json(args: argparse.Namespace) -> None:
    """改走 MacWhisper 前，把本機那一輪留下的 words JSON 移走。

    MacWhisper 只產 SRT、不寫 words JSON；舊檔留著的話，下游（hyperframes、code-animation-video 的
    voice_check.py）會優先讀到失敗那一輪、可能還沒轉繁的逐字資料，和 engine_used=macwhisper 對不上。
    這個檔是本腳本這次執行時自己產生的中繼檔（開跑時已先清掉舊的），所以直接刪除。
    """
    if not args.dry_run and args.raw_json.exists():
        args.raw_json.unlink()
        print(f"[WARN] 移除本機那一輪留下的 {args.raw_json}：MacWhisper 不產逐字 JSON，結果只有 SRT",
              file=sys.stderr)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Formal STT: Groq first, then WhisperX, faster-whisper, MacWhisper last. "
            "--speakers on skips Groq and uses WhisperX with speaker diarization. "
            "Use whisper.cpp only with --engine whisper.cpp for a fast preview."
        )
    )
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="Output SRT path")
    parser.add_argument(
        "--raw-json",
        type=Path,
        help="正式轉錄的共用 word JSON 路徑，包含 Groq 或本機實際引擎。",
    )
    parser.add_argument(
        "--engine",
        choices=("auto", "groq", "whisperx", "faster-whisper", "whisper.cpp", "macwhisper"),
        default="auto",
    )
    parser.add_argument(
        "--speakers",
        choices=("off", "on", "auto"),
        default="off",
        help=(
            "off：不分辨說話者（預設）。on：兩位以上說話者，不經過 Groq，直接用 WhisperX 轉錄＋說話者分辨，"
            "SRT 每段前加「說話者 A：」並另存說話者時間段 JSON。auto：先探測，有兩位以上主要說話者才照 on 走。"
            "on／auto 只能搭配 --engine auto 或 whisperx，需要 Hugging Face token。"
        ),
    )
    parser.add_argument("--speakers-json", type=Path, help="說話者時間段 JSON；預設是輸出 SRT 同名的 .speakers.json")
    parser.add_argument("--min-speakers", type=int, help="說話者分辨的最少人數（--speakers on 未指定時用 2）")
    parser.add_argument("--max-speakers", type=int, help="說話者分辨的最多人數")
    parser.add_argument(
        "--allow-cloud",
        action="store_true",
        help="Confirm that this input may be uploaded to Groq.",
    )
    parser.add_argument(
        "--local-only",
        action="store_true",
        help=(
            "素材不能上傳：不走 Groq（就算有 --allow-cloud、STT_ALLOW_CLOUD 或常駐同意檔），"
            "照 WhisperX → faster-whisper → MacWhisper 走本機。"
        ),
    )
    parser.add_argument("--language", default="auto")
    parser.add_argument("--groq-model", default="whisper-large-v3-turbo")
    parser.add_argument("--local-model", default="large-v3-turbo")
    parser.add_argument(
        "--traditional",
        action="store_true",
        help="Normalize subtitle text to Traditional Chinese.",
    )
    parser.add_argument(
        "--prompt-file",
        type=Path,
        help=(
            "專有名詞提示檔（UTF-8 純文字），傳給 Groq、WhisperX、faster-whisper 與 whisper.cpp；"
            "不給就維持各引擎原本行為。"
        ),
    )
    parser.add_argument(
        "--audio",
        type=Path,
        help=(
            "給 resegment.py 做靜音留白對齊的音訊或影片；不給就用轉錄的輸入檔。"
            "一定要和轉錄用的是同一條時間軸（通常就是剪好那支）。"
        ),
    )
    parser.add_argument(
        "--no-silence-align",
        action="store_true",
        help="不做靜音留白對齊（診斷或比對用；正式流程預設會做）。",
    )
    parser.add_argument(
        "--local-fresh-context",
        action="store_true",
        help="走本機 faster-whisper 時加 --fresh-context：不參考前一段文字，重複句往後複製時才用",
    )
    parser.add_argument("--dry-run", action="store_true")
    return parser


def unused_flag_notes(args: argparse.Namespace) -> list[str]:
    """這次的引擎組合下不會生效的旗標，各回一句說明。"""
    notes = []
    if getattr(args, "local_fresh_context", False) and args.engine in ("whisper.cpp", "macwhisper", "groq", "whisperx"):
        notes.append(f"--local-fresh-context 只對 faster-whisper 有作用，--engine {args.engine} 不會用到它")
    if getattr(args, "speakers", "off") == "off":
        for flag, value in (("--min-speakers", args.min_speakers), ("--max-speakers", args.max_speakers),
                            ("--speakers-json", args.speakers_json)):
            if value is not None:
                notes.append(f"{flag} 只在 --speakers on 或 auto 時有作用")
    return notes


def planned_or_used(args: argparse.Namespace) -> str:
    return "engine_planned" if args.dry_run else "engine_used"


def engine_failed(engine: str, reason: str, result: int) -> int:
    """單一引擎或最後一個引擎也失敗：和 audio-to-md 一樣印 engine_failed=<引擎> reason=<原因>（第三輪審查第 6 條）。"""
    print(f"engine_failed={engine} reason={reason}")
    return result


def plain_failure_reason(engine: str, code: int) -> str:
    return signal_reason(engine, code) or f"{engine}-exit-{code}"


def warn_fresh_context_unused(args: argparse.Namespace, engine: str) -> None:
    if getattr(args, "local_fresh_context", False) and args.engine == "auto":
        print(f"[WARN] 這次由 {engine} 完成，--local-fresh-context 沒有用到"
              "（要它生效請加 --engine faster-whisper）", file=sys.stderr)


def move_aside(path: Path, what: str) -> None:
    """上一次的輸出改名留著（可能是付費的 Groq 結果），不讓沒寫這個檔的引擎把它當成這次的結果。"""
    if path.exists():
        kept = path.with_name(path.stem + ".prev" + path.suffix)
        path.replace(kept)
        print(f"[INFO] 上一次的{what}改名留在 {kept}", file=sys.stderr)


def finish_post_step_error(args: argparse.Namespace, engine: str, result: int) -> int:
    print(f"[ERR] {engine}聽寫成功，但後段（簡轉繁／斷句）失敗，結束碼 {result - POST_STEP_FAILED}；"
          f"逐字資料在 {args.raw_json}，修好後對它重跑 resegment.py", file=sys.stderr)
    return result - POST_STEP_FAILED


def run_macwhisper_last(args: argparse.Namespace, reason: str) -> int:
    print(f"fallback=macwhisper reason={reason}")
    discard_failed_words_json(args)
    result = macwhisper_route(args)
    if result == 0:
        print(f"{planned_or_used(args)}=macwhisper import_path={args.out}")
        return 0
    return engine_failed("macwhisper", plain_failure_reason("macwhisper", result), result)


def main() -> int:
    """命令列入口：子程序被訊號結束時回 128＋訊號編號，不讓 -N 變成 256 - N（第二輪審查第 7 條）。"""
    return exit_status(_main())


def _main() -> int:
    args = build_parser().parse_args()
    for note in unused_flag_notes(args):
        print(f"[WARN] {note}", file=sys.stderr)
    args.raw_json = args.raw_json or args.out.with_suffix(".words.json")
    args.speakers_json = args.speakers_json or args.out.with_suffix(".speakers.json")
    if args.local_only and args.engine == "groq":
        print("--local-only 不能搭配 --engine groq", file=sys.stderr)
        return 2
    if args.local_only:
        print("local-only=yes upload=no" + (" (ignored --allow-cloud)" if args.allow_cloud else ""))
    if args.speakers != "off" and args.engine not in ("auto", "whisperx"):
        print(f"--speakers {args.speakers} 需要 WhisperX，只能搭配 --engine auto 或 whisperx", file=sys.stderr)
        return 2
    if args.min_speakers and args.max_speakers and args.min_speakers > args.max_speakers:
        print(f"--min-speakers {args.min_speakers} 大於 --max-speakers {args.max_speakers}", file=sys.stderr)
        return 2
    if args.speakers == "auto" and args.max_speakers == 1:
        print("--speakers auto 搭配 --max-speakers 1 只會探測到一位、永遠判成單人（多人錄音會被送去 Groq）："
              "單人錄音用 --speakers off，多人錄音用 --speakers on", file=sys.stderr)
        return 2
    if args.speakers == "on" and args.min_speakers is None and (args.max_speakers is None or args.max_speakers >= 2):
        args.min_speakers = 2
    if not args.input.is_file() and not args.dry_run:
        print(f"Input file does not exist: {args.input}", file=sys.stderr)
        return 2
    if args.prompt_file and not args.prompt_file.is_file() and not args.dry_run:
        print(f"Prompt file does not exist: {args.prompt_file}", file=sys.stderr)
        return 2
    if args.audio and not args.audio.is_file() and not args.dry_run:
        print(f"Audio file for silence alignment does not exist: {args.audio}", file=sys.stderr)
        return 2
    if not args.dry_run:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        # Move the previous word JSON aside instead of deleting it: it may be a paid Groq result, and
        # an engine that writes no JSON (whisper.cpp preview) must not leave it to pass as this run's.
        move_aside(args.raw_json, "逐字 JSON ")
        if args.speakers != "off":
            move_aside(args.speakers_json, "說話者 JSON ")

    if args.engine == "whisper.cpp":
        print("route=whisper.cpp purpose=explicit-fast-preview")
        result = whisper_cpp_route(args)
        if result == 0:
            print(f"{planned_or_used(args)}=whisper.cpp")
            return 0
        return engine_failed("whisper.cpp", plain_failure_reason("whisper.cpp", result), result)

    if args.engine == "macwhisper":
        print("route=macwhisper purpose=explicit-last-option")
        result = macwhisper_route(args)
        if result == 0:
            print(f"{planned_or_used(args)}=macwhisper")
            return 0
        return engine_failed("macwhisper", plain_failure_reason("macwhisper", result), result)

    if args.engine == "faster-whisper":
        print(f"route=faster-whisper model={args.local_model}")
        result = faster_whisper_route(args)
        if result == 0:
            print(f"{planned_or_used(args)}=faster-whisper")
            return 0
        if is_post_step(result):
            return finish_post_step_error(args, "本機", result)
        return engine_failed("faster-whisper", local_failure_reason(result), result)

    probe_turns = None
    if args.speakers == "auto":
        verdict, probe_turns, stop_code = speaker_probe(args)
        if verdict == "planned":
            # dry-run 不知道探測結果：說清楚每一種結果怎麼走，不假裝已經決定（以前只印 route=groq）
            print(f"speakers_auto_plan={speakers_auto_plan(args)}")
            print("engine_planned=decided-by-probe")
            return 0
        if verdict == "stopped":
            return stop_code
        args.speakers = "on" if verdict == "multi" else "off"

    if args.speakers == "on":
        print(f"route=whisperx model={args.local_model} speakers=on reason=multi-speaker-skips-groq")
        result = whisperx_route(args, probe_turns)
        if probe_turns is not None:
            probe_turns.unlink(missing_ok=True)
        if result == 0:
            print(f"{planned_or_used(args)}=whisperx speakers_json={args.speakers_json} import_path={args.raw_json}")
            return 0
        if is_post_step(result):
            return finish_post_step_error(args, "WhisperX（含說話者分辨）", result)
        print(f"[ERR] --speakers on 要用 WhisperX，這次失敗：reason={whisperx_failure_reason(result)}；"
              "只要文字、不要說話者時改用 --speakers off", file=sys.stderr)
        return engine_failed("whisperx", whisperx_failure_reason(result), result)

    if args.engine == "whisperx":
        print(f"route=whisperx model={args.local_model}")
        result = whisperx_route(args)
        if result == 0:
            print(f"{planned_or_used(args)}=whisperx import_path={args.raw_json}")
            return 0
        if is_post_step(result):
            return finish_post_step_error(args, "WhisperX ", result)
        return engine_failed("whisperx", whisperx_failure_reason(result), result)

    if args.local_only:
        print("skip=groq reason=local-only")
    elif not cloud_is_approved(args):
        if args.engine == "groq":
            print(
                "Cloud upload approval is required. Use --allow-cloud or "
                "STT_ALLOW_CLOUD=1.",
                file=sys.stderr,
            )
            return 2
        print("skip=groq reason=cloud-upload-not-approved")
    else:
        print(f"route=groq model={args.groq_model}")
        result = groq_route(args)
        if result == 0:
            print(f"{planned_or_used(args)}=groq import_path={args.raw_json}")
            warn_fresh_context_unused(args, "Groq")
            return 0
        if is_post_step(result):
            return result - POST_STEP_FAILED
        if args.engine == "groq":
            return engine_failed("groq", groq_failure_reason(result), result)
        if not args.dry_run and args.raw_json.exists():
            args.raw_json.unlink()
        print(f"fallback=whisperx reason={groq_failure_reason(result)}")

    result = whisperx_route(args)
    if result == 0:
        print(f"{planned_or_used(args)}=whisperx import_path={args.raw_json}")
        warn_fresh_context_unused(args, "WhisperX")
        return 0
    if is_post_step(result):
        # faster-whisper 走同一個後段，重跑也會在同一步失敗：直接改走不需要後段的 MacWhisper
        print(f"[ERR] WhisperX 聽寫成功，但後段（簡轉繁／斷句）失敗，結束碼 {result - POST_STEP_FAILED}；"
              "faster-whisper 用同一個後段，直接改走 MacWhisper", file=sys.stderr)
        return run_macwhisper_last(args, whisperx_failure_reason(result))
    if not args.dry_run and args.raw_json.exists():
        args.raw_json.unlink()
    print(f"fallback=faster-whisper reason={whisperx_failure_reason(result)}")

    result = faster_whisper_route(args)
    if result == 0:
        print(f"{planned_or_used(args)}=faster-whisper import_path={args.raw_json}")
        return 0
    if is_post_step(result):
        print(f"[ERR] 本機聽寫成功，但後段（簡轉繁／斷句）失敗，結束碼 {result - POST_STEP_FAILED}；改走 MacWhisper",
              file=sys.stderr)
    return run_macwhisper_last(args, local_failure_reason(result))


if __name__ == "__main__":
    install_signal_forwarding()
    code = main()
    exit_if_stopped()
    raise SystemExit(code)
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_TRANSCRIBE_PREFERRED_PY_BDE428C623
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_preferred.py"

# video-processing-automation/scripts/transcribe_sensevoice.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_sensevoice.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_sensevoice.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_TRANSCRIBE_SENSEVOICE_PY_3B32319471'
#!/usr/bin/env python3
"""Create a fast local transcript with the native SenseVoice runtime."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


RICH_TAG = re.compile(r"<\|[^|>]+\|>")
DEFAULT_HOME = Path.home() / ".codex" / "sensevoice"


def ffmpeg_command() -> str | None:
    candidates = (
        Path.home() / ".codex" / "python-tools" / "bin" / "ffmpeg",
        Path("/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"),
    )
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return shutil.which("ffmpeg")


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Create a local SenseVoice transcript. This native runtime does not "
            "emit subtitle timestamps; use a Whisper route when SRT is required."
        )
    )
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--binary",
        type=Path,
        default=DEFAULT_HOME / "bin" / "sensevoice-cli",
    )
    parser.add_argument(
        "--model",
        type=Path,
        default=DEFAULT_HOME / "models" / "sensevoice-small-q8.gguf",
    )
    parser.add_argument(
        "--vad",
        type=Path,
        default=DEFAULT_HOME / "models" / "fsmn-vad.gguf",
    )
    parser.add_argument("--keep-tags", action="store_true")
    parser.add_argument(
        "--traditional",
        action="store_true",
        help="Convert Simplified Chinese text to Traditional Chinese with OpenCC.",
    )
    args = parser.parse_args()

    ffmpeg = ffmpeg_command()
    required = (args.input, args.binary, args.model, args.vad)
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        print(f"Missing required file(s): {', '.join(missing)}", file=sys.stderr)
        return 2
    if not ffmpeg:
        print("ffmpeg is unavailable.", file=sys.stderr)
        return 2

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="sensevoice-") as temp_dir:
        wav = Path(temp_dir) / "input.wav"
        converted = subprocess.run(
            [
                ffmpeg,
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-i",
                str(args.input),
                "-vn",
                "-ar",
                "16000",
                "-ac",
                "1",
                "-c:a",
                "pcm_s16le",
                str(wav),
            ],
            check=False,
        )
        if converted.returncode:
            return converted.returncode
        command = [
            str(args.binary),
            "-m",
            str(args.model),
            "-a",
            str(wav),
            "--vad",
            str(args.vad),
        ]
        if args.keep_tags:
            command.append("--keep-tags")
        completed = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
        )
        if completed.returncode:
            print(completed.stderr, file=sys.stderr)
            return completed.returncode
        text = completed.stdout.strip()

    if not args.keep_tags:
        text = RICH_TAG.sub("", text).strip()
    if args.traditional:
        try:
            from opencc import OpenCC
        except ImportError as exc:
            raise SystemExit(
                "--traditional requires opencc-python-reimplemented from LazyPack Item 34."
            ) from exc
        text = OpenCC("s2twp").convert(text)
    args.out.write_text(text + "\n", encoding="utf-8")
    print(f"Wrote local SenseVoice transcript: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_TRANSCRIBE_SENSEVOICE_PY_3B32319471
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_sensevoice.py"

# video-processing-automation/scripts/transcribe_whisper_cli.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_whisper_cli.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_whisper_cli.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_TRANSCRIBE_WHISPER_CLI_PY_DEC400DA34'
#!/usr/bin/env python3
"""Create SRT with whisper.cpp's whisper-cli and the shared local model."""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


DEFAULT_MODEL = (
    Path.home()
    / ".codex"
    / "whisper-cpp"
    / "models"
    / "ggml-large-v3-turbo-q5_0.bin"
)


def ffmpeg_command() -> str | None:
    candidates = (
        Path.home() / ".codex" / "python-tools" / "bin" / "ffmpeg",
        Path("/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"),
    )
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return shutil.which("ffmpeg")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create SRT locally with whisper.cpp."
    )
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    parser.add_argument("--language", default="zh")
    parser.add_argument("--threads", type=int)
    parser.add_argument(
        "--max-chars",
        type=int,
        default=0,
        help=(
            "Optional maximum segment length. The default 0 preserves engine "
            "segments because forced CJK splits can break a word."
        ),
    )
    parser.add_argument(
        "--traditional",
        action="store_true",
        help="Convert Simplified Chinese subtitle text to Traditional Chinese.",
    )
    parser.add_argument(
        "--prompt-file",
        type=Path,
        help="專有名詞提示檔（UTF-8 純文字），交給 whisper-cli --prompt",
    )
    args = parser.parse_args()
    if args.prompt_file is not None and not args.prompt_file.is_file():
        print(f"Prompt file does not exist: {args.prompt_file}", file=sys.stderr)
        return 2

    whisper = shutil.which("whisper-cli")
    ffmpeg = ffmpeg_command()
    if not whisper:
        print("whisper-cli is unavailable. Run install_optional_video_tools.sh.", file=sys.stderr)
        return 2
    if not ffmpeg:
        print("ffmpeg is unavailable.", file=sys.stderr)
        return 2
    if not args.input.is_file():
        print(f"Input file does not exist: {args.input}", file=sys.stderr)
        return 2
    if not args.model.is_file():
        print(f"Whisper model does not exist: {args.model}", file=sys.stderr)
        return 2

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="whisper-cli-") as temp_dir:
        temp = Path(temp_dir)
        wav = temp / "input.wav"
        prefix = temp / "transcript"
        convert = subprocess.run(
            [
                ffmpeg,
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-i",
                str(args.input),
                "-vn",
                "-ar",
                "16000",
                "-ac",
                "1",
                "-c:a",
                "pcm_s16le",
                str(wav),
            ],
            check=False,
        )
        if convert.returncode:
            return convert.returncode
        command = [
            whisper,
            "-m",
            str(args.model),
            "-f",
            str(wav),
            "-l",
            args.language,
            "-osrt",
            "-of",
            str(prefix),
        ]
        if args.max_chars > 0:
            command.extend(["-ml", str(args.max_chars)])
        if args.threads:
            command.extend(["-t", str(args.threads)])
        if args.prompt_file is not None:
            command.extend(["--prompt", args.prompt_file.read_text(encoding="utf-8-sig").strip()])
        completed = subprocess.run(command, check=False)
        if completed.returncode:
            return completed.returncode
        generated = prefix.with_suffix(".srt")
        if not generated.is_file():
            print("whisper-cli completed without producing SRT.", file=sys.stderr)
            return 1
        srt_text = generated.read_text(encoding="utf-8")
        if args.traditional:
            try:
                from opencc import OpenCC
            except ImportError as exc:
                raise SystemExit(
                    "--traditional requires opencc-python-reimplemented from LazyPack Item 34."
                ) from exc
            srt_text = OpenCC("s2twp").convert(srt_text)
        args.out.write_text(srt_text, encoding="utf-8")
    print(f"Wrote local whisper.cpp SRT: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_TRANSCRIBE_WHISPER_CLI_PY_DEC400DA34
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_whisper_cli.py"

# video-processing-automation/scripts/transcribe_whisperx.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_whisperx.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_whisperx.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_TRANSCRIBE_WHISPERX_PY_17701C5DDE'
#!/usr/bin/env python3
"""用 WhisperX 轉錄（large-v3-turbo、批次推論＋wav2vec2 逐字對齊），可同時做說話者分辨。

轉錄在 Apple 晶片預設用 CTranslate2 的 mps 後端（float16），失敗自動改 CPU int8；--asr-device cpu 可固定用 CPU。

只用共用 WhisperX runtime 執行（`install_whisperx.sh` 建立）：
  whisperx-python transcribe_whisperx.py INPUT --out words.json [--language zh|auto] [--prompt-file 名詞.txt]
  whisperx-python transcribe_whisperx.py INPUT --out words.json --diarize --speakers-json speakers.json [--min-speakers 2]
  whisperx-python transcribe_whisperx.py INPUT --diarize-only --speakers-json speakers.json   # 只分辨說話者

一般由 transcribe_preferred.py 呼叫，不直接用。輸出的 words.json 和 Groq、faster-whisper 同一個形狀
（segments＋words，words 帶前置空白），之後由 resegment.py 斷句成 SRT；有說話者時每個 word 與 segment
多一個 speaker 欄位，另附 speaker_labels（SPEAKER_00 → 說話者 A）。speakers.json 是說話者時間段：
{"engine", "device", "seconds", "speakers", "labels", "turns": [{"start", "end", "speaker"}]}。

文字是 Whisper 原始輸出（中文多半是簡體），轉繁體由 transcribe_preferred.py 的後段處理。
Hugging Face token 依序讀環境變數 HF_TOKEN、~/.codex/secrets/huggingface_api_key；不印出、不寫進任何檔案。

結束代碼（transcribe_preferred.py 用來寫 fallback 原因）：
  0 成功；2 參數或輸入檔有誤；3 WhisperX runtime 不能用（import 失敗）；4 轉錄失敗；
  5 逐字對齊失敗（多半是這個語言沒有對齊模型）；6 要分辨說話者但找不到 Hugging Face token；
  7 說話者分辨失敗（模型條款沒同意、下載失敗或推論錯誤）。
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys
import time
import unicodedata
import warnings

MODEL = "large-v3-turbo"
TOKEN_FILE = Path.home() / ".codex" / "secrets" / "huggingface_api_key"
DIARIZATION_MODEL = "pyannote/speaker-diarization-community-1"
# 和 WhisperX 的 LANGUAGES_WITHOUT_SPACES 一致：這些語言逐字對齊後一個字就是一個 word
LANGUAGES_WITHOUT_SPACES = {"zh", "ja", "yue"}
ASCII_WORD = re.compile(r"^[A-Za-z0-9']+$")
# 夾在同一位說話者中間、比這短的另一位說話者片段當成分辨誤差，併回前後那位
SPEAKER_BLIP_SECONDS = 0.6

EXIT_BAD_INPUT = 2
EXIT_RUNTIME = 3
EXIT_TRANSCRIBE = 4
EXIT_ALIGN = 5
EXIT_NO_TOKEN = 6
EXIT_DIARIZE = 7


HUB_PROBE_URL = "https://huggingface.co/api/models/openai/whisper-large-v3-turbo"


def hub_reachable(timeout: float = 4.0) -> bool:
    """連得到 Hugging Face 嗎（只送一個 HEAD，不帶 token）。回了 HTTP 狀態碼也算連得到。"""
    import urllib.error
    import urllib.request

    try:
        urllib.request.urlopen(urllib.request.Request(HUB_PROBE_URL, method="HEAD"), timeout=timeout)
    except urllib.error.HTTPError:
        return True
    except Exception:  # noqa: BLE001
        return False
    return True


def use_cache_when_offline(env=None, reachable=hub_reachable) -> bool:
    """離線（或沙盒擋網路）時改用本機快取的模型。

    WhisperX 載入模型時一定會先上 Hugging Face 查版本，連不到就直接失敗，即使模型早就下載過；
    Groq 因為斷網失敗、改走 WhisperX 時正好就是這個情況。這一步要在 import whisperx 之前做，
    huggingface_hub 在 import 時才讀 HF_HUB_OFFLINE。回傳 True 表示這次改成離線模式。
    """
    env = os.environ if env is None else env
    if env.get("HF_HUB_OFFLINE", "").lower() in {"1", "true", "yes"}:
        return False
    if reachable():
        return False
    env["HF_HUB_OFFLINE"] = "1"
    env["TRANSFORMERS_OFFLINE"] = "1"
    return True


def quiet_known_noise() -> None:
    """關掉每次都會出現、不影響結果的訊息，真正的錯誤才看得到。

    - pyannote 在 import 時找不到 torchcodec 能用的 FFmpeg 動態函式庫，印出一大段警告；WhisperX 用 ffmpeg
      指令解碼後把波形交給 pyannote，不經 torchcodec（訊息以換行開頭，所以用來源模組比對）。
    - Lightning 每次載入 VAD 模型都說「已自動升級 checkpoint」；transformers 對對齊模型的舊設定欄位提示棄用。
    """
    import logging

    warnings.filterwarnings("ignore", category=UserWarning, module=r"pyannote\.audio\.core\.io")
    warnings.filterwarnings("ignore", message=r"(?s)\s*torchcodec is not installed")
    warnings.filterwarnings("ignore", message=r"Passing `gradient_checkpointing` to a config")
    for name in ("lightning.pytorch.utilities.migration.utils", "pytorch_lightning.utilities.migration.utils"):
        logging.getLogger(name).setLevel(logging.WARNING)


def read_token() -> str:
    token = os.environ.get("HF_TOKEN", "").strip()
    if not token and TOKEN_FILE.is_file():
        token = TOKEN_FILE.read_text(encoding="utf-8").strip()
    return token


def to_float(value) -> float | None:
    """WhisperX 給的時間可能是 numpy 數字或 NaN；轉成一般 float，NaN 當成沒有。"""
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return None if number != number else round(number, 3)


def rebuild_words(text: str, aligned_words: list[dict], language: str) -> list[dict]:
    """把 WhisperX 對齊後的 words 整理成 Groq／faster-whisper 的形狀。

    - 原文裡的空白補回成下一個 word 的前置空白（英文每個字前面都有；中英夾雜時英文前後也保留）。
    - 不分空白的語言（中文、日文）逐字對齊會把英文字拆成一個個字母：連續的英數字母併回一個 word。
    - 時間先照 WhisperX 給的，缺的留 None，之後由 fill_missing_times 補。
    """
    rebuilt: list[dict] = []
    position = 0
    no_spaces = language in LANGUAGES_WITHOUT_SPACES
    for item in aligned_words:
        token = str(item.get("word", "")).strip()
        if not token:
            continue
        found = text.find(token, position)
        gap = text[position:found] if found >= 0 else ""
        if found >= 0:
            position = found + len(token)
        start, end = to_float(item.get("start")), to_float(item.get("end"))
        if not no_spaces:
            rebuilt.append({"start": start, "end": end, "word": " " + token})
            continue
        spaced = any(ch.isspace() for ch in gap)
        previous = rebuilt[-1] if rebuilt else None
        if previous is not None and previous["end"] is not None and is_punctuation(token):
            # 對齊模型沒有標點，WhisperX 把它對到句後的停頓上；改成緊貼前一個字、不佔時間，
            # 停頓才留得下來給 resegment.py 的靜音留白用
            start = end = previous["end"]
        if (previous is not None and not spaced
                and ASCII_WORD.match(previous["word"].strip()) and ASCII_WORD.match(token)):
            previous["word"] += token
            if end is not None:
                previous["end"] = end
            if previous["start"] is None:
                previous["start"] = start
            continue
        rebuilt.append({"start": start, "end": end, "word": (" " if spaced else "") + token})
    return rebuilt


def is_punctuation(token: str) -> bool:
    """整個 token 都是標點或符號（中文逐字對齊時「，」「。」會單獨成一個 word）。"""
    return bool(token) and all(unicodedata.category(ch)[0] in "PS" for ch in token)


def fill_missing_times(words: list[dict], seg_start: float, seg_end: float) -> list[dict]:
    """對不到時間的字（數字、符號、對齊失敗的整句）用前後字的時間補上，保證開始時間不倒退。"""
    if not words:
        return words
    if all(w["start"] is None and w["end"] is None for w in words):
        # 整句都沒對到：把句子時間平均分給每個字
        step = max(0.0, seg_end - seg_start) / len(words)
        for index, word in enumerate(words):
            word["start"] = round(seg_start + step * index, 3)
            word["end"] = round(seg_start + step * (index + 1), 3)
        return words
    for index, word in enumerate(words):
        if word["start"] is None:
            word["start"] = words[index - 1]["end"] if index else (word["end"] if word["end"] is not None else seg_start)
        if word["end"] is None:
            following = next((w["start"] for w in words[index + 1:] if w["start"] is not None), None)
            word["end"] = following if following is not None else max(word["start"], seg_end)
    previous_start = None
    for word in words:
        if previous_start is not None and word["start"] < previous_start:
            word["start"] = previous_start
        if word["end"] < word["start"]:
            word["end"] = word["start"]
        previous_start = word["start"]
    return words


def assign_speakers(words: list[dict], turns: list[dict]) -> None:
    """每個 word 取時間重疊最多的那位說話者；沒有重疊（落在兩段之間）就取最近的一位。
    標點和不佔時間的 word 跟著前一個字（句尾的「。」屬於講完那句的人，不是下一位）。"""
    if not turns:
        return
    for index, word in enumerate(words):
        if index and (word["end"] <= word["start"] or is_punctuation(word["word"].strip())):
            word["speaker"] = words[index - 1]["speaker"]
            continue
        best, best_overlap = None, 0.0
        for turn in turns:
            overlap = min(word["end"], turn["end"]) - max(word["start"], turn["start"])
            if overlap > best_overlap:
                best, best_overlap = turn["speaker"], overlap
        if best is None:
            middle = (word["start"] + word["end"]) / 2
            best = min(turns, key=lambda t: 0.0 if t["start"] <= middle <= t["end"]
                       else min(abs(t["start"] - middle), abs(t["end"] - middle)))["speaker"]
        word["speaker"] = best


def smooth_speakers(words: list[dict], blip_seconds: float = SPEAKER_BLIP_SECONDS) -> None:
    """A A B A 這種夾在同一人中間、很短的另一人片段，多半是分辨誤差：併回前後那位，避免字幕被切碎。"""
    index = 0
    while index < len(words):
        speaker = words[index].get("speaker")
        run_end = index
        while run_end + 1 < len(words) and words[run_end + 1].get("speaker") == speaker:
            run_end += 1
        if 0 < index and run_end + 1 < len(words):
            before, after = words[index - 1].get("speaker"), words[run_end + 1].get("speaker")
            length = words[run_end]["end"] - words[index]["start"]
            if before == after and before != speaker and length < blip_seconds:
                for position in range(index, run_end + 1):
                    words[position]["speaker"] = before
        index = run_end + 1


def speaker_label_map(words: list[dict], turns: list[dict], language: str) -> dict[str, str]:
    """SPEAKER_00 這類代號依第一次開口的順序改成「說話者 A／B／C」（非中日文用 Speaker A）。"""
    prefix = "說話者" if language in LANGUAGES_WITHOUT_SPACES or not language else "Speaker"
    order: list[str] = []
    for item in [*words, *sorted(turns, key=lambda t: t["start"])]:
        speaker = item.get("speaker")
        if speaker and speaker not in order:
            order.append(speaker)
    return {speaker: f"{prefix} {label_letters(position)}" for position, speaker in enumerate(order)}


def label_letters(position: int) -> str:
    """0 → A、25 → Z、26 → AA。"""
    letters = ""
    position += 1
    while position:
        position, remainder = divmod(position - 1, 26)
        letters = chr(65 + remainder) + letters
    return letters


def segment_speaker(words: list[dict]) -> str | None:
    """一個 segment 裡說最久的那位。"""
    totals: dict[str, float] = {}
    for word in words:
        if word.get("speaker"):
            totals[word["speaker"]] = totals.get(word["speaker"], 0.0) + max(0.0, word["end"] - word["start"])
    return max(totals, key=totals.get) if totals else None


def build_payload(aligned_segments: list[dict], language: str, turns: list[dict] | None) -> dict:
    segments, words = [], []
    for segment in aligned_segments:
        text = str(segment.get("text", ""))
        if not text.strip():
            continue
        start = to_float(segment.get("start")) or 0.0
        end = to_float(segment.get("end"))
        end = start if end is None else end
        segment_words = fill_missing_times(rebuild_words(text, segment.get("words") or [], language), start, end)
        if not segment_words:
            continue
        row = {"start": start, "end": end, "text": text.strip(), "_words": segment_words}
        if to_float(segment.get("avg_logprob")) is not None:
            row["avg_logprob"] = to_float(segment.get("avg_logprob"))
        segments.append(row)
        words.extend(segment_words)
    payload: dict = {"engine": "whisperx", "language": language}
    if turns is not None:
        assign_speakers(words, turns)
        smooth_speakers(words)
        labels = speaker_label_map(words, turns, language)
        payload["speaker_labels"] = labels
        for segment in segments:
            speaker = segment_speaker(segment["_words"])
            if speaker:
                segment["speaker"] = speaker
    for segment in segments:
        segment.pop("_words")
    payload["segments"] = segments
    payload["words"] = words
    return payload


def turns_from_frame(frame) -> list[dict]:
    return [
        {"start": round(float(row["start"]), 2), "end": round(float(row["end"]), 2), "speaker": str(row["speaker"])}
        for _, row in frame.iterrows()
    ]


def pick_device(requested: str) -> str:
    if requested != "auto":
        return requested
    try:
        import torch

        if torch.backends.mps.is_available():
            return "mps"
    except Exception:  # noqa: BLE001
        pass
    return "cpu"


def build_diarizer(token: str, device: str):
    """WhisperX 各版的參數名稱不同（token／use_auth_token），照實際簽名傳。"""
    import inspect

    from whisperx.diarize import DiarizationPipeline

    params = inspect.signature(DiarizationPipeline).parameters
    kwargs = {"device": device, ("token" if "token" in params else "use_auth_token"): token}
    if "model_name" in params:
        kwargs["model_name"] = DIARIZATION_MODEL
    return DiarizationPipeline(**kwargs)


def diarize(audio, token: str, device: str, min_speakers, max_speakers) -> tuple[list[dict], str]:
    try:
        frame = build_diarizer(token, device)(audio, min_speakers=min_speakers, max_speakers=max_speakers)
    except Exception as exc:  # noqa: BLE001
        if device != "mps":
            raise
        print(f"[WARN] 說話者分辨在 mps 失敗（{type(exc).__name__}），改用 cpu 重跑", file=sys.stderr)
        device = "cpu"
        frame = build_diarizer(token, device)(audio, min_speakers=min_speakers, max_speakers=max_speakers)
    return turns_from_frame(frame), device


def default_compute_type(device: str) -> str:
    return "float16" if device == "mps" else "int8"


def transcribe(whisperx, audio, args, language, prompt, device: str):
    """轉錄；mps（CTranslate2 的實驗性後端）出錯就改用 cpu int8 重跑，回傳 (結果, 實際裝置, compute_type)。"""
    asr_options = {"initial_prompt": prompt} if prompt else None

    def run(run_device: str, compute_type: str):
        model = whisperx.load_model(args.model, device=run_device, compute_type=compute_type,
                                    language=language, asr_options=asr_options)
        return model.transcribe(audio, batch_size=args.batch_size, language=language)

    compute_type = args.compute_type or default_compute_type(device)
    try:
        return run(device, compute_type), device, compute_type
    except Exception as exc:  # noqa: BLE001
        if device != "mps":
            raise
        print(f"[WARN] 轉錄在 mps 失敗（{type(exc).__name__}: {exc}），改用 cpu int8 重跑", file=sys.stderr)
        return run("cpu", "int8"), "cpu", "int8"


def align(segments, language: str, audio, device: str):
    import whisperx

    try:
        model, metadata = whisperx.load_align_model(language_code=language, device=device)
        return whisperx.align(segments, model, metadata, audio, device, return_char_alignments=False), device
    except ValueError:
        raise   # 這個語言沒有對齊模型：換裝置也沒用
    except Exception as exc:  # noqa: BLE001
        if device != "mps":
            raise
        print(f"[WARN] 逐字對齊在 mps 失敗（{type(exc).__name__}），改用 cpu 重跑", file=sys.stderr)
        model, metadata = whisperx.load_align_model(language_code=language, device="cpu")
        return whisperx.align(segments, model, metadata, audio, "cpu", return_char_alignments=False), "cpu"


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", type=Path, help="音訊或影片")
    parser.add_argument("--out", type=Path, help="共用 word JSON（--diarize-only 時不需要）")
    parser.add_argument("--language", default="zh", help="語言碼；auto 由 WhisperX 從開頭 30 秒判斷")
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--prompt-file", type=Path, help="專有名詞提示檔（UTF-8 純文字），當 initial_prompt")
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--asr-device", choices=("auto", "cpu", "mps"), default="auto",
                        help="轉錄用的裝置：auto 在 Apple 晶片用 mps（float16），失敗自動改 cpu（int8）")
    parser.add_argument("--compute-type", help="不給就依裝置：cpu 用 int8、mps 用 float16")
    parser.add_argument("--device", choices=("auto", "cpu", "mps"), default="auto",
                        help="逐字對齊與說話者分辨用的裝置")
    parser.add_argument("--diarize", action="store_true", help="同時做說話者分辨（需要 Hugging Face token）")
    parser.add_argument("--diarize-only", action="store_true", help="只做說話者分辨，寫 --speakers-json 後結束")
    parser.add_argument("--speakers-json", type=Path, help="說話者時間段 JSON 的輸出位置")
    parser.add_argument("--turns-json", type=Path, help="沿用已經分辨好的說話者時間段 JSON，不再重跑分辨")
    parser.add_argument("--min-speakers", type=int)
    parser.add_argument("--max-speakers", type=int)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if not args.input.is_file():
        print(f"Input file does not exist: {args.input}", file=sys.stderr)
        return EXIT_BAD_INPUT
    if args.prompt_file and not args.prompt_file.is_file():
        print(f"Prompt file does not exist: {args.prompt_file}", file=sys.stderr)
        return EXIT_BAD_INPUT
    if args.turns_json and not args.turns_json.is_file():
        print(f"Turns JSON does not exist: {args.turns_json}", file=sys.stderr)
        return EXIT_BAD_INPUT
    want_speakers = args.diarize or args.diarize_only
    if want_speakers and not args.speakers_json:
        print("--diarize / --diarize-only 需要 --speakers-json", file=sys.stderr)
        return EXIT_BAD_INPUT
    if not args.diarize_only and not args.out:
        print("--out is required", file=sys.stderr)
        return EXIT_BAD_INPUT
    token = ""
    if want_speakers and not args.turns_json:
        token = read_token()
        if not token:
            # 先檢查再轉錄：不要轉了十分鐘才發現不能分辨說話者
            print(f"hf_token_missing: 設定環境變數 HF_TOKEN 或建立 {TOKEN_FILE}", file=sys.stderr)
            return EXIT_NO_TOKEN

    quiet_known_noise()
    os.environ.setdefault("PYANNOTE_METRICS_ENABLED", "0")
    if use_cache_when_offline():
        print("[INFO] 連不到 Hugging Face，改用本機快取的模型（HF_HUB_OFFLINE=1）；沒下載過的模型這次會失敗",
              file=sys.stderr)
    try:
        import whisperx
    except Exception as exc:  # noqa: BLE001
        print(f"whisperx_import_failed: {type(exc).__name__}: {exc}；用 install_whisperx.sh 安裝，"
              "並用 whisperx-python 執行", file=sys.stderr)
        return EXIT_RUNTIME

    started = time.time()
    device = pick_device(args.device)
    timings: dict[str, float] = {}
    try:
        audio = whisperx.load_audio(str(args.input))
    except Exception as exc:  # noqa: BLE001
        print(f"whisperx_load_audio_failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return EXIT_TRANSCRIBE

    turns = None
    speakers_device = device
    if args.turns_json:
        reused = json.loads(args.turns_json.read_text(encoding="utf-8"))
        turns = reused["turns"]
        speakers_device = reused.get("device", device)
        if reused.get("seconds") is not None:
            timings["diarize"] = reused["seconds"]
    elif want_speakers and args.diarize_only:
        try:
            mark = time.time()
            turns, speakers_device = diarize(audio, token, device, args.min_speakers, args.max_speakers)
            timings["diarize"] = round(time.time() - mark, 1)
        except Exception as exc:  # noqa: BLE001
            print(f"whisperx_diarize_failed: {type(exc).__name__}: {exc}", file=sys.stderr)
            return EXIT_DIARIZE

    language = None if args.language == "auto" else args.language
    payload: dict | None = None
    if not args.diarize_only:
        mark = time.time()
        prompt = args.prompt_file.read_text(encoding="utf-8-sig").strip() if args.prompt_file else None
        asr_device = pick_device(args.asr_device)
        try:
            result, asr_device, compute_type = transcribe(whisperx, audio, args, language, prompt, asr_device)
        except Exception as exc:  # noqa: BLE001
            print(f"whisperx_transcribe_failed: {type(exc).__name__}: {exc}", file=sys.stderr)
            return EXIT_TRANSCRIBE
        timings["transcribe"] = round(time.time() - mark, 1)
        language = result.get("language") or language or "zh"
        aligned_segments: list[dict] = []
        if result.get("segments"):
            try:
                mark = time.time()
                aligned, align_device = align(result["segments"], language, audio, device)
                aligned_segments = aligned["segments"]
                timings["align"] = round(time.time() - mark, 1)
            except Exception as exc:  # noqa: BLE001
                print(f"whisperx_align_failed language={language}: {type(exc).__name__}: {exc}", file=sys.stderr)
                return EXIT_ALIGN
        if want_speakers and turns is None:
            try:
                mark = time.time()
                turns, speakers_device = diarize(audio, token, device, args.min_speakers, args.max_speakers)
                timings["diarize"] = round(time.time() - mark, 1)
            except Exception as exc:  # noqa: BLE001
                print(f"whisperx_diarize_failed: {type(exc).__name__}: {exc}", file=sys.stderr)
                return EXIT_DIARIZE
        payload = build_payload(aligned_segments, language, turns if want_speakers else None)
        payload["engine_detail"] = (f"WhisperX {whisperx_version()} {args.model} {asr_device} {compute_type} "
                                    f"batch {args.batch_size}")

    if want_speakers:
        labels = payload["speaker_labels"] if payload else speaker_label_map([], turns or [], language or "")
        speakers_payload = {
            "engine": f"WhisperX {whisperx_version()} DiarizationPipeline ({DIARIZATION_MODEL})",
            "device": speakers_device,
            "seconds": timings.get("diarize"),
            "speakers": sorted({t["speaker"] for t in turns or []}),
            "labels": labels,
            "turns": turns or [],
        }
        if args.turns_json:
            speakers_payload["reused"] = True   # 沿用先前（--speakers auto 探測）分辨好的時間段，這次沒有重跑
        write_json(args.speakers_json, speakers_payload)
        if payload is not None:
            payload["speakers_file"] = str(args.speakers_json)
    if payload is not None:
        payload["timings"] = {**timings, "total": round(time.time() - started, 1)}
        write_json(args.out, payload)
        print(f"engine=whisperx words={len(payload['words'])} language={language} "
              f"speakers={len(payload.get('speaker_labels', {}))} seconds={payload['timings']['total']} "
              f"import_path={args.out}")
    else:
        print(f"diarize_ok speakers={len({t['speaker'] for t in turns or []})} turns={len(turns or [])} "
              f"device={speakers_device} seconds={timings.get('diarize')} speakers_json={args.speakers_json}")
    return 0


def whisperx_version() -> str:
    try:
        import importlib.metadata

        return importlib.metadata.version("whisperx")
    except Exception:  # noqa: BLE001
        return ""


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_TRANSCRIBE_WHISPERX_PY_17701C5DDE

# video-processing-automation/scripts/validate_srt.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/validate_srt.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/validate_srt.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_VALIDATE_SRT_PY_0A4B3A405E'
#!/usr/bin/env python3
"""驗證清洗後的 SRT 與原始 SRT 時間碼完全一致、段落結構不變。

用法：
  python3 validate_srt.py --raw raw.srt --clean clean.srt [--video 剪好的成片.mp4] [--intro 片頭秒數]

給 --video 時另外檢查最後一段字幕沒有超出影片長度（容許 1.5 秒）。抓得到：對剪接前的原片轉錄、
再配剪好的影片（段數與時間碼前後一致，其他檢查都會過）。抓不到：字幕和影片長度差不多、只是中間
錯位（例如拿另一組參數剪出來的版本轉錄），這種仍要抽查畫面對字幕。
沒給 --intro（或給 0）時，字幕最後一段比影片結尾早超過 25 秒就印 WARN（不改結束代碼）：可能前面
接了片頭卻沒把字幕往後移。

給 --intro 時檢查第一段字幕不早於片頭結束：成片前面接了片頭（例如精華快剪），正片字幕要先用
shift_srt.py 整段往後移片頭的長度；沒移的話第一段會落在片頭裡面，這一項就會擋下來。
"""
from __future__ import annotations
import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # python3 -I 不會自動加腳本自己的資料夾
from edit_plan import seconds_argument  # noqa: E402

VIDEO_TOLERANCE_SECONDS = 1.5   # 最後一段顯示時間可能被延長到最後一個字之後約 1 秒
# 字幕比影片早結束多久才提醒：YouTube 片尾畫面最長 20 秒，再加約 5 秒的結語畫面或收尾配樂；
# 一般有片尾的片不會超過，超過時多半是前面接了片頭、字幕卻沒有往後移
TAIL_WARN_SECONDS = 25.0
INTRO_TOLERANCE_MS = 50         # 片頭長度量到的小數誤差

TIMECODE_RE = re.compile(
    r"^(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})$"
)


def parse_srt(path: Path):
    """解析 SRT，回傳 [(index, timecode_line, text), ...]"""
    content = path.read_text(encoding="utf-8-sig")
    blocks = re.split(r"\r?\n\r?\n", content.strip())
    parsed = []
    for b in blocks:
        lines = b.strip().splitlines()
        if len(lines) < 2:
            continue
        idx = lines[0].strip()
        tc = lines[1].strip()
        text = "\n".join(lines[2:]).strip()
        parsed.append((idx, tc, text))
    return parsed


def tc_to_ms(tc: str) -> int:
    h, m, rest = tc.split(":")
    s, ms = rest.split(",")
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(ms)


def media_duration(path: Path) -> float:
    """用 ffprobe 讀影片或音訊的長度（秒）；讀不到就丟 ValueError。"""
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        seconds = float(out)
    except (OSError, subprocess.CalledProcessError, ValueError) as exc:
        raise ValueError(f"讀不到 {path} 的長度：{exc}") from None
    if not seconds > 0:
        raise ValueError(f"{path} 的長度不是正數：{out}")
    return seconds


def validate(raw_path: Path, clean_path: Path, video_path: Path | None = None,
             intro_seconds: float | None = None) -> int:
    raw = parse_srt(raw_path)
    clean = parse_srt(clean_path)
    errors = []

    # 1. 段數一致
    if len(raw) != len(clean):
        errors.append(f"段數不一致：raw={len(raw)} vs clean={len(clean)}"
                      "（段數不符時後面的檢查不會跑，修好段數再跑一次）")
        print("\n".join(errors))
        return 1
    if not clean:
        print("[FAIL] 驗證失敗：\n  - 字幕檔裡沒有任何字幕段")
        return 1

    # 2. 時間碼逐段吻合、段號吻合
    for i, ((r_idx, r_tc, r_txt), (c_idx, c_tc, c_txt)) in enumerate(
        zip(raw, clean), start=1
    ):
        if r_idx != c_idx:
            errors.append(f"段 {i} 編號不符：raw={r_idx} clean={c_idx}")
        if r_tc != c_tc:
            errors.append(f"段 {i} 時間碼不符：\n  raw  = {r_tc}\n  clean= {c_tc}")
        if not c_txt:
            errors.append(f"段 {i} 文字為空")

    # 3. clean 時間碼單調遞增、不重疊
    prev_end = -1
    for i, (idx, tc, txt) in enumerate(clean, start=1):
        m = TIMECODE_RE.match(tc)
        if not m:
            errors.append(f"段 {i} 時間碼格式錯誤：{tc}")
            continue
        start_ms = tc_to_ms(m.group(1))
        end_ms = tc_to_ms(m.group(2))
        if start_ms > end_ms:
            errors.append(f"段 {i} 起始 > 結束")
        if start_ms < prev_end:
            errors.append(
                f"段 {i} 與前段重疊：prev_end={prev_end} start={start_ms}"
            )
        prev_end = end_ms

    # 4. 接了片頭時，第一段字幕不能落在片頭裡：落在裡面就是沒有往後移片頭的長度
    if intro_seconds is not None and intro_seconds > 0:
        first = TIMECODE_RE.match(clean[0][1])
        if first and tc_to_ms(first.group(1)) < intro_seconds * 1000 - INTRO_TOLERANCE_MS:
            errors.append(
                f"第一段字幕從 {tc_to_ms(first.group(1)) / 1000:.1f} 秒開始，片頭到 {intro_seconds:.1f} 秒才結束："
                f"還沒位移的話，先跑 shift_srt.py --shift {intro_seconds:g} 再驗。這份如果已經用 --prepend 併入片頭字幕，"
                "就不要帶 --intro（片頭字幕本來就在片頭裡，照上一句再位移會移兩次）：--intro 只驗位移後、併入前的那份")

    # 5. 字幕不能比影片長：超出就是對剪接前的原片轉錄
    if video_path is not None and clean:
        try:
            video_seconds = media_duration(video_path)
        except ValueError as exc:
            errors.append(str(exc))
        else:
            last = TIMECODE_RE.match(clean[-1][1])
            if last:
                last_end = tc_to_ms(last.group(2)) / 1000
                if last_end > video_seconds + VIDEO_TOLERANCE_SECONDS:
                    errors.append(
                        f"最後一段字幕結束在 {last_end:.1f} 秒，影片只有 {video_seconds:.1f} 秒："
                        "字幕多半是對剪接前的原片轉錄的，請對剪好的影片重新轉錄")
                elif not intro_seconds and video_seconds - last_end > TAIL_WARN_SECONDS:   # 0 秒片頭等於沒有片頭
                    print(f"[WARN] 最後一段字幕在 {last_end:.1f} 秒結束，影片還有 {video_seconds - last_end:.1f} 秒："
                          "前面接了片頭的話，字幕要先用 shift_srt.py 往後移片頭的長度，再加 --intro 驗；"
                          "片尾本來就這麼長就不用管（這行不影響結果）")

    if errors:
        print("[FAIL] 驗證失敗：")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(f"[OK] 驗證通過：共 {len(clean)} 段，時間碼對齊，結構完整。")
    total_ms = tc_to_ms(TIMECODE_RE.match(clean[-1][1]).group(2))
    hh, rem = divmod(total_ms // 1000, 3600)
    mm, ss = divmod(rem, 60)
    print(f"     總時長：{hh:02d}:{mm:02d}:{ss:02d}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True, type=Path)
    ap.add_argument("--clean", required=True, type=Path)
    ap.add_argument("--video", type=Path,
                    help="字幕要配的成片（或轉錄用的同一支音訊）；給了就檢查最後一段字幕沒有超出影片長度")
    ap.add_argument("--intro", type=seconds_argument, metavar="SECONDS",
                    help="成片前面接的片頭長度（秒）；給了就檢查第一段字幕不早於片頭結束")
    args = ap.parse_args()
    missing = [str(p) for p in (args.raw, args.clean) if not p.is_file()]
    if missing:
        print(f"[ERR] 找不到字幕檔：{'、'.join(missing)}", file=sys.stderr)
        sys.exit(2)
    sys.exit(validate(args.raw, args.clean, args.video, args.intro))
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_VALIDATE_SRT_PY_0A4B3A405E
chmod +x "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/validate_srt.py"

# video-processing-automation/scripts/whisperx_client.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/whisperx_client.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/whisperx_client.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_WHISPERX_CLIENT_PY_728AAE03EE'
"""faster_whisper.WhisperModel 的替身：聽寫交給共用 WhisperX runtime（whisperx-python），呼叫方式不變。

給「程式裡直接呼叫 faster-whisper 做檢查」的工具用（挑配音候選、讀音自審、唱詞核對）。這些工具跑在自己的 Python
環境，不必另裝 WhisperX；本檔只用標準函式庫，whisperx_worker.py 在 whisperx-python 裡常駐，模型只載入一次。

  from whisperx_client import WhisperXModel, WhisperXUnavailable
  segments, info = WhisperXModel(device="cpu").transcribe("a.wav", language="zh", beam_size=5)

和 faster-whisper 不同的地方：
- 回傳的 segments 是 list；segment 有 start、end、text、avg_logprob，word_timestamps=True 時有 words（start、end、word）。
- 沒有 Whisper 的逐字機率（word.probability）、no_speech_prob、compression_ratio。要用這些當門檻的工具不能換，
  讀取時會直接 AttributeError，不給假的值。
- vad_filter 預設 False，和 faster-whisper 一樣整段照聽；開了就用 faster-whisper 同一個 VAD 與 vad_parameters。
- 解碼固定溫度 0、每段不參考前文，所以 temperature、condition_on_previous_text 等參數收下但不影響結果。
WhisperX 沒裝、啟動失敗、單筆失敗，或 worker 回了格式不對的東西（不是 JSON、缺欄位，原因寫
whisperx-protocol-error: …）都丟 WhisperXUnavailable。檢查工具請用 WhisperXFirst：照全域順序，失敗就改用呼叫端
給的本機引擎（faster-whisper），並印出原因。這類工具常把「沒有聽寫結果」當成「沒有人聲」，不能只丟錯誤。
"""
from __future__ import annotations

import atexit
import itertools
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace

WORKER = Path(__file__).resolve().parent / "whisperx_worker.py"
PYTHON_FALLBACKS = (
    Path.home() / ".local" / "share" / "agent-tools" / "python-tools" / "bin" / "whisperx-python",
    Path.home() / ".codex" / "python-tools" / "bin" / "whisperx-python",
)


class WhisperXUnavailable(RuntimeError):
    """WhisperX 這次不能用；訊息就是要回報的原因。"""


def find_whisperx_python() -> str | None:
    found = os.environ.get("WHISPERX_PYTHON") or shutil.which("whisperx-python")
    if found:
        return found
    return next((str(p) for p in PYTHON_FALLBACKS if p.is_file() and os.access(p, os.X_OK)), None)


def clean_env() -> dict[str, str]:
    """呼叫端的 Python 設定（PYTHONPATH 上的 sitecustomize、venv）不能帶進 WhisperX 的環境。"""
    drop = {"PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "MEDIA_KIT_FILM_MAC", "PYTORCH_ENABLE_MPS_FALLBACK"}
    return {k: v for k, v in os.environ.items() if k not in drop}


class _Worker:
    def __init__(self, model: str, device: str, command: list[str] | None = None):
        if command is None:
            python = find_whisperx_python()
            if python is None:
                raise WhisperXUnavailable("whisperx-runtime-missing-run-install_whisperx.sh")
            command = [python, str(WORKER), "--model", model, "--device", device]
        self.ids = itertools.count(1)
        self.log = tempfile.TemporaryFile(mode="w+", encoding="utf-8", errors="replace")
        try:
            self.process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.log,
                                            text=True, encoding="utf-8", env=clean_env())
        except OSError as exc:
            raise WhisperXUnavailable(f"whisperx-start-failed: {exc}") from None
        atexit.register(self.close)
        try:
            hello = self._read()
        except WhisperXUnavailable:
            self.close()
            raise
        if not hello.get("ready"):
            self.close()
            raise WhisperXUnavailable(f"whisperx-load-failed: {hello.get('error')}")
        self.device, self.version = hello.get("device"), hello.get("version")

    def protocol_error(self, detail: str) -> WhisperXUnavailable:
        """worker 回的東西讀不懂：關掉它（下一次 WhisperXModel 會重開一支），交給呼叫端改用本機引擎。"""
        self.close()
        return WhisperXUnavailable(f"whisperx-protocol-error: {detail}")

    def _read(self) -> dict:
        line = self.process.stdout.readline()
        if line:
            try:
                answer = json.loads(line)
            except ValueError:
                raise self.protocol_error(f"not JSON: {line.strip()[:200]}") from None
            if not isinstance(answer, dict):
                raise self.protocol_error(f"expected a JSON object, got {type(answer).__name__}")
            return answer
        code = self.process.wait()
        self.log.seek(0)
        tail = [l.strip() for l in self.log.read().splitlines() if l.strip()][-1:]
        raise WhisperXUnavailable(f"whisperx-worker-exit-{code}: {tail[0][:300] if tail else 'no message'}")

    def ask(self, request: dict) -> dict:
        request = {"id": next(self.ids), **request}
        if self.process.stdin.closed:   # 已經被關掉（協定錯誤或改用本機引擎）：不能再寫
            raise WhisperXUnavailable("whisperx-worker-closed")
        try:
            self.process.stdin.write(json.dumps(request, ensure_ascii=False) + "\n")
            self.process.stdin.flush()
        except (BrokenPipeError, OSError):
            return self._read()   # 程式已經結束：_read 會帶出原因
        answer = self._read()
        if answer.get("id") != request["id"]:
            # 回覆和請求對不上：之後每一筆都會錯位，關掉這支 worker、下次重開（第三輪審查第 8 條）
            raise self.protocol_error("worker-out-of-step")
        if "error" in answer:
            raise WhisperXUnavailable(f"whisperx-transcribe-failed: {answer['error']}")
        return answer

    def close(self) -> None:
        if self.process.poll() is None:
            try:
                self.process.stdin.close()
                self.process.wait(timeout=10)
            except (OSError, subprocess.TimeoutExpired):
                self.process.kill()


_workers: dict[tuple[str, str], _Worker] = {}


class WhisperXModel:
    """建立時就啟動 WhisperX（同一個程序裡相同設定共用一支）；不能用就丟 WhisperXUnavailable。"""

    def __init__(self, model: str = "large-v3-turbo", device: str = "auto", **_ignored):
        key = (model, device)
        if key not in _workers or _workers[key].process.poll() is not None:
            _workers[key] = _Worker(model, device)
        self._worker = _workers[key]
        self.device, self.version = self._worker.device, self._worker.version

    def transcribe(self, audio, language: str | None = None, *, beam_size: int = 5, initial_prompt: str | None = None,
                   vad_filter: bool = False, vad_parameters: dict | None = None, word_timestamps: bool = False, **_ignored):
        request = {"language": language, "beam_size": beam_size, "initial_prompt": initial_prompt,
                   "vad": bool(vad_filter), "vad_parameters": vad_parameters or {}, "words": bool(word_timestamps)}
        if isinstance(audio, (str, os.PathLike)):
            answer = self._worker.ask({**request, "audio": os.path.abspath(os.fspath(audio))})
        else:   # 16 kHz 單聲道的 numpy 陣列
            import numpy as np

            handle, name = tempfile.mkstemp(suffix=".f32")
            os.close(handle)
            try:
                np.asarray(audio, dtype=np.float32).tofile(name)
                answer = self._worker.ask({**request, "pcm": name})
            finally:
                os.unlink(name)
        try:
            segments = []
            for row in answer["segments"]:
                words = [SimpleNamespace(**w) for w in row.pop("words")] if "words" in row else None
                segments.append(SimpleNamespace(**row, words=words))
        except (KeyError, TypeError, ValueError, AttributeError) as exc:
            # 缺 segments、segment 不是物件、words 形狀不對：當成 WhisperX 這次不能用，不讓上游工具當掉
            raise self._worker.protocol_error(f"{type(exc).__name__}: {exc}") from None
        # WhisperX 不給語言把握度：留 None，不給假的值
        return segments, SimpleNamespace(language=answer.get("language"), language_probability=None,
                                         duration=answer.get("duration") or 0.0)


class WhisperXFirst:
    """WhisperX 優先；不能用時改用 local()（回傳 faster-whisper 模型的函式），這個程序之後都用它。

    engine_report() 給要寫紀錄的工具用；第一次聽寫與改用本機時各印一行 `[asr] …`。"""

    def __init__(self, local, device: str = "auto", note=None):
        self._local_factory, self._local, self._device = local, None, device
        self._note = note or (lambda text: print(text, file=sys.stderr, flush=True))   # 不混進工具自己的 stdout
        self._whisperx, self.reason = None, None
        self.counts = {"whisperx": 0, "faster-whisper": 0}

    def transcribe(self, audio, language=None, **options):
        if self.reason is None:
            try:
                if self._whisperx is None:
                    self._whisperx = WhisperXModel(device=self._device)
                    self._note(f"[asr] engine=whisperx version={self._whisperx.version} device={self._whisperx.device}")
                answer = self._whisperx.transcribe(audio, language, **options)
                self.counts["whisperx"] += 1
                return answer
            except WhisperXUnavailable as exc:
                self.reason = str(exc)
                self._note(f"[asr] fallback=faster-whisper reason={self.reason}")
                if self._whisperx is not None:
                    # 之後都用本機引擎：關掉 WhisperX worker，不讓兩個模型同時佔記憶體（第三輪審查第 9 條）
                    self._whisperx._worker.close()
        if self._local is None:
            self._local = self._local_factory()
        self.counts["faster-whisper"] += 1
        return self._local.transcribe(audio, language=language, **options)

    def engine_report(self) -> dict:
        used = [name for name, count in self.counts.items() if count]
        return {"engine": "+".join(used) or "none", "counts": dict(self.counts), "whisperx_failure": self.reason}
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_WHISPERX_CLIENT_PY_728AAE03EE

# video-processing-automation/scripts/whisperx_worker.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/whisperx_worker.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/whisperx_worker.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_WHISPERX_WORKER_PY_CC0C4BCAFB'
#!/usr/bin/env python3
"""常駐的 WhisperX 聽寫程式：模型只載入一次，逐筆處理短音檔。由 whisperx_client.py 啟動，不直接用。

  whisperx-python whisperx_worker.py [--model large-v3-turbo] [--device auto|cpu|mps|cuda]

stdin 一行一個 JSON 請求，stdout 一行一個 JSON 回應（WhisperX 自己印到 stdout 的訊息一律改到 stderr）：
  請求 {"id", "audio": 檔案路徑 | "pcm": 16 kHz 單聲道 float32 原始檔, "language", "initial_prompt",
        "beam_size", "vad": bool, "vad_parameters": {…}, "words": bool}
  回應 {"id", "segments": [{"start", "end", "text", "avg_logprob", "words"?}], "language", "duration"} 或 {"id", "error"}
  載入完成時先送 {"ready": true, "device", "compute_type", "version"}；載入失敗送 {"ready": false, "error"}。

vad 是 false 時不做語音偵測，整段照聽（WhisperX 每次最多 30 秒，較長的在最安靜的地方切開）。上游的挑音、讀音檢查
和唱詞聽寫都是這樣呼叫 faster-whisper 的；開著 VAD 會把歌聲或很輕的字濾掉。
vad 是 true 時用 faster-whisper 的 Silero VAD 與呼叫端的 vad_parameters，不用 WhisperX 內建的 pyannote VAD：後者會把純配樂
當成有人聲、聽出「作詞作曲」這類字，起訖又貼著語音。做片流程拿這個起訖裁台詞，開頭照 VAD 的留白，結尾只多留 0.1 秒。
words 的時間來自 wav2vec2 對齊，只有起訖，沒有 Whisper 的逐字機率；最後一個字的結束時間常比實際收音早，不要拿來裁尾巴。
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import os
import sys

import transcribe_whisperx as shared

SAMPLE_RATE = 16000
MAX_CHUNK = 28.0      # Whisper 一次看 30 秒，留一點餘裕
SEARCH_BACK = 5.0     # 在每段最後這幾秒裡找最安靜的地方切
TAIL_PAD = 0.1        # 開 VAD 時，回報的結束時間比語音多留這麼多（VAD 自己的 0.4 秒只給聽寫用）


def quiet_cuts(audio, max_chunk: float = MAX_CHUNK, search_back: float = SEARCH_BACK) -> list[tuple[float, float]]:
    """整段切成不超過 max_chunk 秒的區間，切點挑最後 search_back 秒裡最安靜的 50 毫秒。"""
    import numpy as np

    total, start, spans = len(audio) / SAMPLE_RATE, 0.0, []
    frame = int(0.05 * SAMPLE_RATE)
    while total - start > max_chunk:
        low = int((start + max_chunk - search_back) * SAMPLE_RATE)
        high = int((start + max_chunk) * SAMPLE_RATE)
        frames = audio[low:high][: (high - low) // frame * frame].reshape(-1, frame)
        cut = (low + (int(np.argmin((frames ** 2).mean(axis=1))) + 0.5) * frame) / SAMPLE_RATE
        spans.append((round(start, 3), round(cut, 3)))
        start = cut
    spans.append((round(start, 3), round(total, 3)))
    return spans


def trim_tail(end: float, total: float, pad_ms: float, keep: float = TAIL_PAD) -> float:
    """把 VAD 加在語音後面的留白縮成 keep 秒。語音一路到檔尾時不縮。"""
    pad = pad_ms / 1000
    return end if end >= total - 1e-3 else round(end - max(0.0, pad - keep), 3)


def silero_vad():
    """faster-whisper 的 VAD，包成 WhisperX 收的樣子；options 每筆請求前由 Engine 設定。"""
    from faster_whisper.vad import VadOptions, get_speech_timestamps
    from whisperx.diarize import Segment
    from whisperx.vads.vad import Vad

    class Silero(Vad):
        def __init__(self):
            super().__init__(0.5)
            self.options = VadOptions()

        def set(self, parameters: dict | None) -> None:
            self.options = VadOptions(**{"max_speech_duration_s": MAX_CHUNK, **(parameters or {})})

        @staticmethod
        def preprocess_audio(audio):
            return audio

        @staticmethod
        def merge_chunks(segments, chunk_size, onset=None, offset=None):
            return Vad.merge_chunks(segments, chunk_size, onset, offset) if segments else []

        def __call__(self, audio, **kwargs):
            return [Segment(t["start"] / SAMPLE_RATE, t["end"] / SAMPLE_RATE, "UNKNOWN")
                    for t in get_speech_timestamps(audio["waveform"], self.options)]

    return Silero()


def full_clip_vad():
    """不偵測語音、整段都算有聲的 VAD。"""
    from whisperx.diarize import Segment
    from whisperx.vads.vad import Vad

    class FullClip(Vad):
        def __init__(self):
            super().__init__(0.5)

        @staticmethod
        def preprocess_audio(audio):
            return audio

        @staticmethod
        def merge_chunks(segments, chunk_size, onset=None, offset=None):
            return [{"start": s.start, "end": s.end, "segments": [(s.start, s.end)]} for s in segments]

        def __call__(self, audio, **kwargs):
            return [Segment(a, b, "UNKNOWN") for a, b in quiet_cuts(audio["waveform"])]

    return FullClip()


class Engine:
    def __init__(self, model: str, device: str):
        import whisperx

        self.whisperx = whisperx
        self.aligners: dict[str, tuple] = {}
        self.device = pick_device(device)
        try:
            self._load(model)
        except Exception as exc:  # noqa: BLE001
            if self.device == "cpu" or device != "auto":
                raise
            print(f"[WARN] WhisperX 在 {self.device} 載入失敗（{type(exc).__name__}），改用 cpu", file=sys.stderr)
            self.device = "cpu"
            self._load(model)
        self.speech_vad, self.full_vad = silero_vad(), full_clip_vad()

    def _load(self, model: str) -> None:
        self.compute_type = "int8" if self.device == "cpu" else "float16"
        self.pipeline = self.whisperx.load_model(model, device=self.device, compute_type=self.compute_type)

    def transcribe(self, request: dict) -> dict:
        import numpy as np

        audio = (np.fromfile(request["pcm"], dtype=np.float32) if request.get("pcm")
                 else self.whisperx.load_audio(request["audio"]))
        duration = round(len(audio) / SAMPLE_RATE, 3)
        if len(audio) < SAMPLE_RATE // 20:
            return {"segments": [], "language": request.get("language"), "duration": duration}
        pipeline = self.pipeline
        pipeline.vad_model = self.speech_vad if request.get("vad") else self.full_vad
        if request.get("vad"):
            self.speech_vad.set(request.get("vad_parameters"))
        pipeline.options = dataclasses.replace(pipeline.options, initial_prompt=request.get("initial_prompt") or None,
                                               beam_size=int(request.get("beam_size") or 5))
        result = pipeline.transcribe(audio, batch_size=8, language=request.get("language") or None)
        language, segments = result["language"], result["segments"]
        rows = [{"start": s["start"], "end": s["end"], "text": s["text"], "avg_logprob": shared.to_float(s.get("avg_logprob"))}
                for s in segments]
        if request.get("words") and segments:
            rows = self._with_words(segments, language, audio)
        elif request.get("vad"):
            for row in rows:
                row["end"] = max(row["start"], trim_tail(row["end"], duration, self.speech_vad.options.speech_pad_ms))
        return {"segments": rows, "language": language, "duration": duration}

    def _with_words(self, segments, language: str, audio) -> list[dict]:
        device = self.device
        if language not in self.aligners:
            self.aligners[language] = self.whisperx.load_align_model(language_code=language, device=device)
        model, metadata = self.aligners[language]
        aligned = self.whisperx.align(segments, model, metadata, audio, device, return_char_alignments=False)
        rows = []
        for seg in aligned["segments"]:
            start = shared.to_float(seg.get("start")) or 0.0
            end = shared.to_float(seg.get("end"))
            end = start if end is None else end
            words = shared.fill_missing_times(shared.rebuild_words(seg["text"], seg.get("words") or [], language), start, end)
            rows.append({"start": start, "end": end, "text": seg["text"],
                         "avg_logprob": shared.to_float(seg.get("avg_logprob")), "words": words})
        return rows


def pick_device(requested: str) -> str:
    if requested != "auto":
        return requested
    import torch

    return "cuda" if torch.cuda.is_available() else shared.pick_device("auto")


def serve(engine, requests, send) -> None:
    for line in requests:
        if not line.strip():
            continue
        request = json.loads(line)
        try:
            send({"id": request.get("id"), **engine.transcribe(request)})
        except Exception as exc:  # noqa: BLE001  一筆失敗不影響下一筆，由呼叫端決定怎麼辦
            send({"id": request.get("id"), "error": f"{type(exc).__name__}: {exc}"})


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", default=shared.MODEL)
    parser.add_argument("--device", choices=("auto", "cpu", "mps", "cuda"), default="auto")
    args = parser.parse_args()

    protocol = os.fdopen(os.dup(1), "w", encoding="utf-8")
    os.dup2(2, 1)   # WhisperX、Lightning 會印到 stdout，不能混進協定
    sys.stdout = sys.stderr

    def send(payload: dict) -> None:
        protocol.write(json.dumps(payload, ensure_ascii=False) + "\n")
        protocol.flush()

    shared.quiet_known_noise()
    os.environ.setdefault("PYANNOTE_METRICS_ENABLED", "0")
    shared.use_cache_when_offline()
    try:
        engine = Engine(args.model, args.device)
    except Exception as exc:  # noqa: BLE001
        send({"ready": False, "error": f"{type(exc).__name__}: {exc}"})
        return 1
    send({"ready": True, "device": engine.device, "compute_type": engine.compute_type,
          "version": shared.whisperx_version()})
    sys.stdin.reconfigure(encoding="utf-8")
    serve(engine, sys.stdin, send)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_SCRIPTS_WHISPERX_WORKER_PY_CC0C4BCAFB

# video-processing-automation/tests/test_edit_plan_review.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_edit_plan_review.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_edit_plan_review.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_EDIT_PLAN_REVIEW_PY_E883A53DFE'
"""剪輯清單與回饋頁的測試：欄位檢查、依目標排段、產生頁面、套回回饋檔、拒絕不合格的回饋檔。"""

import contextlib
import copy
import io
import json
import os
from pathlib import Path
from shutil import which
from tempfile import TemporaryDirectory
import re
import subprocess
import sys
import unittest
from unittest import mock
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import clip_cut
import edit_plan
import plan_review

HAS_FFMPEG = bool(which("ffmpeg") and which("ffprobe"))


def sample_plan():
    return {
        "format": "edit-plan/1",
        "title": "範例",
        "video_seconds": 60,
        "target_seconds": 12,
        "limit_seconds": 30,
        "play_order": "timeline",
        "clips": [
            {"key": "open", "start": "00:00:02.000", "end": "00:00:05.000", "weight": 5, "locked": True, "text": "開場"},
            {"key": "mid-a", "start": 8, "end": 13, "weight": 3, "text": "第一段"},
            {"key": "mid-b", "start": 15, "end": 21, "weight": 2, "text": "第二段"},
            {"key": "mid-c", "start": "22", "end": "0:26", "weight": 4, "text": "第三段"},
            {"key": "end", "start": 30, "end": 34, "weight": 5, "text": "收尾"},
            {"key": "extra", "start": 40, "end": 43, "weight": 1, "keep": False, "text": "備用"},
        ],
    }


def run_cli(module, argv):
    out, err = io.StringIO(), io.StringIO()
    with mock.patch.object(sys, "argv", [module.__name__, *map(str, argv)]), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = module.main()
        except SystemExit as stop:      # argparse 擋下參數時直接結束
            code = stop.code
    return code, out.getvalue(), err.getvalue()


class PlanChecks(unittest.TestCase):
    def problems(self, change, video_seconds=None):
        plan = sample_plan()
        change(plan)
        return edit_plan.find_problems(plan, video_seconds)

    def test_sample_plan_passes_and_reports_kept_length(self):
        plan = sample_plan()
        self.assertEqual(edit_plan.find_problems(plan), [])
        self.assertAlmostEqual(edit_plan.kept_seconds(plan), 22.0)
        self.assertEqual([clip["key"] for clip in edit_plan.kept_clips(plan)],
                         ["open", "mid-a", "mid-b", "mid-c", "end"])

    def test_time_accepts_numbers_and_clock_strings(self):
        self.assertEqual(edit_plan.to_seconds("01:02:03.5"), 3723.5)
        self.assertEqual(edit_plan.to_seconds("1:30"), 90)
        self.assertEqual(edit_plan.to_seconds(7), 7.0)
        self.assertEqual(edit_plan.to_clock(3723.5), "01:02:03.500")
        for bad in ("", "a:b", -1, True, None, float("nan")):
            with self.assertRaises(ValueError):
                edit_plan.to_seconds(bad)

    def test_overlap_is_reported_even_for_a_dropped_clip(self):
        found = self.problems(lambda plan: plan["clips"][5].update(start=33, end=36))
        self.assertTrue(any("重疊" in item for item in found), found)

    def test_clip_past_the_end_of_the_video_is_reported(self):
        found = self.problems(lambda plan: None, video_seconds=32.0)
        self.assertTrue(any("超出片長" in item and "end" in item for item in found), found)

    def test_timeline_order_requires_ascending_starts(self):
        def swap(plan):
            plan["clips"][1], plan["clips"][2] = plan["clips"][2], plan["clips"][1]
        self.assertTrue(any("由早到晚" in item for item in self.problems(swap)))

        def swap_listed(plan):
            swap(plan)
            plan["play_order"] = "listed"
        self.assertEqual(self.problems(swap_listed), [])

    def test_field_mistakes_are_all_listed(self):
        def break_it(plan):
            plan["format"] = "other"
            plan["clips"][0]["key"] = "mid-a"
            plan["clips"][2]["weight"] = 9
            plan["clips"][3]["end"] = 21
            plan["clips"][4]["keep"] = "yes"
        found = self.problems(break_it)
        text = "\n".join(found)
        for expected in ("format", "key 重複", "weight", "沒有比 start 晚", "keep"):
            self.assertIn(expected, text)

    def test_plan_without_any_kept_clip_is_rejected(self):
        def drop_all(plan):
            for clip in plan["clips"]:
                clip["keep"] = False
        self.assertTrue(any("沒有任何片段" in item for item in self.problems(drop_all)))

    def test_listed_order_is_kept_for_cutting(self):
        plan = sample_plan()
        plan["play_order"] = "listed"
        plan["clips"].insert(0, plan["clips"].pop(4))
        segments, keep_order = edit_plan.cut_arguments(plan)
        self.assertTrue(keep_order)
        self.assertTrue(segments.startswith("00:00:30.000-00:00:34.000,00:00:02.000-00:00:05.000"))


class FitToTarget(unittest.TestCase):
    def test_lowest_weight_goes_first_until_under_target(self):
        plan = sample_plan()
        result, removed, reached = edit_plan.fit_to_target(plan)
        self.assertTrue(reached)
        self.assertEqual([clip["key"] for clip in removed], ["mid-b", "mid-a"])
        self.assertLessEqual(edit_plan.kept_seconds(result), 12.0)
        self.assertEqual(result["clips"][2]["dropped_by"], "fit")
        self.assertTrue(plan["clips"][2].get("keep", True), "原清單不可被改動")

    def test_plan_already_short_enough_is_untouched(self):
        result, removed, reached = edit_plan.fit_to_target(sample_plan(), 30)
        self.assertTrue(reached)
        self.assertEqual(removed, [])
        self.assertEqual(result, sample_plan())

    def test_same_weight_prefers_the_single_clip_that_is_enough(self):
        plan = sample_plan()
        for clip in plan["clips"][1:4]:
            clip["weight"] = 2
        result, removed, _ = edit_plan.fit_to_target(plan, 18)   # 22 秒要少 4 秒：4 秒那段剛好夠
        self.assertEqual([clip["key"] for clip in removed], ["mid-c"])
        self.assertAlmostEqual(edit_plan.kept_seconds(result), 18.0)

    def test_locked_clips_are_never_removed(self):
        plan = sample_plan()
        for clip in plan["clips"]:
            clip["locked"] = clip["key"] in ("open", "end", "mid-c")
        result, removed, reached = edit_plan.fit_to_target(plan, 5)
        self.assertFalse(reached)
        self.assertEqual({clip["key"] for clip in removed}, {"mid-a", "mid-b"})
        self.assertEqual([clip["key"] for clip in edit_plan.kept_clips(result)], ["open", "mid-c", "end"])

    def test_cli_writes_new_file_and_signals_unreachable_target(self):
        with TemporaryDirectory() as directory:
            source, output = Path(directory) / "edit-plan.json", Path(directory) / "fit.json"
            edit_plan.save(sample_plan(), source)
            code, out, _ = run_cli(edit_plan, ["fit", source, "--out", output])
            self.assertEqual(code, 0)
            self.assertIn("拿掉 mid-b", out)
            self.assertEqual(edit_plan.find_problems(edit_plan.load(output)), [])
            code, _, err = run_cli(edit_plan, ["fit", source, "--target", "1", "--out", output])
            self.assertEqual(code, edit_plan.EXIT_CANNOT_FIT)
            self.assertIn("鎖定", err)
            code, _, _ = run_cli(edit_plan, ["fit", source, "--out", source])
            self.assertEqual(code, edit_plan.EXIT_USAGE)

    def test_cli_check_fails_on_bad_plan(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "edit-plan.json"
            plan = sample_plan()
            plan["clips"][1]["end"] = 16
            edit_plan.save(plan, source)
            code, _, err = run_cli(edit_plan, ["check", source])
            self.assertEqual(code, edit_plan.EXIT_INVALID)
            self.assertIn("重疊", err)
            source.write_text("{not json", encoding="utf-8")
            self.assertEqual(run_cli(edit_plan, ["check", source])[0], edit_plan.EXIT_INVALID)


class ReviewPage(unittest.TestCase):
    def test_page_is_self_contained_and_has_no_editable_regions(self):
        page = plan_review.render_page(sample_plan())
        self.assertNotIn("contenteditable", page.lower())
        self.assertIsNone(re.search(r"(?:src|href)\s*=\s*[\"\'](?!data:)", page), "頁面不可引用外部檔案")
        self.assertIsNone(re.search(r"https?://|@import|url\(", page))
        self.assertIn("default-src 'none'", page)
        self.assertNotIn("fetch(", page)
        self.assertNotIn("XMLHttpRequest", page)

    def test_embedded_data_round_trips_and_matches_the_plan(self):
        plan = sample_plan()
        page = plan_review.render_page(plan, {"open": "data:image/jpeg;base64,AAAA"})
        raw = re.search(r'<script id="plan-data" type="application/json">(.*?)</script>', page, re.S).group(1)
        data = json.loads(raw)
        self.assertEqual(data["digest"], edit_plan.digest(plan))
        self.assertEqual([clip["key"] for clip in data["clips"]], [clip["key"] for clip in plan["clips"]])
        self.assertEqual(data["clips"][0]["thumb"], "data:image/jpeg;base64,AAAA")
        self.assertFalse(data["clips"][5]["kept"])

    def test_markup_in_plan_text_cannot_break_out_of_the_page(self):
        plan = sample_plan()
        plan["title"] = "<script>alert(1)</script>"
        plan["clips"][0]["text"] = "</script><img src=x onerror=alert(1)>"
        page = plan_review.render_page(plan)
        self.assertEqual(page.count("<script"), 2)
        self.assertEqual(page.count("</script>"), 2)
        self.assertNotIn("<img", page)

    def test_invalid_plan_gets_no_page(self):
        plan = sample_plan()
        plan["clips"][1]["end"] = 16
        with self.assertRaises(edit_plan.PlanError):
            plan_review.render_page(plan)

    @unittest.skipUnless(HAS_FFMPEG, "需要本機 FFmpeg")
    def test_cli_embeds_one_frame_per_clip(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            video, source, output = folder / "v.mp4", folder / "edit-plan.json", folder / "review.html"
            subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
                            "-i", "testsrc2=size=160x90:rate=12:duration=4", str(video)], check=True)
            plan = sample_plan()
            plan["video_seconds"] = 4
            plan["clips"] = [{"key": "a", "start": 0.5, "end": 1.5}, {"key": "b", "start": 2, "end": 3.5}]
            edit_plan.save(plan, source)
            code, out, _ = run_cli(plan_review, ["page", source, "--out", output, "--video", video])
            self.assertEqual(code, 0)
            self.assertIn("2 張畫面", out)
            self.assertEqual(output.read_text(encoding="utf-8").count("data:image/jpeg;base64,"), 2)


class ApplyFeedback(unittest.TestCase):
    def feedback(self, plan, **verdicts):
        decisions = []
        for clip in plan["clips"]:
            default = "keep" if edit_plan.is_kept(clip) else "leave"
            decisions.append({"key": clip["key"], "verdict": verdicts.get(clip["key"].replace("-", "_"), default),
                              "comment": ""})
        return {"format": "edit-feedback/1", "plan_digest": edit_plan.digest(plan),
                "decisions": decisions, "general_comment": ""}

    def test_drop_restore_and_comments_are_applied(self):
        plan = sample_plan()
        feedback = self.feedback(plan, mid_b="drop", extra="restore")
        feedback["decisions"][1]["comment"] = "  從第二句開始  "
        feedback["general_comment"] = "再短一點"
        result, summary = plan_review.apply_feedback(plan, feedback)
        by_key = {clip["key"]: clip for clip in result["clips"]}
        self.assertFalse(by_key["mid-b"]["keep"])
        self.assertEqual(by_key["mid-b"]["dropped_by"], "review")
        self.assertTrue(by_key["extra"]["keep"])
        self.assertEqual(by_key["mid-a"]["review_comment"], "從第二句開始")
        self.assertEqual(result["review_comment"], "再短一點")
        self.assertEqual(summary["dropped"], ["mid-b"])
        self.assertEqual(summary["restored"], ["extra"])
        self.assertEqual(len(summary["comments"]), 2)
        self.assertEqual(plan, sample_plan(), "原清單不可被改動")

    def test_restoring_a_fit_dropped_clip_clears_the_marker(self):
        fitted, _, _ = edit_plan.fit_to_target(sample_plan())
        result, _ = plan_review.apply_feedback(fitted, self.feedback(fitted, mid_a="restore"))
        clip = result["clips"][1]
        self.assertTrue(clip["keep"])
        self.assertNotIn("dropped_by", clip)

    def test_partial_feedback_leaves_other_clips_alone(self):
        plan = sample_plan()
        feedback = self.feedback(plan, mid_c="drop")
        feedback["decisions"] = [item for item in feedback["decisions"] if item["key"] == "mid-c"]
        result, summary = plan_review.apply_feedback(plan, feedback)
        self.assertEqual(len(edit_plan.kept_clips(result)), 4)
        self.assertEqual(len(summary["unanswered"]), 5)

    def rejected(self, change):
        plan = sample_plan()
        feedback = self.feedback(plan)
        change(feedback)
        with self.assertRaises(plan_review.FeedbackError) as caught:
            plan_review.apply_feedback(plan, feedback)
        return "\n".join(caught.exception.problems)

    def test_invalid_feedback_files_are_rejected(self):
        self.assertIn("format", self.rejected(lambda f: f.update(format="x")))
        self.assertIn("plan_digest", self.rejected(lambda f: f.update(plan_digest="0" * 16)))
        self.assertIn("decisions", self.rejected(lambda f: f.update(decisions="all")))
        self.assertIn("不在清單裡", self.rejected(lambda f: f["decisions"][0].update(key="nope")))
        self.assertIn("兩筆", self.rejected(lambda f: f["decisions"].append(copy.deepcopy(f["decisions"][0]))))
        self.assertIn("verdict", self.rejected(lambda f: f["decisions"][0].update(verdict="maybe")))
        self.assertIn("verdict", self.rejected(lambda f: f["decisions"][0].update(verdict="restore")))
        self.assertIn("verdict", self.rejected(lambda f: f["decisions"][5].update(verdict="drop")))
        self.assertIn("comment", self.rejected(lambda f: f["decisions"][0].update(comment="長" * 2001)))
        self.assertIn("comment", self.rejected(lambda f: f["decisions"][0].update(comment=["x"])))
        self.assertIn("general_comment", self.rejected(lambda f: f.update(general_comment=5)))

    def test_feedback_that_removes_every_clip_is_rejected(self):
        def drop_all(feedback):
            for item in feedback["decisions"][:5]:
                item["verdict"] = "drop"
        self.assertIn("至少保留一段", self.rejected(drop_all))

    def test_stale_feedback_is_rejected_after_the_plan_changes(self):
        plan = sample_plan()
        feedback = self.feedback(plan)
        plan["clips"][1]["end"] = 12.5
        with self.assertRaises(plan_review.FeedbackError):
            plan_review.apply_feedback(plan, feedback)

    def test_cli_refuses_bad_feedback_without_writing(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            source, answers, output = folder / "edit-plan.json", folder / "edit-feedback.json", folder / "next.json"
            plan = sample_plan()
            edit_plan.save(plan, source)
            answers.write_text("[1, 2]", encoding="utf-8")
            code, _, err = run_cli(plan_review, ["apply", source, answers, "--out", output])
            self.assertEqual(code, plan_review.EXIT_INVALID)
            self.assertFalse(output.exists())
            self.assertIn("沒有寫檔", err)
            answers.write_text("{broken", encoding="utf-8")
            self.assertEqual(run_cli(plan_review, ["apply", source, answers, "--out", output])[0],
                             plan_review.EXIT_INVALID)
            answers.write_text(json.dumps(self.feedback(plan, mid_a="drop")), encoding="utf-8")
            code, out, _ = run_cli(plan_review, ["apply", source, answers, "--out", output])
            self.assertEqual(code, 0)
            self.assertIn("拿掉 1 段：mid-a", out)
            self.assertFalse(edit_plan.load(output)["clips"][1]["keep"])
            self.assertEqual(run_cli(plan_review, ["apply", source, answers, "--out", source])[0],
                             plan_review.EXIT_USAGE)


def case_insensitive(folder: Path) -> bool:
    probe = folder / "case-probe.txt"
    probe.write_text("x", encoding="utf-8")
    return (folder / "CASE-PROBE.TXT").exists()


class OverwriteGuards(unittest.TestCase):
    """M-1、M-2：--out 不可以蓋掉輸入檔，檔名只差大小寫也認得出來。"""

    def setUp(self):
        self.directory = TemporaryDirectory()
        self.folder = Path(self.directory.name)
        self.addCleanup(self.directory.cleanup)
        self.source = self.folder / "base.json"
        edit_plan.save(sample_plan(), self.source)
        self.before = self.source.read_bytes()

    def test_page_refuses_to_write_over_the_plan_or_the_video(self):
        code, _, err = run_cli(plan_review, ["page", self.source, "--out", self.source])
        self.assertEqual(code, plan_review.EXIT_USAGE)
        self.assertIn("同一個檔", err)
        self.assertEqual(self.source.read_bytes(), self.before, "清單不可被蓋成 HTML")
        video = self.folder / "v.mp4"
        video.write_bytes(b"not really a video")
        code, _, _ = run_cli(plan_review, ["page", self.source, "--video", video, "--out", video])
        self.assertEqual(code, plan_review.EXIT_USAGE)
        self.assertEqual(video.read_bytes(), b"not really a video")

    def test_same_file_sees_through_hard_links(self):
        twin = self.folder / "twin.json"
        try:
            os.link(self.source, twin)  # Path.hardlink_to 要 3.10 才有
        except (OSError, NotImplementedError):
            self.skipTest("這個檔案系統不能建硬連結")
        self.assertTrue(edit_plan.same_file(twin, self.source))
        self.assertFalse(edit_plan.same_file(self.folder / "new.json", self.source))
        self.assertEqual(run_cli(edit_plan, ["fit", self.source, "--out", twin])[0], edit_plan.EXIT_USAGE)
        self.assertEqual(run_cli(plan_review, ["page", self.source, "--out", twin])[0], plan_review.EXIT_USAGE)
        self.assertEqual(self.source.read_bytes(), self.before)

    def test_output_name_differing_only_in_case_is_refused_by_all_three_commands(self):
        if not case_insensitive(self.folder):
            self.skipTest("這個檔案系統分大小寫，BASE.JSON 是另一個檔")
        shouting = self.folder / "BASE.JSON"
        self.assertEqual(run_cli(edit_plan, ["fit", self.source, "--out", shouting])[0], edit_plan.EXIT_USAGE)
        self.assertEqual(run_cli(plan_review, ["page", self.source, "--out", shouting])[0],
                         plan_review.EXIT_USAGE)
        answers = self.folder / "answers.json"
        plan = sample_plan()
        answers.write_text(json.dumps({"format": "edit-feedback/1", "plan_digest": edit_plan.digest(plan),
                                       "decisions": [{"key": "mid-a", "verdict": "drop"}]}), encoding="utf-8")
        for target in (shouting, self.folder / "ANSWERS.JSON"):
            self.assertEqual(run_cli(plan_review, ["apply", self.source, answers, "--out", target])[0],
                             plan_review.EXIT_USAGE, target)
        self.assertEqual(self.source.read_bytes(), self.before)
        self.assertEqual(json.loads(answers.read_text(encoding="utf-8"))["format"], "edit-feedback/1")


class BadInputIsReportedNotCrashed(unittest.TestCase):
    """M-3：壞輸入只印一行錯誤，不噴 traceback；檔案問題是 2，清單內容問題是 1。"""

    def setUp(self):
        self.directory = TemporaryDirectory()
        self.folder = Path(self.directory.name)
        self.addCleanup(self.directory.cleanup)
        self.source = self.folder / "edit-plan.json"

    def write_plan(self, change):
        plan = sample_plan()
        change(plan)
        self.source.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")

    def test_huge_numbers_are_listed_as_plan_problems(self):
        with self.assertRaises(ValueError):
            edit_plan.to_seconds(10 ** 400)
        self.write_plan(lambda plan: plan["clips"][4].update(end=10 ** 400))
        code, _, err = run_cli(edit_plan, ["check", self.source])
        self.assertEqual(code, edit_plan.EXIT_INVALID)
        self.assertIn("片段 end", err)
        self.assertNotIn("Traceback", err)
        self.write_plan(lambda plan: plan.update(video_seconds=10 ** 400))
        code, _, err = run_cli(edit_plan, ["check", self.source])
        self.assertEqual(code, edit_plan.EXIT_INVALID)
        self.assertIn("video_seconds", err)
        self.assertEqual(run_cli(edit_plan, ["fit", self.source, "--out", self.folder / "o.json"])[0],
                         edit_plan.EXIT_INVALID)
        self.assertEqual(run_cli(plan_review, ["page", self.source, "--out", self.folder / "o.html"])[0],
                         plan_review.EXIT_INVALID)

    def test_check_with_missing_or_non_video_file_is_a_usage_error(self):
        self.write_plan(lambda plan: None)
        code, _, err = run_cli(edit_plan, ["check", self.source, "--video", self.folder / "none.mp4"])
        self.assertEqual(code, edit_plan.EXIT_USAGE)
        self.assertIn("找不到影片", err)
        if HAS_FFMPEG:
            fake = self.folder / "fake.mp4"
            fake.write_text("這不是影片", encoding="utf-8")
            code, _, err = run_cli(edit_plan, ["check", self.source, "--video", fake])
            self.assertEqual(code, edit_plan.EXIT_USAGE)
            self.assertIn("不是可讀的影片", err)
            self.assertEqual(len(err.strip().splitlines()), 1, err)

    def test_top_level_array_is_rejected_by_every_command(self):
        self.source.write_text("[1, 2, 3]", encoding="utf-8")
        for module, argv in ((edit_plan, ["check", self.source]),
                             (edit_plan, ["fit", self.source, "--out", self.folder / "o.json"]),
                             (edit_plan, ["args", self.source]),
                             (plan_review, ["page", self.source, "--out", self.folder / "o.html"])):
            code, _, err = run_cli(module, argv)
            self.assertEqual(code, 1, argv)
            self.assertIn("最外層必須是物件", err)
        self.assertFalse((self.folder / "o.json").exists())

    def test_files_that_are_not_utf8_are_usage_errors(self):
        self.source.write_bytes("{\"format\": \"剪輯\"}".encode("big5"))
        for module, argv in ((edit_plan, ["check", self.source]),
                             (plan_review, ["page", self.source, "--out", self.folder / "o.html"])):
            code, _, err = run_cli(module, argv)
            self.assertEqual(code, 2, argv)
            self.assertIn("不是 UTF-8", err)
        with self.assertRaises(SystemExit) as caught, contextlib.redirect_stderr(io.StringIO()) as err:
            clip_cut.segments_from_plan(self.source)
        self.assertEqual(caught.exception.code, 2)
        self.assertIn("不是 UTF-8", err.getvalue())
        self.write_plan(lambda plan: None)
        answers = self.folder / "edit-feedback.json"
        answers.write_bytes("{\"general_comment\": \"再短一點\"}".encode("big5"))
        code, _, err = run_cli(plan_review, ["apply", self.source, answers, "--out", self.folder / "o.json"])
        self.assertEqual(code, plan_review.EXIT_USAGE)
        self.assertIn("回饋檔", err)
        self.assertFalse((self.folder / "o.json").exists())

    def test_repeated_field_in_one_object_is_rejected(self):
        self.source.write_text('{"format": "edit-plan/1", "clips": [{"key": "a", "start": 0, "end": 5, '
                               '"end": 50}]}', encoding="utf-8")
        with self.assertRaises(edit_plan.PlanError) as caught:
            edit_plan.load(self.source)
        self.assertIn("重複的欄位：end", caught.exception.problems[0])
        self.assertEqual(run_cli(edit_plan, ["check", self.source])[0], edit_plan.EXIT_INVALID)
        answers = self.folder / "edit-feedback.json"
        answers.write_text('{"format": "edit-feedback/1", "format": "x"}', encoding="utf-8")
        self.write_plan(lambda plan: None)
        code, _, _ = run_cli(plan_review, ["apply", self.source, answers, "--out", self.folder / "o.json"])
        self.assertEqual(code, plan_review.EXIT_INVALID)


class TimeAndLengthRules(unittest.TestCase):
    def problems(self, change):
        plan = sample_plan()
        change(plan)
        return "\n".join(edit_plan.find_problems(plan))

    def test_clock_strings_are_matched_piece_by_piece(self):
        for bad in ("1:-30", "1_0:00", "1e3", "+5", "-0", "5..", ".", "1:2:3:4", "1::2", "0x10", "１２", "1 0",
                    ".5:30", "1.5:30"):
            with self.assertRaises(ValueError, msg=bad):
                edit_plan.to_seconds(bad)
        self.assertEqual(edit_plan.to_seconds("5."), 5.0)        # 省略小數或整數部分的舊寫法照收
        self.assertEqual(edit_plan.to_seconds(".5"), 0.5)
        self.assertEqual(edit_plan.to_seconds("1:.5"), 60.5)
        self.assertEqual(edit_plan.to_seconds(" 00:01:02,250 "), 62.25)
        self.assertEqual(edit_plan.to_seconds("90"), 90.0)

    def test_clip_ending_exactly_at_its_start_is_named_as_such(self):
        text = self.problems(lambda plan: plan["clips"][1].update(start=8, end=8))
        self.assertIn("片段 mid-a的 end 沒有比 start 晚", text)

    def test_clip_shorter_than_a_tenth_of_a_second_is_rejected(self):
        text = self.problems(lambda plan: plan["clips"][1].update(start=8, end=8.0003))
        self.assertIn("片段最短 0.1 秒", text)
        self.assertEqual(self.problems(lambda plan: plan["clips"][1].update(start=8, end=8.1)), "")
        with self.assertRaises(ValueError):
            clip_cut.parse_segments("20-20.0003")
        with self.assertRaises(ValueError), mock.patch.object(clip_cut.subprocess, "call") as ffmpeg:
            clip_cut.cut_video(Path("in.mp4"), [(20.0, 20.0003)], Path("out.mp4"))
        ffmpeg.assert_not_called()

    def test_limit_is_a_hard_stop_for_check_and_cutting_but_target_only_informs(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "edit-plan.json"
            plan = sample_plan()                      # 留 22 秒，目標 12、上限 30
            edit_plan.save(plan, source)
            code, out, _ = run_cli(edit_plan, ["check", source])
            self.assertEqual(code, 0)
            self.assertIn("超過目標", out)
            plan["limit_seconds"] = "00:20"
            edit_plan.save(plan, source)
            self.assertEqual(edit_plan.find_problems(plan), [], "fit 與回饋頁要讀得了超長的清單")
            code, _, err = run_cli(edit_plan, ["check", source])
            self.assertEqual(code, edit_plan.EXIT_INVALID)
            self.assertIn("limit_seconds", err)
            with self.assertRaises(SystemExit) as caught, contextlib.redirect_stderr(io.StringIO()):
                clip_cut.segments_from_plan(source)
            self.assertEqual(caught.exception.code, 1)
            self.assertEqual(run_cli(edit_plan, ["fit", source, "--out", Path(directory) / "fit.json"])[0], 0)

    def test_fit_that_cannot_reach_the_target_writes_nothing(self):
        with TemporaryDirectory() as directory:
            source, output = Path(directory) / "edit-plan.json", Path(directory) / "fit.json"
            edit_plan.save(sample_plan(), source)
            code, _, err = run_cli(edit_plan, ["fit", source, "--target", "1", "--out", output])
            self.assertEqual(code, edit_plan.EXIT_CANNOT_FIT)
            self.assertFalse(output.exists(), "回傳 3 時不可寫出 --out")
            self.assertIn("沒有寫出", err)
            self.assertEqual(run_cli(edit_plan, ["fit", source, "--target", "nan", "--out", output])[0],
                             edit_plan.EXIT_USAGE)


class ReviewPageDetails(unittest.TestCase):
    def payload(self, plan):
        page = plan_review.render_page(plan)
        raw = re.search(r'<script id="plan-data" type="application/json">(.*?)</script>', page, re.S).group(1)
        return page, json.loads(raw)

    def test_length_goals_written_as_text_reach_the_page_as_numbers(self):
        plan = sample_plan()
        plan["target_seconds"], plan["limit_seconds"] = "12", "00:20"
        _, data = self.payload(plan)
        self.assertEqual((data["target_seconds"], data["limit_seconds"]), (12.0, 20.0))
        self.assertIsInstance(data["limit_seconds"], float)
        del plan["target_seconds"], plan["limit_seconds"]
        _, data = self.payload(plan)
        self.assertEqual((data["target_seconds"], data["limit_seconds"]), (None, None))

    def test_charset_comes_before_the_title(self):
        page, _ = self.payload(sample_plan())
        self.assertLess(page.index('<meta charset="utf-8">'), page.index("<title>"))

    def test_long_unbroken_text_is_allowed_to_wrap_inside_the_card(self):
        self.assertIn("overflow-wrap:anywhere", plan_review.PAGE_STYLE)
        self.assertRegex(plan_review.PAGE_STYLE, r"\.clip>div\{[^}]*min-width:0")

    def test_page_will_not_export_an_empty_selection(self):
        script = plan_review.PAGE_SCRIPT
        guard = script.index("chosen().count === 0")
        self.assertLess(guard, script.index("link.click()"), "先擋空選擇，再下載")
        self.assertIn("沒有匯出", script)

    def test_choice_labels_use_this_skills_own_wording(self):
        script = plan_review.PAGE_SCRIPT
        for label in ("'保留'", "'這段不要'", "'維持不放'", "'放進成片'"):
            self.assertIn(label, script)
        for old in ("刪掉", "加回"):
            self.assertNotIn(old, script)


class OverallAdvice(unittest.TestCase):
    """清單最外層的 overall_advice：選填，顯示在回饋頁最上面。"""

    def page(self, advice):
        return plan_review.render_page({**sample_plan(), "overall_advice": advice})

    def test_advice_sits_above_the_instructions_and_the_clips(self):
        page = self.page("先講結論再示範。\n中段重複，建議拿掉 mid-b。")
        body = page[page.index("<body>"):]
        self.assertIn("先講結論再示範。\n中段重複，建議拿掉 mid-b。", body)
        self.assertLess(body.index("<h1>"), body.index("先講結論"))
        self.assertLess(body.index("先講結論"), body.index('class="lead"'))
        self.assertLess(body.index("先講結論"), body.index('id="clips"'))

    def test_markup_in_the_advice_is_shown_as_text(self):
        page = self.page("</p><script>alert(1)</script><img src=x onerror=alert(2)> & \"引號\"")
        self.assertEqual(page.count("<script"), plan_review.render_page(sample_plan()).count("<script"))
        self.assertNotIn("<img", page)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", page)

    def test_page_is_byte_for_byte_the_same_when_it_is_left_out_or_blank(self):
        plain = plan_review.render_page(sample_plan())
        self.assertNotIn("advice", plain)
        for blank in (None, "", "  \n"):
            self.assertEqual(self.page(blank), plain)

    def test_anything_but_text_is_a_plan_problem(self):
        for wrong in (["一句"], {"text": "一句"}, 3, True):
            found = edit_plan.find_problems({**sample_plan(), "overall_advice": wrong})
            self.assertEqual(len(found), 1, wrong)
            self.assertIn("overall_advice", found[0])
            with self.assertRaises(edit_plan.PlanError):
                self.page(wrong)
        self.assertEqual(edit_plan.find_problems({**sample_plan(), "overall_advice": "一句"}), [])

    def test_it_survives_fit_and_apply_and_does_not_invalidate_feedback(self):
        plan = {**sample_plan(), "overall_advice": "一句"}
        self.assertEqual(edit_plan.digest(plan), edit_plan.digest(sample_plan()))
        fitted = edit_plan.fit_to_target(plan)[0]
        feedback = {"format": plan_review.FEEDBACK_FORMAT, "plan_digest": edit_plan.digest(fitted), "decisions": []}
        self.assertEqual(plan_review.apply_feedback(fitted, feedback)[0]["overall_advice"], "一句")


class ControlCharacters(unittest.TestCase):
    def feedback(self, plan, comment="", general=""):
        return {"format": "edit-feedback/1", "plan_digest": edit_plan.digest(plan),
                "decisions": [{"key": "mid-a", "verdict": "keep", "comment": comment}],
                "general_comment": general}

    def test_comments_with_control_characters_are_rejected(self):
        plan = sample_plan()
        for nasty in ("先\x1b[2J清畫面", "回到行首\r蓋掉", "響鈴\x07", "\u202e反向"):
            for field in ("comment", "general"):
                with self.assertRaises(plan_review.FeedbackError, msg=repr(nasty)) as caught:
                    plan_review.apply_feedback(plan, self.feedback(plan, **{field: nasty}))
                self.assertIn("控制字元", caught.exception.problems[0])
        result, _ = plan_review.apply_feedback(plan, self.feedback(plan, comment="第一行\n\t第二行"))
        self.assertEqual(result["clips"][1]["review_comment"], "第一行\n\t第二行")

    def test_terminal_output_escapes_control_characters(self):
        self.assertEqual(edit_plan.for_terminal("a\x1b[31m\nb"), "a\\x1b[31m\\nb")
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            source, answers = folder / "edit-plan.json", folder / "edit-feedback.json"
            plan = sample_plan()
            plan["clips"][1]["key"] = "mid\x1b[31m-a"
            edit_plan.save(plan, source)
            feedback = self.feedback(plan, comment="兩行\n留言")
            feedback["decisions"][0].update(key=plan["clips"][1]["key"], verdict="drop")
            answers.write_text(json.dumps(feedback), encoding="utf-8")
            code, out, _ = run_cli(plan_review, ["apply", source, answers, "--out", folder / "next.json"])
            self.assertEqual(code, 0)
            self.assertNotIn("\x1b", out)
            self.assertIn("mid\\x1b[31m-a", out)
            self.assertIn("兩行\\n留言", out)
            plan["clips"][2]["end"] = 99
            edit_plan.save(plan, source)
            code, _, err = run_cli(edit_plan, ["check", source])
            self.assertEqual(code, edit_plan.EXIT_INVALID)
            self.assertNotIn("\x1b", err)


class ClipCutReadsPlan(unittest.TestCase):
    def test_keep_order_with_a_plan_prints_a_warning(self):
        argv = ["clip_cut", "--input-mp4", __file__, "--input-srt", __file__, "--out-dir", "unused",
                "--plan", "missing-plan.json", "--keep-order"]
        err = io.StringIO()
        with mock.patch.object(sys, "argv", argv), mock.patch.object(clip_cut, "check_deps"), \
                contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as caught:
            clip_cut.main()
        self.assertEqual(caught.exception.code, 2)          # 清單檔不存在：檔案問題
        self.assertIn("--keep-order 搭 --plan 沒有作用", err.getvalue())

    def test_unreadable_segments_text_is_a_usage_error(self):
        argv = ["clip_cut", "--input-mp4", __file__, "--input-srt", __file__, "--out-dir", "unused",
                "--segments", "abc-def"]
        err = io.StringIO()
        with mock.patch.object(sys, "argv", argv), mock.patch.object(clip_cut, "check_deps"), \
                contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as caught:
            clip_cut.main()
        self.assertEqual(caught.exception.code, 2)
        self.assertIn("--segments 讀不懂", err.getvalue())

    def test_plan_supplies_kept_segments_in_play_order(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "edit-plan.json"
            edit_plan.save(sample_plan(), source)
            with contextlib.redirect_stdout(io.StringIO()):
                segments = clip_cut.segments_from_plan(source)
            self.assertEqual(segments, [(2.0, 5.0), (8.0, 13.0), (15.0, 21.0), (22.0, 26.0), (30.0, 34.0)])

    def test_invalid_plan_stops_before_cutting(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "edit-plan.json"
            plan = sample_plan()
            plan["clips"][1]["end"] = 16
            edit_plan.save(plan, source)
            with self.assertRaises(SystemExit) as caught, contextlib.redirect_stderr(io.StringIO()):
                clip_cut.segments_from_plan(source)
            self.assertEqual(caught.exception.code, 1)

    def test_segments_and_plan_cannot_be_combined(self):
        argv = ["clip_cut", "--input-mp4", "a.mp4", "--input-srt", "a.srt", "--out-dir", "o",
                "--segments", "0-1", "--plan", "p.json"]
        with mock.patch.object(sys, "argv", argv), contextlib.redirect_stderr(io.StringIO()), \
                self.assertRaises(SystemExit) as caught:
            clip_cut.main()
        self.assertEqual(caught.exception.code, 2)

    @unittest.skipUnless(HAS_FFMPEG, "需要本機 FFmpeg")
    def test_plan_cuts_a_real_clip_to_the_planned_length(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            video, subtitles, source = folder / "v.mp4", folder / "v.srt", folder / "edit-plan.json"
            subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                            "-f", "lavfi", "-i", "testsrc2=size=160x90:rate=12:duration=6",
                            "-f", "lavfi", "-i", "sine=f=440:d=6", "-shortest", str(video)], check=True)
            subtitles.write_text("1\n00:00:00,500 --> 00:00:01,500\n第一句。\n\n"
                                 "2\n00:00:03,000 --> 00:00:04,500\n第二句。\n", encoding="utf-8")
            plan = {"format": "edit-plan/1", "play_order": "listed", "clips": [
                {"key": "late", "start": 3, "end": 4.5}, {"key": "early", "start": 0.5, "end": 1.5},
                {"key": "unused", "start": 5, "end": 5.5, "keep": False}]}
            edit_plan.save(plan, source)
            argv = ["clip_cut", "--input-mp4", str(video), "--input-srt", str(subtitles),
                    "--plan", str(source), "--out-dir", str(folder / "out")]
            real_call = subprocess.call
            with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(io.StringIO()), \
                    mock.patch.object(clip_cut.subprocess, "call",
                                      side_effect=lambda cmd: real_call(cmd, stderr=subprocess.DEVNULL)):
                clip_cut.main()
            self.assertAlmostEqual(clip_cut.get_duration(folder / "out" / "short.mp4"), 2.5, delta=0.3)
            entries = clip_cut.parse_srt(folder / "out" / "short.srt")
            self.assertEqual([entry[3] for entry in entries], [["第二句。"], ["第一句。"]])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_EDIT_PLAN_REVIEW_PY_E883A53DFE

# video-processing-automation/tests/test_font_widths.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_font_widths.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_font_widths.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_FONT_WIDTHS_PY_096BE01C25'
"""字幕字寬依字型而定：字寬表的算法、量不到時退回保守值，以及用本機 libass 實際燒出來對照。"""

import contextlib
import io
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import os
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import burn_subtitles_ffmpeg
import font_check
import font_widths
import probe_media
import subtitle_layout

# 2026-12-12 本機實量：蘋方全形字距是行高的 0.715 倍，黑體-繁是 1.000 倍。
PINGFANG_LIKE = subtitle_layout.measured_widths("像蘋方", 0.715, 0.715, {"W": 0.69, "i": 0.17, " ": 0.16, "a": 0.39})
HEITI_LIKE = subtitle_layout.measured_widths("像黑體-繁", 1.0, 1.0, {"W": 0.96, "i": 0.20, " ": 0.28, "a": 0.68})
# 實際燒出來對照用的句子：純中文、會折行的、中英混排、全形標點、不能折的長字串。
SAMPLE_LINES = [
    "這一段剛好十五個全形字的字幕喔", "字" * 20, "字" * 33, "字" * 45, "字" * 60,
    "今天用 Claude Code 跟 ChatGPT 做了 3 個 demo，效果 100% OK！",
    "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG AGAIN", "W" * 30, "WWWWW " * 10,
    "the quick brown fox jumps over the lazy dog, again and again and again and again.",
    "價格是 $1,299.00（含稅），@2026/12/12 #限時 & 免運 <詳情> [備註] 不換行",
    "「引號」、（括號）；：！？……——《書名》", "あいうえおカタカナＡＢＣ１２３",
]
# 任務點名要量的字型；本機有哪幾個就量哪幾個。
CANDIDATE_FONTS = ("PingFang TC", "Noto Sans TC", "Noto Sans CJK TC", "Source Han Sans TC", "Heiti TC",
                   "BiauKaiTC", "PMingLiU", "Microsoft JhengHei")


def width_of(box):
    return box["right"] - box["left"]


def run_cli(module, argv):
    out, err = io.StringIO(), io.StringIO()
    with mock.patch.object(sys, "argv", [module.__name__, *map(str, argv)]), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = module.main()
    return code, out.getvalue(), err.getvalue()


class WidthTables(unittest.TestCase):
    def test_reference_table_keeps_the_original_numbers(self):
        table = subtitle_layout.REFERENCE_WIDTHS
        self.assertAlmostEqual(table.wide("字"), 0.75)
        self.assertAlmostEqual(table.wide("W"), 0.98 * 0.75)
        self.assertAlmostEqual(table.wide("a"), 0.62 * 0.75)
        self.assertAlmostEqual(table.lean("字"), 0.94 * 0.75)
        self.assertAlmostEqual(table.wide_units("字字"), 1.5)

    def test_worst_table_is_never_narrower_than_the_reference(self):
        worst, reference = subtitle_layout.WORST_WIDTHS, subtitle_layout.REFERENCE_WIDTHS
        for char in "字W%Ma1 ,…—":
            self.assertGreaterEqual(worst.wide(char), reference.wide(char), char)
            self.assertLessEqual(worst.lean(char), reference.lean(char), char)
        self.assertEqual(worst.wide("字"), 1.0, "量過的字型裡全形字最寬是行高的 1.00 倍")

    def test_measured_table_uses_what_was_measured_with_a_small_allowance(self):
        self.assertAlmostEqual(HEITI_LIKE.wide("字"), 1.0 * subtitle_layout.MEASURED_WIDE)
        self.assertAlmostEqual(HEITI_LIKE.lean("字"), 1.0 * subtitle_layout.MEASURED_LEAN)
        self.assertAlmostEqual(HEITI_LIKE.wide("W"), 0.96 * subtitle_layout.MEASURED_WIDE)
        self.assertGreater(HEITI_LIKE.wide("字"), PINGFANG_LIKE.wide("字"))

    def test_unmeasured_half_width_letter_takes_the_extreme_of_its_class(self):
        # 「é」沒量到：偏寬取同類（小寫、數字、標點）量到最寬的，偏窄取最窄的。
        self.assertAlmostEqual(HEITI_LIKE.wide("é"), 0.68 * subtitle_layout.MEASURED_WIDE)
        self.assertAlmostEqual(HEITI_LIKE.lean("é"), 0.20 * subtitle_layout.MEASURED_LEAN)
        self.assertAlmostEqual(HEITI_LIKE.wide("Z"), 0.96 * subtitle_layout.MEASURED_WIDE,
                               msg="同類沒量到任何字時，取全部量到的字裡最寬的")

    def test_dashes_and_ellipsis_count_as_full_width_on_the_wide_side(self):
        for table in (subtitle_layout.REFERENCE_WIDTHS, subtitle_layout.WORST_WIDTHS, PINGFANG_LIKE):
            self.assertEqual(table.wide("…"), table.wide("字"))
            self.assertEqual(table.wide("—"), table.wide("字"))
            self.assertLess(table.lean("…"), table.lean("字"))
            self.assertLess(table.wide("é"), table.wide("字"), "帶重音的字母照半形算")


class BoxesDependOnTheFont(unittest.TestCase):
    def test_same_line_is_wider_in_a_wider_font(self):
        line = ["字" * 24]
        narrow = width_of(subtitle_layout.libass_box(line, 1280, 720, widths=PINGFANG_LIKE))
        wide = width_of(subtitle_layout.libass_box(line, 1280, 720, widths=HEITI_LIKE))
        self.assertGreaterEqual(wide, 24 * 50 + 10, "黑體-繁實量 24 個全形字 1210 px（含外框）")
        self.assertLess(narrow, 900)

    def test_reference_numbers_would_miss_what_a_wide_font_overflows(self):
        # 沒有空白的 30 個 W：蘋方實量 995 px 放得下，黑體-繁 30×48＝1440 px 超出 1280。
        cue = [(1, ["W" * 30])]
        self.assertEqual(subtitle_layout.burn_findings(cue, 1280, 720)[0], [])
        self.assertEqual(subtitle_layout.burn_findings(cue, 1280, 720, widths=PINGFANG_LIKE)[0], [])
        for table in (HEITI_LIKE, subtitle_layout.WORST_WIDTHS):
            outside = subtitle_layout.burn_findings(cue, 1280, 720, widths=table)[0]
            self.assertEqual([item["cue"] for item in outside], [1], table.label)

    def test_line_count_follows_the_font(self):
        self.assertEqual(subtitle_layout.libass_box(["字" * 30], 1280, 720, widths=PINGFANG_LIKE)["lines"], 1)
        self.assertEqual(subtitle_layout.libass_box(["字" * 30], 1280, 720, widths=HEITI_LIKE)["lines"], 2)

    def test_wrapped_lines_are_not_assumed_to_split_evenly(self):
        # 蘋方實量：45 個全形字折成 23＋22，較寬那行 832 px；平均除以 2 只有 814 px。
        box = subtitle_layout.libass_box(["字" * 45], 1280, 720, widths=PINGFANG_LIKE)
        self.assertEqual(box["lines"], 2)
        self.assertGreaterEqual(width_of(box), 832)

    def test_outline_is_part_of_the_width(self):
        box = subtitle_layout.libass_box(["字" * 10], 1280, 720, widths=PINGFANG_LIKE)
        text_only = 10 * 0.715 * subtitle_layout.MEASURED_WIDE * 50
        self.assertAlmostEqual(width_of(box), text_only + 2 * subtitle_layout.OUTLINE * 720 / 288)
        self.assertEqual(width_of(subtitle_layout.libass_box([""], 1280, 720)), 0)

    def test_vertical_check_and_advice_follow_the_font(self):
        cue = [(1, ["字" * 15])]                  # 實測蘋方 15 個字轉直式後右緣 x 764，在 780 以內
        self.assertEqual(subtitle_layout.vertical_findings(cue, 1280, 720, widths=PINGFANG_LIKE), [])
        found = subtitle_layout.vertical_findings(cue, 1280, 720, widths=HEITI_LIKE)
        self.assertEqual(len(found), 1)
        narrow = subtitle_layout.vertical_advice(1280, 720, 1080, 1920, widths=PINGFANG_LIKE)
        wide = subtitle_layout.vertical_advice(1280, 720, 1080, 1920, widths=HEITI_LIKE)
        self.assertEqual((narrow["fullwidth_per_line"], wide["fullwidth_per_line"]), (15, 11))


class ReadingTheMeasurement(unittest.TestCase):
    def fake_widths(self, full_px=36.0, half_px=20.0):
        """照 probe_lines() 的順序造一份「每一格的墨跡寬度」。"""
        widths, index = {}, 0
        for _ in font_widths.FULLWIDTH_PROBES:
            widths[index] = round(font_widths.SHORT_RUN * full_px)
            widths[index + 1] = round(font_widths.LONG_RUN * full_px)
            index += 2
        widths[index] = round(2 * full_px)
        for offset, _ in enumerate(font_widths.HALFWIDTH_PROBES, 1):
            widths[index + offset] = round(2 * full_px + font_widths.HALF_RUN * half_px)
        return widths

    def test_probe_has_one_line_per_measurement(self):
        lines = font_widths.probe_lines()
        self.assertEqual(len(lines), 2 * len(font_widths.FULLWIDTH_PROBES) + 1 + len(font_widths.HALFWIDTH_PROBES))
        self.assertIn(" ", font_widths.HALFWIDTH_PROBES)
        self.assertNotIn("\n", font_widths.HALFWIDTH_PROBES)

    def test_widths_become_ratios_of_the_line_height(self):
        facts = font_widths.ratios_from(self.fake_widths(full_px=36.0, half_px=20.0))
        self.assertAlmostEqual(facts["full_wide"], 36.0 / font_widths.LINE_PX)
        self.assertAlmostEqual(facts["full_lean"], 36.0 / font_widths.LINE_PX)
        self.assertAlmostEqual(facts["glyphs"]["W"], 20.0 / font_widths.LINE_PX)
        self.assertEqual(len(facts["glyphs"]), len(font_widths.HALFWIDTH_PROBES))

    def test_widest_and_narrowest_full_width_probe_are_kept_apart(self):
        widths = self.fake_widths()
        widths[1] = round(font_widths.LONG_RUN * 36.0) + 16 * 14      # 第一個全形字比別的寬 14 px
        facts = font_widths.ratios_from(widths)
        self.assertAlmostEqual(facts["full_wide"], 50.0 / font_widths.LINE_PX)
        self.assertAlmostEqual(facts["full_lean"], 36.0 / font_widths.LINE_PX)

    def test_blank_frames_mean_the_measurement_failed(self):
        widths = self.fake_widths()
        widths[0] = None
        with self.assertRaises(font_widths.MeasureError):
            font_widths.ratios_from(widths)
        with self.assertRaises(font_widths.MeasureError):
            font_widths.ratios_from({})

    def test_bbox_log_lines_are_read_per_second(self):
        log = ("[Parsed_bbox_1 @ 0x1] n:0 pts:0 pts_time:0 x1:497 x2:782 y1:570 y2:613 w:286 h:44 crop=1\n"
               "[Parsed_bbox_1 @ 0x1] n:1 pts:1 pts_time:1\n"
               "[Parsed_bbox_1 @ 0x1] n:2 pts:2 pts_time:2 x1:10 x2:19 y1:1 y2:2 w:10 h:2\n")
        self.assertEqual(font_widths.read_widths(log), {0: 286, 1: None, 2: 10})

    def test_ffmpeg_failure_is_a_measure_error(self):
        failed = subprocess.CompletedProcess([], 1, "", "No such filter: 'subtitles'\n")
        with mock.patch.object(font_widths, "require_font"), \
                mock.patch.object(font_widths.subprocess, "run", return_value=failed):
            with self.assertRaises(font_widths.MeasureError) as caught:
                font_widths.measure("PingFang TC")
        self.assertIn("subtitles", str(caught.exception))
        with mock.patch.object(font_widths, "require_font"), \
                mock.patch.object(font_widths.subprocess, "run", side_effect=FileNotFoundError("ffmpeg")):
            with self.assertRaises(font_widths.MeasureError):
                font_widths.measure("PingFang TC")

    def test_ink_touching_the_canvas_edge_voids_the_measurement(self):
        edge = font_widths.CANVAS_WIDTH - 1
        inside = "[Parsed_bbox_1 @ 0x1] n:0 pts:0 pts_time:0 x1:497 x2:782 y1:570 y2:613 w:286 h:44\n"
        right = f"[Parsed_bbox_1 @ 0x1] n:1 pts:1 pts_time:1 x1:40 x2:{edge} y1:570 y2:613 w:9 h:44\n"
        left = "[Parsed_bbox_1 @ 0x1] n:1 pts:1 pts_time:1 x1:0 x2:900 y1:570 y2:613 w:901 h:44\n"
        self.assertFalse(font_widths.touches_canvas_edge(inside))
        self.assertTrue(font_widths.touches_canvas_edge(inside + right))
        self.assertTrue(font_widths.touches_canvas_edge(left))
        clipped = subprocess.CompletedProcess([], 0, "", inside + right)
        with mock.patch.object(font_widths, "require_font"), \
                mock.patch.object(font_widths.subprocess, "run", return_value=clipped):
            with self.assertRaises(font_widths.MeasureError) as caught:
                font_widths.measure("Very Wide TC")
        self.assertIn("畫布", str(caught.exception))

    def test_canvas_holds_the_longest_probe_for_fonts_twice_as_wide_as_any_measured(self):
        # 本機量到最寬的全形字距是行高的 1.00 倍；畫布要放得下 2 倍寬的字型，外框也算進去。
        self.assertGreaterEqual(font_widths.WIDEST_MEASURABLE, 2.0)
        longest = max(len(line) for line in font_widths.probe_lines())
        self.assertEqual(longest, font_widths.LONG_RUN)
        self.assertLessEqual(font_widths.LONG_RUN * font_widths.LINE_PX * 2.0 + 20, font_widths.CANVAS_WIDTH)
        self.assertLessEqual((2 + font_widths.HALF_RUN) * font_widths.LINE_PX * 2.0 + 20, font_widths.CANVAS_WIDTH)


INJECTIONS = ("A',drawtext=text=x", "A:B", "A\\B", "A=B", "A[0]", "A;B", "A\nB", "A,B", "A'", "", "   ", "A\x1bB")


class FontNamesAreChecked(unittest.TestCase):
    def setUp(self):
        font_widths.measured_widths.cache_clear()
        self.addCleanup(font_widths.measured_widths.cache_clear)

    def test_names_with_filter_syntax_are_refused(self):
        for name in INJECTIONS + (None, 5, "字" * 200):
            self.assertIsNotNone(font_check.font_name_problem(name), repr(name))
        for name in ("PingFang TC", "Noto Sans CJK TC", "GenSekiGothic2 TW", "源石黑體", "MingLiU_HKSCS", "Heiti-TC (v2)"):
            self.assertIsNone(font_check.font_name_problem(name), name)

    def test_measure_refuses_unsafe_names_without_running_anything(self):
        for name in INJECTIONS:
            with self.subTest(name=name), mock.patch.object(font_widths.subprocess, "run") as run, \
                    mock.patch.object(font_check.subprocess, "run") as lookup:
                with self.assertRaises(font_widths.MeasureError):
                    font_widths.measure(name, "ffmpeg")
                run.assert_not_called()
                lookup.assert_not_called()

    def test_missing_font_is_not_measured_as_its_substitute(self):
        with mock.patch.object(font_check, "fontconfig_available", return_value=True), \
                mock.patch.object(font_check, "fc_match", return_value=None), \
                mock.patch.object(font_widths.subprocess, "run") as run:
            with self.assertRaises(font_widths.MeasureError) as caught:
                font_widths.measure("NoSuchFont XYZ", "ffmpeg")
            run.assert_not_called()
            table, note = font_widths.for_font("NoSuchFont XYZ", "ffmpeg")
        self.assertIn("NoSuchFont XYZ", str(caught.exception))
        self.assertIs(table, subtitle_layout.WORST_WIDTHS)
        self.assertIn("[WARN]", note)
        self.assertNotIn("實量", note)

    def test_without_fontconfig_the_font_cannot_be_confirmed(self):
        with mock.patch.object(font_check, "fontconfig_available", return_value=False), \
                mock.patch.object(font_widths.subprocess, "run") as run:
            with self.assertRaises(font_widths.MeasureError):
                font_widths.measure("PingFang TC", "ffmpeg")
            run.assert_not_called()

    def test_for_font_falls_back_on_an_unsafe_name(self):
        with mock.patch.object(font_widths, "measure") as measure:
            table, note = font_widths.for_font("A',drawtext=text=x", "ffmpeg")
        measure.assert_not_called()
        self.assertIs(table, subtitle_layout.WORST_WIDTHS)
        self.assertIn("[WARN]", note)

    def test_cli_reports_failure_for_missing_and_empty_names(self):
        with mock.patch.object(font_widths, "default_ffmpeg", return_value="ffmpeg"), \
                mock.patch.object(font_check, "fontconfig_available", return_value=True), \
                mock.patch.object(font_check, "fc_match", return_value=None), \
                mock.patch.object(font_widths.subprocess, "run") as run:
            for name in ("NoSuchFont XYZ", ""):
                code, out, _ = run_cli(font_widths, ["--font-name", name])
                self.assertEqual(code, 2, repr(name))
                self.assertIn("量不到", out)
                self.assertNotIn("夠寬", out)
            run.assert_not_called()

    def test_burner_refuses_an_unsafe_font_name_before_ffmpeg(self):
        self.assertIsNone(burn_subtitles_ffmpeg.resolve_font("A',drawtext=text=x")[0])
        with mock.patch.object(font_check, "fontconfig_available", return_value=False):
            self.assertIsNone(burn_subtitles_ffmpeg.resolve_font("A:B")[0], "沒有 fontconfig 時也不能原樣放行")
            self.assertEqual(burn_subtitles_ffmpeg.resolve_font("Some Font")[0], "Some Font")
        with mock.patch.object(font_check, "fontconfig_available", return_value=True), \
                mock.patch.object(font_check, "find_cjk_font", return_value=("Bad'Name", "f.ttf", 0)):
            self.assertIsNone(burn_subtitles_ffmpeg.resolve_font(None)[0])

    def test_injected_filter_never_creates_a_file(self):
        """字型名稱裡塞一段會寫檔的濾鏡：量測與燒錄都要在呼叫 ffmpeg 前擋下，檔案不可出現。"""
        ffmpeg = burn_subtitles_ffmpeg.ffmpeg_command()
        if ffmpeg is None:
            self.skipTest("需要 ffmpeg")
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            planted = folder / "planted.txt"
            name = f"PingFang TC',metadata=mode=print:file={planted},null='"
            with self.assertRaises(font_widths.MeasureError):
                font_widths.measure(name, ffmpeg)
            self.assertIs(font_widths.for_font(name, ffmpeg)[0], subtitle_layout.WORST_WIDTHS)
            video, srt, output = folder / "v.mp4", folder / "s.srt", folder / "o.mp4"
            subprocess.run([ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                            "color=c=gray:size=320x180:rate=12:duration=1", str(video)], check=True)
            srt.write_text("1\n00:00:00,000 --> 00:00:01,000\n字幕\n", encoding="utf-8")
            with mock.patch.object(burn_subtitles_ffmpeg, "run_and_scan") as burn:
                code, _, err = run_cli(burn_subtitles_ffmpeg, [video, srt, "--out", output, "--font-name", name])
            self.assertEqual(code, burn_subtitles_ffmpeg.EXIT_FONT, err)
            burn.assert_not_called()
            self.assertFalse(planted.exists(), "注入的濾鏡不可以被執行")
            self.assertFalse(output.exists())


class FallBackToTheWorstCase(unittest.TestCase):
    def setUp(self):
        font_widths.measured_widths.cache_clear()
        self.addCleanup(font_widths.measured_widths.cache_clear)

    def test_no_font_no_ffmpeg_or_failed_measurement_all_use_the_worst_table(self):
        with mock.patch.object(font_widths.font_check, "find_cjk_font", return_value=None):
            table, note = font_widths.for_font(None, "ffmpeg")
        self.assertIs(table, subtitle_layout.WORST_WIDTHS)
        self.assertIn("[WARN]", note)
        with mock.patch.object(font_widths, "default_ffmpeg", return_value=None):
            table, note = font_widths.for_font("PingFang TC")
        self.assertIs(table, subtitle_layout.WORST_WIDTHS)
        self.assertIn("找不到 ffmpeg", note)
        with mock.patch.object(font_widths, "measure", side_effect=font_widths.MeasureError("壞了")):
            table, note = font_widths.for_font("PingFang TC", "ffmpeg")
        self.assertIs(table, subtitle_layout.WORST_WIDTHS)
        self.assertIn("壞了", note)
        self.assertNotIn("實量", note)

    def test_successful_measurement_is_used_and_cached(self):
        facts = {"full_wide": 1.0, "full_lean": 1.0, "glyphs": {"W": 0.96}}
        with mock.patch.object(font_widths, "measure", return_value=facts) as measure:
            table, note = font_widths.for_font("Heiti TC", "ffmpeg")
            again, _ = font_widths.for_font("Heiti TC", "ffmpeg")
        self.assertEqual(measure.call_count, 1, "同一個字型一次執行只量一次")
        self.assertIs(table, again)
        self.assertIn("Heiti TC", note)
        self.assertAlmostEqual(table.wide("字"), subtitle_layout.MEASURED_WIDE)

    def test_default_font_is_the_one_the_burner_would_pick(self):
        facts = {"full_wide": 0.7, "full_lean": 0.7, "glyphs": {"W": 0.6}}
        with mock.patch.object(font_widths.font_check, "find_cjk_font", return_value=("Some TC", "f.ttf", 0)), \
                mock.patch.object(font_widths, "measure", return_value=facts) as measure:
            _, note = font_widths.for_font(None, "ffmpeg")
        measure.assert_called_once_with("Some TC", "ffmpeg")
        self.assertIn("Some TC", note)


class EntryPointsPassTheFont(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        folder = Path(self.directory.name)
        self.video, self.srt = folder / "v.mp4", folder / "s.srt"
        self.video.write_bytes(b"x")
        self.srt.write_text("1\n00:00:00,000 --> 00:00:02,000\n" + "W" * 30 + "\n", encoding="utf-8")
        patcher = mock.patch.object(probe_media, "measure",
                                    return_value={"shown_width": 1280, "shown_height": 720})
        patcher.start()
        self.addCleanup(patcher.stop)

    def check(self, table, *options):
        with mock.patch.object(font_widths, "for_font", return_value=(table, "[INFO] 測試")) as chosen:
            code, out, err = run_cli(subtitle_layout, ["burn-check", self.video, self.srt, *options])
        return code, chosen, out + err

    def test_cli_result_depends_on_the_measured_font(self):
        self.assertEqual(self.check(PINGFANG_LIKE)[0], 0)
        code, chosen, text = self.check(HEITI_LIKE, "--font-name", "Heiti TC")
        self.assertEqual(code, subtitle_layout.EXIT_OVERFLOW)
        chosen.assert_called_once_with("Heiti TC")
        self.assertIn("[INFO] 測試", text)
        self.assertEqual(self.check(subtitle_layout.WORST_WIDTHS)[0], subtitle_layout.EXIT_OVERFLOW)

    def test_opencv_route_does_not_measure_a_libass_font(self):
        _, chosen, _ = self.check(HEITI_LIKE, "--route", "opencv")
        chosen.assert_not_called()

    def test_burner_gate_measures_the_font_it_is_about_to_burn(self):
        def gate(*font):
            with mock.patch.object(probe_media, "read_probe", return_value={}), \
                    mock.patch.object(probe_media, "summarize",
                                      return_value={"shown_width": 1280, "shown_height": 720}), \
                    mock.patch.object(font_widths, "for_font",
                                      return_value=(PINGFANG_LIKE, "[INFO] 測試")) as chosen, \
                    contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                passed = burn_subtitles_ffmpeg.layout_gate("ffmpeg", self.video, self.srt, 20, 42, 2, *font)
            return passed, chosen

        passed, chosen = gate("PingFang TC")
        self.assertTrue(passed)
        chosen.assert_called_once_with("PingFang TC", "ffmpeg")
        passed, chosen = gate()                       # 沒說是哪個字型：用保守值，30 個 W 會被擋
        self.assertFalse(passed)
        chosen.assert_not_called()


def burned_boxes(ffmpeg, font, lines, width, height):
    """用和燒錄腳本相同的樣式把每一行燒在黑底上，回傳各行墨跡的 (寬, 高, 有沒有碰到左右邊)。"""
    with tempfile.TemporaryDirectory(prefix="font-widths-test-") as folder:
        srt = Path(folder) / "lines.srt"
        srt.write_text("".join(
            f"{number + 1}\n{font_widths.cue_clock(number, 0)} --> {font_widths.cue_clock(number, 999)}\n{line}\n\n"
            for number, line in enumerate(lines)), encoding="utf-8")
        style = (f"FontName={font},FontSize=20,PrimaryColour=&H00FFFFFF,OutlineColour=&H00FFFFFF,"
                 "BorderStyle=1,Outline=2,Shadow=0,MarginV=42,Alignment=2")
        completed = subprocess.run(
            [ffmpeg, "-hide_banner", "-nostdin", "-f", "lavfi", "-i",
             f"color=c=black:s={width}x{height}:r=1:d={len(lines)}",
             "-vf", f"subtitles={srt}:force_style='{style}',bbox=min_val=60", "-f", "null", "-"],
            capture_output=True, text=True, errors="replace", check=True)
    boxes = {}
    for match in re.finditer(r"pts_time:(\S+) x1:(\d+) x2:(\d+) y1:(\d+) y2:(\d+)", completed.stderr):
        x1, x2, y1, y2 = (int(match.group(number)) for number in range(2, 6))
        boxes[int(round(float(match.group(1))))] = (x2 - x1 + 1, y2 - y1 + 1, x1 == 0 or x2 == width - 1)
    return boxes


class EstimatesAgainstRealLibass(unittest.TestCase):
    """每個本機有的字型：實量字寬表與保守值估出來的寬度，都不可以比 libass 真的燒出來的窄。"""

    @classmethod
    def setUpClass(cls):
        cls.ffmpeg = burn_subtitles_ffmpeg.ffmpeg_command()
        if cls.ffmpeg is None or not burn_subtitles_ffmpeg.supports_subtitles(cls.ffmpeg):
            raise unittest.SkipTest("需要有 subtitles 濾鏡的 ffmpeg")
        if not font_check.fontconfig_available():
            raise unittest.SkipTest("需要 fontconfig")
        cls.fonts = [name for name in CANDIDATE_FONTS if font_check.fc_match(name)]
        if not cls.fonts:
            raise unittest.SkipTest("本機沒有任何一個候選繁中字型")
        font_widths.measured_widths.cache_clear()

    def compare(self, width, height):
        checked = 0
        for font in self.fonts:
            try:
                measured = font_widths.measured_widths(font, self.ffmpeg)
            except font_widths.MeasureError as exc:
                self.skipTest(f"量不到 {font}：{exc}")
            actual = burned_boxes(self.ffmpeg, font, SAMPLE_LINES, width, height)
            self.assertEqual(len(actual), len(SAMPLE_LINES), f"{font}：有句子沒畫出來")
            line_px = 20 * height / 288
            for number, line in enumerate(SAMPLE_LINES):
                ink_width, ink_height, touches_edge = actual[number]
                ink_lines = round(ink_height / line_px + 0.2)
                for table in (measured, subtitle_layout.WORST_WIDTHS):
                    box = subtitle_layout.libass_box([line], width, height, widths=table)
                    label = f"{font}／{table.label}／{width}x{height}／{line[:12]}"
                    if touches_edge:      # 真的被畫面切掉了：估計值要判成超出
                        self.assertGreater(width_of(box), width, label)
                        continue
                    self.assertGreaterEqual(width_of(box), ink_width - 0.5, label)
                    if width_of(box) <= width:
                        self.assertGreaterEqual(box["lines"], ink_lines, label)
                    checked += 1
        return checked

    def test_widescreen_estimates_cover_the_real_render(self):
        self.assertGreater(self.compare(1280, 720), 0)

    def test_tall_frame_estimates_cover_the_real_render(self):
        self.assertGreater(self.compare(720, 1280), 0)

    def test_fonts_measure_differently(self):
        ratios = {font: font_widths.measure(font, self.ffmpeg)["full_wide"] for font in self.fonts}
        for font, ratio in ratios.items():
            self.assertTrue(0.3 < ratio < 1.3, f"{font} 量到 {ratio}")
            self.assertGreaterEqual(subtitle_layout.WORST_WIDTHS.wide("字"), ratio - 1e-9, font)
        if "PingFang TC" in ratios:
            self.assertAlmostEqual(ratios["PingFang TC"], 0.715, delta=0.01)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_FONT_WIDTHS_PY_096BE01C25

# video-processing-automation/tests/test_layout_probe.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_layout_probe.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_layout_probe.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_LAYOUT_PROBE_PY_1C22CBDFA5'
"""旋轉後的畫面尺寸、字幕超出畫面的閘門、轉直式的字幕安全區、本機聽寫不帶前文的開關。"""

import contextlib
import io
from pathlib import Path
from shutil import which
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest import mock
import os
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import burn_subtitles_ffmpeg
import font_check
import font_widths
import probe_media
import subtitle_layout
import transcribe_local
import transcribe_preferred

HAS_FFMPEG = bool(which("ffmpeg") and which("ffprobe"))
try:
    import burn_subtitles          # 要 opencv 與 Pillow；沒有就略過那幾項
except ImportError:
    burn_subtitles = None
FFMPEG = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y"]


def run_cli(module, argv):
    out, err = io.StringIO(), io.StringIO()
    with mock.patch.object(sys, "argv", [module.__name__, *map(str, argv)]), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = module.main()
    return code, out.getvalue(), err.getvalue()


def write_srt(path, texts):
    blocks = []
    for number, text in enumerate(texts, 1):
        blocks.append(f"{number}\n00:00:0{number - 1},000 --> 00:00:0{number},000\n{text}\n")
    path.write_text("\n".join(blocks), encoding="utf-8")


class RotationAwareSize(unittest.TestCase):
    def stream(self, **extra):
        return {"codec_type": "video", "width": 1920, "height": 1080, "avg_frame_rate": "30/1", **extra}

    def test_quarter_turns_swap_width_and_height(self):
        for rotation in (90, -90, 270, -270):
            stream = self.stream(side_data_list=[{"rotation": rotation}])
            self.assertEqual(probe_media.shown_size(stream), (1080, 1920), rotation)
        for rotation in (0, 180, -180):
            stream = self.stream(side_data_list=[{"rotation": rotation}])
            self.assertEqual(probe_media.shown_size(stream), (1920, 1080), rotation)

    def test_legacy_rotate_tag_and_unreadable_values(self):
        self.assertEqual(probe_media.shown_size(self.stream(tags={"rotate": "90"})), (1080, 1920))
        self.assertEqual(probe_media.shown_size(self.stream(tags={"rotate": "sideways"})), (1920, 1080))
        self.assertEqual(probe_media.shown_size(self.stream(side_data_list=[{"other": 1}])), (1920, 1080))

    def test_summary_reports_shape_audio_and_duration(self):
        probe = {"format": {"duration": "3725.4"},
                 "streams": [{"codec_type": "audio"}, self.stream(side_data_list=[{"rotation": -90}])]}
        facts = probe_media.summarize(probe)
        self.assertEqual((facts["shown_width"], facts["shown_height"], facts["shape"]), (1080, 1920, "直式"))
        self.assertEqual((facts["stored_width"], facts["rotation"], facts["has_audio"]), (1920, 270, True))
        self.assertEqual(probe_media.clock(facts["seconds"]), "01:02:05")
        with self.assertRaises(ValueError):
            probe_media.summarize({"streams": [{"codec_type": "audio"}]})

    @unittest.skipUnless(HAS_FFMPEG, "需要本機 FFmpeg")
    def test_real_clip_with_rotation_metadata_is_reported_as_portrait(self):
        with TemporaryDirectory() as directory:
            flat, phone = Path(directory) / "flat.mp4", Path(directory) / "phone.mp4"
            subprocess.run([*FFMPEG, "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=24:duration=1",
                            str(flat)], check=True)
            subprocess.run([*FFMPEG, "-display_rotation", "90", "-i", str(flat), "-c", "copy", str(phone)],
                           check=True)
            self.assertEqual(probe_media.measure(flat)["shape"], "橫式")
            facts = probe_media.measure(phone)
            self.assertEqual((facts["stored_width"], facts["stored_height"]), (320, 180))
            self.assertEqual((facts["shown_width"], facts["shown_height"]), (180, 320))
            self.assertFalse(facts["has_audio"])
            code, out, _ = run_cli(probe_media, [phone])
            self.assertEqual(code, 0)
            self.assertIn("180x320（直式）", out)
            self.assertIn("旋轉 90 度", out)


class BurnOverflowGate(unittest.TestCase):
    def test_short_single_line_fits(self):
        outside, crowded = subtitle_layout.burn_findings([(1, ["正常的一行字幕"])], 1920, 1080)
        self.assertEqual((outside, crowded), ([], []))

    def test_long_line_wraps_on_libass_and_is_only_a_warning(self):
        box = subtitle_layout.libass_box(["字" * 60], 1280, 720)
        self.assertEqual(box["lines"], 2)            # 實測 1280x720 的 60 個全形字折成 2 行
        self.assertEqual(subtitle_layout.libass_box(["字" * 60], 720, 1280)["lines"], 6)   # 實測 6 行
        outside, crowded = subtitle_layout.burn_findings([(7, ["字" * 60])], 1280, 720, max_lines=1)
        self.assertEqual(outside, [])
        self.assertEqual([item["cue"] for item in crowded], [7])

    def test_block_taller_than_frame_is_an_overflow(self):
        lines = [f"第{i}行" for i in range(15)]
        outside, _ = subtitle_layout.burn_findings([(1, ["短"]), (2, lines)], 1280, 720)
        self.assertEqual([item["cue"] for item in outside], [2])
        self.assertIn("15 行", outside[0]["why"])
        self.assertEqual(subtitle_layout.burn_findings([(2, lines[:12])], 1280, 720)[0], [])   # 實測 12 行還在畫面內

    def test_opencv_route_does_not_wrap_so_wide_line_overflows(self):
        outside, _ = subtitle_layout.burn_findings([(3, ["字" * 60])], 1280, 720, route="opencv")
        self.assertEqual([item["cue"] for item in outside], [3])
        self.assertIn("比畫面寬", outside[0]["why"])
        measured = subtitle_layout.burn_findings([(3, ["abc"])], 1280, 720, route="opencv",
                                                 measure=lambda line: 5000.0)[0]
        self.assertEqual(len(measured), 1, "有給量測函式就用實際寬度")

    def test_half_width_text_counts_narrower(self):
        self.assertLess(subtitle_layout.text_units("abcdefghij"), subtitle_layout.text_units("一二三四五六七八九十"))

    @unittest.skipUnless(HAS_FFMPEG, "需要本機 FFmpeg")
    def test_cli_and_burner_gate_stop_on_overflow(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            video, tall, fine = folder / "v.mp4", folder / "tall.srt", folder / "fine.srt"
            subprocess.run([*FFMPEG, "-f", "lavfi", "-i", "color=c=gray:size=640x360:rate=12:duration=2",
                            str(video)], check=True)
            write_srt(tall, ["\n".join(f"第{i}行" for i in range(15)), "正常"])
            write_srt(fine, ["正常的一行", "第二段"])
            code, _, err = run_cli(subtitle_layout, ["burn-check", video, tall])
            self.assertEqual(code, subtitle_layout.EXIT_OVERFLOW)
            self.assertIn("第 1 段", err)
            self.assertEqual(run_cli(subtitle_layout, ["burn-check", video, fine])[0], 0)
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertFalse(burn_subtitles_ffmpeg.layout_gate("ffmpeg", video, tall, 20, 42, 2))
                self.assertTrue(burn_subtitles_ffmpeg.layout_gate("ffmpeg", video, fine, 20, 42, 2))

    def test_burner_returns_overflow_code_before_running_ffmpeg(self):
        with TemporaryDirectory() as directory:
            video, srt = Path(directory) / "v.mp4", Path(directory) / "s.srt"
            video.write_bytes(b"x")
            write_srt(srt, ["字"])
            argv = ["burn", str(video), str(srt), "--out", str(Path(directory) / "o.mp4")]
            with mock.patch.object(sys, "argv", argv), \
                    mock.patch.object(burn_subtitles_ffmpeg, "ffmpeg_command", return_value="ffmpeg"), \
                    mock.patch.object(burn_subtitles_ffmpeg, "supports_subtitles", return_value=True), \
                    mock.patch.object(burn_subtitles_ffmpeg, "resolve_font", return_value=("Test", "Test")), \
                    mock.patch.object(burn_subtitles_ffmpeg, "layout_gate", return_value=False), \
                    mock.patch.object(burn_subtitles_ffmpeg, "run_and_scan") as burn, \
                    contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(burn_subtitles_ffmpeg.main(), burn_subtitles_ffmpeg.EXIT_OVERFLOW)
            burn.assert_not_called()
            self.assertFalse((Path(directory) / "o.mp4").exists())


class LatinWidthAndWrapping(unittest.TestCase):
    """L-9：2026-12-12 用本機 libass＋蘋方在 1280x720、字級 20 實際燒出來量的寬度。"""

    def width(self, text):
        box = subtitle_layout.libass_box([text], 1280, 720)
        return box["right"] - box["left"], box["lines"]

    def test_estimates_are_never_narrower_than_what_was_measured(self):
        measured = {
            "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG AGAIN": 1057,   # 沒折行
            "W" * 30: 995,
            "WWWWW " * 10: 878,                                          # 折成兩行，各行差不多寬
            "字" * 33: 1175,                                             # 沒折行
            "字" * 35: 640,                                              # 折成兩行
        }
        for text, pixels in measured.items():
            self.assertGreaterEqual(self.width(text)[0], pixels, text[:12])

    def test_capitals_and_broad_letters_count_wider_than_lowercase(self):
        units = subtitle_layout.text_units
        self.assertGreater(units("ABCDEFGH"), units("abcdefgh"))
        self.assertGreater(units("WMWM"), units("ABCD"))
        self.assertLess(units("    "), units("abcd"))
        self.assertLessEqual(units("W"), units("字"))

    def test_run_without_a_break_point_is_not_assumed_to_wrap(self):
        width, lines = self.width("W" * 60)                              # 實測：一行，左右都被切掉
        self.assertEqual(lines, 1)
        self.assertGreater(width, 1280)
        outside, _ = subtitle_layout.burn_findings([(9, ["W" * 60])], 1280, 720)
        self.assertEqual([item["cue"] for item in outside], [9])
        self.assertIn("比畫面寬", outside[0]["why"])
        self.assertEqual(subtitle_layout.burn_findings([(9, ["W" * 30])], 1280, 720)[0], [])
        mixed, _ = subtitle_layout.burn_findings([(2, ["字" * 20 + "W" * 40])], 1280, 720)
        self.assertEqual(len(mixed), 1, "折得開的只有中文那一半，後面 40 個 W 還是太寬")
        self.assertEqual(subtitle_layout.solid_runs("字字 ab cd字"), ["字", "字", " ", "ab", " ", "cd", "字"])

    def test_line_that_might_not_wrap_is_treated_as_one_full_line(self):
        # 偏寬的估法說 33 個全形字要折成兩行，實測沒折、寬 1175：寬度不可以先除以 2。
        width, lines = self.width("字" * 33)
        self.assertEqual(lines, 2)
        self.assertGreater(width, 1175)
        self.assertTrue(subtitle_layout.vertical_findings([(1, ["字" * 33])], 1280, 720))

    def test_crowded_warning_starts_one_line_above_the_limit(self):
        two, three = ["第一行", "第二行"], ["第一行", "第二行", "第三行"]
        self.assertEqual(subtitle_layout.burn_findings([(1, two)], 1280, 720, max_lines=2), ([], []))
        _, crowded = subtitle_layout.burn_findings([(1, three)], 1280, 720, max_lines=2)
        self.assertEqual([item["cue"] for item in crowded], [1])


class OpenCvRouteJudgesTextOnly(unittest.TestCase):
    """M-5：OpenCV 路線的「超出畫面」只看文字，底色卡片的留白不算。"""

    def test_card_padding_does_not_count_as_overflow(self):
        cue = [(1, ["字" * 47])]
        fits = subtitle_layout.burn_findings(cue, 1280, 720, route="opencv", measure=lambda line: 1269.0)
        self.assertEqual(fits[0], [], "文字 1269 px 在 1280 的畫面內，要能燒")
        self.assertEqual(subtitle_layout.burn_findings(cue, 1280, 720, route="opencv")[0], [])   # 47×27
        clipped = subtitle_layout.burn_findings(cue, 1280, 720, route="opencv", measure=lambda line: 1281.0)
        self.assertEqual(len(clipped[0]), 1)
        self.assertEqual(len(subtitle_layout.burn_findings([(1, ["字" * 48])], 1280, 720, route="opencv")[0]), 1)

    def test_vertical_check_still_measures_the_whole_card(self):
        text_only = subtitle_layout.opencv_box(["字" * 10], 1280, 720, with_card=False)
        card = subtitle_layout.opencv_box(["字" * 10], 1280, 720)
        self.assertEqual(card["right"] - text_only["right"], subtitle_layout.CV_PAD_X)
        self.assertEqual(text_only["top"] - card["top"], subtitle_layout.CV_PAD_Y)

    @unittest.skipUnless(burn_subtitles and HAS_FFMPEG, "需要 opencv、Pillow 與本機 FFmpeg")
    def test_burner_stops_on_clipped_text_and_allow_overflow_lets_it_through(self):
        if not burn_subtitles.get_system_font()[0]:
            self.skipTest("本機沒有繁中字型")
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            video, wide, fits = folder / "v.mp4", folder / "wide.srt", folder / "fits.srt"
            subprocess.run([*FFMPEG, "-f", "lavfi", "-i", "color=c=gray:size=1280x720:rate=5:duration=1",
                            str(video)], check=True)
            write_srt(wide, ["字" * 60])
            write_srt(fits, ["字" * 47])
            font_path, index = burn_subtitles.get_system_font()
            font = burn_subtitles.ImageFont.truetype(font_path, int(720 * subtitle_layout.CV_FONT_RATIO),
                                                     index=index)
            self.assertLessEqual(font.getlength("字" * 47), 1280)
            self.assertEqual(burn_subtitles.clipped_cues(burn_subtitles.parse_srt(fits), 1280, 720,
                                                         font.getlength), [])

            def burn(srt, *flags):
                argv = ["burn_subtitles", str(video), str(srt), str(folder / "out.mp4"), *flags]
                with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(io.StringIO()), \
                        contextlib.redirect_stderr(io.StringIO()) as err:
                    try:
                        burn_subtitles.main()
                    except SystemExit as stop:
                        return stop.code, err.getvalue()
                return 0, err.getvalue()

            code, err = burn(wide)
            self.assertEqual(code, subtitle_layout.EXIT_OVERFLOW)
            self.assertIn("第 1 段", err)
            self.assertFalse((folder / "out.mp4").exists())

            class Reached(Exception):
                pass

            with mock.patch.object(burn_subtitles.cv2, "VideoWriter", side_effect=Reached):
                with self.assertRaises(Reached):       # 走到開始寫影片那一步，代表閘門放行了
                    burn(wide, "--allow-overflow")
                with self.assertRaises(Reached):
                    burn(fits)


class LayoutOptionChecks(unittest.TestCase):
    """L-8 與 M-3：說不通的尺寸、字級是參數錯誤（代碼 2），不是「沒問題」。"""

    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        folder = Path(self.directory.name)
        self.video, self.srt = folder / "v.mp4", folder / "s.srt"
        self.video.write_bytes(b"x")
        write_srt(self.srt, ["正常的一行字幕"])
        facts = {"shown_width": 1280, "shown_height": 720}
        patcher = mock.patch.object(probe_media, "measure", return_value=facts)
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_check(self, command, *options):
        return run_cli(subtitle_layout, [command, self.video, self.srt, *options])

    def test_sensible_options_still_pass(self):
        self.assertEqual(self.run_check("vertical-check")[0], 0)
        self.assertEqual(self.run_check("vertical-check", "--canvas", "720x1280")[0], 0)
        self.assertEqual(self.run_check("burn-check", "--font-size", "24")[0], 0)

    def test_impossible_canvas_or_font_size_is_a_usage_error(self):
        for options in (("--canvas", "0x0"), ("--canvas", "nanxnan"), ("--canvas", "infx1920"),
                        ("--canvas=-1080x1920",), ("--canvas", "1080"), ("--canvas", "1080.5x1920"),
                        ("--font-size", "0"), ("--font-size", "-3"), ("--margin-v", "-1"),
                        ("--safe", "888,288,120,1248"), ("--safe", "nan,0,1,1"), ("--safe", "1,2,3")):
            code, out, err = self.run_check("vertical-check", *options)
            self.assertEqual(code, subtitle_layout.EXIT_USAGE, options)
            self.assertEqual(out, "", options)
            self.assertEqual(len(err.strip().splitlines()), 1, err)
        for options in (("--font-size", "0"), ("--font-size", "-3"), ("--max-lines", "0")):
            self.assertEqual(self.run_check("burn-check", *options)[0], subtitle_layout.EXIT_USAGE, options)


class ProbeExitCode(unittest.TestCase):
    def test_file_that_is_not_a_video_exits_with_two(self):
        with TemporaryDirectory() as directory:
            fake = Path(directory) / "fake.mp4"
            fake.write_text("這不是影片", encoding="utf-8")
            failure = subprocess.CalledProcessError(1, ["ffprobe"])
            with mock.patch.object(probe_media.shutil, "which", return_value="ffprobe"), \
                    mock.patch.object(probe_media, "read_probe", side_effect=failure):
                code, _, err = run_cli(probe_media, [fake])
            self.assertEqual(code, 2)
            self.assertIn("無法讀取", err)
            with mock.patch.object(probe_media.shutil, "which", return_value="ffprobe"), \
                    mock.patch.object(probe_media, "read_probe", return_value={"streams": []}):
                self.assertEqual(run_cli(probe_media, [fake])[0], 2)
            self.assertEqual(run_cli(probe_media, [Path(directory) / "none.mp4"])[0], 2)


class VerticalSafeArea(unittest.TestCase):
    def test_each_edge_is_checked_on_its_own(self):
        cue = [(1, ["正常的一行字幕"])]            # 估計位置：x 約 429–651、y 約 1133–1175
        cases = {"左緣": (500, 288, 888, 1248), "右緣": (120, 288, 600, 1248),
                 "上緣": (120, 1150, 888, 1248), "下緣": (120, 288, 888, 1150)}
        for side, safe in cases.items():
            found = subtitle_layout.vertical_findings(cue, 1280, 720, safe=safe)
            self.assertEqual(len(found), 1, side)
            self.assertIn(side, found[0]["why"])
            self.assertEqual(found[0]["why"].count("緣"), 1, f"{side}：只該報這一邊，收到 {found[0]['why']}")

    def test_advice_names_how_many_fullwidth_characters_fit(self):
        advice = subtitle_layout.vertical_advice(1280, 720, 1080, 1920)
        self.assertEqual(set(advice), {"fullwidth_per_line", "min_margin_v"})
        self.assertEqual(advice["fullwidth_per_line"], 14)
        whole = subtitle_layout.vertical_advice(1280, 720, 1080, 1920, safe=self.ONE_RECTANGLE)
        self.assertEqual(whole["fullwidth_per_line"], 21)         # 自訂的範圍整塊同寬，和以前一樣

    def test_widescreen_short_cue_lands_inside_safe_area(self):
        self.assertEqual(subtitle_layout.vertical_findings([(1, ["這一段剛好十四個全形字的字幕"])], 1280, 720), [])

    # 2026-12-16：TikTok 的按鈕欄在 y 840 以下變寬，右緣從 888 縮到 780。橫片轉直式的字幕都落在這一段。
    ONE_RECTANGLE = (120, 288, 888, 1248)
    WIDE_CUE = [(6, ["字" * 18])]                  # 估計位置：右緣 x 約 829、y 約 1133–1175

    def test_below_the_split_the_right_edge_is_narrower(self):
        for canvas in ((1080, 1920), (720, 1280)):
            found = subtitle_layout.vertical_findings(self.WIDE_CUE, 1280, 720, *canvas)
            self.assertEqual([item["cue"] for item in found], [6], canvas)
            self.assertIn(f"超過 {780 * canvas[0] // 1080}", found[0]["why"])
            self.assertEqual(found[0]["why"].count("緣"), 1, found[0]["why"])

    def test_above_the_split_the_wider_edge_applies_and_a_straddling_box_takes_the_narrow_one(self):
        above = dict(margin_v=201)                  # 整個字幕框在 y 840 以上
        astride = dict(margin_v=190)                # 上緣約 821、下緣約 863，跨過 840
        self.assertEqual(subtitle_layout.vertical_findings(self.WIDE_CUE, 1280, 720, **above), [])
        self.assertEqual(len(subtitle_layout.vertical_findings(self.WIDE_CUE, 1280, 720, **astride)), 1)
        self.assertTrue(subtitle_layout.vertical_findings([(1, ["字" * 24])], 1280, 720, **above), "888 仍是上限")
        self.assertEqual(subtitle_layout.vertical_advice(1280, 720, 1080, 1920, **above)["fullwidth_per_line"], 21)

    def test_a_box_reaching_just_past_the_split_is_already_narrow(self):
        box = subtitle_layout.libass_box(["字" * 18], 1280, 720, margin_v=195)
        scale, _, top = subtitle_layout.fitted_rect(1280, 720, 1080, 1920)
        self.assertTrue(841 < top + box["bottom"] * scale < 860)
        self.assertEqual(len(subtitle_layout.vertical_findings(self.WIDE_CUE, 1280, 720, margin_v=195)), 1)

    def test_custom_rectangle_is_not_narrowed(self):
        self.assertEqual(subtitle_layout.vertical_findings(self.WIDE_CUE, 1280, 720, safe=self.ONE_RECTANGLE), [])

    def test_following_both_pieces_of_advice_passes(self):
        for width, height in ((1280, 720), (1920, 1080), (960, 720), (720, 720)):
            advice = subtitle_layout.vertical_advice(width, height, 1080, 1920)
            margin = max(42, advice["min_margin_v"])
            for count, wanted in ((advice["fullwidth_per_line"], 0), (advice["fullwidth_per_line"] + 1, 1)):
                found = subtitle_layout.vertical_findings([(1, ["字" * count])], width, height, margin_v=margin)
                self.assertEqual(len(found), wanted, (width, height, count, found))

    def test_cli_stops_on_the_narrow_band_and_custom_safe_still_passes(self):
        with TemporaryDirectory() as directory:
            video, srt = Path(directory) / "v.mp4", Path(directory) / "s.srt"
            video.write_bytes(b"x")
            write_srt(srt, ["字" * 18])
            facts = {"shown_width": 1280, "shown_height": 720}
            with mock.patch.object(probe_media, "measure", return_value=facts), \
                    mock.patch.object(font_widths, "for_font",
                                      return_value=(subtitle_layout.REFERENCE_WIDTHS, "[INFO] 測試用字寬")):
                code, _, err = run_cli(subtitle_layout, ["vertical-check", video, srt])
                self.assertEqual(code, subtitle_layout.EXIT_UNSAFE)
                self.assertIn("每行不超過約 14 個全形字", err)
                self.assertEqual(run_cli(subtitle_layout, ["vertical-check", video, srt,
                                                           "--safe", "120,288,888,1248"])[0], 0)

    def test_estimate_brackets_the_measured_position(self):
        # 2026-12-12 實測：1280x720 燒 15 個全形字再轉 1080x1920，字在 x 314–764、下緣 y 1169。
        box = subtitle_layout.libass_box(["這一段剛好十五個全形字的字幕喔"], 1280, 720)
        scale, left, top = subtitle_layout.fitted_rect(1280, 720, 1080, 1920)
        self.assertLessEqual(left + box["left"] * scale, 314)
        self.assertGreaterEqual(left + box["right"] * scale, 764)
        self.assertAlmostEqual(top + box["bottom"] * scale, 1169, delta=12)

    def test_long_line_reaches_the_button_column(self):
        found = subtitle_layout.vertical_findings([(4, ["字" * 26])], 1280, 720)
        self.assertEqual([item["cue"] for item in found], [4])
        self.assertIn("右緣", found[0]["why"])

    def test_square_source_puts_subtitles_below_safe_area_until_margin_is_raised(self):
        found = subtitle_layout.vertical_findings([(1, ["正常的一行字幕"])], 720, 720)
        self.assertIn("下緣", found[0]["why"])
        advice = subtitle_layout.vertical_advice(720, 720, 1080, 1920)
        self.assertEqual(subtitle_layout.vertical_findings([(1, ["正常的一行字幕"])], 720, 720,
                                                           margin_v=advice["min_margin_v"]), [])
        self.assertGreater(advice["min_margin_v"], 42)

    def test_custom_safe_area_is_respected(self):
        cue = [(1, ["正常的一行字幕"])]
        self.assertEqual(subtitle_layout.vertical_findings(cue, 1280, 720), [])
        self.assertTrue(subtitle_layout.vertical_findings(cue, 1280, 720, safe=(120, 288, 888, 1000)))

    @unittest.skipUnless(HAS_FFMPEG, "需要本機 FFmpeg")
    def test_cli_exit_codes(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            wide, square, srt = folder / "wide.mp4", folder / "square.mp4", folder / "s.srt"
            for target, size in ((wide, "640x360"), (square, "360x360")):
                subprocess.run([*FFMPEG, "-f", "lavfi", "-i", f"color=c=gray:size={size}:rate=12:duration=1",
                                str(target)], check=True)
            write_srt(srt, ["正常的一行字幕"])
            self.assertEqual(run_cli(subtitle_layout, ["vertical-check", wide, srt])[0], 0)
            code, _, err = run_cli(subtitle_layout, ["vertical-check", square, srt])
            self.assertEqual(code, subtitle_layout.EXIT_UNSAFE)
            self.assertIn("--margin-v", err)
            self.assertEqual(run_cli(subtitle_layout, ["vertical-check", wide, folder / "none.srt"])[0],
                             subtitle_layout.EXIT_USAGE)


class BurnerOverflowSwitch(unittest.TestCase):
    def test_allow_overflow_goes_on_to_burn(self):
        with TemporaryDirectory() as directory:
            video, srt = Path(directory) / "v.mp4", Path(directory) / "s.srt"
            video.write_bytes(b"x")
            write_srt(srt, ["字"])
            argv = ["burn", str(video), str(srt), "--out", str(Path(directory) / "o.mp4"), "--allow-overflow"]
            with mock.patch.object(sys, "argv", argv), \
                    mock.patch.object(burn_subtitles_ffmpeg, "ffmpeg_command", return_value="ffmpeg"), \
                    mock.patch.object(burn_subtitles_ffmpeg, "supports_subtitles", return_value=True), \
                    mock.patch.object(burn_subtitles_ffmpeg, "resolve_font", return_value=("Test", "Test")), \
                    mock.patch.object(burn_subtitles_ffmpeg, "layout_gate", return_value=False), \
                    mock.patch.object(burn_subtitles_ffmpeg, "run_and_scan", return_value=(7, [])) as burn, \
                    contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(burn_subtitles_ffmpeg.main(), 7)     # 7 是假 ffmpeg 回的代碼，不是 5
            burn.assert_called_once()
            self.assertIn("--allow-overflow", err.getvalue())


class UnusedFlagWarnings(unittest.TestCase):
    def notes(self, *argv):
        args = transcribe_preferred.build_parser().parse_args(["in.wav", "--out", "o.srt", *argv])
        return transcribe_preferred.unused_flag_notes(args)

    def test_fresh_context_with_another_engine_is_called_out(self):
        for engine in ("whisper.cpp", "macwhisper", "groq"):
            notes = self.notes("--local-fresh-context", "--engine", engine)
            self.assertEqual(len(notes), 1, engine)
            self.assertIn(engine, notes[0])
        self.assertEqual(self.notes("--local-fresh-context", "--engine", "faster-whisper"), [])
        self.assertEqual(self.notes("--local-fresh-context"), [])       # auto：Groq 失敗時會用到
        self.assertEqual(self.notes("--engine", "macwhisper"), [])

    def test_router_prints_the_warning(self):
        argv = ["transcribe_preferred", "in.wav", "--out", "o.srt", "--engine", "whisper.cpp",
                "--local-fresh-context", "--dry-run"]
        err = io.StringIO()
        with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(err), \
                mock.patch.object(transcribe_preferred, "whisper_cpp_route", return_value=0):
            self.assertEqual(transcribe_preferred.main(), 0)
        self.assertIn("--local-fresh-context 只對 faster-whisper 有作用", err.getvalue())


class LocalContextSwitch(unittest.TestCase):
    def test_default_keeps_engine_default_and_switch_turns_it_off(self):
        self.assertEqual(transcribe_local.context_options(False), {})
        self.assertEqual(transcribe_local.context_options(True), {"condition_on_previous_text": False})

    def test_router_passes_the_switch_only_when_asked(self):
        def command(**extra):
            args = SimpleNamespace(input=Path("in.wav"), out=Path("out.srt"), raw_json=Path("raw.json"),
                                   local_model="large-v3-turbo", language="zh", dry_run=True,
                                   traditional=False, prompt_file=None, **extra)
            calls = []
            with mock.patch.object(transcribe_preferred, "run_command",
                                   side_effect=lambda cmd, dry_run: calls.append(cmd) or 0):
                transcribe_preferred.faster_whisper_route(args)
            return calls[0]

        self.assertNotIn("--fresh-context", command())
        self.assertNotIn("--fresh-context", command(local_fresh_context=False))
        self.assertIn("--fresh-context", command(local_fresh_context=True))
        parsed = transcribe_preferred.build_parser().parse_args(["in.wav", "--out", "o.srt"])
        self.assertFalse(parsed.local_fresh_context)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_LAYOUT_PROBE_PY_1C22CBDFA5

# video-processing-automation/tests/test_macwhisper_speakers.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_macwhisper_speakers.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_macwhisper_speakers.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_MACWHISPER_SPEAKERS_PY_0656140BFC'
"""transcribe_macwhisper.py turns speaker detection off when the CLI allows it.

Without --no-speakers the MacWhisper CLI follows the app setting, and with
speaker detection on every subtitle line carries a speaker name.
"""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import unittest
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "transcribe_macwhisper.py"

FAKE_MW = textwrap.dedent(
    """\
    #!{python}
    import json, os, sys
    from pathlib import Path
    args = sys.argv[1:]
    if args[:2] == ["transcribe", "--help"]:
        mode = os.environ.get("FAKE_MW_HELP", "")
        if mode == "fail":
            print("Error: license check failed", file=sys.stderr)
            sys.exit(1)
        if mode == "badbytes":
            sys.stdout.buffer.write(b"Usage \\xff\\xfe --speakers/--no-speakers\\n")
            sys.exit(0)
        if mode == "lookalike":
            print("  --no-speakers-names  something else")
            sys.exit(0)
        print("Usage: mw transcribe [OPTIONS] FILE")
        if os.environ.get("FAKE_MW_HAS_FLAG") == "1":
            print("  --speakers/--no-speakers  Enable or disable speaker detection")
        sys.exit(0)
    log = Path(os.environ["FAKE_MW_LOG"])
    log.write_text(json.dumps(args), encoding="utf-8")
    known = {{"transcribe", "--model", "--language", "--format", "--style",
             "--max-chars-per-line", "--output", "--overwrite", "--no-speakers"}}
    flags = [a for a in args if a.startswith("--")]
    if os.environ.get("FAKE_MW_HAS_FLAG") != "1" and "--no-speakers" in flags:
        print("Error: No such option: --no-speakers", file=sys.stderr)
        sys.exit(2)
    out = Path(args[args.index("--output") + 1])
    out.write_text("1\\n00:00:00,000 --> 00:00:01,000\\n測試\\n", encoding="utf-8")
    sys.exit(0)
    """
)


class MacWhisperSpeakersTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.home = root / "home"
        bin_dir = self.home / ".codex" / "python-tools" / "bin"
        bin_dir.mkdir(parents=True)
        fake = bin_dir / "macwhisper-cli"
        fake.write_text(FAKE_MW.format(python=sys.executable), encoding="utf-8")
        fake.chmod(0o755)
        self.log = root / "args.json"
        self.media = root / "clip.wav"
        self.media.write_bytes(b"RIFF0000WAVE")
        self.out = root / "out" / "clip.srt"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def run_script(self, has_flag: bool, help_mode: str = "") -> subprocess.CompletedProcess[str]:
        env = dict(os.environ)
        env.update(
            {
                "HOME": str(self.home),
                "FAKE_MW_LOG": str(self.log),
                "FAKE_MW_HAS_FLAG": "1" if has_flag else "0",
                "FAKE_MW_HELP": help_mode,
                # 只准用這支假的 CLI：MACWHISPER_APP_BINARY 有設時不再找其他位置（PATH 上的 mw、共用包裝檔都會開真的 App）
                "MACWHISPER_APP_BINARY": str(self.home / ".codex" / "python-tools" / "bin" / "macwhisper-cli"),
            }
        )
        env.pop("MACWHISPER_DISABLE", None)   # 這幾個測試要用假的 CLI，所以拿掉模組層的停用設定
        # Run main() with the app's own binary path pointed nowhere, so the real
        # MacWhisper on this machine is never picked up by a test.
        runner = (
            "import sys; from pathlib import Path; "
            f"sys.path.insert(0, {str(SCRIPT.parent)!r}); "
            "import transcribe_macwhisper as m; "
            "m.DEFAULT_BINARY = Path('/nonexistent/MacWhisper.app/Contents/MacOS/mw'); "
            "sys.argv = ['transcribe_macwhisper.py'] + sys.argv[1:]; "
            "sys.exit(m.main())"
        )
        env["PATH"] = "/usr/bin:/bin"
        return subprocess.run(
            [sys.executable, "-c", runner, str(self.media), "--out", str(self.out)],
            env=env,
            capture_output=True,
            text=True,
            stdin=subprocess.DEVNULL,
            timeout=60,
        )

    def test_no_speakers_is_passed_when_supported(self) -> None:
        result = self.run_script(has_flag=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        import json

        args = json.loads(self.log.read_text(encoding="utf-8"))
        self.assertIn("--no-speakers", args)
        self.assertEqual(args[-1], str(self.media), "the input file stays last")
        self.assertTrue(self.out.is_file())

    def test_older_cli_without_flag_still_runs_and_warns(self) -> None:
        result = self.run_script(has_flag=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        import json

        args = json.loads(self.log.read_text(encoding="utf-8"))
        self.assertNotIn("--no-speakers", args)
        self.assertIn("no --no-speakers option", result.stderr)
        self.assertTrue(self.out.is_file())

    def test_failed_help_is_unknown_not_missing(self) -> None:
        result = self.run_script(has_flag=True, help_mode="fail")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("could not read", result.stderr)
        self.assertNotIn("has no --no-speakers option", result.stderr)

    def test_non_utf8_help_does_not_crash(self) -> None:
        result = self.run_script(has_flag=True, help_mode="badbytes")
        self.assertEqual(result.returncode, 0, result.stderr)
        import json

        self.assertIn("--no-speakers", json.loads(self.log.read_text(encoding="utf-8")))

    def test_lookalike_option_is_not_taken_for_the_flag(self) -> None:
        result = self.run_script(has_flag=False, help_mode="lookalike")
        self.assertEqual(result.returncode, 0, result.stderr)
        import json

        self.assertNotIn("--no-speakers", json.loads(self.log.read_text(encoding="utf-8")))

    def test_non_executable_cli_stops_with_2(self) -> None:
        (self.home / ".codex" / "python-tools" / "bin" / "macwhisper-cli").chmod(0o644)
        result = self.run_script(has_flag=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("not executable", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_MACWHISPER_SPEAKERS_PY_0656140BFC

# video-processing-automation/tests/test_media_regressions.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_media_regressions.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_media_regressions.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_MEDIA_REGRESSIONS_PY_E0EC8D8595'
import contextlib
from fractions import Fraction
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import apply_vocab
import clip_cut
import resegment
import review_subtitle_terms
import semantic_subtitles
import smart_cut
import transcribe_groq
import transcribe_local
import transcribe_preferred
import transcribe_whisperx
import validate_srt
import whisperx_client


def word(text, start, end):
    return {"word": text, "start": start, "end": end}


class ClipCutJoints(unittest.TestCase):
    def test_segments_sorted_by_default_and_kept_on_request(self):
        self.assertEqual(clip_cut.parse_segments("00:10-00:12,00:01-00:03"), [(1.0, 3.0), (10.0, 12.0)])
        self.assertEqual(clip_cut.parse_segments("00:10-00:12,00:01-00:03", keep_order=True), [(10.0, 12.0), (1.0, 3.0)])

    def test_overlap_rejected_even_when_order_is_kept(self):
        with self.assertRaises(ValueError):
            clip_cut.parse_segments("00:05-00:08,00:01-00:06", keep_order=True)

    def test_each_joint_gets_a_short_audio_fade(self):
        graph = clip_cut.build_filter([(1.0, 3.0), (10.0, 10.1)], fade=0.03)
        self.assertIn("afade=t=in:st=0:d=0.03,afade=t=out:st=1.970:d=0.03", graph)
        self.assertEqual(graph.count("afade=t=in"), 1)   # the 0.1 s piece is too short to fade
        self.assertNotIn("afade", clip_cut.build_filter([(1.0, 3.0)], fade=0))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs ffmpeg")
    def test_kept_order_cuts_video_and_subtitles_in_that_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            src = tmp / "src.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=160x90:rate=24:duration=4",
                            "-f", "lavfi", "-i", "sine=frequency=440:duration=4", "-shortest",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(src)], check=True)
            srt = tmp / "src.srt"
            srt.write_text("1\n00:00:00,200 --> 00:00:00,800\n開頭\n\n2\n00:00:03,200 --> 00:00:03,800\n結論\n",
                           encoding="utf-8")
            segs = clip_cut.parse_segments("00:03-00:04,00:00-00:01", keep_order=True)
            clip_cut.cut_video(src, segs, tmp / "short.mp4")
            clip_cut.cut_srt(srt, segs, tmp / "short.srt")
            self.assertAlmostEqual(clip_cut.get_duration(tmp / "short.mp4"), 2.0, delta=0.15)
            texts = [e[3][0] for e in clip_cut.parse_srt(tmp / "short.srt")]
            self.assertEqual(texts, ["結論", "開頭"])


class SmartCutKeepRanges(unittest.TestCase):
    def test_keep_accepts_seconds_and_clock_time(self):
        self.assertEqual(smart_cut.parse_keep("4.5-5.5"), (4.5, 5.5))
        self.assertEqual(smart_cut.parse_keep("00:01:00-00:01:30.5"), (60.0, 90.5))
        with self.assertRaises(ValueError):
            smart_cut.parse_keep("10-5")

    def test_keep_ranges_shift_into_the_trial_sample(self):
        self.assertEqual(smart_cut.keep_args([(4.5, 5.5)]), ["--add-in", "4.500s,5.500s"])
        # trial sample starts at 100 s and lasts 45 s: one range is clipped, one is outside and dropped
        self.assertEqual(smart_cut.keep_args([(120.0, 150.0), (300.0, 310.0)], offset=100.0, length=45.0),
                         ["--add-in", "20.000s,45.000s"])


class GroqPostStep(unittest.TestCase):
    def test_post_processing_failure_is_not_a_groq_failure(self):
        args = SimpleNamespace(input=Path("a.wav"), raw_json=Path("a.groq.json"), groq_model="m", language="zh",
                               dry_run=True, prompt_file=None, prompt=None)
        with mock.patch.object(transcribe_preferred, "run_command", return_value=0), \
             mock.patch.object(transcribe_preferred, "prompt_args", return_value=[]), \
             mock.patch.object(transcribe_preferred, "resegment_route", return_value=2):
            self.assertEqual(transcribe_preferred.groq_route(args), transcribe_preferred.POST_STEP_FAILED + 2)
        with mock.patch.object(transcribe_preferred, "run_command", return_value=5), \
             mock.patch.object(transcribe_preferred, "prompt_args", return_value=[]):
            self.assertEqual(transcribe_preferred.groq_route(args), 5)   # a real Groq failure still falls back

    def test_exit_code_six_has_a_reason(self):
        self.assertEqual(transcribe_preferred.groq_failure_reason(6, {}), "groq-compress-failed-see-log")


class SubtitleBoundaries(unittest.TestCase):
    def test_mid_sentence_silence_does_not_erase_later_words(self):
        entries = [(0.0, 8.0, "停一下再繼續說完整句子"), (9.0, 10.0, "下一句")]
        self.assertEqual(resegment.adjust_entries_to_silence(entries, [(2.0, 3.0)]), (entries, 0))

    def test_next_subtitle_waits_for_speech_after_a_pause(self):
        # Whisper 把停頓算進下一句第一個字（3.0 起），實際 3.0–4.0 沒聲音：下一段改從 4.0 出現
        entries = [(0.0, 3.0, "完整句。"), (3.0, 6.0, "下一句")]
        actual, shifted = resegment.adjust_entries_to_silence(entries, [(3.0, 4.0)], [1.0, 4.5])
        self.assertEqual(actual, [(0.0, 3.0, "完整句。"), (4.0, 6.0, "下一句")])
        self.assertEqual(shifted, 1)

    def test_end_never_moves_earlier_and_may_extend_to_the_pause(self):
        entries = [(0.0, 3.0, "完整句。"), (3.5, 6.0, "下一句")]
        actual, _ = resegment.adjust_entries_to_silence(entries, [(3.2, 3.5)], [1.0, 4.0])
        self.assertEqual(actual, [(0.0, 3.2, "完整句。"), (3.5, 6.0, "下一句")])

    def test_silence_covering_the_first_word_is_not_trusted(self):
        # 靜音一路到 5.0，比下一段第一個字的結束（4.0）還晚：兩邊對不上，時間碼不動
        entries = [(0.0, 3.0, "完整句。"), (3.0, 6.0, "下一句")]
        self.assertEqual(resegment.adjust_entries_to_silence(entries, [(3.0, 5.0)], [1.0, 4.0]), (entries, 0))

    def test_shift_needs_enough_display_time_left(self):
        entries = [(0.0, 3.0, "完整句。"), (3.0, 4.2, "下一句")]
        actual, shifted = resegment.adjust_entries_to_silence(entries, [(3.0, 4.0)])
        self.assertEqual((actual, shifted), (entries, 0))

    def test_unfinished_silence_never_moves_the_next_start(self):
        entries = [(0.0, 3.0, "完整句。"), (3.0, 6.0, "下一句")]
        actual, shifted = resegment.adjust_entries_to_silence(entries, [(3.0, float("inf"))], [1.0, 4.0])
        self.assertEqual((actual, shifted), (entries, 0))

    def test_first_word_ends_must_match_entries(self):
        with self.assertRaises(ValueError):
            resegment.adjust_entries_to_silence([(0, 1, "a"), (2, 3, "b")], [(1.0, 2.0)], [1.0])

    def test_orphan_rescue_does_not_cross_long_pause(self):
        chunks = [[word("未完成", 0, 1)], [word("字。", 5, 5.4)]]
        self.assertEqual(len(resegment.merge_orphan_sentence_tails(chunks)), 2)

    def test_short_final_tail_keeps_long_pause(self):
        words = [word("完整句。", 0, 1), word("是。", 5, 5.3)]
        chunks = resegment.resegment(words, [{"end": 1}, {"end": 5.3}])
        self.assertEqual(len(chunks), 2)
        self.assertEqual(chunks[1][0]["start"], 5)

    def test_nearby_punctuation_guard_stops_at_pause(self):
        self.assertFalse(resegment.has_nearby_punctuation([word("程", 0, 1), word("式。", 5, 5.3)], 0))

    def test_contiguous_orphan_rescue_preserves_text(self):
        chunks = [[word("應用程", 0, 1)], [word("式。", 1.1, 1.4), word("接著", 1.5, 2)]]
        result = resegment.merge_orphan_sentence_tails(chunks)
        self.assertEqual("".join(item["word"] for item in result[0]), "應用程式。")
        self.assertEqual("".join(item["word"] for chunk in result for item in chunk), "應用程式。接著")

    @unittest.skipUnless(shutil.which("ffmpeg"), "需要本機 FFmpeg")
    def test_detected_internal_silence_preserves_full_sentence(self):
        with tempfile.TemporaryDirectory() as directory:
            audio = Path(directory) / "pause.wav"
            subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                            "-f", "lavfi", "-i", "aevalsrc=if(between(t\\,1\\,2)\\,0\\,0.2*sin(2*PI*440*t)):s=16000:d=3",
                            str(audio)], check=True)
            silences = resegment.detect_silence(audio)
            self.assertTrue(any(0.9 < start < 1.1 and 1.9 < end < 2.1 for start, end in silences))
            entries = [(0.0, 3.0, "停頓之前與停頓之後的完整句")]
            self.assertEqual(resegment.adjust_entries_to_silence(entries, silences), (entries, 0))

    @unittest.skipUnless(shutil.which("ffmpeg"), "需要本機 FFmpeg")
    def test_cli_leaves_a_gap_where_the_real_pause_is(self):
        """整支跑 resegment.py：Whisper 式的連續時間戳，實際 1–2 秒沒聲音，第二段要從約 2 秒才出現。"""
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            audio = folder / "pause.wav"
            subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                            "-f", "lavfi", "-i", "aevalsrc=if(between(t\\,1\\,2)\\,0\\,0.2*sin(2*PI*440*t)):s=16000:d=3.5",
                            str(audio)], check=True)
            data = {"words": [word("第一句。", 0.0, 1.0), word("第二", 1.0, 2.6), word("句。", 2.6, 3.4)],
                    "segments": [{"end": 1.0}, {"end": 3.4}]}
            (folder / "w.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            with mock.patch.object(sys, "argv", ["resegment.py", str(folder / "w.json"), "--out",
                                                 str(folder / "o.srt"), "--audio", str(audio)]), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(resegment.main(), 0)
            blocks = (folder / "o.srt").read_text(encoding="utf-8").strip().split("\n\n")
            self.assertEqual(len(blocks), 2)
            second_start = blocks[1].splitlines()[1].split(" --> ")[0]
            self.assertTrue("00:00:01,9" <= second_start <= "00:00:02,100", second_start)
            self.assertTrue(blocks[0].splitlines()[1].startswith("00:00:00,000 --> 00:00:01,"))


class SemanticBoundaries(unittest.TestCase):
    def setUp(self):
        self.words = [word("你好", 0, 1), word(" 世界。", 1.2, 2)]

    def test_exact_join_and_real_word_times(self):
        self.assertEqual(semantic_subtitles.semantic_entries(self.words, ["你好", " 世界。"]),
                         [(0, 1, "你好"), (1.2, 2, " 世界。")])

    def test_whitespace_is_not_silently_removed(self):
        with self.assertRaises(ValueError):
            semantic_subtitles.semantic_entries(self.words, ["你好", "世界。"])

    def test_boundary_inside_word_is_rejected(self):
        with self.assertRaises(ValueError):
            semantic_subtitles.semantic_entries(self.words, ["你", "好 世界。"])

    def test_nonfinite_or_overlapping_word_times_are_rejected(self):
        for bad_words in ([word("字", 0, float("nan"))], [word("甲", 0, 2), word("乙", 1, 3)]):
            with self.assertRaises(ValueError):
                semantic_subtitles.word_records({"words": bad_words})


class VocabularyReview(unittest.TestCase):
    def test_scoped_rule_and_cross_block_rule_preserve_headers(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output, vocab = root / "raw.srt", root / "clean.srt", root / "vocabulary.md"
            source.write_text("1\n00:00:00,000 --> 00:00:01,000\nApple Notebook\n\n2\n00:00:01,100 --> 00:00:02,000\n LM Apple\n", encoding="utf-8")
            vocab.write_text("Notebook LM=>NotebookLM\n", encoding="utf-8")
            apply_vocab.process_srt(source, output, vocab, [("1", "Apple", "蘋果")])
            self.assertEqual(validate_srt.validate(source, output), 0)
            body = output.read_text(encoding="utf-8")
            self.assertIn("蘋果", body)
            self.assertIn(" Apple", body)
            self.assertIn("NotebookLM", "".join(line for line in body.splitlines() if "-->" not in line and not line.isdigit()))

    def test_confirmed_scoped_correction_is_not_replaced_again(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output = root / "raw.srt", root / "clean.srt"
            source.write_text("1\n00:00:00,000 --> 00:00:01,000\nCodex\n")
            apply_vocab.process_srt(source, output, scoped_rules=[("1", "Codex", "CloudX")])
            self.assertIn("CloudX", output.read_text())
            self.assertNotIn("Codex", output.read_text())

    def test_unknown_scoped_segment_does_not_write(self):
        with tempfile.TemporaryDirectory() as directory:
            source, output = Path(directory) / "raw.srt", Path(directory) / "clean.srt"
            source.write_text("1\n00:00:00,000 --> 00:00:01,000\n原文\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                apply_vocab.process_srt(source, output, scoped_rules=[("9", "原文", "修正")])
            self.assertFalse(output.exists())

    def test_review_only_finds_requested_terms(self):
        content = "1\n00:00:00,000 --> 00:00:01,000\nGemini 原文\n"
        self.assertEqual(len(review_subtitle_terms.review_rows(content, ["gem"])), 1)
        self.assertEqual(review_subtitle_terms.review_rows(content, []), [])

    def test_empty_term_list_is_reported_as_not_run(self):
        with tempfile.TemporaryDirectory() as directory:
            source, output = Path(directory) / "raw.srt", Path(directory) / "review.md"
            source.write_text("1\n00:00:00,000 --> 00:00:01,000\n原文\n", encoding="utf-8")
            with mock.patch.object(sys, "argv", ["review", str(source), "--out", str(output)]):
                self.assertEqual(review_subtitle_terms.main(), 0)
            self.assertIn("本次未審查", output.read_text(encoding="utf-8"))


class LocalTranscription(unittest.TestCase):
    def test_collects_compatible_words_without_loading_model(self):
        segments = [SimpleNamespace(start=0, end=1, text="你好", words=[SimpleNamespace(start=0, end=1, word="你好")])]
        data = transcribe_local.collect_transcript(iter(segments), SimpleNamespace(language="zh", language_probability=1))
        self.assertEqual(data["words"], [word("你好", 0, 1)])
        self.assertEqual(data["engine"], "faster-whisper")

    def test_faster_route_uses_same_json_resegment_chain(self):
        args = SimpleNamespace(input=Path("input.wav"), out=Path("out.srt"), raw_json=Path("raw.json"),
                               local_model="large-v3-turbo", language="zh", dry_run=True, traditional=True)
        calls = []
        with mock.patch.object(transcribe_preferred, "run_command", side_effect=lambda command, dry_run: calls.append(command) or 0):
            self.assertEqual(transcribe_preferred.faster_whisper_route(args), 0)
        self.assertIn("--json-only", calls[0])
        self.assertEqual(Path(calls[1][1]).name, "convert_json_traditional.py")
        self.assertEqual(Path(calls[2][1]).name, "resegment.py")


class FrameRateHandling(unittest.TestCase):
    def test_cfr_probe_and_non_default_rate(self):
        data = {"streams": [{"index": 0, "avg_frame_rate": "24/1", "r_frame_rate": "24/1"}],
                "frames": [{"best_effort_timestamp_time": str(index / 24)} for index in range(8)]}
        with mock.patch.object(smart_cut.subprocess, "run", return_value=SimpleNamespace(stdout=json.dumps(data))):
            self.assertEqual(smart_cut.inspect_frame_timing(Path("input.mp4")), (False, "24"))

    def test_variable_timestamps_detected_with_equal_metadata_rates(self):
        data = {"streams": [{"avg_frame_rate": "24/1", "r_frame_rate": "24/1"}],
                "frames": [{"best_effort_timestamp_time": value} for value in ["0", "0.04", "0.12"]]}
        with mock.patch.object(smart_cut.subprocess, "run", return_value=SimpleNamespace(stdout=json.dumps(data))):
            self.assertTrue(smart_cut.inspect_frame_timing(Path("input.mp4"))[0])

    def test_audio_first_stream_is_normalized(self):
        data = {"streams": [{"index": 1, "avg_frame_rate": "25/1", "r_frame_rate": "25/1"}], "frames": []}
        with mock.patch.object(smart_cut.subprocess, "run", return_value=SimpleNamespace(stdout=json.dumps(data))):
            self.assertEqual(smart_cut.inspect_frame_timing(Path("input.mp4")), (True, "25"))

    def test_unreadable_probe_does_not_claim_cfr(self):
        with mock.patch.object(smart_cut.subprocess, "run", return_value=SimpleNamespace(stdout="{}")):
            with self.assertRaises(ValueError):
                smart_cut.inspect_frame_timing(Path("input.mp4"))

    def test_normalization_uses_distinct_temporary_paths_and_cleans_them(self):
        with tempfile.TemporaryDirectory() as directory:
            source, output = Path(directory) / "input.mp4", Path(directory) / "output.mp4"
            source.write_bytes(b"fixture")
            temp_paths = []

            def fake_editor(command):
                Path(command[command.index("-o") + 1]).write_bytes(b"cut")
                return 0

            with mock.patch.object(sys, "argv", ["smart_cut", str(source), "--out", str(output)]), \
                 mock.patch.object(smart_cut, "check_deps", return_value=["auto-editor"]), \
                 mock.patch.object(smart_cut, "inspect_frame_timing", return_value=(True, "24")), \
                 mock.patch.object(smart_cut, "convert_to_constant_rate", side_effect=lambda source, target, rate: temp_paths.append(target)), \
                 mock.patch.object(smart_cut.subprocess, "call", side_effect=fake_editor), \
                 mock.patch.object(smart_cut, "stream_types", return_value={"video", "audio"}), \
                 mock.patch.object(smart_cut, "detect_black_segments", return_value=[]), \
                 mock.patch.object(smart_cut, "get_duration", return_value=1):
                smart_cut.main()
                smart_cut.main()
            self.assertNotEqual(temp_paths[0], temp_paths[1])
            self.assertTrue(all(not target.parent.exists() for target in temp_paths))
            self.assertEqual(output.read_bytes(), b"cut")

    def test_preprocessing_failure_never_starts_editor(self):
        with tempfile.TemporaryDirectory() as directory:
            source, output = Path(directory) / "input.mp4", Path(directory) / "output.mp4"
            source.write_bytes(b"fixture")
            with mock.patch.object(sys, "argv", ["smart_cut", str(source), "--out", str(output)]), \
                 mock.patch.object(smart_cut, "check_deps", return_value=["auto-editor"]), \
                 mock.patch.object(smart_cut, "inspect_frame_timing", return_value=(True, "24")), \
                 mock.patch.object(smart_cut, "convert_to_constant_rate", side_effect=ValueError("failed")), \
                 mock.patch.object(smart_cut, "get_duration", return_value=60), \
                 mock.patch.object(smart_cut, "stream_types", return_value={"video", "audio"}), \
                 mock.patch.object(smart_cut.subprocess, "call") as editor:
                with self.assertRaises(SystemExit):
                    smart_cut.main()
                editor.assert_not_called()

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "需要本機 FFmpeg")
    def test_synthetic_vfr_is_normalized_to_selected_rate(self):
        with tempfile.TemporaryDirectory() as directory:
            source, output = Path(directory) / "vfr.mp4", Path(directory) / "cfr.mp4"
            subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                            "-f", "lavfi", "-i", "testsrc2=size=160x90:rate=24:duration=2",
                            "-vf", "setpts=if(lt(N\\,24)\\,N/(24*TB)\\,(1+(N-24)/12)/TB)",
                            "-fps_mode", "vfr", "-c:v", "libx264", str(source)], check=True)
            self.assertTrue(smart_cut.inspect_frame_timing(source)[0])
            smart_cut.convert_to_constant_rate(source, output, "24")
            variable, target = smart_cut.inspect_frame_timing(output)
            self.assertFalse(variable)
            self.assertEqual(Fraction(target), 24)


class GroqHttpErrorCodes(unittest.TestCase):
    def test_quota_and_server_errors_have_their_own_exit_codes(self):
        self.assertEqual(transcribe_groq.http_error_exit(429), transcribe_groq.EXIT_RATE_LIMIT)
        for code in (500, 502, 503, 504):
            self.assertEqual(transcribe_groq.http_error_exit(code), transcribe_groq.EXIT_SERVER)
        self.assertEqual(transcribe_groq.http_error_exit(413), transcribe_groq.EXIT_TOO_LARGE)
        self.assertEqual(transcribe_groq.http_error_exit(401), transcribe_groq.EXIT_NO_KEY)
        self.assertEqual(transcribe_groq.http_error_exit(400), transcribe_groq.EXIT_BAD_REQUEST)
        self.assertEqual(transcribe_groq.http_error_exit(404), 1)
        self.assertEqual(len({transcribe_groq.EXIT_RATE_LIMIT, transcribe_groq.EXIT_SERVER, transcribe_groq.EXIT_TOO_LARGE,
                              transcribe_groq.EXIT_NETWORK, transcribe_groq.EXIT_NO_KEY, transcribe_groq.EXIT_COMPRESS,
                              transcribe_groq.EXIT_BAD_REQUEST, 1}), 8)

    def test_bad_request_has_a_readable_fallback_reason(self):
        self.assertEqual(self.run_with_http_error(400), 9)
        self.assertEqual(transcribe_preferred.groq_failure_reason(9, {}),
                         "groq-bad-request-http-400-check-model-language-prompt-or-audio")

    def test_key_file_written_as_env_line_or_quoted_still_works(self):
        fake = "gsk_TESTONLYfakeKey000000"  # fake test key（gsk_ 後至少 16 個英數）, secret-scan: allow
        self.assertEqual(transcribe_groq.extract_key(f"GROQ_API_KEY={fake}\n"), fake)
        self.assertEqual(transcribe_groq.extract_key(f'"{fake}"'), fake)
        self.assertEqual(transcribe_groq.extract_key(f"  {fake}  \n"), fake)
        with self.assertRaises(transcribe_groq.KeyFormatError):
            transcribe_groq.extract_key("   \n")

    def test_empty_key_file_stops_before_any_upload(self):
        with tempfile.TemporaryDirectory() as home:
            secrets = Path(home) / ".codex" / "secrets"
            secrets.mkdir(parents=True)
            (secrets / "groq_api_key").write_text("\n", encoding="utf-8")
            env = {key: value for key, value in os.environ.items() if key != "GROQ_API_KEY"}
            with mock.patch.dict(os.environ, env, clear=True), \
                 mock.patch.object(transcribe_groq.Path, "home", return_value=Path(home)), \
                 contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as stop:
                    transcribe_groq.load_api_key()
            self.assertEqual(stop.exception.code, transcribe_groq.EXIT_NO_KEY)

    FAKE_KEY = "gsk_TESTONLYfakeKey000000"  # fake test key, secret-scan: allow
    # 2026-12-15 實測：免費方案超過每小時音訊秒數時，Groq 回 413 帶這種內容（組織代號換成假的）
    QUOTA_413 = json.dumps({"error": {
        "message": "Rate limit reached for model `whisper-large-v3-turbo` in organization `org_TESTONLY` service tier "
                   "`on_demand` on seconds of audio per hour (ASPH): Limit 1800, Requested 2930, please try again in "
                   "37m12.5s. Need more tokens? Upgrade to Dev Tier today.",
        "type": "seconds", "code": "rate_limit_exceeded"}}).encode()
    TOO_LARGE_413 = json.dumps({"error": {"message": "Request Entity Too Large", "type": "invalid_request_error",
                                          "code": "request_too_large"}}).encode()

    def run_with_http_error_output(self, status, body=b'{"error":"x"}'):
        """跑 transcribe_groq.main，urlopen 丟假的 HTTP 錯誤；回傳（結束代碼, stderr）。"""
        import urllib.error
        with tempfile.TemporaryDirectory() as directory:
            audio = Path(directory) / "a.wav"
            audio.write_bytes(b"RIFF0000WAVE")
            fp = body if hasattr(body, "read") else io.BytesIO(body)
            error = urllib.error.HTTPError(transcribe_groq.GROQ_URL, status, "error", {}, fp)
            argv = ["transcribe_groq", str(audio), "--out", str(Path(directory) / "a.groq.json")]
            stderr = io.StringIO()
            with mock.patch.dict(os.environ, {"GROQ_API_KEY": self.FAKE_KEY}), \
                 mock.patch.object(sys, "argv", argv), \
                 mock.patch.object(transcribe_groq.urllib.request, "urlopen", side_effect=error), \
                 contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(stderr):
                return transcribe_groq.main(), stderr.getvalue()

    def run_with_http_error(self, status, body=b'{"error":"x"}'):
        return self.run_with_http_error_output(status, body)[0]

    def test_main_returns_distinct_codes_for_429_and_5xx(self):
        self.assertEqual(self.run_with_http_error(429), 7)
        self.assertEqual(self.run_with_http_error(503), 8)

    def test_413_audio_quota_is_rate_limit_not_too_large(self):
        result, err = self.run_with_http_error_output(413, self.QUOTA_413)
        self.assertEqual(result, transcribe_groq.EXIT_RATE_LIMIT)
        summary = [line for line in err.splitlines() if "額度用完" in line]
        self.assertEqual(len(summary), 1, err)
        for expected in ("ASPH", "Limit 1800", "Requested 2930", "37m12.5s"):
            self.assertIn(expected, summary[0])
        self.assertNotIn(self.FAKE_KEY, err)

    def test_413_rate_limit_recognised_by_message_alone(self):
        no_code = '{"error": {"message": "Rate limit reached: Limit 1800, Requested 2930"}}'
        self.assertEqual(transcribe_groq.http_error_exit(413, no_code), transcribe_groq.EXIT_RATE_LIMIT)
        self.assertEqual(transcribe_groq.http_error_exit(413, "Rate limit reached"), transcribe_groq.EXIT_RATE_LIMIT)
        self.assertIn("類型不明", transcribe_groq.rate_limit_summary(no_code))
        self.assertIn("Limit 1800, Requested 2930", transcribe_groq.rate_limit_summary(no_code))

    def test_real_too_large_413_stays_too_large(self):
        result, err = self.run_with_http_error_output(413, self.TOO_LARGE_413)
        self.assertEqual(result, transcribe_groq.EXIT_TOO_LARGE)
        self.assertNotIn("額度用完", err)
        self.assertEqual(self.run_with_http_error(413), transcribe_groq.EXIT_TOO_LARGE)
        self.assertEqual(transcribe_groq.http_error_exit(413, "<html>413 Request Entity Too Large</html>"),
                         transcribe_groq.EXIT_TOO_LARGE)

    def test_413_with_unreadable_body_keeps_status_code_judgement(self):
        class BrokenBody(io.BytesIO):
            def read(self, *args):
                raise ConnectionResetError("reset while reading error body")

        self.assertEqual(self.run_with_http_error(413, BrokenBody()), transcribe_groq.EXIT_TOO_LARGE)
        self.assertEqual(transcribe_groq.http_error_exit(413, None), transcribe_groq.EXIT_TOO_LARGE)

    def run_router_with_groq_error(self, status, body):
        """跑 transcribe_preferred.main：transcribe_groq.py 在同一個程序裡跑、拿到假的 HTTP 錯誤，WhisperX 假裝成功。"""
        import urllib.error

        def fake_run(command, dry_run):
            if Path(command[1]).name != "transcribe_groq.py":
                return 0   # WhisperX、簡轉繁、斷句都當作成功
            error = urllib.error.HTTPError(transcribe_groq.GROQ_URL, status, "error", {}, io.BytesIO(body))
            with mock.patch.object(sys, "argv", ["transcribe_groq", *command[2:]]), \
                 mock.patch.object(transcribe_groq.urllib.request, "urlopen", side_effect=error):
                return transcribe_groq.main()

        with tempfile.TemporaryDirectory() as directory:
            audio = Path(directory) / "a.wav"
            audio.write_bytes(b"RIFF0000WAVE")
            argv = ["transcribe_preferred", str(audio), "--out", str(Path(directory) / "a.srt"),
                    "--allow-cloud", "--language", "zh"]
            stdout = io.StringIO()
            with mock.patch.dict(os.environ, {"GROQ_API_KEY": self.FAKE_KEY}), \
                 mock.patch.object(sys, "argv", argv), \
                 mock.patch.object(transcribe_preferred, "run_command", side_effect=fake_run), \
                 mock.patch.object(transcribe_preferred, "find_whisperx_python", return_value="whisperx-python"), \
                 contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(io.StringIO()):
                result = transcribe_preferred.main()
            return result, stdout.getvalue()

    def test_router_reports_413_audio_quota_as_rate_limit(self):
        result, out = self.run_router_with_groq_error(413, self.QUOTA_413)
        self.assertEqual(result, 0)
        self.assertIn("fallback=whisperx reason=groq-rate-limit-or-quota-http-429", out)
        self.assertNotIn("too-large", out)
        self.assertIn("engine_used=whisperx", out)

    def test_router_still_reports_real_413_as_too_large(self):
        result, out = self.run_router_with_groq_error(413, self.TOO_LARGE_413)
        self.assertEqual(result, 0)
        self.assertIn("fallback=whisperx reason=groq-file-too-large-after-compression", out)

    def test_router_reason_tells_quota_from_server_error(self):
        quota = transcribe_preferred.groq_failure_reason(7, {})
        server = transcribe_preferred.groq_failure_reason(8, {})
        self.assertIn("429", quota)
        self.assertIn("quota", quota)
        self.assertIn("5xx", server)
        self.assertIn("server", server)


class RouterSilenceAlignment(unittest.TestCase):
    def resegment_command(self, **extra):
        values = dict(input=Path("cut.wav"), out=Path("out.srt"), raw_json=Path("raw.json"), local_model="large-v3-turbo",
                      language="zh", dry_run=True, traditional=False)
        values.update(extra)
        calls = []
        with mock.patch.object(transcribe_preferred, "run_command",
                               side_effect=lambda command, dry_run: calls.append(command) or 0):
            self.assertEqual(transcribe_preferred.faster_whisper_route(SimpleNamespace(**values)), 0)
        return next(command for command in calls if Path(command[1]).name == "resegment.py")

    def test_transcribed_input_is_passed_as_audio_by_default(self):
        command = self.resegment_command()
        self.assertEqual(command[command.index("--audio") + 1], "cut.wav")

    def test_explicit_audio_wins(self):
        command = self.resegment_command(audio=Path("cut.mp4"))
        self.assertEqual(command[command.index("--audio") + 1], "cut.mp4")

    def test_alignment_can_be_switched_off(self):
        self.assertNotIn("--audio", self.resegment_command(no_silence_align=True))

    def test_cli_parses_new_options(self):
        args = transcribe_preferred.build_parser().parse_args(["in.wav", "--out", "o.srt", "--audio", "cut.mp4"])
        self.assertEqual(args.audio, Path("cut.mp4"))
        self.assertFalse(args.no_silence_align)


class EnglishFillerWords(unittest.TestCase):
    def test_english_discourse_markers_are_not_orphan_tails(self):
        for marker in (" So,", " Well,", " Okay,", " so,"):
            chunks = [[word(" I", 0, 0.2), word(" think", 0.2, 0.5)], [word(marker, 0.6, 0.8), word(" next", 0.9, 1.2)]]
            result = resegment.merge_orphan_sentence_tails([list(chunk) for chunk in chunks])
            self.assertEqual(len(result[0]), 2, marker)

    def test_real_short_tail_is_still_rescued(self):
        # 半形句點不在標點集裡，所以對照組用逗號
        chunks = [[word(" the", 0, 0.2), word(" next", 0.2, 0.5)], [word(" one,", 0.6, 0.8), word(" then", 0.9, 1.2)]]
        self.assertEqual(len(resegment.merge_orphan_sentence_tails(chunks)[0]), 3)

    def test_nearby_marker_does_not_block_a_cut(self):
        words = [word(" done", 0, 0.5), word(" Right,", 0.6, 0.9)]
        self.assertFalse(resegment.has_nearby_punctuation(words, 0))
        self.assertTrue(resegment.has_nearby_punctuation([word(" done", 0, 0.5), word(" it,", 0.6, 0.9)], 0))


class SemanticDisplayTime(unittest.TestCase):
    def test_short_cue_extends_only_into_the_gap(self):
        entries = [(0.0, 0.3, "這是七個字的句子"), (0.9, 3.0, "下一句話已經夠長了吧")]
        result, extended = semantic_subtitles.extend_display(entries)
        self.assertEqual(extended, 1)
        self.assertAlmostEqual(result[0][1], 0.85)        # 需要 8/7 秒，但下一句 0.9 秒開始，留 0.05 秒
        self.assertEqual(result[1], entries[1])

    def test_cue_gets_minimum_display_when_room_allows(self):
        result, _ = semantic_subtitles.extend_display([(0.0, 0.2, "好"), (5.0, 6.0, "下一句")])
        self.assertAlmostEqual(result[0][1], 0.8)
        result, _ = semantic_subtitles.extend_display([(0.0, 0.2, "這段字很多所以要比較久才能讀完喔")], rate=7.0)
        self.assertAlmostEqual(result[0][1], 1.2)          # 最後一段最多往後延 1 秒

    def test_never_shrinks_or_overlaps(self):
        entries = [(0.0, 0.5, "很長很長很長很長很長的一句"), (0.5, 0.7, "緊接"), (2.0, 2.5, "末")]
        result, _ = semantic_subtitles.extend_display(entries)
        for (start, end, _), (old_start, old_end, _) in zip(result, entries):
            self.assertEqual(start, old_start)
            self.assertGreaterEqual(end, old_end)
        for current, following in zip(result, result[1:]):
            self.assertLessEqual(current[1], following[0])

    def test_english_counts_as_half_width_and_punctuation_is_free(self):
        self.assertEqual(semantic_subtitles.display_width("Hi，你好。"), 3.0)

    def test_cli_writes_extended_times(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            raw, parts, out = root / "raw.json", root / "segments.json", root / "semantic.srt"
            raw.write_text(json.dumps({"words": [word("好", 0, 0.2), word("下一句", 3.0, 4.0)]}), encoding="utf-8")
            parts.write_text(json.dumps(["好", "下一句"]), encoding="utf-8")
            argv = ["semantic", str(raw), "--segments", str(parts), "--out", str(out)]
            with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(semantic_subtitles.main(), 0)
            self.assertIn("00:00:00,000 --> 00:00:00,800", out.read_text(encoding="utf-8"))
            with mock.patch.object(sys, "argv", [*argv, "--no-extend"]), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(semantic_subtitles.main(), 0)
            self.assertIn("00:00:00,000 --> 00:00:00,200", out.read_text(encoding="utf-8"))


class WhisperXRouting(unittest.TestCase):
    """2026-12-15 起的正式順序：Groq → WhisperX → faster-whisper → MacWhisper；多人講者直接 WhisperX。"""

    def run_router(self, extra_args, results=None, whisperx_python="whisperx-python", probe_turns=None, cloud=True):
        """跑 transcribe_preferred.main；results 依腳本名稱給結束代碼（沒列到的算成功），回傳 (結束碼, stdout, 呼叫清單)。"""
        results = results or {}
        calls = []

        def fake_run(command, dry_run):
            name = Path(command[1]).name
            calls.append(command)
            if name == "transcribe_whisperx.py" and "--diarize-only" in command and probe_turns is not None:
                target = Path(command[command.index("--speakers-json") + 1])
                target.write_text(json.dumps({"turns": probe_turns}), encoding="utf-8")
            code = results.get(name, 0)
            return code.pop(0) if isinstance(code, list) else code

        with tempfile.TemporaryDirectory() as directory:
            audio = Path(directory) / "a.wav"
            audio.write_bytes(b"RIFF0000WAVE")
            argv = ["transcribe_preferred", str(audio), "--out", str(Path(directory) / "a.srt"), *extra_args]
            stdout = io.StringIO()
            with mock.patch.object(sys, "argv", argv), \
                 mock.patch.object(transcribe_preferred, "run_command", side_effect=fake_run), \
                 mock.patch.object(transcribe_preferred, "cloud_is_approved", return_value=cloud), \
                 mock.patch.object(transcribe_preferred, "find_whisperx_python", return_value=whisperx_python), \
                 contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(io.StringIO()):
                result = transcribe_preferred.main()
            return result, stdout.getvalue(), calls

    @staticmethod
    def scripts(calls):
        return [Path(command[1]).name for command in calls]

    def test_groq_failure_goes_to_whisperx(self):
        result, out, calls = self.run_router(["--language", "zh"], {"transcribe_groq.py": 7})
        self.assertEqual(result, 0)
        self.assertIn("fallback=whisperx reason=groq-rate-limit-or-quota-http-429", out)
        self.assertIn("engine_used=whisperx", out)
        self.assertNotIn("transcribe_local.py", self.scripts(calls))
        whisperx_call = next(c for c in calls if Path(c[1]).name == "transcribe_whisperx.py")
        self.assertEqual(whisperx_call[0], "whisperx-python")
        self.assertNotIn("--diarize", whisperx_call)

    def test_whisperx_failure_goes_to_faster_whisper_then_macwhisper(self):
        result, out, calls = self.run_router(["--language", "zh"], {"transcribe_groq.py": 4,
                                                                    "transcribe_whisperx.py": 5,
                                                                    "transcribe_local.py": 1})
        self.assertEqual(result, 0)
        self.assertIn("fallback=faster-whisper reason=whisperx-align-failed-no-align-model-for-language", out)
        self.assertIn("fallback=macwhisper reason=faster-whisper-exit-1", out)
        self.assertIn("engine_used=macwhisper", out)
        self.assertEqual([s for s in self.scripts(calls) if s.startswith("transcribe_")],
                         ["transcribe_groq.py", "transcribe_whisperx.py", "transcribe_local.py", "transcribe_macwhisper.py"])

    def test_without_cloud_approval_whisperx_runs_first(self):
        result, out, calls = self.run_router([], cloud=False)
        self.assertEqual(result, 0)
        self.assertIn("skip=groq reason=cloud-upload-not-approved", out)
        self.assertIn("engine_used=whisperx", out)
        self.assertNotIn("transcribe_groq.py", self.scripts(calls))

    def test_missing_whisperx_runtime_falls_back_to_faster_whisper(self):
        result, out, calls = self.run_router([], cloud=False, whisperx_python=None)
        self.assertEqual(result, 0)
        self.assertIn("fallback=faster-whisper reason=whisperx-runtime-missing", out)
        self.assertIn("engine_used=faster-whisper", out)
        self.assertNotIn("transcribe_whisperx.py", self.scripts(calls))

    def test_whisperx_post_step_failure_skips_faster_whisper(self):
        result, out, calls = self.run_router(["--traditional"], {"convert_json_traditional.py": 1}, cloud=False)
        self.assertEqual(result, 0)
        self.assertIn("fallback=macwhisper reason=whisperx-ok-post-step-failed-exit-1", out)
        self.assertNotIn("transcribe_local.py", self.scripts(calls))

    def test_explicit_whisperx_engine_does_not_fall_back(self):
        result, out, calls = self.run_router(["--engine", "whisperx"], {"transcribe_whisperx.py": 4})
        self.assertEqual(result, 4)
        self.assertEqual(self.scripts(calls), ["transcribe_whisperx.py"])

    def test_speakers_on_skips_groq_and_asks_for_labels(self):
        result, out, calls = self.run_router(["--speakers", "on", "--allow-cloud"])
        self.assertEqual(result, 0)
        self.assertNotIn("transcribe_groq.py", self.scripts(calls))
        self.assertIn("route=whisperx model=large-v3-turbo speakers=on reason=multi-speaker-skips-groq", out)
        self.assertIn("engine_used=whisperx speakers_json=", out)
        whisperx_call = next(c for c in calls if Path(c[1]).name == "transcribe_whisperx.py")
        self.assertIn("--diarize", whisperx_call)
        self.assertEqual(whisperx_call[whisperx_call.index("--min-speakers") + 1], "2")
        self.assertTrue(whisperx_call[whisperx_call.index("--speakers-json") + 1].endswith("a.speakers.json"))
        resegment_call = next(c for c in calls if Path(c[1]).name == "resegment.py")
        self.assertIn("--speaker-labels", resegment_call)

    def test_speakers_on_failure_has_no_fallback(self):
        result, out, calls = self.run_router(["--speakers", "on"], {"transcribe_whisperx.py": 6})
        self.assertEqual(result, 6)
        self.assertEqual(self.scripts(calls), ["transcribe_whisperx.py"])
        self.assertNotIn("engine_used", out)

    def test_speakers_need_whisperx_engine(self):
        result, _, calls = self.run_router(["--speakers", "on", "--engine", "faster-whisper"])
        self.assertEqual(result, 2)
        self.assertEqual(calls, [])

    def test_speakers_auto_multi_reuses_probe(self):
        turns = [{"start": 0, "end": 60, "speaker": "SPEAKER_00"}, {"start": 60, "end": 100, "speaker": "SPEAKER_01"}]
        result, out, calls = self.run_router(["--speakers", "auto"], probe_turns=turns)
        self.assertEqual(result, 0)
        self.assertIn("speakers_probe=multi main_speakers=2", out)
        self.assertNotIn("transcribe_groq.py", self.scripts(calls))
        probe, full = [c for c in calls if Path(c[1]).name == "transcribe_whisperx.py"]
        self.assertIn("--diarize-only", probe)
        self.assertIn("--turns-json", full)
        self.assertNotIn("--min-speakers", full)

    def test_speakers_auto_single_keeps_normal_route(self):
        turns = [{"start": 0, "end": 300, "speaker": "SPEAKER_00"}, {"start": 300, "end": 302, "speaker": "SPEAKER_01"}]
        result, out, calls = self.run_router(["--speakers", "auto"], probe_turns=turns)
        self.assertEqual(result, 0)
        self.assertIn("speakers_probe=single main_speakers=1", out)
        self.assertIn("engine_used=groq", out)
        self.assertNotIn("--speaker-labels", next(c for c in calls if Path(c[1]).name == "resegment.py"))

    def test_main_speaker_count_ignores_brief_voices(self):
        turns = [{"start": 0, "end": 500, "speaker": "A"}, {"start": 500, "end": 505, "speaker": "B"},
                 {"start": 505, "end": 540, "speaker": "C"}]
        self.assertEqual(transcribe_preferred.main_speaker_count(turns), 2)
        self.assertEqual(transcribe_preferred.main_speaker_count([]), 0)

    def test_short_two_person_recording_counts_as_multi(self):
        # 17 秒、兩人各 8～9 秒：沒有人到 10 秒，不能當成單人（單人會先送 Groq）
        turns = [{"start": 0, "end": 8, "speaker": "S0"}, {"start": 8, "end": 16, "speaker": "S1"},
                 {"start": 16, "end": 17, "speaker": "S0"}]
        self.assertEqual(transcribe_preferred.main_speaker_count(turns), 2)
        # 一位主講加別人零星一句維持單人
        lecture = [{"start": 0, "end": 300, "speaker": "A"}, {"start": 300, "end": 302, "speaker": "B"}]
        self.assertEqual(transcribe_preferred.main_speaker_count(lecture), 1)
        # 短錄音只有一個人
        self.assertEqual(transcribe_preferred.main_speaker_count([{"start": 0, "end": 6, "speaker": "S0"}]), 1)

    def test_speakers_auto_short_two_person_does_not_upload(self):
        turns = [{"start": 0, "end": 8, "speaker": "S0"}, {"start": 8, "end": 16, "speaker": "S1"}]
        result, out, calls = self.run_router(["--speakers", "auto"], probe_turns=turns)
        self.assertIn("speakers_probe=multi main_speakers=2", out)
        self.assertNotIn("transcribe_groq.py", [Path(c[1]).name for c in calls if len(c) > 1])

    def test_local_only_never_uploads_even_with_approval(self):
        result, out, calls = self.run_router(["--local-only", "--allow-cloud"], cloud=True)
        self.assertEqual(result, 0)
        self.assertIn("local-only=yes upload=no (ignored --allow-cloud)", out)
        self.assertIn("skip=groq reason=local-only", out)
        self.assertNotIn("transcribe_groq.py", self.scripts(calls))
        self.assertIn("engine_used=whisperx", out)
        result, _, calls = self.run_router(["--local-only", "--engine", "groq"])
        self.assertEqual(result, 2)
        self.assertEqual(calls, [])

    def test_dry_run_plans_whisperx_with_wrapper_name(self):
        result, out, _ = self.run_router(["--dry-run"], cloud=False, whisperx_python=None)
        self.assertEqual(result, 0)
        self.assertIn("engine_planned=whisperx", out)


class WhisperXWords(unittest.TestCase):
    """transcribe_whisperx.py 的整理函式：輸出要和 Groq／faster-whisper 的 word JSON 同一個形狀。"""

    def test_chinese_chars_keep_spaces_and_merge_latin_letters(self):
        aligned = [word(ch, index * 0.2, index * 0.2 + 0.2) for index, ch in enumerate("用Notion寫書")]
        words = transcribe_whisperx.rebuild_words("用 Notion 寫書", aligned, "zh")
        self.assertEqual([w["word"] for w in words], ["用", " Notion", " 寫", "書"])
        self.assertEqual((words[1]["start"], words[1]["end"]), (0.2, 1.4))

    def test_chinese_punctuation_does_not_swallow_the_pause(self):
        aligned = [word("好", 0.5, 0.8), word("。", 0.8, 1.4), word("今", 1.4, 1.6)]
        words = transcribe_whisperx.rebuild_words("好。今", aligned, "zh")
        self.assertEqual([(w["start"], w["end"]) for w in words], [(0.5, 0.8), (0.8, 0.8), (1.4, 1.6)])

    def test_english_words_get_leading_space(self):
        aligned = [word("Hello", 0.0, 0.4), word("world.", 0.5, 0.9)]
        words = transcribe_whisperx.rebuild_words("Hello world.", aligned, "en")
        self.assertEqual("".join(w["word"] for w in words), " Hello world.")

    def test_missing_times_are_filled_without_going_backwards(self):
        words = [{"word": "3", "start": None, "end": None}, {"word": "點", "start": 1.0, "end": 1.2},
                 {"word": "5", "start": None, "end": None}]
        filled = transcribe_whisperx.fill_missing_times(words, 0.5, 2.0)
        self.assertEqual([(w["start"], w["end"]) for w in filled], [(0.5, 1.0), (1.0, 1.2), (1.2, 2.0)])
        nothing = transcribe_whisperx.fill_missing_times([{"word": "a", "start": None, "end": None},
                                                          {"word": "b", "start": None, "end": None}], 1.0, 2.0)
        self.assertEqual([(w["start"], w["end"]) for w in nothing], [(1.0, 1.5), (1.5, 2.0)])

    def test_speakers_follow_overlap_and_short_blips_are_smoothed(self):
        words = [word(ch, index * 0.3, index * 0.3 + 0.3) for index, ch in enumerate("你好嗎我很好")]
        turns = [{"start": 0.0, "end": 0.9, "speaker": "S1"}, {"start": 0.9, "end": 1.2, "speaker": "S0"},
                 {"start": 1.2, "end": 1.8, "speaker": "S1"}, {"start": 2.5, "end": 3.0, "speaker": "S0"}]
        transcribe_whisperx.assign_speakers(words, turns)
        self.assertEqual(words[3]["speaker"], "S0")   # 「我」落在 0.3 秒的 S0 片段裡
        transcribe_whisperx.smooth_speakers(words)
        self.assertEqual({w["speaker"] for w in words}, {"S1"})
        labels = transcribe_whisperx.speaker_label_map(words, turns, "zh")
        self.assertEqual(labels, {"S1": "說話者 A", "S0": "說話者 B"})
        self.assertEqual(transcribe_whisperx.speaker_label_map([], turns, "en")["S1"], "Speaker A")
        self.assertEqual(transcribe_whisperx.label_letters(26), "AA")

    def test_sentence_end_punctuation_stays_with_its_speaker(self):
        words = [word("法", 9.8, 10.6), word("。", 10.6, 10.6), word("謝", 10.7, 11.0)]
        turns = [{"start": 9.0, "end": 10.2, "speaker": "A"}, {"start": 10.58, "end": 11.5, "speaker": "B"}]
        transcribe_whisperx.assign_speakers(words, turns)
        self.assertEqual([w["speaker"] for w in words], ["A", "A", "B"])

    def test_payload_shape_matches_shared_word_json(self):
        segment = {"start": 0.0, "end": 1.0, "text": "大家好。", "words": [
            word("大", 0.0, 0.2), word("家", 0.2, 0.4), word("好", 0.4, 0.7), {"word": "。"}]}
        payload = transcribe_whisperx.build_payload([segment], "zh", [{"start": 0.0, "end": 1.0, "speaker": "SPEAKER_00"}])
        self.assertEqual(payload["engine"], "whisperx")
        self.assertEqual("".join(w["word"] for w in payload["words"]), "大家好。")
        self.assertEqual(payload["segments"][0]["speaker"], "SPEAKER_00")
        self.assertEqual(payload["speaker_labels"], {"SPEAKER_00": "說話者 A"})
        self.assertTrue(all(w["start"] is not None and w["end"] is not None for w in payload["words"]))
        plain = transcribe_whisperx.build_payload([segment], "zh", None)
        self.assertNotIn("speaker", plain["words"][0])
        self.assertNotIn("speaker_labels", plain)


class SpeakerSubtitles(unittest.TestCase):
    def speaker_words(self):
        rows = [("大家好，", 0.0, 1.0, "S0"), ("歡迎收聽。", 1.0, 2.0, "S0"),
                ("謝謝", 2.1, 2.6, "S1"), ("邀請。", 2.6, 3.2, "S1")]
        return [{"word": text, "start": start, "end": end, "speaker": who} for text, start, end, who in rows]

    def test_speaker_change_always_starts_a_new_line(self):
        rows = [{"word": text, "start": index * 0.3, "end": index * 0.3 + 0.3, "speaker": who}
                for index, (text, who) in enumerate([("對", "S0"), ("啊", "S0"), ("我", "S1"), ("覺", "S1"), ("得", "S1")])]
        chunks = resegment.resegment(rows, [])
        self.assertEqual(["".join(w["word"] for w in chunk) for chunk in chunks], ["對啊", "我覺得"])
        without = [{key: value for key, value in row.items() if key != "speaker"} for row in rows]
        self.assertEqual(len(resegment.resegment(without, [])), 1)

    def test_speaker_labels_prefix_each_line(self):
        with tempfile.TemporaryDirectory() as directory:
            raw, out = Path(directory) / "w.json", Path(directory) / "o.srt"
            raw.write_text(json.dumps({"words": self.speaker_words(), "segments": [],
                                       "speaker_labels": {"S0": "說話者 A", "S1": "說話者 B"}},
                                      ensure_ascii=False), encoding="utf-8")
            with mock.patch.object(sys, "argv", ["resegment", str(raw), "--out", str(out), "--speaker-labels"]), \
                 contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(resegment.main(), 0)
            text = out.read_text(encoding="utf-8")
        self.assertIn("說話者 A：大家好，歡迎收聽。", text)
        self.assertIn("說話者 B：謝謝邀請。", text)

    def test_speaker_labels_need_speaker_words(self):
        with tempfile.TemporaryDirectory() as directory:
            raw, out = Path(directory) / "w.json", Path(directory) / "o.srt"
            raw.write_text(json.dumps({"words": [word("你好。", 0, 1)], "segments": []}, ensure_ascii=False),
                           encoding="utf-8")
            with mock.patch.object(sys, "argv", ["resegment", str(raw), "--out", str(out), "--speaker-labels"]), \
                 contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(resegment.main(), 1)
            self.assertFalse(out.exists())


class WhisperXInstaller(unittest.TestCase):
    SCRIPT = SCRIPT_DIR / "install_whisperx.sh"

    def run_check(self, root: Path, *args):
        env = {**os.environ, "CODEX_HOME": str(root / "codex"), "PYTHON_TOOLS_HOME": str(root / "tools"),
               "HF_TOKEN_FILE": str(root / "no-token")}
        return subprocess.run(["bash", str(self.SCRIPT), *args], env=env, capture_output=True, text=True)

    def test_check_reports_missing_and_ready_runtime(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            missing = self.run_check(root, "--check")
            self.assertEqual(missing.returncode, 1)
            self.assertIn("missing  venv", missing.stdout)
            venv = root / "codex" / "whisperx" / ".venv"
            (venv / "bin").mkdir(parents=True)
            (venv / "pyvenv.cfg").write_text("home = /x\nversion_info = 3.12.16\n", encoding="utf-8")
            python = venv / "bin" / "python"
            python.write_text("#!/bin/sh\necho 3.8.6\n", encoding="utf-8")
            python.chmod(0o755)
            wrapper = root / "tools" / "bin" / "whisperx-python"
            wrapper.parent.mkdir(parents=True)
            wrapper.write_text(f'#!/usr/bin/env bash\nexec "{python}" "$@"\n', encoding="utf-8")
            wrapper.chmod(0o755)
            ready = self.run_check(root, "--check")
            self.assertEqual(ready.returncode, 0, ready.stdout)
            self.assertIn("ok       whisperx 3.8.6", ready.stdout)
            self.assertIn("absent   Hugging Face token file", ready.stdout)
            python.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")   # venv there, whisperx gone
            broken = self.run_check(root, "--check")
            self.assertEqual(broken.returncode, 1)
            self.assertIn("missing  whisperx", broken.stdout)

    def test_unknown_option_stops_before_installing(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_check(Path(directory), "--bogus")
        self.assertEqual(result.returncode, 2)


FAKE_WORKER = """
import json, sys
mode = sys.argv[1]
if mode == "die":
    print("boom: no model", file=sys.stderr); sys.exit(3)
print(json.dumps({"ready": mode != "noload", "error": "OSError: offline", "device": "cpu", "version": "t"}), flush=True)
for n, line in enumerate(sys.stdin):
    q = json.loads(line)
    if mode == "fail-second" and n == 1:
        print(json.dumps({"id": q["id"], "error": "RuntimeError: bad clip"}), flush=True); continue
    row = {"start": 0.1, "end": 0.9, "text": json.dumps(q, sort_keys=True), "avg_logprob": -0.2}
    if q["words"]:
        row["words"] = [{"start": 0.1, "end": 0.9, "word": "好"}]
    print(json.dumps({"id": q["id"], "segments": [row], "language": "zh", "duration": 1.5}), flush=True)
"""


class WhisperXStandIn(unittest.TestCase):
    """whisperx_client.py：讓直接呼叫 faster-whisper 的檢查工具改用 WhisperX。"""

    REAL_WORKER = whisperx_client._Worker

    def model(self, mode):
        real = self.REAL_WORKER
        command = [sys.executable, "-c", FAKE_WORKER, mode]
        patch = mock.patch.object(whisperx_client, "_Worker", lambda model, device: real(model, device, command))
        patch.start(); self.addCleanup(patch.stop)
        whisperx_client._workers.clear(); self.addCleanup(whisperx_client._workers.clear)

    def first(self, mode):
        self.model(mode)
        local = mock.Mock(); local.transcribe.return_value = (["local"], None)
        notes = []
        return whisperx_client.WhisperXFirst(lambda: local, note=notes.append), local, notes

    def test_keeps_the_callers_decoding_choices(self):
        self.model("ok")
        segments, info = whisperx_client.WhisperXModel().transcribe("a.wav", language="zh", beam_size=3, initial_prompt="提示",
                                                                    word_timestamps=True, temperature=0.0)
        asked = json.loads(segments[0].text)
        self.assertEqual((asked["language"], asked["beam_size"], asked["initial_prompt"]), ("zh", 3, "提示"))
        self.assertEqual(asked["vad_parameters"], {})
        self.assertIs(asked["vad"], False)   # faster-whisper 預設也不開 VAD：歌聲與很輕的字才不會被濾掉
        self.assertTrue(os.path.isabs(asked["audio"]))
        self.assertEqual((info.duration, info.language_probability), (1.5, None))
        self.assertEqual(segments[0].words[0].word, "好")
        with self.assertRaises(AttributeError):   # 用逐字機率當門檻的工具不能換，不給假的值
            segments[0].words[0].probability

    def test_load_failure_uses_the_local_engine_and_says_why(self):
        for mode, reason in (("noload", "whisperx-load-failed: OSError: offline"), ("die", "whisperx-worker-exit-3: boom: no model")):
            asr, local, notes = self.first(mode)
            self.assertEqual(asr.transcribe("a.wav", language="zh", beam_size=5), (["local"], None))
            local.transcribe.assert_called_once_with("a.wav", language="zh", beam_size=5)
            self.assertEqual(notes, [f"[asr] fallback=faster-whisper reason={reason}"])
            self.assertEqual(asr.engine_report()["engine"], "faster-whisper")

    def test_a_failed_clip_is_heard_again_locally_not_dropped(self):
        asr, local, notes = self.first("fail-second")
        asr.transcribe("a.wav"); self.assertEqual(asr.transcribe("b.wav"), (["local"], None)); asr.transcribe("c.wav")
        self.assertEqual(asr.engine_report(), {"engine": "whisperx+faster-whisper", "counts": {"whisperx": 1, "faster-whisper": 2},
                                               "whisperx_failure": "whisperx-transcribe-failed: RuntimeError: bad clip"})
        self.assertEqual(local.transcribe.call_count, 2)

    def test_vad_tail_is_short_but_never_before_the_end_of_the_file(self):
        import whisperx_worker
        self.assertEqual(whisperx_worker.trim_tail(5.4, 8.0, 400), 5.1)   # 語音 5.0 秒結束，VAD 加 0.4，只留 0.1
        self.assertEqual(whisperx_worker.trim_tail(8.0, 8.0, 400), 8.0)   # 語音一路到檔尾：不縮
        self.assertEqual(whisperx_worker.trim_tail(5.05, 8.0, 50), 5.05)

    def test_missing_runtime_and_clean_environment(self):
        with mock.patch.object(whisperx_client, "find_whisperx_python", return_value=None):
            whisperx_client._workers.clear()
            with self.assertRaisesRegex(whisperx_client.WhisperXUnavailable, "whisperx-runtime-missing"):
                whisperx_client.WhisperXModel()
        with mock.patch.dict(os.environ, {"PYTHONPATH": "/film_mac_site", "MEDIA_KIT_FILM_MAC": "1"}):
            self.assertFalse({"PYTHONPATH", "MEDIA_KIT_FILM_MAC"} & set(whisperx_client.clean_env()))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_MEDIA_REGRESSIONS_PY_E0EC8D8595

# video-processing-automation/tests/test_processing_gates.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_processing_gates.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_processing_gates.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_PROCESSING_GATES_PY_74FFC5024F'
"""交付閘門的回歸測試：本機暫存再複製、黑畫面、試剪、提示檔、詞彙防重複、字型、直式版、
幀率精確比對、沒有音軌就停、暫存資料夾、短片先寫本機、專有名詞確認表的全部無誤欄。"""

import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from fractions import Fraction
from types import SimpleNamespace
import unittest
from unittest import mock
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import apply_vocab
import clip_cut
import font_check
import make_vertical
import review_subtitle_terms
import smart_cut
import transcribe_preferred

HAS_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


def run_smart_cut(argv, editor_paths, black=(), durations=(60.0,)):
    """以假 auto-editor 跑 smart_cut.main，記錄 auto-editor 被要求寫到哪裡。"""

    def fake_editor(command):
        target = Path(command[command.index("-o") + 1])
        editor_paths.append(target)
        target.write_bytes(b"cut-video")
        return 0

    def fake_sample(source, output, start, seconds, rate):
        output.write_bytes(b"sample")

    duration_values = iter(list(durations) * 4)
    with mock.patch.object(sys, "argv", ["smart_cut", *argv]), \
         mock.patch.object(smart_cut, "check_deps", return_value=["auto-editor"]), \
         mock.patch.object(smart_cut, "inspect_frame_timing", return_value=(False, "30")), \
         mock.patch.object(smart_cut, "extract_sample", side_effect=fake_sample), \
         mock.patch.object(smart_cut.subprocess, "call", side_effect=fake_editor), \
         mock.patch.object(smart_cut, "stream_types", return_value={"video", "audio"}), \
         mock.patch.object(smart_cut, "detect_black_segments", return_value=list(black)), \
         mock.patch.object(smart_cut, "get_duration", side_effect=lambda path: next(duration_values)):
        smart_cut.main()


class SmartCutDelivery(unittest.TestCase):
    def test_duration_over_one_hour_prints_hours(self):
        self.assertEqual(smart_cut.fmt(4710.9), "01:18:30")
        self.assertEqual(smart_cut.fmt(59), "00:00:59")

    def test_editor_writes_local_temp_then_copies(self):
        with tempfile.TemporaryDirectory() as directory:
            source, output = Path(directory) / "in.mp4", Path(directory) / "drive" / "out.mp4"
            source.write_bytes(b"source")
            editor_paths = []
            run_smart_cut([str(source), "--out", str(output)], editor_paths)
            self.assertNotEqual(editor_paths[0].parent, output.parent)
            self.assertFalse(editor_paths[0].parent.exists())
            self.assertEqual(output.read_bytes(), b"cut-video")

    def test_black_segments_block_delivery(self):
        with tempfile.TemporaryDirectory() as directory:
            source, output = Path(directory) / "in.mp4", Path(directory) / "out.mp4"
            source.write_bytes(b"source")
            with self.assertRaises(SystemExit) as stopped:
                run_smart_cut([str(source), "--out", str(output)], [], black=[(4.0, 6.0)])
            self.assertEqual(stopped.exception.code, 3)
            self.assertFalse(output.exists())

    def test_allow_black_still_delivers(self):
        with tempfile.TemporaryDirectory() as directory:
            source, output = Path(directory) / "in.mp4", Path(directory) / "out.mp4"
            source.write_bytes(b"source")
            run_smart_cut([str(source), "--out", str(output), "--allow-black"], [], black=[(4.0, 6.0)])
            self.assertTrue(output.exists())

    def test_trial_writes_only_trial_file(self):
        with tempfile.TemporaryDirectory() as directory:
            source, output = Path(directory) / "in.mp4", Path(directory) / "v.cut.mp4"
            source.write_bytes(b"source")
            run_smart_cut([str(source), "--out", str(output), "--trial"], [], durations=(600.0, 45.0, 30.0))
            self.assertFalse(output.exists())
            self.assertTrue((Path(directory) / "v.cut.trial.mp4").exists())

    def test_trial_start_defaults_to_one_third(self):
        self.assertEqual(smart_cut.trial_start(600, 45, None), 200)
        self.assertEqual(smart_cut.trial_start(50, 45, None), 0)
        with self.assertRaises(ValueError):
            smart_cut.trial_start(50, 45, 80)

    @unittest.skipUnless(HAS_FFMPEG, "需要本機 FFmpeg")
    def test_blackdetect_finds_black_segment_only_when_present(self):
        with tempfile.TemporaryDirectory() as directory:
            clean, dark = Path(directory) / "clean.mp4", Path(directory) / "dark.mp4"
            base = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                    "-f", "lavfi", "-i", "testsrc2=size=160x90:rate=24:duration=3"]
            subprocess.run([*base, str(clean)], check=True)
            subprocess.run([*base, "-vf", "drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill:enable='between(t,1,2)'",
                            str(dark)], check=True)
            self.assertEqual(smart_cut.detect_black_segments(clean), [])
            segments = smart_cut.detect_black_segments(dark)
            self.assertEqual(len(segments), 1)
            self.assertAlmostEqual(segments[0][0], 1.0, delta=0.1)


class PromptFileRouting(unittest.TestCase):
    def args(self, prompt_file):
        return SimpleNamespace(input=Path("in.wav"), out=Path("out.srt"), raw_json=Path("raw.json"),
                               groq_model="whisper-large-v3-turbo", local_model="large-v3-turbo",
                               language="zh", dry_run=True, traditional=False, prompt_file=prompt_file)

    def captured(self, route, prompt_file):
        calls = []
        with mock.patch.object(transcribe_preferred, "run_command",
                               side_effect=lambda command, dry_run: calls.append(command) or 0):
            route(self.args(prompt_file))
        return calls[0]

    def test_prompt_file_reaches_engines_that_support_it(self):
        for route in (transcribe_preferred.groq_route, transcribe_preferred.faster_whisper_route,
                      transcribe_preferred.whisper_cpp_route):
            command = self.captured(route, Path("terms.txt"))
            self.assertEqual(command[command.index("--prompt-file") + 1], "terms.txt")

    def test_no_prompt_file_keeps_commands_unchanged(self):
        for route in (transcribe_preferred.groq_route, transcribe_preferred.faster_whisper_route):
            self.assertNotIn("--prompt-file", self.captured(route, None))

    def test_fallback_reason_names_sandbox_and_size(self):
        reason = transcribe_preferred.groq_failure_reason
        self.assertEqual(reason(4, {"CODEX_SANDBOX_NETWORK_DISABLED": "1"}), "groq-network-blocked-by-agent-sandbox")
        self.assertIn("sandbox", reason(4, {}))
        self.assertEqual(reason(3, {}), "groq-file-too-large-after-compression")
        self.assertEqual(reason(9, {}), "groq-bad-request-http-400-check-model-language-prompt-or-audio")
        self.assertEqual(reason(42, {}), "groq-exit-42")   # 沒有對照的代碼照原樣回報


class VocabularyGuards(unittest.TestCase):
    def test_default_list_is_empty(self):
        self.assertEqual(apply_vocab.DEFAULT_REPLACEMENTS, [])

    def test_existing_correct_word_is_not_extended(self):
        rules = [("Agen", "Agent")]
        self.assertEqual(apply_vocab.apply("Agent 與 Agen", rules), "Agent 與 Agent")
        self.assertEqual(apply_vocab.apply_across_blocks(["用 Agen", "t 做事"], rules), ["用 Agen", "t 做事"])
        self.assertEqual(apply_vocab.apply("NotebookLM 和 LM", [("LM", "NotebookLM")]), "NotebookLM 和 NotebookLM")

    def test_split_english_fragments_are_listed(self):
        findings = apply_vocab.split_english_fragments(["1", "2", "3"], ["我們打開 Notebook", "LM 來整理", "結束。"])
        self.assertEqual(findings, [("1", "2", "Notebook", "LM")])

    def test_example_vocabulary_parses_and_has_rules(self):
        example = SCRIPT_DIR.parent / "references" / "vocabulary.example.md"
        rules = apply_vocab.load_project_replacements(example, example)
        self.assertTrue(rules)
        self.assertTrue(all(old and new for old, new in rules))

    def test_auto_review_lists_latin_words_and_numbers(self):
        content = "1\n00:00:00,000 --> 00:00:01,000\n用 Codex 跑 3 次\n\n2\n00:00:01,000 --> 00:00:02,000\n沒有專有名詞\n"
        rows = review_subtitle_terms.review_rows(content, [], auto=True)
        self.assertEqual(len(rows), 1)
        self.assertIn("英文:Codex", rows[0][3])
        self.assertIn("數字:3", rows[0][3])


class FontLookup(unittest.TestCase):
    def test_check_timestamp_prefers_chinese_segment(self):
        with tempfile.TemporaryDirectory() as directory:
            srt = Path(directory) / "a.srt"
            srt.write_text("1\n00:00:00,000 --> 00:00:01,000\nOK\n\n2\n00:00:02,000 --> 00:00:04,000\n中文\n",
                           encoding="utf-8")
            self.assertEqual(font_check.check_timestamp(srt), (3.0, "中文"))
            self.assertEqual(font_check.default_check_path(srt).name, "a.burn-check.png")

    def test_name_mismatch_from_fontconfig_is_rejected(self):
        fake = SimpleNamespace(returncode=0, stdout="Verdana|/System/Library/Fonts/Supplemental/Verdana.ttf|0")
        with mock.patch.object(font_check, "fontconfig_available", return_value=True), \
             mock.patch.object(font_check.subprocess, "run", return_value=fake):
            self.assertIsNone(font_check.fc_match("Some Missing Font"))

    @unittest.skipUnless(shutil.which("fc-match"), "需要 fontconfig")
    def test_installed_cjk_font_renders_chinese(self):
        found = font_check.find_cjk_font()
        if not found:
            self.skipTest("本機沒有繁中字型")
        _, font_file, index = found
        try:
            self.assertEqual(font_check.missing_glyphs(font_file, index, "繁體中文字幕"), [])
        except ImportError:
            self.skipTest("需要 Pillow")


class VerticalVersion(unittest.TestCase):
    def test_foreground_is_fitted_not_cropped(self):
        graph = make_vertical.build_filter(1080, 1920, 24)
        content_chain = graph.split(";[content]", 1)[1].split("[fitted]", 1)[0]
        self.assertIn("force_original_aspect_ratio=decrease", content_chain)
        self.assertNotIn("crop", content_chain)

    @unittest.skipUnless(HAS_FFMPEG, "需要本機 FFmpeg")
    def test_landscape_clip_becomes_portrait_with_same_duration(self):
        with tempfile.TemporaryDirectory() as directory:
            source, output = Path(directory) / "wide.mp4", Path(directory) / "tall.mp4"
            subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                            "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=24:duration=1",
                            "-f", "lavfi", "-i", "sine=f=440:d=1", "-shortest", str(source)], check=True)
            argv = ["make_vertical", str(source), "--out", str(output), "--width", "180", "--height", "320",
                    "--preset", "ultrafast"]
            with mock.patch.object(sys, "argv", argv):
                self.assertEqual(make_vertical.main(), 0)
            width, height, duration = make_vertical.probe(output)
            self.assertEqual((width, height), (180, 320))
            self.assertAlmostEqual(duration, 1.0, delta=0.2)

    def test_filter_without_a_separate_background_is_unchanged(self):
        self.assertEqual(
            make_vertical.build_filter(1080, 1920, 24.0),
            "[0:v]split=2[backdrop][content];"
            "[backdrop]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=24.0[blurred];"
            "[content]scale=1080:1920:force_original_aspect_ratio=decrease,scale=trunc(iw/2)*2:trunc(ih/2)*2[fitted];"
            "[blurred][fitted]overlay=(W-w)/2:(H-h)/2,setsar=1,format=yuv420p[vertical]")


@unittest.skipUnless(HAS_FFMPEG, "需要本機 FFmpeg")
class VerticalBackgroundSource(unittest.TestCase):
    """2026-12-16：先燒字幕再轉直式時，模糊背景裡會多一份放大的字幕；--background 讓背景取自沒燒字幕的那支。"""

    BAR = "drawbox=x=100:y=140:w=120:h=16:color=white:t=fill"     # 用白色橫條代替燒上去的字幕

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(prefix="vertical-test-"))
        self.addCleanup(shutil.rmtree, self.folder, True)
        self.clean = self.clip("clean.mp4")
        self.burned = self.clip("burned.mp4", extra=["-vf", self.BAR])
        self.out = self.folder / "tall.mp4"

    def clip(self, name, size="320x180", rate=24, seconds="1", extra=()):
        target = self.folder / name
        subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                        "-f", "lavfi", "-i", f"color=c=0x202040:size={size}:rate={rate}:duration={seconds}",
                        *extra, "-pix_fmt", "yuv420p", str(target)], check=True)
        return target

    def convert(self, *options, source=None, out=None):
        argv = ["make_vertical", str(source or self.burned), "--out", str(out or self.out), "--width", "180",
                "--height", "320", "--blur", "4", "--preset", "ultrafast", *map(str, options)]
        stdout, stderr = io.StringIO(), io.StringIO()
        with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(stdout), \
                contextlib.redirect_stderr(stderr):
            code = make_vertical.main()
        return code, stdout.getvalue(), stderr.getvalue()

    def levels(self, area):
        """輸出每一格某個範圍（寬:高:x:y）的平均亮度，0–255。"""
        return subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-i", str(self.out),
                               "-vf", f"crop={area},scale=1:1:flags=area,format=gray", "-f", "rawvideo", "-"],
                              capture_output=True, check=True).stdout

    def brightness(self, area):
        return self.levels(area)[0]

    # 前景縮成 180x101，落在 y 109–210；原片那條在前景裡約 y 192，在放大的背景裡約 y 249–277。
    IN_FOREGROUND, IN_BACKDROP = "40:4:70:190", "160:12:10:257"

    def test_backdrop_comes_from_the_clean_clip(self):
        code, out, err = self.convert("--background", self.clean)
        self.assertEqual((code, err), (0, ""))
        self.assertIn("clean.mp4", out)
        self.assertGreater(self.brightness(self.IN_FOREGROUND), 180, "前景的字幕要還在")
        self.assertLess(self.brightness(self.IN_BACKDROP), 70, "背景不能有放大的字幕")

    def test_without_the_option_it_still_works_and_warns_about_the_ghost(self):
        code, _, err = self.convert()
        self.assertEqual(code, 0)
        self.assertIn("[WARN]", err)
        self.assertIn("--background", err)
        self.assertEqual(len(err.strip().splitlines()), 1)
        self.assertGreater(self.brightness(self.IN_BACKDROP), 180, "沒給選項時背景照舊取自輸入本身")

    def test_output_keeps_the_frames_of_the_input_not_of_the_background(self):
        def frames(path):
            return subprocess.run(["ffprobe", "-loglevel", "error", "-of", "csv=p=0", "-count_frames",
                                   "-show_entries", "stream=nb_read_frames,avg_frame_rate", "-select_streams", "v:0",
                                   str(path)], capture_output=True, text=True, check=True).stdout.strip()
        for name, seconds in (("short.mp4", "0.75"), ("long.mp4", "1.25")):
            slow = self.clip(name, rate=12, seconds=seconds)
            self.assertEqual(self.convert("--background", slow)[0], 0)
            self.assertEqual(frames(self.out), frames(self.burned), name)
            levels = self.levels(self.IN_BACKDROP)
            self.assertLess(max(levels), 70, name)
            self.assertAlmostEqual(levels[-1], levels[0], delta=4, msg=f"{name}：背景先結束時停在最後一格，不變黑")

    def test_unusable_background_is_refused_before_anything_is_written(self):
        silent_picture = self.folder / "sound.m4a"
        subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                        "sine=f=440:d=1", str(silent_picture)], check=True)
        text = self.folder / "notes.mp4"
        text.write_text("這不是影片", encoding="utf-8")
        cases = {
            "找不到": self.folder / "none.mp4",
            "影像軌": silent_picture,
            "不是可讀的影片": text,
            "尺寸不同": self.clip("small.mp4", size="160x90"),
            "差超過": self.clip("longer.mp4", seconds="3"),
            "同一個檔": self.burned,
        }
        for words, background in cases.items():
            code, out, err = self.convert("--background", background)
            self.assertEqual((code, out), (2, ""), words)
            self.assertTrue(err.startswith("[ERR]"), err)
            self.assertIn(words, err)
            self.assertEqual(len(err.strip().splitlines()), 1, err)
            self.assertFalse(self.out.exists(), words)

    def test_length_difference_is_accepted_up_to_half_a_second_either_way(self):
        # 24 格／秒：差 0.42、0.38 秒放行，差 0.63、0.58 秒擋下
        for seconds, wanted in (("1.4", 0), ("0.6", 0), ("1.6", 2), ("0.4", 2)):
            other = self.clip(f"len-{seconds}.mp4", seconds=seconds)
            code, _, err = self.convert("--background", other)
            self.assertEqual(code, wanted, (seconds, err))

    def test_lengths_compared_are_those_of_the_picture_not_of_the_sound(self):
        def with_sound(name, picture, sound):
            return self.clip(name, seconds=picture, extra=["-f", "lavfi", "-i", f"sine=f=440:d={sound}"])
        code, _, err = self.convert("--background", with_sound("frozen.mp4", "0.25", "1"))
        self.assertEqual(code, 2, "畫面只有 0.25 秒、聲音有 1 秒：背景大半會停格")
        self.assertIn("0.25 秒", err)
        code, _, err = self.convert("--background", with_sound("long-sound.mp4", "1", "2"))
        self.assertEqual(code, 0, f"畫面一樣長，只有聲音多一截：{err}")

    def test_container_length_is_used_when_the_picture_has_none(self):
        measure = make_vertical.probe_media.measure
        with mock.patch.object(make_vertical.probe_media, "measure",
                               side_effect=lambda path: {**measure(path), "video_seconds": None}):
            self.assertEqual(self.convert("--background", self.clean)[0], 0)
            self.assertEqual(self.convert("--background", self.clip("longer.mp4", seconds="3"))[0], 2)

    SWITCH = "drawbox=color=white:t=fill:enable='gte(t,0.5)'"       # 第 12 格起整個畫面變白

    def starts_at(self, name, delay):
        """畫面晚 delay 秒才開始、聲音從 0 開始的影片；畫面內容一樣是第 12 格變白。"""
        target = self.folder / name
        subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                        "-itsoffset", str(delay), "-f", "lavfi", "-i",
                        f"color=c=0x202040:size=320x180:rate=24:duration=1,{self.SWITCH}",
                        "-f", "lavfi", "-i", "sine=f=440:d=1.5", "-map", "0:v", "-map", "1:a",
                        "-pix_fmt", "yuv420p", str(target)], check=True)
        return target

    def turns_white_at(self, area):
        return next(index for index, level in enumerate(self.levels(area)) if level > 128)

    def test_backdrop_stays_in_step_when_a_picture_starts_later_than_its_sound(self):
        cases = {"兩支都晚 0.5 秒": (0.5, 0.5), "只有背景晚": (0, 0.5), "只有輸入晚": (0.5, 0)}
        for label, (input_delay, background_delay) in cases.items():
            source, background = self.starts_at("in.mp4", input_delay), self.starts_at("bg.mp4", background_delay)
            code, _, err = self.convert("--background", background, source=source)
            self.assertEqual(code, 0, (label, err))
            self.assertEqual(self.turns_white_at("100:8:40:20"), self.turns_white_at("40:8:70:150"), label)

    def test_transparent_background_does_not_let_the_input_show_through(self):
        target = self.folder / "clear.mov"
        subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                        "color=c=0x202040@0.0:size=320x180:rate=24:duration=1,format=argb",
                        "-c:v", "qtrle", str(target)], check=True)
        self.assertEqual(self.convert("--background", target)[0], 0)
        self.assertLess(self.brightness(self.IN_BACKDROP), 70)

    def test_size_compared_is_the_one_shown_after_rotation(self):
        turned = self.folder / "turned.mp4"
        subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-display_rotation", "90",
                        "-i", str(self.clip("stored-tall.mp4", size="180x320")), "-c", "copy", str(turned)], check=True)
        code, _, err = self.convert("--background", turned)
        self.assertEqual(code, 0, f"存檔 180x320、播放時轉成 320x180，和輸入一樣大：{err}")
        self.assertLess(self.brightness(self.IN_BACKDROP), 70)
        subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-display_rotation", "90",
                        "-i", str(self.clean), "-c", "copy", str(turned)], check=True)
        code, _, err = self.convert("--background", turned)
        self.assertEqual(code, 2, "存檔尺寸一樣，播放時是直的")
        self.assertIn("180x320", err)

    def test_links_to_the_input_are_recognised_as_the_input(self):
        soft, hard = self.folder / "soft.mp4", self.folder / "hard.mp4"
        soft.symlink_to(self.burned)
        os.link(self.burned, hard)
        before = self.burned.read_bytes()
        for twin in (soft, hard):
            code, _, err = self.convert("--background", twin)
            self.assertEqual(code, 2, twin.name)
            self.assertIn("同一個檔", err)
            code, _, err = self.convert(out=twin)
            self.assertEqual(code, 2, twin.name)
            self.assertIn("覆寫", err)
            code, _, err = self.convert("--background", self.clean, out=twin)
            self.assertEqual(code, 2, twin.name)
        self.assertEqual(self.burned.read_bytes(), before)

    def test_names_that_differ_only_in_letter_case_are_the_same_file(self):
        if not (self.folder / "BURNED.MP4").exists():
            self.skipTest("這個檔案系統分大小寫")
        before = self.burned.read_bytes(), self.clean.read_bytes()
        self.assertEqual(self.convert(out=self.folder / "BURNED.MP4")[0], 2)
        self.assertEqual(self.convert("--background", self.clean, out=self.folder / "CLEAN.mp4")[0], 2)
        self.assertEqual((self.burned.read_bytes(), self.clean.read_bytes()), before)

    def test_output_that_is_a_folder_is_refused(self):
        place = self.folder / "place"
        place.mkdir()
        code, out, err = self.convert("--background", self.clean, out=place)
        self.assertEqual((code, out), (2, ""))
        self.assertIn("資料夾", err)
        self.assertEqual(list(place.iterdir()), [])

    def test_output_may_not_replace_the_background(self):
        before = self.clean.read_bytes()
        code, _, err = self.convert("--background", self.clean, out=self.clean)
        self.assertEqual(code, 2)
        self.assertIn("覆寫", err)
        self.assertEqual(self.clean.read_bytes(), before)


class FrameRateExactComparison(unittest.TestCase):
    def probe(self, avg, nominal, count=8):
        data = {"streams": [{"index": 0, "avg_frame_rate": avg, "r_frame_rate": nominal}],
                "frames": [{"best_effort_timestamp_time": str(index / 30)} for index in range(count)]}
        with mock.patch.object(smart_cut.subprocess, "run", return_value=SimpleNamespace(stdout=json.dumps(data))):
            return smart_cut.inspect_frame_timing(Path("input.mp4"))

    def test_tiny_rate_difference_is_vfr_and_targets_nominal_rate(self):
        # 回歸：avg 30.0001 對 r 30，舊的 0.01 容差會判成固定幀率
        self.assertEqual(self.probe("300001/10000", "30/1"), (True, "30"))

    def test_identical_rates_stay_cfr(self):
        self.assertEqual(self.probe("30000/1001", "30000/1001"), (False, "30000/1001"))

    def test_missing_rate_fields_do_not_claim_vfr(self):
        self.assertEqual(self.probe("0/0", "30/1"), (False, "30"))

    def test_far_apart_rates_target_average(self):
        self.assertEqual(smart_cut.pick_target_rate(Fraction(47, 2), Fraction(60)), Fraction(47, 2))
        self.assertEqual(smart_cut.pick_target_rate(Fraction(25), Fraction(1000)), 25)
        with self.assertRaises(ValueError):
            smart_cut.pick_target_rate(None, None)


def smart_cut_patches(stack, source_has_audio=True, variable=False, black=(), converted=None):
    """共用的 smart_cut.main 假環境；converted 收集被要求轉固定幀率的目標路徑。"""

    def fake_editor(command):
        Path(command[command.index("-o") + 1]).write_bytes(b"cut")
        return 0

    def fake_convert(source, target, rate):
        if converted is not None:
            converted.append((target, rate))
        target.write_bytes(b"cfr")

    stack.enter_context(mock.patch.object(smart_cut, "check_deps", return_value=["auto-editor"]))
    stack.enter_context(mock.patch.object(smart_cut, "inspect_frame_timing", return_value=(variable, "30")))
    stack.enter_context(mock.patch.object(smart_cut, "convert_to_constant_rate", side_effect=fake_convert))
    editor = stack.enter_context(mock.patch.object(smart_cut.subprocess, "call", side_effect=fake_editor))
    kinds = {"video", "audio"} if source_has_audio else {"video"}
    stack.enter_context(mock.patch.object(smart_cut, "stream_types", return_value=kinds))
    stack.enter_context(mock.patch.object(smart_cut, "detect_black_segments", return_value=list(black)))
    stack.enter_context(mock.patch.object(smart_cut, "get_duration", return_value=60.0))
    return editor


class SmartCutForceCfrAndGates(unittest.TestCase):
    def run_main(self, extra, **options):
        directory = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, directory, True)
        source, output = Path(directory) / "in.mp4", Path(directory) / "out.mp4"
        source.write_bytes(b"source")
        stderr = io.StringIO()
        with contextlib.ExitStack() as stack:
            editor = smart_cut_patches(stack, **options)
            stack.enter_context(mock.patch.object(sys, "argv", ["smart_cut", str(source), "--out", str(output), *extra]))
            stack.enter_context(contextlib.redirect_stderr(stderr))
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            code = 0
            try:
                smart_cut.main()
            except SystemExit as stopped:
                code = stopped.code
        return code, output, editor, stderr.getvalue()

    def test_force_cfr_converts_even_when_probe_says_constant(self):
        converted = []
        code, output, _, _ = self.run_main(["--force-cfr"], converted=converted)
        self.assertEqual(code, 0)
        self.assertEqual(len(converted), 1)
        self.assertTrue(output.exists())

    def test_cfr_fps_alone_also_forces_conversion(self):
        converted = []
        self.run_main(["--cfr-fps", "24000/1001"], converted=converted)
        self.assertEqual([rate for _, rate in converted], ["24000/1001"])

    def test_constant_rate_without_flags_is_not_converted(self):
        converted = []
        self.run_main([], converted=converted)
        self.assertEqual(converted, [])

    def test_black_gate_suggests_force_cfr_rerun(self):
        code, output, _, stderr = self.run_main([], black=[(4.0, 6.0)])
        self.assertEqual(code, smart_cut.EXIT_BLACK)
        self.assertIn("--force-cfr", stderr)
        self.assertFalse(output.exists())

    def test_black_gate_after_forced_cfr_points_at_source(self):
        _, _, _, stderr = self.run_main(["--force-cfr"], black=[(4.0, 6.0)])
        self.assertNotIn("先加 --force-cfr", stderr)
        self.assertIn("原片", stderr)

    def test_source_without_audio_stops_before_editing(self):
        code, output, editor, stderr = self.run_main([], source_has_audio=False)
        self.assertEqual(code, smart_cut.EXIT_NO_AUDIO)
        self.assertIn("沒有音軌", stderr)
        editor.assert_not_called()
        self.assertFalse(output.exists())

    def test_temp_dir_on_cloud_sync_folder_is_refused(self):
        for path in ("~/Library/CloudStorage/GoogleDrive-x/temp", "/Volumes/x/Dropbox/temp",
                     "~/Library/Mobile Documents/com~apple~CloudDocs/tmp", "~/OneDrive - Org/tmp"):
            with self.assertRaises(ValueError):
                smart_cut.resolve_temp_root(Path(path))
        # 只是名字裡有這些字的本機資料夾不算
        self.assertIsNone(smart_cut.cloud_sync_marker(Path("/private/tmp/-Users-x-Library-CloudStorage-GoogleDrive-y/scratch")))
        self.assertIsNone(smart_cut.cloud_sync_marker(Path("/Volumes/Work/dropbox-export/tmp")))
        code, _, editor, stderr = self.run_main(["--temp-dir", "/tmp/Dropbox/smart-cut"])
        self.assertEqual(code, 1)
        self.assertIn("--temp-dir", stderr)
        editor.assert_not_called()

    def test_local_temp_dir_holds_the_working_files(self):
        with tempfile.TemporaryDirectory() as root:
            seen = []
            original = smart_cut.tempfile.TemporaryDirectory

            def spy(*args, **kwargs):
                seen.append(kwargs.get("dir"))
                return original(*args, **kwargs)

            with mock.patch.object(smart_cut.tempfile, "TemporaryDirectory", side_effect=spy):
                code, output, _, _ = self.run_main(["--temp-dir", root])
            self.assertEqual(code, 0)
            self.assertEqual(seen, [Path(root).resolve()])
            self.assertTrue(output.exists())


class ClipCutLocalFirst(unittest.TestCase):
    def test_short_is_written_to_local_temp_then_copied(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, srt, out_dir = root / "cut.mp4", root / "cut.srt", root / "drive" / "short-tmp"
            source.write_bytes(b"video")
            srt.write_text("1\n00:00:01,000 --> 00:00:02,000\n開頭。\n", encoding="utf-8")
            written = []

            def fake_cut(input_mp4, segments, out_mp4, fade=0.03):
                written.append(out_mp4)
                out_mp4.write_bytes(b"short-video")

            argv = ["clip_cut", "--input-mp4", str(source), "--input-srt", str(srt),
                    "--segments", "00:00:01-00:00:03", "--out-dir", str(out_dir)]
            with mock.patch.object(sys, "argv", argv), \
                 mock.patch.object(clip_cut, "check_deps"), \
                 mock.patch.object(clip_cut, "get_duration", return_value=10.0), \
                 mock.patch.object(clip_cut, "cut_video", side_effect=fake_cut), \
                 contextlib.redirect_stdout(io.StringIO()):
                clip_cut.main()
            self.assertNotEqual(written[0].parent, out_dir)
            self.assertFalse(written[0].parent.exists())
            self.assertEqual((out_dir / "short.mp4").read_bytes(), b"short-video")
            self.assertTrue((out_dir / "short.srt").exists())

    def test_empty_temp_output_is_not_delivered(self):
        with tempfile.TemporaryDirectory() as directory:
            empty, target = Path(directory) / "empty.mp4", Path(directory) / "out" / "short.mp4"
            empty.write_bytes(b"")
            with self.assertRaises(ValueError):
                clip_cut.deliver(empty, target)
            self.assertFalse(target.exists())


class TermReviewNoChanges(unittest.TestCase):
    SRT = "1\n00:00:00,000 --> 00:00:01,000\n用 Codex 跑\n\n2\n00:00:01,000 --> 00:00:02,000\n下一段\n"

    def make_report(self, directory):
        source, report = Path(directory) / "cleaned.srt", Path(directory) / "term-review.md"
        source.write_text(self.SRT, encoding="utf-8")
        with mock.patch.object(sys, "argv", ["review", str(source), "--out", str(report), "--auto"]), \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(review_subtitle_terms.main(), 0)
        return report

    def check(self, report):
        with mock.patch.object(sys, "argv", ["review", "--check", str(report)]), \
             contextlib.redirect_stdout(io.StringIO()) as out:
            code = review_subtitle_terms.main()
        return code, out.getvalue()

    def test_report_starts_with_unchecked_no_changes_box(self):
        with tempfile.TemporaryDirectory() as directory:
            text = self.make_report(directory).read_text(encoding="utf-8")
            self.assertIn("- [ ] 全部無誤（no_changes）", text)
            self.assertLess(text.index("no_changes"), text.index("| 段號"))

    def test_untouched_report_stops(self):
        with tempfile.TemporaryDirectory() as directory:
            code, out = self.check(self.make_report(directory))
            self.assertEqual(code, review_subtitle_terms.EXIT_STOP)
            self.assertIn("review_decision=unfilled", out)

    def test_ticked_box_lets_the_run_continue(self):
        with tempfile.TemporaryDirectory() as directory:
            report = self.make_report(directory)
            report.write_text(report.read_text(encoding="utf-8").replace("- [ ] 全部無誤", "- [x] 全部無誤"),
                              encoding="utf-8")
            code, out = self.check(report)
            self.assertEqual(code, 0)
            self.assertIn("review_decision=no_changes", out)

    def test_filled_correction_and_conflict(self):
        with tempfile.TemporaryDirectory() as directory:
            report = self.make_report(directory)
            filled = report.read_text(encoding="utf-8").replace("英文:Codex |  |", "英文:Codex | 用 CodeX 跑 |")
            report.write_text(filled, encoding="utf-8")
            code, out = self.check(report)
            self.assertEqual(code, 0)
            self.assertIn("review_decision=has_changes changed_rows=1", out)
            report.write_text(filled.replace("- [ ] 全部無誤", "- [x] 全部無誤"), encoding="utf-8")
            code, out = self.check(report)
            self.assertEqual(code, review_subtitle_terms.EXIT_STOP)
            self.assertIn("review_decision=conflict", out)

    def test_not_run_report_cannot_be_waved_through(self):
        report = "# 字幕術語確認表\n\n" + review_subtitle_terms.NOT_RUN_STATUS + "\n\n- [x] 全部無誤（no_changes）：…\n"
        self.assertEqual(review_subtitle_terms.review_decision(report)[0], "not-run")


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_PROCESSING_GATES_PY_74FFC5024F

# video-processing-automation/tests/test_resegment_no_speech.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_resegment_no_speech.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_resegment_no_speech.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_RESEGMENT_NO_SPEECH_PY_3DA7D8EF55'
"""沒有口白的影片：聽寫回空結果時，resegment.py 要寫出空字幕並正常結束，不能當成失敗。

以前它直接結束碼 1，transcribe_preferred.py 就把 faster-whisper 正確的空結果記成「後段失敗」，
改走 MacWhisper，而 MacWhisper 會對純配樂幻聽出「字幕志願者」之類的句子（2026-12-15 實例）。
"""

import contextlib
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest import mock
import os
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import resegment


class NoSpeechTranscript(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder)

    def run_resegment(self, payload: dict, *extra: str):
        source = self.folder / "w.json"
        source.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        out = self.folder / "sub" / "o.srt"
        argv = ["resegment", str(source), "--out", str(out), *extra]
        with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(io.StringIO()) as printed:
            result = resegment.main()
        return result, out, printed.getvalue()

    def test_empty_words_and_segments_write_an_empty_srt(self):
        result, out, printed = self.run_resegment({"segments": [], "words": [], "language": "zh"})
        self.assertEqual(result, 0)
        self.assertTrue(out.is_file())
        self.assertEqual(out.read_text(encoding="utf-8"), "")
        self.assertIn("段數：0", printed)

    def test_missing_keys_count_as_no_speech(self):
        result, out, _ = self.run_resegment({})
        self.assertEqual(result, 0)
        self.assertEqual(out.read_text(encoding="utf-8"), "")

    def test_no_speech_skips_silence_alignment(self):
        audio = self.folder / "a.wav"
        audio.write_bytes(b"placeholder")
        with mock.patch.object(resegment, "detect_silence") as detect:
            result, out, _ = self.run_resegment({"segments": [], "words": []}, "--audio", str(audio))
        self.assertEqual(result, 0)
        detect.assert_not_called()

    def test_speech_is_still_resegmented(self):
        words = [{"word": "今天", "start": 0.0, "end": 0.4}, {"word": "聊復盤。", "start": 0.4, "end": 1.0}]
        result, out, _ = self.run_resegment({"words": words, "segments": []})
        self.assertEqual(result, 0)
        self.assertIn("今天聊復盤。", out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_RESEGMENT_NO_SPEECH_PY_3DA7D8EF55

# video-processing-automation/tests/test_review2_fixes.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_review2_fixes.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_review2_fixes.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_REVIEW2_FIXES_PY_1141AA2FE6'
"""2026-12-19 第二輪審查（audio-to-md＋video-processing-automation 一起改）後補的測試。

- transcribe_preferred.py 的 --speakers auto：新的主要說話者規則、預設擋下（只有單人照一般順序；「探測根本沒跑起來」
  原本也照一般順序，2026-12-19 使用者決定改成停下）、
  探測回 0 卻沒寫 JSON、一位都沒聽到、dry-run 說明、人數範圍檢查、訊號結束代碼 128＋N。
- transcribe_macwhisper.py：app 的 mw 路徑可用 MACWHISPER_APP_BINARY 覆寫、認得 --[no-]speakers、轉錄時 stdin 關閉。
- whisperx_client.py：worker 回了格式不對的東西時丟 WhisperXUnavailable，呼叫端才會改用 faster-whisper。

不上傳、不轉錄、不載入模型：Groq 與 whisperx-python 都是假的。MacWhisper 靠模組層的 MACWHISPER_DISABLE=1 隔開
（MACWHISPER_APP_BINARY 有設時只用那個路徑，第三輪審查後才成立），測試碰不到真的 App。
"""
from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import transcribe_macwhisper  # noqa: E402
import transcribe_preferred  # noqa: E402
import whisperx_client  # noqa: E402


def setUpModule():
    os.environ["MACWHISPER_APP_BINARY"] = "/nonexistent/LAB/MacWhisper.app/Contents/MacOS/mw"


def tearDownModule():
    os.environ.pop("MACWHISPER_APP_BINARY", None)


# 和 audio-to-md/tests/test_audio_to_md.py 一模一樣的案例：兩邊的 main_speaker_count 必須一致
SPEAKER_COUNT_CASES = (
    ("12＋8 秒兩人對話", (("A", 12), ("B", 8)), 2),
    ("110＋9 秒兩人對話", (("A", 110), ("B", 9)), 2),
    ("30＋5 秒兩人對話", (("A", 30), ("B", 5)), 2),
    ("9.9＋9 秒兩人對話", (("A", 9.9), ("B", 9)), 2),
    ("10＋9 秒兩人對話", (("A", 10), ("B", 9)), 2),
    ("8.5＋8.5 秒短對話", (("A", 8.5), ("B", 8.5)), 2),
    ("一小時單人講課加 5 秒雜訊", (("A", 3600), ("B", 5)), 1),
    ("60 秒單人", (("A", 60),), 1),
    ("8 秒加 0.5 秒笑聲", (("A", 8), ("B", 0.5)), 1),
    ("500 秒主講加 5 秒插話", (("A", 500), ("B", 5)), 1),
    ("講者 3600 秒＋訪問者 100 秒（3% 最多算到 30 秒）", (("A", 3600), ("B", 100)), 2),
    ("講者 3600 秒＋訪問者 29 秒", (("A", 3600), ("B", 29)), 1),
    ("沒有任何說話者", (), 0),
)


def as_turns(pairs) -> list:
    out, t = [], 0.0
    for speaker, seconds in pairs:
        out.append({"start": t, "end": t + seconds, "speaker": speaker})
        t += seconds
    return out


class SpeakerCountRule(unittest.TestCase):
    """第二輪審查第 1 條：說話時間 ≥ max(1 秒, 總說話時間 × 3%) 就算一位，兩位以上是多人；沒有 10 秒門檻。"""

    def test_shared_case_table(self):
        for name, pairs, expected in SPEAKER_COUNT_CASES:
            with self.subTest(name):
                self.assertEqual(transcribe_preferred.main_speaker_count(as_turns(pairs)), expected)

    def test_no_cliff_at_ten_seconds(self):
        count = transcribe_preferred.main_speaker_count
        self.assertEqual(count(as_turns((("A", 9.9), ("B", 9)))), count(as_turns((("A", 10), ("B", 9)))))
        previous = 0
        for tenths in range(0, 400):
            now = count(as_turns((("A", 30), ("B", tenths / 10))))
            self.assertGreaterEqual(now, previous, tenths / 10)
            previous = now


def run_router(extra_args, results=None, probe_turns=None, probe_json_text=None, cloud=True,
               whisperx_python="whisperx-python"):
    """跑 transcribe_preferred.main（子程序全換成假的）；回傳 (結束碼, stdout, stderr, 呼叫的腳本名稱)。

    results：腳本名稱 → 結束代碼（或依序的清單）；探測（--diarize-only）的代碼用 "probe" 這個鍵。
    probe_turns：探測回 0 時寫進 JSON 的時間段；probe_json_text：直接寫這段文字；兩個都沒給就不寫 JSON。"""
    results = dict(results or {})
    calls = []

    def fake_run(command, dry_run):
        name = Path(command[1]).name
        is_probe = name == "transcribe_whisperx.py" and "--diarize-only" in command
        calls.append("probe" if is_probe else name)
        key = "probe" if is_probe else name
        code = results.get(key, 0)
        code = code.pop(0) if isinstance(code, list) else code
        if is_probe and code == 0 and not dry_run:
            target = Path(command[command.index("--speakers-json") + 1])
            if probe_turns is not None:
                target.write_text(json.dumps({"turns": probe_turns}), encoding="utf-8")
            elif probe_json_text is not None:
                target.write_text(probe_json_text, encoding="utf-8")
        return code

    with tempfile.TemporaryDirectory() as directory:
        audio = Path(directory) / "a.wav"
        audio.write_bytes(b"RIFF0000WAVE")
        argv = ["transcribe_preferred", str(audio), "--out", str(Path(directory) / "a.srt"), *extra_args]
        stdout, stderr = io.StringIO(), io.StringIO()
        with mock.patch.object(sys, "argv", argv), \
             mock.patch.object(transcribe_preferred, "run_command", side_effect=fake_run), \
             mock.patch.object(transcribe_preferred, "cloud_is_approved", return_value=cloud), \
             mock.patch.object(transcribe_preferred, "find_whisperx_python", return_value=whisperx_python), \
             contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            result = transcribe_preferred.main()
        return result, stdout.getvalue(), stderr.getvalue(), calls


class SpeakersAutoDefaultDeny(unittest.TestCase):
    """第二輪審查第 2、3、8 條與建議：探測只有「單人」能照一般順序，其他一律停下不上傳（「根本沒跑起來」原本也照
    一般順序，2026-12-19 使用者決定改成停下）。"""

    def test_probe_failures_stop_without_groq(self):
        for code, expected_exit, reason in ((7, 7, "whisperx-diarize-failed"), (1, 1, "whisperx-exit-1"),
                                            (2, 2, "whisperx-bad-input"), (4, 4, "whisperx-transcribe-failed"),
                                            (5, 5, "whisperx-align-failed"),
                                            (-9, 137, "whisperx-killed-by-signal-9"),
                                            (-11, 139, "whisperx-killed-by-signal-11")):
            with self.subTest(code=code):
                result, out, err, calls = run_router(["--speakers", "auto"], {"probe": code})
                self.assertEqual(result, expected_exit, out + err)
                self.assertEqual(calls, ["probe"])
                self.assertNotIn("route=groq", out)
                self.assertIn(f"speakers_probe=stopped reason={reason}", out)
                self.assertIn("沒有上傳任何東西", err)

    def test_probe_that_could_not_run_stops_without_upload(self):
        # 2026-12-19 使用者決定：沒裝 WhisperX（3）、沒有 token（6）時也停下；--local-only 也一樣停
        for code, reason in ((3, "whisperx-runtime-missing"), (6, "whisperx-hf-token-missing")):
            for extra in ([], ["--local-only"]):
                with self.subTest(code=code, extra=extra):
                    result, out, err, calls = run_router(["--speakers", "auto", *extra], {"probe": [code, 0]})
                    self.assertEqual(result, code, out + err)
                    self.assertEqual(calls, ["probe"])
                    self.assertNotIn("route=groq", out)
                    self.assertNotIn("speakers_probe=skipped", out)
                    self.assertIn(f"speakers_probe=stopped reason={reason}", out)
                    self.assertIn("沒有上傳任何東西", err)
                    self.assertIn("install_whisperx.sh", err)
        result, out, err, calls = run_router(["--speakers", "auto"], whisperx_python=None)
        self.assertEqual(result, transcribe_preferred.WHISPERX_RUNTIME_MISSING, out + err)
        self.assertEqual(calls, [])
        self.assertIn("speakers_probe=stopped reason=whisperx-runtime-missing", out)
        self.assertIn("沒辦法數人數", err)

    def test_probe_exit_0_without_usable_json_stops(self):
        for text in (None, "not json", "[1, 2]", '{"turns": [{"start": 0}]}'):
            with self.subTest(text=text):
                result, out, err, calls = run_router(["--speakers", "auto"], probe_json_text=text)
                self.assertEqual(result, transcribe_preferred.PROBE_UNSETTLED, out + err)
                self.assertEqual(calls, ["probe"])
                self.assertIn("speakers_probe=stopped reason=whisperx-probe-exit-0-without-usable-speakers-json", out)
                self.assertNotIn("Traceback", err)

    def test_zero_speakers_is_unknown_and_stops(self):
        result, out, _, calls = run_router(["--speakers", "auto"], probe_turns=[])
        self.assertEqual(result, transcribe_preferred.PROBE_UNSETTLED)
        self.assertEqual(calls, ["probe"])
        self.assertIn("speakers_probe=stopped reason=whisperx-probe-heard-no-speaker-count-unknown", out)

    def test_short_dialogues_skip_groq(self):
        for pairs in ((("S0", 12), ("S1", 8)), (("S0", 110), ("S1", 9)), (("S0", 30), ("S1", 5)), (("S0", 10), ("S1", 9))):
            with self.subTest(pairs=pairs):
                result, out, _, calls = run_router(["--speakers", "auto"], probe_turns=as_turns(pairs))
                self.assertEqual(result, 0)
                self.assertIn("speakers_probe=multi main_speakers=2", out)
                self.assertNotIn("transcribe_groq.py", calls)

    def test_single_speaker_still_follows_the_usual_order(self):
        result, out, _, calls = run_router(["--speakers", "auto"], probe_turns=as_turns((("S0", 3600), ("S1", 5))))
        self.assertEqual(result, 0)
        self.assertIn("speakers_probe=single main_speakers=1", out)
        self.assertIn("transcribe_groq.py", calls)


class SpeakersAutoDryRunAndRanges(unittest.TestCase):
    """第二輪審查第 9 條與建議：dry-run 說清楚每一種結果；人數範圍不合理時一開始就拒絕。"""

    def plan(self, out):
        return next(line for line in out.splitlines() if line.startswith("speakers_auto_plan="))

    def test_dry_run_explains_every_outcome_instead_of_showing_groq(self):
        result, out, _, _ = run_router(["--speakers", "auto", "--dry-run"])
        self.assertEqual(result, 0)
        plan = self.plan(out)
        self.assertIn("two or more speakers -> whisperx only, never groq", plan)
        self.assertIn("probe could not run (no WhisperX, no Hugging Face token), diarization failed, "
                      "no speaker heard, crash or signal -> stop, nothing uploaded", plan)
        self.assertNotIn("may upload", plan)
        self.assertIn("engine_planned=decided-by-probe", out)
        self.assertNotIn("route=groq", out)
        _, out, _, _ = run_router(["--speakers", "auto", "--dry-run", "--local-only"])
        self.assertNotIn("may upload", self.plan(out))
        self.assertIn("(no upload)", self.plan(out))

    def test_speaker_ranges_are_checked_first(self):
        for flags in (["--speakers", "on", "--min-speakers", "3", "--max-speakers", "2"],
                      ["--speakers", "auto", "--max-speakers", "1"]):
            with self.subTest(flags=flags):
                result, _, err, calls = run_router(flags)
                self.assertEqual(result, 2)
                self.assertEqual(calls, [])
                self.assertIn("speakers", err)
        result, _, _, calls = run_router(["--speakers", "on", "--max-speakers", "1"])
        self.assertEqual(result, 0)
        self.assertIn("transcribe_whisperx.py", calls)


class SignalExitCodes(unittest.TestCase):
    """第二輪審查第 7 條：子程序被訊號結束時，結束代碼是 128＋訊號編號（以前 -9 變成 247），原因寫 killed-by-signal。"""

    def test_every_route_reports_signals_the_shell_way(self):
        killed = {name: -9 for name in ("transcribe_groq.py", "transcribe_whisperx.py", "transcribe_local.py",
                                        "transcribe_macwhisper.py", "transcribe_whisper_cli.py")}
        for flags in (["--engine", "faster-whisper"], ["--engine", "whisperx"], ["--engine", "macwhisper"],
                      ["--engine", "whisper.cpp"], ["--engine", "groq"], ["--speakers", "on"], []):
            with self.subTest(flags=flags):
                result, out, err, _ = run_router(flags, dict(killed))
                self.assertEqual(result, 137, out + err)
        _, out, _, _ = run_router([], dict(killed))
        for reason in ("fallback=whisperx reason=groq-killed-by-signal-9",
                       "fallback=faster-whisper reason=whisperx-killed-by-signal-9",
                       "fallback=macwhisper reason=faster-whisper-killed-by-signal-9"):
            self.assertIn(reason, out)
        _, _, err, _ = run_router(["--speakers", "on"], dict(killed))
        self.assertIn("reason=whisperx-killed-by-signal-9", err)
        self.assertEqual(transcribe_preferred.exit_status(-15), 143)
        self.assertEqual(transcribe_preferred.exit_status(6), 6)


FAKE_GROQ = '''import os, pathlib, sys
pathlib.Path(os.environ["LAB_MARKER"]).write_text("FAKE_GROQ_UPLOAD " + sys.argv[1] + "\\n")
sys.exit(0)
'''

FAKE_WHISPERX = r'''#!/bin/bash
args=("$@")
for ((i=0;i<${#args[@]};i++)); do
  if [ "${args[$i]}" = "--speakers-json" ]; then sj="${args[$((i+1))]}"; fi
done
for a in "$@"; do
  if [ "$a" = "--diarize-only" ]; then
    if [ -n "${LAB_PROBE_SIG:-}" ]; then kill -"${LAB_PROBE_SIG}" $$; fi
    if [ -n "${LAB_PROBE_EXIT:-}" ]; then exit "${LAB_PROBE_EXIT}"; fi
    if [ -n "${LAB_PROBE_NOJSON:-}" ]; then exit 0; fi
    printf '%s' "${LAB_TURNS}" > "$sj"
    exit 0
  fi
done
kill -"${LAB_SIG:-KILL}" $$
'''


@unittest.skipIf(os.name == "nt", "假 whisperx-python 是 bash 腳本")
class SpeakersAutoEndToEnd(unittest.TestCase):
    """真的跑 transcribe_preferred.py（假 Groq、假 whisperx-python、有常駐同意檔）：審查者的重現情境都不能上傳。"""

    def lab(self) -> Path:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        shutil.copytree(SCRIPT_DIR, tmp / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        (tmp / "scripts" / "transcribe_groq.py").write_text(FAKE_GROQ, encoding="utf-8")
        (tmp / "bin").mkdir()
        (tmp / "bin" / "whisperx-python").write_text(FAKE_WHISPERX, encoding="utf-8")
        (tmp / "bin" / "whisperx-python").chmod(0o755)
        consent = tmp / "home" / ".codex" / "audio-to-md" / "cloud-upload-approved"
        consent.parent.mkdir(parents=True)
        consent.write_text("approved\n", encoding="utf-8")
        (tmp / "interview.m4a").write_bytes(b"x")
        return tmp

    def run_router(self, lab: Path, name: str, extra=(), **env):
        marker = lab / f"marker_{name}.txt"
        clean = {"HOME": str(lab / "home"), "PATH": f"{lab / 'bin'}:/usr/bin:/bin", "LAB_MARKER": str(marker),
                 "PYTHONDONTWRITEBYTECODE": "1", "MACWHISPER_APP_BINARY": "/nonexistent/mw", **env}
        result = subprocess.run([sys.executable, str(lab / "scripts" / "transcribe_preferred.py"),
                                 str(lab / "interview.m4a"), "--out", str(lab / f"out_{name}" / "x.srt"),
                                 "--speakers", "auto", *extra],
                                env=clean, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=120)
        return result, marker

    def test_reviewer_scenarios_never_upload(self):
        lab = self.lab()
        two = json.dumps({"turns": as_turns((("S0", 12), ("S1", 8)))})
        cases = (("probe-kill", {"LAB_PROBE_SIG": "KILL"}, 137, "whisperx-killed-by-signal-9"),
                 ("probe-segv", {"LAB_PROBE_SIG": "SEGV"}, 139, "whisperx-killed-by-signal-11"),
                 ("probe-exit-1", {"LAB_PROBE_EXIT": "1"}, 1, "whisperx-exit-1"),
                 ("probe-exit-4", {"LAB_PROBE_EXIT": "4"}, 4, "whisperx-transcribe-failed"),
                 ("probe-exit-7", {"LAB_PROBE_EXIT": "7"}, 7, "whisperx-diarize-failed"),
                 ("probe-no-json", {"LAB_PROBE_NOJSON": "1"}, 1, "without-usable-speakers-json"),
                 ("12-8-then-kill", {"LAB_TURNS": two, "LAB_SIG": "KILL"}, 137, "whisperx-killed-by-signal-9"))
        for name, env, expected, reason in cases:
            with self.subTest(name):
                result, marker = self.run_router(lab, name, **env)
                output = result.stdout + result.stderr
                self.assertEqual(result.returncode, expected, output)
                self.assertNotIn("route=groq", result.stdout, output)
                self.assertFalse(marker.exists(), output)
                self.assertIn(reason, output)
                self.assertNotIn("Traceback", output)

    def test_probe_that_could_not_run_never_uploads(self):
        # 2026-12-19 使用者決定：沒辦法數人數（沒裝 WhisperX、找不到共用腳本、沒有 token）也停下；
        # --local-only、--engine whisperx 一樣停，而且任何引擎都不跑
        cases = (("exit-3", {"LAB_PROBE_EXIT": "3"}, (), "whisperx-runtime-missing"),
                 ("exit-6", {"LAB_PROBE_EXIT": "6"}, (), "whisperx-hf-token-missing"),
                 ("exit-6-local", {"LAB_PROBE_EXIT": "6"}, ("--local-only",), "whisperx-hf-token-missing"),
                 ("exit-6-whisperx", {"LAB_PROBE_EXIT": "6"}, ("--engine", "whisperx"), "whisperx-hf-token-missing"))
        lab = self.lab()
        for name, env, extra, reason in cases:
            with self.subTest(name):
                result, marker = self.run_router(lab, name, extra, **env)
                output = result.stdout + result.stderr
                self.assertEqual(result.returncode, int(env["LAB_PROBE_EXIT"]), output)
                self.assertNotIn("route=", result.stdout, output)
                self.assertFalse(marker.exists(), output)
                self.assertIn(f"speakers_probe=stopped reason={reason}", result.stdout)
                self.assertIn(f"engine_failed=whisperx reason={reason}", result.stdout)
                self.assertIn("install_whisperx.sh", result.stderr)
        no_python = self.lab()
        (no_python / "bin" / "whisperx-python").unlink()
        no_script = self.lab()
        (no_script / "scripts" / "transcribe_whisperx.py").unlink()
        for name, missing_lab, reason in (("no-python", no_python, "whisperx-runtime-missing"),
                                          ("no-script", no_script, "whisperx-script-missing")):
            with self.subTest(name):
                result, marker = self.run_router(missing_lab, name)
                output = result.stdout + result.stderr
                self.assertEqual(result.returncode, transcribe_preferred.WHISPERX_RUNTIME_MISSING, output)
                self.assertNotIn("route=", result.stdout, output)
                self.assertFalse(marker.exists(), output)
                self.assertIn(f"speakers_probe=stopped reason={reason}", result.stdout)
                self.assertIn("install_whisperx.sh", result.stderr)


class MacWhisperAdapter(unittest.TestCase):
    """建議：app 的 mw 路徑可覆寫（測試指到不存在的路徑）、認得 --[no-]speakers、轉錄時 stdin 關閉。"""

    def fake_cli(self, directory: Path, help_line: str) -> Path:
        cli = directory / "mw"
        cli.write_text(f"#!{sys.executable}\nimport sys\nprint('USAGE: mw transcribe [<options>] <paths>')\n"
                       f"print({help_line!r})\n", encoding="utf-8")
        cli.chmod(0o755)
        return cli

    def test_app_binary_comes_from_the_environment(self):
        with tempfile.TemporaryDirectory() as directory:
            app = self.fake_cli(Path(directory), "")
            env = {"HOME": directory, "PATH": "/nonexistent", "MACWHISPER_APP_BINARY": str(app)}
            with mock.patch.dict(os.environ, env, clear=True):
                self.assertEqual(transcribe_macwhisper.app_binary(), app)
                self.assertEqual(transcribe_macwhisper.find_binary(), str(app))
            with mock.patch.dict(os.environ, {"HOME": directory, "PATH": "/nonexistent"}, clear=True):
                self.assertEqual(transcribe_macwhisper.app_binary(), transcribe_macwhisper.DEFAULT_BINARY)

    def test_both_help_spellings_turn_speakers_off(self):
        with tempfile.TemporaryDirectory() as directory:
            for line, expected in (("  --[no-]speakers   Enable or disable speaker detection", "yes"),
                                   ("  --speakers/--no-speakers   Enable or disable", "yes"),
                                   ("  --speaker-names/--no-speaker-names", "no")):
                with self.subTest(line=line):
                    cli = self.fake_cli(Path(directory), line)
                    self.assertEqual(transcribe_macwhisper.no_speakers_support(str(cli)), expected)

    def test_transcription_runs_with_stdin_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            media = root / "clip.wav"
            media.write_bytes(b"RIFF0000WAVE")
            seen = {}

            def fake_run(command, **kwargs):
                seen.update(kwargs)
                Path(command[command.index("--output") + 1]).write_text(
                    "1\n00:00:00,000 --> 00:00:01,000\n測試\n", encoding="utf-8")
                return SimpleNamespace(returncode=0)

            argv = ["transcribe_macwhisper.py", str(media), "--out", str(root / "out.srt")]
            with mock.patch.object(sys, "argv", argv), \
                 mock.patch.object(transcribe_macwhisper, "find_binary", return_value="/usr/bin/true"), \
                 mock.patch.object(transcribe_macwhisper, "no_speakers_support", return_value="yes"), \
                 mock.patch.object(transcribe_macwhisper.subprocess, "run", side_effect=fake_run), \
                 contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(transcribe_macwhisper.main(), 0)
            self.assertIs(seen.get("stdin"), subprocess.DEVNULL)


BAD_WORKER = """
import json, sys
mode = sys.argv[1]
if mode == "badhello":
    print("loading model...", flush=True)
    sys.stdin.read(); sys.exit(0)
print(json.dumps({"ready": True, "device": "cpu", "version": "t"}), flush=True)
for line in sys.stdin:
    q = json.loads(line)
    if mode == "notjson":
        print("Traceback: something printed to stdout", flush=True)
    elif mode == "list":
        print(json.dumps([q["id"]]), flush=True)
    elif mode == "nosegments":
        print(json.dumps({"id": q["id"], "language": "zh"}), flush=True)
    elif mode == "badrow":
        print(json.dumps({"id": q["id"], "segments": ["not a row"]}), flush=True)
"""


class WhisperXClientProtocol(unittest.TestCase):
    """主 Agent 補充：worker 回非 JSON、缺欄位時要丟 WhisperXUnavailable（whisperx-protocol-error），不讓上游工具當掉。"""

    REAL_WORKER = whisperx_client._Worker

    def use(self, mode):
        real = self.REAL_WORKER
        command = [sys.executable, "-c", BAD_WORKER, mode]
        patch = mock.patch.object(whisperx_client, "_Worker", lambda model, device: real(model, device, command))
        patch.start()
        self.addCleanup(patch.stop)
        whisperx_client._workers.clear()
        self.addCleanup(whisperx_client._workers.clear)

    def test_bad_replies_become_whisperx_unavailable(self):
        for mode, detail in (("badhello", "not JSON"), ("notjson", "not JSON"), ("list", "expected a JSON object"),
                             ("nosegments", "KeyError"), ("badrow", "TypeError")):
            with self.subTest(mode=mode):
                self.use(mode)
                with self.assertRaisesRegex(whisperx_client.WhisperXUnavailable,
                                            f"^whisperx-protocol-error: .*{detail}"):
                    whisperx_client.WhisperXModel().transcribe("a.wav", language="zh")
                for worker in whisperx_client._workers.values():
                    self.assertIsNotNone(worker.process.poll(), "讀不懂的 worker 要關掉，下次重開")

    def test_caller_falls_back_to_faster_whisper(self):
        for mode in ("notjson", "nosegments"):
            with self.subTest(mode=mode):
                self.use(mode)
                local = mock.Mock()
                local.transcribe.return_value = (["local"], None)
                notes = []
                asr = whisperx_client.WhisperXFirst(lambda: local, note=notes.append)
                self.assertEqual(asr.transcribe("a.wav", language="zh"), (["local"], None))
                self.assertTrue(asr.reason.startswith("whisperx-protocol-error: "), asr.reason)
                self.assertEqual(asr.engine_report()["engine"], "faster-whisper")
                self.assertTrue(any("fallback=faster-whisper reason=whisperx-protocol-error" in n for n in notes))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_REVIEW2_FIXES_PY_1141AA2FE6

# video-processing-automation/tests/test_review3_fixes.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_review3_fixes.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_review3_fixes.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_REVIEW3_FIXES_PY_F2C6D38A73'
"""2026-12-19 第三輪審查（audio-to-md＋video-processing-automation 一起改）後補的測試。

- transcribe_preferred.py：引擎回 ≥100（例如包裝檔 exec 不存在的 venv python → 127）不再被當成「後段失敗」；
  router 收到 SIGTERM／SIGHUP／SIGINT 時把訊號轉給正在跑的引擎；stdout 逐行送出；單一引擎失敗印 engine_failed；
  探測失敗不留 .probe.json。
- transcribe_macwhisper.py：MACWHISPER_DISABLE=1 一律不可用、MACWHISPER_APP_BINARY 有設時只用它；CLI 被訊號結束回 128＋N。
- whisperx_client.py：回覆錯位時關掉 worker、下次重開；WhisperXFirst 改用本機引擎後關掉 WhisperX worker。

不上傳、不轉錄、不載入模型；每個測試模組都設 MACWHISPER_DISABLE=1，碰不到真的 MacWhisper。
"""
from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest import mock
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

TESTS_DIR = Path(__file__).resolve().parent
SCRIPT_DIR = TESTS_DIR.parent / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(TESTS_DIR))

import transcribe_macwhisper  # noqa: E402
import transcribe_preferred  # noqa: E402
import whisperx_client  # noqa: E402
from test_review2_fixes import run_router  # noqa: E402


class EngineCodesAboveHundred(unittest.TestCase):
    """第三輪審查第 1 條：引擎自己回 127 不是「聽寫成功、後段失敗」，要照順序改走下一個引擎。"""

    def test_whisperx_127_falls_back_to_faster_whisper(self):
        result, out, err, calls = run_router([], {"transcribe_whisperx.py": 127}, cloud=False)
        self.assertEqual(result, 0, out + err)
        self.assertIn("fallback=faster-whisper reason=whisperx-exit-127", out)
        self.assertNotIn("post-step", out + err)
        self.assertIn("transcribe_local.py", calls)
        self.assertIn("engine_used=faster-whisper", out)

    def test_local_127_is_an_engine_failure(self):
        result, out, err, calls = run_router(["--engine", "faster-whisper"], {"transcribe_local.py": 127})
        self.assertEqual(result, 127)
        self.assertIn("engine_failed=faster-whisper reason=faster-whisper-exit-127", out)
        self.assertNotIn("後段", err)
        _, out, _, calls = run_router([], {"transcribe_whisperx.py": 4, "transcribe_local.py": 127}, cloud=False)
        self.assertIn("fallback=macwhisper reason=faster-whisper-exit-127", out)

    def test_a_real_post_step_failure_is_still_recognised(self):
        result, out, err, calls = run_router([], {"resegment.py": 3}, cloud=False)
        self.assertIn("fallback=macwhisper reason=whisperx-ok-post-step-failed-exit-3", out)
        self.assertNotIn("transcribe_local.py", calls)


class SingleEngineFailuresAreNamed(unittest.TestCase):
    """第三輪審查第 6 條：單一引擎路線與最後的 MacWhisper 失敗時，和 audio-to-md 一樣印 engine_failed=… reason=…。"""

    def test_every_single_engine_route_names_its_failure(self):
        cases = ((["--engine", "whisper.cpp"], {"transcribe_whisper_cli.py": 3}, "engine_failed=whisper.cpp reason=whisper.cpp-exit-3"),
                 (["--engine", "macwhisper"], {"transcribe_macwhisper.py": -9}, "engine_failed=macwhisper reason=macwhisper-killed-by-signal-9"),
                 (["--engine", "whisperx"], {"transcribe_whisperx.py": 4}, "engine_failed=whisperx reason=whisperx-transcribe-failed"),
                 (["--engine", "groq"], {"transcribe_groq.py": 7}, "engine_failed=groq reason=groq-rate-limit-or-quota-http-429"),
                 (["--speakers", "on"], {"transcribe_whisperx.py": 6}, "engine_failed=whisperx reason=whisperx-hf-token-missing"),
                 ([], {"transcribe_groq.py": 7, "transcribe_whisperx.py": 4, "transcribe_local.py": 1,
                       "transcribe_macwhisper.py": 2}, "engine_failed=macwhisper reason=macwhisper-exit-2"))
        for flags, results, line in cases:
            with self.subTest(flags=flags):
                result, out, _, _ = run_router(flags, results)
                self.assertNotEqual(result, 0)
                self.assertEqual(out.strip().splitlines()[-1], line)

    def test_macwhisper_cli_killed_by_a_signal_exits_128_plus_n(self):
        with tempfile.TemporaryDirectory() as directory:
            media = Path(directory) / "clip.wav"
            media.write_bytes(b"RIFF0000WAVE")
            argv = ["transcribe_macwhisper.py", str(media), "--out", str(Path(directory) / "out.srt")]
            err = io.StringIO()
            with mock.patch.object(sys, "argv", argv), \
                 mock.patch.object(transcribe_macwhisper, "find_binary", return_value="/usr/bin/true"), \
                 mock.patch.object(transcribe_macwhisper, "no_speakers_support", return_value="yes"), \
                 mock.patch.object(transcribe_macwhisper.subprocess, "run", return_value=SimpleNamespace(returncode=-9)), \
                 contextlib.redirect_stderr(err):
                self.assertEqual(transcribe_macwhisper.main(), 137)
            self.assertIn("killed by signal 9", err.getvalue())


class ProbeLeftovers(unittest.TestCase):
    """第三輪審查建議：探測失敗回非 0 時，不留半成品的 .probe.json。"""

    def test_failed_probe_removes_its_json(self):
        with tempfile.TemporaryDirectory() as directory:
            audio = Path(directory) / "a.wav"
            audio.write_bytes(b"RIFF0000WAVE")
            probe = Path(directory) / "a.speakers.probe.json"

            def fake_run(command, dry_run):
                if "--diarize-only" in command:
                    probe.write_text('{"turns": []}', encoding="utf-8")
                    return 7
                return 0

            for code in (7, 6):
                with self.subTest(code=code):
                    results = {"code": code}

                    def run(command, dry_run, results=results):
                        value = fake_run(command, dry_run)
                        return results["code"] if "--diarize-only" in command else value

                    argv = ["tp", str(audio), "--out", str(Path(directory) / "a.srt"), "--speakers", "auto"]
                    with mock.patch.object(sys, "argv", argv), \
                         mock.patch.object(transcribe_preferred, "run_command", side_effect=run), \
                         mock.patch.object(transcribe_preferred, "cloud_is_approved", return_value=False), \
                         mock.patch.object(transcribe_preferred, "find_whisperx_python", return_value="whisperx-python"), \
                         contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                        transcribe_preferred.main()
                    self.assertFalse(probe.exists())


FAKE_SLOW_GROQ = '''import os, pathlib, sys, time
marker = pathlib.Path(os.environ["LAB_MARKER"])
marker.write_text("STARTED\\n")
time.sleep(2)
marker.write_text("STARTED\\nFINISHED_UPLOAD\\n")
'''


@unittest.skipIf(os.name == "nt", "POSIX signals")
class RouterStopSignals(unittest.TestCase):
    """第三輪審查第 2、3 條：router 被停時正在上傳的子程序一起停；用管線擷取時 route= 行不會不見。"""

    def lab(self) -> Path:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        shutil.copytree(SCRIPT_DIR, tmp / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        (tmp / "scripts" / "transcribe_groq.py").write_text(FAKE_SLOW_GROQ, encoding="utf-8")
        (tmp / "home").mkdir()
        (tmp / "interview.m4a").write_bytes(b"x")
        return tmp

    def run_and_stop(self, lab: Path, signum: int, whole_group: bool):
        marker = lab / f"marker_{signum}_{whole_group}.txt"
        env = {"HOME": str(lab / "home"), "PATH": "/usr/bin:/bin", "LAB_MARKER": str(marker),
               "MACWHISPER_DISABLE": "1", "PYTHONDONTWRITEBYTECODE": "1"}
        proc = subprocess.Popen([sys.executable, str(lab / "scripts" / "transcribe_preferred.py"),
                                 str(lab / "interview.m4a"), "--out", str(lab / "out" / "x.srt"), "--allow-cloud"],
                                env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, start_new_session=True)
        deadline = time.time() + 20
        while not marker.exists() and time.time() < deadline:
            time.sleep(0.05)
        self.assertTrue(marker.exists(), "假上傳沒有開始")
        time.sleep(0.2)
        if whole_group:
            os.killpg(proc.pid, signum)
        else:
            os.kill(proc.pid, signum)
        out = proc.communicate(timeout=30)[0]
        time.sleep(2.5)
        return proc.returncode, out, marker.read_text()

    def test_stop_signals_reach_the_running_upload(self):
        lab = self.lab()
        for signum, whole_group in ((signal.SIGTERM, False), (signal.SIGHUP, False), (signal.SIGINT, False)):
            with self.subTest(signal=signum):
                code, out, marker = self.run_and_stop(lab, signum, whole_group)
                self.assertEqual(code, 128 + signum, out)
                self.assertNotIn("FINISHED_UPLOAD", marker, out)
                self.assertIn(f"stopped_by_signal={signum}", out)

    def test_route_lines_survive_a_group_stop_when_piped(self):
        code, out, marker = self.run_and_stop(self.lab(), signal.SIGTERM, True)
        self.assertEqual(code, 128 + signal.SIGTERM, out)
        self.assertIn("route=groq", out)
        self.assertNotIn("FINISHED_UPLOAD", marker)

    def test_group_sigkill_also_stops_the_upload(self):
        # 最後驗收：引擎若開在自己的程序群組，整組 SIGKILL（router 攔不到）後會脫離、把上傳做完
        code, out, marker = self.run_and_stop(self.lab(), signal.SIGKILL, True)
        self.assertEqual(code, -signal.SIGKILL, out)
        self.assertNotIn("FINISHED_UPLOAD", marker, out)


class MacWhisperIsolation(unittest.TestCase):
    """第三輪審查第 4 條：MACWHISPER_DISABLE=1 一律不可用；MACWHISPER_APP_BINARY 有設時只用它，不找共用包裝檔與 PATH。"""

    def fake(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"#!{sys.executable}\nimport os, pathlib\n"
                        "pathlib.Path(os.environ['FAKE_MW_LOG']).write_text('ran')\n", encoding="utf-8")
        path.chmod(0o755)
        return path

    def test_app_binary_is_the_only_place_looked_at(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shared = self.fake(root / "home" / ".codex" / "python-tools" / "bin" / "macwhisper-cli")
            on_path = self.fake(root / "bin" / "mw")
            base = {"HOME": str(root / "home"), "PATH": f"{root / 'bin'}:/usr/bin:/bin"}
            with mock.patch.dict(os.environ, {**base, "MACWHISPER_APP_BINARY": str(root / "missing")}, clear=True):
                self.assertIsNone(transcribe_macwhisper.find_binary())
            with mock.patch.dict(os.environ, {**base, "MACWHISPER_APP_BINARY": str(on_path)}, clear=True):
                self.assertEqual(transcribe_macwhisper.find_binary(), str(on_path))
            with mock.patch.dict(os.environ, base, clear=True):
                self.assertEqual(transcribe_macwhisper.find_binary(), str(shared))   # 沒設時照舊順序

    def test_disable_wins_and_nothing_runs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cli = self.fake(root / "mw")
            media = root / "clip.wav"
            media.write_bytes(b"RIFF0000WAVE")
            log = root / "ran.txt"
            env = {"HOME": str(root), "PATH": "/usr/bin:/bin", "MACWHISPER_DISABLE": "1",
                   "MACWHISPER_APP_BINARY": str(cli), "FAKE_MW_LOG": str(log), "PYTHONDONTWRITEBYTECODE": "1"}
            result = subprocess.run([sys.executable, str(SCRIPT_DIR / "transcribe_macwhisper.py"), str(media),
                                     "--out", str(root / "out.srt")], env=env, stdin=subprocess.DEVNULL,
                                    capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn("MACWHISPER_DISABLE", result.stderr)
            self.assertFalse(log.exists(), "MACWHISPER_DISABLE=1 時還是執行了 CLI")

    def test_every_test_module_turns_macwhisper_off(self):
        modules = sorted(TESTS_DIR.glob("test*.py"))
        audio = TESTS_DIR.parents[1] / "audio-to-md" / "tests"
        modules += sorted(audio.glob("test*.py")) if audio.is_dir() else []
        missing = [p.name for p in modules if 'os.environ["MACWHISPER_DISABLE"] = "1"' not in p.read_text(encoding="utf-8")]
        self.assertEqual(missing, [])
        self.assertEqual(os.environ.get("MACWHISPER_DISABLE"), "1")


OUT_OF_STEP_WORKER = r'''
import json, sys
print(json.dumps({"ready": True, "device": "cpu", "version": "t"}), flush=True)
first = True
for line in sys.stdin:
    q = json.loads(line)
    row = {"start": 0, "end": 1, "text": "AUDIO-" + str(q["id"]), "avg_logprob": 0}
    print(json.dumps({"id": q["id"], "segments": [row]}), flush=True)
    if first:   # 第一筆回兩次：之後每一筆都會對到上一筆的回覆
        print(json.dumps({"id": q["id"], "segments": [row]}), flush=True)
        first = False
'''

FAILING_WORKER = r'''
import json, sys
print(json.dumps({"ready": True, "device": "cpu", "version": "t"}), flush=True)
for line in sys.stdin:
    q = json.loads(line)
    print(json.dumps({"id": q["id"], "error": "RuntimeError: MPS backend out of memory"}), flush=True)
'''


class WhisperXWorkerLifecycle(unittest.TestCase):
    """第三輪審查第 8、9 條：回覆錯位時關掉 worker、下次重開；改用 faster-whisper 後關掉 WhisperX worker。"""

    REAL_WORKER = whisperx_client._Worker

    def use(self, source):
        real = self.REAL_WORKER
        command = [sys.executable, "-c", source]
        patch = mock.patch.object(whisperx_client, "_Worker", lambda model, device: real(model, device, command))
        patch.start()
        self.addCleanup(patch.stop)
        whisperx_client._workers.clear()
        self.addCleanup(whisperx_client._workers.clear)

    def test_out_of_step_worker_is_closed_and_restarted(self):
        self.use(OUT_OF_STEP_WORKER)
        first, _ = whisperx_client.WhisperXModel().transcribe("a1.wav")
        self.assertEqual(first[0].text, "AUDIO-1")
        old = next(iter(whisperx_client._workers.values()))
        with self.assertRaisesRegex(whisperx_client.WhisperXUnavailable, "whisperx-protocol-error: worker-out-of-step"):
            whisperx_client.WhisperXModel().transcribe("a2.wav")
        self.assertIsNotNone(old.process.poll(), "錯位的 worker 要關掉")
        third, _ = whisperx_client.WhisperXModel().transcribe("a3.wav")   # 重開一支新的，回到正常
        self.assertEqual(third[0].text, "AUDIO-1")
        self.assertIsNot(next(iter(whisperx_client._workers.values())), old)

    def test_switching_to_faster_whisper_closes_the_whisperx_worker(self):
        self.use(FAILING_WORKER)
        local = mock.Mock()
        local.transcribe.return_value = (["local"], None)
        asr = whisperx_client.WhisperXFirst(lambda: local, note=lambda text: None)
        for n in range(3):
            self.assertEqual(asr.transcribe(f"a{n}.wav", language="zh"), (["local"], None))
        self.assertEqual(asr.engine_report()["engine"], "faster-whisper")
        alive = [w.process.poll() is None for w in whisperx_client._workers.values()]
        self.assertEqual(alive, [False], "改用 faster-whisper 之後 WhisperX worker 還開著")


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_REVIEW3_FIXES_PY_F2C6D38A73

# video-processing-automation/tests/test_review_fixes.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_review_fixes.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_review_fixes.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_REVIEW_FIXES_PY_10724A35D6'
"""2026-12-14 獨立審查找到的問題：每一條在修正前的程式都會失敗。"""

from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import apply_vocab
import resegment
import review_subtitle_terms
import semantic_subtitles
import transcribe_groq
import transcribe_preferred


def word(text, start, end):
    return {"word": text, "start": start, "end": end}


def srt_text(entries):
    return "\n\n".join(f"{index}\n{resegment.ms_tc(start)} --> {resegment.ms_tc(end)}\n{text}"
                       for index, (start, end, text) in enumerate(entries, 1)) + "\n"


def run_quiet(function, *args):
    with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
        result = function(*args)
    return result, out.getvalue(), err.getvalue()


def temp_folder(test: unittest.TestCase) -> Path:
    folder = Path(tempfile.mkdtemp())
    test.addCleanup(shutil.rmtree, folder)
    return folder


class SilenceGapsTolerateTailOvershoot(unittest.TestCase):
    """審查 1：Whisper 尾字結束比真實靜音起點晚 0.1–0.3 秒時，停頓仍要生效。"""

    def test_overshoot_up_to_a_third_of_a_second_still_counts(self):
        for overshoot in (0.04, 0.10, 0.20, 0.30):
            with self.subTest(overshoot=overshoot):
                end = 2.0 + overshoot
                entries = [(0.0, end, "完整句。"), (end, 5.0, "下一句")]
                actual, shifted = resegment.adjust_entries_to_silence(entries, [(2.0, 3.5)], [0.6, 3.8])
                self.assertEqual(shifted, 1)
                self.assertEqual(actual[1][0], 3.5)
                self.assertEqual(actual[0][1], end)            # 結束時間不往前縮

    def test_breath_inside_the_sentence_is_still_ignored(self):
        entries = [(0.0, 2.2, "停一下再講完。"), (2.2, 5.0, "下一句")]
        for silence in ((1.7, 1.95), (2.0, 2.15), (1.95, 2.3)):
            with self.subTest(silence=silence):
                self.assertEqual(resegment.adjust_entries_to_silence(entries, [silence], [0.6, 3.8]), (entries, 0))

    def test_overshoot_beyond_tolerance_is_not_trusted(self):
        entries = [(0.0, 2.5, "完整句。"), (2.5, 5.0, "下一句")]
        self.assertEqual(resegment.adjust_entries_to_silence(entries, [(2.0, 3.5)], [0.6, 3.8]), (entries, 0))

    @unittest.skipUnless(shutil.which("ffmpeg"), "需要本機 FFmpeg")
    def test_cli_with_real_pause_and_overshooting_tail(self):
        folder = temp_folder(self)
        audio = folder / "talk_pause_talk.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                        "aevalsrc=if(between(t\\,2\\,3.5)\\,0\\,0.2*sin(2*PI*330*t)):s=16000:d=5",
                        str(audio)], check=True)
        tail_end = 2.2                                   # 真實靜音 2.0 開始，Whisper 多算 0.2 秒
        data = {"words": [word("完", 0.0, 0.6), word("整", 0.6, 1.3), word("句。", 1.3, tail_end),
                          word("下", tail_end, 3.8), word("一", 3.8, 4.4), word("句", 4.4, 5.0)],
                "segments": [{"end": tail_end}, {"end": 5.0}]}
        (folder / "w.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        argv = ["resegment.py", str(folder / "w.json"), "--out", str(folder / "o.srt"), "--audio", str(audio)]
        with mock.patch.object(sys, "argv", argv):
            result, out, _ = run_quiet(resegment.main)
        self.assertEqual(result, 0)
        self.assertIn("1 段字幕改成等聲音回來才出現", out)
        second = (folder / "o.srt").read_text(encoding="utf-8").strip().split("\n\n")[1].splitlines()[1]
        self.assertTrue(second.startswith("00:00:03,4") or second.startswith("00:00:03,5"), second)


class SilenceGapsLeadingAndSegmentOnly(unittest.TestCase):
    """設計 a、b：片頭靜音、沒有逐字時間、semantic_subtitles 也做留白。"""

    def test_leading_silence_delays_the_first_cue(self):
        actual, shifted = resegment.adjust_entries_to_silence([(0.0, 2.0, "開頭")], [(0.0, 0.8)], [1.2])
        self.assertEqual((actual, shifted), ([(0.8, 2.0, "開頭")], 1))

    def test_segment_only_json_skips_silence_gaps(self):
        folder = temp_folder(self)
        data = {"segments": [{"start": 0.0, "end": 3.0, "text": "第一句"}, {"start": 3.0, "end": 6.0, "text": "第二句"}]}
        (folder / "s.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        (folder / "a.wav").write_bytes(b"placeholder")
        argv = ["resegment.py", str(folder / "s.json"), "--out", str(folder / "o.srt"), "--audio", str(folder / "a.wav")]
        with mock.patch.object(sys, "argv", argv), \
                mock.patch.object(resegment, "detect_silence", return_value=[(3.0, 4.0)]):
            result, out, _ = run_quiet(resegment.main)
        self.assertEqual(result, 0)
        self.assertIn("略過靜音留白", out)
        self.assertIn("00:00:03,000 --> 00:00:06,000", (folder / "o.srt").read_text(encoding="utf-8"))

    def test_semantic_subtitles_accepts_audio_and_leaves_the_gap(self):
        folder = temp_folder(self)
        words = [word("第一句。", 0.0, 2.0), word("第二", 2.0, 3.8), word("句。", 3.8, 4.5)]
        (folder / "w.json").write_text(json.dumps({"words": words}, ensure_ascii=False), encoding="utf-8")
        (folder / "parts.json").write_text(json.dumps(["第一句。", "第二句。"], ensure_ascii=False), encoding="utf-8")
        (folder / "a.wav").write_bytes(b"placeholder")
        argv = ["semantic", str(folder / "w.json"), "--segments", str(folder / "parts.json"),
                "--out", str(folder / "o.srt"), "--audio", str(folder / "a.wav"), "--no-extend"]
        with mock.patch.object(sys, "argv", argv), \
                mock.patch.object(resegment, "detect_silence", return_value=[(2.0, 3.0)]):
            result, out, _ = run_quiet(semantic_subtitles.main)
        self.assertEqual(result, 0, out)
        self.assertIn("00:00:03,000 --> 00:00:04,500", (folder / "o.srt").read_text(encoding="utf-8"))


class SilenceParsing(unittest.TestCase):
    """設計 e：負數起點照收；起點終點配不上就報錯，不默默錯配。"""

    def test_negative_start_and_open_end(self):
        log = "[Parsed_silencedetect_0 @ 0x1] silence_start: -0.0213\n[Parsed_silencedetect_0 @ 0x1] silence_end: 1.5 | silence_duration: 1.52\n[Parsed_silencedetect_0 @ 0x1] silence_start: 9.75\n"
        self.assertEqual(resegment.parse_silences(log), [(-0.0213, 1.5), (9.75, float("inf"))])

    def test_mismatched_events_raise(self):
        for log in ("[Parsed_silencedetect_0 @ 0x1] silence_end: 1.0\n", "[Parsed_silencedetect_0 @ 0x1] silence_start: 1.0\n[Parsed_silencedetect_0 @ 0x1] silence_start: 2.0\n[Parsed_silencedetect_0 @ 0x1] silence_end: 3.0\n",
                    "[Parsed_silencedetect_0 @ 0x1] silence_start: 3.0\n[Parsed_silencedetect_0 @ 0x1] silence_end: 2.0\n"):
            with self.subTest(log=log), self.assertRaises(RuntimeError):
                resegment.parse_silences(log)


class RepeatedLoopsAndSparseAfterAlignment(unittest.TestCase):
    """審查 2、5：A、B、A、B 交錯的重複；對齊後的稀疏段。"""

    def test_alternating_repeats_are_flagged(self):
        sentence_parts = ("今天我們來看看這個新功能，", "到底怎麼用比較好。")
        entries, start = [], 0.0
        for _ in range(3):
            for part in sentence_parts:
                entries.append((start, start + 2.0, part))
                start += 2.0
        rows = review_subtitle_terms.review_rows(srt_text(entries), [], auto=True)
        flagged = [number for number, _, _, matches in rows if any(m.startswith("重複:") for m in matches)]
        self.assertEqual(flagged, ["3", "4", "5", "6"])

    def test_short_far_repeats_are_not_flagged(self):
        entries = [(0, 1, "對啊"), (1, 2, "我覺得可以"), (2, 3, "對啊")]
        rows = review_subtitle_terms.review_rows(srt_text(entries), [], auto=True)
        self.assertFalse(any(m.startswith("重複:") for _, _, _, matches in rows for m in matches))

    def test_sparse_segment_survives_silence_alignment(self):
        entries = [(0.0, 4.0, "第一次看到我的頻道。"), (4.0, 12.5, "D"), (12.5, 13.0, "好")]
        aligned = resegment.adjust_entries_to_silence(entries, [(4.0, 12.0)], [0.4, 12.5, 13.0])[0]
        self.assertEqual(aligned[1][0], 12.0)
        rows = review_subtitle_terms.review_rows(srt_text(aligned), [], auto=True)
        flagged = {number: matches for number, _, _, matches in rows}
        self.assertTrue(any(m.startswith("稀疏:8.5 秒只有 1 字") for m in flagged["2"]))
        self.assertFalse(any(m.startswith("稀疏:") for m in flagged.get("3", [])))


class VocabularyNoticeIsPerSegmentAndCountsDigits(unittest.TestCase):
    """審查 6：GPT4o 也算更長的字；段尾 Cloud＋段首 Code 不算黏在一起。"""

    def run_vocab(self, rules, *bodies):
        folder = temp_folder(self)
        source = folder / "in.srt"
        source.write_text(srt_text([(index, index + 0.9, body) for index, body in enumerate(bodies)]), encoding="utf-8")
        (folder / "v.md").write_text(rules, encoding="utf-8")
        _, out, _ = run_quiet(apply_vocab.process_srt, source, folder / "out.srt", folder / "v.md")
        return out

    def test_digits_make_a_longer_word(self):
        out = self.run_vocab("GPT=>GPT-5\n", "價格是 GPT4o 的一半")
        self.assertIn("「GPT4o」被規則 GPT=>GPT-5 改到", out)

    def test_segment_boundary_does_not_join_words(self):
        out = self.run_vocab("Cloud=>Claude\n", "今天介紹 Cloud", "Code 的用法")
        self.assertNotIn("改到了更長的英文字", out)


class GroqKeyNeverLeaks(unittest.TestCase):
    """審查 3：整段 .env、export、空白、引號、BOM；送出前後的錯誤訊息都要遮掉 key。"""

    FAKE = "gsk_TESTONLYabcdefghijklmnop0123456789"

    def test_env_file_variants_give_one_key(self):
        extract = transcribe_groq.extract_key
        for raw in (f"{self.FAKE}\n", f"﻿{self.FAKE}", f"GROQ_API_KEY={self.FAKE}",
                    f"export GROQ_API_KEY = \"{self.FAKE}\"\n", f"# comment\nOTHER=1\nGROQ_API_KEY='{self.FAKE}'\nX=2\n",
                    f"GROQ_API_KEY={self.FAKE}  # 我的 key\n"):
            with self.subTest(raw=raw[:20]):
                self.assertEqual(extract(raw), self.FAKE)

    def test_unusable_values_stop_without_the_key_in_the_message(self):
        for raw in ("", "GROQ_API_KEY=", f"OTHER=1\n{self.FAKE}\n", f"{self.FAKE[:10]} {self.FAKE[10:]}",
                    f"GROQ_API_KEY={self.FAKE}\nGROQ_API_KEY=gsk_another",
                    f"{self.FAKE[:10]}\N{IDEOGRAPHIC SPACE}{self.FAKE[10:]}", f"{self.FAKE[:10]}\x07{self.FAKE[10:]}"):
            with self.subTest(raw=repr(raw[:16])):
                with self.assertRaises(transcribe_groq.KeyFormatError) as caught:
                    transcribe_groq.extract_key(raw)
                self.assertNotIn(self.FAKE, str(caught.exception))

    def test_mask_keeps_only_four_characters(self):
        masked = transcribe_groq.mask_key(f"Invalid header value b'Bearer {self.FAKE}\\nX'", self.FAKE)
        self.assertNotIn(self.FAKE[4:12], masked)
        self.assertIn("gsk_…", masked)

    def run_main(self, key_text: str, error: Exception | None = None, argv_tail=()):
        home = temp_folder(self)
        secrets = home / ".codex" / "secrets"
        secrets.mkdir(parents=True)
        (secrets / "groq_api_key").write_text(key_text, encoding="utf-8")
        audio = home / "a.wav"
        audio.write_bytes(b"RIFF0000WAVE")
        argv = ["transcribe_groq", *(argv_tail or [str(audio), "--out", str(home / "o.json")])]
        env = {k: v for k, v in os.environ.items() if k != "GROQ_API_KEY"}
        urlopen = mock.Mock(side_effect=error or AssertionError("不該送出"))
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(sys, "argv", argv), \
                mock.patch.object(transcribe_groq.Path, "home", return_value=home), \
                mock.patch.object(transcribe_groq.urllib.request, "urlopen", urlopen):
            try:
                result, out, err = run_quiet(transcribe_groq.main)
            except SystemExit as stop:
                result, out, err = stop.code, "", ""
        return result, out + err, urlopen.called

    def test_multiline_key_file_never_reaches_the_header_or_the_log(self):
        # 整段 .env、沒有 GROQ_API_KEY 那行：送出前就停（修正前是把兩行一起塞進標頭，例外訊息印出 key）
        result, log, sent = self.run_main(f"{self.FAKE}\nANOTHER_LINE\n")
        self.assertEqual(result, transcribe_groq.EXIT_NO_KEY)
        self.assertFalse(sent)
        self.assertNotIn(self.FAKE, log)

    def test_unexpected_exception_message_is_masked(self):
        boom = ValueError(f"Invalid header value b'Bearer {self.FAKE}'")
        result, log, sent = self.run_main(self.FAKE, error=boom)
        self.assertTrue(sent)
        self.assertEqual(result, 1)
        self.assertNotIn(self.FAKE, log)
        self.assertIn("gsk_…", log)

    def test_check_key_reports_ok_or_stops_on_empty(self):
        result, log, sent = self.run_main(self.FAKE, argv_tail=["--check-key"])
        self.assertEqual((result, sent), (0, False))
        self.assertIn("Groq key: ok", log)
        self.assertNotIn(self.FAKE, log)
        result, _, _ = self.run_main('GROQ_API_KEY=""\n', argv_tail=["--check-key"])
        self.assertEqual(result, transcribe_groq.EXIT_NO_KEY)


class RouterDropsStaleWordsJson(unittest.TestCase):
    """審查 4：本機聽寫成功、後段失敗、改走 MacWhisper 時，不能留下失敗那一輪的 words JSON。"""

    def test_macwhisper_fallback_leaves_no_words_json(self):
        folder = temp_folder(self)
        (folder / "in.wav").touch()

        def fake(command, dry_run):
            script = Path(command[1]).name
            if script == "transcribe_local.py":
                Path(command[command.index("--raw-json") + 1]).write_text('{"words":[{"word":"本機","start":0,"end":1}]}')
                return 0
            if script == "convert_json_traditional.py":
                return 1
            if script == "transcribe_macwhisper.py":
                Path(command[command.index("--out") + 1]).write_text("1\n00:00:00,000 --> 00:00:01,000\nmac\n")
            return 0

        argv = ["tp", str(folder / "in.wav"), "--out", str(folder / "fw.srt"),
                "--raw-json", str(folder / "fw.words.json"), "--traditional"]
        with mock.patch.object(sys, "argv", argv), mock.patch.object(transcribe_preferred, "run_command", side_effect=fake), \
                mock.patch.object(transcribe_preferred, "cloud_is_approved", return_value=False):
            result, out, err = run_quiet(transcribe_preferred.main)
        self.assertEqual(result, 0)
        self.assertIn("engine_used=macwhisper", out)
        self.assertFalse((folder / "fw.words.json").exists())

    def test_bad_request_reason_names_more_than_model_and_language(self):
        reason = transcribe_preferred.groq_failure_reason(9, {})
        self.assertIn("prompt", reason)
        self.assertIn("audio", reason)


class InstallScriptChecksEveryArgument(unittest.TestCase):
    """審查 7：空字串、兩個參數都要以 2 停下；--check 的項目和安裝本體一致。"""

    SCRIPT = SCRIPT_DIR / "install_optional_video_tools.sh"

    def run_script(self, *args):
        folder = temp_folder(self)
        log = folder / "calls.log"
        fake_bin = folder / "bin"
        fake_bin.mkdir()
        for name in ("brew", "curl"):
            fake = fake_bin / name
            fake.write_text(f"#!/bin/sh\necho \"{name} $*\" >> '{log}'\nexit 0\n", encoding="utf-8")
            fake.chmod(0o755)
        env = {"PATH": f"{fake_bin}:/usr/bin:/bin", "HOME": str(folder), "CODEX_HOME": str(folder / ".codex")}
        result = subprocess.run(["bash", str(self.SCRIPT), *args], capture_output=True, text=True, env=env,
                                timeout=60, stdin=subprocess.DEVNULL)
        return result, (log.read_text(encoding="utf-8") if log.exists() else "")

    def test_empty_string_and_extra_arguments_stop(self):
        for args in (("",), ("--check", "--force"), ("--help", "--check")):
            with self.subTest(args=args):
                result, calls = self.run_script(*args)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(calls, "")

    @unittest.skipUnless(platform.system() == "Darwin", "安裝本體的 Homebrew 分支只在 macOS 跑")
    def test_install_step_provides_what_check_looks_for(self):
        _, calls = self.run_script()
        brew_install = [line for line in calls.splitlines() if line.startswith("brew install ")]
        self.assertTrue(brew_install, calls)
        self.assertIn("whisper-cpp", brew_install[0])
        check_text = self.SCRIPT.read_text(encoding="utf-8")
        self.assertIn('report "whisper.cpp (whisper-cli)"', check_text)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_REVIEW_FIXES_PY_10724A35D6

# video-processing-automation/tests/test_review_page_browser.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_review_page_browser.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_review_page_browser.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_REVIEW_PAGE_BROWSER_PY_A1C17B8420'
"""回饋頁在真瀏覽器裡的行為：勾選、超長警告、匯出的回饋檔內容，以及整條「清單 → 頁面 → 回饋 → 剪片」。

同一組測試在 Chromium、WebKit、Firefox 各跑一次。需要 Playwright（Python 套件與瀏覽器）；
沒有套件或某個瀏覽器起不來時，那一組標成 skipped，不算通過也不算失敗。
執行：python-tools-python -m unittest discover -s tests -p 'test_review_page_browser.py' -v
"""

import contextlib
import io
import json
import os
from pathlib import Path
from shutil import which
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import clip_cut
import edit_plan
import plan_review

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # 看這台機器有沒有裝
    sync_playwright = None

HAS_FFMPEG = bool(which("ffmpeg") and which("ffprobe"))
# 1x1 的 GIF：用來確認頁面的內容安全政策放行 data: 圖片。
PIXEL = "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"


def sample_plan():
    """留 5 段共 22 秒，目標 12、上限 30；備用片段 extra 是 9 秒，放回去就 31 秒、超過上限。"""
    return {
        "format": "edit-plan/1",
        "title": "範例 <b>標題</b>",
        "video_seconds": 60,
        "target_seconds": 12,
        "limit_seconds": 30,
        "play_order": "timeline",
        "clips": [
            {"key": "open", "start": "00:00:02.000", "end": "00:00:05.000", "weight": 5, "locked": True,
             "text": "開場 <img src=x onerror=\"document.title='hacked'\">"},
            {"key": "mid-a", "start": 8, "end": 13, "weight": 3, "text": "第一段"},
            {"key": "mid-b", "start": 15, "end": 21, "weight": 2, "text": "第二段"},
            {"key": "mid-c", "start": "22", "end": "0:26", "weight": 4, "text": "第三段"},
            {"key": "end", "start": 30, "end": 34, "weight": 5, "text": "收尾"},
            {"key": "extra", "start": 40, "end": 49, "weight": 1, "keep": False, "text": "備用",
             "remark": "主體太短時補這段"},
        ],
    }


def run_cli(module, argv):
    out, err = io.StringIO(), io.StringIO()
    with mock.patch.object(sys, "argv", [module.__name__, *map(str, argv)]), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = module.main()
        except SystemExit as stop:
            code = stop.code
    return code, out.getvalue(), err.getvalue()


class ReviewPageMixin:
    engine = ""

    @classmethod
    def setUpClass(cls):
        if sync_playwright is None:
            raise unittest.SkipTest("這個 Python 沒有裝 playwright")
        cls.driver = sync_playwright().start()
        # macOS 會保護家目錄裡的「下載」資料夾，暫存家目錄清不乾淨時不當成錯誤
        cls.home = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        how = {}
        if cls.engine == "firefox":
            # 測試版 Firefox 不能在真正的家目錄建設定檔時會起不來，給它一個用完就丟的家目錄
            how["env"] = {**os.environ, "HOME": cls.home.name, "CFFIXED_USER_HOME": cls.home.name}
        try:
            cls.browser = getattr(cls.driver, cls.engine).launch(**how)
        except Exception as err:  # 沒有裝這個瀏覽器
            cls.driver.stop()
            cls.home.cleanup()
            raise unittest.SkipTest(f"{cls.engine} 起不來：{str(err).splitlines()[0]}")

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.driver.stop()
        cls.home.cleanup()

    def setUp(self):
        self.folder_handle = tempfile.TemporaryDirectory()
        self.folder = Path(self.folder_handle.name).resolve()
        self.context = self.browser.new_context(accept_downloads=True)
        self.page = self.context.new_page()
        self.errors, self.requests = [], []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.on("request", lambda request: self.requests.append(request.url))

    def tearDown(self):
        self.context.close()
        self.folder_handle.cleanup()
        self.assertEqual(self.errors, [], "頁面上的程式不該丟出錯誤")

    # ---- 共用動作 ----
    def open_page(self, plan=None, thumbnails=None):
        self.plan = plan or sample_plan()
        self.html = self.folder / "edit-review.html"
        self.html.write_text(plan_review.render_page(self.plan, thumbnails), encoding="utf-8")
        self.page.goto(self.html.as_uri())
        self.page.wait_for_selector("section.clip")

    def choose(self, key, verdict):
        self.page.check(f'section.clip[data-key="{key}"] input[value="{verdict}"]')

    def tally(self):
        return self.page.inner_text("#tally"), "over" in (self.page.get_attribute("#tally", "class") or "")

    def export(self):
        """按匯出，回傳瀏覽器真的下載到的檔案內容（已解析）。"""
        with self.page.expect_download() as waiting:
            self.page.click("#export")
        download = waiting.value
        self.assertEqual(download.suggested_filename, "edit-feedback.json")
        target = self.folder / "edit-feedback.json"
        download.save_as(target)
        return json.loads(target.read_text(encoding="utf-8"))

    # ---- 測試 ----
    def test_page_lists_every_clip_with_its_default_choice(self):
        self.open_page()
        self.assertEqual(self.page.locator("section.clip").count(), 6)
        self.assertEqual(self.page.locator("input[type=radio]:checked").evaluate_all(
            "nodes => nodes.map(node => node.value)"), ["keep"] * 5 + ["leave"])
        text, over = self.tally()
        self.assertIn("目前選了 5 段，約 22.0 秒", text)
        self.assertIn("目標 12 秒", text)
        self.assertFalse(over, "22 秒沒超過上限 30 秒，不該警告")
        self.assertIn("out", self.page.get_attribute('section.clip[data-key="extra"]', "class"))
        self.assertIn("主體太短時補這段", self.page.inner_text('section.clip[data-key="extra"]'))

    def test_warning_appears_past_the_limit_and_clears_again(self):
        self.open_page()
        self.choose("extra", "restore")                      # 22 + 9 = 31 秒，超過上限 30
        text, over = self.tally()
        self.assertIn("目前選了 6 段，約 31.0 秒", text)
        self.assertIn("超過 30 秒", text)
        self.assertTrue(over)
        self.assertNotIn("out", self.page.get_attribute('section.clip[data-key="extra"]', "class"))
        self.choose("mid-b", "drop")                         # 31 - 6 = 25 秒，回到上限內
        text, over = self.tally()
        self.assertIn("目前選了 5 段，約 25.0 秒", text)
        self.assertNotIn("超過", text)
        self.assertFalse(over)
        self.assertIn("out", self.page.get_attribute('section.clip[data-key="mid-b"]', "class"))

    def test_without_a_limit_the_target_is_the_warning_line(self):
        plan = sample_plan()
        del plan["limit_seconds"]
        plan["target_seconds"] = "00:20"                     # 清單可以把秒數寫成時間字串
        self.open_page(plan)
        text, over = self.tally()
        self.assertIn("超過 20 秒", text)
        self.assertTrue(over)
        self.choose("mid-b", "drop")                         # 22 - 6 = 16 秒
        self.assertEqual(self.tally()[1], False)

    def test_no_target_and_no_limit_never_warns(self):
        plan = sample_plan()
        del plan["limit_seconds"], plan["target_seconds"]
        self.open_page(plan)
        self.choose("extra", "restore")
        text, over = self.tally()
        self.assertIn("目前選了 6 段，約 31.0 秒", text)
        self.assertFalse(over)
        self.assertNotIn("目標", text)

    def test_exported_file_carries_the_choices_and_applies_cleanly(self):
        self.open_page()
        self.choose("mid-b", "drop")
        self.choose("extra", "restore")
        self.page.fill('section.clip[data-key="mid-a"] textarea', "  開頭多留半秒\n第二行  ")
        self.page.fill("#general", "  整體再短一點  ")
        feedback = self.export()
        self.assertEqual(feedback["format"], plan_review.FEEDBACK_FORMAT)
        self.assertEqual(feedback["plan_digest"], edit_plan.digest(self.plan))
        self.assertEqual([(item["key"], item["verdict"]) for item in feedback["decisions"]],
                         [("open", "keep"), ("mid-a", "keep"), ("mid-b", "drop"), ("mid-c", "keep"),
                          ("end", "keep"), ("extra", "restore")])
        comments = {item["key"]: item["comment"] for item in feedback["decisions"]}
        self.assertEqual(comments["mid-a"], "開頭多留半秒\n第二行", "留言頭尾空白要去掉、中間換行要留")
        self.assertEqual(comments["open"], "")
        self.assertEqual(feedback["general_comment"], "整體再短一點")
        self.assertRegex(feedback["exported_at"], r"^\d{4}-\d{2}-\d{2}T")
        # 下載的檔案和頁面最下面那格的內容要一模一樣（沒跳出下載時使用者會複製那一格）
        self.assertEqual(json.loads(self.page.input_value("#result")), feedback)
        self.assertIn("已下載 edit-feedback.json", self.page.inner_text("#done"))
        # 匯出的檔案要能原樣套回清單
        self.assertEqual(plan_review.check_feedback(self.plan, feedback), [])
        result, summary = plan_review.apply_feedback(self.plan, feedback)
        self.assertEqual(summary["dropped"], ["mid-b"])
        self.assertEqual(summary["restored"], ["extra"])
        self.assertEqual([clip["key"] for clip in edit_plan.kept_clips(result)],
                         ["open", "mid-a", "mid-c", "end", "extra"])
        self.assertAlmostEqual(edit_plan.kept_seconds(result), 25.0)

    def test_nothing_selected_does_not_export(self):
        self.open_page()
        for key in ("open", "mid-a", "mid-b", "mid-c", "end"):
            self.choose(key, "drop")
        self.assertIn("目前選了 0 段", self.tally()[0])
        downloads = []
        self.page.on("download", lambda item: downloads.append(item))
        self.page.click("#export")
        self.page.wait_for_function("document.getElementById('done').textContent.length > 0")
        self.assertIn("一段都沒選", self.page.inner_text("#done"))
        self.assertEqual(self.page.input_value("#result"), "")
        self.page.wait_for_timeout(300)
        self.assertEqual(downloads, [], "一段都沒選時不可以下載回饋檔")
        self.choose("end", "keep")                           # 補回一段就能匯出
        self.assertEqual(len(self.export()["decisions"]), 6)

    def test_text_from_the_plan_is_shown_as_text_and_nothing_is_fetched(self):
        self.open_page(thumbnails={"open": PIXEL})
        self.assertEqual(self.page.title(), "範例 <b>標題</b>")
        self.assertIn("<img src=x onerror=", self.page.inner_text('section.clip[data-key="open"] .said'))
        self.assertEqual(self.page.locator(".said img, h1 b").count(), 0, "清單裡的標籤不可變成真的元素")
        picture = self.page.locator('section.clip[data-key="open"] img')
        self.assertEqual(picture.count(), 1)
        self.page.wait_for_function(
            "document.querySelector('section.clip[data-key=\"open\"] img').complete")
        self.assertEqual(picture.evaluate("node => node.naturalWidth"), 1, "data: 圖片要顯示得出來")
        self.assertEqual(self.page.locator("section.clip img").count(), 1, "沒有畫面的片段顯示序號")
        outside = [url for url in self.requests if not url.startswith(("file:", "data:", "blob:"))]
        self.assertEqual(outside, [], "離線頁不可以連到任何網址")

    def test_overall_advice_is_the_first_thing_under_the_title(self):
        self.open_page()
        self.assertEqual(self.page.locator(".advice").count(), 0, "沒寫整體建議時頁面上沒有這一塊")
        advice = "先講結論再示範。\n中段 <img src=x onerror=\"document.title='hacked'\"> 可以拿掉。"
        self.open_page({**sample_plan(), "overall_advice": advice})
        self.assertEqual(self.page.inner_text(".advice p"), advice)
        self.assertEqual(self.page.locator(".advice img").count(), 0)
        self.assertEqual(self.page.evaluate("document.querySelector('h1').nextElementSibling.className"), "advice")
        self.assertEqual(self.page.title(), "範例 <b>標題</b>")

    def test_comment_box_stops_at_the_length_limit(self):
        self.open_page()
        box = 'section.clip[data-key="end"] textarea'
        self.assertEqual(self.page.get_attribute(box, "maxlength"), str(plan_review.COMMENT_LIMIT))
        self.assertEqual(self.page.get_attribute("#general", "maxlength"), str(plan_review.COMMENT_LIMIT))

    @unittest.skipUnless(HAS_FFMPEG, "需要 ffmpeg 與 ffprobe")
    def test_whole_flow_from_plan_to_cut_video(self):
        # check → page --video → 在頁面上勾選匯出 → apply → clip_cut --plan，成片長度要等於清單
        video, srt = self.folder / "source.mp4", self.folder / "source.srt"
        subprocess.run(
            ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
             "-f", "lavfi", "-i", "testsrc=size=160x90:rate=25:duration=20",
             "-f", "lavfi", "-i", "sine=frequency=440:duration=20",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(video)], check=True)
        srt.write_text("1\n00:00:01,000 --> 00:00:03,000\n第一句\n\n2\n00:00:12,000 --> 00:00:14,000\n第二句\n",
                       encoding="utf-8")
        plan = {"format": "edit-plan/1", "title": "流程", "target_seconds": 8, "limit_seconds": 10,
                "clips": [{"key": "a", "start": 1, "end": 4, "text": "甲"},
                          {"key": "b", "start": 6, "end": 9, "text": "乙"},
                          {"key": "c", "start": 11, "end": 15, "text": "丙"},
                          {"key": "d", "start": 16, "end": 18.5, "keep": False, "text": "丁"}]}
        source, page_file = self.folder / "edit-plan.json", self.folder / "edit-review.html"
        reviewed, out_dir = self.folder / "edit-plan.reviewed.json", self.folder / "short-tmp"
        edit_plan.save(plan, source)
        self.assertEqual(run_cli(edit_plan, ["check", source, "--video", video])[0], 0)
        code, out, _ = run_cli(plan_review, ["page", source, "--video", video, "--out", page_file])
        self.assertEqual(code, 0)
        self.assertIn("4 張畫面", out)

        self.page.goto(page_file.as_uri())
        self.page.wait_for_selector("section.clip")
        self.assertEqual(self.page.locator("section.clip img").count(), 4)
        self.choose("b", "drop")
        self.choose("d", "restore")                          # 3 + 4 + 2.5 = 9.5 秒
        self.assertIn("目前選了 3 段，約 9.5 秒", self.tally()[0])
        with self.page.expect_download() as waiting:
            self.page.click("#export")
        feedback_file = self.folder / "edit-feedback.json"
        waiting.value.save_as(feedback_file)

        code, out, _ = run_cli(plan_review, ["apply", source, feedback_file, "--out", reviewed])
        self.assertEqual(code, 0)
        self.assertIn("留 3 段，共 9.5 秒", out)
        real_call = subprocess.call                          # ffmpeg 的進度訊息不印到測試輸出
        with mock.patch.object(clip_cut.subprocess, "call",
                               side_effect=lambda cmd: real_call(cmd, stderr=subprocess.DEVNULL)):
            code, _, err = run_cli(clip_cut, ["--input-mp4", video, "--input-srt", srt,
                                             "--plan", reviewed, "--out-dir", out_dir])
        self.assertEqual(code, None, err)
        self.assertAlmostEqual(clip_cut.get_duration(out_dir / "short.mp4"), 9.5, delta=0.15)
        self.assertIn("第一句", (out_dir / "short.srt").read_text(encoding="utf-8"))


class ReviewPageInChromium(ReviewPageMixin, unittest.TestCase):
    engine = "chromium"


class ReviewPageInWebKit(ReviewPageMixin, unittest.TestCase):
    engine = "webkit"


class ReviewPageInFirefox(ReviewPageMixin, unittest.TestCase):
    engine = "firefox"


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_REVIEW_PAGE_BROWSER_PY_A1C17B8420

# video-processing-automation/tests/test_review_round3.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_review_round3.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_review_round3.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_REVIEW_ROUND3_PY_FE3E7B2ECB'
"""2026-12-14 第二次獨立審查找到的問題：每一條在 1.1.1 的程式都會失敗。"""

import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from unittest import mock
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import apply_vocab
import resegment
import review_subtitle_terms
import semantic_subtitles
import transcribe_groq
import transcribe_preferred


def word(text, start, end):
    return {"word": text, "start": start, "end": end}


def run_quiet(function, *args):
    with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
        result = function(*args)
    return result, out.getvalue(), err.getvalue()


def temp_folder(test: unittest.TestCase) -> Path:
    folder = Path(tempfile.mkdtemp())
    test.addCleanup(shutil.rmtree, folder)
    return folder


class EndExtensionIsCapped(unittest.TestCase):
    """審查 1（退步）：背景音樂 2–9 秒、9–10 秒才靜音時，上一段不能掛到 9 秒。"""

    def test_far_silence_does_not_stretch_the_previous_cue(self):
        entries = [(0.0, 2.0, "大家好。"), (9.3, 12.0, "今天開始。")]
        actual, shifted = resegment.adjust_entries_to_silence(entries, [(9.0, 10.0)], [0.6, 10.4])
        self.assertEqual(actual[0], (0.0, 2.0, "大家好。"))
        self.assertEqual(actual[1][0], 10.0)                  # 下一段仍等聲音回來
        self.assertEqual(shifted, 1)

    def test_near_silence_still_extends_a_little(self):
        entries = [(0.0, 2.0, "大家好。"), (3.0, 5.0, "下一句。")]
        actual, _ = resegment.adjust_entries_to_silence(entries, [(2.3, 2.9)], [0.6, 3.6])
        self.assertEqual(actual[0][1], 2.3)

    @unittest.skipUnless(shutil.which("ffmpeg"), "需要本機 FFmpeg")
    def test_cli_with_background_music_between_sentences(self):
        folder = temp_folder(self)
        audio = folder / "music.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                        "aevalsrc=if(between(t\\,9\\,10)\\,0\\,0.2*sin(2*PI*220*t)):s=16000:d=12", str(audio)],
                       check=True)
        data = {"words": [word("大", 0.0, 0.6), word("家", 0.6, 1.2), word("好。", 1.2, 2.0),
                          word("今", 9.3, 10.4), word("天", 10.4, 11.0), word("開始。", 11.0, 12.0)],
                "segments": [{"end": 2.0}, {"end": 12.0}]}
        (folder / "w.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        for tool, extra in ((resegment, []), (semantic_subtitles, ["--segments", str(folder / "p.json"), "--no-extend"])):
            with self.subTest(tool=tool.__name__):
                (folder / "p.json").write_text(json.dumps(["大家好。", "今天開始。"], ensure_ascii=False), encoding="utf-8")
                out_srt = folder / f"{tool.__name__}.srt"
                argv = [tool.__name__, str(folder / "w.json"), "--out", str(out_srt), "--audio", str(audio), *extra]
                with mock.patch.object(sys, "argv", argv):
                    result, _, _ = run_quiet(tool.main)
                self.assertEqual(result, 0)
                text = out_srt.read_text(encoding="utf-8")
                self.assertIn("00:00:00,000 --> 00:00:02,000", text)


class EverySilenceAtTheBoundaryIsConsidered(unittest.TestCase):
    """審查 3：交界有兩段靜音時，第一段沒動作不能擋住第二段。"""

    def test_second_silence_moves_the_next_cue(self):
        entries = [(0.0, 2.0, "第一句。"), (2.75, 6.0, "下一句話。")]
        actual, shifted = resegment.adjust_entries_to_silence(entries, [(2.0, 2.4), (2.7, 3.5)], [0.6, 3.9])
        self.assertEqual((actual[1][0], shifted), (3.5, 1))
        self.assertEqual(actual[0][1], 2.0)

    def test_scientific_notation_is_parsed(self):
        log = "[Parsed_silencedetect_0 @ 0x1] silence_start: 6.25e-05\n[Parsed_silencedetect_0 @ 0x1] silence_end: 0.8 | silence_duration: 0.8\n"
        self.assertEqual(resegment.parse_silences(log), [(6.25e-05, 0.8)])


class GroqKeyCommentsQuotesAndColons(unittest.TestCase):
    """審查 2：行尾註解要先去掉再去引號；冒號寫法與殘留引號不能當成 key。"""

    FAKE = "gsk_TESTONLYabcdefghijklmnop0123456789"

    def test_quoted_value_with_trailing_comment(self):
        for raw in (f'GROQ_API_KEY="{self.FAKE}"  # groq\n', f"GROQ_API_KEY='{self.FAKE}' # x", f"{self.FAKE} # note"):
            with self.subTest(raw=raw[:16]):
                self.assertEqual(transcribe_groq.extract_key(raw), self.FAKE)

    def test_colon_form_and_leftover_quotes_are_rejected(self):
        for raw in (f"GROQ_API_KEY:{self.FAKE}\n", f'"{self.FAKE}', f'GROQ_API_KEY="{self.FAKE}" extra',
                    f"{self.FAKE}'"):
            with self.subTest(raw=raw[:16]):
                with self.assertRaises(transcribe_groq.KeyFormatError) as caught:
                    transcribe_groq.extract_key(raw)
                self.assertNotIn(self.FAKE, str(caught.exception))

    def test_check_key_rejects_colon_form(self):
        home = temp_folder(self)
        (home / ".codex" / "secrets").mkdir(parents=True)
        (home / ".codex" / "secrets" / "groq_api_key").write_text(f"GROQ_API_KEY:{self.FAKE}\n", encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if k != "GROQ_API_KEY"}
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(sys, "argv", ["g", "--check-key"]), \
                mock.patch.object(transcribe_groq.Path, "home", return_value=home):
            with self.assertRaises(SystemExit) as stop:
                run_quiet(transcribe_groq.main)
        self.assertEqual(stop.exception.code, transcribe_groq.EXIT_NO_KEY)


class HttpErrorBodyReadFailure(unittest.TestCase):
    """審查 4：讀 HTTP 錯誤內容時斷線，仍照狀態碼判斷（429 是額度問題）。"""

    def test_reset_while_reading_error_body(self):
        class BrokenBody(io.BytesIO):
            def read(self, *args):
                raise ConnectionResetError("reset while reading error body")

        folder = temp_folder(self)
        audio = folder / "a.wav"
        audio.write_bytes(b"RIFF0000WAVE")
        error = urllib.error.HTTPError(transcribe_groq.GROQ_URL, 429, "Too Many Requests", {}, BrokenBody())
        argv = ["g", str(audio), "--out", str(folder / "o.json")]
        fake_key = "gsk_TESTONLYfakeKey000000"  # fake test key, secret-scan: allow
        with mock.patch.dict(os.environ, {"GROQ_API_KEY": fake_key}), mock.patch.object(sys, "argv", argv), \
                mock.patch.object(transcribe_groq.urllib.request, "urlopen", side_effect=error):
            result, _, _ = run_quiet(transcribe_groq.main)
        self.assertEqual(result, transcribe_groq.EXIT_RATE_LIMIT)


class HyphenAndDotJoinedNames(unittest.TestCase):
    """審查 5：GPT-4o、Node.js 這種名稱被規則改到也要提示；句尾的點不算。"""

    def run_vocab(self, rules, body):
        folder = temp_folder(self)
        (folder / "in.srt").write_text(f"1\n00:00:00,000 --> 00:00:01,000\n{body}\n", encoding="utf-8")
        (folder / "v.md").write_text(rules, encoding="utf-8")
        _, out, _ = run_quiet(apply_vocab.process_srt, folder / "in.srt", folder / "out.srt", folder / "v.md")
        return out

    def test_joined_names_are_reported(self):
        out = self.run_vocab("GPT=>GPT-5\nNode=>Nod\n", "新的 GPT-4o 和 Node.js")
        self.assertIn("「GPT-4o」被規則 GPT=>GPT-5 改到", out)
        self.assertIn("「Node.js」被規則 Node=>Nod 改到", out)

    def test_sentence_period_is_not_a_joiner(self):
        out = self.run_vocab("Node=>Nod\n", "我們用 Node. 接著")
        self.assertNotIn("改到了更長的英文字", out)


class InstallCheckIgnoresOwnWrapper(unittest.TestCase):
    """審查 6：--check 不能把安裝腳本自己寫的 whisper-cli 轉接當成已安裝。"""

    def test_wrapper_alone_counts_as_missing(self):
        folder = temp_folder(self)
        tools_bin = folder / "python-tools" / "bin"
        tools_bin.mkdir(parents=True)
        wrapper = tools_bin / "whisper-cli"
        wrapper.write_text("#!/bin/sh\nexec /nonexistent/whisper-cli \"$@\"\n", encoding="utf-8")
        wrapper.chmod(0o755)
        env = {"PATH": f"{tools_bin}:/usr/bin:/bin", "HOME": str(folder), "CODEX_HOME": str(folder / ".codex"),
               "PYTHON_TOOLS_HOME": str(folder / "python-tools"), "WHISPER_CLI_BREW": str(folder / "no-brew-whisper")}
        result = subprocess.run(["bash", str(SCRIPT_DIR / "install_optional_video_tools.sh"), "--check"],
                                capture_output=True, text=True, env=env, timeout=60, stdin=subprocess.DEVNULL)
        self.assertIn("missing  whisper.cpp (whisper-cli)", result.stdout)


class MessagesMatchWhatHappened(unittest.TestCase):
    """審查 7：說明與原因字串要和實際情況一致。"""

    def test_semantic_subtitles_suggests_rerunning_itself(self):
        folder = temp_folder(self)
        words = [word(f"第{index}句。", index * 1.0, index * 1.0 + 0.9) for index in range(12)]
        (folder / "w.json").write_text(json.dumps({"words": words}, ensure_ascii=False), encoding="utf-8")
        (folder / "p.json").write_text(json.dumps([w["word"] for w in words], ensure_ascii=False), encoding="utf-8")
        (folder / "a.wav").write_bytes(b"placeholder")
        argv = ["semantic", str(folder / "w.json"), "--segments", str(folder / "p.json"), "--out", str(folder / "o.srt"),
                "--audio", str(folder / "a.wav")]
        with mock.patch.object(sys, "argv", argv), mock.patch.object(resegment, "detect_silence", return_value=[]):
            result, out, _ = run_quiet(semantic_subtitles.main)
        self.assertEqual(result, 0)
        self.assertIn("semantic_subtitles.py 加 --silence-db -30", out)
        self.assertNotIn("resegment.py", out)

    def test_auto_help_mentions_repeat_and_sparse(self):
        with mock.patch.object(sys, "argv", ["review", "--help"]), \
                contextlib.redirect_stdout(io.StringIO()) as out, self.assertRaises(SystemExit):
            review_subtitle_terms.main()
        help_text = out.getvalue().replace("\n", "").replace(" ", "")
        auto_help = help_text.rsplit("--auto", 1)[1].split("--check", 1)[0]   # 只看 --auto 這個選項自己的說明
        self.assertIn("重複段", auto_help)
        self.assertIn("稀疏段", auto_help)

    def test_local_post_step_failure_is_not_called_a_transcription_failure(self):
        folder = temp_folder(self)
        (folder / "in.wav").touch()

        def fake(command, dry_run):
            script = Path(command[1]).name
            if script == "transcribe_local.py":
                Path(command[command.index("--raw-json") + 1]).write_text('{"words":[{"word":"本機","start":0,"end":1}]}')
                return 0
            if script == "convert_json_traditional.py":
                return 1
            if script == "transcribe_macwhisper.py":
                Path(command[command.index("--out") + 1]).write_text("1\n00:00:00,000 --> 00:00:01,000\nmac\n")
            return 0

        argv = ["tp", str(folder / "in.wav"), "--out", str(folder / "fw.srt"),
                "--raw-json", str(folder / "fw.words.json"), "--traditional"]
        # 沒有 WhisperX runtime：auto 路線跳過它、直接到 faster-whisper（這個測試看的是 faster-whisper 的後段失敗）
        with mock.patch.object(sys, "argv", argv), mock.patch.object(transcribe_preferred, "run_command", side_effect=fake), \
                mock.patch.object(transcribe_preferred, "cloud_is_approved", return_value=False), \
                mock.patch.object(transcribe_preferred, "find_whisperx_python", return_value=None):
            result, out, err = run_quiet(transcribe_preferred.main)
        self.assertEqual(result, 0)
        self.assertIn("fallback=faster-whisper reason=whisperx-runtime-missing", out)
        self.assertIn("fallback=macwhisper reason=faster-whisper-ok-post-step-failed-exit-1", out)
        self.assertIn("本機聽寫成功", err)
        self.assertFalse((folder / "fw.words.json").exists())

    def test_explicit_local_engine_reports_post_step_failure(self):
        folder = temp_folder(self)
        (folder / "in.wav").touch()

        def fake(command, dry_run):
            if Path(command[1]).name == "transcribe_local.py":
                Path(command[command.index("--raw-json") + 1]).write_text('{"words":[]}')
                return 0
            return 4 if Path(command[1]).name == "resegment.py" else 0

        argv = ["tp", str(folder / "in.wav"), "--out", str(folder / "o.srt"), "--raw-json", str(folder / "w.json"),
                "--engine", "faster-whisper"]
        with mock.patch.object(sys, "argv", argv), mock.patch.object(transcribe_preferred, "run_command", side_effect=fake):
            result, out, err = run_quiet(transcribe_preferred.main)
        self.assertEqual(result, 4)
        self.assertIn("本機聽寫成功，但後段", err)
        self.assertEqual(transcribe_preferred.local_failure_reason(2), "faster-whisper-exit-2")


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_REVIEW_ROUND3_PY_FE3E7B2ECB

# video-processing-automation/tests/test_review_round4.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_review_round4.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_review_round4.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_REVIEW_ROUND4_PY_506D7D6668'
"""2026-12-14 第三輪驗證後的小修：whisper-cli 搜尋、Groq key 前綴、後段被訊號結束、名稱誤傷、靜音行。"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import apply_vocab  # noqa: E402
import resegment  # noqa: E402
import transcribe_groq  # noqa: E402
import transcribe_preferred  # noqa: E402

INSTALLER = SCRIPTS / "install_optional_video_tools.sh"


class GroqKeyMustBeAGroqKey(unittest.TestCase):
    def test_keys_of_other_services_are_refused(self) -> None:
        for raw in ("sk-ant-api03-TESTONLYabcdef", "sk-proj-TESTONLYabcdef", "GROQ_API_KEY=sk-TESTONLY"):  # fake test key, secret-scan: allow
            with self.subTest(raw=raw[:8]), self.assertRaises(transcribe_groq.KeyFormatError) as caught:
                transcribe_groq.extract_key(raw)
            self.assertIn("gsk_", str(caught.exception))
            self.assertNotIn("TESTONLY", str(caught.exception))

    def test_a_groq_key_still_passes(self) -> None:
        self.assertEqual(transcribe_groq.extract_key("GROQ_API_KEY=gsk_TESTONLYabc123def456\n"), "gsk_TESTONLYabc123def456")  # fake test key, secret-scan: allow


class PostStepKilledBySignal(unittest.TestCase):
    def test_negative_codes_stay_above_the_post_step_marker(self) -> None:
        for post, shown in ((1, 1), (-9, 137), (-15, 143)):
            with self.subTest(post=post):
                code = transcribe_preferred.POST_STEP_FAILED + transcribe_preferred.post_step_code(post)
                self.assertGreaterEqual(code, transcribe_preferred.POST_STEP_FAILED)
                self.assertEqual(code - transcribe_preferred.POST_STEP_FAILED, shown)


class RulesThatEndInAJoiner(unittest.TestCase):
    def test_rule_ending_in_a_dot_reports_the_longer_name(self) -> None:
        text = "用 Node.js 寫的"
        self.assertEqual(apply_vocab.inside_longer_word(text, text.index("Node."), "Node."), "Node.js")

    def test_rule_ending_in_a_dot_at_the_end_of_a_sentence_is_fine(self) -> None:
        text = "結尾是 Node."
        self.assertIsNone(apply_vocab.inside_longer_word(text, text.index("Node."), "Node."))


class OnlySilencedetectLines(unittest.TestCase):
    def test_metadata_that_reads_like_an_event_is_ignored(self) -> None:
        log = ("  Metadata:\n    title           : silence_end: 2.5\n"
               "[Parsed_silencedetect_0 @ 0x1] silence_start: 1.0\n"
               "[Parsed_silencedetect_0 @ 0x1] silence_end: 1.8 | silence_duration: 0.8\n")
        self.assertEqual(resegment.parse_silences(log), [(1.0, 1.8)])

    def test_real_ffmpeg_output_is_parsed(self) -> None:
        if not shutil.which("ffmpeg"):
            self.skipTest("ffmpeg not on PATH")
        folder = Path(tempfile.mkdtemp(prefix="vpa-r4-"))
        self.addCleanup(shutil.rmtree, folder, True)
        wav = folder / "tone-gap.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i", "sine=f=440:d=1",
                        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono:d=1", "-filter_complex",
                        "[0][1]concat=n=2:v=0:a=1", "-y", str(wav)], check=True)
        silences = resegment.detect_silence(wav)
        self.assertEqual(len(silences), 1)
        self.assertAlmostEqual(silences[0][0], 1.0, delta=0.05)


class WhisperCliLookup(unittest.TestCase):
    """find_whisper_cli skips our own wrapper by file identity and keeps looking along PATH."""

    def run_lookup(self, path_dirs: list[Path], home: Path) -> str:
        # Cut the function out with Python and hand bash its text: macOS /bin/bash 3.2 mangles
        # `source <(…)` and braces inside nested quotes, which would test the harness, not the function.
        text = INSTALLER.read_text(encoding="utf-8")
        start = text.index("find_whisper_cli() {")
        end = text.index("\n}\n", start) + 3
        script = text[start:end] + "find_whisper_cli\n"
        env = dict(os.environ, PATH=":".join(map(str, path_dirs)) + ":/usr/bin:/bin",
                   PYTHON_TOOLS_HOME=str(home), WHISPER_CLI_BREW=str(home / "no-brew" / "whisper-cli"))
        done = subprocess.run(["bash", "-c", script], env=env, capture_output=True, text=True, check=False)
        return done.stdout.strip()

    def test_wrapper_reached_through_another_folder_name_is_skipped(self) -> None:
        root = Path(tempfile.mkdtemp(prefix="vpa-r4-cli-"))
        self.addCleanup(shutil.rmtree, root, True)
        home = root / "codex-python-tools"
        (home / "bin").mkdir(parents=True)
        wrapper = home / "bin" / "whisper-cli"
        wrapper.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        wrapper.chmod(0o755)
        alias = root / "bridge"
        alias.symlink_to(home)  # the same folder under another name
        real = root / "real-bin"
        real.mkdir()
        (real / "whisper-cli").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        (real / "whisper-cli").chmod(0o755)
        self.assertEqual(self.run_lookup([alias / "bin", real], home), str(real / "whisper-cli"))
        self.assertEqual(self.run_lookup([alias / "bin"], home), "")



class AcceptanceFixes(unittest.TestCase):
    """2026-12-14 全新 Agent 驗收：3.9 也能啟動、缺檔不印 traceback、舊逐字 JSON 改名保留。"""

    def setUp(self) -> None:
        self.dir = Path(tempfile.mkdtemp(prefix="vpa-acc-"))
        self.addCleanup(shutil.rmtree, self.dir, True)

    def test_scripts_start_on_the_system_python(self) -> None:
        old = Path("/usr/bin/python3")
        if not old.exists():
            self.skipTest("no /usr/bin/python3")
        for name in ("apply_vocab.py", "review_subtitle_terms.py", "smart_cut.py", "transcribe_groq.py", "validate_srt.py"):
            with self.subTest(script=name):
                done = subprocess.run([str(old), str(SCRIPTS / name), "--help"], stdin=subprocess.DEVNULL,
                                      capture_output=True, text=True, check=False)
                self.assertEqual(done.returncode, 0, done.stderr[-300:])

    def test_validate_srt_missing_file_is_a_message(self) -> None:
        done = subprocess.run([sys.executable, str(SCRIPTS / "validate_srt.py"), "--raw", str(self.dir / "no.srt"),
                               "--clean", str(self.dir / "no2.srt")], stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 2)
        self.assertIn("找不到字幕檔", done.stderr)
        self.assertNotIn("Traceback", done.stderr)

    def test_previous_word_json_is_kept_aside(self) -> None:
        raw = self.dir / "talk.words.json"
        raw.write_text('{"words": []}', encoding="utf-8")
        audio = self.dir / "talk.wav"
        audio.write_bytes(b"RIFF")
        done = subprocess.run([sys.executable, str(SCRIPTS / "transcribe_preferred.py"), str(audio),
                               "--out", str(self.dir / "talk.srt"), "--raw-json", str(raw),
                               "--engine", "whisper.cpp"],
                              stdin=subprocess.DEVNULL, capture_output=True, text=True, check=False,
                              env=dict(os.environ, PATH="/usr/bin:/bin"))  # no whisper-cli: the run fails after the move
        self.assertFalse(raw.exists())
        self.assertTrue((self.dir / "talk.words.prev.json").is_file(), done.stderr[-300:])

if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_REVIEW_ROUND4_PY_506D7D6668

# video-processing-automation/tests/test_review_round5.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_review_round5.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_review_round5.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_REVIEW_ROUND5_PY_94A5373D86'
"""2026-12-14 晚上：--check 也檢查轉接指令；mask_key 對短值全部遮掉；接片頭時字幕位移與驗證；
之後兩輪獨立審查找到的問題（轉接的形狀與互指、寫轉接、片頭位移的邊界、key 的長相等）。"""
from __future__ import annotations

import io
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import transcribe_groq  # noqa: E402
import validate_srt  # noqa: E402

INSTALLER = SCRIPTS / "install_optional_video_tools.sh"
# macOS 內建的 /bin/bash 是 3.2；有就用它跑，確保舊版 bash 也能用。VPA_TEST_BASH 可換成別的 bash（例如 Homebrew 的 5.x）
BASH = os.environ.get("VPA_TEST_BASH") or ("/bin/bash" if Path("/bin/bash").exists() else "bash")


def cached_files() -> list[str]:
    return sorted(path.name for path in (SCRIPTS / "__pycache__").glob("*"))


def write_program(path: Path, body: str = "exit 0\n", mode: int = 0o755) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/sh\n" + body, encoding="utf-8")
    path.chmod(mode)
    return path


def write_wrapper(path: Path, target: Path | str, mode: int = 0o755) -> Path:
    """和 write_wrappers 寫出來的格式一樣。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f'#!/usr/bin/env bash\nset -euo pipefail\nexec "{target}" "$@"\n', encoding="utf-8")
    path.chmod(mode)
    return path


def run_write_wrappers(case: unittest.TestCase, env: dict, prelude: str = "") -> subprocess.CompletedProcess:
    """只跑寫轉接那一段：參數處理之前的定義，加上寫轉接的函式（不會跑 Homebrew 或下載）。"""
    text = INSTALLER.read_text(encoding="utf-8")
    head = text[:text.index('if [ "$#" -gt 1 ]; then')]
    start = text.index("# Write one wrapper") if "# Write one wrapper" in text else text.index("write_wrappers() {")
    body = text[start:text.index('case "$(uname -s)" in', start)]
    script = Path(tempfile.mkdtemp(prefix="vpa-r5-ww-")) / "write.sh"
    case.addCleanup(shutil.rmtree, script.parent, True)
    script.write_text(head + body + prelude + "write_wrappers\n", encoding="utf-8")
    return subprocess.run([BASH, str(script)], capture_output=True, text=True, env=env, timeout=60,
                          stdin=subprocess.DEVNULL, check=False)


class CheckLooksAtTheWrappers(unittest.TestCase):
    """--check 要回報 $PYTHON_TOOLS_HOME/bin 的轉接指令缺少、沒有執行權限、指到不存在的程式。"""

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp(prefix="vpa-r5-wrap-"))
        self.addCleanup(shutil.rmtree, self.root, True)
        root = self.root
        # 假的「真程式」：ffmpeg-full、whisper.cpp、SenseVoice 與它們的模型
        filters = "echo ' .. subtitles         V->V       Render text subtitles'\necho ' .. drawtext          V->V       Draw text'\n"
        self.ffmpeg_full = root / "ffmpeg-full" / "bin"
        write_program(self.ffmpeg_full / "ffmpeg", filters)
        write_program(self.ffmpeg_full / "ffprobe")
        self.whisper = write_program(root / "brew-whisper" / "whisper-cli")
        codex = root / ".codex"
        self.sensevoice = write_program(codex / "sensevoice" / "bin" / "sensevoice-cli")
        for name in ("sensevoice-small-q8.gguf", "fsmn-vad.gguf"):
            (codex / "sensevoice" / "models" / name).parent.mkdir(parents=True, exist_ok=True)
            (codex / "sensevoice" / "models" / name).write_bytes(b"x")
        model = codex / "whisper-cpp" / "models" / "ggml-large-v3-turbo-q5_0.bin"
        model.parent.mkdir(parents=True)
        model.write_bytes(b"x")
        write_program(root / "other-bin" / "magick")
        # 安裝步驟會寫的轉接指令（這裡的 MacWhisper 沒裝，所以不會有它的轉接）
        self.tools_bin = root / ".codex" / "python-tools" / "bin"
        write_wrapper(self.tools_bin / "ffmpeg", self.ffmpeg_full / "ffmpeg")
        write_wrapper(self.tools_bin / "ffprobe", self.ffmpeg_full / "ffprobe")
        write_wrapper(self.tools_bin / "whisper-cli", self.whisper)
        write_wrapper(self.tools_bin / "sensevoice-cli", self.sensevoice)
        self.env = {
            "PATH": f"{self.tools_bin}:{root / 'other-bin'}:/usr/bin:/bin",
            "HOME": str(root),
            "CODEX_HOME": str(codex),
            "WHISPER_CLI_BREW": str(self.whisper),
            "FFMPEG_FULL_BIN": str(self.ffmpeg_full),
            "MACWHISPER_MW": str(root / "no-macwhisper" / "mw"),
        }

    def check(self, timeout: float = 60) -> subprocess.CompletedProcess:
        # 自己的行程群組：轉接互指時 exec 會一直換手，逾時要連子行程一起結束，不留下空轉的行程
        proc = subprocess.Popen([BASH, str(INSTALLER), "--check"], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                stdin=subprocess.DEVNULL, text=True, env=self.env, start_new_session=True)
        try:
            out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.communicate()
            self.fail(f"--check 超過 {timeout} 秒沒有結束")
        return subprocess.CompletedProcess(proc.args, proc.returncode, out, err)

    def test_healthy_wrappers_pass(self) -> None:
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("check done: 0 missing", result.stdout)
        self.assertIn("ok       wrapper whisper-cli -> " + str(self.whisper), result.stdout)
        self.assertIn("absent   wrapper macwhisper-cli", result.stdout)

    def test_missing_unexecutable_and_dangling_wrappers_are_counted(self) -> None:
        (self.tools_bin / "ffprobe").unlink()
        write_wrapper(self.tools_bin / "whisper-cli", self.root / "gone" / "whisper-cli")
        (self.tools_bin / "sensevoice-cli").chmod(0o644)
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("missing  wrapper ffprobe", result.stdout)
        self.assertIn("broken   wrapper whisper-cli: forwards to a program that is gone", result.stdout)
        self.assertIn("broken   wrapper sensevoice-cli: not executable", result.stdout)
        self.assertIn("check done: 3 missing", result.stdout)

    def test_stale_wrapper_of_a_removed_program_is_counted(self) -> None:
        # MacWhisper 已移除，舊的轉接還在 PATH 上，transcribe_macwhisper.py 會先找到它
        write_wrapper(self.tools_bin / "macwhisper-cli", self.root / "no-macwhisper" / "mw")
        os.symlink(self.root / "gone-target", self.tools_bin / "extra-link")  # 不在清單上的檔案不管
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("broken   wrapper macwhisper-cli: forwards to a program that is gone", result.stdout)
        self.assertNotIn("extra-link", result.stdout)
        self.assertIn("check done: 1 missing", result.stdout)

    def test_wrapper_that_forwards_to_itself_is_broken(self) -> None:
        wrapper = self.tools_bin / "whisper-cli"
        write_wrapper(wrapper, wrapper)
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("broken   wrapper whisper-cli: forwards to itself", result.stdout)

    def test_odd_wrapper_shapes_are_broken_without_shell_errors(self) -> None:
        ffprobe = self.tools_bin / "ffprobe"
        folder = self.root / "a-folder"
        folder.mkdir()
        cases = {
            "wrapper is a folder": lambda: (ffprobe.unlink(), ffprobe.mkdir()),
            "target is a folder": lambda: write_wrapper(ffprobe, folder),
            "empty executable": lambda: (ffprobe.write_text("", encoding="utf-8"), ffprobe.chmod(0o755)),
            "exec line without quotes": lambda: write_program(ffprobe, f"exec {self.root / 'gone'} \"$@\"\n"),
        }
        for name, make in cases.items():
            with self.subTest(case=name):
                if ffprobe.is_dir():
                    ffprobe.rmdir()
                write_wrapper(ffprobe, self.ffmpeg_full / "ffprobe")
                make()
                result = self.check()
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("broken   wrapper ffprobe", result.stdout)
                self.assertNotIn("read error", result.stderr)
                self.assertNotIn("unbound", result.stderr)
                self.assertIn("check done: 1 missing", result.stdout)

    def test_wrappers_that_call_each_other_do_not_hang(self) -> None:
        for name, setup in (("ffmpeg calls itself", (("ffmpeg", "ffmpeg"),)),
                            ("ffmpeg and ffprobe call each other", (("ffmpeg", "ffprobe"), ("ffprobe", "ffmpeg")))):
            with self.subTest(case=name):
                for wrapper, target in setup:
                    write_wrapper(self.tools_bin / wrapper, self.tools_bin / target)
                result = self.check(timeout=20)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("broken   wrapper ffmpeg: forwards to itself or to another wrapper", result.stdout)
                self.assertIn("skipped  ffmpeg filter check", result.stdout)

    def test_symlink_to_the_real_program_is_broken_and_the_install_step_fixes_it(self) -> None:
        wrapper = self.tools_bin / "ffmpeg"
        wrapper.unlink()
        wrapper.symlink_to(self.ffmpeg_full / "ffmpeg")
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("broken   wrapper ffmpeg: no exec", result.stdout)
        written = run_write_wrappers(self, self.env)
        self.assertEqual(written.returncode, 0, written.stdout + written.stderr)
        again = self.check()
        self.assertEqual(again.returncode, 0, again.stdout)
        self.assertIn("check done: 0 missing", again.stdout)

    def test_program_path_with_a_dollar_sign_is_broken(self) -> None:
        odd = write_program(self.root / "full$x" / "bin" / "ffprobe")
        write_wrapper(self.tools_bin / "ffprobe", odd)
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("broken   wrapper ffprobe: the program path has", result.stdout)

    def test_wrapper_pointing_at_the_wrong_program_is_broken(self) -> None:
        wrapper = self.tools_bin / "ffprobe"
        wrapper.unlink()
        wrapper.symlink_to(self.tools_bin / "ffmpeg")  # ffprobe would run ffmpeg
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(f"broken   wrapper ffprobe: forwards to {self.ffmpeg_full / 'ffmpeg'}, but the install step "
                      f"points it at {self.ffmpeg_full / 'ffprobe'}", result.stdout)

    def test_program_that_forks_is_stopped_with_its_children(self) -> None:
        wrapper = self.tools_bin / "ffmpeg"
        cases = {
            "a child keeps running": "sleep 37\necho late\n",
            "calls the wrapper again without exec": (f'n=${{DEPTH:-0}}\nif [ "$n" -lt 20 ]; then DEPTH=$((n+1)) "{wrapper}" "$@"; fi\n'
                                                     "sleep 37\n"),
        }
        self.env["VIDEO_TOOLS_CHECK_TIMEOUT"] = "2"
        for name, body in cases.items():
            with self.subTest(case=name):
                write_program(self.ffmpeg_full / "ffmpeg", body)
                result = self.check(timeout=15)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("broken   ffmpeg gave no filter list within 2 s", result.stdout)
                left = subprocess.run(["pgrep", "-f", "^sleep 37$"], capture_output=True, text=True, check=False)
                self.assertEqual(left.stdout.strip(), "", "children of the timed-out ffmpeg are still running")

    def test_bad_timeout_values_fall_back_to_20_with_a_warning(self) -> None:
        for value in ("abc", "-1", "0", "1.5", "07x"):
            with self.subTest(value=value):
                self.env["VIDEO_TOOLS_CHECK_TIMEOUT"] = value
                result = self.check()
                self.assertEqual(result.returncode, 0, result.stdout)  # a healthy ffmpeg is still ok
                self.assertIn(f"warn     VIDEO_TOOLS_CHECK_TIMEOUT='{value}'", result.stdout)
                self.assertIn("using 20", result.stdout)

    def test_hard_link_to_the_real_program_is_broken_and_the_install_step_fixes_it(self) -> None:
        wrapper = self.tools_bin / "ffmpeg"
        wrapper.unlink()
        os.link(self.ffmpeg_full / "ffmpeg", wrapper)
        before = (self.ffmpeg_full / "ffmpeg").read_text(encoding="utf-8")
        self.assertEqual(self.check().returncode, 1)
        written = run_write_wrappers(self, self.env)
        self.assertEqual(written.returncode, 0, written.stdout + written.stderr)
        self.assertEqual((self.ffmpeg_full / "ffmpeg").read_text(encoding="utf-8"), before)
        self.assertIn(f'exec "{self.ffmpeg_full / "ffmpeg"}" "$@"', wrapper.read_text(encoding="utf-8"))
        again = self.check()
        self.assertEqual(again.returncode, 0, again.stdout)

    def test_whisper_wrapper_linked_to_the_real_program_still_finds_it(self) -> None:
        real = write_program(self.root / "realbin" / "whisper-cli")
        wrapper = self.tools_bin / "whisper-cli"
        wrapper.unlink()
        wrapper.symlink_to(real)
        self.env["WHISPER_CLI_BREW"] = str(self.root / "no-brew" / "whisper-cli")
        self.env["PATH"] = f"{self.tools_bin}:{real.parent}:{self.env['PATH']}"
        result = self.check()
        self.assertIn("ok       whisper.cpp (whisper-cli)", result.stdout)
        self.assertIn("broken   wrapper whisper-cli: no exec", result.stdout)
        written = run_write_wrappers(self, self.env)
        self.assertEqual(written.returncode, 0, written.stdout + written.stderr)
        self.assertIn(f'exec "{real}" "$@"', wrapper.read_text(encoding="utf-8"))
        self.assertEqual(self.check().returncode, 0)

    def test_program_that_calls_the_wrapper_back_times_out_instead_of_hanging(self) -> None:
        # one level further than the wrapper itself: ffmpeg-full's ffmpeg execs our wrapper again
        write_program(self.ffmpeg_full / "ffmpeg", f'exec "{self.tools_bin / "ffmpeg"}" "$@"\n')
        self.env["VIDEO_TOOLS_CHECK_TIMEOUT"] = "2"
        result = self.check(timeout=15)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("broken   ffmpeg gave no filter list within 2 s", result.stdout)


class WriteWrappersRefusesLoops(unittest.TestCase):
    """write_wrappers 不寫指到自己（同一個檔，換個路徑也算）的轉接，也不透過連結蓋掉真程式。"""

    def run_write_wrappers(self, env: dict, prelude: str = "") -> subprocess.CompletedProcess:
        return run_write_wrappers(self, env, prelude)

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp(prefix="vpa-r5-ww-root-"))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.bin = self.root / "python-tools" / "bin"
        self.bin.mkdir(parents=True)
        whisper = write_program(self.root / "brew-whisper" / "whisper-cli")
        self.env = {"PATH": "/usr/bin:/bin", "HOME": str(self.root), "CODEX_HOME": str(self.root / ".codex"),
                    "PYTHON_TOOLS_HOME": str(self.root / "python-tools"),
                    "WHISPER_CLI_BREW": str(whisper), "MACWHISPER_MW": str(self.root / "no-mw")}

    def test_install_step_without_any_whisper_cli_does_not_end_with_0(self) -> None:
        env = dict(self.env, WHISPER_CLI_BREW=str(self.root / "no-whisper"), FFMPEG_FULL_BIN=str(self.full_bin()))
        result = self.run_write_wrappers(env)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("whisper-cli binary is unavailable", result.stdout)
        self.assertTrue((self.bin / "ffmpeg").is_file())  # the others are still written

    def test_target_that_is_the_wrapper_itself_is_not_written(self) -> None:
        program = write_program(self.bin / "ffmpeg", "echo real ffmpeg\n")
        write_program(self.bin / "ffprobe", "echo real ffprobe\n")
        before = program.read_text(encoding="utf-8")
        result = self.run_write_wrappers(dict(self.env, FFMPEG_FULL_BIN=str(self.bin)))
        self.assertEqual(program.read_text(encoding="utf-8"), before, result.stdout + result.stderr)
        self.assertIn("not writing wrapper ffmpeg", result.stdout)

    def full_bin(self) -> Path:
        full = self.root / "ffmpeg-full" / "bin"
        write_program(full / "ffmpeg", "echo real ffmpeg\n")
        write_program(full / "ffprobe", "echo real ffprobe\n")
        return full

    def test_symlink_to_the_real_program_is_replaced_by_a_normal_wrapper(self) -> None:
        full = self.full_bin()
        program = full / "ffmpeg"
        (self.bin / "ffmpeg").symlink_to(program)  # the wrapper path already points at the real program
        before = program.read_text(encoding="utf-8")
        result = self.run_write_wrappers(dict(self.env, FFMPEG_FULL_BIN=str(full)))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(program.read_text(encoding="utf-8"), before)
        wrapper = self.bin / "ffmpeg"
        self.assertFalse(wrapper.is_symlink())
        self.assertIn(f'exec "{program}" "$@"', wrapper.read_text(encoding="utf-8"))

    def test_symlink_to_a_folder_is_replaced_not_followed(self) -> None:
        full = self.full_bin()
        folder = self.root / "somedir"
        folder.mkdir()
        (self.bin / "ffprobe").symlink_to(folder)
        result = self.run_write_wrappers(dict(self.env, FFMPEG_FULL_BIN=str(full)))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        wrapper = self.bin / "ffprobe"
        self.assertTrue(wrapper.is_file() and not wrapper.is_symlink())
        self.assertIn(f'exec "{full / "ffprobe"}" "$@"', wrapper.read_text(encoding="utf-8"))
        self.assertEqual(list(folder.iterdir()), [])

    @unittest.skipUnless(shutil.which("chflags"), "需要 chflags（macOS）")
    def test_a_locked_wrapper_is_reported_and_the_others_are_still_written(self) -> None:
        full = self.full_bin()
        locked = write_program(self.bin / "ffmpeg", "echo old\n")
        subprocess.run(["chflags", "uchg", str(locked)], check=True)
        self.addCleanup(subprocess.run, ["chflags", "nouchg", str(locked)], check=False)
        result = self.run_write_wrappers(dict(self.env, FFMPEG_FULL_BIN=str(full)))
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("could not write wrapper ffmpeg", result.stdout)
        self.assertEqual([p.name for p in self.bin.iterdir() if p.name.startswith(".")], [])  # no temp left
        self.assertIn(f'exec "{full / "ffprobe"}" "$@"', (self.bin / "ffprobe").read_text(encoding="utf-8"))

    def test_wrappers_are_755_under_a_strict_umask(self) -> None:
        full = self.full_bin()
        result = self.run_write_wrappers(dict(self.env, FFMPEG_FULL_BIN=str(full)), prelude="umask 077\n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((self.bin / "ffmpeg").stat().st_mode & 0o777, 0o755)

    def test_program_paths_a_wrapper_cannot_quote_are_refused(self) -> None:
        for odd in ("full$x", 'a"b', "back`tick", "back\\slash"):
            with self.subTest(folder=odd):
                full = self.root / odd / "bin"
                write_program(full / "ffmpeg")
                write_program(full / "ffprobe")
                for name in ("ffmpeg", "ffprobe"):
                    if (self.bin / name).exists():
                        (self.bin / name).unlink()
                result = self.run_write_wrappers(dict(self.env, FFMPEG_FULL_BIN=str(full)))
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertIn("not writing wrapper ffmpeg: the program path has", result.stdout)
                self.assertFalse((self.bin / "ffmpeg").exists())


class SetupDocMatchesTheOutput(unittest.TestCase):
    def test_setup_names_both_markers_the_check_prints(self) -> None:
        text = (SCRIPTS.parent / "references" / "setup.md").read_text(encoding="utf-8")
        script = INSTALLER.read_text(encoding="utf-8")
        for marker in ("missing", "broken"):
            with self.subTest(marker=marker):
                self.assertIn(f"印 `{marker}`", text)
                self.assertIn(f"{marker}  ", script)
        # 濾鏡檢查有時間上限，文件要照實說（不是只靠跳過）
        self.assertIn("VIDEO_TOOLS_CHECK_TIMEOUT", text)
        self.assertIn("VIDEO_TOOLS_CHECK_TIMEOUT", script)


class KeyLength(unittest.TestCase):
    def test_a_bare_prefix_short_value_or_sample_text_is_refused(self) -> None:
        samples = ("gsk_", "gsk_xxx", "gsk_your_api_key_here", "gsk_YOUR_GROQ_API_KEY", "gsk_" + "." * 16,
                   "gsk_" + "-" * 16, "gsk_YOURAPIKEYHERE123456", "gsk_TESTONLY_example_1234")  # fake test keys, secret-scan: allow
        for raw in samples:
            with self.subTest(raw=raw[:12]), self.assertRaises(transcribe_groq.KeyFormatError) as caught:
                transcribe_groq.extract_key(raw)
            if len(raw) > 6:  # the message never repeats the value
                self.assertNotIn(raw[4:], str(caught.exception))

    def test_a_key_of_the_real_shape_passes(self) -> None:
        real_shape = "gsk_" + "Ab3dE6gH9jK2" * 4 + "mN5p"  # 52 random-looking characters, fake, secret-scan: allow
        self.assertEqual(transcribe_groq.extract_key(f"GROQ_API_KEY={real_shape}\n"), real_shape)

    def test_check_key_does_not_say_ok_for_the_prefix_alone(self) -> None:
        home = Path(tempfile.mkdtemp(prefix="vpa-r5-key-"))
        self.addCleanup(shutil.rmtree, home, True)
        env = dict(os.environ, HOME=str(home), GROQ_API_KEY="gsk_")
        done = subprocess.run([sys.executable, str(SCRIPTS / "transcribe_groq.py"), "--check-key"], env=env,
                              capture_output=True, text=True, stdin=subprocess.DEVNULL, check=False)
        self.assertEqual(done.returncode, transcribe_groq.EXIT_NO_KEY, done.stdout + done.stderr)
        self.assertNotIn("Groq key: ok", done.stdout)


class ShortKeysAreFullyMasked(unittest.TestCase):
    """mask_key 以前一律留前 4 碼：4 個字元以下的值等於整串露出來。"""

    def test_short_values_show_only_stars_and_length(self) -> None:
        for key in ("gsk_", "gsk_A", "gsk_Ab", "gsk_Ab9", "gsk_Ab9x"):  # fake test key, secret-scan: allow
            with self.subTest(length=len(key)):
                masked = transcribe_groq.mask_key(f"[ERR] token=<{key}> end", key)
                self.assertEqual(masked, f"[ERR] token=<***（{len(key)} 字元）> end")

    def test_long_values_keep_the_four_character_prefix(self) -> None:
        key = "gsk_TESTONLYabcdefghijklmnop0123456789"  # fake test key, secret-scan: allow
        masked = transcribe_groq.mask_key(f"Bearer {key}", key)
        self.assertEqual(masked, "Bearer gsk_…")
        self.assertNotIn(key[4:], masked)



def srt(*cues: tuple[str, str]) -> str:
    return "\n\n".join(f"{n}\n{tc}\n{text}" for n, (tc, text) in enumerate(cues, start=1)) + "\n"


BODY = srt(("00:00:00,500 --> 00:00:02,000", "正片第一句"), ("00:00:02,200 --> 00:00:59,000", "正片最後一句"))


class IntroAndShift(unittest.TestCase):
    """成片前面接了片頭（例如精華快剪）：字幕要整段往後移片頭長度，--intro 擋下沒移的。"""

    def setUp(self) -> None:
        self.dir = Path(tempfile.mkdtemp(prefix="vpa-r5-intro-"))
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.body = self.dir / "body.srt"
        self.body.write_text(BODY, encoding="utf-8")

    def shift(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPTS / "shift_srt.py"), *args], capture_output=True,
                              text=True, stdin=subprocess.DEVNULL, check=False)

    def validate(self, path: Path, video_seconds: float | None = None, **kwargs) -> tuple[int, str]:
        out = io.StringIO()
        video = self.dir / "final.mp4" if video_seconds is not None else None
        with mock.patch.object(validate_srt, "media_duration", return_value=video_seconds), redirect_stdout(out):
            code = validate_srt.validate(path, path, video, **kwargs)
        return code, out.getvalue()

    def test_shift_moves_every_cue_and_keeps_the_text(self) -> None:
        out = self.dir / "body.shifted.srt"
        done = self.shift(str(self.body), "--shift", "12.5", "--out", str(out))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(out.read_text(encoding="utf-8"),
                         srt(("00:00:13,000 --> 00:00:14,500", "正片第一句"),
                             ("00:00:14,700 --> 00:01:11,500", "正片最後一句")))
        self.assertEqual(self.body.read_text(encoding="utf-8"), BODY)  # 原檔不動

    def test_prepend_puts_the_intro_subtitles_first_and_renumbers(self) -> None:
        intro = self.dir / "intro.srt"
        intro.write_text(srt(("00:00:00,000 --> 00:00:12,400", "精華金句")), encoding="utf-8")
        out = self.dir / "final.srt"
        done = self.shift(str(self.body), "--shift", "12.5", "--prepend", str(intro), "--out", str(out))
        self.assertEqual(done.returncode, 0, done.stderr)
        text = out.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("1\n00:00:00,000 --> 00:00:12,400\n精華金句\n\n2\n00:00:13,000"), text)
        self.assertIn("3\n00:00:14,700 --> 00:01:11,500\n正片最後一句", text)

    def test_bad_inputs_stop_with_code_2(self) -> None:
        late = self.dir / "late-intro.srt"
        late.write_text(srt(("00:00:00,000 --> 00:00:14,000", "太長")), encoding="utf-8")
        cases = {
            "intro subtitles run past the intro": ("--shift", "12.5", "--prepend", str(late), "--out", str(self.dir / "o1.srt")),
            "negative shift": ("--shift", "-1", "--out", str(self.dir / "o2.srt")),
            "not a number": ("--shift", "nan", "--out", str(self.dir / "o4.srt")),
            "out is the input": ("--shift", "1", "--out", str(self.body)),
            "missing input": ("--shift", "1", "--out", str(self.dir / "o3.srt")),
        }
        for name, args in cases.items():
            with self.subTest(case=name):
                source = str(self.dir / "nope.srt") if name == "missing input" else str(self.body)
                done = self.shift(source, *args)
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertTrue("[ERR]" in done.stderr or "--shift" in done.stderr, done.stderr)
                self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(self.body.read_text(encoding="utf-8"), BODY)

    def test_intro_check_catches_subtitles_that_were_not_shifted(self) -> None:
        code, out = self.validate(self.body, 71.5, intro_seconds=12.5)
        self.assertEqual(code, 1)
        self.assertIn("shift_srt.py --shift 12.5", out)

    def test_shifted_subtitles_pass_the_intro_check(self) -> None:
        shifted = self.dir / "body.shifted.srt"
        self.assertEqual(self.shift(str(self.body), "--shift", "12.5", "--out", str(shifted)).returncode, 0)
        code, out = self.validate(shifted, 71.5, intro_seconds=12.5)
        self.assertEqual(code, 0, out)

    def test_cli_takes_intro_and_refuses_a_negative_one(self) -> None:
        base = [sys.executable, str(SCRIPTS / "validate_srt.py"), "--raw", str(self.body), "--clean", str(self.body)]
        ok = subprocess.run(base + ["--intro", "0.5"], capture_output=True, text=True, stdin=subprocess.DEVNULL)
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        bad = subprocess.run(base + ["--intro", "-3"], capture_output=True, text=True, stdin=subprocess.DEVNULL)
        self.assertEqual(bad.returncode, 2)

    def test_long_silent_tail_warns_without_changing_the_result(self) -> None:
        # 正片 59 秒的字幕配上 85 秒的成片（前面接了 26 秒卻沒移）：最後一段之後還有 26 秒
        code, out = self.validate(self.body, 85.0)
        self.assertEqual(code, 0)
        self.assertIn("[WARN]", out)
        self.assertIn("shift_srt.py", out)

    def test_out_that_is_the_input_under_another_name_is_refused(self) -> None:
        twin = self.dir / "twin.srt"
        os.link(self.body, twin)
        targets = {"hard link": twin}
        upper = self.dir / "BODY.srt"
        if upper.exists():  # 不分大小寫的檔案系統（macOS 預設）才測得到
            targets["other case"] = upper
        for name, out in targets.items():
            with self.subTest(case=name):
                done = self.shift(str(self.body), "--shift", "5", "--out", str(out))
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertEqual(self.body.read_text(encoding="utf-8"), BODY)

    def test_empty_input_huge_shift_and_unwritable_out_stop_with_a_message(self) -> None:
        empty = self.dir / "empty.srt"
        empty.write_text("", encoding="utf-8")
        cases = {
            "no cues": (str(empty), "--shift", "5", "--out", str(self.dir / "e.srt")),
            "past 99 hours": (str(self.body), "--shift", "360000", "--out", str(self.dir / "big.srt")),
            "folder missing": (str(self.body), "--shift", "5", "--out", str(self.dir / "nodir" / "x.srt")),
        }
        for name, args in cases.items():
            with self.subTest(case=name):
                done = self.shift(*args)
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertIn("[ERR]", done.stderr)
                self.assertNotIn("Traceback", done.stderr)
                self.assertFalse(Path(args[-1]).exists())

    def test_intro_cue_a_little_past_the_intro_is_trimmed_so_the_result_validates(self) -> None:
        intro = self.dir / "intro.srt"
        intro.write_text(srt(("00:00:00,000 --> 00:00:12,540", "精華")), encoding="utf-8")
        out = self.dir / "final.srt"
        done = self.shift(str(self.body), "--shift", "12.5", "--prepend", str(intro), "--out", str(out))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("00:00:00,000 --> 00:00:12,500", out.read_text(encoding="utf-8"))
        code, text = self.validate(out)
        self.assertEqual(code, 0, text)

    def test_intro_message_warns_against_shifting_a_merged_file_again(self) -> None:
        intro = self.dir / "intro.srt"
        intro.write_text(srt(("00:00:00,000 --> 00:00:12,000", "精華")), encoding="utf-8")
        merged = self.dir / "merged.srt"
        done = self.shift(str(self.body), "--shift", "12.5", "--prepend", str(intro), "--out", str(merged))
        self.assertEqual(done.returncode, 0, done.stderr)
        code, out = self.validate(merged, intro_seconds=12.5)
        self.assertEqual(code, 1)
        self.assertIn("--prepend", out)
        self.assertIn("不要帶 --intro", out)

    def test_intro_subtitles_a_little_long_are_trimmed_within_the_tolerance(self) -> None:
        intro = self.dir / "intro.srt"
        intro.write_text(srt(("00:00:00,000 --> 00:00:12,700", "精華")), encoding="utf-8")  # 0.2 s past a 12.5 s intro
        out = self.dir / "final.srt"
        done = self.shift(str(self.body), "--shift", "12.5", "--prepend", str(intro), "--out", str(out))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("00:00:00,000 --> 00:00:12,500", out.read_text(encoding="utf-8"))
        self.assertEqual(self.validate(out)[0], 0)
        intro.write_text(srt(("00:00:00,000 --> 00:00:12,900", "精華")), encoding="utf-8")  # 0.4 s past
        too_long = self.shift(str(self.body), "--shift", "12.5", "--prepend", str(intro), "--out", str(self.dir / "f2.srt"))
        self.assertEqual(too_long.returncode, 2)
        self.assertIn("長 0.400 秒", too_long.stderr)
        self.assertIn("--intro-tolerance", too_long.stderr)
        widened = self.shift(str(self.body), "--shift", "12.5", "--prepend", str(intro), "--intro-tolerance", "0.5",
                             "--out", str(self.dir / "f3.srt"))
        self.assertEqual(widened.returncode, 0, widened.stderr)

    def test_intro_zero_still_warns_about_a_long_tail(self) -> None:
        # 0 秒片頭等於沒有片頭：片頭檢查不做，片尾提醒照常
        code, out = self.validate(self.body, 85.0, intro_seconds=0.0)
        self.assertEqual(code, 0)
        self.assertIn("[WARN]", out)

    def test_no_tail_warning_once_intro_is_given(self) -> None:
        shifted = self.dir / "body.shifted.srt"
        self.assertEqual(self.shift(str(self.body), "--shift", "26", "--out", str(shifted)).returncode, 0)
        code, out = self.validate(shifted, 120.0, intro_seconds=26.0)
        self.assertEqual(code, 0, out)
        self.assertNotIn("[WARN]", out)

    def test_scripts_run_in_isolated_mode(self) -> None:
        # -I 會連 PYTHONDONTWRITEBYTECODE 一起忽略，要另外加 -B，否則每次跑測試都在共用主版本留下 __pycache__
        before = cached_files()
        for args in (["validate_srt.py", "--raw", str(self.body), "--clean", str(self.body)],
                     ["shift_srt.py", str(self.body), "--shift", "1", "--out", str(self.dir / "iso.srt")]):
            with self.subTest(script=args[0]):
                done = subprocess.run([sys.executable, "-I", "-B", str(SCRIPTS / args[0]), *args[1:]],
                                      capture_output=True, text=True, stdin=subprocess.DEVNULL, check=False)
                self.assertEqual(done.returncode, 0, done.stderr[-400:])
        self.assertEqual(cached_files(), before)

    def test_a_normal_end_screen_does_not_warn(self) -> None:
        # YouTube 片尾畫面最長 20 秒：最後一段之後 20 秒不提醒
        code, out = self.validate(self.body, 79.0)
        self.assertEqual(code, 0)
        self.assertNotIn("[WARN]", out)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_REVIEW_ROUND5_PY_94A5373D86

# video-processing-automation/tests/test_review_round6.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_review_round6.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_review_round6.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_REVIEW_ROUND6_PY_2ED5564F31'
"""2026-12-16 獨立審查：各腳本的輸出不可蓋掉自己的輸入（大小寫不同、硬連結也算同一個檔）；
清單與回饋檔裡寫不進 UTF-8 的壞字要先擋下，而且失敗時不可把既有的檔清空。"""
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import burn_subtitles_ffmpeg  # noqa: E402
import clip_cut  # noqa: E402
import edit_plan  # noqa: E402
import mix_audio  # noqa: E402
import plan_review  # noqa: E402
import review_subtitle_terms  # noqa: E402
import semantic_subtitles  # noqa: E402
import smart_cut  # noqa: E402

try:
    import burn_subtitles  # 要 opencv 與 Pillow；沒有就略過那一項
except ImportError:
    burn_subtitles = None

SRT = "1\n00:00:00,000 --> 00:00:01,000\n字幕\n"
WORDS = json.dumps({"words": [{"word": "字", "start": 0.0, "end": 0.5}]}, ensure_ascii=False)


class Reached(BaseException):
    """走到真正動手的那一步，代表前面沒有擋下。"""


def run(module, argv, patches=()):
    """跑一支腳本的 main()，回傳 (結束代碼, 所有輸出)；走到動手那一步回傳 ("reached", 輸出)。"""
    said = io.StringIO()
    with contextlib.ExitStack() as stack:
        for patch in (*patches, mock.patch.object(sys, "argv", [module.__name__, *map(str, argv)]),
                      contextlib.redirect_stdout(said), contextlib.redirect_stderr(said)):
            stack.enter_context(patch)
        try:
            code = module.main()
        except Reached:
            code = "reached"
        except SystemExit as stop:
            code = stop.code
    if isinstance(code, str) and code != "reached":     # SystemExit("說明")：Python 印出說明並以 1 結束
        return 1, said.getvalue() + code
    return code, said.getvalue()


class OutputNeverReplacesAnInput(unittest.TestCase):
    def setUp(self):
        handle = tempfile.TemporaryDirectory()
        self.addCleanup(handle.cleanup)
        self.folder = Path(handle.name)

    def twins(self, source: Path, name: str | None = None):
        """同一個檔的另外兩種寫法：硬連結，以及只差大小寫的名字（檔案系統不分大小寫時）。"""
        other = self.folder / "elsewhere"
        other.mkdir(exist_ok=True)
        hard = other / (name or f"twin{source.suffix}")
        if not hard.exists():
            os.link(source, hard)
        shouting = source.with_name(source.name.upper())
        return [hard, shouting] if shouting.exists() else [hard]

    def make(self, name: str, text: str = "素材") -> Path:
        path = self.folder / name
        path.write_text(text, encoding="utf-8")
        return path

    def refuses(self, module, argv_for, sources, code, patches=lambda: ()):
        """argv_for(out) 給出命令列；sources 的每一個分身當輸出都要被擋下，而且內容不變。"""
        for source in sources:
            before = source.read_bytes()
            for twin in self.twins(source, f"twin-{source.name}"):
                with self.subTest(script=module.__name__, out=twin.name):
                    got, said = run(module, argv_for(twin), patches())
                    self.assertEqual(got, code, said)
                    self.assertIn("覆寫", said)
                    self.assertEqual(source.read_bytes(), before)

    def test_ffmpeg_burner(self):
        video, srt = self.make("v.mp4"), self.make("s.srt", SRT)
        self.refuses(burn_subtitles_ffmpeg, lambda out: [video, srt, "--out", out], (video, srt), 2, lambda: (
            mock.patch.object(burn_subtitles_ffmpeg, "ffmpeg_command", return_value="ffmpeg"),
            mock.patch.object(burn_subtitles_ffmpeg, "supports_subtitles", return_value=True),
            mock.patch.object(burn_subtitles_ffmpeg, "resolve_font", return_value=("Test", "Test")),
            mock.patch.object(burn_subtitles_ffmpeg, "layout_gate", return_value=True),
            mock.patch.object(burn_subtitles_ffmpeg, "run_and_scan", side_effect=Reached)))

    @unittest.skipUnless(burn_subtitles, "需要 opencv 與 Pillow")
    def test_opencv_burner(self):
        video, srt = self.make("v.mp4"), self.make("s.srt", SRT)
        self.refuses(burn_subtitles, lambda out: [video, srt, out], (video, srt), 1, lambda: (
            mock.patch.object(burn_subtitles, "get_system_font", side_effect=Reached),))

    def test_music_mixer(self):
        video, music = self.make("v.mp4"), self.make("m.m4a")
        self.refuses(mix_audio, lambda out: [video, music, "--out", out], (video, music), 2, lambda: (
            mock.patch.object(mix_audio.shutil, "which", return_value="tool"),
            mock.patch.object(mix_audio, "has_audio", return_value=True),
            mock.patch.object(mix_audio.subprocess, "run", side_effect=Reached)))

    def test_smart_cut_for_the_full_cut_and_for_the_trial(self):
        fakes = lambda: (mock.patch.object(smart_cut, "check_deps", return_value=["auto-editor"]),
                         mock.patch.object(smart_cut, "stream_types", side_effect=Reached))
        video = self.make("v.mp4")
        self.refuses(smart_cut, lambda out: [video, "--out", out], (video,), 1, fakes)
        # 輸入本身就叫 x.trial.mp4 時，--trial 會把樣本寫回同一個檔
        sample = self.make("x.trial.mp4")
        code, said = run(smart_cut, [sample, "--out", self.folder / "x.mp4", "--trial"], fakes())
        self.assertEqual(code, 1, said)
        self.assertIn("覆寫", said)

    def test_clip_cut_when_the_source_is_already_the_short(self):
        place = self.folder / "elsewhere"
        video, srt = self.make("v.mp4"), self.make("s.srt", SRT)
        fakes = lambda: (mock.patch.object(clip_cut, "check_deps"),
                         mock.patch.object(clip_cut, "get_duration", return_value=10.0),
                         mock.patch.object(clip_cut, "cut_video", side_effect=Reached))
        argv = ["--input-mp4", video, "--input-srt", srt, "--segments", "0-1", "--out-dir", place]
        self.assertEqual(run(clip_cut, argv, fakes())[0], "reached", "一般情況照常往下剪")
        for source, name in ((video, "short.mp4"), (srt, "short.srt")):
            place.mkdir(exist_ok=True)
            os.link(source, place / name)
            code, said = run(clip_cut, argv, fakes())
            self.assertEqual(code, 2, said)
            self.assertIn("覆寫", said)
            (place / name).unlink()

    def test_subtitle_tools_that_write_next_to_their_source(self):
        words, parts = self.make("w.json", WORDS), self.make("p.json", '["字"]')
        self.refuses(semantic_subtitles, lambda out: [words, "--segments", parts, "--out", out], (words, parts), 2)
        srt, vocab = self.make("s.srt", SRT), self.make("vocab.md", "字幕=>字幕\n")
        self.refuses(review_subtitle_terms, lambda out: [srt, "--vocab", vocab, "--out", out], (srt, vocab), 2)


class TextThatCannotBeWritten(unittest.TestCase):
    r"""JSON 可以寫出落單的代理字元（"\ud800"，半個 emoji），Python 讀得進來、卻寫不成 UTF-8。"""

    HALF = "\ud83d"

    def setUp(self):
        handle = tempfile.TemporaryDirectory()
        self.addCleanup(handle.cleanup)
        self.folder = Path(handle.name)

    def plan(self, **changes):
        return {"format": "edit-plan/1", "title": "標題",
                "clips": [{"key": "a", "start": 0, "end": 2, "text": "內容"}], **changes}

    def write(self, name, data):
        path = self.folder / name
        path.write_text(json.dumps(data), encoding="utf-8")        # ensure_ascii：寫成 \ud83d
        return path

    def test_check_names_the_field_that_holds_the_broken_character(self):
        clip = self.plan()["clips"][0]
        cases = {"overall_advice": self.plan(overall_advice=f"好{self.HALF}"),
                 "title": self.plan(title=self.HALF),
                 "note": self.plan(note={"deep": [self.HALF]}),
                 "片段 a": self.plan(clips=[{**clip, "text": self.HALF}])}
        for label, plan in cases.items():
            found = edit_plan.find_problems(plan)
            self.assertEqual(len(found), 1, (label, found))
            self.assertIn(label, found[0])
            code, said = run(edit_plan, ["check", self.write("plan.json", plan)])
            self.assertEqual(code, edit_plan.EXIT_INVALID, label)
            said.encode("utf-8")
        self.assertEqual(edit_plan.find_problems(self.plan(title="完整的 emoji 🎬 沒問題")), [])

    def test_a_page_that_already_exists_survives_a_failed_run(self):
        page = self.folder / "edit-review.html"
        page.write_text("上一版回饋頁", encoding="utf-8")
        code, _ = run(plan_review, ["page", self.write("plan.json", self.plan(title=self.HALF)), "--out", page])
        self.assertEqual(code, plan_review.EXIT_INVALID)
        self.assertEqual(page.read_text(encoding="utf-8"), "上一版回饋頁")
        with mock.patch.object(plan_review, "render_page", return_value=self.HALF):     # 就算檢查漏掉也一樣
            code, _ = run(plan_review, ["page", self.write("plan.json", self.plan()), "--out", page])
        self.assertEqual(code, plan_review.EXIT_USAGE)
        self.assertEqual(page.read_text(encoding="utf-8"), "上一版回饋頁")

    def test_a_plan_that_already_exists_survives_a_failed_save(self):
        target = self.folder / "edit-plan.json"
        target.write_text("上一版清單", encoding="utf-8")
        with self.assertRaises(UnicodeEncodeError):
            edit_plan.save(self.plan(title=self.HALF), target)
        self.assertEqual(target.read_text(encoding="utf-8"), "上一版清單")

    def test_feedback_comment_with_a_broken_character_is_rejected(self):
        plan = self.plan()
        feedback = {"format": plan_review.FEEDBACK_FORMAT, "plan_digest": edit_plan.digest(plan),
                    "decisions": [{"key": "a", "verdict": "keep", "comment": f"好{self.HALF}"}]}
        out = self.folder / "next.json"
        code, said = run(plan_review, ["apply", self.write("plan.json", plan), self.write("fb.json", feedback),
                                       "--out", out])
        self.assertEqual(code, plan_review.EXIT_INVALID, said)
        self.assertFalse(out.exists())
        feedback["decisions"][0]["comment"] = "完整的 emoji 🎬"
        self.assertEqual(plan_review.check_feedback(plan, feedback), [])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_REVIEW_ROUND6_PY_2ED5564F31

# video-processing-automation/tests/test_subtitle_checks.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_subtitle_checks.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_subtitle_checks.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_SUBTITLE_CHECKS_PY_9E7A3EE3E3'
"""字幕與剪輯的自動檢查：字幕超出片長、英文規則誤傷、重複段與稀疏段、純文字沒換段、剪太多。"""

import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import os
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import apply_vocab
import review_subtitle_terms
import semantic_subtitles
import smart_cut
import srt_to_txt
import validate_srt


def srt(*blocks: tuple[str, str]) -> str:
    return "\n\n".join(f"{index}\n{timecode}\n{text}" for index, (timecode, text) in enumerate(blocks, 1)) + "\n"


def quiet(function, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        result = function(*args, **kwargs)
    return result, out.getvalue()


class SubtitleAgainstVideoLength(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder)
        self.subtitles = self.folder / "clean.srt"

    def write(self, last_timecode: str) -> Path:
        self.subtitles.write_text(srt(("00:00:00,000 --> 00:00:01,000", "第一句"),
                                      (last_timecode, "最後一句")), encoding="utf-8")
        return self.subtitles

    def test_subtitles_longer_than_the_cut_video_fail(self):
        path = self.write("00:05:00,000 --> 00:05:02,000")
        with mock.patch.object(validate_srt, "media_duration", return_value=60.0):
            result, out = quiet(validate_srt.validate, path, path, self.folder / "cut.mp4")
        self.assertEqual(result, 1)
        self.assertIn("原片轉錄", out)

    def test_last_cue_may_run_slightly_past_the_end(self):
        path = self.write("00:00:58,000 --> 00:01:00,900")
        with mock.patch.object(validate_srt, "media_duration", return_value=60.0):
            result, _ = quiet(validate_srt.validate, path, path, self.folder / "cut.mp4")
        self.assertEqual(result, 0)

    def test_unreadable_video_is_a_failure_not_a_pass(self):
        path = self.write("00:00:02,000 --> 00:00:03,000")
        bogus = self.folder / "not-a-video.mp4"
        bogus.write_text("x", encoding="utf-8")
        result, out = quiet(validate_srt.validate, path, path, bogus)
        self.assertEqual(result, 1)
        self.assertIn("讀不到", out)

    def test_without_video_the_old_behaviour_stays(self):
        path = self.write("00:05:00,000 --> 00:05:02,000")
        result, _ = quiet(validate_srt.validate, path, path)
        self.assertEqual(result, 0)

    def test_empty_subtitles_fail_instead_of_crashing(self):
        self.subtitles.write_text("", encoding="utf-8")
        result, out = quiet(validate_srt.validate, self.subtitles, self.subtitles)
        self.assertEqual(result, 1)
        self.assertIn("沒有任何字幕段", out)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "需要本機 FFmpeg")
    def test_real_video_length_is_read_with_ffprobe(self):
        video = self.folder / "cut.mp4"
        subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                        "-f", "lavfi", "-i", "color=c=gray:s=64x36:d=3", "-c:v", "libx264", str(video)], check=True)
        self.assertAlmostEqual(validate_srt.media_duration(video), 3.0, delta=0.1)
        path = self.write("00:00:09,000 --> 00:00:10,000")
        result, _ = quiet(validate_srt.validate, path, path, video)
        self.assertEqual(result, 1)


class VocabularyInsideLongerWords(unittest.TestCase):
    def run_vocab(self, rules: str, *bodies: str):
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder)
        source, output, vocab = folder / "raw.srt", folder / "vocab.srt", folder / "vocabulary.md"
        source.write_text(srt(*((f"00:00:0{index},000 --> 00:00:0{index},900", body)
                                for index, body in enumerate(bodies))), encoding="utf-8")
        vocab.write_text(rules, encoding="utf-8")
        _, out = quiet(apply_vocab.process_srt, source, output, vocab)
        return output.read_text(encoding="utf-8"), out

    def test_rule_hitting_part_of_a_longer_word_is_reported(self):
        text, out = self.run_vocab("Cloud=>Claude\n", "我用Cloudflare部署", "打開 Cloud 介面")
        self.assertIn("Claudeflare", text)                  # 規則照樣執行，不偷偷改行為
        self.assertIn("「Cloudflare」被規則 Cloud=>Claude 改到", out)
        self.assertIn("段 1", out)
        self.assertNotIn("段 2：", out)                      # 獨立的 Cloud 不算誤傷

    def test_gem_rule_inside_gemini_is_reported(self):
        _, out = self.run_vocab("Gem=>Gems\n", "Gemini 很好用")
        self.assertIn("「Gemini」被規則 Gem=>Gems 改到", out)

    def test_chinese_neighbours_are_not_a_longer_word(self):
        _, out = self.run_vocab("Cloud=>Claude\n", "用Cloud做")
        self.assertNotIn("改到了更長的英文字", out)

    def test_already_correct_text_is_neither_changed_nor_reported(self):
        text, out = self.run_vocab("Agen=>Agent\n", "AI Agent 很好用")
        self.assertIn("AI Agent 很好用", text)
        self.assertNotIn("改到了更長的英文字", out)


class RepeatedAndSparseSegments(unittest.TestCase):
    def test_repeat_and_sparse_segments_are_listed_in_auto_mode(self):
        content = srt(("00:00:00,000 --> 00:00:02,000", "第一次看到我的頻道"),
                      ("00:00:02,000 --> 00:00:04,000", "第一次看到我的頻道。"),
                      ("00:00:04,000 --> 00:00:12,500", "D"),
                      ("00:00:12,500 --> 00:00:13,000", "好"))
        rows = review_subtitle_terms.review_rows(content, [], auto=True)
        flagged = {number: matches for number, _, _, matches in rows}
        self.assertIn("重複:和第 1 段相同", flagged["2"])
        self.assertFalse(any(item.startswith("重複:") for item in flagged.get("1", [])))
        self.assertTrue(any(item.startswith("稀疏:8.5 秒只有 1 字") for item in flagged["3"]))
        self.assertNotIn("4", flagged)                       # 半秒的「好」不算稀疏

    def test_repeat_check_is_off_without_auto(self):
        content = srt(("00:00:00,000 --> 00:00:02,000", "同一句"), ("00:00:02,000 --> 00:00:04,000", "同一句"))
        self.assertEqual(review_subtitle_terms.review_rows(content, [], auto=False), [])


class PlainTextParagraphs(unittest.TestCase):
    def test_unpunctuated_transcript_is_flagged(self):
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder)
        source = folder / "clean.srt"
        source.write_text(srt(*((f"00:00:{index:02d},000 --> 00:00:{index:02d},900", "沒有標點的一句話" * 4)
                                for index in range(20))), encoding="utf-8")
        argv = ["srt_to_txt", str(source), "--out", str(folder / "out.txt")]
        with mock.patch.object(sys, "argv", argv):
            result, out = quiet(srt_to_txt.main)
        self.assertEqual(result, 0)
        self.assertIn("[CHECK]", out)

    def test_punctuated_transcript_is_quiet(self):
        self.assertEqual(srt_to_txt.long_paragraphs("短句。\n\n另一句。"), [])
        self.assertEqual(srt_to_txt.long_paragraphs("字" * 501), [501])


class HighCutRatio(unittest.TestCase):
    def test_more_than_half_cut_asks_for_verification(self):
        self.assertIn("[CHECK]", smart_cut.high_cut_note(100.0, 36.0))

    def test_normal_cuts_and_odd_inputs_stay_quiet(self):
        self.assertIsNone(smart_cut.high_cut_note(100.0, 60.0))
        self.assertIsNone(smart_cut.high_cut_note(100.0, 50.0))
        self.assertIsNone(smart_cut.high_cut_note(0.0, 10.0))
        self.assertIsNone(smart_cut.high_cut_note(10.0, 10.2))


class SemanticDumpReadingAid(unittest.TestCase):
    def test_dump_marks_pauses_but_segments_stay_exact(self):
        words = [{"word": "先講", "start": 0.0, "end": 0.5}, {"word": "這個", "start": 0.9, "end": 1.2},
                 {"word": "停很久", "start": 2.5, "end": 3.0}]
        self.assertEqual(semantic_subtitles.pause_marked_text(words), "先講·這個⏸1.3⏸停很久")
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder)
        raw, plan = folder / "w.json", folder / "plan.json"
        raw.write_text(json.dumps({"words": words}, ensure_ascii=False), encoding="utf-8")
        with mock.patch.object(sys, "argv", ["semantic", str(raw), "--dump", "--out", str(plan)]):
            result, _ = quiet(semantic_subtitles.main)
        self.assertEqual(result, 0)
        record = json.loads(plan.read_text(encoding="utf-8"))
        self.assertEqual(record["segments"], ["先講這個停很久"])
        self.assertEqual(record["reading_aid"], "先講·這個⏸1.3⏸停很久")
        self.assertEqual([cut["pause_after"] for cut in record["word_boundaries"]], [0.4, 1.3, None])


class NoSilenceFound(unittest.TestCase):
    """silencedetect 一段都沒找到時要說出來，不能看起來像有做靜音留白。"""

    def run_resegment(self, sentences: int, silences):
        import resegment
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder)
        words = [{"word": f"第{index}句話。", "start": index * 1.0, "end": index * 1.0 + 0.9}
                 for index in range(sentences)]
        (folder / "w.json").write_text(json.dumps({"words": words, "segments": []}, ensure_ascii=False),
                                       encoding="utf-8")
        (folder / "a.wav").write_bytes(b"placeholder")
        argv = ["resegment", str(folder / "w.json"), "--out", str(folder / "o.srt"), "--audio", str(folder / "a.wav")]
        with mock.patch.object(sys, "argv", argv), mock.patch.object(resegment, "detect_silence", return_value=silences):
            return quiet(resegment.main)

    def test_many_cues_without_any_silence_warn(self):
        result, out = self.run_resegment(12, [])
        self.assertEqual(result, 0)
        self.assertIn("[WARN] 12 段字幕卻一段靜音都沒找到", out)

    def test_short_clips_or_found_silences_stay_quiet(self):
        self.assertNotIn("[WARN]", self.run_resegment(3, [])[1])
        self.assertNotIn("[WARN]", self.run_resegment(12, [(0.95, 1.0)])[1])


class InstallScriptArguments(unittest.TestCase):
    """--help、--check 與打錯的參數都不能開始安裝（以前任何參數都直接跑 brew install）。"""

    def run_script(self, *args: str):
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder)
        marker = folder / "brew-called"
        fake_bin = folder / "bin"
        fake_bin.mkdir()
        for name in ("brew", "curl"):
            fake = fake_bin / name
            fake.write_text(f"#!/bin/sh\ntouch '{marker}'\nexit 0\n", encoding="utf-8")
            fake.chmod(0o755)
        env = {"PATH": f"{fake_bin}:/usr/bin:/bin", "HOME": str(folder), "CODEX_HOME": str(folder / ".codex")}
        result = subprocess.run(["bash", str(SCRIPT_DIR / "install_optional_video_tools.sh"), *args],
                                capture_output=True, text=True, env=env, timeout=60)
        return result, marker.exists()

    def test_help_prints_usage_and_installs_nothing(self):
        result, touched = self.run_script("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--check", result.stdout)
        self.assertFalse(touched)

    def test_unknown_option_stops_before_installing(self):
        result, touched = self.run_script("--dry-run")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(touched)

    def test_check_is_read_only_and_reports_missing_tools(self):
        result, touched = self.run_script("--check")
        self.assertEqual(result.returncode, 1)              # 這個假 HOME 裡什麼都沒有
        self.assertIn("missing", result.stdout)
        self.assertFalse(touched)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_SUBTITLE_CHECKS_PY_9E7A3EE3E3

# video-processing-automation/tests/test_time_inputs.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_time_inputs.py")"
cat > "{{SYNC_ROOT}}/skills/video-processing-automation/tests/test_time_inputs.py" <<'AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_TIME_INPUTS_PY_E600048810'
"""說不通的時間（nan、inf、負數、結束早於開始、不是數字）要在呼叫 ffmpeg 之前被擋下；
回饋頁給了 --video 卻抽不到畫面時要報錯而不是照樣出頁。"""

import contextlib
import io
import json
from pathlib import Path
from shutil import which
from tempfile import TemporaryDirectory
import subprocess
import sys
import unittest
from unittest import mock
import os
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import clip_cut
import edit_plan
import make_vertical
import mix_audio
import plan_review
import resegment
import semantic_subtitles
import smart_cut

HAS_FFMPEG = bool(which("ffmpeg") and which("ffprobe"))
BAD_SECONDS = ("nan", "NaN", "inf", "-inf", "Infinity", "-1", "-0.5", "abc", "",
               "1e3", "+5", "1_000", "-0", "-0.0", "５", "٥", "0x10", ".", "5..", "1:2:3:4", "5s")
GOOD_SECONDS = {"0": 0.0, "45": 45.0, "0.03": 0.03, ".5": 0.5, "5.": 5.0, "00:01:02.5": 62.5, "1:30": 90.0,
                " 7 ": 7.0, "00:00:08,500": 8.5}


def run_cli(module, argv):
    """回傳 (結束代碼, stdout, stderr)；argparse 或腳本自己 sys.exit 的代碼也接住。"""
    out, err = io.StringIO(), io.StringIO()
    with mock.patch.object(sys, "argv", [module.__name__, *map(str, argv)]), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = module.main()
        except SystemExit as stop:
            code = stop.code
    return code, out.getvalue(), err.getvalue()


class SecondsArgument(unittest.TestCase):
    def test_accepts_plain_non_negative_numbers(self):
        self.assertEqual(edit_plan.seconds_argument("0"), 0.0)
        self.assertEqual(edit_plan.seconds_argument("45"), 45.0)
        self.assertEqual(edit_plan.seconds_argument("0.03"), 0.03)

    def test_option_and_plan_times_are_one_rule(self):
        import argparse
        for text, seconds in GOOD_SECONDS.items():
            with self.subTest(text=text):
                self.assertAlmostEqual(edit_plan.to_seconds(text), seconds)
                self.assertAlmostEqual(edit_plan.seconds_argument(text), seconds)
        for bad in BAD_SECONDS:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    edit_plan.to_seconds(bad)
                with self.assertRaises(argparse.ArgumentTypeError):
                    edit_plan.seconds_argument(bad)

    def test_negative_zero_number_is_refused(self):
        with self.assertRaises(ValueError):
            edit_plan.to_seconds(-0.0)
        self.assertEqual(edit_plan.to_seconds(0.0), 0.0)

    def test_finite_argument_takes_ordinary_numbers_only(self):
        import argparse
        for text, value in {"-16": -16.0, "0.16": 0.16, "24": 24.0, ".5": 0.5, "+3": 3.0, "5.": 5.0}.items():
            self.assertEqual(edit_plan.finite_argument(text), value, text)
        for bad in ("nan", "inf", "-inf", "1e3", "1_000", "５", "abc", "", "0x10", "--1", "1:30"):
            with self.subTest(bad=bad), self.assertRaises(argparse.ArgumentTypeError):
                edit_plan.finite_argument(bad)

    def test_refuses_nan_inf_negative_and_words(self):
        import argparse
        for bad in BAD_SECONDS:
            with self.subTest(bad=bad), self.assertRaises(argparse.ArgumentTypeError):
                edit_plan.seconds_argument(bad)


class SegmentsString(unittest.TestCase):
    BAD = ("nan-5", "0-nan", "0-inf", "inf-inf", "-inf-5", "-5-10", "5--10", "10-5", "5-5",
           "abc-def", "1e1-2e1", "0x10-20", "1_0-20", "5", "5-", "-", "", " , ",
           "00:00:nan-00:00:05", "00:-1:00-00:02:00", "0-5,nan-9", "0-5,8-inf")

    def test_old_short_spellings_work_again(self):
        self.assertEqual(clip_cut.parse_segments(".5-3"), [(0.5, 3.0)])
        self.assertEqual(clip_cut.parse_segments("5.-7.5,00:00:10.-00:00:12"), [(5.0, 7.5), (10.0, 12.0)])
        plan = {"format": "edit-plan/1", "clips": [{"key": "a", "start": ".5", "end": "3."}]}
        self.assertEqual(edit_plan.find_problems(plan), [])

    def test_good_segments_still_parse(self):
        self.assertEqual(clip_cut.parse_segments("00:00:08.500-00:00:13.200,45.1-62"),
                         [(8.5, 13.2), (45.1, 62.0)])
        self.assertEqual(clip_cut.parse_segments("1:30-2:00"), [(90.0, 120.0)])

    def test_every_bad_time_is_a_value_error(self):
        for bad in self.BAD:
            with self.subTest(segments=bad), self.assertRaises(ValueError):
                clip_cut.parse_segments(bad)
            with self.subTest(segments=bad, keep_order=True), self.assertRaises(ValueError):
                clip_cut.parse_segments(bad, keep_order=True)

    def test_message_says_what_is_allowed(self):
        with self.assertRaises(ValueError) as caught:
            clip_cut.parse_segments("0-nan")
        self.assertIn("不能是負數、nan 或 inf", str(caught.exception))

    def test_cli_stops_with_code_two_before_any_ffmpeg_call(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            video, subtitles = folder / "v.mp4", folder / "v.srt"
            video.write_bytes(b"x")
            subtitles.write_text("", encoding="utf-8")
            for bad in self.BAD:
                with self.subTest(segments=bad), \
                        mock.patch.object(clip_cut, "check_deps"), \
                        mock.patch.object(clip_cut.subprocess, "call") as call, \
                        mock.patch.object(clip_cut.subprocess, "check_output") as probe:
                    code, _, err = run_cli(clip_cut, ["--input-mp4", video, "--input-srt", subtitles,
                                                      f"--segments={bad}", "--out-dir", folder / "out"])
                    self.assertEqual(code, 2, err)
                    call.assert_not_called()
                    probe.assert_not_called()
                    self.assertFalse((folder / "out").exists(), "擋下時不該建立輸出資料夾")

    def test_cli_refuses_bad_fade_and_max_duration(self):
        for option in ("--audio-fade", "--max-duration"):
            for bad in BAD_SECONDS:
                with self.subTest(option=option, bad=bad), \
                        mock.patch.object(clip_cut.subprocess, "call") as call:
                    code, _, err = run_cli(clip_cut, ["--input-mp4", "v.mp4", "--input-srt", "v.srt",
                                                      "--segments", "0-5", "--out-dir", "out", f"{option}={bad}"])
                    self.assertEqual(code, 2)
                    self.assertIn(option, err)
                    call.assert_not_called()

    def test_cut_video_itself_refuses_non_finite_spans(self):
        for span in ((float("nan"), 5.0), (0.0, float("nan")), (0.0, float("inf")), (-1.0, 5.0)):
            with self.subTest(span=span), self.assertRaises(ValueError), \
                    mock.patch.object(clip_cut.subprocess, "call") as call:
                clip_cut.cut_video(Path("in.mp4"), [span], Path("out.mp4"))
            call.assert_not_called()


class PlanTimesFollowTheSameRules(unittest.TestCase):
    """剪輯清單和 --segments 用同一個解析函式，同一批壞輸入兩邊都要擋。"""

    def plan(self, start, end):
        return {"format": "edit-plan/1", "clips": [{"key": "a", "start": start, "end": end}]}

    def test_bad_clip_times_are_reported(self):
        cases = ((float("nan"), 5), (0, float("inf")), (-1, 5), ("nan", "5"), ("0", "inf"), ("-5", "10"),
                 ("1e1", "2e1"), ("abc", "def"), (10, 5), (5, 5), (None, 5), (True, 5), ("", "5"))
        for start, end in cases:
            with self.subTest(start=start, end=end):
                self.assertNotEqual(edit_plan.find_problems(self.plan(start, end)), [])

    def test_nan_and_infinity_literals_in_the_file_are_reported_not_cut(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "edit-plan.json"
            for literal in ("NaN", "Infinity", "-Infinity", "-3"):
                source.write_text('{"format":"edit-plan/1","clips":[{"key":"a","start":0,"end":%s}]}' % literal,
                                  encoding="utf-8")
                with self.subTest(literal=literal):
                    self.assertEqual(run_cli(edit_plan, ["check", source])[0], edit_plan.EXIT_INVALID)
                    with self.assertRaises(SystemExit) as caught, contextlib.redirect_stderr(io.StringIO()):
                        clip_cut.segments_from_plan(source)
                    self.assertEqual(caught.exception.code, 1)

    def test_bad_target_and_limit_are_reported(self):
        for field in ("target_seconds", "limit_seconds", "video_seconds"):
            for bad in (float("nan"), float("inf"), -5, "nan", "abc"):
                plan = self.plan(0, 5)
                plan[field] = bad
                with self.subTest(field=field, bad=bad):
                    self.assertTrue(any(field in problem for problem in edit_plan.find_problems(plan)))

    def test_fit_target_on_the_command_line(self):
        with TemporaryDirectory() as directory:
            source, output = Path(directory) / "edit-plan.json", Path(directory) / "fit.json"
            edit_plan.save(self.plan(0, 5), source)
            for bad in BAD_SECONDS + ("0",):
                with self.subTest(bad=bad):
                    self.assertEqual(run_cli(edit_plan, ["fit", source, f"--target={bad}", "--out", output])[0],
                                     edit_plan.EXIT_USAGE)
                    self.assertFalse(output.exists())

    def test_segment_string_and_plan_agree_on_the_same_inputs(self):
        for start, end in (("nan", "5"), ("0", "inf"), ("1e1", "2e1"), ("10", "5"), ("0", "0.05")):
            with self.subTest(start=start, end=end):
                self.assertNotEqual(edit_plan.find_problems(self.plan(start, end)), [])
                with self.assertRaises(ValueError):
                    clip_cut.parse_segments(f"{start}-{end}")
        for start, end in (("0", "5"), ("00:01", "00:02.5"), ("1:00:00", "1:00:01")):
            with self.subTest(start=start, end=end):
                self.assertEqual(edit_plan.find_problems(self.plan(start, end)), [])
                self.assertEqual(clip_cut.parse_segments(f"{start}-{end}"),
                                 [(edit_plan.to_seconds(start), edit_plan.to_seconds(end))])


class OtherTimeOptions(unittest.TestCase):
    def test_smart_cut_keep_ranges(self):
        self.assertEqual(smart_cut.parse_keep("4.5-5.5"), (4.5, 5.5))
        for bad in ("0-inf", "nan-5", "0-nan", "1e2-2e2", "-1-5", "5--9", "10-5", "5-5", "abc-def", "5"):
            with self.subTest(keep=bad), self.assertRaises(ValueError):
                smart_cut.parse_keep(bad)

    def test_smart_cut_trial_start_refuses_nan(self):
        for bad in (float("nan"), float("inf"), -1.0, 100.0):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                smart_cut.trial_start(100.0, 45.0, bad)
        self.assertEqual(smart_cut.trial_start(100.0, 45.0, 10.0), 10.0)

    def test_smart_cut_cli_refuses_bad_seconds_before_looking_for_tools(self):
        for option in ("--trial-seconds", "--trial-start", "--black-min-duration"):
            for bad in ("nan", "inf", "-1", "abc"):
                with self.subTest(option=option, bad=bad), \
                        mock.patch.object(smart_cut, "check_deps") as deps, \
                        mock.patch.object(smart_cut.subprocess, "run") as run:
                    code, _, err = run_cli(smart_cut, ["in.mp4", "--out", "out.mp4", f"{option}={bad}"])
                    self.assertEqual(code, 2)
                    self.assertIn(option, err)
                    deps.assert_not_called()
                    run.assert_not_called()

    def test_smart_cut_cli_refuses_nan_margin_and_threshold(self):
        with TemporaryDirectory() as directory:
            video = Path(directory) / "in.mp4"
            video.write_bytes(b"x")
            for option, bad in (("--margin", "nan"), ("--margin", "infs"), ("--threshold", "NaN"),
                                ("--threshold", "inf")):
                with self.subTest(option=option, bad=bad), \
                        mock.patch.object(smart_cut, "check_deps", return_value="auto-editor"), \
                        mock.patch.object(smart_cut.subprocess, "run") as run:
                    code, _, _ = run_cli(smart_cut, [video, "--out", Path(directory) / "o.mp4", option, bad])
                    self.assertIn(option, str(code))
                    run.assert_not_called()

    def test_resegment_and_semantic_cli_refuse_bad_seconds(self):
        cases = ((resegment, ["words.json", "--out", "o.srt"], ("--silence-dur", "--max-dur", "--min-dur")),
                 (semantic_subtitles, ["raw.json", "--out", "o.srt"], ("--min-display",)))
        for module, base, options in cases:
            for option in options:
                for bad in ("nan", "inf", "-1", "abc"):
                    with self.subTest(module=module.__name__, option=option, bad=bad):
                        code, _, err = run_cli(module, [*base, f"{option}={bad}"])
                        self.assertEqual(code, 2)
                        self.assertIn(option, err)

    def test_remaining_number_options_refuse_nan_and_inf(self):
        cases = ((resegment, ["words.json", "--out", "o.srt"], ("--max-chars", "--soft-chars")),
                 (semantic_subtitles, ["raw.json", "--out", "o.srt"], ("--rate",)),
                 (make_vertical, ["in.mp4", "--out", "o.mp4"], ("--blur",)),
                 (mix_audio, ["v.mp4", "m.mp3", "--out", "o.mp4"], ("--music-volume", "--target-lufs")))
        for module, base, options in cases:
            for option in options:
                for bad in ("nan", "inf", "-inf", "1e3", "abc"):
                    with self.subTest(module=module.__name__, option=option, bad=bad), \
                            mock.patch.object(subprocess, "run") as run:
                        code, _, err = run_cli(module, [*base, f"{option}={bad}"])
                        self.assertEqual(code, 2)
                        self.assertIn(option, err)
                        run.assert_not_called()

    def test_no_script_takes_a_bare_float_from_the_command_line(self):
        for script in sorted(SCRIPT_DIR.glob("*.py")):
            self.assertNotIn("type=float", script.read_text(encoding="utf-8"), script.name)

    def test_extend_display_refuses_non_finite_numbers(self):
        entries = [(0.0, 0.5, "字幕")]
        for rate, shortest in ((float("nan"), 1.0), (float("inf"), 1.0), (0.0, 1.0), (5.0, float("nan")),
                               (5.0, float("inf")), (5.0, -1.0)):
            with self.subTest(rate=rate, shortest=shortest), self.assertRaises(ValueError):
                semantic_subtitles.extend_display(entries, rate, shortest)


class PageVideoMustGiveFrames(unittest.TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory()
        self.folder = Path(self.directory.name)
        self.source, self.output = self.folder / "edit-plan.json", self.folder / "review.html"
        edit_plan.save({"format": "edit-plan/1", "clips": [
            {"key": "a", "start": 0.5, "end": 1.5}, {"key": "b", "start": 2, "end": 3.5}]}, self.source)

    def tearDown(self):
        self.directory.cleanup()

    def page(self, video):
        return run_cli(plan_review, ["page", self.source, "--out", self.output, "--video", video])

    def make_video(self, seconds=4):
        video = self.folder / "v.mp4"
        subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
                        "-i", f"testsrc2=size=160x90:rate=12:duration={seconds}", str(video)], check=True)
        return video

    def assert_refused(self, code, err):
        self.assertEqual(code, plan_review.EXIT_USAGE)
        self.assertIn("抽不到任何畫面", err)
        self.assertFalse(self.output.exists(), "抽不到畫面時不可以寫出回饋頁")

    @unittest.skipUnless(HAS_FFMPEG, "需要本機 FFmpeg")
    def test_a_text_file_named_like_a_video_is_refused(self):
        fake = self.folder / "notes.mp4"
        fake.write_text("這不是影片", encoding="utf-8")
        code, out, err = self.page(fake)
        self.assert_refused(code, err)
        self.assertNotIn("0 張畫面", out)

    @unittest.skipUnless(HAS_FFMPEG, "需要本機 FFmpeg")
    def test_an_audio_only_file_is_refused(self):
        audio = self.folder / "voice.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
                        "-i", "sine=f=440:d=4", str(audio)], check=True)
        self.assert_refused(*self.page(audio)[::2])

    @unittest.skipUnless(HAS_FFMPEG, "需要本機 FFmpeg")
    def test_a_video_shorter_than_every_clip_is_refused(self):
        edit_plan.save({"format": "edit-plan/1", "clips": [
            {"key": "a", "start": 30, "end": 32}, {"key": "b", "start": 40, "end": 42}]}, self.source)
        self.assert_refused(*self.page(self.make_video(2))[::2])

    @unittest.skipUnless(HAS_FFMPEG, "需要本機 FFmpeg")
    def test_a_real_video_still_gives_one_frame_per_clip(self):
        code, out, err = self.page(self.make_video())
        self.assertEqual(code, 0, err)
        self.assertIn("2 張畫面", out)
        self.assertNotIn("[WARN]", err)

    def test_missing_ffmpeg_is_an_error_when_frames_were_asked_for(self):
        video = self.folder / "v.mp4"
        video.write_bytes(b"x")
        with mock.patch.object(plan_review, "which", return_value=None):
            code, _, err = self.page(video)
        self.assertEqual(code, plan_review.EXIT_USAGE)
        self.assertIn("找不到 ffmpeg", err)
        self.assertFalse(self.output.exists())

    def test_some_missing_frames_warn_but_the_page_is_written(self):
        video = self.folder / "v.mp4"
        video.write_bytes(b"x")
        frames = iter(["data:image/jpeg;base64,AAAA", None])
        with mock.patch.object(plan_review, "which", return_value="ffmpeg"), \
                mock.patch.object(plan_review, "grab_thumbnail", side_effect=lambda *_: next(frames)):
            code, out, err = self.page(video)
        self.assertEqual(code, 0)
        self.assertIn("1 張畫面", out)
        self.assertIn("1 段抽不到畫面", err)
        self.assertIn("b", err)
        self.assertTrue(self.output.is_file())

    def test_page_without_video_needs_no_ffmpeg(self):
        with mock.patch.object(plan_review, "which", return_value=None):
            code, out, _ = run_cli(plan_review, ["page", self.source, "--out", self.output])
        self.assertEqual(code, 0)
        self.assertIn("0 張畫面", out)
        self.assertEqual(json.loads(json.dumps(self.output.is_file())), True)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_PROCESSING_AUTOMATION_TESTS_TEST_TIME_INPUTS_PY_E600048810

test -f "{{SYNC_ROOT}}/skills/video-processing-automation/SKILL.md" && echo "video-processing-automation installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
