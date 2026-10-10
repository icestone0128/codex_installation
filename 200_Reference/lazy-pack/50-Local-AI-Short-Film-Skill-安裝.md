# 50-Local AI Short Film Skill 安裝

> 2026-10-09 建立。把一套公開的全本地 AI 短片工作流（作者依硬體分成三個 GitHub repo，出處見〈授權〉）包成 Codex／Claude／AntiGravity 三 Agent 共用的 `local-ai-short-film` skill。
> 安裝前一定先量這台電腦的 GPU、VRAM、RAM、硬碟，再決定裝哪一版、能不能跑。skill 本身預設以最高規格（32GB VRAM＋64GB RAM）為參考版本。

## 這個 Item 解決什麼

上游的工作流做得很完整，但直接照它安裝會遇到幾個問題：

- 上游的硬體偵測腳本只能在 Windows 跑，macOS、Linux 一執行就出錯，等於還沒判斷就卡住。
- 上游只說「硬體不夠就不要安裝」，沒有「先把 skill 裝好、之後換到夠力的電腦再跑」的路。
- 上游的 agent 整合只寫 Claude Code（`.claude/skills/`、`CLAUDE.md` 範本），Codex 與 AntiGravity 沒有對應做法。
- 三個版本分在三個 repo，選錯版本要自己重新 clone。

本 Item 安裝兩樣東西：

- **`local-ai-short-film` skill**（寫入 `{{SYNC_ROOT}}/skills/local-ai-short-film`）：一支跨平台的 `local_film_setup.py`（`detect`／`install`／`status`／`record-runtime`／`groq-pick`）、Groq 優先的挑音聽寫 `groq_pick.py`、三 Agent adapter，以及四份改寫過的參考文件（硬體分級、Windows runtime 安裝、做片流程與全域規則接法、授權）。
- **對應版本的上游副本**（由 `install` 從 GitHub clone 到每台機器的 `LOCAL_AI_FILM_HOME`）：上游的程式、文件、模型下載清單、音效與兩份子技能，之後重跑 `install` 會 fast-forward 更新。

skill 放在共用主版本，所以同一套 skill 在每台電腦都直接可用；上游副本、模型與 Python 環境是每台機器自己的，不放雲端硬碟。

## 這個 Item 不解決什麼

| 項目 | 說明 |
| :-- | :-- |
| 在 Mac 或 Linux 上生成影片 | 上游只在 Windows 11＋NVIDIA 驗證過；Mac 沒有 CUDA，只能裝參考副本、寫劇本與鏡表 |
| 自動下載約 150GB 的模型 | 不會自動做。符合需求的 Windows 電腦上，要使用者確認授權、下載量、分頁檔三件事後，Agent 才照上游 `AGENT_SETUP.md` 逐節安裝 |
| 營利用途 | 預設含兩個非商用元件（Qwen-Image 2.1、Breeze TTS 2），營利前要先替換 |
| MiniMax H3 授權排除的地區 | 美國、歐盟、英國、南韓不在 H3 授權範圍內 |
| 9:16 直式短影音 | 這套是 16:9；要直式時上游做法是重新生成，且只在明確要求時規劃 |
| 上游的角色定妝照、參考音、成片 | 上游本來就沒附，要自己做 |

## 前置條件

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}`。
- Python 3.9 以上（只為了跑 `local_film_setup.py`；上游 runtime 另有自己的 Python 需求）。
- Git。沒有的話：Windows `winget install --id Git.Git -e`；macOS `xcode-select --install`。
- 能連 github.com。
- 要在這台跑 runtime 時，另外需要：Windows 11、NVIDIA 顯卡至少 16GB VRAM、記憶體至少 32GB、C 槽可用 250GB 以上（NVMe SSD）。

## 安裝方式（共用步驟）

1. 複製文末「內建 Skill 完整安裝內容」整段腳本執行，把 `video-tool-evaluation` 與 `local-ai-short-film` 寫入 `{{SYNC_ROOT}}/skills/`。
2. 先只看硬體判斷，不寫任何東西：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" detect
   ```

3. 看會選哪一版、裝在哪：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" install --dry-run
   ```

4. 正式安裝（clone 對應版本、寫 `install-state.json`）：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" install
   ```

   Windows 把 `python3` 換成 `py -3`。最後一行固定是 `RESULT mode=<模式> tier=<版本> commit=<短 hash>`。

5. 開新的 Agent 對話或重啟 App，讓 skill 生效。

上游副本預設位置：Windows `C:\AI\local-ai-film`、macOS／Linux `$AGENT_DATA_HOME/local-ai-short-film`（沒有設定 `AGENT_DATA_HOME` 時是 `~/.local/share/agent-tools/local-ai-short-film`）。要放別處就設環境變數 `LOCAL_AI_FILM_HOME` 或加 `--home`。

### 硬體怎麼判斷

| 這台電腦 | 選用版本 | 模式 |
| :-- | :-- | :-- |
| Windows＋NVIDIA，VRAM ≥30GB、RAM ≥60GB | `32gvram-64gram` | runtime 可安裝 |
| Windows＋NVIDIA，VRAM ≥15GB、RAM ≥60GB | `16gvram-64gram` | runtime 可安裝 |
| Windows＋NVIDIA，VRAM ≥15GB、RAM ≥30GB | `16gvram-32gram` | runtime 可安裝 |
| macOS、Linux、沒有 NVIDIA、低於上表，或 C 槽不到 250GB | `32gvram-64gram` | 參考副本，不裝 runtime |

- 32GB 顯卡但記憶體不到 64GB，會落到 `16gvram-32gram`，記憶體規則照它走。
- 硬體不夠時預設裝最高規格的參考副本，方便之後在其他電腦使用；也可以用 `--tier` 指定。指定超過硬體的版本時，只會裝成參考副本。
- 版本代號對應上游的三個 repo，完整名稱見〈整合報告〉。
- 三個版本的程式與模型完全相同，差在 ComfyUI 啟動參數（16GB 版加 `--reserve-vram 1.5`）與使用規則。

### Windows runtime 安裝（只在 `mode=runtime-eligible` 時）

1. Agent 先向使用者確認：授權與地區限制、約 150GB 下載量與所需時間、Windows 分頁檔維持系統管理（系統設定由使用者自己確認）。
2. 照上游副本裡**當下的** `AGENT_SETUP.md` 第 1～5 節逐節安裝與驗證。上游在那份檔案裡鎖定了每個套件、ComfyUI 版本、自訂節點與模型雜湊，本 Item 不重抄，避免過時。
3. 上游 `setup\smoke_test.py` 的輸出存檔，看到 `ALL OK` 後記錄：

   ```bat
   py -3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" record-runtime --smoke-log C:\AI\local-ai-film\smoke.log
   ```

   輸出含 `FAIL` 或沒有 `ALL OK` 時，腳本會拒絕記錄。
4. 把挑配音候選的聽寫換成 Groq 優先（原版另存，隨時可還原）：

   ```bat
   py -3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" groq-pick --enable
   py -3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" groq-pick --status
   ```

   Groq 金鑰放環境變數 `GROQ_API_KEY` 或 `%USERPROFILE%\.codex\secrets\groq_api_key`；沒有金鑰也能跑，只是全部改用本機。要回到上游原版就 `groq-pick --disable`。
5. 跑上游的全本地示範片，由人看過成片，並確認 `out\voice\bv\asr_engine.json` 寫的是 `groq`，再開始做正式的片。

順序、易錯處與常見狀況整理在 skill 的 `references/runtime-install.md`。

## 安裝後的驗證

```bash
python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" status
```

預期：顯示版本、模式、安裝時間、上游副本 commit，以及「上游狀態：已是最新」（或提示上游有新 commit）。

再到 Agent 對話試：「用 `$local-ai-short-film` 檢查這台電腦能不能跑」。Agent 應該先執行 `detect`，依結果說明這台是參考副本還是可以安裝 runtime，不會直接開始下載模型。

## 三 Agent adapter

- 共用步驟：三個 Agent 都執行同一支 `local_film_setup.py`。做片時讀上游副本裡的 `docs/` 與 `agent/skills/` 兩份子技能（`shanshiba-drama` 編劇、`blender-previs` 預演），不另外複製成全域 skill。
- Codex adapter：sandbox 要能寫 `LOCAL_AI_FILM_HOME`、`C:\AI\tools`，並連 github.com 與 api.groq.com；Windows 上長時間 GPU 工作用背景執行，並自己確認 ComfyUI 佇列真的在跑。
- Claude adapter：用 Bash 執行。片的專案根目錄放 `AGENTS.md`（由上游 CLAUDE 範本改寫）與只含 `@AGENTS.md` 的薄 `CLAUDE.md`；子技能用 Read 從上游副本讀，不放進 `.claude/skills/`。
- AntiGravity adapter：用終端機工具執行，同樣讀專案 `AGENTS.md` 與上游副本裡的子技能。
- Fallback：Agent 不能執行 shell 時，使用者自己在終端機跑上面的指令，把輸出貼回對話。
- 驗證：`status` 輸出與 `RESULT` 行。

## 整合報告

### 已讀來源

三個 repo 都在 GitHub 帳號 `mathruffian-dot` 底下：

| 硬體版本 | repo 名稱 | 已讀來源 commit |
| :-- | :-- | :-- |
| 32GB VRAM＋64GB RAM | `shanshiba-workflow-32gvram-64gram` | `c7c706e`（2026-10-07） |
| 16GB VRAM＋64GB RAM | `shanshiba-workflow-16gvram-64gram` | `5f2027e`（2026-10-07） |
| 16GB VRAM＋32GB RAM | `shanshiba-workflow-16gvram-32gram` | `1b2eecc`（2026-10-07） |

三個 repo 逐檔比對過：只有 `README.md`、`docs/hardware.md`、`configs/profile.cmd` 不同（另有幾個模擬測試結果檔），程式、模型清單與流程完全一樣。所以本 Item 用一個 skill 涵蓋三版，由硬體判斷決定 clone 哪一個。

### 採用與改寫

| 上游內容 | 本 Item 怎麼處理 |
| :-- | :-- |
| `AGENT_SETUP.md` 安裝步驟 | 不重抄。skill 只寫關卡、順序與易錯處，實際指令每次讀上游副本當下的版本 |
| `setup/detect_hardware.py`（只能在 Windows 跑） | 用同樣的門檻重寫成跨平台的 `local_film_setup.py detect`，多判斷作業系統、硬碟空間、`nvidia-smi` 與工具是否齊備 |
| 「硬體不夠就不要安裝」 | 改成「參考副本」模式：skill 照裝、副本照 clone、不裝 runtime，換電腦重跑即可 |
| `docs/hardware.md` 三版數字 | 改寫成 `references/hardware-tiers.md` 的比較表 |
| README 的十條經驗與 `docs/02` 流程 | 改寫成 `references/production-flow.md`，加上三個人工關卡與交付前檢查 |
| `THIRD_PARTY_NOTICES.md` | 改寫成 `references/licenses-and-limits.md`，非商用、H3 地區、AI 標示、不得冒充真人四件事放最前面 |
| `agent/CLAUDE.md範本.md` 與 `.claude/skills/` | 改成三 Agent 寫法：片專案用 `AGENTS.md` 主版本＋薄 `CLAUDE.md`；子技能從上游副本讀 |

所有改寫過的文字都用改寫比對腳本對三個 repo 檢查過，沒有任何一段 40 字以上與原文相同。

### 與本套設定既有規則的接法

- **影片工具評估**：共用 `video-tool-evaluation` 的 catalog 新增 `gen-local-ai-film` 一列（route 從 53 個變成 54 個），驗證腳本與範例同步更新。以後規劃任何新影片，都會被要求評估要不要用這條本機生成路線。
- **角色台詞配音**：照上游用 Breeze TTS 2 設計角色聲音、BreezyVoice 念台詞。這屬於全域語音規則中的「聲音設計」，要求做這支片就算明確要求；每個角色的聲音描述要寫明性別與年齡，沒寫先問。
- **真人聲音**：不拿真人錄音當 BreezyVoice 參考音。使用者本人的聲音走全域克隆路線 `voice-reply --breeze-profile <name>`，再把產出的 wav 換進該句台詞；這個替換上游沒驗證過，第一次先拿一鏡試。
- **旁白**：非角色的旁白走 `voice-reply` 一般男女聲路線。
- **語音轉文字**：挑配音候選的聽寫改成 Groq 優先（使用者決定）。`groq-pick --enable` 把上游挑音程式換成本 skill 的 `groq_pick.py`：上游的判斷、腔調比對與挑選全部照用，只有聽寫先送 Groq `whisper-large-v3-turbo`；沒有金鑰、金鑰被拒、一直被限速或網路失敗時，剩下的候選自動改用本機 faster-whisper，實際引擎與失敗原因寫進 `asr_engine.json`。代價是每句 8 個候選都會上傳、會用額度，而且 Groq 模型和上游調校門檻時用的不同。自審與環境音確認仍用本機；要產出正式逐字稿或 SRT 時走全域 STT 路線。
- **生圖**：定妝照、場景、首幀照上游用本機 Qwen 生成，才能和 H3 的參考圖一致；封面、縮圖可走 `image-generator`。上游選配的雲端 OpenAI Image 2.5 只在使用者明確要求時用，金鑰放 `~/.codex/secrets/`。

### 作者電腦的安裝結果（2026-10-09）

作者測試機是 Apple M2、8GB 記憶體、沒有 NVIDIA 顯卡、家目錄剩 24GB。`detect` 列出四個阻擋原因（macOS 沒有 CUDA、找不到 NVIDIA、低於 16GB VRAM＋32GB RAM、硬碟不到 250GB），`install` 依「先以最高規格安裝」裝成參考副本：

```text
RESULT mode=reference tier=32gvram-64gram commit=c7c706e
```

`status` 顯示上游已是最新。runtime 沒有安裝，也沒有試跑任何生成。

另外用模擬硬體測過判斷邏輯：16GB VRAM＋32GB RAM 的 Windows 選中 `16gvram-32gram` 並可安裝 runtime；32GB 顯卡配 48GB 記憶體落到 `16gvram-32gram` 並提示記憶體規則；12GB 顯卡、Linux、C 槽只剩 180GB 都只裝參考副本；16GB 顯卡指定 32GB 版時只裝參考副本並提示改用 `16gvram-64gram`。`record-runtime` 在參考副本模式、smoke 輸出含 `FAIL` 或沒有 `ALL OK` 時都會拒絕記錄。

Groq 優先挑音用一個仿上游結構的假工具資料夾測試：`groq-pick --enable` 後，真的把 macOS 合成的中文音檔送 Groq，兩個候選都聽寫成功，`asr_engine.json` 記錄 `engine=groq`；金鑰錯誤（HTTP 403）與沒有金鑰時都改用本機並記下原因；限速兩次後成功、一直限速（重試 5 次後放棄）、網路斷線都照預期處理；`--disable` 還原原版、重複還原不出錯。真的 Windows runtime 上還沒試過。

## 授權

- `local_film_setup.py` 與 skill 結構：本 LazyPack 作者撰寫。
- skill 的說明文字改寫自 YouTube 頻道「山獅霸的多重宇宙」放在 GitHub 的 shanshiba-workflow 三個 repo（帳號頁 <https://github.com/mathruffian-dot>）。那些文件以姓名標示－非商業性條款釋出（CC BY-NC 4.0，授權連結 <https://creativecommons.org/licenses/by-nc/4.0/>）；本 skill 已改寫、重組並加入三 Agent 與硬體判斷，同樣只限非商業使用。
- 上游程式碼 MIT；模型與第三方工具各有授權，安裝時從官方來源下載，下載者自行同意。重點整理在 skill 的 `references/licenses-and-limits.md`。

## 移除

- skill：把 `{{SYNC_ROOT}}/skills/local-ai-short-film` 移到垃圾桶。
- 上游副本與狀態檔：把 `LOCAL_AI_FILM_HOME`（見〈安裝方式〉的預設位置）移到垃圾桶。
- Windows runtime：照上游 `docs/06_安裝.md` 的資料夾慣例，`C:\AI` 底下的 `H3`、`Voice`、`BreezeTTS`、`BreezyVoice`、`tools` 是 runtime 與模型，要移除時一併處理。

## 踩坑修正

- **上游偵測腳本在 Mac 直接出錯**：它用了只有 Windows 才有的 `ctypes.windll`。改用 `local_film_setup.py detect`，三種作業系統都能跑。
- **既有資料夾不會被覆蓋**：`LOCAL_AI_FILM_HOME` 裡同名資料夾不是這個 repo 的 git clone、origin 不符，或 `git pull --ff-only` 失敗時，腳本印出 `STOP：` 並停下，不強制覆蓋。
- **Groq 回 HTTP 403（Cloudflare 錯誤 1010）**：Python 內建 `urllib` 的預設 User-Agent 會被 Groq 前面的 Cloudflare 擋掉，金鑰正確也一樣。`groq_pick.py` 已自帶 User-Agent。
- **上游更新後 Groq 版被蓋回原版**：重新複製上游 `tools\` 會換回原版挑音程式，重跑 `groq-pick --enable` 即可。
- **macOS 的「可用記憶體」只是估計**：由 `vm_stat` 的 free、inactive、speculative 頁數加總，用來提醒常駐程式佔用，不影響版本判斷。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`video-tool-evaluation`、`local-ai-short-film`。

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
create 60 rows solely for ceremony. Consume the existing approved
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

# ---- local-ai-short-film ----
mkdir -p "{{SYNC_ROOT}}/skills/local-ai-short-film"
# local-ai-short-film/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/SKILL.md" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_SKILL_MD_0E95F5A366'
---
name: local-ai-short-film
description: "觸發：本機 AI 短劇或短片、MiniMax H3、ComfyUI 做影片。先測 VRAM／RAM 再選版本安裝。"
metadata:
  short-description: "先測 VRAM／RAM，再安裝對應版本的本機 AI 短片工作流"
  version: "0.4.0"
  last-updated: "2026-10-10"
---

# 本機 AI 短片工作流

把一套公開的全本地短片工作流（出處見〈授權〉）接進三個 Agent：16:9、1–3 分鐘的 AI 短劇，從劇本、角色定妝照、首幀、台灣腔配音、MiniMax H3 影片、配樂、放大、剪接到自審。影像、聲音、音樂都在本機 GPU 上算，人只在劇本、首幀、成片三關驗收。

上游依硬體分三個 repo，流程相同，只差硬體說明、ComfyUI 啟動參數與 README。本 skill 預設以最高規格（32GB VRAM＋64GB RAM）為參考版本；實際要在哪台跑、跑哪一版，一律先由腳本量硬體再決定。

## 什麼時候用

- 安裝、更新或檢查這套工作流；判斷某台電腦能不能跑、該用哪一版。
- 用這套工作流做一支新的 AI 短劇，或接手既有的片。
- 只想寫劇本與鏡表（不需要顯卡，任何電腦都能做）。

## 什麼時候不要用

- 已經有影片要剪、上字幕、做包裝：用 `video-processing-automation`。
- 動態圖文、網站轉影片、HTML 動畫：用 `video-creation-automation` 或 HyperFrames 系列。
- 要 9:16 直式短影音：這套是 16:9；不自動裁切或改構圖，使用者明確要求才另外規劃。
- 營利用途卻沒換掉非商用元件，或人在 MiniMax H3 授權排除的地區：先看 [references/licenses-and-limits.md](references/licenses-and-limits.md)，不往下做。

## 需要的輸入

- 安裝：不需要。腳本自己量 GPU、VRAM、RAM、硬碟；可選 `--tier` 指定版本。
- 做片：題目或故事前提、角色設定（外觀、年齡、性別、聲音描述）、片長、是否營利、發布地區。

## 安裝（共用步驟）

腳本只用 Python 標準函式庫（3.9 以上），三個 Agent 與三種作業系統共用同一支：

```bash
S="{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py"
python3 "$S" detect                 # 只看硬體與判斷，不寫任何東西
python3 "$S" install --dry-run      # 看會選哪一版、裝在哪
python3 "$S" install                # clone／更新對應版本，寫 install-state.json
python3 "$S" status                 # 看已裝版本、commit、上游有沒有更新
```

Windows 把 `python3` 換成 `py -3`。上游副本與狀態檔放在 `LOCAL_AI_FILM_HOME`，預設 Windows 為 `C:\AI\local-ai-film`、macOS／Linux 為 `$AGENT_DATA_HOME/local-ai-short-film`。它是每台機器可重生的資料，不放 Google Drive。

判斷規則（細節與實測數字見 [references/hardware-tiers.md](references/hardware-tiers.md)）：

| 硬體 | 選用版本 | 模式 |
| :-- | :-- | :-- |
| Windows＋NVIDIA，VRAM ≥30GB、RAM ≥60GB | `32gvram-64gram` | runtime 可安裝 |
| Windows＋NVIDIA，VRAM ≥15GB、RAM ≥60GB | `16gvram-64gram` | runtime 可安裝 |
| Windows＋NVIDIA，VRAM ≥15GB、RAM ≥30GB | `16gvram-32gram` | runtime 可安裝 |
| macOS、Linux、沒有 NVIDIA、低於上表，或硬碟不到 250GB | `32gvram-64gram` | 參考副本：不裝 runtime |

`install` 最後一行固定是 `RESULT mode=<模式> tier=<版本> commit=<短 hash>`。

**runtime 可安裝**時，腳本只準備好上游副本，不自動下載模型。先向使用者確認授權與地區、約 150GB 的下載量、Windows 分頁檔維持系統管理三件事，再照副本裡的 `AGENT_SETUP.md` 逐節安裝；流程與關卡見 [references/runtime-install.md](references/runtime-install.md)。上游 `smoke_test.py` 全部 OK 後，把輸出存檔並執行 `record-runtime --smoke-log <檔案>`，再執行 `groq-pick --enable`，把挑配音候選的聽寫改成 Groq 優先。

**參考副本**時，不嘗試安裝 ComfyUI、模型或語音環境，也不在本機生成影像。這台仍可寫劇本與鏡表；要在這台把鏡頭做出來，改走 `media-asset-kit` 的雲端 H3（`minimax_h3.py run --shot`，按秒計費、先估價再經使用者同意），做法見 production-flow〈沒有 NVIDIA 的電腦〉。之後拿到符合需求的 Windows 電腦再重跑 `install`。

## 做片

進入規劃前先跑 `video-tool-evaluation`，在 `TOOL_EVALUATION.md` 評估 `gen-local-ai-film` 這一列與其他路線。流程、三個人工關卡、專案入口檔的三 Agent 寫法，以及跟全域語音、STT、生圖規則怎麼接，全部在 [references/production-flow.md](references/production-flow.md)。

不可省略的接法：

- 每個角色的 `voice_design` 要寫明性別與年齡；沒寫就先問，不猜。
- 真人的聲音（包括使用者本人）不拿來當 BreezyVoice 參考音；本人聲音走全域克隆路線 `voice-reply --breeze-profile <name>`，再把產出的 wav 換進該句台詞（做法見 production-flow）。
- 非角色的旁白走 `voice-reply` 一般男女聲路線。
- 挑配音候選的聽寫走 Groq 優先（`groq-pick --enable` 安裝），失敗自動改本機 faster-whisper；交付時回報 `asr_engine.json` 記下的實際引擎與 Groq 失敗原因。
- 成片要給完整的 AI 生成標示（片尾工具名單）。

## 停止條件

- `detect` 判定這台是參考副本，卻被要求在本機生成影像、聲音或影片（雲端 H3 是另一條路，要先估價並取得同意）。
- 使用者還沒確認授權與地區、下載量、分頁檔三件事。
- `install` 印出 `STOP：`（目錄被別的東西佔用、`git pull --ff-only` 失敗）；不強制覆蓋。
- 上游 `smoke_test.py` 有任何一步 FAIL；回報那一步，不往下做示範片或正式片。
- 營利用途卻仍用 Qwen-Image 2.1 或 Breeze TTS 2。
- 參考音來源沒有本人同意。

## 驗收

- 安裝：`install` 印出 `RESULT` 行；`status` 顯示同一個 commit；`install-state.json` 記錄硬體、版本、模式。
- runtime：上游 `smoke_test.py` 全部 OK、示範片由人看過，並已執行 `record-runtime`；`groq-pick --status` 顯示 Groq 優先。
- 一支片：三個人工關卡都過、上游自審五遍跑完、片尾有 AI 生成標示，`TOOL_EVALUATION.md` 已通過驗證。

## 三 Agent adapter

- 共用步驟：三個 Agent 都呼叫同一支 `local_film_setup.py`；做片時讀上游副本裡的文件與 `agent/skills/` 兩份子技能（`shanshiba-drama` 編劇、`blender-previs` 預演），不另外複製成全域 skill。
- Codex adapter：sandbox 要能寫 `LOCAL_AI_FILM_HOME`、`C:\AI\tools`，並連到 github.com 與 api.groq.com；Windows 上長時間的 GPU 工作用背景執行並自己確認 ComfyUI `/queue` 在跑。
- Claude adapter：用 Bash 執行；片的專案根目錄放 `AGENTS.md`（由上游 CLAUDE 範本改寫）與只含 `@AGENTS.md` 的薄 `CLAUDE.md`，子技能用 Read 從上游副本讀，不放進 `.claude/skills/`。
- AntiGravity adapter：用終端機工具執行；同樣讀專案 `AGENTS.md` 與上游副本裡的子技能。
- Fallback：Agent 不能跑 shell 時，使用者在終端機自己跑上面四行，把輸出貼回來。
- 驗證：`status` 與 `RESULT` 行，見〈驗收〉。

## 授權

`scripts/local_film_setup.py` 由本 skill 作者撰寫。說明文字的出處是 YouTube 頻道「山獅霸的多重宇宙」，GitHub 帳號 mathruffian-dot（<https://github.com/mathruffian-dot>），取自它的 shanshiba-workflow 三個 repo 的文件。那些文件以姓名標示－非商業性條款釋出（CC BY-NC 4.0，授權連結 <https://creativecommons.org/licenses/by-nc/4.0/>）。本 skill 已改寫、重組，並加上三 Agent adapter 與硬體判斷，因此同樣只限非商業使用。上游程式碼為 MIT；模型與第三方工具各有授權，整理在 [references/licenses-and-limits.md](references/licenses-and-limits.md)。
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_SKILL_MD_0E95F5A366

# local-ai-short-film/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/agents/openai.yaml" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "本機 AI 短片工作流"
  short_description: "先測 VRAM／RAM，再安裝對應版本的本機 AI 短片工作流"
  default_prompt: "用 $local-ai-short-film 檢查這台電腦的 VRAM 與 RAM，安裝對應版本。"
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_AGENTS_OPENAI_YAML_DEB9755D27

# local-ai-short-film/references/hardware-tiers.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/references/hardware-tiers.md")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/references/hardware-tiers.md" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_REFERENCES_HARDWARE_TIERS_MD_829165D3B1'
# 硬體分級與判斷

數字整理自上游三個 repo 的 `docs/hardware.md`（上游在一張 RTX 5090＋96GB 的電腦上實測，再用佔住顯存與記憶體的方式模擬較小的配置）。要看完整表格與原始數據，讀副本裡的 `docs/hardware.md` 與 `setup/16gb_sim/`。

## 三個版本差在哪

三個 repo 的程式、模型清單、流程完全一樣，差別只有三處：

| 差異 | 32gvram-64gram | 16gvram-64gram | 16gvram-32gram |
| :-- | :-- | :-- | :-- |
| `configs/profile.cmd` 的 `COMFY_EXTRA_ARGS` | 空白 | `--reserve-vram 1.5` | `--reserve-vram 1.5` |
| 使用規則 | 照常 | 一次只跑一件 GPU 工作 | 一次一件，且生成時關掉瀏覽器等大程式 |
| `docs/hardware.md` | 原專案實際出片的配置 | 16GB 顯卡模擬結果 | 16GB 顯卡＋32GB 記憶體模擬結果 |

三版用的是同一組模型，上游比對過同 seed 的輸出逐格相同；較小的配置換來的是速度與記憶體餘裕，不是畫質。VAE 解碼當掉時，三版的處理方式相同：把 `--disable-pinned-memory` 與 `--disable-async-offload` 兩個旗標補進 `COMFY_EXTRA_ARGS`。

## 判斷門檻

`local_film_setup.py` 依序比對，取第一個符合的版本：

| 版本 | VRAM | RAM |
| :-- | :-- | :-- |
| `32gvram-64gram` | 30GB 以上 | 60GB 以上 |
| `16gvram-64gram` | 15GB 以上 | 60GB 以上 |
| `16gvram-32gram` | 15GB 以上 | 30GB 以上 |

門檻比標示值略低，是因為 32GB 顯卡回報的容量會少一點。32GB 顯卡配不到 64GB 記憶體，會自然落到 `16gvram-32gram`，記憶體規則照它走。低於 16GB VRAM＋32GB RAM（例如 12GB 顯卡）時，H3 跑不起來。

以下任一項成立就只能當參考副本，不裝 runtime：

- macOS：沒有 CUDA。Apple Silicon 的統一記憶體不算 VRAM，ComfyUI 的 H3 量化、RTX VSR、triton 都要 NVIDIA。
- Linux：上游只在 Windows 11 驗證；工具用 `.cmd` 啟動、路徑寫死 `C:\AI`，要自己改寫，未驗證。
- 找不到 `nvidia-smi`。
- Windows 的 C 槽可用空間不到 250GB（必要模型約 150GB，另加工作檔與分頁檔）。

顯卡不是 RTX 30／40／50 系列時只提醒、不擋：comfy kitchen INT8 注意力與 RTX VSR 在其他卡上沒驗證過。

## 各版本大概要多久

上游在 5090 上量的數字；16GB 卡的真實速度上游沒有實測，只能推估。

| 工作 | 32GB 顯卡 | 16GB 顯卡（5090 模擬） |
| :-- | :-- | :-- |
| 全本地示範片（4 鏡、約 17 秒） | 約 13–14 分鐘 | 約 15 分鐘；真實 16GB 卡推估 30–40 分鐘 |
| H3 每 100 格（DMAD 4 步） | 約 49 秒 | 慢 8–25% |
| 一支約 40 鏡的片，H3 部分 | 約 41 分鐘 | 依上式加成 |
| 首幀審過到成片 | 3–4 小時，大多是 GPU 自己跑 | 更久，可排在夜間 |

## 記憶體餘裕

- 32GB 顯卡：模型幾乎都留在顯卡上，ComfyUI 只多吃約 8GB 系統記憶體，64GB 很寬裕。
- 16GB 顯卡＋64GB：最吃記憶體的 H3 步驟還剩 26GB 左右，寬裕。
- 16GB 顯卡＋32GB：H3 與 FlashVSR 時只剩約 3GB，整台電腦只能做這件事；ComfyUI 會邊跑邊從硬碟讀模型（每鏡讀數十 GB），硬碟一定要 NVMe。角色 LoRA 訓練在這個配置下記憶體幾乎用光。

## 沒有 NVIDIA 顯卡的電腦能做什麼

參考副本模式下，不需要顯卡的部分照樣能做：用上游 `agent/skills/shanshiba-drama` 寫劇本與鏡表、規劃角色設定、讀規則與自審清單、填 `film.json`。生成影像、聲音、影片、放大要搬到符合需求的 Windows 電腦，或改走 `media-asset-kit` 的雲端 H3 與本機 BreezyVoice（見 production-flow〈沒有 NVIDIA 的電腦〉）。
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_REFERENCES_HARDWARE_TIERS_MD_829165D3B1

# local-ai-short-film/references/licenses-and-limits.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/references/licenses-and-limits.md")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/references/licenses-and-limits.md" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_REFERENCES_LICENSES_AND_LIMITS_MD_4C65BA6A30'
# 授權與使用限制

整理自上游 `THIRD_PARTY_NOTICES.md`（上游依各官方頁面查核）。這不是法律意見；條款會變，正式使用前讀副本裡的最新版與各模型官方頁面。上游 repo 不含任何模型權重，權重由安裝流程從各官方來源下載，使用者下載時就要接受各自的授權。

## 先確認的四件事

1. **非商業預設**。下面三個元件只能非商業使用；有廣告、贊助、會員收入或接案就算營利：
   - Qwen-Image 2.1（Qwen Research License）：角色定妝照、LoRA 首幀。
   - Breeze TTS 2（BreezeBlue 研究與非商業授權，自己架設產生的聲音也算）：只用來設計角色參考音。條款也禁止拿它的產出訓練其他模型。
   - YuE2：選配的歌曲模型，CC BY-NC 4.0。
2. **H3 的使用地區**。美國、歐盟、英國、南韓不在 MiniMax H3 的授權範圍內，在那些地區散布、展示 H3 或它生成的內容也一樣。公開影片在那些地區看得到屬於灰色地帶，由使用者自行評估。
3. **AI 生成標示**。MiniMax H3 與 MiniMax Music 3 要求公開內容清楚標示為機器生成；商業產品還要顯著標示模型名稱。
4. **不得冒充真人**。VoxCPM2、Breeze、H3 都禁止未經同意模仿真人的臉或聲音；BreezyVoice 的參考音只能用自己有權利的聲音。

## 營利時怎麼換

| 環節 | 預設（非商用） | 營利時的方向 |
| :-- | :-- | :-- |
| 定妝照與 LoRA 首幀 | Qwen-Image 2.1 | 改用雲端 OpenAI Image 2.5（上游的 `tools/img25.py`），或另向 Qwen 申請商用授權 |
| 首幀（附參考圖） | Qwen-Image-Edit 2511 | 不用換（Apache-2.0） |
| 角色參考音 | Breeze TTS 2 | VoxCPM2 文字聲音設計，或自己有權利的真人錄音 |
| 台詞配音 | BreezyVoice | 不用換（Apache-2.0） |
| 挑音的發音對照 | edge-tts | 自己錄標準音，或只靠聽寫挑；微軟朗讀服務沒有公開授權第三方使用 |
| H3、Music 3 | — | 不用換，但要遵守地區限制、AI 標示與商業標示 |

上游說明替換後的整條流程沒有重新測過，第一次營利用途的片要先小樣本驗證。

## 其他要知道的授權

- MiniMax H3 與 Music 3：可商用，年營收超過 2,000 萬美元要另取書面授權；不得用產出改進其他 AI 模型。DMAD LoRA 與 H3 ControlNet 沿用 H3 授權。
- Apache-2.0：Qwen-Image-Edit 2511、VoxCPM2、BreezyVoice、g2pW、FlashVSR、H3 用的 Qwen3-VL 文字編碼器。
- 授權不明（只附連結、不轉散布）：BS-RoFormer 分軌模型、幾個動作 LoRA。
- ComfyUI 與 FlashVSR 節點是 GPL-3.0；上游 `tools/flashvsr_cli.py` 因為直接 import 它們，該檔也是 GPL-3.0-or-later。nvidia-vfx 是 NVIDIA 專有授權，由使用者自行安裝。
- `sfx/` 的 58 個音效是 Freesound CC0，可商用、免標示。

## 上游 repo 本身

- 程式碼（`*.py`、`*.cmd`、`*.sh`、設定檔）：MIT，著作權人「山獅霸的多重宇宙（mathruffian-dot）」。
- 文件與素材（`*.md`、技能文字、範例圖）：CC BY-NC 4.0，要姓名標示、不得商用，也不得拿去開付費課程或做付費教材。
- 編劇子技能 `shanshiba-drama` 的原型是 POUND0423/AI-drama-pound（MIT）；那個資料夾裡的 `NOTICE.md` 與原授權全文不能刪。
- 用上游程式做出來的影片不受 CC BY-NC 限制，但仍受各模型授權約束。

## 本 skill 的署名

本 skill 的說明文字改寫自上游文件（CC BY-NC 4.0），因此本 skill 的文字同樣只限非商業使用，轉載時保留 `SKILL.md`〈授權〉一節的出處、授權連結與「已改寫」說明。
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_REFERENCES_LICENSES_AND_LIMITS_MD_4C65BA6A30

# local-ai-short-film/references/production-flow.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/references/production-flow.md")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/references/production-flow.md" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_REFERENCES_PRODUCTION_FLOW_MD_88063F63FE'
# 做片流程與全域規則的接法

逐步驟的指令、輸入輸出與耗時在上游副本：`docs/02_端到端流程.md`（流程）、`docs/03_規則與踩坑.md`（規則）、`docs/04_自審清單.md`（自審）、`docs/07_本地角色與首幀.md`（角色與首幀）、`pipeline/template_local/README.md`（範本與 `film.json` 欄位）。本文件只放順序、關卡，以及這套流程怎麼接上三 Agent 與全域規則。

## 開一支新片

1. **規劃關卡**：跑 `video-tool-evaluation`，在片的資料夾建 `TOOL_EVALUATION.md`，評估 `gen-local-ai-film` 與 catalog 其他每一列，通過驗證腳本才往下。
2. **專案入口檔**：把上游 `agent/CLAUDE.md範本.md` 改寫成片專案根目錄的 `AGENTS.md`（三 Agent 共用規則主版本），另放只含一行 `@AGENTS.md` 的 `CLAUDE.md`。範本裡寫死的 `C:\AI\tools` 路徑保留，這是 runtime 的實際位置。
3. **劇本**：讀上游 `agent/skills/shanshiba-drama/SKILL.md` 與它的 references，寫劇本與鏡表。這一步不需要顯卡。子技能寫得比較早，開頭有一段版本說明，與 references 衝突時以那段和 `docs/` 為準（例如影片模型已改成本機 H3、每鏡 4–12 秒）。
4. **✅ 人工關卡 1：劇本**。
5. **填 `film.json`**：複製 `pipeline/template_local/` 成新資料夾，填角色、場景母版、每一鏡。
6. **角色、場景、首幀** → **✅ 人工關卡 2：首幀總覽**（臉與服裝一致、沒有多手多腳、背景沒有字）。
7. **配音、H3** → 抽格檢查換臉、多出人、鏡頭漂移，不合格就換 seed 重拍。
8. **環境音、剪接、配樂、片尾、組裝、自審五遍** → **✅ 人工關卡 3：成片**，一定給人看完整影片。

`make_film.py` 可以分段跑，已存在的產物會跳過，中斷後從斷點接著做。難的片可以在劇本與首幀之間加 Blender 預演，讀上游 `agent/skills/blender-previs/`；它只解決空間與運鏡，不解決對嘴。

## 這套流程的核心經驗（改寫自上游）

- H3 的提示詞由分鏡 JSON 經 `h3_shot.py` 組出官方格式，不手寫。
- 預設只給首幀；多人鏡再加身份參考圖，反而容易多長出一個人。
- DMAD 4 步就是定稿品質；抽到好的就用，改步數重跑畫面會變。
- 每鏡 4–12 秒；超過 12 秒，鏡頭會漂移、模型會自己切鏡。
- 沒台詞的鏡頭要給靜音音軌，否則角色會自己嘴巴動。
- 畫面上的中文一律後製疊上去，H3 寫出來的字是亂碼。
- 低頭、轉身之後臉容易換人：再做一張動作結束時的畫面當尾幀。
- 先做最難的那一鏡，確認沒問題再批次。
- 不合格就重拍到合格，不靠剪掉來躲；給人看的是並排影片，數字只是備註。

## 與全域規則的接法

### 語音

| 用途 | 走哪條路 | 備註 |
| :-- | :-- | :-- |
| 角色台詞 | 上游路線：Breeze TTS 2 依 `voice_design` 設計角色參考音（一次）→ BreezyVoice 念每句台詞並自動挑候選 | 屬於全域規則的「聲音設計」任務，使用者要求做這支片即為明確要求。每個角色的 `voice_design` 要寫明性別與年齡，沒寫先問，不猜 |
| 由真人擔任的角色 | 只用本人同意的聲音；使用者本人走 `voice-reply --breeze-profile <name>`（Breeze Blue 雲端克隆，失敗改本機 VoxCPM2） | 不把真人錄音當 BreezyVoice 的零樣本參考音，也不換成別人的聲音。範本沒有指定外部音檔的欄位：先照常跑 `voices`，再把 `out/voice_picks.json` 裡該句的 `file` 改成 `voice-reply` 產出的 wav（先去掉頭尾靜音），然後跑 `h3`。這個替換上游沒驗證過，第一次先拿一鏡試 |
| 旁白、片頭片尾口播 | `voice-reply` 一般路線，先問男聲或女聲 | 機密文字用 `--engine say` |
| 挑音用的發音對照 | 上游用 edge-tts 的 zh-TW 聲音當對照 | 與全域 Edge-TTS 路線一致；只用來比對，不進成片 |

### 語音轉文字

- **挑配音候選：Groq 優先**（2026-10-09 使用者決定）。`local_film_setup.py groq-pick --enable` 把 `C:\AI\tools\breezyvoice_pick.py` 換成本 skill 的 `groq_pick.py`，原版另存為 `breezyvoice_pick_local.py`。上游的判斷規則、腔調比對、挑選與去靜音都照原版，只有聽寫改送 Groq `whisper-large-v3-turbo`。沒有金鑰、金鑰被拒、一直被限速或網路失敗時，剩下的候選自動改用上游的本機 faster-whisper。實際引擎、各用了幾次與 Groq 失敗原因寫在 `out/voice/bv/asr_engine.json`，交付時要回報。
- 代價：每句 8 個候選都會上傳 Groq，一支 50 句的片約 400 次請求，會用掉額度，免費方案可能要等限速；Groq 的模型和上游調校門檻時用的 `large-v3` 不同，`needs_review` 的句數可能變多或變少。要回到上游原樣就 `groq-pick --disable`。
- 金鑰：環境變數 `GROQ_API_KEY`，或 `~/.codex/secrets/groq_api_key`（Windows 是 `%USERPROFILE%\.codex\secrets\groq_api_key`），不印出、不寫進專案。
- 上游更新後重新複製 `tools\` 時，Groq 版會被原版蓋回去；照做一次 `groq-pick --enable` 即可，`--status` 可以確認目前是哪一版。
- 自審（`review.py`）與環境音確認仍照上游用本機 faster-whisper；這兩步不在這次的決定範圍內。
- 字幕文字來自劇本台詞本身，不需要轉錄。
- 若要從最終音訊產出正式逐字稿或 SRT（例如給別的工作流使用），改走全域 STT 路線：`video-processing-automation/scripts/transcribe_preferred.py`（Groq 優先、faster-whisper 備援），並回報實際引擎。

### 生圖

- 角色定妝照、場景母版、首幀照上游用本機 Qwen 模型生成；這些圖要跟 H3 用的參考圖一致，不換成其他生圖路線。
- 封面、縮圖等不進 H3 的圖，可走全域 `image-generator`。
- 上游的 `img25.py`（雲端 OpenAI Image 2.5）只在使用者明確要求時使用；金鑰放 `~/.codex/secrets/openai_api_key`，執行當下載入成環境變數，不印出、不寫進專案。

### 格式與標示

- 16:9 是這套流程的固定規格。要 9:16 版本時，上游的做法是重新生成，不裁切；而且只在使用者明確要求時規劃。
- 片尾的工具名單要列出用到的模型，並標示 AI 生成（MiniMax H3、MiniMax Music 3 的使用規範要求）。

## 沒有 NVIDIA 的電腦

參考副本的電腦（Mac、一般筆電）不跑本機 runtime，改用 `media-asset-kit`：

| 環節 | 改用 | 注意 |
| :-- | :-- | :-- |
| 劇本、鏡表 | 上游 `shanshiba-drama` 子技能 | 和原流程相同 |
| 角色定妝照、首幀 | Agent 內建生圖（`image-generator`） | 原流程的 Qwen 首幀要 NVIDIA；換生圖路線後同一角色的長相要人工把關 |
| 台詞配音 | `media_kit.py tts`（BreezyVoice，CPU 較慢），或 `voice-reply` | 參考聲音規則同上方〈語音〉 |
| 每一鏡影片 | `minimax_h3.py run --shot <鏡頭 JSON>` | 按秒計費；整支片先 `estimate --count` 給使用者看總價。要構圖準用首幀模式（H3 自己念台詞），要照配音對嘴用參考模式 |
| 2K | `minimax_h3.py regen`（768P→2K） | 取代原流程的 NVIDIA 放大 |
| 音效、拆配樂人聲 | `media_kit.py sfx`、`media_kit.py stems` | 音效庫與原流程同一份 |
| 配樂、剪接、字幕 | `code-animation-video` 的原創配樂、`video-processing-automation` | Music 3 雲端 API 已不開放新用戶 |

`make_film.py` 在這種電腦上不能整支自動跑；一鏡一鏡做好後交給剪接流程。`TOOL_EVALUATION.md` 的 `gen-local-ai-film` 標 `unavailable`，改選 `gen-minimax-h3-cloud`。

## 交付前檢查

- `TOOL_EVALUATION.md` 通過驗證，且 `gen-local-ai-film` 這列寫明實際用了哪幾段。
- 三個人工關卡都有使用者的確認紀錄。
- 上游自審五遍（抽格、聽寫、雜訊、黑畫面與響度、切點）都跑過，結果放在 `review/`。
- 片尾有 AI 生成標示；營利用途已換掉非商用元件。
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_REFERENCES_PRODUCTION_FLOW_MD_88063F63FE

# local-ai-short-film/references/runtime-install.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/references/runtime-install.md")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/references/runtime-install.md" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_REFERENCES_RUNTIME_INSTALL_MD_B353662DF7'
# Windows runtime 安裝

只在 `install` 回報 `mode=runtime-eligible` 時使用。權威步驟是上游副本裡的 `AGENT_SETUP.md`：它鎖定了每個套件、ComfyUI 版本、自訂節點 commit 與模型雜湊，而且上游會持續更新。每次安裝都**讀副本當下的那份**，不要依賴本文件或記憶裡的指令與版本。本文件只記關卡、順序與容易出錯的地方。

## 開始前：三個要使用者親口確認的關卡

1. **授權與地區**：預設只能非商業使用；MiniMax H3 的授權排除美國、歐盟、英國、南韓。營利用途要先換掉非商用元件（見 [licenses-and-limits.md](licenses-and-limits.md)）。
2. **下載量與時間**：必要模型約 150GB，全部有雜湊驗證、可續傳；C 槽需要 250GB 以上可用空間。先告訴使用者大概要多久，再開始。
3. **分頁檔**：Windows 虛擬記憶體維持「系統管理」，不要設成固定的小數字。這是系統設定，請使用者自己確認或修改，Agent 不動。

任何一項沒確認就停。

## 順序（照 AGENT_SETUP.md 的節次）

| 節 | 做什麼 | 怎麼算成功 |
| :-- | :-- | :-- |
| §0 | 硬體確認。已由 `local_film_setup.py detect` 取代（上游的偵測腳本只能在 Windows 跑） | `RESULT mode=runtime-eligible` |
| §1 | 前置軟體：NVIDIA 驅動（要支援上游要求的 CUDA 版本）、Python 3.12、uv、Git、ffmpeg／ffprobe 在 PATH | 照該節的確認指令逐一檢查 |
| §2 | 建資料夾、clone ComfyUI、建四個 Python 環境、複製 `tools\` 到 `C:\AI\tools` | 每個環境的 import 檢查印出預期結果 |
| §3 | 下載模型清單並驗證雜湊，DMAD LoRA 轉檔 | 每份清單印出全部成功，最後 `ALL DOWNLOADS VERIFIED` |
| §4 | 套用該版本的 `configs\profile.cmd`、啟動 ComfyUI、跑 `smoke_test.py` | 每一步 OK，時間落在 `docs\hardware.md` 的範圍 |
| §5 | 跑全本地示範片 `pipeline\demo_local\run_demo.py` | 人看過成片：兩個角色每鏡一致、嘴型跟台詞、字幕正確 |

Python 3.12 是上游清單的相容上限：四份 requirements 是原專案環境的完整凍結結果，換更新的 Python 會裝不起來。BreezyVoice 另需 Python 3.10，由 uv 安裝。

## 一定要照做的地方

- **先做完 §2 再做 §3**。部分模型會寫進 ComfyUI 的 `models\`，先下載的話資料夾已存在，之後 clone ComfyUI 會失敗。
- **ComfyUI 資料夾名稱照上游寫的抄**。很多腳本寫死那個路徑，名稱和實際版本不一致是歷史原因。
- **四份 requirements 都用 `uv pip install --no-deps` 照清單裝**，不要讓 pip／uv 自己重解依賴；pip 下載大檔可能慢到卡住。
- **自訂節點自己的 requirements 不要另外裝**，需要的套件已在主環境清單裡。
- **`profile.cmd` 與 `start_comfy.cmd` 要在同一個 cmd 視窗**，它設的環境變數只在該視窗有效；先 `set PYTHONUTF8=1` 避免中文亂碼。
- Breeze TTS 用的 CUDA 版 torch 跟另外兩個環境不同，是上游刻意的現況，不要「統一」。

## 驗證並記錄

`smoke_test.py` 的完整輸出存成檔案（例如 `C:\AI\local-ai-film\smoke.log`），全部 OK 後執行：

```bat
py -3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" record-runtime --smoke-log C:\AI\local-ai-film\smoke.log
```

有任何一步 FAIL，腳本會拒絕記錄。之後 `status` 會顯示 runtime 已安裝與驗證時間。

## 啟用 Groq 優先挑音

smoke test 先用上游原版跑過，確認 runtime 本身沒問題，再換上 Groq 版：

```bat
py -3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" groq-pick --enable
py -3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" groq-pick --status
```

`--status` 會顯示目前是哪一版，以及找不找得到 Groq 金鑰。找不到時照樣能跑，只是全部改用本機。工具資料夾不在 `C:\AI\tools` 時，設 `AI_TOOLS` 或加 `--tools-dir`。要回到上游原版就 `groq-pick --disable`。這一步在真的 Windows runtime 上還沒驗證過，第一支片先拿幾句台詞試，確認 `asr_engine.json` 寫的是 `groq`。

## 常見狀況

| 症狀 | 處理方向 |
| :-- | :-- |
| 腳本回報 ComfyUI 連不上 | 同一個視窗先 `call` 該版 `profile.cmd`，再啟動 ComfyUI |
| 生成時整台電腦卡住 | 關掉瀏覽器與其他大程式；確認沒有兩件 GPU 工作同時跑 |
| Windows 回報分頁檔太小 | 請使用者把分頁檔改回系統管理或 64GB 以上 |
| VAE 解碼時當掉 | 把 `--disable-pinned-memory` 與 `--disable-async-offload` 補進 `COMFY_EXTRA_ARGS` |
| 下載清單有失敗 | 重跑同一份清單，會續傳；一直失敗就查能不能連 huggingface.co |
| 某個大 wheel 下載極慢 | 用瀏覽器或多連線工具先抓那個 wheel，`uv pip install --no-deps` 單獨裝它，再重跑整份清單 |

其他狀況看 `AGENT_SETUP.md` 文末的常見問題與 `docs\03_規則與踩坑.md` 的 Windows 小坑。

## 更新

重跑 `local_film_setup.py install` 會對上游副本做 `git pull --ff-only`。上游的 `requirements`、`downloads_*.json` 或 `custom_nodes.txt` 有變時，照新版 `AGENT_SETUP.md` 補裝並重跑 `smoke_test.py`；不要只更新程式不更新環境。重新複製 `tools\` 之後，再執行一次 `groq-pick --enable`。
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_REFERENCES_RUNTIME_INSTALL_MD_B353662DF7

# local-ai-short-film/scripts/groq_pick.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/groq_pick.py")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/groq_pick.py" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_SCRIPTS_GROQ_PICK_PY_F3328ADC8F'
"""local-ai-short-film groq-first picker (installed over C:\\AI\\tools\\breezyvoice_pick.py).

Runs the upstream BreezyVoice candidate picker unchanged, except that every
candidate is transcribed by Groq `whisper-large-v3-turbo` first. When Groq has
no key, rejects the key, keeps rate-limiting, or the network fails, the rest of
the run falls back to the upstream local faster-whisper model. The engines that
were actually used, and the Groq failure reason, are written next to picks.json
as asr_engine.json.

Install / remove with:
  py -3 <skill>/scripts/local_film_setup.py groq-pick --enable   (or --disable, --status)
The upstream picker is kept as breezyvoice_pick_local.py and imported from here.
Key: env GROQ_API_KEY, else ~/.codex/secrets/groq_api_key (never printed).
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

MARKER = "local-ai-short-film groq-first picker"
GROQ_URL = "https://api.groq.com/openai/v1/audio/transcriptions"
GROQ_MODEL = "whisper-large-v3-turbo"
MAX_RATE_WAITS = 5


class GroqUnavailable(Exception):
    pass


def load_key() -> str | None:
    key = os.environ.get("GROQ_API_KEY", "").strip()
    if key:
        return key
    path = Path.home() / ".codex" / "secrets" / "groq_api_key"
    try:
        key = path.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    return key or None


def groq_transcribe(audio: str, language: str | None, key: str, opener=urllib.request.urlopen) -> str:
    boundary = uuid.uuid4().hex
    fields = {"model": GROQ_MODEL, "response_format": "json", "temperature": "0"}
    if language:
        fields["language"] = language
    body = bytearray()
    for name, value in fields.items():
        body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n".encode()
    data = Path(audio).read_bytes()
    body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{Path(audio).name}\"\r\n"
             "Content-Type: application/octet-stream\r\n\r\n").encode() + data + f"\r\n--{boundary}--\r\n".encode()
    # Groq sits behind Cloudflare, which answers Python-urllib's default User-Agent with 403 (error 1010).
    request = urllib.request.Request(GROQ_URL, data=bytes(body), method="POST", headers={
        "Authorization": f"Bearer {key}", "Content-Type": f"multipart/form-data; boundary={boundary}",
        "User-Agent": "local-ai-short-film-groq-pick/1.0"})
    waits = 0
    while True:
        try:
            with opener(request, timeout=120) as response:
                return json.loads(response.read().decode("utf-8")).get("text", "")
        except urllib.error.HTTPError as err:
            if err.code == 429 and waits < MAX_RATE_WAITS:
                waits += 1
                delay = min(float(err.headers.get("retry-after") or 10), 60.0)
                print(f"[asr] Groq rate limit, waiting {delay:.0f}s ({waits}/{MAX_RATE_WAITS})", flush=True)
                time.sleep(delay)
                continue
            raise GroqUnavailable(f"HTTP {err.code}") from None
        except (urllib.error.URLError, TimeoutError, OSError) as err:
            raise GroqUnavailable(f"network: {type(err).__name__}") from None


class _Segment:
    def __init__(self, text: str):
        self.text = text


class GroqFirstWhisper:
    """Stands in for faster_whisper.WhisperModel inside the upstream picker."""

    local_class = None          # set to the real WhisperModel before patching
    current = None

    def __init__(self, *args, **kwargs):
        self._local_args = (args, kwargs)
        self._local = None
        self.key = load_key()
        self.reason = None if self.key else "no Groq key (GROQ_API_KEY or ~/.codex/secrets/groq_api_key)"
        self.counts = {"groq": 0, "local": 0}
        GroqFirstWhisper.current = self
        if self.reason:
            print(f"[asr] Groq unavailable: {self.reason}; using local faster-whisper", flush=True)

    def _local_model(self):
        if self._local is None:
            args, kwargs = self._local_args
            self._local = self.local_class(*args, **kwargs)
        return self._local

    def transcribe(self, audio, language=None, **kwargs):
        if self.reason is None:
            try:
                text = groq_transcribe(str(audio), language, self.key)
                self.counts["groq"] += 1
                return [_Segment(text)], None
            except GroqUnavailable as err:
                self.reason = str(err)
                print(f"[asr] Groq failed ({self.reason}); falling back to local faster-whisper", flush=True)
        self.counts["local"] += 1
        return self._local_model().transcribe(audio, language=language, **kwargs)


def write_engine_report(spec_arg: str | None) -> None:
    asr = GroqFirstWhisper.current
    if asr is None or not spec_arg:
        return
    spec_path = Path(spec_arg).resolve()
    try:
        spec = json.loads(spec_path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return
    out = (spec_path.parent / spec.get("out_dir", "bv")).resolve()
    engine = "groq" if asr.counts["local"] == 0 else ("local" if asr.counts["groq"] == 0 else "groq+local")
    report = {"engine": engine, "groq_model": GROQ_MODEL, "counts": asr.counts, "groq_failure": asr.reason,
              "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    if out.is_dir():
        (out / "asr_engine.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[asr] engine={engine} groq={asr.counts['groq']} local={asr.counts['local']}"
          + (f" groq_failure={asr.reason}" if asr.reason else ""), flush=True)


def main() -> None:
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here))
    import breezyvoice_pick_local as upstream  # the original picker, kept by groq-pick --enable

    GroqFirstWhisper.local_class = upstream.WhisperModel
    upstream.WhisperModel = GroqFirstWhisper
    spec_arg = next((a for a in sys.argv[1:] if not a.startswith("--")), None)
    try:
        upstream.main()
    finally:
        write_engine_report(spec_arg)


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_SCRIPTS_GROQ_PICK_PY_F3328ADC8F

# local-ai-short-film/scripts/local_film_setup.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_SCRIPTS_LOCAL_FILM_SETUP_PY_A874581A9E'
#!/usr/bin/env python3
"""Hardware gate and installer for the local AI short-film workflow (local-ai-short-film skill).

Subcommands:
  detect   report OS, NVIDIA GPU/VRAM, RAM, disk and the matching upstream tier
  install  clone or fast-forward the selected tier repo, write install-state.json
  status   show the recorded install state and whether upstream has moved
  record-runtime  mark the runtime as installed after the upstream smoke test passed
  groq-pick       install / remove the Groq-first ASR picker over the upstream one

Standard library only, Python 3.9+, macOS / Linux / Windows.
The runtime itself (ComfyUI, four Python environments, ~150 GB of models) is not
installed here: on an eligible Windows + NVIDIA machine the agent follows the
cloned repo's own AGENT_SETUP.md with the user's confirmation.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SKILL_VERSION = "0.4.0"
OWNER = "mathruffian-dot"
# Highest tier first. Thresholds follow the upstream AGENT_SETUP tier table
# (a "32GB" card reports a little under 32, so the cut-offs sit at 30 / 15 / 60 / 30).
TIERS = [
    {"id": "32gvram-64gram", "min_vram": 30, "min_ram": 60, "label": "32GB VRAM＋64GB RAM（完整版）"},
    {"id": "16gvram-64gram", "min_vram": 15, "min_ram": 60, "label": "16GB VRAM＋64GB RAM"},
    {"id": "16gvram-32gram", "min_vram": 15, "min_ram": 30, "label": "16GB VRAM＋32GB RAM"},
]
TIER_BY_ID = {t["id"]: t for t in TIERS}
HIGHEST = TIERS[0]
RUNTIME_DISK_GB = 250
STATE_FILE = "install-state.json"
GROQ_MARKER = "local-ai-short-film groq-first picker"


def repo_name(tier: dict) -> str:
    return f"shanshiba-workflow-{tier['id']}"


def repo_url(tier: dict) -> str:
    return f"https://github.com/{OWNER}/{repo_name(tier)}.git"


def run(cmd: list[str], timeout: int = 20) -> str | None:
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def default_home() -> Path:
    env = os.environ.get("LOCAL_AI_FILM_HOME")
    if env:
        return Path(env).expanduser()
    if platform.system() == "Windows":
        return Path("C:/AI/local-ai-film")
    data = os.environ.get("AGENT_DATA_HOME") or str(Path.home() / ".local/share/agent-tools")
    return Path(data).expanduser() / "local-ai-short-film"


# ---------------------------------------------------------------- detection

def detect_nvidia() -> dict:
    out = run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version",
               "--format=csv,noheader,nounits"])
    if not out:
        return {}
    best = {}
    for line in out.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 3 or not parts[1].isdigit():
            continue
        gpu = {"vendor": "nvidia", "name": parts[0],
               "vram_gb": round(int(parts[1]) / 1024, 1), "driver": parts[2]}
        if gpu["vram_gb"] > best.get("vram_gb", -1):
            best = gpu
    cuda = run(["nvidia-smi"])
    if best and cuda:
        m = re.search(r"CUDA Version:\s*([\d.]+)", cuda)
        if m:
            best["cuda"] = m.group(1)
    return best


def detect_other_gpu(system: str) -> dict:
    if system == "Darwin":
        chip = run(["sysctl", "-n", "machdep.cpu.brand_string"]) or "Mac"
        kind = "apple-silicon" if chip.startswith("Apple") else "mac-intel"
        return {"vendor": "apple", "name": chip, "vram_gb": 0, "kind": kind,
                "note": "統一記憶體，沒有 CUDA"}
    if system == "Linux":
        out = run(["lspci"]) or ""
        names = [l.split(": ", 1)[-1] for l in out.splitlines() if "VGA" in l or "3D controller" in l]
        if names:
            return {"vendor": "other", "name": "; ".join(names), "vram_gb": 0}
    return {"vendor": "none", "name": "找不到 NVIDIA 顯卡", "vram_gb": 0}


def detect_ram(system: str) -> dict:
    total = avail = None
    if system == "Windows":
        import ctypes

        class Status(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

        status = Status()
        status.dwLength = ctypes.sizeof(Status)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            total, avail = status.ullTotalPhys, status.ullAvailPhys
    elif system == "Darwin":
        memsize = run(["sysctl", "-n", "hw.memsize"])
        total = int(memsize) if memsize and memsize.isdigit() else None
        vm = run(["vm_stat"]) or ""
        page = re.search(r"page size of (\d+) bytes", vm)
        if page:
            pages = 0
            for key in ("Pages free", "Pages inactive", "Pages speculative"):
                m = re.search(key + r":\s+(\d+)", vm)
                pages += int(m.group(1)) if m else 0
            avail = pages * int(page.group(1))
    else:
        try:
            info = Path("/proc/meminfo").read_text()
            total = int(re.search(r"MemTotal:\s+(\d+)", info).group(1)) * 1024
            m = re.search(r"MemAvailable:\s+(\d+)", info)
            avail = int(m.group(1)) * 1024 if m else None
        except (OSError, AttributeError):
            pass
    gib = 2 ** 30
    return {"total_gb": round(total / gib, 1) if total else 0,
            "available_now_gb": round(avail / gib, 1) if avail else None}


def detect_disk(system: str) -> dict:
    target = Path("C:/") if system == "Windows" else Path.home()
    try:
        free = shutil.disk_usage(str(target)).free
    except OSError:
        free = 0
    return {"path": str(target), "free_gb": round(free / 2 ** 30)}


def detect_tools(system: str) -> dict:
    found = {}
    for name in ("git", "ffmpeg", "uv", "nvidia-smi"):
        found[name] = bool(shutil.which(name))
    if system == "Windows":
        found["python3.12"] = run(["py", "-3.12", "--version"]) is not None
    else:
        found["python3.12"] = bool(shutil.which("python3.12"))
    return found


def detect() -> dict:
    system = platform.system()
    gpu = detect_nvidia() or detect_other_gpu(system)
    return {"os": system, "os_detail": platform.platform(), "gpu": gpu,
            "ram": detect_ram(system), "disk": detect_disk(system),
            "tools": detect_tools(system)}


def assumed_hardware(raw: str) -> dict:
    """Test hook: build a hardware report from JSON instead of probing this machine."""
    data = json.loads(raw)
    vram = float(data.get("vram_gb", 0))
    vendor = data.get("gpu_vendor", "nvidia" if vram else "none")
    return {"os": data.get("os", "Windows"), "os_detail": "assumed",
            "gpu": {"vendor": vendor, "name": data.get("gpu_name", "assumed GPU"), "vram_gb": vram},
            "ram": {"total_gb": float(data.get("ram_gb", 0)),
                    "available_now_gb": data.get("ram_available_gb")},
            "disk": {"path": "assumed", "free_gb": int(data.get("disk_free_gb", 0))},
            "tools": data.get("tools", {}), "assumed": True}


# ---------------------------------------------------------------- evaluation

def fits(tier: dict, vram: float, ram: float) -> bool:
    return vram >= tier["min_vram"] and ram >= tier["min_ram"]


def evaluate(hw: dict) -> dict:
    gpu, ram = hw["gpu"], hw["ram"]["total_gb"]
    vram = gpu.get("vram_gb", 0) if gpu.get("vendor") == "nvidia" else 0
    tier = next((t for t in TIERS if fits(t, vram, ram)), None)
    blockers, notes = [], []
    if hw["os"] == "Darwin":
        blockers.append("macOS 沒有 CUDA：ComfyUI＋H3、RTX VSR 等元件只支援 NVIDIA 顯卡")
    elif hw["os"] == "Linux":
        blockers.append("上游只在 Windows 11＋NVIDIA 驗證過；Linux 的腳本路徑與 .cmd 啟動檔要自行改寫，未驗證")
    elif hw["os"] != "Windows":
        blockers.append(f"不支援的作業系統：{hw['os']}")
    if gpu.get("vendor") != "nvidia":
        blockers.append("找不到 NVIDIA 顯卡（nvidia-smi 無回應）")
    if tier is None:
        blockers.append(f"VRAM {vram}GB／RAM {ram}GB，低於最低需求 16GB VRAM＋32GB RAM，H3 跑不動")
    if hw["disk"]["free_gb"] < RUNTIME_DISK_GB:
        blockers.append(f"{hw['disk']['path']} 只剩 {hw['disk']['free_gb']}GB，runtime 需要 {RUNTIME_DISK_GB}GB 以上（模型約 150GB）")
    if vram >= 30 and 30 <= ram < 60:
        notes.append("32GB 顯卡但記憶體不到 64GB：照 16gvram-32gram 的記憶體規則跑（一次一件 GPU 工作、生成時關掉大程式）")
    if gpu.get("vendor") == "nvidia" and not re.search(r"RTX\s*[345]0", gpu.get("name", "")):
        notes.append("顯卡不是 RTX 30／40／50 系列：comfy kitchen INT8 注意力與 RTX VSR 未驗證")
    avail = hw["ram"].get("available_now_gb")
    if avail is not None and ram and ram - avail > 14:
        notes.append(f"常駐程式已佔用約 {ram - avail:.0f}GB；生成影片時請關掉瀏覽器等大程式")
    return {"vram_gb": vram, "ram_gb": ram,
            "recommended_tier": tier["id"] if tier else None,
            "runtime_eligible": not blockers, "blockers": blockers, "notes": notes}


def choose(requested: str, ev: dict) -> tuple[dict, str, list[str]]:
    """Return (tier, mode, extra notes). mode is 'runtime-eligible' or 'reference'."""
    extra = []
    if requested == "auto":
        tier = TIER_BY_ID[ev["recommended_tier"]] if ev["recommended_tier"] else HIGHEST
        if not ev["recommended_tier"]:
            extra.append(f"硬體未達任何版本的需求，依「先以最高規格安裝」安裝 {tier['id']} 參考副本")
    else:
        tier = TIER_BY_ID[requested]
    runnable = ev["runtime_eligible"] and fits(tier, ev["vram_gb"], ev["ram_gb"])
    if ev["runtime_eligible"] and not runnable:
        extra.append(f"指定的 {tier['id']} 超過這台硬體；這台只能當參考副本，要跑請改用 {ev['recommended_tier']}")
    return tier, ("runtime-eligible" if runnable else "reference"), extra


# ---------------------------------------------------------------- output

def print_report(hw: dict, ev: dict) -> None:
    gpu = hw["gpu"]
    print("=== 硬體檢查 ===")
    print(f"作業系統：{hw['os']}（{hw['os_detail']}）")
    gpu_line = f"顯卡：{gpu.get('name')}"
    if gpu.get("vendor") == "nvidia":
        gpu_line += f"，VRAM {gpu['vram_gb']}GB，驅動 {gpu.get('driver', '?')}，CUDA {gpu.get('cuda', '?')}"
    elif gpu.get("note"):
        gpu_line += f"（{gpu['note']}）"
    print(gpu_line)
    avail = hw["ram"].get("available_now_gb")
    print(f"記憶體：{hw['ram']['total_gb']}GB" + (f"（目前可用約 {avail}GB）" if avail is not None else ""))
    print(f"硬碟：{hw['disk']['path']} 可用 {hw['disk']['free_gb']}GB")
    if hw.get("tools"):
        print("工具：" + "、".join(f"{k} {'✓' if v else '✗'}" for k, v in hw["tools"].items()))
    print("=== 判斷 ===")
    tier = TIER_BY_ID.get(ev["recommended_tier"] or "")
    print(f"對應版本：{repo_name(tier) + '（' + tier['label'] + '）' if tier else '無（低於最低需求）'}")
    print(f"能不能在這台跑 runtime：{'可以' if ev['runtime_eligible'] else '不行'}")
    for b in ev["blockers"]:
        print(f"  ✗ {b}")
    for n in ev["notes"]:
        print(f"  ! {n}")


def git(args: list[str], cwd: Path | None = None, timeout: int = 600) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=str(cwd) if cwd else None,
                          capture_output=True, text=True, timeout=timeout)


def fetch_upstream(tier: dict, home: Path) -> dict:
    target = home / repo_name(tier)
    url = repo_url(tier)
    if (target / ".git").is_dir():
        origin = git(["remote", "get-url", "origin"], target).stdout.strip()
        if origin.rstrip("/").removesuffix(".git") != url.removesuffix(".git"):
            raise SystemExit(f"STOP：{target} 的 origin 是 {origin}，不是 {url}；不覆蓋，請先確認這個資料夾")
        pulled = git(["pull", "--ff-only"], target)
        if pulled.returncode != 0:
            raise SystemExit(f"STOP：git pull --ff-only 失敗（本機有改動或分岔），不強制覆蓋：\n{pulled.stderr.strip()}")
        action = "updated"
    elif target.exists() and any(target.iterdir()):
        raise SystemExit(f"STOP：{target} 已存在且不是這個 repo 的 git clone；不覆蓋")
    else:
        home.mkdir(parents=True, exist_ok=True)
        cloned = git(["clone", url, str(target)])
        if cloned.returncode != 0:
            raise SystemExit(f"STOP：git clone 失敗：\n{cloned.stderr.strip()}")
        action = "cloned"
    head = git(["rev-parse", "HEAD"], target).stdout.strip()
    date = git(["log", "-1", "--format=%cI"], target).stdout.strip()
    return {"repo": repo_name(tier), "url": url, "path": str(target),
            "commit": head, "commit_date": date, "action": action}


def next_steps(mode: str, tier: dict, upstream: dict, ev: dict) -> list[str]:
    path = upstream["path"] if upstream else f"<home>/{repo_name(tier)}"
    if mode == "runtime-eligible":
        return [
            "這台可以跑 runtime，但還沒裝。開始前請使用者確認三件事：",
            "  1. 授權：預設只能非商業使用；MiniMax H3 授權排除美國、歐盟、英國、南韓。",
            "  2. 下載量：模型約 150GB，加工作空間要 250GB 以上。",
            "  3. Windows 分頁檔維持「系統管理」（系統設定，請使用者自己確認）。",
            f"確認後照 {path}/AGENT_SETUP.md 第 1～5 節逐步安裝與驗證（以該檔當下內容為準）。",
        ]
    return [
        f"已備妥 {tier['id']} 參考副本：{path}",
        "這台不安裝 runtime（ComfyUI、模型、語音環境）。原因：" + "；".join(ev["blockers"] or ["指定版本超過硬體"]),
        "在符合需求的 Windows＋NVIDIA 電腦上重跑 install，會自動改選對應版本並進入 runtime 安裝。",
        "這台仍可以寫劇本與鏡表（不需要顯卡），寫法見 skill 的 references/production-flow.md。",
    ]


def write_state(home: Path, state: dict) -> Path:
    path = home / STATE_FILE
    history = []
    if path.is_file():
        try:
            old = json.loads(path.read_text(encoding="utf-8"))
            history = old.get("history", [])
        except (OSError, ValueError):
            pass
    history.append({k: state[k] for k in ("installed_at", "selected_tier", "mode")}
                   | {"commit": (state.get("upstream") or {}).get("commit")})
    state["history"] = history[-20:]
    home.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path


# ---------------------------------------------------------------- commands

def cmd_detect(args: argparse.Namespace) -> int:
    hw = assumed_hardware(args.assume_hardware) if args.assume_hardware else detect()
    ev = evaluate(hw)
    if args.json:
        print(json.dumps({"hardware": hw, "evaluation": ev}, ensure_ascii=False, indent=1))
    else:
        print_report(hw, ev)
    return 0


def cmd_install(args: argparse.Namespace) -> int:
    hw = assumed_hardware(args.assume_hardware) if args.assume_hardware else detect()
    ev = evaluate(hw)
    tier, mode, extra = choose(args.tier, ev)
    ev["notes"].extend(extra)
    print_report(hw, ev)
    print("=== 安裝 ===")
    print(f"選用版本：{repo_name(tier)}（{tier['label']}）")
    print(f"模式：{'runtime 可安裝' if mode == 'runtime-eligible' else '參考副本（不裝 runtime）'}")
    print(f"位置：{args.home / repo_name(tier)}")
    if args.dry_run:
        print("DRY_RUN：沒有 clone、沒有寫入")
        for line in next_steps(mode, tier, {}, ev):
            print(line)
        return 0
    if not shutil.which("git"):
        print("STOP：找不到 git。Windows：winget install --id Git.Git -e；macOS：xcode-select --install；裝好後重跑。")
        return 2
    upstream = fetch_upstream(tier, args.home)
    state = {"skill": "local-ai-short-film", "skill_version": SKILL_VERSION,
             "installed_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
             "selected_tier": tier["id"], "mode": mode, "runtime_installed": False,
             "hardware": hw, "evaluation": ev, "upstream": upstream}
    path = write_state(args.home, state)
    print(f"上游：{upstream['action']} {upstream['repo']} @ {upstream['commit'][:7]}（{upstream['commit_date']}）")
    print(f"狀態檔：{path}")
    print("=== 下一步 ===")
    for line in next_steps(mode, tier, upstream, ev):
        print(line)
    print(f"RESULT mode={mode} tier={tier['id']} commit={upstream['commit'][:7]}")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    path = args.home / STATE_FILE
    if not path.is_file():
        print(f"尚未安裝：找不到 {path}。先跑 install。")
        return 1
    state = json.loads(path.read_text(encoding="utf-8"))
    up = state.get("upstream") or {}
    print(f"版本：{state['selected_tier']}  模式：{state['mode']}  安裝時間：{state['installed_at']}")
    print(f"runtime 已安裝：{'是' if state.get('runtime_installed') else '否'}"
          + (f"  挑音聽寫：{'Groq 優先' if state.get('groq_pick') == 'enabled' else '上游原版'}" if state.get("groq_pick") else ""))
    local = git(["rev-parse", "HEAD"], Path(up["path"])).stdout.strip() if Path(up.get("path", "")).is_dir() else ""
    print(f"上游副本：{up.get('path')}  本機 commit {local[:7] or '（資料夾不見了）'}")
    remote = run(["git", "ls-remote", up.get("url", ""), "HEAD"], timeout=30)
    if remote:
        head = remote.split()[0]
        print("上游狀態：" + ("已是最新" if head == local else f"上游有新 commit {head[:7]}，重跑 install 會 fast-forward"))
    else:
        print("上游狀態：查不到（離線或網路受限）")
    return 0


def cmd_record_runtime(args: argparse.Namespace) -> int:
    path = args.home / STATE_FILE
    if not path.is_file():
        print(f"STOP：找不到 {path}，先跑 install。")
        return 1
    state = json.loads(path.read_text(encoding="utf-8"))
    if state.get("mode") != "runtime-eligible":
        print(f"STOP：目前模式是 {state.get('mode')}，這台不是 runtime 可安裝的版本，不記錄。")
        return 2
    log = Path(args.smoke_log)
    text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    # upstream smoke_test.py ends with "ALL OK", or prints FAIL lines and "FAILED: [...]"
    if "ALL OK" not in text or re.search(r"\bFAIL", text):
        print(f"STOP：{log} 沒有 ALL OK 或含 FAIL；smoke_test 全部 OK 才能記錄。")
        return 2
    state.update(runtime_installed=True, smoke_log=str(log),
                 runtime_verified_at=dt.datetime.now().astimezone().isoformat(timespec="seconds"))
    path.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"已記錄 runtime 安裝完成：{path}")
    return 0


def default_tools_dir() -> Path:
    return Path(os.environ.get("AI_TOOLS") or "C:/AI/tools")


def set_state_field(home: Path, **fields) -> None:
    path = home / STATE_FILE
    if not path.is_file():
        return
    state = json.loads(path.read_text(encoding="utf-8"))
    state.update(fields)
    path.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def groq_key_present() -> bool:
    if os.environ.get("GROQ_API_KEY", "").strip():
        return True
    key = Path.home() / ".codex" / "secrets" / "groq_api_key"
    return key.is_file() and key.stat().st_size > 0


def cmd_groq_pick(args: argparse.Namespace) -> int:
    tools = args.tools_dir
    target, original = tools / "breezyvoice_pick.py", tools / "breezyvoice_pick_local.py"
    ours = Path(__file__).resolve().parent / "groq_pick.py"
    if not target.is_file():
        print(f"STOP：找不到 {target}。runtime 還沒裝好（或 AI_TOOLS 指錯），先照 AGENT_SETUP.md 裝完。")
        return 2
    installed = GROQ_MARKER in target.read_text(encoding="utf-8", errors="replace")
    key = "有" if groq_key_present() else "沒有（會全部改用本機 faster-whisper）"
    if args.action == "status":
        print(f"挑音聽寫：{'Groq 優先' if installed else '上游原版（本機 faster-whisper）'}；Groq 金鑰：{key}")
        return 0
    if args.action == "enable":
        if not installed:
            if "WhisperModel" not in target.read_text(encoding="utf-8", errors="replace"):
                print(f"STOP：{target} 不像上游的挑音程式，不覆蓋。")
                return 2
            shutil.copy2(target, original)
        elif not original.is_file():
            print(f"STOP：{target} 已是 Groq 版，但找不到原版 {original.name}；請重新複製上游 tools 後再啟用。")
            return 2
        shutil.copy2(ours, target)
        set_state_field(args.home, groq_pick="enabled")
        print(f"已啟用 Groq 優先挑音：{target}（原版保留為 {original.name}）。Groq 金鑰：{key}")
        return 0
    if not installed:
        print("挑音聽寫本來就是上游原版，不用還原。")
        set_state_field(args.home, groq_pick="disabled")
        return 0
    if not original.is_file():
        print(f"STOP：找不到原版 {original}，無法還原；請重新複製上游 tools。")
        return 2
    shutil.move(str(original), str(target))
    set_state_field(args.home, groq_pick="disabled")
    print(f"已還原上游挑音程式：{target}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("detect", "install", "status", "record-runtime", "groq-pick"):
        p = sub.add_parser(name)
        p.add_argument("--home", type=Path, default=default_home(),
                       help="where tier repos and install-state.json live (env LOCAL_AI_FILM_HOME)")
        if name in ("detect", "install"):
            p.add_argument("--assume-hardware", metavar="JSON",
                           help="test only: use this hardware instead of probing, e.g. "
                                '\'{"os":"Windows","vram_gb":16,"ram_gb":32,"disk_free_gb":400}\'')
        if name == "detect":
            p.add_argument("--json", action="store_true")
        if name == "install":
            p.add_argument("--tier", default="auto", choices=["auto", *TIER_BY_ID])
            p.add_argument("--dry-run", action="store_true")
        if name == "groq-pick":
            mode = p.add_mutually_exclusive_group(required=True)
            mode.add_argument("--enable", dest="action", action="store_const", const="enable")
            mode.add_argument("--disable", dest="action", action="store_const", const="disable")
            mode.add_argument("--status", dest="action", action="store_const", const="status")
            p.add_argument("--tools-dir", type=Path, default=default_tools_dir(),
                           help="runtime tools folder (env AI_TOOLS, default C:\\AI\\tools)")
        if name == "record-runtime":
            p.add_argument("--smoke-log", required=True, help="saved output of the upstream smoke_test.py run")
    args = parser.parse_args(argv)
    commands = {"detect": cmd_detect, "install": cmd_install, "status": cmd_status,
                "record-runtime": cmd_record_runtime, "groq-pick": cmd_groq_pick}
    return commands[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_SCRIPTS_LOCAL_FILM_SETUP_PY_A874581A9E
chmod +x "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py"

test -f "{{SYNC_ROOT}}/skills/local-ai-short-film/SKILL.md" && echo "local-ai-short-film installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
