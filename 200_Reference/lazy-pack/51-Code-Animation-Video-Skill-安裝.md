# 51-Code Animation Video Skill 安裝

> 2026-10-09 建立。把作者自己寫的「用程式做動畫影片」需求範本做成 Codex／Claude／AntiGravity 三 Agent 共用的 `code-animation-video` skill。
> 給一個主題（可附歌曲、旁白、歌詞、照片），Agent 自己把整支片做完：先量音檔、寫逐鏡表、用 SVG／Canvas／HTML 時間軸做動畫、先算試片再算全片，最後用量測數字與抽查畫面驗收，交付 MP4、原始專案、素材清單、逐鏡表、SRT 與交付說明。

## 這個 Item 解決什麼

直接把需求範本貼給 Agent 也能做出影片。作者實測時，請一個沒裝這個 skill 的 Agent 做 30 秒月相教學片：它花 27 分鐘做出可播放的 MP4，檢查也很認真，但過程中出現這些問題：

- **差點把畫面上傳**：設了 `GEMINI_API_KEY` 的電腦上，`hyperframes snapshot` 預設會把畫面送去 Gemini 分析。那個 Agent 是自己讀了說明才避開的；沒注意到的話，畫面就送出去了。
- **試片檔變成第二個主檔**：試片用的 HTML 留在專案裡，lint 報 `multiple_root_compositions`，也可能重複播放音訊。
- **物件跑出畫面**：對已經有位移的 SVG 群組做動畫，原本的位移被 GSAP 蓋掉，要看截圖才發現。
- **畫面節奏**：第 0 格是空白（縮圖不好看），片尾 1.5 秒不動，每個名詞只停 1.25 秒，國小學生來不及讀。
- **工具評估寫太短**：19 個欄位不到 12 個字，被 validator 擋下後重寫。
- **檢查靠臨場發揮**：黑畫面、靜止、聲音截斷都是當場臨時寫指令查；做歌詞 MV 時，也沒有現成方法保證字幕和原詞一字不差，又能對上唱的時間。

本 Item 安裝 `code-animation-video` skill（寫入 `{{SYNC_ROOT}}/skills/code-animation-video`），以及它依賴的共用 `video-tool-evaluation`：

- **七支腳本**（前五支只需要 Python 3.9 以上與 FFmpeg）：
  - `audio_probe.py`：量音檔實際長度、靜音、能量段落與速度估計。
  - `lyrics_timeline.py`：逐句時間表。用聽寫的時間對上原稿文字，字永遠用原稿；可以合併多份聽寫，每句取最可信的結果；`gaps` 列出還要補聽的時段，`sections` 列出各段落（中英文標記都認得）；`check` 擋下錯字、重疊、超長與超出兩行，並輸出 SRT 與畫面用的 `timeline.js`。
  - `synth_score.py`：沒有音訊時生成原創配樂與轉場音效，附精確拍點。
  - `make_pilot.py`：只算前 15 秒的試片（HyperFrames 本身不能只算一段），算完自動刪掉暫存的試片檔。
  - `check_render.py`：量尺寸、fps、編碼、音軌、長度與原音檔是否一致、聲音是否被截斷、黑畫面、畫面靜止、轉場蓋住段落開頭的近乎空白畫面、靜音與破音，並抽出開頭、四分點、轉場、副歌與結尾的畫面拼成一張圖。
  - `stt_words.py`：本機 faster-whisper 逐字聽寫，整首當第二意見，或只補某一段。固定 temperature 0（同一段聽兩次結果相同）、關 VAD、切 12 秒小段，並自動丟掉「字幕」「作詞」這類幻覺段。需要 faster-whisper（[[33-Audio-to-Markdown-Skill-安裝]] 的 `audio-to-md-python` 已內含）。
  - `preview_frames.py`：不渲染，直接在本機 Chrome 抓任意時間點的畫面，也可以放大看字型。它包住 `hyperframes snapshot`，一定會移除 `GEMINI_API_KEY`／`GOOGLE_API_KEY`，並關掉 Gemini 畫面分析，畫面不會上傳。（需要 Node.js）
- **可直接渲染的 HyperFrames 起始專案**：示範一筆畫線、鏡頭推移、以時間為輸入的 Canvas 粒子層，以及只從時間表產生的字幕層。
- **四份參考文件**：需求填空範本與教師節 MV 範例、完整流程與檔案格式、歌詞 MV 模式、踩坑紀錄。

## 這個 Item 不解決什麼

| 項目 | 說明 |
| :-- | :-- |
| 寫實的 AI 生成畫面 | 這裡的畫面全部由程式畫出來。要真人演戲或實景請用 [[50-Local-AI-Short-Film-Skill-安裝]] 或生圖工具 |
| 剪輯既有影片 | 用 [[29-Video-Processing-Automation-Skill-安裝]] |
| 逐關審核腳本與設計、TTS 旁白解說片 | 用 [[30-Video-Creation-Automation-Skill-安裝]] |
| 下載受版權保護的歌曲或圖片 | 不代為下載；使用者自己提供，版權由使用者負責 |
| 9:16 直式 | 只有明確指定才做，不自動裁切 |
| 沒有網路的電腦 | 第一次要從 npm 下載 HyperFrames、從 jsdelivr 載入 GSAP、從 Google Fonts 載入字型 |

## 前置條件

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}`；已照 [[16-Codex-全域-Skills-跨裝置同步]] 建好三個 Agent 的 skills 入口。
- Node.js 22 以上（`npx` 跑 HyperFrames）。macOS：`brew install node`；Windows：`winget install OpenJS.NodeJS`。
- FFmpeg 與 ffprobe。macOS：`brew install ffmpeg`，或照 [[34-Python-Tools-全域工具包安裝]] 安裝；Windows：`winget install Gyan.FFmpeg`。
- Python 3.9 以上。
- 建議一起裝：[[26-HyperFrames-Skill-安裝]]（HyperFrames 寫法與動畫細節）、[[29-Video-Processing-Automation-Skill-安裝]]（歌詞 MV 對時間用的共用聽寫腳本 `transcribe_preferred.py`）。聽寫要用 Groq 時需要 Groq API key 與上傳同意；沒有就自動改用本機 faster-whisper（[[33-Audio-to-Markdown-Skill-安裝]]）。
- 記憶體 8GB 也能跑，但會比較慢，而且一次只能跑一個渲染。

## 安裝方式（共用步驟）

1. 複製文末「內建 Skill 完整安裝內容」整段腳本執行，把 `video-tool-evaluation` 與 `code-animation-video` 寫入 `{{SYNC_ROOT}}/skills/`。
2. 確認環境（只讀）：

   ```bash
   node --version
   ffmpeg -version | head -1
   HYPERFRAMES_SKIP_SKILLS=1 npx --yes hyperframes@latest doctor
   ```

   `HYPERFRAMES_SKIP_SKILLS=1` 不能省：HyperFrames 有些指令會順便「更新已安裝的 HyperFrames skills」，在三個 Agent 共用 skills 主版本的環境裡，這會把改過的 skill 蓋回上游原版。

3. 冒煙測試：複製起始專案、生成 12 秒配樂、lint、渲染、檢查。

   ```bash
   SKILL="{{SYNC_ROOT}}/skills/code-animation-video"
   mkdir -p ~/cav-smoke && cp -R "$SKILL/assets/starter" ~/cav-smoke/project
   mkdir -p ~/cav-smoke/project/audio
   python3 "$SKILL/scripts/synth_score.py" --duration 12 --hits 0.4 --whoosh 5.2 --out ~/cav-smoke/project/audio/track.wav
   cd ~/cav-smoke/project
   HYPERFRAMES_SKIP_SKILLS=1 npx --yes hyperframes@latest check . --at-transitions
   HYPERFRAMES_SKIP_SKILLS=1 npx --yes hyperframes@latest render . -q draft -o ~/cav-smoke/smoke.mp4
   python3 "$SKILL/scripts/check_render.py" ~/cav-smoke/smoke.mp4 --audio audio/track.wav --transitions 5.2
   ```

   預期：`check` 顯示 `Check passed`，最後一行 `result=PASS`。冒煙測試的資料夾用完可以移到垃圾桶。

## 安裝後的驗證

- `python3 "{{SYNC_ROOT}}/skills/video-tool-evaluation/scripts/validate_tool_evaluation.py" --self-test` 顯示 55/55。
- 開新的 Agent 對話，貼上〈使用方式〉的範本，或直接說「用 `$code-animation-video` 做一支 30 秒的月相教學動畫」。Agent 應該先建資料夾與 `TOOL_EVALUATION.md`，接著寫逐鏡表、算試片，不會只交分鏡或程式碼。

## 使用方式

完整填空範本在 skill 的 `references/brief-template.md`，也附了一個教師節歌曲 MV 的寫法範例。最簡單的用法：

```text
用 $code-animation-video 做一支動畫影片。
【主題】為什麼月亮會有圓缺
【目標觀眾】國小高年級
【片長】30 秒
【指定文字】片尾逐字出現：「月亮沒有變，是我們看它的角度變了」
```

沒填的欄位 Agent 會自己決定並寫進 `BRIEF.md`；只有缺少無法替代的素材（例如說有附歌卻讀不到）才會停下來問。

## 三 Agent adapter

- 共用步驟：三個 Agent 執行同一組腳本、同一份起始專案與同一條 `npx hyperframes@latest` 渲染路線，產出相同的資料夾結構與 `DELIVERY.md`。
- Codex adapter：sandbox 要能連 npm registry、cdn.jsdelivr.net、fonts.googleapis.com／fonts.gstatic.com，並能寫入影片資料夾、`~/.npm`、`~/.cache/hyperframes`。抽查畫面用內建看圖工具；查證事實用 web search。
- Claude adapter：用 Bash 執行；渲染較久時放背景。抽查畫面用 Read 開 JPG；查證用 WebSearch／WebFetch。
- AntiGravity adapter：用終端機工具執行；抽查畫面用它的看圖或瀏覽器能力；查證用它的搜尋工具。
- Fallback：Agent 不能看圖時，交付說明要寫「抽查畫面未經目視」，請使用者自己開 `contact_sheet.jpg`；沒有 shell 時，使用者照 skill 的 `references/production-workflow.md` 自己執行指令。
- 驗證：`check_render.py` 的 `result=PASS` 與 `render_check.json`、`lyrics_timeline.py check` 的 `errors=0`。

## 整合報告

### 來源

需求範本與教師節 MV 範例都是作者自己寫的，沒有第三方教材。範例原文指名了某個模型，收進 skill 時改成不指定 Agent 的說法，其餘照原文。

### 設計取捨

- **渲染器用 HyperFrames，不自己寫**：本套設定已經以 HyperFrames 作為 HTML 轉影片的主要路線（Item 26），共用工具評估也把它列為首選。這個 skill 只補上它沒有的部分：自主流程、先量音檔、逐句時間表、試片、量測驗收與誠實的交付說明。
- **不跑 `hyperframes init`**：改用 skill 內附的起始專案，避免 `init` 順便改到全域 skills。
- **共用工具評估多一項**：`video-tool-evaluation` 新增 `route-code-animation`，route 從 54 個變成 55 個，validator、範例與 Items 26、27、29、30 的描述同步更新。

### 作者電腦的測試結果（2026-10-09～10）

環境：Apple M2、8GB、HyperFrames 0.8.143、Node 26、FFmpeg 9。

- **起始專案**：`hyperframes check --at-transitions` 通過（0 錯誤）；`check_render.py` 結果 PASS，0 錯誤 0 警告；字型放大確認是霞鶩文楷與 Noto Sans TC，包括執行時才產生的字幕。
- **基準測試**（沒裝 skill 的 Agent 做 30 秒月相片）：27 分鐘做出可播放的片，問題列在本頁開頭。
- **第一次驗收**（全新 Agent 照教師節範例做 193 秒 MV）：82 分鐘交付，量測 PASS。暴露出聽寫漏段、縮放原點偏移、試片看不到後段等問題；另外，三段副歌開頭都是空白轉場，當時的檢查沒抓到。全部修正後，用同一支成品重跑新版檢查，三處都被抓出來。
- **第二次驗收**（另一個全新 Agent、同一份需求）：中途遇到一次斷網、一次用量上限，接續後交付 193 秒 high 品質 MP4，量測 0 錯誤 0 警告。暴露出重複副歌造成配錯（36 句掉到 23 句）、簡繁轉換、本機聽寫結果不固定、CSS 蓋掉 SVG 屬性、沒有快速預覽等問題，已全部修正。
- **修正後重播第二次驗收的聽寫檔**：會配錯的那組檔案維持 36 句；換用新版 `stt_words.py` 後，對上句數從 Groq 單獨的 34 句提高到 40 句；同一段前奏連跑兩次，輸出逐字相同。
- **尚未做**：修正後還沒用全新 Agent 第三次重做整支 MV；Windows 與 Linux 尚未實測渲染。

## 踩坑修正

- **`hyperframes init` 會改到全域 skills**：它會檢查並更新已安裝的 HyperFrames skills，而且知道 Claude 與 Codex 的 skills 資料夾位置。所有 `npx hyperframes` 指令前都加 `HYPERFRAMES_SKIP_SKILLS=1`，開專案一律複製起始專案。
- **Chrome 啟動逾時**：8GB 記憶體的電腦同時跑兩個渲染時，HyperFrames 會回報「Chrome cannot start ... ETIMEDOUT」。單獨執行同一個 Chrome 只要 0.5 秒，問題出在記憶體與負載，不需要重裝。一次只跑一個渲染就好。
- **HyperFrames 不能只算一段**：試片用 `make_pilot.py`，它把 root `data-duration` 改短後渲染，算完就刪掉暫存的 `pilot.html`，否則 lint 會報兩個主檔。
- **`hyperframes snapshot` 會上傳畫面**：設了 `GEMINI_API_KEY` 時預設會把畫面送去 Gemini。skill 一律用 `check_render.py` 抽查畫面，不用 `snapshot`。
- **透明裝飾層被當成遮住文字**：`hyperframes check` 會報 `text_occluded`。起始專案把粉筆灰 Canvas 放在場景下面，並標上 `data-layout-ignore`。
- **細線條被誤判成靜止**：`freezedetect n=0.003` 會把描線和緩慢推鏡當成不動，`check_render.py` 改用實測不誤判的 `0.001`。
- **唱歌的聽寫錯字很多，還會整段漏掉**：作者用 193 秒的歌驗收時，Groq 對前奏後 30 秒只回一句幻覺「曲名字幕。」，也沒有報錯。所以 skill 固定再跑一次本機整首聽寫當第二意見，並用 `gaps` 找出還沒對到的時段補聽。時間表只拿聽寫的時間，文字一律用原稿；信心不夠的句子標成 `needs-review`，交付說明要逐條列出。
- **轉場蓋住副歌開頭**：第一次驗收的 MV，三段副歌第一句出現時都是一張空白紙，舊版檢查判定 PASS。`check_render.py` 新增「近乎空白」檢查，把這三處抓了出來。
- **縮放原點只寫一端**：GSAP 縮放時 `transformOrigin` 只寫在終點，元素會偏移數百像素，`hyperframes check` 抓不到。起始專案的 `popIn` 示範兩端都寫。
- **試片看不到後段**：超過 60 秒的片先算 draft 全片抽查，再算 high。

## 移除

把 `{{SYNC_ROOT}}/skills/code-animation-video` 移到垃圾桶即可。`video-tool-evaluation` 其他影片 skill 也在用，不要一起刪。HyperFrames 的瀏覽器快取在 `~/.cache/hyperframes`，不用時也可以移到垃圾桶。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`video-tool-evaluation`、`code-animation-video`。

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
  `video-spec-builder`, `hyperframes`, `website-to-hyperframes`,
  `remotion-to-hyperframes`, or `code-animation-video` reaches its planning gate.

For an exact one-command operation such as “lint this HyperFrames project”,
“burn this SRT with FFmpeg”, or “render this approved composition”, do not
create 61 rows solely for ceremony. Consume the existing approved
`TOOL_EVALUATION.md` when present. If the operation would select a provider,
change framing, upload data, incur cost, or expand scope, run the full
evaluation first.

## Output Contract

Create `TOOL_EVALUATION.md` in the same draft/project folder as the plan,
`video-spec.md`, `SCRIPT.md`, or composition. Read
[references/tool-catalog.md](references/tool-catalog.md) and include every
required route ID exactly once. Use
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
- TTS first resolves female or male. Female: ElevenLabs Anna Su → Edge-TTS
  HsiaoChen → macOS `say`. Male: skip ElevenLabs → Edge-TTS YunJhe → macOS
  `say`. Sensitive content starts with local `say`.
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
- `website-to-hyperframes`: validate after strategy is locked and before the
  storyboard/script gate.
- `remotion-to-hyperframes`: validate during translation planning and before
  generating HTML.
- `code-animation-video`: validate in its step 0, before composition HTML is
  written; update the affected rows when a route changes during the
  autonomous run (for example an STT fallback or a declared silent cut).
- `hyperframes-media` and `hyperframes-cli`: consume the approved evaluation for
  direct operations; invoke this skill if they must choose a route/provider.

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

| route_id | tool_or_route | status | project_reason | boundary_and_fallback |
|---|---|---|---|---|
| route-video-creation | Video Creation Automation | not-needed | A complete source recording already exists, so rebuilding the video from an idea would duplicate work. | Keep the existing-video route; switch only if the recording is rejected and a new composition is requested. |
| route-video-processing | Video Processing Automation | selected | The requested smart cut, captions, audio mix, cover, metadata, and package are this workflow's direct outputs. | Preserve the 16:9 source and pause at title or short-candidate choices that require user input. |
| planning-direct | Processing workflow plan | selected | The processing skill already covers the required edit, subtitle, audio, cover, and packaging decisions. | Record the plan here before any cut or upload; escalate only if the creative scope becomes a new video. |
| planning-video-spec-builder | Video Spec Builder | not-needed | No new shot design or animated storyboard is needed for a straightforward talking-head edit. | Invoke VideoSpec only if new scenes, complex motion, or shot-level redesign is added. |
| route-website-to-hyperframes | Website to HyperFrames | not-needed | No website is a source of brand evidence, messaging, or captured media for this recording. | If a product site becomes a required visual source, capture it only after URL and reuse scope are approved. |
| route-remotion-to-hyperframes | Remotion to HyperFrames | not-needed | The project contains video footage rather than a Remotion source-code composition. | Use the migration skill only after explicit Remotion source translation is requested. |
| route-code-animation | code-animation-video autonomous code-driven animation | not-needed | This job edits a recorded talking-head clip; no scene has to be drawn as SVG, Canvas or HTML animation. | Re-evaluate only if the user asks for a new animated segment such as an animated intro or lyric sequence; otherwise keep editing the footage. |
| gen-local-ai-film | local-ai-short-film local generative film | not-needed | Every shot already exists as recorded footage, so no scene has to be generated by MiniMax H3. | Re-evaluate only if the user asks for new generated shots and `local_film_setup.py status` reports an installed runtime; otherwise keep editing the footage. |
| gen-colab-ai-film | local-ai-short-film on a rented Colab G4 | not-needed | Every shot already exists as recorded footage, so no generated shots and no Colab compute units are needed. | Re-evaluate only if new generated shots are requested; the user must first accept the H3 licence-region risk of Colab and approve the printed cost before any `--yes` run. |
| gen-minimax-h3-cloud | media-asset-kit MiniMax H3 cloud shots | not-needed | Every shot already exists as recorded footage, so no paid cloud generation is needed for this edit. | Re-evaluate only if new generated shots are requested; then show `minimax_h3.py estimate` to the user and wait for approval before any `--yes` run. |
| asset-user-provided | Existing recording and brand assets | selected | The source video, approved logo, vocabulary, and BGM are the authoritative production inputs. | Keep originals unchanged, work from local copies, and verify every referenced path before packaging. |
| asset-image-generator | Shared Image Generator | fallback | A generated cover background may help only if no suitable source frame can support the chosen title. | Do not generate before cover direction is approved; use the active Agent adapter and disclose limitations. |
| asset-pexels | Pexels photo and video search | not-needed | The talking-head package does not require B-roll, and stock media would add attribution and editorial review. | If B-roll is later requested, check key and quota, present a manifest, and download only selected originals. |
| asset-website-capture | Browser website capture | not-needed | No web UI, product page, or live brand surface needs to appear in the final edit. | Capture only a user-approved URL and record whether screenshots may be redistributed. |
| asset-background-removal | HyperFrames u2net remove-background | not-needed | The speaker remains in the original scene, with no transparent overlay or text-behind-subject treatment. | If separation is added, distinguish subject cutout from hole-cut plate and do not claim true inpainting. |
| asset-sfx-cc0 | media-asset-kit CC0 sound-effect library | not-needed | The talking-head edit keeps its recorded room sound and adds only the approved BGM, so no extra effects are planned. | If a transition or cover reveal needs a sound, search `media_kit.py sfx` and record the Freesound id from `manifest.json`. |
| title-hyperframes-css | HyperFrames live titles | not-needed | The deliverable is a conventional processed video package rather than an HTML motion composition. | Use live titles only if the user adds an animated composition section and approves HyperFrames. |
| title-imagemagick | ImageMagick title card | fallback | A deterministic local title card can replace generated cover text or supply a simple intro if requested. | Verify Chinese font rendering and dimensions; otherwise use a clean cover background plus approved design tool. |
| voice-human | Original speaker recording | selected | Retaining the real speaker preserves identity, emotion, and natural timing without synthesis. | Do not replace or clone the voice; use cleaned original audio and measure the final mix. |
| voice-female-route | Female TTS route | not-needed | The project keeps the recorded speaker and has no missing female narration. | If female narration is added, confirm the choice and use Anna Su, then HsiaoChen, then local say. |
| voice-male-route | Male TTS route | not-needed | The project keeps the recorded speaker and has no missing male narration. | If male narration is added, skip ElevenLabs and use YunJhe, then local say. |
| voice-offline | Local private TTS route | not-needed | No synthetic reading is needed, so private text does not need local speech generation. | If confidential pickup lines are requested, start with local say and do not upload the text. |
| voice-elevenlabs-anna | ElevenLabs Anna Su | not-needed | No female synthetic narration is required for this human-voice edit. | Never call ElevenLabs for male narration; confirm credits before any later large female batch. |
| voice-edge-hsiaochen | Edge-TTS HsiaoChen | not-needed | No female synthetic fallback is required while the original speaker audio is usable. | Edge uploads text; use only after a female TTS need is approved and Anna Su is unavailable. |
| voice-edge-yunjhe | Edge-TTS YunJhe | not-needed | No male synthetic narration is required while the original speaker audio is retained. | Edge uploads text; use only after male TTS is requested, with local say as fallback. |
| voice-macos-say | macOS say | not-needed | The current edit needs no synthetic pickup lines or privacy-only narration. | Keep it as the local fallback if approved TTS providers fail or text must remain offline. |
| voice-voxcpm2 | VoxCPM2 voice cloning | excluded | The user did not request authorized cloning or voice design, and the human source audio is sufficient. | Do not load a cloning profile without explicit scope, consent, and authorized reference audio. |
| voice-breezyvoice | media-asset-kit BreezyVoice line reading | excluded | The speaker's own recorded voice is the narration and no character dialogue is generated. | Use only for character lines with a rights-cleared reference voice; never substitute it for the speaker's real voice. |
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
| previs-blender | Blender 3D previs | not-needed | The source is a single fixed talking-head camera, so there is no layout or camera move to rehearse. | Re-evaluate if new 3D scenes or complex generated camera moves are added. |
| audio-ffmpeg | FFmpeg Full audio processing | selected | The final package needs stream mapping, BGM fades, measured levels, and a verified audio stream. | Use FFmpeg Full, state the measurement basis, and remux instead of rerendering when only audio changes. |
| audio-mix-audio | mix_audio.py BGM ducking | selected | The requested background music must lower under speech without changing the approved 16:9 framing. | Record duck timing and target dB, then measure source, music bed, and final mix. |
| audio-stem-separation | media-asset-kit BS-RoFormer stems | not-needed | The approved BGM is an instrumental file and the speech track is clean, so nothing has to be separated. | If the only available music contains vocals, split it with `media_kit.py stems` and check the instrumental for artefacts before mixing. |
| caption-srt | Validated Traditional Chinese SRT | selected | A separate, editable timed subtitle file is required for accessibility and platform upload. | Generate after the final cut, apply vocabulary without changing timecodes, and run SRT validation. |
| caption-libass-drawtext | FFmpeg Full subtitles and drawtext | selected | The user wants a readable burned-caption master in addition to the separate SRT. | Confirm FFmpeg Full filters and font rendering; preserve a clean master without burned captions. |
| caption-opencv-pillow | OpenCV and Pillow subtitle fallback | fallback | It provides a cross-platform burner only if the required FFmpeg Full filters are unavailable. | Expect slower processing and verify Chinese fonts, sync, frame rate, audio remux, and output quality. |
| caption-hyperframes-dynamic | HyperFrames animated captions | not-needed | Static burned subtitles meet the brief; word-level animated captions would change the visual style. | Use only with a separately approved HyperFrames composition and verified word timestamps. |
| verify-hyperframes | HyperFrames quality checks | not-needed | No HyperFrames composition is selected for this conventional edit. | If scope changes, require lint, validate, inspect, animation map, contrast, and playback review. |
| verify-ffprobe | ffprobe final media verification | selected | Resolution, aspect ratio, duration, codec, frame rate, and both streams must be confirmed before delivery. | Fail delivery if video or audio is missing, framing changed, or duration differs unexpectedly. |
| verify-remotion-ssim | Remotion SSIM comparison | not-needed | No Remotion baseline or HyperFrames translation exists to compare. | If migration is added, align pixel format and color space before measuring the correct tier threshold. |
| handoff-video-processing | Titles, cover, metadata, highlights, and package | selected | The final request explicitly includes a publish-ready folder beyond the edited video itself. | Pause for title and optional highlight selection, then package only approved artifacts and notes. |
| exclude-kokoro | Kokoro exclusion | excluded | Kokoro was removed from the approved TTS stack and must not reappear through an old example. | Use the gender-gated shared voice route if synthesis is later requested. |
| exclude-openai-whisper | openai-whisper and OpenAI API exclusion | excluded | These routes duplicate the approved Groq and faster-whisper stack without a project benefit. | Use them only for an explicit, separately approved comparison and record the resulting cost or model download. |
| exclude-hyperframes-built-in-speech | HyperFrames built-in speech exclusion | excluded | Direct built-in TTS and raw-audio STT would bypass the shared gender and Groq-first routing rules. | HyperFrames may normalize an approved transcript, but provider selection stays in the shared speech routes. |
| exclude-vertical-short | Automatic 9:16 crop exclusion | excluded | The user requires the original 16:9 composition and did not request reframing or a vertical variant. | Preserve source dimensions and framing; make any later format change an explicit, previewed decision. |
AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_REFERENCES_EXAMPLE_PROCESSING_EVALUATION_MD_4DB522276E

# video-tool-evaluation/references/tool-catalog.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-tool-evaluation/references/tool-catalog.md")"
cat > "{{SYNC_ROOT}}/skills/video-tool-evaluation/references/tool-catalog.md" <<'AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_REFERENCES_TOOL_CATALOG_MD_6592FBEAB8'
# Shared Video Tool Catalog

Every planning-capable video workflow must assess every route below. Selection
is not required; explicit, project-specific `not-needed`, `unavailable`, and
`excluded` decisions are valid.

## Required Route IDs

### Workflow routing

| route_id | Tool or decision to assess |
|---|---|
| `route-video-creation` | Use `video-creation-automation` when no source video exists and the work starts from an idea, script, or assets. |
| `route-video-processing` | Use `video-processing-automation` when raw or finished video already exists and needs editing, captions, packaging, or enhancement. |
| `planning-direct` | Use the calling skill's direct interview/plan when its existing gate is sufficient. |
| `planning-video-spec-builder` | Use `video-spec-builder` when shot-level requirements, capabilities, or storyboard decisions need deeper clarification. |
| `route-website-to-hyperframes` | Use `website-to-hyperframes` when a live website is the source of brand/product evidence and capture assets. |
| `route-remotion-to-hyperframes` | Use `remotion-to-hyperframes` only for an explicit source-code migration from Remotion. |
| `route-code-animation` | Use `code-animation-video` when the video itself is a code-driven SVG/Canvas/HTML animation (lyric MV, teaching or greeting animation) that the agent should finish autonomously: measured audio first, verbatim lyrics or specified text, a pilot render before the full render, and measured spot-checks with an honest delivery report. |
| `gen-local-ai-film` | Use `local-ai-short-film` for a fully local generative 16:9 AI short drama (local Qwen first frames, BreezyVoice dialogue, MiniMax H3 video, Music 3 score) only when `local_film_setup.py status` reports an installed runtime on a qualifying Windows + NVIDIA machine; assess its non-commercial components, the H3 licence region exclusions, and the required AI-generated disclosure. |
| `gen-colab-ai-film` | Use `local-ai-short-film` in Colab mode (`local_film_setup.py colab`) to run the same 16:9 AI short-drama workflow on a rented Google Colab G4 GPU when no qualifying local GPU exists: H3 shots only (`start --h3-only` then `batch`), the whole film in the cloud (`start`, `smoke`, `film`), or local + Colab together (`hybrid`); assess the user's Google AI plan or Colab compute units and the cost printed before each `--yes`, the recorded user acceptance that Colab G4 machines run in the US/EU (MiniMax H3 licence-excluded regions), that the film folder must live inside the upstream copy with deliverables copied back to the project, the non-commercial components, and the required AI-generated disclosure. |
| `gen-minimax-h3-cloud` | Use `media-asset-kit` `minimax_h3.py` to generate 4-15 s MiniMax H3 shots in the cloud (text, first frame, first+last frame, or reference images/video/audio) when no qualifying local GPU exists or only a few generated shots are needed; assess the per-second price shown by its estimate and get explicit user approval before `--yes`, the upload of prompt and inputs, the first-frame versus reference-audio exclusivity, the H3 licence region exclusions, and the required AI-generated disclosure. |

### Assets and titles

| route_id | Tool or decision to assess |
|---|---|
| `asset-user-provided` | Existing photos, video, audio, screenshots, documents, logo, brand assets, fonts, music, and reference links. |
| `asset-image-generator` | Current Agent native image generation through the shared `image-generator` route. |
| `asset-pexels` | Pexels photo/video search, live key/quota health, manifest review, source page, creator attribution, and unchanged framing. |
| `asset-website-capture` | Website screenshot/DOM/style capture through the website workflow or approved browser route. |
| `asset-background-removal` | HyperFrames `remove-background`/u2net for transparent subject layers; distinguish cutout, hole-cut plate, and true inpainting. |
| `asset-sfx-cc0` | `media-asset-kit` CC0 sound-effect library (`media_kit.py sfx`): real Freesound recordings for footsteps, doors, paper, crowds and ambience; assess fit, CC0 provenance in `manifest.json`, and stray foreign speech in ambience beds. |
| `title-hyperframes-css` | HyperFrames/CSS live title and text treatment. |
| `title-imagemagick` | ImageMagick deterministic PNG title cards through `make_title_card.py`. |

### Voice and TTS

| route_id | Tool or decision to assess |
|---|---|
| `voice-human` | Existing or newly recorded human narration. |
| `voice-female-route` | Female route decision: Anna Su → HsiaoChen → local `say`. |
| `voice-male-route` | Male route decision: skip ElevenLabs → YunJhe → local `say`. |
| `voice-offline` | Sensitive/private narration forced to local macOS `say`. |
| `voice-elevenlabs-anna` | ElevenLabs Anna Su, female only; assess key, quota/credits, cloud text upload, and batch size. |
| `voice-edge-hsiaochen` | Edge-TTS `zh-TW-HsiaoChenNeural`, female fallback/default-quality comparison. |
| `voice-edge-yunjhe` | Edge-TTS `zh-TW-YunJheNeural`, male primary route. |
| `voice-macos-say` | macOS `say` local fallback for either gender and private content. |
| `voice-voxcpm2` | Authorized cloned voice: primary is the Breeze Blue cloud clone via `voice-reply --breeze-profile`, with local VoxCPM2 as its fallback; VoxCPM2 alone for offline/confidential cloning or voice design. Explicit request and consent only. |
| `voice-breezyvoice` | `media-asset-kit` BreezyVoice zero-shot Taiwanese-Mandarin line reading (`media_kit.py tts`) only for `local-ai-short-film` character lines or an explicit request; needs a reference voice the user has rights to and its verbatim transcript, never the user's own voice (that is the `voice-voxcpm2` route, i.e. `voice-reply --breeze-profile`) and never general narration; assess CPU speed and listen to several seeds. |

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
| `compose-playwright-ffmpeg` | Shared browser capture plus FFmpeg fallback when HyperFrames is not the selected renderer. |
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
| `caption-srt` | Timed SRT derived from the actual narration or human recording, with vocabulary cleanup and validation. |
| `caption-libass-drawtext` | FFmpeg Full `subtitles`/`ass` and `drawtext` burn-in or text overlay. |
| `caption-opencv-pillow` | OpenCV/Pillow subtitle burner only when FFmpeg Full/libass is unavailable. |
| `caption-hyperframes-dynamic` | HyperFrames timed, word-highlighted, karaoke, or other animated captions. |

### Verification and packaging

| route_id | Tool or decision to assess |
|---|---|
| `verify-hyperframes` | HyperFrames lint, validate, inspect, animation map, contrast, first/last-frame, and playback review. |
| `verify-ffprobe` | Final resolution, duration, aspect ratio, frame rate, codec, video stream, and audio stream verification. |
| `verify-remotion-ssim` | Remotion-to-HyperFrames pixel-format alignment, SSIM diff, tier threshold, and frame-strip diagnosis. |
| `handoff-video-processing` | Subtitle cleanup, titles, cover, metadata/SEO, highlight clips, and upload-package handoff. |

### Explicit exclusions and format boundary

| route_id | Tool or decision to assess |
|---|---|
| `exclude-kokoro` | Kokoro is removed and must not return as a TTS route. |
| `exclude-openai-whisper` | Python `openai-whisper` and the OpenAI Whisper API are not defaults because they duplicate the approved STT stack. |
| `exclude-hyperframes-built-in-speech` | Direct HyperFrames built-in TTS/STT commands are not Arry's default speech routes. |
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

Generic reasons such as “not needed”, `TBD`, `N/A`, or empty cells do not pass
validation.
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
    "asset-website-capture",
    "asset-background-removal",
    "asset-sfx-cc0",
    "title-hyperframes-css",
    "title-imagemagick",
    "voice-human",
    "voice-female-route",
    "voice-male-route",
    "voice-offline",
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
    "previs-blender",
    "audio-ffmpeg",
    "audio-mix-audio",
    "audio-stem-separation",
    "caption-srt",
    "caption-libass-drawtext",
    "caption-opencv-pillow",
    "caption-hyperframes-dynamic",
    "verify-hyperframes",
    "verify-ffprobe",
    "verify-remotion-ssim",
    "handoff-video-processing",
    "exclude-kokoro",
    "exclude-openai-whisper",
    "exclude-hyperframes-built-in-speech",
    "exclude-vertical-short",
)
ALLOWED_STATUSES = {
    "selected",
    "fallback",
    "not-needed",
    "unavailable",
    "excluded",
}
PLACEHOLDER_PATTERN = re.compile(
    r"(?:\b(?:pending|tbd|todo|n/?a|fill)\b|待定|待補|稍後|不需要$)",
    re.IGNORECASE,
)


def parse_rows(text: str) -> dict[str, tuple[str, str, str, str, int]]:
    rows: dict[str, tuple[str, str, str, str, int]] = {}
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.lstrip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 5:
            continue
        route_id, tool, status, reason, boundary = cells
        if route_id not in REQUIRED_ROUTE_IDS:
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
        print(
            "Self-test passed: "
            f"{len(rows)}/{len(REQUIRED_ROUTE_IDS)} routes assessed; "
            "incomplete catalog rejected."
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

    print(
        f"Tool evaluation valid: {len(rows)}/{len(REQUIRED_ROUTE_IDS)} routes assessed."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_SCRIPTS_VALIDATE_TOOL_EVALUATION_PY_4DEA47693E

test -f "{{SYNC_ROOT}}/skills/video-tool-evaluation/SKILL.md" && echo "video-tool-evaluation installed for Codex, Claude, and AntiGravity"

# ---- code-animation-video ----
mkdir -p "{{SYNC_ROOT}}/skills/code-animation-video"
# code-animation-video/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/SKILL.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SKILL_MD_0E95F5A366'
---
name: code-animation-video
description: "觸發：做會動的動畫影片、歌詞 MV、教學或祝福動畫，用 SVG／Canvas／HTML 程式渲染 MP4 並自我檢查。"
metadata:
  short-description: "用 SVG／Canvas／HTML 時間軸做會動的影片，渲染 MP4 並自我檢查"
  version: "0.2.0"
  last-updated: "2026-10-11"
---

# 程式動畫影片

把一個主題（可附歌曲、旁白、歌詞、照片）做成**真的會動、可以播放的 MP4**，同時交付可修改的動畫原始專案。畫面一律由程式控制：SVG、Canvas、HTML/CSS 放在同一條 GSAP 時間軸上，用 HyperFrames 逐格渲染。聲音、字幕和指定文字以使用者給的版本為準，不改一個字。

這個 skill 的重點不是「會寫動畫」，而是**自己做完、自己驗收、誠實回報**：先量音檔、再排畫面，先算試片、再算全片，每一步都用腳本量出來的數字和實際看過的畫面當證據。

## 什麼時候用

- 「幫我做一支會動的動畫影片／動畫 MV／歌詞影片／教學動畫／祝福影片」。
- 使用者給了主題，可能附歌曲、旁白、歌詞、照片、標誌，要 MP4 和原始檔。
- 使用者貼了〈填空範本〉（見 [references/brief-template.md](references/brief-template.md)）或類似的需求單。

## 什麼時候不要用

- 已經有影片要剪、上字幕、做上架包：用 `video-processing-automation`。
- 使用者想逐關審腳本與設計，或要用 TTS 旁白加圖庫素材做解說片：用 `video-creation-automation`。
- 要寫實的 AI 生成畫面（人物演戲、實景）：用 `local-ai-short-film` 或生圖工具，不是這裡。
- 只要分鏡或企劃、不要成片：用 `video-spec-builder`。
- 要直式 9:16：只有使用者明確指定才做，不自動裁切或改構圖。

## 需要的輸入

只有**主題**是必填。其他欄位（觀眾、用途、片長、比例、風格、指定文字、素材）沒填就自行決定並寫進 `BRIEF.md`。預設值：30–60 秒、16:9、1920×1080、30 fps、H.264 MP4、`yuv420p`。

**只有缺少無法替代的素材才問**，例如：說有附歌曲卻讀不到、要做歌詞 MV 卻沒有歌詞文字、影片主角就是某個標誌或某位真人卻沒給素材。一次只問一件事。

想做有人聲的歌詞 MV 卻還沒有歌：Agent 可以先寫歌詞與曲風描述，歌由使用者在 Suno 網頁手動做好，交回 MP3 和歌詞文字檔（Suno 沒有官方 API，不代操作網站、不接第三方非官方 API）。步驟見 [references/music-video-mode.md](references/music-video-mode.md)〈0. 還沒有歌〉。

## 自主程度

- 未填的欄位直接決定，理由寫進 `BRIEF.md`，不逐項確認。
- 試片檢查通過就直接做全片，不用等使用者再說一次。
- 以下照全域規則處理，不因本 skill 而略過：
  - 要旁白卻只有文字時，先問男聲或女聲，再走共用 `voice-reply`。
  - 私人素材上傳雲端（例如聽寫）前要有同意；沒有就改走本機。
  - 付費額度、下載受版權保護的素材都要先問。
- 不直接跑 `hyperframes snapshot`：設了 `GEMINI_API_KEY` 時它會把畫面上傳給 Gemini。看未渲染的畫面用 `preview_frames.py`（一定移除金鑰並關掉 Gemini 分析），看成品用 `check_render.py`。
- 所有 `npx hyperframes` 指令都加 `HYPERFRAMES_SKIP_SKILLS=1`，也不跑 `hyperframes init`，以免它改到全域 skills。

## 工作流程

完整細節、檔案格式與指令在 [references/production-workflow.md](references/production-workflow.md)。歌詞 MV 另讀 [references/music-video-mode.md](references/music-video-mode.md)。踩過的坑在 [references/pitfalls.md](references/pitfalls.md)，開始前先掃一遍。

0. **建資料夾與工具評估**：建立影片資料夾（結構見 workflow 文件）。四格專案放 `100_Todo/projects/<影片名>/`。複製 `assets/starter/` 成 `project/`。用共用 `video-tool-evaluation` 寫 `planning/TOOL_EVALUATION.md`，跑它的 validator 通過才往下做。
1. **盤點素材、查證事實**：列出讀得到與讀不到的檔案。主題涉及真人、事件或數據時，上網查證重要事實，來源寫進 `planning/SOURCES.md`。不編造來源、標誌或人物肖像；使用者沒給的照片、校徽、商標一律不虛構，改用抽象圖形。
2. **一個核心訊息、腳本、逐鏡表**：`planning/SCRIPT.md` 寫一句核心訊息與精簡腳本。`planning/SHOTS.md` 的每一鏡都要寫「正在發生的動作」和「怎麼帶到下一鏡」。不准有只換靜態圖的鏡頭。
3. **聲音先行**：
   - 有歌曲或旁白：`scripts/audio_probe.py` 量出實際長度，影片長度就是音檔長度。歌詞或旁白稿用 `scripts/lyrics_timeline.py` 建逐句時間表，聽寫跑兩份：共用正式路線，加上 `scripts/stt_words.py` 的本機整首第二意見。還有對不到的句子時，用 `gaps` 找出時段補聽。只對時間，文字永遠用原稿。
   - 沒有任何音訊：用 `scripts/synth_score.py` 生成原創配樂與轉場音效（只有鋪底，沒有人聲）；做不到就交無聲版並在交付說明寫清楚。要有人聲的歌，改走 Suno 網頁手動做（見上方〈需要的輸入〉）。
   - 不改原曲的速度、音高與演唱。
4. **做動畫**：在 `project/index.html` 改寫示範場景。所有動作、鏡頭、轉場、Canvas 畫面、字幕都掛在同一條 seek 驅動的時間軸上。第 0 格就要看得到主題。字幕與歌詞只從 `timeline.js` 產生，指定文字逐字照抄 `BRIEF.md`。不用生成圖片畫字。修改期間用 `lint` 加 `scripts/preview_frames.py` 看改到的時間點；算試片前跑一次 `npx hyperframes check . --at-transitions`。
5. **試片**：`scripts/make_pilot.py` 算出 10–15 秒試片（有歌詞時延伸到第一句之後），算完自動刪掉暫存檔，再跑 `scripts/check_render.py`。**親眼看每一張抽查畫面**：風格、字型（放大一格確認，沒有豆腐字）、畫面真的在動、文字正確、字幕對拍。有問題修完重算。
6. **全片**：片長超過 60 秒時，先用 `preview_frames.py` 把每個場景與轉場看過一輪，再用 draft 算一次全片、跑 `check_render.py` 並看畫面，修完才算 high；試片只看得到開頭。渲染輸出存成 log，確認字型與 GSAP 真的有載到（斷網時渲染照樣會「成功」，但字型是錯的）。用 high 品質渲染到 `01_Final_Output/<影片名>.mp4`。跑 `check_render.py --audio <原音檔> --transitions <SHOTS.md 的轉場時間>`；有副歌時另外用 `--times` 加上每段副歌（`lyrics_timeline.py sections --kind chorus --times`）。逐張看抽查畫面，修掉黑畫面、空白轉場、錯字、卡頓、聲畫不同步、音訊截斷，修完重算重查。
7. **交付**：`01_Final_Output/` 放 MP4，有語音或歌詞時再放 SRT（`lyrics_timeline.py srt`），以及 `DELIVERY.md`。`DELIVERY.md` 依範本分成「已渲染並檢查」與「仍需在其他環境完成」，並附實際用到的引擎與版本。

## 停止條件

- 缺少無法替代的素材：停下來，只問那一件。
- 渲染環境不能用（沒有 Node 22 以上、FFmpeg 或可啟動的 Chrome），或輸出環境放不下完整檔案：交付原始專案、能交的預覽與本機渲染步驟，`DELIVERY.md` 標「未渲染」。不可聲稱已完成。
- 讀不到音檔或無法聽寫：先做動畫專案與逐鏡表，歌詞時間標為估計，不聲稱已音畫同步。
- `check_render.py` 回報 `FAIL`，或抽查畫面有錯字：不能交付成「完成」，修好或如實列為未完成。
- 使用者要用真人肖像、他人商標或受版權保護的歌曲，卻無法確認來源：不代為下載，請使用者提供。

## 驗收標準

- `planning/TOOL_EVALUATION.md` 通過 `video-tool-evaluation` 的 validator。
- 試片在全片之前算過，也檢查過，紀錄寫在 `DELIVERY.md`。
- 全片 `check_render.py` 結果是 `PASS`：尺寸、fps、編碼、音軌、長度與原音檔一致，聲音沒有被截斷，也沒有 1 秒以上的黑畫面。「畫面靜止」與「近乎空白」警告都已修掉，或在交付說明寫明理由（例如結尾停格）。
- 片長超過 60 秒時，draft 全片算過、也抽查過，紀錄寫在 `DELIVERY.md`。
- 有歌詞或旁白時，`lyrics_timeline.py check` 的錯誤是 0。`needs-review` 的句子在 `DELIVERY.md` 逐條列出。SRT 由同一份 `timeline.json` 產生。
- 指定文字在畫面上逐字正確；抽查畫面確實看過，包括開頭、中段、每個轉場、每段副歌與結尾。
- 交付物齊全：MP4、`project/` 原始專案、`ASSETS.md` 素材清單、`SHOTS.md` 逐鏡表、需要時的 SRT，以及 `DELIVERY.md`。

## 三 Agent adapter

- 共用步驟：三個 Agent 跑同一組 `scripts/`（只需要 Python 3.9 以上與 FFmpeg）、同一份 starter，以及同一條 `npx hyperframes@latest` 渲染路線（需要 Node.js 22 以上）。輸出的資料夾結構與 `DELIVERY.md` 契約相同。
- Codex adapter：sandbox 要能連 npm registry、jsdelivr 與 Google Fonts，並能寫入影片資料夾、`~/.npm`、`~/.cache/hyperframes`。抽查畫面用內建的看圖工具開 JPG；查證事實用 web search。
- Claude adapter：用 Bash 跑腳本；長時間渲染放背景執行。抽查畫面用 Read 開 JPG；查證用 WebSearch／WebFetch。
- AntiGravity adapter：用終端機工具跑腳本與渲染；抽查畫面用它的看圖或瀏覽器能力；查證用它的搜尋工具。
- Fallback：Agent 不能看圖時，必須在 `DELIVERY.md` 寫「抽查畫面未經目視」，並請使用者開 `contact_sheet.jpg`。沒有 shell 時，把 workflow 文件裡的指令交給使用者在終端機執行。
- 驗證：三條路徑都要產出 `check_render.py` 的 `render_check.json` 與 `lyrics_timeline.py check` 的結果，作為同一套證據。

## 檔案

- `scripts/audio_probe.py`：音檔實際長度、靜音、能量段落、速度估計。
- `scripts/lyrics_timeline.py`：逐句時間表 `init`／`align`（可合併多份聽寫）／`gaps`／`set`／`sections`／`check`／`srt`／`js`。
- `scripts/stt_words.py`：本機 faster-whisper 逐字聽寫（整首或指定時段），補正式聽寫漏掉的段落。
- `scripts/synth_score.py`：原創配樂與轉場音效（沒有音訊時）。
- `scripts/make_pilot.py`：只算前段的試片，算完自動刪掉暫存的 `pilot.html`。
- `scripts/check_render.py`：成品量測與抽查畫面。
- `scripts/preview_frames.py`：不渲染、只在本機抓任意時間點的畫面，可放大看字型。
- `assets/starter/`：可直接渲染的 HyperFrames 起始專案，示範一筆畫線、鏡頭推移、Canvas 時間函式與字幕層。
- `references/`：填空範本與範例、完整流程、歌詞 MV 模式、踩坑紀錄。
- `references/local-examples/`：只在作者的 skills 主版本裡，不隨 LazyPack 發布。內有教師節 MV 的原始歌曲與歌詞、兩次驗收的成品與動畫原始檔，以及沒裝 skill 的月相基準測試。想看一支完整的片實際怎麼做時，先讀 `references/local-examples/INDEX.md`；資料夾不存在就略過。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SKILL_MD_0E95F5A366

# code-animation-video/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/agents/openai.yaml" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "程式動畫影片"
  short_description: "用 SVG／Canvas／HTML 時間軸做會動的影片，渲染 MP4 並自我檢查"
  default_prompt: "用 $code-animation-video 為這個主題做一支 30 秒、16:9 的動畫影片，交付 MP4 與原始專案。"
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_AGENTS_OPENAI_YAML_DEB9755D27

# code-animation-video/assets/starter/index.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/starter/index.html")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/starter/index.html" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_STARTER_INDEX_HTML_F30B5044D6'
<!doctype html>
<!--
  code-animation-video starter (HyperFrames root composition, 1920x1080).
  Copy this folder into the video project, then replace the demo scenes.

  Contract kept by every edit:
  - One paused GSAP timeline registered as window.__timelines["main"]; every
    motion, camera move, canvas frame and caption is placed on it, so any
    frame can be rendered by seeking. No Math.random(), Date.now(),
    requestAnimationFrame or standalone gsap.to().
  - The root data-duration equals the measured audio length (audio_probe.py).
  - Words on screen come from timeline.js (lyrics_timeline.py js) or are typed
    here verbatim from the brief. Never draw words inside generated images.
  - audio/track.wav is the user's song/narration or the synth_score.py bed.
    For a declared silent cut, delete the <audio> element.
-->
<html lang="zh-Hant">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <!-- Google Fonts (OFL). Rendering needs network access; check the glyph style in a zoomed spot frame. -->
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link
      href="https://fonts.googleapis.com/css2?family=LXGW+WenKai+TC:wght@400;700&family=Noto+Sans+TC:wght@500;700&display=block"
      rel="stylesheet"
    />
    <script
      src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"
      integrity="sha384-sG0Hv1tP1lZCk9KQmrIbY/XNwi+OY84GQqhMscbnsoBFqAz8KNCil1kvfL3Hbbk2"
      crossorigin="anonymous"
    ></script>
    <script src="timeline.js"></script>
    <style>
      :root {
        --paper: #f4ecdc;
        --ink: #2f3b35;
        --chalk: #fdfbf5;
        --board: #2e4a3f;
        --accent: #e8a23a;
        --hand: "LXGW WenKai TC", serif;
        --sans: "Noto Sans TC", sans-serif;
      }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1920px; height: 1080px; overflow: hidden; background: var(--board); }
      body { font-family: var(--hand); color: var(--chalk); }
      #root { position: relative; width: 1920px; height: 1080px; overflow: hidden; }

      /* Layers, back to front: board, dust canvas, camera (scenes), captions. */
      .board { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 40%, #3a5a4d 0%, var(--board) 70%); }
      .grain { position: absolute; inset: 0; opacity: 0.18; mix-blend-mode: overlay; }
      #camera { position: absolute; inset: 0; transform-origin: 50% 50%; }
      .scene { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; }
      .scene svg { width: 1920px; height: 1080px; overflow: visible; }
      /* CSS beats SVG presentation attributes: a class that sets fill or opacity overrides
         fill="..." / opacity="..." on every element that carries it. Keep such classes
         for strokes only, and give filled shapes their own class or attributes. */
      .chalk-line { fill: none; stroke: var(--chalk); stroke-width: 7; stroke-linecap: round; stroke-linejoin: round; }
      .title {
        position: absolute; left: 0; right: 0; top: 150px; text-align: center;
        font-size: 96px; font-weight: 700; letter-spacing: 0.06em;
      }
      #dust { position: absolute; inset: 0; width: 1920px; height: 1080px; pointer-events: none; }

      /* Caption safe area: inside 5% margins, at most two lines. */
      #captions { position: absolute; left: 96px; right: 96px; bottom: 80px; height: 200px; }
      .cue {
        position: absolute; left: 0; right: 0; bottom: 0; text-align: center;
        opacity: 0; visibility: hidden;
      }
      /* A soft backplate keeps captions readable on dark boards and light paper alike,
         so caption colour never has to follow the scene. */
      .cue span {
        display: inline-block; padding: 8px 28px; border-radius: 14px;
        background: rgba(24, 30, 27, 0.62);
        font-family: var(--sans); font-size: 60px; font-weight: 700; line-height: 1.35;
        color: #fffdf6;
      }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="12" data-width="1920" data-height="1080">
      <div class="board"></div>
      <svg class="grain" width="1920" height="1080" aria-hidden="true">
        <filter id="noise"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="3" /></filter>
        <rect width="100%" height="100%" filter="url(#noise)" />
      </svg>

      <!-- Decorative dust sits behind the scenes so it never covers text. -->
      <canvas id="dust" width="1920" height="1080" data-layout-ignore></canvas>

      <div id="camera">
        <!-- Scene 1 (0-6 s): one chalk stroke draws an open book while the title writes in. -->
        <div class="scene" id="scene-book">
          <svg viewBox="0 0 1920 1080" aria-hidden="true">
            <path id="book" class="chalk-line"
              d="M960 760 C820 700 650 700 520 740 L520 470 C650 430 820 430 960 500 C1100 430 1270 430 1400 470 L1400 740 C1270 700 1100 700 960 760 L960 500" />
          </svg>
          <div class="title" id="title">示範：一筆畫出的課本</div>
        </div>
        <!-- Scene 2 (5-12 s): the book's spine grows into a tree; the camera follows it up.
             Keep drawings above y=780 at every camera position: the caption band is below. -->
        <div class="scene" id="scene-tree">
          <svg viewBox="0 0 1920 1080" aria-hidden="true">
            <path id="trunk" class="chalk-line" d="M960 700 C950 600 975 530 960 420 C948 330 965 260 960 170" />
            <path id="branches" class="chalk-line"
              d="M960 420 C900 380 840 360 780 300 M962 360 C1030 320 1090 300 1150 240 M960 260 C910 230 880 200 860 150 M961 230 C1010 200 1040 170 1060 120" />
            <!-- Static position on the outer group, animation on the inner one (see popIn). -->
            <g transform="translate(1150 240)">
              <g id="blossom"><circle r="26" fill="none" stroke="#e8a23a" stroke-width="6" /></g>
            </g>
          </svg>
        </div>
      </div>

      <div id="captions"></div>

      <audio id="track" src="audio/track.wav" data-start="0" data-duration="12" data-track-index="9" data-volume="1"></audio>
    </div>

    <script>
      (function () {
        const DURATION = 12; // keep equal to the root data-duration
        window.__timelines = window.__timelines || {};
        const tl = gsap.timeline({ paused: true });

        // Line drawing: hide each path behind its own dash, then tween the offset to 0.
        // The gap is longer than the path and the start offset adds a margin, so a round
        // line cap cannot leave a dot at the start point before drawing begins.
        function drawPath(selector, at, seconds) {
          document.querySelectorAll(selector).forEach((path) => {
            const length = path.getTotalLength();
            tl.fromTo(path, { strokeDasharray: `${length} ${length + 40}`, strokeDashoffset: length + 20 },
              { strokeDashoffset: 0, duration: seconds, ease: "power1.inOut" }, at);
          });
        }

        // Scene 1: frame 0 already shows the title (it is the thumbnail); the
        // book starts drawing at once and the camera never stands still.
        drawPath("#book", 0, 3.2);
        tl.fromTo("#title", { opacity: 0.85, y: 0 }, { opacity: 1, y: -12, duration: 4.6, ease: "sine.inOut" }, 0);
        tl.fromTo("#camera", { scale: 1, y: 0 }, { scale: 1.04, y: 0, duration: 4.6, ease: "none" }, 0);

        // Hand-off: the camera pushes into the spine while scene 1 fades,
        // so the next scene starts from the last thing the viewer looked at.
        tl.fromTo("#camera", { scale: 1.04, y: 0 }, { scale: 1.12, y: 30, duration: 2, ease: "power2.inOut", immediateRender: false }, 4.6);
        tl.fromTo("#scene-book", { opacity: 1 }, { opacity: 0, duration: 1, ease: "power1.in" }, 5.2);
        tl.set("#scene-book", { visibility: "hidden" }, 6.3);

        // Scene 2: trunk then branches grow; the camera drifts up with them.
        tl.fromTo("#scene-tree", { opacity: 0 }, { opacity: 1, duration: 0.6 }, 5.0);
        drawPath("#trunk", 5.2, 2.4);
        drawPath("#branches", 7.0, 2.6);
        tl.fromTo("#camera", { y: 30 }, { y: 60, duration: 5.4, ease: "sine.inOut", immediateRender: false }, 6.6);

        // Scale-in with the origin stated on BOTH ends. Writing transformOrigin only in
        // the "to" vars lets GSAP compute the "from" state around a different origin,
        // and the element lands hundreds of pixels off. Animate an inner group whose
        // parent carries the static translate, never a group that has its own transform.
        function popIn(selector, at, seconds = 0.6) {
          const origin = { transformOrigin: "50% 50%", smoothOrigin: false };
          tl.fromTo(selector, { scale: 0, ...origin }, { scale: 1, ...origin, duration: seconds, ease: "back.out(2)" }, at);
        }
        popIn("#blossom", 9.4);

        // Canvas layer: chalk dust is a pure function of time (seeded PRNG),
        // redrawn whenever the timeline is seeked.
        const canvas = document.getElementById("dust");
        const ctx = canvas.getContext("2d");
        function mulberry32(seed) {
          return function () {
            seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
            let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
            t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
            return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
          };
        }
        const rand = mulberry32(42);
        const motes = Array.from({ length: 60 }, () => ({
          x: rand() * 1920, y: rand() * 1080, r: 1 + rand() * 2.5, speed: 8 + rand() * 18, phase: rand() * 6.28,
        }));
        function drawDust(t) {
          ctx.clearRect(0, 0, 1920, 1080);
          for (const m of motes) {
            const y = (m.y - m.speed * t + 1080) % 1080;
            const x = m.x + Math.sin(t * 0.6 + m.phase) * 14;
            ctx.globalAlpha = 0.25 + 0.2 * Math.sin(t + m.phase);
            ctx.beginPath();
            ctx.arc(x, y, m.r, 0, Math.PI * 2);
            ctx.fillStyle = "#fdfbf5";
            ctx.fill();
          }
        }
        const clock = { t: 0 };
        tl.fromTo(clock, { t: 0 }, { t: DURATION, duration: DURATION, ease: "none", onUpdate: () => drawDust(clock.t) }, 0);

        // Captions: built from timeline.js, never typed by hand, at most two lines.
        const cues = (window.CUE_TIMELINE && window.CUE_TIMELINE.cues) || [];
        const box = document.getElementById("captions");
        cues.forEach((cue) => {
          const el = document.createElement("div");
          el.className = "cue";
          const plate = document.createElement("span");
          cue.lines.forEach((line, i) => {
            if (i) plate.appendChild(document.createElement("br"));
            plate.appendChild(document.createTextNode(line));
          });
          el.appendChild(plate);
          box.appendChild(el);
          const fade = Math.min(0.2, (cue.end - cue.start) / 4);
          tl.set(el, { visibility: "visible" }, cue.start);
          tl.fromTo(el, { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: fade, ease: "power1.out" }, cue.start);
          tl.to(el, { opacity: 0, duration: fade, ease: "power1.in" }, cue.end - fade);
          tl.set(el, { visibility: "hidden" }, cue.end);
        });

        tl.set({}, {}, DURATION); // pin the timeline length to the composition length
        window.__timelines["main"] = tl;
      })();
    </script>
  </body>
</html>
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_STARTER_INDEX_HTML_F30B5044D6

# code-animation-video/assets/starter/timeline.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/starter/timeline.js")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/starter/timeline.js" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_STARTER_TIMELINE_JS_A64C90CFBC'
// Placeholder so the starter renders before any lyrics or narration exist.
// Replace it with: lyrics_timeline.py js timeline.json --out timeline.js
window.CUE_TIMELINE = { kind: "none", audio_duration_s: null, cues: [] };
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_STARTER_TIMELINE_JS_A64C90CFBC

# code-animation-video/references/brief-template.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/brief-template.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/brief-template.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_BRIEF_TEMPLATE_MD_C9851F78FA'
# 需求填空範本與範例

使用者可以直接複製下面的範本，填好再交給任何一個 Agent，觸發 `code-animation-video`。Agent 收到時要做兩件事：把填好的內容存成 `planning/BRIEF.md`，再把沒填的欄位補上自己的決定與理由。

## 填空範本

```text
請為以下主題製作一支真正會動、可播放的動畫影片，並交付可修改的原始專案。
【主題】[填入主題]
【目標觀眾】[選填，例如國中生、家長、一般大眾]
【影片用途】[選填，例如教學、祝福、宣傳、社群貼文]
【片長】[選填；未填時以 30–60 秒為目標]
【畫面比例】[選填；未填時使用 16:9]
【風格】[選填；未填時請依主題提出合適的視覺風格]
【指定文字】[選填；必須逐字正確呈現]
【提供素材】[選填；例如歌曲、歌詞、照片、標誌、參考資料]
請按以下流程完成：
1. 先確認能讀取哪些素材。若主題涉及真實人物、事件或數據，查證重要事實並記錄來源；不要編造來源、標誌或人物肖像。
2. 決定影片要傳達的一個核心訊息，寫出精簡腳本與逐鏡時間表。每個鏡頭都要有「正在發生的動作」，並說明它如何帶出下一鏡；不要只做靜態圖片輪播。
3. 用 SVG、Canvas、HTML 或適合此題材的程式方式製作動畫。讓文字、物件、鏡頭與轉場由時間軸控制，保留可修改的程式與素材。
4. 若我提供歌曲或旁白，先量測實際音檔長度，再依聲音安排畫面與字幕；歌詞及指定文字不得擅自修改。若沒有提供音訊，可製作適合的原創音效或配樂；做不到時請交付無聲版並如實說明。
5. 先渲染 10–15 秒試片，檢查風格、字體和動作，再完成整支影片。請實際輸出 MP4，不要只交分鏡、程式碼或無法播放的預覽。
6. 完成後抽查開頭、中段、轉場和結尾，修正黑畫面、文字錯誤、卡頓、聲畫不同步及音訊截斷。
交付：可播放的 MP4、可修改的原始專案、使用素材清單、逐鏡時間表；若影片有語音或歌詞，再附 SRT 字幕。請清楚區分「已渲染並檢查」和「仍需在其他環境完成」的部分。
如果未填的欄位不妨礙製作，請自行做合理決定並繼續；只有缺少不可替代的素材時才向我詢問。
```

## 範本每一條對應到 skill 的哪裡

| 範本要求 | skill 怎麼做 | 證據 |
| :-- | :-- | :-- |
| 確認能讀哪些素材 | 步驟 1 盤點，寫進 `ASSETS.md` | 讀得到／讀不到清單 |
| 查證事實、不編造 | 步驟 1 上網查，寫進 `SOURCES.md` | 來源網址與查閱日期 |
| 一個核心訊息、逐鏡表 | 步驟 2 寫 `SCRIPT.md`、`SHOTS.md` | 每鏡都有動作與銜接 |
| 程式動畫、時間軸控制 | 步驟 4，starter 的單一 GSAP 時間軸 | `hyperframes lint` 0 錯誤 |
| 先量音檔、文字不改 | 步驟 3 `audio_probe.py`、`lyrics_timeline.py` | `check` 0 錯誤 |
| 沒音訊就做原創配樂 | 步驟 3 `synth_score.py` | `score.json` 記錄參數 |
| 想要有人聲的歌但還沒有 | Agent 寫歌詞與曲風，使用者在 Suno 網頁做好交回（`music-video-mode.md` 第 0 節） | 交回的 MP3 與歌詞文字檔 |
| 先試片再全片 | 步驟 5 `make_pilot.py` | 試片的 `render_check.json` |
| 抽查與修正 | 步驟 6 `check_render.py` 加上親眼看畫面 | `PASS` 與看過的畫面清單 |
| 分清已完成與未完成 | 步驟 7 `DELIVERY.md` 範本 | 兩個分區都要寫 |

## 範例：教師節歌曲動畫 MV

這是使用者提供的完整範例（音檔與歌詞另附），示範怎麼把範本寫得更具體。原文指名了某個模型，這裡改成不指定 Agent 的說法，其餘照原文。

```text
請擔任動畫導演與程式製作助手，為我提供的「教師節歌曲」製作一支完整的繁體中文動畫 MV。請實際建立並執行動畫程式，交付可播放的影片；不要只交企劃或分鏡。
素材：
- 歌曲：我附上的音檔。
- 歌詞：以我附上的歌詞文字為唯一準確版本，不要自行改詞、補詞或猜測聽不清楚的字。
- 照片及校徽：只有在我提供時才使用；沒有提供就不要虛構特定學校或真人肖像。
第一步，確認你能否讀取音檔，量出實際長度，找出前奏、主歌、副歌、間奏及結尾，並建立逐句歌詞時間表。若此環境不能讀音檔，請明確告訴我，先製作可修改的動畫專案與分鏡，不要聲稱已完成音畫同步。
視覺方向：溫暖、有詩意的臺灣校園教師節動畫。以粉筆線條與紙張質感為主：一筆線畫出教室和老師，翻開的課本延伸成樹與道路，學生帶著老師教過的知識走向未來，副歌讓畫面更明亮，結尾回到一張寫給老師的感謝卡。讓每個場景有連續動作及自然轉場，不要只是靜態圖片輪播。
請用 SVG、Canvas 或其他可重現的程式方式控制人物、文字、鏡頭及轉場。所有歌詞以清晰字型排版，逐句對準原唱時間；字幕保持在安全範圍，每次最多兩行。不要用生成圖片直接畫歌詞，以免出現錯字。不要改變原曲速度、音高或演唱；音效只在必要處輕聲加入。
先渲染一段 15 秒試片，檢查畫面是否真的在動、中文字是否正確、歌詞是否對拍。若檢查通過，直接完成全曲，不必等我再次提醒。影片長度應與歌曲一致，以 1920×1080、30 fps、H.264 MP4 輸出；若這個環境的輸出限制無法容納完整檔案，請交付能下載的預覽、完整原始專案，以及在本機渲染完整影片的明確步驟，並如實標示尚未完成的部分。
最後交付：MP4、可修改的動畫原始碼、逐句時間表、SRT 歌詞字幕，以及簡短的檢查紀錄。請抽查開頭、每段副歌、轉場和結尾，確認沒有黑畫面、漏字、字幕不同步或聲音被截斷。
```

這個範例比範本多了三件事，做 MV 時都要照做：

- 先找出前奏、主歌、副歌、間奏、結尾，寫成逐句時間表（`timeline.json` 與 `SHOTS.md` 的段落欄）。
- 每段副歌都要抽查（`check_render.py --times` 加上每段副歌第一句的時間）。
- 輸出限制放不下完整檔案時，改交預覽、原始專案與本機渲染步驟，並標示未完成。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_BRIEF_TEMPLATE_MD_C9851F78FA

# code-animation-video/references/music-video-mode.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/music-video-mode.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/music-video-mode.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_MUSIC_VIDEO_MODE_MD_2635017274'
# 歌詞 MV 與旁白模式

使用者給了歌曲加歌詞，或旁白錄音加稿子時，照這份做。核心原則只有一條：**文字來自使用者的原稿，時間來自聲音**。聽寫結果只用來對時間，它的字永遠不上畫面。

## 0. 還沒有歌：用 Suno 網頁做

使用者想做有人聲、有歌詞的 MV，手上卻沒有歌時，歌由使用者自己在 Suno 網頁做，Agent 負責準備文字與接手後續：

- **Agent 先準備**：依主題寫好歌詞，用方括號標段落（`[主歌]`、`[副歌]`、`[橋段]`），每一行是畫面上的一個字幕單位；再附一行曲風描述（樂器、速度、情緒、人聲性別與語言），Suno 的曲風欄用英文描述通常比較穩。歌詞寫好先給使用者看過。
- **兩種做法**：
  - 只描述：在 Suno 用簡易模式，寫下歌曲主題、送給誰、從誰的角度唱、曲風、人聲性別與語言，讓 Suno 自己寫詞作曲。完成後要把 Suno 寫的歌詞整段複製下來。
  - 自己的歌詞：切到自訂模式，貼上 Agent 準備好（或使用者自己寫）的歌詞，填曲風與歌名。
- **使用者交回兩個檔案**：從 Suno 的歌曲庫下載 MP3，以及和實際唱出來一致的歌詞文字檔（UTF-8，保留段落標記）。一次生成多個版本時，挑一個再交。
- **界線**：Suno 沒有官方公開 API。Agent 不代為登入或操作 Suno 網站，也不接第三方宣稱的「Suno API」。公開或營利使用前，請使用者到 Suno 的方案說明確認自己的方案能不能商用。
- 拿到檔案後，就是一般的「使用者提供的歌曲」：在 `TOOL_EVALUATION.md` 記在 `asset-user-provided`，接著照下面第 1 節處理。

## 1. 原稿與音檔

- 原稿直接用使用者給的檔案，不另存、不改段落標記。方括號那一行是段落標記，中文或英文都可以（`[副歌]`、`[Chorus]`、`[Pre-Chorus]`、`[Final Chorus]`）。`lyrics_timeline.py` 會自動判斷段落種類（`section_kind`）。
- 其他每一行就是畫面上的一個字幕單位。一句太長時只能拆成兩行，不改字；標點、空白、英文大小寫都照抄。
- 聽不清楚的字不猜，以原稿為準；原稿本身有疑問就列進交付說明的「待確認」，不自己改。
- 歌裡重複唱、但原稿只寫一次的句子（例如尾奏把最後兩句再唱一遍），不補字幕。把它列進「待確認」，畫面可以用動作呼應。
- 音檔複製成 `project/audio/track.<原副檔名>`，位元組不變（只改檔名，避開中文檔名在各工具間的編碼問題）。不轉檔、不改速、不移調、不剪前奏或結尾。

## 2. 聽寫：主要結果＋第二意見＋補洞

唱歌的聽寫一定會漏，而且漏法很固定：

- Groq 可能對整段前奏與主歌只回一句幻覺（例如「曲名字幕。」「音樂」），但不會報錯，所以共用路線不會自動改用本機。
- 本機 faster-whisper 用預設設定時，同一段聽兩次會得到不同結果，開著 VAD 還會在第一段後把歌聲濾掉。`stt_words.py` 已經固定成 temperature 0、關 VAD、切 12 秒小段，並自動丟掉重複詞與「字幕」「作詞」這類幻覺段（列在 JSON 的 `dropped`）。

固定的做法：

```bash
SKILL="{{SYNC_ROOT}}/skills/code-animation-video/scripts"
A="$V/project/audio/track.mp3"; L="$V/00_Source_Media/<歌詞>.txt"
LT="python-tools-python"   # 有 OpenCC；沒有這個 runtime 時改用裝了 opencc 的 Python

# 1. 主要結果：共用正式路線（Groq 優先，失敗或沒有上傳同意時改本機）
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_preferred.py" \
  "$A" --out "$V/planning/stt.srt" --language zh --traditional

# 2. 第二意見：本機整首（3 分鐘的歌在 M2 約 7 分鐘；不要和渲染同時跑）
audio-to-md-python "$SKILL/stt_words.py" "$A" --out "$V/planning/stt.local-full.json"

# 3. 對時間
$LT "$SKILL/lyrics_timeline.py" init "$L" --audio "$A" --out "$V/planning/timeline.json"
$LT "$SKILL/lyrics_timeline.py" align "$V/planning/timeline.json" \
  --stt "$V/planning/stt.groq.json" --stt "$V/planning/stt.local-full.json"
```

- Groq 成功時第一個 `--stt` 用 `stt.groq.json`（有逐字時間）；Groq 沒跑成時改用 `stt.srt`。實際用了哪個引擎看 `engine_used=`，寫進 `DELIVERY.md`。
- **`lyrics_timeline.py` 一律用 `python-tools-python` 執行**。本機聽寫是簡體，沒有 OpenCC 就幾乎對不上；`align` 遇到這種情況會印出警告。
- `audio-to-md-python` 是共用的本機聽寫 runtime（LazyPack Item 33）。沒有它時，用任何裝了 faster-whisper 的 Python 執行；兩者都沒有時跳過第 2 步，並在交付說明寫明只有一個引擎。
- `align` 對每個聽寫檔各對一次，再整體挑出「時間一路往前、總信心最高」的組合。所以就算某個檔案整段亂掉，或副歌重複造成配錯，也不會把其他句子擠掉。輸出的 `cues_from` 會說每個檔案貢獻幾句。

還有 `needs_review` 時，用 `gaps` 找出時段，對短時段加上歌詞提示補聽（短時段只要幾十秒）：

```bash
$LT "$SKILL/lyrics_timeline.py" gaps "$V/planning/timeline.json"
audio-to-md-python "$SKILL/stt_words.py" "$A" --start 0 --end 31 --prompt-file "$L" \
  --out "$V/planning/stt.local-0-31.json"           # 照 gaps 印出的時段，一段一個檔
$LT "$SKILL/lyrics_timeline.py" align "$V/planning/timeline.json" \
  --stt "$V/planning/stt.groq.json" --stt "$V/planning/stt.local-full.json" --stt "$V/planning/stt.local-0-31.json"
```

- 提示詞只用在短時段：整首加提示詞要兩倍時間，效果只多 1 句。補聽的檔案只會提供它時段內的結果。
- 實測（193 秒的歌、43 句）：只用 Groq 對上 34 句，前奏後的 6 句全部對不到；加上本機整首 39 句；再加前奏補聽 40 句，其中 5 句信心偏低，另有 3 句只能估計，全部列在 `needs_review`。補聽有時也只回幻覺，那種檔案貢獻 0 句，其他句子不受影響（用同一組會造成配錯的檔案重跑驗證過）。
- 每一種聽寫都失敗的段落（例如前奏後整段主歌都聽不出來），只能估計時間：找出人聲進來的時間點，再參考同一首歌其他段落的句距推算，每一句都用 `set --estimated` 標記，並在交付說明寫明「這幾句是估計，未經聽寫比對」。

## 3. 修正與檢查

```bash
$LT "$SKILL/lyrics_timeline.py" set "$V/planning/timeline.json" 7 --start 48.2              # 只改開始
$LT "$SKILL/lyrics_timeline.py" set "$V/planning/timeline.json" 9 --start 52.0 --end 55.4 --estimated
$LT "$SKILL/lyrics_timeline.py" align "$V/planning/timeline.json"                          # 重排相鄰句
$LT "$SKILL/lyrics_timeline.py" check "$V/planning/timeline.json" --audio "$A"
```

- 有聽寫逐字時間當依據時才用 `set`，修過的句子標成 `manual`。`set` 改了開始時間時，會自動把前一句的結束時間截短，避免重疊；新的結束時間超過下一句開始時會停下，請先調整下一句。時間是推算出來的（例如依前後句估計），一定加 `--estimated`：時間會保留，但仍算 `needs-review`，不會假裝成已確認。
- `set` 之後跑一次不帶 `--stt` 的 `align`：它沿用上次的聽寫檔，重新排好相鄰的未定時句子，`manual` 與 `estimated` 都不會被蓋掉。
- `check` 會擋下：文字跟原稿不同、句數不同、時間重疊、超出音檔長度、放不進兩行。`sync_status=verified` 才可以說「逐句對拍」；`needs-review` 時要在 `DELIVERY.md` 列出句號與原因。
- 沒有任何聽寫可用時，整份時間表都是估計，交付時要明說「未完成音畫同步驗證」。

## 4. 輸出給畫面與字幕

```bash
$LT "$SKILL/lyrics_timeline.py" js  "$V/planning/timeline.json" --out "$V/project/timeline.js"
$LT "$SKILL/lyrics_timeline.py" srt "$V/planning/timeline.json" --out "$V/01_Final_Output/<影片名>.srt"
```

- 畫面上的字幕與 SRT 都來自同一份 `timeline.json`，所以兩者一定一致。改時間只改 JSON，再重新輸出兩個檔。
- `--max-width` 是每行最多幾個全形字（預設 16，配 60px 字級、1920 寬剛好）。改字級時一起調整，`check` 與輸出要用同一個值。

## 5. 畫面怎麼跟著歌走

- 段落：`lyrics_timeline.py sections timeline.json` 列出每段的種類與起訖時間，逐鏡表的段落欄照填。副歌通常更亮、動作更大；間奏用純畫面推進，不放字。
- **轉場要在段落第一句之前做完**。副歌第一句出現的那一格，畫面必須已經是新場景；白光、翻紙這種全畫面轉場最晚在第一句前 0.5 秒結束。實測：三段副歌的第一句全都落在一張空白紙上，`check_render.py` 會以「近乎空白」警告抓出來。
- 拍點：`audio_probe.json` 的 `tempo.beat_times` 是估計值（常差一倍或一半），只拿來對齊轉場或強調動作。
- 字幕出現在人聲之前約 0.15 秒（`align` 已處理）；下一句很近時會一直留到下一句出現，避免閃爍。
- 音效：使用者說「必要時才加」時，預設不加，並在交付說明寫一句理由。

## 6. MV 的抽查重點

```bash
CH=$($LT "$SKILL/lyrics_timeline.py" sections "$V/planning/timeline.json" --kind chorus --times)
python3 "$SKILL/check_render.py" "$V/01_Final_Output/<影片名>.mp4" --audio "$A" \
  --transitions <SHOTS.md 的轉場時間> --times "$CH" --out-dir "$V/checks/final"
```

另外要看：

- 前奏結束、第一句出現的那一格。
- 每段副歌開頭：畫面是否已經換好場景、亮度與動作是否真的提高、字幕是否正確。
- 間奏：畫面是否還在動（`static_intervals` 不應出現在間奏）。
- 最後一句與片尾：聲音是否完整收尾（`check_render.py --audio` 不能報音訊截斷）。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_MUSIC_VIDEO_MODE_MD_2635017274

# code-animation-video/references/pitfalls.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/pitfalls.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/pitfalls.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_PITFALLS_MD_5871A3759E'
# 踩坑紀錄

每一條都是實際遇到過，或在 HyperFrames 原始碼與說明裡查證過的，附上處理方式。最後驗證：HyperFrames 0.8.143，Apple M2、8GB。

## 隱私與全域設定

- **`hyperframes snapshot` 會把畫面送去 Gemini**：說明寫明「設了 `GEMINI_API_KEY` 就預設執行 Gemini 畫面分析」。很多人的電腦都設了這個金鑰。不直接跑 `snapshot`，一律用 `preview_frames.py`：它一定會移除 `GEMINI_API_KEY`／`GOOGLE_API_KEY`，並帶 `--describe false`。`check`、`inspect`、`lint`、`render` 沒有這個行為。
- **`hyperframes init` 會改到全域 skills**：`init` 會連 GitHub，「更新已經裝好的 HyperFrames skills」。它的原始碼列出 Claude 與 Codex 的 skills 資料夾位置。在三個 Agent 共用同一份 skills 主版本的環境，這會把改過的 `hyperframes` 系列 skill 蓋回上游原版。開專案一律複製 `assets/starter/`，不跑 `init`；任何 `npx hyperframes` 指令前都加 `HYPERFRAMES_SKIP_SKILLS=1`。
- **遙測**：HyperFrames 預設送匿名渲染統計；不想送時加 `HYPERFRAMES_NO_TELEMETRY=1`。

## 渲染

- **試片檔不能留在專案裡**：`pilot.html` 放在 `index.html` 旁邊時，`lint` 會報 `multiple_root_compositions`，渲染時也可能重複播放音訊。`make_pilot.py` 會產生、渲染，然後一定刪掉它。
- **HyperFrames 不能只算一段**：沒有時間範圍參數，所以試片要靠 `make_pilot.py` 把 root `data-duration` 改短。
- **Chrome 啟動逾時**：`render` 回報「Chrome cannot start ... --version (ETIMEDOUT)」，但單獨執行同一個 Chrome 只要 0.5 秒。原因是 8GB 的電腦同時有另一個渲染在跑，負載超過 20、可用記憶體不到 100MB。一次只跑一個渲染，不需要重裝 Chrome。
- **`Runtime.evaluate timed out` 停在 25%**：曾連續出現兩次，隔幾分鐘後同一個專案又正常算完。先確認沒有別的渲染或重程式在跑，再重試一次；仍失敗時加 `--protocol-timeout 120000`，並跑 `npx hyperframes doctor`。
- **斷網時渲染會「成功」但字型與 GSAP 是錯的**：Google Fonts 失敗只出 `no_faces` 警告、改用別的字型；GSAP CDN 下載失敗也只是警告。驗收時剛好音訊混音卡住才擋下整個輸出，否則會交出一支字型錯誤的片，而 `check_render.py` 抓不到字型。渲染時把輸出存成 log（`2>&1 | tee renders/render.log`），算完確認 log 裡有 `Fetched` 字型與 `Inlined CDN script` 兩行，沒有就重算。
- **`hyperframes check --at-transitions` 很慢**：193 秒的片要 7 分鐘以上，而且會開 Chrome，不能和渲染同時跑。修改期間用 `lint` 加 `preview_frames.py`；算試片前、算 high 前各跑一次完整的 `check`。
- **速度參考（低記憶體模式，8GB 以下自動啟用）**：12 秒片約 25–55 秒，30 秒片 standard 約 70 秒，片長變長大約等比例增加。

## 時間軸與畫面

- **獨立的 `gsap.to()` 不會被渲染**：沒掛在註冊時間軸上的動畫，預覽時會動，算出來卻是靜止的。
- **進場用 `fromTo()`**：渲染器會跳著 seek，`from()` 的 `immediateRender` 可能讓元素消失或位置錯掉。
- **SVG 的 `transform` 會被 GSAP 蓋掉**：對已經有 `transform="translate(...)"` 的 `<g>` 做 `x`／`y` 補間，GSAP 會把原本的位移改掉，物件跑出畫面。外層 `<g>` 放靜態位移，內層 `<g>` 才做動畫。
- **Canvas 要能跳到任意時間**：渲染器 seek 時會觸發時間軸的 `onUpdate`，所以用時間軸上的代理物件呼叫 `draw(t)`，不要自己跑 `requestAnimationFrame`。
- **第 0 格就是縮圖**：標題或主視覺 0.4 秒後才出現，第一格就是一片空白，當縮圖很難看。第 0 格就要看得到主題。
- **CSS 規則會蓋掉 SVG 屬性**：class 裡寫 `fill` 或 `opacity`，會讓所有帶這個 class 的元素的 `fill="..."`、`opacity="..."` 屬性失效：該透明的一開始就看得到，填色全部消失。描線用的 class 只放 stroke 相關屬性，填色形狀另外給 class 或直接寫屬性。
- **`tl.set(..., 0)` 不會在第 0 格生效**：渲染器 seek 到 0 時不會觸發位置 0 的 `set`，第 0 格就是空的。初始可見狀態用建構時的 `gsap.set()`，或位置 0 的 `fromTo`（它的 from 會立即套用）。
- **圓頭線段描線前會留下一個點**：`strokeDasharray = 長度` 時，長度為 0 的線段仍會畫出圓形線帽。starter 的 `drawPath` 讓間隔比路徑長，並多偏移 20，起點就不會有點。
- **字幕在黑板和白紙之間切換時看不清楚**：白字配陰影在淺色紙上會糊掉，`check` 的對比只抽 4 個文字樣本，抓不到。starter 的字幕加了半透明深色底板，任何背景都看得清楚，不用跟著場景換顏色。
- **透明的裝飾 Canvas 會被當成遮住文字**：`hyperframes check` 會報 `text_occluded`。裝飾層放在場景下面，並加 `data-layout-ignore`。
- **鏡頭移動會把圖推進字幕區**：`check` 抓不到。設計時讓圖形在任何鏡頭位置都留在字幕帶上方，抽查畫面要看鏡頭移動最大的那一格。
- **縮放原點只寫一端會偏移**：`tl.fromTo(el, {scale:0}, {scale:1, transformOrigin:"50% 50%"})` 的起始狀態會用另一個原點計算，元素最後偏移。驗收時一張卡片偏了約 500px，`hyperframes check` 只報了指向別的元素的 `rotation_pivot_drift`。原點兩端都寫，並加 `smoothOrigin: false`（starter 的 `popIn`）。
- **`svgOrigin` 是整個 SVG 的座標**：寫 `svgOrigin: "0 0"` 是繞畫布左上角轉，不是繞元素自己。繞元素轉用 `transformOrigin` 百分比。
- **縮放後的位移單位**：外層 `scale(0.5)` 的人物，內層 `x: 100` 在螢幕上只移 50px。
- **全畫面轉場蓋住段落開頭**：驗收的 MV 裡，三段副歌第一句出現時，畫面都是一張空白紙。`check_render.py` 的「近乎空白」檢查（字幕帶以上的亮度範圍小於 40）專門抓這個；轉場要在第一句前做完。
- **試片抓不到後段錯誤**：試片只有開頭。超過 60 秒的片先算 draft 全片抽查，再算 high。
- **「畫面靜止」的門檻**：`check_render.py` 用 `freezedetect n=0.001`。實測 `n=0.003` 會把細線條描繪與緩慢推鏡誤判成靜止；`0.001` 不誤判，完全靜止的畫面仍抓得到。

## 文字與字型

- **字型要放大看**：Google Fonts 連結可以正常用，包括由 `timeline.js` 在執行時才產生的字幕（實測楷體字幕正確）。但渲染時需要網路。縮圖拼圖上，楷體和黑體很難分辨，要裁切放大一格確認字型。
- **沒有網路的電腦**：先在有網路的電腦算好，或改用專案內 `.woff2` 搭配 `@font-face`，並在試片放大確認。
- **生成圖片裡的字會錯**：歌詞、標題與指定文字一律用 HTML 文字排版，不畫在圖裡。
- **文字停留太短**：基準測試裡，每個名詞只停 1.25 秒，國小學生來不及讀。說明文字的停留時間至少是「字數 × 0.3 秒 + 1 秒」（經驗值），同一時間只讓一個地方有變化。

## 聲音與字幕

- **Groq 對前奏與主歌回幻覺**：193 秒的歌，Groq 對 0–30 秒只回「曲名字幕。」，重聽片段也一樣，但沒有報錯，共用路線不會改用本機。本機 faster-whisper 用預設設定（開 VAD）整首聽，只聽到前 24 秒。`stt_words.py` 整首（關 VAD、12 秒小段、temperature 0）約 7 分鐘，把對上的句數從 34 提高到 39；前奏再加歌詞提示補聽，提高到 40。
- **補聽也可能回幻覺**：例如「中文字幕志願者」。這種檔案在 `align` 裡貢獻 0 句，不會蓋掉別的檔案；`cues_from` 會顯示每個檔案貢獻幾句。
- **重複的副歌會讓補聽檔配錯句**：副歌一和副歌二歌詞相同，副歌二的補聽檔會把副歌一的句子配到副歌二的時間。舊版逐句挑選時，這一句一配錯，後面 15 句全部因為「順序不合理」被丟掉（36 句掉到 23 句）。現在 `align` 改成整體挑出時間一路往前、總信心最高的組合，補聽檔也只能提供它時段內的結果；同一組檔案重跑後維持 36 句。
- **本機聽寫輸出簡體**：`audio-to-md-python` 沒有 OpenCC，`stt_words.py` 的結果是簡體。用沒有 OpenCC 的 `python3` 跑 `lyrics_timeline.py`，本機結果幾乎對不上（只貢獻 1 句；換 `python-tools-python` 後是 10 句）。`align` 現在會在這種情況印出警告；一律用 `python-tools-python` 執行 `lyrics_timeline.py`。
- **同一段聽兩次，結果不一樣**：faster-whisper 解碼品質差時，預設會改用帶隨機性的取樣重試，所以同一個指令兩次跑出不同內容；前奏有時聽得出歌詞，有時只回幻覺。`stt_words.py` 固定 temperature 0、切成 12 秒小段，兩次結果逐字相同。
- **往前推算不能跨過純音樂段**：一句只聽到後半時，舊版照字數往前推，把開頭推進前奏（實際 7.5 秒開唱，推成 4.4 秒）。現在推算碰到超過 1 秒沒有任何聽寫的地方就停下。
- **zsh 不會把變數切成多個參數**：`ARGS="--start 0 --end 31"; cmd $ARGS` 在 zsh 只會傳成一個參數。文件裡的指令都是 bash 寫法；在 zsh 裡請用陣列，或用 `bash -c` 執行。
- **英文段落標記**：`[Chorus]`、`[Pre-Chorus]`、`[Final Chorus]` 都會判斷成對應的段落種類，原稿不用改成中文。
- **聽寫文字不能上畫面**：唱歌的聽寫錯字很多，繁簡也會混在一起。`lyrics_timeline.py` 只拿聽寫的時間；`check` 會擋下任何跟原稿不同的字。
- **只對上一個字不可信**：`align` 只採用連續兩字以上的相符片段，對上太少的句子會標成 `interpolated`，交付時要列出來。
- **速度估計常差一倍**：`audio_probe.py` 的 BPM 常常是實際速度的一半或兩倍，只拿來對轉場。
- **長度要三處一致**：root `data-duration`、`<audio data-duration>` 與時間軸的 `DURATION`。只改一處，片尾不是聲音被切掉，就是多出一段。`check_render.py --audio` 會抓到。
- **AAC 有約 20 毫秒的固定延遲**：MP4 裡的聲音比原檔晚約 21 毫秒，從頭到尾不變，不是越拉越大的不同步，不用修。

## 工具評估

- **理由太短會被 validator 擋下**：`project_reason` 與 `boundary_and_fallback` 都要 12 個字元以上，而且不能只寫「不需要」。中文短句常常不到 12 字，要寫出這支片的具體原因。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_PITFALLS_MD_5871A3759E

# code-animation-video/references/production-workflow.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/production-workflow.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/production-workflow.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_PRODUCTION_WORKFLOW_MD_994D056B89'
# 完整流程、檔案格式與指令

## 目錄

1. 資料夾結構
2. 環境檢查
3. 工具評估怎麼寫
4. 步驟 1：素材與查證
5. 步驟 2：腳本與逐鏡表
6. 步驟 3：聲音
7. 步驟 4：動畫寫法
8. 步驟 5：試片
9. 步驟 6：全片與抽查
10. 步驟 7：交付說明範本

下文的 `$SKILL` 指本 skill 的資料夾，也就是 `{{SYNC_ROOT}}/skills/code-animation-video`。`$V` 指影片資料夾。

## 1. 資料夾結構

```text
$V/                         四格專案放 100_Todo/projects/<影片名>/
├── 00_Source_Media/        使用者給的原檔，只讀不改
├── planning/
│   ├── BRIEF.md            填好的需求加上自行決定的欄位與理由
│   ├── TOOL_EVALUATION.md  共用工具評估（validator 要通過）
│   ├── SOURCES.md          事實查證來源（有真人、事件、數據時）
│   ├── SCRIPT.md           核心訊息與腳本
│   ├── SHOTS.md            逐鏡時間表
│   ├── audio_probe.json    音檔量測結果
│   └── timeline.json       逐句時間表（有歌詞或旁白時）
├── project/                可修改的 HyperFrames 專案（由 assets/starter 複製）
│   ├── index.html
│   ├── timeline.js
│   ├── audio/track.<副檔名> 原音檔的位元組相同副本（改成英文檔名）或原創配樂
│   └── assets/             圖形、照片、字型
├── renders/                試片與中間檔（交付後可清掉）
├── checks/                 check_render.py 的報告與抽查畫面
├── ASSETS.md               素材清單（交付物）
└── 01_Final_Output/
    ├── <影片名>.mp4
    ├── <影片名>.srt        有歌詞或旁白時
    └── DELIVERY.md
```

`ASSETS.md` 放在根目錄，因為它和 MP4 一樣是交付物；`SHOTS.md` 交付時另外複製一份到 `01_Final_Output/`。

## 2. 環境檢查（只讀）

```bash
node --version          # 需要 22 以上
ffmpeg -version | head -1
ffprobe -version | head -1
python3 --version       # 需要 3.9 以上
HYPERFRAMES_SKIP_SKILLS=1 npx --yes hyperframes@latest doctor
```

`doctor` 不過時看 [pitfalls.md](pitfalls.md)。這台機器不能渲染時，照〈停止條件〉交付原始專案與本機渲染步驟。

## 3. 工具評估怎麼寫

依共用 `video-tool-evaluation` 寫 `planning/TOOL_EVALUATION.md`，每個 route 都要有這支片自己的理由。這個 skill 常見的判斷如下，但這只是起點，不能整段照抄：

| route | 常見狀態 | 要寫清楚的事 |
| :-- | :-- | :-- |
| `route-code-animation` | selected | 本 skill，自主做完並自我檢查 |
| `compose-hyperframes` | selected | 渲染器；記錄 `hyperframes --version` |
| `motion-gsap` | selected | 單一時間軸 |
| `motion-waapi-css`、`motion-three-webgl` 等 | not-needed 或 fallback | 這支片是否需要 3D、Lottie |
| `asset-user-provided` | selected 或 not-needed | 實際拿到哪些檔案 |
| `asset-image-generator` | 通常 not-needed | 不用生成圖畫字；只在需要插畫素材時才考慮 |
| `stt-groq`／`stt-faster-whisper` | 有歌詞或旁白時兩者都 selected | Groq 是主要結果，本機整首是第二意見；只拿時間，不拿文字；上傳同意狀態 |
| `voice-*` | 通常 not-needed | 使用者自己的歌或旁白不經 TTS |
| `caption-srt` | 有歌詞或旁白時 selected | 由 `timeline.json` 產生 |
| `verify-ffprobe`、`verify-hyperframes` | selected | `check_render.py` 加上 `hyperframes check` |
| `exclude-vertical-short` | excluded | 除非使用者指定直式 |

```bash
python3 "{{SYNC_ROOT}}/skills/video-tool-evaluation/scripts/validate_tool_evaluation.py" "$V/planning/TOOL_EVALUATION.md"
```

理由與邊界兩欄都要 12 個字元以上；寫「不需要」這種短句會被擋下。

## 4. 步驟 1：素材與查證

- 每個提供的檔案都實際打開或用 `ffprobe` 讀一次，不憑檔名判斷。
- `ASSETS.md` 欄位：檔名、來源（使用者提供／原創程式產生／字型或函式庫）、授權或使用依據、用在哪幾鏡。
- 主題涉及真人、事件、數據時，`SOURCES.md` 每條寫：要查的事實、結論、來源網址、查閱日期。查不到可靠來源的事實，就不放進影片。
- 沒提供的照片、校徽、商標、真人樣貌一律不畫成像某個真實對象；用抽象人形、通用物件代替。
- 使用者沒給片名、卻需要第 0 格有標題時，逐字用主題或歌曲檔名，寫進 `BRIEF.md` 的「自行決定」並列入交付說明的「待確認」。

## 5. 步驟 2：腳本與逐鏡表

`SCRIPT.md` 第一行寫核心訊息（一句話），接著寫精簡腳本。`SHOTS.md` 用這個表：

```markdown
| 鏡 | 時間 | 段落 | 正在發生的動作 | 畫面文字／歌詞 | 怎麼帶到下一鏡 | 聲音 |
|---|---|---|---|---|---|---|
| 1 | 0.0–6.0 | 前奏 | 粉筆一筆畫出課本，標題逐字寫出 | 標題（BRIEF 指定文字） | 鏡頭推進書脊，書脊長成樹幹 | 配樂淡入、鈴聲一下 |
```

規則：

- 每一鏡都要有持續中的動作（畫線、移動、生長、鏡頭推移）。只有結尾停格可以超過 2 秒不動，而且要寫理由。
- 第 0 格就是縮圖：片子一開始就要看得到主題或主視覺，不從空畫面淡入。
- 說明文字的停留時間至少「字數 × 0.3 秒 + 1 秒」；同一時間只讓一個地方有變化，觀眾才知道要看哪裡。歌詞依歌曲時間，不套這條。
- 銜接優先用「上一鏡最後看到的東西變成下一鏡的起點」：物件變形、鏡頭跟著物件移動、遮擋轉場。不要每鏡都硬切或淡入淡出。
- 有聲音時，鏡頭切點對到段落邊界或拍點（`audio_probe.json` 的 `beat_times`，或 `score.json` 的精確拍點）。
- 轉場時間另外列一行 `轉場時間：6.0, 12.4, …`，給 `check_render.py --transitions` 用。
- 全畫面轉場（白光、翻紙、淡到單色）要在下一段第一句之前做完，不要蓋住段落開頭；轉場中的單色畫面不超過 0.3 秒。

## 6. 步驟 3：聲音

有歌曲或旁白：

```bash
cp "$V/00_Source_Media/<歌>.mp3" "$V/project/audio/track.mp3"   # 位元組相同，只改成英文檔名
python3 "$SKILL/scripts/audio_probe.py" "$V/project/audio/track.mp3" --out "$V/planning/audio_probe.json"
```

- 影片長度 = `duration_s`。`index.html` 的 root `data-duration`、`<audio>` 的 `data-duration` 與時間軸裡的 `DURATION` 三處都要改成這個值。
- `<audio>` 的 `src` 指向這份副本，不重新編碼，避免改到音質或長度。
- 段落估計（`energy_blocks`）與速度只是起點，常常一整段都判成同一級。段落邊界以聽寫時間與 `lyrics_timeline.py sections` 為準。
- 歌詞或旁白稿的時間表與聽寫，見 [music-video-mode.md](music-video-mode.md)；旁白的做法相同，`init` 時加 `--kind narration`。

沒有任何音訊：

```bash
python3 "$SKILL/scripts/synth_score.py" --duration 32 --mood warm --bpm 84 \
  --hits 0.4,30.5 --whoosh 6,12.4,19 --out "$V/project/audio/track.wav"
```

- `--duration` 等於片長；`--whoosh` 放轉場時間；`--hits` 放想強調的瞬間。
- `mood` 選 `warm`（溫暖）、`bright`（明亮）、`calm`（安靜）、`playful`（活潑）。
- 同目錄的 `track.json` 有精確的拍點與小節時間，可以拿來對動作。
- 在 `ASSETS.md` 記為「原創，由 synth_score.py 產生，參數見 track.json」。

## 7. 步驟 4：動畫寫法

從 `project/index.html` 的示範改起。必守的寫法：

- 只有一條 `gsap.timeline({ paused: true })`，註冊在 `window.__timelines["main"]`。所有東西都掛在它上面，包括字幕、Canvas、鏡頭與停格。
- 進場一律用 `fromTo`，不用 `from`；元素退場後用 `tl.set(..., { visibility: "hidden" })` 收掉。
- Canvas 畫面寫成「時間 t → 畫面」的純函式，由時間軸上的代理物件 `onUpdate` 呼叫（見 starter 的 `drawDust`）。亂數一律用固定種子（`mulberry32`）。
- 不用 `Math.random()`、`Date.now()`、`requestAnimationFrame`、`setTimeout`，也不用獨立的 `gsap.to()`。
- 字幕只從 `timeline.js` 產生；BRIEF 指定的文字逐字複製貼上，不重打。
- 中文字型用 starter 的 Google Fonts 連結（`display=block`，渲染器會等字型載入）。渲染時需要網路；字型名稱與授權寫進 `ASSETS.md`。沒有網路時，改用專案內 OFL 授權的 `.woff2` 搭配 `@font-face`，並在試片放大確認字型。
- SVG 群組已經有 `transform` 時，不要直接對它做 `x`／`y` 補間：外層放靜態位移，內層才做動畫。
- 縮放或旋轉時，`transformOrigin` 要同時寫在 from 與 to，並加 `smoothOrigin: false`（見 starter 的 `popIn`）；只寫在 to 會讓元素落點偏掉數百像素，`check` 抓不到。`svgOrigin` 用的是整個 SVG 的座標，不是元素自己的座標。
- 外層有 `scale(s)` 的人物或物件，內層 `x`／`y` 的單位是縮放前的區域單位；要走到螢幕上某一點，距離要除以 `s`。
- 裝飾用的 Canvas 或粒子層放在場景下面，並加 `data-layout-ignore`；圖形在任何鏡頭位置都要留在字幕帶上方。
- 字幕安全區：左右各留 5%、底部 80px 以上，每次最多兩行，字級 52–64px。保留 starter 的半透明底板，背景在黑板與白紙之間切換時也看得清楚。
- class 裡不寫 `fill`／`opacity`（會蓋掉 SVG 屬性）；初始狀態用 `gsap.set()` 或位置 0 的 `fromTo`，不要靠 `tl.set(..., 0)`。
- 修改期間每一輪：先跑 `lint`，再用 `preview_frames.py` 抓這輪改到的時間點（不渲染、只在本機、幾秒就好），逐張看：

```bash
cd "$V/project" && HYPERFRAMES_SKIP_SKILLS=1 npx --yes hyperframes@latest lint .
python3 "$SKILL/scripts/preview_frames.py" "$V/project" --at 0,12.5,37.2,96.5 --out "$V/checks/preview"
python3 "$SKILL/scripts/preview_frames.py" "$V/project" --at 40 --zoom ".cue" --out "$V/checks/zoom"   # 放大看字型
```

- 算試片前、算 high 前，各跑一次完整檢查（lint、執行期錯誤、版面溢出與遮擋、對比度；3 分鐘的片要 7 分鐘以上，不能和渲染同時跑）：

```bash
cd "$V/project" && HYPERFRAMES_SKIP_SKILLS=1 npx --yes hyperframes@latest check . --at-transitions
```

- 不直接跑 `hyperframes snapshot`：設了 `GEMINI_API_KEY` 時它預設會把畫面送去 Gemini。看未渲染的畫面一律用 `preview_frames.py`，看成品一律用 `check_render.py`。
- `check` 的 error 一律修掉。會移出畫面的文字先淡出，或標 `data-layout-allow-overflow`。`rotation_pivot_drift`、`off_pivot_rotation` 在「邊走邊轉」的物件上常誤報：看過畫面確認位置正確就可以保留，並寫進交付說明。

## 8. 步驟 5：試片

```bash
python3 "$SKILL/scripts/make_pilot.py" "$V/project/index.html" --seconds 15 \
  --timeline "$V/planning/timeline.json" \
  --out "$V/renders/pilot.mp4"                  # 沒有歌詞就省略 --timeline
python3 "$SKILL/scripts/check_render.py" "$V/renders/pilot.mp4" --out-dir "$V/checks/pilot" \
  --transitions 6.0,12.4
```

`make_pilot.py` 會產生暫時的 `pilot.html`，用 draft 品質渲染，算完一定刪掉它（留在專案裡會讓 `check` 報兩個主檔）。它只改 root 的 `data-duration`，`<audio>` 與 `DURATION` 維持全片長度，這是試片唯一允許的長度不一致。使用者指定了試片長度時，`--seconds` 就用那個值；`--timeline` 只在第一句來不及出現 3 秒以上時才把試片延長。

試片不比對原音長度（它本來就比較短），所以不加 `--audio`。接著打開 `checks/pilot/` 裡每張 `spot_*.jpg` 看：

- 風格是不是 BRIEF 寫的方向；中文字有沒有變成豆腐方塊或錯字。字型要裁切放大一格看，縮圖上楷體和黑體分不出來：

```bash
ffmpeg -v error -y -ss 3 -i "$V/renders/pilot.mp4" -frames:v 1 -vf "crop=1200:260:360:800" "$V/checks/pilot/caption_zoom.png"
```
- 相鄰兩張抽查畫面是否明顯不同，也就是畫面真的在動。
- 字幕出現的時間是否跟 `timeline.json` 一致。

有問題就修 `index.html` 再算一次試片；看完寫進 `DELIVERY.md` 的「試片」一節。

## 9. 步驟 6：全片與抽查

**片長超過 60 秒時，先用 `preview_frames.py` 抓每個場景、每個轉場前後與每段副歌開頭看過一輪，再用 draft 算一次全片抽查，最後才算 high。** 試片只看得到開頭；驗收時，一支 193 秒的 MV 有 4 個後段錯誤（縮放原點偏移、物件提早出現、圖形互相壓到）都是在 draft 全片才抓到的。draft 全片的耗時約為 high 的七成：

```bash
cd "$V/project" && HYPERFRAMES_SKIP_SKILLS=1 npx --yes hyperframes@latest render . -q draft -o "$V/renders/draft_full.mp4" 2>&1 | tee "$V/renders/render_draft.log"
python3 "$SKILL/scripts/check_render.py" "$V/renders/draft_full.mp4" --audio "$V/project/audio/track.mp3" \
  --transitions <轉場時間> --times <每段副歌第一句> --out-dir "$V/checks/draft_full"
```

修完再算 high：

```bash
cd "$V/project" && HYPERFRAMES_SKIP_SKILLS=1 npx --yes hyperframes@latest render . \
  -q high --fps 30 -o "$V/01_Final_Output/<影片名>.mp4" 2>&1 | tee "$V/renders/render_high.log"
grep -E "Fetched [0-9]+ font face|Inlined CDN script" "$V/renders/render_high.log"   # 兩種都要出現
python3 "$SKILL/scripts/check_render.py" "$V/01_Final_Output/<影片名>.mp4" \
  --audio "$V/project/audio/track.mp3" \
  --transitions <SHOTS.md 的轉場時間> \
  --times <每段副歌第一句的時間：lyrics_timeline.py sections ... --kind chorus --times> \
  --out-dir "$V/checks/final"
```

- 沒有音訊的無聲版加 `--silent`；有原創配樂時 `--audio` 指向 `track.wav`。
- 暗色設計若被誤判成黑畫面，先看畫面確認，再用 `--black-pix 0.05` 重跑並寫明原因。
- `FAIL` 一律修掉再交。`WARN` 逐條處理：修掉，或在 `DELIVERY.md` 寫理由。
- 逐張看 `checks/final/` 的抽查畫面；畫面上的文字要逐字對照 `BRIEF.md` 與歌詞原稿。
- render log 裡沒有 `Fetched … font face` 或 `Inlined CDN script` 時，代表渲染時字型或 GSAP 沒有載到（多半是斷網），畫面可能用了錯的字型。確認網路後重算，不要交付。
- 「近乎空白」警告代表某段時間，字幕帶以上幾乎是單色畫面，多半是轉場蓋住了段落開頭。把轉場提前結束後重算。
- 8GB 記憶體的電腦一次只跑一個渲染，渲染時不要同時開其他重的程式。
- high 品質檔案很大（實測 193 秒約 166 MB）。要傳給別人時，另外輸出一份分享版，原檔保留：`ffmpeg -i <影片名>.mp4 -c:v libx264 -crf 23 -preset slow -c:a copy -pix_fmt yuv420p <影片名>_share.mp4`，再用 `check_render.py` 檢查一次。

## 10. 步驟 7：交付說明範本

`01_Final_Output/DELIVERY.md`：

```markdown
# <影片名> 交付說明

## 交付物
- 影片：<影片名>.mp4（長度、解析度、fps、編碼、檔案大小）
- 字幕：<影片名>.srt（有歌詞或旁白時）
- 原始專案：../project/（用 `npx hyperframes render` 可重算）
- 素材清單：../ASSETS.md；逐鏡表：SHOTS.md；事實來源：../planning/SOURCES.md

## 已渲染並檢查
- 試片：<秒數>、check_render 結果、看過的畫面與修正
- 全片：check_render 結果（PASS／FAIL、errors、warnings 原文）
- 文字：lyrics_timeline check 結果；指定文字逐字核對過的畫面時間
- 抽查畫面：開頭、中段、每個轉場、每段副歌、結尾，各自的時間點

## 仍需在其他環境完成或未驗證
- 例如：歌詞第 7、12 句是估計時間（needs-review）；抽查畫面未經目視；整片沒有連續播放審片；未在 Windows 上重算

## 待確認（本來想問使用者的事）
- 例如：片名用了歌曲檔名；尾奏重唱的兩句原稿沒寫，沒有上字幕；沒有加音效

## 實際使用的工具
- hyperframes <版本>、FFmpeg <版本>、Node <版本>
- 聽寫引擎：groq／faster-whisper／未聽寫（失敗原因）
- 字型：<字型名與來源>

## 已知限制
```

「已渲染並檢查」只寫這一次實際跑出來的結果，不寫推測。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_PRODUCTION_WORKFLOW_MD_994D056B89

# code-animation-video/scripts/audio_probe.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/audio_probe.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/audio_probe.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_AUDIO_PROBE_PY_1BF9EC7463'
#!/usr/bin/env python3
"""Measure an audio file before any picture is timed to it.

Reports the real duration, stream format, leading/trailing silence, a coarse
loudness curve, low/high energy blocks, and a tempo estimate with beat times.
Everything except the duration is an estimate: confirm section boundaries by
listening or against STT timestamps before treating them as facts.

Needs only Python 3.9+ and ffmpeg/ffprobe on PATH.
"""

from __future__ import annotations

import argparse
from array import array
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

ANALYSIS_RATE = 8000  # Hz, mono; plenty for loudness and onset envelopes


def require(tool: str) -> str:
    path = shutil.which(tool)
    if not path:
        sys.exit(f"STOP: {tool} not found on PATH")
    return path


def ffprobe(path: Path) -> dict:
    out = subprocess.run(
        [require("ffprobe"), "-v", "error", "-print_format", "json",
         "-show_format", "-show_streams", str(path)],
        capture_output=True, text=True, check=False,
    )
    if out.returncode:
        sys.exit(f"STOP: ffprobe failed: {out.stderr.strip()}")
    return json.loads(out.stdout)


def decode_mono(path: Path) -> array:
    proc = subprocess.run(
        [require("ffmpeg"), "-v", "error", "-i", str(path), "-vn", "-ac", "1",
         "-ar", str(ANALYSIS_RATE), "-f", "s16le", "-"],
        capture_output=True, check=False,
    )
    if proc.returncode:
        sys.exit(f"STOP: ffmpeg decode failed: {proc.stderr.decode(errors='replace').strip()}")
    samples = array("h")
    samples.frombytes(proc.stdout[: len(proc.stdout) // 2 * 2])
    if sys.byteorder == "big":
        samples.byteswap()
    return samples


def rms_db(samples: array, start: int, end: int) -> float:
    if end <= start:
        return -120.0
    acc = 0
    for i in range(start, end):
        v = samples[i]
        acc += v * v
    rms = math.sqrt(acc / (end - start)) / 32768.0
    return 20 * math.log10(rms) if rms > 0 else -120.0


def loudness_curve(samples: array, window: float) -> list[float]:
    step = max(1, int(window * ANALYSIS_RATE))
    return [rms_db(samples, i, min(i + step, len(samples))) for i in range(0, len(samples), step)]


def silences(curve: list[float], window: float, threshold: float, min_len: float) -> list[dict]:
    found, start = [], None
    for idx, level in enumerate(curve + [0.0]):
        quiet = level < threshold and idx < len(curve)
        if quiet and start is None:
            start = idx
        elif not quiet and start is not None:
            if (idx - start) * window >= min_len:
                found.append({"start": round(start * window, 2), "end": round(idx * window, 2)})
            start = None
    return found


def energy_blocks(curve: list[float], window: float, smooth_s: float, min_block_s: float) -> list[dict]:
    """Split the track into low/high energy blocks around its median loudness."""
    audible = [v for v in curve if v > -60]
    if not audible:
        return []
    median = sorted(audible)[len(audible) // 2]
    half = max(1, int(smooth_s / window / 2))
    smooth = []
    for i in range(len(curve)):
        part = curve[max(0, i - half): i + half + 1]
        smooth.append(sum(part) / len(part))
    labels = ["high" if v >= median else "low" for v in smooth]
    blocks: list[dict] = []
    for i, label in enumerate(labels):
        if blocks and blocks[-1]["level"] == label:
            blocks[-1]["end_idx"] = i + 1
        else:
            blocks.append({"level": label, "start_idx": i, "end_idx": i + 1})
    min_len = max(1, int(min_block_s / window))
    merged: list[dict] = []
    for block in blocks:
        if merged and (block["end_idx"] - block["start_idx"] < min_len or block["level"] == merged[-1]["level"]):
            merged[-1]["end_idx"] = block["end_idx"]
        else:
            merged.append(dict(block))
    result = []
    for block in merged:
        part = curve[block["start_idx"]: block["end_idx"]]
        result.append({
            "start": round(block["start_idx"] * window, 2),
            "end": round(block["end_idx"] * window, 2),
            "level": block["level"],
            "mean_db": round(sum(part) / len(part), 1),
        })
    return result


def tempo_and_beats(samples: array, duration: float) -> dict:
    """Autocorrelate a log-energy onset envelope (100 frames/s), 60-180 BPM.

    Each candidate period also scores its 2x and 3x multiples, and a broad
    prior centred on 110 BPM breaks ties between half and double tempo.
    """
    hop = ANALYSIS_RATE // 100
    win = 2 * hop
    env: list[float] = []
    prev = None
    for i in range(0, len(samples) - win, hop):
        acc = 0
        for j in range(i, i + win):
            v = samples[j]
            acc += v * v
        level = math.log(acc / win + 1e-3)
        env.append(max(0.0, level - prev) if prev is not None else 0.0)
        prev = level
    if len(env) < 400:
        return {"tempo_bpm_estimate": None, "beat_times": [], "note": "too short for a tempo estimate"}
    mean = sum(env) / len(env)
    env = [v - mean for v in env]
    size = len(env)
    cache: dict[int, float] = {}

    def corr(lag: int) -> float:
        if lag >= size:
            return 0.0
        if lag not in cache:
            cache[lag] = sum(env[i] * env[i - lag] for i in range(lag, size)) / (size - lag)
        return cache[lag]

    best_lag, best_score = None, -1e30
    for lag in range(33, 101):  # 180 BPM .. 60 BPM at 100 frames/s
        prior = math.exp(-0.5 * (math.log2(6000 / lag / 110) / 0.9) ** 2)
        score = (corr(lag) + 0.5 * corr(2 * lag) + 0.25 * corr(3 * lag)) * prior
        if score > best_score:
            best_lag, best_score = lag, score
    if not best_lag:
        return {"tempo_bpm_estimate": None, "beat_times": [], "note": "no periodicity found"}
    best_phase, phase_score = 0, -1e30
    for phase in range(best_lag):
        score = sum(env[i] for i in range(phase, len(env), best_lag))
        if score > phase_score:
            best_phase, phase_score = phase, score
    beats = [round(i / 100, 2) for i in range(best_phase, len(env), best_lag) if i / 100 <= duration]
    return {
        "tempo_bpm_estimate": round(6000 / best_lag, 1),
        "beat_period_s": round(best_lag / 100, 2),
        "beat_times": beats,
        "note": "estimate from an energy-onset envelope; half or double tempo is common",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("audio", type=Path)
    parser.add_argument("--out", type=Path, help="write the full report as JSON")
    parser.add_argument("--window", type=float, default=0.5, help="loudness window in seconds")
    parser.add_argument("--silence-db", type=float, default=-45.0)
    parser.add_argument("--min-silence", type=float, default=0.4)
    parser.add_argument("--no-tempo", action="store_true", help="skip the tempo estimate")
    args = parser.parse_args()
    if not args.audio.is_file():
        sys.exit(f"STOP: audio file not found: {args.audio}")

    meta = ffprobe(args.audio)
    audio_streams = [s for s in meta.get("streams", []) if s.get("codec_type") == "audio"]
    if not audio_streams:
        sys.exit("STOP: no audio stream in this file")
    stream = audio_streams[0]
    duration = float(meta["format"].get("duration") or stream.get("duration") or 0)

    samples = decode_mono(args.audio)
    curve = loudness_curve(samples, args.window)
    quiet = silences(curve, args.window, args.silence_db, args.min_silence)
    for span in quiet:  # the last window can run past the end of the file
        span["end"] = round(min(span["end"], duration), 2)
    audible = [i for i, v in enumerate(curve) if v >= args.silence_db]
    first_sound = round(audible[0] * args.window, 2) if audible else None
    last_sound = round(min(duration, (audible[-1] + 1) * args.window), 2) if audible else None

    report = {
        "file": str(args.audio),
        "duration_s": round(duration, 3),
        "codec": stream.get("codec_name"),
        "sample_rate": int(stream.get("sample_rate", 0)),
        "channels": stream.get("channels"),
        "first_sound_s": first_sound,
        "last_sound_s": last_sound,
        "silences": quiet,
        "energy_blocks": energy_blocks(curve, args.window, smooth_s=4.0, min_block_s=6.0),
        "loudness_window_s": args.window,
        "loudness_db": [round(v, 1) for v in curve],
    }
    if not args.no_tempo:
        report["tempo"] = tempo_and_beats(samples, duration)

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"duration_s={report['duration_s']} codec={report['codec']} "
          f"sample_rate={report['sample_rate']} channels={report['channels']}")
    print(f"first_sound_s={first_sound} last_sound_s={last_sound}")
    for s in quiet:
        print(f"silence {s['start']:>7.2f} - {s['end']:>7.2f}")
    for b in report["energy_blocks"]:
        print(f"energy  {b['start']:>7.2f} - {b['end']:>7.2f}  {b['level']:<4} {b['mean_db']} dB")
    tempo = report.get("tempo")
    if tempo:
        print(f"tempo_bpm_estimate={tempo.get('tempo_bpm_estimate')} beats={len(tempo.get('beat_times', []))}")
    print("NOTE: only duration is measured exactly; sections and tempo are estimates to confirm.")
    if args.out:
        print(f"report={args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_AUDIO_PROBE_PY_1BF9EC7463

# code-animation-video/scripts/check_render.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/check_render.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/check_render.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_CHECK_RENDER_PY_50C0E10D81'
#!/usr/bin/env python3
"""Check a rendered MP4 with measurements instead of impressions.

Hard checks (exit 1): playable video stream, expected size/fps/codec, an audio
stream unless --silent, picture length matching the source audio, no audio cut
before the source ends, and no long black stretch.
Reported for review: shorter black frames, static stretches where nothing
moves, near-blank pictures above the caption band (a transition covering a
section start), long silences, clipping, and a spot-check contact sheet of the
opening, quarter points, transitions and ending.

Needs only Python 3.9+ and ffmpeg/ffprobe on PATH.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys


def tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        sys.exit(f"STOP: {name} not found on PATH")
    return path


def probe(path: Path) -> dict:
    out = subprocess.run(
        [tool("ffprobe"), "-v", "error", "-print_format", "json",
         "-show_format", "-show_streams", str(path)],
        capture_output=True, text=True, check=False,
    )
    if out.returncode:
        sys.exit(f"STOP: ffprobe cannot read {path}: {out.stderr.strip()}")
    return json.loads(out.stdout)


def ffmpeg_log(args: list[str]) -> str:
    out = subprocess.run([tool("ffmpeg"), "-hide_banner", "-nostats", *args],
                         capture_output=True, text=True, check=False)
    return out.stderr


def ratio(value: str | None) -> float:
    if not value or value == "0/0":
        return 0.0
    num, _, den = value.partition("/")
    return float(num) / float(den or 1)


def intervals(log: str, start_key: str, end_key: str) -> list[tuple[float, float]]:
    starts = [float(x) for x in re.findall(rf"{start_key}[:=]\s*(-?[\d.]+)", log)]
    ends = [float(x) for x in re.findall(rf"{end_key}[:=]\s*(-?[\d.]+)", log)]
    return list(zip(starts, ends + [None] * (len(starts) - len(ends))))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("video", type=Path)
    parser.add_argument("--audio", type=Path, help="source song/narration the picture must cover")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--fps", type=float, default=30.0)
    parser.add_argument("--codec", default="h264")
    parser.add_argument("--silent", action="store_true", help="a silent cut was declared on purpose")
    parser.add_argument("--transitions", default="", help="comma-separated transition times (s)")
    parser.add_argument("--times", default="", help="extra comma-separated spot-check times (s)")
    parser.add_argument("--black-pix", type=float, default=0.10,
                        help="blackdetect pixel threshold; lower it for dark designs")
    parser.add_argument("--max-black", type=float, default=1.0, help="black stretch that fails (s)")
    parser.add_argument("--min-freeze", type=float, default=2.0, help="static stretch to report (s)")
    parser.add_argument("--flat-range", type=float, default=40.0,
                        help="luma max-min below which the picture counts as near-blank")
    parser.add_argument("--caption-band", type=float, default=0.26,
                        help="bottom fraction of the frame ignored by the near-blank check")
    parser.add_argument("--out-dir", type=Path, help="where frames, sheet and report go")
    args = parser.parse_args()
    if not args.video.is_file():
        sys.exit(f"STOP: video not found: {args.video}")
    out_dir = args.out_dir or args.video.with_name(args.video.stem + "_checks")
    out_dir.mkdir(parents=True, exist_ok=True)

    errors: list[str] = []
    warnings: list[str] = []
    meta = probe(args.video)
    v = next((s for s in meta["streams"] if s.get("codec_type") == "video"), None)
    a = next((s for s in meta["streams"] if s.get("codec_type") == "audio"), None)
    duration = float(meta["format"].get("duration", 0))
    report: dict = {"video": str(args.video), "duration_s": round(duration, 3)}

    if not v:
        errors.append("no video stream")
    else:
        fps = ratio(v.get("avg_frame_rate")) or ratio(v.get("r_frame_rate"))
        report.update({
            "codec": v.get("codec_name"), "width": v.get("width"), "height": v.get("height"),
            "fps": round(fps, 3), "pix_fmt": v.get("pix_fmt"),
        })
        if (v.get("width"), v.get("height")) != (args.width, args.height):
            errors.append(f"size {v.get('width')}x{v.get('height')} != {args.width}x{args.height}")
        if abs(fps - args.fps) > 0.05:
            errors.append(f"fps {fps:.3f} != {args.fps}")
        if args.codec and v.get("codec_name") != args.codec:
            errors.append(f"codec {v.get('codec_name')} != {args.codec}")
        if v.get("pix_fmt") != "yuv420p":
            warnings.append(f"pix_fmt {v.get('pix_fmt')}; yuv420p plays everywhere")

    if a:
        a_dur = float(a.get("duration") or duration)
        report.update({"audio_codec": a.get("codec_name"), "audio_duration_s": round(a_dur, 3)})
    elif not args.silent:
        errors.append("no audio stream (pass --silent only for a declared silent cut)")

    if args.audio:
        src = probe(args.audio)
        src_dur = float(src["format"].get("duration", 0))
        report["source_audio_duration_s"] = round(src_dur, 3)
        if duration < src_dur - 0.1:
            errors.append(f"video {duration:.2f}s is shorter than the source audio {src_dur:.2f}s")
        elif duration > src_dur + 1.5:
            warnings.append(f"video runs {duration - src_dur:.2f}s past the source audio")
        if a and float(a.get("duration") or duration) < src_dur - 0.1:
            errors.append(f"audio stream {float(a.get('duration')):.2f}s cuts off before the source "
                          f"ends ({src_dur:.2f}s)")

    if v:
        log = ffmpeg_log(["-i", str(args.video), "-an", "-vf",
                          f"blackdetect=d=0.1:pix_th={args.black_pix},freezedetect=n=0.001:d={args.min_freeze}",
                          "-f", "null", "-"])
        blacks = [(s, e if e is not None else duration) for s, e in intervals(log, "black_start", "black_end")]
        freezes = [(s, e if e is not None else duration)
                   for s, e in intervals(log, "lavfi.freezedetect.freeze_start",
                                         "lavfi.freezedetect.freeze_end")]
        report["black_intervals"] = [[round(s, 2), round(e, 2)] for s, e in blacks]
        report["static_intervals"] = [[round(s, 2), round(e, 2)] for s, e in freezes]
        for s, e in blacks:
            msg = f"black {s:.2f}-{e:.2f}s ({e - s:.2f}s)"
            (errors if e - s >= args.max_black else warnings).append(msg)
        for s, e in freezes:
            warnings.append(f"nothing moves {s:.2f}-{e:.2f}s ({e - s:.2f}s); justify the hold or add motion")

        # Near-blank picture: luma range above the caption band collapses, e.g. a
        # full-screen paper or flash transition. Sampled at 5 fps.
        stats_file = out_dir / "signalstats.txt"
        keep = 1 - args.caption_band
        ffmpeg_log(["-i", str(args.video), "-an", "-vf",
                    f"crop=iw:ih*{keep:.3f}:0:0,fps=5,signalstats,metadata=print:file={stats_file}",
                    "-f", "null", "-"])
        samples, current = [], None
        if stats_file.is_file():
            for line in stats_file.read_text(encoding="utf-8", errors="replace").splitlines():
                head = re.match(r"frame:\d+\s+pts:\d+\s+pts_time:([\d.]+)", line)
                if head:
                    current = {"t": float(head.group(1))}
                    samples.append(current)
                    continue
                kv = re.match(r"lavfi\.signalstats\.(YMIN|YMAX)=([\d.]+)", line)
                if kv and current is not None:
                    current[kv.group(1)] = float(kv.group(2))
            stats_file.unlink()
        flats, begin = [], None
        for sample in samples + [None]:
            flat = sample is not None and sample.get("YMAX", 255) - sample.get("YMIN", 0) < args.flat_range
            if flat and begin is None:
                begin = sample["t"]
            elif not flat and begin is not None:
                end_t = sample["t"] if sample else duration
                flats.append((begin, end_t))
                begin = None
        report["near_blank_intervals"] = [[round(s, 2), round(e, 2)] for s, e in flats]
        marks = [float(t) for t in (args.transitions + "," + args.times).split(",") if t.strip()]
        for s, e in flats:
            near = [m for m in marks if s - 0.5 <= m <= e + 0.5]
            where = f"; covers the moment at {near[0]:g}s you asked to check" if near else ""
            warnings.append(f"picture nearly blank above the captions {s:.2f}-{e:.2f}s{where}; "
                            "finish the transition before the section's first line")

    if a:
        log = ffmpeg_log(["-i", str(args.video), "-vn", "-af",
                          "silencedetect=n=-50dB:d=2,volumedetect", "-f", "null", "-"])
        quiet = [(s, e if e is not None else duration)
                 for s, e in intervals(log, "silence_start", "silence_end")]
        report["silent_intervals"] = [[round(s, 2), round(e, 2)] for s, e in quiet]
        for s, e in quiet:
            warnings.append(f"audio silent {s:.2f}-{e:.2f}s")
        peak = re.search(r"max_volume:\s*(-?[\d.]+) dB", log)
        mean = re.search(r"mean_volume:\s*(-?[\d.]+) dB", log)
        if peak:
            report["max_volume_db"] = float(peak.group(1))
            if float(peak.group(1)) >= -0.1:
                warnings.append(f"audio peaks at {peak.group(1)} dB; check for clipping")
        if mean:
            report["mean_volume_db"] = float(mean.group(1))

    def parse_times(text: str) -> list[float]:
        return [float(t) for t in text.split(",") if t.strip()]

    transitions = parse_times(args.transitions)
    spots = {0.2, duration * 0.25, duration * 0.5, duration * 0.75, max(0.0, duration - 0.2)}
    for t in transitions:
        spots.update({t - 0.25, t + 0.25})
    spots.update(parse_times(args.times))
    spots = sorted(round(t, 2) for t in spots if 0 <= t < duration)
    frames = []
    for n, t in enumerate(spots, 1):
        frame = out_dir / f"spot_{n:02d}.jpg"
        subprocess.run([tool("ffmpeg"), "-v", "error", "-y", "-ss", f"{t}", "-i", str(args.video),
                        "-frames:v", "1", "-q:v", "3", str(frame)], check=False)
        if frame.is_file():
            frames.append({"file": frame.name, "time_s": t})
    report["spot_frames"] = frames
    if frames:
        cols = 4
        rows = (len(frames) + cols - 1) // cols
        sheet = out_dir / "contact_sheet.jpg"
        subprocess.run([tool("ffmpeg"), "-v", "error", "-y", "-i", str(out_dir / "spot_%02d.jpg"),
                        "-vf", f"scale=480:-1,tile={cols}x{rows}:padding=6:color=white",
                        "-frames:v", "1", str(sheet)], check=False)
        if sheet.is_file():
            report["contact_sheet"] = sheet.name

    report["errors"], report["warnings"] = errors, warnings
    (out_dir / "render_check.json").write_text(json.dumps(report, ensure_ascii=False, indent=2),
                                               encoding="utf-8")
    print(f"video={args.video.name} duration_s={report['duration_s']} "
          f"{report.get('width')}x{report.get('height')}@{report.get('fps')} "
          f"codec={report.get('codec')} audio={'yes' if a else 'no'}")
    for e in errors:
        print(f"ERROR {e}")
    for w in warnings:
        print(f"WARN  {w}")
    for f in frames:
        print(f"frame {f['file']} at {f['time_s']}s")
    print(f"result={'FAIL' if errors else 'PASS'} errors={len(errors)} warnings={len(warnings)} "
          f"report={out_dir / 'render_check.json'}")
    print("NOTE: look at every spot frame yourself; PASS covers measurements, not wording or design.")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_CHECK_RENDER_PY_50C0E10D81

# code-animation-video/scripts/lyrics_timeline.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/lyrics_timeline.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/lyrics_timeline.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_LYRICS_TIMELINE_PY_C35C0A3F95'
#!/usr/bin/env python3
"""Build, align, check and export a per-line lyric or narration timeline.

The user's text file is the only source of truth for wording. STT output is
used for *timing only*: its words are matched character by character against
the authoritative lines, and its spelling never reaches the timeline.

Text file format (UTF-8):
    [主歌一]          a line in square brackets is a section label, not shown
    第一句歌詞         every other non-empty line is one on-screen cue
    第二句歌詞
                      blank lines are ignored

Section labels may be Chinese or English ([副歌], [Chorus], [Pre-Chorus],
[Final Chorus] ...); each cue also gets a normalised `section_kind`.

Subcommands:
    init      create timeline.json with every cue untimed
    align     fill cue times from one or more STT files (.srt, Groq verbose
              .json, or stt_words.py .json); re-run with no --stt to reuse them
    gaps      list the time windows of cues that still need review, with the
              stt_words.py command that re-listens to each window
    set       fix one cue's start and/or end (manual, or --estimated)
    sections  list sections with their first-line times (--times for check_render)
    check     verbatim, order, overlap, duration, two-line and sync-status checks
    srt       export SRT (max two lines per cue)
    js        export timeline.js (window.CUE_TIMELINE) for the composition

Needs only Python 3.9+. ffprobe is used when --audio is given.
"""

from __future__ import annotations

import argparse
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import unicodedata

LABEL = re.compile(r"^\s*\[(.+?)\]\s*$")
SRT_TIME = re.compile(
    r"(\d+):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*(\d+):(\d{2}):(\d{2})[,.](\d{1,3})"
)
BREAK_AFTER = set("，、。！？；：,.!?;: 　")
LEAD_IN = 0.15        # show a cue slightly before the voice starts
TAIL = 0.4            # hold after the voice ends when the next cue is far away
MIN_CONFIDENCE = 0.6  # below this a cue needs a human/listening check
KEPT = ("manual", "estimated")  # sources that align never overwrites
SECTION_KINDS = (  # order matters: pre-chorus before chorus
    ("pre-chorus", ("pre-chorus", "prechorus", "pre chorus", "導歌", "預副歌", "副歌前")),
    ("chorus", ("chorus", "hook", "副歌")),
    ("verse", ("verse", "主歌")),
    ("bridge", ("bridge", "橋段", "橋")),
    ("intro", ("intro", "前奏")),
    ("outro", ("outro", "ending", "尾奏", "尾聲", "結尾")),
    ("interlude", ("interlude", "instrumental", "間奏")),
)


# ---------- shared helpers ----------

def read_text_file(path: Path) -> list[dict]:
    cues, section = [], None
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.rstrip("\r\n")
        if not line.strip():
            continue
        match = LABEL.match(line)
        if match:
            section = match.group(1).strip()
            continue
        cues.append({"text": line.strip(), "section": section})
    if not cues:
        sys.exit(f"STOP: no cue lines found in {path}")
    return cues


def section_kind(label) -> str:
    text = (label or "").lower()
    for kind, words in SECTION_KINDS:
        if any(w in text for w in words):
            return kind
    return "other" if text else "none"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audio_duration(path: Path) -> float:
    probe = shutil.which("ffprobe")
    if not probe:
        sys.exit("STOP: ffprobe not found on PATH")
    out = subprocess.run(
        [probe, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=False,
    )
    if out.returncode or not out.stdout.strip():
        sys.exit(f"STOP: cannot read duration of {path}")
    return round(float(out.stdout.strip()), 3)


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def width(text: str) -> float:
    return sum(1.0 if unicodedata.east_asian_width(ch) in "WF" else 0.5 for ch in text)


def wrap(text: str, max_width: float) -> list[str]:
    """Split into at most two balanced lines, preferring punctuation or spaces."""
    if width(text) <= max_width:
        return [text]
    best, best_cost = None, None
    total = width(text)
    for i in range(1, len(text)):
        left, right = text[:i].rstrip(), text[i:].lstrip()
        if not left or not right:
            continue
        cost = abs(width(left) - width(right))
        if text[i - 1] in BREAK_AFTER or text[i] == " ":
            cost -= total * 0.25
        if best_cost is None or cost < best_cost:
            best, best_cost = [left, right], cost
    return best or [text]


def normalise(text: str, to_simplified=None) -> str:
    if to_simplified:
        text = to_simplified(text)
    return "".join(
        ch.lower() for ch in text
        if not unicodedata.category(ch).startswith(("P", "S", "Z", "C"))
    )


def simplifier():
    """Use OpenCC when installed so traditional/simplified variants still match."""
    try:
        import opencc  # type: ignore
    except ImportError:
        return None
    for config in ("t2s", "t2s.json"):
        try:
            return opencc.OpenCC(config).convert
        except Exception:  # noqa: BLE001 - try the next config name
            continue
    return None


def fmt_srt(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


# ---------- STT parsing ----------

def stt_units(path: Path) -> list[tuple[str, float, float]]:
    """Return (text, start, end) units, word-level when the JSON has words."""
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        words = data.get("words") or [
            w for seg in data.get("segments", []) for w in (seg.get("words") or [])
        ]
        if words:
            return [(w.get("word", w.get("text", "")), float(w["start"]), float(w["end"])) for w in words]
        return [(s.get("text", ""), float(s["start"]), float(s["end"])) for s in data.get("segments", [])]
    units, block = [], []
    for line in path.read_text(encoding="utf-8-sig").splitlines() + [""]:
        if line.strip():
            block.append(line)
            continue
        for i, row in enumerate(block):
            match = SRT_TIME.search(row)
            if match:
                g = [int(x) for x in match.groups()]
                start = g[0] * 3600 + g[1] * 60 + g[2] + int(str(g[3]).ljust(3, "0")) / 1000
                end = g[4] * 3600 + g[5] * 60 + g[6] + int(str(g[7]).ljust(3, "0")) / 1000
                units.append((" ".join(block[i + 1:]), start, end))
                break
        block = []
    return units


def char_times(units, to_simplified):
    """Spread each unit's time over its characters. Also return, per character,
    (unit start, unit end, previous unit end, next unit start) so extrapolation
    can stop at a stretch where nothing was heard."""
    kept = [(normalise(text, to_simplified), start, end) for text, start, end in units]
    kept = [k for k in kept if k[0]]
    chars, times, bounds = [], [], []
    for n, (norm, start, end) in enumerate(kept):
        prev_end = kept[n - 1][2] if n else 0.0
        next_start = kept[n + 1][1] if n + 1 < len(kept) else float("inf")
        step = (end - start) / len(norm)
        for i, ch in enumerate(norm):
            chars.append(ch)
            times.append((start + i * step, start + (i + 1) * step))
            bounds.append((start, end, prev_end, next_start))
    return "".join(chars), times, bounds


# ---------- subcommands ----------

def cmd_init(args) -> int:
    cues = read_text_file(args.text)
    data = {
        "version": 1,
        "kind": args.kind,
        "source_text": str(args.text),
        "source_text_sha256": sha256(args.text),
        "audio": str(args.audio) if args.audio else None,
        "audio_duration_s": audio_duration(args.audio) if args.audio else None,
        "cues": [
            {"id": i + 1, "section": c["section"], "section_kind": section_kind(c["section"]),
             "text": c["text"], "start": None, "end": None, "confidence": None, "source": "unset"}
            for i, c in enumerate(cues)
        ],
    }
    save(args.out, data)
    print(f"cues={len(cues)} timeline={args.out}")
    return 0


def file_window(path: Path):
    """The (start, end) window a stt_words.py file covers, or None for a whole-song file."""
    if path.suffix.lower() != ".json":
        return None
    window = json.loads(path.read_text(encoding="utf-8")).get("window")
    if not window:
        return None
    lo = float(window[0] or 0.0)
    hi = float(window[1]) if window[1] is not None else float("inf")
    return lo, hi


def cue_candidates(cues: list[dict], units, to_simplified, window=None) -> list[tuple[float, float | None, float | None]]:
    """Align one STT file; return (confidence, start, end) for every cue.
    A windowed file only offers candidates that start inside its window."""
    stt_text, stt_time, stt_bounds = char_times(units, to_simplified)
    lyric_chars, owner = [], []
    for idx, cue in enumerate(cues):
        norm = normalise(cue["text"], to_simplified)
        lyric_chars.extend(norm)
        owner.extend((idx, pos) for pos in range(len(norm)))
    hits: dict[int, list[tuple[float, float, int]]] = {}
    if stt_text:
        matcher = SequenceMatcher(None, "".join(lyric_chars), stt_text, autojunk=False)
        for block in matcher.get_matching_blocks():
            if block.size < 2:  # lone shared characters are noise, not alignment
                continue
            for k in range(block.size):
                idx, pos = owner[block.a + k]
                start, end = stt_time[block.b + k]
                hits.setdefault(idx, []).append((start, end, pos, block.b + k))
    result = []
    for idx, cue in enumerate(cues):
        length = len(normalise(cue["text"], to_simplified)) or 1
        matched = densest_cluster(hits.get(idx, []), window=max(4.0, 1.2 * length))
        confidence = round(min(1.0, len(matched) / length), 2)
        start, end = extrapolate(matched, length) if matched else (None, None)
        if matched:  # never stretch across more than a second of silence or music
            first = min(matched, key=lambda t: t[2])
            last = max(matched, key=lambda t: t[2])
            u_start, _, prev_end, _ = stt_bounds[first[3]]
            _, u_end, _, next_start = stt_bounds[last[3]]
            start = max(start, u_start if u_start - prev_end > 1.0 else prev_end)
            end = min(end, u_end + 0.3 if next_start - u_end > 1.0 else next_start)
        if window and start is not None and not (window[0] - 1.0 <= start <= window[1] + 1.0):
            confidence, start, end = 0.0, None, None
        result.append((confidence, start, end))
    return result


def best_chain(cues: list[dict], per_file, keep_fixed: bool) -> dict[int, tuple]:
    """Pick at most one candidate per cue so that starts increase with cue order
    and total confidence is highest (a weighted longest increasing chain).
    Greedy picking fails on repeated choruses: one confident match in the
    wrong chorus pushes every later line out of order."""
    nodes = []  # (cue index, start, end, weight, confidence, file index)
    for idx, cue in enumerate(cues):
        if keep_fixed and cue.get("source") in KEPT and cue.get("start") is not None:
            nodes.append((idx, cue["start"], cue["end"], 1000.0, None, -1))
            continue
        for n, cands in enumerate(per_file):
            conf, start, end = cands[idx]
            if conf >= 0.3 and start is not None:
                nodes.append((idx, start, end, conf + (0.001 if n == 0 else 0.0), conf, n))
    nodes.sort(key=lambda node: (node[0], node[1]))
    score = [0.0] * len(nodes)
    back = [-1] * len(nodes)
    for i, node in enumerate(nodes):
        score[i] = node[3]
        for j in range(i):
            prev = nodes[j]
            if prev[0] < node[0] and prev[1] < node[1] and score[j] + node[3] > score[i]:
                score[i], back[i] = score[j] + node[3], j
    chosen: dict[int, tuple] = {}
    i = max(range(len(nodes)), key=lambda k: score[k]) if nodes else -1
    while i >= 0:
        chosen[nodes[i][0]] = nodes[i]
        i = back[i]
    return chosen


def cmd_align(args) -> int:
    """Align every STT file separately, then choose per cue among all files the
    in-order combination with the highest total confidence."""
    data = load(args.timeline)
    to_simplified = simplifier()
    if not to_simplified:
        print("WARN  OpenCC is not available to this Python: simplified STT text (local "
              "faster-whisper) will mostly fail to match Traditional lyrics. Run this script "
              "with python-tools-python, or install opencc for this interpreter.", file=sys.stderr)
    paths = args.stt or [Path(p) for p in data.get("stt_files", [])]
    if not paths:
        sys.exit("STOP: give --stt (no STT files are recorded in this timeline yet)")
    cues = data["cues"]
    per_file = []
    for path in paths:
        if not path.is_file():
            sys.exit(f"STOP: STT file not found: {path}")
        per_file.append(cue_candidates(cues, stt_units(path), to_simplified, file_window(path)))

    chosen = best_chain(cues, per_file, keep_fixed=not args.overwrite_manual)
    used = [0] * len(paths)
    for idx, cue in enumerate(cues):
        if cue.get("source") in KEPT and not args.overwrite_manual:
            continue
        pick = chosen.get(idx)
        if pick:
            _, start, end, _, confidence, n = pick
            cue["start"], cue["end"] = round(max(0.0, start), 3), round(end, 3)
            cue["confidence"], cue["source"], cue["stt"] = confidence, "stt-aligned", paths[n].name
            used[n] += 1
        else:  # unmatched, or only matches that break the order: place it between neighbours
            cue["confidence"] = max((cands[idx][0] for cands in per_file), default=0.0)
            cue["start"] = cue["end"] = None
            cue["source"] = "interpolated"
            cue.pop("stt", None)
    fill_gaps(cues, data.get("audio_duration_s"))
    polish(cues, data.get("audio_duration_s"))
    for cue in cues:
        cue.setdefault("section_kind", section_kind(cue.get("section")))
    data["stt_files"] = [str(p) for p in paths]
    data.pop("stt_file", None)
    data["opencc_used"] = bool(to_simplified)
    save(args.timeline, data)
    review = [c["id"] for c in cues if needs_review(c)]
    print(f"aligned={sum(c['source'] == 'stt-aligned' for c in cues)}/{len(cues)} "
          f"needs_review={len(review)} opencc={'yes' if to_simplified else 'no'}")
    for path, count in zip(paths, used):
        print(f"  cues_from {path.name}={count}")
    if review:
        print("needs_review_ids=" + ",".join(map(str, review)))
        print("next: lyrics_timeline.py gaps " + str(args.timeline))
    return 0


def extrapolate(matched: list[tuple[float, float, int]], length: int) -> tuple[float, float]:
    """Stretch matched characters out to the cue's first and last character."""
    first = min(matched, key=lambda t: t[2])
    last = max(matched, key=lambda t: t[2])
    span = last[2] - first[2] + 1
    per_char = (last[1] - first[0]) / span if span > 1 else first[1] - first[0]
    per_char = min(0.8, max(0.08, per_char))
    return first[0] - first[2] * per_char, last[1] + (length - 1 - last[2]) * per_char


def densest_cluster(times: list[tuple], window: float) -> list[tuple]:
    """Keep the largest group of matched characters that fits in one window."""
    if not times:
        return []
    times = sorted(times)
    best, lo = (0, 0), 0
    for hi in range(len(times)):
        while times[hi][0] - times[lo][0] > window:
            lo += 1
        if hi - lo > best[1] - best[0]:
            best = (lo, hi)
    return times[best[0]: best[1] + 1]


def fill_gaps(cues: list[dict], duration) -> None:
    """Spread untimed cues between their timed neighbours by text length."""
    i = 0
    while i < len(cues):
        if cues[i]["start"] is not None:
            i += 1
            continue
        j = i
        while j < len(cues) and cues[j]["start"] is None:
            j += 1
        left = cues[i - 1]["end"] if i > 0 else 0.0
        right = cues[j]["start"] if j < len(cues) else (duration or left + 3.0 * (j - i))
        weights = [max(1.0, width(c["text"])) for c in cues[i:j]]
        span = max(0.0, right - left)
        t = left
        for c, w in zip(cues[i:j], weights):
            step = span * w / sum(weights)
            c["start"], c["end"] = round(t, 3), round(t + step, 3)
            c["source"] = "interpolated"
            c["confidence"] = c.get("confidence") or 0.0
            t += step
        i = j


def polish(cues: list[dict], duration) -> None:
    """Lead in, hold through short gaps, and remove overlaps."""
    for i, cue in enumerate(cues):
        if cue["source"] in KEPT:
            continue
        prev_end = cues[i - 1]["end"] if i else 0.0
        cue["start"] = round(max(prev_end, cue["start"] - LEAD_IN, 0.0), 3)
        nxt = cues[i + 1]["start"] if i + 1 < len(cues) else None
        if nxt is not None:
            gap = nxt - cue["end"]
            cue["end"] = round(nxt - 0.05 if gap < 1.0 else cue["end"] + TAIL, 3)
        else:
            cue["end"] = round(cue["end"] + TAIL, 3)
        if duration:
            cue["end"] = round(min(cue["end"], duration), 3)


def needs_review(cue: dict) -> bool:
    return cue["source"] in ("interpolated", "unset", "estimated") or (
        cue["source"] == "stt-aligned" and (cue.get("confidence") or 0) < MIN_CONFIDENCE
    )


def cmd_set(args) -> int:
    data = load(args.timeline)
    cue = next((c for c in data["cues"] if c["id"] == args.id), None)
    if not cue:
        sys.exit(f"STOP: no cue with id {args.id}")
    if args.start is None and args.end is None:
        sys.exit("STOP: give --start and/or --end")
    start = round(args.start, 3) if args.start is not None else cue["start"]
    end = round(args.end, 3) if args.end is not None else cue["end"]
    if start is None or end is None or end <= start:
        sys.exit(f"STOP: cue {cue['id']} would run {start} -> {end}; give both --start and --end")
    position = data["cues"].index(cue)
    prev = data["cues"][position - 1] if position > 0 else None
    nxt = data["cues"][position + 1] if position + 1 < len(data["cues"]) else None
    if nxt and nxt.get("start") is not None and end > nxt["start"]:
        sys.exit(f"STOP: cue {cue['id']} would end at {end} after cue {nxt['id']} starts "
                 f"({nxt['start']}); give a smaller --end or move cue {nxt['id']} first")
    if prev and prev.get("end") is not None and prev["end"] > start - 0.05:
        trimmed = round(start - 0.05, 3)
        if prev.get("start") is not None and trimmed <= prev["start"]:
            sys.exit(f"STOP: cue {cue['id']} would start before cue {prev['id']} does; "
                     f"move cue {prev['id']} first")
        print(f"cue {prev['id']} end trimmed {prev['end']} -> {trimmed} to avoid overlap")
        prev["end"] = trimmed
    cue["start"], cue["end"] = start, end
    if args.estimated:
        cue["source"], cue["confidence"] = "estimated", 0.0
    else:
        cue["source"], cue["confidence"] = "manual", 1.0
    save(args.timeline, data)
    print(f"cue {cue['id']} {start} -> {end} {cue['source']}")
    print("next: lyrics_timeline.py align " + str(args.timeline)
          + "   (re-flows the untimed neighbours; manual and estimated cues are kept)")
    return 0


def cmd_gaps(args) -> int:
    data = load(args.timeline)
    cues = data["cues"]
    duration = data.get("audio_duration_s")
    audio = data.get("audio") or "<song>"
    text = data.get("source_text") or "<lyrics.txt>"
    i, found = 0, 0
    while i < len(cues):
        if not needs_review(cues[i]):
            i += 1
            continue
        j = i
        while j < len(cues) and needs_review(cues[j]):
            j += 1
        lo = cues[i - 1]["end"] - args.pad if i > 0 and cues[i - 1]["end"] is not None else 0.0
        hi = cues[j]["start"] + args.pad if j < len(cues) and cues[j]["start"] is not None else duration
        lo = round(max(0.0, lo), 2)
        hi = round(hi, 2) if hi is not None else None
        ids = ",".join(str(c["id"]) for c in cues[i:j])
        found += 1
        print(f"gap {found}: cues {ids}  window {lo} - {hi}")
        out = Path(args.timeline).with_name(f"stt.local-{int(lo)}-{int(hi) if hi else 'end'}.json")
        end_arg = f" --end {hi}" if hi is not None else ""
        print(f"  audio-to-md-python \"{Path(__file__).resolve().with_name('stt_words.py')}\" \"{audio}\" --start {lo}{end_arg} "
              f"--prompt-file \"{text}\" --out \"{out}\"")
        i = j
    if not found:
        print("gaps=0 every cue is confirmed by an STT match or set by hand")
    else:
        print(f"gaps={found}; then: lyrics_timeline.py align {args.timeline} --stt <first STT> --stt <each new file>")
    return 0


def cmd_sections(args) -> int:
    data = load(args.timeline)
    runs: list[dict] = []
    for cue in data["cues"]:
        kind = cue.get("section_kind") or section_kind(cue.get("section"))
        if runs and runs[-1]["label"] == cue.get("section") and runs[-1]["last_id"] == cue["id"] - 1:
            runs[-1]["end"], runs[-1]["last_id"] = cue["end"], cue["id"]
            continue
        runs.append({"label": cue.get("section"), "kind": kind, "start": cue["start"],
                     "end": cue["end"], "first_id": cue["id"], "last_id": cue["id"]})
    picked = [r for r in runs if not args.kind or r["kind"] == args.kind]
    if args.times:
        print(",".join(str(r["start"]) for r in picked if r["start"] is not None))
        return 0
    for r in picked:
        print(f"{r['kind']:<11} {str(r['label']):<16} cues {r['first_id']}-{r['last_id']}  "
              f"{r['start']} - {r['end']}")
    return 0


def cmd_check(args) -> int:
    data = load(args.timeline)
    errors, warnings = [], []
    cues = data["cues"]
    text_path = args.text or Path(data["source_text"])
    if not text_path.is_file():
        errors.append(f"source text not found: {text_path}")
    else:
        expected = [c["text"] for c in read_text_file(text_path)]
        actual = [c["text"] for c in cues]
        if expected != actual:
            for n, (e, a) in enumerate(zip(expected, actual), 1):
                if e != a:
                    errors.append(f"cue {n} text differs from the source: {a!r} != {e!r}")
                    break
            if len(expected) != len(actual):
                errors.append(f"cue count {len(actual)} != source line count {len(expected)}")
        if data.get("source_text_sha256") and data["source_text_sha256"] != sha256(text_path):
            warnings.append("source text changed after init; re-run init/align")
    duration = audio_duration(args.audio) if args.audio else data.get("audio_duration_s")
    prev_end = 0.0
    for cue in cues:
        cid, start, end = cue["id"], cue["start"], cue["end"]
        if start is None or end is None:
            errors.append(f"cue {cid} has no time")
            continue
        if end <= start:
            errors.append(f"cue {cid} ends before it starts ({start} -> {end})")
        if start < prev_end - 0.01:
            errors.append(f"cue {cid} overlaps the previous cue ({start} < {prev_end})")
        if duration and end > duration + 0.05:
            errors.append(f"cue {cid} ends after the audio ({end} > {duration})")
        if end - start < 0.6:
            warnings.append(f"cue {cid} is on screen only {end - start:.2f}s")
        lines = wrap(cue["text"], args.max_width)
        if len(lines) > 2 or any(width(line) > args.max_width for line in lines):
            errors.append(f"cue {cid} does not fit two lines of {args.max_width} wide chars")
        prev_end = max(prev_end, end or 0)
    review = [c["id"] for c in cues if needs_review(c)]
    status = "verified" if not review and not errors else "needs-review"
    for e in errors:
        print(f"ERROR {e}")
    for w in warnings:
        print(f"WARN  {w}")
    if review:
        print("REVIEW cues not confirmed by STT match: " + ",".join(map(str, review)))
    print(f"cues={len(cues)} errors={len(errors)} warnings={len(warnings)} sync_status={status}")
    return 1 if errors else 0


def cmd_srt(args) -> int:
    data = load(args.timeline)
    blocks = []
    for n, cue in enumerate(data["cues"], 1):
        if cue["start"] is None or cue["end"] is None:
            sys.exit(f"STOP: cue {cue['id']} has no time; run align or set first")
        text = "\n".join(wrap(cue["text"], args.max_width))
        blocks.append(f"{n}\n{fmt_srt(cue['start'])} --> {fmt_srt(cue['end'])}\n{text}\n")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(blocks), encoding="utf-8")
    print(f"srt={args.out} cues={len(blocks)}")
    return 0


def cmd_js(args) -> int:
    data = load(args.timeline)
    payload = {
        "kind": data.get("kind"),
        "audio_duration_s": data.get("audio_duration_s"),
        "cues": [
            {"id": c["id"], "section": c["section"],
             "section_kind": c.get("section_kind") or section_kind(c["section"]), "text": c["text"],
             "lines": wrap(c["text"], args.max_width), "start": c["start"], "end": c["end"]}
            for c in data["cues"]
        ],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        "// Generated by lyrics_timeline.py from timeline.json; edit the JSON, not this file.\n"
        "window.CUE_TIMELINE = " + json.dumps(payload, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )
    print(f"js={args.out} cues={len(payload['cues'])}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init")
    p.add_argument("text", type=Path, help="authoritative lyrics or narration text")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--audio", type=Path)
    p.add_argument("--kind", choices=("lyrics", "narration"), default="lyrics")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("align")
    p.add_argument("timeline", type=Path)
    p.add_argument("--stt", type=Path, action="append",
                   help="STT file, repeatable: primary first, then stt_words.py gap files")
    p.add_argument("--overwrite-manual", action="store_true", help="also re-time manual/estimated cues")
    p.set_defaults(func=cmd_align)

    p = sub.add_parser("gaps")
    p.add_argument("timeline", type=Path)
    p.add_argument("--pad", type=float, default=1.0, help="seconds added around each window")
    p.set_defaults(func=cmd_gaps)

    p = sub.add_parser("set")
    p.add_argument("timeline", type=Path)
    p.add_argument("id", type=int)
    p.add_argument("--start", type=float)
    p.add_argument("--end", type=float)
    p.add_argument("--estimated", action="store_true",
                   help="the time is inferred, not confirmed: keep it but list it as needs-review")
    p.set_defaults(func=cmd_set)

    p = sub.add_parser("sections")
    p.add_argument("timeline", type=Path)
    p.add_argument("--kind", choices=[k for k, _ in SECTION_KINDS] + ["other", "none"])
    p.add_argument("--times", action="store_true", help="print first-line times only, comma-separated")
    p.set_defaults(func=cmd_sections)

    for name, func in (("check", cmd_check), ("srt", cmd_srt), ("js", cmd_js)):
        p = sub.add_parser(name)
        p.add_argument("timeline", type=Path)
        p.add_argument("--max-width", type=float, default=16.0,
                       help="max full-width characters per subtitle line")
        if name == "check":
            p.add_argument("--text", type=Path, help="override the recorded source text path")
            p.add_argument("--audio", type=Path)
        else:
            p.add_argument("--out", type=Path, required=True)
        p.set_defaults(func=func)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_LYRICS_TIMELINE_PY_C35C0A3F95

# code-animation-video/scripts/make_pilot.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/make_pilot.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/make_pilot.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_MAKE_PILOT_PY_E7E9F72E07'
#!/usr/bin/env python3
"""Render a pilot of the first N seconds, then remove the temporary pilot file.

HyperFrames renders a whole composition; it has no time-range flag. The pilot
is a copy of index.html whose root `data-duration` is shortened. That copy has
to sit beside index.html so relative paths resolve, but a second root file
makes `hyperframes lint` fail (`multiple_root_compositions`) and can play the
audio twice. So this script writes `pilot.html`, renders it, and always deletes
it again.

    make_pilot.py project/index.html --seconds 15 --out renders/pilot.mp4
    make_pilot.py project/index.html --timeline planning/timeline.json --out renders/pilot.mp4

With --timeline the pilot is lengthened only when the first cue would not be on
screen for at least 3 s inside it (a long intro); it then runs 8 s past the
first cue, capped at 30 s. Otherwise the requested length is kept.
Needs Python 3.9+ and Node.js 22+ (npx).
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys

MARK = "<!-- generated by make_pilot.py; deleted after the pilot render -->\n"
ROOT_TAG = re.compile(r"<[a-zA-Z]+\b[^>]*\bdata-composition-id=[\"'][^\"']+[\"'][^>]*>", re.S)
DURATION = re.compile(r"(\bdata-duration=)([\"'])([^\"']*)\2")


def pilot_seconds(timeline: Path | None, fallback: float) -> float:
    if not timeline:
        return fallback
    cues = json.loads(timeline.read_text(encoding="utf-8")).get("cues", [])
    starts = [c["start"] for c in cues if c.get("start") is not None]
    if not starts:
        return fallback
    first = min(starts)
    if first + 3.0 <= fallback:  # the first line is already visible long enough
        return fallback
    return round(min(30.0, first + 8.0), 2)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("index", type=Path, help="root composition, usually project/index.html")
    parser.add_argument("--out", type=Path, required=True, help="pilot MP4 path")
    parser.add_argument("--seconds", type=float, default=15.0, help="pilot length (default 15)")
    parser.add_argument("--timeline", type=Path, help="timeline.json; extends the pilot past the first cue")
    parser.add_argument("--quality", default="draft", choices=("draft", "standard", "high"))
    parser.add_argument("--hyperframes", default="npx --yes hyperframes@latest",
                        help="command that runs the HyperFrames CLI")
    parser.add_argument("--dry-run", action="store_true", help="print the plan; write and render nothing")
    args = parser.parse_args()

    index = args.index.resolve()
    html = index.read_text(encoding="utf-8")
    root = ROOT_TAG.search(html)
    if not root:
        sys.exit("STOP: no element with data-composition-id found")
    tag = root.group(0)
    current = DURATION.search(tag)
    if not current:
        sys.exit("STOP: the root composition has no data-duration")
    full = float(current.group(3))
    seconds = min(full, pilot_seconds(args.timeline, args.seconds))
    pilot = index.with_name("pilot.html")
    if pilot.exists() and MARK not in pilot.read_text(encoding="utf-8", errors="replace"):
        sys.exit(f"STOP: {pilot} exists and was not written by this script; rename it first")

    out = args.out.resolve()
    command = shlex.split(args.hyperframes) + [
        "render", str(index.parent), "-c", pilot.name, "-q", args.quality, "-o", str(out)]
    print(f"pilot_seconds={seconds:g} full_seconds={full:g}")
    print("render=" + shlex.join(command))
    if args.dry_run:
        return 0

    new_tag = DURATION.sub(lambda m: f"{m.group(1)}{m.group(2)}{seconds:g}{m.group(2)}", tag, count=1)
    body = html[: root.start()] + new_tag + html[root.end():]
    if body.lstrip().lower().startswith("<!doctype"):
        first_line_end = body.index(">") + 1
        body = body[:first_line_end] + "\n" + MARK + body[first_line_end:]
    else:
        body = MARK + body
    env = dict(os.environ, HYPERFRAMES_SKIP_SKILLS="1")
    for key in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):  # never send frames anywhere
        env.pop(key, None)
    out.parent.mkdir(parents=True, exist_ok=True)
    pilot.write_text(body, encoding="utf-8")
    try:
        result = subprocess.run(command, env=env, check=False).returncode
    finally:
        pilot.unlink(missing_ok=True)
    if result or not out.is_file():
        print(f"pilot_render=failed exit={result}", file=sys.stderr)
        return result or 1
    print(f"pilot={out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_MAKE_PILOT_PY_E7E9F72E07

# code-animation-video/scripts/preview_frames.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/preview_frames.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/preview_frames.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_PREVIEW_FRAMES_PY_91968F3DEC'
#!/usr/bin/env python3
"""Screenshot any moment of the composition without rendering, never uploading.

`hyperframes snapshot` seeks the composition in local Chrome and saves PNGs, so
later scenes can be checked in seconds instead of after a full draft render.
It also sends the frames to Gemini by default whenever GEMINI_API_KEY is set.
This wrapper always removes GEMINI_API_KEY and GOOGLE_API_KEY from the
environment and passes `--describe false`, so nothing leaves the machine.

    preview_frames.py project --at 0,12.5,37.2,96.5 --out checks/preview
    preview_frames.py project --at 96.5 --zoom ".cue" --out checks/zoom   # read the font

Needs Node.js 22+ (npx). Use it while editing; it does not replace
`check_render.py` on the rendered MP4.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import shlex
import subprocess
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("project", type=Path, help="HyperFrames project folder (has index.html)")
    parser.add_argument("--at", required=True, help="comma-separated times in seconds")
    parser.add_argument("--out", type=Path, required=True, help="folder for the PNGs")
    parser.add_argument("--zoom", help="CSS selector or 'x,y,w,h' region to crop at high density")
    parser.add_argument("--hyperframes", default="npx --yes hyperframes@latest",
                        help="command that runs the HyperFrames CLI")
    args = parser.parse_args()
    if not (args.project / "index.html").is_file():
        sys.exit(f"STOP: {args.project}/index.html not found")

    command = shlex.split(args.hyperframes) + [
        "snapshot", str(args.project), "--at", args.at, "--no-end",
        "--describe", "false", "-o", str(args.out)]
    if args.zoom:
        command += ["--zoom", args.zoom]
    env = dict(os.environ, HYPERFRAMES_SKIP_SKILLS="1")
    for key in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        env.pop(key, None)
    args.out.mkdir(parents=True, exist_ok=True)
    print("run=" + shlex.join(command) + "  (GEMINI_API_KEY/GOOGLE_API_KEY removed)")
    result = subprocess.run(command, env=env, check=False).returncode
    shots = sorted(p.name for p in args.out.glob("*.png"))
    for name in shots:
        print(f"frame {args.out / name}")
    if result or not shots:
        print(f"preview=failed exit={result}", file=sys.stderr)
        return result or 1
    print(f"preview=ok frames={len(shots)}  look at each PNG")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_PREVIEW_FRAMES_PY_91968F3DEC

# code-animation-video/scripts/stt_words.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/stt_words.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/stt_words.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_STT_WORDS_PY_4C31BE458F'
#!/usr/bin/env python3
"""Word-timed local transcription of a song (or one stretch of it), for alignment only.

Use it when the shared formal STT route left gaps: Groq can return one
hallucinated line ("曲名字幕" / "音樂") for a whole intro or verse, and its
fallback only triggers on errors, not on missing words. This runs local
faster-whisper with word timestamps and writes Groq-style JSON whose times are
absolute. Feed it to `lyrics_timeline.py align` together with the first STT
file; its words are used for timing, never for wording.

Settings chosen from real failures on sung Mandarin:
- decoded in short overlapping chunks (default 12 s), so one hallucinated
  sentence cannot swallow a whole 30 s window;
- temperature 0 only, so the same input gives the same output every run
  (the library's default sampling fallback made two identical runs differ);
- VAD off, because it filters sung vocals out after the first verse;
- segments that repeat a phrase, or are typical credit/subtitle hallucinations,
  are dropped and listed in the JSON under "dropped".

    audio-to-md-python stt_words.py song.mp3 --out planning/stt.local-full.json
    audio-to-md-python stt_words.py song.mp3 --start 0 --end 31 --out planning/stt.local-0-31.json

Needs faster-whisper (the shared `audio-to-md-python` runtime has it) and ffmpeg.
The first run downloads the model (about 1.6 GB) unless it is already cached.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

LABEL = re.compile(r"^\s*\[(.+?)\]\s*$")
# Phrases Whisper invents over music in Chinese audio (credits, subtitle teams).
JUNK = ("字幕", "曲名", "作詞", "作曲", "词曲", "詞曲", "編曲", "编曲", "李宗盛", "訂閱", "订阅",
        "點贊", "点赞", "Amara", "志願者", "志愿者", "謝謝觀看", "谢谢观看")
SAMPLE_RATE = 16000


def prompt_from(path: Path | None, limit: int = 120) -> str | None:
    if not path:
        return None
    lines = [l.strip() for l in path.read_text(encoding="utf-8-sig").splitlines()
             if l.strip() and not LABEL.match(l)]
    return "，".join(lines)[:limit]


def repeated(text: str) -> bool:
    """True when a 3-6 character phrase occurs three times, or a 2-character one four times."""
    compact = re.sub(r"\s+", "", text)
    for size in range(2, 7):
        limit = 4 if size == 2 else 3
        for i in range(0, max(0, len(compact) - size + 1)):
            if compact.count(compact[i:i + size]) >= limit:
                return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("audio", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="output JSON (words + segments)")
    parser.add_argument("--start", type=float, default=0.0, help="window start (s)")
    parser.add_argument("--end", type=float, help="window end (s); default: end of file")
    parser.add_argument("--chunk", type=float, default=12.0, help="chunk length (s); 0 = one pass")
    parser.add_argument("--overlap", type=float, default=2.0, help="overlap between chunks (s)")
    parser.add_argument("--prompt-file", type=Path,
                        help="lyrics text used as a short initial prompt (off by default; it can "
                             "make the model echo the prompt over instrumental parts)")
    parser.add_argument("--language", default="zh")
    parser.add_argument("--model", default="large-v3-turbo")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--compute-type", default="int8")
    parser.add_argument("--beam-size", type=int, default=5)
    parser.add_argument("--vad", action="store_true", help="turn VAD on (off by default for singing)")
    parser.add_argument("--keep-junk", action="store_true", help="do not drop repeated/credit segments")
    args = parser.parse_args()

    try:
        from faster_whisper import WhisperModel, decode_audio
    except ImportError:
        sys.exit("STOP: faster-whisper is not importable here; run this with the shared "
                 "audio-to-md-python runtime (LazyPack Item 33) or a Python that has it")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        sys.exit("STOP: ffmpeg not found on PATH")
    if not args.audio.is_file():
        sys.exit(f"STOP: audio not found: {args.audio}")

    with tempfile.TemporaryDirectory() as tmp:
        clip = Path(tmp) / "window.wav"
        cut = [ffmpeg, "-v", "error", "-y", "-ss", f"{args.start}"]
        if args.end is not None:
            cut += ["-to", f"{args.end}"]
        cut += ["-i", str(args.audio), "-ac", "1", "-ar", str(SAMPLE_RATE), str(clip)]
        if subprocess.run(cut, check=False).returncode or not clip.is_file():
            sys.exit("STOP: ffmpeg could not cut the window")
        audio = decode_audio(str(clip), sampling_rate=SAMPLE_RATE)

    total = len(audio) / SAMPLE_RATE
    if args.chunk and args.chunk > args.overlap:
        starts, t = [], 0.0
        while t < total:
            starts.append(t)
            if t + args.chunk >= total:
                break
            t += args.chunk - args.overlap
    else:
        starts = [0.0]
    model = WhisperModel(args.model, device=args.device, compute_type=args.compute_type)
    prompt = prompt_from(args.prompt_file)

    seg_out, words, dropped = [], [], []
    last_word_end = -1.0
    for offset in starts:
        length = args.chunk if args.chunk else total
        piece = audio[int(offset * SAMPLE_RATE): int(min(total, offset + length) * SAMPLE_RATE)]
        if len(piece) < SAMPLE_RATE // 2:
            continue
        segments, _info = model.transcribe(
            piece, language=args.language, word_timestamps=True, vad_filter=args.vad,
            beam_size=args.beam_size, temperature=0.0, condition_on_previous_text=False,
            initial_prompt=prompt,
        )
        base = args.start + offset
        for seg in segments:
            start, end = round(seg.start + base, 3), round(seg.end + base, 3)
            text = seg.text.strip()
            junk = repeated(text) or any(j in text for j in JUNK)
            if junk and not args.keep_junk:
                dropped.append({"start": start, "end": end, "text": text})
                continue
            seg_out.append({"start": start, "end": end, "text": text})
            for w in seg.words or []:
                w_start, w_end = round(w.start + base, 3), round(w.end + base, 3)
                if w_start < last_word_end - 0.05:  # already heard in the previous chunk's overlap
                    continue
                words.append({"word": w.word, "start": w_start, "end": w_end})
                last_word_end = max(last_word_end, w_end)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({
        "engine": "faster-whisper", "model": args.model, "window": [args.start, args.end],
        "chunk_s": args.chunk, "vad": args.vad, "prompt": bool(prompt), "temperature": 0.0,
        "segments": seg_out, "words": words, "dropped": dropped,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    for seg in seg_out:
        print(f"{seg['start']:>8.2f} {seg['end']:>8.2f} {seg['text']}")
    for seg in dropped:
        print(f"{seg['start']:>8.2f} {seg['end']:>8.2f} DROPPED {seg['text'][:40]}")
    print(f"engine_used=faster-whisper words={len(words)} dropped_segments={len(dropped)} out={args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_STT_WORDS_PY_4C31BE458F

# code-animation-video/scripts/synth_score.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/synth_score.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/synth_score.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SYNTH_SCORE_PY_02261E4A13'
#!/usr/bin/env python3
"""Write an original, licence-free music bed with optional accents.

Use it only when the user supplied no song or narration and the video still
needs sound. The score is generated from a chord loop, so it carries no third-
party rights. A JSON sidecar lists the exact beat and bar times, which lets the
composition land motion on the beat.

    synth_score.py --duration 32 --mood warm --hits 0.5,30 --whoosh 8,16,24 --out score.wav

Moods: warm (pad + soft plucks), bright (busier plucks), calm (pad, sparse
notes), playful (staccato plucks + light ticks).
Needs only Python 3.9+ (standard library).
"""

from __future__ import annotations

import argparse
from array import array
import json
import math
from pathlib import Path
import random
import wave

RATE = 44100
KEYS = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6,
        "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
PROGRESSIONS = {
    "major": [[0, 4, 7], [7, 11, 14], [9, 12, 16], [5, 9, 12]],   # I  V  vi IV
    "minor": [[0, 3, 7], [8, 12, 15], [3, 7, 10], [10, 14, 17]],  # i  VI III VII
}
MOODS = {
    #           pad   bass  pluck  pluck_step  staccato  ticks
    "warm":    (0.20, 0.16, 0.11, 1.0,        False,    False),
    "bright":  (0.14, 0.18, 0.15, 0.5,        False,    False),
    "calm":    (0.24, 0.10, 0.09, 2.0,        False,    False),
    "playful": (0.11, 0.18, 0.16, 0.5,        True,     True),
}


def freq(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


class Mix:
    def __init__(self, seconds: float) -> None:
        self.n = int(seconds * RATE) + 1
        self.left = array("d", bytes(8 * self.n))
        self.right = array("d", bytes(8 * self.n))

    def add(self, wave_data: list[float], at: float, pan: float = 0.0) -> None:
        """Mix a mono note in at time `at` with pan -1 (left) .. 1 (right)."""
        start = int(at * RATE)
        gl = math.cos((pan + 1) * math.pi / 4) * math.sqrt(2)
        gr = math.sin((pan + 1) * math.pi / 4) * math.sqrt(2)
        left, right = self.left, self.right
        stop = min(self.n, start + len(wave_data))
        for i in range(max(0, start), stop):
            s = wave_data[i - start]
            left[i] += s * gl
            right[i] += s * gr


_cache: dict = {}


def tone(midi: float, seconds: float, partials, attack: float, release: float, tau: float | None) -> list[float]:
    key = (round(midi, 3), round(seconds, 3), tuple(partials), attack, release, tau)
    if key in _cache:
        return _cache[key]
    n = int(seconds * RATE)
    f = freq(midi)
    steps = [2 * math.pi * f * mult / RATE for mult, _ in partials]
    amps = [amp for _, amp in partials]
    a_n, r_n = max(1, int(attack * RATE)), max(1, int(release * RATE))
    decay = math.exp(-1.0 / (tau * RATE)) if tau else 1.0
    out, env_decay = [], 1.0
    for i in range(n):
        s = 0.0
        for step, amp in zip(steps, amps):
            s += amp * math.sin(step * i)
        env = min(1.0, i / a_n) * min(1.0, (n - i) / r_n) * env_decay
        env_decay *= decay
        out.append(s * env)
    _cache[key] = out
    return out


def noise_sweep(seconds: float, rng: random.Random) -> list[float]:
    n = int(seconds * RATE)
    out, y = [], 0.0
    for i in range(n):
        x = rng.uniform(-1, 1)
        pos = i / n
        coeff = 0.02 + 0.35 * math.sin(math.pi * pos) ** 2
        y += coeff * (x - y)
        out.append(y * math.sin(math.pi * pos) ** 1.5)
    return out


def tick(rng: random.Random) -> list[float]:
    n = int(0.03 * RATE)
    prev, out = 0.0, []
    for i in range(n):
        x = rng.uniform(-1, 1)
        out.append((x - prev) * (1 - i / n) ** 3)
        prev = x
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--duration", type=float, required=True, help="seconds; match the picture")
    parser.add_argument("--out", type=Path, required=True, help="output .wav")
    parser.add_argument("--bpm", type=float, default=84.0)
    parser.add_argument("--key", default="C", choices=sorted(KEYS))
    parser.add_argument("--mode", default="major", choices=sorted(PROGRESSIONS))
    parser.add_argument("--mood", default="warm", choices=sorted(MOODS))
    parser.add_argument("--hits", default="", help="comma-separated bell accent times (s)")
    parser.add_argument("--whoosh", default="", help="comma-separated transition times (s)")
    parser.add_argument("--fade-in", type=float, default=1.0)
    parser.add_argument("--fade-out", type=float, default=2.5)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    if args.duration <= 0:
        raise SystemExit("STOP: --duration must be positive")

    rng = random.Random(args.seed)
    pad_amp, bass_amp, pluck_amp, pluck_step, staccato, ticks = MOODS[args.mood]
    beat = 60.0 / args.bpm
    bar = 4 * beat
    root = 48 + KEYS[args.key]
    chords = PROGRESSIONS[args.mode]
    mix = Mix(args.duration + 3.0)
    bars = math.ceil(args.duration / bar)

    pad_partials = ((1, 1.0), (2, 0.35), (3, 0.12))
    pluck_partials = ((1, 1.0), (2, 0.5), (3, 0.22), (4, 0.1))
    bell_partials = ((1, 1.0), (2.0, 0.45), (3.01, 0.22), (4.2, 0.1))

    bar_times = []
    for b in range(bars):
        t0 = b * bar
        bar_times.append(round(t0, 4))
        chord = chords[0] if b == bars - 1 else chords[b % len(chords)]
        for k, interval in enumerate(chord):
            note = tone(root + 12 + interval, bar + 0.9, pad_partials, 0.5, 0.9, None)
            mix.add([s * pad_amp / 1.5 for s in note] if k else [s * pad_amp / 1.3 for s in note],
                    t0, pan=(-0.35, 0.0, 0.35)[k])
        bass_len = beat * (1.0 if staccato else 2.0)
        for half in (0, 2):
            note = tone(root - 12 + chord[0], bass_len, ((1, 1.0), (2, 0.25)), 0.02, 0.15, None)
            mix.add([s * bass_amp for s in note], t0 + half * beat)
        steps = int(4 / pluck_step)
        pattern = [0, 1, 2, 1, 2, 0, 1, 2]
        for j in range(steps):
            at = t0 + j * pluck_step * beat + rng.uniform(-0.004, 0.004)
            interval = chord[pattern[j % len(pattern)]] + (12 if rng.random() < 0.2 else 0)
            length = 0.25 if staccato else 0.9
            note = tone(root + 24 + interval, length, pluck_partials, 0.004, 0.05, 0.28)
            mix.add([s * pluck_amp for s in note], at, pan=rng.uniform(-0.3, 0.3))
        if ticks:
            for j in (1, 3):
                mix.add([s * 0.05 for s in tick(rng)], t0 + j * beat, pan=0.2)

    def parse(text: str) -> list[float]:
        return [float(t) for t in text.split(",") if t.strip()]

    hits, whooshes = parse(args.hits), parse(args.whoosh)
    for t in hits:
        note = tone(root + 36, 2.6, bell_partials, 0.003, 0.3, 1.1)
        mix.add([s * 0.10 for s in note], max(0.0, t), pan=0.15)
    for t in whooshes:
        sweep = noise_sweep(0.9, rng)
        mix.add([s * 0.18 for s in sweep], max(0.0, t - 0.6))

    n = int(args.duration * RATE)
    fade_in, fade_out = int(args.fade_in * RATE), int(args.fade_out * RATE)
    left, right = mix.left, mix.right
    peak, acc = 1e-9, 0.0
    for i in range(n):
        g = min(1.0, i / fade_in if fade_in else 1.0, (n - i) / fade_out if fade_out else 1.0)
        left[i] *= g
        right[i] *= g
        peak = max(peak, abs(left[i]), abs(right[i]))
        acc += left[i] * left[i] + right[i] * right[i]
    rms = math.sqrt(acc / (2 * n)) or 1e-9
    gain = min(10 ** (-18 / 20) / rms, 0.89 / peak)
    pcm = array("h", bytes(4 * n))
    for i in range(n):
        pcm[2 * i] = int(max(-1.0, min(1.0, left[i] * gain)) * 32767)
        pcm[2 * i + 1] = int(max(-1.0, min(1.0, right[i] * gain)) * 32767)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(args.out), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes(pcm.tobytes())

    sidecar = args.out.with_suffix(".json")
    sidecar.write_text(json.dumps({
        "file": args.out.name, "duration_s": round(n / RATE, 3), "bpm": args.bpm,
        "key": args.key, "mode": args.mode, "mood": args.mood, "seed": args.seed,
        "beat_s": round(beat, 4), "bar_s": round(bar, 4), "bar_times": bar_times,
        "beat_times": [round(i * beat, 4) for i in range(int(args.duration / beat) + 1)],
        "hits": hits, "whoosh": whooshes,
        "licence": "original output of synth_score.py; no third-party material",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"score={args.out} duration_s={n / RATE:.3f} bpm={args.bpm} bars={bars} sidecar={sidecar}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SYNTH_SCORE_PY_02261E4A13

test -f "{{SYNC_ROOT}}/skills/code-animation-video/SKILL.md" && echo "code-animation-video installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
