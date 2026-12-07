# 30-Video-Creation-Automation-Skill-安裝

> 版本：2026-07-29 三 Agent 共用版
> 用途：安裝 `video-creation-automation` 全域 skill，在「沒有現成影片」時，先以 `TOOL_EVALUATION.md` 完整評估所有可用影片工具，再從題目、腳本、設計、素材、旁白與 HTML / HyperFrames composition 開始生成影片；旁白先確認女聲或男聲，再使用對應的 Anna Su／HsiaoChen 或 YunJhe route，另含 ImageMagick、Pexels routes，不預設直式裁切。
> 成品：下載者可直接使用本文文末「內建 Skill 完整安裝內容」建立 `video-tool-evaluation` 與 `video-creation-automation` 兩個共用 Skills。

## 來源與歷史紀錄

- 初次同步日期：2026-06-04。
- 來源：使用者提供的 video specs 來源 repo。
- 來源 commit：`3bcb03f`。
- 2026-06-29 依實際重跑 HyperFrames 生成影片流程，補入離線可重現資源規則、Google Fonts / 遠端 texture 禁用、HyperFrames lint / validate / inspect / render 驗證與 sandbox Chrome route。
- 2026-07-28 新增 ImageMagick 中文字卡、免費 Pexels API 素材 manifest／下載、ElevenLabs credits TTS 與 FFmpeg BGM ducking routes；明確排除預設 vertical-short／9:16 裁切。
- 2026-07-29 旁白路由改為先確認女聲或男聲：女聲 Anna Su → HsiaoChen，男聲跳過 ElevenLabs 使用 YunJhe，macOS `say` 為最終離線備援。（此為當時紀錄，已由現行路由取代：女聲 Anna Su → HsiaoChen → Apple Shufen → `say`；男聲 YunJhe → Apple Chenghan → 停止報錯，不退到 `say`。）
- 2026-07-29 規劃階段新增必填 `TOOL_EVALUATION.md`，並升級成跨影片 Skills 共用的 53-route catalog 與 validator；所有工具都必須留下 selected／fallback／not-needed／unavailable／excluded 決定與理由，再和 `SCRIPT.md` 一起進入既有確認閘門。
- 三 Agent 共用全域 skill：`{{SYNC_ROOT}}/skills/video-creation-automation/SKILL.md`。

## 與 Video Processing Automation 的關係

`video-creation-automation` 與 `video-processing-automation` 都屬於影片工作流，但入口不同：

- `video-processing-automation`：已經有原始影片或成品影片時使用，負責剪輯、字幕、文字稿、metadata、封面與上架包。
- `video-creation-automation`：沒有現成影片時使用，負責先做腳本、設計、素材、旁白與影片 composition，再產出可渲染影片。

唯一必要差異是第一步必問：

> 你是否已經有現成影片檔要處理？

- 若有，改用 `video-processing-automation`。
- 若沒有，才繼續 `video-creation-automation`。

## 三 Agent 相容化調整

- 保留來源 repo 的三種影片規格：活動紀錄影片、教學影片、社群科普影片。
- 保留 script-first 與 design-first 的確認閘門：先產 `SCRIPT.md`，確認後產 `DESIGN.md`，再次確認後才實作。
- 將來源工具專屬入口、安裝路徑、相容性表格與 agent 包裝改寫為共用工作流與三個 Agent adapter。
- 不內嵌 API key、OAuth token、素材檔、成品影片或個人品牌資產。
- 共用核心以 HyperFrames、共用 script／CLI、Playwright／ffmpeg 與可驗證渲染契約為準；影像生成依當前 Agent 原生能力或已核准 fallback 執行。
- Pexels 只下載使用者選定的原始素材並保留來源頁／作者。旁白一律只經
  `voice-reply --voice-gender female|male`，先確認女聲或男聲，不直接呼叫
  ElevenLabs 或 Edge-TTS：女聲 Anna Su → HsiaoChen → Apple Shufen → macOS `say`；
  男聲跳過 ElevenLabs → YunJhe → Apple Chenghan → 停止報錯。機密內容用
  `voice-reply --engine say --voice-gender female|male`（只用本機聲音）。

## 前置條件

- 當前 Agent 已取得目標專案資料夾的讀寫權限；三 Agent 要各自驗證。
- 需要渲染影片時，建議準備 Node.js、ffmpeg / ffprobe。
- 若使用 HyperFrames，依 `26-HyperFrames-Skill-安裝.md` 安裝與驗證。
- 若使用 ImageMagick／Pexels adapters，先安裝 Item 34；ElevenLabs 只經由 `voice-reply`（Item 37）呼叫；
  Pexels 不需要 Python SDK，ElevenLabs SDK 由共用 runtime 提供。
- 若需要雲端 TTS、STT、生圖或 API，API key 一律只放在 `{{CODEX_HOME}}/secrets/`，不寫進 repo、LazyPack 或 Obsidian。

## 使用方式

- 「我沒有影片，幫我做一支教學影片」
- 「幫我從這個主題生成一支社群科普影片」
- 「幫我把活動照片和腳本做成活動紀錄影片」
- 「用 video-creation-automation 幫我從零做影片」
- 「用免費 Pexels API 找原比例 B-roll，先給我 manifest 選」
- 「先問我女聲或男聲，再用對應路由生成旁白」
- 「先完整評估所有影片工具，再把 TOOL_EVALUATION.md 和 SCRIPT.md 一起給我確認」

## 踩坑

- 不要跳過第一個 routing question；如果使用者已有影片，應改用 `video-processing-automation`。
- 不要跳過 `SCRIPT.md` 和 `DESIGN.md` 的使用者確認。
- 不要假設照片、logo、音樂或品牌素材存在；要先列出素材缺口。
- 不要把 Pexels 誤寫成付費 API；它免費但有 request limits。不要把
  ElevenLabs 免費 credits 誤寫成完全免費無上限。
- 不要自動新增 vertical-short 或 9:16 crop；來源素材 framing 預設保留。
- 渲染時不要依賴遠端圖片 URL、Google Fonts、favicon 或裝飾性 texture 服務；需要用的素材應放進專案既有素材路徑，或改成 CSS-only / local asset。
- HyperFrames 成品至少跑 `lint`、`validate`、`inspect`；Google Drive / 慢速媒體可加 `--timeout 30000`。
- 若 sandbox 內 Chrome 無法啟動，改用允許啟動本機瀏覽器的執行路線重跑 `validate` / `inspect`，並記錄這是環境限制，不是 composition 失敗。
- 低記憶體 Mac 上 render 優先單 worker，完成後用 `ffprobe` 驗證 MP4 影音 stream。
- 影片素材與輸出成品通常不進 git。

## 最終檢查清單

- [ ] `{{SYNC_ROOT}}/skills/video-tool-evaluation/SKILL.md` 存在。
- [ ] `{{SYNC_ROOT}}/skills/video-creation-automation/SKILL.md` 存在。
- [ ] `references/source-adaptation.md`、`references/video-types.md`、`references/gotchas.md` 存在。
- [ ] `references/optional-tools.md`、`references/planning-tool-evaluation.md` 與 creation adapter scripts 存在。
- [ ] `TOOL_EVALUATION.md` 已包含 catalog 的全部共享 route IDs（數量以 `validate_tool_evaluation.py --self-test` 為準），且通過 `video-tool-evaluation/scripts/validate_tool_evaluation.py`。
- [ ] 啟動時會先詢問是否有現成影片。
- [ ] 已有影片時會路由到 `video-processing-automation`，沒有影片時才繼續生成影片流程。
- [ ] HTML / CSS / JS 已通過 HyperFrames lint / validate / inspect；最終 MP4 已用 `ffprobe` 驗證。
- [ ] 沒有外部字型、遠端 texture、favicon 或不可重現 URL 依賴。
- [ ] 使用 Pexels 時有來源頁／作者紀錄；旁白已記錄實際使用
  `elevenlabs-file`、`edge-file`、`macos-neural` 或 `say`。`say` 只會出現在女聲路線（Shufen 缺少時退到 Meijia）；男聲不論一般或機密路線都只會是 `edge-file` 或 `macos-neural`，否則停止報錯；使用者點名 Breeze 公開聲音或 Fish Audio Drama 3 時，才會出現 `breeze-file`、`drama3-file` 或 `drama3-local-file`。用已授權的克隆聲音時另見 `breeze-file`／`voxcpm2-local-clone`。敏感內容只走離線 route。
- [ ] 沒有把 API key、OAuth token、影片素材、個人照片或成品影片寫進 repo。
- [ ] Codex、Claude、AntiGravity 重載後，都可用 `video-creation-automation` 或「沒有影片、從零做影片」相關語句觸發。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`video-tool-evaluation`、`video-creation-automation`。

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
  version: "0.3.0"
  last-updated: "2026-12-07"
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

Use exactly these columns:

```markdown
| route_id | tool_or_route | status | project_reason | boundary_and_fallback |
|---|---|---|---|---|
```

Allowed statuses:

- `selected`
- `fallback`
- `not-needed`
- `unavailable`
- `excluded`

`not-needed` is a valid result. It must explain why that route adds no value to
this project. Never leave a route pending, silently omit it, or treat
installation as authorization to use it.

Three catalog rows are optional (`OPTIONAL_ROUTE_IDS` in the validator):
`paid-seedance-kie`, `paid-magi2-kie` and `paid-google-flow`, marked 需付費、需帳號
or 需訂閱、需帳號. A missing row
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
- downloading stock assets;
- rendering or publishing;
- automatic vertical reframing, 9:16 crop, or source-media crop.

Ask only when a selected route crosses a cost, privacy, licensing, download,
upload, or material output boundary not already approved by the user/project.

## Shared Preferences

- STT formal order: Groq `whisper-large-v3-turbo` → faster-whisper
  `large-v3-turbo` → MacWhisper. whisper.cpp is explicit quick preview only.
  SenseVoice is supplementary analysis, not the timed final transcript.
- TTS first resolves female or male. Video narration runs `voice-reply --use narration`;
  plain replies drop `--use narration`. Engine order for both: `knowledge/聲音生成路由.md`.
  Sensitive content uses only local Apple voices
  (`voice-reply --engine say --voice-gender female|male`).
- Pexels requires a usable local key, quota check, source/creator tracking, and
  an approved download route.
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
| stt-faster-whisper | faster-whisper large-v3-turbo | fallback | It provides the required local formal transcript when Groq cannot be used. | Confirm the local model footprint before first download and report the fallback reason and elapsed time. |
| stt-whisper-cpp | whisper.cpp preview | not-needed | This job requires a final-quality transcript rather than an explicitly requested rapid preview. | Use only if the user asks for quick preview; never let it replace the formal local fallback silently. |
| stt-macwhisper | MacWhisper | fallback | It remains the final Whisper comparison route if Groq and faster-whisper cannot deliver usable timestamps. | Verify installed CLI entitlement and validate SRT timecodes before accepting its output. |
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
| exclude-openai-whisper | openai-whisper and OpenAI API exclusion | excluded | These routes duplicate the approved Groq and faster-whisper stack without a project benefit. | Use them only for an explicit, separately approved comparison and record the resulting cost or model download. |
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
| `route-video-creation` | Use `video-creation-automation` when no source video exists and the work starts from an idea, script, or assets; also when the user's own recorded talk, interview or story should become a styled vertical short (live-action Type 04). |
| `route-video-processing` | Use `video-processing-automation` when raw or finished video already exists and needs editing, captions, packaging, or enhancement; a live-action Type 04 only borrows its cut and transcription scripts and marks this row not-needed. |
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
| `asset-user-provided` | Existing photos, video, audio, screenshots, documents, logo, brand assets, fonts, music, and reference links. |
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
| `stt-faster-whisper` | Formal local fallback: faster-whisper `large-v3-turbo`; assess local model size, speed, and compute. |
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
| `motion-lottie` | Lottie/dotLottie when an existing animation asset or lightweight loop is appropriate. |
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
| `audio-score-generation` | An instrumental music bed when the user has none: `media-asset-kit` MiniMax Music 3 (`media_kit.py score`, Apple Silicon 32 GB+, local; three takes, keep the one with the least vocal residue) first, `code-animation-video/scripts/synth_score.py` chord bed as the licence-free fallback. Follow the person's music-options list before choosing; anything paid or credit-based needs a confirmed price. When the bed must match a measured reference style, the style file's `synth_score.py` recipe (mood, BPM, ffmpeg EQ, optional `sfx_synth.py` shaker layer) matched tempo and brightness better in the 2026-12-06 tests than single Music 3 takes, which ignored the requested BPM and swung 16–22 dB in level. |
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
| `paid-hyperframes-auto` | HyperFrames `auto` (`read`, `parts`, `place`, `run`, …): turns a talking-head clip into a plan of on-screen effects written into `index.html`. `auto read` sends the clip's audio to HeyGen for a transcript when no transcript sits beside it, and `auto run` calls the HeyGen Auto service and the cut-outs on the person's plan, so it uploads and is billed. Default `excluded`; captions and emphasis come from the local routes (`stt-groq`/`stt-faster-whisper`, `caption-hyperframes-dynamic`, hand-placed effects). `selected` only after the person explicitly approves the upload and the cost, recorded in this row. |

### Upstream HyperFrames skills not installed (account, paid or overlapping)

| route_id | Tool or decision to assess |
|---|---|
| `account-hyperframes-media-use` | Upstream HyperFrames `media-use` skill (not installed): `media-use resolve`/`generate` for the HeyGen music catalog, asset search, generated images, HeyGen voices, avatar video, HeyGen transcription and video cutouts. Needs a HeyGen sign-in (`hyperframes auth login`), spends HyperFrames credits and uploads prompts and media. Default `excluded`, since the local routes cover the job (`voice-female-route`/`voice-male-route`, `stt-groq`/`stt-faster-whisper`, `asset-background-removal`, `asset-sfx-cc0`, `hyperframes` `references/media-local.md`); `selected` only after the person explicitly approves the account, the credit cost and the upload, recorded in this row. Installing the skill is a maintainer decision, never a `skills update`. |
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

Generic reasons such as “not needed”, `TBD`, `N/A`, template slots (`<` followed
by Chinese, or by a lower-case English word with a space inside, such as
`<the price the user agreed to>`), or empty cells do not pass validation. HTML
tags without a space (`<b>`, `<br/>`, `<video>`) are fine.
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
)
ALLOWED_STATUSES = {
    "selected",
    "fallback",
    "not-needed",
    "unavailable",
    "excluded",
}
PLACEHOLDER_PATTERN = re.compile(
    # <…> counts as a template slot left as is when `<` is followed by Chinese (<為什麼…>, <使用者同意的價格…>) or
    # by a lower-case English word with a space somewhere inside (<the price the user agreed to>, <why …>).
    # Tags with no space, such as <b>, <br/> or <video>, are HTML and pass.
    r"(?:\b(?:pending|tbd|todo|n/?a|fill)\b|待定|待補|稍後|不需要$"
    r"|<\s*[\u4e00-\u9fff][^<>]*>|<[a-z]+\s[^<>]*>)",
    re.IGNORECASE,
)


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
        if len(tool) < 2 or PLACEHOLDER_PATTERN.search(tool):
            errors.append(
                f"Line {line_number} `{route_id}` needs a concrete tool/route."
            )
        if len(reason) < 12 or PLACEHOLDER_PATTERN.search(reason):
            errors.append(
                f"Line {line_number} `{route_id}` needs a project-specific reason."
            )
        if len(boundary) < 12 or PLACEHOLDER_PATTERN.search(boundary):
            errors.append(
                f"Line {line_number} `{route_id}` needs boundary/fallback details."
            )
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
        print(
            "Self-test passed: "
            f"{len(rows)}/{len(REQUIRED_ROUTE_IDS)} routes assessed; "
            "incomplete catalog rejected; optional rows may be missing but are checked when present; "
            "malformed optional rows (cells, backticks, case) and <…> template slots rejected; HTML tags allowed."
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

# ---- video-creation-automation ----
mkdir -p "{{SYNC_ROOT}}/skills/video-creation-automation"
# video-creation-automation/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-creation-automation/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/video-creation-automation/SKILL.md" <<'AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_SKILL_MD_0E95F5A366'
---
name: video-creation-automation
description: "從零開始做影片，或把自己錄的口播做成直式風格短片時使用：選型、訪談、寫 SCRIPT.md 與 DESIGN.md、算圖、打包。"
metadata:
  short-description: Create videos from scratch when no video exists
---

# Video Creation Automation

Use this skill when the user wants to make a video but does not yet have a
source video file. It is the sibling workflow to `video-processing-automation`.

The only required entry difference is the first routing question:

> Do you already have an existing video file to process?

- If yes, use `video-processing-automation` instead. That skill processes raw or existing
  video into subtitles, transcript, metadata, cover, and final upload package.
- If no, continue here. This skill creates the video from idea, script, design,
assets, narration, HTML composition, and render plan.

Optional local/provider adapters add ImageMagick title cards, Pexels stock
assets, the shared Groq-first STT route, and FFmpeg BGM ducking. Narration
first resolves a female/male gate, then uses the shared conditional TTS route. These tools
expand tool choice without introducing automatic 9:16 cropping; the only vertical
type, Type 04 (mobile short), is chosen only when the user asks for a phone or
vertical-platform video, whether it promotes something or gets an idea across.

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。
- 例外：Type 04 手機短片指名了風格 A／B／C 時，整支照該風格檔，不套個人風格（見 `references/short-video-styles.md`〈怎麼選〉）。

## Output Contract

In a standard four-box project that has `100_Todo/`, use the project structure
as the source of truth:

- Draft composition and process files go in
  `100_Todo/drafts/<video-project-name>/`.
- Final video packages go directly in
  `100_Todo/projects/<video-project-name>/`.
- Inside that final package, keep source media and final deliverables as
  `00_Source_Media/` and `01_Final_Output/` when the project needs cleaned media
  and rendered outputs. Do not put these folders at the project root.
- Do not create project-root `assets/`, `renders/`, or `output/` folders when
  those `100_Todo/` routes exist.

Inside the draft folder, produce or prepare:

- `TOOL_EVALUATION.md` - mandatory full-catalog assessment of every available
  planning, asset, narration, STT, editing, composition, audio, subtitle,
  verification, and packaging route. Every route must be marked selected,
  fallback, not-needed, unavailable, or excluded with a reason.
- `SCRIPT.md` - narration, captions, beat list, scene purpose, and asset needs.
- `DESIGN.md` - type, aspect ratio, visual system, fonts, colors, layout,
  animation rhythm, audio rules, and render constraints.
- `STORYBOARD.md` - optional for short videos, required for longer or complex
  videos.
- `index.html` or a HyperFrames composition entrypoint.
- `assets/` or another local subfolder under the draft folder for images,
  audio, fonts, generated files, and downloaded materials.

## Workflow

0. Route first (confirm from the user's words; ask only when they leave it open):
   - the user's own recording of a talk, interview or personal story that should
     become a styled vertical short (Reels, Shorts, phone promo or knowledge
     short) stays here: it is a live-action Type 04, borrowing only the cut and
     transcription scripts from `video-processing-automation`;
   - otherwise, when a finished video exists that needs editing or packaging,
     stop this workflow and use `video-processing-automation`;
   - screen recordings, product demos or clips that will be placed inside a new
     film are source material and stay here.
1. Read references:
   - read `references/source-adaptation.md`;
   - read `references/video-types.md`, then `references/type-defaults.md` for
     the chosen type;
   - read `references/gotchas.md`.
   - for Type 04, read `references/short-video-styles.md` and the chosen style
     file, then apply it end to end, colours, fonts and captions included,
     without the personal style file; fill only its brand fields from the
     user's brand settings. When the user named no style, follow the personal
     style file's short-video setting; ask once which style only when there is
     no such file.
   - for research or data-driven claims, read `references/research-evidence.md` and carry the evidence table into SCRIPT before approval.
   - invoke the shared `video-tool-evaluation` skill and read its
     `references/tool-catalog.md`;
   - read `references/optional-tools.md` during planning, even when no optional
     tool was requested.
2. Choose a provisional video type, then confirm it with the first round of step 3:
   - Type 01: event recap, 60-180 seconds, narration + big title cards + BGM;
   - Type 02: teaching video, 3-8 minutes, SOIL-style explanation + animation
     + TTS;
   - Type 03: social science/popular knowledge video, 2-3 minutes, strong hook
     + varied layouts + visual evidence;
   - Type 04: mobile short, 15-60 seconds, vertical; promotes a product, course
     or service, or gets one idea across; one audience + one stuck moment +
     proof from real material or sourced evidence only; it adds three gates (angle menu, asset map,
     candidate frames) described in `references/type-defaults.md`〈Type 04〉.
3. Interview for missing inputs:
   - topic and target audience;
   - preferred length and aspect ratio;
   - material state: user photos, screenshots, documents, links, generated
     images, stock photos, or no assets yet;
   - 素材裡有沒有個資或授權受限的東西：學生或孩子的照片、看得出是誰的人臉與
     肖像、名單、成績、學生作品，或來源不明、不確定能不能公開的圖片與音樂。
     有的話先問清楚取得了哪些同意、可以在哪裡播（只在課堂、校內，還是公開
     上網）；
   - 只要可以在瀏覽器看的預覽（`index.html`），還是要算成 MP4（Type 04 不問，成品就是 MP4）；
   - 使用者沒說成品放哪個專案、目前的資料夾又和這支片無關時，問要放哪個專案；
   - voiceover preference: human recording or the shared TTS route;
   - for TTS, ask female or male unless the user already specified it;
   - brand or style constraints.
   - Type 04：每一輪最多六題，接著交切角選單，使用者選定一個切角才往下（
     `references/type-defaults.md`〈Type 04〉關卡一）。
4. Create and validate `TOOL_EVALUATION.md`:
   - assess every required route ID from the shared
     `video-tool-evaluation/references/tool-catalog.md`; never silently omit a
     tool because it looks unnecessary;
   - mark each route `selected`, `fallback`, `not-needed`, `unavailable`, or
     `excluded`, and state the project-specific reason;
   - record availability, cost, cloud/privacy boundary, credential or
     installation need, attribution duty, framing impact, and fallback where
     relevant;
   - planning may run read-only availability checks, but must not install
     tools, spend paid credits, upload private material, download assets, or
     render;
   - run
     `video-tool-evaluation/scripts/validate_tool_evaluation.py TOOL_EVALUATION.md`;
     fix every missing route or pending decision before continuing.
5. Create `SCRIPT.md` and stop for confirmation:
   - a script draft may be discussed in chat earlier, but `SCRIPT.md` is
     written and put up for approval only after step 4's
     `TOOL_EVALUATION.md` passes validation;
   - write narration, captions, scene beats, asset list, and timing;
   - summarize the recommended toolchain and link to `TOOL_EVALUATION.md`;
   - follow the type's section shares and narration copy rules in
     `references/type-defaults.md` (Type 03: label every page L1–L6);
   - keep captions concise and single-line where possible;
   - Type 04：同時交素材對應表（每一幕用哪個真實素材、缺的要怎麼補），
     評價、成果、人數、功能沒有素材就不寫（關卡二）；
   - do not start coding, TTS, asset generation, or rendering before the user
     confirms the script and tool evaluation.
6. Create `DESIGN.md` and stop for confirmation:
   - define visual system, layout, typography, palette, transitions, motion,
     subtitle placement, render size, and accessibility checks, starting from
     the type defaults in `references/type-defaults.md`;
   - list every departure from those defaults in a section「與類型預設不同的
     地方」(what changed and why); anything not listed follows the defaults;
   - carry forward only the selected and fallback routes from the approved tool
     evaluation;
   - do not start implementation until the user approves the design.
7. Build the composition:
   - Type 04：做整支之前，先交編號的候選畫面總覽圖讓使用者勾選，沒選到的不
     做（關卡三）；
   - create or adapt `index.html` / HyperFrames composition;
   - keep media local under the draft folder, usually `assets/`;
   - if using generated images, use `image-generator` with the active Agent
     adapter or a user-approved shared image workflow;
   - if using external photos, download local copies and record attribution
     notes when required.
   - use the Pexels adapter only with a local API key and an approved asset
     route; keep the downloaded source framing unless the design explicitly
     calls for a change.
   - 中文字型與數學公式也要放本機，播放時不連任何 CDN：照
     `references/gotchas.md`〈Assets〉的本機字型與 KaTeX 兩條。
8. Prepare narration/audio:
   - generate or import narration according to the approved route;
   - unless the user supplies a human recording, do not run TTS until voice
     gender is known;
   - run `voice-reply --use narration --voice-gender female|male --out ...`
     (engine order: `knowledge/聲音生成路由.md`);
   - with no narrator engine left the male route stops, and it
     stops with an error if neither works;
   - use `voice-reply --engine say --voice-gender female|male ...` for content
     that must remain offline (the gender is required; only an explicit
     `--say-voice` runs without it);
   - align captions and beat durations;
   - use ffmpeg for muxing, audio fades, and optional BGM ducking when needed.
9. Render or hand off:
   - render with the project-approved toolchain, such as HyperFrames,
     Playwright capture + ffmpeg, or another local renderer;
   - Playwright 擷取用共用腳本 `scripts/record_html.py`（以
     `python-tools-python` 執行；假時鐘逐格推進＋動畫對時＋截圖，再由 ffmpeg
     編成固定幀率的 H.264／`yuv420p`，同一頁每次錄出來都一樣）。用法、限制
     （`<video>` 與不靠計時器驅動的畫面不一定跟得上、WebGL 重的頁面很慢）見
     `references/gotchas.md`〈Playwright 擷取〉；
   - 訪談時使用者說只要預覽的，交 `index.html` 預覽就停在這裡，不錄製也不
     算圖；之後要 MP4 再接著做；
   - verify output duration, audio presence, subtitle readability, and first /
     last frames；另跑 Verification 的編碼與 `pix_fmt` 檢查；
   - 第一版預覽之後的修改照 `references/gotchas.md`〈修改回合〉：一輪只動一層，
     每輪回報版本、做了哪些決定、還要使用者選什麼；
   - 畫面有算式、數字推導、幾何圖或函數圖（Type 02 幾乎都有）：用這一版的
     截圖逐頁做數學檢查並記錄，見 Verification 的數學那一條；沒通過就不交付。
10. Package final output:
   - place video, captions, transcript, cover prompt/image, metadata, and notes
     in `100_Todo/projects/<video-project-name>/` when the project has
     `100_Todo/`, otherwise in the smallest project-appropriate final package
     folder;
   - retain the final `TOOL_EVALUATION.md` so the actual provider/engine and
     fallback can be compared with the plan;
   - 交付說明一律寫一段「AI 參與」：旁白實際用的引擎（`voice-reply` 回報的
     引擎，或註明真人錄音）、哪些畫面是生成圖片或生成影片、音樂是 AI 生成、
     授權曲庫還是自備，以及 AI 處理過的步驟（去背、轉字幕）；沒用到的項目寫「無」。這段適用每一支要交出去的影片，
     不限於 tool catalog 裡 H3 或 Music 那幾列；對外發布時把同樣內容放進
     影片說明欄；
   - if the user wants upload packaging after the render, then hand off to
     `video-processing-automation` for subtitle cleanup, metadata, cover, and upload
     package refinement.

## Guardrails

- Never skip `SCRIPT.md` and `DESIGN.md` approval before implementation.
- Never skip, shorten, or silently infer the mandatory full-catalog
  `TOOL_EVALUATION.md`. A `not-needed` or `excluded` decision is valid only
  when it includes a project-specific reason.
- Do not assume assets exist. Ask and list asset gaps first.
- Do not upload private materials to cloud services without user approval.
- Do not write API keys, tokens, OAuth files, or credentials into the project,
  LazyPack, Obsidian notes, or logs.
- The user's standing preference approves the selected female or male route for
  ordinary, non-sensitive narration. Ask again before sending sensitive/private
  text or starting an unexpectedly large paid batch. Pexels is free but still
  requires a local key, source tracking, and an approved asset route.
- Do not introduce vertical reframing or crop source media unless the user
  explicitly requests it. Type 04 is 9:16 only because the user asked for a
  phone or vertical-platform short; otherwise ask. Inside Type 04, punching into a
  landscape screen recording to show the action is part of that request (no
  stretching, noted in the asset map); cropping photos or people still needs a
  separate yes. For a live-action Type 04, one yes in the shooting checklist
  covers punch-ins, moving the frame and background removal on the user's own
  footage for the whole film; when the footage is already recorded, ask for
  that yes in the first round.
- Type 04：不編造評價、成果、購買人數或產品功能，傳達知識時也不編造數據或
  引用；不放無關或冒充真實的圖庫畫面、假介面（風格檔允許的情境空景可以用，但
  不能當證據）；缺證據時提出可以實際拍或錄的替代畫面。
- Keep `video-processing-automation` as the route for existing video processing. This
  skill is for creating the video itself when no video exists yet.

## Agent Execution Notes

- Shared steps: all three Agents use the same routing question, complete tool
  catalog, validator, approval gates, TOOL_EVALUATION/SCRIPT/DESIGN contracts,
  project folders, render inputs, and final checks.
- Codex adapter: use available native image, browser, terminal, and HyperFrames
  tools while honoring sandbox permissions.
- Claude adapter: use available native tools and the same shared scripts/CLI;
  route image generation through `image-generator`.
- AntiGravity adapter: use available native tools and the same shared scripts/CLI;
  route image generation through `image-generator`.
- Fallback：HyperFrames、共用的 `scripts/record_html.py`（Playwright 逐格
  擷取＋ffmpeg，三個 Agent 都用 `python-tools-python` 執行，見
  `references/gotchas.md`〈Playwright 擷取〉），以及核准的生圖或 TTS 路線，
  都要產出同樣的交付物。
- Verification: apply identical lint, render, ffprobe, audio, caption, first/last
  frame, and package checks.

## Verification

- Global skill package exists at `{{SYNC_ROOT}}/skills/video-creation-automation`.
- `video-processing-automation` remains installed for existing-video workflows.
- `TOOL_EVALUATION.md` contains every shared required route ID and passes
  `video-tool-evaluation/scripts/validate_tool_evaluation.py` before
  `SCRIPT.md` approval.
- `SCRIPT.md` and `DESIGN.md` are present before any implementation output.
- Referenced local assets exist before rendering.
- Rendered video has audio, readable captions, correct duration, and no
  accidental click overlay in frame 0.
- 成品 MP4 必須是 H.264 視訊＋AAC 音訊，而且 `pix_fmt` 是 `yuv420p`。
  `yuv444p`（profile 會顯示 `High 4:4:4 Predictive`）在 Mac 的 QuickTime
  開不起來。檢查指令：

  ```bash
  ffprobe -v error -show_entries stream=codec_type,codec_name,profile,pix_fmt \
    -of compact=p=0 "01_Final_Output/<影片名>.mp4"
  ```

  要看到視訊列 `codec_name=h264` 與 `pix_fmt=yuv420p`、音訊列
  `codec_name=aac`。不符就重新編碼（`-c:v libx264 -pix_fmt yuv420p -c:a aac
  -movflags +faststart`），再檢查一次並用 QuickTime 實際打開。
- 交付說明有「AI 參與」一段：旁白引擎、生成圖片／影片、音樂來源。
- 有人聲的檔案（預覽也算）傳給使用者前，照 `voice-reply`〈Verify Before Delivery〉跑完驗證，`RESULT PASS` 才傳；交付說明附它的 RESULT 行與要人聽的句子。真人錄音不帶 `--engine`，指令照 `references/type-defaults.md`〈真人出鏡版〉「工具評估與驗證」。
- 數學正確性（必過；畫面有算式、數字推導、幾何圖或函數圖時，Type 02 幾乎
  都有）：在草稿資料夾跑

  ```bash
  S="{{SYNC_ROOT}}/skills/code-animation-video/scripts"
  python3 "$S/math_check.py" init --project <草稿資料夾> --out <草稿資料夾>/checks/math_check.json
  # 逐頁看渲染後的畫面，每個有數學的頁各填一筆（file 填 index.html）
  python3 "$S/math_check.py" stamp <草稿資料夾>/checks/math_check.json --project <草稿資料夾>
  python3 "$S/math_check.py" verify <草稿資料夾>/checks/math_check.json --project <草稿資料夾>
  ```

  `verify` 要印 `RESULT PASS`，最後一行抄進交付說明。五個欄位（算式排版、
  數字重算、圖形條件、函數圖、刪節號與負號）的意思見
  `code-animation-video/references/math-visuals.md`〈交片前的數學檢查〉。
  沒裝 `code-animation-video` 時，照同一份五欄逐頁寫成表格放進交付說明，並註明
  「未經腳本檢查」。
- `DESIGN.md` 有「與類型預設不同的地方」一節（沒有不同就寫「無」）。
- Type 04：切角是使用者選定的；素材對應表裡每一則評價、數字與功能都對得到
  使用者給的素材；成片只用了使用者勾選的候選畫面；片尾每一項都查得到出處。
- 個資與肖像授權：逐一看過畫面裡的人臉、名牌、名單、成績與學生作品。沒有取得
  當事人同意（未成年要監護人同意）的肖像，改用場景、手部或背影畫面，或做模糊、
  馬賽克等去識別化；檔案多、或不想讓 AI 讀到原始資料時，先用 `deid`（在本機把
  個資換成代號）或 `data-review-bridge`（批次判斷照片影片能不能公開）處理。
  交付說明寫明哪些畫面已確認授權、哪些做了去識別化。
- Scan the package for old tool names or old agent-specific paths before
  syncing.
- When optional adapters are used, verify `magick`, the selected provider SDK,
  asset attribution, audio streams, and the preserved source aspect ratio.
AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_SKILL_MD_0E95F5A366

# video-creation-automation/references/gotchas.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-creation-automation/references/gotchas.md")"
cat > "{{SYNC_ROOT}}/skills/video-creation-automation/references/gotchas.md" <<'AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_GOTCHAS_MD_DE4E8B5CD6'
# Gotchas

Read before implementing any generated video.

## Approval Gates

- Always write `SCRIPT.md` first and show it to the user.
- Always write `DESIGN.md` after script approval and show it to the user.
- Do not generate TTS, code, assets, or renders until both are approved.

給使用者看 `SCRIPT.md` 時，連同下面四題一起請他檢查（腳本審查）：

- 每一幕是不是只講一件事？一幕塞了兩個主張就拆成兩幕。
- 旁白有沒有在補畫面沒說的東西？只是把畫面上的字照念一遍就改寫。
- 字幕每一拍有沒有壓在約 25 字內（見〈Captions〉）？（Type 04 直式改問：有沒有壓在約 11 字內？）
- 數字、引用和圖片都標了出處嗎？查不到出處的先標「待確認」，不要當定論寫。

給使用者看 `DESIGN.md` 與第一版預覽時，連同下面四題一起請他檢查（視覺審查）：

- 圖表照實際播放的尺寸看，字、刻度和圖例都讀得清楚嗎？
- 文字和背景的對比夠嗎？淺底淺字、深底深字就換色。
- 每一段動畫是在幫觀眾看懂，還是只是裝飾？只為了好看就拿掉或減弱。
- 用 16:9 投影或全螢幕播放時，最小的字在教室後排也看得到嗎？（Type 04 改問：照手機上的實際大小看，最小的字讀得到嗎？）

（這八題改寫自 NTCU 工作坊的課堂操作卡。）

### 修改回合（第一版預覽之後，各類型都適用；預覽前就改需求時也照同一順序，從受影響的最上層改起）

- 一輪只動一層，由上往下：① 受眾與腳本 ② 分鏡與畫面選擇 ③ 視覺風格與動態 ④ 局部細節與文字減量 ⑤ 開場、停留秒數、聲音與卡點。上面那層還在改，就先不碰下面的層；改到上層時，下層已經調好的地方要重新看過。
- 每輪回報三件事：現在是第幾版、這輪替使用者做了哪些決定、還有什麼要他選。
- 使用者指出「哪個物件＋怎麼動＋多少」（常附截圖，例如「標題往上 40 px」「這張停久一點」），就只改那一處，回報時列出改完要看哪幾個時間點或畫面。
- 使用者只描述看到的現象（「開頭的字一直在抖」）時，自己查出原因修掉，回報找到了哪幾個原因；不要反問他技術上為什麼。
- 使用者說「有點太 X」時，做原版和新版之間的中間值，列一張表說明哪幾幕改、哪幾幕維持原樣，不整支重做。
- 「久一點」「快一點」沒有刻度：請他指一段已經滿意的片段當尺，或直接提出具體秒數讓他選。
- 每一幕用名字溝通；使用者說「第二張」「後面那個」時，先確認是哪一幕再改。
- 使用者放寬設計（「可以不照我原本的樣子，但要保留 X」）時，守住 X，其餘可以重新設計。

## Captions

- Keep captions single-line when possible.
- Use no more than about 25 Chinese characters per caption beat.
- Split long narration into multiple beats instead of wrapping subtitles.

## Assets

- Do not assume photos, logo, music, or brand assets exist.
- Download external images into `assets/` under the draft folder; do not rely
  on remote URLs at render time. This is allowed inside
  `100_Todo/drafts/<video-id>/`; do not create a project-root `assets/`
  folder.
- Do not rely on remote decorative textures, Google Fonts links, favicon
  requests, or other external render-time URLs. Prefer local assets, built-in
  HyperFrames font handling, or CSS-only textures so a downloaded repo renders
  the same way offline.
- 中文字型放進草稿資料夾的 `assets/fonts/`，用 `@font-face` 指過去，不靠系統
  字型名稱，也不連 Google Fonts。預設用 Noto Sans TC（SIL OFL 1.1）：從官方
  `google/fonts` repo 的 `ofl/notosanstc/` 取 `NotoSansTC[wght].ttf`（可變字重，
  約 12 MB，存成 `NotoSansTC-VF.ttf`）和同資料夾的 `OFL.txt`，兩個一起放。
  `code-animation-video/scripts/fetch_fonts.py <草稿資料夾> --noto --no-latin`
  可代為放好（它也會放 Noto Serif TC 與一份源石黑體粗體，同樣是 OFL；需要等寬字 DM Mono 時不要加 `--no-latin`）。字型來源與授權記進
  素材清單。

  ```css
  @font-face {
    font-family: "Noto Sans TC";
    src: url("assets/fonts/NotoSansTC-VF.ttf") format("truetype");
    font-weight: 100 900;
  }
  ```

- 有數學公式時 KaTeX 也放本機，不用 CDN 的 `<link>`／`<script>`：離線播放或
  算圖時公式會整段變回原始碼。在 `$AGENT_DATA_HOME/project-runtimes/<專案名>/`
  下跑 `npm pack katex@latest` 並解開，把 `package/dist/` 的 `katex.min.css`、
  `katex.min.js`、`contrib/auto-render.min.js` 和整個 `fonts/` 資料夾複製到
  `assets/vendor/katex/`。CSS 用相對路徑找 `fonts/`，漏掉就變方框。KaTeX 是
  MIT 授權。頁面要等公式排版完才開始播放。
- 交付前確認 HTML 播放時不連外：用 `grep -nE 'https?://' index.html` 找出所有
  外部網址，逐一換成本機檔案（純文字連結與授權說明可以留）。
- Record attribution or source notes when needed.
- 卡通、Q 版或插畫角色要去背時，不用 `npx hyperframes remove-background`（人像模型，會吃掉物件、讓臉變半透明）；生圖時就指定整面單色底，按底色做顏色去背，做法見 `hyperframes/references/remove-background.md`〈Cartoons and leftovers（本機）〉。使用者給了角色圖時，動作圖從那張圖生成，維持同一個角色。
- Avoid private or sensitive media uploads unless the user explicitly approves.
- Pexels downloads are optional provider assets. Keep the source page, creator,
  and license/attribution note alongside the downloaded file.
- Do not use a stock-media download as permission to crop, reframe, or force it
  into 9:16.

## Playwright And Node

- 大型影音中間檔（4K 代理檔、剪好的長片段）放 `$AGENT_DATA_HOME/project-runtimes/<專案名>/`，成品才放回專案資料夾：放在 Drive 上同步很慢，也可能同步到一半就被讀走。
- `node_modules/`、Playwright 套件與建置快取不裝在 Google Drive（大量小檔案
  同步很慢又容易壞），也不放 macOS 的 `$TMPDIR`（重開機就被清掉，下次得重裝）。
  一律放共用資料區 `$AGENT_DATA_HOME/project-runtimes/<專案名>/`
  （`$AGENT_DATA_HOME` 預設 `~/.local/share/agent-tools/`），例如
  `npm install --prefix "$AGENT_DATA_HOME/project-runtimes/<專案名>/node" playwright`，
  執行 `.cjs` 錄製腳本時加
  `NODE_PATH="$AGENT_DATA_HOME/project-runtimes/<專案名>/node/node_modules"`
  （ESM 的 `import` 不看 `NODE_PATH`，所以腳本用 CommonJS）。
- For this user's Social Cards exception, `social-cards/node_modules/` is
  intentionally portable and should not be deleted.

## Playwright 擷取

`compose-playwright-ffmpeg` 用共用腳本 `scripts/record_html.py`，一律以
`python-tools-python` 執行（`playwright` 裝在共用 Python runtime，不用 npm）。
能逐格 seek 的畫面仍優先走 HyperFrames；選了這條路就直接用這支腳本，不再每個
專案自己寫錄製腳本。

```bash
python-tools-python "{{SYNC_ROOT}}/skills/video-creation-automation/scripts/record_html.py" \
  "<專案>/index.html?render=true" --duration <旁白秒數＋1> \
  --out "<專案>/capture.mp4" [--fps 30] [--width 1920 --height 1080] \
  [--audio narration.mp3] [--wait-selector "#stage"]
```

- **怎麼做到固定幀率、可重現**：不用 `recordVideo` 即時錄影（機器一忙就掉幀）。
  腳本在載入前裝好 Playwright 假時鐘並停住，頁面的 `setTimeout`、
  `setInterval`、`requestAnimationFrame`、`Date`、`performance` 只在腳本推進時
  前進；每一格推進 1000/fps 毫秒，把所有 CSS／Web Animations 暫停並設到該格
  時間，再截一張 PNG，最後由 ffmpeg 編成 H.264＋`yuv420p`＋`+faststart`。
  有 `--audio` 時轉 AAC 並加 `-shortest`。同一頁錄兩次，解碼畫面與 MP4 檔案
  都逐位元相同（測試：`python-tools-python -m unittest discover -s tests`）。
- 載入時就有的動畫從第 0 格起算；計時器中途觸發的動畫從第一次被看到的那一格
  起算，最多晚一格。頁面自己暫停的動畫不接管。Chromium 以
  `--disable-threaded-animation` 啟動，動畫在主執行緒計算，否則第 0 格會停在
  合成器即時跑過的位置。
- 頁面支援 `?render=true`：完全隱藏點擊播放遮罩、等 `document.fonts.ready`
  （有公式再等 KaTeX 排版）後自動播放，腳本不做任何點擊。檔案路徑後面可直接
  帶 `?query`，也可給完整的 `file://` 網址；不接受 http(s) 網址。
- 寬高必須是偶數（`yuv420p` 的限制）；錄影秒數＝旁白總長再加約 1 秒。
- 瀏覽器用 Playwright 的無頭 Chromium。找不到時腳本會停下來，印出
  `python-tools-python -m playwright install chromium-headless-shell` 讓使用者
  自己決定，不自動下載；用系統 `python3` 執行會提示改用 `python-tools-python`。
- **限制**：`<video>` 播放與不靠計時器或 rAF 驅動的畫面（例如 Web Worker、
  OffscreenCanvas 自己跑的動畫）不受假時鐘控制，可能不會跟著格數走，錄完要
  抽看；WebGL 很重的頁面每格截圖都慢，先錄幾秒估時間。每格 PNG 先放系統暫存
  資料夾，畫面越複雜檔案越大，長片要留意磁碟空間。
- 轉完照 SKILL〈Verification〉跑 ffprobe，並抽看開頭、結尾與幾個轉場，確認
  動畫有跟上、沒有殘留遮罩。

## FFmpeg

- When muxing captured video with generated narration, map streams explicitly:
  `-map 0:v:0 -map 1:a:0`.
- Use `afade` with `st=<seconds>` for time-based fades, not sample-based `ss`.
- Verify audio is present in the final MP4.
- For background music under speech, use the processing skill's
  `mix_audio.py`; its default route ducks music and copies the video stream
  without changing framing.

## Narration, Real Recordings And Music

- 旁白一句一句依序產生（`voice-reply`、`narrate_lines.py`），不要平行送，也不要讓多個子代理同時打 Edge-TTS：服務會斷線或回傳不完整的音檔。

- Place audio parts by measured speech, not by file edges. Measure where speech
  starts and ends inside each narration and recording file, then position the
  parts with fixed gaps (for example title to first word 0.5 s, narration to
  recording 0.55 s, section to section 1.3 s). Leftover silence differs per
  file, so equal file-edge gaps still sound uneven. Re-measure after every edit.
- When detecting pauses, merge silent runs separated by less than about 40 ms.
  Splice fades and small clicks otherwise split one long pause into two short
  ones that slip past the pause cap.
- Apply the narration's pause cap inside real recordings too, and remap their
  caption timestamps through the same cut map.
- Equal integrated LUFS is not equal perceived loudness when narration
  alternates with real recordings. Compare the level of speaking frames only:
  quiet phone recordings boosted by 7–13 dB sound louder and fuller at the same
  LUFS. Match every part's speaking level, and let the user pick the offset from
  two or three short samples (one tested preference: recordings 2 dB under the
  narration).
- Never lengthen a pause by inserting digital silence between two words. It
  clips the tail of the first word and removes breath and room tone, which turns
  into an audible dropout once music sits underneath. Cut inside an existing
  natural pause instead, or leave the pause alone.
- Settle the music's ducking shape from short samples before the full mix. A
  listener may find music that swells between sentences abrupt and prefer one
  constant level under speech (about 20–26 dB below the voice), music from the
  first frame, and a short end fade of about one second.
- When a real recording already carries its own music (a recitation with
  accompaniment, for example), do not fade the bed out early: that leaves a
  hole. Crossfade the bed with the recording's music at the clip edges (about
  0.4 s). The spectral flatness of the quietest frames separates them: about
  0.003 with accompaniment against 0.01–0.05 for speech-only recordings in one
  test.

## Cloned Narration

- Generate the whole narration in one take; sentences regenerated on their own
  drift in pitch and timbre. If the engine swallows the last syllable, append a
  short pad sentence and cut it after generation. For Breeze Blue clones,
  `voice-reply --breeze-speaker-boost` keeps takes closer to the sample.
- Fix mispronunciations with homophones in the TTS input only; captions keep
  the correct text.
- To replace a word or phrase, splice it from another take at a natural pause
  or a plosive closure and match the speaking level. Pitch-shifting or
  time-stretching the clone was rejected by ear in testing even when the
  measured numbers looked right, and stretching makes an already low segment
  more noticeable.
- To shorten the narration, cut whole phrases at existing pauses instead of
  regenerating, then check every joint with two STT engines.

## Paid Cloud TTS

- Use `voice-reply --use narration` as the normal entrypoint (engine order in
  `knowledge/聲音生成路由.md`). Reaching ElevenLabs stops with exit 3 and the
  user chooses before anything is charged.
- There is no separate ElevenLabs adapter any more; do not call ElevenLabs
  directly or look for a `--confirm-cloud` flag.
- Never clone or imitate a voice without the speaker's authorization.

## HyperFrames Rendering

- Run `npx --yes hyperframes@latest lint`, then `check` before render
  (`validate` and `inspect` are deprecated aliases of `check`). Record the
  version the render log prints. If media loads from Google Drive or a slow local folder, use
  longer timeouts such as `--timeout 30000`.
- If headless Chrome fails inside the Codex sandbox but `hyperframes browser
  ensure` finds system Chrome, rerun check/render with an execution
  route that can launch the local browser. This is an environment issue, not a
  composition syntax issue, when lint already passes.
- On low-memory Macs, HyperFrames may activate low-memory profile and pin
  rendering to one worker. Treat this as an expected slow path; do not force
  extra workers unless the machine has enough free RAM.
- After render, verify with `ffprobe` that the MP4 has both a video stream and
  an audio stream, and that the duration matches the composition/narration
  length.
- Before running `hyperframes snapshot`, read the `verify-hyperframes` row in
  the `video-tool-evaluation` tool catalog. Older CLI versions sent frames to
  Gemini whenever `GEMINI_API_KEY` was set; current upstream sends them only
  with `--describe`. Either way, unset `GEMINI_API_KEY` / `GOOGLE_API_KEY` and
  pass `--describe false`.
- 用程式產生 `index.html` 時，元素 id 依元件加前綴、產生後掃重複：重複的 id 會讓動畫套錯對象，`lint` 與 `check` 都不報（`hyperframes/SKILL.md`〈Keep it editable〉的本機條）。

## HTML Playback

- If a browser preview needs a click-to-play overlay, hide it fully in render
  mode so frame 0 is clean.
- Freeze the final frame intentionally; do not leave a half-transition state.

## Python

- Write paths relative to the script file or project root explicitly. Do not
  rely on whichever cwd happens to run the command.
- Use UTF-8 for all generated files.
AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_GOTCHAS_MD_DE4E8B5CD6

# video-creation-automation/references/optional-tools.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-creation-automation/references/optional-tools.md")"
cat > "{{SYNC_ROOT}}/skills/video-creation-automation/references/optional-tools.md" <<'AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_OPTIONAL_TOOLS_MD_8D7A91A409'
# Optional Creation Tools

Planning must evaluate every route in `video-tool-evaluation/references/tool-catalog.md`, even when
most routes will be marked not-needed or excluded. After approval, use only the
tools selected in `TOOL_EVALUATION.md`, `SCRIPT.md`, and `DESIGN.md`. These
adapters expand execution choices; they do not add a vertical-short preset or
crop source media.

## Tool Matrix

| Need | Default / local route | Optional route | Boundary |
|---|---|---|---|
| Title card | CSS / HyperFrames | ImageMagick `make_title_card.py` | Local, deterministic |
| Narration | `voice-reply --use narration`: ask female/male first (engine order in `knowledge/聲音生成路由.md`) | Human recording | Breeze Blue, ElevenLabs and Edge are cloud; `--engine say` is offline |
| Stock photo/video | User-provided or generated asset | Pexels `pexels_media.py` | Free API key with rate limits; retain source page and attribution |
| Music mixing | FFmpeg | Processing skill `mix_audio.py` | Preserves video stream and aspect ratio |
| Speech transcript | Groq Whisper through `transcribe_preferred.py` | faster-whisper fallback; whisper.cpp only for explicit preview | Cloud route requires prior approval; MacWhisper is last |

## ImageMagick Title Card

```bash
python3 "{{SYNC_ROOT}}/skills/video-creation-automation/scripts/make_title_card.py" \
  "主標題" \
  --subtitle "補充說明" \
  --out "100_Todo/drafts/<video-project-name>/assets/title-card.png"
```

Pass `--font /path/to/font.ttf` when automatic CJK font detection cannot find a
suitable font.

## Narration Route

Use the shared entrypoint unless the user provides a human recording:

```bash
voice-reply \
  --voice-gender female \
  --file "100_Todo/drafts/<video-project-name>/narration.txt" \
  --out "100_Todo/drafts/<video-project-name>/assets/narration.mp3"
```

Ask female or male before running the command unless the user already supplied
the gender. Add `--use narration` for video narration (engine order: `knowledge/聲音生成路由.md`). When narration must remain offline, add `--engine say` to the same
`--voice-gender` command; it then uses the on-device neural voice of that gender. Confirm again
before sensitive content or an unexpectedly large paid batch.

Do not clone or imitate a voice without the speaker's authorization; a consented
cloned voice goes through `voice-reply --breeze-profile <name>`. Do not call
ElevenLabs or Edge-TTS directly: `voice-reply` is the only narration entrypoint.

## Speech Transcript Route

Use the processing skill's shared router when narration or imported speech
needs timestamps:

```bash
python-tools-python \
  "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_preferred.py" \
  "100_Todo/drafts/<video-project-name>/assets/narration.mp3" \
  --out "100_Todo/drafts/<video-project-name>/assets/narration.srt" \
  --raw-json "100_Todo/drafts/<video-project-name>/assets/narration.groq.json" \
  --allow-cloud --language auto --traditional
```

This runs Groq first, then faster-whisper, with MacWhisper as the final formal
fallback. Use `--engine whisper.cpp` only when the user explicitly requests a
fast preview. Run SenseVoice separately only for Chinese/Cantonese
cross-checks or emotion/sound-event analysis.

## Pexels Stock Media

The Pexels API is free, but quota limits can change by account and time. During
planning, record the current response-header quota or mark it unverified; do
not rely on a historical hard-coded limit. The adapter accepts
`PEXELS_API_KEY` or `~/.codex/secrets/pexels_api_key`.
Search results are written to a manifest before any asset is selected:

```bash
python3 "{{SYNC_ROOT}}/skills/video-creation-automation/scripts/pexels_media.py" \
  "team collaboration" \
  --media-type video \
  --out "100_Todo/drafts/<video-project-name>/assets/pexels-results.json"
```

After reviewing the manifest, repeat with `--download-index <zero-based-index>`
and `--download-dir <assets-folder>`. The selected source is downloaded without
cropping. Keep its `source_page` and creator fields in attribution notes.
AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_OPTIONAL_TOOLS_MD_8D7A91A409

# video-creation-automation/references/planning-tool-evaluation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-creation-automation/references/planning-tool-evaluation.md")"
cat > "{{SYNC_ROOT}}/skills/video-creation-automation/references/planning-tool-evaluation.md" <<'AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_PLANNING_TOOL_EVALUATION_MD_46D16D43BF'
# Planning Tool Evaluation Compatibility Note

The canonical catalog has moved to the shared
`video-tool-evaluation/references/tool-catalog.md` package so Video Creation,
Video Processing, VideoSpec, HyperFrames, website capture, and Remotion
translation cannot drift apart.

During planning:

1. invoke `video-tool-evaluation`;
2. create `TOOL_EVALUATION.md` beside `SCRIPT.md`;
3. assess every shared route ID;
4. validate with:

   ```bash
   python3 "{{SYNC_ROOT}}/skills/video-tool-evaluation/scripts/validate_tool_evaluation.py" \
     "100_Todo/drafts/<video-project-name>/TOOL_EVALUATION.md"
   ```

5. present the validated evaluation with `SCRIPT.md` at the existing approval
   gate.

This compatibility file remains so older prompts that name
`planning-tool-evaluation.md` still reach the shared source of truth.
AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_PLANNING_TOOL_EVALUATION_MD_46D16D43BF

# video-creation-automation/references/research-evidence.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-creation-automation/references/research-evidence.md")"
cat > "{{SYNC_ROOT}}/skills/video-creation-automation/references/research-evidence.md" <<'AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_RESEARCH_EVIDENCE_MD_6A34744CFB'
# 研究與數據型影片的證據契約

當影片包含研究結果、統計或需要影響判斷的數字時，先建立證據表，再寫旁白與圖表。一般祝福／紀念影片不為形式多加此關卡。

| claim_id | 主張類別 | 畫面／旁白逐字內容 | 來源與頁表圖定位 | 日期／樣本／單位 | 計算式與輸入 | 限制 |
|---|---|---|---|---|---|---|
| C01 | 結果、解釋或建議擇一 | 可核對短句 | 可開啟來源＋定位 | 分母與範圍明確 | 可重算或不適用 | 尚不能推出什麼 |

- 結果是資料呈現；解釋是推論；建議是行動選擇。三者分列，不把作者推測改成研究已證實。
- 報百分比同時保留分子／分母；改單位、四捨五入、平均與加總要能重算。圖表讀同一資料表，禁止讓AI背景圖生成關鍵數值。
- 沒有設計支持因果就不說「造成」；便利樣本、單一班級或單一個案不概推母群。缺方法、樣本或來源定位則標待核，正式稿不保留無法核實的斷言。
- 私人研究／學生資料先用deid或data-review-bridge；證據表只放去識別化資料，不因要查數字而上傳原件。
- SCRIPT／分鏡每個重要主張連回claim_id；改稿後重算受影響數值，素材出處與使用權照原流程保留。
- 交付先逐鏡對照表、數值與單位，區分已驗／待核／人工判斷。可先做已有聲音與首幀的本機讀本預覽；不為試映自動新增provider或付費生成。

三Agent使用同一份表與計算；原生圖表不可用時走共享Python／SVG，仍保留精確文字及數據。計算通過不等於研究方法與因果推論已經合格，必要時由領域人員覆核。
AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_RESEARCH_EVIDENCE_MD_6A34744CFB

# video-creation-automation/references/short-video-styles.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-creation-automation/references/short-video-styles.md")"
cat > "{{SYNC_ROOT}}/skills/video-creation-automation/references/short-video-styles.md" <<'AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_SHORT_VIDEO_STYLES_MD_0C65817E75'
# 手機短片風格庫

Type 04 手機短片可以指名一套風格，從頭到尾照它做，不在每支片重新決定樣子。這份是目錄和各風格共用的規則；各風格的剪接、版面、字幕、強調、開場、片尾與聲音寫在各自的檔案。`type-defaults.md` Type 04 管流程、關卡、拍攝清單和腳本，風格檔管成片長什麼樣子。

## 怎麼選

- 使用者用人名或作品指定風格（「用○○的風格」）：先找使用者自己的品牌設定，裡面有「誰的風格＝哪一套」的對照。查找順序：專案 `000_Agent/` 裡的品牌檔，再來是個人助手資料層 `knowledge/` 裡檔名含「品牌設定」的檔。找到後照對照選套與版本；對照裡沒有，或一個說法對到兩列，就問。
- 使用者沒指定：有個人風格設定檔（`{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`）時，照它的短片設定（`media.short_video`，含它指定的基底風格）做，不另外問；沒有設定檔才問一次要哪一套，選項一律寫成代號加名稱，後面接一句說明：使用者的品牌設定替風格取了顯示名稱時用那個名稱（例如「風格 A：○○快剪」），沒有才用下表的名稱並在括號備註參考人物。人名只從品牌設定讀，不寫進本技能。
- 指名了風格庫裡的風格，就視同要直式手機短片；投放平台仍要問（決定用哪個安全區檢查）。
- 一支片只用一套風格，不混用兩套的字幕、版面或強調手法。
- 指名了風格就整支照該風格檔，連顏色、字型與字幕樣式都照，不套個人風格設定檔；個人風格設定檔只在沒指名風格時用。
- 已指名風格時，比例、配樂份量、字幕多寡與樣式照風格檔，關卡一不再另外問。

## 目錄

| 代號 | 名稱 | 適合 | 檔案 |
| :-- | :-- | :-- | :-- |
| 風格 A | 快剪・真人 | 有真人口播或對談錄影；跳剪密、景別常換、字幕放黑色底框、重點句整拍變色 | `style-a-fast-cut.md`（真人版各節） |
| 風格 B | 快剪・動畫 | 沒有真人錄影；暖白底動畫畫面一句一拍、字幕放深色圓角底框、配樂與叮聲音效鋪滿 | `style-b-fast-cut.md` |
| 風格 C | 快剪・真人 | 講一個方法、工具或觀念；講者口播和深藍底圖卡輪流、節奏比 A、B 慢 | `style-c-fast-cut.md` |

風格 A 和風格 C 名稱一樣，差在畫面：A 字幕放黑色底框、跳剪密；C 講者口播和深藍底圖卡輪流。問的時候用使用者品牌設定裡的顯示名稱或參考人物分辨。

## 規則衝突時

由上往下，前面的贏：

1. 使用者明講的要求。
2. 硬性界線：肖像與個資的同意、授權、事實與出處（`type-defaults.md` Type 04 關卡二、`SKILL.md` Guardrails），以及平台安全區（下一節）。
3. 選定的風格檔。
4. `type-defaults.md` Type 04 的共用規則。
5. HyperFrames 的一般指引（`types/launch.md`、`types/vertical.md`、`captions.md`、`video-composition.md` 等），只用來補上面沒寫到的事。

從本技能進到 HyperFrames 組裝時：Type 04 的切角、`SCRIPT.md`、`DESIGN.md` 取代 HyperFrames 的三條故事線（`story.md`）與 `SPEC.md`；畫面密度照風格檔與 Type 04（一畫面一個主角），不照 `video-composition.md` 的每幕元素數；字幕出現時間、換句方式與片尾照風格檔，不照 `captions.md`、`launch.md` 的預設。

## 安全區與位置

- 風格檔裡的位置數字是從參考片量到的。燒在畫面上的字、標題與帶字的卡片，交片前一律跑 `npx hyperframes check` 驗安全區（直式 1080×1920：由上往下 288–1248 px、左右 120–888 px，y 840 以下右緣縮到 780，見 `hyperframes/references/types/vertical.md`）。只發一個平台時用 `--safe-zone reels|shorts|tiktok` 只驗那一個；平台還沒定，或要多平台，就用預設。
- 字幕位置的百分比指整條字幕（含底框）的中心。驗不過就往安全區裡移，或少放幾個字拆成兩拍，不縮小字。
- 置中的字條右緣超出允許範圍時，整條往左移，左緣不小於 x 120。
- 角落標誌是裝飾，可以放在安全區外，但會被平台上方的介面部分蓋住；要確定看得到，就放到 y 288 以下。

## 字型做法

- 三套風格的字幕都用 Noto Sans TC 900，斜約 6°。`code-animation-video/scripts/fetch_fonts.py <草稿資料夾> --noto` 會放進 Noto Sans TC 與 Noto Serif TC 的可變字型（900 字重都有）；風格要等寬字（例如風格 C 的時間、金額）時不要加 `--no-latin`，等寬字用它放的 DM Mono。
- 斜度在 HTML 用 `transform: skewX(-6deg)` 加在字幕文字上；不要用 `font-style: italic`：中文字型沒有斜體字面，瀏覽器會自己把字斜過去，角度由瀏覽器決定，通常比 6° 斜。
- 參考片的斜粗黑體比 Noto Sans TC 窄約兩成，不要用 `scaleX` 硬壓扁去模仿；寬度不夠就拆拍。
- 字高換算：字高約畫面寬的 6% 時，1080 寬約 60–72 px，CSS 字級約 66–80 px；Noto Sans TC 900 一個中文字的寬度大約等於字級。

## 品牌欄

每一套風格用同一組欄位；各風格檔寫自己的預設值。

| 項目 | 說明 |
| :-- | :-- |
| 角落標誌（浮水印） | 使用者的標誌；位置照風格檔 |
| 強調色 | 使用者有品牌色就換上，一換就整支一起換；風格有好幾個語意色時，品牌色只換掉主強調色，其他照風格檔 |
| 字幕字型、字幕樣式 | 品牌有指定字型才換，粗細、斜度與樣式照風格檔 |
| 名片卡（姓名、頭銜、頭像） | 開場或片尾前用，照風格檔 |
| 片尾行動（留言關鍵字、連結、送的東西） | 只有使用者真的會送才放，條件見 `type-defaults.md` Type 04〈真人出鏡版〉 |
| 配樂 | 有授權的音樂，份量照風格檔 |
| 開場標題、封面標題 | 每支片自己寫，樣子照風格檔 |

- 底色、卡片色、標題底色這類構成一套風格的顏色屬於風格，不屬於品牌欄；使用者明講要換才換。
- 寫 TBD 的項目：那個位置先空著，不自己編標誌、名字、頭銜或口號；交第一版時列出還是 TBD 的項目。配樂是 TBD 時，第一版只有人聲，不另外問。
- TBD 寫進 `TOOL_EVALUATION.md` 的理由欄時，寫成「使用者尚未提供，先空著」：驗證器會把 `TBD`、`待補` 這類字當成沒填完。
- 使用者給了新值，問清楚是只改這支，還是以後都改；以後都改，就寫回他的品牌設定，不改技能檔。
- 換風格時，使用者自己定的值（標誌、名片卡、片尾行動、指定的品牌色）跟著走；寫「照風格預設」的項目改用新風格的預設。
- `DESIGN.md` 照 `SKILL.md` 第 6 步寫完整，數值標出處（哪個風格檔）；開頭寫選了哪一套、哪個版本、品牌欄填了什麼。「與類型預設不同的地方」只列使用者明講的改動和自己補的值；選了某套風格或真人版本身不算偏離。

## 新增一套風格

- 參考片只取那位創作者自己帳號近半年發的片（別的帳號剪的合作片、超過半年的片不算），下載三到六支代表作的 1080p 原檔，逐格量剪接、版面、字幕（位置、大小、樣式、出現方式）、強調、開場、片尾、配樂、音效與響度，寫成新的 `style-<代號>-<名稱>.md`，再在目錄加一列。
- 量法（2026-12-06 實測過的組合）：剪點用每 0.1 秒一格的畫面差異配自適應門檻，再和 ffmpeg 場景偵測（0.30）比對，兩者不同的地方抽格看過才算（場景偵測會漏掉同機位的推近和跳剪，自適應門檻會把圖卡換頁算進去）；字幕用找「淺色字＋深色外框」的量法，子母畫面的淺色底上才抓得到；語速用本機逐字稿；配樂與音效先用 `media_kit.py stems` 分開人聲和伴奏，再看伴奏占片長多少、說話時有沒有壓低（伴奏在說話與不說話時的大小差）、速度與拍子強弱；音效只算聽得到、又不在配樂拍點上的短音，再和剪點或畫面變化比對，對得上的比例要高過隨機才算是固定做法。
- 量測時先核對每支片真的是那位創作者的（看片裡的署名或帳號），混進別人的片就剔掉。
- 位置數字照上一節的安全區檢查，寫出「量到的」和「交片時用的」兩個值。
- 只取通用做法；參考對象的名字、標誌、口號與內容不寫進風格檔，人名和風格的對照只放在使用者自己的資料裡。
- 風格檔要附一節〈用現有工具做出這套效果〉：每個效果對到一個現有工具與參數（HyperFrames registry 元件、去背、`sfx_synth.py`、`media_kit.py score` 等），工具做不到的寫明要手寫，讓使用者交素材後能直接照著做。
AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_SHORT_VIDEO_STYLES_MD_0C65817E75

# video-creation-automation/references/source-adaptation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-creation-automation/references/source-adaptation.md")"
cat > "{{SYNC_ROOT}}/skills/video-creation-automation/references/source-adaptation.md" <<'AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40'
# Source Adaptation

Source repository: `mathruffian-dot/claude-video-specs` (MIT). The three video
types, the SCRIPT/DESIGN approval gates and the gotchas below match that repo.

Snapshot checked: commit `3bcb03f` at first adaptation (recorded without the repo
name; a shallow clone on 2026-11-28 could not confirm which repo it belongs to).
Last compared: `1584c7a` on 2026-11-28.

This shared Codex／Claude／AntiGravity skill keeps the useful production ideas:

- three video types;
- environment and render readiness checks;
- script-first and design-first approval gates;
- practical gotchas for subtitles, assets, Playwright, ffmpeg, HTML video, and
  Python path handling;
- repeatable project structure for generated video work.

Adapted for all three Agents:

- global skill path is `{{SYNC_ROOT}}/skills/video-creation-automation`;
- no legacy agent install paths, command shims, or agent-specific packaging;
- no assumption that shell install scripts should run automatically;
- HyperFrames / current Agent image generation / local CLI routes are preferred
  when available, with per-Agent adapters documented in `SKILL.md`;
- `video-processing-automation` is the sibling route for existing-video processing.

Excluded:

- source install scripts as executable defaults;
- obsolete source compatibility tables, replaced by the current three-Agent adapter matrix;
- old agent-specific skill packaging;
- binary assets, downloaded fonts, media, or generated outputs.

2026-11-28 補齊（以自己的話改寫）：開工訪談加「素材有沒有個資或授權受限的
東西」與「只要預覽還是要 MP4」兩問；Verification 加個資與肖像授權檢查，沒有授權
就改用場景、手部畫面或去識別化，必要時接 `deid` 或 `data-review-bridge`；NTCU
工作坊課堂操作卡的腳本與視覺審查題改寫進 `gotchas.md`〈Approval Gates〉。

2026-11-28 第二次補齊（對照 `claude-video-specs` `1584c7a`，以自己的話改寫）：
三類影片的預設數值與旁白文案規則收進 `type-defaults.md`，每支片的
`DESIGN.md` 可以覆寫；教學影片的數學正確性檢查改成必過，Verification 用
`code-animation-video/scripts/math_check.py` 留紀錄。刻意不照收：TTS 引擎與
參數（走 `voice-reply`）、配樂壓低比例（照本機偏好）、Unsplash 直連。

## Relationship To Video Processing Automation

`video-processing-automation` starts from an existing raw or finished video file and creates
subtitles, transcript, metadata, cover, and upload package.

`video-creation-automation` starts from no video file and creates the video
itself from idea, script, design, assets, narration, HTML composition, and
render plan.

The first routing question decides which skill is correct.
AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40

# video-creation-automation/references/style-a-fast-cut.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-creation-automation/references/style-a-fast-cut.md")"
cat > "{{SYNC_ROOT}}/skills/video-creation-automation/references/style-a-fast-cut.md" <<'AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_STYLE_A_FAST_CUT_MD_5FC5FF4495'
# 風格 A：快剪・真人

適合口播與對談：跳剪很密、景別常換、字幕放在黑色底框上、重點句整拍變金黃。同一位創作者的動畫版是風格 B（`style-b-fast-cut.md`），品牌欄同一組；共用規則、品牌欄欄位與選風格的方式見 `short-video-styles.md`。

規則量自一位 AI 教學創作者近半年自己帳號發的真人短片（5 支：2 支口播、3 支對談，2026-11），只取通用做法；2026-12-06 下載 1080p 原片重量：剪接與字幕逐格量、語速用本機逐字稿量、配樂與音效先把人聲和伴奏分開再量。超過半年的片、別的帳號剪的合作片不採用；那位創作者的標誌、名字、口號、名片卡內容一律不用。

## 本風格的品牌欄預設

| 項目 | 預設 |
| :-- | :-- |
| 角落標誌（浮水印） | 位置固定在右上角，寬約畫面的 22–25%，距上、距右各約 3–4%，全片不動（在安全區外，見 `short-video-styles.md`〈安全區與位置〉） |
| 強調色 | `#FACB5A`（金黃）：強調字、關鍵詞、片尾關鍵字、橫條上的強調 |
| 字幕字型 | Noto Sans TC 900，斜約 6° |
| 字幕樣式 | 底框式（近半年的片全部是這種）；品牌明確不要底框時才換成描邊式，整支只用一種 |
| 名片卡 | 第一格封面與片尾前用，見〈開場〉〈片尾〉 |
| 配樂 | 全片固定音量的輕節奏墊底，見〈聲音〉 |

## 畫面規格

- 1080×1920、30 fps；素材能錄 4K 就錄 4K，之後才有裁切推近的空間。
- 整支彩色。

## 剪接節奏

- 去掉停頓與口誤，用跳剪。口播每分鐘約 11–20 個鏡頭剪點、鏡頭長度中位數約 2.5–4.5 秒，子母畫面裡的圖卡另外每 2–3 秒換一次；對談剪得更快，每分鐘約 28–38 刀、中位數約 1.2–1.7 秒，多半是同一個機位裡的推近與跳剪。句與句之間幾乎不留空白：量到的片超過 0.25 秒的空白一支只有 0–1 次（去停頓與剪口誤的做法見 `type-defaults.md`〈真人出鏡版〉）。
- 每兩到四句換一次景別（近景、特寫）。沒有第二台機器就從 4K 素材裁切推近，這會裁到人像，要先取得使用者同意（在 `type-defaults.md`〈真人出鏡版〉的拍攝清單裡問一次，同意就整支適用）。特寫約是近景的 1.3 倍，在剪點上直接切換，不做推近動畫（這個倍率是建議值，沒有逐格量）。使用者不同意裁切時，整支維持同一個景別，改靠全螢幕操作畫面與子母畫面換畫面。
- 語速參考：單人口播每秒約 5.8–6.2 字、對談約 6.4–7.1 字。

## 版面

- 胸上近景口播：人在畫面中間，眼睛在上三分之一。
- 講到工具或結果，選一種：
  - 全螢幕操作畫面；
  - 子母畫面：淺色底（白到淡青綠的漸層，量到約 `#FDFEFD`→`#EBF7F5`）。介面卡片、手機外框裡的操作畫面或進度條放在上方 y 288–940；去背的人像放在下方偏右，高約畫面的四成（頭頂約 y 1150），不蓋到介面；字幕夾在兩者之間（中心約 y 1050）。介面要會動：捲動、進度條長出來、卡片浮出。去背用 tool catalog 的 `asset-background-removal`。
  - 深色滿版圖卡：深藍綠底（約 `#133243`，邊緣暗到約 `#0D2433`）上放白色介面標籤或卡片，和動畫版同一套畫法。
- 對談：輪流切單人特寫；兩人來回接話時改成上下分割，一人一半。中間可以插一兩秒和話題相關的照片或截圖。

## 字幕

- 幾乎整支都有字幕（量到的片子有 84–92% 的時間掛著字幕），一句一拍、單行、左右置中。切法照 `type-defaults.md` Type 04 開頭「字幕切法」那一條；這套剪得快，一拍的中位數約 0.70–0.87 秒，約 6–7 字（量到 5.7–7.1）。
- 寬度：字級 72 px 時，強調拍最多約 6 字（放大的強調拍照放大後的寬度算），連底框都要在安全區內。一般拍看平台：只發 Reels 或 Shorts 最多約 9 字；有 TikTok 或多平台（`check` 的預設）時，y 840 以下右緣縮到 780、可用寬度只剩 x 120–780（660 px），約 8 字就滿（以 `check` 為準），9 字的拍先整條左移（`short-video-styles.md`〈安全區與位置〉），還超出就拆成兩拍（2026-12-06 試作）。超過就拆拍，不縮小字。只有片尾行動那一句可以排成兩行。<!-- 2026-12-08 改寫，原句：字級 72 px 時，一般拍最多約 9 字、強調拍最多約 6 字，連底框都要在安全區內；超過就拆拍。 -->
- 字高約畫面寬的 6%（換算見 `short-video-styles.md`〈字型做法〉）。
- 兩種樣式，整支只用一種，預設底框式（近半年自己發的片全部是底框式；描邊式只在較舊的片和別人剪的合作片看到）：
  - 底框式：最粗的黑體，整行斜約 6°；白字放在黑色、約 65% 不透明的圓角底框上，上下各留約半個字高，左右留半個到六成字高，圓角約四分之一字高；不加描邊。
  - 描邊式：直立的粗黑體，白字加約 2 px 深色描邊和淡陰影，不加底框。
- 字型與斜度的做法見 `short-video-styles.md`〈字型做法〉。
- 位置看構圖，同一種構圖裡高度固定，不跟著每句跳動。百分比是整條字幕（含底框）的中心，交片前照 `short-video-styles.md`〈安全區與位置〉驗：
  - 胸上近景、特寫與全螢幕操作畫面：量到約 62–64%，也就是下巴下方、胸口的位置；交片時底框下緣不低於 y 1248（中心約 61%）；
  - 坐姿中景（對談）：近半年的對談片也在約 64%，和近景同一個高度，底框下緣一樣不低於 y 1248；
  - 上下分割的對談：兩格的交界線上，約 50%；
  - 子母畫面：人像頭頂上方，中心約 y 1050（見〈版面〉）。
- 強調字：重點句整拍改成強調色；對談片字放大到約 1.2–1.5 倍，口播片多半不放大（約 1.05 倍），放大時往上長、不往下長，放大後一樣要在安全區內。強調拍約占字幕時間的 15–29%，不是每句都換；口播片偶爾只把一個關鍵詞換成強調色（量到一支約占一成時間），對談片沒有這樣做。片尾行動那一句的關鍵字用強調色並加上『』。對談片另有第二種強調：痛點、反面或轉折的一句整拍改成紅字（量到約 `#FF1901`），底框照舊、不放大，每支 1–2 次；口播片沒有用。
- 進場：第一拍 0 秒就出現；普通字幕直接換句，不淡入、不淡出、不打字機、不逐字跳出（這兩點覆寫 HyperFrames `captions.md` 的預設）；強調拍可以從約兩三倍大、帶動態模糊，在 4 格左右（30 fps 約 0.13 秒）縮到定位，停留時可以輕微抖動；第 0 格那一拍不做彈入，直接是定位後的樣子（第 0 格是縮圖，見 `type-defaults.md` Type 04〈畫面〉開場那一條）。
- 和畫面標題的分工、另交 SRT，照 `type-defaults.md` Type 04 開頭「字幕切法」那一條與〈畫面〉的分工條。

## 其他強調手法

一支片合計兩到四次，不要每句都加：

- 滿版橫條：畫面中段一條黑色、約八成不透明的橫條，高約畫面的 13%，白色超大字（約字幕的 2.5 倍）由右往左滑過，約 1 秒。橫條出現時，那一拍燒在畫面上的字幕先收起。
- 貼紙：配合講到的比喻放一張小貼紙（講打怪就放傷害數字，講升級就放「LEVEL UP」），寬約畫面的 15–20%，貼在字幕正上方，停一拍。貼紙自己畫，或用授權清楚的素材。
- 速度線：開場或情緒最高的那一句，加約 1 秒的放射狀速度線。

## 開場

- 第一格就有字幕（0 秒出現），不放黑畫面、不淡入。
- 第一格可以做成封面：大標題（強調色加深色描邊）配名片卡，停不到半秒就進鉤子。名片卡內容照品牌欄，TBD 就只放標題。建議值（沒有逐格量）：標題字高約字幕的 2.5 倍、描邊約 6 px，放在 y 300–700；名片卡放左下、在安全區內；這一格的字幕照常出現。
- 鉤子畫面三選一：近景配一句衝進來的強調字、速度線，或看得出情緒的表情與動作（揉眼睛、皺眉）。句型見 `type-defaults.md`〈真人出鏡版〉的開場句型。
- 對談片也可以用一張白底的標題卡開場（像報導截圖：粗黑標題配照片），第 0 格就是清楚的報導卡（它是縮圖），停約 1 秒、可以輕微推近，再切進對談。<!-- 2026-12-08 改寫（第 0 格不帶進場動畫），原句：從模糊轉清楚進場，約 1 秒後切進對談。 -->

## 片尾

- 兩種收法選一種（近半年口播片多用留言行動，對談片多收在主張上）：
  - 留言行動：看著鏡頭、指向留言區，字幕排兩行（「底下留言『關鍵字』／我就把○○傳給你」），關鍵字用強調色；名片卡可以在前一兩句出現。片尾行動是 TBD 時不用這種。
  - 收在一句有力的主張上：最後一個字講完就結束，不加片尾卡、不淡出。

## 聲音

- 配樂從第一格鋪到最後一個字（量到占片長 94–98%），最後一個字講完同時收完。
- 音量固定，不隨說話壓低：量到伴奏的大小在說話和不說話時幾乎一樣，比人聲低約 8–10 dB（人聲與伴奏分開後逐格比的中位數）；聽得到節奏，但不搶話。
- 對談片用拍子清楚的輕節奏，約 117–123 BPM，音色偏亮（高音打擊或明亮的合成音色）；口播片節奏淡一點，約 95–117 BPM。
- 音效很少：剪點不配音效（量到的音效和剪點對得上的比例跟隨機差不多），只在貼紙、滿版橫條、速度線這類強調手法出現時配一個短音效（貼紙用 `pop`，橫條與速度線用 `whoosh`），一支片兩到四個；這幾個音效出現時峰值跟人聲差不多大（量到 −3～+4 dB）、比配樂高約 8–10 dB，所以不壓在關鍵句的字上（`type-defaults.md` Type 04〈節奏與聲音〉強調音效那一條）。
- 響度照 `type-defaults.md` Type 04〈節奏與聲音〉的交片標準，真峰值不超過 −1.5 dB；量到的片整體約 −15～−17 LUFS、真峰值 −1～−4 dB，不必照抄。

## 用現有工具做出這套效果（自拍影片 → 成片）

使用者交一支自拍口播（或對談錄影）要做成風格 A 時，流程與關卡照 `type-defaults.md` Type 04〈真人出鏡版〉，這張表只寫每個效果用哪個工具、用什麼參數。標「已實測」的路線 2026-12-06 在這台 Mac 跑過。

| 效果 | 用什麼做 | 參數與注意 |
| :-- | :-- | :-- |
| 素材檢查、代理檔 | ffprobe、ffmpeg（`type-defaults.md`〈真人出鏡版〉剪接與組裝） | HDR 先轉 BT.709 SDR；要推近就留 1440×2560 以上 |
| 逐字稿與 SRT | `video-processing-automation/scripts/transcribe_preferred.py --traditional --raw-json`（使用者自己的口播走預設路線；已實測本機 `--engine faster-whisper`） | 字幕一拍 0.7–0.9 秒、6–7 字，照〈字幕〉切 |
| 去停頓、跳剪 | `video-processing-automation/scripts/smart_cut.py`（`--margin 0.1` 起） | 剪完句間超過 0.25 秒的空白一支最多 1 次（參考片量到 0–1 次） |
| 換景別（近景↔特寫） | HyperFrames 外層容器 `scale`，或 registry 的 `yt-camera-move` | 剪點上直接跳到約 1.3 倍、不做推近動畫 |
| 子母畫面的去背人像 | `npx hyperframes remove-background <片段>.mp4 -o person.webm`（已實測：CoreML 每格約 0.11 秒，一分鐘素材約 3–4 分鐘；輸出透明 VP9） | 只對要用子母畫面的片段做；疊在 `#FDFEFD`→`#EBF7F5` 漸層底，人像高約四成、偏右下；去背後看頭頂上方有沒有留下背景物件（例如頭後的架子），清法見 `hyperframes/references/remove-background.md`〈Cartoons and leftovers（本機）〉 |
| 手機外框、介面卡 | registry `device-frame-stage`、`scroll-feed`，或手寫 HTML 卡片 | 介面要會動：捲動、進度條長出來、卡片浮出 |
| 深色滿版圖卡 | 手寫 HTML（`#133243`→`#0D2433` 漸層底、白色標籤） | 和動畫版同一套畫法 |
| 字幕底框 | HyperFrames 字幕（`caption-hyperframes-dynamic`）改成本風格的樣式，字型照 `short-video-styles.md`〈字型做法〉 | 白字、黑 65% 圓角底框、`skewX(-6deg)`；直接換句，不淡入 |
| 強調拍彈入 | registry `spring-pop`，改成從 2–3 倍縮回、約 4 格、加動態模糊 | 對談放大 1.2–1.5 倍；口播多半不放大 |
| 紅字強調（對談） | 同一個字幕元件換色 `#FF1901` | 每支 1–2 次 |
| 滿版橫條 | 手寫（registry 沒有對應元件） | 黑 80% 條、高約 13%、超大字由右往左約 1 秒 |
| 貼紙 | registry `badge-pop`／`spring-pop`；貼紙圖用 `image-generator` 生去背 PNG，或授權清楚的素材 | 寬 15–20%，貼在字幕正上方 |
| 速度線 | 手寫 SVG 放射線（registry 的 `sun-burst` 太慢太柔） | 約 1 秒 |
| 螢光筆掃過截圖 | registry `marker-highlight`／`inline-highlight` | |
| 開場名片卡 | registry `lt-dark-card` 改成名片卡 | 停不到半秒；內容照品牌欄 |
| 對談開場報導卡 | 手寫 HTML 卡片，外層容器 `scale` 輕微推近 | 第 0 格就清楚（縮圖），停約 1 秒；registry `soft-blur-in` 不用在第 0 格 |
| 片尾留言 | 兩行字幕；要演留言框打字可用 registry `yt-comment-card` | 只在真的會送東西時用 |
| 配樂 | `audio-score-generation`：照使用者的配樂選路清單（個人助手資料層 `knowledge/music-generation-options.md`，有的話）先列選項；本機器樂用 `media_kit.py score`，備案 `code-animation-video/scripts/synth_score.py` | 份量照〈聲音〉：從頭到尾、固定音量、比人聲低約 8–10 dB，混音用 `mix_audio.py --no-duck --target-lufs -14`：混之前先用 ffmpeg `ebur128` 把配樂調到比旁白低約 9 LU，再用 `--music-volume 1`（預設 0.16 會讓配樂低到約 −34 dB）。本機合成做法（2026-12-06 實測，速度約 117 BPM、音色重心約 2.5 kHz，和參考片一致）：`synth_score.py --mood bright --bpm 120`（口播用 `--bpm 105`）→ ffmpeg `treble=g=12:f=3500:t=s,highpass=f=60` → 用 `sfx_synth.py cues` 每十六分音符放一個高頻 `whoosh`（`dur 0.07、f0 7000、f1 9000、peak 0.1`，每四個裡第三個 `gain 0.35`、其餘 `0.18`，cue sheet `target_lufs -25`）當沙鈴疊上去。用 `score` 時 caption 寫明「明亮的輕節奏、清脆的 hi-hat、不要主旋律」並做 3 版挑人聲殘留最低的；2026-12-06 三套風格各試 1 版，速度沒照指定、音量起伏 16–22 dB、有一版人聲殘留偏高，要貼近參考片時先用上面的合成做法 |
| 音效 | `audio-sfx-synth`：`code-animation-video/scripts/sfx_synth.py cues <cues.json>`（已實測可產出 `whoosh`、`pop`、`click`、`blip`、`riser`、`impact`）；`media_kit.py sfx` 的本機錄音只有生活與校園類，短影音音效用合成的 | 只在貼紙、滿版橫條、速度線出現的那一格放（〈聲音〉）；把時間寫成 cue sheet 一次合成，再和人聲、配樂混。起點：貼紙 `{"sound": "pop", "args": {"f0": 700, "f1": 1300}}`（實測 0.09 秒、重心約 1 kHz），橫條與速度線 `{"sound": "whoosh", "args": {"dur": 0.5, "f0": 400, "f1": 3000}}`；峰值要和人聲差不多大，音量照 `type-defaults.md` Type 04〈節奏與聲音〉的音效音量換算（一支只有兩到四個，`target_lufs` 約 −14 起，混完再量） |
| 混音、響度 | HyperFrames 音軌，或 `video-processing-automation/scripts/mix_audio.py`；`voice-reply/scripts/verify_voice_delivery.py --loudness -14` 驗 | −14 LUFS、真峰值不超過 −1.5 dB（`mix_audio.py` 的 loudnorm 已設 `TP=-2`） |
| 安全區與成片檢查 | `npx hyperframes check --safe-zone reels`（多平台用預設） | 沒有 `outside_safe_zone`；字幕高度照〈字幕〉 |

## 交片前檢查

- 交片說明列出這次〈品牌欄〉的值，以及還是 TBD 的項目。
- 關掉聲音看一遍：每拍字幕讀得完、沒被平台按鈕蓋住，強調拍不超過三成。
- 字幕高度有跟著構圖換（近景與特寫底框下緣不低於 y 1248、上下分割約 50%、子母畫面中心約 y 1050），`npx hyperframes check` 沒有 `outside_safe_zone`。
- 一般拍不超過約 9 字（有 TikTok 或多平台時約 8 字）、強調拍不超過約 6 字（字級 72 px）；第 0 格的畫面已經在定位。
- 強調色、字型、角落標誌整支一致；真峰值不超過 −1.5 dB。
- 配樂從頭到尾、音量固定、比人聲低約 8–10 dB；音效只配在強調手法上，一支不超過四個。
AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_STYLE_A_FAST_CUT_MD_5FC5FF4495

# video-creation-automation/references/style-b-fast-cut.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-creation-automation/references/style-b-fast-cut.md")"
cat > "{{SYNC_ROOT}}/skills/video-creation-automation/references/style-b-fast-cut.md" <<'AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_STYLE_B_FAST_CUT_MD_ABE5841D30'
# 風格 B：快剪・動畫

適合沒有真人錄影、用動畫畫面講一件事：暖白底的動畫畫面一句一拍、字幕放在深色圓角底框上、關鍵詞換成金黃，配樂與叮聲音效從頭鋪到尾。和風格 A（`style-a-fast-cut.md`）量自同一位創作者，品牌欄同一組。共用規則、品牌欄欄位、規則衝突時的順序、安全區與字型做法見 `short-video-styles.md`；流程、關卡、字幕切法與每套風格共用的畫面規則照 `type-defaults.md` Type 04。

規則量自那位創作者近半年自己帳號發的動畫短片（畫面 7 支、聲音 10 支，2026-11～12；2026-12-06 逐格取色、人聲與伴奏分開量），只取通用做法；頻道的角色、標誌、名字、口號與內容一律不用。2026-12-08 從 `style-a-fast-cut.md`〈風格 B（動畫版）〉與 `type-defaults.md` Type 04 標「（風格 B）」的條目搬過來，內容沒有改。

## 本風格的品牌欄預設

| 項目 | 預設 |
| :-- | :-- |
| 角落標誌（浮水印） | 和風格 A 同一組：右上角，寬約畫面的 22–25%，距上、距右各約 3–4%，全片不動 |
| 強調色 | `#FACB5A`（金黃）：字幕關鍵詞（7 支量到 `#F5CC5A`，和風格 A 視為同一色） |
| 字幕字型 | Noto Sans TC 900，斜約 6° |
| 字幕樣式 | 白字放在深色半透明圓角底框上，不加描邊；見〈字幕〉 |
| 名片卡 | 和風格 A 同一組 |
| 配樂 | 從第一格鋪到最後一句的輕快器樂，說話時壓低；見〈聲音〉 |

## 畫面規格

- 1080×1920、30 fps。

## 配色

- 量自半年內 7 支動畫短片的畫面（2026-12-06）：底用暖白 `#FCFCFC`／`#F3F3EE`，常疊一層模糊的實景照片；段落轉換用深青滿版 `#016E79`–`#00727C`，暗場用深藍黑 `#041624`；介面卡白底、圖示天藍 `#76D1F7`、勾選與重點用亮青 `#1CA4AF`；字幕關鍵詞用品牌欄的強調色金黃 `#FACB5A`。深青與金黃是參考創作者的品牌色，使用者有品牌色就換掉這兩個，其餘照用。
- 一個畫面只放一個主角時（`type-defaults.md` Type 04〈畫面〉），底色用淺色或品牌色的平塗。

## 畫面節奏與動態

- 畫面跟著字幕換：字幕換句時，畫面同時有一個變化（新元素出現、數字跳動、截圖上的螢光筆掃過重點句），大約一秒一次；觀察到動的時間約占三到四成（參考值，不是硬上限），其餘停住讓人讀。要讀的結果（對比數字、檔案清單）停 1.5 秒以上。
- 截圖卡片從模糊放大進場，或從側邊滑進來（不做 3D 傾斜，照 `launch.md`）；轉場以模糊淡出淡入為主，一支片用兩三種就好。第 0 格不帶進場動畫（第 0 格是縮圖，見 `type-defaults.md` Type 04〈畫面〉開場那一條）。
- 長一點的片在角落放進度提示：小字「03 / 12」，或一排逐步打勾的標籤（✓ 畫面 ✓ 聲音 ✓ 配樂），讓人知道看到哪裡。

## 字幕

- 白色粗體放在深色半透明圓角底上，不另加描邊，每拍挑一個關鍵詞換成強調色；擺在畫面中下方約三分之二高的地方，下緣不低於安全區的 y 1248。
- 切法、拍長與字數照 `type-defaults.md` Type 04 開頭「字幕切法」那一條；字型與斜度的做法見 `short-video-styles.md`〈字型做法〉。

## 片尾

- 收在一句主張上時，畫面把主張演出來，停 1–2 秒（其餘收法照 `type-defaults.md` Type 04〈片尾〉）。

## 聲音

- 配樂從第一格鋪到最後一句（量到占片長 75–100%），約 100–115 BPM 的輕快器樂：柔的鍵盤或合成墊底，加撥弦、鐘琴這類短促的點綴音（點綴多半落在拍點上）；講話時壓低約 5–9 dB，講話時比旁白低約 16–25 dB（2026-12-06 把半年內 10 支動畫短片的人聲與伴奏分開量）。本機合成做法（實測音色重心約 790 Hz、低頻占比約 0.21，落在參考範圍）：`code-animation-video/scripts/synth_score.py --mood playful --bpm 105` → ffmpeg `bass=g=6:f=110`；混音用 `video-processing-automation/scripts/mix_audio.py --target-lufs -14`（預設會在說話時壓低配樂）；混之前先把配樂調到比旁白低約 13 LU，再用 `--music-volume 1`（見 `type-defaults.md` Type 04〈節奏與聲音〉的交片響度）。
- 音效：元素彈出、卡片滑入、數字跳動的那一格配短音效，大約每 3–10 秒一個。以有音高的叮聲為主（量到 0.35–1 秒、重心約 1.2–2 kHz；用 `chime` 縮短或 `blip`，音高照配樂的調），小元素用 `pop`，噪音式的 `whoosh` 很少用，最重要的一刻才用 `impact`；音效峰值比旁白低約 3–11 dB（多半約 7 dB）、比配樂高約 12 dB；cue sheet 起點（2026-12-06 實測音色 0.40 秒、重心約 1.8 kHz，落在參考範圍）：元素出現 `{"sound": "chime", "args": {"freqs": [1046.5, 1318.51, 1567.98], "dur": 0.6, "tau": 0.25}}`（音高換成配樂調的三和弦），一般提示 `{"sound": "blip", "args": {"freq": 1318.5, "dur": 0.25}}`，小元素 `{"sound": "pop", "args": {"f0": 900, "f1": 1400}}`；用 `code-animation-video/scripts/sfx_synth.py` 的 cue sheet 一次合成，照 `sfx_timing.py` 的規則避開句子開頭、說話時再低約 6 dB。配樂本身的撥弦點綴不算音效，不要一個個另外加。
- 轉折句（「可是」「但是」「就像」）或大數字講完的地方，把配樂的低音抽掉 0.3–0.5 秒再回來，一支片一到三次；最重要的那一句也可以整段抽掉、留一拍空白。
- 響度照 `type-defaults.md` Type 04〈節奏與聲音〉的交片標準：約 −14 LUFS、真峰值不超過 −1.5 dB。

## 用現有工具做出這套效果

每個效果用哪個工具，參數照上面各節；標「已實測」的 2026-12-06 在這台 Mac 跑過。

| 效果 | 用什麼做 | 注意 |
| :-- | :-- | :-- |
| 配樂 | `code-animation-video/scripts/synth_score.py --mood playful --bpm 105` → ffmpeg `bass=g=6:f=110`（已實測） | 份量照〈聲音〉 |
| 音效 | `code-animation-video/scripts/sfx_synth.py cues <cues.json>`（已實測） | cue 起點照〈聲音〉，音量照 `type-defaults.md` Type 04〈節奏與聲音〉的音效音量換算 |
| 混音、響度 | `video-processing-automation/scripts/mix_audio.py --target-lufs -14`；`voice-reply/scripts/verify_voice_delivery.py --loudness -14` 驗 | 配樂先調到比旁白低約 13 LU，再 `--music-volume 1` |
| 字幕底框 | HyperFrames 字幕（`caption-hyperframes-dynamic`）改成本風格的樣式 | 白字、深色半透明圓角底框、`skewX(-6deg)`、每拍一個關鍵詞換強調色 |
| 截圖卡片模糊放大進場 | registry `soft-blur-in` | 不用在第 0 格 |
| 螢光筆掃過截圖 | registry `marker-highlight`／`inline-highlight` | |
| 使用者給的角色圖做動作 | `image-generator` 從那張角色圖生動作圖，指定整面單色底；去背用顏色去背，不用 `remove-background`（做法見 `hyperframes/references/remove-background.md`〈Cartoons and leftovers（本機）〉；2026-12-06 試作） | 沒有使用者自己的角色就不另外生成人物（`type-defaults.md` Type 04〈畫面〉） |
| 安全區與成片檢查 | `npx hyperframes check`（只發一個平台時加 `--safe-zone`） | 沒有 `outside_safe_zone` |

## 交片前檢查

- 字幕換句時畫面也有變化，動的時間約三到四成；要讀的結果停 1.5 秒以上。
- 字幕是白字加深色圓角底框、每拍一個關鍵詞換金黃，下緣不低於 y 1248；`npx hyperframes check` 沒有 `outside_safe_zone`；第 0 格的畫面已經在定位。
- 配樂從第一格鋪到最後一句、說話時壓低；音效峰值多半比旁白低約 7 dB，不壓在關鍵句的字上；真峰值不超過 −1.5 dB。
- 交片說明列出選了風格 B、品牌欄的值，以及還是 TBD 的項目。
AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_STYLE_B_FAST_CUT_MD_ABE5841D30

# video-creation-automation/references/style-c-fast-cut.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-creation-automation/references/style-c-fast-cut.md")"
cat > "{{SYNC_ROOT}}/skills/video-creation-automation/references/style-c-fast-cut.md" <<'AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_STYLE_C_FAST_CUT_MD_8E35ADE46F'
# 風格 C：快剪・真人

適合講一個方法、工具或觀念：講者近景口播和深藍底的圖卡輪流出現，靠圖解把步驟講清楚。節奏比風格 A、B 慢、畫面比較安靜，強調靠畫面上的一個大關鍵詞，不靠字幕變色。共用規則、品牌欄欄位、規則衝突時的順序、安全區與字型做法見 `short-video-styles.md`。

規則量自一位知識型創作者的五支真人短片（2026-12-06 逐格量測；26–78 秒、1080×1920、30 fps），只取通用做法；那位創作者的名字、標誌、口號與內容一律不用。量到的片都是真人口播加圖卡，沒有純動畫版；使用者要整支動畫，或只錄聲音不露臉時，用本風格的深藍圖卡系統做全片，先跟使用者確認。

## 本風格的品牌欄預設

| 項目 | 預設 |
| :-- | :-- |
| 角落標誌（浮水印） | 量到的片都沒有；要放就放在右上角、寬不超過畫面的 15%，TBD 時不放 |
| 強調色 | 金 `#D69E44`：標籤、編號、圓環、重點數字。代價、變多、變貴用珊瑚橘 `#DE7859`；省下、變少用灰綠 `#68996D`。使用者給一個品牌色時只換掉金色，橘與綠照舊 |
| 字幕字型 | Noto Sans TC 900，斜約 6° |
| 字幕樣式 | 白字加柔和的深色投影，不加底框、不加描邊 |
| 名片卡 | 量到的片都沒有；要放就放在開場標題收掉之後的第一張圖卡 |
| 配樂 | 很淡的低沉氛圍墊底，說話時壓低；見〈聲音〉 |

構成這套風格、不跟著品牌色換的顏色：深藍底 `#11213D`（四周暗到約 `#0A182F`，上面一層很淡的方格）、米白卡片 `#F3EEE3`、紅色開場標題底 `#E12129`。

## 畫面規格

- 1080×1920、30 fps，整支彩色。

## 剪接節奏

- 比風格 A、B 慢：每分鐘約 8–17 刀，鏡頭長度的中位數 3–6 秒；第一刀落在 5–9 秒，開場那一個鏡頭把鉤子講完才切。
- 停頓全部剪掉：量到的片子詞與詞之間沒有超過 0.35 秒的空白；語速約每秒 6 字。去停頓與剪口誤的做法見 `type-defaults.md`〈真人出鏡版〉。
- 講者鏡頭用同一個機位與景別，不推近；畫面的變化靠切到圖卡、把講者畫面往下移（見〈版面〉），以及素材。

## 版面

三種輪流；深藍圖卡約占片長的三到六成。拍攝照一般的胸上近景（眼睛約在上三分之一）即可，這套不需要特別留頭頂空間。

- 講者近景：胸上，背景是淺色牆面（可以有便利貼、紙張），麥克風入鏡也可以。
- 講者下移加卡片：同一個講者畫面整個往下移約畫面高的四成（眼睛從約 28% 移到約 70%，下巴以下出框），上方露出的部分用同一段畫面放大、模糊並略壓暗補滿；圓角卡片（實拍素材、照片或圖解卡）放在 y 288–770、左右 x 120–888 之內；字幕夾在卡片和頭頂之間（約 45%）。下移與去背都算動到人像畫面，照拍攝清單那一次同意一起問。
- 深藍圖卡：整面深藍底，中間只放一個主角——扁平圖示（書、筆記本、手機、時鐘）、米白資訊卡、搜尋框、進度條、時間軸或折線圖，講到就長出來、一項一項加上去。也可以把講者去背放在下半部，上面放大關鍵詞（去背用 tool catalog 的 `asset-background-removal`）。
- 素材：拿得到真實的物件或操作就用實拍。只要表達「有人在寫字、在讀書」的感覺時，可以用授權清楚的空景素材，放進圓角卡片、不滿版；空景只營造情境，不能當證據，也不能冒充使用者本人或真實案例。

## 開場

- 第一格就是講者開口，同時掛一個兩行的開場標題：每行一條紅底長方形，白色粗體直立字，兩條上下相疊、中間留一點縫；字高約畫面寬的 7–8%，整塊在 x 120–888 之內（寬約七成，略偏左也可以）。
- 標題疊在講者的胸口或下巴附近，不擋眼睛：講者在畫面偏上時放在約 50–65% 的高度，偏下時放在約 34–50%；下緣不低於 y 1248。這段時間字幕移到標題碰不到的地方：例如左上，上緣約 y 300、左緣 x 120。
- 標題句型：一個疑問加答案（「報表老是對不起來？先做這一步」），或「可能是最○○的○○？」。停約 3–5 秒，快速淡出（約 0.2 秒），接著第一次切到圖卡。
- 封面就用第一格：講者加開場標題。
- 標題疊在胸口，拍攝清單裡提醒使用者避開紅色上衣。

## 字幕

- 片長約六到七成五的時間掛著字幕（量到的參考值，不是門檻）；圖卡上已經寫了同一句的地方就不放。
- 位置（百分比是字的中心；交片前照 `short-video-styles.md`〈安全區與位置〉驗）：
  - 講者近景與深藍圖卡：量到約 68–70%；多平台交片時上移到下緣不低於 y 1248（中心約 63%），只發 Reels 而且 `--safe-zone reels` 驗過，才照量到的位置；
  - 講者下移加卡片：約 45%，夾在卡片和頭頂之間；
  - 開場標題在下方時：見〈開場〉。
- 字高約畫面寬的 6%；字型與樣式照品牌欄：白字，往右下帶一點模糊的深色投影，不加底框。
- 一拍就是一行，約 4–8 字，詞與詞之間可以留半形空格。整句先排好位置置中，字詞照講到的順序一個一個淡入（約 0.1 秒，從灰轉白），已經出現的字不移動；大約每 0.4–0.6 秒多一個詞，一句講完整行換下一句，新的一行帶一點模糊淡入。第一行 0 秒就出現，第 0 格的第一個詞已經是白色（第 0 格是縮圖；覆寫 HyperFrames `captions.md` 的預設）。
- 字幕全部白色，不另外上色；要強調的意思改用畫面上的大關鍵詞。

## 大關鍵詞

- 講到概念名稱或結論時，畫面上放一個大字（約字幕的 1.5–2 倍高），停一兩拍，一次只有一個詞：
  - 概念、名詞：白色粗襯線字（Noto Serif TC 900），放在講者頭部左上方，可以壓到頭髮；
  - 動作、結論：和字幕同款的斜粗黑體，白色加外發光，放在圖卡下方或畫面中段；
  - 代價或負面：珊瑚橘；金額、數字：金色。
- 大約每 3–6 秒一次（量到的片 26–78 秒裡有 5–20 次），比風格 A、B 的強調多，但每次只亮一個詞。
- 和講者下移的卡片不同時出現：同一幕先出關鍵詞、再進卡片。

## 圖卡元素

- 米白卡片：圓角、淡陰影，上緣可以加一條金色細條；標題用粗黑體，步驟編號用金色小方塊。
- 時間、金額、數量用等寬字（例如「10:00 – 10:25」「NT$ 700–1,000」）；等寬字用 DM Mono，放法見 `short-video-styles.md`〈字型做法〉。
- 引用書或人時，放書封卡（書名＋作者）或人物卡（照片＋名字＋一個金色身分標籤）；只放使用者確認過、查得到的出處。
- 變化用畫的：進度條長出來、清單一項一項亮起、紅線劃掉不要的選項、折線往上走、圓環走一圈。
- 下面這些沒有逐格量，先用建議值，寫進 `DESIGN.md` 時標「建議值」：卡片圓角約 24 px、陰影 `0 8px 24px rgba(0,0,0,.18)`；方格線約 60 px 一格、1 px、白色約 5% 不透明；外發光約 24 px。

## 片尾

- 收在一張總結圖卡上：前面出現過的元素排在一起，最後亮出一個發光的大關鍵詞或一句總結（例如「先做一步就好」），話講完就結束。
- 不加片尾卡、不放角落標誌；片尾行動照品牌欄，TBD 就不放。

## 聲音

- 人聲為主。配樂是很淡的低沉氛圍墊底（音色偏暗，約 100–108 BPM、拍子不明顯），開場後 0.5–2 秒才進來，占片長約 65–75%；講話時壓低約 5–10 dB（多半約 6–7 dB），講話時比人聲低約 22–24 dB（2026-12-06 把 5 支 Reels 的人聲與伴奏分開量）。沒有授權音樂時用 `media_kit.py score` 做純器樂，或本機合成（2026-12-06 實測音色重心約 405 Hz、低頻占比約 0.30，接近參考片）：`code-animation-video/scripts/synth_score.py --mood calm --bpm 100` → ffmpeg `lowpass=f=700,bass=g=12:f=110`；混音用 `video-processing-automation/scripts/mix_audio.py --target-lufs -14`（預設會在說話時壓低配樂）：混之前先用 ffmpeg `ebur128` 把配樂調到比旁白低約 15 LU，再用 `--music-volume 1`。
- 幾乎沒有音效（量到每分鐘不到 5 個，出現時峰值比人聲低約 9–15 dB）；圖卡出現最多配一個很輕的 `pop`（`"f0": 600, "f1": 900`）或 `click`（`"freq": 1800`），峰值比人聲低約 12 dB，音量照 `type-defaults.md` Type 04〈節奏與聲音〉的音效音量換算；可以完全不放。
- 響度約 −14 LUFS；量到的片真峰值在 −3～−4 dB，照做即可，至少不超過 −1.5 dB（驗證器的上限）。

## 交片前檢查

- 開場標題第一格就有、3–5 秒內收掉，沒有擋到眼睛。
- 深藍圖卡占片長的三到六成，每張圖卡只有一個主角。
- 字幕高度跟著版面換（近景與圖卡下緣不低於 y 1248、講者下移時約 45%），整句不左右跳；大關鍵詞一次只有一個詞；`npx hyperframes check` 沒有 `outside_safe_zone`。
- 停頓剪乾淨（沒有超過約 0.35 秒的空白），真峰值不超過 −1.5 dB。
- 交片說明列出選了風格 C、品牌欄的值，以及還是 TBD 的項目。
AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_STYLE_C_FAST_CUT_MD_8E35ADE46F

# video-creation-automation/references/type-defaults.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-creation-automation/references/type-defaults.md")"
cat > "{{SYNC_ROOT}}/skills/video-creation-automation/references/type-defaults.md" <<'AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_TYPE_DEFAULTS_MD_D736F862CB'
# 四類影片的預設值

寫 `SCRIPT.md` 與 `DESIGN.md` 時從這裡起手，不必每支片從零決定風格。

- **可以覆寫**：每支片的 `DESIGN.md` 開一節「與類型預設不同的地方」，逐條寫改了哪一項、改成什麼、為什麼。沒寫到的項目照這份。使用者明講的要求永遠優先。
- **出處**：數值與規則改寫自 `mathruffian-dot/claude-video-specs` 的三份類型規範（MIT；2026-11-28 對照 `1584c7a`），以自己的話重新整理。
- **Type 04 出處**：改寫自外部教材的廣告短片提示詞，以及同一份直播教材裡兩個剪輯案例的做法與踩坑（2026-12-06），只取策略、關卡、界線與修改方式；畫面規則改指向 HyperFrames 既有的 `types/launch.md`、`types/vertical.md`。〈畫面〉〈片尾〉裡的字幕樣式、數字對比、比喻物件與畫出動作的 CTA，另外參考一個 AI 教學短影音頻道的實際成片（2026-12-06 下載六支逐格量測：字幕時間碼、畫面變化、響度與低頻；只取通用做法，不取角色與品牌識別）。〈真人出鏡版〉與風格 A（`style-a-fast-cut.md`）另外量測同一位創作者的五支真人短片（2026-12-06 逐格量剪接、語速、響度與字幕的位置、大小、底框、顏色和進場；字型只比對字形特徵，改用免費的 Noto Sans TC）。風格 C（`style-c-fast-cut.md`）量自另一位知識型創作者的五支真人短片（2026-12-06 逐格量測，作法同上）。
- **刻意沒照收**：TTS 引擎、語速與音調參數（旁白一律走 `voice-reply --use narration`，順序見 `knowledge/聲音生成路由.md`）；配樂在旁白下壓低的比例（照 `gotchas.md`〈Narration, Real Recordings And Music〉的本機偏好）；Unsplash 直連（理由見 `video-types.md`）。
- 尺寸都以 1920×1080 計（Type 04 例外，見該節）。直式版另外分鏡，不從橫式裁切。

## 各類共通

- 字幕單行、一拍約 25 字內，太長就拆成兩拍（`gotchas.md`〈Captions〉）。
- 字型與公式放本機，播放時不連外（`gotchas.md`〈Assets〉）。
- 旁白稿的數字寫成國字，畫面照常寫阿拉伯數字。
- 畫面不加陰影堆疊、毛玻璃或漸層裝飾，除非下面明寫。

## Type 01 活動回顧

### 段落與節奏

| 段 | 佔片長 | 這段做什麼 |
| :-- | --: | :-- |
| 鉤子 | 15% | 一句金句字卡配空景，先讓人期待 |
| 鋪陳 | 25% | 準備、人物進場、交代地點 |
| 高潮 | 30% | 活動裡最好看的兩三個瞬間 |
| 轉折 | 20% | 遇到的難處或轉彎；沒有轉折就把情感再往深處推 |
| 餘韻 | 10% | 收尾金句字卡、留白、音樂淡出 |

- 場景數抓「片長秒數 ÷ 5」：一張照片最多停約 5 秒，所以 120 秒大約 24 個場景。
- 段落之間 0.5 秒淡到黑再淡入；不用擦除、3D 翻頁、輪播這類花式轉場。

### 畫面

- 色票：底 `#0A0A0A`；字卡用偏暖的米白 `#F5EFE2`；金 `#E8B14A` 只給進度條、章節編號與最高潮的時刻；字幕是白字 `#FFFFFF` 配 `rgba(0,0,0,0.6)` 半透明底。
- 色溫跟著情緒走：開場偏冷、高潮偏暖、收尾回到中性，不要整支片同一個色溫。
- 字型：字卡用襯線粗體（Noto Serif TC，700–900，約 48–92 px）；字幕用 Noto Sans TC 400；章節編號用細的等寬字（`fetch_fonts.py` 會放 DM Mono）。用 `code-animation-video/scripts/fetch_fonts.py <草稿資料夾> --noto` 把字型放進 `assets/fonts/`。
- 鏡頭：每張照片慢慢推近，從 1.00 線性放大到 1.06–1.08，這一拍做完為止。推的方向跟著情緒：出發的畫面往右、低潮往下沉、終點或有光的畫面往光源。不用快速縮放、旋轉或 3D 翻轉。

### 字卡

- 一頁一句、12 個字內；放正中或下方三分之一，四邊留空、不貼邊。
- 淡入 1.5 秒、淡出 1.0 秒。
- 只加一層柔和的文字陰影（`0 2px 24px rgba(0,0,0,0.55)`）幫助閱讀；不用色塊底、螢光色、emoji、漸層字或描邊字。要強調的字改用純白，和米白拉開。

### 字幕與介面

- 字幕在底部約 7% 高度、置中；半透明黑底、圓角 6 px、內距 12×24 px，寬度最多 80%。一句一句整句出現，不做打字機或逐字高亮。字卡和字幕分在不同層，位置永遠不重疊。
- 左上角章節編號，格式 `01/10 — 標題`；底部 2 px 的金色進度條；片尾停在最後一格。

### 聲音

- 整支片只用一首配樂，前奏對鉤子、副歌對高潮，結尾淡出。
- 不照收上游「有旁白時配樂壓到 30%」：照本機偏好，配樂固定低於人聲約 20–26 dB、結尾約 1 秒淡出，開工前用兩三段短樣本讓使用者選。

### 旁白文案

- 每段一到兩句，念完不超過 4 秒。
- 以第二人稱「你」拉近觀眾，少用「我」。
- 寫成散文句，不條列；押韻或對仗加分。結尾留白，不要從頭講到尾。
- 不做行動呼籲：這是紀錄，不是廣告。

## Type 02 教學影片

### 結構

- 時間照 SOIL 的三段分：引起動機 15–20%、維持注意 60–70%、喚起行動 15–20%。
- 每頁只有一個主重點；同一種頁面角色（例如「定義」「例題」「迷思」）最多佔全片四分之一。
- 每支片安排二到三個關鍵動畫：把數學結構一步步建起來（因數樹、文氏圖、坐標系）、把各觀念連成知識地圖、把算式一步一步拆開。

### 畫面

- 三明治配色：封面與結語用深色 `#1A1A1A` 當底；內容頁底色米黃 `#FAF7EE`、卡片 `#F2EDDC`、文字 `#1A1A1A`。
- 上游作者半年內的教學影片（2026-11，3 集，畫面逐格取色）實際用的是同一路配色：米色紙底 `#F2EDE0`、黑字 `#1F1C19`、金黃 `#F3C341`（步驟圓點、標記底色）、朱紅 `#E0442A`（大數字、警示）、藍 `#3C7BC6`（點綴），卡片白底黑框、照片卡白框斜放、字幕放在下方深灰底框；要照他現在的樣子做時用這組，否則照下一條。
- 強調色最多兩種：藍綠 `#0E7C7B` 給概念名詞（第一強調），橘 `#E36414` 給重點數字（第二強調）；金 `#C8941F` 只做點綴，全片最多兩處。
- 字型：源石黑體。`fetch_fonts.py` 放的是粗體 B，預設全片用它；想讓標題更重、內文更細時，再從同一個 OFL release 加 H（900）與 M（500）。
- 字級（px）：封面與金句 168–260、頁標題 120–140、副標 80–96、內文 48–64、註解與章節編號 24–32；行高 1.15–1.45。
- 版面要滿，和活動回顧相反：內距上 56、左右 80、下 120 px，內容至少填滿畫面八成；字卡與圖對齊同一組基準線。
- 介面：左上角章節膠囊（藍綠底白字，`01 / 12 — 章節名`）、底部 5 px 藍綠進度條、字幕條。
- 字幕：距底 30 px、寬度最多 88%、`rgba(26,26,26,0.92)` 底白字、圓角 10 px、30 px 粗體。切頁時舊字幕留到新字幕出現才換。

### 動作與時間

- 一個動作 0.5–1.5 秒；逐項出現時每項間隔 0.4–0.6 秒；動作做完至少停 1.5 秒讓人看懂。說不出「這個動作讓學生多懂了什麼」就刪掉。
- 頁長是那一頁旁白的實測長度再加 2–4 秒（照語音實際起訖量，見 `gotchas.md`〈Narration, Real Recordings And Music〉）。

### 數學

- 有算式、數字推導、幾何圖或函數圖時，交付前必過數學檢查，紀錄用 `code-animation-video/scripts/math_check.py`（見 `SKILL.md`〈Verification〉）。
- 公式用本機 KaTeX 排版，不用圖片。

### 聲音

- 量自上游作者半年內的教學影片（2026-11，3 集，人聲與伴奏分開量）：配樂全程鋪底（占 89–98%），比旁白低約 19–20 dB，說話時只壓低 2–3 dB，幾乎是固定音量；音色溫暖柔和（重心約 1 kHz）、拍子不明顯。
- 音效很少：每分鐘 1–2 個，只放在段落轉換，出現時比旁白還響約 7–9 dB；其他時間不加。用 `sfx_synth.py`：小段落 `chime`（`"freqs": [1046.5, 1318.51, 1567.98], "dur": 0.6, "tau": 0.25`），大段落 `impact`（`"dur": 0.9`）；音量照 Type 04〈節奏與聲音〉的音效音量換算。
- 本機合成做法（2026-12-06 實測重心約 840 Hz、低頻占比約 0.23，三種配方裡最接近；合成的拍子比參考片規律）：`code-animation-video/scripts/synth_score.py --mood bright --bpm 86` → ffmpeg `treble=g=5:f=2500:t=s`；照 Type 04〈節奏與聲音〉先量再混，配樂調到比旁白低約 20 LU，用 `video-processing-automation/scripts/mix_audio.py --no-duck --music-volume 1 --target-lufs -14`。

### 旁白文案

- 每頁一到四句，念完 8–25 秒。
- 第三人稱的口語講解為主，少用「你」；講到重點時用一句口頭提示帶出來，例如「我們說⋯」「注意⋯」「這就是⋯」。
- 補畫面沒說的「為什麼」，不照念投影片上的字。

## Type 03 社群科普

沿用 Type 02 的字型、色票與動作節奏，另加一個亮黃 `#FFD23F`，只用在鉤子的強調字、進度條尾端與便利貼這類點綴。

### 結構（由淺入深）

| 段 | 佔片長 | 這段做什麼 | 建議版面 |
| :-- | --: | :-- | :-- |
| 鉤子 | 5–8% | 前 3 秒丟出一個問題或反常識的說法 | L5 |
| 比喻 | 15% | 用生活裡的東西類比 | L2 |
| 機制 | 35% | 拆開原理，多用圖解 | 多頁 L4 |
| 反轉與應用 | 30% | 「不是 X，而是 Y」，再給幾個做法 | L5、L6、L4 |
| 結語 | 10% | 一句金句 | L5 |

### 版面庫

全片至少用 5 種，相鄰兩頁不用同一種。`SCRIPT.md` 每頁標代號。

| 代號 | 樣子 | 用在 |
| :-- | :-- | :-- |
| L1 全版照片 | 照片鋪滿，蓋一層 `rgba(0,0,0,0.5–0.7)` 暗化，上面放章節標題 | 段落之間的過場 |
| L2 左右並列 | 左照片、右文字各半；照片不暗化，右緣用漸層淡進文字欄 | 引入概念 |
| L3 圖示陣列 | 2×2 或 3×1 的格子 | 列舉幾點建議 |
| L4 圖解置中 | 一張 SVG 圖解，分階段出現 | 機制、流程、節點關係 |
| L5 純大字 | 深底，字級 180–260 px | 鉤子、反轉、結語（這三處一定用） |
| L6 對比並排 | 左右兩欄，中間夾約 80 px 的箭頭欄 | 前後對比、數字比較 |

- 12 頁左右的片可以抓：L5 兩到三頁、L4 三到四頁、L2 兩頁，L1、L3、L6 各一頁。
- 至少一張照片（L1 或 L2）；同一主題的照片色調一致；直式照片用 `object-fit: cover` 置中裁。

### 字幕與介面

- 社群常靜音播放：字幕自己就要讀得懂。36 px 粗體、距底 50 px、寬度最多 90%、內距 18×40 px、圓角 12 px、行高 1.4，深底白字。
- 底部進度條加粗到 8 px，從藍綠漸層到亮黃，讓人知道還剩多久。
- 結尾可以加一句預告（「下次聊⋯」），不是必要。

### 旁白文案

- 旁白可以比字幕多一點補充；字幕保留旁白那句話的意思。
- 鉤子要夠衝，用「為什麼⋯」「不是⋯而是⋯」這類句子，不要溫吞開場。
- 片長不超過 3 分鐘。

## Type 04 手機短片

直式、15–60 秒、在手機上看的短片，用途有兩種：推廣一個產品、課程或服務，或傳達一個觀念、一個知識。兩種用同一套關卡、畫面、品牌欄與真人版；不一樣的地方寫在各段的「傳達知識時」。使用者可以指名一套風格（目錄在 `short-video-styles.md`），沒指名時照該檔〈怎麼選〉。規則衝突時的先後照 `short-video-styles.md`〈規則衝突時〉。下面〈畫面〉〈節奏與聲音〉〈片尾〉每套風格都照，風格檔（`style-a-fast-cut.md`、`style-b-fast-cut.md`、`style-c-fast-cut.md`）寫到的以風格檔為準。同樣是傳達知識，要橫式或 2–3 分鐘的用 Type 03；60 秒以下的橫式知識片也用 Type 03，段落照比例縮短（風格庫的風格只有直式）。

短片好不好，多半在動手前就決定了，所以這一類比其他類型多三道關卡。畫面怎麼做以風格檔和這一節為主，HyperFrames 的 `types/launch.md`、`types/vertical.md` 補沒寫到的事；安全區照 `vertical.md`，一定要過。

- 尺寸：1080×1920 直式。使用者沒說手機或直式平台時先問，不自己改比例。
- 投放平台要的是影片檔，成品就是 MP4，不必再問「只要預覽嗎」。
- 色票與字型：不沿用 Type 01–03，照使用者的品牌色與既有視覺規範，這不算偏離預設；沒有規範時自己提的那一組，才寫進「與類型預設不同的地方」。品牌欄的欄位照 `short-video-styles.md`〈品牌欄〉，預設值照選定的風格檔；動畫版和真人版用同一組。
- 使用者的螢幕錄影、操作錄影是這支片的素材，仍然走本技能；要剪的是一支已經完成的影片，才轉 `video-processing-automation`。
- 橫式螢幕錄影放進直式畫面時，局部放大到正在操作的那一塊（`launch.md` 的「把動作拉出來」），屬於「要做手機短片」這個要求的一部分，不必另外問；不拉伸、不切掉游標正在用的地方，並在素材對應表註明哪幾幕放大了哪一塊。照片與人像的裁切仍照 `SKILL.md` Guardrails 先問。
- 字幕切法（每套風格共用）：各類共通的「一拍約 25 字」是橫式的數字；直式一拍約 1 秒（0.6–1.6 秒）、5–7 字最常見、上限約 11 字，畫面上的主張句約 8 字（`vertical.md`）。一句話照語意切成兩三拍（例如「每天多出的／半小時／其實來自這一步」），不把一整句塞進一拍；第一行字在 0.3 秒內出現，畫面上的大字卡可以代替這一拍字幕，停留也可以超過 1.6 秒。旁白語速約每秒 5.5–6 字。風格檔有自己的拍長、字數或出現方式時照風格檔。燒在畫面上的字幕之外，另交一份字幕檔（SRT），讓使用者上傳成平台字幕（給搜尋與無障礙用）；平台會自動顯示字幕時，提醒使用者預設關掉，免得和燒錄字幕疊成兩份。
- 字幕的樣式與位置照選定的風格檔。
- 不用 AI 生成的人物、辦公室場景或抽象人物插畫，冒充真實使用者或真實場面。

### 關卡一：切角選單（選定類型之後、寫 `SCRIPT.md` 之前）

- 先補齊還不知道的資訊，一輪最多六題，對話或檔案裡已經有的不再問：要推廣的東西或要傳達的觀念、希望觀眾看完做什麼或記住什麼、受眾與他最常卡住的情境、片長與投放平台、品牌色與視覺規範、手上的真實素材、喜歡的一兩支參考片。`SKILL.md` 第 3 步的通用題（授權與個資、真人錄音或 AI 旁白）也算在六題裡；上面這些資訊都已經知道時，切角選單可以和剩下的問題同一輪交。之後每一輪提問也照六題上限；同一份素材或同一個決定底下的細項算一題，一題最多帶三個小問，再多就留到下一輪。
- 問素材時順便分三堆：一定要出現的、可以拆開重畫或調換順序的、完全不能碰的。規格（比例、秒數、要不要配樂與卡點、字多還是字少）在動手前一次問齊，不要做完第一版才補；已指名風格時，比例、配樂份量、字多字少照風格檔，不再問（`short-video-styles.md`〈怎麼選〉）。
- 使用者給了產品網址，就自己去讀上面的封面、名稱與文案，不必請他再貼一次。
- 使用者只用形容詞描述想要的感覺（「高級一點」「有科技感」）時，請他指一支影片或一個網站的某一段當參考；看得到的效果比形容詞準。
- 接著提 3–6 個切角。一個切角＝一個受眾＋一個具體卡關，各用一行寫出：開場畫面、痛點、怎麼解、CTA（傳達知識時改成看完要記住的那一句）。使用者選定一個才往下寫腳本。
- 切角講的是某個人遇到的一個困擾，不是產品目錄；寫成「這門課有哪些單元」就是走錯方向了。傳達知識時也一樣：從某個人卡住的那一刻講起，不是把知識點條列出來。
- 切角裡描述受眾的數字（例如「每週花三小時整理紀錄」）是受眾設定，可以照樣寫進旁白與字幕，拿來描述受眾（「如果你每週也花三小時⋯」）；要做成會跑的計時、圖表，或寫成「平均」「多數人」這類統計說法，就要有出處，照〈畫面〉的數字規則。

### 關卡二：素材對應表（和 `SCRIPT.md` 一起交）

- 一列一幕：這一幕要讓觀眾相信什麼、用哪個素材、素材已經在手上還是要補、必要或可選。
- 評價、成果、人數、功能只能來自使用者提供的素材。沒有就留空，改提一個可以實際拍或錄的畫面（操作錄影、作品截圖、更新紀錄），不寫「很多學員都說」這類補位的句子。
- 對課程來說，「試聽課會教什麼」「學完能做到什麼」也算功能，一樣要有使用者的素材或確認才寫。
- 傳達知識時，每個事實、數字和引用都要有出處，照 `research-evidence.md` 把證據表帶進 `SCRIPT.md`；查不到出處的就不放，或改寫成清楚標明的個人經驗。全部是使用者自己的經驗與紀錄時，證據表的來源寫「使用者紀錄（單一個案）」，畫面與字幕也這樣說，不寫成通則。
- 素材比秒數多時，刪素材，不縮短每一幕的停留時間。
- 真實素材撐不滿信任段時，改用可以實拍的證明（例如同一份資料手動做與用產品做的計時對照，數字照錄影實際結果填），或把片長縮短、拿掉信任段；不用文字假裝有人推薦。段落比例因此改動時，在 `SCRIPT.md` 寫明，`DESIGN.md` 的「與類型預設不同的地方」再記一次。

### 段落

| 段 | 佔片長 | 這段做什麼 |
| :-- | --: | :-- |
| 卡關瞬間 | 約 10%（至少涵蓋前 3 秒） | 受眾一看就認得的卡住畫面；第一格就要有，不放 logo 或黑畫面 |
| 問題與解法 | 約 40% | 讓人看懂卡在哪、產品或方法怎麼解，用正在操作的畫面或會動的圖解呈現 |
| 信任（證明） | 約 35% | 使用者給的評價原句、作品或更新紀錄；沒有時用可以實拍的證明 |
| 片尾 | 約 15% | 見下方〈片尾〉 |

- 傳達知識時，「信任」段改成「例子與證據」：一個實際的例子、一次實測，或有出處的資料。

- 分鏡每一幕都寫到動作：畫面上是什麼東西、它怎麼動、動完停在哪。只寫「出現書封」不夠。每一幕取一個名字（例如「卡關瞬間」「贈品登場」），之後的節奏表、候選畫面與修改都用這個名字指稱；HyperFrames 的 `STORYBOARD.md` 標題本來就是「名稱＋秒數區間」，照它寫即可。

### 界線清單（`SCRIPT.md` 核准之後、`DESIGN.md` 定稿之前）

沒講到的界線，模型會自己挑，常挑到使用者不要的（例如沒指定底色，就做成深色加綠色）。把還沒定的項目列出來一次問完，答案寫進 `DESIGN.md` 的「不要清單」與「必用清單」：

- 底色與整體色調（要「全部」一致時，連同「不要哪個顏色」一起記下）；
- 字體；
- 品牌人物、logo、商品圖從哪個檔案取，不自己重畫；
- 完全不能碰的素材：記成「任何地方都不加效果」，不是只禁止某一種效果。只說「不要淡化」時，模型常改用閃光、模糊這類別的效果，一樣算碰了。「效果」指任何會改到畫素的處理（淡化、模糊、調色、加光、裁切、遮罩）；整張等比例移動、進場、停住不算，可以用。螢幕錄影的局部放大與模糊進場是 Type 04 的正常做法，只有使用者把那段錄影列進「不能碰」時才不做；
- 不要出現的資訊（網址、簽名、價格等）：要刪的和要加的一樣明列；
- 不要的效果（光暈、粒子、英文小標等）。

### 關卡三：候選畫面（`DESIGN.md` 核准之後、做整支之前）

- 每一幕先做一到三個候選畫面，加上編號排成一張總覽圖（`code-animation-video/scripts/sheet.py`，或 HyperFrames `snapshot --review`），讓使用者勾選；沒被選到的不做成片段。
- 總覽圖照手機上的實際大小看，每格約 360 px 寬。
- 風格還沒定（畫法、明暗、角色長相）而使用者想比較時，先做兩三種風格各約 10 秒的小樣讓他選，選定了整支沿用。使用者說「你決定」時，直接提一組寫進 `DESIGN.md`，到候選畫面再調，不必先做小樣。
- 勾完候選畫面，先做一段樣片（前兩三幕、約 8–15 秒，有配樂就連配樂一起）給使用者看，方向對了才做整支。樣片收到的意見寫成全片規則記進 `DESIGN.md`，後面每一幕照做，不要只修樣片那幾秒。

### 畫面（HyperFrames 兩份指引之外的補充）

這一節每套風格都照；風格檔寫到的（例如配色、底色、進場與轉場）以風格檔為準。

- 截圖要看得出有人在用：游標移動、打字、選取、捲動、畫面狀態改變。整張截圖只做平移或縮放不算。
- 每一幕都要有一件會動的事；一幕從頭到尾只有字卡靜止在畫面上，就重做那一幕。
- 關掉聲音從頭看一遍：只靠畫面也看得懂在講什麼。整支變成字卡輪播就是失敗，畫面要靠動畫說事，字只負責補充。
- 開場：前 3 秒內要出現卡關瞬間，或一組對比的前半；整組對比數字或承諾在 5 秒內講完（「同一份報表，手動要一小時，換個做法三分鐘」），接著用轉折（「可是」「其實」）帶進解法。常見畫面有兩種：受眾熟悉的生活情境加一個會跳動的時間標記（例如「23:00 還在加班」，時鐘快轉）；或一句反常識、自己點破自己的話，配滿版大字。要展示「做得出很多樣子」時，可以讓前 3 秒每 0.2–0.4 秒換一種畫風，字幕維持同一句。第 0 格是平台的社群縮圖（HyperFrames `types/vertical.md`）：畫面上的字、卡片與人臉在第 0 格就已經在定位，進場動畫（淡入、模糊轉清楚、彈入、縮放）從第 0 格之後才開始；交片前抽第 0 格放大看一次。<!-- 2026-12-08 改寫（2026-12-06 Type 04 試作），原句：第一格可以從模糊在 0.3 秒內轉清楚。 -->
- 一個畫面只放一個主角（一張介面卡、一組數字對比、一個比喻物件），其餘留白；底色照風格檔。
- 介面放進簡化的視窗框（瀏覽器框、檔案樹、資料卡片），只留這一拍要看的部分，游標看得到。
- 快慢、前後的差別用會動的數字演出來：計時器跑秒、數字從 0 跳到結果、進度條、兩欄對比定格。數字一律來自實測或使用者的素材，畫面上同時標一行出處（例如「資料來源：官方公告（日期）」）。單次實測的數字用客觀寫法（「實測：手動 42 分鐘」），不要寫成觀眾自己一定會花的時間。
- 抽象概念用一個日常物件比喻（例如鑰匙開門、新人第一天抱著一疊文件），比喻物件要一眼看懂，一個概念只用一個。
- 要列好幾項時，一項一項出現，打勾或亮起；最後一格可以留一個問號卡，接下一句。
- 角落可以放一個小小的品牌標，全片固定不動、不擋內容，位置照風格檔。說明者角色只用使用者自己品牌的角色；沒有就用介面與物件說事，不另外生成人物。
- 畫面標題與字幕分工：標題寫這一幕的結論，字幕跟著旁白；同一整句話不同時出現在兩個地方。數字、名稱這類短標籤（例如字幕講「42 分鐘」、畫面計時器顯示 42:00）不算重複。大字卡、強調橫條或片尾卡和旁白講的是同一句時，那幾拍收起燒在畫面上的字幕，SRT 字幕檔照舊保留完整旁白。
- 拿掉只為好看的英文小標、單元編號與重複的資訊。
- 評價原句、等式這類要讀的長字，停到讀得完為止：用 HyperFrames `check` 的 `line_unread` 確認；不夠就延長停留或刪字，不縮小字。
- 全片的色彩與轉場規則一致。參考片只借構圖、節奏與動效的想法，不照著做。

### 節奏與聲音

- 先照旁白與字幕排時間，再對音樂。以旁白為主的短片，配樂用持續墊底、沒有強節拍的氛圍音樂就夠了，節奏跟著旁白走，不必卡拍；改成強節拍配樂時，重要的出現與切換才落在拍點上（`npx hyperframes audio <檔> --json` 輸出的 `beats`）。
- 要用強節拍配樂卡拍、但還沒選曲時，先用 120 BPM（一拍 0.5 秒）排，曲子定了再照實際拍點重排；墊底的氛圍音樂不需要這一步。
- 交片響度：整體約 −14 LUFS、真峰值不超過 −1.5 dB（`verify_voice_delivery.py` 的上限；AAC 編碼會把真峰值推高約 0.2 dB，自己跑 loudnorm 時 `TP` 設 −2，`mix_audio.py` 已是 −2）<!-- 2026-12-08 改寫，原為「真峰值不超過 −1 dB」 -->，配樂固定比旁白低約 20–26 dB（`gotchas.md`〈Narration, Real Recordings And Music〉；選了風格時配樂份量照風格檔，例如風格 A 只低約 8–10 dB）；用 `npx hyperframes audio <檔> --json` 量完寫進交付說明；用 HyperFrames 調音量時，`normalize-audio` 要帶 `--lufs=-14`（它的預設是 −16）。用 `mix_audio.py` 混時，它的 `--music-volume` 預設 0.16 實測會讓配樂比旁白低約 34 dB（壓低模式說話時再低約 8 dB），比任何一套風格都小聲：混之前先用 ffmpeg `ebur128` 量旁白與配樂各自的 LUFS，把配樂調到風格要的差距（壓低模式要多留約 8 dB，例如說話時要低 21 dB 就先調到低 13 LU），再用 `--music-volume 1` 混，混完再量一次。音效音量換算（2026-12-06 用 −14 LUFS 的旁白實測）：`sfx_synth.py cues` 會把整條音效軌調到 `target_lufs`，所以音效越稀疏每個越響——每 4 秒一個時 `target_lufs -14` 的峰值約比旁白平均低 10 dB，`target_lufs` 每加 6 峰值就加 6 dB，同一個 target 下音效數量減半峰值約高 3 dB；照風格要的峰值（風格 B 約 −7 dB、風格 A 約 0 dB、風格 C −9～−15 dB、Type 02 段落轉換約 +7 dB）算出起點，混完聽一遍不蓋過字。
- 強調音效不壓在關鍵句的字上（每套風格都照）：峰值接近人聲的音效（例如風格 A 橫條與速度線的 `whoosh`）放在那句開口前的空隙，畫面上的強調手法跟著提早一點進場；空隙不夠就拿掉音效。2026-12-06 試作時，一個和人聲一樣大的 `whoosh` 正好蓋在全片最重要的那個詞上，把成片人聲分出來再聽寫，那個詞被聽成別的字。混完用 `media_kit.py stems` 分出成片的人聲聽寫一次，被蓋住的字會在這一步現形。
- 使用者用感覺描述配樂（「不要太可愛，要像在講知識」）時，自己換算成具體配器並回報換了什麼（例如拿掉木琴、撥弦，改柔音鋼琴加低音），不要反問他要哪種樂器。

### 片尾

依序挑，用不到的就省略：有出處的數字、真實的產品封面、一句主張、清楚的 CTA、真的相容的工具圖示（用對方公開的官方圖示，不自己重畫）。每一項都要能查證，找不到出處的數字不放。

- 傳達知識時，用一句話收重點；CTA 可以省略，或改成不用送東西的動作（收藏、把問題留在留言區）。
- 不一定要 logo 片尾：最後一兩拍用一句話收主張（「差別就在這三分鐘」），畫面把主張演出來（例如兩欄計時對比停在結果、標籤換掉而資料夾還在），停留長短照風格檔；或指向說明欄裡的資源（「範本放在說明欄，下載就能用」）。
- 有 CTA 時，把觀眾要做的那個動作畫出來：留言框裡已經打好要留的關鍵字、報名卡上的按鈕亮起。片尾卡的 CTA 和貼文文案照定案那一句寫，一字不改；口播可以講得口語一點，但關鍵字、要做的動作和會拿到的東西都要和片尾卡一致。

### 真人出鏡版

使用者（或品牌代表人）要親自出鏡時用這一節；上面的關卡、界線與片尾規則照用。字幕的切法、時機與 SRT 照 Type 04 開頭「字幕切法」那一條，和畫面標題的分工照〈畫面〉，字幕的樣式與位置照選定的風格檔（`short-video-styles.md`）。真人畫面要使用者自己錄，錄好的素材仍是這支片的原料，走本技能；去停頓與上字幕這幾步借用 `video-processing-automation` 的 `smart_cut.py` 與 `transcribe_preferred.py`。

- 使用者說「自己錄口播」「自己配音」時，先確認是露臉還是只錄聲音。只錄聲音：`SCRIPT.md` 核准後就請他錄，交給他下面清單裡收音的那幾條；畫面照所選風格的圖卡做全片（風格 C 先跟使用者確認），時間照實際錄音排。
- 先選形式：
  - 單人口播：講一個做法或觀點。
  - 雙人對談：要借另一個人的經驗或專業建立信任。
- 拍攝前交給使用者一份清單，錄之前就講清楚，不要錄完才補：
  - 直式 1080×1920、30 fps；手機或相機能錄 4K 就錄 4K，之後才有裁切推近的空間。
  - 胸上近景，眼睛在畫面上三分之一（真人的風格 A、C 都用這個構圖；選定的風格檔另有構圖要求時照風格檔），鏡頭放在眼睛高度或略高，看鏡頭、不看螢幕。
  - 柔光從臉的正面或斜前方來（窗光就很好）；背景有層次但不雜亂。
  - 收音用領夾或指向麥克風，靠近嘴、在安靜的房間錄。
  - 一句話一口氣講完，句與句之間停一拍，方便剪；開場那一句多錄兩三種講法。
  - 對談時兩人各一支麥克風；只有一台機器就用廣角錄全景，之後裁成單人特寫。
  - 畫面裡出現的其他人（來賓、學員、舊照片裡的人）先取得同意，照 `SKILL.md` Verification 的肖像規則處理。
  - 剪輯時可能裁切推近、把畫面往下移或去背（看選定的風格），這些都會動到人像，照 `SKILL.md` Guardrails 要另外同意：在這份清單裡用一句話問一次（「裁切、移位或去背你的畫面」），同意就整支適用。不同意時，要換景別的風格就請他每句用近景和特寫各錄一次；已經錄好就維持同一個景別，改靠操作畫面或圖卡換畫面。
  - 衣服或背景的顏色會撞到品牌色、或已知不要的顏色時，在清單裡先提醒；疊在身上的元素也算，例如風格 C 的紅色開場標題疊在胸口，就請他避開紅色上衣。
- 什麼時候開拍：`SCRIPT.md` 核准後就可以開拍，不必等 `DESIGN.md`；界線清單趁使用者拍攝的空檔問。關卡三的候選畫面用實拍素材做，素材到齊才開始。
- 素材已經錄好時（使用者第一句就說錄好了）：
  - 第一輪就問上面清單裡還沒問過的同意（裁切、移位或去背），以及能不能上傳轉字幕（見下一條）；拍攝清單改成「下次拍攝參考」附在交付說明，不擋流程。
  - `TOOL_EVALUATION.md` 驗證通過後，先轉逐字稿、試剪去停頓：這兩步是讀素材，可以在 `SCRIPT.md` 之前做。
  - 切角改成從逐字稿挑：第一秒放哪一句、強調哪幾句、刪哪幾句。
  - `SCRIPT.md` 寫成剪輯腳本：保留的句子與順序、剪點、要補的畫面（操作錄影、圖卡），字幕照實際講的話。
  - 錄好的話裡有沒有證據的主張（成果、數字、「大家都說」）：在剪輯腳本標出來，請使用者選剪掉、補素材，或重錄成清楚標明的個人經驗；字幕不改寫成和口播不一樣的意思。
- 轉字幕：使用者為了公開這支短片自己錄的口播，照 `transcribe_preferred.py` 的預設路線走，交付時寫明實際用了哪個引擎。錄音裡有其他人（來賓、學員）或講到還沒公開的資料時，先問能不能上傳雲端，不行就改用本機 faster-whisper。轉字幕算讀素材，可以在 `SCRIPT.md` 之前做。
- 剪接與組裝：
  - 先用 ffprobe 看素材的 `color_transfer`、`pix_fmt` 與幀率：`arib-std-b67`（HLG）或 `smpte2084`（PQ）是 HDR，10-bit 也要處理。先轉成 BT.709 SDR、`yuv420p`、固定 30 fps 的 H.264 代理檔再剪，例如 `-vf zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p -r 30 -c:v libx264 -crf 18 -g 30`。這台的 ffmpeg 有 `zscale` 與 `tonemap`，但還沒用 HDR 樣本實測，先抽一格和原檔比顏色。要裁切推近時，代理檔保留 1440×2560 以上。
  - 去停頓用 `smart_cut.py`，`--margin` 從 0.1s 試起；片長不到約 70 秒可以直接剪全片，不必另外試剪。剪完用 ffmpeg `silencedetect` 或逐字稿的詞間空白檢查，空白不超過風格檔的上限。
  - 同一句的多個版本、口誤與重講：照逐字稿找出要留的那一次，用 `clip_cut.py`（tool catalog 的 `edit-ffmpeg-clip`）剪。
  - 剪好的整條影片當 HyperFrames 的底（一個 `<video>`，關鍵格間距在一秒內），推近、下移用外層容器做，字幕與圖卡疊在上面，本機算圖。HyperFrames 不能用時，用 ffmpeg 疊 ASS 字幕與圖卡；不要用 `record_html.py`，它的假時鐘管不到 `<video>`。
  - 代理檔與中間檔放 `$AGENT_DATA_HOME/project-runtimes/<專案名>/`，成品才放回專案資料夾。
  - 螢幕錄影裡有別人的姓名或私人資料：進 HyperFrames 前先用 ffmpeg 對固定區域打馬賽克（`edit-ffmpeg-clip`）。使用者把那段列為「不能碰」時兩條規則衝突，先問他，或請他用假資料重錄。
  - 素材已經燒了字幕（別人剪過或從平台下載的片）：遮掉或模糊舊字幕會動到畫面，先問使用者（界線清單的「效果」）。不要把那一條整片補成同一個顏色，皮膚和衣服交界會留下黑塊；改成依旁邊是皮膚還是衣服分區補色，再對舊字幕那一條的固定範圍柔化（模糊）。範圍每一格都一樣，不跟著舊字幕換句閃動；範圍收窄，不切到衣服上的圖案或字。做完抽幾格前後對照給使用者看（2026-12-06 試作）。
- 工具評估與驗證：
  - `TOOL_EVALUATION.md`：只借處理技能的腳本時，`route-video-processing` 填 not-needed，借用的腳本記在 `edit-auto-editor`、`edit-ffmpeg-clip` 與 STT 那幾列；品牌欄的 TBD 照 `short-video-styles.md`〈品牌欄〉的寫法。
  - 人聲驗證：真人錄音沒有合成引擎，照 `voice-reply`〈Verify Before Delivery〉跑 `verify_voice_delivery.py --media <成品> --script <剪輯腳本保留的句子> --loudness -14`，不帶 `--engine` 與 `--line`；只做逐字稿、聽寫清單與響度三項，交付說明註明前兩項不適用。
  - 關卡三的候選畫面用實拍素材做，可以比的是：版面（講者全螢幕、操作畫面、子母畫面、分割或下移加卡片）、開場標題或封面、強調拍與橫條的樣子、字幕高度。
- 成片的樣子（剪接節奏、版面、字幕、強調手法、開場與片尾畫面、聲音、品牌欄）全部照選定的風格檔（目錄在 `short-video-styles.md`），從頭到尾套用；每個效果用哪個工具、什麼參數，照風格檔的〈用現有工具做出這套效果〉（風格 A 已寫）；`DESIGN.md` 的寫法見 `short-video-styles.md`〈品牌欄〉最後一條。
- 開場句型：
  - 命令式的否定：「不要再花一整晚對報表」。
  - 直接送東西：「這份範本整包送你」。
  - 直接講成果數字：「我的○○已經超過兩萬人」（數字要是使用者自己的實際數字）。
  - 對談片從來賓最有料或最有爭議的一句開場：從中段剪出來放在第一秒，再接回對談開頭。
  - 問出受眾常見的痛點。
- 結尾：可以看著鏡頭、指向留言區，講「留言○○，我把⋯傳給你」。這只能用在使用者真的會送出那份東西、也安排好怎麼送的時候，送的內容寫進貼文文案。

### 每一版交片時

- 附一張節奏表：每一段的秒數區間、這段放什麼、對應的幕名（例如「0–4 秒　卡關瞬間：問句淡入淡出」）。使用者看表就能指著某一秒說要改。
- 逐條回報這一版改了什麼，對應到使用者上一輪的哪一句話。
- 要同時交 16:9 與 9:16 時，先把一個比例修到定案，再做另一個；之後的修改兩個比例同步改。在直式想到的好做法（例如一次只亮一個重點），回頭也套到橫式。第二個比例沿用同一份 `SCRIPT.md` 與素材對應表，兩種版面都寫在同一份 `DESIGN.md`；候選畫面只補版面有變的幕。

### 貼文文案（和成片一起交）

- 兩三句講這支片的重點，冷門名詞補一句白話解釋，附上報名頁或完整長片的連結，加一兩個標籤。CTA 和片尾同一句，不在文案另外加新的承諾或數字。

### 交付之後

- 把這支片確認過的界線、風格、節奏與音樂決定，整理成一節「沿用規格」放進專案的 `DESIGN.md`。同一個品牌的下一支短片先讀這一節，不從頭問。品牌欄的值（標誌、品牌色、名片卡、片尾行動）寫回使用者的品牌設定；「沿用規格」只放這個系列自己的節奏、界線與音樂決定，品牌欄那幾項寫「見品牌設定」。

### 旁白文案

- 對著選定的那一個受眾講，用第二人稱「你」。
- 一句只講一件事；CTA 只叫觀眾做一個動作，不同時要他追蹤、留言又購買。
AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_TYPE_DEFAULTS_MD_D736F862CB

# video-creation-automation/references/video-types.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-creation-automation/references/video-types.md")"
cat > "{{SYNC_ROOT}}/skills/video-creation-automation/references/video-types.md" <<'AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_VIDEO_TYPES_MD_E030221008'
# Video Types

Choose one type before writing the script. Each type's defaults (section shares,
palette, fonts, layout library, title-card and caption styles, narration copy
rules) are in `type-defaults.md`; a video's `DESIGN.md` may override any of them.

## Type 01: Event Recap

Use for a completed activity or event that should become a short emotional recap.

- Typical length: 60-180 seconds.
- Typical scenes: field trip, workshop, ceremony, sports day, community event,
  marathon, graduation, wedding.
- Core elements: narration, large title cards, BGM, emotional pacing.
- Structure: Hook, Setup, Peak, Turn, Echo.
- Visual rules: 16:9 by default, gentle Ken Burns motion, slow fades, warm
  highlight color, one title-card sentence per page.
- 節奏上限：每張照片最多停約 5 秒（太久會拖，太短看不清）；字卡一頁一句、
  12 個字以內，放不下就拆成兩張字卡。
- Asset preference: real event photos first, generated fill-in images only when
  gaps are clear and approved.

## Type 02: Teaching Video

Use for explaining a school or knowledge concept so viewers can understand and
apply it.

- Typical length: 3-8 minutes.
- Typical subjects: math, science, social studies, concept explanation.
- Core elements: SOIL-style teaching logic, animated visual explanation, TTS or
  human narration.
- Structure: concept positioning, context positioning, page architecture,
  cognitive clarity, visual style, composition.
- Visual rules: dense but clear information, step-by-step reveals, diagrams,
  formulas where needed, strong alignment and readable subtitles.
- Math rule (mandatory): verify every formula, calculation, diagram, label, and
  unit on the rendered frames and record it with
  `code-animation-video/scripts/math_check.py`; a video with math on screen is
  not finished until `verify` prints `RESULT PASS` (see `SKILL.md`
  Verification).

## Type 03: Social Knowledge Video

Use for short social, science, AI, health, finance, psychology, or popular
knowledge videos.

- Typical length: 2-3 minutes; a landscape knowledge piece under 60 seconds is
  still Type 03, with its sections shortened in proportion.
- Core elements: strong first-three-second hook, multiple layouts, photos or
  visual evidence, readable captions for silent viewing.
- Structure: Hook, Analogy, Mechanism, Reversal/Application, Closing.
- Visual rules: at least five layout types across the video, enlarged captions,
  clear contrast, local image copies, attribution notes when required.
- Asset preference: user-provided assets first, then licensed/free stock photos,
  then generated images if approved.
- 不用「Unsplash 直連」：那種做法是抓搜尋頁找照片 ID、自己拼
  `images.unsplash.com` 網址，沒有正式 API，網站一改版就失效，也留不下作者與
  來源頁紀錄；搜尋結果還混著付費的 Unsplash+ 照片，不在免費授權內。圖庫照片
  改走 Pexels adapter（先寫 manifest 記作者與來源頁，再下載原檔）或 Wikimedia
  Commons（tool catalog 的 `asset-wikimedia-commons`）。

## Type 04: Mobile Short（手機短片）

Use when the user asks for a short vertical film meant to be watched on a phone,
either to promote a product, course or service or to get one idea or piece of
knowledge across. A knowledge piece that should be landscape or 2-3 minutes long
is Type 03 instead.

- Typical length: 15-60 seconds; the length follows the story, not the asset pile.
- Aspect: 9:16 at 1080×1920 because the user named a phone or a vertical
  platform. Without that request, ask; never reframe silently (Guardrails). A
  landscape cut is planned separately, not cropped from the vertical one.
- Core elements: one audience, one stuck moment that audience recognises, one
  call to action (for knowledge: one line to remember), and proof built only
  from real material or sourced evidence.
- Structure: Stuck moment (opening), Problem to fix, Trust/proof (for
  knowledge: example and evidence), End card.
- Three gates before building, on top of the SCRIPT and DESIGN approvals: angle
  menu, scene-by-scene asset map, numbered candidate frames
  (`type-defaults.md`〈Type 04〉).
- Screen rules come from `hyperframes/references/types/launch.md` (real UI,
  cursor-led action, end card) and `types/vertical.md` (safe zone, first
  second, type size); do not restate them in this skill.
- Asset preference: the user's own product recordings, screenshots, review
  text, student work and changelog. No stock B-roll as proof and no invented
  interface; a style file may allow licensed mood footage inside a card, never
  as evidence (`short-video-styles.md`).
- Live-action variant: when the user or a brand person appears on camera (solo
  talk, two-person interview, or personal story), follow `type-defaults.md`
  〈真人出鏡版〉, which includes a shooting checklist to hand over before recording;
  the finished look (cutting, layouts, captions, emphasis, brand fields) comes
  from the chosen style in `short-video-styles.md`.

## Type Selection Prompt

Ask:

1. Is this an event recap, a teaching explanation, a social knowledge video, or a mobile short?
2. Who will watch it?
3. Where will it be published?
4. What length and aspect ratio do you want?
5. What assets already exist?
AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_REFERENCES_VIDEO_TYPES_MD_E030221008

# video-creation-automation/scripts/make_title_card.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-creation-automation/scripts/make_title_card.py")"
cat > "{{SYNC_ROOT}}/skills/video-creation-automation/scripts/make_title_card.py" <<'AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_SCRIPTS_MAKE_TITLE_CARD_PY_4BEC9670FC'
#!/usr/bin/env python3
"""Create a local title card with ImageMagick."""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess
import sys


# Traditional Chinese families looked up by name first (fontconfig), so a font macOS keeps outside /System/Library/Fonts
# (PingFang now lives under /System/Library/AssetsV2) is still found; single-face files first, since a .ttc path gives
# ImageMagick its first face (PingFang SC before TC).
FAMILIES = ("GenSekiGothic2 TW", "Noto Sans TC", "Noto Sans CJK TC", "PingFang TC", "Heiti TC")
BOLD = {"B", "Bold", "W6", "Medium", "SemiBold", "Semibold"}
FONT_CANDIDATES = (
    Path("/System/Library/Fonts/PingFang.ttc"),
    Path("/System/Library/Fonts/STHeiti Light.ttc"),
    Path("/Library/Fonts/Arial Unicode.ttf"),
    Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
    Path("C:/Windows/Fonts/msjh.ttc"),
)


def fontconfig_font() -> Path | None:
    if shutil.which("fc-list") is None:
        return None
    listing = subprocess.run(["fc-list", ":lang=zh-tw", "-f", "%{file}|%{index}|%{family}|%{style}\n"],
                             capture_output=True, text=True).stdout
    rows = []
    for line in listing.splitlines():
        parts = line.split("|")
        if len(parts) != 4:
            continue
        path, index, family, style = parts
        # a .ttc/.otc path gives ImageMagick only its first face, so only face 0 is usable by path
        if index.strip() not in ("", "0"):
            continue
        rows.append((Path(path), [f.strip() for f in family.split(",")], {x.strip() for x in style.split(",")}))
    for family in FAMILIES:
        hits = [r for r in rows if family in r[1] and r[0].is_file()]
        hits.sort(key=lambda r: (not (r[2] & BOLD), r[0].suffix.lower() in (".ttc", ".otc")))
        if hits:
            return hits[0][0]
    return None


def default_font() -> Path | None:
    return fontconfig_font() or next((path for path in FONT_CANDIDATES if path.is_file()), None)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create a PNG/JPEG title card without changing video framing."
    )
    parser.add_argument("title")
    parser.add_argument("--subtitle", default="")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--size", default="1920x1080")
    parser.add_argument("--background", default="#111827")
    parser.add_argument("--title-color", default="#F9FAFB")
    parser.add_argument("--subtitle-color", default="#FBBF24")
    parser.add_argument("--font", type=Path)
    parser.add_argument("--title-size", type=int, default=104)
    parser.add_argument("--subtitle-size", type=int, default=44)
    args = parser.parse_args()

    if shutil.which("magick") is None:
        print("ImageMagick is unavailable. Install it with: brew install imagemagick", file=sys.stderr)
        return 2
    try:
        width, height = (int(value) for value in args.size.lower().split("x", 1))
    except (TypeError, ValueError):
        print("--size must use WIDTHxHEIGHT, for example 1920x1080.", file=sys.stderr)
        return 2
    if min(width, height) < 64:
        print("--size is too small.", file=sys.stderr)
        return 2

    font = args.font or default_font()
    if args.font and not args.font.is_file():
        print(f"Font file does not exist: {args.font}", file=sys.stderr)
        return 2

    args.out.parent.mkdir(parents=True, exist_ok=True)
    command = [
        "magick",
        "-size",
        f"{width}x{height}",
        f"xc:{args.background}",
        "-gravity",
        "center",
    ]
    if not font:
        print("No Traditional Chinese font was found (looked up by name, then known paths); pass --font <file>.",
              file=sys.stderr)
        return 2
    print(f"font: {font}")
    command.extend(["-font", str(font)])
    command.extend(
        [
            "-fill",
            args.title_color,
            "-pointsize",
            str(args.title_size),
            "-annotate",
            "+0-55",
            args.title,
        ]
    )
    if args.subtitle:
        command.extend(
            [
                "-fill",
                args.subtitle_color,
                "-pointsize",
                str(args.subtitle_size),
                "-annotate",
                "+0+85",
                args.subtitle,
            ]
        )
    command.append(str(args.out))

    completed = subprocess.run(command, check=False)
    if completed.returncode:
        return completed.returncode
    print(f"Wrote title card: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_SCRIPTS_MAKE_TITLE_CARD_PY_4BEC9670FC
chmod +x "{{SYNC_ROOT}}/skills/video-creation-automation/scripts/make_title_card.py"

# video-creation-automation/scripts/pexels_media.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-creation-automation/scripts/pexels_media.py")"
cat > "{{SYNC_ROOT}}/skills/video-creation-automation/scripts/pexels_media.py" <<'AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_SCRIPTS_PEXELS_MEDIA_PY_F22EF18F26'
#!/usr/bin/env python3
"""Search Pexels and optionally download one unmodified source asset."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen


API_ROOT = "https://api.pexels.com"
ALLOWED_DOWNLOAD_HOSTS = {"images.pexels.com", "videos.pexels.com"}


def load_secret() -> str | None:
    value = os.environ.get("PEXELS_API_KEY", "").strip()
    if value:
        return value
    secret_path = Path.home() / ".codex" / "secrets" / "pexels_api_key"
    if secret_path.is_file():
        return secret_path.read_text(encoding="utf-8").strip()
    return None


def fetch_json(url: str, api_key: str) -> dict:
    request = Request(
        url,
        headers={"Authorization": api_key, "User-Agent": "video-creation-automation/1.0"},
    )
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def normalize_photos(payload: dict) -> list[dict]:
    return [
        {
            "id": item["id"],
            "width": item["width"],
            "height": item["height"],
            "creator": item.get("photographer"),
            "source_page": item.get("url"),
            "download_url": item["src"]["original"],
            "media_type": "photo",
        }
        for item in payload.get("photos", [])
    ]


def normalize_videos(payload: dict) -> list[dict]:
    normalized = []
    for item in payload.get("videos", []):
        candidates = [
            media
            for media in item.get("video_files", [])
            if media.get("file_type") == "video/mp4" and media.get("link")
        ]
        if not candidates:
            continue
        source = max(
            candidates,
            key=lambda media: (media.get("width") or 0) * (media.get("height") or 0),
        )
        normalized.append(
            {
                "id": item["id"],
                "width": source.get("width"),
                "height": source.get("height"),
                "creator": (item.get("user") or {}).get("name"),
                "source_page": item.get("url"),
                "download_url": source["link"],
                "media_type": "video",
            }
        )
    return normalized


def download(item: dict, target_dir: Path) -> Path:
    url = item["download_url"]
    host = (urlparse(url).hostname or "").lower()
    if host not in ALLOWED_DOWNLOAD_HOSTS:
        raise ValueError(f"Unexpected Pexels download host: {host}")
    suffix = ".mp4" if item["media_type"] == "video" else ".jpg"
    target_dir.mkdir(parents=True, exist_ok=True)
    output = target_dir / f"pexels-{item['id']}{suffix}"
    partial = target_dir / f".{output.name}.part"
    request = Request(url, headers={"User-Agent": "video-creation-automation/1.0"})
    try:
        with urlopen(request, timeout=60) as response, partial.open("wb") as handle:
            while chunk := response.read(1024 * 1024):
                handle.write(chunk)
        partial.replace(output)
    finally:
        partial.unlink(missing_ok=True)
    return output


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Search Pexels photos/videos and preserve the selected asset's source framing."
    )
    parser.add_argument("query")
    parser.add_argument("--media-type", choices=("photo", "video"), default="video")
    parser.add_argument("--per-page", type=int, default=5)
    parser.add_argument("--out", type=Path, required=True, help="JSON search manifest")
    parser.add_argument("--download-index", type=int)
    parser.add_argument("--download-dir", type=Path)
    args = parser.parse_args()

    if not 1 <= args.per_page <= 20:
        print("--per-page must be between 1 and 20.", file=sys.stderr)
        return 2
    if args.download_index is not None and args.download_dir is None:
        print("--download-dir is required with --download-index.", file=sys.stderr)
        return 2
    if args.download_index is not None and args.download_index < 0:
        print("--download-index must be zero or greater.", file=sys.stderr)
        return 2
    api_key = load_secret()
    if not api_key:
        print("Missing PEXELS_API_KEY or ~/.codex/secrets/pexels_api_key.", file=sys.stderr)
        return 2

    route = "/v1/search" if args.media_type == "photo" else "/videos/search"
    url = f"{API_ROOT}{route}?{urlencode({'query': args.query, 'per_page': args.per_page})}"
    payload = fetch_json(url, api_key)
    results = (
        normalize_photos(payload)
        if args.media_type == "photo"
        else normalize_videos(payload)
    )
    manifest = {
        "provider": "Pexels",
        "query": args.query,
        "media_type": args.media_type,
        "results": results,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(results)} Pexels results to {args.out}")

    if args.download_index is not None:
        if args.download_index >= len(results):
            print("--download-index is outside the result range.", file=sys.stderr)
            return 2
        output = download(results[args.download_index], args.download_dir)
        print(f"Downloaded source asset without cropping: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_SCRIPTS_PEXELS_MEDIA_PY_F22EF18F26
chmod +x "{{SYNC_ROOT}}/skills/video-creation-automation/scripts/pexels_media.py"

# video-creation-automation/scripts/record_html.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-creation-automation/scripts/record_html.py")"
cat > "{{SYNC_ROOT}}/skills/video-creation-automation/scripts/record_html.py" <<'AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_SCRIPTS_RECORD_HTML_PY_F9D71A845A'
#!/usr/bin/env python3
"""record_html.py：把離線 HTML 頁面逐格錄成 MP4（固定幀率、可重現）。

不用 Playwright 的即時 recordVideo（機器一忙就掉幀），改成：
1. 無頭 Chromium 以固定 viewport 開頁面，載入前先裝上 Playwright 假時鐘並暫停，
   頁面的 setTimeout／setInterval／requestAnimationFrame／Date／performance
   只在腳本推進時才前進；
2. 每一格把假時鐘推進 1000/fps 毫秒，再把所有 CSS／Web Animations 暫停並設到
   對應時間，截一張 PNG；
3. ffmpeg 把整串 PNG 編成 H.264＋yuv420p（+faststart），可選擇接上音訊（AAC）。

用共用 runtime 執行：python-tools-python record_html.py page.html --duration 12 --out out.mp4
只用標準函式庫、playwright 與 ffmpeg；瀏覽器缺少時只提示安裝指令，不自動下載。
"""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

INSTALL_HINT = "python-tools-python -m playwright install chromium-headless-shell"
# 假時鐘的起點（Unix 秒）。固定起點讓頁面裡的 Date 每次錄都一樣。
FAKE_EPOCH = 1_767_225_600  # 2026-01-01T00:00:00Z

# 每一格呼叫一次。載入時就有的動畫第一次被看到是在 t=0，等於直接設 currentTime=t；
# 之後才出現的動畫（例如計時器加 class 觸發）從被看到的那一格起算，避免一出現就跳到中段。
# 頁面自己暫停的動畫（playState 為 paused）不接管，留給頁面自己控制，等它開始播放才接手。
SYNC_ANIMATIONS_JS = """
(t) => {
  const state = window.__recordHtmlState || (window.__recordHtmlState = new WeakMap());
  let count = 0;
  for (const a of document.getAnimations()) {
    let s = state.get(a);
    if (!s) { s = {}; state.set(a, s); }
    if (s.base === undefined) {
      if (a.playState === 'paused') { s.held = a.currentTime || 0; continue; }
      s.base = t - (s.held || 0);
    }
    a.pause();
    a.currentTime = Math.max(0, (t - s.base) * (a.playbackRate || 1));
    count += 1;
  }
  return count;
}
"""


def resolve_url(page: str) -> str:
    """接受本機路徑（可帶 ?query）或完整的 file:// 網址。"""
    if page.startswith("file://"):
        return page
    if urlsplit(page).scheme in {"http", "https"}:
        sys.exit("[STOP] 只錄本機離線 HTML：請給檔案路徑或 file:// 網址。")
    path, query = Path(page), ""
    if not path.exists() and "?" in page:
        raw_path, query = page.split("?", 1)
        path = Path(raw_path)
    if not path.is_file():
        sys.exit(f"[STOP] 找不到 HTML 檔：{path}")
    url = path.resolve().as_uri()
    return f"{url}?{query}" if query else url


def frame_times(duration: float, fps: int) -> list[int]:
    """第 i 格對應的毫秒（四捨五入成整數，累積不漂移）。"""
    count = round(duration * fps)
    return [round(i * 1000 / fps) for i in range(count)]


def capture_frames(url: str, args: argparse.Namespace, frames_dir: Path) -> int:
    try:
        from playwright.sync_api import Error as PlaywrightError, sync_playwright
    except ImportError:
        sys.exit("[STOP] 這個 Python 沒有 playwright。請改用共用 runtime 執行：\n"
                 f"  python-tools-python {Path(__file__).name} ...")

    times = frame_times(args.duration, args.fps)
    with sync_playwright() as playwright:
        try:
            # 動畫一律在主執行緒算：transform／opacity 動畫若交給合成器，暫停到同一個
            # currentTime 時合成器不會更新，實測第 0 格方塊會停在即時跑了一格的位置（偏約 4px）。
            browser = playwright.chromium.launch(headless=True, args=["--disable-threaded-animation"])
        except PlaywrightError as error:
            if "Executable doesn't exist" in str(error):
                sys.exit("[STOP] 找不到 Playwright 的無頭 Chromium。確認要下載後自己執行：\n"
                         f"  {INSTALL_HINT}")
            raise
        try:
            context = browser.new_context(
                viewport={"width": args.width, "height": args.height},
                device_scale_factor=1,
            )
            page = context.new_page()
            # 載入前裝好假時鐘並停住：頁面的計時器與 rAF 只會在 run_for 時前進。
            page.clock.install(time=FAKE_EPOCH)
            page.clock.pause_at(FAKE_EPOCH)
            page.goto(url, wait_until="load", timeout=args.timeout * 1000)
            page.evaluate("document.fonts.ready.then(() => true)")
            if args.wait_selector:
                page.wait_for_selector(args.wait_selector, state="visible",
                                       timeout=args.timeout * 1000)

            current = 0
            animated = 0
            for index, target in enumerate(times):
                if target > current:
                    page.clock.run_for(target - current)
                    current = target
                animated = max(animated, page.evaluate(SYNC_ANIMATIONS_JS, target))
                page.screenshot(path=str(frames_dir / f"frame_{index:06d}.png"))
                if (index + 1) % max(args.fps * 5, 1) == 0:
                    print(f"[INFO] 已擷取 {index + 1}/{len(times)} 格", file=sys.stderr)
            print(f"[INFO] 擷取完成：{len(times)} 格；接管的 CSS／Web Animations 最多 {animated} 個",
                  file=sys.stderr)
        finally:
            browser.close()
    return len(times)


def encode(frames_dir: Path, args: argparse.Namespace, ffmpeg: str) -> None:
    command = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
               "-framerate", str(args.fps), "-i", str(frames_dir / "frame_%06d.png")]
    if args.audio:
        command += ["-i", str(args.audio), "-map", "0:v:0", "-map", "1:a:0"]
    command += ["-c:v", "libx264", "-crf", str(args.crf), "-preset", "medium",
                "-pix_fmt", "yuv420p", "-r", str(args.fps)]
    if args.audio:
        command += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    command += ["-movflags", "+faststart", str(args.out)]
    subprocess.run(command, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="把離線 HTML 逐格錄成 MP4：假時鐘推進＋動畫對時＋截圖，ffmpeg 編 H.264/yuv420p。")
    parser.add_argument("page", help="HTML 檔路徑（可帶 ?render=true）或完整 file:// 網址")
    parser.add_argument("--out", type=Path, required=True, help="輸出 MP4")
    parser.add_argument("--duration", type=float, required=True, help="錄製秒數")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--audio", type=Path, help="選用：接上的音訊檔，轉 AAC 並以較短者為準")
    parser.add_argument("--wait-selector", help="選用：開始錄之前等這個 CSS selector 出現")
    parser.add_argument("--crf", type=int, default=18, help="libx264 畫質，數字越小越清楚（預設 18）")
    parser.add_argument("--timeout", type=int, default=60, help="載入與等待 selector 的秒數上限")
    args = parser.parse_args()

    if args.duration <= 0 or args.fps <= 0:
        parser.error("--duration 與 --fps 必須大於 0")
    if args.width % 2 or args.height % 2:
        parser.error("yuv420p 需要偶數寬高，請調整 --width／--height")
    if args.audio and not args.audio.is_file():
        parser.error(f"找不到音訊檔：{args.audio}")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        sys.exit("[STOP] 找不到 ffmpeg；請先安裝（macOS：brew install ffmpeg-full）。")

    url = resolve_url(args.page)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="record_html_") as temp:
        frames_dir = Path(temp)
        count = capture_frames(url, args, frames_dir)
        encode(frames_dir, args, ffmpeg)
    print(f"[OK] {args.out}（{count} 格，{args.fps} fps，{args.width}x{args.height}）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_SCRIPTS_RECORD_HTML_PY_F9D71A845A

# video-creation-automation/scripts/validate_tool_evaluation.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-creation-automation/scripts/validate_tool_evaluation.py")"
cat > "{{SYNC_ROOT}}/skills/video-creation-automation/scripts/validate_tool_evaluation.py" <<'AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_SCRIPTS_VALIDATE_TOOL_EVALUATION_PY_4DEA47693E'
#!/usr/bin/env python3
"""Compatibility entrypoint for the shared video tool evaluator."""

from __future__ import annotations

import os
from pathlib import Path
import sys


SHARED_VALIDATOR = (
    Path(__file__).resolve().parents[2]
    / "video-tool-evaluation"
    / "scripts"
    / "validate_tool_evaluation.py"
)


def main() -> None:
    if not SHARED_VALIDATOR.is_file():
        raise SystemExit(
            "Shared validator is missing. Install the video-tool-evaluation skill."
        )
    os.execv(
        sys.executable,
        [sys.executable, str(SHARED_VALIDATOR), *sys.argv[1:]],
    )


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_SCRIPTS_VALIDATE_TOOL_EVALUATION_PY_4DEA47693E

# video-creation-automation/tests/test_record_html.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-creation-automation/tests/test_record_html.py")"
cat > "{{SYNC_ROOT}}/skills/video-creation-automation/tests/test_record_html.py" <<'AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_TESTS_TEST_RECORD_HTML_PY_DE738027C2'
"""record_html.py 的端到端測試。

在技能資料夾執行：python-tools-python -m unittest discover -s tests
沒有 playwright 或 Playwright 的無頭 Chromium 時整組跳過。
"""

from __future__ import annotations

from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "record_html.py"
FPS = 10
WIDTH, HEIGHT = 320, 180

# 上半部：requestAnimationFrame 計數器（只在假時鐘推進時增加）。
# 下半部：CSS keyframes 讓紅色方塊 1 秒內從 x=0 線性移到 x=240。
PAGE = """<!doctype html>
<html><head><meta charset="utf-8"><style>
  html, body { margin: 0; background: #fff; }
  #counter { position: absolute; left: 8px; top: 8px; font: bold 40px monospace; color: #000; }
  #box { position: absolute; left: 0; top: 120px; width: 40px; height: 40px; background: #f00;
         animation: slide 1s linear forwards; }
  @keyframes slide { from { transform: translateX(0); } to { transform: translateX(240px); } }
</style></head><body>
<div id="counter">0</div><div id="box"></div>
<script>
  let frames = 0;
  function tick() { frames += 1; document.getElementById('counter').textContent = String(frames);
                    requestAnimationFrame(tick); }
  requestAnimationFrame(tick);
</script></body></html>
"""


def chromium_ready() -> str | None:
    """回傳跳過原因；可以錄就回傳 None。"""
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        return "缺少 ffmpeg／ffprobe"
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError:
        return "這個 Python 沒有 playwright（請用 python-tools-python 執行）"
    try:
        with sync_playwright() as playwright:
            playwright.chromium.launch(headless=True).close()
    except Error as error:
        return f"Playwright 無頭 Chromium 無法啟動：{str(error).splitlines()[0]}"
    return None


SKIP_REASON = chromium_ready()


def record(html: Path, out: Path) -> None:
    subprocess.run(
        [sys.executable, str(SCRIPT), str(html), "--out", str(out), "--duration", "1",
         "--fps", str(FPS), "--width", str(WIDTH), "--height", str(HEIGHT)],
        check=True, capture_output=True, text=True,
    )


def frame_png(video: Path, index: int, out: Path) -> Path:
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(video),
         "-vf", f"select=eq(n\\,{index})", "-frames:v", "1", str(out)],
        check=True,
    )
    return out


def framemd5(video: Path) -> list[str]:
    result = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-i", str(video), "-map", "0:v:0", "-f", "framemd5", "-"],
        check=True, capture_output=True, text=True,
    )
    return [line.split(",")[-1].strip() for line in result.stdout.splitlines()
            if line and not line.startswith("#")]


@unittest.skipIf(SKIP_REASON is not None, SKIP_REASON or "")
class RecordHtmlTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp = tempfile.TemporaryDirectory(prefix="test_record_html_")
        cls.root = Path(cls.temp.name)
        cls.html = cls.root / "page.html"
        cls.html.write_text(PAGE, encoding="utf-8")
        cls.video = cls.root / "a.mp4"
        record(cls.html, cls.video)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temp.cleanup()

    def test_encoding_and_frame_count(self) -> None:
        self.assertTrue(self.video.is_file())
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
             "-show_entries", "stream=codec_name,pix_fmt,width,height,nb_read_frames",
             "-of", "json", str(self.video)],
            check=True, capture_output=True, text=True,
        )
        stream = json.loads(probe.stdout)["streams"][0]
        self.assertEqual(stream["codec_name"], "h264")
        self.assertEqual(stream["pix_fmt"], "yuv420p")
        self.assertEqual((stream["width"], stream["height"]), (WIDTH, HEIGHT))
        self.assertLessEqual(abs(int(stream["nb_read_frames"]) - FPS), 1)

    def test_first_and_last_frames_differ(self) -> None:
        from PIL import Image, ImageChops

        first = Image.open(frame_png(self.video, 0, self.root / "first.png")).convert("RGB")
        last = Image.open(frame_png(self.video, FPS - 1, self.root / "last.png")).convert("RGB")
        # rAF 計數器區（上半部）與 CSS 方塊區（下半部）都要有變化。
        counter_box = (0, 0, WIDTH, 100)
        slide_box = (0, 110, WIDTH, HEIGHT)
        self.assertIsNotNone(ImageChops.difference(first.crop(counter_box), last.crop(counter_box)).getbbox(),
                             "requestAnimationFrame 計數器沒有前進")
        self.assertIsNotNone(ImageChops.difference(first.crop(slide_box), last.crop(slide_box)).getbbox(),
                             "CSS 動畫方塊沒有移動")

    def test_css_animation_follows_frame_time(self) -> None:
        from PIL import Image

        # 第 0 格方塊應在 x=0（曾因 pending 動畫被直接暫停而偏約 4px）；第 5 格＝0.5 秒，應在 x≈120。
        for index, expected in ((0, 0), (5, 120)):
            image = Image.open(frame_png(self.video, index, self.root / f"f{index}.png")).convert("RGB")
            row = [image.getpixel((x, 140)) for x in range(WIDTH)]
            reds = [x for x, (r, g, b) in enumerate(row) if r > 150 and g < 100 and b < 100]
            self.assertTrue(reds, f"第 {index} 格找不到紅色方塊")
            self.assertLessEqual(abs(reds[0] - expected), 2,
                                 f"第 {index} 格方塊左緣在 x={reds[0]}，預期約 {expected}")

    def test_two_recordings_are_identical(self) -> None:
        second = self.root / "b.mp4"
        record(self.html, second)
        self.assertEqual(framemd5(self.video), framemd5(second), "兩次錄製的解碼畫面不一致")


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VIDEO_CREATION_AUTOMATION_TESTS_TEST_RECORD_HTML_PY_DE738027C2

test -f "{{SYNC_ROOT}}/skills/video-creation-automation/SKILL.md" && echo "video-creation-automation installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
