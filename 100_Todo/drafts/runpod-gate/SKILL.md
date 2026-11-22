---
name: local-ai-short-film
description: "觸發：AI 短劇或短片、MiniMax H3、ComfyUI、用 Colab 跑 H3。先測 VRAM／RAM 再選本機或 Colab 版。"
metadata:
  short-description: "先測 VRAM／RAM，再安裝對應的本機版或 Google Colab 雲端版 AI 短片工作流"
  version: "0.17.0"
  last-updated: "2026-11-22"
---

# AI 短片工作流（本機或 Google Colab）

把一套公開的 AI 短片工作流（出處見〈授權〉）接進三個 Agent：16:9、1–3 分鐘的 AI 短劇，從劇本、角色定妝照、首幀、角色台詞、MiniMax H3 影片、配樂、放大、剪接到自審。人只在劇本、首幀、成片三關驗收。

上游依硬體分四個 repo，流程相同：三個本機版只差硬體說明、ComfyUI 啟動參數與 README；第四個 Colab 版給電腦跑不動 H3 的人，把 H3（或整條流程）送到向 Google Colab 租的 G4 顯卡上算。實際要在哪台跑、跑哪一版，一律先由腳本量硬體再決定。

## 什麼時候用

- 安裝、更新或檢查這套工作流；判斷某台電腦能不能跑、該用本機版還是 Colab 版。
- 用這套工作流做一支新的 AI 短劇，或接手既有的片；包括在 Colab 開機、批次跑 H3、全雲端做片。
- 只想寫劇本與鏡表（不需要顯卡，任何電腦都能做）。

## 什麼時候不要用

- 已經有影片要剪、上字幕、做包裝：用 `video-processing-automation`。
- 動態圖文、網站轉影片、HTML 動畫：用 `video-creation-automation` 或 HyperFrames 系列。
- 要 9:16 直式短影音：這套是 16:9；不自動裁切或改構圖，使用者明確要求才另外規劃。
- 只要幾個 H3 鏡頭、不想管 Colab：用 `media-asset-kit` 的 MiniMax 雲端 API（按秒計費）。
- 兩位人物各唱一首互嗆的饒舌對決：用 `rap-battle`。
- 營利用途卻沒換掉非商用元件，或人在 MiniMax H3 授權排除的地區：先看 [references/licenses-and-limits.md](references/licenses-and-limits.md)，不往下做。

## 需要的輸入

- 安裝：不需要。腳本自己量 GPU、VRAM、RAM、硬碟；可選 `--tier` 指定版本。
- Colab：Google AI 方案（AI Pro 每月約 200 個 Colab 運算單元）或 Colab 隨用隨付單元，以及使用者本人登入一次 Colab CLI。
- 做片：題目或故事前提、角色設定（外觀、年齡、性別、聲音描述）、片長、是否營利、發布地區；台詞路線預設由有沒有工具決定（見下方〈不可省略的接法〉），使用者只在工具無法使用的情況下選擇；改走 `voice-reply` 時才問每個說話角色要男聲或女聲。

## 安裝（共用步驟）

腳本只用 Python 標準函式庫（3.9 以上），三個 Agent 與三種作業系統共用同一支：

```bash
S="{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py"
python3 "$S" detect                 # 只看硬體與判斷，不寫任何東西
python3 "$S" install --dry-run      # 看會選哪一版、裝在哪
python3 "$S" install                # clone／更新對應版本；Colab 版另外裝 Colab CLI
python3 "$S" status                 # 已裝版本、commit、上游有沒有更新、Colab 登入狀態
```

Windows 把 `python3` 換成 `py -3`。上游副本與狀態檔放在 `LOCAL_AI_FILM_HOME`，預設 Windows 為 `C:\AI\local-ai-film`、macOS／Linux 為 `$AGENT_DATA_HOME/local-ai-short-film`。它是每台機器可重生的資料，不放 Google Drive。

判斷規則（細節與實測數字見 [references/hardware-tiers.md](references/hardware-tiers.md)）：

| 硬體 | 選用版本 | 模式 |
| :-- | :-- | :-- |
| Windows＋NVIDIA，VRAM ≥30GB、RAM ≥60GB | `32gvram-64gram` | runtime 可安裝 |
| Windows＋NVIDIA，VRAM ≥15GB、RAM ≥60GB | `16gvram-64gram` | runtime 可安裝 |
| Windows＋NVIDIA，VRAM ≥15GB、RAM ≥30GB | `16gvram-32gram` | runtime 可安裝 |
| macOS、Linux、沒有 NVIDIA、低於上表，或硬碟不到 250GB | `colab` | Colab 雲端 |

`install` 最後一行固定是 `RESULT mode=<模式> tier=<版本> commit=<短 hash>`；有裝 Colab CLI 時另外帶 `cli=ok|missing login=yes|no`。只想要一份參考副本（不裝 Colab CLI）時，用 `install --tier 32gvram-64gram`，模式會是 `reference`。四個版本的副本都附同一份 `cloud/`；本機版要本機＋雲端一起跑 H3 時，加 `--colab-cli` 補裝 CLI。

**runtime 可安裝**時，腳本只準備好上游副本，不自動下載模型。先向使用者確認授權與地區、約 150GB 的下載量、Windows 分頁檔維持系統管理三件事，再照副本裡的 `AGENT_SETUP.md` 逐節安裝；流程與關卡見 [references/runtime-install.md](references/runtime-install.md)。上游 `smoke_test.py` 全部 OK 後，把輸出存檔並執行 `record-runtime --smoke-log <檔案>`，再執行 `groq-pick --enable`，把 BreezyVoice 備案挑候選的聽寫改成 Groq 優先（H3 自念、Ming 與 `voice-reply` 都不經這一步）。

**Colab 雲端**時，`install` clone Colab 版副本，並用 `uv tool install -U google-colab-cli` 裝 Google 官方的 Colab CLI（Windows 會再套上游的啟動修補）。本機不裝 ComfyUI、模型或語音環境；雲端機器上的環境由上游腳本在開機後自己裝。接著：

1. 使用者本人在終端機執行 `colab usage` 登入：它只印出授權網址、不會自己開瀏覽器，把網址貼到瀏覽器、選有方案的帳號、按允許，再貼回授權碼；Agent 不經手授權碼。
2. `python3 "$S" colab check`：看 CLI 與剩餘單元，不花單元。0 單元就先別開機，原因見 colab-cloud.md〈常見狀況〉。
3. 第一次要開機前，把 [references/colab-cloud.md](references/colab-cloud.md)〈授權地區〉講給使用者聽；使用者同意才執行 `colab-ack --accept-h3-region-risk`。
4. 之後每個會開機或讓機器繼續開著的動作（`start`、`batch`、`smoke`、`film`、`keepalive`、`hybrid`），腳本先印出預估花費並停下；把花費告訴使用者、取得同意，同一行加 `--yes` 再跑。`check`、`status`、`stop`，以及只等雲端跑完再下載的 `pull`、`batch-pull`、只刪檔的 `forget` 不另外問花費（`stop` 遇到還沒拿回 `out/` 的片或還沒拿回的 batch 會先擋）。`start`、`full-setup`、`smoke`、`batch`、`film` 開跑前會先查一次雲端：上一次被中斷的安裝或 smoke 還在跑就等它跑完，安裝有步驟失敗就停下，細節見 `references/colab-cloud.md`〈三種跑法〉。子指令前面只能放完整的 `--name 名稱`（或 `--name=名稱`）：上游接受 `--na` 這類縮寫，縮寫會讓腳本看錯子指令、繞過花費關卡，所以其他寫法一律停下。`--name` 只能寫一次；會開機或讓機器開著的指令，名稱只能用文字、數字與 `_` `-` `.`，而且不能用 `-` 或 `.` 開頭（`hybrid` 看 `COLAB_NAME`），腳本印出的下一步指令才能照貼。用完一律 `colab stop`（`hybrid` 照它列出的機器關，開跑前就開著、上游沒用的同名機器不要關）。

三種跑法（只把 H3 送雲端、全雲端、本機＋雲端一起跑）、花費、閒置收回與限制，全部在 [references/colab-cloud.md](references/colab-cloud.md)。Colab 開不到 G4 時，可以改用使用者自己儲值的 RunPod 只跑 H3（`runpod` 子指令，花真錢、按小時計費），準備與關卡見同檔〈Colab 開不到 G4 時：RunPod〉。

## 做片

進入規劃前先跑 `video-tool-evaluation`，在 `TOOL_EVALUATION.md` 評估 `gen-local-ai-film`、`gen-colab-ai-film` 與其他每一列。流程、三個人工關卡、專案入口檔的三 Agent 寫法，以及跟全域語音、STT、生圖規則怎麼接，全部在 [references/production-flow.md](references/production-flow.md)；已拍好的鏡頭要換角色或換頭時，看同檔〈選用：替換已拍好鏡頭裡的角色〉（只限本機 runtime，LoRA 下載前先問）；只有一兩個字念錯看〈選用：只換念錯的字〉；重抽修不好的壞鏡看〈選用：最後手段修壞鏡〉，每次都要使用者同意費用與上傳。

不可省略的接法：

- 角色台詞整支片照上游的軟體預設（2026-10-31 起）：上游路線和 `voice-reply` 路線不在同一支片混用（上游自己把念錯的單句改成 `fixed` 不算混用）。有工具（Colab，或裝好上游 runtime 的 NVIDIA 電腦）時：H3 拿角色參考音自念（`voice_mode` 預設 `h3_ref`）；抽 2–3 次仍念錯的句子，修法依序（2026-11-15 定案）：只錯一兩個字先換字（`vc_swap.py`）；不行就改單句 `fixed` 固定音軌，先請人錄那一句（限角色參考音本來就是那個人的錄音、本人同意也錄得到；錄好的音檔手動整筆寫進 `voice_picks.json` 再重拍那一鏡），沒人能錄才用 Ming-3.0-TTS（原專案 10-29 起的固定音軌預設），用不了 Ming 時退到 BreezyVoice（上游 `voices`）。條件與 Colab 上的差異見 production-flow〈語音〉。參考音照上游：全部台詞都是 `h3_ref` 時跑 `voices`，用 Breeze TTS 2 設計（非商用授權），或改用本人同意、自己有權利的錄音（放成 `out/voice/ref_<角色>.wav`，錄音內容要和 `film.json` 該角色的 `voice_sample` 一字不差，上游會跳過已存在的檔）。工具無法使用時，才改走 `voice-reply` 與真人克隆路線：完全沒有工具、走雲端 H3 參考模式時，需要的角色聲音改用 `voice-reply` 產生（每個角色先問男聲或女聲），要克隆的聲音走 `voice-reply --breeze-profile`（克隆順序見 `knowledge/聲音生成路由.md`）；整支片改 `fixed` 時不需要參考音。工具無法使用包括：完全沒有 Colab 或 NVIDIA（走 production-flow〈不用 Colab〉）、沒有本機 runtime 且使用者不接受 H3 在 Colab 的授權地區風險，或念錯的句子 Ming、BreezyVoice 都救不回來、也沒人能錄，且使用者同意整支片改走（整支片 `voice_mode` 設成 `fixed`，刪掉已拍好的有台詞鏡頭重拍，經 `scripts/film_voice_reply.py make`、`check` 走 `voice-reply`）。走 `film_voice_reply.py` 時後續 stage 明列且不含 `voices`；語音敏感 stage 會重新檢查模式、報告與 runtime，舊報告不能放行。全片只用一個引擎（由真人擔任的角色除外），交付寫實際引擎。詳見 production-flow〈語音〉。
- 每個角色的 `voice_design` 要寫明性別與年齡；沒寫就先問，不猜。
- 由真人擔任的角色：有工具照上游時，那個人的錄音要有本人同意、自己有權利，才能當角色參考音（上游的規則）。工具無法使用、整支片改走 `voice-reply` 時，由真人擔任的角色在 `film_voice_reply.py make` 加 `--profile 角色=<name>`，經全域克隆路線 `voice-reply --breeze-profile <name>` 念那個角色的台詞，不用先跑 `voices`：使用者指名要那個人的聲音才用，台詞先給本人看過；這個角色自己用一個克隆引擎（克隆順序見 `knowledge/聲音生成路由.md`；這台電腦沒打開 GPU 引擎時就是 Breeze Blue 雲端），失敗就停下，使用者同意後才加 `--local-clone` 整個角色改本機 VoxCPM2，兩條都不通就停，不換成別人的聲音；片尾名單要標示 AI 克隆聲音。做法見 production-flow〈工具無法使用時：voice-reply 固定音軌〉第 4 點。
- 非角色的旁白走 `voice-reply --use narration` 旁白路線。
- 走到 BreezyVoice 備案時，本機挑配音候選的聽寫走 Groq 優先（`groq-pick --enable` 安裝），失敗自動改本機 faster-whisper；全雲端時在雲端機器上用 faster-whisper，不把金鑰傳上去。交付時回報實際引擎。
- Colab 上的片子資料夾必須放在上游副本裡；每個人工關卡與交付時，把成片與審查結果複製到使用者的專案，不只留在副本。
- 成片要給完整的 AI 生成標示（片尾工具名單）。

## 停止條件

- 判定這台跑不動本機 runtime，卻被要求在本機生成影像、聲音或影片。
- 本機 runtime：使用者還沒確認授權與地區、下載量、分頁檔三件事。
- Colab：還沒登入（腳本會停）；使用者還沒親口接受 H3 授權地區風險（沒有 `colab-ack` 紀錄，腳本會停）；這次的花費還沒取得同意（沒有 `--yes`，腳本會停）。不替使用者決定這三件事。
- 在 Mac 或小顯卡電腦上直接執行上游 `make_film.py`：它會自己把 H3 送到 Colab、繞過花費關卡；一律改用 `colab film`。
- `install` 印出 `STOP：`（目錄被別的東西佔用、`git pull --ff-only` 失敗）；不強制覆蓋。
- 上游 `smoke_test.py`（本機或 `colab smoke`）有任何一步 FAIL；回報那一步，不往下做示範片或正式片。
- 營利用途卻仍用 Qwen-Image 2.1 或 Breeze TTS 2。
- 台詞走 `voice-reply` 時，`film_voice_reply.py check` 沒有印出 `ok=yes`、實際 runtime 的 EDL 算法未知或報告已過期，就不跑語音敏感 stage。檢查辨識已知連續修剪與 24fps 對齊算法，時間軸仍以預計 H3 長度估算，不宣稱已驗證實際生成片段。
- 克隆角色的 Breeze Blue 停下後，使用者還沒選要自己領額度重跑，還是加 `--local-clone` 改本機（MacBook Air CPU 一句約 18 分鐘）。
- 參考音來源沒有本人同意。
- 換角色／換頭：新角色或原片沒有使用權利，或使用者還沒同意下載約 390MB 的 LoRA。
- 用 Gemini Omni 修壞鏡：使用者還沒同意這次的費用與上傳。
- RunPod：上一次 `start`／`batch` 沒有正常結束而上游還記著一台機器（先 `runpod status`、`runpod stop`）；金鑰不在 `~/.codex/secrets/runpod_api_key`（或權限不是 600）；使用者還沒親口接受 RunPod 的授權地區風險（沒有 `runpod-ack` 紀錄）；這次的金額還沒取得同意（沒有 `--yes`）；`batch` 沒寫明 `--stop-after` 或 `--keep-running`。註冊、儲值與建金鑰一律由使用者自己做。
- 用 `vc_swap.py` 換字：使用者還沒同意第一次自動下載的 MMS_FA 與 `large-v3`，或片子要營利。

## 驗收

- 安裝：`install` 印出 `RESULT` 行；`status` 顯示同一個 commit；`install-state.json` 記錄硬體、版本、模式。
- 本機 runtime：上游 `smoke_test.py` 全部 OK、示範片由人看過，並已執行 `record-runtime`；`groq-pick --status` 顯示 Groq 優先（實際用到時看 `asr_engine.json`）。
- Colab：`RESULT` 帶 `cli=ok`；使用者登入後 `colab check` 印出剩餘單元；第一次開機後 `colab smoke --yes` 的結果下載到副本的 `setup/smoke_out_colab/`、每一步 OK（Linux 跳過 RTX VSR 是預期），用完 `colab stop` 並回報剩餘單元。
- 一支片：三個人工關卡都過、上游自審五遍跑完、片尾有 AI 生成標示，`TOOL_EVALUATION.md` 已通過驗證；公開前已逐項查過授權並記下日期（production-flow〈審片與發布前的補充〉）。台詞走 `voice-reply` 時，`film_voice_reply.py check` 印出 `RESULT … ok=yes`，片尾名單寫的是它回報的實際引擎，有克隆角色時另列 AI 克隆聲音。
- 選用讀本試映：已有核准首幀與通過檢查的 `voice-reply` 音檔時，可用 `scripts/table_read.py` 本機輸出 16:9 MP4，先確認節奏與預計總長。它不合成聲音、不呼叫 H3，也不取代成片驗收；用法見 production-flow。
- 維護回歸：`python3 -m unittest discover -s <skill>/tests -v`，離線驗證舊報告／模式覆寫、runtime 未知、兩種修剪與檔案異動拒絕，不產生真實 TTS。

## 三 Agent adapter

- 共用步驟：三個 Agent 都呼叫同一支 `local_film_setup.py`；Colab 一律經它的 `colab` 子指令（自動挑 Python 3.12 以上執行上游腳本，並加上登入、授權地區與花費三道關卡）；台詞走 `voice-reply` 時都呼叫同一支 `film_voice_reply.py`。做片時讀上游副本裡的文件與 `agent/skills/` 兩份子技能（`shanshiba-drama` 編劇、`blender-previs` 預演），不另外複製成全域 skill。
- Codex adapter：sandbox 要能寫 `LOCAL_AI_FILM_HOME`、`C:\AI\tools`、`~/.config/colab-cli`，以及 uv 安裝 Colab CLI 會用到的 `~/.local/share/uv`、`~/.local/bin`、`~/.cache/uv`（Windows 是 `%APPDATA%\uv`、`%LOCALAPPDATA%\uv`、`%USERPROFILE%\.local\bin`），並連到 github.com、api.groq.com、pypi.org 與 Colab（`colab.research.google.com`、`*.googleapis.com`）；用 RunPod 時另要能讀 `~/.codex/secrets/runpod_api_key`、寫 `~/.ssh` 與家目錄的 `.shanshiba_runpod.json`，連到 `rest.runpod.io`、`api.runpod.io` 與租到的機器（ssh）；長時間的 GPU、Colab 或 RunPod 工作用背景執行，自己確認進度。
- Claude adapter：用 Bash 執行；`colab start`、`smoke`、`batch`、`film`、`pull`、`batch-pull` 會跑十分鐘以上，`runpod start`、`batch` 也要好幾分鐘，都用背景執行並等完成通知（RunPod 被逾時砍掉時機器照樣開著扣錢，先 `runpod status`、`runpod stop`）。片的專案根目錄放 `AGENTS.md`（由上游 CLAUDE 範本改寫）與只含 `@AGENTS.md` 的薄 `CLAUDE.md`，子技能用 Read 從上游副本讀，不放進 `.claude/skills/`。
- AntiGravity adapter：用終端機工具執行；同樣讀專案 `AGENTS.md` 與上游副本裡的子技能。
- Fallback：Agent 不能跑 shell 時，使用者在終端機自己跑上面的指令，把輸出貼回來。Colab 登入一律由使用者本人在終端機做。
- 驗證：`status` 與 `RESULT` 行，見〈驗收〉。

## 授權

`scripts/` 由本 skill 作者撰寫。說明文字的出處是 YouTube 頻道「山獅霸的多重宇宙」，GitHub 帳號 mathruffian-dot（<https://github.com/mathruffian-dot>），取自它的 shanshiba-workflow 四個 repo（三個本機版與 Colab 版）的文件。那些文件以姓名標示－非商業性條款釋出（CC BY-NC 4.0，授權連結 <https://creativecommons.org/licenses/by-nc/4.0/>）。本 skill 已改寫、重組，並加上三 Agent adapter、硬體判斷與 Colab 關卡，因此同樣只限非商業使用。上游程式碼為 MIT；Colab CLI 是 Google 的 Apache-2.0 套件；模型與第三方工具各有授權，整理在 [references/licenses-and-limits.md](references/licenses-and-limits.md)。
