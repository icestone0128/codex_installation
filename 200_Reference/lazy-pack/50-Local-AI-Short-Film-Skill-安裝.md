# 50-Local AI Short Film Skill 安裝

> 2026-10-09 建立，2026-10-11 加入 Google Colab 版。把一套公開的 AI 短片工作流（作者依硬體分成四個 GitHub repo：三個本機版與一個 Colab 雲端版，出處見〈授權〉）包成 Codex／Claude／AntiGravity 三 Agent 共用的 `local-ai-short-film` skill。
> 安裝前一定先量這台電腦的 GPU、VRAM、RAM、硬碟：夠力就裝對應的本機版；跑不動 H3 的電腦（Mac、一般筆電、小顯卡）自動改裝 Colab 版，把 H3 或整條流程送到向 Google Colab 租的 G4 顯卡上算。
> 2026-11-26 起：統一記憶體 64GB 的 Apple Silicon Mac 可以不經 Colab，一個階段一個階段在本機做（首幀、角色參考音、H3、舞蹈白模、換角色、遠景小臉修補、台詞換字、放大、配樂），元件由 Item 53 安裝；順序見 skill 的 `references/production-flow.md`〈Apple Silicon Mac 本機做片〉。

## 這個 Item 解決什麼

上游的工作流做得很完整，但直接照它安裝會遇到幾個問題：

- 上游的 agent 整合只寫 Claude Code（`.claude/skills/`、`CLAUDE.md` 範本），Codex 與 AntiGravity 沒有對應做法。
- 四個版本分在四個 repo，選錯版本要自己重新 clone。
- Colab 版要另外裝 Google 的 Colab CLI；Windows 上官方 CLI 一啟動就會出錯，要套修補；沒登入時 CLI 會停在等使用者貼授權碼，Agent 會卡住。
- Colab 的 G4 機器實測都在美國或歐盟，正好是 MiniMax H3 授權排除的地區；上游只在開機時印出提醒，沒有擋下來讓使用者先決定。
- Colab 按開機時間扣運算單元，上游指令一下就開機；上游的做片範本在本機跑不動 H3 時，還會自己把 H3 送到 Colab。

本 Item 安裝三樣東西：

- **`local-ai-short-film` skill**（寫入 `{{SYNC_ROOT}}/skills/local-ai-short-film`）：一支跨平台的 `local_film_setup.py`（`detect`／`install`／`status`／`record-runtime`／`groq-pick`／`colab-ack`／`colab`）、Groq 優先的挑音聽寫 `groq_pick.py`、把角色台詞改走 `voice-reply` 的 `film_voice_reply.py`（`make`／`check`，由真人擔任的角色可用本人同意的克隆聲音）、三 Agent adapter，以及五份改寫過的參考文件（硬體分級、Windows runtime 安裝、Colab 雲端、做片流程與全域規則接法、授權）。
- **對應版本的上游副本**（由 `install` 從 GitHub clone 到每台機器的 `LOCAL_AI_FILM_HOME`）：上游的程式、文件、模型下載清單、雲端腳本、音效與兩份子技能，之後重跑 `install` 會 fast-forward 更新。
- **Google Colab CLI**（Colab 版才裝，本機版加 `--colab-cli` 也會裝）：`install` 用 `uv tool install -U google-colab-cli` 安裝 Google 官方套件，Windows 再自動套上游的啟動修補。

skill 放在共用主版本，所以同一套 skill 在每台電腦都直接可用；上游副本、模型、Python 環境與 Colab 登入是每台機器自己的，不放雲端硬碟。

## 這個 Item 不解決什麼

| 項目 | 說明 |
| :-- | :-- |
| 在 Linux 或記憶體不到 64GB 的 Mac 本機生成影片 | 上游本機版只在 Windows 11＋NVIDIA 驗證過；這類電腦改用 Colab 版。統一記憶體 64GB 的 Apple Silicon Mac 例外：走 Item 53 的本機元件，一個階段一個階段做（上游的自動做片程式 `make_film.py` 仍不在 Mac 上跑） |
| Google AI 方案或 Colab 運算單元 | 要使用者自己準備：Google AI Pro 每月約有 200 個 Colab 運算單元（免費試用期間不發），或在 Colab 買隨用隨付單元 |
| 替使用者登入 Colab | 登入一定由使用者本人在終端機做；Agent 不經手授權碼 |
| 替使用者決定 H3 在 Colab 的授權風險 | 腳本只會擋下來，要使用者讀過說明、自己決定 |
| 自動下載本機版約 150GB 的模型 | 不會自動做。符合需求的 Windows 電腦上，要使用者確認授權、下載量、分頁檔三件事後，Agent 才照上游 `AGENT_SETUP.md` 逐節安裝 |
| 營利用途 | 預設含兩個非商用元件（Qwen-Image 2.1、Breeze TTS 2），營利前要先替換 |
| MiniMax H3 授權排除的地區 | 美國、歐盟、英國、南韓不在 H3 授權範圍內 |
| 9:16 直式短影音 | 這套是 16:9；要直式時上游做法是重新生成，且只在明確要求時規劃 |
| 上游的角色定妝照、參考音、成片 | 上游本來就沒附，要自己做 |

## 前置條件

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}`。
- Python 3.9 以上（跑 `local_film_setup.py`）。
- Git。沒有的話：Windows `winget install --id Git.Git -e`；macOS `xcode-select --install`。
- 能連 github.com。
- 用 Colab 版時另外需要：uv（macOS／Linux `curl -LsSf https://astral.sh/uv/install.sh | sh`；Windows `winget install --id astral-sh.uv -e`）、Python 3.12 以上（上游雲端腳本用；沒有的話 `uv python install 3.12`），以及 Google AI 方案或 Colab 運算單元。
- 要在這台跑本機 runtime 時另外需要：Windows 11、NVIDIA 顯卡至少 16GB VRAM、記憶體至少 32GB、C 槽可用 250GB 以上（NVMe SSD）。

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

4. 正式安裝（clone 對應版本、寫 `install-state.json`；Colab 版另外裝 Colab CLI）：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" install
   ```

   Windows 把 `python3` 換成 `py -3`。最後一行固定是 `RESULT mode=<模式> tier=<版本> commit=<短 hash>`；有裝 Colab CLI 時另外帶 `cli=ok|missing login=yes|no`。

5. 開新的 Agent 對話或重啟 App，讓 skill 生效。

上游副本預設位置：Windows `C:\AI\local-ai-film`、macOS／Linux `$AGENT_DATA_HOME/local-ai-short-film`（沒有設定 `AGENT_DATA_HOME` 時是 `~/.local/share/agent-tools/local-ai-short-film`）。要放別處就設環境變數 `LOCAL_AI_FILM_HOME` 或加 `--home`。

### 硬體怎麼判斷

| 這台電腦 | 選用版本 | 模式 |
| :-- | :-- | :-- |
| Windows＋NVIDIA，VRAM ≥30GB、RAM ≥60GB | `32gvram-64gram` | runtime 可安裝 |
| Windows＋NVIDIA，VRAM ≥15GB、RAM ≥60GB | `16gvram-64gram` | runtime 可安裝 |
| Windows＋NVIDIA，VRAM ≥15GB、RAM ≥30GB | `16gvram-32gram` | runtime 可安裝 |
| macOS、Linux、沒有 NVIDIA、低於上表，或 C 槽不到 250GB | `colab` | Colab 雲端（統一記憶體 64GB 的 Apple Silicon Mac 另可走 Item 53 的本機元件，不經這張表判斷） |

- 32GB 顯卡但記憶體不到 64GB，會落到 `16gvram-32gram`，記憶體規則照它走。
- 本機有 NVIDIA 8GB 以上，`detect` 會提示可以在本機做配音（12GB 以上連首幀也可以）、只把 H3 送雲端；這種分工本 Item 沒有實測。
- 只想要一份參考副本、不裝 Colab CLI：`install --tier 32gvram-64gram`，模式是 `reference`。指定超過硬體的本機版時，也只會裝成參考副本。
- 版本代號對應上游的四個 repo，完整名稱見〈整合報告〉。三個本機版的程式與模型完全相同，差在 ComfyUI 啟動參數（16GB 版加 `--reserve-vram 1.5`）與使用規則；Colab 版和 32GB 版的程式也相同。

### Google Colab（`mode=colab`）

1. **登入（使用者本人）**：在終端機執行 `colab usage`。它只會印出一條授權網址、不會自己開瀏覽器：把網址貼到瀏覽器（或按住 ⌘ 點網址），選有 Google AI 方案（或已買單元）的帳號、按允許，再把頁面上的授權碼貼回終端機。登入後 token 存在 `~/.config/colab-cli/token.json`。
2. **確認餘額**（不開機、不花單元；顯示 0 單元時先別開機，見下方〈踩坑修正〉）：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" colab check
   ```

3. **授權地區**：Colab G4 機器實測都在美國或歐盟（超出 MiniMax H3 授權範圍）。先把 skill 的 `references/colab-cloud.md`〈授權地區〉講給使用者聽，使用者同意才記錄：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" colab-ack --accept-h3-region-risk
   ```

   改變主意時用 `colab-ack --revoke`。
4. **每次花費都先問**：`start`、`batch`、`smoke`、`film`、`keepalive`、`hybrid` 會開機或讓機器繼續開著，腳本先印出預估花費並停下；使用者同意後，同一行加 `--yes` 再跑。例：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" colab start --yes
   python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" colab smoke --yes
   python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" colab stop
   ```

   `check`、`status`、`stop`，以及只等雲端跑完再下載的 `pull`、`batch-pull`、只刪檔的 `forget` 不另外問花費。`start`、`full-setup`、`smoke`、`batch`、`film` 開跑前會先查一次雲端：上一次被中斷的安裝或 smoke 還在跑就等它跑完，安裝有步驟失敗就停下；`batch` 中斷後用 `batch-pull` 拿回成果，不要重跑。用完一律 `colab stop`（`hybrid` 照腳本列出的機器關，開跑前就開著、上游沒用的同名機器不要關）。
5. 三種跑法（只把 H3 送雲端、全雲端、本機＋雲端一起跑）、上游實測的時間與單元數、閒置約 20 分鐘會被收回、片子資料夾要放在副本裡等限制，整理在 skill 的 `references/colab-cloud.md`。

上游實測（Google AI Pro 帳號）：G4 每小時約 8.9 單元；完整安裝約 10.5 分鐘、約 1.5 單元；只裝 H3 約 3.7 分鐘；全雲端做完一支範本短片（38.5 秒 1080p）約 54 分鐘、約 8 單元。Colab 的方案與價格會變，以當下為準。

### Windows runtime 安裝（只在 `mode=runtime-eligible` 時）

1. Agent 先向使用者確認：授權與地區限制、約 150GB 下載量與所需時間、Windows 分頁檔維持系統管理（系統設定由使用者自己確認）。
2. 照上游副本裡**當下的** `AGENT_SETUP.md` 第 1～5 節逐節安裝與驗證。上游在那份檔案裡鎖定了每個套件、ComfyUI 版本、自訂節點與模型雜湊，本 Item 不重抄，避免過時。
3. 上游 `setup\smoke_test.py` 的輸出存檔，看到 `ALL OK` 後記錄：

   ```bat
   py -3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" record-runtime --smoke-log C:\AI\local-ai-film\smoke.log
   ```

   輸出含 `FAIL` 或沒有 `ALL OK` 時，腳本會拒絕記錄。
4. 把 BreezyVoice 備案挑候選的聽寫換成 Groq 優先（原版另存，隨時可還原；H3 自念、Ming 與 `voice-reply` 不經這一步）：

   ```bat
   py -3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" groq-pick --enable
   py -3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" groq-pick --status
   ```

   Groq 金鑰放環境變數 `GROQ_API_KEY` 或 `%USERPROFILE%\.codex\secrets\groq_api_key`；沒有金鑰也能跑，只是全部改用本機。要回到上游原版就 `groq-pick --disable`。
5. 跑上游的全本地示範片，由人看過成片，再開始做正式的片。示範片有句子走到 BreezyVoice 備案時，另外確認 `out\voice\bv\asr_engine.json` 寫的是 `groq`。

順序、易錯處與常見狀況整理在 skill 的 `references/runtime-install.md`。鏡頭很多時想讓本機與 Colab 一起跑 H3，重跑 `install --colab-cli` 補裝 CLI，再照上面〈Google Colab〉的登入、授權地區與花費步驟，用 `colab hybrid …`。

## 安裝後的驗證

```bash
python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" status
```

預期：顯示版本、模式、安裝時間、上游副本 commit，以及「上游狀態：已是最新」（或提示上游有新 commit）。Colab 版另外顯示 Colab CLI 位置、是否已登入、H3 授權地區風險是否已確認。

再到 Agent 對話試：「用 `$local-ai-short-film` 檢查這台電腦能不能跑」。Agent 應該先執行 `detect`，依結果說明這台該用本機版還是 Colab 版；不會直接下載模型，也不會沒問過就開 Colab。

## 三 Agent adapter

- 共用步驟：三個 Agent 都執行同一支 `local_film_setup.py`；Colab 一律經它的 `colab` 子指令（自動找 Python 3.12 以上執行上游腳本，並加上登入、授權地區與花費三道關卡）。做片時讀上游副本裡的 `docs/` 與 `agent/skills/` 兩份子技能（`shanshiba-drama` 編劇、`blender-previs` 預演），不另外複製成全域 skill。
- Codex adapter：sandbox 要能寫 `LOCAL_AI_FILM_HOME`、`C:\AI\tools`、`~/.config/colab-cli`，以及 uv 安裝 Colab CLI 用到的 `~/.local/share/uv`、`~/.local/bin`、`~/.cache/uv`（Windows 是 `%APPDATA%\uv`、`%LOCALAPPDATA%\uv`、`%USERPROFILE%\.local\bin`），並連 github.com、api.groq.com、pypi.org 與 Colab（`colab.research.google.com`、`*.googleapis.com`）；長時間的 GPU 或 Colab 工作用背景執行，並自己確認進度。
- Claude adapter：用 Bash 執行；`colab start`、`smoke`、`film` 會跑十分鐘以上，用背景執行。片的專案根目錄放 `AGENTS.md`（由上游 CLAUDE 範本改寫）與只含 `@AGENTS.md` 的薄 `CLAUDE.md`；子技能用 Read 從上游副本讀，不放進 `.claude/skills/`。
- AntiGravity adapter：用終端機工具執行，同樣讀專案 `AGENTS.md` 與上游副本裡的子技能。
- Fallback：Agent 不能執行 shell 時，使用者自己在終端機跑上面的指令，把輸出貼回對話。Colab 登入一律由使用者本人做。
- 驗證：`status` 輸出與 `RESULT` 行。

## 整合報告

### 已讀來源

四個 repo 都在 GitHub 帳號 `mathruffian-dot` 底下：

| 版本 | repo 名稱 | 已讀來源 commit |
| :-- | :-- | :-- |
| 32GB VRAM＋64GB RAM | `shanshiba-workflow-32gvram-64gram` | `c7c706e`（2026-10-07），2026-10-11 比對到 `916a629` |
| 16GB VRAM＋64GB RAM | `shanshiba-workflow-16gvram-64gram` | `5f2027e`（2026-10-07），2026-10-11 最新為 `32f0267` |
| 16GB VRAM＋32GB RAM | `shanshiba-workflow-16gvram-32gram` | `1b2eecc`（2026-10-07），2026-10-11 最新為 `5dea27e` |
| Google Colab 雲端 | `shanshiba-workflow-colab` | `0bd9a71`（2026-10-11） |

- 2026-10-07 時三個本機 repo 逐檔比對過：只有 `README.md`、`docs/hardware.md`、`configs/profile.cmd` 不同（另有幾個模擬測試結果檔），程式、模型清單與流程完全一樣。
- 2026-10-11 上游替四個 repo 都加上同一份 `cloud/`（Colab 開機、批次、全雲端、本機＋雲端），並修改做片範本與部分工具。用 GitHub API 逐檔比對 Colab 版與 32GB 版的最新版：Colab 版少了 `setup/16gb_sim/` 模擬資料，其餘只有 `README.md`、`configs/profile.cmd`、`docs/hardware.md` 不同。
- 之後由每週上游追蹤接著比對；2026-10-31 四版都比對到 2026-10-29 的最新 commit（Colab 版 `63e7d97`），變更檔相同，只差 `README.md`。本次整合的是本機＋雲端的鏡頭分配與 `film` 上傳行為，饒舌對決、Ming-3.0-TTS 與唱詞歌工具還沒納入。
- 2026-11-10：饒舌對決另成 [[60-Rap-Battle-Skill-安裝]]（`rap-battle`）；本 Item 的 `colab film` 加上對決資料夾的關卡，並新增 `colab pull`、`colab forget`。
- 2026-11-11：`colab pull` 扣掉已經跑過的時間並可加 `--wait`；`start`、`full-setup`、`smoke`、`batch`、`film` 開跑前先查雲端，被中斷的安裝或 smoke 還在跑就等它跑完、完整安裝有 `FAILED` 時停下；`batch` 加中斷紀錄與 `colab batch-pull`。同日再補：上游 `start` 結束後腳本再查一次（完整安裝與只裝 H3 分開說明）、`batch` 監看雲端並在 `batch-pull` 先拿回拍好的鏡、film 中途停了時 `pull` 拿回做好的部分。之後再補：film 上傳後沒開跑或跑到一半死掉、完整安裝的程式死掉、或機器不在時，背景監看會結束上游的空等；`batch --stop-after` 先檢查同一台機器上還沒拿回的片，`batch-pull` 拿回正常跑完的整批後照 `--stop-after` 關機。
- 2026-11-12：雲端狀態檢查每份紀錄只讀一次、film 中途停下與 `batch-pull` 遇 `--stop-after` 的提示補完整。用 `--name` 開的機器，腳本知道是哪一台時，提示裡的 `stop`、`forget`、`status`、`pull`、`batch-pull`、`start` 指令都帶上同一個 `--name`；`--name` 只能寫一次，會開機或讓機器開著的指令只接受文字、數字與 `_` `-` `.` 組成、不以 `-` 或 `.` 開頭的名稱。film 中途停下與饒舌對決的 `forget` 提示寫出片資料夾與檔案；`hybrid` 的花費關卡與開跑後的說明照 `COLAB_NAME` 列出每台的關機指令，並提醒雲端開機安裝失敗時不會自動關機。再補：`hybrid` 開跑前先查同名機器，開著的那台上游不會用也不會關，開跑、結束與中斷時列出這次要關的機器（查不到就全部列出，並提醒 log 裡同名的那台不要關）；用 `--home` 執行 `colab` 時，印出的下一步指令（含 `colab-ack`、`install`）也帶上 `--home`，`install` 結束時列的 `colab`、`colab-ack` 指令也一樣；`--name -x` 改成 `--name=-x` 再交給上游；session 名稱被擋時，提醒同名的舊機器照樣扣單元。之後再補：`install`、`status`、`record-runtime` 自己印的重跑指令也帶 `--home`（`install` 照原本的版本與 `--colab-cli` 重跑）；Windows 上含特殊字元的名稱與路徑改用雙引號（`%`、`$`、反引號與引號仍要自己處理）；`hybrid` 的說明照 `COLAB_REUSE`、`HYBRID_KEEP` 的實際行為寫，不含接力鏡的鏡頭少於 `HYBRID_MIN` 支時不查雲端、不列關機指令，`HYBRID_MIN` 不是整數時先停下，按 Ctrl+C 中斷時的說明改成中斷後該做的事。再補：本機版缺 Colab CLI 或找不到副本時，照原本的版本加 `--colab-cli` 重裝；不會開雲端的 `hybrid`，花費關卡與同意行都說預計不花單元；`HYBRID_CHUNK`、`HYBRID_CLOUD_SHARE` 讀不懂時先停下；`status` 的重跑指令補上 `--colab-cli`。之後再補：重裝提示寫出重裝會更新或重新下載副本、重寫安裝狀態；`batch`、`hybrid` 的鏡頭路徑不再展開 `~`。再補：DJ 口白沒過時，跑過 `dj_align.py`／`dj_pause.py` 的片改指向 rap-battle 的 `scripts/dj_redo.py`（印出可以直接貼的完整指令），沒跑過的片照舊用 `forget`，上一次 `dj_redo` 沒做完時，含 `dj` 或之後用到 DJ 聲音的 `film` 先擋下、提示用同一個指令接著做或用 `--abandon` 放棄，人聽過留下的那一版提示帶 `ALLOW_REVIEW=1`；對決片的 `colab film` 開跑前，整個 `out/voice/ming/`（含 `cand/`、`cand_trunc/`）本機改過或移走的檔先刪掉雲端那份（改過的重傳，移走的不會再被拿回來；本機整個 `out/voice/ming/` 不在時不比對，雲端那份會留著），比對不了、看不懂或機器不在就先停下；換過 DJ 聲音、`pause_settings.json` 記了停頓卻沒有原檔時，含 `audio` 或之後階段的 `film` 先擋下，提示照換聲音的順序（`dj`、沒過的句子用 `dj_redo` 重念、`--rebuild`、最後 `audio`）。
- 2026-11-13：對決片的 `colab film` 再補三道關卡：本機沒有 `out/voice/ref_K.wav`、`battle.json` 裡卻有句子已經有口白時，含 `dj` 的 `film` 先擋下（上游會重新設計參考音、卻略過已有口白的句子，一支片混兩種聲音），提示放回原本的參考音或照換聲音的順序整片清掉；`out/voice/ming/pause_settings.json` 或 `asr_picks.json` 壞掉時，含 `dj` 或之後用到 DJ 聲音的 `film` 先停下並說明怎麼處理；聽寫沒過的提示只列 `battle.json` 裡還在的句子，改過名的舊句子不再被要求重念。同日 0.14.8：叫人到別台電腦跑 `dj_redo` 的提示，帶過去時也要整個取代那台的舊資料夾（合併會留下舊口白與插停頓的原檔）；缺參考音的換聲音提示補上本機 runtime 在別台電腦時每一趟怎麼帶、重念與 `--rebuild` 在那台接著做完、怎麼把結果帶回來。0.14.9：回程在那台改過的 `battle.json` 也一起帶回來。
- 所以本 Item 用一個 skill 涵蓋四版，由硬體判斷決定 clone 哪一個；Colab 的操作也能用在本機版的副本上。

### 採用與改寫

| 上游內容 | 本 Item 怎麼處理 |
| :-- | :-- |
| `AGENT_SETUP.md` 安裝步驟 | 不重抄。skill 只寫關卡、順序與易錯處，實際指令每次讀上游副本當下的版本 |
| `setup/detect_hardware.py` | 2026-10-09 時只能在 Windows 跑，用同樣的門檻重寫成跨平台的 `local_film_setup.py detect`，多判斷作業系統、硬碟空間、`nvidia-smi` 與工具是否齊備；2026-10-11 起上游版本也能在 macOS 跑，`detect` 仍保留，因為它還負責選版本、寫狀態檔與裝 Colab CLI |
| 「硬體不夠就不要安裝」 | 2026-10-09 改成「參考副本」模式；2026-10-11 起硬體不夠時自動改裝 Colab 版，參考副本改成用 `--tier` 指定 |
| `cloud/README.md`、Colab 版 `docs/hardware.md` | 改寫成 `references/colab-cloud.md`（授權地區、準備、三種跑法、花費、限制、常見狀況）與 `references/hardware-tiers.md`〈Colab 版〉 |
| `cloud/colab_h3.py`、`hybrid_h3.py` | 不重抄，執行時呼叫副本裡的原檔。`local_film_setup.py colab` 包在外面：自動找 Python 3.12 以上的直譯器，沒登入就停、使用者沒確認 H3 授權地區風險就停、會花單元的指令沒有 `--yes` 就停 |
| `cloud/colab_cli_windows_patch.py` | `install` 在 Windows 自動執行 |
| 開機時印出機房國家與授權提醒 | 保留上游的提醒，另外改成開機前就要有使用者的確認紀錄 |
| 做片範本在小顯卡電腦會自己把 H3 送 Colab | skill 的停止條件：這類電腦不直接執行上游 `make_film.py`，一律走 `colab film` |
| `docs/hardware.md` 三版數字 | 改寫成 `references/hardware-tiers.md` 的比較表 |
| README 的十條經驗與 `docs/02` 流程 | 改寫成 `references/production-flow.md`，加上三個人工關卡、交付前檢查，以及沒有 NVIDIA 時的 Colab 與非 Colab 兩條路 |
| `THIRD_PARTY_NOTICES.md` | 改寫成 `references/licenses-and-limits.md`，非商用、H3 地區（含 Colab）、AI 標示、不得冒充真人四件事放最前面，另補 Colab CLI 與 Colab 服務條款 |
| `agent/CLAUDE.md範本.md` 與 `.claude/skills/` | 改成三 Agent 寫法：片專案用 `AGENTS.md` 主版本＋薄 `CLAUDE.md`；子技能從上游副本讀 |

所有改寫過的文字都用改寫比對腳本對上游檢查過，沒有任何一段 40 字以上與原文相同。

### 與本套設定既有規則的接法

- **影片工具評估**：共用 `video-tool-evaluation` 的 catalog 有 `gen-local-ai-film`（2026-10-09 新增，route 53 → 54）與 `gen-colab-ai-film`（2026-10-11 新增，route 60 → 61）兩列，驗證腳本與範例同步更新。以後規劃任何新影片，都會被要求評估要不要用本機或 Colab 這兩條生成路線。
- **角色台詞（2026-10-31 起照上游的軟體預設）**：有工具（Colab，或裝好上游 runtime 的 NVIDIA 電腦）時整支片照上游：角色參考音由上游 `voices` 用 Breeze TTS 2 設計（非商用授權），或用本人同意、有權利的錄音；H3 拿參考音自念；抽 2–3 次仍念錯的句子改單句固定音軌，原專案 10-29 起的新預設是 Ming-3.0-TTS，用不了時退到 BreezyVoice，也可以請人錄那一句。Ming 在 Colab 上沒有一般短片的呼叫指令，本機要另外選裝並手動跑，所以 Colab 上念錯的句子直接走 BreezyVoice。Ming 和 BreezyVoice 都救不回來時，才問使用者要不要整支片改走 `voice-reply`。
- **工具無法使用時**：參考音與台詞都改用 `voice-reply`（每個角色先問男聲或女聲）產生，要克隆的聲音走 Breeze Blue 雲端（`voice-reply --breeze-profile`）。
- **有工具、但使用者同意整支片改走 `voice-reply`**：先刪掉已用 H3 自念拍好的有台詞鏡頭，再用 `film_voice_reply.py make` 經 `voice-reply` 念每句台詞（先問每個說話角色要男聲或女聲），寫出上游後續步驟讀的 `out/voice_picks.json`，取代上游的 `voices`；上游程式不用改。全片只用一個引擎：全是女聲從 ElevenLabs Anna Su 開始，有男聲就全片用 Edge-TTS，任何一句掉到下一個引擎就全片重念；由真人擔任的角色除外（見下一條）。`check` 照上游算法核對 H3 秒數、時間軸、字幕與片尾名單，通過後的 stage 一律明列、不含 `voices`；`colab film` 會擋不合規的呼叫。每個角色的聲音描述要寫明性別與年齡，沒寫先問。
- **完全沒有 Colab 或 NVIDIA 時**：走 `media-asset-kit` 的雲端 H3，台詞用 `voice-reply`（每個角色先問男聲或女聲），要克隆的聲音走 Breeze Blue 雲端，H3 用參考模式照配音對嘴。
- **真人聲音**：有工具照上游時，本人同意、有權利的錄音可以當 H3、Ming 與 BreezyVoice 共用的角色參考音。工具無法使用時，由真人擔任的角色在 `make` 加 `--profile 角色=<name>`，經全域克隆路線 `voice-reply --breeze-profile <name>` 念那個角色的台詞，不用先跑 `voices`。使用者指名要那個人的聲音才用，台詞先給本人看過。這個角色不算進「全片一個引擎」，自己用一個克隆引擎：先走 Breeze Blue 雲端克隆，失敗就停下（腳本關掉 voice-reply 的本機備援，免得自己跑起一句約 18 分鐘的 VoxCPM2）；使用者可以自己領額度後重跑、從停下的那句接著念，或加 `--local-clone` 讓這個角色全部台詞改用本機 VoxCPM2；機密台詞直接走本機；兩條都不通就停，不換成別人的聲音。片尾名單沒標示 AI 克隆聲音時 `check` 會擋下。私人 voice ID 不寫進片資料夾。
- **旁白**：非角色的旁白走 `voice-reply` 一般男女聲路線。
- **語音轉文字**：走到 BreezyVoice 備案時，本機挑配音候選的聽寫改成 Groq 優先（使用者決定）。`groq-pick --enable` 把上游挑音程式換成本 skill 的 `groq_pick.py`：上游的判斷、腔調比對與挑選全部照用，只有聽寫先送 Groq `whisper-large-v3-turbo`；沒有金鑰、金鑰被拒、一直被限速或網路失敗時，剩下的候選自動改用本機 faster-whisper，實際引擎與失敗原因寫進 `asr_engine.json`。代價是每句 8 個候選都會上傳、會用額度，而且 Groq 模型和上游調校門檻時用的不同。全雲端（Colab）時挑音在雲端機器上用 faster-whisper，不把 Groq 金鑰傳上去。自審與環境音確認仍用 faster-whisper；要產出正式逐字稿或 SRT 時走全域 STT 路線。
- **生圖**：定妝照、場景、首幀照上游用 Qwen 生成（本機或 Colab），才能和 H3 的參考圖一致；封面、縮圖可走 `image-generator`。上游選配的雲端 OpenAI Image 2.5 只在使用者明確要求時用，金鑰放 `~/.codex/secrets/`。
- **任務產物落點**：Colab 的 `film` 只接受上游副本裡的片子資料夾，所以做片時資料夾放在副本的 `pipeline/<片名>/`；每個人工關卡與交付時，把劇本、`film.json`、成片與審查結果複製到使用者的專案，不只留在副本（副本是每台機器可重生的資料）。
- **付費與額度**：Colab 運算單元比照其他付費路線，每次開機前先報花費、取得同意。

### 作者電腦的安裝結果

**2026-10-09**：作者測試機是 Apple M2、8GB 記憶體、沒有 NVIDIA 顯卡、家目錄剩 24GB。`detect` 列出四個阻擋原因（macOS 沒有 CUDA、找不到 NVIDIA、低於 16GB VRAM＋32GB RAM、硬碟不到 250GB），當時的 `install` 裝成參考副本：

```text
RESULT mode=reference tier=32gvram-64gram commit=c7c706e
```

另外用模擬硬體測過判斷邏輯：16GB VRAM＋32GB RAM 的 Windows 選中 `16gvram-32gram` 並可安裝 runtime；32GB 顯卡配 48GB 記憶體落到 `16gvram-32gram` 並提示記憶體規則；16GB 顯卡指定 32GB 版時只裝參考副本並提示改用 `16gvram-64gram`。`record-runtime` 在參考副本模式、smoke 輸出含 `FAIL` 或沒有 `ALL OK` 時都會拒絕記錄。

Groq 優先挑音用一個仿上游結構的假工具資料夾測試：`groq-pick --enable` 後，真的把 macOS 合成的中文音檔送 Groq，兩個候選都聽寫成功，`asr_engine.json` 記錄 `engine=groq`；金鑰錯誤（HTTP 403）與沒有金鑰時都改用本機並記下原因；限速兩次後成功、一直限速（重試 5 次後放棄）、網路斷線都照預期處理；`--disable` 還原原版、重複還原不出錯。真的 Windows runtime 上還沒試過。

**2026-10-11**：同一台電腦重跑 `install`，自動改選 Colab 版，clone 副本並裝好 Colab CLI：

```text
RESULT mode=colab tier=colab commit=0bd9a71 cli=ok login=no
```

- 沒登入時 `colab check` 直接停下、提示使用者登入，不會呼叫 CLI。
- 用暫存的假 token 與暫存狀態檔測關卡：沒有授權地區確認時 `colab start --h3-only --yes` 被擋（結束碼 3）；`colab-ack` 沒帶 `--accept-h3-region-risk` 不記錄；有確認但沒有 `--yes` 時 `start`、`film`（含放在子指令前的 `--name`）都被擋並印出預估花費；`check` 遇到無效 token 時 4 秒內結束、提示登入，沒有卡在等授權碼。
- 模擬硬體：12GB 顯卡選 Colab 並提示本機可做配音與首幀；8GB 顯卡提示本機可做配音；32GB 顯卡但硬碟只剩 100GB 選 Colab；指定 `--tier 32gvram-64gram` 裝成參考副本；本機版加 `--colab-cli` 會一起裝 CLI。
- 之後作者本人登入成功（`status` 顯示已登入），也記錄了授權地區確認；`colab check` 顯示 0 個運算單元（原因見〈踩坑修正〉）。還沒實際開過 Colab 機器。

**2026-10-12**：另開對話驗收時發現花費關卡可以繞過：上游 `colab_h3.py` 的參數解析接受 `--na`、`--nam` 這類縮寫，`colab --na check start` 會被腳本當成免費的 `check`，上游卻執行 `start`。0.5.1 改成子指令前只接受完整的 `--name 名稱`／`--name=名稱`，其他寫法一律停下；沒登入時也不再先執行 `colab version`。用暫存狀態檔、假 token 與假的 `colab` 指令重測 10 種寫法：三種縮寫都停下（結束碼 2）、`--name`／`--name=`／`--` 加會花錢的子指令都停在花費關卡（結束碼 3）、沒登入停下、沒有授權地區確認停下，全部沒有呼叫假的 `colab`；只有 `check` 照常執行。

**2026-10-18**：0.6.0 加入 `film_voice_reply.py`。用範本片〈被狗吃掉的作業〉的副本測試，不開 Colab、不花運算單元：

- `make` 沒給性別時停下並列出兩個角色的聲音描述；兩個角色都設女聲時停在「同一個聲音」；阿哲男聲、陳老師女聲時全片用 Edge-TTS，6 句約 16 秒念完，每句都是 48 kHz、單聲道、16 bit，開頭靜音約 0.11 秒、結尾約 0.17–0.21 秒，峰值 −3.0 dBFS。
- `check` 排出 7 鏡的 H3 秒數（3.75–5.17 秒）與字幕起訖，片尾名單還寫 BreezyVoice 時擋下並給出改法，改完 `ok=yes`。
- 用假的 H3（照分鏡秒數產生灰畫面加對嘴參考音軌）與假的 ComfyUI 在本機跑上游 `make_film.py h3 amb edl cut`：對嘴參考音軌在第 0.71 秒開口（`at` 0.6 秒加 0.11 秒頭），上游算出的時間軸與 6 條字幕起訖和 `check` 預測完全相同；上游自審第 4、5 遍沒有台詞重疊、沒有被鏡尾切掉，響度 −16.3 LUFS、峰值 −1.9 dBFS；成片音軌用 Groq 聽寫，6 句都聽對。
- 用假的 voice-reply 模擬 ElevenLabs 念到第 3 句沒額度：同一句重試兩次後全片改用 Edge-TTS 從頭重念，manifest 只剩一個引擎；Edge 只失敗一次時同一句重試成功、不降級；重跑時沒變的句子全部跳過；已有 BreezyVoice 的 `voice_picks.json` 時停下要求確認。
- 2026-10-19 voice-reply 的本機路線改用 Apple 神經語音後，`--engine say` 實測陳老師 Shufen、阿哲 Chenghan，6 句約 21 秒念完，`check` 建議的片尾文字是「macOS 語音（Shufen、Chenghan）」。模擬神經語音某一句失敗、女聲退成 Meijia：只失敗一次時重試成功；一直失敗就停下，不讓同一個角色換聲音。
- 0.7.0 加入由真人擔任的角色（`--profile`）。用假的 voice-reply 與假的 profile 模擬，不花 Breeze 額度、不跑 VoxCPM2：Breeze 正常時克隆角色走 Breeze、其他角色維持 Edge-TTS，片尾沒寫克隆聲音時 `check` 擋下、補上後 `ok=yes`，manifest 與 `voice_picks.json` 沒有 voice ID；額度在第 2 句用完時不重試、幾秒內停下並保留念好的句子，`check` 與 `colab film` 都擋，補完額度重跑只念剩下那句；改加 `--local-clone` 時這個角色兩句都改用本機克隆、其他角色跳過；網路錯誤一次時重試成功；本機克隆也失敗就停下；`--engine say` 時克隆角色直接走本機；ElevenLabs 中途沒額度、一般角色全部改 Edge 重念時，克隆台詞不重念；profile 沒有 `local_clone_consent`、voice ID 不符、兩個角色共用同一個 profile、`--gender` 和 profile 不符都會停下。對作者本人的 profile 只跑 voice-reply 的 `--dry-run` 與兩條路線都關掉的快速失敗（0.08 秒結束），確認輸出格式與腳本讀法一致，沒有上傳。
- `colab film`（不加 `--yes`）：沒給 stage、含 `voices`、沒跑 `check`、`check` 之後改過 `film.json` 都在花費關卡之前停下；`chars masters frames`、`ending` 與通過檢查的 `h3` 照常走到花費關卡。Windows runtime 還沒實測。

## 授權

- `local_film_setup.py`、`groq_pick.py`、`film_voice_reply.py` 與 skill 結構：本 LazyPack 作者撰寫。
- skill 的說明文字改寫自 YouTube 頻道「山獅霸的多重宇宙」放在 GitHub 的 shanshiba-workflow 四個 repo（帳號頁 <https://github.com/mathruffian-dot>）。那些文件以姓名標示－非商業性條款釋出（CC BY-NC 4.0，授權連結 <https://creativecommons.org/licenses/by-nc/4.0/>）；本 skill 已改寫、重組並加入三 Agent、硬體判斷與 Colab 關卡，同樣只限非商業使用。
- 上游程式碼 MIT；Google Colab CLI（`google-colab-cli`）為 Apache-2.0；模型與第三方工具各有授權，安裝時從官方來源下載，下載者自行同意。重點整理在 skill 的 `references/licenses-and-limits.md`。

## 移除

- skill：把 `{{SYNC_ROOT}}/skills/local-ai-short-film` 移到垃圾桶。
- 上游副本與狀態檔：把 `LOCAL_AI_FILM_HOME`（見〈安裝方式〉的預設位置）移到垃圾桶。
- Colab CLI：`uv tool uninstall google-colab-cli`；登入資料在 `~/.config/colab-cli/`，一併移到垃圾桶。記得先 `colab stop`，確認沒有還開著的機器。
- Windows runtime：照上游 `docs/06_安裝.md` 的資料夾慣例，`C:\AI` 底下的 `H3`、`Voice`、`BreezeTTS`、`BreezyVoice`、`tools` 是 runtime 與模型，要移除時一併處理。

## 踩坑修正

- **上游偵測腳本在 Mac 出錯（2026-10-09 版）**：當時它用了只有 Windows 才有的 `ctypes.windll`；2026-10-11 版已能在 macOS 執行。本 Item 一律用 `local_film_setup.py detect`。
- **上游雲端腳本要 Python 3.12 以上**：`colab_h3.py` 用到 3.12 才支援的 f-string 寫法，macOS 內建的 Python 3.9 一載入就語法錯誤。`local_film_setup.py colab` 會自己找 3.12 以上的直譯器；找不到就停下並說明怎麼裝。
- **上游接受縮寫參數**：`colab_h3.py` 用 Python 預設的參數解析，`--na`、`--nam` 都會被當成 `--name`。包裝腳本只認得完整寫法時，`--na check start` 會被誤判成免費的 `check`。現在子指令前只放行完整的 `--name`，其他選項一律停下，不去猜。
- **沒登入時 Colab CLI 會卡住**：它會印出授權網址，然後等使用者在終端機貼授權碼，Agent 的 shell 就停在那裡。`colab` 子指令先檢查 `~/.config/colab-cli/token.json`，沒有就停；非互動執行時把標準輸入接到空裝置，token 失效也只會報錯、不會卡住。
- **Colab CLI 套件內附的說明寫預設登入方式是 ADC**：實際程式的預設是瀏覽器授權（oauth2），以程式為準。
- **`colab usage` 不會自己打開瀏覽器**：它只印出授權網址並等待授權碼，要自己把網址貼到瀏覽器。
- **登入成功卻是 0 個運算單元**（作者 2026-10-11 實測遇到）：先確認登入的是訂閱 Google AI 方案的帳號、方案不是免費試用（試用期間不發單元）；Google 2026-09-22 宣布 AI 方案附 Colab 權益時說會在幾週內陸續開放給支援國家，可能還沒輪到；判斷方法是看 Google One〈福利〉頁有沒有列出 Colab（作者的帳號 2026-10-11 還沒有）。家庭方案只發給管理員；推送後依方案的每月扣款日發放。單元變多之前不開機；急用可在 Colab 買隨用隨付單元。
- **既有資料夾不會被覆蓋**：`LOCAL_AI_FILM_HOME` 裡同名資料夾不是這個 repo 的 git clone、origin 不符，或 `git pull --ff-only` 失敗時，腳本印出 `STOP：` 並停下，不強制覆蓋。
- **Groq 回 HTTP 403（Cloudflare 錯誤 1010）**：Python 內建 `urllib` 的預設 User-Agent 會被 Groq 前面的 Cloudflare 擋掉，金鑰正確也一樣。`groq_pick.py` 已自帶 User-Agent。
- **上游更新後 Groq 版被蓋回原版**：重新複製上游 `tools\` 會換回原版挑音程式，重跑 `groq-pick --enable` 即可。2026-10-11 上游只把挑音程式的匯入路徑改成相對路徑，Groq 版仍相容。
- **voice-reply 台詞的路徑是相對路徑**：上游 `voices` 在 `voice_picks.json` 寫絕對路徑，雲端跑出來的檔在本機就找不到；`film_voice_reply.py` 改寫片資料夾內的相對路徑，本機與 Colab 都能用，但 `make_film.py` 一定要在片資料夾裡執行。
- **macOS 的「可用記憶體」只是估計**：由 `vm_stat` 的 free、inactive、speculative 頁數加總，用來提醒常駐程式佔用，不影響版本判斷。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`video-tool-evaluation`、`local-ai-short-film`。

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
  version: "0.5.2"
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
| `voice-breeze-blue` | Cloud step of the narration route through `voice-reply --use narration` (the id keeps its old name so existing evaluations stay valid): Fish Audio where it is set up, then the Breeze Blue public voice (one female and one male voice each; which voices is written only in `knowledge/聲音生成路由.md`, not here); write which one spoke. Assess key, Fish's free model being meant for testing and development, Breeze's hand-claimed daily credits, cloud text upload, and same-gender voice clashes in multi-character work. |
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

# ---- local-ai-short-film ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "local-ai-short-film：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "local-ai-short-film：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/local-ai-short-film"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
references/colab-cloud.md
references/hardware-tiers.md
references/licenses-and-limits.md
references/production-flow.md
references/runtime-install.md
scripts/codex_frames.py
scripts/film_voice_reply.py
scripts/groq_pick.py
scripts/local_film_setup.py
scripts/table_read.py
tests/test_codex_frames_ask.py
tests/test_codex_frames_layout.py
tests/test_concurrent_make.py
tests/test_edge_tts_consent.py
tests/test_keep_paid_takes.py
tests/test_runtime_preflight.py
tests/test_timing_and_guard.py
tests/test_voice_reply_stop_hint.py'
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
    printf '%s\n' "local-ai-short-film：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/local-ai-short-film.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "local-ai-short-film：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/local-ai-short-film.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "local-ai-short-film：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "local-ai-short-film：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "local-ai-short-film：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/local-ai-short-film"
# local-ai-short-film/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/SKILL.md" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_SKILL_MD_0E95F5A366'
---
name: local-ai-short-film
description: "觸發：AI 短劇或短片、MiniMax H3、ComfyUI、用 Colab 跑 H3。先測 VRAM／RAM 再選本機或 Colab 版。"
metadata:
  short-description: "先測 VRAM／RAM，再安裝對應的本機版或 Google Colab 雲端版 AI 短片工作流"
  version: "0.30.5"
  last-updated: "2026-12-30"
---

# AI 短片工作流（本機或 Google Colab）

把一套公開的 AI 短片工作流（出處見〈授權〉）接進三個 Agent：16:9、1–3 分鐘的 AI 短劇，從劇本、角色定妝照、首幀、角色台詞、MiniMax H3 影片、配樂、放大、剪接、自審到上架包。編號的人工關卡照上游範本有三個：1 首幀總覽、2 H3 抽格、3 成片；選題、劇本、生成前試映、參考音也要人點頭，用名稱稱呼、不編號。

上游依硬體分四個 repo，流程相同：三個本機版只差硬體說明、ComfyUI 啟動參數與 README；第四個 Colab 版給電腦跑不動 H3 的人，把 H3（或整條流程）送到向 Google Colab 租的 G4 顯卡上算。實際要在哪台跑、跑哪一版，一律先由腳本量硬體再決定。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。

## 什麼時候用

- 安裝、更新或檢查這套工作流；判斷某台電腦能不能跑、該用本機版還是 Colab 版。
- 用這套工作流做一支新的 AI 短劇，或接手既有的片；包括在 Colab 開機、批次跑 H3、全雲端做片。
- 只想寫劇本與鏡表（不需要顯卡，任何電腦都能做）。

## 什麼時候不要用

- 已經有影片（不是這套工作流做的）要剪、上字幕、做包裝：用 `video-processing-automation`。本 skill 做的片，上架包照 production-flow〈上架包〉做（那邊的 metadata 格式上游 `check_pack.py` 認不得）；只有範本做不到的後製（溶接、字卡、墊房間聲等，見 production-flow〈範本做不到、要靠後製的項目〉）才交給它。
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

統一記憶體 64GB 的 Apple Silicon Mac 另有本機一鏡一鏡的做法（不經上表判斷，2026-11-26 起；`detect` 在這種 Mac 會印出本機路線建議，`--json` 帶 `mac_local: true`），預設走它，Colab 只在鏡頭多又趕時間時才用：首幀、角色參考音、H3（含舞蹈白模、換角色、遠景小臉修補）、台詞換字、放大、配樂都用本機元件；上游 `make_film.py`／`make_battle.py` 一個指令跑完整支片或整場對決經 `media-asset-kit` 的 `film_mac.py`，單支上游工具經 `film_mac.py tool`、`h3_upstream.py`、`vc_swap_mac.py`，都原封不動地跑，順序見 [references/production-flow.md](references/production-flow.md)〈Apple Silicon Mac 本機做片〉。

`install` 最後一行固定是 `RESULT mode=<模式> tier=<版本> commit=<短 hash>`；有裝 Colab CLI 時另外帶 `cli=ok|missing login=yes|no`。只想要一份參考副本（不裝 Colab CLI）時，用 `install --tier 32gvram-64gram`，模式會是 `reference`。四個版本的副本都附同一份 `cloud/`；本機版要本機＋雲端一起跑 H3 時，加 `--colab-cli` 補裝 CLI。

**runtime 可安裝**時，腳本只準備好上游副本，不自動下載模型。先向使用者確認授權與地區、約 150GB 的下載量、Windows 分頁檔維持系統管理三件事，再照副本裡的 `AGENT_SETUP.md` 逐節安裝；流程與關卡見 [references/runtime-install.md](references/runtime-install.md)。上游 `smoke_test.py` 全部 OK 後，把輸出存檔並執行 `record-runtime --smoke-log <檔案>`，再執行 `groq-pick --enable`，把 BreezyVoice 備案挑候選的聽寫改成 Groq 優先（H3 自念、Ming 與 `voice-reply` 都不經這一步）。

**Colab 雲端**時，`install` clone Colab 版副本，並用 `uv tool install -U google-colab-cli` 裝 Google 官方的 Colab CLI（Windows 會再套上游的啟動修補）。本機不裝 ComfyUI、模型或語音環境；雲端機器上的環境由上游腳本在開機後自己裝。接著：

1. 使用者本人在終端機執行 `colab usage` 登入：它只印出授權網址、不會自己開瀏覽器，把網址貼到瀏覽器、選有方案的帳號、按允許，再貼回授權碼；Agent 不經手授權碼。
2. `python3 "$S" colab check`：看 CLI 與剩餘單元，不花單元。0 單元就先別開機，原因見 colab-cloud.md〈常見狀況〉。
3. 第一次要開機前，把 [references/colab-cloud.md](references/colab-cloud.md)〈授權地區〉講給使用者聽；使用者同意才執行 `colab-ack --accept-h3-region-risk`。
4. 之後每個會開機或讓機器繼續開著的動作（`start`、`batch`、`smoke`、`film`、`keepalive`、`hybrid`），腳本先印出預估花費並停下；把花費告訴使用者、取得同意，同一行加 `--yes` 再跑。`check`、`status`、`stop`，以及只等雲端跑完再下載的 `pull`、`batch-pull`、只刪檔的 `forget` 不另外問花費（`stop` 遇到還沒拿回 `out/` 的片或還沒拿回的 batch 會先擋）。`start`、`full-setup`、`smoke`、`batch`、`film` 開跑前會先查一次雲端：上一次被中斷的安裝或 smoke 還在跑就等它跑完，安裝有步驟失敗就停下，細節見 `references/colab-cloud.md`〈三種跑法〉。子指令前面只能放完整的 `--name 名稱`（或 `--name=名稱`）：上游接受 `--na` 這類縮寫，縮寫會讓腳本看錯子指令、繞過花費關卡，所以其他寫法一律停下。`--name` 只能寫一次；會開機或讓機器開著的指令，名稱只能用文字、數字與 `_` `-` `.`，而且不能用 `-` 或 `.` 開頭（`hybrid` 看 `COLAB_NAME`），腳本印出的下一步指令才能照貼。用完一律 `colab stop`（`hybrid` 照它列出的機器關，開跑前就開著、上游沒用的同名機器不要關）。

三種跑法（只把 H3 送雲端、全雲端、本機＋雲端一起跑）、花費、閒置收回與限制，全部在 [references/colab-cloud.md](references/colab-cloud.md)。全雲端的 `colab film` 照上游的關卡一次跑一段（短片四段、饒舌對決六段，不給 stage 或跨段會被擋下），每段拉回 `out/` 後跑那一關不需要顯卡的自審，見同檔〈三種跑法〉。Colab 開不到 G4 時，可以改用使用者自己儲值的 RunPod 只跑 H3（`runpod` 子指令，花真錢、按小時計費），準備與關卡見同檔〈Colab 開不到 G4 時：RunPod〉。

## 做片

進入規劃前先跑 `video-tool-evaluation`，在 `TOOL_EVALUATION.md` 評估 `gen-local-ai-film`、`gen-colab-ai-film` 與其他每一列。素材來源先問：這支片另外要配樂、音效或 B-roll 時（工作流自己生成的不算），來源不設預設，規劃時一次問完各用素材庫、AI 生成、程式合成（只有配樂、音效）還是不需要，記進 `TOOL_EVALUATION.md` 的〈素材來源〉表後照做；沒有人可以問就寫「待問」並停在規劃（`video-creation-automation/references/quick-intake.md`〈素材來源〉）。流程與各個關卡（人工關卡 1–3，以及選題、劇本、生成前試映、參考音）、專案入口檔的三 Agent 寫法，以及跟全域語音、STT、生圖規則怎麼接，全部在 [references/production-flow.md](references/production-flow.md)；和其他影片技能共用的規矩（訪談題組、講稿自查、靜音看得懂、樣片先拍最沒把握的一鏡、修改回合與重拍前先報花費、修改紀錄）在同檔〈和其他影片技能共用的規矩〉，人工關卡 3 使用者要改時照它收意見與回報；已拍好的鏡頭要換角色或換頭時，看同檔〈選用：替換已拍好鏡頭裡的角色〉（本機 runtime 或 64GB Apple Silicon Mac，LoRA 下載前先問）；只有一兩個字念錯看〈選用：只換念錯的字〉；重抽修不好的壞鏡看〈選用：最後手段修壞鏡〉，每次都要使用者同意費用與上傳。

不可省略的接法：

- 角色台詞整支片照上游的軟體預設（2026-10-31 起）：上游路線和 `voice-reply` 路線不在同一支片混用（上游自己把念錯的單句改成 `fixed` 不算混用）。有工具（Colab、裝好上游 runtime 的 NVIDIA 電腦，或 64GB Apple Silicon Mac 本機路線）時：H3 拿角色參考音自念（`voice_mode` 預設 `h3_ref`）；抽 2–3 次仍念錯的句子，修法依序（2026-11-15 定案）：只錯一兩個字先換字（`vc_swap.py`）；不行就改單句 `fixed` 固定音軌，先請人錄那一句（限角色參考音本來就是那個人的錄音、本人同意也錄得到；錄好的音檔手動整筆寫進 `voice_picks.json` 再重拍那一鏡），沒人能錄才用 Ming-3.0-TTS（原專案 10-29 起的固定音軌預設），用不了 Ming 時退到 BreezyVoice（上游 `voices`）。條件與 Colab 上的差異見 production-flow〈語音〉。參考音照上游：全部台詞都是 `h3_ref` 時跑 `voices`，用 Breeze TTS 2 設計（非商用授權），或改用本人同意、自己有權利的錄音（放成 `out/voice/ref_<角色>.wav`，錄音內容要和 `film.json` 該角色的 `voice_sample` 一字不差，上游會跳過已存在的檔）。工具無法使用時，才改走 `voice-reply` 與真人克隆路線：完全沒有工具、走雲端 H3 參考模式時，需要的角色聲音改用 `voice-reply` 產生（每個角色先問男聲或女聲），要克隆的聲音走 `voice-reply --breeze-profile`（克隆順序見 `knowledge/聲音生成路由.md`）；整支片改 `fixed` 時不需要參考音。工具無法使用包括：完全沒有 Colab 或 NVIDIA（走 production-flow〈不用 Colab〉）、沒有本機 runtime 且使用者不接受 H3 在 Colab 的授權地區風險，或念錯的句子 Ming、BreezyVoice 都救不回來、也沒人能錄，且使用者同意整支片改走（整支片 `voice_mode` 設成 `fixed`，刪掉已拍好的有台詞鏡頭重拍，經 `scripts/film_voice_reply.py make`、`check` 走 `voice-reply`）。走 `film_voice_reply.py` 時後續 stage 明列且不含 `voices`；語音敏感 stage 會重新檢查模式、報告與 runtime，舊報告不能放行。全片只用一個引擎（由真人擔任的角色除外），交付寫實際引擎。詳見 production-flow〈語音〉。
- 每個角色的 `voice_design` 要寫明性別與年齡；沒寫就先問，不猜。
- 模糊檢查必過：人工關卡 2 前每鏡都跑 `blurcheck.py`（本機門檻 p10 ≥ 1.00），4 步鏡沒過就改 14 步重拍。Mac 的 `film_mac.py run` 自動做，其他電腦手動做，見 production-flow〈這套流程的核心經驗〉。
- 由真人擔任的角色：有工具照上游時，那個人的錄音要有本人同意、自己有權利，才能當角色參考音（上游的規則）。工具無法使用、整支片改走 `voice-reply` 時，由真人擔任的角色在 `film_voice_reply.py make` 加 `--profile 角色=<name>`，經全域克隆路線 `voice-reply --breeze-profile <name>` 念那個角色的台詞，不用先跑 `voices`：使用者指名要那個人的聲音才用，台詞先給本人看過；這個角色自己用一個克隆引擎（克隆順序見 `knowledge/聲音生成路由.md`；這台電腦沒打開 GPU 引擎時就是 Fish Audio 或 Breeze Blue 雲端），失敗就停下，使用者同意後才加 `--local-clone` 整個角色改本機 VoxCPM2，兩條都不通就停，不換成別人的聲音；片尾名單要標示 AI 克隆聲音。做法見 production-flow〈工具無法使用時：voice-reply 固定音軌〉第 4 點。
- 角色定妝照、場景母版與首幀用 `scripts/codex_frames.py` 畫，路線是 Codex CLI → Gemini（AntiGravity CLI）→ 本機 Qwen（2026-11-26 作者決定；提示詞與輸出位置照上游），預設只用 Codex，往下一個換之前先問使用者（2026-11-27 決定；腳本停下印 `ASK` 並以 3 結束，同意後加 `--engines` 接著跑）；本機 Qwen 要 Apple Silicon Mac 與 `media-asset-kit` 的 `qwenimage`、`qwenedit`，其他電腦缺的由上游 Qwen 補；參考圖不能上傳時用 `--engines qwen`。條件與做法見 production-flow〈首幀生圖：Codex → Gemini → Qwen〉。
- 非角色的旁白走 `voice-reply --use narration` 旁白路線。
- 走到 BreezyVoice 備案時，挑配音候選的聽寫依路線不同：Windows 本機 runtime 走 Groq 優先（`groq-pick --enable` 安裝），失敗自動改本機 WhisperX，沒裝或失敗再用 faster-whisper；64GB Apple Silicon Mac 的 `film_mac.py` 路線不經 `groq-pick`，上游 `breezyvoice_pick.py` 的聽寫由 film_mac 交給本機 WhisperX（不能用時 faster-whisper），不上傳；全雲端時在雲端機器上用 faster-whisper，不把金鑰傳上去。交付時回報實際引擎。BreezyVoice 路線會把台詞送到微軟 Edge-TTS 做答案卷：每一片都要使用者當次同意、營利作品不走。程式擋在三個入口：Colab 的 `colab film … --allow-edge-tts`、Mac 的 `film_mac.py run … --allow-edge-tts`、Windows 本機 runtime 跑上游前的 `local_film_setup.py runtime-preflight <片資料夾> <階段…> [--allow-edge-tts]`（結束代碼 0 才跑上游，見 [references/production-flow.md](references/production-flow.md)）。
- Colab 上的片子資料夾必須放在上游副本裡；每個人工關卡與交付時，把成片與審查結果複製到使用者的專案，不只留在副本。
- 成片要給完整的 AI 生成標示（片尾工具名單）。
- 自己寫、會出現在畫面上的中文（字幕、片名卡、字卡、片尾名單、封面字與上架包的標題說明）：中文和英文、數字之間留一個半形空白（「用 MiniMax H3 生成」「第 3 集」），全形標點旁不留；使用者給的原句、引文與工具的正式名稱照原樣。上游流程不查這一項，生成前試映與自審看字卡時逐張核對；上架文字可用 `code-animation-video/scripts/spacing_check.py --text <檔>` 列出漏掉的（有裝才用，只提醒）。

## 停止條件

- 判定這台跑不動本機 runtime，卻被要求在本機生成影像、聲音或影片。
- 本機 runtime：使用者還沒確認授權與地區、下載量、分頁檔三件事。
- Colab：還沒登入（腳本會停）；使用者還沒親口接受 H3 授權地區風險（沒有 `colab-ack` 紀錄，腳本會停）；這次的花費還沒取得同意（沒有 `--yes`，腳本會停）。不替使用者決定這三件事。
- 在 Mac 或小顯卡電腦上直接執行上游 `make_film.py`：它會自己把 H3 送到 Colab、繞過花費關卡；改用 `colab film`。64GB Apple Silicon Mac 經 `media-asset-kit` 的 `film_mac.py` 跑不在此限（H3 換成本機元件）。
- `install` 印出 `STOP：`（目錄被別的東西佔用、`git pull --ff-only` 失敗）；不強制覆蓋。
- 上游 `smoke_test.py`（本機或 `colab smoke`）有任何一步 FAIL；回報那一步，不往下做示範片或正式片。
- 營利用途卻仍用 Qwen-Image 2.1 或 Breeze TTS 2（Codex 補不出來的定妝照改用 Qwen-Image 2.1 也算）。
- `codex_frames.py` 要附的參考圖不能上傳（真人照片沒有本人同意上傳、機密素材）卻仍要送 Codex 或 Gemini。
- 台詞走 `voice-reply` 時，`film_voice_reply.py check` 沒有印出 `ok=yes`、實際 runtime 的 EDL 算法未知或報告已過期，就不跑語音敏感 stage。檢查辨識已知連續修剪與 24fps 對齊算法，時間軸仍以預計 H3 長度估算，不宣稱已驗證實際生成片段。
- 克隆角色的 Breeze Blue 停下後，使用者還沒選要自己領額度重跑，還是加 `--local-clone` 改本機（MacBook Air CPU 一句約 18 分鐘）。
- 參考音來源沒有本人同意。
- 換角色／換頭：新角色或原片沒有使用權利，或使用者還沒同意下載約 390MB 的 LoRA。
- 用 Gemini Omni 修壞鏡：使用者還沒同意這次的費用與上傳。
- RunPod：上一次 `start`／`batch` 沒有正常結束，或上游換掉了原本記著的機器（先 `runpod status`、`runpod stop`，使用者到 RunPod 網頁 Pods 頁確認後才 `runpod-ack --clear-unfinished`）；金鑰不在 `~/.codex/secrets/runpod_api_key`（或群組、其他人有讀寫權限，請設成 600）；使用者還沒親口接受 RunPod 的授權地區風險（沒有 `runpod-ack` 紀錄）；這次的金額還沒取得同意（沒有 `--yes`）；`batch` 沒寫明 `--stop-after` 或 `--keep-running`。註冊、儲值與建金鑰一律由使用者自己做。
- 用 `vc_swap.py` 換字：使用者還沒同意第一次自動下載的 MMS_FA 與 `large-v3`，或片子要營利。

## 驗收

- 安裝：`install` 印出 `RESULT` 行；`status` 顯示同一個 commit；`install-state.json` 記錄硬體、版本、模式。
- 本機 runtime：上游 `smoke_test.py` 全部 OK、示範片由人看過，並已執行 `record-runtime`；`groq-pick --status` 顯示 Groq 優先（實際用到時看 `asr_engine.json`）。
- Colab：`RESULT` 帶 `cli=ok`；使用者登入後 `colab check` 印出剩餘單元；第一次開機後 `colab smoke --yes` 的結果下載到副本的 `setup/smoke_out_colab/`、每一步 OK（Linux 跳過 RTX VSR 是預期），用完 `colab stop` 並回報剩餘單元。
- 一支片：劇本、生成前試映、參考音（走 `h3_ref` 時）與人工關卡 1–3 都有使用者確認、上游自審五遍跑完、片尾有 AI 生成標示，`TOOL_EVALUATION.md` 已通過驗證；codex-review 最後一輪沒有擋下類的意見；上架包 `check_pack.py` 通過；技術自審與使用者驗收分開記在 `out/review/acceptance.md`（沒量的寫「沒量」）；公開前已逐項查過授權並記下日期（production-flow〈交付前檢查〉〈審片與發布前的補充〉）。台詞走 `voice-reply` 時，`film_voice_reply.py check` 印出 `RESULT … ok=yes`，片尾名單寫的是它回報的實際引擎，有克隆角色時另列 AI 克隆聲音。
- 人工關卡 2、3 與交付：有台詞的檔案交給使用者前，照 `voice-reply`〈Verify Before Delivery〉跑完驗證（H3 自念的台詞沒有單句檔，做第 3–5 項），`RESULT PASS` 才給。
- 選用讀本試映（`voice-reply` 路線，不是首幀之前的生成前試映）：已有核准首幀與通過檢查的 `voice-reply` 音檔時，可用 `scripts/table_read.py` 本機輸出 16:9 MP4，先確認節奏與預計總長。它不合成聲音、不呼叫 H3，也不取代成片驗收；用法見 production-flow〈選用：voice-reply 路線的讀本試映〉。
- 維護回歸：`python3 -m unittest discover -s <skill>/tests -v`，離線驗證舊報告／模式覆寫、runtime 未知、兩種修剪與檔案異動拒絕，不產生真實 TTS。

## 三 Agent adapter

- 共用步驟：首幀用同一支 `codex_frames.py`（內部依序呼叫 `codex exec`、`agy -p`、本機 `media_kit.py`）。三個 Agent 都呼叫同一支 `local_film_setup.py`；Colab 一律經它的 `colab` 子指令（自動挑 Python 3.12 以上執行上游腳本，並加上登入、授權地區與花費三道關卡），RunPod 一律經 `runpod` 子指令（授權地區、金額、刪機選擇與上次沒正常結束四道關卡；長指令用背景執行）；台詞走 `voice-reply` 時都呼叫同一支 `film_voice_reply.py`。做片時讀上游副本裡的文件與 `agent/skills/` 五份子技能（`shanshiba-drama` 編劇、`rap-battle` 饒舌對決、`blender-previs` 預演、`codex-review` 外部審核、`upload-pack` 上架包），不另外複製成全域 skill；Apple Silicon Mac 讀 `$MEDIA_KIT_HOME/h3/upstream` 那份（和實際執行的程式同一版）。子技能預設的 9:16 與它自己的階段關卡怎麼處理，見 production-flow〈開一支新片〉第 3 步。
- Codex adapter：sandbox 要能寫 `LOCAL_AI_FILM_HOME`、`C:\AI\tools`、`~/.config/colab-cli`，以及 uv 安裝 Colab CLI 會用到的 `~/.local/share/uv`、`~/.local/bin`、`~/.cache/uv`（Windows 是 `%APPDATA%\uv`、`%LOCALAPPDATA%\uv`、`%USERPROFILE%\.local\bin`），並連到 github.com、api.groq.com、pypi.org 與 Colab（`colab.research.google.com`、`*.googleapis.com`）；用 RunPod 時另要能讀 `~/.codex/secrets/runpod_api_key`、寫 `~/.ssh` 與家目錄的 `.shanshiba_runpod.json`、`.shanshiba_runpod_guard.json`，連到 `rest.runpod.io`、`api.runpod.io` 與租到的機器（ssh）；長時間的 GPU、Colab 或 RunPod 工作用背景執行，自己確認進度。
- Claude adapter：用 Bash 執行；`colab start`、`smoke`、`batch`、`film`、`pull`、`batch-pull` 會跑十分鐘以上，`runpod start`、`batch` 也要好幾分鐘，都用背景執行並等完成通知（RunPod 被逾時砍掉時機器照樣開著扣錢，先 `runpod status`、`runpod stop`）。完成通知不等於做完：自己查 log 最後幾行、ComfyUI `/queue` 是否已空，以及 `clip.mp4` 是否真的出來（上游踩過「通知說完成卻根本沒送出」）。片的專案根目錄放 `AGENTS.md`（由上游 CLAUDE 範本改寫）與只含 `@AGENTS.md` 的薄 `CLAUDE.md`，子技能用 Read 從上游副本讀，不放進 `.claude/skills/`。
- AntiGravity adapter：用終端機工具執行；同樣讀專案 `AGENTS.md` 與上游副本裡的子技能。`runpod start`、`batch` 用背景或長時間執行模式，需要能讀 `~/.codex/secrets/runpod_api_key`、寫 `~/.ssh` 與家目錄的 `.shanshiba_runpod.json`、`.shanshiba_runpod_guard.json`，連到 runpod.io 與租到的機器。
- Fallback：Agent 不能跑 shell 時，使用者在終端機自己跑上面的指令，把輸出貼回來。Colab 登入一律由使用者本人在終端機做。
- 驗證：`status` 與 `RESULT` 行，見〈驗收〉。

## 授權

`scripts/` 由本 skill 作者撰寫。說明文字的出處是 YouTube 頻道「山獅霸的多重宇宙」，GitHub 帳號 mathruffian-dot（<https://github.com/mathruffian-dot>），取自它的 shanshiba-workflow 四個 repo（三個本機版與 Colab 版）的文件。那些文件以姓名標示－非商業性條款釋出（CC BY-NC 4.0，授權連結 <https://creativecommons.org/licenses/by-nc/4.0/>）。本 skill 已改寫、重組，並加上三 Agent adapter、硬體判斷與 Colab 關卡，因此同樣只限非商業使用。上游程式碼為 MIT；Colab CLI 是 Google 的 Apache-2.0 套件；模型與第三方工具各有授權，整理在 [references/licenses-and-limits.md](references/licenses-and-limits.md)。
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_SKILL_MD_0E95F5A366

# local-ai-short-film/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/agents/openai.yaml" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "AI 短片工作流（本機或 Colab）"
  short_description: "先測 VRAM／RAM，再安裝對應的本機版或 Google Colab 雲端版 AI 短片工作流"
  default_prompt: "用 $local-ai-short-film 檢查這台電腦的 VRAM 與 RAM，安裝對應的本機版或 Colab 版。"
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_AGENTS_OPENAI_YAML_DEB9755D27

# local-ai-short-film/references/colab-cloud.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/references/colab-cloud.md")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/references/colab-cloud.md" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_REFERENCES_COLAB_CLOUD_MD_825BB61AB9'
# 用 Google Colab 跑（電腦跑不動 H3 時）

上游第四個 repo `shanshiba-workflow-colab` 和三個本機版是同一套流程，多了 `cloud/`：在自己電腦下指令，向 Google Colab 租一台 G4（RTX PRO 6000 Blackwell，96GB 顯存），把 H3 或整條流程放到那台機器上算，算完把成品下載回來。機器一關，上面的東西全部清空。下面的數字是上游 2026-10-10～11 用 Google AI Pro 帳號實測；Colab 的方案、價格與可用顯卡隨時會變，使用前以副本裡的 `cloud/README.md` 與 Colab 官方頁面為準。

## 授權地區：第一次開機前一定要讓使用者自己決定

- MiniMax H3 的授權不涵蓋美國、歐盟、英國、南韓，複製、執行、散布或展示 H3 與它的產出都算在內。
- 上游開了 30 次 G4，機器全部落在美國（俄亥俄、拉斯維加斯）或荷蘭，一次都沒分到亞洲。L4、A100 偶爾在新加坡，但跑 H3 慢好幾倍、也更貴。
- 授權沒有說「使用地」看人在哪還是機器在哪。權重實際被複製、執行的地方是美國或歐盟的機器，照字面讀，比較可能落在授權外。上游也說這不是法律意見，要使用者自己評估、自己承擔；想確認可以照授權第 II 條寫信問 MiniMax。
- 替代做法：租台灣或日本機房的雲端 GPU，照副本裡 `cloud/vm/` 的安裝腳本自己架（上游沒在那種環境測過）。RunPod 有現成工具，但機房同樣不保證在亞洲，見〈Colab 開不到 G4 時：RunPod〉。
- 所以 Agent 的做法固定是：把上面這幾點講給使用者聽，使用者明確說要用，才執行 `colab-ack --accept-h3-region-risk`。沒有這筆紀錄，`colab` 子指令不會開機。使用者改變主意時用 `colab-ack --revoke`。
- 上游 2026-11-04 起改成機房在美國／歐盟也照常開機、只顯示警語，副本的 `AGENT_SETUP.md` 也要 Agent 不要因此停下。本 skill 不跟：這是使用者要自己承擔的授權風險，上面這道確認維持不變，讀副本文件時以本節為準（Arry 2026-11-28 決定：維持現行寫法，不跟上游）。

不跑 H3 的工作（例如只用雲端做配音或生圖）一樣會在那台機器上下載 H3 以外的模型；預設的完整安裝也會下載 H3。只要開機就視同要用 H3，一律先過上面這關。

## 準備（一次）

1. 方案：Google AI Pro 每月有 200 個 Colab 運算單元（Google One 說明頁：只限網頁版、18 歲以上、家庭方案只發給管理員；免費試用期間不發；依方案的每月扣款日發放）；或在 Colab 買隨用隨付的單元（2026-10-11 價格頁：100 個 US$9.99）。單元 90 天後失效，不要一次買太多。
2. `local_film_setup.py install --tier colab`（硬體不夠時 `install` 會自動選這個）：clone 上游副本，並用 `uv tool install -U google-colab-cli` 安裝 Google 官方的 Colab CLI（Apache-2.0，需要 Python 3.12 以上，uv 會自己準備）。Windows 會再自動執行上游的修補腳本，因為官方 CLI 只支援 macOS／Linux，一啟動就會找不到 `termios`。CLI 更新後要重跑 `install`，修補才會再套上。
3. 登入：**使用者本人**在終端機執行 `colab usage`。它只印出一條授權網址、不會自己開瀏覽器：把網址貼到瀏覽器（或按住 ⌘ 點網址），選有方案（或已買單元）的 Google 帳號、按允許，再把頁面給的授權碼貼回終端機。Agent 不碰這個授權碼；要幫忙時頂多把同一條網址用預設瀏覽器打開。登入後 token 存在 `~/.config/colab-cli/token.json`，`status` 用它判斷有沒有登入。
4. 確認：`colab check` 會印出 CLI 版本與剩餘單元，不會開機。顯示 0 單元時先別開機，見〈常見狀況〉。

沒登入時 CLI 會停在等授權碼，Agent 的 shell 會卡住；所以 `colab` 子指令在找不到 token 時直接停下，請使用者先登入。

## 三種跑法

| 跑法 | 適合誰 | 指令（都經過 `local_film_setup.py colab`） |
| :-- | :-- | :-- |
| 只把 H3 送雲端 | 本機能做首幀、配音（NVIDIA 8GB 以上可配音，12GB 以上可做首幀） | `start --h3-only --yes` → `batch <各鏡 spec.json> --yes`（一次最多 10 鏡）→ `stop` |
| 全雲端 | Mac、沒有 NVIDIA 的電腦 | `start --yes`（完整安裝）→ `smoke --yes` → 每個關卡一段 `film pipeline/<片名> <階段…> --yes`（分段見下方）→ `stop` |
| 本機＋雲端一起跑 H3 | 本機已有可用的 H3 runtime，鏡頭很多（約 20 支以上才明顯快） | 本機版的副本也附同一份 `cloud/`：`install --colab-cli` 補裝 CLI，再 `hybrid pipeline/<片名>/out/h3/S01 pipeline/<片名>/out/h3/S02 … --yes`（路徑以副本根為準，鏡頭要已經有 `spec.json`） |

- `batch` 讀的是上游 `tools/h3_shot.py` 的分鏡 JSON，首幀、配音、參考圖會自動一起打包上傳，成品下載回各 spec 旁邊。路徑以副本根為準（例如 `pipeline/<片名>/out/h3/S01/spec.json`）。上游要開機後才讀 spec，所以腳本開機前先擋下這些情況，都不花單元：spec 或裡面的素材找不到；同一鏡用多人 `voice_refs`（上游 `batch` 不打包，開機後才會失敗，這種鏡只能本機拍）；seed 和上次拍好的一樣（看同資料夾的 `meta.json`，沿用舊 spec 會拍出同一支，要改 `spec.json` 的 `seed`，改 `film.json` 的 `seeds` 對舊 spec 沒有作用）；一次超過 10 鏡（上游實測約 96 MB 一次上傳會失敗，要分批，機器留著，最後一批才加 `--stop-after`）。加 `--stop-after` 會在下載完自動關機。
- 全雲端的 `film` 照上游的人工關卡分段跑，一次一段：短片是 `chars masters frames`（人工關卡 1：首幀總覽）→ `voices`（聽參考音，定案後不換）→ `h3`（人工關卡 2：抽格）→ `amb edl music ending cut review`（人工關卡 3：成片）；饒舌對決是 `songtext yue` → `songs dj audio` → `chars scenes`（定妝）→ `frames` → `audio specs h3` → `audio cut review srt`（見 `rap-battle`）。不給 stage 或一次跨兩段，腳本開機前就擋下並印出分段（上游 `make_film.py` 自己只印提示、不會停）。台詞走 `voice-reply` 的片不跑 `voices`。
- 每段拉回 `out/` 之後先跑那一關的自審，再給人看：在有 `media-asset-kit` 的 Apple Silicon Mac 用 `film_mac.py qa <片資料夾> <關卡>`（`frames`、`h3`、`cut`；片資料夾就是副本裡的 `pipeline/<片名>`），它只用不需要顯卡的工具，報告寫在 `out/review/qa/<關卡>.md`，有上游規定要修到 0 的項目時以 5 結束。Windows 本機 runtime 照 [production-flow.md](production-flow.md)〈自審與拍攝的實測補充〉的同一份工具表手動跑；都沒有就每秒抽格人工看。
- 全雲端時 `film` 會上傳片子資料夾，在雲端跑指定的 `make_film.py` 階段，再把 `out/` 同步回本機。片資料夾路徑只能有文字、數字與 `_`、`-`、`.`、`/`：上游的雲端指令沒有加引號，含空白、括號、`&` 時腳本會先停下。每個人工關卡之間都會下載一次給人看；已經做好的檔會被跳過，被收回或重開的機器從斷點接著做。本機設的 `ONLY`、`ALLOW_REVIEW`、`UPSCALE` 會自動帶上去，其他設定用 `--env KEY=VALUE`；變數名稱含 `KEY`、`TOKEN`、`SECRET`、`PASSWORD`、`PASSWD`、`CREDENTIAL`、`AUTH`、`BEARER`、`COOKIE` 的 `--env` 一律停下，不送到雲端。
- 上傳不是每次都整包：上游 2026-10-29 起先問雲端機器已經有哪些檔，`out/` 底下檔名相同、大小也相同的檔就不再傳（上游實測整包 380 MB 時 Colab 上傳會斷）。`out/` 以外的設定、程式、音檔每次都重傳，因為改過但大小沒變的設定檔只比大小會漏掉。上游的 `film` 就算雲端階段失敗也回成功，原因只留在雲端的 log；經 `local_film_setup.py` 時，腳本會把 log 存成片資料夾的 `out/film.log`，失敗或有鏡頭沒拍出來就回非 0 並印出原因。抓不到這份 log 時也回非 0，要人工看過 `out/` 才往下走。上游看到錯誤訊息就不等了、或下載失敗、`out/` 沒帶回來時，腳本會接著每分鐘看一次雲端（最多 2 小時，機器開著照常扣單元），跑完後自己把 `out/` 打包下載回來。上游等滿 2 小時才放棄時，腳本只再看一次：一段跑滿 2 小時多半是卡住了，由使用者決定繼續等（`colab pull <片資料夾> --wait <分鐘>`）還是放棄。雲端根本沒開跑（解壓或啟動失敗）時回非 0；腳本在上傳完成約 10 分鐘後就會發現，結束上游的空等（見下面的背景監看），不必等滿 2 小時。畫面寫 `out/ 沒有同步回本機` 時不要重跑 `film`：上傳只略過大小相同的檔，本機的舊檔會蓋掉雲端剛做好的新檔，付過費的重拍就沒了。照畫面馬上執行 `colab pull <片資料夾>`，它只等雲端跑完再下載，不上傳、不開機，所以不另外問花費；等待時間從這一段開始上傳算起，合計約 2 小時，已經超過就只看一次；機器閒置約 20 分鐘會被收回，收回後沒拿回來的就沒了。`film` 中途被打斷（關掉視窗、Ctrl+C、Agent 的背景工作停了）時，腳本會在工具資料夾的 `film-pending/` 留下紀錄，下一次對同一個片資料夾跑 `film`、對同一台機器 `colab stop` 都會先擋下，要先 `colab pull`。`film` 開始前也會先確認雲端沒有另一段還在跑。跑 `film`、`pull`、`start`、`smoke`、`batch`、`batch-pull`、`keepalive` 時本機不能睡，因為是靠它持續查詢雲端讓機器不被當成閒置：macOS 上腳本會自動用 `caffeinate` 擋閒置睡眠，但闔上筆電仍會睡；Windows 請使用者自己在系統設定把睡眠關掉。上傳是把本機檔案解壓蓋在雲端資料夾上，不會刪掉雲端那份：機器還開著時，只在本機刪掉 `out/` 的檔，雲端照樣看到舊檔、跳過不做，同步回來時舊檔又回到本機（例外：片資料夾有 `battle.json` 時，`film` 開跑前腳本會比對本機與雲端整個 `out/voice/ming/`，本機改過或刪掉的檔先刪掉雲端那份；本機整個資料夾都不在時不比對，見 `rap-battle`）。要重做某個 `out/` 檔，得讓雲端那份也消失。機器還開著時用 `colab forget <片資料夾> <out/ 底下的檔案樣式…>`：刪掉雲端的檔，把本機的檔移到工具資料夾的 `forgotten/`，不用重開機，接著跑 `film` 就會重做。機器已經關了或要整個重來時，順序是：確認上一段 `film` 已把 `out/` 同步回本機（沒同步回來的東西關機就沒了）→ 把本機要重做的檔移到垃圾桶 → `colab stop` → `start` → 再跑 `film`。機器重開會清空，`film` 會整包上傳本機現況；重開要再付一次安裝的單元，先告訴使用者。
- 同一台機器上有別支片的 `out/` 還沒拿回本機時，`film` 也會擋下：雲端只有一份 film.log，開另一支片之後再拿回前一支，會讀到這一支的紀錄。`film` 之後的接續等待和 `pull` 一樣，從上傳算起合計約 2 小時。`forget` 遇到雲端還有 film 在跑時，雲端和本機的檔都不動。判斷 film 在跑，要 film.log 沒有結束標記、而且跑它的程式還在；程式不在了卻沒有結束標記（多半是機器重啟或記憶體不夠），`pull` 會把已經做好的部分拿回來，停下說明這一段中途停了。停下當時正在拍的鏡可能留下寫到一半的 `clip.mp4`，上游重跑會當成已經拍好，所以先看 `out/film.log` 最後在做哪幾鏡，趁機器還開著用 `forget` 清掉那幾鏡的 `clip.mp4` 再重跑；不重跑就 `stop`，機器開著照常扣單元。`film` 上傳後，腳本也在背景每 5 分鐘看一次雲端：上傳完成 10 分鐘還沒開跑（上游印出 `[colab] 上傳失敗（第 N 次），重試` 之後的重傳期間不算；不印字樣的自動重試看不到）、跑到一半死掉、或機器不在，就結束上游最多 2 小時的空等，交給 `pull` 的同一套處理。
- 中斷後重跑 `start`、`full-setup`、`smoke`、`batch`、`film`：上游重跑時不看雲端是否還在跑上一次的安裝或 smoke，會再起一份，完整安裝還會把所有 ComfyUI 關掉。經 `local_film_setup.py colab` 時，開跑前先查一次雲端。安裝還在跑就等它跑完（最多 60 分鐘，機器開著照常扣單元）再接著做。smoke 還在跑時，`smoke` 等它跑完直接用那次的結果：全部 OK 就下載到 `setup/smoke_out_colab/`、不重跑；`batch`、`film` 也等它跑完，全部 OK 才接著跑，不然停下並說明沒有執行。雲端有 batch 或 film 在跑時，其他子指令不會開始（`film` 照前面的規則）。連不上雲端時一律停下；機器不在時 `smoke` 也停下，因為上游會對不在的機器空等 2 小時。完整安裝中途停了（紀錄裡沒有 `FULL_DONE`）時，`smoke`、`film` 停下，`start` 交給上游整套重裝。
- 完整安裝有步驟印 `FAILED` 時，上游的 `start` 通常看到第一個就停（安裝剛好在同一輪查詢內結束時會照常回成功），安裝腳本卻在背景照樣跑完，最後把機器標成裝好；之後重跑 `start` 只會沿用這個環境，不會補裝。經 `local_film_setup.py` 跑 `start` 時，上游結束後腳本會再查一次：安裝還在背景跑，就說明直接重跑同一個指令（腳本會先等它跑完，不會重裝）；已經裝完而有失敗，就列出失敗的步驟並回非 0。之後的子指令遇到這種機器也會停下，由使用者決定：`stop` 再 `start`（新機器整套重裝，再付一次開機與安裝的單元，先報價），或確認失敗的部分這次用不到（例如用 Suno 時的 YuE2）時，同一行加 `--accept-setup-failures`。腳本會印出接受的清單並在那台機器記下，之後不再為這些失敗停下。只裝 H3（`--h3-only`）時，上游的安裝程式遇到失敗就整個結束，重跑會再付一次安裝費、還可能跳過失敗的那一步；可靠的做法是 `stop` 再 `start --h3-only`。完整安裝時，腳本也在背景每 5 分鐘看一次：安裝程式死了（紀錄沒有 `FULL_DONE`）或機器不在，就結束上游最多 2 小時的空等，並說明重跑會整套重裝（約 1.5 單元），要先報價；重跑 `start` 時，等先前那份安裝的過程中它死了，也會停下重新報價。
- `batch` 上傳後，腳本在工具資料夾的 `batch-pending/` 留紀錄，直到成果放回各 spec 旁邊。中途斷掉（關掉視窗、Ctrl+C、Agent 的背景工作停了、下載失敗）時**不要重跑 `batch`**：上游會用新的批次名稱整批重拍，雲端還在跑時兩批搶同一組 ComfyUI。改跑 `colab batch-pull`，它只等和下載，不上傳也不開機，所以不另外問花費：等雲端那批跑完（從上傳算起合計約 2 小時，已經超過就只看一次，使用者要繼續等就加 `--wait <分鐘>`），把拍好的鏡放回各 spec 旁邊，列出沒拍出來的鏡；除了下面 `--stop-after` 的情況，它不會關機。紀錄還在時，下一次 `batch` 和同一台的 `stop` 都會擋下。機器被收回時，上游會每 15 秒重查、永遠不停；腳本看到機器不在的字樣，或連續約 5 分鐘查不到進度時自己確認機器不在，就結束上游並回報成果沒了。上游等這批跑完也沒有時間上限，所以腳本每 5 分鐘自己看一次雲端：上傳完成後 10 分鐘雲端都沒有解開這一批（解壓或開跑失敗）、批次程式停了、或從上傳算起超過 2 小時還沒寫下完成，就結束上游並說明。後兩種要馬上跑 `batch-pull`（機器閒置約 20 分鐘會被收回）：批次程式停了，它拿回已經拍好的鏡；雲端還在跑，它等到時間到，也會先把已經拍好的鏡拿回來、紀錄留著。它只拿上游已經記錄完成的鏡，不會拿到寫到一半的片段。`batch-pull` 找不到那一批時，會看雲端機器的開機時間與 `/content/jobs` 在不在，多半分得出是上傳完成前就停了，還是機器已經換過一台（那樣成果就沒了）。上游印出重試字樣、重傳上傳檔的期間，不會被當成「沒解開」（不印字樣的自動重試看不到）。加 `--stop-after` 時，同一台機器上還有片沒拿回就先擋下；中途斷掉後由 `batch-pull` 拿回時，只有雲端那批正常跑完才照 `--stop-after` 關機（沒跑完的先不關，方便用同一台重拍；同一台還有片沒拿回時也不關，並說明）。
- 上游的 `film` 會把本機環境裡的 `OPENAI_API_KEY` 自動帶到雲端機器（給它新加的饒舌對決範本畫圖用）。經 `local_film_setup.py colab` 呼叫上游時，這個變數會先被拿掉，`--env` 也擋下名稱像金鑰的變數（見上一條；只看名稱，值本身不檢查，所以不要把金鑰換個名字帶上去）。不經這支腳本、自己直接跑上游 `colab_h3.py` 就沒有這兩道防護，所以一律走 `local_film_setup.py`。片子資料夾裡有 `battle.json` 時，上游會改跑饒舌對決的 `make_battle.py`，流程見全域 skill `rap-battle`；`film` 要明列 stage，`image_backend` 是 `img25` 時畫圖階段會停下，因為金鑰不帶上去。
- 台詞照上游方法時，參考音（`voices`）與 H3 自念都在雲端完成，不經本 skill 的腳本。雲端機器雖然裝了 Ming，上游沒有讓一般短片在雲端呼叫它的指令，所以念錯的句子照上游退到 BreezyVoice：在那一句加 `fixed`，`film … voices --allow-edge-tts --yes` 只念 `fixed` 的句子（台詞會送到微軟 Edge-TTS 做答案卷：先告訴使用者，這一片當次同意才加 `--allow-edge-tts`，沒加腳本會停；`film.json` 標 `"commercial": true` 的營利作品加了也擋），再重拍那一鏡（雲端那份 `clip.mp4` 要先清掉，見上一條的重做順序）。BreezyVoice 也不行時，才停下問使用者要不要整支片改走 `voice-reply`。
- 使用者同意整支片改走 `voice-reply` 時，先刪掉已用 `h3_ref` 拍好的有台詞鏡頭（雲端那份也要清），在本機先跑 `film_voice_reply.py make` 與 `check`，音檔會跟著片子資料夾上傳。`film` 會擋沒給 stage 或含 `voices` 的呼叫（`voices` 會改用 BreezyVoice 重念），`h3`、`amb`、`edl`、`music`、`cut`、`review` 要有通過且之後沒改過的 `check` 才放行。做法見 [production-flow.md](production-flow.md)〈工具無法使用時：voice-reply 固定音軌〉。
- `colab hybrid` 只吃已經有 `spec.json` 的鏡頭，也就是手寫 spec 或重拍。一般範本第一次拍時 spec 在 `h3` 階段才產生，要本機＋雲端一起拍，是在本機 runtime 設 `H3_BACKEND=both` 跑 `make_film.py h3`（一台，前提見下面多帳號那條）。開機前腳本會擋下這幾種情況，都不花單元：路徑或 `spec.json` 找不到、spec 裡的素材不在、本機 ComfyUI 連不上（本機那一半沒有它會很快全部失敗，雲端卻照開）、清單裡的鏡已經有 `clip.mp4`（上游會跳過它，但要不要開雲端是照接力鏡以外的鏡數算；重拍先把舊檔改名），以及上面 `batch` 那條的同 seed 與多人 `voice_refs`。
- 本機＋雲端：上游 2026-10-27 起（10-25 決定），一開跑就照兩邊的速度替雲端預留一份鏡頭（起始估計本機每支約 62 秒、雲端約 30 秒，算出來約三分之二給雲端），從佇列尾巴取；本機只能先做自己那份。原因是舊做法共用一個佇列，雲端第一批還在載模型時本機一直拿，結果本機反而做得比雲端多。
  - 本機做完自己那份，才從預留的前面接手雲端還沒送出的鏡頭；雲端從後面一批批拿（每批最多 8 支，`HYBRID_CHUNK`）。剩不到兩批時，依實測速度估這批該拿幾支，避免雲端一次拿太多、本機早做完空等。預留的拿完後，雲端還會依同樣的估算從本機那份的尾巴繼續拿。
  - 雲端第一批含載模型暖機，不拿來估速度。雲端失敗的鏡頭放回本機那份佇列，本機或雲端之後都可能接手；最後還沒做出來的由本機補做。接力鏡以外的鏡頭少於 8 支（`HYBRID_MIN`）會全部在本機跑；接力鏡一律由本機照順序做。
  - 預設佇列做完就在背景關掉 Colab；雲端那台開機安裝失敗時，上游直接放棄它、不會關機，所以跑完一律用 `colab status` 確認。設 `HYBRID_KEEP=1` 會讓機器留著（方便審片後重抽），照樣扣單元：用完一定 `colab stop`，再用 `colab status` 確認已經沒有這次開的機器還開著（設了 `HYBRID_KEEP` 時，開跑前就開著的同名機器會被上游沿用，關之前先確認那台不是別的工作在用）（上游 2026-10-30 多帳號時漏關第二台、白白扣單元）。這個變數會傳下去，啟用前要先跟使用者講清楚花費。環境裡設了 `COLAB_NAME` 時，關機也要帶同一個 `--name`；直接跑上游、開了多帳號時，第二台以後的名稱是 `<COLAB_NAME>_2`、`_3`…（沒設就是 `h3_2`、`h3_3`），要在那個帳號的家目錄下各自關掉。
  - 想手動調比例，設 `HYBRID_CLOUD_SHARE`（0 到 1 之間，給雲端的比例）。預留功能進上游的同一個 commit 也一併處理了預留只剩 1 支時會多拿、讓程式中斷的邊界情況，所以沒有哪個上游版本帶著這個錯誤。
  - 舊做法的實測：34 鏡比全部本機快約 45%，Colab 用掉約 2 單元。改成預留分配後，上游只實測了兩個帳號同時跑的情況，單一帳號沒有新數字。
  - 上游另外支援同時開好幾個 Colab 帳號（`HYBRID_COLAB_HOMES`，每個帳號各開一台 G4、各扣各的單元）。這要使用者再登入其他帳號，花費也會成倍，本 skill 的花費關卡沒有涵蓋，所以經 `local_film_setup.py colab` 執行時不會把這個變數傳下去，只用目前登入的那個帳號（Arry 2026-11-28 決定：維持現行寫法，不跟上游開多帳號）（同帳號第二台另用 `--machines`，見〈開機前先估要開幾台〉）。本機 runtime 直接跑上游 `make_film.py h3` 時不經這支腳本：先確認環境裡沒有 `HYBRID_COLAB_HOMES`；有設 `H3_BACKEND=both` 也表示會開 Colab，要照本節先過授權地區與花費這兩關。
  - 開跑後看 log，確認雲端真的接到鏡頭。上游遇過 Colab 開機失敗後靜靜改成全部本機跑，多花約 3 小時；沒接到就告訴使用者。新副本還有一種情況會跳過雲端：同名機器已經開著（log 寫「同名 session 已經開著」），因為那可能是別的工作的機器，做完的 `stop` 會把它關掉。確定是自己用 `HYBRID_KEEP=1` 留下的，才設 `HYBRID_KEEP=1` 或 `COLAB_REUSE=1` 接著用。沒設的話，那台不是這次開的，跑完不要關它（確定是自己留著、不用了再自己關）：腳本開跑前會先查同名機器，開跑、結束與按 Ctrl+C 中斷時列出這次要關的機器（查不到時列出全部，並提醒 log 有「同名 session 已經開著」的那台不要關）。`HYBRID_KEEP` 只要有值（連 `0` 也算），上游就會沿用已經開著的同名機器，值不是 `1` 時做完還會把它關掉。

## 開機前先估要開幾台（新副本才有，上游 2026-11-06 起）

鏡頭多、而且每鏡的 `spec.json` 已經存在時（手寫的分鏡，或要大量重拍、`out/h3/<鏡>/` 留有上次的 spec），先用副本的 `cloud/colab_plan.py` 估算，把結果報給使用者，同意後再開機。

一般範本的 spec 是 `h3` 階段當場產生，全雲端時更是在雲端機器上才寫，所以第一次拍之前沒有 spec：對片資料夾跑會得到 0 鏡，傳 `film.json` 會被當成一支預設 4 秒的鏡頭，這兩種結果都不能拿來報花費。這時改用下面〈花費與時間〉的每鏡數字乘上鏡數估算。

```bash
python3 <副本>/cloud/colab_plan.py <spec.json、鏡頭資料夾或清單.txt …> --no-query   # 不查餘額，離線估算
python3 <副本>/cloud/colab_plan.py <…同上…> --local busy                             # 只用雲端（Mac、沒有 runtime 的電腦）
```

它讀每鏡的秒數、步數與解析度，列出各台數的總時間和單元，不開機、不花單元。2026-11-27 在 Mac 上用 `--no-query --local busy` 離線實跑：19 鏡的對決測試片列出 1 台 15.7 分／2.3 單元、2 台 10.2 分／3.1 單元，0 秒跑完，最後也照樣印出下面要忽略的開機指令。其餘幾點依上游程式，未實跑：

- 沒有 `--no-query` 時會跑 `colab usage` 查餘額；還沒登入時可能卡到 120 秒逾時，先用 `colab check` 確認已登入。`colab` 不在 PATH 時餘額會顯示 `?`。Windows 把 `python3` 換成 `py -3`。
- `--local auto`（預設）只看 ComfyUI 佇列和 `nvidia-smi`，查不到就當本機有空。Mac 或沒有 runtime 的電腦一定要加 `--local busy`，否則表格會把根本跑不了的本機算進去。
- 速度係數用上游的 RTX 5090 校正（G4 約 1.5 倍本機、開機約 3.7 分、每台約 9 單元／小時），本機是 16GB 顯卡時，本機時間和建議台數都要打折看。傳資料夾時，環境音鏡（`out/h3/<鏡>_amb/`）也會算進去，只重拍幾鏡時改傳那幾鏡的 spec。
- 建議的停止條件是「多開一台，每多花 1 單元要省至少 5 分鐘」。
- **不要照打它最後印的指令**：那些指令會設 `HYBRID_COLAB_HOMES` 或 `COLAB_HOMES`，或直接跑 `hybrid_h3.py`、`colab_only.py`、`colab_h3.py`，繞過本 skill 的授權與花費關卡。一律走 `local_film_setup.py colab`。預設一台，建議超過一台時，把一台那列的時間與單元一併報給使用者。
- **同帳號開第二台**：要同時符合三件事，腳本會檢查：本機＋雲端一起跑、本機 runtime 已通過 `record-runtime`（重跑 `install` 會清掉這個紀錄，要再跑一次）、每鏡的 `spec.json` 已經存在。所以只適用手寫 spec 或重拍（重拍要先把舊 `clip.mp4` 改名，並逐鏡改 `spec.json` 的 `seed`）；一般範本第一次拍沒有 spec，`make_film.py` 也沒有只產 spec 的階段，這時維持一台。使用者同意兩台合計的花費（上游 11-06 實測約 20 單元／小時）後，執行 `colab hybrid --machines 2 pipeline/<片名>/out/h3/S01 … --yes`，路徑以副本根為準；接力鏡（spec 有 `first_clip`）以外少於 8 鏡（`HYBRID_MIN`）不會開雲端。最多兩台，第二個帳號仍不放行。`hybrid` 不接受 `--name`，要換 session 名稱改設環境變數 `COLAB_NAME`。佇列做完會自動關機；設了 `HYBRID_KEEP=1`、中途中斷或雲端開機安裝失敗時，這次開的機器要自己關（兩台就各關一次）：沒設 `COLAB_NAME` 時是 `colab stop`、`colab --name h3_2 stop`，設了就是 `colab --name <COLAB_NAME> stop`、`colab --name <COLAB_NAME>_2 stop`，再用 `colab status` 確認。沒設 `HYBRID_KEEP` 也沒設 `COLAB_REUSE=1` 時，開跑前就開著的同名機器不是這次開的，上游沒用也沒關，不要關它。全雲端沒有本機 H3，維持一台。

## 花費與時間（上游實測）

| 項目 | 數字 |
| :-- | :-- |
| G4 開著的費用 | 每小時約 8.9 單元（隨用隨付換算約 NT$30） |
| 只裝 H3 的開機 | 約 3.5–4 分鐘、約 0.55 單元 |
| 完整安裝（語音三環境、ComfyUI 全套、字型、所有模型） | 約 10.5 分鐘、約 1.5 單元（2026-10-10 實測；上游 2026-10-29 起另外下載 YuE2 歌曲模型約 4.0GB 與 Ming-3.0-TTS 約 3.0GB、並裝 Ming 的 ComfyUI 節點，上游饒舌範本 2026-10-29 在 Colab 實測含這些下載的完整安裝 564 秒） |
| H3 每鏡（90 格、DMAD 4 步） | 約 42 秒；兩個 ComfyUI 錯開跑每小時約 123 鏡、每鏡約 0.07 單元 |
| 30 鏡短片的 H3 | 約 20 分鐘（含開機）、約 3 單元 |
| 全雲端做完一支範本短片（38.5 秒 1080p） | 約 54 分鐘、約 8 單元 |

- 模型（只裝 H3 約 55GB）由 Colab 機器自己下載，不走使用者家裡的網路；上傳下載的只有首幀、配音與成品，一批打包成一個 zip。
- 單一鏡頭在 G4 上的速度和 RTX 5090 本機差不多，成品肉眼一致（上游比對 PSNR 45.9 dB）。L4、A100 又慢又多花單元，**只用 G4**；T4 記憶體不夠，H100 用 AI Pro 帳號開不了。

## 開著的機器

- 最後一次下指令後約 20 分鐘沒動作，Colab 會把機器收回；上面有程式在等也一樣。被收回或 `stop` 之後，重新 `start` 就好，`film` 會從斷點接著做；饒舌對決照 `rap-battle`〈跑在哪裡〉第 4 點（先移走可重生的檔、每次 `h3` 都列 `ONLY`）。
- 審片約 15 分鐘內能回來就留著（上游的判斷），超過就先 `keepalive`；要更久用 `keepalive --minutes N --yes`（照樣扣單元）。
- 忘了關最多浪費約 3 單元，但**用完一律 `colab stop`**（`hybrid` 照腳本列出的機器關，開跑前就開著、上游沒用的同名機器不要關），並回報剩餘單元。

## 這套跑法的限制

- **片子資料夾要放在上游副本裡**（`<副本>/pipeline/<片名>/`），`film` 只接受副本內的路徑。副本在 `LOCAL_AI_FILM_HOME`（本機可重生資料區），所以每個人工關卡與交付時，把 `film.json`、劇本、`out/cut/` 的成片、`out/review/`（含 `qa/` 的自審報告與 `acceptance.md`）和 codex-review 的 `review/codex/` 複製到使用者的專案（例如 `100_Todo/projects/<片名>/`），不能只留在副本裡。
- 雲端跑出來的 `out/*.json` 存的是雲端路徑；要在本機接著跑剪接，前面那幾段得在本機重跑。最簡單的做法是全程在雲端做完。
- Linux 上沒有 RTX VSR，雲端放大改用 lanczos（預設）或 FlashVSR。片尾名單會自動寫明在 Colab 執行。
- 上游的 `make_film.py` 在本機偵測到顯卡跑不動 H3 時，會**自己**把 h3 階段送到 Colab。所以在 Mac 或小顯卡電腦上，不要直接在本機執行 `make_film.py`；一律透過 `colab film`，花費才會先被擋下來問過。
- 挑配音候選的聽寫（只在走到 BreezyVoice 備案時才有這一步）：全雲端時在雲端機器上用上游的 faster-whisper（GPU），**不把 Groq 金鑰傳到雲端機器**，所以這段不是 Groq 優先。交付時照實回報。只有配音在本機做（NVIDIA 8GB 以上）時，才適用 production-flow 的 Groq 優先挑音。
- `start`（完整安裝）會把副本 `pipeline/` 底下所有片資料夾 `out/` 以外的檔（歌、錄音、設定）一起傳到 Colab；私人素材不要放在副本裡別的片資料夾。

## 常見狀況

| 狀況 | 處理 |
| :-- | :-- |
| `colab` 指令一執行就因 `termios` 失敗（Windows） | 重跑 `install --tier colab`，會再套一次修補 |
| 偶爾 `Connection was lost` 或等回覆逾時 | 上游會自動重試；長工作本來就在雲端背景跑，再查進度即可 |
| 下載模型時 Hugging Face 回 429（被限速） | 等幾分鐘再重跑，下載清單會從斷掉的地方接續。給 `HF_TOKEN` 能放寬限速，但 `--env` 傳不進去（這個 skill 會擋）：要用就請使用者自己在 Colab 的密鑰設定加，Agent 不經手 token |
| 回 503／502、大檔上傳到一半斷掉，或批次查進度失敗就整個中斷 | 上游 2026-11-01 起把 503／502 也列入自動重試，上傳與下載各最多試 4 次（間隔逐次拉長），查進度沒拿到回應時只跳過這一輪、不當成雲端出錯。舊副本沒有這些處理：先 `install` 更新副本；批次被誤判中斷時，雲端那批通常還在跑：不要重送也不要重開機，改跑 `batch-pull` 等它跑完、拿回成果（依上游程式與說明，未實跑） |
| 回報 `Session … not found` 或 `appears to be lost` | 機器被收回了，重新 `start` |
| `start`、`smoke`、`batch` 跑到一半被中斷 | 重跑同一個指令，腳本會先等雲端那份跑完；`batch` 改跑 `batch-pull`，見〈三種跑法〉 |
| 開機被拒 | 這個帳號開不了該型號，或單元不夠；先 `colab check` |
| 登入成功但 `colab check` 顯示 0 單元 | 依序確認：登入的是不是訂閱 Google AI 方案的那個帳號；是不是家庭方案的管理員（成員不發）；方案是不是還在免費試用（試用期間不發）；Google One〈福利〉頁有沒有列出 Colab，沒有就是權益還沒推送到這個帳號（Google 2026-09-22 宣布後說會在幾週內陸續開放給支援國家，台灣在支援清單內）。推送後依方案的每月扣款日發放。急用可在 Colab 買隨用隨付單元。單元變多之前不開機 |
| 中途要停本機＋雲端 | 停掉本機程式後，Colab 上那批還在算，要另外關機：照腳本中斷時列出的指令關這次開的機器（兩台各關一次，設了 `COLAB_NAME` 要帶 `--name`）；開跑前就開著、上游沒用的同名機器不要關 |

## Colab 開不到 G4 時：RunPod（上游 2026-11-13 起）

上游 11-10～12 開 Colab G4 一直回 503，於是加了 `cloud/runpod_h3.py`：在自己電腦下指令，用 RunPod 的 API 租一台 RTX 5090 或 RTX PRO 6000，裝好 ComfyUI＋H3（和 Colab 同一支 `cloud/vm/setup_h3.py`），批次拍完把成品下載回各 spec 旁邊，再刪機。只負責 H3，跟上面的「只把 H3 送雲端」同一種跑法；首幀、配音與剪接照舊在本機或 Colab 做。工具只用標準函式庫和系統內建的 ssh，Mac 也能下指令。

**和 Colab 最大的差別是花真錢**：RunPod 沒有每月免費單元，從使用者自己的儲值按小時扣，**從開機到刪機一直計費**；刪機後模型也跟著消失，下次開機要重下約 55 GB。

**使用者自己做的準備（Agent 不代做）**

1. 到 RunPod 註冊、儲值（付款由使用者在 RunPod 網頁上自己完成）。
2. 在 RunPod 設定頁建一把 API 金鑰：REST 的 Pods 給 Read／Write，GraphQL 給 Read 就好，Serverless 不用勾。
3. 金鑰存成 `~/.codex/secrets/runpod_api_key`、權限 600（`chmod 600`）。不要貼進聊天、repo、`.env` 或 Obsidian；腳本只把這個檔案的路徑交給上游，自己不讀內容；環境變數裡的 `RUNPOD_API_KEY`、`RUNPOD_KEY_FILE` 一律不傳給上游，所以只會用到這一把。這個檔要是真正的檔案（不能是捷徑）、擁有者是自己，否則腳本停下。
4. 授權地區：RunPod 的機器可能落在任何國家。上游 11-13 查到亞洲機房的 5090／PRO 6000 都沒有空機，實際分到冰島與羅馬尼亞（羅馬尼亞在歐盟）。上游工具開機後會印出機房國家，落在授權排除地區時只顯示警語、照樣繼續。所以跟 Colab 一樣，先把〈授權地區〉那幾點講給使用者聽，使用者明確說要用，才執行 `runpod-ack --accept-h3-region-risk`（`colab-ack` 不算數，要另外確認；`--revoke` 撤銷）。

**指令**（都經 `local_film_setup.py runpod`；四個版本的副本都有同一支 `cloud/runpod_h3.py`，但要是 11-13 之後的版本，舊副本先 `install` 更新）：

| 指令 | 會不會扣錢 | 說明 |
| :-- | :-- | :-- |
| `runpod check` | 不扣 | 金鑰權限、餘額、兩種顯卡的庫存與單價 |
| `runpod start [--gpu 5090\|pro6000] --yes` | 扣 | 只開機與安裝，約 4 分鐘 |
| `runpod batch <各鏡 spec.json> --stop-after --yes` | 扣 | 沒有開好的機器就先開；拍完下載並刪機 |
| `runpod batch <…> --keep-running --yes` | 扣 | 拍完機器留著給下一批；最後一批改用 `--stop-after`，或另外 `runpod stop` |
| `runpod status` | 不扣 | 這個工具開的那台還在不在 |
| `runpod stop` | 不扣（停止計費） | 刪掉上游記著的那一台；刪不掉就請使用者到 RunPod 網頁的 Pods 手動 Terminate |
| `runpod-ack --clear-unfinished` | 不扣 | 上一次沒正常結束後，使用者到網頁確認過才執行，解除下一段的擋下 |

- 會扣錢的 `start`、`batch` 沒有 `runpod-ack` 紀錄就停；有紀錄也會先印出預估花費並停下，Agent 把金額告訴使用者、取得同意後，同一行加 `--yes` 再跑。`batch` 一定要寫明 `--stop-after` 或 `--keep-running`，不讓機器在沒人注意時留著。
- 只接受完整的選項名稱（`--gpu`、`--disk`、`--stop-after`、`--keep-running`），縮寫一律停下；`--disk` 要在 100–500（GB）之間（本 skill 自訂的範圍；上游預設 120，模型約 55 GB）。spec 用到的素材找不到、seed 和上次拍好的一樣、用了多人 `voice_refs`、一次超過 10 鏡，開機前就停（沿用 Colab `batch` 的檢查與上限）。
- **被中斷或失敗後不要直接重跑**（和 Colab「重跑同一個指令」相反）。上游有兩個時候會留下沒人管的機器：
  - 租機請求一送出就開始計費，但要等拿到連線位址（最多約 10 分鐘）才寫進狀態檔；這段時間失敗、逾時或被中斷，機器開著卻沒有紀錄，`runpod status`、`runpod stop` 都看不到。
  - 記著的那台沒裝好、已經不在，或查詢時 API 暫時出錯，上游會直接另租一台、改記新的那台。
- 所以腳本這樣擋：
  - 上一次 `start`、`batch` 只要不是正常結束（失敗、逾時、被中斷或被強制結束都算），之後會扣錢的指令一律停下，不看上游有沒有狀態檔。這筆紀錄放在家目錄的 `~/.shanshiba_runpod_guard.json`，和上游的狀態檔一樣是整台電腦共用，換 `--home` 或換 Agent 都看得到。
  - 這次跑完，上游原本記著的機器不見了（另租了一台，或紀錄被刪掉卻不是正常的 `--stop-after` 結束），腳本會印出舊機器的 pod id，並同樣擋下之後的指令。
  - 解除的步驟：先 `runpod status`，有記著的機器就 `runpod stop`（上一次是 `batch` 下載成品時失敗的話先別 stop，見下方下載那條）；再請使用者到 RunPod 網頁的 Pods 頁，把沒有要用的機器全部 Terminate；使用者確認後、而且沒有別的 `start`／`batch` 正在跑時，才執行 `runpod-ack --clear-unfinished`。這道和 `--yes` 一樣靠流程約束：Agent 不能自己替使用者確認。上一次開始不到 80 分鐘（30 分鐘＋10 鏡×5 分鐘的上限）、還沒記到結束（可能還在跑）時，腳本會拒絕清除；確定那個程式已經不在了才加 `--process-gone`。`runpod stop` 本身不會解除，因為它看不到沒有紀錄的機器。
- 每次 `start`、`batch` 結束而機器沒刪時，腳本會提醒先 `runpod status`、用完 `runpod stop`；之後跑 skill 的 `status` 也會離線列出上游還記著的機器與沒正常結束的紀錄。用過 `start` 或 `--keep-running` 的工作階段，結束前一定要 `runpod status` 確認機器已刪；沒正常結束時會另外提醒到網頁確認。Agent 交付時回報實際開了多久、用了哪種顯卡。
- 上游記著一台已開的機器時，預估花費以那台的顯卡計價（上游會沿用它，不看這次的 `--gpu`）。
- 已知的保守誤報：`batch` 只要有一鏡失敗，上游就以失敗結束，腳本也會當成沒正常結束而擋下下一批（即使機器還能用或已經刪了），照解除步驟確認後再繼續。
- 重跑 `install` 會保留 RunPod 與 Colab 的授權地區確認。
- 上游工具會在使用者家目錄建一把專用的 SSH 金鑰（`~/.ssh/id_ed25519_runpod`，沒有設密碼）與狀態檔（`~/.shanshiba_runpod.json`），同一時間只記一台；`stop` 會刪掉這個狀態檔。連線時不核對主機指紋（`StrictHostKeyChecking=no`），因為每次租到的都是新機器；不要把這把金鑰拿去別處用。
- `batch` 下載成品途中失敗時，成品還在機器上；先不要 `stop`（刪機會連成品一起刪）。上游沒有只重新下載的指令，「重試」就是在同一台機器上重跑那批 `batch`（會再拍一次、再計費），重跑前照上面的解除步驟確認 Pods 頁、執行 `runpod-ack --clear-unfinished`；請使用者決定要重跑還是放棄成品再 stop。
- 上游等安裝、等批次都沒有時間上限，機器卡住時會一直等、一直扣錢。腳本替會扣錢的指令加了上限：`start` 30 分鐘，`batch` 再加每鏡 5 分鐘（正常開機約 4 分鐘、5 秒鏡約 1 分鐘）；超過就結束上游程式、記成沒正常結束，照上面的步驟處理（機器可能還開著）。
- `start`、`batch` 要好幾分鐘：Agent 用背景執行並等完成通知，不要讓工具逾時先把它砍掉。被強制結束時機器照樣開著，上游程式也可能還在跑；腳本會把這次記成沒正常結束。

**上游實測（2026-11-13，模型常駐、torch 2.14）**：RTX 5090（冰島）每小時 US$1.39，5 秒 DMAD 一鏡 70 秒；RTX PRO 6000（羅馬尼亞）每小時 US$2.82，59 秒；畫面和本機 5090 同 seed 看不出差別。換算 5 秒鏡每支約 US$0.03（5090）、US$0.05（PRO 6000）。腳本的預估用這組數字，單價會變，以 `runpod check` 當下印出的為準。

**上游踩到、工具已處理的坑**：RunPod 範本的 torch 版本太舊會讓 H3 慢將近一倍（工具先升級 torch）；Ubuntu 24.04 拒絕系統 pip 安裝；沒有 ffmpeg；網頁上常顯示沒空機，改用 API 開機、開不到再試 Community 機房。另外同樣是 5090，PCIe 太舊的機器會慢將近一倍（5090 的 32 GB 裝不下整個 H3，要邊算邊搬權重），工具開機後會印出 PCIe 代數並警告；要穩定就用 `--gpu pro6000`（96 GB 不用搬）。以上依上游程式與 `cloud/README.md`，本機沒有實跑過。

## 上游檔案在哪

副本的 `cloud/README.md`（操作、實測、踩坑）、`docs/hardware.md`（Colab 各型號實測）、`cloud/colab_h3.py`（開機、批次、全雲端）、`cloud/hybrid_h3.py`（本機＋雲端）、`cloud/runpod_h3.py`（RunPod）、`cloud/vm/`（在雲端機器上執行的安裝與批次腳本）。
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_REFERENCES_COLAB_CLOUD_MD_825BB61AB9

# local-ai-short-film/references/hardware-tiers.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/references/hardware-tiers.md")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/references/hardware-tiers.md" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_REFERENCES_HARDWARE_TIERS_MD_829165D3B1'
# 硬體分級與判斷

本機三版的數字整理自上游三個本機 repo 的 `docs/hardware.md`（上游在一張 RTX 5090＋96GB 的電腦上實測，再用佔住顯存與記憶體的方式模擬較小的配置）。要看完整表格與原始數據，讀副本裡的 `docs/hardware.md`；模擬較小配置的原始數據 `setup/16gb_sim/` 只在 32GB 版的副本裡（Colab 版刪掉了這個資料夾）。第四個 Colab 版的硬體是租來的雲端機器，見文末〈Colab 版〉。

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

以下任一項成立就不裝本機 runtime，`install` 自動改選 Colab 版（只要一份參考副本時加 `--tier 32gvram-64gram`）：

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

不需要顯卡的部分照樣在本機做：用上游 `agent/skills/shanshiba-drama` 寫劇本與鏡表、規劃角色設定、讀規則與自審清單、填 `film.json`。生成影像、聲音、影片、放大有三條路：Colab 全雲端（下一節）、`media-asset-kit` 的 MiniMax 雲端 API 加 `voice-reply` 配音（見 production-flow〈沒有 NVIDIA 的電腦〉），或搬到符合需求的 Windows 電腦。

## Colab 版

上游 2026-10-10 在 Colab（Google AI Pro 帳號）量的結果，同一個 90 格對白鏡頭、DMAD 4 步：

| Colab 機型 | 顯存／記憶體 | 每小時單元 | 每鏡秒數 | 結論 |
| :-- | :-- | :-- | :-- | :-- |
| G4（RTX PRO 6000 Blackwell） | 96GB／176GB | 約 8.9 | 約 42 | 唯一建議：最快，每鏡也最省單元 |
| A100 40GB | 40GB／83GB | 約 5.3 | 210–270 | 慢 4–5 倍，每鏡單元約 3 倍 |
| L4 | 22.5GB／52GB | 約 1.5 | 310–400 | 每鏡單元反而比 G4 多 |
| T4 | 15GB／12GB | 約 1.1 | 跑不了 | 記憶體不夠 |

- G4 和 RTX 5090 是同一顆晶片、記憶體頻寬相同，單鏡速度差不多，成品與 5090 本機肉眼一致。
- 上游的 G4 預設設定：模型留在顯存、開兩個 ComfyUI 各保留 46GB 顯存、第二個晚 30 秒開工（同時載入文字編碼器會撞滿顯存），每小時約 123 鏡。
- 機房實測只在美國或歐盟，屬 MiniMax H3 授權排除地區；第一次開機前的處理見 [colab-cloud.md](colab-cloud.md)。
- 本機有 NVIDIA 8GB 以上可以自己做角色參考音與 BreezyVoice 備案、12GB 以上可以做首幀，只把 H3 送雲端；`detect` 會提示這個分工，但本 skill 沒在這種配置驗證過。
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_REFERENCES_HARDWARE_TIERS_MD_829165D3B1

# local-ai-short-film/references/licenses-and-limits.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/references/licenses-and-limits.md")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/references/licenses-and-limits.md" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_REFERENCES_LICENSES_AND_LIMITS_MD_4C65BA6A30'
# 授權與使用限制

整理自上游 `THIRD_PARTY_NOTICES.md`（上游依各官方頁面查核）。這不是法律意見；條款會變，正式使用前讀副本裡的最新版與各模型官方頁面。上游 repo 不含任何模型權重，權重由安裝流程從各官方來源下載，使用者下載時就要接受各自的授權。

## 先確認的四件事

1. **非商業預設**。下面三個元件只能非商業使用；有廣告、贊助、會員收入或接案就算營利：
   - Qwen-Image 2.1（Qwen Research License）：角色定妝照、場景母版、LoRA 首幀。本 skill 2026-11-26 起這些圖依序用 Codex CLI、Gemini 畫，Qwen-Image 2.1 只補兩者都沒畫出來的那幾張；有用到它的片才受這條限制。
   - Breeze TTS 2（BreezeBlue 研究與非商業授權，自己架設產生的聲音也算）：只用來設計角色參考音。條款也禁止拿它的產出訓練其他模型。
   - YuE2：選配的歌曲模型，CC BY-NC 4.0。
2. **H3 的使用地區**。美國、歐盟、英國、南韓不在 MiniMax H3 的授權範圍內，在那些地區散布、展示 H3 或它生成的內容也一樣。公開影片在那些地區看得到屬於灰色地帶，由使用者自行評估。**用 Colab 跑時更直接**：G4 機器實測都在美國或歐盟，權重就在那裡被複製、執行；要不要用由使用者決定並承擔，處理方式見 [colab-cloud.md](colab-cloud.md)〈授權地區〉。
3. **AI 生成標示**。MiniMax H3 與 MiniMax Music 3 要求公開內容清楚標示為機器生成；商業產品還要顯著標示模型名稱。
4. **不得冒充真人**。VoxCPM2、Breeze、H3 都禁止未經同意模仿真人的臉或聲音；BreezyVoice 的參考音只能用自己有權利的聲音。

## 營利時怎麼換

| 環節 | 預設（非商用） | 營利時的方向 |
| :-- | :-- | :-- |
| 定妝照、場景母版與 LoRA 首幀 | Codex CLI 生圖（OpenAI 條款）；使用者同意後才換 Gemini（Google 條款）、再換 Qwen-Image 2.1 | 只用 Codex 或 Gemini 畫（`--engines codex` 或 `codex,gemini`，不加 `qwen`）；或改用雲端 OpenAI Image 2.5（上游的 `tools/img25.py`），或另向 Qwen 申請商用授權 |
| 首幀（附參考圖） | Codex CLI 生圖 → Gemini → 補缺用 Qwen-Image-Edit 2511 | 不用換（Codex 照 OpenAI 條款、Gemini 照 Google 條款，Qwen-Image-Edit 是 Apache-2.0） |
| 角色參考音 | Breeze TTS 2 | VoxCPM2 文字聲音設計，或自己有權利的真人錄音 |
| 台詞配音 | H3 自念；念錯的句子用原專案 10-29 起的新預設 Ming-3.0-TTS（MIT），用不了時 BreezyVoice（Apache-2.0） | 不用換 |
| 挑音的發音對照 | edge-tts | 自己錄標準音，或只靠聽寫挑；微軟朗讀服務沒有公開授權第三方使用 |
| 聲調審核、換字找位置、讀音自審（上游 `pron_check.py`、`vc_swap.py`、`pron_guard.py`） | MMS_FA 強制對齊（CC-BY-NC 4.0） | 不用這幾支工具，或換可商用的對齊器 |
| H3、Music 3 | — | 不用換，但要遵守地區限制、AI 標示與商業標示 |

上游說明替換後的整條流程沒有重新測過，第一次營利用途的片要先小樣本驗證。

## 公開前逐項查核（原專案團隊的公開教學影片第 4 集，2026-11）

上面是做片前就要知道的限制。片子要公開前，再把這支片**實際用到**的東西逐項查一次，因為條款會改：

| 對象 | 查什麼 |
| :-- | :-- |
| 每個模型（生圖、影片、聲音、音樂各自分開查） | 能在哪些地區用、能不能營利、公開時要不要標示 AI 生成或模型名稱 |
| 經手的每個服務（例如透過 Kie.ai 用 Suno、在 Colab 跑 H3、MiniMax 雲端 API） | 同樣三題，看服務自己的條款；模型和服務兩邊都要符合 |
| 發布平台 | 上傳時要不要揭露 AI 生成。YouTube 對看起來像真實拍攝的 AI 內容有上傳時的揭露選項，以上傳當時的平台規定為準；上游子技能 `upload-pack` 的上傳設定把「經變造或合成的內容」設成「是」，說明欄附它的 AI 生成揭露文字（見 [production-flow.md](production-flow.md)〈上架包〉）。臉書的發文框預設把 AI 標籤關著（上游 `upload-pack` 的 `references/upload.md`），使用者上傳時要手動打開；同樣以上傳當時的平台規定為準 |
| 送審用的外部服務 | 上游子技能 `codex-review` 會把計畫、腳本、字卡、總表或程式送到 OpenAI（Codex 是主 Agent 時改送 Anthropic 或 Google）。每支片第一次送審前列出要送的材料、先問使用者一次；同一支片後續複審不再問；含個資或使用者標成機密的先走 `deid` 或不送（見 [production-flow.md](production-flow.md)〈外部審核（codex-review）〉） |

- 每一項記下查核日期與看的是哪個頁面，一律寫在片資料夾的 `out/review/`，交付說明指向它。之後重新公開或改成營利用途時，照當時的條款重查，不沿用舊結論。
- 要營利卻看不懂條款時，請使用者找懂法律的人確認；本檔不是法律意見。

## 其他要知道的授權

- MiniMax H3 與 Music 3：可商用，年營收超過 2,000 萬美元要另取書面授權；不得用產出改進其他 AI 模型。DMAD LoRA 與 H3 ControlNet 沿用 H3 授權。
- MMS_FA（torchaudio 內建的強制對齊模型，第一次執行時自動下載）：CC-BY-NC 4.0，不能商用（2026-11-09 讀過 torchaudio 官方頁）。只用來算時間，不產生聲音。
- Apache-2.0：Qwen-Image-Edit 2511、VoxCPM2、BreezyVoice、g2pW、FlashVSR、H3 用的 Qwen3-VL 文字編碼器。
- 授權不明（只附連結、不轉散布）：BS-RoFormer 分軌模型、幾個動作 LoRA、換頭 LoRA（Alissonerdx `head_swap`）。
- 換角色 LoRA（Alissonerdx `body_swap`）：BFS Character Swap Community License 1.1，可商用、做出的影片可公開或販售；年營收超過 100 萬美元的組織商用時要標示作者與 LoRA 並附模型頁連結；不能單獨販售權重，也不能做成 API 或 SaaS 服務（2026-11-06 讀過模型頁上的授權全文）。用法見 [production-flow.md](production-flow.md)〈選用：替換已拍好鏡頭裡的角色〉。
- ComfyUI 與 FlashVSR 節點是 GPL-3.0；上游 `tools/flashvsr_cli.py` 因為直接 import 它們，該檔也是 GPL-3.0-or-later。nvidia-vfx 是 NVIDIA 專有授權，由使用者自行安裝。
- `sfx/` 的 58 個音效是 Freesound CC0，可商用、免標示。
- Apple Silicon Mac 本機路線另外用到的（`media-asset-kit`，2026-11-26）：unsloth 的 H3 GGUF 沿用 H3 授權；ComfyUI-H3-FaceRefine 是 MIT；NativeAudioLock 沒有授權檔，只在本機用、不轉散布；ultralytics（臉部偵測）是 AGPL-3.0，本機使用沒有問題，要做成對外服務才要看它的條款；AI Toolkit 是 MIT，但在 Qwen-Image 2.1 上練出的角色 LoRA 跟著 Qwen RESEARCH LICENSE，不能營利（營利片的角色一致性改靠 Codex／Gemini 帶參考圖）；換字 `vc_swap_mac.py` 一樣用 MMS_FA，不能營利。
- Google Colab CLI（`google-colab-cli`）是 Google 的 Apache-2.0 套件，由使用者的電腦安裝；Windows 修補只改使用者自己裝好的那份。
- Google Colab 服務本身照 Google 服務條款與 Colab 使用限制（例如不得挖礦、不得當代理伺服器）；運算單元依各人方案計費、90 天後失效。上游的雲端腳本不開網頁介面、不開對外通道，ComfyUI 只在雲端機器內部被呼叫。

## 上游 repo 本身

- 四個 repo 授權相同。程式碼（`*.py`、`*.cmd`、`*.sh`、設定檔）：MIT，著作權人「山獅霸的多重宇宙（mathruffian-dot）」。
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

人工關卡的編號照上游範本：關卡 1＝首幀總覽、關卡 2＝H3 抽格、關卡 3＝成片。選題、劇本、生成前試映、參考音（饒舌對決另有選歌、聽 DJ 與混音、定妝）也要使用者點頭，但不編號，用名稱稱呼。

0. **選題**（上游 docs/02 第 0 步）：Agent 盤點網路上的題材與素材，提出幾個題目給使用者挑，選定才寫劇本；使用者已經指定題目就跳過。
1. **規劃關卡**：跑 `video-tool-evaluation`，在片的資料夾建 `TOOL_EVALUATION.md`，評估 `gen-local-ai-film`、`gen-colab-ai-film` 與 catalog 其他每一列，通過驗證腳本才往下。用 Colab 時，片子資料夾建在上游副本的 `pipeline/<片名>/`（`film` 只接受副本內的路徑），`TOOL_EVALUATION.md` 與交付物放在使用者的專案。
2. **專案入口檔**：把上游 `agent/CLAUDE.md範本.md` 改寫成片專案根目錄的 `AGENTS.md`（三 Agent 共用規則主版本），另放只含一行 `@AGENTS.md` 的 `CLAUDE.md`。範本裡寫死的 `C:\AI\tools` 路徑在 Windows runtime 保留（runtime 的實際位置）；Apple Silicon Mac 不保留，改寫成 `film_mac.py`、`h3_upstream.py`、`codex_frames.py`。範本要把最新決策寫在入口檔最上面，這裡不照做：決策與狀態寫進專案 `HANDOFF.md` 與 Obsidian 駕駛艙（全域規則）。範本的「我去睡了＝全部做完」只涵蓋已經同意過花費的本機階段；花錢、上傳、發布仍然每次都要使用者明確同意。
3. **劇本**：讀實際安裝副本的 `agent/skills/shanshiba-drama/SKILL.md`、references 與 `docs/`，寫劇本與鏡表。這一步不需要顯卡。副本的 `agent/skills/` 共五份子技能：`shanshiba-drama`（編劇）、`rap-battle`（饒舌對決）、`blender-previs`（預演）、`codex-review`（見〈外部審核（codex-review）〉）、`upload-pack`（見〈上架包〉）。Apple Silicon Mac 的子技能與 `docs/` 從 `$MEDIA_KIT_HOME/h3/upstream` 讀（`media_kit.py install h3local` 裝的那份，和 `film_mac.py` 實際執行的程式同一版，commit 看 `film_mac.py check`）；`local_film_setup.py install` 裝的那份給 Colab／Windows 路線，可能比較舊。`shanshiba-drama` 預設 9:16 不適用，這套範本固定 16:9（見〈格式與標示〉）；本 skill 的關卡不取消子技能自己的階段關卡。先用 `status` 記下實際 commit；子技能的版本說明、模板與程式若矛盾，核對該副本再規劃，不拿已審查的新 head 當成本機已更新。劇本交給人看之前，先確認三件事（2026-10-31 起上游子技能另有 `references/audience-entry.md` 詳述，舊副本沒有這份就照這裡自檢）：人物、場景、故事各自寫得出「觀眾熟悉的地方」和「哪裡怪怪的」，再補一句目標觀眾在現實中真的碰過的情境；開頭 3 秒讓人看懂衝突、心裡冒出一個問題，但翻盤的答案和關鍵詞留到後面；只看分鏡草圖的前兩格、不看字幕不聽聲音，也說得出是誰、在哪裡、哪裡不對勁，說不出來就改第一鏡（下一步試映的 4×4 草圖就拿來做這個測試；沒有草圖時，到首幀總覽再用前兩張首幀測）。
4. **✅ 劇本關卡**。交之前照〈和其他影片技能共用的規矩〉做講稿自查。劇本連同一段純故事文字一起交給使用者，請他找第一次讀的人看（見下方〈審片與發布前的補充〉）。
5. **✅ 生成前試映**（上游 docs/02 第 1.5 步、範本 README 用法第 2 步）：做首幀與 H3 之前，先讓人把故事「看」一遍。鏡表寫成 `preview/shots.json`（格式見 `shanshiba-drama` 子技能的 `references/table-read.md`）。草圖請 Codex CLI 畫 4×4 鉛筆分鏡（每 16 鏡一張，只看順序與構圖）。上游的 `make_storyboard.py` 要雲端 OpenAI Image 2.5 與 `OPENAI_API_KEY`，使用者明確同意才走它，金鑰只放 `~/.codex/secrets`。再用上游 `assemble_read.py` 把草圖和字幕排成靜音讀本，它會列出估計總長、最長的三鏡與每鏡建議的 H3 長度：Mac 用 `film_mac.py tool --py h3 <片資料夾> assemble_read.py preview/shots.json`（字型由 film_mac 提供），本機 runtime 用 H3 的 Python 跑副本的 `tools/assemble_read.py`。超長就刪台詞或併鏡，不靠加速；使用者看完說「通過」才填 `film.json`、進首幀。這一步不合成聲音；首幀核准後、走 `voice-reply` 時的本機讀本是另一件事，見〈選用：voice-reply 路線的讀本試映〉。
6. **填 `film.json`**：複製 `pipeline/template_local/` 成新資料夾，填角色、場景母版、每一鏡。Apple Silicon Mac 的全景、舞蹈鏡在那一鏡加 `"upscale": "wide"`（上游沒有這個欄位，見下方〈放大〉）。
7. **角色、場景、首幀**（路線 Codex → Gemini → Qwen，往下換之前先問使用者，見下方〈首幀生圖：Codex → Gemini → Qwen〉）→ **✅ 人工關卡 1：首幀總覽**（臉與服裝一致、沒有多手多腳、背景沒有字；整片風格也在這關看：光線有沒有方向、前後景是不是一樣清楚、機位有沒有變化，三樣都沒有就像手機隨手拍，改首幀寫法重畫，不帶著進 H3）。給人看之前先跑 `split_frame_check.py`（見〈自審與拍攝的實測補充〉的工具表），疑似拼成兩格的首幀先重生。過了這關才重畫某張首幀時，清點用到它的下游：片尾特寫（`ending` 讀 `out/first/`，刪掉 `out/ending/` 重跑）、封面與備選、空景靜圖，以及 `youtube/metadata.md` 的封面說明（上游 upload-pack）。
8. **✅ 參考音**（上游 docs/02 第 4 步）：照上游 `h3_ref` 時跑 `voices`，做出 `out/voice/ref_<角色>.wav`（Breeze TTS 2 設計，或本人同意、自己有權利的錄音），每個角色給使用者聽一次。聲音定案後整支片不換，後面 H3 自念、換字、Ming 都拿它當參考，中途換掉角色會變聲。台詞路線由有沒有工具決定（見下方〈語音〉）；整支片走 `voice-reply` 固定音軌時不跑 `voices`，改在這一步聽 `film_voice_reply.py` 念好的台詞。
9. **H3** → 抽格檢查換臉、多出人、鏡頭漂移，不合格就換 seed 重拍 → **✅ 人工關卡 2：H3 抽格**（看 `out/review/clips_<鏡>.jpg`）。
10. **環境音、剪接、配樂、片尾、組裝、自審五遍** → Agent 先做完三件事才交給人：送外部審核（見下方〈外部審核（codex-review）〉）；把審核與自審找到的問題、修了哪些、還剩哪些寫成 `out/review/qa/issues.md`；跑技術自審（見〈交付前檢查〉，Mac 由 `film_mac.py run` 的成片關卡自動跑）→ **✅ 人工關卡 3：成片**，一定給人看完整影片；怎麼分遍看、公開前查什麼，見下方〈審片與發布前的補充〉。
11. **做上架包**（上游 upload-pack：片子驗收過、還沒有 `youtube/` 就要做完再回報，使用者只說「可以了」也一樣）：先用 `media-asset-kit` 的 `film_subs.py` 從 `out/post/edl.json` 產生 `youtube/<片>.srt`（為了念對而改的同音字會換回正字），再照下方〈上架包〉做封面、標題、說明欄與上傳設定，跑 `check_pack.py` 到通過。技術自審和使用者驗收分開記在 `out/review/acceptance.md`。

`make_film.py` 可以分段跑，已存在的產物會跳過，中斷後從斷點接著做。上游 `make_film.py` 自己只印「人工檢查」提示、不會停；Mac 的 `film_mac.py run` 與 `colab film` 照上面的關卡分四段停（首幀 → 參考音 → H3 → 成片），Windows 本機 runtime 自己照這四段下指令：`make_film.py chars masters frames`、`voices`、`h3`、`amb edl music ending cut review`。難的片可以在劇本與首幀之間加 Blender 預演，讀上游 `agent/skills/blender-previs/`；它只解決空間與運鏡，不解決對嘴。Mac 上怎麼跑 Blender 見 `media-asset-kit` 的 `references/components.md`〈Blender〉；子技能裡還寫著舊預設（Qwen-Image 2.1 首幀、RTX VSR 放大），以副本 `docs/` 與本 skill 的對應章節為準。

## 首幀生圖：Codex → Gemini → Qwen（2026-11-26 作者決定）

角色定妝照、場景母版、首幀的路線是：Codex CLI 內建的 image_gen → AntiGravity CLI 內建的 Gemini 生圖 → 這台 Apple Silicon Mac 的本機 Qwen（定妝照與母版 Qwen-Image 2.1、首幀 Qwen-Image-Edit 2511）。只用使用者同意過的引擎（`--engines`，預設只有 `codex`）：某張畫不出來時腳本停下，印出原因（額度用完會附幾點恢復）和一行 `ASK：…`，以 3 結束；Agent 照那行問使用者要等額度恢復、改用下一個引擎，還是改寫被擋的那一鏡，同意後加上那個引擎接著跑，已畫好的不重畫（2026-11-27 決定）。整夜無人看管的長片可以開跑前先問一次，同意的引擎一開始就寫進 `--engines`，那次同意只算那一次。上游 repo 預設全本地 Qwen，原專案則用雲端 OpenAI Image 2.5。Codex 用使用者 ChatGPT 方案的額度，Gemini 用 AntiGravity 方案的額度，都不需要 API key。

```bash
F="{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/codex_frames.py"
python3 "$F" <片資料夾> --dry-run            # 列出要畫的圖與提示詞，不送出
python3 "$F" <片資料夾> --only S1            # 先做最難的一鏡（連同它用到的定妝照與母版）
python3 "$F" <片資料夾>                      # 其餘全部（預設 --engines codex）；已存在的圖不重畫
python3 "$F" <片資料夾> --engines codex,gemini   # 使用者同意 Codex 不行時改用 Gemini
python3 "$F" <片資料夾> --engines qwen       # 全部本機 Qwen（參考圖不能上傳時）
```

- 讀 `film.json`，提示詞照上游 `make_film.py` 的 `chars`、`masters`、`frames` 三段一字不改，輸出到上游一樣的位置：`out/chars/<角色>.png`、`out/masters/<場景>.png`（並照每鏡的 `scene` 框裁出 `crop_<鏡>.png`）、`out/first/<鏡>.png`。首幀附上定妝照（依 `refs` 順序）和場景裁切，畫成 16:9 後置中裁成 7:4、縮到 1344×768。總覽在 `out/first/_sheet_codex.jpg`（依鏡序每列 3 張，沒有標鏡號）；每張實際用了哪個引擎記在 `out/codex/codex_frames.json`。
- Gemini 由 `agy -p` 在 `--sandbox` 加 `--dangerously-skip-permissions` 的無人值守模式下執行（全域規則的 `agy` 互調寫法），每張在自己的暫存資料夾裡跑，參考圖複製成 `ref1.png`、`ref2.png`… 給它讀。
- 腳本最後印 `RESULT made=<張數> missing=<張數>`。不是 Apple Silicon Mac（本機 Qwen 那一步會跳過）而還有 `missing` 時，先問使用者，同意後照它印的指令跑上游 `chars masters frames`：本機 runtime 是 `make_film.py chars masters frames`，Colab 是 `colab film pipeline/<片名> chars masters frames --yes`（會花單元，先報價）。上游會跳過已存在的檔，只用 Qwen 補缺的那幾張；Colab 的 `film` 會連同 `out/` 一起上傳，已畫好的圖不會被重畫。
- 什麼時候直接用 Qwen：參考圖不能上傳（真人照片沒有本人同意上傳、機密素材；Codex 會送到 OpenAI、Gemini 會送到 Google），或使用者要全本地，就用 `--engines qwen`。Codex、Gemini 被安全機制擋下時，先照上游的改法（例如小孩靠近危險的場景改畫已經脫險的畫面）重寫那一鏡，仍擋才問使用者要不要換下一個引擎。
- 本機 Qwen 要 Apple Silicon Mac（統一記憶體 48GB 以上、已裝 `media-asset-kit` 的 `qwenimage` 與 `qwenedit`），不花 Colab 單元。提示詞與 seed 都照上游（`film.json` 的 `seeds`：`char_<角色>` 預設 11、`master_<場景>` 21、`frame_<鏡>` 5101）；定妝照 1024×1024、場景母版 1664×928（上游 2688×1536，這台要約 4 倍時間）、首幀 1344×768。
- 實測（2026-11-26，Mac mini M5 Pro 64GB，上游範本第 3、4、5 鏡加一個自寫的雙人鏡）：Codex 每張 57–79 秒；Gemini 每張約 70–100 秒；本機 Qwen 定妝照與母版 2.5–4 分鐘、首幀 19.5–30 分鐘。畫質 Codex 最好：定妝照照提示畫成半身特寫（Qwen 畫成接近全身、臉小），首幀人物都和定妝照一致、窗戶方向對、雙人鏡兩人都對。這台的本機 Qwen 首幀三張都有殘影或重影、偏糊，雙人鏡窗戶畫反、一張沒照特寫要求、一張表情不對；這是 Mac 上 mflux 量化版的結果，NVIDIA 上游的 Qwen 沒在這裡比過。Gemini 畫第 5 鏡 75 秒：人物照定妝照、眼神往旁邊飄、後面同學失焦、窗在右邊，都照描述，景別比要求的特寫寬一點。
- 同一支片的定妝照與場景母版只用一種引擎畫，首幀都參考這同一套；少數幾鏡換了引擎時，在首幀總覽並排看光線與色調，差太多就整場改用同一種引擎重畫。
- 定妝照只能一格、外觀寫到下半身、同一個角色定案後不再換（上游 `docs/07` 第 1 節，每個引擎都照這樣做）。首幀總覽照上方人工關卡 1 檢查；每張都要逐張看手、字與多出來的人。
- 授權與標示：Codex 畫的圖照 OpenAI 的使用條款，Gemini 畫的圖照 Google 的條款（帶有 SynthID 浮水印），公開或營利前請使用者自己確認；本機 Qwen-Image 2.1 不能商用（見 [licenses-and-limits.md](licenses-and-limits.md)）。片尾的 AI 工具名單照 `codex_frames.json` 實際用到的寫。
- 三 Agent：同一支腳本，Codex、Claude、AntiGravity 都用它（內部呼叫 `codex exec` 與 `agy -p`）；Codex adapter 在自己的 sandbox 裡呼叫時，要能寫片資料夾的 `out/` 並連到兩個 CLI 的服務。Fallback：兩個 CLI 都不能用時，問過使用者、同意後 Mac 走本機 Qwen，其他電腦走上游 Qwen。驗證：`RESULT missing=0`，或缺的已由上游補齊，並通過首幀總覽。

## Apple Silicon Mac 本機做片（統一記憶體 64GB，2026-11-26）

上游的自動做片程式寫死 Windows 路徑，直接在 Mac 上跑會把 H3 送去 Colab。統一記憶體 64GB 的 Apple Silicon Mac 有兩種做法：

- **一個指令**（2026-11-26 起，建議）：`media-asset-kit` 的 `scripts/film_mac.py run <片資料夾>` 原封不動地跑上游 `make_film.py` 的全部階段，只把只能在 NVIDIA 上跑的工具換成這台的元件；饒舌對決同一支指令跑 `make_battle.py`。用法、每個階段的對應與實測見 `media-asset-kit` 的 `references/film-mac.md`。`run` 照上游的人工關卡分段（2026-11-28 起；上游 `make_film.py` 自己只印出「人工檢查」、不會停）：一次只跑到下一個關卡，跑那一關上游規定的自審（首幀拼圖、自己切鏡、閃爍、頓挫與來回抖、動作糊邊、顏色漂移、成片規格與響度、每秒一格總表），結果寫在 `out/review/qa/<關卡>.md`，印出 `GATE：` 就停；不給階段也一樣。短片分四段：`run <片> chars masters frames` → 人看首幀總覽（人工關卡 1）→ `run <片> voices` → 人聽 `out/voice/ref_<角色>.wav`（參考音關卡，聲音定案後不換）→ `run <片> h3` → 人看 `out/review/clips_*.jpg`（人工關卡 2；臉小於約 50px 的鏡這時跑下方第 5 步的 `face_refine`）→ `run <片> amb edl music ending cut review` → Agent 先送 codex-review、把問題清單寫成 `out/review/qa/issues.md`、做技術自審 → 人看完整成片（人工關卡 3）。饒舌對決分六段，見 `rap-battle`。上游規定要修到 0 的項目沒修好，`run` 以 5 結束；修完用 `film_mac.py qa <片> <關卡>` 重跑那一關的自審（片：`voices`、`frames`、`h3`、`cut`；對決：`songs`、`audio`、`frames`、`h3`、`cut`；片的 `cut` 自審要等 `review` 跑完；加 `--check-only` 只檢查，不自動修 STUTTER，交出去的成片不會被改）。`qa` 看的是 `out/` 裡的產物，Colab 同步回本機的片也能跑（用的都是不需要顯卡的工具）。重做成片時加 `--ver N`，成片與自審報告依版號留存，不蓋掉上一版。使用者說這次直接做到好才加 `--through-gates`，自審照跑、有要修的照樣停。上游其他工具（審片、`pron_guard.py`、`assemble_read.py`、`make_ming.py`…）用 `film_mac.py tool`，環境和 `run` 相同。
- **一個階段一個階段**（要自己控制某一段時）：每一步都照上游的設定：

1. **首幀**：`scripts/codex_frames.py`（上方〈首幀生圖：Codex → Gemini → Qwen〉）。要讓本機 Qwen 生圖時角色更穩，可照上游練角色 LoRA：`media_kit.py lora-dataset`（Codex 畫訓練圖）＋`lora-train`（AI Toolkit），見 `media-asset-kit` 的 `references/components.md`〈角色 LoRA 訓練〉。
2. **角色參考音**：`media_kit.py voice-design --film <片資料夾>`，照上游 `voices` 階段用 Breeze TTS 2 從 `voice_design`、`voice_sample` 做 `out/voice/ref_<角色>.wav`（不能商用；營利作品改用本人同意、自己有權利的錄音）。每個角色給使用者聽一次（參考音關卡），定案後整支片不換。
3. **H3 每一鏡**：正式鏡頭用 `media-asset-kit` 的 `h3_upstream.py h3_shot <spec.json>`（上游 `h3_shot.py` 原封不動：六段提示詞檢查、`push_end`、高位元率存檔；安裝 `media_kit.py install h3local`），spec 照下方〈寫提示詞與首幀〉寫。`h3_local.py` 只用來快速試提示詞：它自己組節點圖、用 ComfyUI SaveVideo 存檔，只有約 3 Mbps（上游踩坑 #18）。首幀用 `out/first/<鏡>.png`，有台詞的鏡掛 `out/voice/ref_<角色>.wav`（H3 自己念台詞）；多人鏡只給首幀、不加身份參考圖，單人鏡才可以加（寫法見下方〈這套流程的核心經驗〉）。預設 DMAD 4 步（spec `"draft": true`）；骨架舞蹈、群舞、含淚細膩表情、Combat LoRA 拉滿用 14 步（`"draft": false`，`h3_local.py` 是 `--full14`）。寬高 1344×768（上游尺寸）或其他 32 的倍數。舞蹈、打鬥、換角色這類要用上游其他工具的鏡，經 `media-asset-kit` 的 `h3_upstream.py` 原封不動地跑上游 `make_whitemodel`、`h3_shot`、`h3_edit`（安裝 `install h3motion`），做法見 `references/h3-local.md`。
4. **拍完檢查**：`film_mac.py run <片資料夾> h3` 會照上游分離人聲、聽寫、比對原文（已有 `clip.mp4` 的鏡不重拍）；只用 `h3_local.py` 試拍時才自己用 `media_kit.py stems <clip> --single Vocals` 分出人聲，再照全域 STT 路線聽寫和台詞比。抽格看換臉、多出人、鏡頭漂移，審片工具用 `film_mac.py tool`（見下方〈自審與拍攝的實測補充〉）。念錯的修法照上游的固定順序：換 seed 2–3 次 → 只錯一兩個字就換字 → 請人錄那一句 → Ming → BreezyVoice（條件見下方〈語音〉）。Ming 在 Mac 用 `film_mac.py tool <片資料夾> make_ming.py <jobs.json>`（film_mac 換成本機版的上游 `make_ming.py`，`jobs.json` 照上游格式），結果照〈語音〉表裡 Ming 那段的做法寫進 `voice_picks.json`（那句加 `"voice_mode": "fixed"`、不跑 `voices`），把那鏡舊的 `clip.mp4` 移到垃圾桶，再 `film_mac.py run <片資料夾> h3`（只重拍那一鏡，停在人工關卡 2 看那一鏡），看過再 `run <片資料夾> edl cut review`。單句固定音軌用 BreezyVoice 時，在那句的 `line` 加 `"voice_mode": "fixed"`、把那鏡舊的 `clip.mp4` 移到垃圾桶，再依序 `film_mac.py run <片資料夾> voices`（停在參考音關卡，這次要聽的是 BreezyVoice 念的那一句）、`run <片資料夾> h3`、`run <片資料夾> edl cut review`（上游的 BreezyVoice 路線，那句文字會送到微軟 Edge-TTS 做答案卷；見 `media-asset-kit` 的 `references/film-mac.md`）；換字在 Mac 用 `media-asset-kit` 的 `vc_swap_mac.py`（上游 `vc_swap.py` 原封不動，安裝 `install vcswap`；MMS_FA 不能營利），細節與踩坑見它的 `references/components.md`〈台詞換字〉。
5. **遠景小臉**：臉小於約 50px 的鏡，放大前用 `h3_upstream.py face_refine`（安裝 `install h3facerefine`），見 `references/h3-local.md`〈遠景小臉修補〉。原片留底，修好的放回 `out/h3/<鏡>/clip.mp4` 的位置，再接後面的階段；`cut` 看到片段比放大檔新會重新放大。
6. **放大**：下方〈放大〉。
7. **配樂**：`media_kit.py score`（Music 3 純器樂，照上游 `music_scenes.py`）。
8. **收台詞、環境音、剪接、字幕、混音、片尾、自審**：先 `film_mac.py run <片資料夾> h3`（跳過已有 `clip.mp4` 的鏡、照常收台詞，還沒拍的鏡會照上游拍；停在人工關卡 2），看過抽格再 `run <片資料夾> amb edl music ending cut review`，上游這幾段原樣跑（2026-11-26 實測五遍自審全過，見 `media-asset-kit` 的 `references/film-mac.md`）。前面幾步自己做的檔放在上游的 `out/` 位置，上游會跳過已有的檔。最後一定給人看完整成片（人工關卡 3）。

- **讀本與分鏡**：生成前試映（Codex 畫 4×4 草圖＋`assemble_read.py` 讀本）見〈開一支新片〉第 5 步。
- **片資料夾放在 `~/films` 時**（避開雲端同步，見 `media-asset-kit` 的 film-mac.md），每個人工關卡與交付都把成片、`out/review/`（含 `qa/` 的自審報告與 `acceptance.md`）和 codex-review 的 `review/codex/` 複製回專案的 `100_Todo/`；mp4、wav 不進 git。
- **H3 一次只跑一件**：拍片時不要同時跑本機 Qwen、Drama 3、Music 3、YuE2、LoRA 訓練，也不要讓別的 session 共用 8189。
- **聽寫門檻**：Mac 路線的聽寫 2026-12-15 起是 WhisperX large-v3-turbo（讀音自審與對齊仍是 faster-whisper）；上游門檻是在 faster-whisper large-v3 上調的，55 組音檔、220 個過／不過判定只有 7 個不同，念錯的在必須全對的門檻都沒放行，門檻照用，分數低的句子仍一律用耳朵聽（哪些門檻、怎麼換模型見 `media-asset-kit` 的 `references/film-mac.md`）。

## 放大（Apple Silicon Mac，2026-11-26 作者決定）

上游用 NVIDIA 的 RTX VSR（近景、中景）與 FlashVSR（全景、舞蹈）把 768p 的 H3 放到 1080p；這台 Mac 改用 `media-asset-kit` 的 `upscale`：近景、中景 `--shot near`（Apple 內建放大，不改表演），全景、舞蹈 `--shot wide`（FlashVSR+ 2 倍，較銳利，逐鏡看有沒有多畫細節）。聲音原樣保留，輸出 1920×1080。

```bash
K="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py"
python3 "$K" upscale out/h3/S1/clip.mp4 --shot near --out post/vsr/S1.mp4
python3 "$K" upscale out/h3/S6/clip.mp4 --shot wide --out post/vsr/S6.mp4
```

- 上游規則照樣適用：字幕不要先燒進低解析度的鏡頭再放大；遠景小臉放大救不回來（先跑上面第 5 步的 `face_refine`）；不用 SeedVR2 這類會改臉、改嘴型的放大，也不用 VOSR2 這類逐格修臉（單張超解析、不看前後格）：小臉一律交給 `face_refine`。
- 這台的 H3 片段 1344×768 一鏡 5 秒，Apple 放大約 30–40 秒；FlashVSR+ 2 倍放原尺寸 1344×768、124 格要 322 秒（2026-11-27，畫面乾淨），672×384、3 秒的片段 36 秒。安裝與實測見 `media-asset-kit` 的 `references/components.md`〈影片放大〉。

## 這套流程的核心經驗（改寫自上游）

- H3 的提示詞由分鏡 JSON 經 `h3_shot.py` 組出官方格式，不手寫。
- 預設只給首幀。多人鏡只給首幀、不加身份參考圖（加了會多長出一個人），提示詞寫 `Exactly N people`；單人鏡可以加身份參考圖，提示詞寫明它只是外觀參考，而且完全不提到其他人（上游 `docs/03` 第 3 節）。
- DMAD 4 步是預設；抽到好的就用，不為了畫質整片改 14 步（改步數重跑，畫面會變）。例外是**模糊檢查必過**（2026-12-02 Arry 規定）：每支短劇在人工關卡 2 之前都要跑 `blurcheck.py`，本機門檻是 p10 ≥ 1.00（上游的 0.90 放過了肉眼看得出糊的 0.93–0.98）。4 步拍的鏡沒過，一律改 14 步重拍（spec 改 `draft: false`、`steps: 14`，舊版留著）。Mac 的 `film_mac.py run` 會自動做，見 `media-asset-kit` 的 `references/film-mac.md`〈模糊檢查必過〉；Windows 與 Colab 的上游 `make_film.py` 沒有這一步，要照同樣做法手動改 spec，再用上游 `h3_shot.py` 單拍那一鏡。14 步仍沒過的不再重拍，放大逐格和 4 步舊版比對後交給人判斷。
- 每鏡 4–12 秒；超過 12 秒，鏡頭會漂移、模型會自己切鏡。短插入鏡也至少生 5 秒，剪接時再裁短。
- 沒台詞的鏡頭要給靜音音軌，否則角色會自己嘴巴動。
- 畫面上的中文一律後製疊上去，H3 寫出來的字是亂碼。例外（上游 `docs/03` 與 `checklists.md`；2026-11-15 定案）：考卷、招牌、螢幕這類道具或場景上的少量字，在首幀直接畫（上游用雲端 Image 2.5 的 `tools/img25.py`，B 路線用 `image-generator`），首幀先逐字核對；這類字後製疊上去容易跟背景不搭。H3 動起來可能把字扭曲，成片每秒抽格時那幾個字再逐字看一次：扭曲了先改成靜態鏡，或在人物不用動、不用說話的鏡把尾幀鎖成首幀（見下方〈首幀與鏡頭寫法的實測補充〉的尾幀說明），都不行才後製。字多、要動或要配合時間出現的字，以及字幕、系統介面、全螢幕的靜態插入，仍一律後製；範本只燒台詞字幕，其他字卡（上游範本做不到，見〈範本做不到、要靠後製的項目〉）。
- 低頭、轉身之後臉容易換人：再做一張動作結束時的畫面當尾幀（一般 `film.json` 範本沒有尾幀欄位，要在那一鏡手寫 `h3_shot.py` spec 的 `last_frame`）。尾幀的機位與構圖要和首幀一模一樣，以首幀為底只改姿勢；構圖不同，H3 會自己搖鏡去接。
- 先做最難的那一鏡，確認沒問題再批次。
- 上游規則是 H3 自念的鏡同鏡抽 2 個 seed 挑好的（`docs/03`）；範本每鏡只拍一個 seed。有台詞的動作鏡可以選擇照做：先跟使用者報那幾鏡的時間會加倍（Colab 上單元也加倍），同意後把第一支 `clip.mp4` 改名留底，在 `film.json` 的 `seeds` 加 `"h3_<鏡>"`，`ONLY=<鏡>` 再跑 `h3`，兩支並排看，挑好的那支放回 `clip.mp4`。
- 不合格就重拍到合格，不靠剪掉來躲；給人看的是並排影片，數字只是備註。唯一例外是台詞念完後 H3 才自己換鏡，見下方〈角色、空間與聲音的補充〉〈鏡頭與空間〉。
- 動作描述寫清楚哪個部位、方向、幅度與次數，依開始、發展、結果安排，避免一句塞進多個互斥動作。首幀放在動作尚未發生的位置，尾幀表現完成狀態；兩者相同可能壓住位移，不以相同畫面強迫完成大動作。這是規劃檢查，不保證模型輸出，也不把固定字數或倍率當官方限制。
- **講話的鏡把動作拆成 2–3 拍**：寫成「Beat 1: … Beat 2: …」，每一拍對一句台詞、前後有因果，只寫首幀裡看得到的東西，最後寫停住的姿勢（上游 2026-11-23 A/B：講話大頭的動作量約 1.4–2 倍）。沒分拍時 `h3_shot.py` 會印 `talking shot without beats` 的 WARN（Mac 實測看得到）。鎖了尾幀的鏡動作由尾幀決定，改寫法沒有用。
- 上游 `docs/03` 其他關於 H3 行為的規則，寫分鏡時一起照做：人物不要橫向走過畫面，改成原地轉身；空景、時鐘這類沒有人的鏡用靜圖慢推；東西碎掉或消失的特效要給尾幀；動作要落在念到那個字的時候；拉長的音寫出秒數，嘴要張到聲音結束；只有一個字的台詞改成兩三個字；同一機位的對話鏡之間用約 0.3 秒溶接；大動作的主角拍到腰部以上。其中靜圖慢推與 0.3 秒溶接上游範本做不到，見下一節。

### 範本做不到、要靠後製的項目

上游文件與 `checklists.md` 要求下面這些，但範本 `make_film.py` 沒有做（`cut` 把每鏡直接硬接、只燒台詞字幕與片尾）。`film_mac.py` 原封不動跑範本，所以也不會做。要的時候，成片做完交給 `video-processing-automation` 後製，`TOOL_EVALUATION.md` 的 `route-video-processing` 寫明做了哪幾項；後製改了成片就照〈交付前檢查〉重跑技術自審，`preflight.py` 的簽核也要重簽。

| 項目 | 上游的要求 | 範本現況 |
| :-- | :-- | :-- |
| 空景靜圖慢推 | 空景、時鐘、桌面特寫用靜圖加慢推（`docs/03`），H3 會自己加人或切走 | 每鏡都是 H3 片段；後製把那一鏡換成首幀靜圖加慢推 |
| 字卡 | 時間跳躍字卡要大、置中；名片、手機畫面這類字卡上游用 `post_fx.py` 做 | 只有台詞字幕與片尾 |
| 同機位溶接 | 同機位接續的對話鏡之間約 0.3 秒溶接，避免跳接（`docs/03`） | 硬接 |
| 進片尾溶接 | 最後一句後留一拍，音樂先鋪再接片尾（`checklists.md`） | 正片後直接接片尾 |
| 墊房間聲 | 停頓處墊很輕的房間聲；原聲關掉的鏡墊同場底噪 | 不墊 |
| 配樂兩句間不彈回 | 空檔不到 1 秒時配樂不放開又壓回 | 每句前後各多壓 0.25／0.35 秒，空檔超過約 0.6 秒就會放開再壓回（依範本程式） |
| 同一鏡兩個聲音 | 逐鏡聽有沒有疊音、回音、第二個人跟著念（聽寫看不出來） | 不查；先換 seed 重拍，重拍不了、要在成片上處理才交給後製 |
| 畫外念白聽寫 | OS／VO 念白也要逐字聽寫比對 | `review` 只比對 `film.json` 的台詞；成片後用 `video-processing-automation/scripts/transcribe_preferred.py` 聽寫比對 |
| 同構圖連兩鏡放大 | 同一人、同構圖接連兩鏡，後一鏡以臉為中心放大 20%（`punch`）；放大會切到頭才換鏡位重拍 | 沒有 `punch` |
| amb 鏡失敗 | 動作音效鏡（`amb`）拍出來有人聲時，換 `amb_seed` 或改用音效庫 | 不會自動疊音效；用 `media_kit.py sfx` 找音效，成片後交給後製疊上去 |

### 首幀與鏡頭寫法的實測補充（上游 2026-10-31～11-01）

以下是原專案的實測結論，改寫成規劃檢查；不是模型保證。

- **影片看起來像不像真人，幾乎由首幀決定**：上游固定提示詞與 seed、只換首幀時，光線、膚質、背景會一路帶到整支影片；只在影片提示詞加晃動、眨眼之類的描述則看不出差別。所以力氣花在首幀，影片提示詞照官方格式即可。
- 首幀提示詞不要堆 `photorealistic`、`8K`、`flawless` 這類字，上游測到會變成廣告臉，還會自己在黑板或杯子上加標語。改寫 3–5 個這個人才有的外觀特徵、一個實際存在的光源、看得到的皮膚紋理、手確實握住東西；不要刻意加痘疤把人變醜，要寫舊疤就註明是淡色舊疤。上游的固定段落與調整方法在副本 `docs/07_本地角色與首幀.md` 第 3b 節（新副本才有），直接讀副本，不另抄一份。
- 上游只在雲端 Image 2.5 上測過這套寫法；本流程的首幀預設依序是 Codex（OpenAI 生圖）、Gemini、Qwen，套用前先生幾張對照，確認有效再批次。
- 只拍手的插入鏡，要寫明畫面裡只有手和前臂，不要臉、頭或其他人；插入鏡的道具也不要長得像片中角色，免得觀眾誤讀。
- 不要讓人拿著東西走出畫面，H3 會把人變成殘影或憑空消失；改成人留在畫面裡把動作做完，限制句寫明人物一直在畫面內、不淡出不模糊。
- 下面兩條提到的「尾幀設成和首幀同一張」，在 `h3_shot.py` 分鏡 JSON 裡是 `last_frame` 指向首幀；一般 `film.json` 範本不會產生這個欄位，饒舌對決範本才有對應的 `last_first` 開關。照一般範本做片時，只有自己手寫 spec 才會碰到。
- **嘴巴不動**：首幀閉嘴又把尾幀設成首幀，嘴型會被鎖住；寫安靜、小聲、不動也會讓嘴張不開。先換同場已經驗證過的首幀，動作寫成每個字嘴巴都明顯張開，再換 seed；交片前把所有說話鏡的嘴部動作抽格看一遍（目前沒有現成的量測指令），動得最少的幾支重看。
- 尾幀等於首幀也會讓插入鏡幾乎不動：不需要鎖住畫面的鏡頭就不要把尾幀設成首幀；拿掉後要重新檢查切鏡與冒出旗子。上游饒舌範本另外改用非 draft 模式（14 步）重拍，但上面「DMAD 4 步就是定稿品質」仍是預設：一般範本固定走 draft（DMAD 4 步），要換模式得手寫 spec 設 `"draft": false`；步數從 4 變 14，每鏡耗時會明顯拉長（上游註記 DMAD 省下約 49–58% 時間，換算約 2–2.4 倍），Colab 上單元也跟著多，先報給使用者再做。
- 揮扇子、甩道具容易糊：道具全程拿穩，動作放在頭部與眼神。
- 環境音描述裡寫人群、歡呼，H3 會在背景畫出人。一般範本的 `soundscape` 是整支片共用一段，所以不要寫人群聲；需要觀眾聲時在剪接時另外加音效。近景背後也不要留一大片空地。
- 運鏡（上游 2026-11-24 A/B）：沒有人的空拍建立鏡用無人機往前飛（4/4 穩定）；MV 唱段不要繞著拍、也不要橫移（繞拍會換掉衣服顏色、重畫背景）；不要直接拿首幀放大當尾幀，最後約 1 秒會僵住（`push_end` 是先拍一支固定鏡、取它的最後一格放大，不一樣）。
- 慢推鏡頭的提示詞寫開始與結束的構圖，不寫百分比（上游寫 15%，實際推了 1.2–1.46 倍），推多了會變大特寫、臉跑掉。要推近就在 spec 設 `"push_end": 1.15`：`h3_shot.py` 先拍一支固定鏡，把最後一格放大 1.15 倍當尾幀再拍一次，舊檔留成 `<檔名>.old_<編號>`（上游 `docs/03` 第 2 節，11-24）。範本沒接這個欄位：`film.json` 寫了也不會進 spec，要照下方〈寫提示詞與首幀〉手寫那一鏡的 spec。也不要用遮罩把背景換回首幀，人物邊緣會被切掉。
- 審片時每秒抽一格，背景突然冒人、糊掉、道具不連戲的鏡頭修好才能用。
- 首幀走雲端 Image 2.5 時，小孩靠近井邊、月台這類危險場景可能被安全機制擋下，改畫已經脫險的畫面。

### 自審與拍攝的實測補充（上游 2026-11-02～11-08）

原專案把每次被抓到的問題累積成長清單，放在副本的 `agent/skills/shanshiba-drama/references/checklists.md`、`docs/03_規則與踩坑.md`、`docs/04_自審清單.md`（新副本才有這些條目）。做片時讀副本那份全文；下面只留跨片都用得到、又容易漏的部分。這些都是單一專案的經驗，當檢查項用，不是模型保證。

**先確認實際執行的工具夠新**

- 上游 11-02 起把 Veda 稀疏注意力改成預設不開。舊版 `h3_shot.py` 只要裝了 Veda 節點，7 秒以上的鏡頭就自動開；上游量到 17 支開了 Veda 的鏡頭有 10 支在第 51／119／187 格全畫面閃一下，同鏡同 seed 關掉就沒事，代價是慢約兩成。本機 runtime 跑的是 `C:\AI\tools` 那份，不會隨 `git pull` 更新：在裡面的 `h3_shot.py` 搜尋 `VEDA_MIN_SEC = float(`（新版只在註解留下這個字，要連 `= float(` 一起搜），找得到就是舊版，設環境變數 `H3_VEDA=0` 關掉，或把副本 `tools\` 的 `h3_shot.py` 複製過去（舊檔先改名留底），複製後重跑上游 `smoke_test.py`，全部 OK 再拍。
- 新副本 `tools/` 多了四支審片工具，只看畫面、不呼叫模型。本機 runtime 用 Voice 或 H3 的 Python 從副本執行（要 ffmpeg 與 ffprobe；`framecheck`、`clipcheck` 另要 Pillow 與副本 `tools/` 的 `fonts`；`clipcheck`、`flashcheck`、`colordrift` 要 numpy）。資料夾參數一律傳 `<片資料夾>/out`，鏡頭在 `out/h3/<鏡>/clip.mp4`；傳片資料夾本身時 `flashcheck`、`clipcheck` 會查到 0 鏡卻像是通過，`colordrift` 直接報錯。Apple Silicon Mac 用 `film_mac.py tool <片資料夾> <工具> …`，Python、字型（`FONT_*`）都由它設好；2026-11-27 實跑過 `clipcheck`、`flashcheck`，以及表外的 `stutter`、`blurcheck`、`preflight`（用法與試拍尺寸的誤報見 `media-asset-kit` 的 `references/film-mac.md`）。其他沒有 runtime 的電腦沒有現成環境，字型路徑也只寫了 Windows 與 Linux（要設 `FONT_JH`、`FONT_JHBD`）；沒環境就照上一小節每秒抽格人工看。下表依上游程式與文件；Apple Silicon Mac 2026-11-27 經 `film_mac.py tool` 全部實跑過（結果見 `media-asset-kit` 的 film-mac.md〈跑單支上游工具〉）：
- 上游 `checklists.md` 要的兩項檢查沒有收錄程式，由 `media-asset-kit` 補上（只用 ffmpeg、Pillow 與本機已有的 OpenCV，不下載模型）：角色臉孔盤點 `scripts/castcheck.py`（新角色跟既有角色兩兩並排、人工勾「不像／太像」；有 SFace 模型才量相似度）與剪接點並排圖 `scripts/cut_sheet.py`（每個切點前後各 3 格，前後很像、可能是同構圖跳接的排前面）。Mac 的 `film_mac.py` 在定妝／首幀關卡與剪接關卡自動跑；其他電腦用 `python-tools-python <腳本> …` 直接跑，用法見 `media-asset-kit` 的 `references/film-mac.md`。

| 工具 | 看什麼 | 怎麼判讀 |
| :-- | :-- | :-- |
| `framecheck.py <成片>` | 每秒一格拼成總表（單鏡可加 `--fps 2`） | 一張張看背景冒人、糊掉、道具不連戲、牆上冒旗子 |
| `clipcheck.py <片資料夾>/out` | 逐鏡和首幀的相似度 | 低於 0.7 標 CHECK，通常是 H3 自己切鏡；走位多的鏡會誤報，要看總表 |
| `flashcheck.py --clips <片資料夾>/out` | 全畫面閃爍 | 有閃的鏡不能用，程式回傳 1；背景突然變色也可能抓到 |
| `colordrift.py <片資料夾>/out` | 鏡內整體顏色漂移 | 超過門檻的鏡頭要人看，切鏡或打燈也會觸發 |
| `split_frame_check.py <片資料夾>/out/first` | 首幀被畫成上下或左右兩格（提示詞寫了前後兩個時間點） | 中段接縫比值 ≥ 8 標疑似、回傳 1；真的拼圖就重生首幀，只寫動作開始前的一個姿勢。Mac 實測（2026-11-27）：合成的拼圖 22.3，正常首幀裡講桌邊緣的橫線也到 9.1，報出來一定要人看 |

- 舊版 Ming 工具把「活著」的「著」念成 zhù：繁轉簡時這個字被原樣留下。上游 11-08 已在 `make_ming.py` 修正，同樣只在新版工具裡，舊 runtime 用 Ming 時這類句子要聽過。

**寫提示詞與首幀**

一般 `film.json` 範本的台詞與字幕共用 `text`，`setting` 整支片共用，逐鏡只能用 `extra_constraints` 加限制句。要做到範本沒有的寫法，不能改完 spec 再跑 `h3`：它只跳過已有 `clip.mp4` 的鏡頭，其他都會重寫 `spec.json`。做法是把那一鏡手寫成 `out/h3/<鏡>/spec.json` 後直接拍。Mac 實測（2026-11-27）：複製已拍鏡的 spec、改台詞與限制句、尺寸改上游的 1344×768，`h3_upstream.py h3_shot` 拍 124 格 1903 秒，`h3_shot.py` 照樣做提示詞檢查（沒分拍時印 WARN）；放回 `out/h3/<鏡>/clip.mp4` 後跑 `film_mac.py run <片> h3`，沒有重拍（28 秒），照 `film.json` 的台詞收音比對。**改了台詞就要同步改 `film.json` 那一鏡的 `line.text`**，`h3` 是拿它來比對與上字幕；這一鏡兩個聽寫模型都把「作業」聽成「座右」（相似 0.78，沒到停下的 0.7），像是 H3 念歪，交片前要人聽。同一片混著試拍尺寸的鏡時，film_mac 會先擋下，確定要混用才加 `--allow-preview-clips`：

電影感的提示詞常自己帶出上下黑邊，範本的限制句沒有防這個：在 `film.json` 的 `h3.constraints` 加一句 `NO black letterbox bars`（手寫 spec 加進 `constraints`）。

1. **寫 spec**：先複製同片已拍過的鏡的 `spec.json` 來改，欄位最齊。沒有可複製的，就照副本 `tools/h3_shot.py` 檔頭的欄位，再補兩個檔頭沒寫的：`"draft": true`（範本用的 DMAD 4 步；沒寫會照檔頭範例的 `"steps": 14` 走，耗時與單元約 2–2.4 倍）、`"constraints"`（`film.json` 的 `h3.constraints` 加這鏡的 `extra_constraints`）。`style`、`setting`、`soundscape` 也照 `film.json` 的 `h3` 抄。素材的相對路徑以 spec 所在資料夾為準。
2. **拍**：本機 runtime 先開 ComfyUI，再用 H3 的 Python 跑 `C:\AI\tools\h3_shot.py out\h3\<鏡>\spec.json --out out\h3\<鏡>`。Apple Silicon Mac 用 `media-asset-kit` 的 `h3_upstream.py h3_shot out/h3/<鏡>/spec.json --out out/h3/<鏡>`。Colab 用 `colab batch pipeline/<片名>/out/h3/<鏡>/spec.json --yes`，路徑以副本根為準，成品回到 spec 旁邊。全雲端同步回來的 spec 裡，`first_frame` 與音檔是 `/content/…`，要先改成本機路徑；腳本開機前會檢查 spec 與裡面的素材，找不到就停下。同一鏡用多人 `voice_refs` 時上游 `batch` 不打包，開機後才會失敗，這種鏡只能本機拍，腳本也會擋下。
3. **接回**：有了 `clip.mp4` 再跑 `h3`，它會跳過這鏡並照常收台詞。

- H3 自念的台詞：稱呼後面的逗號常讓它停約 1 秒，要連著念時，`film.json` 保留逗號讓字幕正確，手寫 spec 的 `dialogue` 拿掉逗號；句首的刪節號會變成含糊亂語，要停頓就寫「嗯，」並把閉嘴的停頓寫進動作；同一句連用兩個否定詞或出現相鄰重字，聽起來像口吃。用程式批次改台詞後，確認文字裡沒混進控制字元（上游一次壞掉 23 句，新版 `h3_shot.py` 會直接擋）。
- 沒台詞但會出聲的鏡（笑、嘆氣）也掛角色參考音，把擬聲直接寫進 `line.text`，否則 H3 會配陌生人的聲音。一般範本上字幕會顯示這個擬聲，沒有欄位能留空，`cut` 也會重寫字幕，不想顯示就先跟使用者講這個限制。擬聲和聽寫結果相似度低於 0.7 時 `h3` 會停下，人聽過確認沒問題才加 `ALLOW_REVIEW=1` 繼續。只聽不說的特寫則維持靜音音軌（範本對沒台詞的鏡會自動給），嘴才會閉著。
- `setting` 和環境音都不要寫 crowd、chatter、murmuring、students 這類字；鎖尾幀也擋不住背景被畫上人。特寫的 `setting` 只寫眼前失焦的背景，寫大場面會被拉成遠景（要逐鏡不同就用上面的手寫 spec）。沒台詞的短反應鏡最常自己切到別的構圖，限制句加上不要旗幟、標語與國徽。
- 背後有門口、走廊、窗內房間就容易有人走過，改貼牆或拉上窗簾；同一場連三個 seed 都冒人，就改首幀，不再抽。
- 走路鏡的首幀畫站定、雙腳併攏，動作逐步寫步數，首幀畫在跨步中間只會定住晃動；不是重點就不要寫快走，快走時腿和衣物會糊（要用 14 步見上方尾幀那條的做法與耗時）。
- 手與身體逐張查首幀：背對鏡頭時常左右手相反，不演戲的手藏起來；手要從肩膀一路連得起來；回頭時頭和肩的夾角不超過約 90 度，寫成腳腰肩頭一起轉；拍照的人鏡頭朝被拍者、螢幕朝自己；作揖握拳這類手部特寫盡量收進袖子。
- 連戲：通話中每一鏡的首幀都要有電話，直到掛掉；同場首幀並排比髮型與帽子，提示詞不要寫會改髮型的字。

**劇本與內容**

- 畫面上要讀的字超過約 8 個字就要有人念出來，鏡長配合念的長度。
- 真實案例不能只丟結論，第一次聽的人要知道前因，需要時拆成前因、回應、結論三鏡。片中給的具體做法、職稱、職務歸屬要查得到依據；題材有相關新聞或政策時，寫劇本前先查，官方用語照引，上片前再查一次。
- 雙語片先列每個角色講哪種語言給使用者確認，不要把「所有對話」套到每個人。
- 一個人連講超過約 30 秒，插 1–2 個聽者反應鏡，優先選後面有戲的人。
- 新配角的參考音，先給使用者聽過才拍。

**聽寫、混音與時間**

- 聽寫只驗字、驗不出聲調，也可能把前後鏡的聲音併進來或漏掉短句。整片聽寫標記的句子要逐句回單鏡重聽，只差一個字也要看；畫外念白也要逐字比對，同一個字別鏡念對不代表這鏡也對。破音字怎麼查讀音見 `voice-reply`〈Misread Words (pronunciation swap)〉第 2 步。同一鏡有沒有疊音或第二個人跟著念，聽寫看不出來，要實際聽或看頻譜。畫外念白的聽寫與疊音檢查（上游範本做不到，見〈範本做不到、要靠後製的項目〉）。
- 關掉原聲的鏡是完全無聲，要墊同場底噪（上游範本做不到，見〈範本做不到、要靠後製的項目〉）；沒台詞的笑聲、掌聲不可比台詞大聲；蒙太奇或主題曲段落把 H3 原聲關掉，否則會有含糊人聲。
- 兩句空檔不到 1 秒時，配樂不要放開又壓回去，會變成一聲悶響。換畫面時音樂不要跟著斷，片尾用同一條混音慢慢淡出，不要突然換成純伴奏。空檔不彈回與進片尾的鋪陳（上游範本做不到，見〈範本做不到、要靠後製的項目〉）。
- 換了某一鏡的版本，字幕時間要重算，字幕和實際開口差超過約 0.6 秒就修。修剪鏡尾可能少 1 格，往後會累積錯開，要比對總格數；字幕掛到下一鏡就是徵兆。

### 角色、空間與聲音的補充（原專案團隊的公開教學影片，2026-11）

原專案團隊另外拍了一系列公開的新手教學影片，整理做片時反覆踩到的坑。下面只收副本文件沒寫、跨片都用得到的部分；同樣是單一團隊的經驗，當檢查項用，不是模型保證。

**角色與首幀**

- 角色描述不要用 `dimple` 或酒窩：原專案曾被畫成一顆痣，跟著定妝照傳進後面十幾鏡；只修圖、不改描述，轉頭時痣又長回來。要乾淨的臉就直接寫臉頰乾淨、沒有痣，真的要痣就寫明幾顆、在哪裡。第一張定妝照先放大找臉上的黑點，圖和描述一起改。
- 表情表是給人對照用的，不要整張交給生圖或 H3，免得整張表被畫進畫面；生成時拿定妝照當參考。
- 畫首幀時給生圖用的角色參考圖保留原尺寸，另外補一張臉部特寫。原專案把參考圖縮成一半時，角色跨鏡看起來變得比較成熟；改回原尺寸與加特寫是同時做的，分不出是哪一項見效。送進 H3 的仍照上方「預設只給首幀」。
- 每一鏡的角色清單只放這一鏡真的入鏡的人，多列一個沒出場的角色，畫面就可能憑空多一個人。限制句可以補「沒有人走進畫面」；轉身或遮臉後容易變成另一個角色，就寫明每個人從頭到尾是同一個人、坐在同一個位子。

**鏡頭與空間**

- 兩人以上的場，先畫一張俯視配置圖：誰在左、誰在右、各自背後是什麼、誰已經離場。雙人對話的機位都留在兩人連線的同一側，跨到另一側，兩人的視線就對不上。首幀照劇情順序排開，逐張比視線方向、背景與在場人數。
- 多人鏡裡正在說話的人放在前景、畫面裡最大，嘴型才不會配到別人身上。
- 一鏡不合格最多再抽一次；兩次都不合格，先回頭查描述與首幀再抽，不要只是一直換 seed（合格的照上方「抽到好的就用」；背景冒人另見上方「連三個 seed 都冒人就改首幀」）。
- H3 自己拉遠或換構圖時，那一鏡的限制句補上「不要拉遠，不要換鏡頭」再換 seed。
- 例外（原專案教學的做法，2026-11-15 定案）：台詞已經念完之後 H3 才自己換鏡，而且要剪掉的那一段不影響動作（動作已經做完、後面沒有要交代的反應）時，可以直接把鏡尾剪在換鏡之前，不用重拍。照範本做片時，範本預設的鏡尾是台詞結束再加 `tail` 秒（沒寫就用 `mix.default_tail`，預設 0.55）：在 `film.json` 那一鏡把 `tail` 調小到換鏡之前，那一鏡不要設 `cut_out: "full"`，再跑 `edl`、`cut`、`review`；走 `voice-reply` 路線時改完重跑 `film_voice_reply.py check`。剪點不能早於最後一個字實際念完（見下方〈配音與混音〉句尾那條）；剪完照上方「換了某一鏡的版本」那條重算字幕時間、比對總格數，並看自審第 5 遍有沒有台詞被鏡尾切掉。換鏡發生在台詞或動作還沒結束時，照舊換 seed 重拍。

**配音與混音**

- 照上游 `h3_ref` 路線時的角色參考音（`out/voice/ref_<角色>.wav`）：範本預設由 Breeze TTS 2 依 `voice_sample` 設計，不用錄；改用自己有權利的錄音時，用角色平常講話的語氣錄 10 秒上下（教學建議 10–20 秒，但同一個檔也是 BreezyVoice 備案的參考音，`media-asset-kit` 建議 3–10 秒，兩邊都可能用到就取 10 秒左右），`voice_sample` 要改成和錄音一字不差（見〈語音〉）。要吼、要哭的鏡另備一段那種語氣的參考音：原專案拿平常語氣的參考音去配喊話鏡，聲音是像了，音高卻掉了一大截。範本每個角色只有一個參考音，那一鏡要照〈寫提示詞與首幀〉手寫 spec，把參考音改指那一段。雲端 H3 參考模式送的是念好的台詞（每段 2–15 秒、合計不超過 15 秒），不套這條。
- 角色參考音不要拿去升調或變速：處理過的參考音會讓克隆念不準。
- 選聲音時（新配角的參考音、換配音引擎），試聽句刻意放進兩岸念法不同的詞，例如星期、企業、品質，聽整句是不是台灣腔；聽寫全對、聲音很像本人，都不代表口音對。整句腔調不對就換參考音或換引擎，不靠拼音逐字修。換引擎的順序：上游路線照下方〈語音〉表（H3 自念 → 換字 → 真人錄那一句 → Ming → BreezyVoice）；`voice-reply` 路線照 `knowledge/聲音生成路由.md`，先問使用者，全片一個引擎。
- 句尾要單獨聽：聽寫如果只比到稿子的最後一個字，稿外多念的尾音（例如多一句「對啊」）和被吃掉的句尾都會漏掉。比對最後一個字念完的時間和音軌真正結束的時間，差很多就單聽尾巴。句尾被吃掉時，可以試著只在手寫 spec 的 `dialogue` 把句尾的句號改成刪節號再重抽（`film.json` 的 `text` 也是字幕，不要改；只限句尾，句首的刪節號會變含糊，見上方〈寫提示詞與首幀〉）。剪接點不能早於最後一個字實際念完的時間，字幕或稿子上的時間不準。稿外多念的尾音：上游固定音軌（Ming、BreezyVoice、真人錄音，寫進 `voice_picks.json` 的那幾筆）在 H3 對嘴之前先把音檔裁掉；`voice-reply` 路線不能手動裁（`check` 會比對每句音檔的雜湊），改用 `vr_text` 重跑 `make`；H3 自念的鏡頭照上方「不合格就重拍到合格」處理。
- 混音（原專案團隊教學影片的起點，最後以混好的成片聽得清每個字為準）：照範本做片時，台詞期間的配樂音量是 `film.json` 的 `mix.music_under_lines`（線性倍率，範本預設 0.30、README 建議 0.15–0.30），教學的起點「降到原本的一成半」就是設成 0.15，不要在管線外再壓一次；成片響度由 `mix.target_lufs`（預設 −15.5）處理，不用改。不走範本、自己混音時（例如下方 B 路線），起點是：台詞期間配樂約原音量的 15%、環境音比台詞低約 16 dB、成片約 −16 LUFS。配樂整段維持同一個壓低量，聽不清就整段再壓一點，不逐句忽高忽低（見上方「空檔不到 1 秒」那條）。覺得吵或聽不清時先分軌量，找出是哪一軌蓋住台詞再調那一軌，不只聽人聲單獨的版本就交。自己混音若用 ffmpeg `loudnorm` 兩段式（`linear=true` 加上第一段量到的數值）想做固定增益：ffmpeg 文件寫明它只在「做得到時」才線性，目標 LRA 比來源小，或拉到目標響度後峰值會超過 `TP` 時，會自己退回動態模式，效果像自動增益，整片響度量起來仍正常（上游 2026-11 混預告片時開場因此被壓低約 8 dB）。要確定是固定增益，就自己算增益值、後面接 `alimiter` 擋峰值，交片前分段量響度，不只量整片。旁白型影片另有 `video-creation-automation` 的實測偏好，兩者是不同片型的起點。原專案團隊半年內發布的短劇實測（2026-11～12，3 集，人聲與伴奏分開量）：台詞時配樂比台詞低約 25–27 dB、空檔時低約 17–22 dB（說話時壓低 5–8 dB），配樂節奏明顯；動作以外幾乎不加音效（每分鐘 0–2 個、比台詞低 6–14 dB）；成片 −13.8～−15.5 LUFS、真峰值 −3.5～−4.7 dB；字幕白字黑描邊放在下方，片尾卡黑底配金黃標題。照範本混時 `music_under_lines` 0.15 起，混完分軌量，配樂聽起來比這個大就再往下調。
- 音效當提示音（叮、升級聲）跟台詞放在一起時的前後時間，見 `media-asset-kit`〈判斷與規則〉。

### 審片與發布前的補充（原專案團隊的公開教學影片第 4 集，2026-11）

同一系列教學影片講審片的一集。副本已有的部分（每秒一格的總表、`flashcheck.py` 抓閃爍、Veda 預設不開）見上方〈自審與拍攝的實測補充〉，這裡只補還沒寫過的；一樣是單一團隊的經驗，當檢查項用。

**先讓第一次讀的人看故事**

- 原專案 73 鏡都拍完、畫面也讓 AI 檢查過，最後還是整集重寫：退回的五條意見有四條在講故事，觀眾不知道角色為什麼這樣做。例如講師臨時不能來，大家急著拱人上台，片裡卻沒說原因是研習時數會不算，補了兩鏡才看得懂。兩次都是人看出來的，AI 自審沒抓到。
- 所以劇本關卡交劇本時，另寫一段純故事文字一起交（不附鏡號，也不附作者自己的設定說明），請使用者找一個還沒看過的人讀，只問一句：「哪一句看不懂？」卡住的地方，就檢查那個角色的行動原因有沒有用台詞或畫面交代在片裡；只寫在設定裡、作者自己知道的不算。Agent 可以先列出每個角色的主要行動和交代原因的鏡號給人對照，但不能代替第一次讀的人。
- 人工關卡 3 再請一位第一次看的人看成片，問同一句。
- 使用者找不到人或決定略過時，照實記在片資料夾的 `out/review/`（上游自審也輸出到這裡；還沒有就建），不當成已經測過。

**快速的手部動作要加密看**

- 每秒一格的總表在 24 格裡只看到一格，不到一秒的手部動作會漏掉（教學例：分鏡要大拇指壓住貼紙，成片卻是食指碰一下就離開）。分鏡寫了特定手部動作的鏡頭，單鏡跑 `framecheck.py out/h3/<鏡>/clip.mp4 --fps 6` 看每秒六格，逐格對照分鏡寫的動作，不對就重拍。沒有 runtime 的電腦用 ffmpeg `-vf fps=6` 抽格人工看。手和肩膀是不是同一隻手這類檢查在副本的 `checklists.md`。

**念錯過的字，交片前專門再聽一次**

- 整句聽寫的字都對，讀音還是可能錯（教學例：「重拍」的「重」念成「重量」的重）。交片前把以前念錯過的字從全片台詞裡找出來，那幾句請人專門聽。
- 機器檢查的兩個盲點（上游 2026-11-12～14 的紀錄）：量音高只看得出聲調，聲母、韻母跑掉（例：「抓」念成「多」）量不出來；聽寫時如果給了含專有名詞的提示詞，辨識會把念歪的字拉回正確字。所以查讀音時另做一次**不帶提示**的逐句聽寫（引擎照下方〈語音轉文字〉與全域 STT 路線，Groq 優先），跟原文不同的破音字一律換同音字重配或重抽，不靠音高自己判定「念對了」。
- 寫台詞時：上游用 Ming 克隆聲音實測，英文「AI」後面緊接的第一個中文字常念歪，放句首最嚴重；同一個字前面沒有 AI 時就穩。修法要兩件一起做：AI 不放句首，而且後面緊接「先、都」這類短字（「讓 AI 先把問題標出來」）。只移到句中不夠，上游「被 AI 標出來」仍會念歪。只用一個克隆參考音測過，其他聲音與引擎照樣逐句聽。
- 上游路線（本機 runtime）：新副本的 `tools/pron_guard.py` 和規則檔 `pron_guard_rules.json` 就是做這件事，用法在副本 `docs/03_規則與踩坑.md`。前提和下方〈選用：只換念錯的字〉相同：它會載入 `vc_swap.py`，所以換聲環境要先裝好、新版工具要複製到 `C:\AI\tools`（`pron_guard.py` 與規則檔也要一起複製），第一次執行會下載 MMS_FA 與 `large-v3`，先問使用者；聽寫寫死用 `large-v3`＋CUDA。Apple Silicon Mac 改用 `film_mac.py tool <片資料夾> pron_guard.py …`：film_mac 的啟動修補把聽寫轉成 CPU 上的 turbo（門檻 0.85 是在 large-v3 上調的，見上方〈Apple Silicon Mac 本機做片〉），不用複製到 `C:\AI\tools`。每句的 `lines.json`（id、字幕、送去配音的文字）要自己組。Mac 實測（2026-11-27）：兩句測試配音 18 秒跑完；故意沒換字的那句抓到「重拍應寫蟲拍」；Edge 女聲念的「標」兩句都被音高檢查判成太低，報出來的字一律要人聽。音高檢查靠 MMS_FA，營利時見 [licenses-and-limits.md](licenses-and-limits.md)。它讀的是自己同一個資料夾裡的規則檔，所以規則加進 `C:\AI\tools` 那份（不在 git 底下，不會擋 `install` 更新副本）；使用者自己的讀音規則主版本仍記在 `knowledge/讀音換字表.md`，之後重新複製新版規則檔時再補回。wav 資料夾要放 `<id>.wav`，H3 自己念的台詞要先從 `clip.mp4` 抽出音檔。Windows 本機 runtime 的這套步驟依上游程式與文件；Mac 經 `film_mac.py tool` 實跑過（2026-11-27，見上一句的實測）。
- `voice-reply` 路線：照 `voice-reply`〈Misread Words〉，查 `knowledge/讀音換字表.md` 記過的字。
- `media-asset-kit` 的本機 TTS（Ming、BreezyVoice、Drama 3）：合成前自動套用它的讀音換字表（上游規則改寫、依引擎分類），`media_kit.py pron --engine <引擎> --text "…"` 只印出換字結果、不合成；Mac 的 `film_mac` 讀音自審也併入同一份表。H3 自己念的台詞寫 spec 前先用 `--engine h3` 試跑，照建議改台詞。見 `media-asset-kit` 的 `references/pronunciation-rules.md`。

**成片分遍看**

- 人工關卡 3 請使用者從頭看三、四遍，每一遍只盯一件事：發音、畫面、劇情、節奏（有沒有停太久、觀眾還沒看懂就跳走）。改了任何一鏡就從頭再看。明確的錯一定修，要磨到多細由使用者決定。
- 審片照上游 `docs/04`：抽出來的格子放到 100% 原尺寸看，不看縮圖；回報問題寫成片時間碼；沒被點名的地方不要動。
- 使用者看完要改時，收意見與回報照 `video-creation-automation/references/gotchas.md`〈修改回合〉：請他講成片時間碼、畫面哪裡、一句為什麼，一版的意見一次列完；新版逐條回報改了什麼、在第幾秒，沒改的寫原因，`out/review/REVISIONS.md` 加一列；只重拍改到的鏡，調 `tail` 就能解決的不重拍。重拍前先回一句：重拍哪幾鏡、各用 4 步或 14 步、在哪裡跑。Colab 與 RunPod 照 `SKILL.md` 既有的花費關卡（腳本先印預估，同意後才加 `--yes`），不另立一套；本機報預估時間。
- 人看出來、下次 AI 能先查的錯，修好後記進這支片的 `out/review/`；有個人助手記憶層的話，照它的規則也記一筆。同一類錯第二次出現時，提議寫進本 skill。

**公開前逐項查授權**

- 照 [licenses-and-limits.md](licenses-and-limits.md)〈公開前逐項查核〉做，查核紀錄寫在 `out/review/`，交付說明指向它。

### 選用：替換已拍好鏡頭裡的角色（換角色／換頭）

用在鏡頭本身已經合格（場景、動作、對嘴都好），只是人要換掉的時候，例如同一支片換主角，或某一鏡的臉跑掉了。上游 2026-11-01 起的 `tools/h3_edit.py` 多了兩種做法，用社群作者 Alissonerdx 訓練的 LoRA，把原片整段當成引導畫面：

| `recipe` | 換掉什麼 | 留下什麼 | LoRA 授權 |
| :-- | :-- | :-- | :-- |
| `body_swap` | 整個人：臉、頭髮、身形、服裝 | 場景、鏡頭、動作、表情、原音 | BFS Character Swap Community License 1.1：個人、教學與商用都可以，做出來的影片可以公開或販售；年營收超過 100 萬美元的組織拿來商用時，要在片尾或說明標示作者與 LoRA 並附模型頁連結；不能單獨販售權重，也不能做成 API 或 SaaS 服務 |
| `head_swap` | 只換頭 | 身體、服裝、表演、原音 | **沒有標示授權**（上游 2026-11-01 查證時，模型頁的授權清單沒有列它；等同保留所有權利）：只當自己測試，公開或營利前請使用者自己確認 |

兩個都是 H3 的衍生作品，H3 的授權、地區與 AI 標示規定照樣適用（見 [licenses-and-limits.md](licenses-and-limits.md)）。

**先過四關**：

1. **人物與原片都要有權利**：新角色只能是專案自己的角色，或本人同意、使用者有權使用肖像的真人；不換成公眾人物或其他人的臉（上游 `h3_edit.py` 開頭寫的規則，與 [licenses-and-limits.md](licenses-and-limits.md)〈先確認的四件事〉第 4 點一致）。被換的原片也要是使用者有權使用的素材，例如自己用 H3 拍的鏡頭。
2. **本機 runtime 或 64GB Apple Silicon Mac**：要 Windows＋NVIDIA、已照上游裝好 H3；Mac 經 `media-asset-kit` 的 `h3_upstream.py h3_edit`，跑 `$MEDIA_KIT_HOME/h3/upstream` 那份（不經 `C:\AI\tools`，下面第 3 點不適用），LoRA 在 `install h3motion` 裡（做法與實測見它的 `references/h3-local.md`〈換角色〉）。Colab 雖然會把整個 `tools/` 一起上傳，但雲端沒有呼叫它的入口，雲端安裝也不下載這兩個 LoRA。
3. **實際執行的那份要夠新**：真正執行的是 runtime 裡的 `C:\AI\tools\h3_edit.py`，它是安裝時從副本複製過去的，`local_film_setup.py install` 的 `git pull --ff-only` 只更新副本、不會更新它。先 `install` 更新副本，再在 `C:\AI\tools\h3_edit.py` 搜尋 `RECIPES`；找不到就把副本 `tools\` 裡的 `h3_edit.py` 與 `h3_shot.py` 兩個檔複製到 `C:\AI\tools`（recipe 會呼叫 `h3_shot.py`），舊檔先改名留底。只複製這兩個就好；要整個 `tools\` 重新複製也可以，但之後要再跑一次 `groq-pick --enable`，否則 Groq 版挑音會被蓋回原版。新版 `h3_shot.py` 也會改到一般鏡頭的生成方式（例如上游 11-02 改了預設值），複製後先重跑上游 `smoke_test.py`，全部 OK 再拍。
4. **下載要先問**：兩個 LoRA 合計約 390MB，清單是副本的 `setup/downloads_swap.json`。先把大小和上表的授權講給使用者聽，同意後才在副本的 `setup` 資料夾用 H3 的 Python 跑 `download.py downloads_swap.json`；上游下載程式會比對清單裡的 SHA-256。

**怎麼做**：在那一鏡旁邊寫一份 `edit.json`，至少有 `source_video`（原片）、`identity_image`（新角色的定妝照）、`recipe` 與 `details`。`details` 用英文寫：`body_swap` 從頭寫到腳、第一個字是性別、不加冠詞與句點；`head_swap` 只寫臉和頭（臉型、膚色、眼睛、髮型、眼鏡）；沒寫 `details` 時程式會改用 `new_desc`。`describe`、`old_desc`、`style`、`setting`、`soundscape` 在這兩種做法下不會用到。先加 `--dry-run` 只產生 `prompt.txt` 給人看，再正式跑：

```bat
C:\AI\H3\venv\Scripts\python.exe C:\AI\tools\h3_edit.py edit.json --out <輸出資料夾> --dry-run
```

**上游實測與注意**：

- 新舊角色長得差很多時換得動，台詞近景也能留住場景、其他人和原音；兩個外型很像的人（同年齡、同制服）換不太動。
- `head_swap` 會讓畫面色調偏暖，和前後鏡頭並排檢查，必要時在剪接時調色。
- 原片會被裁成 17 的倍數再加 5 格，至少 22 格；尾巴最多少 16 格（約 0.7 秒），聲音也跟著變短，剪接時對一下長度。上游一律當 24fps 處理（H3 拍的鏡頭就是 24fps），其他來源的影片先轉成 24fps 再換，否則長度和原音會對不上。
- 換完的鏡頭照常跑抽格、聽寫與自審；`TOOL_EVALUATION.md` 的 `gen-local-ai-film` 列寫明用了哪個 `recipe`、LoRA 名稱與授權。

### 選用：只換念錯的字（`vc_swap.py`，上游 2026-11-07）

只錯一兩個字、其他都好時，不用整句重配，也不用重拍。上游工具先用強制對齊找到那個字，讓 Ming 用角色參考音念含這個字的短句，切下來移調、拉成原長度接回，再整句換聲抹平接縫。整句長度不變、嘴型照舊，最適合聲調錯和破音字；嘴型差很多的字要另外看畫面。

只用在照上游 H3 自念或固定音軌的片。全片走 `voice-reply` 時，念錯字用下方〈工具無法使用時：voice-reply 固定音軌〉的 `vr_text` 重念。

**先過四關**：

1. **本機 runtime 或 Apple Silicon Mac**：要 Windows＋NVIDIA 的 Voice 環境，分軌、對齊、Ming、換聲都在本機跑；Mac 用 `media-asset-kit` 的 `vc_swap_mac.py`（上游 `vc_swap.py` 原封不動；安裝 `install vcswap`，要先有 `breezyvoice`、`separator`、`ming`，取代下面第 2、3 點與 `C:\AI` 指令；見它的 `references/components.md`〈台詞換字〉）。Colab 沒有呼叫它的入口。
2. **Ming 與換聲要先裝好**：Ming 照上游 `AGENT_SETUP.md` 2f 選裝，要先經使用者同意；`vc_swap.py` 會呼叫 BreezyVoice 環境跑 `cosy_vc.py`，先確認上游安裝步驟都完成。
3. **工具要夠新**：`C:\AI\tools` 不隨 `git pull` 更新。找不到 `vc_swap.py` 時，把副本 `tools\` 的 `vc_swap.py`、`pron_check.py`、`make_ming.py`、`cosy_vc.py`、`breeze_tailfilter.py`、`asr_pick.py` 複製過去，舊檔先改名留底。這台用過 `groq-pick --enable` 的話先跑 `groq-pick --status`，顯示要更新就重跑 `groq-pick --enable`：舊版 Groq 挑音沒有把上游的工具函式接出來，Ming 碰到要重審的句子會中斷。
4. **下載與授權**：第一次執行可能自動下載兩個模型：對齊用的 MMS_FA，以及聽寫用的 faster-whisper `large-v3`（約 3GB）。`vc_swap.py` 與 `asr_pick.py` 載入 `large-v3` 時沒指定上游安裝步驟用的 `C:/AI/Voice/models/whisper`，所以預設快取沒有時會再抓一份（依上游程式，未實跑）。先告訴使用者這兩項，同意後才跑。MMS_FA 是 CC-BY-NC 4.0，營利作品不能用（見 [licenses-and-limits.md](licenses-and-limits.md)）。參考音要是自己有權利的聲音。

**怎麼做**：在 `out/h3/<鏡>/` 寫一份 `job.json`，路徑都相對於它：`src`（`clip.mp4`）、`line`（來源實際念的整句，念錯的字照正確字寫）、`ref`（`../../voice/ref_<角色>.wav`）、`ref_text`（該角色 `film.json` 的 `voice_sample`；範本的參考音旁邊沒有 `voice_profile.json`，省略會報錯）、`swaps`（`[{"at": "定位片段", "char": "要換的字"}]`）、`out`（`clip_fixed.mp4`），其他欄位看檔頭說明。再切到 `out\h3\<鏡>\` 裡，用 Voice 環境執行，以下依上游程式，未實跑：

```bat
C:\AI\Voice\venv\Scripts\python.exe C:\AI\tools\vc_swap.py job.json
```

**判讀**：看 `clip_fixed_vcswap/report.json`，拉長倍率超出 0.7–1.4 就改 `tts` 寫法重跑；接縫一定要人聽。要移調 5 半音以上，或換完的字和下一個字中間斷掉時，上游改成 Ming 用同一個參考音把短句整句重念、多抽幾支再挑。

**接回成片**：人聽過接縫後，把 `clip.mp4` 改名留底，`clip_fixed.mp4` 改名成 `clip.mp4`，先開 ComfyUI，再跑 `h3`（不會重拍，會重新收這句台詞）、`edl`、`cut`、`review`。固定音軌的句子則是 `src` 放那句的 wav、`out` 放新的 wav，人聽過後換掉 `voice_picks.json` 指的音檔，再跑 `edl`、`cut`、`review`。

### 選用：最後手段修壞鏡（Gemini Omni 1.2 Flash，上游 2026-11-07～08）

重抽、鎖尾幀、換首幀都修不好的鏡頭（背景冒人、冒旗子、多出道具），才考慮把那一鏡送去改片。只當修片工具，不拿來生成正片，也不自動使用。這裡只支援**使用者自己在 Google Flow 操作**。上游也用過 Gemini API，但本 skill 沒有呼叫腳本，Agent 不自己打 API；要走 API 得先另外整合並驗收。

**每次都先問使用者同意這兩件事**：

- **費用**：Flow 依方案點數扣，送出前看畫面顯示的點數，報給使用者，每試一次都算。比較基準：API 模型 `gemini-omni-1.2-flash` 沒有免費層，輸出 720p 每秒約 0.07 美元，上傳的影片另計輸入費（2026-11-09 讀 Google 官方價目頁，價格會變）；上游估算約是 Colab 跑 H3 的 16–35 倍。
- **上傳**：鏡頭會送到 Google 處理。H3 的授權排除美國、歐盟、英國、南韓，也涵蓋產出的散布與展示，送出前把這點講清楚，由使用者決定。未公開或機密素材不上傳。

**怎麼做**（以下依上游程式判斷，未實跑）：

1. 把 `out/h3/<鏡>/clip.mp4` 的路徑給使用者，請使用者在 Flow 選 Gemini Omni 1.2 Flash、上傳這一鏡，提示詞寫短句，上游用的是「Remove X. Keep everything else exactly the same.」。
2. 成品下載成同資料夾的 `clip_omni.mp4`，用 `ffprobe` 比對新舊長度。比原鏡短就不接回：`edl` 用實際長度裁切，後面的動作或句尾會不見。
3. 解析度不用轉：`cut` 會把每一鏡統一縮放成 1920×1080、24fps。Omni 輸出 720p、H3 原鏡是 1344×768，比例略有差，接回後要和前後鏡抽格比對有沒有黑邊或構圖跑掉。
4. 接到片子裡，一律保留原鏡的音軌（`h3` 會從 `clip.mp4` 重新收台詞）並裁成原鏡長度：先把 `clip.mp4` 改名 `clip_orig.mp4`，再跑 `ffmpeg -i clip_omni.mp4 -i clip_orig.mp4 -map 0:v:0 -map 1:a:0 -t <原鏡秒數> -c:v libx264 -crf 12 -c:a copy clip.mp4`。
5. 重組成片：本機 runtime 先開 ComfyUI，再跑 `h3`（不會重拍）、`edl`、`cut`、`review`；全雲端分兩段（腳本不讓一次跨過人工關卡 2）：先 `colab film pipeline/<片名> h3 --yes`，看過那一鏡再 `colab film pipeline/<片名> edl cut review --yes`；大小不同的 `clip.mp4` 會重新上傳、蓋掉雲端那份。Mac 同樣是 `film_mac.py run <片> h3`，看過再 `run <片> edl cut review`。機器已被收回時要先 `colab start --yes`，會再付開機費，`out/` 也會整包重傳（見 [colab-cloud.md](colab-cloud.md)），先告訴使用者。

**限制（上游 2026-11-07～08 實測）**：橫式片能修乾淨，直式上傳 5 次全被擋（沒給原因、沒扣點）；整個畫面會重畫，臉相似度約 0.85–0.93，有台詞的鏡要再查嘴型；不能給角色參考音。修完照常跑抽格與自審，`TOOL_EVALUATION.md` 實際用到的那一列寫明哪幾鏡用了它與實際花費，片尾工具名單也要列上。

### H3 拍不好的複雜動作鏡（上游 2026-12-02）

丟接東西、用工具撬開、抱重物走路、打鬥這類鏡頭，上游記錄 H3 常拍出手穿過道具、東西打到身上彈開、道具半路變形。先用免費的本機做法，細節照副本 `checklists.md`〈技術可行性〉：拆成更短的鏡、接住的那一鏡鎖尾幀、重要動作改 14 步並多抽幾個 seed、出手前的預備動作不拍。

上游另外提議改送 Seedance 2.5（副本 `tools/sd25_shot.py`，經 Kie.ai）或 MAGI-2（Kie.ai），兩者都按次付費、都要帳號，首幀與角色參考音會上傳。

- **Seedance 2.5**：改用 `media-asset-kit` 的 `scripts/kie_video.py`（吃同一份 `spec.json`），不執行副本的 `sd25_shot.py`。先 `estimate` 算每鏡秒數、點數與美元，`submit --dry-run` 看會送出的內容（不讀 key、不連網），把估價給使用者看、同意後才 `submit --yes`；key 存在 `{{CODEX_HOME}}/secrets/kie_api_key`（`kie_video.py` 依序讀 `KIE_API_KEY` 環境變數、`KIE_KEY_FILE`、這個檔，和 `kie_suno.py` 相同；不要把 key 寫進 shell 設定檔或專案），`TOOL_EVALUATION.md` 要加上選填列 `paid-seedance-kie` 並寫成 `selected`（沒寫就當 `excluded`，程式會擋）。帳號、儲值、建立 key 由使用者自己做；計價去哪查、每支片怎麼估，見 `media-asset-kit` 的 `references/paid-cloud-video.md`。
- **MAGI-2**：沒有轉接程式（上游沒收錄程式，Kie.ai 的文件頁 2026-12-07 打不開、價格頁也查不到），`TOOL_EVALUATION.md` 的選填列 `paid-magi2-kie` 不寫（當 `excluded`）或記 `unavailable`；要用時先確認官方文件與價格再補轉接。
- 用了 Seedance 的話：每鏡只送一版，不行就拆成更短的鏡（每段至少 4 秒）再送；只吃一個角色參考音，參考音只當音色（台詞會重念，接回後要重新聽寫）；不能鎖尾幀；多人對話鏡先拆成單人。這些限制照副本 `docs/03`。

## 與全域規則的接法

### 語音

| 用途 | 走哪條路 | 備註 |
| :-- | :-- | :-- |
| 角色台詞：有工具時（預設） | 有 Colab、裝好上游 runtime 的 NVIDIA 電腦，或 64GB Apple Silicon Mac（Mac 上的指令見上方〈Apple Silicon Mac 本機做片〉第 4 步）：整支片照上游的軟體預設。`h3_ref` 讓 H3 拿角色參考音自念；抽 2–3 次仍念錯的句子，修法依序（2026-11-15 定案，照原專案教學）：只錯一兩個字先用 `vc_swap.py` 換字（見〈選用：只換念錯的字〉）；不行就請人錄那一句，當單句 `fixed` 固定音軌（錄好的音檔和 Ming 一樣，手動整筆寫進 `voice_picks.json` 再重拍那一鏡）；沒人能錄才用 Ming-3.0-TTS（原專案 10-29 起的固定音軌預設），用不了 Ming 時退到 BreezyVoice（上游 `voices`；台詞會送到微軟 Edge-TTS 做答案卷，先告訴使用者、這一片當次同意才跑，營利作品不走；Colab 的 `colab film` 與 Mac 的 `film_mac.py run` 要加 `--allow-edge-tts`，沒加會停；本機 runtime 跑上游前先跑 `local_film_setup.py runtime-preflight`，見下方〈本機 runtime 跑 BreezyVoice 前先跑前置檢查〉）。真人錄這一步只在角色參考音本來就是那個人的錄音、他本人同意也錄得到時用；參考音是 Breeze TTS 2 設計的聲音時，換成真人會讓角色變聲（上游：角色參考音定了就不要換），跳過這一步，除非使用者接受。參考音照上游：全部台詞都是 `h3_ref` 時跑 `voices`，用 Breeze TTS 2 設計（非商用授權），或改用本人同意、自己有權利的錄音（放成 `out/voice/ref_<角色>.wav`，錄音內容要和 `film.json` 該角色的 `voice_sample` 一字不差，上游會跳過已存在的檔）；先確認實際 runtime 支援 | H3 跑完上游會分離人聲、聽寫比對原文。這條路的聲音不經本 skill 的 `check`／讀本，成片仍要人實際聽過。上游的 `make_film.py` 沒有 Ming 這一步：本機要用 Ming 得先經使用者同意、照上游 `AGENT_SETUP.md` 2f 選裝，再對念錯的那一句：在 `line` 加 `"voice_mode": "fixed"`，手動跑 `make_ming.cmd jobs.json`，把結果整筆寫進 `voice_picks.json` 的 `"<台詞序號>"`（`file` 指向新音檔，拿掉舊的 `source: "h3"` 與 `at`，上游 `edl` 靠它們決定開口時間），不要跑 `voices`；刪掉 `out/h3/<鏡>/clip.mp4`，再跑 `ONLY=<鏡> h3` 讓 H3 照音軌對嘴。注意：上游 `voices` 會把所有 `fixed` 句子都用 BreezyVoice 重念並寫進 `voice_picks.json`，已經用 Ming 修好或請人錄好的句子也會被蓋掉，而那一鏡的 `clip.mp4` 還在、`h3` 不會重拍，聲音和嘴型就對不上；所以同一支片已有 Ming 或真人錄音的句子、又要讓別的句子走 BreezyVoice 時，先備份那幾筆 `voice_picks.json`，跑完 `voices` 再寫回。Colab 上一般短片沒有呼叫 `vc_swap.py` 與 Ming 的入口，所以 Colab 上念錯的句子先照上面的條件請人錄，沒人能錄才走 BreezyVoice（同一支片已有真人錄音的句子時，照上面的注意先備份那幾筆）：加 `fixed` 後跑 `voices`（它只念 `fixed` 的句子，參考音已存在會跳過），再重拍那一鏡（Colab 上重拍要先清掉雲端那份，見 colab-cloud）。上游不給 stage 會整條跑完，之後一律明列 stage |
| 角色台詞：工具無法使用時 | 才改走 `voice-reply` 與真人克隆路線。完全沒有工具、走雲端 H3 參考模式時，需要的角色聲音改用 `voice-reply` 產生（每個角色先問男聲或女聲），要克隆的聲音走 `voice-reply --breeze-profile`（克隆順序見 `knowledge/聲音生成路由.md`）；整支片改 `fixed` 時不需要參考音。完全沒有 Colab 或 NVIDIA：走下方〈不用 Colab〉，台詞用 `voice-reply`，要克隆的聲音直接 `voice-reply --breeze-profile`，每一鏡用雲端 H3 的參考模式照配音對嘴。有工具跑 H3、但念錯的句子 Ming、BreezyVoice 都救不回來、也沒人能錄，且使用者同意整支片改走：整支片的 `voice_mode` 設成 `fixed`，刪掉所有已用 `h3_ref` 拍好的有台詞鏡頭（`out/h3/<鏡>/clip.mp4`；Colab 上要清掉雲端那份），用 `film_voice_reply.py`，由真人擔任的角色走克隆路線（見下方第 4 點） | 聲音引擎與台詞模式分開確認；這條路不跑 `voices`（有 `fixed` 句子時它會用 BreezyVoice）。角色性別與年齡不猜測 |
| 由真人擔任的角色（工具無法使用時） | 只用本人同意、已經建好的克隆 profile：`film_voice_reply.py make` 加 `--profile 角色=<name>`，那個角色的台詞經 `voice-reply --breeze-profile <name>` 念（引擎選法見下方第 4 點；停下後經使用者同意改本機 VoxCPM2），見下方〈工具無法使用時：voice-reply 固定音軌〉第 4 點 | 使用者指名要那個人的聲音才用，台詞先給本人看過。不用先跑 `voices`。不把真人錄音當 BreezyVoice 的零樣本參考音，也不換成別人的聲音 |
| 旁白、片頭片尾口播 | `voice-reply --use narration` 旁白路線，先問男聲或女聲 | 機密文字用 `--engine say` |
| 挑音用的發音對照 | 上游用 edge-tts 的 zh-TW 聲音當對照 | 與全域 Edge-TTS 路線一致；只用來比對，不進成片 |

#### 工具無法使用時：voice-reply 固定音軌

這一節用在有工具跑 H3、但念錯的句子 Ming、BreezyVoice 都救不回來、也沒人能錄，使用者同意整支片改走固定音軌的時候。改走前先刪掉所有已用 `h3_ref` 拍好的有台詞鏡頭，否則 `h3` 會跳過它們，`check` 也看不出來。`fixed` 路線的 `voices` 會產生 BreezyVoice 完整台詞；`scripts/film_voice_reply.py` 取代它，用共用入口產生完整固定台詞與 `voice_picks.json`，不改上游程式。

上游新版將 `film.json` 的 `voice_mode` 預設為 `h3_ref`（由 H3 自行念詞），工具可用時本 skill 就照上游走這條路，不經本腳本。改走 `voice-reply` 時，先把全域 `voice_mode` 設為 `fixed`，並確認每個有台詞鏡頭解析出的模式也都是 `fixed`；同一支片不混用，逐句覆寫成其他模式會被 `film_voice_reply.py make` 與 `check` 擋下。

照上游走 `h3_ref` 時，規劃上要注意（2026-10-24 上游版本，以實際副本為準）：

- 讀本改成只有草圖與字幕的靜音版，不先合成聲音；上游 `assemble_read.py` 會依台詞字數估每鏡 H3 長度，取「中文字與英數字數 ÷ 3，再加 2 秒」、鏡表秒數與 3 秒三者中最大的，再往上進位到 0.5 秒。算出來超過 12 秒的鏡要拆。
- 估得偏長沒關係：上游實測有一部分句子晚 1.5–2 秒才開口，剪接時照實際開口點裁掉空白。
- 新版 `h3_shot.py` 允許同一鏡給兩到三位說話者各自的參考音（`audio.voice_refs`，最多 3 個）；舊副本只接受單一 `voice_ref`。用之前先在副本的 `tools/h3_shot.py` 搜尋 `voice_refs`，找不到就是舊版。
- 這條路的聲音不經本 skill 的 `check`，本機 `table_read.py` 也只處理固定音軌；成片仍要分離人聲、聽寫比對原文並讓人實際聽過。

```bash
V="{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/film_voice_reply.py"
python3 "$V" make <片資料夾> --gender zhe=male --gender chen=female
python3 "$V" make <片資料夾> --gender chen=female --profile host=<name>   # host 由真人擔任
python3 "$V" check <片資料夾>
```

1. **先問每個說話角色要男聲還是女聲**，加 `--gender 角色=female|male`。少一個就停下並列出角色的 `voice_design`，不從描述猜。
2. **全片一個引擎**（由真人擔任的角色除外，見第 4 點）：角色台詞和旁白走同一條 `voice-reply --use narration` 路線（2026-11-01，引擎順序見 `knowledge/聲音生成路由.md`），全片從第一個能用的引擎起跑。Fish Audio 與 Breeze Blue 每個性別只有一個聲音，同性別的角色會撞聲，腳本會停下來讓使用者決定接受（`--allow-same-voice`）或改從 Edge 起跑再用 `--voice`／`--pitch` 拉開。某一句失敗先用同一個引擎重試兩次（Edge 偶爾會回「沒收到音訊」），還是掉到下一個引擎（額度、網路）才全片改用那個引擎重念；同一個角色中途換了聲音也一樣重試，重試後還是不同就停下。機密台詞加 `--engine say`，走 voice-reply 的本機語音（Apple 神經語音；女聲沒裝時退成 macOS `say`，男聲沒裝就停），不上傳。
3. **同性別的角色會撞聲**：腳本會停下。先各產一句試聽給使用者挑，再加 `--voice 角色=zh-TW-HsiaoYuNeural`（Edge 的另一個女聲）、`--pitch 角色=+20Hz`，或使用者接受同一個聲音時加 `--allow-same-voice`。指定聲音或音高時全片用 Edge-TTS。
4. **由真人擔任的角色**：使用者指名要某個人的聲音，而且那個人已經同意並建好克隆 profile（`voice-reply` skill 的 `breeze-voice clone`）時，加 `--profile 角色=<name>`。這個角色不用 `--gender`（讀 profile 的性別），也不能加 `--voice`／`--pitch`／`--rate`。先跑 `--dry-run`，它會列出這個角色要念的每一句，先給本人看過，不讓真人的聲音說本人不會說的話。克隆角色不算進「全片一個引擎」，每個克隆角色自己用一個克隆引擎：
   - `engines.json` 打開 Ming 或 BreezyVoice、而且 profile 有 `local_clone_consent` 時，先用那個引擎克隆（失敗就停，不自動換）；否則 profile 有 `fish_voice_id`、而且這台設好 Fish Audio 時走 Fish 雲端克隆（失敗重試兩次後停下，要改走 Breeze 就在 `engines.json` 把 `fish` 設成 `{"enabled": false}`，整個角色重念）；都沒有才走 Breeze Blue 雲端克隆。走 Breeze 時腳本會關掉 voice-reply 的本機備援，所以 Breeze 失敗（額度、網路）幾秒內就停下，不會自己跑起一句約 18 分鐘的本機 VoxCPM2。網路錯誤先重試兩次，額度用完不重試。
   - 停下後由使用者選：自己領 Breeze 額度後重跑 `make`，念好的句子會保留，從停下的那句接著念；或同意等本機克隆，加 `--local-clone 角色`，這個角色的**全部**台詞改用本機 VoxCPM2 重念，同一個角色不混用兩種克隆。profile 沒有 `local_clone_consent` 就沒有本機這條路。
   - 機密台詞（`--engine say`）的克隆角色照路由檔克隆那列的機密文字走法，跳過 Fish Audio 與 Breeze Blue 雲端克隆，取 `engines.json` 打開、而且標記 `"local": true` 的第一個本機引擎（profile 要有 `local_clone_consent`；Colab 或遠端 runner 不算），都沒打開就停下回報，不上傳。三個都關閉的機器會直接停。
   - 只在本機的 profile（voice-reply 0.7.0 以上的定義：有 `gender`、`local_clone_consent: true`、沒有 `voice_id`）同樣不走雲端克隆：取 `engines.json` 打開的 Ming、BreezyVoice、VoxCPM2 第一個，都沒打開就停下回報；Ming、BreezyVoice 只算 `engines.json` 標了 `"local": true` 的。voice-reply 0.7.0 沒有 `--engine voxcpm2`，所以這種 profile 加 `--local-clone` 也照同一個順序（有本機 Ming 就用 Ming），兩層選的引擎一致。profile 的 `gender` 會先去掉空白、轉小寫，女／女性／女聲、男／男性／男聲照 voice-reply 的對照表轉成 female／male，再交給 voice-reply（"Male" 也能用）；不是 female／male 就停下。
   - 兩條都不通就停下回報，不換成別人的聲音。兩個角色用同一個人的克隆也會停下，使用者接受才加 `--allow-same-voice`。
   - 私人 voice ID 不寫進片資料夾：manifest 與 `voice_picks.json` 只記 profile 名稱。
5. **輸出**：`out/voice/vr/line<i>.wav`（48 kHz、單聲道、16 bit，頭尾靜音照上游挑音的做法只留 80／150 毫秒，峰值 −3 dBFS）、`out/voice_picks.json`、`out/voice/vr/manifest.json`（引擎、聲音、每句的雜湊）。`voice_picks.json` 寫的是片資料夾內的相對路徑，所以 `make_film.py` 一定要在片資料夾裡執行（上游 README 與 `colab film` 本來就這樣做）。已經念好、內容沒變的句子會跳過，`--force` 全部重念。重念時舊聲音不會先刪：付費引擎念的原始聲音由 `voice-reply`（要 0.8.2 以上，舊版會直接蓋掉）移到 `out/voice/vr/raw/_prev/<時間>/`；`line<i>.wav` 如果是使用者自己換上的錄音，或它的原始聲音已經不在，就移到 `out/voice/vr/_prev/<時間>/`。免費引擎念的直接換掉。移到哪裡會印在畫面上，要轉告使用者；念失敗時舊檔留在原位。每念完一句就記一次進度，失敗、按 Ctrl+C 或被強制結束後重跑（不加 `--force`）都從下一句接著念；`--force` 念到一半停下，重跑時沒重念到的句子也會重念。`_prev` 會跟著片資料夾上傳到 Colab，裡面有不想上傳的錄音就先移走。 同一支片同一時間只跑一個 `make`：第二個會印「另一個 make 正在跑這支片」並以結束碼 2 停下，不排隊、不念任何一句（鎖是 `out/voice/vr/.make.lock`，程序結束就自動放開，不用手動清）；等前一個跑完再重跑即可。`manifest.json` 只有在每句的 `line<i>.wav` 都在、雜湊也對得上時才寫 `complete: true`，否則停下並記為未完成，重跑只補缺的句子。
6. **念錯字**：在那一鏡的 `line` 加 `"vr_text"`（只給 voice-reply 念的寫法，例如換成同音字），重跑 `make`。怎麼找出念錯、換字順序與讀音表，見 `voice-reply`〈Misread Words (pronunciation swap)〉。上游的 `"tts"` 欄位是 BreezyVoice 的注音寫法，這裡不用。
7. **`check`**：不連網、不用顯卡。確認每句音檔的格式與頭尾靜音、`voice_picks.json` 沒被換掉；照 `make_film.py` 的算法排出每鏡 H3 秒數、成片時間軸與字幕起訖，抓超過 12 秒的鏡頭、台詞重疊、台詞被鏡尾切掉；片尾名單還寫 BreezyVoice／Breeze TTS 2 時，會給出要改成的文字（例如 `["Edge-TTS（曉臻、雲哲）", "配音"]`）。有克隆角色時另外核對：一般角色只用一個引擎、每個克隆角色只用一個克隆引擎；片尾名單要有那個角色的克隆聲音卡（例如 `["主持人：<name> 本人聲音 AI 克隆（Breeze Blue）", "配音"]`），沒寫就擋下，因為真人聲音的 AI 克隆一定要標示。`make` 停在中途時 `check` 直接停下。印出 `RESULT … ok=yes` 才往下。改了 `film.json` 或重念後要重跑。
8. **之後的 stage 一律明列、不含 `voices`**。本機 runtime：在片資料夾裡 `make_film.py h3`，再 `amb edl music ending cut review`；不給 stage 會連 `voices` 一起跑，把台詞換回 BreezyVoice（`check` 會抓到）。Colab：`voice-reply` 在本機合成，再 `colab film pipeline/<片名> h3 --yes`；`colab film` 會擋沒給 stage 或含 `voices` 的呼叫，`h3`、`amb`、`edl`、`music`、`cut`、`review` 也要有通過且之後沒改過的 `check` 才放行。
9. **交付**：寫 `check` 回報的實際引擎與聲音；`TOOL_EVALUATION.md` 的語音列選 `voice-female-route`／`voice-male-route` 與實際引擎那一列，有克隆角色時 `voice-voxcpm2` 也標 `selected`（寫實際走 Fish Audio、Breeze Blue 還是 VoxCPM2），`voice-breezyvoice` 標 `not-needed`。照上游走 `h3_ref` 時，台詞記在 `gen-local-ai-film`／`gen-colab-ai-film` 那一列的理由裡：H3 依參考音自念、參考音的來源（Breeze TTS 2 或錄音）、念錯改用的固定音軌與實際引擎（Ming 或 BreezyVoice）；有用到 BreezyVoice 時 `voice-breezyvoice` 標 `selected`，否則 `not-needed`。

Windows runtime 沒裝 `voice-reply` 時，腳本會改用 skill 裡的 `voice_reply.py` 搭配上游的 `C:\AI\Voice` 環境（有 edge-tts，沒有 ElevenLabs 與 Breeze Blue 套件：沒有 Breeze key 時旁白路線會停在 ElevenLabs（exit 3），先問使用者，或設 `VOICE_REPLY_ELEVENLABS=skip` 讓整支片從 Edge-TTS 念）；這條路還沒在 Windows 實測。

`check` 會唯讀解析這支片實際的 `make_film.py`，以已知 EDL 函式簽章辨識舊版連續修剪或新版 24fps 對齊；不是憑目前 upstream head 猜版本。未知算法或不同 FPS 直接停止，先核對再擴充。`check.json` 記錄算法、runtime 與設定／音檔雜湊；敏感 stage 重新檢查 `fixed`、必要雜湊與報告格式，舊報告需重跑。秒數是依 H3 規格估算的 `planned-h3-spec`，實際生成後仍須重建 EDL、自審與聽看同步。

#### 選用：voice-reply 路線的讀本試映

這不是〈開一支新片〉第 5 步的生成前試映（那一步沒有聲音、在首幀之前做），而是整支片走 `voice-reply` 時，聽念好的台詞配首幀確認節奏。先通過既有工具評估、核准鏡表與首幀，再取得已選語音路線的台詞音檔及新的 `check ok=yes`。讀本只組合現有圖與聲音，不建立新 provider、不呼叫 H3、不自動重念或上傳。固定 16:9，跨鏡提前開口的複雜剪接會拒絕，需先調整讀本鏡表。

```bash
python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/table_read.py" <片資料夾> --frame s01=<首幀1.png> --frame s02=<首幀2.png> --out <專案>/100_Todo/projects/<片名>/table-read.mp4 --dry-run
```

核對列出的每鏡與預計總長後，移除 `--dry-run` 本機輸出。每個鏡頭都需提供 `--frame`；目的地已存在會停止。看讀本時檢查台詞是否太長、停頓是否合理、鏡頭有沒有值得生成的動作；它沒有 H3 動作或對嘴，不能替代最終成片驗收。

### 語音轉文字

- **本機 runtime 跑 BreezyVoice 前先跑前置檢查**：本機 runtime 是直接跑上游 `make_film.py voices`／`make_battle.py dj`，中間沒有本技能的程式，所以每次跑含 `voices` 的片（有 `fixed` 台詞時）或 `DJ_TTS=breezyvoice` 的 `dj` 之前，**一定先在同一個終端機跑** `py -3 <skill>/scripts/local_film_setup.py runtime-preflight <片資料夾> <這次要跑的階段…>`（對決只要階段含 `dj`，就一定要寫出這次 DJ 用哪個引擎：先設好環境變數 `DJ_TTS`，或加 `--env DJ_TTS=ming`／`--env DJ_TTS=breezyvoice`，沒寫就回 2，上游也要用同一個值；同意紀錄記下這次的 `DJ_TTS`，Groq 挑音時看到不同的值也會停；上游用 `--film` 指定別的 json 時也照樣加 `--film`），看結束代碼：0 才跑上游，2 就停。它判斷這次會不會把台詞送到微軟 Edge-TTS：會送時，先告訴使用者，這一片、這一次同意後才加 `--allow-edge-tts`，它會在片資料夾寫一份 `edge_tts_consent.json`（只算當天、只算當下這份 json，改了 json 或隔天要重跑）；營利作品（`commercial` 是 `true`、`1`、`"Commercial"`、「是」「營利」）或 json 讀不出來，加了也停。第二道防線是下面的 Groq 挑音程式：啟用它的電腦上，沒有當天有效的同意紀錄就停。它是上游在 BreezyVoice 念完候選、`gen_voice.py` 也已經做完答案卷之後才呼叫的，所以擋不住已經送出的那幾句，只能擋下沒跑前置檢查的那一次繼續往下；真正的關卡是前置檢查。沒啟用 Groq 挑音的電腦只有前置檢查這一道。
- **挑配音候選：Groq 優先**（2026-10-09 使用者決定；只在走到 BreezyVoice 備案時用到，H3 自念、Ming 與 `voice-reply` 都不經這一步）。`local_film_setup.py groq-pick --enable` 把 `C:\AI\tools\breezyvoice_pick.py` 換成本 skill 的 `groq_pick.py`，原版另存為 `breezyvoice_pick_local.py`。上游的判斷規則、腔調比對、挑選與去靜音都照原版，只有聽寫改送 Groq `whisper-large-v3-turbo`。沒有金鑰、金鑰被拒、一直被限速或網路失敗時，剩下的候選自動改用本機 WhisperX，WhisperX 沒裝或失敗再用上游的 faster-whisper（2026-12-15 起）。共用安裝腳本 `install_whisperx.sh` 還沒有 Windows 版：要在 Windows 用 WhisperX，自己建好環境後把 `WHISPERX_PYTHON` 指到那個 Python（WhisperX 官方支援 Windows 與 CUDA，本 skill 沒有實測），沒設就照舊用 faster-whisper。實際引擎、各用了幾次與每一段的失敗原因寫在 `out/voice/bv/asr_engine.json`，交付時要回報。
- 代價：每句 8 個候選都會上傳 Groq，一支 50 句的片約 400 次請求，會用掉額度，免費方案可能要等限速；Groq 的模型和上游調校門檻時用的 `large-v3` 不同，`needs_review` 的句數可能變多或變少。要回到上游原樣就 `groq-pick --disable`。
- 金鑰：環境變數 `GROQ_API_KEY`，或 `~/.codex/secrets/groq_api_key`（Windows 是 `%USERPROFILE%\.codex\secrets\groq_api_key`），不印出、不寫進專案。
- 上游更新後重新複製 `tools\` 時，Groq 版會被原版蓋回去；照做一次 `groq-pick --enable` 即可，`--status` 可以確認目前是哪一版。
- 自審（`review.py`）與環境音確認：Windows 照上游用本機 faster-whisper；Mac 由 film_mac 交給 WhisperX。
- 全雲端（Colab）時，挑音、自審都在雲端機器上用上游的 faster-whisper；Groq 金鑰不傳到雲端機器，所以這段不是 Groq 優先，交付時照實回報。
- Apple Silicon Mac 的 `film_mac.py` 路線不經 `groq-pick`：上游 `breezyvoice_pick.py` 的聽寫被 film_mac 交給本機 WhisperX（不能用時 faster-whisper），不上傳（門檻見上方〈Apple Silicon Mac 本機做片〉的聽寫門檻）。上面幾條 Groq 優先只適用 Windows 本機 runtime。
- 字幕文字來自劇本台詞本身，不需要轉錄。
- 若要從最終音訊產出正式逐字稿或 SRT（例如給別的工作流使用），改走全域 STT 路線：`video-processing-automation/scripts/transcribe_preferred.py`（Groq 優先，失敗改本機 WhisperX、再來 faster-whisper），並回報實際引擎。

### 生圖

- 角色定妝照、場景母版、首幀照上方〈首幀生圖：Codex → Gemini → Qwen〉用 `codex_frames.py` 畫（提示詞與 seed 照上游）；這些圖要跟 H3 用的參考圖一致，不換成 `image-generator` 等其他生圖路線。
- 封面、縮圖等不進 H3 的圖，可走全域 `image-generator`。
- 上游的 `img25.py`（雲端 OpenAI Image 2.5）只在使用者明確要求時使用；金鑰放 `~/.codex/secrets/openai_api_key`，執行當下載入成環境變數，不印出、不寫進專案。

### 格式與標示

- 16:9 是這套流程的固定規格。要 9:16 版本時，上游的做法是重新生成，不裁切；而且只在使用者明確要求時規劃。
- 片尾的工具名單要列出用到的模型，並標示 AI 生成（MiniMax H3、MiniMax Music 3 的使用規範要求）。

### 外部審核（codex-review）

上游子技能 `agent/skills/codex-review/`：請 Codex CLI 當外部唯讀審核者。2026-11-27 作者決定採用，模型照全域規則的命令列預設（`gpt-6.2-sol`、思考強度 `high`）。上游 2026-12-02 起腳本預設也改成同一組，之前是 `gpt-6.2-astra`＋medium；指令仍明寫兩個參數，副本哪天又換預設也不受影響。怎麼寫提問檔、意見回來怎麼處理，照子技能與它的 `references/prompt-templates.md`；本 skill 另外固定：

- **什麼時候送**：每支片交給人看完整成片之前（人工關卡 3 之前，附台詞字卡、每秒一格總表與自審結果）；劇本定稿前可以先送一輪；改共用工具、要推送公開內容（例如 LazyPack）之前也送。台詞字卡用 `media-asset-kit` 的 `film_subs.py --cards` 從 `out/post/edl.json` 產生（鏡號、角色、台詞，同音字已換回正字）；Mac 的每秒一格總表在 `out/review/qa/framecheck/`，其他電腦照〈自審與拍攝的實測補充〉跑 `framecheck.py`。
- **怎麼送**（Claude、AntiGravity 是主 Agent 時）：上游 `tools/codex_review.py` 只用標準函式庫，一律帶 `--model gpt-6.2-sol --effort high`：
  ```bash
  python3 "$MEDIA_KIT_HOME/h3/upstream/tools/codex_review.py" --model gpt-6.2-sol --effort high \
    --ask <提問檔.md> --attach <檔案1> <檔案2> … --image <總表1.jpg> <總表2.jpg> … --name <主題> --outdir <片資料夾>/review/codex
  ```
  `--attach`、`--image` 各寫一次、後面接全部檔案：重複寫只會留下最後一組（2026-11-27 實測，Codex 回報少看了附件）；總表分好幾張就全附。第二輪起加 `--with-prev`，Codex 才知道上一輪說過什麼（一輪約 3–6 分鐘，背景執行）。
- **第一輪與之後幾輪問法不同**（上游 2026-12-02，照子技能的 `prompt-templates.md`）：第一輪請它獨立把整支片掃一遍、問題一次列完；第二輪起是驗收，只請它看這次改過的鏡（附成片時間碼）和前後相接的切點，提問裡列出已經定案、不用重審的部分。每一輪都要它「從頭再掃」，上游曾因此一集送了十幾輪還收不了尾。連戲錯誤算不算擋，照「第一次看的觀眾看得出來」判斷；要放大比對才看得出的細微差異歸建議類。Windows 的 `codex_review.cmd` 在 Mac 不用。
- **Codex 是主 Agent 時**：自己審自己不算外部審核，改由 `claude -p` 或 `agy -p` 讀同一份提問檔與附件審，提示裡寫明只回意見、不改檔。
- **送出去的內容**（同意的問法，與 [licenses-and-limits.md](licenses-and-limits.md)〈公開前逐項查核〉一致）：每支片第一次送審前，列出這次要送出去的材料（劇本、字卡、總表、程式…）和送到哪家（Claude、AntiGravity 主控時是 OpenAI，Codex 主控時是 Anthropic 或 Google），先問使用者一次；同一支片後續的複審不再問。含個資或使用者標成機密的，先走 `deid` 或不送；不附金鑰。上游的 `voice_picks.json` 這類紀錄會帶本機絕對路徑（含使用者名稱），附上前先換成檔名，再搜一次 `/Users/`、`/private/` 確認沒有殘留。
- **意見回來之後**：先自己重現再修；回傳 0 只代表拿到意見，不代表通過；照子技能分「擋下」與「建議」，只剩建議類才算審完；但建議類裡跟這一輪修改要求直接相關的瑕疵，一樣當擋點修完再交（副本 `checklists.md`〈交片前畫面與聲音細節〉）。審過不等於使用者同意提交或發布。

### 上架包

上游子技能 `agent/skills/upload-pack/`：三張封面、十個標題（第一個標 ★、呼應封面）、說明 300 字內且主關鍵字在前 100 字、SEO 標籤 15–20 個（逗號版 500 字元內）、社群貼文（不放連結與 emoji）、上傳設定（私人、不是為兒童製作、經變造或合成的內容選「是」、廣告自評送出前先問）、AI 生成揭露文字、字幕同音字換回正確字。細節照子技能，本 skill 另外固定：

- **什麼時候做**：人工關卡 3 驗收過、片資料夾還沒有 `youtube/` 時就做完再回報（〈開一支新片〉第 11 步）。本 skill 做的片一律照這一節做，不交給 `video-processing-automation` 的包裝流程：那邊的 metadata 格式 `check_pack.py` 認不得。
- 字幕：`media-asset-kit` 的 `film_subs.py` 從 `out/post/edl.json` 產生 `youtube/<片>.srt`，為了念對而改的同音字換回正字（子技能第 5 步）。
- 檢查用子技能的 `scripts/check_pack.py`（要 Python 與 Pillow）：Mac 用 `film_mac.py tool <片資料夾> "$MEDIA_KIT_HOME/h3/upstream/agent/skills/upload-pack/scripts/check_pack.py" …`，借它有 Pillow 的 Voice 環境。不通過的修到通過，「要人看」的逐項看過，才算做完。
- 範例 `make_youtube.py` 寫死 `C:/Windows/Fonts/msjhbd.ttc`。封面大字上游用源石黑體粗體（子技能 `references/cover.md`）：先查 `~/Library/Fonts` 有沒有 `GenSekiGothic2TW-B.otf`（作者的 Mac mini 已裝），有就用它；沒有時改用 `film_mac.py tool` 環境裡的 `FONT_JHBD`（Noto Sans TC Bold）。
- 上游 `cover.md` 的頻道品牌是原頻道的，換成使用者自己的。
- 說明或標題寫「免費」「不用錢」時，交代需要什麼硬體：Mac 本機做的片寫明「64GB Apple Silicon、H3 用量化 GGUF 在本機跑」，不要讓觀眾以為一般電腦就能做。
- 上傳一律由使用者自己做；自動填表、儲存、發布或廣告自評，每次都先問。平台的 AI 揭露另照 [licenses-and-limits.md](licenses-and-limits.md)〈公開前逐項查核〉。臉書發文框的 AI 標籤預設是關的，提醒使用者上傳時手動打開（子技能 `references/upload.md`）。
- 使用者上傳後，向他要影片網址（YouTube、臉書各一），寫進 `youtube/metadata.md` 的〈上架紀錄〉（日期、網址、公開或私人、上架的是哪一版）與專案 `HANDOFF.md`。
- 交付時可以順便回報耗時，分成準備、排隊、生成、自審、返工幾類，不只報總時間（選用；上游 `blender-previs` 的 `references/checklists.md`）。

## 沒有 NVIDIA 的電腦

沒有 NVIDIA 的電腦不跑本機 runtime，有兩條路（64GB Apple Silicon Mac 另有上方〈Apple Silicon Mac 本機做片〉）。

### A. Colab 全雲端（有 Google AI 方案或 Colab 單元時優先）

整條原流程（Qwen 首幀、角色參考音、H3 自念台詞、Music 3、放大、剪接、自審）在租來的 G4 上跑，成品與本機版一致，同一角色的長相也由同一套參考圖鎖住。順序：`colab start --yes`（完整安裝）→ `colab smoke --yes` → 照上游的關卡分段 `colab film pipeline/<片名> <階段…> --yes`，每段之間停在關卡給使用者看，最後 `colab stop`。短片四段是 `chars masters frames`（人工關卡 1）→ `voices`（參考音）→ `h3`（人工關卡 2）→ `amb edl music ending cut review`（人工關卡 3），不給 stage 或一次跨兩段，腳本都會擋下；饒舌對決的六段見 `rap-battle`。每段拉回 `out/` 後，在有 `media-asset-kit` 的 Apple Silicon Mac 用 `film_mac.py qa <片資料夾> <關卡>`（`frames`、`h3`、`cut`）跑不需要顯卡的自審，報告寫在 `out/review/qa/`；Windows 本機 runtime 照〈自審與拍攝的實測補充〉的同一份工具表手動跑，都沒有就每秒抽格人工看。每一段先報花費再加 `--yes`；第一次開機前要有使用者的授權地區確認。細節與花費見 [colab-cloud.md](colab-cloud.md)。`TOOL_EVALUATION.md` 選 `gen-colab-ai-film`，`gen-local-ai-film` 標 `unavailable`。

### B. 不用 Colab：`media-asset-kit`

使用者沒有 Colab 單元、或不接受 H3 在 Colab 的授權地區風險時：

| 環節 | 改用 | 注意 |
| :-- | :-- | :-- |
| 劇本、鏡表 | 上游 `shanshiba-drama` 子技能 | 和原流程相同 |
| 角色定妝照、首幀 | 有 `film.json` 時用 `codex_frames.py`（Codex CLI → Gemini，Apple Silicon Mac 再加本機 Qwen；往下換之前先問使用者）；沒有時用 Agent 內建生圖（`image-generator`） | 上游 Qwen 補缺要 NVIDIA 或 Colab；換生圖路線後同一角色的長相要人工把關 |
| 台詞配音 | `voice-reply`（每個角色先問男聲或女聲）；要克隆的聲音走 `voice-reply --breeze-profile`（克隆順序見 `knowledge/聲音生成路由.md`） | 參考聲音規則同上方〈語音〉 |
| 每一鏡影片 | `minimax_h3.py run --shot <鏡頭 JSON>` | 按秒計費；加 `--yes` 時程式會從 `--out`、`--shot` 往上找片資料夾的 `TOOL_EVALUATION.md` 並驗證（`gen-minimax-h3-cloud` 要 `selected`；評估放在別處時加 `--tool-evaluation <路徑>`），沒過就 exit 6 不送出；整支片先 `estimate --count` 給使用者看總價，重抽要算進去（見 `media-asset-kit` 的 `references/minimax-h3.md`〈費用〉）。有台詞的鏡頭用參考模式照 `voice-reply` 配音對嘴；首幀模式會讓 H3 自己念台詞，聲音不受男聲／女聲路線控制，只在使用者被告知後同意時才用 |
| 2K | `minimax_h3.py regen`（768P→2K） | 取代原流程的 NVIDIA 放大 |
| 音效、拆配樂人聲 | `media_kit.py sfx`、`media_kit.py stems` | 音效庫與原流程同一份 |
| 配樂、剪接、字幕 | `code-animation-video` 的原創配樂、`video-processing-automation` | Music 3 雲端 API 已不開放新用戶 |

B 路線不能用 `make_film.py` 整支自動跑；一鏡一鏡做好後交給剪接流程。**也不要在這種電腦上直接執行上游 `make_film.py`**：它偵測到顯卡跑不動時會自己把 H3 送到 Colab，繞過花費關卡。64GB Apple Silicon Mac 經 `media-asset-kit` 的 `film_mac.py` 跑不在此限（H3 換成本機元件）。`TOOL_EVALUATION.md` 的 `gen-local-ai-film` 標 `unavailable`，選 `gen-minimax-h3-cloud`，`gen-colab-ai-film` 寫明不用的理由。

## 和其他影片技能共用的規矩

主版本都在別的技能，這裡只寫這套短劇流程在哪一步用、哪裡不一樣；兩邊不同時以主版本為準。`VCA` 是 `video-creation-automation/references/`。

| 規矩 | 主版本 | 這套流程怎麼用 |
| :-- | :-- | :-- |
| 訪談題組 | `VCA/quick-intake.md` | 給誰看、放哪裡、會不會商用照它問，說過的不再問；硬體、Colab 花費、授權地區與台詞路線是本技能自己的題目 |
| 片外素材：網址、logo、參考圖 | `VCA/quick-intake.md`〈手邊的素材與網址〉；`code-animation-video/references/source-materials.md`〈logo〉〈參考圖與參考影片〉 | 參考圖只學感覺；logo 與要清楚的字不交給 H3 畫（見〈這套流程的核心經驗〉畫面上的中文）；真人照片與錄音要本人同意才當參考（`SKILL.md`〈停止條件〉） |
| 講稿自查 | `VCA/type-defaults.md`〈講稿自查〉 | 劇本關卡之前做。旁白與講知識的內容七條都對；虛構劇情的台詞對第 1、6 條，其餘照上游子技能的審稿清單與〈開一支新片〉第 3 步的三件事 |
| 事實與來源並列審閱 | `VCA/research-evidence.md` | 片裡有真實的數字、研究或新聞才做，證據表和劇本一起交；純虛構的片寫「不適用」 |
| 分鏡寫成看得見的動作 | 上游編劇子技能的鏡表；通則在 `VCA/type-defaults.md` Type 04〈段落〉 | 每一鏡寫誰做了什麼、做完停在哪；寫了特定手部動作的鏡，成片要照〈審片與發布前的補充〉每秒六格對一次 |
| 靜音看得懂、圖像當主角 | `VCA/type-defaults.md`〈靜音看得懂〉 | 生成前試映的靜音讀本就是在問這一題：看完讀本，沒有台詞的鏡各寫一句「畫面在發生什麼」，寫不出來就改鏡表。對著鏡頭講話的鏡不適用 |
| 樣片先做、挑最沒把握的一段 | `VCA/type-defaults.md`〈樣片挑哪一段〉 | 能單拍一鏡的電腦（Mac 的 `h3_upstream.py h3_shot`、本機 runtime 的上游 `h3_shot.py`）先單拍最沒把握的那一鏡（人最多、動作最難、台詞最長），看過抽格再跑整段 `h3`，並把這一鏡得到的要求寫成全片規則。Colab 每次開機都有固定花費，不為樣片多開一次：改成在首幀總覽關卡先講好哪幾鏡最沒把握，`h3` 段拉回來先看那幾鏡 |
| 角色先定與表情卡 | 角色先定：〈開一支新片〉第 7、8 步（定妝照與參考音定案後整支片不換）。表情表：〈角色、空間與聲音的補充〉「角色與首幀」（這一條的主版本在這裡，給人對照用，不交給生圖或 H3） | 照本檔 |
| 不能被蓋住的主體 | `VCA/type-defaults.md`〈關卡二：素材對應表〉的「不能被蓋住的東西」欄；`VCA/gotchas.md`〈疊層檢查〉 | 範本只在下方燒台詞字幕：首幀構圖把要看清楚的東西排在字幕帶以上。交給 `video-processing-automation` 後製加字卡時照主版本記欄位、過檢查 |
| 修改回合 | `VCA/gotchas.md`〈修改回合〉 | 人工關卡 3（見〈成片分遍看〉「使用者看完要改時」那一條）：回饋請使用者給成片時間碼、畫面哪裡、一句為什麼，一版的意見一次列完，新版逐條回報，沒被點名的不動 |
| 能剪就不重算 | `VCA/gotchas.md`〈只重做改到的地方〉 | 本檔〈鏡頭與空間〉的例外就是這一條：台詞念完之後才出的問題，調那一鏡的 `tail` 重跑 `edl`、`cut`、`review`，不重拍 |
| 做得好要記下來、修改紀錄 | `VCA/gotchas.md`〈做得好的做法要記下來〉〈修改紀錄 `REVISIONS.md`〉 | `out/review/REVISIONS.md`（表頭照主版本），每給使用者看一版加一列；他說好的做法寫成判斷句記在同一個檔的「確認過的做法」一節，和〈成片分遍看〉記錯誤的那一條放在一起 |
| 交付規矩（先看素材再問、必講與禁出、日期、剪輯軟體試接、分軌留檔、安全區、字幕關卡、第 0 格、聲音沒人聽過、雲端資料去向） | `VCA/generated-film-rules.md`（三個生片技能共用一張表） | 訪談時對前四列，人工關卡 3 交成片前對後六列；另交的 SRT 是 `film_subs.py` 產的 `youtube/<片>.srt`，上架包做完就過字幕關卡 |

## 交付前檢查

- `TOOL_EVALUATION.md` 通過驗證，且實際用到的那一列（本機 runtime 是 `gen-local-ai-film`，Colab 是 `gen-colab-ai-film`）寫明實際用了哪幾段。
- 每個關卡（劇本、生成前試映、人工關卡 1–3，走 `h3_ref` 時加參考音）都有使用者的確認紀錄。
- 上游自審五遍（抽格、聽寫、雜訊、黑畫面與響度、切點）都跑過，結果放在 `out/review/`。
- codex-review 最後一輪沒有擋下類的意見，只剩建議類（結果在 `review/codex/`），問題清單 `out/review/qa/issues.md` 寫明每一條怎麼處理。
- 上架包：`check_pack.py` 通過，「要人看」的項目都看過（〈上架包〉）。
- 技術自審與使用者驗收分開記在 `out/review/acceptance.md`：技術自審寫跑了哪些檢查、量到的數字，沒量的寫「沒量」，不寫成通過；使用者驗收寫誰看的、哪一天、看的是哪一版。
- 每支片交片前跑 `stutter.py check` 與 `blurcheck.py`，結果要 0 支：STUTTER 用 `stutter.py fix` 修好再 check；SHAKE 與 BLUR 要重拍（換 seed，14 步較少晃）。試拍的小尺寸片段別信這兩個門檻。
- `preflight.py check` 跑完，要人看過的項目用 `preflight.py sign` 簽核（寫誰看的、看了哪幾秒）；成片重新輸出後舊簽核失效要重簽。回傳 0 只是輔助，不取代人看。
- 片尾有 AI 生成標示；營利用途已換掉非商用元件。
- 台詞走 `voice-reply` 時，`film_voice_reply.py check` 最後一次是 `ok=yes`，交付說明寫實際引擎。
- 第一次讀的人看過故事文字、第一次看的人看過成片，卡住的地方都已補上原因（使用者略過時 `out/review/` 有紀錄）；成片分遍看過，念錯過的字那幾句有人專門聽過。
- 公開前逐項查過授權，查核紀錄（含日期）在 `out/review/`，交付說明指向它。
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_REFERENCES_PRODUCTION_FLOW_MD_88063F63FE

# local-ai-short-film/references/runtime-install.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/references/runtime-install.md")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/references/runtime-install.md" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_REFERENCES_RUNTIME_INSTALL_MD_B353662DF7'
# Windows runtime 安裝

只在 `install` 回報 `mode=runtime-eligible` 時使用；`mode=colab` 看 [colab-cloud.md](colab-cloud.md)。權威步驟是上游副本裡的 `AGENT_SETUP.md`：它鎖定了每個套件、ComfyUI 版本、自訂節點 commit 與模型雜湊，而且上游會持續更新。每次安裝都**讀副本當下的那份**，不要依賴本文件或記憶裡的指令與版本。本文件只記關卡、順序與容易出錯的地方。

## 開始前：三個要使用者親口確認的關卡

1. **授權與地區**：預設只能非商業使用；MiniMax H3 的授權排除美國、歐盟、英國、南韓。營利用途要先換掉非商用元件（見 [licenses-and-limits.md](licenses-and-limits.md)）。
2. **下載量與時間**：必要模型約 150GB，全部有雜湊驗證、可續傳；C 槽需要 250GB 以上可用空間。先告訴使用者大概要多久，再開始。
3. **分頁檔**：Windows 虛擬記憶體維持「系統管理」，不要設成固定的小數字。這是系統設定，請使用者自己確認或修改，Agent 不動。

任何一項沒確認就停。

## 順序（照 AGENT_SETUP.md 的節次）

| 節 | 做什麼 | 怎麼算成功 |
| :-- | :-- | :-- |
| §0 | 硬體確認。用 `local_film_setup.py detect`（上游的偵測腳本 2026-10-11 起也能在 macOS 跑，但不判斷硬碟以外的工具、也不寫狀態檔） | `RESULT mode=runtime-eligible` |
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

這一步只影響 BreezyVoice 備案挑候選的聽寫（H3 自念、Ming 與 `voice-reply` 不經這一步）。smoke test 先用上游原版跑過，確認 runtime 本身沒問題，再換上 Groq 版：

```bat
py -3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" groq-pick --enable
py -3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" groq-pick --status
```

`--status` 會顯示目前是哪一版，以及找不找得到 Groq 金鑰。找不到時照樣能跑，只是全部改用本機（WhisperX，沒裝就 faster-whisper）。工具資料夾不在 `C:\AI\tools` 時，設 `AI_TOOLS` 或加 `--tools-dir`。要回到上游原版就 `groq-pick --disable`。這一步在真的 Windows runtime 上還沒驗證過，第一次走到 BreezyVoice 備案時，確認 `asr_engine.json` 寫的是 `groq`。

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

# local-ai-short-film/scripts/codex_frames.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/codex_frames.py")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/codex_frames.py" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_SCRIPTS_CODEX_FRAMES_PY_93B7058B97'
#!/usr/bin/env python3
"""Make a film's character sheets, scene masters and first frames: Codex CLI first, Gemini second, Qwen last.

The image route for local-ai-short-film (decided 2026-11-26) is the Codex CLI's built-in image_gen, then
AntiGravity's built-in Gemini image model (`agy -p`, headless in --sandbox), then this Mac's local Qwen. Only the
engines the user agreed to are used (decided 2026-11-27): --engines lists them and defaults to codex alone. When an
image fails on all of them the script stops, prints why and an `ASK` line naming the next engine, and exits 3; the
agent asks the user and runs it again with that engine added (images already made are skipped). It draws the three
kinds of still images the upstream template
(pipeline/template_local/make_film.py) expects, with the same prompts upstream builds for Qwen:

  out/chars/<id>.png           single bust portrait on light grey, from chars.<id>.look
  out/masters/<id>.png         empty scene master, from masters.<id>
  out/masters/crop_<shot>.png  the master cut to the shot's scene box (same maths as upstream)
  out/first/<shot>.png         1344x768 first frame; the character sheets, then the scene crop, are attached

A shot may add "layout": "<image path, relative to the film folder>" (for example a Blender blocking render from
blender-previs): it is attached last and the prompt says to take only the camera position and where each person
stands from it, never its block shapes, colours or lines (upstream docs/03 section 2: lay the room out first).

The local Qwen step runs on an Apple Silicon Mac with media-asset-kit's qwenimage (Qwen-Image 2.1, sheets and
masters) and qwenedit (Qwen-Image-Edit, frames), with upstream's prompts and seeds (film.json "seeds": char_<id>
11, master_<id> 21, frame_<shot> 5101). On other machines whatever is still missing is filled by upstream's own
Qwen stages, which skip files that already exist: `make_film.py chars masters frames` or
`colab film <film> chars masters frames`. Nothing here deletes or overwrites an existing image: delete one to
have it made again.

  python3 codex_frames.py <film folder> [--only S1 S3] [--stages chars masters frames]
                          [--engines codex[,gemini[,qwen]]] [--dry-run]

--engines qwen keeps everything on this Mac (images that must not be uploaded). Codex needs the Codex CLI signed in
(ChatGPT plan), Gemini the AntiGravity CLI signed in; neither needs an API key. Prompts and attached images go to
OpenAI (codex) or Google (gemini): only attach reference images the user may upload. Needs ffmpeg/ffprobe for the
crops and the 1344x768 frame size. Standard library only, Python 3.9+.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

FRAME_W, FRAME_H = 1344, 768   # what H3 is given upstream
MASTER_W, MASTER_H = 1664, 928  # Mac Qwen masters: upstream draws 2688x1536, which takes about 4x as long here
KIT = Path(__file__).resolve().parents[2] / "media-asset-kit" / "scripts" / "media_kit.py"
STAGES = ("chars", "masters", "frames")
# Upstream make_film.py prompts (pipeline/template_local, read 2026-11-26), kept word for word.
CHAR_PROMPT = ("Studio character reference photo, single person only, one image (not a collage), medium close-up bust "
               "portrait facing the camera, plain light grey seamless background, soft even studio light, sharp focus, "
               "realistic photograph. {look}, gentle natural expression. No text, no watermark.")
FRAME_SUFFIX = " No text, no watermark, no captions."
REF_MAP = ("The attached images are, in order: {names}. In the prompt, <imageN> means the N-th attached image. "
           "Keep each person's face, hairstyle, build and clothes exactly; take only the room, light and props from "
           "the scene image, not its framing.")
SHAPE = {"chars": "Square image.",
         "masters": "Wide landscape image (16:9).",
         "frames": "Wide landscape image (16:9); keep heads and hands well inside the frame, because the top and "
                   "bottom edges will be trimmed slightly to 7:4."}


def die(msg: str) -> None:
    sys.exit(f"STOP：{msg}")


def task_text(name: str, prompt: str, shape: str) -> str:
    return ("Use your imagegen skill (built-in image_gen tool, NOT a CLI or API fallback). Generate exactly one image "
            f"with one image_gen call, then copy the final PNG into the current working directory as {name}.png. "
            "Do not edit or create any other file.\n\n"
            f"{shape}\n\nPrompt:\n{prompt}\n\nFinally print the saved file path and the exact prompt you used.")


ENGINES = ("codex", "gemini", "qwen")
LABEL = {"codex": "Codex CLI image_gen", "gemini": "Gemini（AntiGravity CLI）"}


def gemini_task(job: dict, shape: str) -> str:
    """AntiGravity reads references as files in its working folder: ref1.png, ref2.png, ..."""
    note = ""
    if job["refs"]:
        files = ", ".join(f"image{i} = ref{i}.png ({lab})" for i, lab in enumerate(job["ref_labels"], 1))
        note = (f"The reference images are these files in the current working directory, in order: {files}. "
                "In the prompt, <imageN> means that file. Keep each person's face, hairstyle, build and clothes exactly; "
                "take only the room, light and props from the scene image, not its framing.\n\n")
    prompt = job.get("qwen_prompt") or job["prompt"]
    return ("Use your built-in image generation tool (Gemini image model), not a script or API call. Generate exactly "
            "one image with one call, then save the final PNG in the current working directory as image.png. "
            "Do not edit or create any other file.\n\n"
            f"{shape}\n\n{note}Prompt:\n{prompt}\n\nFinally print the saved file path.")


def run_gemini(job: dict, shape: str, work: Path, tag: str) -> Path | None:
    agy = shutil.which("agy")
    if not agy:
        raise FileNotFoundError("agy")
    gwork = work / f"gemini_{tag}"
    shutil.rmtree(gwork, ignore_errors=True)   # our own scratch folder from an earlier try
    gwork.mkdir(parents=True)
    for i, r in enumerate(job["refs"], 1):
        shutil.copyfile(r, gwork / f"ref{i}.png")
    with open(work / f"{tag}_gemini.log", "w", encoding="utf-8") as fh:
        subprocess.run([agy, "--sandbox", "--dangerously-skip-permissions", "--print-timeout", "600s",
                        "-p", gemini_task(job, shape)], cwd=gwork, stdin=subprocess.DEVNULL, stdout=fh,
                       stderr=subprocess.STDOUT, timeout=900)
    out = gwork / "image.png"
    return out if out.exists() and out.stat().st_size > 0 else None


def run_codex(task: str, work: Path, refs: list[Path], effort: str, log: Path) -> None:
    codex = shutil.which("codex")   # on Windows this finds codex.cmd
    if not codex:
        raise FileNotFoundError("codex")
    # --effort is the dedicated flag; `-c model_reasoning_effort=...` is marked deprecated in `codex exec --help`.
    cmd = [codex, "exec", "--skip-git-repo-check", "-s", "workspace-write", "--effort", effort]
    # the task goes in on stdin: an open, empty stdin makes codex wait, and codex.cmd mangles long arguments.
    # "-" goes before the images: -i takes every value after it, so a trailing "-" is read as one more image.
    cmd.append("-")
    with tempfile.TemporaryDirectory(prefix="codex_refs_") as tmp, open(log, "w", encoding="utf-8") as fh:
        for i, r in enumerate(refs, 1):
            if "," in str(r) and r.is_file():   # -i splits at commas and codex draws on without the image
                if "," in tmp:
                    die(f"系統暫存資料夾的路徑有逗號，Codex 收不到參考圖：{tmp}（換一個 TMPDIR 再跑）")
                r = shutil.copyfile(r, Path(tmp) / f"ref{i}{r.suffix.replace(',', '')}")
            cmd += ["-i", str(r)]
        subprocess.run(cmd, cwd=work, input=task.encode("utf-8"), stdout=fh, stderr=subprocess.STDOUT, timeout=900)


def why_failed(engine: str, work: Path, tag: str, prompt: str) -> str:
    """The reason from the engine's log, read by image-generator's codex_image.why() when it is installed next door."""
    log = work / (f"{tag}.log" if engine == "codex" else f"{tag}_gemini.log")
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "image-generator" / "scripts"))
        from codex_image import why   # noqa: E402
        return why(log, prompt)
    except Exception:
        return f"看 {log.name}"


def probe_size(path: Path) -> tuple[int, int]:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip()
    w, h = (int(x) for x in out.split(",")[:2])
    return w, h


def ffmpeg(args: list) -> bool:
    return subprocess.run(["ffmpeg", "-v", "error", "-y", *[str(a) for a in args]]).returncode == 0


def crop_master(master: Path, box: list, dst: Path) -> bool:
    """Upstream: crop by the fractional box, then thumbnail so the long side is at most 1344."""
    w, h = probe_size(master)
    x0, y0, x1, y1 = int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)
    cw, ch = x1 - x0, y1 - y0
    scale = min(1.0, 1344 / max(cw, ch))
    return ffmpeg(["-i", master, "-vf", f"crop={cw}:{ch}:{x0}:{y0},scale={max(1, round(cw * scale))}:{max(1, round(ch * scale))}:flags=lanczos",
                   "-frames:v", "1", dst])


def to_frame_size(raw: Path, dst: Path) -> bool:
    """Centre-crop to 7:4 and scale to 1344x768."""
    w, h = probe_size(raw)
    target = FRAME_W / FRAME_H
    if w / h > target:
        cw, ch = round(h * target), h
    else:
        cw, ch = w, round(w / target)
    return ffmpeg(["-i", raw, "-vf", f"crop={cw}:{ch}:{(w - cw) // 2}:{(h - ch) // 2},scale={FRAME_W}:{FRAME_H}:flags=lanczos",
                   "-frames:v", "1", dst])


def run_qwen(job: dict, cfg: dict, work: Path) -> bool:
    """Upstream's Qwen route on this Mac through media-asset-kit: image (Qwen-Image 2.1) or edit (Qwen-Image-Edit)."""
    if not KIT.exists():
        print(f"  找不到 media-asset-kit（{KIT}）")
        return False
    seeds = cfg.get("seeds", {})
    stage, name = job["stage"], job["name"]
    log = work / f"qwen_{stage}_{name}.log"
    if stage == "frames":
        cmd = [sys.executable, KIT, "edit", "--prompt", job["qwen_prompt"], "--out", job["dst"],
               "--width", str(FRAME_W), "--height", str(FRAME_H), "--seed", str(seeds.get(f"frame_{name}", 5101))]
        refs = job["refs"]
        if job.get("layout") and len(refs) > 3:   # Qwen-Image-Edit is documented for 1-3 references
            refs = [r for r in refs if r != job["layout"]]
            print("  Qwen 參考圖最多 3 張：這一鏡的布置圖不送（提示詞那句一併忽略）")
        for r in refs:
            cmd += ["--image", r]
    else:
        w, h = (1024, 1024) if stage == "chars" else (MASTER_W, MASTER_H)
        key, default = ("char_", 11) if stage == "chars" else ("master_", 21)
        cmd = [sys.executable, KIT, "image", "--prompt", job["prompt"], "--out", job["dst"], "--width", str(w),
               "--height", str(h), "--seed", str(seeds.get(key + name, default))]
    job["dst"].parent.mkdir(parents=True, exist_ok=True)
    with open(log, "w", encoding="utf-8") as fh:
        rc = subprocess.run([str(c) for c in cmd], stdout=fh, stderr=subprocess.STDOUT).returncode
    if rc != 0 or not job["dst"].exists():
        print(f"  Qwen 失敗（看 {log}）")
        return False
    return True


def plan(cfg: dict, out: Path, only: list[str] | None, stages: list[str]) -> list[dict]:
    chars, shots, masters = cfg.get("chars", {}), cfg.get("shots", []), cfg.get("masters", {})
    if only:
        unknown = set(only) - {s["id"] for s in shots}
        if unknown:
            die(f"film.json 沒有這些鏡：{', '.join(sorted(unknown))}")
        shots = [s for s in shots if s["id"] in only]
        need_chars = {k for s in shots for k in s.get("refs", [])}
        need_masters = {s["scene"][0] for s in shots if s.get("scene")}
    else:
        need_chars, need_masters = set(chars), set(masters)
    jobs = []
    if "chars" in stages:
        for k in chars:
            if k in need_chars:
                jobs.append({"stage": "chars", "name": k, "dst": out / "chars" / f"{k}.png", "refs": [],
                             "prompt": CHAR_PROMPT.format(look=chars[k]["look"])})
    if "masters" in stages:
        for k, p in masters.items():
            if k in need_masters:
                jobs.append({"stage": "masters", "name": k, "dst": out / "masters" / f"{k}.png", "refs": [], "prompt": p})
    if "frames" in stages:
        for s in shots:
            refs = [out / "chars" / f"{k}.png" for k in s.get("refs", [])]
            labels = [f"character sheet of {chars[k].get('name', k)}" for k in s.get("refs", [])]
            names = [f"image{i}: {lab}" for i, lab in enumerate(labels, 1)]
            keep = " ".join(f"Keep exactly the same person as <image{i}>: same face, hairstyle and clothes ({chars[k]['look']})."
                            for i, k in enumerate(s.get("refs", []), 1))
            set_s, crop = "", None
            if s.get("scene"):
                crop = out / "masters" / f"crop_{s['id']}.png"
                refs.append(crop)
                labels.append("the scene")
                names.append(f"image{len(refs)}: the scene")
                set_s = " " + cfg["set_sentence"].format(n=len(refs)) if cfg.get("set_sentence") else ""
            lay_s = ""
            if s.get("layout"):
                lay = (out.parent / s["layout"]).resolve()
                if not lay.is_file():
                    die(f"鏡 {s['id']} 的 layout 圖不存在：{lay}")
                if out.parent.resolve() not in lay.parents:
                    die(f"鏡 {s['id']} 的 layout 圖要放在片資料夾裡（寫相對路徑）：{lay}")
                refs.append(lay)
                labels.append("a blocking layout render")
                names.append(f"image{len(refs)}: a blocking layout render")
                lay_s = (f" From <image{len(refs)}> take only the camera position and where each person stands; do not copy"
                         " its blocky shapes, colours or lines.")
            qwen_prompt = keep + set_s + lay_s + " New photo: " + cfg.get("cine", "") + s["frame"] + cfg.get("frame_suffix", FRAME_SUFFIX)
            prompt = (REF_MAP.format(names="; ".join(names)) + "\n\n" + qwen_prompt) if refs else qwen_prompt
            jobs.append({"stage": "frames", "name": s["id"], "dst": out / "first" / f"{s['id']}.png", "refs": refs,
                         "prompt": prompt, "qwen_prompt": qwen_prompt, "ref_labels": labels, "scene": s.get("scene"),
                         "crop": crop, "layout": refs[-1] if s.get("layout") else None})
    return jobs


def contact_sheet(files: list[Path], dst: Path) -> None:
    if not files:
        return
    lst = dst.with_suffix(".txt")
    lst.write_text("".join(f"file '{p.as_posix()}'\nduration 1\n" for p in files), encoding="utf-8")
    rows = (len(files) + 2) // 3
    ffmpeg(["-f", "concat", "-safe", "0", "-i", lst, "-vf", f"scale=672:384,tile=3x{rows}", "-frames:v", "1", dst])
    lst.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("film", type=Path, help="片子資料夾（有 film.json）")
    ap.add_argument("--only", nargs="+", help="只做這幾鏡（連同它們用到的定妝照與母版）")
    ap.add_argument("--stages", nargs="+", choices=STAGES, default=list(STAGES))
    ap.add_argument("--effort", default="medium", help="Codex 的 reasoning effort")
    ap.add_argument("--engines", default="codex",
                    help="使用者同意的引擎，依序（逗號分隔）：codex、gemini、qwen（這台 Apple Silicon Mac 的本機 Qwen）；"
                         "要往下一個換之前先問使用者")
    ap.add_argument("--engine", choices=list(ENGINES), help="（舊參數）只用這一個引擎")
    ap.add_argument("--fallback", choices=["none", "qwen"], default="none", help="（舊參數）再用本機 Qwen 補")
    ap.add_argument("--dry-run", action="store_true", help="只印出要做的圖與提示詞")
    a = ap.parse_args(argv)
    chain = ([a.engine] + (["qwen"] if a.fallback == "qwen" and a.engine != "qwen" else [])) if a.engine else \
        [e.strip() for e in a.engines.split(",") if e.strip()]
    if not chain or any(e not in ENGINES for e in chain):
        die(f"--engines 只能是 {', '.join(ENGINES)}（逗號分隔）")
    film = a.film.expanduser().resolve()
    cfg_path = film / "film.json"
    if not cfg_path.exists():
        die(f"{cfg_path} 不存在")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    out = film / "out"
    work = out / "codex"
    jobs = plan(cfg, out, a.only, a.stages)
    todo = [j for j in jobs if not j["dst"].exists()]
    for j in jobs:
        if j["dst"].exists():
            print(f"skip    {j['dst'].relative_to(film)}（已存在；要重做先刪掉）")
    if a.dry_run:
        for j in todo:
            refs = ", ".join(str(r.relative_to(film)) for r in j["refs"]) or "無"
            print(f"\n[{j['stage']}] {j['dst'].relative_to(film)}  參考圖：{refs}\n{j['prompt']}")
        print(f"\n共 {len(todo)} 張，依序用 {' → '.join(chain)} 生成（--dry-run，沒有送出）。")
        return 0
    if not todo:
        print("全部都已存在。")
        return 0
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        die("找不到 ffmpeg／ffprobe（LazyPack Item 34 會裝）。")
    work.mkdir(parents=True, exist_ok=True)
    record_path = work / "codex_frames.json"
    record = json.loads(record_path.read_text(encoding="utf-8")) if record_path.exists() else {"images": {}}
    made, missing = [], []
    for j in todo:
        rel = str(j["dst"].relative_to(film))
        if j["stage"] == "frames" and j.get("crop") and not j["crop"].exists():
            master = out / "masters" / f"{j['scene'][0]}.png"
            if master.exists():
                j["crop"].parent.mkdir(parents=True, exist_ok=True)
                crop_master(master, j["scene"][1], j["crop"])
        absent = [r for r in j["refs"] if not r.exists()]
        if absent:
            print(f"missing {rel}：參考圖還沒有（{', '.join(str(r.relative_to(film)) for r in absent)}）")
            missing.append(rel)
            continue
        tag = f"{j['stage']}_{j['name']}"
        raw = work / f"{tag}.png"
        ok, engine = False, None
        t0 = dt.datetime.now()
        for engine in chain:
            print(f"{engine:<7} {rel} …", flush=True)
            got = None
            if engine == "qwen":
                ok = run_qwen(j, cfg, work)
                if ok:
                    break
                continue
            for old in work.glob(f"{tag}.png"):
                old.unlink()   # our own scratch output from an earlier failed try
            try:
                if engine == "codex":
                    run_codex(task_text(tag, j["prompt"], SHAPE[j["stage"]]), work, j["refs"], a.effort, work / f"{tag}.log")
                    got = raw if raw.exists() else None
                else:
                    g = run_gemini(j, SHAPE[j["stage"]], work, tag)
                    if g:
                        shutil.move(str(g), raw)
                        got = raw
            except subprocess.TimeoutExpired:
                pass
            except FileNotFoundError as e:
                print(f"  找不到 {e} CLI")
            if got:
                j["dst"].parent.mkdir(parents=True, exist_ok=True)
                ok = to_frame_size(got, j["dst"]) if j["stage"] == "frames" else shutil.copyfile(got, j["dst"]) is not None
            if ok:
                break
            log = work / (f"{tag}.log" if engine == "codex" else f"{tag}_gemini.log")
            print(f"  {engine} 沒有生出來（看 {log.relative_to(film)}）")
        if not ok:
            print(f"missing {rel}")
            missing.append(rel)
            last = max(ENGINES.index(e) for e in chain)
            if last + 1 < len(ENGINES):   # the next engine is the user's call: stop before using it on any image
                nxt = ENGINES[last + 1]
                reason = "；".join(f"{e}：{why_failed(e, work, tag, j['prompt'])}" for e in chain if e != "qwen")
                record_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
                print(f"ASK：{rel} 用 {'、'.join(chain)} 沒畫出來（{reason or '看上面的訊息'}）。換到 {nxt} 之前要先問使用者："
                      f"等額度恢復再跑，或同意後加 --engines {','.join(chain + [nxt])} 接著跑（已畫好的 {len(made)} 張不會重畫"
                      f"{'；本機 Qwen 不能商用' if nxt == 'qwen' else '；提示詞與參考圖會送到 Google'}）。", flush=True)
                return 3
            continue
        w, h = probe_size(j["dst"])
        label = LABEL.get(engine) or ("Qwen-Image-Edit 2511（本機）" if j["stage"] == "frames" else "Qwen-Image 2.1（本機，不能商用）")
        record["images"][rel] = {"engine": label, "raw": str(raw.relative_to(film)) if engine != "qwen" else None,
                                 "refs": [str(r.relative_to(film)) for r in j["refs"]], "size": [w, h],
                                 "seconds": round((dt.datetime.now() - t0).total_seconds()),
                                 "made_at": dt.datetime.now().isoformat(timespec="seconds")}
        made.append(rel)
        print(f"saved   {rel}（{w}x{h}，{label}，{record['images'][rel]['seconds']} 秒）", flush=True)
        if j["stage"] == "masters":   # crops for every shot on this master, like upstream's masters stage
            for s in cfg.get("shots", []):
                if s.get("scene") and s["scene"][0] == j["name"]:
                    crop_master(j["dst"], s["scene"][1], out / "masters" / f"crop_{s['id']}.png")
    record_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    firsts = [out / "first" / f"{s['id']}.png" for s in cfg.get("shots", []) if (out / "first" / f"{s['id']}.png").exists()]
    if "frames" in a.stages and firsts:
        contact_sheet(firsts, out / "first" / "_sheet_codex.jpg")
        print(f"總覽：{(out / 'first' / '_sheet_codex.jpg').relative_to(film)}（依 film.json 鏡序，每列 3 張）")
    print(f"RESULT made={len(made)} missing={len(missing)}")
    if missing:
        print("還缺的圖：參考圖補齊後再跑一次；要交給上游的 Qwen 補（本機 runtime `make_film.py chars masters frames`、"
              "Colab `colab film <片資料夾> chars masters frames --yes`，已存在的檔會跳過）之前先問使用者。")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_SCRIPTS_CODEX_FRAMES_PY_93B7058B97

# local-ai-short-film/scripts/film_voice_reply.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/film_voice_reply.py")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/film_voice_reply.py" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_SCRIPTS_FILM_VOICE_REPLY_PY_F709E03950'
#!/usr/bin/env python3
"""Character lines for an upstream make_film.py film through the shared voice-reply route (local-ai-short-film skill).

The upstream `voices` stage speaks every line with BreezyVoice (voices designed by Breeze TTS 2) as part of the
upstream route. When the tools for that route are missing and the film switches to voice-reply (see SKILL.md), run
this script in place of `voices`. It writes the same hand-off the later stages (h3, amb, edl, cut) read, so make_film.py stays unchanged:
  out/voice/vr/line<i>.wav    one file per line: 48 kHz mono 16-bit, head/tail silence trimmed like the upstream picker
  out/voice_picks.json        upstream schema; "file" is relative to the film folder, because make_film.py runs from
                              there both on the local runtime and on the Colab VM (colab film)
  out/voice/vr/manifest.json  engine, voices and a hash of every line, so check can spot a later overwrite

Subcommands:
  make   FILM_DIR --gender CHAR=female|male ...   synthesize every line, one engine for the whole film, on voice-reply's
                                                   narration route (2026-11-01: character lines share it; engine order
                                                   in knowledge/聲音生成路由.md), from its first engine that works here
         [--profile CHAR=NAME ...]                 a character played by a real person speaks in that person's
                                                   consented clone (voice-reply --breeze-profile); see CLONES below
  check  FILM_DIR                                  files, format, H3 shot length, subtitle timing and ending credits;
                                                   run it before h3 and again before cut (colab film refuses without it)

CLONES: a --profile character is outside the one-engine rule; it has one clone engine of its own: Ming or BreezyVoice
clone when engines.json switches it on and the profile has local_clone_consent, then the Fish Audio cloud clone when
the profile has a fish_voice_id and Fish is set up here, otherwise the Breeze Blue cloud clone (voice-reply's
VoxCPM2 fallback is switched off for that run, so a Breeze failure stops in seconds
instead of starting a local clone of about 18 minutes a line); after a stop, --local-clone CHAR speaks every line
of that character with the local VoxCPM2 clone of the same profile. Confidential lines (--engine say) skip the
Fish Audio and Breeze Blue cloud clones: the first of Ming, BreezyVoice, VoxCPM2 that engines.json switches on, else stop. A
local-only profile (voice-reply 0.7.0: gender, local_clone_consent true, no voice_id) takes the same local order for
every line, also with --local-clone (voice-reply 0.7.0 has no --engine voxcpm2, so a local Ming still comes
first). The profile's gender is read like voice-reply: stripped, lower-cased, 女/女性/女聲 -> female, 男/男性/男聲 -> male.
Never another person's voice. The finished lines are kept, so a re-run continues where it stopped.

After make + check, never run make_film.py without a stage list and never include `voices`: that stage would
speak the lines again with BreezyVoice and overwrite out/voice_picks.json.
Standard library only (Python 3.9+) plus ffmpeg / ffprobe; voice-reply does the synthesis.
"""
from __future__ import annotations

import argparse
import ast
import datetime as dt
import hashlib
import json
import math
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
import wave
from array import array
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SR = 48000                       # make_film.py SR; writing at this rate avoids one more resample
FPS = 24                         # make_film.py FPS
HEAD_KEEP, TAIL_KEEP = 0.08, 0.15  # upstream breezyvoice_pick.write_trimmed keeps 80 ms / 150 ms
TOP_DB = 40                      # upstream trims with librosa top_db=40
PEAK_DBFS = -3.0
MAX_SHOT = 12.0                  # docs/03: past 12 s H3 drifts and cuts on its own
ENGINES = ["ming", "breezyvoice", "fish", "breeze", "elevenlabs", "drama3", "edge", "say"]   # voice-reply narration order;
# drama3 (Fish Audio Drama 3) only with --engine drama3: auto never picks it
GPU = ("ming", "breezyvoice")    # run only where voice-reply's engines.json switches them on
RETRY_WAIT = (3, 8)              # a line that fell back is tried again on the same engine before the film moves down
# "say" is voice-reply's on-device route: the Apple neural voice of the gender, else macOS say (female only)
MODE_ENGINE = {"drama3-file": "drama3", "drama3-local-file": "drama3", "ming-file": "ming", "breezyvoice-file": "breezyvoice", "fish-file": "fish", "breeze-file": "breeze", "elevenlabs-file": "elevenlabs", "edge-file": "edge", "edge-stream": "edge", "macos-neural": "say", "say": "say"}
# voice-reply --breeze-profile: Ming / BreezyVoice / Fish Audio cloud / Breeze Blue cloud / local VoxCPM2 clone of the same profile
CLONE_MODE = {"ming-file": "ming", "breezyvoice-file": "breezyvoice", "fish-file": "fish", "breeze-file": "breeze", "voxcpm2-local-clone": "voxcpm2"}
CLONE_NAME = {"ming": "Ming-3.0-TTS", "breezyvoice": "BreezyVoice", "fish": "Fish Audio", "breeze": "Breeze Blue", "voxcpm2": "VoxCPM2"}
BREEZE_NAME = {"female": "海島晨語", "male": "海島長街"}   # voice-reply's public Breeze Blue voices
CLONE_NO_RETRY = ("fish-credits-exhausted", "fish-auth-failed", "fish-off:", "fish-skipped:", "fish-model-unknown:", "breeze-credits-exhausted", "breeze-key-missing", "breeze-sdk-unavailable", "breeze-profile-")
EDGE_DEFAULT = {"female": "zh-TW-HsiaoChenNeural", "male": "zh-TW-YunJheNeural"}
EDGE_NAME = {"zh-TW-HsiaoChenNeural": "曉臻", "zh-TW-HsiaoYuNeural": "曉雨", "zh-TW-YunJheNeural": "雲哲"}
VR_DIR = Path("out") / "voice" / "vr"
LOCK_NAME = ".make.lock"         # in VR_DIR; holds the pid of the make that is running
LOCK_BYTE = 1 << 20              # Windows locks a byte range; this one is past anything written to the file
TIMING_SIGNATURES = {
    "7a88c13fd9a61ec10f8d80b4df9a36b534a4fc9ce6fd3102b220b68b9349300f": "continuous",
    "ff8f287631441eaeb3e5214263a0bf02422c6255f4fbe6334d207c5358bca01c": "frame24",
}
TIMING_HELPERS = {
    "frames_for": {"11ddacd6f0bd4c2074a254f5b777f1f4c210ac9a1cc29ba50abe95d14d1042eb"},
    "shot_secs": {"de59b32f8325858ebf1da04e8e5584303aeb35595f75c2c0d6b25af2bae1d805",
                  "722897a44335b26a1e30934d959c9d181d131eb87f7b12d7e525d96df35b5ade"},
}


# ---------------------------------------------------------------------------------------------- film.json
def load_film(film_dir: Path, film: str) -> dict:
    path = film_dir / film
    if not path.is_file():
        raise SystemExit(f"STOP：找不到 {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def film_lines(cfg: dict) -> list[tuple[str, dict]]:
    """Same order and numbering as make_film.py LINES (line<i> = i-th shot that has a line)."""
    return [(s["id"], s["line"]) for s in cfg["shots"] if s.get("line")]


def voice_mode_errors(cfg: dict, lines: list[tuple[str, dict]]) -> list[str]:
    default_mode = cfg.get("voice_mode", "h3_ref")
    errors = []
    for shot_id, line in lines:
        mode = line.get("voice_mode", default_mode)
        if mode != "fixed":
            errors.append(f"{shot_id}：voice_mode={mode!r}；voice-reply 需要 fixed 音軌")
    return errors


def function_signature(function: ast.FunctionDef) -> str:
    function.body = [statement for statement in function.body
                     if not (isinstance(statement, ast.Expr)
                             and isinstance(statement.value, ast.Constant)
                             and isinstance(statement.value.value, str))]
    for node in ast.walk(function):
        if hasattr(node, "type_params"):
            node._fields = tuple(field for field in node._fields if field != "type_params")
    return hashlib.sha256(ast.dump(function, include_attributes=False).encode()).hexdigest()


def runtime_timing(film_dir: Path) -> dict:
    runtime = film_dir / "make_film.py"
    if not runtime.is_file():
        raise ValueError("片資料夾缺少 make_film.py，無法辨識實際時間軸算法")
    try:
        parsed = ast.parse(runtime.read_text(encoding="utf-8-sig"))
    except (OSError, SyntaxError) as error:
        raise ValueError("無法唯讀解析 make_film.py 的時間軸算法") from error
    functions = [node for node in parsed.body if isinstance(node, ast.FunctionDef) and node.name == "edl"]
    if len(functions) != 1:
        raise ValueError("make_film.py 的 edl 算法未知；先核對 runtime，不宣稱精確模擬")
    signature = function_signature(functions[0])
    algorithm = TIMING_SIGNATURES.get(signature)
    helper_signatures = {}
    for name, accepted in TIMING_HELPERS.items():
        helpers = [node for node in parsed.body if isinstance(node, ast.FunctionDef) and node.name == name]
        if len(helpers) != 1 or function_signature(helpers[0]) not in accepted:
            raise ValueError(f"make_film.py 的 {name} 算法未知；先核對 runtime，不宣稱精確模擬")
        helper_signatures[name] = function_signature(helpers[0])
    declared_fps = None
    for statement in parsed.body:
        if not isinstance(statement, ast.Assign):
            continue
        for target in statement.targets:
            targets = target.elts if isinstance(target, (ast.Tuple, ast.List)) else [target]
            values = statement.value.elts if isinstance(statement.value, (ast.Tuple, ast.List)) else [statement.value]
            for name, value in zip(targets, values):
                if isinstance(name, ast.Name) and name.id == "FPS" and isinstance(value, ast.Constant):
                    declared_fps = value.value
    if not algorithm or declared_fps != FPS:
        raise ValueError("make_film.py 的 EDL／FPS 算法未知；先核對 runtime，不宣稱精確模擬")
    return {"algorithm": algorithm, "edl_signature": signature, "helper_signatures": helper_signatures,
            "sha256": sha256(runtime), "fps": FPS}


def trim_window(start: float, end: float, clip_duration: float, algorithm: str) -> tuple[float, float]:
    if algorithm not in {"continuous", "frame24"}:
        raise ValueError("未知的時間軸算法")
    if not all(math.isfinite(value) for value in (start, end, clip_duration)):
        raise ValueError("修剪時間必須是有限數值")
    end = min(end, clip_duration)
    if algorithm == "frame24":
        start = round(start * FPS) / FPS
        end = min(round(end * FPS), int(clip_duration * FPS + 1e-6)) / FPS
    if start < 0 or end <= start:
        raise ValueError("修剪後的鏡頭長度必須大於零，且 cut_in 不得為負數")
    return start, end


def checked_report_error(film_dir: Path, film_name: str = "film.json") -> str | None:
    try:
        cfg = load_film(film_dir, film_name)
        errors = voice_mode_errors(cfg, film_lines(cfg))
        if errors:
            return "；".join(errors)
        timing = runtime_timing(film_dir)
        report = json.loads((film_dir / VR_DIR / "check.json").read_text(encoding="utf-8"))
        if report.get("schema") != 2 or report.get("runtime_timing") != timing or not report.get("ok"):
            return "台詞檢查報告過舊、runtime 已改變或尚未通過；重跑 film_voice_reply.py check"
        hashes = report.get("hashes") or {}
        required = {film_name, "make_film.py", "out/voice_picks.json", (VR_DIR / "manifest.json").as_posix()}
        manifest = json.loads((film_dir / VR_DIR / "manifest.json").read_text(encoding="utf-8"))
        required.update(entry["file"] for entry in manifest.get("lines", {}).values())
        if not required.issubset(hashes):
            return "台詞檢查報告缺少必要雜湊；重跑 film_voice_reply.py check"
        for relative, digest in hashes.items():
            candidate = (film_dir / relative).resolve()
            if not candidate.is_relative_to(film_dir.resolve()) or not candidate.is_file() or sha256(candidate) != digest:
                return f"{relative} 在檢查後變更；重跑 film_voice_reply.py check"
    except (OSError, ValueError, KeyError, TypeError) as error:
        return f"無法驗證台詞與實際 runtime：{error}"
    return None


def spoken_text(line: dict) -> str:
    """vr_text (this script only) > text. The upstream "tts" field is BreezyVoice notation (bopomofo marks)."""
    return (line.get("vr_text") or line["text"]).strip()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pairs(values: list[str], flag: str) -> dict[str, str]:
    out = {}
    for v in values:
        if "=" not in v:
            raise SystemExit(f"STOP：{flag} 要寫成 角色代號=值，看到 {v}")
        k, val = v.split("=", 1)
        out[k.strip()] = val.strip()
    return out


# ---------------------------------------------------------------------------------------------- audio
def decode(path: Path) -> array:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(SR), "-ac", "1", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    pcm = array("h")
    pcm.frombytes(raw[: len(raw) // 2 * 2])
    if sys.byteorder == "big":
        pcm.byteswap()
    return pcm


def speech_span(pcm: array, sr: int = SR) -> tuple[int, int]:
    """[start, end) samples above max-RMS minus TOP_DB, framed like librosa.effects.trim (2048 / 512)."""
    frame, hop = 2048, 512
    rms = []
    for i in range(0, max(1, len(pcm) - frame + 1), hop):
        seg = pcm[i:i + frame]
        rms.append(math.sqrt(sum(x * x for x in seg) / max(1, len(seg))))
    ref = max(rms) if rms else 0.0
    if ref <= 0:
        return 0, 0
    thr = ref * 10 ** (-TOP_DB / 20)
    on = [i for i, r in enumerate(rms) if r > thr]
    return on[0] * hop, min(len(pcm), on[-1] * hop + frame)


def write_wav(path: Path, pcm: array) -> None:
    data = array("h", pcm)
    if sys.byteorder == "big":
        data.byteswap()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


def finish_line(raw: Path, dst: Path) -> list[float]:
    """Trim like the upstream picker, peak-normalise to PEAK_DBFS, write 48 kHz mono 16-bit. Returns [cut head s, length s]."""
    pcm = decode(raw)
    a, b = speech_span(pcm)
    if b <= a:
        raise SystemExit(f"STOP：{raw} 是靜音，voice-reply 沒有產生聲音")
    a = max(0, a - int(HEAD_KEEP * SR))
    b = min(len(pcm), b + int(TAIL_KEEP * SR))
    seg = pcm[a:b]
    peak = max(abs(x) for x in seg) or 1
    gain = min(10 ** (PEAK_DBFS / 20) * 32767 / peak, 10.0)      # at most +20 dB
    write_wav(dst, array("h", (max(-32768, min(32767, int(round(x * gain)))) for x in seg)))
    return [round(a / SR, 3), round((b - a) / SR, 3)]


def wav_info(path: Path) -> dict:
    with wave.open(str(path), "rb") as w:
        sr, ch, width, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
        raw = w.readframes(n)
    info = {"sr": sr, "channels": ch, "bits": width * 8, "dur": round(n / sr, 3) if sr else 0.0}
    if width == 2 and ch == 1:
        pcm = array("h")
        pcm.frombytes(raw)
        if sys.byteorder == "big":
            pcm.byteswap()
        a, b = speech_span(pcm, sr)
        info["head_silence"] = round(a / sr, 3)
        info["tail_silence"] = round((n - b) / sr, 3)
    return info


# ---------------------------------------------------------------------------------------------- voice-reply
def voice_reply_cmd() -> list[str] | None:
    env = os.environ.get("VOICE_REPLY_CMD")
    if env:
        return [env] if os.name == "nt" else shlex.split(env)
    found = shutil.which("voice-reply")
    if found:
        return [found]
    for p in (Path.home() / ".local/share/agent-tools/python-tools/bin/voice-reply",
              Path.home() / ".codex/python-tools/bin/voice-reply"):
        if p.is_file():
            return [str(p)]
    # Windows runtime without a voice-reply install: the skill's script with the upstream Voice venv (it has edge-tts).
    script = Path(__file__).resolve().parents[2] / "voice-reply" / "scripts" / "voice_reply.py"
    py = os.environ.get("PY_VOICE", r"C:\AI\Voice\venv\Scripts\python.exe")
    if script.is_file() and Path(py).is_file():
        return [py, str(script)]
    return None


def vr_engines() -> dict:
    """voice-reply's per-machine engines.json (same path rule as voice-reply)."""
    configured = os.environ.get("VOICE_REPLY_ENGINES_CONFIG", "").strip()
    home = os.environ.get("VOICE_REPLY_HOME", "").strip()
    path = Path(configured).expanduser() if configured else (
        Path(home).expanduser() if home else Path.home() / ".codex/voice-reply") / "engines.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def gpu_on(engine: str, local_only: bool = False) -> bool:
    """local_only: confidential lines run a GPU runner only when engines.json marks it "local": true,
    the same gate voice-reply applies (a Colab or remote runner would send the text away)."""
    entry = vr_engines().get(engine)
    return isinstance(entry, dict) and entry.get("enabled") is True and (not local_only or entry.get("local") is True)


def eleven_male_picked() -> bool:
    return bool(os.environ.get("VOICE_REPLY_ELEVENLABS_MALE_VOICE_ID", "").strip() or vr_engines().get("elevenlabs_male_voice_id"))


def breeze_key_present() -> bool:
    f = os.environ.get("VOICE_REPLY_BREEZE_KEY_FILE", "").strip()
    return bool(os.environ.get("BREEZE_API_KEY", "").strip()) or (
        Path(f).expanduser() if f else Path.home() / ".codex/secrets/breeze_api_key").is_file()


def fish_on() -> bool:
    """voice-reply's Fish step is set up here: a key, and engines.json does not switch it off."""
    entry = vr_engines().get("fish")
    if isinstance(entry, dict) and entry.get("enabled") is False:
        return False
    f = os.environ.get("VOICE_REPLY_FISH_KEY_FILE", "").strip()
    return bool(os.environ.get("FISH_API_KEY", "").strip()) or (
        Path(f).expanduser() if f else Path.home() / ".codex/secrets/fish_audio_api_key").is_file()


def fish_voice_picked(gender: str) -> bool:
    """The Fish Audio voice `fish-voice pick` saved for this gender (same path rule as voice-reply)."""
    if os.environ.get(f"VOICE_REPLY_DRAMA3_{gender.upper()}_VOICE_ID", "").strip():
        return True
    configured = os.environ.get("VOICE_REPLY_DRAMA3_CONFIG", "").strip()
    home = os.environ.get("VOICE_REPLY_HOME", "").strip()
    path = Path(configured).expanduser() if configured else (
        Path(home).expanduser() if home else Path.home() / ".codex/voice-reply") / "drama3_voices.json"
    try:
        return bool((json.loads(path.read_text(encoding="utf-8")).get(gender) or {}).get("voice_id"))
    except (OSError, ValueError, AttributeError):
        return False


def engine_ready(engine: str, genders: list[str]) -> bool:
    if engine in GPU:
        return gpu_on(engine)
    if engine == "fish":
        return fish_on() and all(fish_voice_picked(g) for g in genders)
    if engine == "breeze":
        return breeze_key_present()
    if engine == "elevenlabs":   # the user said skip: voice-reply would only pass it on to the next engine
        if os.environ.get("VOICE_REPLY_ELEVENLABS", "").strip() == "skip":
            return False
        return all(g == "female" for g in genders) or eleven_male_picked()
    return engine != "drama3"


def voice_label(engine: str, gender: str, opts: dict) -> str:
    if engine in GPU:
        return f"{CLONE_NAME[engine]} 參考音（{'女聲' if gender == 'female' else '男聲'}）"
    if engine == "fish":
        return f"Fish Audio {'女聲' if gender == 'female' else '男聲'}"
    if engine == "breeze":
        return f"Breeze Blue {BREEZE_NAME[gender]}"
    if engine == "elevenlabs":
        return "ElevenLabs Anna Su" if gender == "female" else "ElevenLabs 男聲"
    if engine == "drama3":
        return f"Fish Audio Drama 3 {'女聲' if gender == 'female' else '男聲'}"
    if engine == "edge":
        v = opts.get("voice") or EDGE_DEFAULT[gender]
        extra = "".join(f" {k}={opts[k]}" for k in ("pitch", "rate") if opts.get(k))
        return v + extra
    return f"macOS 本機語音（{'女聲' if gender == 'female' else '男聲'}）"


def same_voice(labels: dict[str, str]) -> list[list[str]]:
    seen: dict[str, list[str]] = {}
    for who, lab in labels.items():
        seen.setdefault(lab, []).append(who)
    return [v for v in seen.values() if len(v) > 1]


def ask_hint(stderr: str) -> str:
    """What the user has to decide when voice-reply stops with exit 3 (it prints stop=<kind>)."""
    if "stop=taigi-ask" in stderr:
        return "台詞看起來是臺語，voice-reply 的引擎都只會念華語；先問使用者要不要改走臺語工具（LazyPack Item 35），確定是華語就用 VOICE_REPLY_LANG=zh 重跑"
    if "stop=ref-ask" in stderr:
        return "這次要先選台灣腔參考音；請使用者挑一組（voice-reply --list-ref-sets），再用 VOICE_REPLY_REF_SET=<名稱> 重跑"
    return "走到 ElevenLabs，要先問使用者，再用 VOICE_REPLY_ELEVENLABS=api-default 或 skip 重跑（browser 每一句都會再停下，只適合單句）"


def file_state(path: Path) -> tuple | None:
    try:
        s = path.stat()
    except OSError:
        return None
    return s.st_ino, s.st_mtime_ns, s.st_size


def speak(cmd: list[str], raw: Path, env: dict | None = None) -> tuple[subprocess.CompletedProcess, bool]:
    """Run voice-reply; the second value says whether it wrote a new take to `raw`. An earlier take is not deleted
    first: it may have cost credit, and a run that fails would leave neither. voice-reply (0.8.2 or later) puts a paid
    one in raw/_prev/<time>/ when the new take is ready, and simply replaces one a free engine made."""
    before = file_state(raw)
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, env=env)
    for line in r.stderr.splitlines():
        if line.startswith("note=earlier-take-kept="):
            print(f"  這句先前的聲音留在 {line.split('=', 2)[2]}", flush=True)
    return r, file_state(raw) not in (None, before)


def set_aside(path: Path) -> Path:
    """Move a file to _prev/<time>/ beside it (<name>.before-<time> when _prev cannot be a folder, like voice-reply)
    and return where it went."""
    stamp, shelf = time.strftime("%Y%m%d-%H%M%S"), path.parent / "_prev"
    for n in range(1, 1000):
        when = stamp if n == 1 else f"{stamp}-{n}"
        kept = shelf / when / path.name
        try:
            kept.parent.mkdir(parents=True, exist_ok=True)
        except OSError:
            kept = path.with_name(f"{path.stem}.before-{when}{path.suffix}")
        if not os.path.lexists(kept):
            os.replace(path, kept)
            return kept
    raise SystemExit(f"STOP：{path} 沒有可用的名字可以留下舊檔")


def write_json(path: Path, data: dict) -> None:
    """Whole or not at all: a manifest cut off half way would lose track of every line already paid for."""
    new = path.with_name(f".new-{os.getpid()}-{path.name}")     # the pid: two runs never share a temp name
    new.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(new, path)


def _try_lock(path: Path):
    """An open handle holding an exclusive lock on `path`, None when another process holds it. OSError when this
    folder cannot lock at all. The system drops the lock when the process ends, so a crash leaves nothing stale."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fh = open(path, "a+", encoding="utf-8")
    try:
        if os.name == "nt":
            import msvcrt
            fh.seek(LOCK_BYTE)
            try:
                msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                fh.close()
                return None
        else:
            import errno
            import fcntl
            try:
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                if exc.errno in (errno.EWOULDBLOCK, errno.EAGAIN, errno.EACCES):
                    fh.close()
                    return None
                raise
    except OSError:
        fh.close()
        raise
    fh.seek(0)
    fh.truncate()
    fh.write(f"{os.getpid()}\n")
    fh.flush()
    return fh


def make_lock(film_dir: Path):
    """One make per film at a time: two at once speak (and pay for) every line twice and move each other's files.
    Returns (handle, None) when this run holds the lock, (None, message) when another run does. Never waits."""
    places = [film_dir / VR_DIR / LOCK_NAME]
    home = Path(os.environ.get("AGENT_DATA_HOME") or Path.home() / ".local" / "share" / "agent-tools")
    tag = hashlib.sha256(str(film_dir).encode("utf-8")).hexdigest()[:16]
    places.append(home / "local-ai-short-film" / "locks" / f"{tag}.lock")    # for a film folder that cannot lock
    for place in places:
        try:
            fh = _try_lock(place)
        except OSError as exc:
            print(f"WARN：{place} 不能上鎖（{exc}），改用下一個位置", file=sys.stderr, flush=True)
            continue
        if fh is not None:
            return fh, None
        try:
            who = place.read_text(encoding="utf-8").strip()
        except OSError:
            who = ""
        return None, (f"STOP：另一個 make 正在跑這支片（{'pid ' + who + '，' if who else ''}鎖在 {place}）。"
                      "同一支片同一時間只跑一個 make；這次沒有念任何一句、沒有花費。等它跑完再重跑，會從念好的句子接著做。")
    print("WARN：找不到能上鎖的位置，這次沒有互斥保護；不要同時再跑另一個 make", file=sys.stderr, flush=True)
    return False, None


def synth(vr: list[str], engine: str, gender: str, opts: dict, text_file: Path, raw: Path) -> tuple[str, str, str, list[str]]:
    """(mode, engine family, voice voice-reply reports, fallback notes)."""
    cmd = vr + ["--voice-gender", gender, "--engine", engine, "--use", "narration", "--out", str(raw), "--file", str(text_file)]
    if engine == "edge":
        for k in ("voice", "pitch", "rate"):
            if opts.get(k):
                cmd += [f"--{k}", opts[k]]
    r, fresh = speak(cmd, raw)
    notes = [l.strip() for l in r.stderr.splitlines() if l.strip().startswith(("fallback=", "warn=", "skip="))]
    m = [l for l in r.stdout.splitlines() if "mode=" in l]
    if r.returncode == 3:
        # Exit 3 like voice-reply, so a caller can tell "ask the user" from a real failure.
        print(f"STOP：{ask_hint(r.stderr)}：{r.stderr.strip()[-800:]}", file=sys.stderr)
        raise SystemExit(3)
    if r.returncode != 0 or not m or not fresh:
        raise SystemExit(f"STOP：voice-reply 失敗（exit {r.returncode}）：{(r.stdout + r.stderr).strip()[-800:]}")
    mode = re.search(r"mode=(\S+)", m[-1]).group(1)
    v = re.search(r"voice=(.+?)(?: output=| first_sound=|$)", m[-1])
    if mode not in MODE_ENGINE:
        raise SystemExit(f"STOP：voice-reply 用了 {mode}，不是旁白路線的引擎之一")
    return mode, MODE_ENGINE[mode], (v.group(1).strip() if v else ""), notes


# voice-reply 0.7.0 load_breeze_profile's table for hand-written profile genders (after strip + lower)
PROFILE_GENDER = {"女": "female", "女性": "female", "女聲": "female", "男": "male", "男性": "male", "男聲": "male"}


def load_profile(name: str) -> dict:
    """The consented clone voice-reply --breeze-profile reads; same folder rule as voice-reply."""
    base = os.environ.get("VOICE_REPLY_PROFILES_DIR", "").strip()
    path = (Path(base).expanduser() if base else Path.home() / ".codex/voxcpm2-voice-cloner/voices") / name / "breeze_voice.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise SystemExit(f"STOP：找不到克隆聲音 profile {name}（{path}）；只用本人同意、已經建好的 profile")
    # voice-reply 0.7.0 reads the gender stripped and lower-cased ("Male " -> "male"); anything else is refused here
    # before voice-reply's own argument check would reject it mid-film.
    gender = str(data.get("gender") or "").strip().lower()
    gender = PROFILE_GENDER.get(gender, gender)
    if gender not in ("", "female", "male"):
        raise SystemExit(f"STOP：profile {name} 的 gender 是 {data.get('gender')!r}，要是 female 或 male（{path}）")
    voice_id = str(data.get("voice_id") or "").strip()
    consent = data.get("local_clone_consent") is True
    # A local-only profile (voice-reply 0.7.0): gender, local_clone_consent true and no voice_id; it clones on this
    # machine only, never through a cloud clone.
    local_only = not voice_id and bool(gender) and consent
    if not voice_id and not local_only:
        raise SystemExit(f"STOP：profile {name} 沒有 voice_id，也不是只在本機的 profile"
                         f"（要有 gender 與 local_clone_consent: true）（{path}）")
    return dict(voice_id=voice_id, gender=gender, local_ok=consent, local_only=local_only,
                fish=not local_only and bool(str(data.get("fish_voice_id") or "").strip()))


def synth_clone(vr: list[str], c: dict, text_file: Path, raw: Path) -> tuple[str, str, str, list[str]] | str:
    """(mode, clone engine, profile, fallback notes), or voice-reply's failure reason. The profile name is
    compared here; the private voice ID is never printed or written to the film folder."""
    cmd = vr + ["--breeze-profile", c["profile"], "--out", str(raw), "--file", str(text_file)]
    # A Ming / BreezyVoice / Fish Audio clone runs alone; breeze and voxcpm2 start voice-reply's clone chain at Breeze Blue. A
    # local-only profile (no voice_id) is refused by voice-reply with --engine breeze: voxcpm2 then goes as
    # --engine auto, whose local-only chain (Ming / BreezyVoice only where engines.json marks them "local": true,
    # then VoxCPM2) reaches the same VoxCPM2 this script picked.
    local_only = c.get("local_only")
    if local_only is None:             # a caller that did not go through cmd_make: ask the profile itself
        try:
            local_only = load_profile(c["profile"])["local_only"]
        except SystemExit:
            local_only = False
    if c["engine"] in (*GPU, "fish"):
        cmd += ["--engine", c["engine"], "--no-fallback"]
    else:
        cmd += ["--engine", "auto" if local_only else "breeze"]
    if c["gender"]:
        cmd += ["--voice-gender", c["gender"]]
    env = dict(os.environ)
    off = raw.parent / "off"                 # never created: the path voice-reply looks at stays missing
    if c["engine"] == "breeze":
        env["VOXCPM2_HOME"] = str(off)       # no local runtime -> a Breeze failure ends this run instead of a long clone
    else:
        env["BREEZE_API_KEY"] = ""
        env["VOICE_REPLY_BREEZE_KEY_FILE"] = str(off)   # no Breeze key -> voice-reply's own fallback, the local clone
    r, fresh = speak(cmd, raw, env)
    notes = [l.strip() for l in r.stderr.splitlines() if l.strip().startswith(("fallback=", "warn=", "skip="))]
    m = [l for l in r.stdout.splitlines() if "mode=" in l]
    if r.returncode != 0 or not m or not fresh:
        err = [l.strip() for l in r.stderr.splitlines() if l.strip()]
        why = [l.split("reason=", 1)[1] for l in err if l.startswith("fallback=voxcpm2-local-clone") and "reason=" in l]
        if c["engine"] == "breeze" and why:      # the Breeze reason, not the switched-off local clone after it
            return why[-1][-400:]
        last = ([l for l in err if not l.startswith("fallback=")] or [f"exit {r.returncode}"])[-1]
        return last.replace("stop=no-fallback reason=", "", 1)[:400]     # the bare reason: CLONE_NO_RETRY matches its start
    mode = re.search(r"mode=(\S+)", m[-1]).group(1)
    if CLONE_MODE.get(mode) != c["engine"]:
        raise SystemExit(f"STOP：{c['profile']} 應該走 {CLONE_NAME[c['engine']]} 克隆，voice-reply 卻用了 {mode}；停下回報")
    # voice-reply names a cloned voice by its profile and never prints the private voice ID.
    used = re.search(r"profile=(\S+)", m[-1])
    if mode in ("fish-file", "breeze-file") and (not used or used.group(1) != c["profile"]):
        raise SystemExit(f"STOP：voice-reply 念的不是 profile {c['profile']} 的聲音；停下回報，不換成別人的聲音")
    return mode, CLONE_MODE[mode], c["profile"], notes


# ---------------------------------------------------------------------------------------------- make
def cmd_make(args: argparse.Namespace) -> int:
    held: list = []                       # the make lock, released when this run ends in any way
    try:
        return _make(args, held)
    finally:
        for fh in held:
            fh.close()


def _make(args: argparse.Namespace, held: list) -> int:
    fd = args.film_dir.resolve()
    cfg = load_film(fd, args.film)
    chars, lines = cfg["chars"], film_lines(cfg)
    if not lines:
        print("這支片沒有台詞，不需要配音。")
        return 0
    mode_errors = voice_mode_errors(cfg, lines)
    if mode_errors:
        print("STOP：voice-reply 音軌不能套用到 H3 自行念詞的鏡頭；請先在 film.json 將全域與逐句 voice_mode 設為 fixed：")
        for error in mode_errors:
            print(f"  {error}")
        return 2
    speakers = list(dict.fromkeys(ln["who"] for _, ln in lines))
    genders = pairs(args.gender, "--gender")
    opts = {k: {} for k in speakers}
    for flag, key in (("--voice", "voice"), ("--pitch", "pitch"), ("--rate", "rate")):
        for who, val in pairs(getattr(args, key), flag).items():
            if who not in opts:
                raise SystemExit(f"STOP：{flag} 的 {who} 不是有台詞的角色（{', '.join(speakers)}）")
            opts[who][key] = val
    for who in genders:
        if who not in chars:
            raise SystemExit(f"STOP：film.json 沒有角色 {who}")
    clones = {}
    for who, name in pairs(args.profile, "--profile").items():
        if who not in opts:
            raise SystemExit(f"STOP：--profile 的 {who} 不是有台詞的角色（{', '.join(speakers)}）")
        if opts[who]:
            raise SystemExit(f"STOP：{who} 用克隆聲音，--voice／--pitch／--rate 不能用在克隆角色")
        p = load_profile(name)
        if genders.get(who) and p["gender"] and genders[who] != p["gender"]:
            raise SystemExit(f"STOP：profile {name} 是 {p['gender']}，--gender 卻寫 {who}={genders[who]}")
        # confidential lines never go to a cloud clone; local Drama 3 was chosen for the same reason
        secret = args.engine == "say" or (
            args.engine == "drama3" and os.environ.get("VOICE_REPLY_DRAMA3_BACKEND", "").strip() == "local")
        local_only = p["local_only"]                                  # no voice_id: the cloud clone does not exist
        local = who in args.local_clone
        consent = p["local_ok"]
        gpu = next((g for g in GPU if consent and gpu_on(g, local_only=secret)), None)
        if secret or local_only:
            # The same clone order without the Fish Audio and Breeze Blue cloud clones: Ming -> BreezyVoice -> VoxCPM2 -> stop.
            if local_only and not secret:
                # voice-reply runs a local-only profile's Ming / BreezyVoice only where they are marked local
                gpu = next((g for g in GPU if gpu_on(g, local_only=True)), None)
                # voice-reply 0.7.0 has no --engine voxcpm2: a local-only profile always goes through its local chain
                # (local Ming -> local BreezyVoice -> VoxCPM2), so this picks the same engine even with --local-clone,
                # instead of planning VoxCPM2 and then stopping when voice-reply answers with Ming.
                eng = gpu or ("voxcpm2" if gpu_on("voxcpm2") else None)
                if local and gpu:
                    print(f"[film_voice_reply] {who}：profile {name} 只在本機，voice-reply 照本機順序先用 "
                          f"{CLONE_NAME[gpu]}（--local-clone 不會跳過它）", flush=True)
                if eng is None:
                    raise SystemExit(f"STOP：profile {name} 只在本機（沒有 voice_id），這台電腦在 voice-reply 的 engines.json "
                                     "沒有打開 Ming、BreezyVoice、VoxCPM2，不能本機克隆；不改走雲端克隆，停下回報")
            elif not consent:
                raise SystemExit(f"STOP：profile {name} 沒有 local_clone_consent，不能本機克隆；機密台詞不走雲端克隆，停下回報")
            else:
                eng = "voxcpm2" if local else gpu or ("voxcpm2" if gpu_on("voxcpm2") else None)
            if eng is None or (eng == "voxcpm2" and not gpu_on("voxcpm2")):
                raise SystemExit("STOP：這台電腦在 voice-reply 的 engines.json 沒有打開 Ming、BreezyVoice、VoxCPM2，"
                                 "不能本機克隆；" + ("機密台詞" if secret else "只在本機的 profile") + "不走雲端克隆，停下回報")
        else:
            if local and not consent:
                raise SystemExit(f"STOP：profile {name} 沒有 local_clone_consent，不能用本機 VoxCPM2 克隆")
            if local and not gpu_on("voxcpm2"):
                raise SystemExit("STOP：這台電腦在 voice-reply 的 engines.json 沒有打開 VoxCPM2（本機不使用），不能本機克隆")
            eng = "voxcpm2" if local else gpu or ("fish" if p["fish"] and fish_on() else "breeze")
        p["local_ok"] = consent and gpu_on("voxcpm2")      # the local fallback exists only where it is switched on
        clones[who] = dict(profile=name, gender=genders.get(who) or p["gender"], engine=eng,
                           local_ok=p["local_ok"], secret=secret or local_only,
                           why_local="機密台詞" if secret else "只在本機的 profile", local_only=local_only)
    for who in args.local_clone:
        if who not in clones:
            raise SystemExit(f"STOP：--local-clone 的 {who} 沒有 --profile")
    shared = same_voice({w: c["profile"] for w, c in clones.items()})
    if shared and not args.allow_same_voice:
        print("STOP：這幾個角色用同一個人的克隆聲音：" + "、".join("／".join(s) for s in shared) +
              "。讓使用者決定換人，或接受同一個聲音加 --allow-same-voice。")
        return 2
    cast = [w for w in speakers if w not in clones]          # the one-engine rule covers these
    missing = [w for w in cast if genders.get(w) not in ("female", "male")]
    if missing:
        print("STOP：先問使用者每個有台詞的角色要男聲還是女聲（不從描述猜），再加 --gender 角色=female|male：")
        for w in missing:
            c = chars.get(w, {})
            print(f"  {w}（{c.get('name', '')}）：{c.get('voice_design', '沒有 voice_design')}")
        return 2

    tuned = any(opts[w] for w in cast)
    if not cast:
        start = None
    elif args.engine == "auto":
        start = "edge" if tuned else next(e for e in ENGINES if engine_ready(e, [genders[w] for w in cast]))
    else:
        start = args.engine
    if start == "elevenlabs" and any(genders[w] == "male" for w in cast) and not eleven_male_picked():
        raise SystemExit("STOP：有男聲角色，但還沒選 ElevenLabs 男聲；先讓使用者試聽選定，或從 Edge-TTS 起跑")
    if tuned and start != "edge":
        raise SystemExit("STOP：--voice／--pitch／--rate 只對 Edge-TTS 有效；不要指定 --engine elevenlabs／say")

    vr = voice_reply_cmd()
    if not vr:
        raise SystemExit("STOP：找不到 voice-reply。macOS 先裝 voice-reply skill（LazyPack Item 37）；"
                         "Windows runtime 可設 PY_VOICE 指向有 edge-tts 的 Python，或設 VOICE_REPLY_CMD")

    vd = fd / VR_DIR
    raw_dir = vd / "raw"
    picks_path = fd / "out" / "voice_picks.json"
    man_path = vd / "manifest.json"
    old = json.loads(man_path.read_text(encoding="utf-8")) if man_path.is_file() else None
    if picks_path.is_file() and not old and not args.replace:
        print(f"STOP：{picks_path.relative_to(fd)} 已存在、不是 voice-reply 產生的（多半是 BreezyVoice 的 voices 階段）。"
              "使用者確認要改用 voice-reply 後，加 --replace 再跑。")
        return 2

    def voices_for(engine: str | None) -> dict[str, str] | None:
        labels = {w: voice_label(engine, genders[w], opts[w]) for w in cast}
        clash = same_voice(labels)
        if clash and not args.allow_same_voice:
            print(f"STOP：引擎 {engine} 下這幾個角色會是同一個聲音：" + "、".join("／".join(c) for c in clash) +
                  "。讓使用者決定：Edge 女聲可用 --voice 角色=zh-TW-HsiaoYuNeural、任一 Edge 聲音可用 --pitch 角色=+20Hz 拉開，"
                  "或接受同一個聲音加 --allow-same-voice。")
            return None
        return labels

    # Hash of every line<i>.wav this script wrote. Kept apart from "lines", which forgets a line that --force has yet
    # to speak again or that left the film: without this it would pass for the user's own recording.
    written: dict = {}

    def load_written() -> None:
        written.clear()
        written.update({**{k: e.get("sha256") for k, e in (old or {}).get("lines", {}).items()}, **(old or {}).get("written", {})})

    load_written()

    def keep_progress(done: dict) -> None:
        """Noted after every line, so a stop of any kind keeps the lines already spoken (Breeze credits are claimed by
        hand) and a re-run continues here."""
        if done:
            write_json(man_path, dict(route="voice-reply", complete=False, film=args.film, lines=done, written=written))
            (vd / "check.json").unlink(missing_ok=True)

    engine = start
    labels = voices_for(engine)
    if labels is None:
        return 2
    if args.dry_run:
        print(f"dry-run：{len(lines)} 句" + (f"、起跑引擎 {start}；" + "；".join(f"{w}={labels[w]}" for w in cast) if cast else ""))
        for who, c in clones.items():
            mine = [f"{sid}「{spoken_text(ln)}」" for sid, ln in lines if ln["who"] == who]
            backup = "" if c["engine"] == "voxcpm2" else f"（本機備援 VoxCPM2：{'有' if c['local_ok'] else '沒有（profile 沒有 local_clone_consent，或 engines.json 沒打開）'}）"
            backup += f"（{c['why_local']}，不走雲端克隆）" if c["secret"] else ""
            print(f"  {who} 用 {c['profile']} 的克隆聲音，{CLONE_NAME[c['engine']]}{backup}；{len(mine)} 句，先給本人看過："
                  + "、".join(mine))
        return 0

    fh, busy = make_lock(fd)
    if busy:
        print(busy)
        return 2
    if fh:
        held.append(fh)
        # Read again under the lock: the run that just finished may have spoken lines since the first read.
        old = json.loads(man_path.read_text(encoding="utf-8")) if man_path.is_file() else None
        load_written()
    raw_dir.mkdir(parents=True, exist_ok=True)
    cache = {} if args.force else dict((old or {}).get("lines", {}))     # finished lines, also across restarts
    entries: dict = {}
    try:
        while True:
            entries, restart, used = {}, None, {}     # used: the voice each character got, must not change mid-film
            for i, (sid, ln) in enumerate(lines):
                who, text = ln["who"], spoken_text(ln)
                dst = vd / f"line{i}.wav"
                c = clones.get(who)
                key = (dict(who=who, spoken=text, profile=c["profile"], engine=c["engine"]) if c else
                       dict(who=who, spoken=text, gender=genders[who], voice=labels[who], engine=engine))
                prev = cache.get(str(i))
                if prev and dst.is_file() and all(prev.get(k) == v for k, v in key.items()) and prev.get("sha256") == sha256(dst):
                    entries[str(i)] = prev
                    used.setdefault(who, prev.get("used_voice", ""))
                    print(f"skip line{i} {sid}（已存在）", flush=True)
                    continue
                # Free to replace: this script wrote it and the take it was cut from is still there (voice-reply keeps
                # that one). Anything else, such as the user's own recording, is set aside instead.
                mine = (dst.is_file() and written.get(str(i)) == sha256(dst)
                        and any((raw_dir / f"line{i}{x}").is_file() for x in (".mp3", ".wav")))
                tf = raw_dir / f"line{i}.txt"
                tf.write_text(text + "\n", encoding="utf-8")
                if c:
                    raw = raw_dir / f"line{i}.wav"
                    res = synth_clone(vr, c, tf, raw)
                    for wait in RETRY_WAIT if c["engine"] in ("fish", "breeze") else ():   # a local retry is another long clone
                        if not isinstance(res, str) or res.startswith(CLONE_NO_RETRY):
                            break
                        print(f"line{i} {sid} {who} 的 {CLONE_NAME[c['engine']]} 克隆失敗（{res}），{wait} 秒後再試", flush=True)
                        time.sleep(wait)
                        res = synth_clone(vr, c, tf, raw)
                    if isinstance(res, str):
                        if c["engine"] in GPU:
                            nxt = f"下一個本機引擎（{c['why_local']}不走雲端克隆）" if c["secret"] else "Breeze Blue"
                            raise SystemExit(f"STOP：{who} 的 {CLONE_NAME[c['engine']]} 克隆在 {sid} 失敗：{res}。"
                                             f"修好 engines.json 的 runner，或把它關掉改走{nxt}後重跑；不換成別人的聲音")
                        if c["engine"] == "fish":
                            raise SystemExit(f"STOP：{who} 的 Fish Audio 克隆在 {sid} 失敗：{res}。稍後重跑 make 會從這句接著念；"
                                             "要改走 Breeze Blue，就在 voice-reply 的 engines.json 加 \"fish\": {\"enabled\": false} 後重跑，"
                                             f"{who} 全部台詞會改用 Breeze 克隆重念。不換成別人的聲音")
                        if c["engine"] == "voxcpm2":
                            why = f"本機克隆都不通，{c['why_local']}不走雲端克隆" if c["secret"] else "兩條克隆路線都不通"
                            raise SystemExit(f"STOP：{who} 的 VoxCPM2 本機克隆在 {sid} 失敗：{res}。"
                                             f"{why}，停下回報，不換成別人的聲音")
                        local = (f"使用者同意等本機 VoxCPM2（MacBook Air CPU 一句約 18 分鐘）就加 --local-clone {who} 重跑，{who} 全部台詞改用本機克隆"
                                 if c["local_ok"] else f"profile {c['profile']} 沒有 local_clone_consent 或這台沒打開 VoxCPM2，沒有本機備援")
                        raise SystemExit(f"STOP：{who} 的 Breeze Blue 克隆在 {sid} 失敗：{res}。{local}；"
                                         "或由使用者自己領 Breeze 額度後重跑 make，從這句接著念。不換成別人的聲音")
                    mode, got, voice, notes = res
                    used.setdefault(who, voice)
                else:
                    raw = raw_dir / f"line{i}.mp3"
                    mode, got, voice, notes = synth(vr, engine, genders[who], opts[who], tf, raw)
                    for wait in RETRY_WAIT:               # Edge sometimes answers NoAudioReceived once; do not drop the film for that
                        if got == engine and used.get(who, voice) == voice:
                            break
                        why = f"掉到 {got}" if got != engine else f"聲音從 {used[who]} 變成 {voice}"
                        print(f"line{i} {sid} {why}（{'；'.join(notes)}），{wait} 秒後用 {engine} 再試", flush=True)
                        time.sleep(wait)
                        mode, got, voice, notes = synth(vr, engine, genders[who], opts[who], tf, raw)
                    if got != engine:
                        restart = (got, sid, notes)
                        break
                    if used.setdefault(who, voice) != voice:
                        raise SystemExit(f"STOP：{who} 前面的台詞是 {used[who]}，{sid} 一直變成 {voice}（{'；'.join(notes)}）；"
                                         "同一個角色不換聲音，停下回報")
                new = dst.with_name(f".new-{os.getpid()}-{dst.name}")
                trim = finish_line(raw, new)
                if dst.is_file() and not mine:
                    print(f"  原本的 {dst.name} 留在 {set_aside(dst)}", flush=True)
                os.replace(new, dst)
                entries[str(i)] = dict(shot=sid, **key, text=ln["text"], mode=mode, used_voice=voice, file=(VR_DIR / dst.name).as_posix(),
                                       dur=trim[1], trim=trim, sha256=sha256(dst), notes=notes)
                written[str(i)] = entries[str(i)]["sha256"]
                keep_progress({**cache, **entries})
                print(f"line{i} {sid} {who}「{text}」→ {mode} {trim[1]:.2f}s", flush=True)
            if not restart:
                break
            cache.update(entries)
            got, sid, notes = restart
            if ENGINES.index(got) <= ENGINES.index(engine):
                raise SystemExit(f"STOP：{sid} 從 {engine} 跑到 {got}，不是往下的備援；停下回報：{notes}")
            print(f"{sid} 從 {engine} 掉到 {got}（{'；'.join(notes)}）→ 一般角色全部改用 {got} 重做，維持一個引擎", flush=True)
            engine = got
            labels = voices_for(engine)
            if labels is None:
                keep_progress(cache)
                return 2
    except SystemExit:
        keep_progress({**cache, **entries})
        raise

    # complete=True only when every line's file is there and is the one this run noted.
    gone = [f"line{k}.wav" for k, e in entries.items()
            if not (vd / f"line{k}.wav").is_file() or sha256(vd / f"line{k}.wav") != e.get("sha256")]
    if len(entries) != len(lines) or gone:
        write_json(man_path, dict(route="voice-reply", complete=False, film=args.film, written=written,
                                  lines={k: e for k, e in entries.items() if f"line{k}.wav" not in gone}))
        (vd / "check.json").unlink(missing_ok=True)
        print(f"STOP：念完後少了或被換掉的檔：{'、'.join(gone) or '句數不符'}；進度檔記為未完成（complete=false）。"
              "確認沒有別的程式在動這個資料夾後重跑 make，只會補這幾句。")
        return 2
    char_info = {w: dict(gender=genders[w], voice=labels[w], used_voice=used.get(w, ""), **opts[w]) for w in cast}
    char_info.update({w: dict(gender=c["gender"], profile=c["profile"], engine=c["engine"], used_voice=c["profile"])
                      for w, c in clones.items()})
    manifest = dict(route="voice-reply", complete=True, engine=engine,
                    clones={w: dict(profile=c["profile"], engine=c["engine"]) for w, c in clones.items()},
                    made_at=dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                    film=args.film, voice_reply=" ".join(vr), chars=char_info, lines=entries, written=written)
    write_json(man_path, manifest)
    picks = {k: dict(shot=e["shot"], who=e["who"], text=e["text"], file=e["file"], heard=None, tw_score=None,
                     needs_review=False, engine=f"voice-reply:{e['engine']}-clone" if e.get("profile") else f"voice-reply:{engine}",
                     voice=e.get("used_voice") or e.get("voice", ""))
             for k, e in entries.items()}
    picks_path.write_text(json.dumps(picks, ensure_ascii=False, indent=1), encoding="utf-8")
    (vd / "check.json").unlink(missing_ok=True)            # anything checked before no longer applies
    print(f"RESULT voice=voice-reply engine={engine or '-'} "
          + "".join(f"clone={w}:{c['profile']}:{c['engine']} " for w, c in clones.items())
          + f"lines={len(entries)} " + " ".join(f"{w}={used.get(w) or labels[w]}" for w in cast))
    print("下一步：check 這支片；通過後的 stage 一律明列、不含 voices。")
    return 0


# ---------------------------------------------------------------------------------------------- check
def frames_for(d: float) -> int:          # make_film.py frames_for
    n = 0
    while 17 * n + 5 < d * FPS:
        n += 1
    return 17 * n + 5


def credits(manifest: dict, chars: dict) -> list[tuple[str, str]]:
    """(ending card text, the word the cards must contain): the cast engine, then one card per cloned character."""
    eng, clones, out = manifest.get("engine"), manifest.get("clones", {}), []
    if eng:
        head = {"edge": "Edge-TTS", "say": "macOS 語音", "elevenlabs": "ElevenLabs", "drama3": "Fish Audio Drama 3"}.get(eng) or CLONE_NAME.get(eng, eng)
        names = []
        for w, c in manifest.get("chars", {}).items():
            if w not in clones:
                if eng in ("edge", "say"):
                    v = c.get("used_voice") or c.get("voice", "").split(" ")[0]
                    names.append(EDGE_NAME.get(v, v))
                else:                    # the label voice_label wrote, without the engine name in front
                    names.append(c.get("voice", "").replace(head, "", 1).strip())
        names = "、".join(dict.fromkeys(n for n in names if n))
        out.append((head + (f"（{names}）" if names else ""), head))
    for w, c in clones.items():
        name = CLONE_NAME.get(c.get("engine"), str(c.get("engine")))
        out.append((f"{chars.get(w, {}).get('name') or w}：{c.get('profile')} 本人聲音 AI 克隆（{name}）", name))
    return out


def cmd_check(args: argparse.Namespace) -> int:
    fd = args.film_dir.resolve()
    cfg = load_film(fd, args.film)
    lines, mix = film_lines(cfg), cfg.get("mix", {})
    vd = fd / VR_DIR
    man_path, picks_path = vd / "manifest.json", fd / "out" / "voice_picks.json"
    fails, warns = [], []
    fails.extend(voice_mode_errors(cfg, lines))
    try:
        timing = runtime_timing(fd)
    except ValueError as error:
        print(f"STOP：{error}")
        return 2
    if not man_path.is_file():
        print(f"STOP：找不到 {man_path.relative_to(fd)}；先跑 make。")
        return 2
    man = json.loads(man_path.read_text(encoding="utf-8"))
    if man.get("complete") is False:
        print("STOP：make 停在中途、還沒念完（克隆聲音停下時會保留念好的句子）；照 make 的 STOP 訊息處理後重跑 make。")
        return 2
    picks = json.loads(picks_path.read_text(encoding="utf-8")) if picks_path.is_file() else {}
    engine, clones = man.get("engine"), man.get("clones", {})
    by_char: dict[str, set] = {}
    for e in man.get("lines", {}).values():
        by_char.setdefault(e.get("who"), set()).add(e.get("engine"))
    used = {g for w, gs in by_char.items() if w not in clones for g in gs}
    if used and used != {engine}:
        fails.append(f"一般角色不只一個引擎：{sorted(map(str, used))}")
    for w, gs in by_char.items():
        if w in clones and gs != {clones[w].get("engine")}:
            fails.append(f"{w} 的克隆台詞不只一個引擎：{sorted(map(str, gs))}（重跑 make，{w} 全部用同一個克隆）")
    per_char: dict[str, set] = {}
    for e in man.get("lines", {}).values():
        per_char.setdefault(e.get("who"), set()).add(e.get("used_voice", ""))
    for who, vs in per_char.items():
        if len(vs) > 1:
            fails.append(f"{who} 的台詞用了不只一個聲音：{sorted(vs)}（重跑 make --force）")

    durs = {}
    for i, (sid, ln) in enumerate(lines):
        p, e = picks.get(str(i)), man.get("lines", {}).get(str(i))
        tag = f"line{i} {sid}"
        if not e:
            fails.append(f"{tag}：manifest 沒有這句（film.json 改過台詞？重跑 make）")
            continue
        if e.get("who") != ln["who"] or e.get("text") != ln["text"] or e.get("spoken") != spoken_text(ln):
            fails.append(f"{tag}：film.json 的台詞或角色和配音時不同（重跑 make）")
        if not p or p.get("file") != e.get("file") or p.get("shot") != sid:
            fails.append(f"{tag}：out/voice_picks.json 不是這次 voice-reply 寫的（可能被 voices 階段覆寫成 BreezyVoice）")
            continue
        if p.get("source") == "h3":
            fails.append(f"{tag}：voice-reply 的固定台詞不能標示為 H3 自念")
        f = fd / p["file"]
        if Path(p["file"]).is_absolute() or not f.resolve().is_relative_to(fd) or not f.is_file():
            fails.append(f"{tag}：找不到 {p['file']}（要是片資料夾內的相對路徑）")
            continue
        if sha256(f) != e.get("sha256"):
            fails.append(f"{tag}：{p['file']} 和 make 寫的不同（被換過）")
        info = wav_info(f)
        if (info["sr"], info["channels"], info["bits"]) != (SR, 1, 16):
            fails.append(f"{tag}：{info['sr']} Hz／{info['channels']} 聲道／{info['bits']} bit，應為 48000 Hz 單聲道 16 bit")
        if info["dur"] < 0.3:
            fails.append(f"{tag}：只有 {info['dur']} 秒")
        if info.get("head_silence", 0) > 0.15 or info.get("tail_silence", 0) > 0.25:
            fails.append(f"{tag}：頭尾靜音 {info.get('head_silence')}／{info.get('tail_silence')} 秒，開口時間和字幕會不準")
        durs[sid] = info["dur"]

    lead, t, rows = mix.get("say_lead", 0.2), 0.0, []
    for s in cfg["shots"]:
        d = s["dur"]
        ln = s.get("line")
        ld = durs.get(s["id"]) if ln else None
        if ln and ld is None:
            continue
        if ln:
            d = max(d, ln["at"] + ld + 0.8)
        if d > MAX_SHOT:
            fails.append(f"{s['id']}：配音後這鏡要 {d:.2f} 秒，超過 H3 的 {MAX_SHOT:.0f} 秒（縮短台詞、提早開口或拆鏡）")
        secs = frames_for(d) / FPS
        a, b, row_lines = float(s.get("cut_in", 0.0)), s.get("cut_out"), []
        audio_pick = picks.get(str(next((position for position, item in enumerate(lines) if item[0] == s["id"]), -1)), {})
        line_at = float(audio_pick.get("at", ln["at"])) if ln and timing["algorithm"] == "frame24" else ln["at"] if ln else 0.0
        if ln and b is None:
            b = line_at + ld + s.get("tail", mix.get("default_tail", 0.55))
        b = secs if b in (None, "full") else min(float(b), secs)
        try:
            a, b = trim_window(a, b, secs, timing["algorithm"])
        except ValueError as error:
            fails.append(f"{s['id']}：{error}")
            continue
        if ln:
            fs = round(t + line_at - a - lead, 3)
            row_lines.append(dict(who=ln["who"], text=ln["text"], film_start=fs, film_end=round(fs + ld, 3)))
            if line_at - a - lead < -0.05:
                warns.append(f"{s['id']}：台詞會從上一鏡就開口（at − cut_in − say_lead < 0）")
        rows.append(dict(id=s["id"], secs=round(secs, 3), start=round(t, 3), dur=round(b - a, 3),
                         src_in=a, src_out=round(b, 3), lines=row_lines))
        t += b - a
    caps = sorted(((l, r) for r in rows for l in r["lines"]), key=lambda x: x[0]["film_start"])
    subs = []
    for k, (l, r) in enumerate(caps):
        a = l["film_start"] - 0.05
        b = l["film_end"] + 0.45
        if k + 1 < len(caps):
            b = min(b, caps[k + 1][0]["film_start"] - 0.1)
        b = min(b, r["start"] + r["dur"] - 0.04)
        subs.append(dict(shot=r["id"], who=l["who"], text=l["text"], start=round(a, 3), end=round(b, 3),
                         speech=[l["film_start"], l["film_end"]]))
        if l["film_end"] > r["start"] + r["dur"] + 0.05:
            fails.append(f"{r['id']}：台詞在鏡尾前還沒講完（調 tail 或 cut_out）")
        if k + 1 < len(caps) and caps[k + 1][0]["film_start"] < l["film_end"] - 0.05:
            fails.append(f"{r['id']}：台詞和下一句重疊")
        if b - a < 0.5:
            fails.append(f"{r['id']}：字幕只顯示 {b - a:.2f} 秒")

    credit = credits(man, cfg.get("chars", {}))
    cards = json.dumps(cfg.get("ending", {}).get("cards", []), ensure_ascii=False)
    rows_txt = "、".join(f"[\"{c}\", \"配音\"]" for c, _ in credit)
    if re.search(r"Breezy?Voice|Breeze TTS", cards):
        fails.append(f"片尾名單還寫 BreezyVoice／Breeze TTS 2；把那張卡的配音改成 {rows_txt}")
    elif cfg.get("ending"):
        for c, mark in credit:
            if mark in cards:
                continue
            if mark in CLONE_NAME.values():      # a real person's voice made by AI must be named on the ending cards
                fails.append(f"片尾名單沒寫克隆聲音；加 [\"{c}\", \"配音\"]")
            else:
                warns.append(f"片尾名單沒寫配音引擎；建議加 [\"{c}\", \"配音\"]")

    print(f"{'鏡':<4}{'H3 秒數':>8}  {'成片位置':<14} 台詞與字幕")
    for r in rows:
        sub = [x for x in subs if x["shot"] == r["id"]]
        txt = "；".join(f"{x['who']}「{x['text']}」字幕 {x['start']:.2f}–{x['end']:.2f}（聲音 {x['speech'][0]:.2f}–{x['speech'][1]:.2f}）"
                       for x in sub) or "—"
        print(f"{r['id']:<4}{r['secs']:>8.2f}  {r['start']:6.2f}–{r['start'] + r['dur']:6.2f}  {txt}")
    for w in warns:
        print("WARN", w)
    for f in fails:
        print("FAIL", f)
    ok = not fails
    # local_film_setup.py colab film compares these before it runs a stage that reads the lines
    hashes = {p.relative_to(fd).as_posix(): sha256(p) for p in (fd / args.film, fd / "make_film.py", picks_path, man_path) if p.is_file()}
    for entry in man.get("lines", {}).values():
        audio_path = fd / entry.get("file", "")
        if audio_path.is_file() and audio_path.resolve().is_relative_to(fd):
            hashes[audio_path.relative_to(fd).as_posix()] = sha256(audio_path)
    rep = dict(schema=2, runtime_timing=timing, duration_basis="planned-h3-spec", ok=ok,
               checked_at=dt.datetime.now().astimezone().isoformat(timespec="seconds"), engine=engine,
               credit="；".join(c for c, _ in credit), hashes=hashes, fails=fails, warns=warns, shots=rows, subtitles=subs)
    (vd / "check.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"RESULT voice=voice-reply engine={engine or '-'} "
          + "".join(f"clone={w}:{c.get('profile')}:{c.get('engine')} " for w, c in clones.items())
          + f"lines={len(durs)} timing={timing['algorithm']} duration=planned-h3-spec story={t:.2f}s ok={'yes' if ok else 'no'}")
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    for name in ("make", "check"):
        p = sub.add_parser(name)
        p.add_argument("film_dir", type=Path, help="the film folder (film.json + make_film.py + out/)")
        p.add_argument("--film", default="film.json", help="settings file inside the film folder (make_film.py --film)")
        if name == "make":
            p.add_argument("--gender", action="append", default=[], metavar="CHAR=female|male",
                           help="required for every character with lines; ask the user, never guess")
            p.add_argument("--engine", choices=["auto", *ENGINES], default="auto",
                           help="auto: the first engine of voice-reply's narration route that works on this machine "
                                "(order in knowledge/聲音生成路由.md); say = on-device voices (Apple neural, female falls "
                                "back to say) for confidential text, and clones then skip Fish Audio and Breeze Blue")
            p.add_argument("--profile", action="append", default=[], metavar="CHAR=NAME",
                           help="a character played by a real person: that person's consented clone profile "
                                "(voice-reply --breeze-profile); only when the user asks for that voice by name")
            p.add_argument("--local-clone", action="append", default=[], metavar="CHAR",
                           help="speak this --profile character with the local VoxCPM2 clone (slow; ask the user first)")
            p.add_argument("--voice", action="append", default=[], metavar="CHAR=EDGE_VOICE", help="Edge-TTS voice override")
            p.add_argument("--pitch", action="append", default=[], metavar="CHAR=+20Hz", help="Edge-TTS pitch")
            p.add_argument("--rate", action="append", default=[], metavar="CHAR=-10%%", help="Edge-TTS rate")
            p.add_argument("--allow-same-voice", action="store_true", help="the user accepted two characters sharing a voice")
            p.add_argument("--replace", action="store_true", help="the user chose to replace existing BreezyVoice picks")
            p.add_argument("--force", action="store_true", help="speak every line again")
            p.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    return {"make": cmd_make, "check": cmd_check}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_SCRIPTS_FILM_VOICE_REPLY_PY_F709E03950
chmod +x "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/film_voice_reply.py"

# local-ai-short-film/scripts/groq_pick.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/groq_pick.py")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/groq_pick.py" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_SCRIPTS_GROQ_PICK_PY_F3328ADC8F'
"""local-ai-short-film groq-first picker (installed over C:\\AI\\tools\\breezyvoice_pick.py).

Runs the upstream BreezyVoice candidate picker unchanged, except that every
candidate is transcribed by Groq `whisper-large-v3-turbo` first. When Groq has
no key, rejects the key, keeps rate-limiting, or the network fails, the rest of
the run goes to local WhisperX (video-processing-automation's whisperx_client.py,
user decision 2026-12-15), and to the upstream faster-whisper model when WhisperX
is not installed or fails: the shared installer has no Windows version yet, so set
WHISPERX_PYTHON to a Python that has whisperx to use it there. The engines that
were actually used, and every failure reason, are written next to picks.json as
asr_engine.json.

Install / remove with:
  py -3 <skill>/scripts/local_film_setup.py groq-pick --enable   (or --disable, --status)
The upstream picker is kept as breezyvoice_pick_local.py and imported from here.
Key: env GROQ_API_KEY, else ~/.codex/secrets/groq_api_key (never printed).

Second line of the Edge-TTS consent (knowledge/聲音生成路由.md 2026-11-10): the upstream picker makes Edge-TTS answer
keys, so it stops unless the film folder holds today's edge_tts_consent.json written by
`local_film_setup.py runtime-preflight <film> <stages> --allow-edge-tts` for the json as it is now. Upstream calls it
after BreezyVoice has spoken the candidates (and after make_*.py asked gen_voice.py for the answer keys), so the
preflight run before make_film.py voices / make_battle.py dj is the real gate; this only stops a run that skipped it.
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
CONSENT_FILE = "edge_tts_consent.json"
COMMERCIAL_WORDS = {"true", "yes", "y", "1", "commercial", "營利", "是", "商用"}


def _commercial(value) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value == 1
    return isinstance(value, str) and value.strip().lower() in COMMERCIAL_WORDS


def film_jsons(folder: Path) -> list[Path]:
    """Every json upstream could be pointed at with --film in this folder."""
    return sorted(p for p in list(folder.glob("film*.json")) + list(folder.glob("battle*.json")) if p.is_file())


def consent_error(spec_arg: str | None, today: str | None = None) -> str | None:
    """Why the picker must not run (no valid consent for this film today), or None. Second line only: upstream calls
    the picker after BreezyVoice has spoken and gen_voice.py has made the answer keys; runtime-preflight is the gate.
    The picker cannot see which json make_*.py got with --film, so when the folder holds other film*.json /
    battle*.json files, each must be unchanged since the consent (runtime-preflight records them all) and none may be
    marked commercial."""
    import datetime as dt
    import hashlib
    if not spec_arg:
        return None   # upstream prints its own usage
    today = today or dt.date.today().isoformat()
    spec = Path(spec_arg).resolve()
    for folder in list(spec.parents)[:4]:   # film/out/voice/bv/bv.json reaches film/
        marker = folder / CONSENT_FILE
        if not marker.is_file():
            if (folder / "film.json").is_file() or (folder / "battle.json").is_file():
                break
            continue
        try:
            record = json.loads(marker.read_text(encoding="utf-8"))
            film_json = folder / record["json"]
            cfg = json.loads(film_json.read_text(encoding="utf-8"))
        except (OSError, ValueError, KeyError, TypeError):
            return f"{marker} 或它指的 json 讀不出來"
        if not isinstance(cfg, dict) or _commercial(cfg.get("commercial")):
            return f"{film_json.name} 讀不出來或標了營利：營利作品不走 BreezyVoice"
        if record.get("date") != today:
            return f"{marker} 是 {record.get('date')} 的同意，不是今天的"
        if record.get("sha256") != hashlib.sha256(film_json.read_bytes()).hexdigest():
            return f"{film_json.name} 在同意之後改過"
        if "dj_tts" in record and os.environ.get("DJ_TTS", "") != record.get("dj_tts", ""):
            return (f"同意紀錄記的 DJ_TTS 是「{record.get('dj_tts', '')}」，這次上游的 DJ_TTS 是「{os.environ.get('DJ_TTS', '')}」；"
                    "用這次的值重跑 runtime-preflight")
        known = record.get("all_json") if isinstance(record.get("all_json"), dict) else {}
        for other in film_jsons(folder):
            if other.name == film_json.name:
                continue
            try:
                other_cfg = json.loads(other.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                other_cfg = None
            changed = known.get(other.name) != hashlib.sha256(other.read_bytes()).hexdigest()
            if not isinstance(other_cfg, dict) or _commercial(other_cfg.get("commercial")) or changed:
                return (f"片資料夾還有 {other.name}（{'讀不出來或標了營利' if not isinstance(other_cfg, dict) or _commercial(other_cfg.get('commercial')) else '同意之後新增或改過'}），"
                        f"同意紀錄綁的是 {film_json.name}，無法確認上游用哪份 json；請用 runtime-preflight --film <那份> 重跑")
        return None
    return f"找不到片資料夾裡的 {CONSENT_FILE}"


def __getattr__(name: str):
    """Upstream tools import norm, write_trimmed and py_same from this module's name, so forward them to the original."""
    if name.startswith("__"):
        raise AttributeError(name)
    here = str(Path(__file__).resolve().parent)
    if here not in sys.path:
        sys.path.insert(0, here)
    try:
        import breezyvoice_pick_local as upstream
    except ImportError as err:
        raise AttributeError(name) from err
    return getattr(upstream, name)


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


def whisperx_client():
    """video-processing-automation's WhisperX stand-in from any agent's skills folder (this file runs as a copy in
    C:\\AI\\tools), or None."""
    import importlib.util
    inside = Path("video-processing-automation") / "scripts" / "whisperx_client.py"
    home = Path.home()
    for root in (Path(__file__).resolve().parents[2], home / ".codex" / "skills", home / ".claude" / "skills",
                 home / ".gemini" / "config" / "skills"):
        if (root / inside).is_file():
            spec = importlib.util.spec_from_file_location("whisperx_client", root / inside)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
    return None


class GroqFirstWhisper:
    """Stands in for faster_whisper.WhisperModel inside the upstream picker."""

    local_class = None          # set to the real WhisperModel before patching
    current = None

    def __init__(self, *args, **kwargs):
        self._local_args = (args, kwargs)
        self._local = None
        self.key = load_key()
        self.reason = None if self.key else "no Groq key (GROQ_API_KEY or ~/.codex/secrets/groq_api_key)"
        self.counts = {"groq": 0, "whisperx": 0, "faster-whisper": 0}
        self.whisperx_reason = None
        GroqFirstWhisper.current = self
        if self.reason:
            print(f"[asr] Groq unavailable: {self.reason}; using local WhisperX", flush=True)

    def _upstream_model(self):
        args, kwargs = self._local_args
        return self.local_class(*args, **kwargs)

    def _local_model(self):
        if self._local is None:
            client = whisperx_client()
            if client is None:
                self.whisperx_reason = "whisperx_client.py-missing"
                print(f"[asr] fallback=faster-whisper reason={self.whisperx_reason}", flush=True)
                self._local = self._upstream_model()
            else:
                self._local = client.WhisperXFirst(self._upstream_model)
        return self._local

    def transcribe(self, audio, language=None, **kwargs):
        if self.reason is None:
            try:
                text = groq_transcribe(str(audio), language, self.key)
                self.counts["groq"] += 1
                return [_Segment(text)], None
            except GroqUnavailable as err:
                self.reason = str(err)
                print(f"[asr] Groq failed ({self.reason}); falling back to local WhisperX", flush=True)
        model = self._local_model()
        answer = model.transcribe(audio, language=language, **kwargs)
        if hasattr(model, "engine_report"):
            local = model.engine_report()
            self.counts.update(local["counts"])
            self.whisperx_reason = local["whisperx_failure"]
        else:
            self.counts["faster-whisper"] += 1
        return answer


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
    engine = "+".join(name for name, count in asr.counts.items() if count) or "none"
    report = {"engine": engine, "groq_model": GROQ_MODEL, "counts": asr.counts, "groq_failure": asr.reason,
              "whisperx_failure": asr.whisperx_reason, "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    if out.is_dir():
        (out / "asr_engine.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[asr] engine={engine} " + " ".join(f"{name}={count}" for name, count in asr.counts.items())
          + (f" groq_failure={asr.reason}" if asr.reason else "")
          + (f" whisperx_failure={asr.whisperx_reason}" if asr.whisperx_reason else ""), flush=True)


def main() -> None:
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here))
    spec_arg = next((a for a in sys.argv[1:] if not a.startswith("--")), None)
    why = consent_error(spec_arg)
    if why:
        print(f"STOP：BreezyVoice 挑音會把台詞送到微軟 Edge-TTS 做答案卷，要使用者這一片、這一次同意：{why}。"
              "先跑 local_film_setup.py runtime-preflight <片資料夾> <階段…> --allow-edge-tts（使用者同意後才加），"
              "結束代碼 0 再重跑上游這一段。", flush=True)
        sys.exit(2)
    import breezyvoice_pick_local as upstream  # the original picker, kept by groq-pick --enable

    GroqFirstWhisper.local_class = upstream.WhisperModel
    upstream.WhisperModel = GroqFirstWhisper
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
"""Hardware gate and installer for the AI short-film workflow (local-ai-short-film skill).

Subcommands:
  detect   report OS, NVIDIA GPU/VRAM, RAM, disk and the matching upstream tier
  install  clone or fast-forward the selected tier repo, write install-state.json;
           the colab tier also installs the Google Colab CLI with uv
  status   show the recorded install state and whether upstream has moved
  record-runtime  mark the runtime as installed after the upstream smoke test passed
  groq-pick       install / remove the Groq-first ASR picker over the upstream one
  runtime-preflight <film folder> <stage ...> [--allow-edge-tts]
                  before a Windows runtime runs upstream make_film.py voices / make_battle.py dj itself: exits 0
                  when the run sends nothing to Edge-TTS, or when the user agreed this time (writes the dated
                  edge_tts_consent.json the Groq picker checks); 2 without consent, for a for-profit work, or when
                  the json cannot be read
  colab-ack       record that the user accepted the MiniMax H3 licence-region risk of Colab
  runpod-ack      record that the user accepted the MiniMax H3 licence-region risk of RunPod pods
  runpod          run the upstream cloud/runpod_h3.py (Colab has no G4: rent a RunPod GPU with the
                  user's own prepaid account); start/batch need runpod-ack and --yes, batch also needs
                  --stop-after or --keep-running; the API key is read from ~/.codex/secrets/runpod_api_key
  colab           run the upstream cloud/colab_h3.py (or hybrid_h3.py) with a Python 3.12+
                  interpreter; anything that starts or keeps a Colab VM needs --yes; `film` on a film
                  whose lines came from voice-reply (film_voice_reply.py) refuses `voices`, a missing
                  stage list, and later stages without a passing film_voice_reply.py check

Standard library only, Python 3.9+, macOS / Linux / Windows.
The local runtime (ComfyUI, four Python environments, ~150 GB of models) is not
installed here: on an eligible Windows + NVIDIA machine the agent follows the
cloned repo's own AGENT_SETUP.md with the user's confirmation. On Colab the
upstream script installs everything on the rented VM.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import http.client
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import zipfile
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SKILL_VERSION = "0.7.0"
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
# The fourth upstream repo: same workflow, H3 (or everything) runs on a rented Colab G4.
COLAB = {"id": "colab", "label": "Google Colab 雲端（H3 用 Colab 的 G4 顯卡）"}
ALL_TIERS = {**TIER_BY_ID, COLAB["id"]: COLAB}
RUNTIME_DISK_GB = 250
# Apple Silicon with this much unified memory runs the film stage by stage with media-asset-kit's local components
# (H3 as unsloth GGUF on ComfyUI, measured 2026-11-26 on 64GB); upstream's own runtime still needs NVIDIA.
MAC_LOCAL_MIN_RAM_GB = 64
STATE_FILE = "install-state.json"
GROQ_MARKER = "local-ai-short-film groq-first picker"
COLAB_PACKAGE = "google-colab-cli"
# colab_h3.py subcommands that neither start nor keep a VM (no compute units spent).
COLAB_FREE = {"check", "status", "stop"}
# Stages that read the voice-reply lines: colab film runs them only after film_voice_reply.py check passed.
VOICE_CHECKED_STAGES = {"h3", "amb", "edl", "music", "cut", "review"}
# Rough cost notes, measured upstream 2026-10-10/11 on a Google AI Pro account (Colab prices change).
COLAB_COST = {
    "start": "預設完整安裝約 10.5 分鐘、約 1.5 單元；加 --h3-only 約 3.7 分鐘、約 0.55 單元",
    "full-setup": "同預設 start：約 10.5 分鐘、約 1.5 單元",
    "batch": "機器不在或還沒裝好時先整套安裝（約 10.5 分鐘、約 1.5 單元；加 --h3-only 只裝 H3，約 0.55 單元）；之後 H3 每鏡約 0.07–0.1 單元（只裝 H3 時 30 鏡約 3 單元含開機）",
    "smoke": "全雲端 smoke test 約 13 分鐘、約 2 單元",
    "film": "全雲端做完一支範本短片（含安裝）約 54 分鐘、約 8 單元",
    "keepalive": "保持開機每小時約 8.9 單元",
    "hybrid": "本機＋Colab 一起跑：雲端只裝 H3，舊分配方式 34 鏡實測約 2 單元（現在雲端預留約三分之二，可能略多）",
}
# RunPod fallback (upstream cloud/runpod_h3.py, added 2026-11-13): real money from the user's prepaid RunPod balance.
RUNPOD_FREE = {"check", "status", "stop"}
RUNPOD_PAID = {"start", "batch"}
RUNPOD_GPUS = {"5090": (1.39, 70), "pro6000": (2.82, 59)}  # upstream 2026-11-13: US$/hour, seconds per 5 s DMAD shot
RUNPOD_BOOT_MIN = 4  # upstream: rent + install + 55 GB of models, about 4 minutes every time (models die with the pod)
RUNPOD_KEEP = "--keep-running"
RUNPOD_KEY_FILE = Path.home() / ".codex" / "secrets" / "runpod_api_key"
RUNPOD_UPSTREAM_STATE = Path.home() / ".shanshiba_runpod.json"  # upstream remembers one pod here; stop deletes it
RUNPOD_MIN_DISK = 100  # upstream default 120 GB: 55 GB of models + torch/ComfyUI; smaller fails only after billing starts
RUNPOD_MAX_DISK = 500  # container disk is billed too; more than this is a typo, not a need
RUNPOD_GUARD = Path.home() / ".shanshiba_runpod_guard.json"  # machine-wide like upstream's state: every --home and agent sees it
RUNPOD_START_LIMIT_MIN = 30  # upstream waits forever; boot is about 4 minutes, so 30 means something is stuck
RUNPOD_SHOT_LIMIT_MIN = 5  # per shot on top of the boot allowance (a 5 s DMAD shot is about 1 minute)
RUNPOD_RENTED = "[runpod] 已租 "  # upstream prints this right after POST /pods succeeded (billing has started)
RUNPOD_DELETED = "[runpod] 已刪除 pod "  # upstream cmd_stop (also run by batch --stop-after before a failed exit)
# Upstream colab_h3.py film forwards OPENAI_API_KEY to the VM when it is set, and hybrid_h3.py opens one more G4 per
# HYBRID_COLAB_HOMES entry (each billed to another account), which the cost prompt above does not cover. Neither is
# passed on from the caller's environment; hybrid --machines 2 sets its own value for the signed-in account only.
COLAB_ENV_DROP = ("OPENAI_API_KEY", "HYBRID_COLAB_HOMES")
# hybrid --machines 2 opens a second G4 on the signed-in account only; other accounts stay refused.
MAX_HYBRID_MACHINES = 2
# The same places upstream colab_h3.py batch and h3_shot.py read assets from.
SPEC_FILE_KEYS = ("first_frame", "last_frame", "first_clip")
BATCH_VALUE_OPTIONS = ("--gpu", "--instances", "--encoder")
BATCH_MAX_SPECS = 10  # upstream colab_plan.py: larger batches (about 96 MB) fail in one upload
DEFAULT_COMFY_HOST = "http://127.0.0.1:8188"
# Rap battle folders (battle.json): colab_h3.py film runs make_battle.py. A bare film would run songs through srt.
BATTLE_STAGES = {"songtext", "yue", "songs", "dj", "audio", "chars", "scenes", "frames", "specs", "h3", "cut", "review", "srt"}
BATTLE_IMAGE_STAGES = {"chars", "scenes", "frames"}
# make_battle.py runs the stages in the order given, so `audio h3 specs` would shoot before the new specs are written.
BATTLE_ORDER = ["songtext", "yue", "songs", "dj", "audio", "chars", "scenes", "frames", "specs", "h3", "cut", "review", "srt"]
# Stages that record, mix or film to the DJ lines (specs and h3 shoot to the mixed audio, cut and later use it).
BATTLE_DJ_USERS = {"dj", "audio", "specs", "h3", "cut", "review", "srt"}
# Upstream's segments: each ends at a human review, so one film call may not cross from one group into the next.
# chars scenes stop on their own: upstream rap-battle stage 5 has the user pick the three looks and the arena before
# any first frame is drawn from them.
BATTLE_GATE_GROUPS = ({"songtext", "yue"}, {"songs", "dj", "audio"}, {"chars", "scenes"}, {"frames"}, {"specs", "h3"},
                      {"cut", "review", "srt"})
BATTLE_SEGMENTS = "songtext yue、songs dj audio、chars scenes（定妝）、frames（首幀）、audio specs h3、audio cut review srt"
# These may follow a leading audio stage: that audio only re-mixes, so it does not take the film past a human review.
BATTLE_AFTER_AUDIO = ({"specs", "h3"}, {"cut", "review", "srt"})
BATTLE_FILM_COST = "饒舌對決（上游 49 鏡整場估 1.5–2 小時、15–18 單元；分段時依這次的 stage 與鏡數估）"
# colab_h3.py film ends with FILM_EXIT <code> from the VM, yet exits 0 itself. A stage's reason stays in the VM's log.
FILM_EXIT_LINE = re.compile(r"FILM_EXIT (\d+)")
# make_battle.py reports shots that were not made on these lines (cut puts a still in their place), and still exits 0.
FILM_SHOT_FAILURE = re.compile(r"^(失敗：|沒做出來：|⚠ 這 \d+ 鏡還沒有 H3)")
# Printed when upstream stops watching (a Traceback in the log, or its 2-hour limit) without bringing out/ back;
# the run on the VM may well continue.
FILM_POLL_GAVE_UP = ("VM 上失敗了", "等太久")
# Upstream's VM commands use the folder path unquoted, so a space or shell character breaks them or hits another folder.
SAFE_FILM_PATH = re.compile(r"[\w./-]+")
# A session name that every terminal takes as is (cmd, PowerShell, sh): printed commands need no quoting, and no leading -
SAFE_SESSION = re.compile(r"\w[\w.-]*")
FILM_LOG_MARK = "FILM_LOG_BEGIN"
SYNC_MARK = "FILM_OUT_ZIP "
PREP_MARK = "FILM_PREP "
# google-colab-cli prints "[colab] Session 'h3' not found." or "... appears to be lost (404/401)"; older text kept too.
SESSION_GONE = re.compile(r"Session not found|[Ss]ession '[^']*' (not found|appears to be lost)")
# Upstream prints the first line just before it uploads (from then on the VM may hold newer out/ files than this
# computer); the second means the upload failed, so nothing on the VM changed.
FILM_UPLOAD_LINE = "[film] 上傳 "
FILM_UPLOAD_FAILED = "上傳失敗："
FORGOT_MARK = "FORGOT "
STATE_MARK = "VM_STATE "
SMOKE_MARK = "SMOKE_OUT "
BATCH_MARK = "BATCH_STATE "
# Upstream's start, full-setup and smoke start these with nohup without looking whether an interrupted earlier run is
# still going; a second copy downloads the same models again, and install_full.sh kills every running ComfyUI.
# Each is busy while its process is there and its log has no end marker yet: install_full.sh starts ComfyUI from a
# subshell that keeps the script's command line for as long as ComfyUI runs, so the process alone stays found.
SETUP_SCRIPTS = {"full": ("install_full.sh", "/content/install_full.log", "FULL_DONE"),
                 "h3": ("setup_h3.py", "/content/setup_h3.log", "SETUP_DONE"),
                 "smoke": ("smoke_test.py", "/content/smoke.log", "Watch setup/smoke_out"),
                 "batch": ("run_batch.py", "", "")}
GUARDED_SUBS = ("start", "full-setup", "smoke", "batch", "film")
FAILS_OK_FILE = "/content/setup_fails_ok"
# Upstream's film runs `sh -c '... make_film.py ... > /content/film.log 2>&1; echo FILM_EXIT $? >> /content/film.log'`:
# that shell lives exactly as long as the run, so its command line tells a running film from one that was killed.
FILM_PROC = "echo FILM_EXIT"
ACCEPT_FAILS = "--accept-setup-failures"
# The BreezyVoice routes (a film's voice_mode "fixed" lines at `voices`, a battle's `dj` with DJ_TTS=breezyvoice) send
# their lines to Microsoft Edge-TTS for the answer key. knowledge/聲音生成路由.md (2026-11-10): the user agrees for each
# film, this time; a for-profit work never takes this route. Kept here, never passed to upstream.
ALLOW_EDGE_TTS = "--allow-edge-tts"
EDGE_NOTE = "已取得當次同意，台詞會送到微軟 Edge-TTS；營利作品不可用"
BATCH_UPLOAD_LINE = re.compile(r"\[batch\] \d+ 鏡，上傳 ")
BATCH_DONE_LINE = "[batch] 完成 "
BATCH_POLL_MISS = "[batch] 查進度沒拿到回應"
UPLOAD_RETRY_LINE = "[colab] 上傳失敗（第"  # upstream's upload() before it sends the same file again
# One upload try may take 1800 seconds; after a retry line, wait this long before calling a run missing. Retries that
# upstream's cx() makes on its own (502/503, dropped connections) print nothing, so they are not seen here.
UPLOAD_QUIET = 2400
FILM_STATE_MARK = "FILM_STATE "
BATCH_JOB_LINE = re.compile(r"^   \S+: (OK|FAIL) ")
G4_UNITS_PER_HOUR = 8.9
# Stage names of upstream make_film.py. It drops unknown names and, when none is left, runs every stage.
FILM_STAGES = {"chars", "masters", "frames", "voices", "h3", "amb", "edl", "music", "ending", "cut", "review"}
# Upstream's human gates for a short film (template README, docs/02): the first-frame sheet, the reference voices
# (docs/02 step 4: heard once, then kept), the H3 frame check, and the whole film. One film call stays inside one group.
FILM_GATE_GROUPS = ({"chars", "masters", "frames"}, {"voices"}, {"h3"}, {"amb", "edl", "music", "ending", "cut", "review"})
FILM_SEGMENTS = ("chars masters frames（人工關卡 1：首幀總覽）→ voices（聽參考音，定案後不換）→ h3（人工關卡 2：抽格）"
                 "→ amb edl music ending cut review（人工關卡 3：成片）")
SECRET_ENV_NAME = re.compile(r"KEY|TOKEN|SECRET|PASSWORD|PASSWD|CREDENTIAL|AUTH|BEARER|COOKIE", re.IGNORECASE)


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
        blockers.append("macOS 沒有 CUDA：上游 runtime（int8／NVFP4 權重、RTX VSR、make_film.py 一鍵流程）只支援 NVIDIA 顯卡")
    elif hw["os"] == "Linux":
        blockers.append("上游只在 Windows 11＋NVIDIA 驗證過；Linux 的腳本路徑與 .cmd 啟動檔要自行改寫，未驗證")
    elif hw["os"] != "Windows":
        blockers.append(f"不支援的作業系統：{hw['os']}")
    if gpu.get("vendor") != "nvidia":
        blockers.append("找不到 NVIDIA 顯卡（nvidia-smi 無回應）")
    if tier is None:
        blockers.append(f"VRAM {vram}GB／RAM {ram}GB，低於上游 runtime 的最低需求 16GB VRAM＋32GB RAM，上游的 H3 跑不動")
    if hw["disk"]["free_gb"] < RUNTIME_DISK_GB:
        blockers.append(f"{hw['disk']['path']} 只剩 {hw['disk']['free_gb']}GB，runtime 需要 {RUNTIME_DISK_GB}GB 以上（模型約 150GB）")
    if vram >= 30 and 30 <= ram < 60:
        notes.append("32GB 顯卡但記憶體不到 64GB：照 16gvram-32gram 的記憶體規則跑（一次一件 GPU 工作、生成時關掉大程式）")
    if gpu.get("vendor") == "nvidia" and not re.search(r"RTX\s*[345]0", gpu.get("name", "")):
        notes.append("顯卡不是 RTX 30／40／50 系列：comfy kitchen INT8 注意力與 RTX VSR 未驗證")
    avail = hw["ram"].get("available_now_gb")
    if avail is not None and ram and ram - avail > 14:
        notes.append(f"常駐程式已佔用約 {ram - avail:.0f}GB；生成影片時請關掉瀏覽器等大程式")
    if tier is None and gpu.get("vendor") == "nvidia" and vram >= 8:
        # Upstream split for machines below the H3 tiers: voice needs 8GB, local Qwen first frames 12GB.
        parts = ["配音"] + (["首幀"] if vram >= 12 else [])
        notes.append(f"這張 {vram}GB 顯卡可在本機做{'、'.join(parts)}，H3 送 Colab（上游 README 的分工；本 skill 未在這種配置驗證）")
    mac_local = hw["os"] == "Darwin" and gpu.get("kind") == "apple-silicon" and ram >= MAC_LOCAL_MIN_RAM_GB
    return {"vram_gb": vram, "ram_gb": ram,
            "recommended_tier": tier["id"] if tier else None,
            "runtime_eligible": not blockers, "blockers": blockers, "notes": notes,
            "mac_local": mac_local, "colab_recommended": bool(blockers)}


def choose(requested: str, ev: dict) -> tuple[dict, str, list[str]]:
    """Return (tier, mode, extra notes). mode is 'runtime-eligible', 'reference' or 'colab'."""
    extra = []
    if requested == "colab":
        return COLAB, "colab", extra
    if requested == "auto":
        if not ev["runtime_eligible"]:
            extra.append("這台跑不動本機 runtime，改裝 Colab 版：H3（或整套流程）送 Google Colab 跑；"
                         "只要參考副本就加 --tier 32gvram-64gram")
            return COLAB, "colab", extra
        tier = TIER_BY_ID[ev["recommended_tier"]]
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
    if ev.get("mac_local"):
        print(f"建議：Apple Silicon 本機路線（統一記憶體 {MAC_LOCAL_MIN_RAM_GB}GB 以上）：首幀、配音、H3、舞蹈白模、換角色、"
              "遠景小臉修補、換字、放大、配樂都用 media-asset-kit 的本機元件，一個階段一個階段做，不必用 Colab"
              "（references/production-flow.md〈Apple Silicon Mac 本機做片〉；元件狀態 media_kit.py status）。")
        print(f"      Colab（{repo_name(COLAB)}）只在要上游 make_film.py 一鍵跑完整支片、饒舌對決範本，"
              "或鏡頭多又趕時間時才用（G4 一鏡約 42 秒；這台 1344×768 的 3 秒鏡約 12 分鐘、5 秒鏡約 20 分鐘以上）。")
    elif ev.get("colab_recommended"):
        print(f"建議：{repo_name(COLAB)}（{COLAB['label']}），需要 Google AI 方案或 Colab 運算單元")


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


def next_steps(mode: str, tier: dict, upstream: dict, ev: dict, cli: dict | None = None, home: Path | None = None) -> list[str]:
    path = upstream["path"] if upstream else f"<home>/{repo_name(tier)}"
    if mode == "colab":
        cli = cli or {}
        steps = [f"已備妥 Colab 版：{path}"]
        if cli.get("dry_run"):
            steps = [f"實際 install 會 clone Colab 版到 {path}"
                     + (f"，並用 uv tool install -U {COLAB_PACKAGE} 安裝 Colab CLI（要先有 uv）。" if cli.get("want_cli")
                        else "；加了 --no-cli，不安裝 Colab CLI。")]
        elif not cli.get("path"):
            steps.append(f"還沒有 Colab CLI：裝好 uv 後重跑 {tool_command('install', '--tier colab', home)}，或自己執行 uv tool install {COLAB_PACKAGE}。")
        elif not cli.get("logged_in"):
            steps.append("Colab CLI 已安裝、還沒登入：請使用者自己在終端機執行 colab usage。它只會印出一條授權網址、"
                         "不會自己開瀏覽器：把網址貼到瀏覽器，選有 Google AI 方案（或已買運算單元）的帳號、按允許，"
                         "再把頁面上的授權碼貼回終端機。Agent 不經手授權碼。")
        steps += [
            f"登入後：{tool_command('colab', 'check', home)} 會顯示餘額（不花單元）；是 0 單元就先別開機，"
            "原因見 references/colab-cloud.md〈常見狀況〉。",
            "第一次開 Colab 跑 H3 前：先讓使用者讀 references/colab-cloud.md 的授權地區說明，"
            f"使用者同意後執行 {tool_command('colab-ack', '--accept-h3-region-risk', home)}。",
            f"每次開機、跑批次、全雲端做片都要先報花費並取得同意，才加 --yes；用完一定 {tool_command('colab', 'stop', home)}。",
        ]
        return steps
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


# ---------------------------------------------------------------- colab helpers

def uv_tool_bin() -> Path | None:
    out = run(["uv", "tool", "dir", "--bin"]) if shutil.which("uv") else None
    return Path(out) if out else None


def colab_env() -> dict:
    """Environment for running the colab CLI: uv's tool bin dir on PATH, UTF-8 I/O, minus COLAB_ENV_DROP."""
    env = {k: v for k, v in os.environ.items() if k not in COLAB_ENV_DROP}
    env.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    bindir = uv_tool_bin()
    if bindir and str(bindir) not in env.get("PATH", "").split(os.pathsep):
        env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
    return env


def find_colab_cli() -> str | None:
    found = shutil.which("colab")
    if found:
        return found
    bindir = uv_tool_bin()
    for name in ("colab", "colab.exe"):
        if bindir and (bindir / name).is_file():
            return str(bindir / name)
    return None


def colab_token() -> Path:
    # google-colab-cli's default oauth2 flow caches the token here on every OS (colab_cli/auth.py).
    return Path.home() / ".config" / "colab-cli" / "token.json"


def colab_logged_in() -> bool:
    """A non-empty cached token; tightens it to 0600 on macOS / Linux (the CLI writes it world-readable)."""
    token = colab_token()
    if not token.is_file() or token.stat().st_size == 0:
        return False
    if platform.system() != "Windows" and token.stat().st_mode & 0o077:
        try:
            token.chmod(0o600)
        except OSError:
            pass
    return True


def colab_cli_info() -> dict:
    exe = find_colab_cli()
    info = {"path": exe, "version": None, "logged_in": colab_logged_in()}
    if exe:
        try:
            done = subprocess.run([exe, "version"], capture_output=True, text=True, timeout=60,
                                  env=colab_env(), stdin=subprocess.DEVNULL)
            text = (done.stdout + done.stderr).strip()
            info["version"] = text.splitlines()[-1][:120] if text else None
            if "termios" in text:
                info["needs_windows_patch"] = True
        except (OSError, subprocess.SubprocessError):
            pass
    return info


def python_312() -> list[str] | None:
    """A Python 3.12+ command line; the upstream cloud scripts use 3.12-only f-string syntax."""
    if sys.version_info >= (3, 12):
        return [sys.executable]
    if platform.system() == "Windows":
        candidates = [["py", f"-3.{m}"] for m in range(20, 11, -1)] + [["py", "-3"], ["python"]]
    else:
        candidates = [[f"python3.{m}"] for m in range(20, 11, -1)] + [["python3"]]
    for cmd in candidates:
        out = run(cmd + ["-c", "import sys; print(sys.version_info >= (3, 12))"])
        if out == "True":
            return cmd
    return None


def ensure_colab_cli(skip: bool) -> dict:
    info = colab_cli_info()
    if skip:
        info["action"] = "skipped (--no-cli)"
        return info
    if not shutil.which("uv"):
        info["action"] = "uv missing"
        return info
    # uv picks (or downloads) a Python the package supports; -U keeps an existing install current.
    done = subprocess.run(["uv", "tool", "install", "-U", COLAB_PACKAGE], capture_output=True, text=True,
                          timeout=900, stdin=subprocess.DEVNULL)
    if done.returncode != 0:
        info["action"] = "uv tool install failed: " + (done.stderr.strip().splitlines() or ["?"])[-1][:200]
        return info
    info = colab_cli_info()
    info["action"] = "installed or upgraded"
    return info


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
    print("模式：" + {"runtime-eligible": "runtime 可安裝", "reference": "參考副本（不裝 runtime）",
                      "colab": "Colab 雲端（本機只放副本與 Colab CLI）"}[mode])
    print(f"位置：{args.home / repo_name(tier)}")
    if args.dry_run:
        want_cli = (mode == "colab" and not args.no_cli) or args.colab_cli
        print("DRY_RUN：沒有 clone、沒有安裝、沒有寫入" + (f"（實際執行會 uv tool install -U {COLAB_PACKAGE}）"
                                                    if want_cli else ""))
        for line in next_steps(mode, tier, {}, ev, {"dry_run": True, "want_cli": want_cli}, home=args.home):
            print(line)
        return 0
    if not shutil.which("git"):
        print("STOP：找不到 git。Windows：winget install --id Git.Git -e；macOS：xcode-select --install；裝好後重跑。")
        return 2
    upstream = fetch_upstream(tier, args.home)
    old_state = {}
    if (args.home / STATE_FILE).is_file():
        try:
            old_state = json.loads((args.home / STATE_FILE).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    state = {"skill": "local-ai-short-film", "skill_version": SKILL_VERSION,
             "installed_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
             "selected_tier": tier["id"], "mode": mode, "runtime_installed": False,
             "hardware": hw, "evaluation": ev, "upstream": upstream}
    cli = None
    # Every upstream tier ships the same cloud/ folder, so a local tier can add the CLI for hybrid runs.
    if mode == "colab" or args.colab_cli:
        cli = ensure_colab_cli(args.no_cli and not args.colab_cli)
        if cli.get("path") and platform.system() == "Windows":
            py = python_312()
            if py:
                patch = Path(upstream["path"]) / "cloud" / "colab_cli_windows_patch.py"
                subprocess.run(py + [str(patch)], env=colab_env(), timeout=120, stdin=subprocess.DEVNULL)
                cli = {**colab_cli_info(), "action": cli.get("action")}
        state["colab_cli"] = cli
    # The licence-region acknowledgement belongs to the user, not to one install run: keep it.
    for ack in ("colab_h3_region_ack", "runpod_h3_region_ack"):
        if old_state.get(ack):
            state[ack] = old_state[ack]
    path = write_state(args.home, state)
    print(f"上游：{upstream['action']} {upstream['repo']} @ {upstream['commit'][:7]}（{upstream['commit_date']}）")
    if cli is not None:
        print(f"Colab CLI：{cli.get('action')}；{cli.get('path') or '找不到 colab 指令'}"
              + (f"（{cli['version']}）" if cli.get("version") else "")
              + f"；登入：{'已登入' if cli.get('logged_in') else '還沒登入'}")
        if cli.get("action") == "uv missing":
            print("  ! 找不到 uv：macOS／Linux 用 curl -LsSf https://astral.sh/uv/install.sh | sh，"
                  f"Windows 用 winget install --id astral-sh.uv -e，裝好後重跑 {install_rerun(args, mode)}")
        if cli.get("needs_windows_patch"):
            print("  ! Colab CLI 在 Windows 上仍因 termios 啟動失敗：用 Python 3.12 以上執行副本裡的 cloud/colab_cli_windows_patch.py")
    print(f"狀態檔：{path}")
    print("=== 下一步 ===")
    for line in next_steps(mode, tier, upstream, ev, cli, home=args.home):
        print(line)
    tail = ""
    if cli is not None:
        tail = f" cli={'ok' if cli.get('path') else 'missing'} login={'yes' if cli.get('logged_in') else 'no'}"
    print(f"RESULT mode={mode} tier={tier['id']} commit={upstream['commit'][:7]}{tail}")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    path = args.home / STATE_FILE
    if not path.is_file():
        print(f"尚未安裝：找不到 {path}。先跑 {tool_command('install', '', args.home)}。")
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
        cli_flag = " --colab-cli" if state.get("colab_cli") and state.get("mode") != "colab" else ""
        again = tool_command("install", f"--tier {state.get('selected_tier', 'auto')}{cli_flag}", args.home)
        print("上游狀態：" + ("已是最新" if head == local else f"上游有新 commit {head[:7]}，重跑 {again} 可以更新{reinstall_note(state)}"))
    else:
        print("上游狀態：查不到（離線或網路受限）")
    if state.get("mode") == "colab":
        cli = colab_cli_info()
        print(f"Colab CLI：{cli['path'] or '沒裝'}" + (f"（{cli['version']}）" if cli.get("version") else "")
              + f"；登入：{'已登入（token 在）' if cli['logged_in'] else '還沒登入'}")
        ack = state.get("colab_h3_region_ack")
        print(f"H3 授權地區風險：{'使用者已確認（' + ack['at'] + '）' if ack else '使用者還沒確認，不能開 Colab 跑 H3'}")
    for line in runpod_status_lines(args.home):
        print(line)
    return 0


def runpod_status_lines(home: Path) -> list[str]:
    """Offline RunPod reminders for `status`: a pod upstream still remembers, or an unfinished run (no network call)."""
    lines, pod, last = [], runpod_remembered(), runpod_last()
    if pod is not None:
        lines.append("RunPod：上游記著一台機器" + (f"（{pod.get('gpu', '?')}，pod {pod.get('id', '?')}）" if pod else "（狀態檔讀不出來）")
                     + f"，可能還開著、持續扣錢；用 {tool_command('runpod', 'status', home)} 確認，用完 {tool_command('runpod', 'stop', home)}")
    if last and last.get("code") != 0 and not last.get("cleared"):
        lines.append(f"RunPod：上一次 {last.get('sub', 'start/batch')} 沒有正常結束" + (f"，舊的 pod {last['orphan']} 可能還開著" if last.get("orphan") else "")
                     + "；會扣錢的指令會擋下，處理方式見 references/colab-cloud.md〈Colab 開不到 G4 時：RunPod〉")
    return lines


def load_state(home: Path) -> tuple[Path, dict | None]:
    path = home / STATE_FILE
    if not path.is_file():
        return path, None
    return path, json.loads(path.read_text(encoding="utf-8"))


def cmd_colab_ack(args: argparse.Namespace) -> int:
    path, state = load_state(args.home)
    if state is None:
        print(f"STOP：找不到 {path}，先跑 {tool_command('install', '--tier colab', args.home)}。")
        return 1
    if args.revoke:
        state.pop("colab_h3_region_ack", None)
        path.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("已撤銷：之後開 Colab 跑 H3 前要重新確認。")
        return 0
    if not args.accept_h3_region_risk:
        print("要先由使用者讀過 references/colab-cloud.md〈授權地區〉，親口同意後才加 --accept-h3-region-risk。")
        return 2
    state["colab_h3_region_ack"] = {"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                                    "note": "user accepted: Colab G4 VMs run in the US/EU, excluded by the MiniMax H3 licence"}
    path.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"已記錄使用者確認 H3 授權地區風險：{path}")
    return 0


def colab_subcommand(rest: list[str]) -> tuple[int | None, str | None]:
    """Index of the colab_h3.py subcommand, or (None, reason).

    Only the exact global option --name VALUE / --name=VALUE may come before it. Upstream argparse also
    accepts abbreviations such as --na, so `--na check start` would run start while looking like check:
    any other option before the subcommand is refused instead of guessed.
    """
    i, named = 0, 0
    while i < len(rest):
        tok = rest[i]
        if tok == "--name" or tok.startswith("--name="):
            named += 1
            if named > 1:
                return None, "--name 只能寫一次（腳本看第一個、上游用最後一個，會檢查一台卻操作另一台）"
            i += 2 if tok == "--name" else 1
            continue
        if tok in ("-h", "--help"):
            return i, None
        if tok.startswith("-"):
            return None, f"子指令前只接受完整的 --name 名稱，看到 {tok}（縮寫或其他選項一律不放行）"
        return i, None
    return None, None


def parse_hybrid_machines(args: list[str]) -> tuple[list[str], int, str | None]:
    """Remove --machines N from the arguments after `hybrid`; returns (arguments, machines, STOP reason)."""
    kept, machines, i = [], 1, 0
    while i < len(args):
        tok = args[i]
        if tok == "--machines" or tok.startswith("--machines="):
            value = (args[i + 1] if i + 1 < len(args) else "") if tok == "--machines" else tok.split("=", 1)[1]
            if value not in {str(n) for n in range(1, MAX_HYBRID_MACHINES + 1)}:
                return args, 1, f"--machines 只接受 1 到 {MAX_HYBRID_MACHINES}，看到「{value}」"
            machines = int(value)
            i += 2 if tok == "--machines" else 1
            continue
        kept.append(tok)
        i += 1
    return kept, machines, None


def hybrid_machines_error(state: dict, machines: int) -> str | None:
    """A second G4 only helps a run that also uses a working local H3; otherwise the local worker dies and both VMs bill."""
    if machines > 1 and not state.get("runtime_installed"):
        return "--machines 2 要本機 runtime 已通過 record-runtime；全雲端或還沒驗證的電腦維持一台"
    return None


def hybrid_env(machines: int) -> dict:
    """colab_env for hybrid_h3.py; a second machine reuses the signed-in account (session h3_2)."""
    env = colab_env()
    if machines > 1:
        env["HYBRID_COLAB_HOMES"] = os.pathsep.join(["default"] * machines)
    return env


def copy_relative(repo: Path, token: str) -> Path:
    """batch and hybrid run with the upstream copy as cwd, so relative paths start there (upstream expands no ~)."""
    path = Path(token)
    return path if path.is_absolute() else repo / path


def spec_assets(spec: dict) -> list[str]:
    """Every asset path inside an h3_shot spec."""
    found = [spec[k] for k in SPEC_FILE_KEYS if isinstance(spec.get(k), str)]
    audio = spec.get("audio") if isinstance(spec.get("audio"), dict) else {}
    entries = [audio.get("fixed"), audio.get("voice_ref"), spec.get("camera_video")]
    control = spec.get("control")
    entries += control if isinstance(control, list) else [control]
    found += [e["file"] for e in entries if isinstance(e, dict) and isinstance(e.get("file"), str) and e["file"]]
    for subject in spec.get("subjects") if isinstance(spec.get("subjects"), list) else []:
        if isinstance(subject, dict) and isinstance(subject.get("identity_image"), str) and subject["identity_image"]:
            found.append(subject["identity_image"])
    return found


def spec_error(path: Path, shown: str, relay_ok: bool = False) -> str | None:
    """Why this spec would only fail after a VM has already booted, or None."""
    try:
        spec = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        return f"{shown} 讀不出來（路徑以副本根為準，例如 pipeline/<片名>/out/h3/S01/spec.json）：{err}"
    if not isinstance(spec, dict):
        return f"{shown} 的內容要是物件"
    audio = spec.get("audio") if isinstance(spec.get("audio"), dict) else {}
    if audio.get("voice_refs"):
        return f"{shown} 用了多人 voice_refs：上游 batch 不打包這個欄位，雲端開機後才會失敗；這一鏡改在本機 runtime 拍"
    for value in spec_assets(spec):
        if relay_ok and value == spec.get("first_clip"):
            continue  # hybrid renders relay shots last and locally, after the shot that makes this file
        asset = Path(value)
        if not (asset if asset.is_absolute() else path.parent / asset).exists():
            return f"{shown} 裡的素材找不到：{value}（相對路徑以 spec 的資料夾為準；全雲端同步回來的 /content/… 要先改成本機路徑）"
    try:
        last = json.loads(((path.parent if path.name == "spec.json" else path.with_suffix("")) / "meta.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if isinstance(last, dict) and last.get("ok") and last.get("seed") == spec.get("seed", 42):
        return f"{shown} 的 seed 和上次拍好的一樣（{last.get('seed')}），會付錢拍出同一支；先改這份 spec 的 seed（改 film.json 的 seeds 對舊 spec 沒有作用）"
    return None


def batch_specs(args: list[str]) -> list[str]:
    """The spec paths of a `colab batch` command line, in the order upstream gives them job numbers."""
    specs, i = [], 0
    while i < len(args):
        tok = args[i]
        if tok in BATCH_VALUE_OPTIONS:
            i += 2
            continue
        if not tok.startswith("-"):
            specs.append(tok)
        i += 1
    return specs


def batch_jobs(repo: Path, args: list[str]) -> dict[str, str]:
    """Upstream's job id for each spec (same numbering and naming as colab_h3.py batch) -> the folder its outputs go to."""
    jobs = {}
    for n, tok in enumerate(batch_specs(args)):
        spec = copy_relative(repo, tok).resolve()
        jid = f"{n:03d}_" + re.sub(r"[^A-Za-z0-9_-]", "_", spec.parent.name if spec.name == "spec.json" else spec.stem)[:40]
        jobs[jid] = str(spec.parent if spec.name == "spec.json" else spec.with_suffix(""))
    return jobs


def batch_preflight_error(repo: Path, args: list[str]) -> str | None:
    """STOP reason found before `colab batch` boots a VM, or None; upstream reads the specs only after booting."""
    specs = batch_specs(args)
    if len(specs) > BATCH_MAX_SPECS:
        return (f"一次 batch 最多 {BATCH_MAX_SPECS} 鏡（上游實測約 96 MB 一次上傳會失敗），這次是 {len(specs)} 鏡；"
                "分批送，機器留著，最後一批才加 --stop-after")
    for tok in specs:
        why = spec_error(copy_relative(repo, tok), tok)
        if why:
            return why
    return None


def comfy_error() -> str | None:
    """hybrid's local worker needs ComfyUI: without it every local shot fails at once while the VMs still boot."""
    host = os.environ.get("COMFY_HOST", DEFAULT_COMFY_HOST).rstrip("/")
    try:
        with urllib.request.urlopen(f"{host}/queue", timeout=3):
            return None
    except (OSError, ValueError, http.client.HTTPException) as err:
        return f"本機 ComfyUI 連不上（{host}：{err}）；先開好 ComfyUI 再跑，否則本機那一半會全部失敗、雲端照樣開機"


def hybrid_preflight_error(repo: Path, args: list[str]) -> str | None:
    """STOP reason found before `colab hybrid` boots anything, or None."""
    unknown = [a for a in args if a.startswith("-")]
    if unknown:
        return f"hybrid 只接受鏡頭資料夾與 --machines，看到 {unknown[0]}"
    if not args:
        return "hybrid 要列出鏡頭資料夾，例如 pipeline/<片名>/out/h3/S01"
    done = []
    for tok in args:
        folder = copy_relative(repo, tok)
        if not (folder / "spec.json").is_file():
            return (f"{tok} 裡沒有 spec.json。路徑以副本根為準（例如 pipeline/<片名>/out/h3/S01），而且 hybrid 只吃已經有 spec 的鏡頭："
                    "手寫 spec 或重拍；一般範本第一次拍時 spec 在 h3 階段才產生")
        why = spec_error(folder / "spec.json", f"{tok}/spec.json", relay_ok=True)
        if why:
            return why
        if (folder / "clip.mp4").exists():
            done.append(tok)
    if done:
        return ("這些鏡已經有 clip.mp4，上游會跳過它們，但要不要開雲端是照接力鏡以外的鏡數算：" + "、".join(done)
                + "。從清單拿掉；要重拍就先把舊的 clip.mp4 改名，並改 spec 的 seed")
    return comfy_error()


def film_path_error(repo: Path, fd: Path) -> str | None:
    """STOP reason when the film folder's path cannot go into upstream's unquoted VM commands, or None."""
    rel = fd.resolve().relative_to(repo.resolve()).as_posix()
    if SAFE_FILM_PATH.fullmatch(rel):
        return None
    return f"片資料夾路徑只能有文字、數字與 _ - . /（上游的雲端指令沒有加引號，空白、括號、& 會讓它壞掉或跑錯資料夾）：{rel}"


def battle_unreviewed_lines(fd: Path, engine: str, lines=None) -> list[str]:
    """DJ lines whose picked take failed the listening check and whose file is still what `audio` would mix in. Given
    battle.json's dj.lines (a non-empty dict), only those lines: `audio` mixes only them, and a renamed line's old note
    is moot (rap-battle's dj_redo.py keeps such notes and refuses a line battle.json does not have)."""
    lines = lines if isinstance(lines, dict) and lines else None
    voice = fd / "out" / "voice" / ("ming" if engine == "ming" else "bv")
    try:
        picks = json.loads((voice / ("asr_picks.json" if engine == "ming" else "picks.json")).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(picks, dict):
        return []
    return sorted(name for name, pick in picks.items()
                  if isinstance(pick, dict) and pick.get("needs_review") and (voice / f"{name}.wav").is_file()
                  and (lines is None or (name.startswith("dj_") and name[3:] in lines)))


def battle_cut_lines(fd: Path, lines) -> list[str]:
    """Ming DJ lines of battle.json that upstream gave up on because every candidate was cut short: a failed ASR note
    and no take at all, which `audio` cannot mix and ALLOW_REVIEW cannot let through."""
    voice = fd / "out" / "voice" / "ming"
    try:
        picks = json.loads((voice / "asr_picks.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(picks, dict) or not isinstance(lines, dict):
        return []
    return sorted(name for name, pick in picks.items() if isinstance(pick, dict) and pick.get("needs_review")
                  and name.startswith("dj_") and name[3:] in lines and not (voice / f"{name}.wav").is_file())


def dj_timing_used(fd: Path) -> bool:
    """The film ran upstream dj_align.py or dj_pause.py (their files sit in out/voice/ming), or dj_redo.py recorded pauses
    for it (a new DJ voice clears the files, the settings stay)."""
    voice = fd / "out" / "voice" / "ming"
    return ((voice / "dj_align.json").is_file() or (voice / "dj_align_orig.json").is_file() or any(voice.glob("dj_*_orig.wav"))
            or bool(dj_recorded_pauses(fd)))


def dj_recorded_pauses(fd: Path) -> dict[str, list]:
    """Lines with a pause recorded in dj_redo.py's settings, and the pause."""
    pauses = dj_redo_ledger(fd).get("pauses")
    if not isinstance(pauses, dict):
        return {}
    return {name: entry["args"] for name, entry in pauses.items()
            if isinstance(entry, dict) and isinstance(entry.get("args"), list) and entry["args"]}


def dj_broken_files(fd: Path, env: dict[str, str]) -> list[str]:
    """pause_settings.json, and for Ming asr_picks.json, when the file is there but is not a JSON object. The guard reads
    both as empty otherwise, which would let a film through that rap-battle's dj_redo.py itself stops on."""
    voice = fd / "out" / "voice" / "ming"
    names = ["pause_settings.json"] + (["asr_picks.json"] if env.get("DJ_TTS", "ming") == "ming" else [])
    broken = []
    for name in names:
        if not (voice / name).is_file():
            continue
        try:
            ok = isinstance(json.loads((voice / name).read_text(encoding="utf-8")), dict)
        except (OSError, ValueError):
            ok = False
        if not ok:
            broken.append(name)
    return broken


def dj_redo_ledger(fd: Path) -> dict:
    """rap-battle dj_redo.py's out/voice/ming/pause_settings.json, or {} when it is missing or unreadable."""
    try:
        data = json.loads((fd / "out" / "voice" / "ming" / "pause_settings.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def dj_take_matches(fd: Path, name: str, hashes) -> bool:
    """True when hashes[name] is the sha256 of the line's recording in out/voice/ming now."""
    wav = fd / "out" / "voice" / "ming" / f"dj_{name}.wav"
    want = hashes.get(name) if isinstance(hashes, dict) else None
    return isinstance(want, str) and bool(want) and wav.is_file() and hashlib.sha256(wav.read_bytes()).hexdigest() == want


# rap-battle's dj_redo.py runs where the Voice environment is. Both trips replace a whole folder: a merge leaves the
# other side's old takes and pause originals, which dj_redo.py would then cut from.
# The way back brings out/voice/ming, and battle.json when it was edited there (dj_redo.py asks for a new dj.tts when a line
# fails the ASR check again): the next trip over replaces that computer's folder. The wording names no dj.tts, since the
# hint for a run that only crashed must not suggest new text.
DJ_REDO_BRING_BACK = "做完用那台的 out/voice/ming 整個取代這台的（先把這台的移走，不要合併）；在那台改過 battle.json 的話，也把它帶回來蓋掉這台的"
DJ_REDO_ELSEWHERE = ("本機 runtime 在別台電腦的話，把這台的片資料夾整個帶過去、取代那台的舊資料夾（先把那台的移走，不要合併：合併會留下那台的舊口白與插停頓的原檔），"
                     "在那台用它的路徑跑同一支工具，" + DJ_REDO_BRING_BACK)


def dj_redo_command(fd: Path, keys: str) -> str:
    """rap-battle's dj_redo.py for this film, with full paths so it runs as printed from any folder."""
    tool = Path(__file__).resolve().parents[2] / "rap-battle" / "scripts" / "dj_redo.py"
    where = shell_arg(str(tool)) if tool.is_file() else "<rap-battle skill 資料夾>/scripts/dj_redo.py"
    return f"{'py -3' if on_windows() else 'python3'} {where} {shell_arg(str(fd.resolve()))} {keys}"


def battle_film_error(fd: Path, stages: list[str], env: dict[str, str] | None = None, session: str = "h3",
                      rel: str = "<片資料夾>") -> str | None:
    """STOP reason for `colab film` on a rap battle folder, or None. The flow itself is in the rap-battle skill."""
    env = env or {}
    if not stages:
        return "饒舌對決資料夾要明列 stage，不給 stage 會從 songs 一路跑到 srt、中間沒有人工關卡"
    unknown = sorted(set(stages) - BATTLE_STAGES)
    if unknown:
        return f"不認得的饒舌對決 stage：{' '.join(unknown)}"
    gated = set(stages)
    after_audio = gated - {"audio"}
    if stages[0] == "audio" and any(after_audio and after_audio <= group for group in BATTLE_AFTER_AUDIO):
        gated = after_audio
    if sum(1 for group in BATTLE_GATE_GROUPS if group & gated) > 1:
        return f"饒舌對決一次只跑一段，不跨人工關卡：{BATTLE_SEGMENTS} 分開跑"
    if stages != sorted(stages, key=BATTLE_ORDER.index):
        return f"stage 要照上游的順序寫（{' '.join(BATTLE_ORDER)}）：上游照給的順序執行，例如 h3 寫在 specs 前面會先拍再寫新的 spec"
    try:
        config = json.loads((fd / "battle.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        return f"battle.json 讀不出來：{err}"
    if not isinstance(config, dict):
        return "battle.json 的內容要是物件"
    if config.get("image_backend", "qwen") == "img25" and BATTLE_IMAGE_STAGES & set(stages):
        # img25 needs OPENAI_API_KEY on the VM, which colab_env never forwards
        return "battle.json 的 image_backend 是 img25：金鑰不帶到雲端機器，Colab 上請改成 qwen，或在本機 runtime 畫圖"
    rappers = config.get("rappers")
    songs_here = isinstance(rappers, dict) and any(
        isinstance(r, dict) and isinstance(r.get("song"), str) and (fd / r["song"]).is_file() for r in rappers.values())
    if songs_here and {"specs", "cut"} & set(stages) and stages[0] != "audio":
        # film re-uploads song/ and zip extraction stamps it "now", so upstream's need_fresh_audio would stop the run
        return "specs、cut 前面要帶 audio（例如 audio specs h3、audio cut review srt）：每次 film 都重傳 song/，解壓後檔案時間變新，上游會以為換過歌而中止"
    allow_review = env.get("ALLOW_REVIEW", os.environ.get("ALLOW_REVIEW")) == "1"
    if "dj" in stages and allow_review:
        return ("dj 不能和 ALLOW_REVIEW=1 一起跑（本機環境變數有設也算，上游會自動帶上去）：上游放行時，這次新念壞的句子不會停下，"
                "會直接混進 audio。先單獨跑 dj、不帶 ALLOW_REVIEW，人聽過沒通過的句子，再跑帶 --env ALLOW_REVIEW=1 的 audio")
    pending = dj_redo_ledger(fd).get("pending")
    if isinstance(pending, dict) and set(stages) & BATTLE_DJ_USERS:
        redo = pending.get("mode") == "redo"
        again = " ".join(pending.get("keys") or []) if redo else "--rebuild"
        failed = pending.get("failed") if isinstance(pending.get("failed"), dict) else {}
        cut = pending.get("cut") if isinstance(pending.get("cut"), list) else []
        stopped = redo and pending.get("stage") == "dj" and bool(failed or cut)
        # dj_redo keeps exactly the takes a person heard, and only while no line is unfinished or cut short
        heard_ok = (stopped and bool(failed) and not (pending.get("missing") or pending.get("early") or cut)
                    and all(dj_take_matches(fd, k, failed) for k in failed))
        return (f"上一次 dj_redo（{'重念 ' + again if redo else again}）還沒做完：DJ 口白、對齊或停頓還沒弄好，"
                f"含 {' '.join(s for s in stages if s in BATTLE_DJ_USERS)} 的 film 先不要跑。在有本機 runtime（Voice 環境）的電腦上用同一個指令接著做："
                f"{dj_redo_command(fd, again)}"
                + (f"（上一次停在聽寫沒過或候選全被判句尾截斷：{'、'.join([*failed, *cut])}，先改 battle.json 那幾句的 dj.tts 再跑"
                   + ("；人實際聽過沒過的那幾句、確定只是聽寫聽錯，就不用改，在同一個指令加 --allow-review" if heard_ok else "") + "）"
                   if stopped else "")
                + f"；做完再下 colab film。要放棄這一輪、把檔案放回開始前的樣子，就跑 {dj_redo_command(fd, '--abandon')}。"
                + DJ_REDO_ELSEWHERE)
    # after the unfinished-run check: dj_redo.py itself sets aside an asr_picks.json upstream left half written during its run
    broken = dj_broken_files(fd, env) if set(stages) & BATTLE_DJ_USERS else []
    if broken:
        used = " ".join(s for s in stages if s in BATTLE_DJ_USERS)
        return "；".join(
            (f"out/voice/ming/pause_settings.json 壞了（不是 JSON 物件；dj_redo 都是寫好暫存檔才換上，多半是手動改過或磁碟出錯）：讀不出 dj_redo 記下的停頓與還沒做完的一輪，"
             f"含 {used} 的 film 先不要跑。改回正確的 JSON；救不回來就把它移到別處，dj_redo 會忘記記下的停頓與還沒做完的一輪"
             "（那一輪開始前的舊檔在片資料夾旁的 .dj_redo_backup/，插過停頓的句子之後要重新給 --pause）")
            if name == "pause_settings.json" else
            (f"out/voice/ming/asr_picks.json 壞了（多半是上游寫聽寫結果時被中斷）：看不出哪幾句沒過聽寫，含 {used} 的 film 先不要跑。"
             "把它移到別處；移走後已經念好的句子都沒有聽寫紀錄，不確定有沒有過聽寫的句子要重念（跑過 dj_align.py 或 dj_pause.py 的片在本機 runtime 用 "
             f"{dj_redo_command(fd, '<key…>')}，其他照 rap-battle 說明清掉重念），或由人實際聽過確認沒問題")
            for name in broken)
    # out/bv.json (the dj job list) and out/voice/bv/picks.json stay when the lines themselves are forgotten
    bv_used = ((fd / "out" / "bv.json").is_file() or (fd / "out" / "voice" / "bv" / "picks.json").is_file()
               or any((fd / "out" / "voice" / "bv").glob("dj_*.wav")))
    if {"dj", "audio"} & set(stages) and "DJ_TTS" not in env and bv_used:
        return ("這支片用過 BreezyVoice 念 DJ 口白（有 out/bv.json 或 out/voice/bv/）：含 dj 或 audio 的 film 都要帶 --env DJ_TTS=breezyvoice（含 dj 時另加 --allow-edge-tts，要使用者這一片當次同意），"
                "否則 dj 會改用 Ming、audio 會去讀 out/voice/ming；確定改回 Ming 就帶 --env DJ_TTS=ming")
    dj_lines = config.get("dj", {}).get("lines", {}) if isinstance(config.get("dj"), dict) else {}
    # upstream dj designs a new reference when out/voice/ref_K.wav is missing and skips every line that has a take: those
    # stay in the old voice (forget sets the local copy aside too, so here is where the VM's copy went)
    ming = env.get("DJ_TTS", "ming") == "ming"
    takes = fd / "out" / "voice" / ("ming" if ming else "bv")
    old = sorted(n for n in dj_lines if (takes / f"dj_{n}.wav").is_file()) if isinstance(dj_lines, dict) else []
    if "dj" in stages and old and not (fd / "out" / "voice" / "ref_K.wav").is_file():
        sub = "ming" if ming else "bv"
        clear = ["out/voice/ref_K.wav", f"out/voice/{sub}/dj_*", f"out/voice/{sub}/cand/dj_*"] + (["out/voice/ming/cand_trunc/dj_*"] if ming else [])
        forget = colab_command(session, f"forget {rel} " + " ".join(shell_arg(p) for p in clear))
        if ming and dj_timing_used(fd):
            # clearing dj_* takes the pause originals with it: a pause put in by hand is only known while they are there
            how = (f"這支片跑過 dj_align.py 或 dj_pause.py，清之前先在有本機 runtime（Voice 環境）的電腦跑 {dj_redo_command(fd, '--rebuild --dry-run')}，"
                   "它會列出設定裡沒有紀錄的停頓（手動插的；只列句子，字和秒數要自己記下來）；再 " + forget
                   + "，清完只跑 dj（有句子沒過聽寫時先用 dj_redo 重念那幾句），再跑 " + dj_redo_command(fd, "--rebuild")
                   + "（沒有紀錄的那幾句用 --pause 給）把停頓插回去，最後才跑 audio。"
                   "本機 runtime 在別台電腦的話，dj_redo 都在那台用它的路徑跑：清之前把這台的片資料夾整個帶過去、取代那台的舊資料夾"
                   "（先把那台的移走，不要合併：合併會留下那台的舊口白與插停頓的原檔），跑 --rebuild --dry-run；這台跑完 dj 之後再照同樣方式整個帶一次，"
                   "沒過聽寫的重念和 --rebuild 都在那台接著做完，中間不要再從這台帶；" + DJ_REDO_BRING_BACK + "，再跑 audio")
        else:
            how = "先 " + forget + "，再跑 dj"
        return (f"out/voice/ref_K.wav 不在，但 {'、'.join(old)} 已經有口白：上游 dj 會重新設計參考音，卻略過已經有口白的句子，"
                "這幾句會留在舊聲音、新念的句子變新聲音，一支片混兩種聲音（之後解壓回本機的檔案時間也看不出來）。"
                f"不換聲音：把原本的 ref_K.wav 放回 out/voice/（用 colab forget 移走的，在工具資料夾的 forgotten/{fd.name}/ 底下）再跑。"
                "要換聲音：照 rap-battle 說明換聲音的順序整片重念，" + how)
    # a new DJ voice clears dj_* (the pause originals too) and keeps the settings: mixing now loses those pauses
    later = [s for s in stages if s in BATTLE_DJ_USERS - {"dj"}]
    # only lines still in battle.json: dj_redo.py --rebuild works on those, and a renamed line's old setting is moot
    lost = sorted(n for n in dj_recorded_pauses(fd)
                  if isinstance(dj_lines, dict) and n in dj_lines and not (fd / "out" / "voice" / "ming" / f"dj_{n}_orig.wav").is_file())
    if later and lost and env.get("DJ_TTS", "ming") == "ming":
        heard = dj_redo_ledger(fd).get("approved")
        # a take a person kept with --allow-review is not sent to be recorded again
        failed = [n for n in (key[3:] if key.startswith("dj_") else key for key in battle_unreviewed_lines(fd, "ming", dj_lines))
                  if not dj_take_matches(fd, n, heard)]
        # a line with no take at all (every candidate cut short) has to be re-recorded along with them
        absent = [n for n in dj_lines if n not in failed and not (fd / "out" / "voice" / "ming" / f"dj_{n}.wav").is_file()]
        todo = failed + absent
        what = "或".join(part for part in ("沒過聽寫" if failed else "", "沒有口白" if absent else "") if part)
        first = (f"有句子{what}（{'、'.join(todo)}）：先改 battle.json 的 dj.tts，再在有本機 runtime（Voice 環境）的電腦用 "
                 f"{dj_redo_command(fd, ' '.join(todo))} 重念，它會列出記下的停頓，照舊就照它列的寫法給 --pause"
                 + (f"（沒過聽寫的 {'、'.join(failed)} 人實際聽過、確定只是聽寫聽錯，就不用重念，從指令拿掉，之後含 audio 的 film 帶 --env ALLOW_REVIEW=1）"
                    if failed else "") + "；" if todo else "")
        return (f"out/voice/ming/pause_settings.json 記著 {'、'.join(lost)} 的停頓，但片裡沒有它們插停頓的原檔（換過 DJ 聲音，或清掉過 out/voice/ming/dj_*）："
                f"含 {' '.join(later)} 的 film 現在跑會混出沒有停頓的口白，之後補上停頓時 DJ 鏡還要重拍。照換聲音的順序做：dj 單獨跑完；{first}"
                f"再在有本機 runtime 的電腦跑 {dj_redo_command(fd, '--rebuild')} 把停頓插回去；最後才跑 audio。"
                + DJ_REDO_ELSEWHERE + "。"
                "確定這些停頓都不要了（列出的每一句都改成不插"
                + (f"；{'、'.join(absent)} 要先照上面重念出口白，這個指令才跑得動" if absent else "") + "），就在那台跑："
                + dj_redo_command(fd, "--rebuild " + " ".join(f"--pause {shell_arg(n)}" for n in lost)))
    shots = sorted(d for d in (fd / "out" / "h3").iterdir() if d.is_dir()) if (fd / "out" / "h3").is_dir() else []
    made = [d for d in shots if (d / "clip.mp4").is_file()]
    only = (env.get("ONLY") or os.environ.get("ONLY") or "").split()
    if "h3" in stages and made:
        # After a fresh machine took the whole out/ again, clip and spec times are scrambled until it stops: upstream may
        # reshoot every shot, or skip a listed one whose old clip looks newer. Only a missing clip.mp4 is certain.
        todo = [d.name for d in shots if (d / "spec.json").is_file() and not (d / "clip.mp4").is_file()]
        if not only:
            return (f"這支片已經有 {len(made)} 鏡拍好：含 h3 的 film 要用 --env \"ONLY=<鏡號> …\" 列出這次要拍的鏡，"
                    f"不列的話機器重開過時檔案時間是亂的，可能整批重拍。要重拍的鏡先用 {colab_command(session, f'forget {rel} out/h3/<鏡號>/clip.mp4')} 移開舊的 clip.mp4。"
                    f"現在還沒有 clip.mp4 的鏡（{len(todo)} 鏡）：{' '.join(todo) or '（沒有）'}")
        still = [name for name in only if (fd / "out" / "h3" / name / "clip.mp4").is_file()]
        if still:
            redo = " ".join(f"out/h3/{name}/clip.mp4" for name in still)
            return (f"ONLY 裡這幾鏡還留著舊的 clip.mp4：{' '.join(still)}。檔案時間亂掉時上游可能當成已拍好而跳過。"
                    f"要重拍就先 {colab_command(session, f'forget {rel} ' + redo)}，不重拍就從 ONLY 拿掉")
    if "audio" in stages:
        # upstream writes the best failed take, stops once, and then skips that line on every later run
        engine = env.get("DJ_TTS", "ming")
        unreviewed = [] if allow_review else battle_unreviewed_lines(fd, engine, dj_lines)
        cut = battle_cut_lines(fd, dj_lines) if engine == "ming" else []
        if unreviewed or cut:
            voice = "out/voice/" + ("ming" if engine == "ming" else "bv")
            folders = ("cand", "cand_trunc") if engine == "ming" else ("cand",)
            names = [key[3:] if key.startswith("dj_") else key for key in unreviewed]
            what = "；".join(part for part in (f"這幾句 DJ 口白沒通過聽寫：{' '.join(unreviewed)}" if unreviewed else "",
                                               f"這幾句 DJ 口白的候選全被判句尾截斷、沒有口白檔：{' '.join(cut)}" if cut else "") if part)
            if engine == "ming" and dj_timing_used(fd):
                # dj_align.json and dj_align_orig.json are shared by every line; clearing them breaks the other pauses
                ledger = dj_redo_ledger(fd)  # an unfinished run (its "pending") already stopped the film above
                heard = [n for n in names if dj_take_matches(fd, n, ledger.get("approved"))]
                failed = [n for n in names if n not in heard]
                todo = failed + [key[3:] for key in cut]
                if not todo:
                    return (f"這幾句 DJ 口白沒通過聽寫：{' '.join(unreviewed)}，但已經有人聽過、用 dj_redo 的 --allow-review 留下這一版。"
                            + ("確定就是這一版：先單獨跑 dj（不帶 ALLOW_REVIEW），再用帶 --env ALLOW_REVIEW=1 的 film 跑 audio 和之後的階段"
                               if "dj" in stages else "確定就是這一版，同一個指令加 --env ALLOW_REVIEW=1 再跑")
                            + "；不要再用 dj_redo 重念，會換掉人聽過的那一版")
                pauses = ledger.get("pauses") if isinstance(ledger.get("pauses"), dict) else {}
                left = {n: entry.get("wav") for n, entry in pauses.items() if isinstance(entry, dict)}
                first = [n for n in todo if not dj_take_matches(fd, n, left)
                         and ((fd / voice / f"dj_{n}_orig.wav").is_file() or (isinstance(pauses.get(n), dict) and pauses[n].get("args")))]
                pause = (f"（{'、'.join(first)} 插過或記過停頓、但口白不是工具上次留下的那一版，要加 --pause \"{first[0]} 字=秒 …\"，"
                         "寫現在要的字和秒數；沒加時工具會先停下，有記下的設定就一併列出）" if first else "")
                also = (f"（{'、'.join(heard)} 已經有人聽過留下，不用重念；這幾句處理好之後，含 audio 的 film 帶 --env ALLOW_REVIEW=1）" if heard else "")
                return (f"{what}。這支片跑過 dj_align.py 或 dj_pause.py，不要用 forget 清："
                        f"先改 battle.json 的 dj.tts，再在有本機 runtime（Voice 環境）的電腦上跑：{dj_redo_command(fd, ' '.join(todo))}。"
                        f"它會依序重念、檢查聽寫、重新對齊、更新 dj_align_orig.json、重插停頓{pause}{also}；做完再跑 audio。"
                        + DJ_REDO_ELSEWHERE + "，再下 colab film。"
                        + (f"沒過聽寫的 {'、'.join(failed)} 也可以由人實際聽過確認沒問題，再帶 --env ALLOW_REVIEW=1" if failed else ""))
            files = " ".join(shell_arg(p) for key in unreviewed + cut
                             for p in [f"{voice}/{key}.wav"] + [f"{voice}/{d}/{key}_*" for d in folders])
            tw = " ".join(f"out/voice/tw_{n}.wav" for n in names)
            return (f"{what}。改 battle.json 的 dj.tts 後用 {colab_command(session, f'forget {rel} {files}')} "
                    "清掉一起重念" + ("" if engine == "ming" else f"（改了 lines 的文字時，同一行再加 {tw}）")
                    + ("，沒過聽寫的句子也可以由人實際聽過確認沒問題，再帶 --env ALLOW_REVIEW=1" if unreviewed else ""))
    return None


def film_folder(repo: Path, args: list[str]) -> Path | None:
    """The folder named by the first positional argument of `film`."""
    i = 0
    while i < len(args):
        tok = args[i]
        if tok == "--env":
            i += 2
            continue
        if tok.startswith("-"):
            i += 1
            continue
        fd = Path(tok).expanduser()
        return fd if fd.is_absolute() else repo / fd
    return None


def film_is_battle(repo: Path, args: list[str]) -> bool:
    fd = film_folder(repo, args)
    return bool(fd and (fd / "battle.json").exists())


def colab_session_name(rest: list[str], idx: int) -> str:
    """The session colab_h3.py will use: --name before the subcommand, else its default."""
    for i, tok in enumerate(rest[:idx]):
        if tok == "--name" and i + 1 < idx:
            return rest[i + 1]
        if tok.startswith("--name="):
            return tok.split("=", 1)[1]
    return "h3"


def colab_exec(cli: str, session: str, code: str, marker: str, tries: int = 3, timeout: int = 300) -> str | None:
    """Text after `marker` from Python run on the VM. "" when the machine is gone, None when it could not be reached."""
    for attempt in range(tries):
        if attempt:
            time.sleep(5)
        try:
            done = subprocess.run([cli, "exec", "-s", session], input=code, capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", timeout=timeout, env=colab_env())
        except (OSError, subprocess.TimeoutExpired):
            continue
        output = done.stdout + done.stderr
        if marker in output:
            return output.split(marker, 1)[1].lstrip(" \n")
        if SESSION_GONE.search(output):
            return ""
    return None


def read_film_log(cli: str, session: str) -> tuple[str, str | None]:
    """(state, log): "ok", "dead" (film.log without FILM_EXIT and upstream's shell gone), "none" (no film.log), "gone" or "unreachable"."""
    # look for the process first: once it is gone, its FILM_EXIT line is already in the log
    code = ("import os, subprocess\np = '/content/film.log'\n"
            f"alive = subprocess.run(['pgrep', '-f', {FILM_PROC!r}], capture_output=True).returncode == 0\n"
            "text = open(p, errors='replace').read() if os.path.exists(p) else ''\n"
            f"print({FILM_LOG_MARK!r} + ('|' if os.path.exists(p) else '-') + ('!' if os.path.exists(p) and not alive and 'FILM_EXIT' not in text else ''))\n"
            "print(text)\n")
    answer = colab_exec(cli, session, code, FILM_LOG_MARK)
    if answer is None:
        return "unreachable", None
    if not answer:
        return "gone", None
    if answer[0] != "|":
        return "none", None
    if answer[1:2] == "!":
        return "dead", answer[2:].lstrip("\n")
    return "ok", answer[1:].lstrip("\n")


def fetch_film_log(cli: str, session: str) -> str | None:
    return read_film_log(cli, session)[1]


def echo(text: str) -> None:
    """Print text that came from upstream; a console codepage must not be able to stop the run halfway."""
    encoding = sys.stdout.encoding or "utf-8"
    sys.stdout.write(text.encode(encoding, "replace").decode(encoding))
    sys.stdout.flush()


def film_pending_file(home: Path, repo: Path, fd: Path) -> Path:
    """Exists while a film's out/ may be newer on the VM than here: from upstream's upload until out/ is back."""
    rel = fd.resolve().relative_to(repo.resolve()).as_posix()
    return home / "film-pending" / (rel.replace("/", "__") + ".json")


def read_pending(path: Path) -> dict:
    try:
        info = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        info = None
    return info if isinstance(info, dict) else {}


def on_windows() -> bool:
    return platform.system() == "Windows"


def shell_arg(text: str) -> str:
    """text as one argument when the user pastes a printed command into this computer's terminal.

    POSIX shells get shlex quoting. On Windows a plain name or path (word characters and . : \\ / -) stays bare;
    anything else goes in double quotes by the C runtime rules (backslashes before a quote doubled), which cmd and
    PowerShell both read literally for & | < > ^ ; ( ) , and spaces. Still not safe in both: % (cmd), $ and `
    (PowerShell), quote marks (including the curly ones PowerShell also takes as quotes), ! in a cmd with delayed
    expansion, and a backslash right before the closing quote, which newer PowerShell may pass on doubled. Commands that
    boot or keep a machine therefore refuse session names outside SAFE_SESSION; an older machine's name or a --home path
    with those characters may still need quoting by hand on Windows.
    """
    if re.fullmatch(r"[\w.-]+", text):
        return text
    if not on_windows():
        return shlex.quote(text)
    if re.fullmatch(r"[\w.:\\/-]+", text):
        return text
    out, slashes = [], 0
    for ch in text:
        if ch == "\\":
            slashes += 1
            continue
        out.append("\\" * (2 * slashes + 1) + ch if ch == '"' else "\\" * slashes + ch)
        slashes = 0
    return '"' + "".join(out) + "\\" * (2 * slashes) + '"'


HOME_OPTION = ""  # "--home DIR " while a colab command given --home runs: its printed next steps must read the same records


def colab_command(session: str, rest: str) -> str:
    """How to type a colab subcommand for this machine: one started with --name needs it on every later call."""
    head = "local_film_setup.py colab " + HOME_OPTION
    if session == "h3":
        return head + rest
    flag = f"--name={shell_arg(session)}" if session.startswith("-") else f"--name {shell_arg(session)}"  # upstream reads -x as an option
    return f"{head}{flag} {rest}"


def home_option(home: Path | None = None) -> str:
    """ "--home DIR " when this run reads a tool folder other than the default one, so a printed command reads it too."""
    if home is None:
        return HOME_OPTION
    return f"--home {shell_arg(str(home))} " if home != default_home() else ""


def install_for_colab(state: dict | None) -> str:
    """The install that gives this computer what colab needs, without turning a local install into the Colab tier."""
    state = state or {}
    if state.get("mode") in (None, "colab"):
        return tool_command("install", "--tier colab")
    return tool_command("install", f"--tier {state.get('selected_tier', 'auto')} --colab-cli") + reinstall_note(state)


def reinstall_note(state: dict) -> str:
    """What running install again does to an existing install, beyond adding what was asked for."""
    copy = str((state.get("upstream") or {}).get("path") or "")
    steps = ["先更新副本（git pull --ff-only，副本有本機改動時可能停下）" if copy and Path(copy).is_dir() else "重新下載副本"]
    if state.get("mode") == "colab" or state.get("colab_cli"):
        steps.append("順便更新 Colab CLI")
    redo = (["runtime 安裝紀錄（之後要再跑 record-runtime）"] if state.get("runtime_installed") else []) + \
           (["Groq 挑音的紀錄（tools 裡的檔不動，要讓 status 再顯示就重跑 groq-pick --enable）"] if state.get("groq_pick") else [])
    return "（重裝會" + "、".join(steps) + "；安裝狀態也會重寫" + (f"，{'、'.join(redo)}要重做" if redo else "") + "）"


def install_rerun(args: argparse.Namespace, mode: str) -> str:
    """The install command to run again: the same tier, --colab-cli and --home as this run."""
    rest = "--tier colab" if mode == "colab" else f"--tier {args.tier}" + (" --colab-cli" if getattr(args, "colab_cli", False) else "")
    return tool_command("install", rest, args.home)


def tool_command(sub: str, rest: str, home: Path | None = None) -> str:
    """Another subcommand of this script as a next step; --home right after the subcommand is where both parsers read it."""
    return f"local_film_setup.py {sub} {home_option(home)}{rest}".rstrip()


def pull_command(session: str, rel: str) -> str:
    return colab_command(session, f"pull {rel}")


def hybrid_sessions(machines: int) -> list[str]:
    """Session names hybrid_h3.py uses: COLAB_NAME (default h3) for the first machine, <name>_2 for the second."""
    name = os.environ.get("COLAB_NAME", "h3")
    return [name] + [f"{name}_{k}" for k in range(2, machines + 1)]


def hybrid_taken(cli: str, machines: int) -> tuple[list[str], list[str]]:
    """(already on, could not tell) for the hybrid sessions before the run: upstream neither uses nor stops one that is on.

    With COLAB_REUSE=1 or any HYBRID_KEEP value upstream reuses a running one instead, so none count as left alone.
    """
    if hybrid_reuses():
        return [], []
    print("[local-ai-short-film] 先查同名的雲端機器是不是已經開著（不花單元，每台最多約 1 分鐘）。", flush=True)
    taken, unknown = [], []
    for name in hybrid_sessions(machines):
        answer = colab_exec(cli, name, f"print({STATE_MARK!r} + 'ON')\n", STATE_MARK, tries=1, timeout=60)
        if answer is None:
            unknown.append(name)
        elif answer.startswith("ON"):
            taken.append(name)
    return taken, unknown


def hybrid_min() -> int | None:
    """Upstream's HYBRID_MIN (None when upstream's int() would fail): with fewer shared shots no Colab opens at all."""
    try:
        return int(os.environ.get("HYBRID_MIN", "8"))
    except ValueError:
        return None


def hybrid_env_error() -> str | None:
    """STOP reason when hybrid_h3.py could not read HYBRID_CHUNK or HYBRID_MIN (it calls int() on both first), or None."""
    for name in ("HYBRID_CHUNK", "HYBRID_MIN"):
        try:
            int(os.environ.get(name, "8"))
        except ValueError:
            return f"環境變數 {name} 要是整數（上游讀不懂時會直接結束），改好再跑"
    return None


def hybrid_share_ok() -> bool:
    """Upstream calls float() on HYBRID_CLOUD_SHARE, only when a Colab opens."""
    try:
        float(os.environ.get("HYBRID_CLOUD_SHARE", "0.5"))
    except ValueError:
        return False
    return True


def hybrid_shared_shots(repo: Path, shots: list[str]) -> int:
    """Shots upstream may send to Colab: a relay shot (its spec has first_clip) always runs locally, in order."""
    count = 0
    for tok in shots:
        try:
            relay = "first_clip" in json.loads((copy_relative(repo, tok) / "spec.json").read_text(encoding="utf-8"))
        except Exception:  # upstream's _relay treats anything unreadable as shared
            relay = False
        count += not relay
    return count


def hybrid_reuses() -> bool:
    """Upstream reuses a same-name machine that is already on (and the script does not look for one first)."""
    return os.environ.get("COLAB_REUSE") == "1" or bool(os.environ.get("HYBRID_KEEP"))


def hybrid_stop_steps(machines: int, taken: list[str] | tuple[str, ...] = (), interrupted: bool = False,
                      cloud: bool = True, unknown: list[str] | tuple[str, ...] | None = None) -> str:
    """How to be sure no machine this hybrid run opened is left on, without touching one that was on before it.

    Upstream stops a machine only once its queue loop has started. A same-name machine that is already on is skipped
    (neither used nor stopped) unless COLAB_REUSE=1 or HYBRID_KEEP has any value: then it is reused, and stopped at the
    end unless HYBRID_KEEP is 1.
    """
    if not cloud:
        return f"鏡頭（不含接力鏡）少於 {hybrid_min()} 支（HYBRID_MIN），上游全部在本機跑，不會開雲端機器"
    keep = os.environ.get("HYBRID_KEEP")
    if hybrid_reuses():
        if interrupted:
            before = "設了 COLAB_REUSE=1 或 HYBRID_KEEP 時，開跑前就開著的同名機器（如果有）會被上游沿用；那台若是別的工作還在用，先和使用者確認再關"
        else:
            before = ("設了 COLAB_REUSE=1 或 HYBRID_KEEP，上游會沿用已經開著的同名機器"
                      + ("，做完不關（那台若是別的工作還在用，會互相干擾）" if keep == "1"
                         else "，做完連它一起關掉（那台若是別的工作還在用，成果會跟著沒了）"))
    else:
        # unknown is None when no check ran (the cost gate); otherwise the names the check could not reach
        own = "（確定是自己留著的：要接著用就設 COLAB_REUSE=1 再跑，不用了再自己關）"
        parts = [f"{'、'.join(taken)} 開跑前就開著：上游不會用也不會關，那不是這次開的機器，不要關它{own}"] if taken else []
        if unknown is None or unknown:
            where = f"（{'、'.join(unknown)} 沒查到）" if unknown else ""
            parts.append(f"log 出現「同名 session 已經開著」的那台不是這次開的，上游沒用也沒關，不要關它{where}"
                         + ("" if taken else own))
        before = "；".join(parts)
    mine = [n for n in hybrid_sessions(machines) if n not in taken]
    if not mine:
        return (before + "；" if before else "") + "這次沒有開新的雲端機器，鏡頭全部在本機做"
    each = "（每台各關一次）" if len(mine) > 1 else ""
    stops = "、".join(colab_command(n, "stop") for n in mine)
    status = colab_command("h3", "status")
    tail = f"。{before}" if before else ""
    if interrupted:
        return f"中斷時上游不會關掉這次開的機器，要自己關{each}：{stops}，再用 {status} 確認{tail}"
    return (f"跑完一律用 {status} 確認：佇列做完上游會在背景關掉這次開的機器，"
            f"但設了 HYBRID_KEEP=1、中途中斷，或雲端開機安裝失敗時不會關，要自己關{each}：{stops}{tail}")


def gate_stop_hint(sub: str, session: str, machines: int = 1, cloud: bool = True) -> str:
    """What the cost gate says about shutting the machine down afterwards."""
    if sub == "hybrid":  # hybrid takes no --name: upstream names its machines from COLAB_NAME
        if not cloud:
            return hybrid_stop_steps(machines, cloud=False)
        if hybrid_reuses():
            return hybrid_stop_steps(machines)
        return "開跑前腳本會先查同名機器，開跑時再列出實際要關的機器；" + hybrid_stop_steps(machines)
    return f"閒置約 20 分鐘會被收回；用完一定 {colab_command(session, 'stop')}"


def film_pending_error(home: Path, repo: Path, fd: Path, session: str | None = None) -> str | None:
    """STOP reason for a new `film` while the last one's out/ (or another film's on the same machine) has not come back."""
    pending = film_pending_file(home, repo, fd)
    if not pending.is_file():
        folder = home / "film-pending"
        others = [read_pending(f) for f in sorted(folder.glob("*.json"))] if session and folder.is_dir() else []
        others = [str(i["film"]) for i in others if i.get("film") and str(i.get("session", "h3")) == session]
        if others:
            return (f"這台機器（session {session}）上的 {others[0]} 還沒把 out/ 拿回本機。雲端只有一份 film.log，現在開另一支片，"
                    f"之後拿回 {others[0]} 時會讀到這一支的紀錄。先執行 {pull_command(session, others[0])}")
        return None
    info = read_pending(pending)
    rel = fd.resolve().relative_to(repo.resolve()).as_posix()
    return (f"上一次 film（session {info.get('session', 'h3')}，{info.get('started', '時間不明')} 開始上傳）的 out/ 沒有同步回本機。"
            "重跑會用本機的舊檔蓋掉雲端剛做好的新檔，雲端若還在跑也會兩支一起跑。"
            f"先執行 {pull_command(str(info.get('session', 'h3')), rel)}，它會等雲端跑完再拿回來，雲端沒東西時直接放行")


def stop_pending_error(home: Path, session: str) -> str | None:
    """STOP reason for `local_film_setup.py colab stop` while a film on that machine has not brought out/ back, or None."""
    films = pending_films(home, session)
    if not films:
        batch = batch_pending_error(home, session)
        return (batch + "。stop 之後雲端那份就沒了；確定不要雲端的成果，把工具資料夾 batch-pending/ 裡對應的檔移到垃圾桶再 stop") if batch else None
    return (f"這台機器（session {session}）上還有片的 out/ 沒有同步回本機：{'、'.join(films)}。stop 之後雲端那份就沒了。"
            f"先執行 {pull_command(session, films[0])}（每支片各跑一次）；確定不要雲端的成果，把工具資料夾 film-pending/ 裡對應的檔移到垃圾桶再 stop")


def prepare_film_log(cli: str, session: str) -> str:
    """"ready" once the last run's film.log is moved aside, "running" while a film is still going, else "gone" or "unreachable".

    Upstream empties the log only when the new run starts, so after an upload that was cut short `local_film_setup.py colab pull` would
    otherwise read the last run's FILM_EXIT and report it as this one.
    """
    code = ("import os, subprocess\np = '/content/film.log'\n"
            f"alive = subprocess.run(['pgrep', '-f', {FILM_PROC!r}], capture_output=True).returncode == 0\n"
            "busy = alive and os.path.exists(p) and 'FILM_EXIT' not in open(p, errors='replace').read()\n"
            "if os.path.exists(p) and not busy:\n    os.replace(p, '/content/film.prev.log')\n"
            f"print({PREP_MARK!r} + ('RUNNING' if busy else 'READY'))\n")
    answer = colab_exec(cli, session, code, PREP_MARK)
    if answer is None:
        return "unreachable"
    if not answer:
        return "gone"
    return "running" if answer.startswith("RUNNING") else "ready"


def keep_awake() -> None:
    """macOS: no idle sleep while this process waits; its polling is what keeps the Colab machine from being reclaimed."""
    tool = shutil.which("caffeinate") if sys.platform == "darwin" else None
    if tool:
        subprocess.Popen([tool, "-i", "-w", str(os.getpid())], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def save_film_log(fd: Path | None, log: str | None) -> None:
    if log is not None and fd is not None and (fd / "out").is_dir():
        (fd / "out" / "film.log").write_text(log, encoding="utf-8")
        echo(f"[local-ai-short-film] 雲端完整輸出存在 {fd / 'out' / 'film.log'}\n")


def wait_for_film_end(cli: str, session: str, minutes: int = 120) -> tuple[str, str | None]:
    """("ended" | "dead" | "gone" | "none" | "timeout" | "unreachable", last log read).

    Asking every minute also keeps the machine from being reclaimed as idle. A read that fails is tried again until
    time runs out, so a passing network problem does not end the wait while the run is still going.
    """
    log, misses = None, 0
    for attempt in range(minutes):
        if attempt:
            time.sleep(60)
        state, current = read_film_log(cli, session)
        if state in ("gone", "none"):
            return state, log
        if state == "dead":
            return "dead", current
        if current is None:
            misses += 1
            if log is None and misses >= 5:
                return "unreachable", None  # never got an answer: the colab command itself is failing
            continue
        log = current
        if FILM_EXIT_LINE.search(log):
            return "ended", log
    return "timeout", log


def download_file(cli: str, session: str, remote: str, local: Path) -> bool:
    """`colab download` with retries; True once the file is here."""
    for attempt in range(3):
        if attempt:
            time.sleep(10)
        try:
            done = subprocess.run([cli, "download", "-s", session, remote, str(local)], capture_output=True,
                                  text=True, encoding="utf-8", errors="replace", timeout=3600, env=colab_env())
        except (OSError, subprocess.TimeoutExpired):
            continue
        if "Downloaded" in done.stdout + done.stderr and local.is_file():
            return True
    return False


def sync_film_out(cli: str, session: str, repo: Path, fd: Path) -> bool:
    """Bring the VM's out/ back the way upstream's film does at its end (zip on the VM, download, unpack). Nothing is uploaded."""
    root = "/content/repo/" + fd.resolve().relative_to(repo.resolve()).as_posix()
    code = ("import os, shutil\n"
            f"out = os.path.join({json.dumps(root)}, 'out')\nzipped = '/content/film_out.zip'\n"
            "if os.path.exists(zipped):\n    os.remove(zipped)\n"
            "if os.path.isdir(out):\n    shutil.make_archive(zipped[:-4], 'zip', out)\n"
            f"print({SYNC_MARK!r} + ('OK' if os.path.isfile(zipped) else 'NONE'))\n")
    if not (colab_exec(cli, session, code, SYNC_MARK) or "").startswith("OK"):
        return False
    with tempfile.TemporaryDirectory() as temporary:
        local = Path(temporary) / "film_out.zip"
        if not download_file(cli, session, "/content/film_out.zip", local):
            return False
        try:
            with zipfile.ZipFile(local) as archive:
                archive.extractall(fd / "out")
        except (OSError, zipfile.BadZipFile):
            return False
    return True


def judge_film(vm_exit: int, log: str | None, code: int) -> int:
    """Exit code once the stages have ended on the VM and out/ is back."""
    lines = (log or "").splitlines()
    if vm_exit != 0:
        tail = "\n".join(lines[-30:]) or "（抓不到雲端的 film.log，機器可能已被收回）"
        echo(f"STOP：雲端的階段失敗了（FILM_EXIT {vm_exit}），不要往下一段走。原因：\n{tail}\n")
        return 1
    if log is None:
        echo("STOP：抓不到雲端的 film.log，這一段的警告與沒拍出來的鏡無法確認。人工看過 out/ 每一鏡都在，再往下一段走。\n")
        return 1
    failed = [line for line in lines if FILM_SHOT_FAILURE.match(line)]
    if failed:
        echo("STOP：有鏡頭沒拍出來，不要往下一段走：\n" + "\n".join(failed) + "\n")
        return 1
    return code


def pull_film(cli: str, session: str, repo: Path, fd: Path, home: Path, minutes: int = 120, expect_run: bool = False) -> int:
    """Wait for the film on the VM to end, then bring out/ back.

    Running `film` again instead would upload the older local out/ files over the newer ones on the VM (upstream skips
    only files of the same size), so a paid retake such as a new clip.mp4 would be lost and then look up to date.
    """
    rel = fd.resolve().relative_to(repo.resolve()).as_posix()
    again = pull_command(session, rel)
    pending = film_pending_file(home, repo, fd)
    keep_awake()
    echo(f"[local-ai-short-film] 等雲端這一段結束（最久 {minutes} 分鐘，每分鐘看一次，機器開著照常扣單元），結束後把 out/ 拿回本機。\n"
         if minutes > 1 else "[local-ai-short-film] 再看一次雲端的狀態。\n")
    state, log = wait_for_film_end(cli, session, minutes)
    if state == "gone":
        save_film_log(fd, log)
        pending.unlink(missing_ok=True)
        echo("STOP：雲端機器已經不在（閒置約 20 分鐘會被收回），out/ 沒有同步回本機，這一段的成果沒了，本機 out/ 停在上一次同步。"
             "重跑 film 會重做這些，要再花運算單元，先告訴使用者。\n")
        return 1
    if state == "none":
        pending.unlink(missing_ok=True)
        if expect_run:
            echo("STOP：雲端沒有這一段的紀錄（/content/film.log）：上傳後解壓或開跑那一步沒成功（上游不一定印出原因），這段沒有做，"
                 f"out/ 沒有同步回本機。機器開著照常扣單元；先把情況告訴使用者，要重送再跑 film，不用就 {colab_command(session, 'stop')}。\n")
            return 1
        echo("[local-ai-short-film] 雲端機器上沒有 film 的紀錄（/content/film.log），沒有東西要拿回來。中間機器被收回或重開過的話，上一段沒拿回來的成果已經沒了，本機 out/ 停在上一次同步；可以再跑 film。\n")
        return 0
    if state == "dead":
        synced = sync_film_out(cli, session, repo, fd)
        save_film_log(fd, log)  # after the sync: the VM's out/ holds an older film.log
        if synced:
            pending.unlink(missing_ok=True)
        echo("STOP：雲端這一段中途停了：film.log 沒有結束標記，跑它的程式也不在了（多半是機器重啟或記憶體不夠）。"
             + ("已經做好的部分同步回 out/ 了；" if synced else f"out/ 沒有同步回本機，馬上再執行 {again}；")
             + "out/film.log 是停下前的輸出。停下當時正在拍的鏡可能留下寫到一半的 clip.mp4，上游重跑會當成已經拍好："
             f"先看 out/film.log 最後在做哪幾鏡，趁機器還開著用 {colab_command(session, f'forget {rel} out/h3/<鏡號>/clip.mp4')} "
             "清掉那幾鏡的 clip.mp4（<鏡號> 換成實際的鏡號，可以一次列好幾個）再重跑。"
             f"重跑這一段要再花單元，先告訴使用者；機器開著照常扣單元，不重跑就 {colab_command(session, 'stop')}"
             "（沒有人在查的話閒置約 20 分鐘也會被收回）。\n")
        return 1
    if state == "unreachable":
        echo(f"STOP：連不上雲端機器（colab 指令一直失敗），out/ 沒有同步回本機。先用 {colab_command(session, 'status')} 確認，再執行 {again}；不要重跑 film。\n")
        return 1
    if state == "timeout":
        save_film_log(fd, log)
        echo("STOP：雲端還沒結束（或一直連不上），out/ 沒有同步回本機。一段跑滿 2 小時多半是卡住了，機器開著照常扣單元"
             "（G4 每小時約 8.9 單元），out/film.log 是目前的進度。把已經花的時間告訴使用者，由使用者決定："
             f"繼續等就問使用者要等多久，馬上執行 {again} --wait <分鐘>（沒有人在等的話機器閒置約 20 分鐘就會被收回）；放棄就把工具資料夾 film-pending/ 裡這支片的紀錄移到垃圾桶，"
             f"再 {colab_command(session, 'stop')}，雲端的成果會跟著沒了。不要重跑 film，會用本機的舊檔蓋掉雲端的新檔。\n")
        return 1
    ended = int(FILM_EXIT_LINE.search(log).group(1))
    if not sync_film_out(cli, session, repo, fd):
        save_film_log(fd, log)
        echo(f"STOP：雲端已結束（FILM_EXIT {ended}），但下載失敗，out/ 沒有同步回本機。不要重跑 film；機器閒置約 20 分鐘會被收回，馬上再執行 {again}。\n")
        return 1
    pending.unlink(missing_ok=True)
    echo(f"[local-ai-short-film] out/ 已同步回 {fd / 'out'}。\n")
    save_film_log(fd, log)
    return judge_film(ended, log, 0)


def film_state(cli: str, session: str) -> tuple[str, dict]:
    """("ok" | "gone" | "unreachable", whether film.log exists and ended, whether upstream's shell runs, the film.zip time)."""
    code = ("import json, os, subprocess, time\n"
            f"alive = subprocess.run(['pgrep', '-f', {FILM_PROC!r}], capture_output=True).returncode == 0\n"
            "p, z = '/content/film.log', '/content/film.zip'\n"
            "text = open(p, errors='replace').read() if os.path.exists(p) else ''\n"
            "info = {'alive': alive, 'log': os.path.exists(p), 'exit': 'FILM_EXIT' in text,\n"
            "        'zip_mtime': os.path.getmtime(z) if os.path.exists(z) else 0, 'now': time.time()}\n"
            f"print({FILM_STATE_MARK!r} + json.dumps(info))\n")
    answer = colab_exec(cli, session, code, FILM_STATE_MARK)
    if answer is None:
        return "unreachable", {}
    if not answer:
        return "gone", {}
    try:
        info = json.loads(answer.splitlines()[0])
    except (ValueError, IndexError):
        return "unreachable", {}
    return ("ok", info) if isinstance(info, dict) else ("unreachable", {})


def film_watchdog(cli: str, session: str, epoch: float, proc, stop: threading.Event, watch: dict,
                  every: float = 300, missing_after: float = 600) -> None:
    """End upstream's two-hour wait when the run never started, died, or the machine is gone."""
    while not stop.wait(every):
        status, info = film_state(cli, session)
        if stop.is_set():
            return
        why = None
        if status == "gone":
            why = "gone"
        elif status == "ok" and info.get("log"):
            why = "dead" if not info.get("exit") and not info.get("alive") else None
        elif status == "ok":
            zipped = info.get("zip_mtime") or 0  # the zip appears once the upload is complete
            retry = watch.get("retry_at")
            quiet = retry is None or time.monotonic() - retry >= UPLOAD_QUIET
            if zipped >= epoch - 60 and (info.get("now") or 0) - zipped >= missing_after and quiet:
                why = "missing"
        if why:
            watch["why"] = why
            proc.terminate()
            return


VOICE_DIR = "out/voice/ming"
VOICE_SYNC_MARK = "VOICE_SYNC "


def push_voice_edits(cli: str, session: str, repo: Path, fd: Path) -> bool:
    """Make the VM's out/voice/ming match this computer's before upstream uploads the film.

    dj_align.py, dj_pause.py and rap-battle's dj_redo.py rewrite files in out/voice/ming here, often to the same length
    (a pause moved to another word keeps the line's length), and dj_redo.py moves recordings, candidates and pause
    originals aside. Upstream skips an out/ file whose size matches the VM's copy and later unpacks the VM's whole out/
    over ours. So a file anywhere under out/voice/ming (cand/ and cand_trunc/ included) whose VM copy differs, or that is
    no longer here, is removed from the VM first: a changed one is then uploaded, and one moved aside here does not come
    back. Right after a film's out/ came back both sides match, and an out/ that did not come back blocks the next film,
    so a difference here is a change made on this computer. A film with no out/voice/ming here is left alone.
    """
    folder = fd / VOICE_DIR
    if not folder.is_dir():
        return True
    try:
        local = {f"{VOICE_DIR}/{f.relative_to(folder).as_posix()}": hashlib.sha256(f.read_bytes()).hexdigest()
                 for f in sorted(folder.rglob("*")) if f.is_file()}
    except OSError as err:
        echo(f"STOP：讀不了這台的 {VOICE_DIR} 裡的檔（{err}），film 沒有開始。關掉開著它的程式再重跑同一個指令。\n")
        return False
    root = "/content/repo/" + fd.resolve().relative_to(repo.resolve()).as_posix()
    code = ("import hashlib, json, os\n"
            "def sha(p):\n    with open(p, 'rb') as f:\n        return hashlib.sha256(f.read()).hexdigest()\n"
            f"root = {json.dumps(root)}\nlocal = {json.dumps(local)}\nfolder = os.path.join(root, {json.dumps(VOICE_DIR)})\ngone = []\n"
            "for base, _, names in sorted(os.walk(folder)):\n"
            "    for name in sorted(names):\n"
            "        p = os.path.join(base, name)\n"
            f"        rel = {json.dumps(VOICE_DIR)} + '/' + os.path.relpath(p, folder).replace(os.sep, '/')\n"
            "        if rel not in local or sha(p) != local[rel]:\n"
            "            os.remove(p)\n"
            "            gone.append(rel)\n"
            f"print({VOICE_SYNC_MARK!r} + json.dumps(gone))\n")
    answer = colab_exec(cli, session, code, VOICE_SYNC_MARK)
    if answer is None:
        echo("STOP：連不上雲端機器，或雲端的比對程式出錯，沒辦法比對 DJ 口白與對齊檔，film 沒有開始（不比對的話，本機改過、長度又剛好一樣的檔不會上傳，"
             "跑完拿回來時還會被雲端的舊版蓋掉）。稍後重跑同一個指令。\n")
        return False
    if not answer:
        echo(f"STOP：雲端機器不在（還沒 start，或已被收回），沒辦法比對 DJ 口白與對齊檔，film 沒有開始。先用 {colab_command(session, 'status')} 確認。\n")
        return False
    try:
        gone = json.loads(answer.splitlines()[0])
        if not isinstance(gone, list):
            raise ValueError(answer)
    except (ValueError, IndexError):
        echo("STOP：雲端回的 DJ 口白與對齊檔比對結果看不懂，film 沒有開始。稍後重跑同一個指令。\n")
        return False
    if gone:
        echo("[local-ai-short-film] 本機改過或移走的 DJ 口白、候選與對齊檔，先刪掉雲端那份（改過的這次一定重新上傳，移走的不會再被拿回來）："
             f"{'、'.join(gone)}\n")
    return True


def run_film(cli: str, cmd: list[str], repo: Path, stdin, session: str, fd: Path | None, home: Path,
             watch_every: float = 300) -> int:
    """Run colab_h3.py film and report what really happened on the VM."""
    pending = film_pending_file(home, repo, fd) if fd is not None else None
    keep_awake()
    if fd is not None:
        state = prepare_film_log(cli, session)
        if state != "ready":
            echo({"running": f"STOP：雲端還有一段 film 沒跑完，不能再開一段。先用 {colab_command(session, 'pull <那支片的資料夾>')} 等它跑完、把 out/ 拿回來。\n",
                  "gone": f"STOP：雲端機器不在（還沒 start，或已被收回），film 沒有開始。先 {colab_command(session, 'status')} 確認，要開機先報價。\n",
                  "unreachable": f"STOP：連不上雲端機器，film 沒有開始。先用 {colab_command(session, 'status')} 確認再重跑。\n"}[state])
            return 2
        if (fd / "battle.json").is_file() and not push_voice_edits(cli, session, repo, fd):
            return 2
    proc = subprocess.Popen(cmd, cwd=str(repo), env=colab_env(), stdin=stdin, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace", bufsize=1)
    vm_exit, gave_up, upload_failed, timed_out, uploaded = None, False, False, False, None
    watch, stop, watcher = {"why": None}, threading.Event(), None
    for line in proc.stdout:
        echo(line)
        if line.startswith(UPLOAD_RETRY_LINE):
            watch["retry_at"] = time.monotonic()
        if line.startswith(FILM_UPLOAD_LINE) and uploaded is None:
            uploaded = time.monotonic()
            if fd is not None:
                watcher = threading.Thread(target=film_watchdog, args=(cli, session, time.time(), proc, stop, watch),
                                           kwargs={"every": watch_every}, daemon=True)
                watcher.start()
        if pending is not None and line.startswith(FILM_UPLOAD_LINE) and not pending.is_file():
            pending.parent.mkdir(parents=True, exist_ok=True)
            pending.write_text(json.dumps({"session": session, "film": fd.resolve().relative_to(repo.resolve()).as_posix(),
                                           "started": dt.datetime.now().strftime("%Y-%m-%d %H:%M")}, ensure_ascii=False), encoding="utf-8")
        upload_failed = upload_failed or FILM_UPLOAD_FAILED in line
        gave_up = gave_up or any(mark in line for mark in FILM_POLL_GAVE_UP)
        timed_out = timed_out or FILM_POLL_GAVE_UP[1] in line
        found = FILM_EXIT_LINE.search(line)
        if found:
            vm_exit = int(found.group(1))
    stop.set()
    if watcher is not None:
        watcher.join(timeout=10)
    code = proc.wait()
    if watch["why"] and fd is not None:
        echo({"gone": "[local-ai-short-film] 雲端機器已經不在，上游還在空等，已經結束它。\n",
              "dead": "[local-ai-short-film] 雲端這一段中途停了，上游還在空等，已經結束它。\n",
              "missing": "[local-ai-short-film] 上傳完成後 10 分鐘，雲端都沒有開跑這一段（解壓或開跑那一步沒成功，上游不會印原因），"
                         "上游還在空等，已經結束它。\n"}[watch["why"]])
        return pull_film(cli, session, repo, fd, home, minutes=1, expect_run=True)
    if code != 0 and fd is not None and (gave_up or vm_exit is not None):
        # The stages started but upstream stopped before out/ came back: it gave up watching, or the download failed.
        echo("[local-ai-short-film] 上游沒有把 out/ 帶回本機，雲端可能還在跑。\n")
        spent = int((time.monotonic() - uploaded) // 60) if uploaded is not None else 0
        return pull_film(cli, session, repo, fd, home, minutes=1 if timed_out else max(1, 120 - spent), expect_run=True)
    if vm_exit is None:
        # Stopped before the stages ended; upstream's own message is already on screen.
        if pending is not None and pending.is_file():
            if upload_failed:
                pending.unlink()
            else:
                again = pull_command(session, fd.resolve().relative_to(repo.resolve()).as_posix())
                echo(f"[local-ai-short-film] out/ 沒有同步回本機：雲端這一段可能已經開始。下一次 film 前先執行 {again}（腳本會擋），雲端沒東西時它會直接放行。\n")
        return code
    if code == 0 and pending is not None:
        pending.unlink(missing_ok=True)  # upstream brought out/ back itself
    log = fetch_film_log(cli, session)
    save_film_log(fd, log)
    return judge_film(vm_exit, log, code)


def local_film_dir(repo: Path, arg: str) -> tuple[Path | None, str | None]:
    """The film folder named on the command line, or a STOP reason."""
    fd = Path(arg).expanduser()
    fd = fd if fd.is_absolute() else repo / fd
    try:
        fd.resolve().relative_to(repo.resolve())
    except ValueError:
        return None, f"片資料夾要放在副本底下（例如 pipeline/<片名>）：{arg}"
    if not fd.is_dir():
        return None, f"找不到片資料夾 {arg}（路徑以副本根為準，例如 pipeline/<片名>）"
    why = film_path_error(repo, fd)
    return (None, why) if why else (fd, None)


def parse_wait(args: list[str]) -> tuple[list[str], int | None, str | None]:
    """(other arguments, minutes from --wait or None, STOP reason or None)."""
    args = list(args)
    for i, tok in enumerate(args):
        if tok == "--wait" or tok.startswith("--wait="):
            value = tok.split("=", 1)[1] if "=" in tok else (args[i + 1] if i + 1 < len(args) else "")
            if not value.isdecimal() or not 1 <= int(value) <= 240:
                return args, None, "--wait 要寫 1 到 240 的分鐘數，例如 --wait 30"
            del args[i:i + (1 if "=" in tok else 2)]
            return args, int(value), None
    return args, None, None


def wait_minutes(info: dict, wait: int | None, what: str) -> int:
    """Minutes left of the about-2-hour wait counted from info["started"] (the upload), or the user's --wait."""
    if wait:
        echo(f"[local-ai-short-film] 照使用者的決定再等最多 {wait} 分鐘（機器開著照常扣單元，G4 約 {wait * G4_UNITS_PER_HOUR / 60:.1f} 單元）。\n")
        return wait
    try:
        started = dt.datetime.strptime(str(info.get("started", "")), "%Y-%m-%d %H:%M")
    except ValueError:
        return 120
    spent = int((dt.datetime.now() - started).total_seconds() // 60)
    if spent >= 120:
        echo(f"[local-ai-short-film] {what}開始上傳已經超過 2 小時，只再看一次雲端；要繼續等，問使用者等多久，再加 --wait <分鐘>。\n")
    return min(120, max(1, 120 - spent))


def cmd_colab_pull(home: Path, repo: Path, rest: list[str], idx: int, cli: str) -> int:
    """Wait for the film on the VM to end and bring out/ back, without uploading anything or starting a machine."""
    args, wait, why = parse_wait(rest[idx + 1:])
    if why:
        print(f"STOP：{why}。")
        return 2
    if len(args) != 1:
        print("STOP：用法：local_film_setup.py colab pull <片資料夾> [--wait 分鐘]，例如 local_film_setup.py colab pull pipeline/<片名>。")
        return 2
    fd, why = local_film_dir(repo, args[0])
    if why:
        print(f"STOP：{why}。")
        return 2
    session = colab_session_name(rest, idx)
    pending = film_pending_file(home, repo, fd)
    if pending.is_file():
        recorded = str(read_pending(pending).get("session", session))
        if not any(tok == "--name" or tok.startswith("--name=") for tok in rest[:idx]):
            session = recorded
        elif recorded != session:
            print(f"STOP：這支片的中斷紀錄記的是 session {recorded}，這次指定的是 {session}；確認是哪一台機器再跑。")
            return 2
    return pull_film(cli, session, repo, fd, home, minutes=wait_minutes(read_pending(pending), wait, "這一段"))


def forget_targets(repo: Path, args: list[str]) -> tuple[Path | None, list[str], str | None]:
    """Film folder and file patterns for `local_film_setup.py colab forget`, or a STOP reason."""
    if len(args) < 2:
        return None, [], "用法：local_film_setup.py colab forget <片資料夾> <out/ 底下的檔案樣式…>，例如 local_film_setup.py colab forget pipeline/<片名> out/first/L06.png"
    fd, why = local_film_dir(repo, args[0])
    if why:
        return None, [], why
    for pattern in args[1:]:
        parts = pattern.split("/")
        if (parts[0] != "out" or len(parts) < 3 or any(part in ("", ".", "..") for part in parts)
                or set("\\?[]") & set(pattern)):
            return None, [], f"只能指定 out/ 底下子資料夾裡的檔案，萬用字元只收 *：{pattern}"
        if any("*" in part for part in parts[:-1]) or not parts[-1].replace("*", "") or "**" in pattern:
            return None, [], f"* 只能用在檔名，而且檔名要有固定的文字：{pattern}"
    return fd, args[1:], None


def cmd_colab_forget(home: Path, repo: Path, rest: list[str], idx: int, cli: str) -> int:
    """Delete chosen out/ files on the VM and set the local copies aside, so the next `film` makes them again."""
    fd, patterns, why = forget_targets(repo, rest[idx + 1:])
    if why:
        print(f"STOP：{why}。")
        return 2
    local_files = sorted({f for pattern in patterns for f in fd.glob(pattern) if f.is_file()})
    root = "/content/repo/" + fd.resolve().relative_to(repo.resolve()).as_posix()
    code = ("import glob, json, os, subprocess\n"
            "log = '/content/film.log'\n"
            f"alive = subprocess.run(['pgrep', '-f', {FILM_PROC!r}], capture_output=True).returncode == 0\n"
            "running = alive and os.path.exists(log) and 'FILM_EXIT' not in open(log, errors='replace').read()\n"
            f"root = {json.dumps(root)}\npatterns = {json.dumps(patterns)}\n"
            "gone = [] if running else sorted({f for p in patterns for f in glob.glob(os.path.join(glob.escape(root), p)) if os.path.isfile(f)})\n"
            "for f in gone:\n    os.remove(f)\n"
            f"print({FORGOT_MARK!r} + ('RUNNING' if running else json.dumps([os.path.relpath(f, root) for f in gone])))\n")
    session = colab_session_name(rest, idx)
    answer = colab_exec(cli, session, code, FORGOT_MARK)
    if answer is None:
        print(f"STOP：連不上雲端機器，本機的檔沒有動。稍後重試，或確認機器還開著（{colab_command(session, 'status')}）。")
        return 2
    if answer.startswith("RUNNING"):
        print("STOP：雲端還有一段 film 在跑，forget 會刪到它可能正在用的檔，雲端和本機的檔都沒有動。"
              f"等它跑完、用 {colab_command(session, 'pull <那支片的資料夾>')} 拿回來後再 forget。")
        return 2
    print(f"[local-ai-short-film] 雲端找不到 session {session} 的機器，只處理本機的檔。機器已被收回就沒關係；"
          "開機時用了 --name 的話，這次也要帶同一個 --name 再跑一次，雲端的舊檔才會刪掉。" if answer == ""
          else f"[local-ai-short-film] 雲端刪除：{answer.splitlines()[0]}")
    keep = home / "forgotten" / fd.name / dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    moved = 0
    for local in local_files:
        target = keep / local.relative_to(fd)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(local), str(target))
        moved += 1
    print(f"[local-ai-short-film] 本機移走 {moved} 個檔" + (f"到 {keep}（要救回就搬回原位）。" if moved else "。"))
    return 0


def vm_setup_state(cli: str, session: str) -> tuple[str, dict]:
    """("ok" | "gone" | "unreachable", what is running or finished on the VM), read in one call."""
    code = ("import json, os, subprocess\n"
            "def busy(p):\n    return subprocess.run(['pgrep', '-f', p], capture_output=True).returncode == 0\n"
            "def read(p):\n    return open(p, errors='replace').read() if os.path.exists(p) else ''\n"
            f"scripts = {json.dumps(SETUP_SCRIPTS)}\n"
            "alive = {k: busy(s) for k, (s, log, end) in scripts.items()}\n"
            f"film_alive = busy({FILM_PROC!r})\n"
            "logs = {k: read(log) if log else '' for k, (s, log, end) in scripts.items()}  # once, after the processes\n"
            "full, film = logs['full'], read('/content/film.log')\n"
            "fails = [l for l in full.splitlines() if 'FAILED' in l][-10:]\n"
            "info = {k + '_busy': alive[k] and not (end and end in logs[k]) for k, (s, log, end) in scripts.items()}\n"
            "info.update(film_busy=bool(film) and 'FILM_EXIT' not in film and film_alive, full_done='FULL_DONE' in full,\n"
            "            full_started=bool(full), full_mtime=os.path.getmtime(scripts['full'][1]) if full else 0,\n"
            "            setup_done='SETUP_DONE' in logs['h3'], fails=fails,\n"
            f"            fails_ok=bool(fails) and read({FAILS_OK_FILE!r}) == chr(10).join(fails),\n"
            "            smoke_tail=logs['smoke'][-3000:])\n"
            f"print({STATE_MARK!r} + json.dumps(info))\n")
    answer = colab_exec(cli, session, code, STATE_MARK)
    if answer is None:
        return "unreachable", {}
    if not answer:
        return "gone", {}
    try:
        info = json.loads(answer.splitlines()[0])
    except (ValueError, IndexError):
        return "unreachable", {}
    return ("ok", info) if isinstance(info, dict) else ("unreachable", {})


def wait_for_jobs(cli: str, session: str, jobs: tuple[str, ...], minutes: int = 60) -> tuple[str, dict]:
    """Wait until none of `jobs` runs on the VM: ("ok" | "gone" | "unreachable" | "timeout", last state read)."""
    info, misses = {}, 0
    for attempt in range(minutes):
        if attempt:
            time.sleep(60)
        status, current = vm_setup_state(cli, session)
        if status == "gone":
            return "gone", info
        if status == "unreachable":
            misses += 1
            if misses >= 5:
                return "unreachable", info
            continue
        info, misses = current, 0
        if not any(info.get(f"{job}_busy") for job in jobs):
            return "ok", info
    return "timeout", info


def smoke_lines(tail: str) -> str:
    return "\n".join(line for line in tail.splitlines() if re.match(r"(OK|FAIL) |ALL OK|FAILED:", line))


def smoke_passed(tail: str) -> bool:
    return "ALL OK" in tail and "FAILED:" not in tail


def fetch_smoke_out(cli: str, session: str, repo: Path) -> bool:
    """What upstream's smoke does at its end: zip setup/smoke_out on the VM and unpack it into setup/smoke_out_colab/."""
    code = ("import os, shutil\nd = '/content/repo/setup'\nz = os.path.join(d, 'smoke_out.zip')\n"
            "if os.path.exists(z):\n    os.remove(z)\n"
            "if os.path.isdir(os.path.join(d, 'smoke_out')):\n    shutil.make_archive(z[:-4], 'zip', os.path.join(d, 'smoke_out'))\n"
            f"print({SMOKE_MARK!r} + ('OK' if os.path.isfile(z) else 'NONE'))\n")
    if not (colab_exec(cli, session, code, SMOKE_MARK) or "").startswith("OK"):
        return False
    dest = repo / "setup" / "smoke_out_colab"
    dest.mkdir(parents=True, exist_ok=True)
    if not download_file(cli, session, "/content/repo/setup/smoke_out.zip", dest / "smoke_out.zip"):
        return False
    try:
        with zipfile.ZipFile(dest / "smoke_out.zip") as archive:
            archive.extractall(dest)
    except (OSError, zipfile.BadZipFile):
        return False
    return True


def wait_stop_message(status: str, what: str, sub: str, session: str = "h3") -> str:
    return {"gone": f"STOP：雲端機器已經不在（閒置約 20 分鐘會被收回），{sub} 沒有開始。要再開機先報價、取得同意。\n",
            "unreachable": f"STOP：等{what}時一直連不上雲端，{sub} 沒有開始。先用 {colab_command(session, 'status')} 確認再重跑。\n",
            "timeout": f"STOP：等了 60 分鐘，雲端的{what}還在跑，多半是卡住了，機器開著照常扣單元。{sub} 沒有開始；"
                       f"把已花的時間告訴使用者，由使用者決定再等（重跑同一個指令）或 {colab_command(session, 'stop')}。\n"}[status]


def install_fail_message(fails: list[str], blocked: str, session: str = "h3") -> str:
    return ("STOP：這台的完整安裝有步驟失敗：\n" + "\n".join(fails) + "\n"
            f"上游的安裝腳本不論成敗最後都把機器標成裝好，重跑 start 只會沿用這個環境，不會補裝。{blocked}由使用者決定："
            f"先 {colab_command(session, 'stop')} 再 {colab_command(session, 'start')}（新機器整套重裝，再付一次開機與安裝的單元，先報價）；"
            f"或確認失敗的部分這次用不到（例如用 Suno 時的 YuE2），下一個子指令（例如重跑這一個）同一行加 {ACCEPT_FAILS}，這台之後就不再擋。\n")


def setup_guard(cli: str, session: str, sub: str, repo: Path, accept_fails: bool) -> int | None:
    """Exit code when `sub` must not be handed to upstream now, or None to go on.

    Upstream starts its install or smoke on the VM again without looking whether an interrupted earlier run is still
    going, and install_full.sh marks the machine installed even when a step failed, so a later start reuses it as is.
    """
    status, info = vm_setup_state(cli, session)
    if status == "unreachable":
        echo(f"STOP：連不上雲端機器（colab 指令一直失敗），{sub} 沒有開始，免得雲端還在跑的安裝或 smoke 被重複啟動。"
             f"先用 {colab_command(session, 'status')} 確認再重跑。\n")
        return 2
    if status == "gone":
        if sub == "smoke":  # upstream would keep asking a machine that is not there for two hours
            echo(f"STOP：雲端機器不在（還沒 start，或已被收回），smoke 沒有開始。要開機先報價，取得同意後 {colab_command(session, 'start --yes')}。\n")
            return 2
        return None  # start, full-setup and batch boot a new machine; film stops in run_film
    if info.get("batch_busy"):
        echo(f"STOP：雲端還有一批 batch 在跑，{sub} 會和它搶同一組 ComfyUI（重裝還會把它關掉），這次沒有開始。"
             f"等它跑完再做；是這個工具送出的批次，就用 {batch_pull_command(session)} 等它跑完、把成果拿回來。\n")
        return 2
    if info.get("film_busy") and sub != "film":  # run_film reports a running film itself
        echo(f"STOP：雲端還有一段 film 在跑，{sub} 會和它搶同一組 ComfyUI，這次沒有開始。"
             f"先用 {colab_command(session, 'pull <那支片的資料夾>')} 等它跑完、把 out/ 拿回來。\n")
        return 2
    if info.get("full_busy") or info.get("h3_busy"):
        keep_awake()
        echo(f"[local-ai-short-film] 雲端上一次的安裝還在跑（多半是前一次 start 被中斷），不再起第二份，等它跑完再接著 {sub}"
             "（最多 60 分鐘，每分鐘看一次，機器開著照常扣單元）。\n")
        status, info = wait_for_jobs(cli, session, ("full", "h3"))
        if status != "ok":
            echo(wait_stop_message(status, "安裝", sub, session))
            return 1
        if sub in ("start", "full-setup") and info.get("full_started") and not info.get("full_done"):
            echo(f"STOP：等的時候，雲端的完整安裝停了，沒有跑完。{sub} 沒有開始：再跑會整套重裝（約 10.5 分鐘、約 1.5 單元），"
                 "先把花費告訴使用者，取得同意後再跑同一個指令。\n")
            return 1
    if info.get("full_started") and not info.get("full_done") and sub in ("smoke", "film"):
        echo(f"STOP：雲端的完整安裝沒有跑完（中途停了，紀錄裡沒有 FULL_DONE），{sub} 沒有開始。"
             f"重跑 {colab_command(session, 'start --yes')} 會整套重裝（約 10.5 分鐘、約 1.5 單元，先報價）。\n")
        return 1
    # only an install that ran to the end is marked installed; one that died midway is installed again by upstream
    fails = [str(line) for line in info.get("fails", [])] if info.get("full_done") else []
    if fails and not info.get("fails_ok"):
        if not accept_fails:
            echo(install_fail_message(fails, f"{sub} 沒有開始。", session))
            return 1
        written = colab_exec(cli, session, f"open({FAILS_OK_FILE!r}, 'w').write({json.dumps(chr(10).join(fails))})\n"
                                           f"print({STATE_MARK!r} + 'OK')\n", STATE_MARK)
        if not (written or "").startswith("OK"):
            echo(f"STOP：連不上雲端機器，沒記下使用者的確認，{sub} 沒有開始。稍後重跑同一個指令。\n")
            return 2
        echo("[local-ai-short-film] 使用者確認下面這些安裝失敗這次用不到，這台之後不再為它們停下：\n" + "\n".join(fails) + "\n")
    if info.get("full_done") and not info.get("setup_done"):
        # upstream's start writes this right after a full install; an interrupted start never got there, and batch looks for it
        colab_exec(cli, session, f"open('/content/setup_h3.log', 'a').write('SETUP_DONE\\n')\nprint({STATE_MARK!r} + 'OK')\n", STATE_MARK)
    if info.get("smoke_busy") and sub not in ("start", "full-setup"):
        keep_awake()
        echo("[local-ai-short-film] 雲端上一次的 smoke 還在跑（多半是前一次被中斷），不再起第二份，先等它跑完"
             "（最多 60 分鐘，機器開著照常扣單元）。\n")
        status, info = wait_for_jobs(cli, session, ("smoke",))
        if status != "ok":
            echo(wait_stop_message(status, " smoke ", sub, session))
            return 1
        tail = str(info.get("smoke_tail", ""))
        echo(smoke_lines(tail) + "\n")
        if not smoke_passed(tail):
            where = (f"完整結果下載到 {repo / 'setup' / 'smoke_out_colab'}。" if sub == "smoke" and fetch_smoke_out(cli, session, repo)
                     else "")
            echo(f"STOP：先前那次 smoke 沒有全部 OK（上面是它的結果），{sub} 沒有執行。{where}照結果處理後再跑。\n")
            return 1
        if sub == "smoke":
            if fetch_smoke_out(cli, session, repo):
                echo(f"[local-ai-short-film] 先前那次 smoke 已經跑完、全部 OK，結果下載到 {repo / 'setup' / 'smoke_out_colab'}，不再重跑。\n")
                return 0
            echo("STOP：先前那次 smoke 全部 OK，但結果下載失敗。機器閒置約 20 分鐘會被收回；"
                 "要結果就再跑一次 smoke（會整個重跑，約 13 分鐘、約 2 單元，先問使用者）。\n")
            return 1
        echo(f"[local-ai-short-film] 先前那次 smoke 全部 OK，接著跑 {sub}。\n")
    return None


def wants_flag(args: list[str], flag: str, shortest: int) -> bool:
    """Whether upstream's argparse reads `flag` here; it also takes unique abbreviations at least `shortest` long."""
    return any(len(tok.split("=", 1)[0]) >= shortest and flag.startswith(tok.split("=", 1)[0]) for tok in args if tok.startswith("--"))


def wants_h3_only(args: list[str]) -> bool:
    """--h3 and longer prefixes mean --h3-only; --h is ambiguous with --help and refused by upstream."""
    return wants_flag(args, "--h3-only", 4)


def post_setup_check(cli: str, session: str, h3_only: bool, code: int) -> int:
    """After upstream's start or full-setup: the real next step when the install did not end cleanly."""
    if h3_only:
        if code != 0:
            echo("[local-ai-short-film] 只裝 H3 時，上游的安裝程式遇到失敗就結束了，背景可能還有模型在下載。"
                 f"重跑 start --h3-only 會再付一次安裝費，而且可能跳過裝失敗的那一步；可靠的做法是 {colab_command(session, 'stop')} "
                 f"再 {colab_command(session, 'start --h3-only')}（新機器重裝，先報價）。失敗的不是安裝（例如開機被拒），就照上面上游的訊息處理。\n")
        return code
    status, info = vm_setup_state(cli, session)
    if status != "ok":
        return code
    if info.get("full_busy"):
        echo("[local-ai-short-film] 上游已經不等了（多半是看到第一個 FAILED），但雲端的完整安裝還在背景跑。不要 stop：直接重跑同一個指令，"
             "腳本會先等它跑完、再列出失敗的步驟讓使用者決定；安裝在等待中正常跑完就不會重裝，報價時照實說這一步只會等。\n")
        return code or 1
    if info.get("full_started") and not info.get("full_done"):
        echo("[local-ai-short-film] 雲端的完整安裝中途停了（跑它的程式不在，紀錄裡沒有 FULL_DONE）。重跑 start 會整套重裝"
             "（約 10.5 分鐘、約 1.5 單元）：先把花費告訴使用者，取得同意再加 --yes 重跑。\n")
        return code or 1
    fails = [str(line) for line in info.get("fails", [])] if info.get("full_done") else []
    if fails and not info.get("fails_ok"):
        echo(install_fail_message(fails, "之後的 smoke、batch、film 都會先停下。", session))
        return 1
    return code


def setup_watchdog(cli: str, session: str, epoch: float, proc, stop: threading.Event, watch: dict, every: float = 300) -> None:
    """Upstream's start waits two hours for FULL_DONE even when install_full.sh is gone; end it when the install died."""
    seen = False
    while not stop.wait(every):
        status, info = vm_setup_state(cli, session)
        if stop.is_set():
            return
        if status == "ok":
            seen = True
            this_run = (info.get("full_mtime") or 0) >= epoch - 60  # a log left by an earlier try is not this run's
            if not (this_run and info.get("full_started") and not info.get("full_busy") and not info.get("full_done")):
                continue
            why = "dead"
        elif status == "gone" and seen:
            why = "gone"
        else:
            continue
        watch["why"] = why
        proc.terminate()
        return


def run_setup(cli: str, cmd: list[str], repo: Path, stdin, session: str, watch_every: float = 300) -> int:
    """Run upstream's full install (start or full-setup) with a watch on the VM; the output goes straight to the screen."""
    proc = subprocess.Popen(cmd, cwd=str(repo), env=colab_env(), stdin=stdin)
    watch, stop = {"why": None}, threading.Event()
    watcher = threading.Thread(target=setup_watchdog, args=(cli, session, time.time(), proc, stop, watch),
                               kwargs={"every": watch_every}, daemon=True)
    watcher.start()
    code = proc.wait()
    stop.set()
    watcher.join(timeout=10)
    if watch["why"] == "gone":
        echo("STOP：雲端機器已經不在（閒置約 20 分鐘會被收回），安裝沒有完成。要再開機先報價、取得同意。\n")
        return 1
    if watch["why"] == "dead":
        echo("[local-ai-short-film] 雲端的完整安裝停了，上游還在空等，已經結束它。\n")
        return 1
    return code


def pending_films(home: Path, session: str) -> list[str]:
    """Film folders whose out/ has not come back from that machine yet."""
    folder = home / "film-pending"
    infos = [{**read_pending(f), "file": f.name} for f in sorted(folder.glob("*.json"))] if folder.is_dir() else []
    return [str(i.get("film", i["file"])) for i in infos if str(i.get("session", "h3")) == session]


def stop_after_film_error(home: Path, session: str) -> str | None:
    """STOP reason for `batch --stop-after` while a film on that machine has not brought out/ back, or None."""
    films = pending_films(home, session)
    if not films:
        return None
    return (f"這批加了 --stop-after，但這台機器（session {session}）上還有片的 out/ 沒拿回本機：{'、'.join(films)}。"
            f"這批拍完會關機，那支片的成果就跟著沒了。先執行 {pull_command(session, films[0])}（每支片各跑一次），或拿掉 --stop-after 再送這批")


def batch_pending_file(home: Path, session: str) -> Path:
    """Exists from the upload of a `colab batch` until its outputs are back next to each spec."""
    return home / "batch-pending" / (re.sub(r"[^\w.-]", "_", session) + ".json")


def batch_pull_command(session: str) -> str:
    return colab_command(session, "batch-pull")


def batch_pending_error(home: Path, session: str) -> str | None:
    """STOP reason while the last batch on that machine has not brought its outputs back, or None."""
    pending = batch_pending_file(home, session)
    if not pending.is_file():
        return None
    info = read_pending(pending)
    count = len(info["jobs"]) if isinstance(info.get("jobs"), dict) else "?"
    return (f"上一批 batch（session {session}，{info.get('started', '時間不明')} 送出，{count} 鏡）的成果還沒拿回本機。"
            "重跑會用新的批次名稱整批重拍，雲端還在跑時兩批會搶同一組 ComfyUI。"
            f"先執行 {batch_pull_command(session)}，它會等雲端跑完，再把成果放回各 spec 旁邊")


def batch_watchdog(cli: str, session: str, after: str, ids: list[str], proc, stop: threading.Event, watch: dict,
                   every: float = 300, missing_after: float = 600, limit: float = 7200) -> None:
    """Upstream's batch waits for DONE with no limit; end it when the batch never showed up, stopped, or ran too long."""
    started = time.monotonic()
    while not stop.wait(every):
        status, info = batch_state(cli, session, after, ids)
        if stop.is_set() or watch.get("done"):
            return  # upstream already brought the outputs back (with --stop-after it also stops the machine)
        elapsed = time.monotonic() - started
        why = None
        if status == "gone":
            why = "gone"
        elif status == "ok" and not info.get("batch"):
            # the zip appears once an upload is complete; after a retry line upstream may be sending it again
            age, retry = info.get("uploaded_age"), watch.get("retry_at")
            quiet = retry is None or time.monotonic() - retry >= UPLOAD_QUIET
            why = "missing" if isinstance(age, (int, float)) and age >= missing_after and quiet else None
        elif status == "ok" and not info.get("running") and not info.get("done"):
            why = "dead"
        if why is None and elapsed >= limit and not info.get("done"):
            why = "timeout"
        if why:
            watch["why"] = why
            proc.terminate()
            return


def run_batch(cli: str, cmd: list[str], repo: Path, stdin, session: str, jobs: dict[str, str], home: Path,
              watch_every: float = 300, stop_after: bool = False) -> int:
    """Run colab_h3.py batch, keeping a record from the upload until the outputs are back so they can still be fetched."""
    pending = batch_pending_file(home, session)
    after = dt.datetime.now().strftime("b%Y%m%d_%H%M%S")  # upstream names the batch after the local time, a moment later
    keep_awake()
    proc = subprocess.Popen(cmd, cwd=str(repo), env=colab_env(), stdin=stdin, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace", bufsize=1)
    done, upload_failed, gone, misses = False, False, False, 0
    watch, stop, watcher = {"why": None}, threading.Event(), None
    for line in proc.stdout:
        echo(line)
        if line.startswith(UPLOAD_RETRY_LINE):
            watch["retry_at"] = time.monotonic()
        if line.startswith(BATCH_POLL_MISS):
            misses += 1
        elif BATCH_JOB_LINE.match(line) or line.startswith("[batch] "):
            misses = 0  # real progress; other lines can be the rest of the CLI's answer that the miss line began
        if BATCH_UPLOAD_LINE.match(line) and not pending.is_file():
            pending.parent.mkdir(parents=True, exist_ok=True)
            pending.write_text(json.dumps({"session": session, "after": after, "jobs": jobs, "epoch": time.time(), "stop_after": stop_after,
                                           "started": dt.datetime.now().strftime("%Y-%m-%d %H:%M")}, ensure_ascii=False), encoding="utf-8")
            watcher = threading.Thread(target=batch_watchdog, args=(cli, session, after, list(jobs), proc, stop, watch),
                                       kwargs={"every": watch_every}, daemon=True)
            watcher.start()
        if line.startswith(BATCH_DONE_LINE):
            done = watch["done"] = True
        upload_failed = upload_failed or FILM_UPLOAD_FAILED in line
        # upstream asks every 15 seconds with no time limit and shows only the end of the CLI's answer
        if misses and (SESSION_GONE.search(line) or (line.startswith(BATCH_POLL_MISS) and misses % 20 == 0
                                                     and vm_setup_state(cli, session)[0] == "gone")):
            gone = True
            proc.terminate()
            break
    stop.set()
    if watcher is not None:
        watcher.join(timeout=10)
    code = proc.wait()
    if done:
        pending.unlink(missing_ok=True)  # upstream put every output back itself
        return code if code >= 0 else 0  # ended by the watch only after the outputs were already back
    gone = gone or watch["why"] == "gone"
    if watch["why"] == "missing":
        pending.unlink(missing_ok=True)
        echo("STOP：上傳完成後 10 分鐘，雲端都沒有解開這一批（解壓或開跑那一步沒成功，上游不會印原因），這批沒有開始拍。"
             f"機器開著照常扣單元；重送前先把情況告訴使用者，不用就 {colab_command(session, 'stop')}。\n")
        return 1
    if watch["why"] in ("dead", "timeout"):
        echo(("STOP：雲端的批次程式停了，沒有跑完。成果還沒拿回本機，" if watch["why"] == "dead" else
              "STOP：這批從上傳算起跑了 2 小時還沒完，多半是卡住了，機器開著照常扣單元。成果還沒拿回本機，")
             + f"馬上執行 {batch_pull_command(session)}，沒有人在查的話機器閒置約 20 分鐘就會被收回。"
             + ("它會拿回已經拍好的鏡。" if watch["why"] == "dead" else
                "雲端還在跑時它會等到時間到，再先把已經拍好的鏡拿回來；要等多久先問使用者（--wait <分鐘>）。")
             + "不要重跑 batch。\n")
        return 1
    if gone:
        pending.unlink(missing_ok=True)
        echo("STOP：雲端機器已經不在（閒置約 20 分鐘會被收回），這批還沒拿回來的成果沒了。重拍要再開機、再花單元，先告訴使用者。\n")
        return 1
    if pending.is_file():
        if upload_failed:
            pending.unlink()
            return code
        echo("STOP：這批的成果還沒拿回本機，雲端可能還在拍。不要重跑 batch（會用新的批次名稱整批重拍，兩批還會搶同一組 ComfyUI）；"
             f"馬上執行 {batch_pull_command(session)}，它只等和下載，不上傳也不開機。機器閒置約 20 分鐘會被收回。\n")
        return code or 1
    return code


def batch_state(cli: str, session: str, after: str, ids: list[str]) -> tuple[str, dict]:
    """("ok" | "gone" | "unreachable", info): the newest batch with exactly these jobs (name, running, done), the VM's boot time,
    whether /content/jobs exists, and how long ago the batch's zip appeared (the CLI writes it once the upload is complete)."""
    code = ("import glob, json, os, subprocess\n"
            f"after, ids, found = {json.dumps(after)}, {json.dumps(sorted(ids))}, None\n"
            "for f in sorted(glob.glob('/content/jobs/b*/jobs.json')):\n"
            "    name = os.path.basename(os.path.dirname(f))\n"
            "    try:\n        mine = sorted(j['id'] for j in json.load(open(f, encoding='utf-8')))\n"
            "    except Exception:\n        continue\n"
            "    if name >= after and mine == ids:\n        found = name\n"
            "import time\n"
            "info = {'batch': found, 'boot': time.time() - float(open('/proc/uptime').read().split()[0]),\n"
            "        'jobs_dir': os.path.isdir('/content/jobs')}\n"
            "zips = [z for z in glob.glob('/content/jobs/b*.zip') if not z.endswith(('_out.zip', '_pull.zip'))\n"
            "        and os.path.basename(z)[:-4] >= after]\n"
            "if zips:\n    info['uploaded_age'] = time.time() - max(os.path.getmtime(z) for z in zips)\n"
            "if found:\n"
            "    running = subprocess.run(['pgrep', '-f', 'run_batch.py ' + found], capture_output=True).returncode == 0\n"
            "    p = '/content/jobs/' + found + '/progress.jsonl'\n"
            "    prog = open(p, errors='replace').read() if os.path.exists(p) else ''  # read after: DONE is written before it ends\n"
            "    info.update(running=running, done='\"event\": \"DONE\"' in prog)\n"
            f"print({BATCH_MARK!r} + json.dumps(info))\n")
    answer = colab_exec(cli, session, code, BATCH_MARK)
    if answer is None:
        return "unreachable", {}
    if not answer:
        return "gone", {}
    try:
        info = json.loads(answer.splitlines()[0])
    except (ValueError, IndexError):
        return "unreachable", {}
    return ("ok", info) if isinstance(info, dict) else ("unreachable", {})


def fetch_batch_out(cli: str, session: str, batch: str, jobs: dict[str, str]) -> tuple[list[str], dict] | None:
    """Zip every job's out/ on the VM, download it and put each file next to its spec.

    Only jobs upstream has logged as finished (progress.jsonl) are taken, so this also works while the batch still runs
    and never copies a clip that is being written. Returns the ids that came out right and the error text of the failed ones.
    """
    code = ("import json, os, zipfile\n"
            f"d, ids = '/content/jobs/' + {json.dumps(batch)}, {json.dumps(sorted(jobs))}\n"
            "made, errs, finished = set(), {}, set()\n"
            "p = d + '/progress.jsonl'\n"
            "for l in (open(p, errors='replace').read().splitlines() if os.path.exists(p) else []):\n"
            "    try:\n        e = json.loads(l)\n    except ValueError:\n        continue\n"
            "    if e.get('event') == 'job':\n"
            "        finished.add(e.get('id'))\n"
            "        if e.get('ok'):\n            made.add(e.get('id'))\n"
            "        else:\n            errs[e.get('id')] = str(e.get('err', ''))[-300:]\n"
            "made = sorted(made)\n"
            "with zipfile.ZipFile(d + '_pull.zip', 'w', zipfile.ZIP_STORED) as z:\n"
            "    for i in ids:\n"
            "        out = os.path.join(d, i, 'out')\n"
            "        if i not in finished:\n            continue\n"
            "        for r, _, fs in os.walk(out):\n"
            "            for f in fs:\n"
            "                z.write(os.path.join(r, f), i + '/' + os.path.relpath(os.path.join(r, f), out).replace(os.sep, '/'))\n"
            f"print({BATCH_MARK!r} + json.dumps({{'made': made, 'errs': errs}}))\n")
    answer = colab_exec(cli, session, code, BATCH_MARK)
    try:
        found = json.loads(answer.splitlines()[0]) if answer else None
    except (ValueError, IndexError):
        found = None
    if not isinstance(found, dict) or not isinstance(found.get("made"), list):
        return None
    made, errs = found["made"], found.get("errs") if isinstance(found.get("errs"), dict) else {}
    with tempfile.TemporaryDirectory() as temporary:
        local = Path(temporary) / "batch_pull.zip"
        if not download_file(cli, session, f"/content/jobs/{batch}_pull.zip", local):
            return None
        try:
            with zipfile.ZipFile(local) as archive:
                for member in archive.namelist():
                    jid, _, rel = member.partition("/")
                    if jid not in jobs or not rel or any(part in ("", ".", "..") for part in rel.split("/")):
                        continue
                    target = Path(jobs[jid]) / rel
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(archive.read(member))
        except (OSError, zipfile.BadZipFile):
            return None
    return [str(i) for i in made], {str(k): str(v) for k, v in errs.items()}


def cmd_colab_batch_pull(home: Path, rest: list[str], idx: int, cli: str) -> int:
    """Wait for the recorded batch on the VM to end and put its outputs next to each spec, without uploading or booting."""
    args, wait, why = parse_wait(rest[idx + 1:])
    if why or args:
        print(f"STOP：{why or '用法：local_film_setup.py colab [--name 名稱] batch-pull [--wait 分鐘]'}。")
        return 2
    session = colab_session_name(rest, idx)
    pending = batch_pending_file(home, session)
    if not pending.is_file():
        print(f"[local-ai-short-film] session {session} 沒有還沒拿回來的 batch。")
        return 0
    info = read_pending(pending)
    jobs = info.get("jobs")
    if not isinstance(jobs, dict) or not jobs or not isinstance(info.get("after"), str):
        print(f"STOP：中斷紀錄讀不懂（{pending}）。確認雲端那批不要了，就把這個檔移到垃圾桶。")
        return 2
    again = batch_pull_command(session)
    minutes = wait_minutes(info, wait, "這一批")
    keep_awake()
    echo(f"[local-ai-short-film] 等雲端這批跑完（最久 {minutes} 分鐘，每分鐘看一次，機器開著照常扣單元），再把成果放回各 spec 旁邊。\n")
    state, misses = {}, 0
    for attempt in range(minutes):
        if attempt:
            time.sleep(60)
        status, current = batch_state(cli, session, info["after"], list(jobs))
        if status == "gone":
            pending.unlink(missing_ok=True)
            echo("STOP：雲端機器已經不在（閒置約 20 分鐘會被收回），這批還沒拿回來的成果沒了。重拍要再開機、再花單元，先告訴使用者。\n")
            return 1
        if status == "unreachable":
            misses += 1
            if not state and misses >= 5:
                echo(f"STOP：連不上雲端機器（colab 指令一直失敗），成果還沒拿回來。先用 {colab_command(session, 'status')} 確認，再執行 {again}；不要重跑 batch。\n")
                return 1
            continue
        state, misses = current, 0
        if not state.get("batch"):
            pending.unlink(missing_ok=True)
            epoch, boot = info.get("epoch"), state.get("boot")
            # upstream makes /content/jobs right before the upload, so a machine without it is not the one the batch went to
            if state.get("jobs_dir") is False or (isinstance(epoch, (int, float)) and isinstance(boot, (int, float)) and boot > epoch + 60):
                echo("STOP：現在這台機器是這批送出之後才開的，送出時那台已經被收回，這批的成果沒了。重拍要再花單元，先告訴使用者。\n")
                return 1
            echo("[local-ai-short-film] 雲端沒有這一批（上傳完成前就停了），沒有東西要拿回來，可以重跑 batch。\n")
            return 0
        if not state.get("running"):
            break
    else:
        partial = fetch_batch_out(cli, session, str(state["batch"]), {str(k): str(v) for k, v in jobs.items()}) if state.get("batch") else None
        got = (f"已經拍好的 {len(partial[0])} 鏡先拿回來放到各 spec 旁邊了（{' '.join(partial[0]) or '還沒有'}）；"
               if partial is not None else "")
        echo("STOP：雲端這批還沒跑完（或一直連不上），機器開著照常扣單元（G4 每小時約 8.9 單元）。" + got
             + f"紀錄還留著。把已經花的時間告訴使用者，由使用者決定：繼續等就問要等多久，馬上執行 {again} --wait <分鐘>；"
             f"放棄就把工具資料夾 batch-pending/ 裡這台的紀錄移到垃圾桶，再 {colab_command(session, 'stop')}，還沒拿回的成果會跟著沒了。"
             "沒有人在查的話，機器閒置約 20 分鐘就會被收回。\n")
        return 1
    fetched = fetch_batch_out(cli, session, str(state["batch"]), {str(k): str(v) for k, v in jobs.items()})
    if fetched is None:
        echo(f"STOP：雲端這批已經結束，但下載失敗，成果還沒拿回本機。不要重跑 batch；機器閒置約 20 分鐘會被收回，馬上再執行 {again}。\n")
        return 1
    pending.unlink(missing_ok=True)
    made, errs = fetched
    missing = sorted(set(jobs) - set(made))
    stopped = ""
    if info.get("stop_after") is True and not state.get("done"):
        stopped = ("這批原本加了 --stop-after，但雲端那批沒有正常跑完，先不關機：要重拍沒拍出來的鏡就用這台（重開機要再整套安裝），"
                   f"不需要就 {colab_command(session, 'stop')}。")
    elif info.get("stop_after") is True:
        films = pending_films(home, session)
        if films:
            stopped = (f"這批原本加了 --stop-after，但這台還有片的 out/ 沒拿回本機（{'、'.join(films)}），先不關機。"
                       f"先執行 {pull_command(session, films[0])}（每支片各跑一次），拿回來後再 {colab_command(session, 'stop')}。")
        else:
            try:
                done = subprocess.run([cli, "stop", "-s", session], capture_output=True, text=True, encoding="utf-8",
                                      errors="replace", timeout=300, env=colab_env())
                said = (done.stdout + done.stderr).strip()
                stopped = ("機器已經不在了，不用關機。" if SESSION_GONE.search(said) else
                           "照這批原本的 --stop-after 關機了：" + said[-200:] + "。" if done.returncode == 0 else "")
            except (OSError, subprocess.TimeoutExpired):
                stopped = ""
            stopped = stopped or f"這批原本加了 --stop-after，但關機沒有成功，用 {colab_command(session, 'stop')} 再關一次。"
    for jid in missing:
        echo(f"   {jid}: 沒拍出來" + (f"\n      {errs[jid]}" if errs.get(jid) else "") + "\n")
    echo(f"[local-ai-short-film] 這批 {len(jobs)} 鏡拿回 {len(made)} 鏡，成品放回各 spec 旁邊。"
         + (f"沒拍出來：{' '.join(missing)}（原因在上面；要重拍就只送這幾鏡）。" if missing else "")
         + ("" if state.get("done") else "雲端那批沒有正常跑完，只拿回已經拍好的鏡。")
         + (stopped or f"機器還開著，不再需要就 {colab_command(session, 'stop')}。") + "\n")
    return 1 if missing else 0


def film_gate_error(stages: list[str]) -> str | None:
    """STOP reason for `colab film` on a short film (film.json) whose stages are missing or cross a human gate, or None.

    Upstream make_film.py only prints its human checks and carries on, and with no stage it runs chars through review.
    """
    if not stages:
        return (f"短片要明列 stage：不給 stage 上游會從 chars 一路跑到 review，中間不停在人工關卡。照上游分段跑：{FILM_SEGMENTS}"
                "（台詞走 voice-reply 的片不跑 voices）")
    if sum(1 for group in FILM_GATE_GROUPS if group & set(stages)) > 1:
        return f"短片一次只跑一段，不跨人工關卡：{FILM_SEGMENTS}；每段拉回 out/ 給人看過再跑下一段"
    return None


def film_voice_guard(repo: Path, rest: list[str], idx: int) -> str | None:
    """STOP reason for `colab film` on a film whose lines came from voice-reply, or None.

    film_voice_reply.py make leaves out/voice/vr/manifest.json. On such a film the upstream `voices` stage (also run
    when no stage is given) would speak the lines again with BreezyVoice and overwrite out/voice_picks.json, so it is
    refused; the stages that read the lines need a check.json whose ok is true and whose hashes still match.
    """
    pos, i, args, env_values = [], 0, rest[idx + 1:], {}
    while i < len(args):
        tok = args[i]
        if tok == "--":
            pos.extend(args[i + 1:])
            break
        if tok == "--env" or tok.startswith("--env="):
            kv = args[i + 1] if tok == "--env" and i + 1 < len(args) else tok.removeprefix("--env=")
            if not kv or kv.startswith("-") or kv == "--env":
                return "--env 需要完整的 KEY=VALUE 參數"
            if SECRET_ENV_NAME.search(kv.split("=", 1)[0]):
                return f"--env 不帶金鑰類變數到雲端機器：{kv.split('=', 1)[0]}"
            name, _, value = kv.partition("=")
            env_values[name] = value
            i += 2 if tok == "--env" else 1
            continue
        if tok in ("-h", "--help"):
            return None
        if tok.startswith("-"):
            return f"film 只接受完整的 --env 選項，拒絕縮寫或未知選項 {tok}"
        pos.append(tok)
        i += 1
    if not pos:
        return None
    bad_stage = next((s for s in pos[1:] if not re.fullmatch(r"[A-Za-z0-9_]+", s)), None)
    if bad_stage:
        return f"stage 名稱不合法：{bad_stage}（選項要放在 -- 前面）"
    fd = Path(pos[0]).expanduser()
    fd = fd if fd.is_absolute() else repo / fd
    try:
        fd.resolve().relative_to(repo.resolve())
    except ValueError:
        return f"片資料夾要放在副本底下（例如 pipeline/<片名>）：{pos[0]}"
    if not fd.is_dir():
        return f"找不到片資料夾 {pos[0]}（路徑以副本根為準，例如 pipeline/<片名>）"
    why = film_path_error(repo, fd)
    if why:
        return why
    if (fd / "battle.json").exists():
        return battle_film_error(fd, pos[1:], env_values, colab_session_name(rest, idx), fd.resolve().relative_to(repo.resolve()).as_posix())
    unknown = sorted(set(pos[1:]) - FILM_STAGES)
    if unknown:
        return (f"不認得的 stage：{' '.join(unknown)}（上游遇到全部不認得時會整條跑完，連 voices 一起）。"
                f"可用的有 {' '.join(sorted(FILM_STAGES))}")
    why = film_gate_error(pos[1:])
    if why:
        return why
    vr = fd / "out" / "voice" / "vr"
    if not (vr / "manifest.json").is_file():
        return None
    stages = pos[1:]  # never empty here: film_gate_error stops a bare film first
    if "voices" in stages:
        return ("這支片的台詞是 voice-reply 產生的；voices 會改用 BreezyVoice 重念並蓋掉 out/voice_picks.json。"
                "stage 要明列且不含 voices，例如 h3，或 amb edl music ending cut review")
    if not VOICE_CHECKED_STAGES & set(stages):
        return None
    from film_voice_reply import checked_report_error
    return checked_report_error(fd)


def film_args(args: list[str]) -> tuple[list[str], dict[str, str]]:
    """Positional arguments and --env KEY=VALUE pairs of `film` (film_voice_guard has already refused anything odd)."""
    pos, env, i = [], {}, 0
    while i < len(args):
        tok = args[i]
        if tok == "--":
            pos.extend(args[i + 1:])
            break
        if tok == "--env" or tok.startswith("--env="):
            kv = args[i + 1] if tok == "--env" and i + 1 < len(args) else tok.removeprefix("--env=")
            name, _, value = kv.partition("=")
            env[name] = value
            i += 2 if tok == "--env" else 1
            continue
        if not tok.startswith("-"):
            pos.append(tok)
        i += 1
    return pos, env


COMMERCIAL_WORDS = {"true", "yes", "y", "1", "commercial", "營利", "是", "商用"}


def is_commercial(cfg) -> bool:
    """film.json / battle.json "commercial" marks a for-profit work: true, 1, or a word such as "Commercial", 「是」, 「營利」."""
    value = cfg.get("commercial") if isinstance(cfg, dict) else None
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value == 1
    return isinstance(value, str) and value.strip().lower() in COMMERCIAL_WORDS


def edge_tts_stages(fd: Path, stages: list[str], env: dict[str, str], name: str | None = None) -> tuple[list[str], dict | None]:
    """Stages of this `film` call that take upstream's BreezyVoice route, and the folder's json (None when it cannot
    be read while a stage that could take the route is asked for: the caller stops, fail-closed)."""
    battle = (fd / "battle.json").is_file()
    maybe = (["dj"] if "dj" in stages and env.get("DJ_TTS") == "breezyvoice" else []) if battle else \
        (["voices"] if "voices" in stages else [])
    if not maybe:
        return [], {}
    try:
        cfg = json.loads((fd / (name or ("battle.json" if battle else "film.json"))).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return maybe, None
    if not isinstance(cfg, dict):
        return maybe, None
    if battle:
        return (["dj"] if "dj" in stages and env.get("DJ_TTS") == "breezyvoice" else []), cfg
    mode = cfg.get("voice_mode", "h3_ref")
    fixed = any(isinstance(s, dict) and isinstance(s.get("line"), dict) and s["line"].get("voice_mode", mode) == "fixed"
                for s in cfg.get("shots", []) if isinstance(cfg.get("shots"), list))
    return (["voices"] if fixed and "voices" in stages else []), cfg


def film_edge_tts_error(repo: Path, rest: list[str], idx: int, allowed: bool) -> tuple[str | None, bool]:
    """(STOP reason, whether this call sends lines to Edge-TTS) for `colab film`."""
    pos, env = film_args(rest[idx + 1:])
    if not pos:
        return None, False
    fd = Path(pos[0]).expanduser()
    fd = fd if fd.is_absolute() else repo / fd
    bv, cfg = edge_tts_stages(fd, pos[1:], env)
    if not bv:
        return None, False
    name = "battle.json" if (fd / "battle.json").is_file() else "film.json"
    if cfg is None:
        return (f"{'、'.join(bv)} 可能走上游的 BreezyVoice 路線（台詞會送到微軟 Edge-TTS），但 {name} 讀不出來（不是合法的 JSON 物件），"
                "無法確認有沒有 fixed 台詞、是不是營利作品；修好再跑"), True
    what = f"{'、'.join(bv)} 走上游的 BreezyVoice 路線，會把台詞文字送到微軟 Edge-TTS 做台灣國語答案卷"
    if is_commercial(cfg):
        return (f"{what}，但 {'battle.json' if (fd / 'battle.json').is_file() else 'film.json'} 標了 \"commercial\": true："
                f"營利作品不走 BreezyVoice（有沒有 {ALLOW_EDGE_TTS} 都一樣）"), True
    if not allowed:
        return (f"{what}（文字會離開這台、也會從雲端機器送出）。先告訴使用者要改用 BreezyVoice、台詞會送到 Edge-TTS、營利作品不能用；"
                f"使用者這一片、這一次同意後，同一行加 {ALLOW_EDGE_TTS} 再執行"), True
    return None, True


EDGE_CONSENT_FILE = "edge_tts_consent.json"


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cmd_runtime_preflight(args: argparse.Namespace) -> int:
    """The Windows runtime runs upstream make_film.py / make_battle.py directly, so nothing of ours sits between the
    user and Edge-TTS. Run this first: same rule as `colab film` and film_mac.py (knowledge/聲音生成路由.md 2026-11-10)."""
    fd = Path(args.folder).expanduser().resolve()
    battle = (fd / "battle.json").is_file()
    name = args.film or ("battle.json" if battle else "film.json")
    if not (fd / name).is_file():
        print(f"STOP：{fd} 沒有 {name}；給片資料夾（有 film.json 或 battle.json 的那層）。")
        return 2
    env = dict(os.environ)
    for kv in args.env or []:
        key, sep, value = kv.partition("=")
        if not sep or not key:
            print(f"STOP：--env 要寫成 KEY=VALUE：{kv}")
            return 2
        env[key] = value
    unknown = sorted(set(args.stages) - (BATTLE_STAGES if battle else FILM_STAGES))
    if unknown:
        print(f"STOP：不認得的 stage：{' '.join(unknown)}（上游遇到全部不認得時會整條跑完）。")
        return 2
    stages = list(args.stages) or sorted(BATTLE_STAGES if battle else FILM_STAGES)   # no stage = upstream runs them all
    if battle and "dj" in stages and not env.get("DJ_TTS"):
        print("STOP：這次的階段含 dj，但沒寫出 DJ 用哪個引擎（環境變數 DJ_TTS 沒設）：上游沒設時用 Ming，之後再設 "
              "DJ_TTS=breezyvoice 跑上游就會送 Edge-TTS。請明確寫出這次 DJ 用哪個引擎，例如 --env DJ_TTS=ming，"
              "或 --env DJ_TTS=breezyvoice（再看要不要 --allow-edge-tts），上游也用同一個值。")
        return 2
    bv, cfg = edge_tts_stages(fd, stages, env, name)
    if not bv:
        print("[runtime-preflight] 這次不會把台詞送到 Edge-TTS（沒有走 BreezyVoice 路線的階段），可以跑。")
        return 0
    what = f"{'、'.join(bv)} 走上游的 BreezyVoice 路線，會把台詞文字送到微軟 Edge-TTS 做台灣國語答案卷"
    if cfg is None:
        print(f"STOP：{what}，但 {name} 讀不出來（不是合法的 JSON 物件），無法確認是不是營利作品；修好再跑。")
        return 2
    if is_commercial(cfg):
        print(f"STOP：{what}，但 {name} 標了營利（commercial）：營利作品不走 BreezyVoice（有沒有 {ALLOW_EDGE_TTS} 都一樣）。")
        return 2
    if not args.allow_edge_tts:
        print(f"STOP：{what}。先告訴使用者要改用 BreezyVoice、台詞會送到 Edge-TTS、營利作品不能用；使用者這一片、這一次同意後，"
              f"加 {ALLOW_EDGE_TTS} 重跑這一步，結束代碼是 0 才跑上游。")
        return 2
    record = {"consent": "edge-tts", "date": dt.date.today().isoformat(), "film": fd.name, "json": name,
              "sha256": file_sha256(fd / name), "stages": bv, "dj_tts": env.get("DJ_TTS", ""),
              "all_json": {p.name: file_sha256(p) for p in sorted(list(fd.glob("film*.json")) + list(fd.glob("battle*.json")))
                           if p.is_file()},
              "at": dt.datetime.now().isoformat(timespec="seconds")}
    (fd / EDGE_CONSENT_FILE).write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[runtime-preflight] {EDGE_NOTE}（{ALLOW_EDGE_TTS}）。同意紀錄寫在 {fd / EDGE_CONSENT_FILE}"
          f"（只算今天、只算這份 {name}；改了 json 或隔天要重跑這一步）。")
    return 0


def cmd_colab(args: argparse.Namespace) -> int:
    global HOME_OPTION
    saved = HOME_OPTION
    HOME_OPTION = f"--home {shell_arg(str(args.home))} " if getattr(args, "home_given", False) else ""
    try:
        return colab_main(args)
    finally:
        HOME_OPTION = saved


def colab_main(args: argparse.Namespace) -> int:
    accept_fails = ACCEPT_FAILS in args.colab_args
    rest = [t for t in args.colab_args if t not in ("--yes", ACCEPT_FAILS, ALLOW_EDGE_TTS)]
    approved = "--yes" in args.colab_args
    allow_edge = ALLOW_EDGE_TTS in args.colab_args
    if rest[:1] == ["--"]:
        rest = rest[1:]
    idx, refused = colab_subcommand(rest)
    if refused:
        print(f"STOP：{refused}。")
        return 2
    if idx is None:
        print("用法：local_film_setup.py colab [--name 名稱] <check|status|stop|start|batch|smoke|film|pull|batch-pull|forget|keepalive|full-setup|hybrid> [參數] [--yes]")
        return 2
    for i, tok in enumerate(rest[:idx]):
        if tok == "--name" and rest[i + 1].startswith("-"):  # upstream argparse would read -x as an option
            rest[i:i + 2] = [f"--name={rest[i + 1]}"]
            idx -= 1
            break
    sub = "help" if rest[idx] in ("-h", "--help") else rest[idx]
    if sub not in COLAB_FREE | {"pull", "batch-pull", "forget", "help"}:
        name, where = (hybrid_sessions(1)[0], "COLAB_NAME") if sub == "hybrid" else (colab_session_name(rest, idx), "--name")
        if not SAFE_SESSION.fullmatch(name):
            print(f"STOP：會開機或讓機器開著的指令，session 名稱只能用文字、數字與 _ - .，而且不能用 - 或 . 開頭（{where} 是 {name!r}）："
                  "腳本印給使用者照做的指令沒辦法在每種終端機都安全加上引號。換一個名稱再跑；"
                  f"這個名稱的機器若已經開著，換名稱會另開一台、舊的照樣扣單元：先把要的成果拿回來，再用 {colab_command(name, 'stop')} 關掉它"
                  + ("（hybrid --machines 2 的第二台是同名加 _2，也要一起關）" if sub == "hybrid" else "") + "。")
            return 2
    path, state = load_state(args.home)
    up = (state or {}).get("upstream") or {}
    repo = Path(up.get("path", "")) if up.get("path") else None
    if not repo or not (repo / "cloud" / "colab_h3.py").is_file():
        print(f"STOP：找不到含 cloud/colab_h3.py 的上游副本；先跑 {install_for_colab(state)}。")
        return 2
    machines, hybrid_cloud = 1, True
    if sub == "batch":
        why = (batch_preflight_error(repo, rest[idx + 1:]) or batch_pending_error(args.home, colab_session_name(rest, idx))
               or (stop_after_film_error(args.home, colab_session_name(rest, idx)) if wants_flag(rest[idx + 1:], "--stop-after", 3) else None))
        if why:
            print(f"STOP：{why}。")
            return 2
    if sub == "film":
        fd = film_folder(repo, rest[idx + 1:])
        why = film_voice_guard(repo, rest, idx) or (film_pending_error(args.home, repo, fd, colab_session_name(rest, idx))
                                                    if fd is not None else None)
        if why:
            print(f"STOP：{why}。")
            return 2
        why, edge = film_edge_tts_error(repo, rest, idx, allow_edge)
        if why:
            print(f"STOP：{why}。")
            return 2
        if edge:
            print(f"[local-ai-short-film] {EDGE_NOTE}（{ALLOW_EDGE_TTS}）", flush=True)
    elif allow_edge:
        print(f"STOP：{ALLOW_EDGE_TTS} 只用在 film（片的 voices 有 fixed 台詞、對決的 dj 帶 --env DJ_TTS=breezyvoice）。")
        return 2
    if sub == "stop":
        why = stop_pending_error(args.home, colab_session_name(rest, idx))
        if why:
            print(f"STOP：{why}。")
            return 2
    if sub == "hybrid":
        if idx > 0:
            print("STOP：hybrid 不接受 --name；要換 session 名稱，改設環境變數 COLAB_NAME。")
            return 2
        tail, machines, why = parse_hybrid_machines(rest[idx + 1:])
        why = why or hybrid_machines_error(state, machines) or hybrid_preflight_error(repo, tail)
        if why:
            print(f"STOP：{why}。")
            return 2
        rest = rest[:idx + 1] + tail
        why = hybrid_env_error()
        if why:
            print(f"STOP：{why}。")
            return 2
        hybrid_cloud = hybrid_shared_shots(repo, tail) >= hybrid_min()  # fewer shared shots: upstream opens no Colab at all
        if hybrid_cloud and not hybrid_share_ok():
            print("STOP：環境變數 HYBRID_CLOUD_SHARE 要是數字（例如 0.6；上游讀不懂時會直接結束），改好或拿掉再跑。")
            return 2
    # Check the token before running the CLI at all (colab_cli_info would call `colab version`).
    if not find_colab_cli():
        print(f"STOP：找不到 colab 指令；重跑 {install_for_colab(state)}，或 uv tool install {COLAB_PACKAGE}。")
        return 2
    if not colab_logged_in():
        # Without a cached token the CLI waits for a pasted code on stdin: never let an agent hang on it.
        print("STOP：Colab CLI 還沒登入。請使用者自己在終端機執行 colab usage，把印出的授權網址貼到瀏覽器"
              "（CLI 不會自己開），選有 Google AI 方案（或運算單元）的帳號、按允許，再把授權碼貼回終端機。")
        return 2
    if sub == "forget":
        return cmd_colab_forget(args.home, repo, rest, idx, find_colab_cli())
    if sub == "pull":
        return cmd_colab_pull(args.home, repo, rest, idx, find_colab_cli())
    if sub == "batch-pull":
        return cmd_colab_batch_pull(args.home, rest, idx, find_colab_cli())
    if sub not in COLAB_FREE | {"help"}:
        cost = COLAB_COST.get(sub, "會開或保持 Colab 機器，依開機時間扣運算單元（G4 每小時約 8.9 單元）")
        if sub == "film" and film_is_battle(repo, rest[idx + 1:]):
            cost = BATTLE_FILM_COST
        if machines > 1:
            cost = f"同一帳號開 {machines} 台 G4，開著時合計約 20 單元／小時，每台各自開機；單台參考：{cost}"
        if not hybrid_cloud:
            cost = f"鏡頭（不含接力鏡）少於 {hybrid_min()} 支（HYBRID_MIN），上游預計全部在本機跑、不開雲端機器，不花單元"
        if not state.get("colab_h3_region_ack"):
            print("STOP：使用者還沒確認 MiniMax H3 授權地區風險（Colab G4 機房在美國／歐盟，屬授權排除地區）。"
                  f"先讓使用者讀 references/colab-cloud.md〈授權地區〉，同意後執行 {tool_command('colab-ack', '--accept-h3-region-risk')}。")
            return 3
        if not approved:
            if hybrid_cloud:
                print(f"STOP：{sub} 會花 Colab 運算單元：{cost}。{gate_stop_hint(sub, colab_session_name(rest, idx), machines, hybrid_cloud)}。"
                      "把花費告訴使用者、取得同意後，同一行加 --yes 再執行。")
            else:
                print(f"STOP：hybrid 這次預計不花 Colab 運算單元：{cost}。把這點告訴使用者、取得同意後，同一行加 --yes 再執行。")
            return 3
        print(f"[local-ai-short-film] 已取得同意：{sub}（{cost}）")
    py = python_312()
    if not py:
        print("STOP：上游雲端腳本要 Python 3.12 以上，這台找不到。macOS：brew install python；"
              "Windows：winget install --id Python.Python.3.12 -e；或 uv python install 3.12。")
        return 2
    script = "hybrid_h3.py" if sub == "hybrid" else "colab_h3.py"
    if sub == "hybrid":
        del rest[idx]
    cmd = py + [str(repo / "cloud" / script)] + rest
    print("[local-ai-short-film] " + " ".join(cmd), flush=True)
    stdin = None if sys.stdin and sys.stdin.isatty() else subprocess.DEVNULL
    taken, unknown = hybrid_taken(find_colab_cli(), machines) if sub == "hybrid" and hybrid_cloud else ([], [])
    if sub == "hybrid":
        print("[local-ai-short-film] " + (f"第二台的 session 名稱是 {hybrid_sessions(machines)[1]}。" if machines > 1 and hybrid_cloud else "")
              + hybrid_stop_steps(machines, taken, cloud=hybrid_cloud, unknown=unknown) + "。", flush=True)
    if sub in GUARDED_SUBS:
        stopped = setup_guard(find_colab_cli(), colab_session_name(rest, idx), sub, repo, accept_fails)
        if stopped is not None:
            return stopped
    if sub == "film":
        return run_film(find_colab_cli(), cmd, repo, stdin, colab_session_name(rest, idx), film_folder(repo, rest[idx + 1:]), args.home)
    if sub == "batch":
        return run_batch(find_colab_cli(), cmd, repo, stdin, colab_session_name(rest, idx), batch_jobs(repo, rest[idx + 1:]), args.home,
                         stop_after=wants_flag(rest[idx + 1:], "--stop-after", 3))
    if sub not in COLAB_FREE | {"help"}:
        keep_awake()  # start, smoke, keepalive, batch and hybrid wait on the VM too; a sleeping computer stops the polling
    h3_only = sub == "start" and wants_h3_only(rest[idx + 1:])
    if sub in ("start", "full-setup") and not h3_only:
        code = run_setup(find_colab_cli(), cmd, repo, stdin, colab_session_name(rest, idx))
    else:
        try:
            code = subprocess.call(cmd, cwd=str(repo), env=hybrid_env(machines) if sub == "hybrid" else colab_env(), stdin=stdin)
        except KeyboardInterrupt:
            if sub == "hybrid":  # an interrupted run is one upstream does not clean up
                print("\n[local-ai-short-film] hybrid 被中斷。" + hybrid_stop_steps(machines, taken, True, hybrid_cloud, unknown) + "。", flush=True)
            raise
    if sub == "hybrid":  # the note printed at the start has scrolled away by now
        print(f"[local-ai-short-film] hybrid 結束（結束代碼 {code}）。" + hybrid_stop_steps(machines, taken, cloud=hybrid_cloud, unknown=unknown) + "。", flush=True)
    if sub in ("start", "full-setup"):
        return post_setup_check(find_colab_cli(), colab_session_name(rest, idx), h3_only, code)
    return code


def cmd_runpod_ack(args: argparse.Namespace) -> int:
    path, state = load_state(args.home)
    if state is None:
        print(f"STOP：找不到 {path}，先跑 {tool_command('install', '--tier colab', args.home)}（或本機版的 install）。")
        return 1
    if getattr(args, "clear_unfinished", False):
        last = runpod_last()
        if not last or last.get("code") == 0:
            print("沒有要清除的紀錄：上一次 runpod start／batch 是正常結束的。")
            return 0
        if last.get("code") is None and not args.force_running_check:
            try:
                started = dt.datetime.fromisoformat(last.get("at", ""))
                age_min = (dt.datetime.now().astimezone() - started).total_seconds() / 60
            except (TypeError, ValueError):
                age_min = 0.0  # unknown start time: treat it as possibly still running
            if age_min < RUNPOD_START_LIMIT_MIN + RUNPOD_SHOT_LIMIT_MIN * BATCH_MAX_SPECS:
                print(f"STOP：上一次 runpod {last.get('sub', 'start/batch')} {age_min:.0f} 分鐘前才開始、還沒記到結束，可能還在跑；"
                      "等它結束（或確定那個程式已經不在）再清除。確定已經不在時加 --process-gone。")
                return 2
        last["cleared"] = dt.datetime.now().astimezone().isoformat(timespec="seconds")
        write_runpod_last(last)
        print("已記錄：使用者確認過 RunPod 網頁的 Pods 頁，沒有沒人管的機器（" + (f"舊 pod {last['orphan']} 已處理；" if last.get("orphan") else "")
              + "之後的 start／batch 不再因上一次而擋下）。")
        return 0
    if args.revoke:
        state.pop("runpod_h3_region_ack", None)
        path.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("已撤銷：之後開 RunPod 跑 H3 前要重新確認。")
        return 0
    if not args.accept_h3_region_risk:
        print("要先由使用者讀過 references/colab-cloud.md〈Colab 開不到 G4 時：RunPod〉的授權地區說明，親口同意後才加 --accept-h3-region-risk。")
        return 2
    state["runpod_h3_region_ack"] = {"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                                     "note": "user accepted: RunPod pods can land in the US/EU/UK/KR, excluded by the MiniMax H3 licence"}
    path.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"已記錄使用者確認 RunPod 的 H3 授權地區風險：{path}")
    return 0


def runpod_key_env() -> tuple[dict | None, str | None]:
    """Environment for runpod_h3.py with the key file from ~/.codex/secrets, or (None, STOP reason). Never reads the key.

    Upstream prefers RUNPOD_API_KEY over the file and accepts RUNPOD_KEY_FILE anywhere; both are dropped so the
    only key it can use is the one kept in ~/.codex/secrets.
    """
    env = dict(os.environ)
    for name in (*COLAB_ENV_DROP, "RUNPOD_API_KEY", "RUNPOD_KEY_FILE"):
        env.pop(name, None)
    keyfile = RUNPOD_KEY_FILE
    if keyfile.is_symlink():
        return None, f"{keyfile} 是捷徑（symlink），請改成真正的檔案放在這裡，金鑰才確定只存在 ~/.codex/secrets"
    if not keyfile.is_file():
        return None, (f"找不到 RunPod API 金鑰檔 {keyfile}。請使用者自己在 RunPod 建金鑰（REST 的 Pods 要 Read／Write、GraphQL 給 Read），"
                      "存成這個檔、權限 600；不要貼進聊天、repo 或 .env")
    if not on_windows() and keyfile.stat().st_mode & 0o077:
        return None, f"{keyfile} 的權限太寬，先執行 chmod 600 {shell_arg(str(keyfile))}"
    if not on_windows() and keyfile.stat().st_uid != os.getuid():
        return None, f"{keyfile} 的擁有者不是目前的使用者，請使用者自己確認這把金鑰是誰放的"
    env["RUNPOD_KEY_FILE"] = str(keyfile)
    return env, None


def runpod_parse(rest: list[str]) -> tuple[str | None, dict, str | None]:
    """(subcommand, options, STOP reason). Only exact option names pass: upstream argparse accepts abbreviations."""
    if not rest or rest[0] in ("-h", "--help"):
        return None, {}, None
    sub, opts = rest[0], {"gpu": "5090", "specs": [], "stop_after": False, "keep": False}
    if sub not in RUNPOD_FREE | RUNPOD_PAID:
        return None, {}, f"runpod 只接受 check、status、stop、start、batch，看到 {sub}"
    i, tail = 1, rest[1:]
    if sub in RUNPOD_FREE and tail:
        return sub, opts, f"{sub} 不接受其他參數"
    while i < len(rest):
        tok = rest[i]
        name, eq, value = tok.partition("=")
        if name in ("--gpu", "--disk"):
            if not eq:
                if i + 1 >= len(rest):
                    return sub, opts, f"{name} 後面要接值"
                value, i = rest[i + 1], i + 1
            if name == "--gpu" and value not in RUNPOD_GPUS:
                return sub, opts, f"--gpu 只能是 {'、'.join(RUNPOD_GPUS)}"
            if name == "--disk" and not (value.isascii() and value.isdigit() and RUNPOD_MIN_DISK <= int(value) <= RUNPOD_MAX_DISK):
                return sub, opts, (f"--disk 要是 {RUNPOD_MIN_DISK}–{RUNPOD_MAX_DISK} 的整數（GB；模型約 55 GB 加上 torch 與 ComfyUI，"
                                   "太小會在開機計費後才失敗，硬碟也另外計費）")
            if name == "--gpu":
                opts["gpu"] = value
            else:
                opts["disk"] = value
        elif tok == "--stop-after" and sub == "batch":
            opts["stop_after"] = True
        elif tok == RUNPOD_KEEP and sub == "batch":
            opts["keep"] = True
        elif tok.startswith("-"):
            return sub, opts, f"不認得的選項 {tok}（縮寫或其他選項一律不放行）"
        elif sub == "batch":
            opts["specs"].append(tok)
        else:
            return sub, opts, f"start 不接受 spec，看到 {tok}；要跑鏡頭用 batch"
        i += 1
    if sub == "batch":
        if not opts["specs"]:
            return sub, opts, "batch 至少要一個 spec.json"
        if len(opts["specs"]) > BATCH_MAX_SPECS:
            return sub, opts, (f"一次 batch 最多 {BATCH_MAX_SPECS} 鏡（沿用 Colab 的上限：上游把整批壓成一個檔上傳），"
                               f"這次是 {len(opts['specs'])} 鏡；分批送，前面幾批用 {RUNPOD_KEEP}，最後一批用 --stop-after")
        if opts["stop_after"] == opts["keep"]:
            return sub, opts, (f"batch 要明寫 --stop-after（跑完刪機、停止計費）或 {RUNPOD_KEEP}（機器留著給下一批，之後一定要 runpod stop）其中一個")
    return sub, opts, None


def runpod_remembered() -> dict | None:
    """The pod upstream remembers in ~/.shanshiba_runpod.json (id, gpu; no secrets), {} if unreadable, None if absent."""
    if not RUNPOD_UPSTREAM_STATE.exists():
        return None
    try:
        data = json.loads(RUNPOD_UPSTREAM_STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def runpod_last() -> dict:
    """The machine-wide record of the last paid runpod run (not per --home: upstream's pod record is per machine too)."""
    try:
        data = json.loads(RUNPOD_GUARD.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        return {"code": "unreadable"}  # a damaged record must not read as "finished cleanly"
    return data if isinstance(data, dict) else {"code": "unreadable"}


def write_runpod_last(record: dict) -> None:
    RUNPOD_GUARD.write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def runpod_limit_minutes(sub: str, opts: dict) -> int:
    return RUNPOD_START_LIMIT_MIN + (RUNPOD_SHOT_LIMIT_MIN * len(opts["specs"]) if sub == "batch" else 0)


def runpod_args(sub: str, opts: dict) -> list[str]:
    """Upstream's argument order: options first, then every spec (argparse refuses options between specs)."""
    out = [sub]
    if sub in RUNPOD_PAID:
        out += ["--gpu", opts["gpu"]] + (["--disk", opts["disk"]] if opts.get("disk") else [])
    if opts.get("stop_after"):
        out.append("--stop-after")
    return out + opts.get("specs", [])


def runpod_cost(sub: str, opts: dict, remembered: dict | None = None) -> str:
    gpu = opts["gpu"]
    if remembered and remembered.get("gpu") in RUNPOD_GPUS:
        gpu = remembered["gpu"]  # upstream reuses a running, installed pod whatever --gpu says
    price, sec = RUNPOD_GPUS[gpu]
    base = (f"{gpu} 上游 2026-11-13 實測約 US${price}／小時（實際單價看 runpod check），從開機到 stop 一直計費；"
            f"每次開機到可拍約 {RUNPOD_BOOT_MIN} 分鐘（含重下 55 GB 模型）")
    if remembered == {}:
        base += "；上游的狀態檔讀不出來，上游會直接出錯結束（不會租機），這時先請使用者到網頁 Pods 頁確認、再處理那個檔"
    elif remembered is not None:
        base += (f"；上游記著一台已開的 {remembered.get('gpu', '?')}（pod {remembered.get('id', '?')}），裝好且還在跑就沿用它、"
                 "以那台計價；它若已不在或沒裝好，上游會另租一台，這時腳本會提醒你到網頁確認舊的那台")
    if sub == "start":
        return base + f"，光開機約 US${price * RUNPOD_BOOT_MIN / 60:.2f}，之後每開著一小時約 US${price}"
    n = len(opts["specs"])
    minutes = RUNPOD_BOOT_MIN + n * sec / 60
    return (base + f"；這批 {n} 鏡以 5 秒 DMAD 估約 {minutes:.0f} 分鐘、約 US${price * minutes / 60:.2f}"
            "（14 步或較長的鏡會加倍；機器已開著時不含開機）" + ("，跑完自動刪機" if opts["stop_after"] else "，跑完機器仍開著、繼續計費"))


def runpod_install(state: dict | None) -> str:
    """The install that fetches or updates the copy (runpod needs no Colab CLI, so a local install keeps its tier)."""
    state = state or {}
    tier = "colab" if state.get("mode") in (None, "colab") else state.get("selected_tier", "auto")
    return tool_command("install", f"--tier {tier}") + (reinstall_note(state) if state else "")


def cmd_runpod(args: argparse.Namespace) -> int:
    rest = [t for t in args.runpod_args if t != "--yes"]
    approved = "--yes" in args.runpod_args
    sub, opts, why = runpod_parse(rest)
    if why:
        print(f"STOP：{why}。")
        return 2
    if sub is None:
        print("用法：local_film_setup.py runpod [--home DIR] <check|status|stop|start [--gpu 5090|pro6000]|"
              f"batch spec.json ... (--stop-after|{RUNPOD_KEEP})> [--yes]")
        return 2
    path, state = load_state(args.home)
    up = (state or {}).get("upstream") or {}
    repo = Path(up.get("path", "")) if up.get("path") else None
    if not repo or not (repo / "cloud" / "colab_h3.py").is_file():
        print(f"STOP：找不到上游副本；先跑 {runpod_install(state)}。")
        return 2
    if not (repo / "cloud" / "runpod_h3.py").is_file():
        print(f"STOP：副本裡沒有 cloud/runpod_h3.py（上游 2026-11-13 才加入）；先重跑 install 更新副本：{runpod_install(state)}。")
        return 2
    env, why = runpod_key_env()
    if why:
        print(f"STOP：{why}。")
        return 2
    for tok in opts["specs"]:
        why = spec_error(copy_relative(repo, tok), tok)
        if why:
            print(f"STOP：{why}。")
            return 2
    if sub in RUNPOD_PAID:
        before = runpod_remembered()
        cost = runpod_cost(sub, opts, before)
        if not state.get("runpod_h3_region_ack"):
            print("STOP：使用者還沒確認 RunPod 的 MiniMax H3 授權地區風險（RunPod 機房可能在美國／歐盟／英國／南韓，屬授權排除地區）。"
                  "先讓使用者讀 references/colab-cloud.md〈Colab 開不到 G4 時：RunPod〉，同意後執行 "
                  f"{tool_command('runpod-ack', '--accept-h3-region-risk', args.home)}。")
            return 3
        last = runpod_last()
        if last and last.get("code") != 0 and not last.get("cleared"):
            # Upstream rents (and starts billing) before it records the pod, and rents a NEW pod when the remembered one
            # is not usable: after any unfinished run a pod may be running that status/stop cannot see.
            orphan = f"上游換掉了舊的 pod {last['orphan']}，那台可能還開著；" if last.get("orphan") else ""
            print(f"STOP：上一次 runpod {last.get('sub', 'start/batch')} 沒有正常結束（失敗、逾時、被中斷，或另租了新機器）；{orphan}"
                  "可能有一台機器還開著、持續扣錢，而且上游不一定記得它（租機後要等拿到連線位址才記錄）。依序做："
                  f"1) {tool_command('runpod', 'status', args.home)}，有記著的機器就 {tool_command('runpod', 'stop', args.home)}"
                  "（上一次是 batch 下載成品時失敗的話先別 stop：成品還在那台上，刪機會一起刪掉；請使用者決定要在同一台重跑那批 batch，"
                  "還是放棄成品再 stop）；"
                  "2) 請使用者到 RunPod 網頁的 Pods 頁，把這次沒有要用的機器全部 Terminate；"
                  f"3) 使用者確認後、而且沒有別的 start／batch 正在跑時，才執行 {tool_command('runpod-ack', '--clear-unfinished', args.home)}。")
            return 2
        if not approved:
            print(f"STOP：{sub} 會從使用者的 RunPod 儲值扣錢：{cost}。把花費告訴使用者、取得同意後，同一行加 --yes 再執行。")
            return 3
        print(f"[local-ai-short-film] 已取得同意：runpod {sub}（{cost}）")
    py = python_312()
    if not py:
        print("STOP：找不到 Python 3.12 以上（上游雲端腳本用到 3.12 才有的語法）。")
        return 2
    cmd = py + ["cloud/runpod_h3.py", *runpod_args(sub, opts)]
    limit = None
    if sub in RUNPOD_PAID:
        # Written before the run: if this process is killed (agent timeout, Ctrl-C) the record stays "not finished".
        write_runpod_last({"sub": sub, "code": None, "at": dt.datetime.now().astimezone().isoformat(timespec="seconds")})
        limit = runpod_limit_minutes(sub, opts)
        print(f"[local-ai-short-film] 最多等 {limit} 分鐘（上游自己不設上限）；超過就結束上游程式並記成沒正常結束。", flush=True)
        if not opts["stop_after"]:
            print(f"[local-ai-short-film] 這台機器會一直開著扣錢，直到 {tool_command('runpod', 'stop', args.home)}。", flush=True)
    code, rented, deleted = runpod_run(cmd, repo, env, limit)
    if sub not in RUNPOD_PAID:
        return code
    record = {"sub": sub, "code": code, "at": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
    old = (before or {}).get("id")
    after = runpod_remembered()
    after_id = (after or {}).get("id")
    # A clean --stop-after run deletes the pod and upstream's record; anything else that loses the old id is suspect.
    lost = old and after_id != old and not ((code == 0 or deleted) and opts["stop_after"])
    if old and (rented or lost):
        # Upstream dropped the pod it remembered (not running, not installed, or an API error) and maybe rented another.
        record.update(code="replaced", orphan=old)
        print(f"[local-ai-short-film] ⚠ 上游沒有沿用原本記著的 pod {old}" + ("，另租了一台" if rented else "") + "；舊的那台可能還開著、持續扣錢，"
              "status 與 stop 可能已經看不到它。請使用者到 RunPod 網頁的 Pods 頁確認並 Terminate，"
              f"之後執行 {tool_command('runpod-ack', '--clear-unfinished', args.home)}。", flush=True)
    write_runpod_last(record)
    if code != 0 or not opts["stop_after"]:
        print(f"[local-ai-short-film] 提醒：機器可能還開著、持續扣錢。先用 {tool_command('runpod', 'status', args.home)} 確認、"
              f"用完一定要 {tool_command('runpod', 'stop', args.home)}"
              + ("；這次沒有正常結束，另外請使用者到 RunPod 網頁的 Pods 頁確認沒有沒人管的機器（上游租機後要等拿到連線位址才記錄，"
                 f"status 不一定看得到），確認後才執行 {tool_command('runpod-ack', '--clear-unfinished', args.home)}" if code != 0 else "")
              + "。", flush=True)
    return code


def runpod_run(cmd: list[str], repo: Path, env: dict, limit_min: int | None = None) -> tuple[int, bool, bool]:
    """Run runpod_h3.py, echoing its output; (exit code, rented a new pod, deleted the remembered pod).

    Upstream waits for setup and batches with no time limit, so paid runs get one: past it upstream is ended and the
    run counts as unfinished (exit 124), which blocks the next paid command until the user checked the Pods page.
    """
    import queue
    rented = deleted = False
    proc = subprocess.Popen(cmd, cwd=str(repo), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace", bufsize=1)
    lines: queue.Queue = queue.Queue()

    def pump():
        for line in proc.stdout:
            lines.put(line)
        lines.put(None)

    threading.Thread(target=pump, daemon=True).start()
    deadline = time.monotonic() + limit_min * 60 if limit_min else None

    def finish(code: int) -> tuple[int, bool, bool]:
        try:
            proc.wait(timeout=30)
        except subprocess.TimeoutExpired:
            proc.kill()
        return code, rented, deleted

    try:
        while True:
            now = time.monotonic() if deadline is not None else None
            timed_out = deadline is not None and now >= deadline  # checked every line too: steady output must not outlive the limit
            try:
                if timed_out:
                    raise queue.Empty
                line = lines.get(timeout=None if deadline is None else deadline - now)
            except queue.Empty:
                print(f"[local-ai-short-film] 超過 {limit_min} 分鐘還沒結束，先結束上游程式（機器可能還開著）。", flush=True)
                proc.terminate()
                return finish(124)
            if line is None:
                return proc.wait(), rented, deleted
            rented = rented or line.startswith(RUNPOD_RENTED)
            deleted = deleted or line.startswith(RUNPOD_DELETED)
            print(line, end="", flush=True)
    except KeyboardInterrupt:
        # Ctrl-C reaches upstream too (same process group); give it a moment, the record stays "not finished".
        return finish(130)


def cmd_record_runtime(args: argparse.Namespace) -> int:
    path = args.home / STATE_FILE
    if not path.is_file():
        print(f"STOP：找不到 {path}，先跑 {tool_command('install', '', args.home)}。")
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
    key = "有" if groq_key_present() else "沒有（會全部改用本機：WhisperX，沒裝就 faster-whisper）"
    if args.action == "status":
        stale = installed and target.read_bytes() != ours.read_bytes()
        print(f"挑音聽寫：{'Groq 優先' if installed else '上游原版（本機 faster-whisper）'}；Groq 金鑰：{key}"
              + ("；這台的 Groq 版比 skill 舊，要更新：重跑 groq-pick --enable" if stale else ""))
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
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["colab"]:
        # Pass everything after `colab` to the upstream script untouched (it has its own options).
        rest, home, given = argv[1:], default_home(), False
        if rest[:1] == ["--home"] and len(rest) > 1:
            home, rest, given = Path(rest[1]).expanduser(), rest[2:], True
        return cmd_colab(argparse.Namespace(home=home, colab_args=rest, home_given=given))
    if argv[:1] == ["runpod"]:
        rest, home = argv[1:], default_home()
        if rest[:1] == ["--home"] and len(rest) > 1:
            home, rest = Path(rest[1]).expanduser(), rest[2:]
        return cmd_runpod(argparse.Namespace(home=home, runpod_args=rest))
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("colab", help="run upstream cloud/colab_h3.py: colab [--home DIR] <colab_h3 args> [--yes]")
    sub.add_parser("runpod", help="run upstream cloud/runpod_h3.py: runpod [--home DIR] <check|status|stop|start|batch> [--yes]")
    p = sub.add_parser("runtime-preflight", help="before a Windows runtime runs voices / dj itself: Edge-TTS consent check")
    p.add_argument("folder", help="the film folder (film.json or battle.json)")
    p.add_argument("stages", nargs="*", help="the stages about to run (none = upstream runs them all)")
    p.add_argument("--allow-edge-tts", action="store_true", help="the user agreed, for this film and this time")
    p.add_argument("--film", help="the json make_film.py / make_battle.py gets with --film (default film.json / battle.json)")
    p.add_argument("--env", action="append", metavar="KEY=VALUE",
                   help="environment the upstream run will get, e.g. DJ_TTS=breezyvoice (the current one is read too)")
    for name in ("detect", "install", "status", "record-runtime", "groq-pick", "colab-ack", "runpod-ack"):
        p = sub.add_parser(name)
        p.add_argument("--home", type=lambda v: Path(v).expanduser(), default=default_home(),
                       help="where tier repos and install-state.json live (env LOCAL_AI_FILM_HOME)")
        if name in ("detect", "install"):
            p.add_argument("--assume-hardware", metavar="JSON",
                           help="test only: use this hardware instead of probing, e.g. "
                                '\'{"os":"Windows","vram_gb":16,"ram_gb":32,"disk_free_gb":400}\'')
        if name == "detect":
            p.add_argument("--json", action="store_true")
        if name == "install":
            p.add_argument("--tier", default="auto", choices=["auto", *ALL_TIERS])
            p.add_argument("--dry-run", action="store_true")
            p.add_argument("--no-cli", action="store_true", help=f"colab tier: do not run uv tool install {COLAB_PACKAGE}")
            p.add_argument("--colab-cli", action="store_true",
                           help="local tiers: also install the Colab CLI (for hybrid local + Colab H3 runs)")
        if name in ("colab-ack", "runpod-ack"):
            p.allow_abbrev = False  # recording a user decision: only the exact option names count
            mode = p.add_mutually_exclusive_group()
            mode.add_argument("--accept-h3-region-risk", action="store_true",
                              help="record that the user read and accepted the MiniMax H3 licence-region risk")
            mode.add_argument("--revoke", action="store_true")
            if name == "runpod-ack":
                mode.add_argument("--clear-unfinished", action="store_true",
                                  help="after the user checked the RunPod Pods page: stop blocking because of the last unfinished run")
                p.add_argument("--process-gone", dest="force_running_check", action="store_true",
                               help="with --clear-unfinished: the last run started recently but its process is known to be gone")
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
                "record-runtime": cmd_record_runtime, "groq-pick": cmd_groq_pick, "colab-ack": cmd_colab_ack,
                "runpod-ack": cmd_runpod_ack, "runtime-preflight": cmd_runtime_preflight}
    return commands[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_SCRIPTS_LOCAL_FILM_SETUP_PY_A874581A9E
chmod +x "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py"

# local-ai-short-film/scripts/table_read.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/table_read.py")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/table_read.py" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_SCRIPTS_TABLE_READ_PY_8D762096B8'
"""Build an optional local 16:9 table read from approved stills and existing voice-reply audio."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from film_voice_reply import VR_DIR, checked_report_error


def render_preview(film_dir: Path, frames: dict[str, Path], output: Path, dry_run: bool = False) -> dict:
    error = checked_report_error(film_dir)
    if error:
        raise ValueError(error)
    report = json.loads((film_dir / VR_DIR / "check.json").read_text(encoding="utf-8"))
    picks = json.loads((film_dir / "out/voice_picks.json").read_text(encoding="utf-8"))
    audio_by_shot = {entry["shot"]: film_dir / entry["file"] for entry in picks.values()}
    rows = report["shots"]
    if not rows:
        raise ValueError("檢查報告沒有可試映的鏡頭")
    if output.exists():
        raise FileExistsError(f"輸出已存在：{output}")
    for row in rows:
        if row["id"] not in frames or not frames[row["id"]].is_file():
            raise ValueError(f"缺少 {row['id']} 的已核准首幀；使用 --frame 鏡頭=檔案")
        if row["dur"] <= 0 or any(line["film_start"] < row["start"] for line in row["lines"]):
            raise ValueError(f"{row['id']} 含跨鏡台詞或無效長度；此讀本只支援單鏡內台詞")
    summary = {"kind": "table-read-not-h3", "aspect": "16:9", "engine": report.get("engine"),
               "duration_basis": report["duration_basis"], "shots": rows}
    if dry_run:
        return summary
    if not shutil.which("ffmpeg"):
        raise ValueError("需要既有 FFmpeg；本腳本不安裝工具或合成語音")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="film-table-read-") as temporary:
        staging = Path(temporary)
        clips = []
        for position, row in enumerate(rows):
            clip = staging / f"shot-{position:04d}.mp4"
            command = ["ffmpeg", "-v", "error", "-n", "-loop", "1", "-framerate", "24", "-i", str(frames[row["id"]])]
            audio = audio_by_shot.get(row["id"])
            if audio and row["lines"]:
                delay = round((row["lines"][0]["film_start"] - row["start"]) * 1000)
                command += ["-i", str(audio), "-filter_complex", f"[1:a]adelay={delay}:all=1,apad[audio]", "-map", "0:v", "-map", "[audio]"]
            else:
                command += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-map", "0:v", "-map", "1:a"]
            command += ["-t", str(row["dur"]), "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1",
                        "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-ar", "48000", "-ac", "1", str(clip)]
            subprocess.run(command, check=True, capture_output=True)
            clips.append(clip)
        listing = staging / "clips.txt"
        listing.write_text("".join(f"file '{clip.name}'\n" for clip in clips), encoding="utf-8")
        subprocess.run(["ffmpeg", "-v", "error", "-n", "-f", "concat", "-safe", "1", "-i", str(listing),
                        "-c", "copy", "-movflags", "+faststart", str(output)], check=True, capture_output=True)
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("film_dir", type=Path)
    parser.add_argument("--frame", action="append", required=True, metavar="SHOT=IMAGE")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        frames = {}
        for specification in args.frame:
            shot, separator, image = specification.partition("=")
            if not separator or not shot or shot in frames:
                raise ValueError("--frame 需要不重複的 鏡頭=圖片")
            frames[shot] = Path(image).expanduser().resolve()
        result = render_preview(args.film_dir.expanduser().resolve(), frames, args.out.expanduser().resolve(), args.dry_run)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"STOP：{error}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_SCRIPTS_TABLE_READ_PY_8D762096B8

# local-ai-short-film/tests/test_codex_frames_ask.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/tests/test_codex_frames_ask.py")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/tests/test_codex_frames_ask.py" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_TESTS_TEST_CODEX_FRAMES_ASK_PY_95B96C0D3A'
import contextlib
import io
import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import codex_frames  # noqa: E402

FAKE_CODEX = """#!/bin/sh
cat > /dev/null
echo "ERROR: You've hit your usage limit. Try again at 10:28 PM."
exit 1
"""


class AskBeforeTheNextEngine(unittest.TestCase):
    """Moving down the image route (codex, gemini, qwen) is the user's call: the script stops and asks."""

    def run_frames(self, *extra):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            bin_dir = tmp / "bin"
            bin_dir.mkdir()
            codex = bin_dir / "codex"
            codex.write_text(FAKE_CODEX, encoding="utf-8")
            codex.chmod(codex.stat().st_mode | stat.S_IXUSR)
            film = tmp / "film"
            film.mkdir()
            (film / "film.json").write_text(json.dumps({
                "chars": {"chen": {"name": "陳老師", "look": "a teacher"}},
                "masters": {"front": "an empty classroom"},
                "shots": [{"id": "S1", "refs": ["chen"], "scene": ["front", [0.2, 0.0, 1.0, 0.7]], "frame": "Medium shot."}],
            }), encoding="utf-8")
            out = io.StringIO()
            with mock.patch.dict(os.environ, {"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}), \
                    contextlib.redirect_stdout(out):
                code = codex_frames.main([str(film), *extra])
            return code, out.getvalue()

    def test_default_uses_codex_only_and_stops_with_an_ask(self):
        code, text = self.run_frames()
        self.assertEqual(code, 3)
        self.assertIn("ASK：out/chars/chen.png", text)
        self.assertIn("--engines codex,gemini", text)
        self.assertNotIn("gemini  out/", text)        # Gemini was never tried
        self.assertEqual(text.count("codex   out/"), 1)  # it stopped at the first image

    def test_dry_run_shows_only_the_agreed_engines(self):
        code, text = self.run_frames("--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("依序用 codex 生成", text)


class CodexCommand(unittest.TestCase):
    def test_effort_uses_its_own_flag_and_no_model_is_set(self):
        # `codex exec --help` marks -c as deprecated; image calls keep the agent's default model
        seen = []
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            with mock.patch.object(codex_frames.shutil, "which", lambda name: "codex"), \
                    mock.patch.object(codex_frames.subprocess, "run", lambda cmd, **kw: seen.append((list(cmd), kw))):
                codex_frames.run_codex("draw", work, [], "medium", work / "x.log")
        cmd, kw = seen[0]
        self.assertEqual(cmd[cmd.index("--effort") + 1], "medium")
        self.assertNotIn("-c", cmd)
        self.assertNotIn("-m", cmd)
        self.assertFalse([part for part in cmd if "model_reasoning_effort" in part], cmd)
        self.assertEqual(cmd[-1], "-")           # the task still goes in on stdin
        self.assertEqual(kw["cwd"], work)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_TESTS_TEST_CODEX_FRAMES_ASK_PY_95B96C0D3A

# local-ai-short-film/tests/test_codex_frames_layout.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/tests/test_codex_frames_layout.py")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/tests/test_codex_frames_layout.py" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_TESTS_TEST_CODEX_FRAMES_LAYOUT_PY_B7C931CEFA'
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import codex_frames  # noqa: E402


# Reads -i the way codex exec does: every value after it up to the next option, each split at commas.
FAKE_CODEX = """#!{python}
import json, pathlib, sys
task, argv = sys.stdin.buffer.read().decode("utf-8"), sys.argv[1:]
images, taking = [], False
for word in argv:
    if word == "-i":
        taking = True
    elif word.startswith("-") and word != "-":
        taking = False
    elif taking:
        images += word.split(",")
seen = [[p, pathlib.Path(p).read_bytes().hex() if pathlib.Path(p).is_file() else None] for p in images]
pathlib.Path({call!r}).write_text(json.dumps(dict(argv=argv, task=task, images=seen)))
"""


def film(tmp: Path, layout):
    shot = {"id": "S1", "refs": ["chen"], "scene": ["front", [0.2, 0.0, 1.0, 0.7]], "frame": "Medium shot."}
    if layout is not None:
        shot["layout"] = layout
    return {"chars": {"chen": {"name": "陳老師", "look": "a teacher"}}, "masters": {"front": "an empty classroom"},
            "shots": [shot]}


class LayoutReference(unittest.TestCase):
    def test_layout_is_attached_last_and_the_crop_is_kept_apart(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "layout.png").write_bytes(b"png")
            job = codex_frames.plan(film(tmp, "layout.png"), tmp / "out", None, ["frames"])[0]
            self.assertEqual([r.name for r in job["refs"]], ["chen.png", "crop_S1.png", "layout.png"])
            self.assertEqual(job["crop"].name, "crop_S1.png")      # the auto-crop must not look at refs[-1]
            self.assertEqual(job["layout"].name, "layout.png")
            self.assertIn("From <image3> take only the camera position", job["qwen_prompt"])
            self.assertIn("image3: a blocking layout render", job["prompt"])

    def test_layout_outside_the_film_folder_or_missing_stops(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as other:
            tmp = Path(tmp)
            (Path(other) / "layout.png").write_bytes(b"png")
            for layout in (str(Path(other) / "layout.png"), "missing.png"):
                with self.assertRaises(SystemExit):
                    codex_frames.plan(film(tmp, layout), tmp / "out", None, ["frames"])

    def test_without_layout_nothing_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            job = codex_frames.plan(film(tmp, None), tmp / "out", None, ["frames"])[0]
            self.assertEqual([r.name for r in job["refs"]], ["chen.png", "crop_S1.png"])
            self.assertIsNone(job["layout"])
            self.assertNotIn("blocking layout", job["prompt"])


@unittest.skipIf(os.name == "nt", "the fake codex is a POSIX script")
class ReferencesReachCodex(unittest.TestCase):
    """What run_codex hands to a fake `codex` first on PATH."""

    def send(self, tmp: Path, refs: list) -> dict:
        (tmp / "bin").mkdir()
        fake = tmp / "bin" / "codex"
        fake.write_text(FAKE_CODEX.format(python=sys.executable, call=str(tmp / "call.json")), encoding="utf-8")
        fake.chmod(0o755)
        (tmp / "work").mkdir()
        with mock.patch.dict(os.environ, {"PATH": f"{tmp / 'bin'}{os.pathsep}{os.environ['PATH']}"}):
            codex_frames.run_codex("Draw it", tmp / "work", refs, "medium", tmp / "work" / "run.log")
        self.assertEqual([f.name for f in (tmp / "work").iterdir()], ["run.log"])
        return json.loads((tmp / "call.json").read_text(encoding="utf-8"))

    def test_a_path_with_a_comma_arrives_whole_and_the_copy_is_removed(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp).resolve()
            film_dir = tmp / "短片,第 1 集"
            film_dir.mkdir()
            refs = [film_dir / "chen.png", tmp / "layout.png"]
            for i, ref in enumerate(refs):
                ref.write_bytes(b"png%d" % i)
            call = self.send(tmp, refs)
            self.assertEqual([data for _, data in call["images"]], [b"png0".hex(), b"png1".hex()])
            self.assertEqual(call["images"][1][0], str(refs[1]))        # no comma: attached as it is
            self.assertFalse(Path(call["images"][0][0]).exists())       # the temporary copy is gone
            self.assertEqual(refs[0].read_bytes(), b"png0")
            self.assertEqual(call["task"], "Draw it")

    def test_a_comma_in_the_temporary_folder_stops_before_codex(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp).resolve()
            ref, odd = tmp / "a,b.png", tmp / "t,mp"
            ref.write_bytes(b"png")
            odd.mkdir()
            with mock.patch.object(tempfile, "tempdir", str(odd)), self.assertRaisesRegex(SystemExit, "TMPDIR"):
                self.send(tmp, [ref])
            self.assertFalse((tmp / "call.json").exists())
            self.assertEqual(list(odd.iterdir()), [])

    def test_a_missing_reference_is_passed_on_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp).resolve()
            gone = tmp / "a,b.png"
            self.assertEqual(self.send(tmp, [gone])["argv"][-2:], ["-i", str(gone)])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_TESTS_TEST_CODEX_FRAMES_LAYOUT_PY_B7C931CEFA

# local-ai-short-film/tests/test_concurrent_make.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/tests/test_concurrent_make.py")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/tests/test_concurrent_make.py" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_TESTS_TEST_CONCURRENT_MAKE_PY_6981FB95A0'
"""Two `make` runs on one film: only one speaks, nothing is paid for twice, and complete=True means every file is there."""
import contextlib
import io
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1]
TOOL = SKILL / "scripts" / "film_voice_reply.py"
sys.path.insert(0, str(SKILL / "scripts"))
import film_voice_reply as fvr  # noqa: E402

# Stands in for voice-reply (nothing is synthesized): writes a tone to --out and notes the call.
FAKE = '''
import array, math, os, sys, time, wave
from pathlib import Path
a = sys.argv
out = Path(a[a.index("--out") + 1])
time.sleep(float(os.environ.get("FAKE_SLEEP", "0")))
tmp = out.with_name(".fake-%d-%s" % (os.getpid(), out.name))
with wave.open(str(tmp), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
    hz = 200 + os.getpid() % 700
    w.writeframes(array.array("h", (int(9000 * math.sin(i * hz * 6.283 / 16000)) for i in range(12000))).tobytes())
os.replace(tmp, out)
calls = Path(os.environ["FAKE_CALLS"]); calls.mkdir(exist_ok=True)
(calls / ("%d-%d.txt" % (os.getpid(), time.time_ns()))).write_text(out.name)
print("mode=edge-file voice=V output=%s" % out)
'''
N = 4


@unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
class ConcurrentMake(unittest.TestCase):
    def setUp(self):
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.dir = Path(box.name).resolve()
        self.film = self.dir / "film"
        self.film.mkdir()
        (self.dir / "fake.py").write_text(FAKE, encoding="utf-8")
        shots = [dict(id=f"s{i:02d}", dur=4, line=dict(who="a", text=f"line {i}", at=0.5)) for i in range(N)]
        (self.film / "film.json").write_text(json.dumps(dict(voice_mode="fixed", chars={"a": {}}, shots=shots)))
        self.env = {"FAKE_CALLS": str(self.dir / "calls"), "AGENT_DATA_HOME": str(self.dir / "data"),
                    "VOICE_REPLY_CMD": shlex.join([sys.executable, str(self.dir / "fake.py")])}
        env = patch.dict(os.environ, self.env)
        env.start()
        self.addCleanup(env.stop)
        self.vr = self.film / fvr.VR_DIR
        self.argv = ["make", str(self.film), "--gender", "a=female", "--engine", "edge"]

    def calls(self):
        return len(list((self.dir / "calls").glob("*.txt"))) if (self.dir / "calls").is_dir() else 0

    def make(self, *more):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                code = fvr.main(self.argv + list(more))
            except SystemExit as stop:
                code = stop.code
        return code, out.getvalue()

    def start(self, sleep="0.2"):
        return subprocess.Popen([sys.executable, str(TOOL)] + self.argv, env={**os.environ, "FAKE_SLEEP": sleep},
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, stdin=subprocess.DEVNULL)

    def assert_whole(self):
        man = json.loads((self.vr / "manifest.json").read_text(encoding="utf-8"))
        self.assertIs(man["complete"], True)
        for i in range(N):
            self.assertEqual(man["lines"][str(i)]["sha256"], fvr.sha256(self.vr / f"line{i}.wav"))

    def test_second_make_is_refused_while_one_holds_the_lock(self):
        held, busy = fvr.make_lock(self.film)
        self.assertIsNone(busy)
        try:
            code, out = self.make()
        finally:
            held.close()
        self.assertEqual(code, 2)
        self.assertIn("另一個 make 正在跑", out)
        self.assertIn(str(os.getpid()), out)
        self.assertEqual(self.calls(), 0, "the refused run must not speak (or pay for) anything")
        code, out = self.make()                       # the lock is gone with its holder: the next run works
        self.assertEqual(code, 0, out)
        self.assertEqual(self.calls(), N)
        self.assert_whole()

    def test_two_at_once_speak_every_line_once(self):
        procs = [self.start(), self.start()]
        results = [(p.communicate()[0], p.returncode) for p in procs]
        codes = sorted(code for _, code in results)
        self.assertEqual(codes, [0, 2], results)
        loser = next(out for out, code in results if code == 2)
        self.assertIn("另一個 make 正在跑", loser)
        self.assertNotIn("Traceback", loser)
        self.assertEqual(self.calls(), N, "each line is spoken once, not once per process")
        self.assert_whole()
        self.assertEqual([p.name for p in self.vr.glob(".new-*")], [])

    def test_lock_is_released_after_a_run_in_the_same_process(self):
        self.assertEqual(self.make()[0], 0)
        self.assertEqual(self.make("--force")[0], 0)
        self.assertEqual(self.calls(), 2 * N)

    def test_dry_run_needs_no_lock_and_leaves_no_folder(self):
        code, out = self.make("--dry-run")
        self.assertEqual(code, 0, out)
        self.assertFalse(self.vr.exists())

    def test_temp_names_carry_the_process_id(self):
        seen, real = [], os.replace

        def spy(src, dst, **kw):
            seen.append(Path(src).name)
            return real(src, dst, **kw)

        with patch.object(fvr.os, "replace", spy):
            self.assertEqual(self.make()[0], 0)
        temps = [n for n in seen if n.startswith(".new-")]
        self.assertTrue(temps)
        for name in temps:
            self.assertTrue(name.startswith(f".new-{os.getpid()}-"), name)

    def test_complete_is_not_written_when_a_line_file_went_missing(self):
        real, state = fvr.write_json, {"n": 0}

        def sabotage(path, data):
            state["n"] += 1
            if state["n"] == 2:                       # after line 1 is noted, line 0 disappears (renamed, as another program would)
                os.replace(self.vr / "line0.wav", self.dir / "taken-line0.wav")
            return real(path, data)

        with patch.object(fvr, "write_json", sabotage):
            code, out = self.make()
        self.assertEqual(code, 2, out)
        self.assertIn("line0.wav", out)
        man = json.loads((self.vr / "manifest.json").read_text(encoding="utf-8"))
        self.assertIs(man["complete"], False)
        self.assertNotIn("0", man["lines"])
        self.assertFalse((self.film / "out" / "voice_picks.json").exists())
        code, out = self.make()                       # the re-run speaks only the missing line
        self.assertEqual(code, 0, out)
        self.assertEqual(self.calls(), N + 1)
        self.assert_whole()


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_TESTS_TEST_CONCURRENT_MAKE_PY_6981FB95A0

# local-ai-short-film/tests/test_edge_tts_consent.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/tests/test_edge_tts_consent.py")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/tests/test_edge_tts_consent.py" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_TESTS_TEST_EDGE_TTS_CONSENT_PY_AA3FDE98AD'
"""`colab film` on a BreezyVoice route (a film's voice_mode "fixed" lines at `voices`, a battle's `dj` with
--env DJ_TTS=breezyvoice) sends lines to Microsoft Edge-TTS: it needs --allow-edge-tts each time, and a for-profit
work ("commercial": true) is always refused (knowledge/聲音生成路由.md, 2026-11-10)."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import local_film_setup  # noqa: E402

ST = local_film_setup


class EdgeTtsConsent(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name) / "home"
        self.repo = Path(tmp.name) / "copy"
        (self.repo / "cloud").mkdir(parents=True)
        (self.repo / "cloud" / "colab_h3.py").write_text("", encoding="utf-8")
        self.home.mkdir()
        (self.home / ST.STATE_FILE).write_text(json.dumps({"upstream": {"path": str(self.repo)}, "colab_h3_region_ack": True}),
                                               encoding="utf-8")
        self.film = self.repo / "pipeline" / "x"
        self.film.mkdir(parents=True)
        self.write_film()

    def write_film(self, **extra):
        cfg = {"shots": [{"id": "S1", "line": {"who": "a", "text": "嗨", "voice_mode": "fixed"}},
                         {"id": "S2", "line": {"who": "a", "text": "好"}}], **extra}
        (self.film / "film.json").write_text(json.dumps(cfg), encoding="utf-8")

    def colab(self, *args):
        screen = io.StringIO()
        with patch.object(ST, "find_colab_cli", return_value="colab"), patch.object(ST, "colab_logged_in", return_value=True), \
                patch.object(ST, "python_312", return_value=["python3"]), patch.object(ST, "setup_guard", return_value=None), \
                patch.object(ST, "run_film", return_value=0) as run_film, contextlib.redirect_stdout(screen):
            code = ST.main(["colab", "--home", str(self.home), *args])
        return code, screen.getvalue(), run_film

    def test_fixed_lines_at_voices_need_consent(self):
        code, out, run_film = self.colab("film", "pipeline/x", "voices", "--yes")
        self.assertEqual(code, 2)
        self.assertIn("--allow-edge-tts", out)
        run_film.assert_not_called()

    def test_consent_prints_the_note_and_is_not_passed_upstream(self):
        code, out, _ = self.colab("film", "pipeline/x", "voices", "--allow-edge-tts")
        self.assertEqual(code, 3)   # went on to the cost gate
        self.assertIn(ST.EDGE_NOTE, out)
        code, out, run_film = self.colab("film", "pipeline/x", "voices", "--allow-edge-tts", "--yes")
        self.assertEqual(code, 0)
        cmd = run_film.call_args[0][1]
        self.assertNotIn("--allow-edge-tts", cmd)
        self.assertIn("voices", cmd)

    def test_commercial_is_refused_even_with_consent(self):
        self.write_film(commercial=True)
        code, out, run_film = self.colab("film", "pipeline/x", "voices", "--allow-edge-tts", "--yes")
        self.assertEqual(code, 2)
        self.assertIn("營利", out)
        run_film.assert_not_called()

    def test_other_stages_and_other_subcommands(self):
        code, out, _ = self.colab("film", "pipeline/x", "h3")
        self.assertEqual(code, 3)
        self.assertNotIn("--allow-edge-tts", out)
        code, out, _ = self.colab("keepalive", "--allow-edge-tts")
        self.assertEqual(code, 2)
        self.assertIn("只用在 film", out)

    def test_film_without_fixed_lines_needs_nothing(self):
        (self.film / "film.json").write_text(json.dumps({"shots": [{"id": "S1", "line": {"text": "嗨"}}]}), encoding="utf-8")
        self.assertEqual(ST.film_edge_tts_error(self.repo, ["film", "pipeline/x", "voices"], 0, False), (None, False))
        (self.film / "film.json").write_text(json.dumps({"voice_mode": "fixed", "shots": [{"id": "S1", "line": {"text": "嗨"}}]}),
                                             encoding="utf-8")
        why, edge = ST.film_edge_tts_error(self.repo, ["film", "pipeline/x", "voices"], 0, False)
        self.assertTrue(edge)
        self.assertIn("--allow-edge-tts", why)

    def test_battle_dj_with_breezyvoice(self):
        (self.film / "film.json").unlink()
        (self.film / "battle.json").write_text(json.dumps({"rappers": {}}), encoding="utf-8")
        rest = ["film", "pipeline/x", "dj", "audio", "--env", "DJ_TTS=breezyvoice"]
        why, edge = ST.film_edge_tts_error(self.repo, rest, 0, False)
        self.assertTrue(edge)
        self.assertIn("dj", why)
        self.assertEqual(ST.film_edge_tts_error(self.repo, rest, 0, True), (None, True))
        self.assertEqual(ST.film_edge_tts_error(self.repo, ["film", "pipeline/x", "audio", "--env=DJ_TTS=breezyvoice"], 0, False),
                         (None, False))   # audio only mixes the takes already made
        self.assertEqual(ST.film_edge_tts_error(self.repo, ["film", "pipeline/x", "dj"], 0, False), (None, False))   # Ming
        (self.film / "battle.json").write_text(json.dumps({"rappers": {}, "commercial": True}), encoding="utf-8")
        why, edge = ST.film_edge_tts_error(self.repo, rest, 0, True)
        self.assertIn("營利", why)


    def test_commercial_values(self):
        for value in (True, 1, "Commercial", "是", "營利"):
            self.assertTrue(ST.is_commercial({"commercial": value}), value)
        for value in (False, 0, None, "no", 2):
            self.assertFalse(ST.is_commercial({"commercial": value}), value)
        self.write_film(commercial="是")
        why, edge = ST.film_edge_tts_error(self.repo, ["film", "pipeline/x", "voices"], 0, True)
        self.assertIn("營利", why)

    def test_unreadable_json_stops_when_the_route_is_possible(self):
        (self.film / "film.json").write_text("{not json", encoding="utf-8")
        why, edge = ST.film_edge_tts_error(self.repo, ["film", "pipeline/x", "voices"], 0, True)
        self.assertTrue(edge)
        self.assertIn("讀不出來", why)
        self.assertEqual(ST.film_edge_tts_error(self.repo, ["film", "pipeline/x", "h3"], 0, False), (None, False))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_TESTS_TEST_EDGE_TTS_CONSENT_PY_AA3FDE98AD

# local-ai-short-film/tests/test_keep_paid_takes.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/tests/test_keep_paid_takes.py")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/tests/test_keep_paid_takes.py" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_TESTS_TEST_KEEP_PAID_TAKES_PY_A2DB10F849'
"""Speaking a line again never costs the user a take that was paid for, or a recording of their own."""
import contextlib
import io
import json
import os
import shlex
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1]
VOICE_REPLY = SKILL.parent / "voice-reply" / "scripts"
sys.path.insert(0, str(SKILL / "scripts"))
import film_voice_reply as fvr  # noqa: E402

# Stands in for voice-reply: makes a tone, then puts it at --out with voice-reply's own publish().
FAKE = '''
import array, json, math, os, sys, wave
from pathlib import Path
sys.path.insert(0, %r)
import voice_reply as vr
plan_path = Path(os.environ["FAKE_PLAN"])
plan = json.loads(plan_path.read_text())
plan["calls"] += 1
plan_path.write_text(json.dumps(plan))
a = sys.argv
out, text = Path(a[a.index("--out") + 1]), Path(a[a.index("--file") + 1]).read_text().strip()
if text in plan["fail"]:
    sys.exit("network down")
if text in plan["silent_ok"]:
    print("mode=%%s-file voice=V profile=p" %% plan["engine"]); sys.exit(0)
temp = vr.engine_temp(".voice-reply-", out.suffix, out.parent)
hz = 200 + 40 * plan["calls"]
with wave.open(str(temp), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
    w.writeframes(array.array("h", (int(9000 * math.sin(i * hz * 6.283 / 16000)) for i in range(12000))).tobytes())
vr.publish(temp, out, plan["engine"])
print("mode=%%s-file voice=V profile=p output=%%s" %% (plan["engine"], out))
'''


@unittest.skipUnless(shutil.which("ffmpeg") and (VOICE_REPLY / "voice_reply.py").is_file(), "needs ffmpeg and voice-reply")
class KeepPaidTakes(unittest.TestCase):
    def setUp(self):
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.dir = Path(box.name).resolve()
        self.film, self.plan = self.dir / "film", self.dir / "plan.json"
        self.film.mkdir()
        (self.dir / "fake.py").write_text(FAKE % str(VOICE_REPLY), encoding="utf-8")
        self.set_plan("fish")
        self.write_film("one", "two")
        env = patch.dict(os.environ, {"FAKE_PLAN": str(self.plan), "AGENT_DATA_HOME": str(self.dir / "data"),
                                      "VOICE_REPLY_CMD": shlex.join([sys.executable, str(self.dir / "fake.py")])})
        env.start()
        self.addCleanup(env.stop)
        wait = patch.object(fvr, "RETRY_WAIT", (0,))
        wait.start()
        self.addCleanup(wait.stop)
        self.vr, self.raw = self.film / fvr.VR_DIR, self.film / fvr.VR_DIR / "raw"

    def set_plan(self, engine, fail=(), silent_ok=()):
        calls = json.loads(self.plan.read_text())["calls"] if self.plan.is_file() else 0
        self.plan.write_text(json.dumps(dict(engine=engine, fail=list(fail), silent_ok=list(silent_ok), calls=calls)))

    def calls(self):
        return json.loads(self.plan.read_text())["calls"]

    def write_film(self, *texts):
        shots = [dict(id=f"s{i:02d}", dur=4, line=dict(who="a", text=t, at=0.5)) for i, t in enumerate(texts)]
        (self.film / "film.json").write_text(json.dumps(dict(voice_mode="fixed", chars={"a": {}}, shots=shots)))

    def make(self, engine="fish", *more):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = fvr.main(["make", str(self.film), "--gender", "a=female", "--engine", engine, *more])
        self.assertEqual(code, 0, out.getvalue())
        return out.getvalue()

    def kept(self, folder, name):
        return [p.read_bytes() for p in sorted(folder.glob(f"_prev/*/{name}"))]

    def test_a_changed_line_keeps_the_paid_take(self):
        self.make()
        paid, other = (self.raw / "line1.mp3").read_bytes(), (self.raw / "line0.mp3").read_bytes()
        self.write_film("one", "two again")
        said = self.make()
        self.assertEqual(self.kept(self.raw, "line1.mp3"), [paid])
        self.assertIn("_prev", said)
        self.assertEqual((self.raw / "line0.mp3").read_bytes(), other)      # an unchanged line is not spoken again
        self.assertEqual(self.calls(), 3)
        self.assertEqual(self.kept(self.vr, "line1.wav"), [])               # cut from the take that was kept

    def test_force_and_an_engine_change_keep_every_paid_take(self):
        self.make()
        first = [(self.raw / f"line{i}.mp3").read_bytes() for i in (0, 1)]
        self.make("fish", "--force")
        second = [(self.raw / f"line{i}.mp3").read_bytes() for i in (0, 1)]
        self.set_plan("edge")
        self.make("edge")
        for i in (0, 1):
            self.assertCountEqual(self.kept(self.raw, f"line{i}.mp3"), [first[i], second[i]])

    def test_a_failed_run_leaves_the_paid_take_where_it_was(self):
        self.make()
        paid, cut = (self.raw / "line1.mp3").read_bytes(), (self.vr / "line1.wav").read_bytes()
        self.write_film("one", "two again")
        for plan in (dict(fail=["two again"]), dict(silent_ok=["two again"])):    # stopped; said ok but wrote nothing
            self.set_plan("fish", **plan)
            with self.assertRaises(SystemExit):
                self.make()
            self.assertEqual((self.raw / "line1.mp3").read_bytes(), paid)
            self.assertEqual((self.vr / "line1.wav").read_bytes(), cut)

    def test_free_takes_do_not_pile_up(self):
        self.set_plan("edge")
        self.make("edge")
        self.make("edge", "--force")
        self.assertFalse((self.raw / "_prev").exists() or (self.vr / "_prev").exists())

    def test_the_users_own_recording_is_set_aside(self):
        self.set_plan("edge")
        self.make("edge")
        (self.vr / "line0.wav").write_bytes(b"my own voice")
        self.make("edge")
        self.assertEqual(self.kept(self.vr, "line0.wav"), [b"my own voice"])
        self.assertEqual(fvr.wav_info(self.vr / "line0.wav")["sr"], fvr.SR)

    def test_a_finished_line_whose_take_is_gone_is_set_aside(self):
        self.make()
        cut = (self.vr / "line0.wav").read_bytes()
        (self.raw / "line0.mp3").unlink()
        self.make("fish", "--force")
        self.assertEqual(self.kept(self.vr, "line0.wav"), [cut])
        self.assertEqual(self.kept(self.vr, "line1.wav"), [])

    def test_ctrl_c_keeps_the_lines_already_paid_for(self):
        real = fvr.synth

        def stop_at_two(vr, engine, gender, opts, text_file, raw):
            if text_file.read_text().strip() == "two":
                raise KeyboardInterrupt
            return real(vr, engine, gender, opts, text_file, raw)

        with patch.object(fvr, "synth", stop_at_two), self.assertRaises(KeyboardInterrupt):
            self.make()
        self.assertEqual(self.calls(), 1)
        self.assertIn("skip line0", self.make())
        self.assertEqual(self.calls(), 2)

    def test_a_stopped_force_run_does_not_take_free_lines_for_recordings(self):
        self.write_film("one", "two", "three")
        self.set_plan("edge")
        self.make("edge")
        for _ in range(2):
            self.set_plan("edge", fail=["two"])
            with self.assertRaises(SystemExit):
                self.make("edge", "--force")
            self.set_plan("edge")
            self.assertIn("skip line0", self.make("edge"))
        self.write_film("one", "two")                        # a line leaves the film and comes back
        self.make("edge")
        self.write_film("one", "two", "three")
        self.make("edge")
        self.assertFalse((self.vr / "_prev").exists() or (self.raw / "_prev").exists())

    def test_a_killed_run_has_noted_every_finished_line(self):
        real = fvr.synth
        seen = []

        def look(vr, engine, gender, opts, text_file, raw):
            man = self.vr / "manifest.json"
            seen.append(sorted(json.loads(man.read_text())["lines"]) if man.is_file() else [])
            return real(vr, engine, gender, opts, text_file, raw)

        with patch.object(fvr, "synth", look):
            self.make()
        self.assertEqual(seen, [[], ["0"]])
        self.assertIs(json.loads((self.vr / "manifest.json").read_text())["complete"], True)

    def test_a_recording_is_kept_even_when_prev_cannot_be_a_folder(self):
        self.set_plan("edge")
        self.make("edge")
        (self.vr / "_prev").write_text("in the way")
        (self.vr / "line0.wav").write_bytes(b"my own voice")
        self.make("edge")
        self.assertEqual([f.read_bytes() for f in self.vr.glob("line0.before-*.wav")], [b"my own voice"])

    def test_a_clone_keeps_its_paid_take_and_a_failure_deletes_nothing(self):
        self.raw.mkdir(parents=True)
        raw, text = self.raw / "line0.wav", self.raw / "line0.txt"
        c = dict(profile="p", engine="fish", gender="female", local_only=False)
        vr = fvr.voice_reply_cmd()
        text.write_text("one")
        self.assertEqual(fvr.synth_clone(vr, c, text, raw)[1], "fish")
        paid = raw.read_bytes()
        self.set_plan("fish", fail=["one"])
        self.assertIsInstance(fvr.synth_clone(vr, c, text, raw), str)
        self.assertEqual(raw.read_bytes(), paid)
        self.set_plan("fish")
        with contextlib.redirect_stdout(io.StringIO()):
            fvr.synth_clone(vr, c, text, raw)
        self.assertEqual(self.kept(self.raw, "line0.wav"), [paid])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_TESTS_TEST_KEEP_PAID_TAKES_PY_A2DB10F849

# local-ai-short-film/tests/test_runtime_preflight.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/tests/test_runtime_preflight.py")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/tests/test_runtime_preflight.py" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_TESTS_TEST_RUNTIME_PREFLIGHT_PY_F219677AD7'
"""The Windows runtime runs upstream make_film.py voices / make_battle.py dj directly. `runtime-preflight` is the
consent gate to run first (Edge-TTS answer keys: knowledge/聲音生成路由.md, 2026-11-10); the Groq picker, which
upstream calls after BreezyVoice has spoken, refuses to go on without the dated consent it writes."""
from __future__ import annotations

import contextlib
import datetime as dt
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import groq_pick  # noqa: E402
import local_film_setup  # noqa: E402

ST = local_film_setup


def quiet(argv):
    screen = io.StringIO()
    with contextlib.redirect_stdout(screen):
        code = ST.main(argv)
    return code, screen.getvalue()


class RuntimePreflight(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.film = Path(tmp.name) / "film"
        self.film.mkdir()
        self.write({"voice_mode": "fixed", "shots": [{"id": "S1", "line": {"who": "a", "text": "嗨"}}]})

    def write(self, cfg, name="film.json"):
        (self.film / name).write_text(cfg if isinstance(cfg, str) else json.dumps(cfg), encoding="utf-8")

    def marker(self):
        return self.film / ST.EDGE_CONSENT_FILE

    def test_fixed_lines_need_consent_and_consent_writes_the_marker(self):
        code, out = quiet(["runtime-preflight", str(self.film), "voices"])
        self.assertEqual(code, 2)
        self.assertIn("--allow-edge-tts", out)
        self.assertFalse(self.marker().exists())
        code, out = quiet(["runtime-preflight", str(self.film), "voices", "--allow-edge-tts"])
        self.assertEqual(code, 0)
        self.assertIn(ST.EDGE_NOTE, out)
        record = json.loads(self.marker().read_text(encoding="utf-8"))
        self.assertEqual(record["date"], dt.date.today().isoformat())
        self.assertEqual(record["stages"], ["voices"])

    def test_no_stage_means_every_stage(self):
        self.assertEqual(quiet(["runtime-preflight", str(self.film)])[0], 2)

    def test_stages_without_the_route_pass(self):
        code, out = quiet(["runtime-preflight", str(self.film), "h3", "edl"])
        self.assertEqual(code, 0)
        self.assertFalse(self.marker().exists())
        self.write({"shots": [{"id": "S1", "line": {"text": "嗨"}}]})   # h3_ref: voices only designs reference voices
        self.assertEqual(quiet(["runtime-preflight", str(self.film), "voices"])[0], 0)

    def test_commercial_and_unreadable_json_stop_even_with_consent(self):
        for value in (True, 1, "Commercial", "是", "營利"):
            self.write({"voice_mode": "fixed", "commercial": value, "shots": [{"line": {"text": "嗨"}}]})
            code, out = quiet(["runtime-preflight", str(self.film), "voices", "--allow-edge-tts"])
            self.assertEqual(code, 2, value)
            self.assertIn("營利", out)
        self.write("{broken")
        code, out = quiet(["runtime-preflight", str(self.film), "voices", "--allow-edge-tts"])
        self.assertEqual(code, 2)
        self.assertIn("讀不出來", out)
        self.assertFalse(self.marker().exists())

    def test_unknown_stage_and_missing_json(self):
        self.assertEqual(quiet(["runtime-preflight", str(self.film), "voice"])[0], 2)
        (self.film / "film.json").unlink()
        self.assertEqual(quiet(["runtime-preflight", str(self.film), "voices"])[0], 2)

    def test_battle_dj_reads_dj_tts_from_the_environment_or_env(self):
        (self.film / "film.json").unlink()
        self.write({"rappers": {}}, "battle.json")
        with patch.dict(os.environ, {"DJ_TTS": "ming"}):
            self.assertEqual(quiet(["runtime-preflight", str(self.film), "dj"])[0], 0)
            self.assertEqual(quiet(["runtime-preflight", str(self.film), "dj", "--env", "DJ_TTS=breezyvoice"])[0], 2)
        with patch.dict(os.environ, {"DJ_TTS": "breezyvoice"}):
            self.assertEqual(quiet(["runtime-preflight", str(self.film), "dj"])[0], 2)
            self.assertEqual(quiet(["runtime-preflight", str(self.film), "audio"])[0], 0)
            self.assertEqual(quiet(["runtime-preflight", str(self.film), "dj", "--allow-edge-tts"])[0], 0)
        self.assertTrue(self.marker().exists())

    def test_battle_dj_needs_an_explicit_dj_tts(self):
        (self.film / "film.json").unlink()
        self.write({"rappers": {}}, "battle.json")
        with patch.dict(os.environ):
            os.environ.pop("DJ_TTS", None)
            for argv in (["dj"], ["songs", "dj", "audio"], []):
                code, out = quiet(["runtime-preflight", str(self.film), *argv])
                self.assertEqual(code, 2, argv)
                self.assertIn("--env DJ_TTS=ming", out)
            self.assertEqual(quiet(["runtime-preflight", str(self.film), "audio"])[0], 0)   # no dj: nothing to say
            self.assertEqual(quiet(["runtime-preflight", str(self.film), "dj", "--env", "DJ_TTS=ming"])[0], 0)
            self.assertFalse(self.marker().exists())

    def test_custom_json_is_the_one_checked(self):
        self.write({"shots": []})
        self.write({"voice_mode": "fixed", "shots": [{"line": {"text": "嗨"}}]}, "film_v2.json")
        self.assertEqual(quiet(["runtime-preflight", str(self.film), "voices", "--film", "film_v2.json"])[0], 2)
        self.assertEqual(quiet(["runtime-preflight", str(self.film), "voices"])[0], 0)


class GroqPickerSecondLine(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.film = Path(tmp.name) / "film"
        (self.film / "out").mkdir(parents=True)
        (self.film / "film.json").write_text(json.dumps({"voice_mode": "fixed", "shots": [{"line": {"text": "嗨"}}]}),
                                             encoding="utf-8")
        self.spec = self.film / "out" / "bv.json"
        self.spec.write_text("{}", encoding="utf-8")

    def consent(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(ST.main(["runtime-preflight", str(self.film), "voices", "--allow-edge-tts"]), 0)

    def test_no_marker_wrong_day_changed_json_or_commercial_stop(self):
        self.assertIn("找不到", groq_pick.consent_error(str(self.spec)))
        self.consent()
        self.assertIsNone(groq_pick.consent_error(str(self.spec)))
        self.assertIn("不是今天", groq_pick.consent_error(str(self.spec), today="2000-01-01"))
        (self.film / "film.json").write_text(json.dumps({"voice_mode": "fixed", "shots": []}), encoding="utf-8")
        self.assertIn("改過", groq_pick.consent_error(str(self.spec)))
        (self.film / "film.json").write_text(json.dumps({"commercial": "是"}), encoding="utf-8")
        self.assertIn("營利", groq_pick.consent_error(str(self.spec)))

    def test_four_levels_up_and_the_search_stops_at_the_film_folder(self):
        deep = self.film / "out" / "voice" / "bv" / "s.json"
        deep.parent.mkdir(parents=True)
        deep.write_text("{}", encoding="utf-8")
        self.consent()
        self.assertIsNone(groq_pick.consent_error(str(deep)))
        (self.film / ST.EDGE_CONSENT_FILE).rename(self.film.parent / ST.EDGE_CONSENT_FILE)   # above the film folder
        self.assertIn("找不到", groq_pick.consent_error(str(self.spec)))

    def test_other_jsons_in_the_folder(self):
        (self.film / "film_v2.json").write_text(json.dumps({"shots": []}), encoding="utf-8")
        self.consent()
        self.assertIsNone(groq_pick.consent_error(str(self.spec)))   # recorded at consent, unchanged
        (self.film / "film_v2.json").write_text(json.dumps({"shots": [], "x": 1}), encoding="utf-8")
        self.assertIn("runtime-preflight --film", groq_pick.consent_error(str(self.spec)))
        self.consent()
        (self.film / "battle_x.json").write_text("{}", encoding="utf-8")   # added after the consent
        self.assertIn("無法確認上游用哪份 json", groq_pick.consent_error(str(self.spec)))
        (self.film / "battle_x.json").unlink()
        (self.film / "film_v2.json").write_text(json.dumps({"commercial": "Commercial"}), encoding="utf-8")
        self.consent()
        self.assertIn("營利", groq_pick.consent_error(str(self.spec)))

    def test_old_marker_without_the_json_list(self):
        self.consent()
        marker = self.film / ST.EDGE_CONSENT_FILE
        record = json.loads(marker.read_text(encoding="utf-8"))
        record.pop("all_json")
        marker.write_text(json.dumps(record), encoding="utf-8")
        self.assertIsNone(groq_pick.consent_error(str(self.spec)))
        (self.film / "film_v2.json").write_text("{}", encoding="utf-8")
        self.assertIsNotNone(groq_pick.consent_error(str(self.spec)))

    def test_dj_tts_must_match_the_consent(self):
        (self.film / "film.json").unlink()
        (self.film / "battle.json").write_text(json.dumps({"rappers": {}}), encoding="utf-8")
        with patch.dict(os.environ):
            os.environ.pop("DJ_TTS", None)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(ST.main(["runtime-preflight", str(self.film), "dj", "--env", "DJ_TTS=breezyvoice",
                                          "--allow-edge-tts"]), 0)
            self.assertEqual(json.loads((self.film / ST.EDGE_CONSENT_FILE).read_text(encoding="utf-8"))["dj_tts"], "breezyvoice")
            self.assertIn("DJ_TTS", groq_pick.consent_error(str(self.spec)))   # upstream got no DJ_TTS this time
            os.environ["DJ_TTS"] = "ming"
            self.assertIn("DJ_TTS", groq_pick.consent_error(str(self.spec)))
            os.environ["DJ_TTS"] = "breezyvoice"
            self.assertIsNone(groq_pick.consent_error(str(self.spec)))

    def test_main_stops_before_the_upstream_picker_is_loaded(self):
        sys.modules.pop("breezyvoice_pick_local", None)
        with patch.object(sys, "argv", ["breezyvoice_pick.py", str(self.spec)]), contextlib.redirect_stdout(io.StringIO()) as out, \
                self.assertRaises(SystemExit) as stop:
            groq_pick.main()
        self.assertEqual(stop.exception.code, 2)
        self.assertIn("runtime-preflight", out.getvalue())
        self.assertNotIn("breezyvoice_pick_local", sys.modules)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_TESTS_TEST_RUNTIME_PREFLIGHT_PY_F219677AD7

# local-ai-short-film/tests/test_timing_and_guard.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/tests/test_timing_and_guard.py")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/tests/test_timing_and_guard.py" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_TESTS_TEST_TIMING_AND_GUARD_PY_184DF8F840'
import argparse
import ast
import contextlib
import hashlib
import io
import json
import re
import shutil
import sys
import tempfile
import threading
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import film_voice_reply
import local_film_setup


class ColabFilmOutcomeTests(unittest.TestCase):
    def run_film(self, lines, log, code=0, pending_before=False, prepared="ready", session="h3"):
        class FakeProcess:
            stdout = iter(lines)

            def wait(self):
                return code

        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            (folder / "out").mkdir()
            home = folder / "home"
            pending = local_film_setup.film_pending_file(home, folder, folder)
            if pending_before:
                pending.parent.mkdir(parents=True)
                pending.write_text("earlier", encoding="utf-8")
            screen = io.StringIO()
            with patch.object(local_film_setup.subprocess, "Popen", return_value=FakeProcess()) as popen, \
                    patch.object(local_film_setup, "keep_awake"), \
                    patch.object(local_film_setup, "prepare_film_log", return_value=prepared), \
                    patch.object(local_film_setup, "colab_env", return_value={}), \
                    patch.object(local_film_setup, "fetch_film_log", return_value=log) as fetch, \
                    patch.object(local_film_setup, "pull_film", return_value=5) as pull, \
                    contextlib.redirect_stdout(screen):
                result = local_film_setup.run_film("colab", ["x"], folder, None, session, folder, home)
            saved = folder / "out" / "film.log"
            self.pending_left = pending.is_file()
            self.pending_info = json.loads(pending.read_text(encoding="utf-8")) if self.pending_left and not pending_before else None
            self.started = popen.called
            self.pull_call = pull.call_args
            return result, screen.getvalue(), saved.read_text(encoding="utf-8") if saved.exists() else None, fetch.called, pull.called

    def test_failed_stage_returns_nonzero_and_shows_the_reason(self):
        result, screen, saved, _, _ = self.run_film(["    FILM_EXIT 1\n", "[film] done\n"], "鏡頭時間反掉：L06\nFILM_EXIT 1\n")
        self.assertEqual(result, 1)
        self.assertIn("鏡頭時間反掉：L06", screen)
        self.assertIn("鏡頭時間反掉", saved)

    def test_clean_run_keeps_upstream_code_and_saves_the_log(self):
        result, _, saved, _, pulled = self.run_film(["    FILM_EXIT 0\n"], "⚠ 兩首 BPM 不同\nFILM_EXIT 0\n")
        self.assertEqual(result, 0)
        self.assertIn("BPM", saved)
        self.assertFalse(pulled)

    def test_shots_that_were_not_made_stop_the_run(self):
        result, screen, _, _, _ = self.run_film(["    FILM_EXIT 0\n"], "失敗： ['L06']（看 out/h3/<鏡>/run_err.txt）\nFILM_EXIT 0\n")
        self.assertEqual(result, 1)
        self.assertIn("L06", screen)

    def test_failure_is_reported_even_without_the_log(self):
        result, screen, saved, _, _ = self.run_film(["    FILM_EXIT 3\n"], None)
        self.assertEqual(result, 1)
        self.assertIn("抓不到", screen)
        self.assertIsNone(saved)

    def test_clean_exit_without_the_log_still_stops(self):
        result, screen, _, _, _ = self.run_film(["    FILM_EXIT 0\n"], None)
        self.assertEqual(result, 1)
        self.assertIn("人工看過 out/", screen)

    def test_upstream_giving_up_hands_over_to_pull_instead_of_a_rerun(self):
        cases = (["    Traceback (most recent call last):\n", "VM 上失敗了，看上面的訊息（完整記錄在 VM 的 /content/film.log）\n"],
                 ["等太久（120 分鐘）還沒完成：/content/film.log\n"],
                 ["    FILM_EXIT 0\n", "下載失敗：/content/film_out.zip\n"])
        for lines in cases:
            with self.subTest(lines=lines[-1]):
                result, screen, _, _, pulled = self.run_film(lines, "x\nFILM_EXIT 0\n", code=1)
                self.assertTrue(pulled)
                self.assertEqual(result, 5)
                self.assertIn("沒有把 out/ 帶回本機", screen)

    def test_upstream_time_limit_means_one_more_look(self):
        self.run_film(["等太久（120 分鐘）還沒完成：/content/film.log\n"], None, code=1)
        self.assertEqual(self.pull_call.kwargs, {"minutes": 1, "expect_run": True})
        self.run_film(["VM 上失敗了，看上面的訊息\n"], None, code=1)
        self.assertEqual(self.pull_call.kwargs, {"minutes": 120, "expect_run": True})

    def test_follow_up_wait_counts_the_time_since_the_upload(self):
        clock = [0.0, 50 * 60.0]
        with patch.object(local_film_setup.time, "monotonic", side_effect=lambda: clock.pop(0) if len(clock) > 1 else clock[0]):
            self.run_film(["[film] 上傳 pipeline/x（1.0 MB；VM 上已有的 0 個檔跳過）…\n", "VM 上失敗了，看上面的訊息\n"], None, code=1)
        self.assertEqual(self.pull_call.kwargs, {"minutes": 70, "expect_run": True})

    def test_stand_in_shots_stop_the_run(self):
        result, screen, _, _, _ = self.run_film(["    FILM_EXIT 0\n"], "⚠ 這 2 鏡還沒有 H3，用首幀／鏡號代替：L06 L07\nFILM_EXIT 0\n")
        self.assertEqual(result, 1)
        self.assertIn("L06 L07", screen)

    def test_run_stopped_before_the_stages_keeps_upstream_code(self):
        result, _, _, fetched, pulled = self.run_film(["--env 格式要 KEY=VALUE（不能有引號）：x\n"], "x", code=7)
        self.assertEqual(result, 7)
        self.assertFalse(fetched)
        self.assertFalse(pulled)
        self.assertFalse(self.pending_left)

    def test_upload_leaves_a_mark_until_out_is_back(self):
        upload = "[film] 上傳 pipeline/x（1.0 MB；VM 上已有的 0 個檔跳過）…\n"
        self.run_film([upload, "    FILM_EXIT 0\n"], "FILM_EXIT 0\n")
        self.assertFalse(self.pending_left)
        _, screen, _, _, _ = self.run_film([upload, "Colab 機器已經不在了（閒置約 20 分鐘會被收回）。重新執行 start。\n"], None, code=1)
        self.assertTrue(self.pending_left)
        self.assertIn("colab pull", screen)
        self.assertIn("out/ 沒有同步回本機", screen)
        self.assertEqual(self.pending_info["session"], "h3")
        self.assertEqual(self.pending_info["film"], ".")
        self.run_film([upload, "上傳失敗：/tmp/film.zip\n"], None, code=1)
        self.assertFalse(self.pending_left)
        self.run_film(["--env 格式要 KEY=VALUE（不能有引號）：x\n"], None, code=1, pending_before=True)
        self.assertTrue(self.pending_left)

    def test_film_does_not_start_unless_the_machine_is_free(self):
        for state, words in (("running", "沒跑完"), ("gone", "機器不在"), ("unreachable", "連不上")):
            with self.subTest(state=state):
                result, screen, _, fetched, pulled = self.run_film(["    FILM_EXIT 0\n"], "FILM_EXIT 0\n", prepared=state)
                self.assertEqual(result, 2)
                self.assertIn(words, screen)
                self.assertFalse(self.started)
                self.assertFalse(fetched or pulled)

    def test_preparing_the_log_reads_each_answer(self):
        for answer, expected in ((None, "unreachable"), ("", "gone"), ("RUNNING\n", "running"), ("READY\n", "ready")):
            with self.subTest(answer=answer), patch.object(local_film_setup, "colab_exec", return_value=answer) as run:
                self.assertEqual(local_film_setup.prepare_film_log("colab", "h3"), expected)
            self.assertIn("film.prev.log", run.call_args[0][2])

    def test_stop_waits_for_films_on_that_machine(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            self.assertIsNone(local_film_setup.stop_pending_error(home, "h3"))
            (home / "film-pending").mkdir()
            (home / "film-pending" / "pipeline__x.json").write_text(json.dumps({"session": "a", "film": "pipeline/x"}), encoding="utf-8")
            self.assertIsNone(local_film_setup.stop_pending_error(home, "h3"))
            self.assertIn("colab --name a pull pipeline/x", local_film_setup.stop_pending_error(home, "a"))
            (home / "film-pending" / "pipeline__y.json").write_text("not json", encoding="utf-8")
            self.assertIn("pipeline__y.json", local_film_setup.stop_pending_error(home, "h3"))

    def test_new_film_waits_for_the_last_one_to_come_back(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "x"
            film.mkdir(parents=True)
            home = repo / "home"
            self.assertIsNone(local_film_setup.film_pending_error(home, repo, film))
            pending = local_film_setup.film_pending_file(home, repo, film)
            pending.parent.mkdir(parents=True)
            pending.write_text("session h3", encoding="utf-8")
            self.assertIn("colab pull pipeline/x", local_film_setup.film_pending_error(home, repo, film))
            other = repo / "pipeline" / "y"
            other.mkdir()
            pending.write_text(json.dumps({"session": "h3", "film": "pipeline/x"}), encoding="utf-8")
            self.assertIn("pipeline/x 還沒把 out/ 拿回本機", local_film_setup.film_pending_error(home, repo, other, "h3"))
            self.assertIsNone(local_film_setup.film_pending_error(home, repo, other, "a"))


    def test_running_film_hint_names_the_machine(self):
        result, screen, *_ = self.run_film([], "", prepared="running", session="x")
        self.assertEqual(result, 2)
        self.assertFalse(self.started)
        self.assertIn("local_film_setup.py colab --name x pull <那支片的資料夾>", screen)
        self.assertNotRegex(screen, r"local_film_setup\.py colab (start|stop|pull|batch-pull|forget)")

    def test_interrupted_upload_hint_names_the_machine(self):
        _, screen, *_ = self.run_film(["[colab] stopped\n"], "", code=1, pending_before=True, session="x")
        self.assertIn("local_film_setup.py colab --name x pull ", screen)
        self.assertNotRegex(screen, r"local_film_setup\.py colab (start|stop|pull|batch-pull|forget)")


    def test_battle_film_pushes_changed_voice_files_first(self):
        class FakeProcess:
            stdout = iter([])

            def wait(self):
                return 0

        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            (folder / "battle.json").write_text("{}", encoding="utf-8")
            calls, pushed = [], True
            with patch.object(local_film_setup, "prepare_film_log", return_value="ready"), \
                    patch.object(local_film_setup, "push_voice_edits", side_effect=lambda *a: calls.append("push") or pushed), \
                    patch.object(local_film_setup.subprocess, "Popen", side_effect=lambda *a, **k: calls.append("film") or FakeProcess()), \
                    patch.object(local_film_setup, "keep_awake"), patch.object(local_film_setup, "colab_env", return_value={}), \
                    patch.object(local_film_setup, "fetch_film_log", return_value=""), \
                    contextlib.redirect_stdout(io.StringIO()):
                local_film_setup.run_film("colab", ["x"], folder, None, "h3", folder, folder / "home")
                self.assertEqual(calls, ["push", "film"])
                calls, pushed = [], False  # could not compare with the VM: no film
                self.assertEqual(local_film_setup.run_film("colab", ["x"], folder, None, "h3", folder, folder / "home"), 2)
                self.assertEqual(calls, ["push"])

    def test_push_removes_only_vm_copies_that_differ(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary) / "copy"
            ming = repo / "pipeline" / "b" / "out" / "voice" / "ming"
            (ming / "cand").mkdir(parents=True)
            vm_ming = Path(temporary) / "vm" / "out" / "voice" / "ming"
            vm_ming.mkdir(parents=True)
            same_length = {  # name: (here, on the VM)
                "dj_align.json": ('{"open": [["新", 0.1, 0.4]]}', '{"open": [["舊", 0.5, 0.9]]}'),
                "dj_align_orig.json": ('{"open": [["新", 0.1, 0.4]]}', '{"open": [["新", 0.1, 0.4]]}'),
                "dj_verdict.wav": ("pause after 下毒", "pause after 是誰"),  # a pause moved to another word
            }
            for name, (here, there) in same_length.items():
                (ming / name).write_text(here, encoding="utf-8")
                (vm_ming / name).write_text(there, encoding="utf-8")
            (ming / "cand" / "dj_open_s1.wav").write_text("only here", encoding="utf-8")
            (vm_ming / "dj_verdict_orig.wav").write_text("moved aside here", encoding="utf-8")  # dj_redo.py set it aside
            (vm_ming / "cand_trunc").mkdir()
            (vm_ming / "cand_trunc" / "dj_verdict_s5.wav").write_text("moved aside here", encoding="utf-8")
            (vm_ming / "cand").mkdir()
            for where in (ming, vm_ming):
                (where / "cand" / "dj_end_s1.wav").write_text("same on both", encoding="utf-8")

            def run_on_vm(cli, session, code, marker, tries=3):
                code = code.replace(json.dumps("/content/repo/pipeline/b"), json.dumps(str(vm_ming.parents[2])))
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    exec(code, {})
                return out.getvalue().split(marker, 1)[1]

            with patch.object(local_film_setup, "colab_exec", side_effect=run_on_vm), contextlib.redirect_stdout(io.StringIO()) as screen:
                local_film_setup.push_voice_edits("colab", "h3", repo, repo / "pipeline" / "b")
            self.assertFalse((vm_ming / "dj_align.json").exists())
            self.assertFalse((vm_ming / "dj_verdict.wav").exists())
            self.assertTrue((vm_ming / "dj_align_orig.json").exists())
            self.assertFalse((vm_ming / "dj_verdict_orig.wav").exists())
            self.assertFalse((vm_ming / "cand_trunc" / "dj_verdict_s5.wav").exists())
            self.assertTrue((vm_ming / "cand" / "dj_end_s1.wav").exists())
            self.assertIn("out/voice/ming/dj_verdict.wav", screen.getvalue())
            self.assertIn("out/voice/ming/cand_trunc/dj_verdict_s5.wav", screen.getvalue())
            with patch.object(local_film_setup, "colab_exec", return_value=""), contextlib.redirect_stdout(io.StringIO()) as screen:
                self.assertFalse(local_film_setup.push_voice_edits("colab", "h3", repo, repo / "pipeline" / "b"))
            self.assertIn("雲端機器不在", screen.getvalue())
            for answer in ("not json", "{}", "\n"):
                with self.subTest(answer=answer), patch.object(local_film_setup, "colab_exec", return_value=answer), \
                        contextlib.redirect_stdout(io.StringIO()) as screen:
                    self.assertFalse(local_film_setup.push_voice_edits("colab", "h3", repo, repo / "pipeline" / "b"))
                    self.assertIn("看不懂", screen.getvalue())
            with patch.object(local_film_setup, "colab_exec", return_value=None), contextlib.redirect_stdout(io.StringIO()) as screen:
                self.assertFalse(local_film_setup.push_voice_edits("colab", "h3", repo, repo / "pipeline" / "b"))
            self.assertIn("沒辦法比對", screen.getvalue())
            with patch.object(local_film_setup.Path, "read_bytes", side_effect=PermissionError("locked")), \
                    patch.object(local_film_setup, "colab_exec") as run, contextlib.redirect_stdout(io.StringIO()) as screen:
                self.assertFalse(local_film_setup.push_voice_edits("colab", "h3", repo, repo / "pipeline" / "b"))
            self.assertIn("讀不了這台", screen.getvalue())
            self.assertFalse(run.called)
            shutil.rmtree(ming.parents[1])
            with patch.object(local_film_setup, "colab_exec") as run:
                self.assertTrue(local_film_setup.push_voice_edits("colab", "h3", repo, repo / "pipeline" / "b"))
            self.assertFalse(run.called)  # no out/voice/ming here at all: nothing to compare


class ColabPullTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.repo = Path(temporary.name) / "copy"
        self.film = self.repo / "pipeline" / "x"
        (self.film / "out" / "h3" / "L06").mkdir(parents=True)
        (self.film / "out" / "h3" / "L06" / "clip.mp4").write_bytes(b"old")
        self.home = Path(temporary.name) / "home"
        self.pending = local_film_setup.film_pending_file(self.home, self.repo, self.film)

    def pull(self, state, log, synced=True, session="h3", **options):
        self.pending.parent.mkdir(parents=True, exist_ok=True)
        self.pending.write_text("session h3", encoding="utf-8")
        with patch.object(local_film_setup, "wait_for_film_end", return_value=(state, log)), \
                patch.object(local_film_setup, "sync_film_out", return_value=synced) as sync, \
                patch.object(local_film_setup, "keep_awake"), \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            code = local_film_setup.pull_film("colab", session, self.repo, self.film, self.home, **options)
        saved = self.film / "out" / "film.log"
        return code, screen.getvalue(), sync.called, saved.read_text(encoding="utf-8") if saved.exists() else None

    def test_finished_run_comes_back_and_is_judged(self):
        code, screen, synced, saved = self.pull("ended", "ok\nFILM_EXIT 0\n")
        self.assertEqual(code, 0)
        self.assertTrue(synced)
        self.assertIn("已同步回", screen)
        self.assertIn("FILM_EXIT 0", saved)
        self.assertFalse(self.pending.is_file())
        code, screen, _, _ = self.pull("ended", "h3 error\nFILM_EXIT 1\n")
        self.assertEqual(code, 1)
        self.assertIn("h3 error", screen)

    def test_failed_download_says_pull_again_not_film(self):
        code, screen, _, _ = self.pull("ended", "FILM_EXIT 0\n", synced=False, session="a")
        self.assertEqual(code, 1)
        self.assertIn("不要重跑 film", screen)
        self.assertIn("colab --name a pull pipeline/x", screen)
        self.assertTrue(self.pending.is_file())

    def test_unfinished_run_is_not_synced(self):
        code, screen, synced, saved = self.pull("timeout", "still going\n")
        self.assertEqual(code, 1)
        self.assertFalse(synced)
        self.assertIn("colab pull pipeline/x", screen)
        self.assertIn("閒置約 20 分鐘", screen)
        self.assertIn("扣單元", screen)
        self.assertIn("film-pending/", screen)
        self.assertIn("still going", saved)
        self.assertTrue(self.pending.is_file())
        code, screen, synced, _ = self.pull("unreachable", None)
        self.assertEqual(code, 1)
        self.assertFalse(synced)
        self.assertIn("colab status", screen)
        self.assertTrue(self.pending.is_file())

    def test_machine_gone_or_without_a_log(self):
        code, screen, synced, _ = self.pull("gone", None)
        self.assertEqual(code, 1)
        self.assertFalse(synced)
        self.assertIn("已經不在", screen)
        self.assertFalse(self.pending.is_file())
        code, screen, synced, _ = self.pull("none", None)
        self.assertEqual(code, 0)
        self.assertFalse(synced)
        self.assertFalse(self.pending.is_file())
        self.assertIn("已經沒了", screen)
        code, screen, synced, _ = self.pull("none", None, expect_run=True)
        self.assertEqual(code, 1)
        self.assertIn("開跑那一步沒成功", screen)
        self.assertIn("out/ 沒有同步回本機", screen)

    def test_waiting_retries_failed_reads_and_stops_at_the_end_marker(self):
        reads = [("ok", "running\n"), ("unreachable", None), ("ok", "running\nFILM_EXIT 0\n")]
        with patch.object(local_film_setup.time, "sleep") as sleep, \
                patch.object(local_film_setup, "read_film_log", side_effect=reads):
            self.assertEqual(local_film_setup.wait_for_film_end("colab", "h3"), ("ended", "running\nFILM_EXIT 0\n"))
        self.assertEqual(sleep.call_count, 2)
        with patch.object(local_film_setup.time, "sleep"), \
                patch.object(local_film_setup, "read_film_log", return_value=("unreachable", None)) as read:
            self.assertEqual(local_film_setup.wait_for_film_end("colab", "h3", minutes=3), ("timeout", None))
        self.assertEqual(read.call_count, 3)
        with patch.object(local_film_setup.time, "sleep"), \
                patch.object(local_film_setup, "read_film_log", return_value=("unreachable", None)) as read:
            self.assertEqual(local_film_setup.wait_for_film_end("colab", "h3"), ("unreachable", None))
        self.assertEqual(read.call_count, 5)
        reads = [("ok", "running\n")] + [("unreachable", None)] * 8 + [("ok", "running\nFILM_EXIT 0\n")]
        with patch.object(local_film_setup.time, "sleep"), patch.object(local_film_setup, "read_film_log", side_effect=reads):
            self.assertEqual(local_film_setup.wait_for_film_end("colab", "h3")[0], "ended")
        with patch.object(local_film_setup.time, "sleep"), \
                patch.object(local_film_setup, "read_film_log", side_effect=[("ok", "running\n"), ("gone", None)]):
            self.assertEqual(local_film_setup.wait_for_film_end("colab", "h3"), ("gone", "running\n"))

    def test_log_reader_tells_the_states_apart(self):
        for answer, expected in ((None, ("unreachable", None)), ("", ("gone", None)), ("-\n\n", ("none", None)),
                                 ("|\nline\nFILM_EXIT 0\n", ("ok", "line\nFILM_EXIT 0\n")), ("|\n\n", ("ok", ""))):
            with self.subTest(answer=answer), patch.object(local_film_setup, "colab_exec", return_value=answer):
                self.assertEqual(local_film_setup.read_film_log("colab", "h3"), expected)

    def test_a_film_whose_shell_is_gone_is_dead_not_running(self):
        with patch.object(local_film_setup, "colab_exec", return_value="|!\npartial\n"):
            self.assertEqual(local_film_setup.read_film_log("colab", "h3"), ("dead", "partial\n"))
        with patch.object(local_film_setup, "colab_exec", return_value=None) as run:
            local_film_setup.read_film_log("colab", "h3")
        sent = run.call_args[0][2]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            fake = root / "pgrep"
            fake.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
            fake.chmod(0o755)
            for log, mark in (("[stage] h3\n", "|!"), ("[stage] h3\nFILM_EXIT 0\n", "|\n")):
                (root / "film.log").write_text(log, encoding="utf-8")
                code = sent.replace("/content/", f"{root}/").replace("['pgrep'", f"[{str(fake)!r}")
                out = local_film_setup.subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True).stdout
                self.assertTrue(out.split(local_film_setup.FILM_LOG_MARK, 1)[1].startswith(mark), out)
        with patch.object(local_film_setup.time, "sleep"), \
                patch.object(local_film_setup, "read_film_log", side_effect=[("ok", "a"), ("dead", "a\nb")]):
            self.assertEqual(local_film_setup.wait_for_film_end("colab", "h3", minutes=5), ("dead", "a\nb"))

    def test_the_dead_run_log_is_not_replaced_by_the_synced_one(self):
        def sync(cli, session, repo, fd):
            (fd / "out" / "film.log").write_text("last run\nFILM_EXIT 0\n", encoding="utf-8")
            return True

        self.pending.parent.mkdir(parents=True, exist_ok=True)
        self.pending.write_text("session h3", encoding="utf-8")
        with patch.object(local_film_setup, "wait_for_film_end", return_value=("dead", "this run\n")), \
                patch.object(local_film_setup, "sync_film_out", side_effect=sync), patch.object(local_film_setup, "keep_awake"), \
                contextlib.redirect_stdout(io.StringIO()):
            local_film_setup.pull_film("colab", "h3", self.repo, self.film, self.home)
        self.assertEqual((self.film / "out" / "film.log").read_text(encoding="utf-8"), "this run\n")

    def test_a_run_that_never_started_says_the_machine_still_costs(self):
        code, screen, synced, _ = self.pull("none", None, expect_run=True)
        self.assertEqual(code, 1)
        self.assertFalse(synced)
        self.assertIn("照常扣單元", screen)
        self.assertIn("colab stop", screen)

    def test_hints_for_a_named_machine_carry_its_name(self):
        _, screen, _, _ = self.pull("dead", "x", session="x")
        self.assertIn("colab --name x forget", screen)
        self.assertIn("colab --name x stop", screen)
        self.assertNotIn("local_film_setup.py colab stop", screen)
        self.assertEqual(local_film_setup.colab_command("h3", "stop"), "local_film_setup.py colab stop")

    def test_pull_of_a_dead_run_brings_back_what_was_made(self):
        code, screen, synced, saved = self.pull("dead", "[stage] h3\n")
        self.assertEqual(code, 1)
        self.assertTrue(synced)
        self.assertIn("中途停了", screen)
        self.assertIn("照常扣單元", screen)
        self.assertIn("colab stop", screen)
        self.assertFalse(self.pending.exists())
        self.assertEqual(saved, "[stage] h3\n")
        code, screen, _, _ = self.pull("dead", "x", synced=False)
        self.assertEqual(code, 1)
        self.assertTrue(self.pending.exists())

    def test_sync_unpacks_the_downloaded_out_over_the_local_one(self):
        def download(cmd, **kwargs):
            with zipfile.ZipFile(cmd[-1], "w") as archive:
                archive.writestr("h3/L06/clip.mp4", b"new")
            return SimpleNamespace(stdout="Downloaded", stderr="")

        with patch.object(local_film_setup, "colab_exec", return_value="OK"), \
                patch.object(local_film_setup, "colab_env", return_value={}), \
                patch.object(local_film_setup.subprocess, "run", side_effect=download) as run:
            self.assertTrue(local_film_setup.sync_film_out("colab", "h3", self.repo, self.film))
        self.assertEqual((self.film / "out" / "h3" / "L06" / "clip.mp4").read_bytes(), b"new")
        self.assertEqual(run.call_args[0][0][:5], ["colab", "download", "-s", "h3", "/content/film_out.zip"])

    def test_sync_reports_failure_without_touching_local_files(self):
        with patch.object(local_film_setup, "colab_exec", return_value="NONE"), \
                patch.object(local_film_setup.subprocess, "run") as run:
            self.assertFalse(local_film_setup.sync_film_out("colab", "h3", self.repo, self.film))
        self.assertFalse(run.called)
        with patch.object(local_film_setup, "colab_exec", return_value="OK"), \
                patch.object(local_film_setup, "colab_env", return_value={}), \
                patch.object(local_film_setup.time, "sleep"), \
                patch.object(local_film_setup.subprocess, "run", return_value=SimpleNamespace(stdout="Error", stderr="")) as run:
            self.assertFalse(local_film_setup.sync_film_out("colab", "h3", self.repo, self.film))
        self.assertEqual(run.call_count, 3)
        self.assertEqual((self.film / "out" / "h3" / "L06" / "clip.mp4").read_bytes(), b"old")

    def test_pull_command_uses_the_machine_the_interrupted_film_recorded(self):
        self.pending.parent.mkdir(parents=True, exist_ok=True)
        self.pending.write_text(json.dumps({"session": "x", "film": "pipeline/x"}), encoding="utf-8")
        with patch.object(local_film_setup, "pull_film", return_value=0) as pull, contextlib.redirect_stdout(io.StringIO()) as screen:
            self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, ["pull", "pipeline/x"], 0, "colab"), 0)
            self.assertEqual(pull.call_args[0][1], "x")
            self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, ["--name", "x", "pull", "pipeline/x"], 2, "colab"), 0)
            self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, ["--name", "h3", "pull", "pipeline/x"], 2, "colab"), 2)
        self.assertEqual(pull.call_count, 2)
        self.assertIn("session x", screen.getvalue())

    def test_pull_command_counts_the_time_already_spent(self):
        self.pending.parent.mkdir(parents=True, exist_ok=True)
        started = (local_film_setup.dt.datetime.now() - local_film_setup.dt.timedelta(minutes=50)).strftime("%Y-%m-%d %H:%M")
        self.pending.write_text(json.dumps({"session": "h3", "film": "pipeline/x", "started": started}), encoding="utf-8")
        with patch.object(local_film_setup, "pull_film", return_value=0) as pull, contextlib.redirect_stdout(io.StringIO()):
            local_film_setup.cmd_colab_pull(self.home, self.repo, ["pull", "pipeline/x"], 0, "colab")
        self.assertIn(pull.call_args.kwargs["minutes"], (69, 70, 71))
        self.pending.write_text(json.dumps({"session": "h3", "started": "2026-01-01 00:00"}), encoding="utf-8")
        with patch.object(local_film_setup, "pull_film", return_value=0) as pull, contextlib.redirect_stdout(io.StringIO()) as screen:
            local_film_setup.cmd_colab_pull(self.home, self.repo, ["pull", "pipeline/x"], 0, "colab")
        self.assertEqual(pull.call_args.kwargs["minutes"], 1)
        self.assertIn("超過 2 小時", screen.getvalue())

    def test_pull_wait_is_how_the_user_keeps_waiting(self):
        self.pending.parent.mkdir(parents=True, exist_ok=True)
        self.pending.write_text(json.dumps({"session": "h3", "started": "2026-01-01 00:00"}), encoding="utf-8")
        with patch.object(local_film_setup, "pull_film", return_value=0) as pull, contextlib.redirect_stdout(io.StringIO()) as screen:
            for rest, code, minutes in ((["pull", "pipeline/x", "--wait", "30"], 0, 30), (["pull", "--wait=45", "pipeline/x"], 0, 45)):
                self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, rest, 0, "colab"), code)
                self.assertEqual(pull.call_args.kwargs["minutes"], minutes)
            calls = pull.call_count
            for rest in (["pull", "pipeline/x", "--wait", "500"], ["pull", "pipeline/x", "--wait", "abc"], ["pull", "pipeline/x", "--wait", "\u00b2"], ["pull", "pipeline/x", "--wait"]):
                self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, rest, 0, "colab"), 2)
            self.assertEqual(pull.call_count, calls)
        self.assertIn("--wait", screen.getvalue())

    def test_command_hints_name_this_script(self):
        self.assertTrue(local_film_setup.pull_command("h3", "pipeline/x").startswith("local_film_setup.py colab "))

    def test_pull_command_checks_the_folder_and_follows_the_session_name(self):
        (self.repo / "pipeline" / "a b").mkdir()
        with patch.object(local_film_setup, "pull_film", return_value=0) as pull, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, ["pull"], 0, "colab"), 2)
            self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, ["pull", "pipeline/a b"], 0, "colab"), 2)
            self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, ["pull", "pipeline/nope"], 0, "colab"), 2)
            self.assertFalse(pull.called)
            self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, ["--name", "a", "pull", "pipeline/x"], 2, "colab"), 0)
        self.assertEqual(pull.call_args[0][1], "a")


    def test_dead_film_forget_hint_can_be_run_as_printed(self):
        _, screen, _, _ = self.pull("dead", "x", session="x")
        self.assertIn("local_film_setup.py colab --name x forget pipeline/x out/h3/<鏡號>/clip.mp4", screen)
        self.assertNotRegex(screen, r"local_film_setup\.py colab (start|stop|pull|batch-pull|forget)")

    def test_session_names_are_quoted_for_the_terminal(self):
        command = local_film_setup.colab_command
        self.assertEqual(command("h3", "stop"), "local_film_setup.py colab stop")
        self.assertEqual(command("vm-2.a", "stop"), "local_film_setup.py colab --name vm-2.a stop")
        with patch.object(local_film_setup, "on_windows", return_value=False):
            self.assertEqual(command("my vm", "stop"), "local_film_setup.py colab --name 'my vm' stop")
            for name in ("my vm", "a;b", "it's", ""):
                with self.subTest(name=name):
                    self.assertEqual(local_film_setup.shlex.split(command(name, "status"))[2:4], ["--name", name])
        with patch.object(local_film_setup, "on_windows", return_value=True):
            self.assertEqual(command("my vm", "stop"), 'local_film_setup.py colab --name "my vm" stop')
            self.assertEqual(command("vm2", "stop"), "local_film_setup.py colab --name vm2 stop")


    def test_leading_dash_name_is_printed_as_one_option(self):
        printed = local_film_setup.colab_command("-x", "stop")
        self.assertEqual(printed, "local_film_setup.py colab --name=-x stop")
        words = local_film_setup.shlex.split(printed)[2:]
        self.assertEqual(local_film_setup.colab_session_name(words, local_film_setup.colab_subcommand(words)[0]), "-x")


    def test_windows_quotes_shell_characters(self):
        with patch.object(local_film_setup, "on_windows", return_value=True):
            for name in ("a&b", "x;rm", "a|b", "x>y", "C:\\R&D\\x", "my vm"):
                with self.subTest(name=name):
                    self.assertEqual(local_film_setup.shell_arg(name), f'"{name}"')
            self.assertEqual(local_film_setup.shell_arg('say "hi"'), local_film_setup.subprocess.list2cmdline(['say "hi"']))
            self.assertEqual(local_film_setup.shell_arg("vm-2"), "vm-2")
            self.assertEqual(local_film_setup.shell_arg("C:\\"), "C:\\")
            self.assertEqual(local_film_setup.shell_arg("C:\\my dir\\"), '"C:\\my dir\\\\"')


class ColabSessionGoneTests(unittest.TestCase):
    def test_the_cli_words_for_a_machine_that_is_gone(self):
        for words in ("[colab] Session 'h3' not found.", "[colab] Session 'h3' appears to be lost (404/401). Cleaning up.", "Session not found"):
            with self.subTest(words=words), patch.object(local_film_setup, "colab_env", return_value={}), \
                    patch.object(local_film_setup.subprocess, "run", return_value=SimpleNamespace(stdout="", stderr=words)):
                self.assertEqual(local_film_setup.colab_exec("colab", "h3", "print(1)", "MARK"), "")


class ColabForgetTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name) / "home"
        self.repo = Path(temporary.name) / "copy"
        self.film = self.repo / "pipeline" / "x"
        (self.film / "out" / "first").mkdir(parents=True)
        (self.film / "out" / "first" / "L06.png").write_bytes(b"x")
        (self.film / "out" / "first" / "L07.png").write_bytes(b"y")

    def forget(self, answer, *patterns):
        rest = ["forget", "pipeline/x", *patterns]
        with patch.object(local_film_setup, "colab_exec", return_value=answer), contextlib.redirect_stdout(io.StringIO()) as screen:
            code = local_film_setup.cmd_colab_forget(self.home, self.repo, rest, 0, "colab")
        return code, screen.getvalue()

    def test_bad_patterns_are_refused(self):
        for pattern in ("out/first", "song/A.mp3", "../x/y.png", "out/../../x.png", "out/first/*", "out/*/L06.png", "out/first/L0?.png", "/out/first/a.png"):
            with self.subTest(pattern=pattern):
                self.assertIsNotNone(local_film_setup.forget_targets(self.repo, ["pipeline/x", pattern])[2])

    def test_double_star_is_refused_before_anything_is_touched(self):
        self.assertIsNotNone(local_film_setup.forget_targets(self.repo, ["pipeline/x", "out/first/L0**"])[2])

    def test_folder_name_with_shell_characters_is_refused(self):
        (self.repo / "pipeline" / "a b").mkdir()
        self.assertIn("引號", local_film_setup.forget_targets(self.repo, ["pipeline/a b", "out/first/a.png"])[2])

    def test_folder_outside_the_copy_is_refused(self):
        self.assertIn("副本", local_film_setup.forget_targets(self.repo, [str(self.home), "out/first/a.png"])[2])

    def test_local_copy_is_set_aside_not_deleted(self):
        code, _ = self.forget('["out/first/L06.png"]', "out/first/L06.png")
        self.assertEqual(code, 0)
        self.assertFalse((self.film / "out" / "first" / "L06.png").exists())
        self.assertTrue((self.film / "out" / "first" / "L07.png").exists())
        self.assertEqual(len(list((self.home / "forgotten").rglob("L06.png"))), 1)

    def test_wildcard_needs_a_fixed_part_and_matches_files(self):
        code, _ = self.forget("[]", "out/first/L0*")
        self.assertEqual(code, 0)
        self.assertEqual(len(list((self.home / "forgotten").rglob("*.png"))), 2)

    def test_unreachable_machine_leaves_local_files_alone(self):
        code, _ = self.forget(None, "out/first/L06.png")
        self.assertEqual(code, 2)
        self.assertTrue((self.film / "out" / "first" / "L06.png").exists())

    def test_running_film_leaves_both_copies_alone(self):
        code, screen = self.forget("RUNNING", "out/first/L06.png")
        self.assertEqual(code, 2)
        self.assertIn("film 在跑", screen)
        self.assertTrue((self.film / "out" / "first" / "L06.png").exists())

    def test_machine_that_is_gone_still_clears_the_local_copy(self):
        code, screen = self.forget("", "out/first/L06.png")
        self.assertEqual(code, 0)
        self.assertIn("找不到 session h3", screen)
        self.assertIn("--name", screen)
        self.assertFalse((self.film / "out" / "first" / "L06.png").exists())

    def test_session_name_follows_the_global_option(self):
        self.assertEqual(local_film_setup.colab_session_name(["--name", "a", "forget"], 2), "a")
        self.assertEqual(local_film_setup.colab_session_name(["--name=b", "film"], 1), "b")
        self.assertEqual(local_film_setup.colab_session_name(["film"], 0), "h3")


    def test_running_film_hint_names_the_machine(self):
        rest = ["--name", "x", "forget", "pipeline/x", "out/first/L06.png"]
        with patch.object(local_film_setup, "colab_exec", return_value="RUNNING") as run, \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            self.assertEqual(local_film_setup.cmd_colab_forget(self.home, self.repo, rest, 2, "colab"), 2)
        self.assertEqual(run.call_args[0][1], "x")
        self.assertIn("local_film_setup.py colab --name x pull <那支片的資料夾>", screen.getvalue())
        self.assertNotRegex(screen.getvalue(), r"local_film_setup\.py colab (start|stop|pull|batch-pull|forget)")


class ColabSetupGuardTests(unittest.TestCase):
    def guard(self, first, sub, waits=(), accept=False, fetched=True, written="OK", session="h3"):
        with patch.object(local_film_setup, "vm_setup_state", return_value=first), \
                patch.object(local_film_setup, "wait_for_jobs", side_effect=list(waits)) as wait, \
                patch.object(local_film_setup, "colab_exec", return_value=written) as run, \
                patch.object(local_film_setup, "fetch_smoke_out", return_value=fetched) as fetch, \
                patch.object(local_film_setup, "keep_awake"), \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            code = local_film_setup.setup_guard("colab", session, sub, Path("/copy"), accept)
        self.sent = [call[0][2] for call in run.call_args_list]
        self.waited = [call[0][2] for call in wait.call_args_list]
        self.fetched = fetch.called
        return code, screen.getvalue()

    def test_unreachable_stops_and_a_missing_machine_only_stops_smoke(self):
        code, screen = self.guard(("unreachable", {}), "start")
        self.assertEqual(code, 2)
        self.assertIn("start 沒有開始", screen)
        self.assertEqual(self.guard(("gone", {}), "smoke")[0], 2)
        for sub in ("start", "full-setup", "batch", "film"):
            self.assertIsNone(self.guard(("gone", {}), sub)[0])

    def test_waits_for_an_interrupted_install_instead_of_a_second_copy(self):
        code, screen = self.guard(("ok", {"full_busy": True}), "batch", waits=[("ok", {"full_done": True})])
        self.assertIsNone(code)
        self.assertEqual(self.waited, [("full", "h3")])
        self.assertIn("不再起第二份", screen)
        self.assertTrue(any("SETUP_DONE" in sent for sent in self.sent))
        code, _ = self.guard(("ok", {"h3_busy": True}), "start", waits=[("ok", {"setup_done": True})])
        self.assertIsNone(code)
        self.assertFalse(any("SETUP_DONE" in sent for sent in self.sent))
        for status, words in (("gone", "已經不在"), ("unreachable", "連不上"), ("timeout", "60 分鐘")):
            with self.subTest(status=status):
                code, screen = self.guard(("ok", {"full_busy": True}), "smoke", waits=[(status, {})])
                self.assertEqual(code, 1)
                self.assertIn(words, screen)
                self.assertIn("smoke 沒有開始", screen)

    def test_a_failed_install_is_not_reused_without_the_user(self):
        fails = ["[full] model 3 FAILED (re-run this script: verified files are skipped)"]
        code, screen = self.guard(("ok", {"fails": fails, "full_done": True}), "start")
        self.assertEqual(code, 1)
        self.assertIn("不會補裝", screen)
        self.assertIn("--accept-setup-failures", screen)
        self.assertEqual(self.sent, [])
        code, screen = self.guard(("ok", {"fails": fails, "full_done": True}), "film", accept=True)
        self.assertIsNone(code)
        self.assertIn(local_film_setup.FAILS_OK_FILE, self.sent[0])
        self.assertIn("model 3 FAILED", self.sent[0])
        code, _ = self.guard(("ok", {"fails": fails, "fails_ok": True, "setup_done": True}), "batch")
        self.assertIsNone(code)
        self.assertEqual(self.sent, [])
        self.assertEqual(self.guard(("ok", {"fails": fails, "full_done": True}), "batch", accept=True, written=None)[0], 2)
        code, screen = self.guard(("ok", {"fails": fails, "full_done": True, "setup_done": True}), "film", accept=True)
        self.assertIn("model 3 FAILED", screen)  # the user sees what was accepted

    def test_an_install_that_dies_while_waiting_stops_start(self):
        for sub, expected in (("start", 1), ("full-setup", 1), ("batch", None)):
            code, screen = self.guard(("ok", {"full_busy": True}), sub, waits=[("ok", {"full_started": True})])
            self.assertEqual(code, expected, sub)
        self.assertIsNone(self.guard(("ok", {"full_busy": True}), "start", waits=[("ok", {"full_started": True, "full_done": True})])[0])

    def test_an_install_that_died_midway_is_installed_again(self):
        fails = ["[full] voice env FAILED"]
        for sub in ("smoke", "film"):
            code, screen = self.guard(("ok", {"fails": fails, "full_started": True}), sub)
            self.assertEqual(code, 1)
            self.assertIn("沒有跑完", screen)
        for sub in ("start", "full-setup", "batch"):
            self.assertIsNone(self.guard(("ok", {"fails": fails, "full_started": True}), sub)[0])

    def test_after_an_earlier_smoke_the_requested_command_still_runs(self):
        passed = {"smoke_tail": "OK tts\nOK h3\nALL OK\nWatch setup/smoke_out"}
        for sub in ("batch", "film"):
            with self.subTest(sub=sub):
                code, screen = self.guard(("ok", {"smoke_busy": True}), sub, waits=[("ok", passed)])
                self.assertIsNone(code)
                self.assertIn(f"接著跑 {sub}", screen)
                self.assertFalse(self.fetched)
        code, screen = self.guard(("ok", {"smoke_busy": True}), "film", waits=[("ok", {"smoke_tail": "FAIL h3 boom\nFAILED: ['h3']"})])
        self.assertEqual(code, 1)
        self.assertIn("film 沒有執行", screen)
        self.assertIn("FAIL h3", screen)

    def test_smoke_takes_the_earlier_smoke_result(self):
        passed = {"smoke_tail": "OK h3\nALL OK\nWatch setup/smoke_out"}
        code, screen = self.guard(("ok", {"smoke_busy": True}), "smoke", waits=[("ok", passed)])
        self.assertEqual(code, 0)
        self.assertTrue(self.fetched)
        self.assertIn("不再重跑", screen)
        self.assertEqual(self.guard(("ok", {"smoke_busy": True}), "smoke", waits=[("ok", passed)], fetched=False)[0], 1)

    def test_start_does_not_wait_for_smoke(self):
        code, _ = self.guard(("ok", {"smoke_busy": True, "full_done": True, "setup_done": True}), "start")
        self.assertIsNone(code)
        self.assertEqual(self.waited, [])

    def test_a_running_batch_or_film_stops_the_others(self):
        for sub in ("start", "smoke", "film"):
            self.assertEqual(self.guard(("ok", {"batch_busy": True}), sub)[0], 2)
        self.assertEqual(self.guard(("ok", {"film_busy": True}), "batch")[0], 2)
        self.assertIsNone(self.guard(("ok", {"film_busy": True}), "film")[0])  # run_film says so itself

    def test_state_reader_and_waiting(self):
        for answer, expected in ((None, "unreachable"), ("", "gone"), ('{"full_busy": true}', "ok"), ("nope", "unreachable")):
            with self.subTest(answer=answer), patch.object(local_film_setup, "colab_exec", return_value=answer) as run:
                self.assertEqual(local_film_setup.vm_setup_state("colab", "h3")[0], expected)
            self.assertIn("install_full.sh", run.call_args[0][2])
        busy, idle = ("ok", {"full_busy": True}), ("ok", {"full_busy": False})
        cases = (([busy, ("unreachable", {}), idle], 3, "ok"), ([("gone", {})], 3, "gone"),
                 ([("unreachable", {})] * 5, 9, "unreachable"), ([busy] * 3, 3, "timeout"))
        for states, minutes, expected in cases:
            with self.subTest(expected=expected), patch.object(local_film_setup.time, "sleep"), \
                    patch.object(local_film_setup, "vm_setup_state", side_effect=states):
                self.assertEqual(local_film_setup.wait_for_jobs("colab", "h3", ("full",), minutes)[0], expected)

    def test_finished_install_is_not_busy_although_its_shell_stays(self):
        with patch.object(local_film_setup, "colab_exec", return_value=None) as run:
            local_film_setup.vm_setup_state("colab", "h3")
        sent = run.call_args[0][2]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            fake = root / "pgrep"
            fake.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            fake.chmod(0o755)
            code = sent.replace("/content/", f"{root}/").replace("['pgrep'", f"[{str(fake)!r}")
            for log, busy in (("[full] comfy OK\n", True), ("[full] comfy OK\nFULL_DONE\n", False)):
                with self.subTest(busy=busy):
                    (root / "install_full.log").write_text(log, encoding="utf-8")
                    done = local_film_setup.subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
                    info = json.loads(done.stdout.split(local_film_setup.STATE_MARK, 1)[1])
                    self.assertEqual(info["full_busy"], busy)
                    self.assertTrue(info["batch_busy"])  # run_batch.py has no end marker: its process alone counts

    def test_nothing_counts_as_running_when_no_process_is_left(self):
        with patch.object(local_film_setup, "colab_exec", return_value=None) as run:
            local_film_setup.vm_setup_state("colab", "h3")
        sent = run.call_args[0][2]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for found, film_busy in ((0, True), (1, False)):
                fake = root / f"pgrep{found}"
                fake.write_text(f"#!/bin/sh\nexit {found}\n", encoding="utf-8")
                fake.chmod(0o755)
                (root / "install_full.log").write_text("[full] comfy OK\n", encoding="utf-8")
                (root / "film.log").write_text("[stage] h3\n", encoding="utf-8")
                code = sent.replace("/content/", f"{root}/").replace("['pgrep'", f"[{str(fake)!r}")
                done = local_film_setup.subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
                info = json.loads(done.stdout.split(local_film_setup.STATE_MARK, 1)[1])
                with self.subTest(found=found):
                    self.assertEqual((info["film_busy"], info["full_busy"], info["full_started"]), (film_busy, film_busy, True))

    def test_an_end_marker_written_during_the_check_is_seen(self):
        with patch.object(local_film_setup, "colab_exec", return_value=None) as run:
            local_film_setup.vm_setup_state("colab", "h3")
        sent = run.call_args[0][2]
        self.assertEqual(sent.count("install_full.log"), 1)  # busy and done come from one read of the log
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "install_full.log").write_text("[full] comfy OK\n", encoding="utf-8")
            fake = root / "pgrep"  # the install finishes while the processes are being looked at
            fake.write_text(f"#!/bin/sh\necho FULL_DONE >> '{root}/install_full.log'\nexit 1\n", encoding="utf-8")
            fake.chmod(0o755)
            code = sent.replace("/content/", f"{root}/").replace("['pgrep'", f"[{str(fake)!r}")
            done = local_film_setup.subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
            info = json.loads(done.stdout.split(local_film_setup.STATE_MARK, 1)[1])
            self.assertEqual((info["full_done"], info["full_busy"]), (True, False))

    def test_busy_and_done_come_from_the_same_read_of_the_log(self):
        with patch.object(local_film_setup, "colab_exec", return_value=None) as run:
            local_film_setup.vm_setup_state("colab", "h3")
        sent = run.call_args[0][2]
        hook = ("def read(p):\n"
                "    text = open(p, errors='replace').read() if os.path.exists(p) else ''\n"
                "    if p.endswith('install_full.log') and 'FULL_DONE' not in text:\n"
                "        open(p, 'a').write('FULL_DONE\\n')  # the install ends right after this read\n"
                "    return text\n")
        original = "def read(p):\n    return open(p, errors='replace').read() if os.path.exists(p) else ''\n"
        self.assertIn(original, sent)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "install_full.log").write_text("[full] comfy OK\n", encoding="utf-8")
            fake = root / "pgrep"
            fake.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            fake.chmod(0o755)
            code = sent.replace(original, hook).replace("/content/", f"{root}/").replace("['pgrep'", f"[{str(fake)!r}")
            done = local_film_setup.subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
            info = json.loads(done.stdout.split(local_film_setup.STATE_MARK, 1)[1])
            # one consistent view: still running and not done yet; never "not running and not done", which reads as dead
            self.assertEqual((info["full_busy"], info["full_done"]), (True, False))

    def test_an_earlier_failed_smoke_still_brings_its_output_back(self):
        code, screen = self.guard(("ok", {"smoke_busy": True}), "smoke", waits=[("ok", {"smoke_tail": "FAIL h3 boom\nFAILED: ['h3']"})])
        self.assertEqual(code, 1)
        self.assertTrue(self.fetched)
        self.assertIn("完整結果下載到", screen)
        self.guard(("ok", {"smoke_busy": True}), "film", waits=[("ok", {"smoke_tail": "FAILED: ['h3']"})])
        self.assertFalse(self.fetched)

    def test_earlier_smoke_output_is_unpacked_where_upstream_puts_it(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)

            def download(cli, session, remote, local):
                with zipfile.ZipFile(local, "w") as archive:
                    archive.writestr("report.json", "{}")
                return True

            with patch.object(local_film_setup, "colab_exec", return_value="OK"), \
                    patch.object(local_film_setup, "download_file", side_effect=download):
                self.assertTrue(local_film_setup.fetch_smoke_out("colab", "h3", repo))
            self.assertTrue((repo / "setup" / "smoke_out_colab" / "report.json").is_file())
            with patch.object(local_film_setup, "colab_exec", return_value="NONE"):
                self.assertFalse(local_film_setup.fetch_smoke_out("colab", "h3", repo))


    def test_hints_for_a_named_machine_carry_its_name(self):
        cases = (
            (("gone", {}), "smoke", "local_film_setup.py colab --name x start --yes"),
            (("ok", {"batch_busy": True}), "smoke", "local_film_setup.py colab --name x batch-pull"),
            (("ok", {"film_busy": True}), "smoke", "local_film_setup.py colab --name x pull <那支片的資料夾>"),
            (("ok", {"full_started": True}), "film", "local_film_setup.py colab --name x start --yes"),
            (("ok", {"full_done": True, "fails": ["[x] FAILED"]}), "smoke",
             "local_film_setup.py colab --name x stop 再 local_film_setup.py colab --name x start"),
        )
        for first, sub, hint in cases:
            with self.subTest(first=first, sub=sub):
                code, screen = self.guard(first, sub, session="x")
                self.assertIsNotNone(code)
                self.assertIn(hint, screen)
                self.assertNotRegex(screen, r"local_film_setup\.py colab (start|stop|pull|batch-pull|forget)")


class ColabPostSetupTests(unittest.TestCase):
    def check(self, h3_only, code, state=("ok", {})):
        with patch.object(local_film_setup, "vm_setup_state", return_value=state) as read, \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            result = local_film_setup.post_setup_check("colab", "h3", h3_only, code)
        self.read = read.called
        return result, screen.getvalue()

    def test_h3_only_failure_needs_a_new_machine(self):
        result, screen = self.check(True, 1)
        self.assertEqual(result, 1)
        self.assertIn("stop", screen)
        self.assertFalse(self.read)
        self.assertEqual(self.check(True, 0), (0, ""))

    def test_full_install_still_running_means_rerun_not_restart(self):
        result, screen = self.check(False, 1, ("ok", {"full_busy": True}))
        self.assertEqual(result, 1)
        self.assertIn("不要 stop", screen)
        self.assertIn("不會重裝", screen)

    def test_failures_are_caught_even_when_upstream_says_ok(self):
        fails = {"fails": ["[full] model 2 FAILED"], "full_done": True}
        result, screen = self.check(False, 0, ("ok", fails))
        self.assertEqual(result, 1)
        self.assertIn("model 2 FAILED", screen)
        self.assertEqual(self.check(False, 0, ("ok", {**fails, "fails_ok": True}))[0], 0)
        self.assertEqual(self.check(False, 0, ("ok", {"fails": ["x FAILED"]}))[0], 0)  # not a finished install
        self.assertEqual(self.check(False, 1, ("gone", {}))[0], 1)

    def test_stop_after_abbreviations_count(self):
        for args, expected in ((["--stop-after"], True), (["--stop"], True), (["--s"], True), (["--h3-only"], False), (["stop"], False)):
            self.assertEqual(local_film_setup.wants_flag(args, "--stop-after", 3), expected, args)

    def test_an_install_that_died_midway_needs_a_new_quote(self):
        result, screen = self.check(False, 0, ("ok", {"full_started": True}))
        self.assertEqual(result, 1)
        self.assertIn("中途停了", screen)
        self.assertIn("先把花費告訴使用者", screen)

    def test_h3_only_abbreviations_count(self):
        for args, expected in ((["--h3-only"], True), (["--h3"], True), (["--h3-only=1"], True), (["--h"], False),
                               (["--help"], False), (["--gpu", "G4"], False)):
            self.assertEqual(local_film_setup.wants_h3_only(args), expected, args)


    def test_h3_only_restart_hint_names_the_machine(self):
        with contextlib.redirect_stdout(io.StringIO()) as screen:
            self.assertEqual(local_film_setup.post_setup_check("colab", "x", True, 1), 1)
        self.assertIn("local_film_setup.py colab --name x stop 再 local_film_setup.py colab --name x start --h3-only", screen.getvalue())
        self.assertNotRegex(screen.getvalue(), r"local_film_setup\.py colab (start|stop|pull|batch-pull|forget)")


class ColabSetupAndFilmWatchTests(unittest.TestCase):
    class Proc:
        def __init__(self, code=0):
            self.terminated, self.code = False, code

        def terminate(self):
            self.terminated = True

        def wait(self):
            return self.code

    def setup_watch(self, states, epoch=1000.0):
        proc, watch = self.Proc(), {"why": None}
        with patch.object(local_film_setup, "vm_setup_state", side_effect=list(states) + [("ok", {})] * 3):
            local_film_setup.setup_watchdog("colab", "h3", epoch, proc, threading.Event(), watch, every=0.001)
        return watch["why"], proc.terminated

    def test_setup_watch_ends_a_wait_for_an_install_that_died(self):
        died = ("ok", {"full_started": True, "full_mtime": 2000.0})
        self.assertEqual(self.setup_watch([("gone", {}), ("ok", {"full_busy": True, "full_started": True, "full_mtime": 2000.0}), died]),
                         ("dead", True))
        self.assertEqual(self.setup_watch([("ok", {}), ("gone", {})]), ("gone", True))
        old_log = ("ok", {"full_started": True, "full_mtime": 10.0})
        with patch.object(local_film_setup, "vm_setup_state", side_effect=[old_log] * 3 + [("ok", {})] * 50):
            proc, watch, stop = self.Proc(), {"why": None}, threading.Event()
            threading.Timer(0.05, stop.set).start()
            local_film_setup.setup_watchdog("colab", "h3", 1000.0, proc, stop, watch, every=0.01)
        self.assertEqual((watch["why"], proc.terminated), (None, False))  # a log from an earlier try is not this run

    def test_run_setup_reports_what_the_watch_found(self):
        for why, code, expected, words in (("gone", 1, 1, "已經不在"), ("dead", -15, 1, "結束它"), (None, 0, 0, "")):
            def fake(cli, session, epoch, proc, stop, watch, every=300):
                watch["why"] = why

            with self.subTest(why=why), patch.object(local_film_setup.subprocess, "Popen", return_value=self.Proc(code)), \
                    patch.object(local_film_setup, "setup_watchdog", side_effect=fake), \
                    patch.object(local_film_setup, "colab_env", return_value={}), contextlib.redirect_stdout(io.StringIO()) as screen:
                self.assertEqual(local_film_setup.run_setup("colab", ["x"], Path("/copy"), None, "h3"), expected)
            self.assertIn(words, screen.getvalue())

    def film_watch(self, states, watch=None, epoch=1000.0):
        proc, watch = self.Proc(), watch if watch is not None else {"why": None}
        with patch.object(local_film_setup, "film_state", side_effect=list(states)):
            stop = threading.Event()
            threading.Timer(0.2, stop.set).start()
            local_film_setup.film_watchdog("colab", "h3", epoch, proc, stop, watch, every=0.01)
        return watch["why"], proc.terminated

    def test_film_watch_tells_dead_missing_and_finished_apart(self):
        running = ("ok", {"log": True, "alive": True})
        filler = [running] * 100
        self.assertEqual(self.film_watch([running, ("ok", {"log": True, "alive": False})] + filler), ("dead", True))
        self.assertEqual(self.film_watch([("ok", {"log": True, "exit": True, "alive": False})] * 100), (None, False))
        self.assertEqual(self.film_watch([("gone", {})] + filler), ("gone", True))
        fresh_zip = ("ok", {"log": False, "zip_mtime": 1100.0, "now": 1800.0})
        self.assertEqual(self.film_watch([fresh_zip] + filler), ("missing", True))
        self.assertEqual(self.film_watch([("ok", {"log": False, "zip_mtime": 1100.0, "now": 1300.0})] * 100), (None, False))
        self.assertEqual(self.film_watch([("ok", {"log": False, "zip_mtime": 10.0, "now": 1800.0})] * 100), (None, False))  # last run's zip
        retried = {"why": None, "retry_at": local_film_setup.time.monotonic()}
        self.assertEqual(self.film_watch([fresh_zip] * 100, watch=retried), (None, False))  # upstream is sending it again

    def test_film_state_runs_on_the_vm_side(self):
        for answer, expected in ((None, "unreachable"), ("", "gone"), ('{"log": true}', "ok")):
            with patch.object(local_film_setup, "colab_exec", return_value=answer) as run:
                self.assertEqual(local_film_setup.film_state("colab", "h3")[0], expected)
        sent = run.call_args[0][2]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            fake = root / "pgrep"
            fake.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
            fake.chmod(0o755)
            (root / "film.log").write_text("[stage] h3\n", encoding="utf-8")
            (root / "film.zip").write_bytes(b"z")
            code = sent.replace("/content/", f"{root}/").replace("['pgrep'", f"[{str(fake)!r}")
            out = local_film_setup.subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True).stdout
            info = json.loads(out.split(local_film_setup.FILM_STATE_MARK, 1)[1])
            self.assertEqual((info["alive"], info["log"], info["exit"]), (False, True, False))
            self.assertGreater(info["zip_mtime"], 0)

    def test_run_film_hands_a_watch_finding_to_pull(self):
        for why in ("dead", "missing", "gone"):
            released = threading.Event()

            class Proc:
                def __init__(self):
                    def lines():
                        yield "[film] 上傳 pipeline/x（1.0 MB；VM 上已有的 0 個檔跳過）…\n"
                        released.wait(5)
                    self.stdout = lines()

                def wait(self):
                    return -15

                def terminate(self):
                    released.set()

            def fake(cli, session, epoch, proc, stop, watch, every=300):
                watch["why"] = why
                proc.terminate()

            with tempfile.TemporaryDirectory() as temporary:
                folder = Path(temporary)
                (folder / "out").mkdir()
                with self.subTest(why=why), patch.object(local_film_setup.subprocess, "Popen", return_value=Proc()), \
                        patch.object(local_film_setup, "film_watchdog", side_effect=fake), \
                        patch.object(local_film_setup, "prepare_film_log", return_value="ready"), \
                        patch.object(local_film_setup, "keep_awake"), patch.object(local_film_setup, "colab_env", return_value={}), \
                        patch.object(local_film_setup, "pull_film", return_value=7) as pull, contextlib.redirect_stdout(io.StringIO()) as screen:
                    self.assertEqual(local_film_setup.run_film("colab", ["x"], folder, None, "h3", folder, folder / "home"), 7)
                self.assertEqual(pull.call_args.kwargs, {"minutes": 1, "expect_run": True})
                self.assertIn("已經結束它", screen.getvalue())


class ColabCommandWiringTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name) / "home"
        self.repo = Path(temporary.name) / "copy"
        (self.repo / "cloud").mkdir(parents=True)
        (self.repo / "cloud" / "colab_h3.py").write_text("", encoding="utf-8")
        self.home.mkdir()
        (self.home / local_film_setup.STATE_FILE).write_text(json.dumps({"upstream": {"path": str(self.repo)}, "colab_h3_region_ack": True}),
                                                             encoding="utf-8")

    def colab(self, words, guard=None, upstream=0):
        with patch.object(local_film_setup, "find_colab_cli", return_value="colab"), \
                patch.object(local_film_setup, "colab_logged_in", return_value=True), \
                patch.object(local_film_setup, "python_312", return_value=["python3"]), \
                patch.object(local_film_setup, "keep_awake"), \
                patch.object(local_film_setup, "setup_guard", return_value=guard) as guarded, \
                patch.object(local_film_setup, "run_batch", return_value=6) as batch, \
                patch.object(local_film_setup.subprocess, "call", return_value=upstream) as call, \
                patch.object(local_film_setup, "run_setup", return_value=upstream) as setup, \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            code = local_film_setup.cmd_colab(argparse.Namespace(home=self.home, colab_args=words))
        self.setup, self.screen = setup, screen.getvalue()
        return code, guarded, batch, call


    def test_guard_decides_before_upstream_runs(self):
        code, guarded, _, call = self.colab(["smoke", "--yes"])
        self.assertEqual(code, 0)
        self.assertTrue(call.called)
        self.assertEqual(guarded.call_args[0][2], "smoke")
        code, _, _, call = self.colab(["smoke", "--yes"], guard=0)
        self.assertEqual(code, 0)
        self.assertFalse(call.called)
        code, guarded, _, call = self.colab(["start", "--yes", "--accept-setup-failures"])
        self.assertTrue(guarded.call_args[0][4])
        self.assertFalse(call.called)  # a full install runs under the watch
        self.assertNotIn("--accept-setup-failures", self.setup.call_args[0][1])
        self.colab(["start", "--h3-only", "--yes"])
        self.assertFalse(self.setup.called)
        code, guarded, _, call = self.colab(["keepalive", "--yes"])
        self.assertFalse(guarded.called)

    def test_start_is_checked_after_upstream(self):
        with patch.object(local_film_setup, "post_setup_check", return_value=4) as post:
            code, *_ = self.colab(["start", "--h3", "--yes"], upstream=1)
            self.assertEqual((code, post.call_args[0][2], post.call_args[0][3]), (4, True, 1))
            self.colab(["full-setup", "--yes"])
            self.assertFalse(post.call_args[0][2])
            post.reset_mock()
            self.colab(["smoke", "--yes"])
            self.assertFalse(post.called)

    def test_stop_after_waits_for_films_on_that_machine(self):
        spec = self.repo / "pipeline" / "x" / "out" / "h3" / "S01" / "spec.json"
        spec.parent.mkdir(parents=True)
        spec.write_text(json.dumps({"prompt": "p", "seed": 1}), encoding="utf-8")
        (self.home / "film-pending").mkdir()
        (self.home / "film-pending" / "pipeline__y.json").write_text(json.dumps({"session": "h3", "film": "pipeline/y"}), encoding="utf-8")
        code, _, batch, _ = self.colab(["batch", "pipeline/x/out/h3/S01/spec.json", "--stop", "--yes"])
        self.assertEqual(code, 2)
        self.assertFalse(batch.called)
        self.assertIn("pipeline/y", self.screen)
        (self.home / "film-pending" / "pipeline__y.json").unlink()
        code, _, batch, _ = self.colab(["batch", "pipeline/x/out/h3/S01/spec.json", "--stop-after", "--yes"])
        self.assertTrue(batch.call_args.kwargs["stop_after"])
        self.colab(["batch", "pipeline/x/out/h3/S01/spec.json", "--yes"])

    def test_batch_goes_through_the_recording_runner(self):
        spec = self.repo / "pipeline" / "x" / "out" / "h3" / "S01" / "spec.json"
        spec.parent.mkdir(parents=True)
        spec.write_text(json.dumps({"prompt": "p", "seed": 1}), encoding="utf-8")
        code, _, batch, call = self.colab(["batch", "pipeline/x/out/h3/S01/spec.json", "--h3-only", "--yes"])
        self.assertEqual(code, 6)
        self.assertFalse(call.called)
        self.assertEqual(batch.call_args[0][5], {"000_S01": str(spec.parent.resolve())})
        pending = local_film_setup.batch_pending_file(self.home, "h3")
        pending.parent.mkdir(parents=True)
        pending.write_text(json.dumps({"jobs": {"000_S01": "x"}, "started": "2026-11-11 10:00"}), encoding="utf-8")
        code, _, batch, _ = self.colab(["batch", "pipeline/x/out/h3/S01/spec.json", "--yes"])
        self.assertEqual(code, 2)
        self.assertFalse(batch.called)


    def test_cost_gate_stop_hint_follows_the_machine(self):
        code, *_ = self.colab(["--name", "x", "keepalive"])
        self.assertEqual(code, 3)
        self.assertIn("local_film_setup.py colab --name x stop", self.screen)
        self.assertNotRegex(self.screen, r"local_film_setup\.py colab (start|stop|pull|batch-pull|forget)")

    def test_hybrid_cost_gate_names_every_machine_to_stop(self):
        hint = local_film_setup.gate_stop_hint
        with patch.dict(local_film_setup.os.environ, {"COLAB_NAME": "v"}):
            two = hint("hybrid", "h3", 2)
        self.assertIn("local_film_setup.py colab --name v stop", two)
        self.assertIn("local_film_setup.py colab --name v_2 stop", two)
        self.assertIn("每台各關一次", two)
        with patch.dict(local_film_setup.os.environ):
            local_film_setup.os.environ.pop("COLAB_NAME", None)
            one, two = hint("hybrid", "h3", 1), hint("hybrid", "h3", 2)
        self.assertIn("local_film_setup.py colab stop", one)
        self.assertNotIn("h3_2", one)
        self.assertIn("HYBRID_KEEP=1", one)
        self.assertIn("開機安裝失敗", one)
        self.assertIn("local_film_setup.py colab status", one)
        self.assertIn("local_film_setup.py colab --name h3_2 stop", two)


    def test_only_plain_session_names_start_a_machine(self):
        for words in (["--name", "my vm", "start", "--yes"], ["--name=a&b", "batch", "x", "--yes"], ["--name", "-x", "keepalive", "--yes"]):
            with self.subTest(words=words):
                code, guarded, batch, call = self.colab(words)
                self.assertEqual(code, 2)
                self.assertFalse(call.called or batch.called or guarded.called)
                self.assertIn("session 名稱只能", self.screen)
        with patch.dict(local_film_setup.os.environ, {"COLAB_NAME": "a b"}):
            code, _, _, call = self.colab(["hybrid", "x", "--yes"])
        self.assertEqual(code, 2)
        self.assertFalse(call.called)
        self.assertIn("COLAB_NAME", self.screen)
        self.assertIn("加 _2", self.screen)
        code, _, _, call = self.colab(["--name", "my vm", "stop"])
        self.assertNotIn("session 名稱只能", self.screen)
        self.assertIn("my vm", call.call_args[0][0])

    def test_name_may_be_given_once(self):
        idx, why = local_film_setup.colab_subcommand(["--name", "a", "--name=b", "stop"])
        self.assertIsNone(idx)
        self.assertIn("只能寫一次", why)
        self.assertEqual(local_film_setup.colab_subcommand(["--name", "a", "stop"]), (2, None))
        code, _, _, call = self.colab(["--name", "a", "--name", "b", "stop"])
        self.assertEqual(code, 2)
        self.assertFalse(call.called)


    def test_hybrid_leaves_a_machine_that_was_already_on(self):
        def exec_on(cli, name, code, marker, tries=3, timeout=300):
            return "ON" if name == "h3" else ""

        with patch.object(local_film_setup, "hybrid_preflight_error", return_value=None), \
                patch.object(local_film_setup, "hybrid_machines_error", return_value=None), \
                patch.object(local_film_setup, "colab_exec", side_effect=exec_on), \
                patch.dict(local_film_setup.os.environ):
            for key in ("COLAB_NAME", "COLAB_REUSE", "HYBRID_KEEP"):
                local_film_setup.os.environ.pop(key, None)
            code, _, _, call = self.colab(["hybrid", "--machines", "2", *[f"pipeline/x/out/h3/S{i:02}" for i in range(8)], "--yes"])
        self.assertEqual(code, 0)
        self.assertTrue(call.called)
        self.assertIn("h3 開跑前就開著", self.screen)
        self.assertIn("local_film_setup.py colab --name h3_2 stop", self.screen)
        self.assertNotRegex(self.screen, r"local_film_setup\.py colab stop")
        self.assertIn("hybrid 結束", self.screen)

    def test_hybrid_taken_mirrors_upstream_reuse_switches(self):
        with patch.object(local_film_setup, "colab_exec", return_value="ON") as run, patch.dict(local_film_setup.os.environ):
            for key in ("COLAB_NAME", "COLAB_REUSE", "HYBRID_KEEP"):
                local_film_setup.os.environ.pop(key, None)
            self.assertEqual(local_film_setup.hybrid_taken("colab", 2), (["h3", "h3_2"], []))
            for key, value in (("COLAB_REUSE", "1"), ("HYBRID_KEEP", "0")):
                with self.subTest(key=key):
                    run.reset_mock()
                    with patch.dict(local_film_setup.os.environ, {key: value}):
                        self.assertEqual(local_film_setup.hybrid_taken("colab", 2), ([], []))
                    self.assertFalse(run.called)
        with patch.object(local_film_setup, "colab_exec", return_value=None), patch.dict(local_film_setup.os.environ):
            local_film_setup.os.environ.pop("COLAB_REUSE", None)
            local_film_setup.os.environ.pop("HYBRID_KEEP", None)
            self.assertEqual(local_film_setup.hybrid_taken("colab", 1), ([], ["h3"]))

    def test_hybrid_stop_steps_skip_machines_that_were_on(self):
        steps = local_film_setup.hybrid_stop_steps
        with patch.dict(local_film_setup.os.environ):
            for key in ("COLAB_NAME", "COLAB_REUSE", "HYBRID_KEEP"):
                local_film_setup.os.environ.pop(key, None)
            some, none, unknown = steps(2, ["h3"]), steps(1, ["h3"]), steps(1)
        self.assertIn("local_film_setup.py colab --name h3_2 stop", some)
        self.assertNotRegex(some, r"local_film_setup\.py colab stop")
        self.assertNotIn("每台各關一次", some)
        self.assertIn("不要關它", some)
        self.assertIn("這次沒有開新的雲端機器", none)
        self.assertNotIn(" stop", none)
        self.assertIn("同名 session 已經開著", unknown)
        self.assertIn("local_film_setup.py colab stop", unknown)

    def test_printed_commands_keep_the_home_option(self):
        with patch.object(local_film_setup, "find_colab_cli", return_value="colab"), \
                patch.object(local_film_setup, "colab_logged_in", return_value=True), \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            code = local_film_setup.main(["colab", "--home", str(self.home), "--name", "x", "keepalive"])
        self.assertEqual(code, 3)
        home = local_film_setup.shell_arg(str(self.home))
        self.assertIn(f"local_film_setup.py colab --home {home} --name x stop", screen.getvalue())
        self.assertEqual(local_film_setup.HOME_OPTION, "")
        self.assertEqual(local_film_setup.colab_command("x", "stop"), "local_film_setup.py colab --name x stop")
        self.colab(["--name", "x", "keepalive"])
        self.assertNotIn("--home", self.screen)

    def test_refused_name_says_to_stop_a_machine_already_on(self):
        with patch.object(local_film_setup, "on_windows", return_value=False):
            code, *_ = self.colab(["--name", "my vm", "keepalive", "--yes"])
        self.assertEqual(code, 2)
        self.assertIn("local_film_setup.py colab --name 'my vm' stop", self.screen)
        self.assertIn("照樣扣單元", self.screen)

    def test_leading_dash_name_reaches_upstream_as_one_option(self):
        code, _, _, call = self.colab(["--name", "-x", "stop"])
        self.assertEqual(code, 0)
        self.assertEqual(call.call_args[0][0][-2:], ["--name=-x", "stop"])


    def test_setup_hints_keep_the_home_option(self):
        home = local_film_setup.shell_arg(str(self.home))
        (self.home / local_film_setup.STATE_FILE).write_text(json.dumps({"upstream": {"path": str(self.repo)}, "mode": "colab"}),
                                                             encoding="utf-8")
        with patch.object(local_film_setup, "find_colab_cli", return_value="colab"), \
                patch.object(local_film_setup, "colab_logged_in", return_value=True), \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            self.assertEqual(local_film_setup.main(["colab", "--home", str(self.home), "keepalive"]), 3)
        self.assertIn(f"local_film_setup.py colab-ack --home {home} --accept-h3-region-risk", screen.getvalue())
        with patch.object(local_film_setup, "find_colab_cli", return_value=None), contextlib.redirect_stdout(io.StringIO()) as screen:
            self.assertEqual(local_film_setup.main(["colab", "--home", str(self.home), "keepalive"]), 2)
        self.assertIn(f"local_film_setup.py install --home {home} --tier colab", screen.getvalue())
        empty = self.home.parent / "empty home"
        with contextlib.redirect_stdout(io.StringIO()) as screen:
            local_film_setup.main(["colab-ack", "--home", str(empty), "--accept-h3-region-risk"])
        self.assertIn(f"local_film_setup.py install --home {local_film_setup.shell_arg(str(empty))} --tier colab", screen.getvalue())
        steps = "\n".join(local_film_setup.next_steps("colab", {}, {"path": "copy"}, {}, {"path": "colab", "logged_in": True}, home=self.home))
        for hint in (f"colab --home {home} check", f"colab-ack --home {home} --accept-h3-region-risk", f"colab --home {home} stop"):
            self.assertIn(hint, steps)
        steps = "\n".join(local_film_setup.next_steps("colab", {}, {"path": "copy"}, {}, {"path": "colab", "logged_in": True},
                                                      home=local_film_setup.default_home()))
        self.assertNotIn("--home", steps)

    def test_interrupted_hybrid_still_says_what_to_stop(self):
        with patch.object(local_film_setup, "hybrid_preflight_error", return_value=None), \
                patch.object(local_film_setup, "hybrid_machines_error", return_value=None), \
                patch.object(local_film_setup, "colab_exec", return_value=""), \
                patch.object(local_film_setup, "find_colab_cli", return_value="colab"), \
                patch.object(local_film_setup, "colab_logged_in", return_value=True), \
                patch.object(local_film_setup, "python_312", return_value=["python3"]), \
                patch.object(local_film_setup, "keep_awake"), \
                patch.object(local_film_setup.subprocess, "call", side_effect=KeyboardInterrupt), \
                patch.dict(local_film_setup.os.environ), \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            for key in ("COLAB_NAME", "COLAB_REUSE", "HYBRID_KEEP"):
                local_film_setup.os.environ.pop(key, None)
            with self.assertRaises(KeyboardInterrupt):
                local_film_setup.cmd_colab(argparse.Namespace(home=self.home, colab_args=["hybrid", *[f"pipeline/x/out/h3/S{i:02}" for i in range(8)], "--yes"]))
        self.assertIn("hybrid 被中斷", screen.getvalue())
        self.assertIn("中斷時上游不會關掉這次開的機器", screen.getvalue())
        self.assertIn("local_film_setup.py colab stop", screen.getvalue())

    def test_same_name_check_waits_about_a_minute(self):
        with patch.object(local_film_setup, "colab_exec", return_value="") as run, patch.dict(local_film_setup.os.environ), \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            local_film_setup.os.environ.pop("COLAB_REUSE", None)
            local_film_setup.os.environ.pop("HYBRID_KEEP", None)
            local_film_setup.hybrid_taken("colab", 1)
        self.assertEqual((run.call_args.kwargs["tries"], run.call_args.kwargs["timeout"]), (1, 60))
        self.assertIn("不花單元", screen.getvalue())


    def test_small_hybrid_skips_the_same_name_check(self):
        with patch.object(local_film_setup, "hybrid_preflight_error", return_value=None), \
                patch.object(local_film_setup, "hybrid_machines_error", return_value=None), \
                patch.object(local_film_setup, "colab_exec", return_value="ON") as run, \
                patch.dict(local_film_setup.os.environ):
            for key in ("HYBRID_MIN", "COLAB_REUSE", "HYBRID_KEEP"):
                local_film_setup.os.environ.pop(key, None)
            code, _, _, call = self.colab(["hybrid", "pipeline/x/out/h3/S01", "--yes"])
            self.assertEqual(code, 0)
            self.assertFalse(run.called)
            self.assertIn("不會開雲端機器", self.screen)
            self.assertNotRegex(self.screen, r"local_film_setup\.py colab (--name \S+ )?stop")
            self.colab(["hybrid", "pipeline/x/out/h3/S01"])
            self.assertIn("預計不花 Colab 運算單元", self.screen)
            self.assertNotIn("會花 Colab 運算單元", self.screen)

    def test_hybrid_wording_follows_upstream_reuse_switches(self):
        steps = local_film_setup.hybrid_stop_steps
        with patch.dict(local_film_setup.os.environ):
            for key in ("COLAB_NAME", "COLAB_REUSE", "HYBRID_KEEP"):
                local_film_setup.os.environ.pop(key, None)
            plain, taken, interrupted = steps(1), steps(2, ["h3"]), steps(1, interrupted=True)
            local_film_setup.os.environ["COLAB_REUSE"] = "1"
            reused = steps(1)
            local_film_setup.os.environ.pop("COLAB_REUSE")
            local_film_setup.os.environ["HYBRID_KEEP"] = "0"
            kept_zero = steps(1)
            local_film_setup.os.environ["HYBRID_KEEP"] = "1"
            kept = steps(1)
        self.assertIn("同名 session 已經開著", plain)
        self.assertIn("COLAB_REUSE=1 再跑", taken)
        self.assertTrue(interrupted.startswith("中斷時上游不會關掉這次開的機器"))
        self.assertIn("local_film_setup.py colab stop", interrupted)
        for text in (reused, kept_zero):
            self.assertIn("沿用已經開著的同名機器", text)
            self.assertIn("做完連它一起關掉", text)
            self.assertNotIn("同名 session 已經開著", text)
        self.assertIn("做完不關", kept)
        self.assertIn("不會開雲端機器", steps(1, cloud=False))
        self.assertNotIn(" stop", steps(1, cloud=False))
        gate = local_film_setup.gate_stop_hint
        self.assertTrue(gate("hybrid", "h3", 1).startswith("開跑前腳本會先查同名機器"))
        self.assertIn("不會開雲端機器", gate("hybrid", "h3", 1, False))

    def test_install_and_status_hints_keep_the_home_option(self):
        empty = self.home.parent / "no install"
        with contextlib.redirect_stdout(io.StringIO()) as screen:
            local_film_setup.main(["status", "--home", str(empty)])
        self.assertIn(f"local_film_setup.py install --home {local_film_setup.shell_arg(str(empty))}。", screen.getvalue())
        home = local_film_setup.shell_arg(str(self.home))
        steps = "\n".join(local_film_setup.next_steps("colab", {}, {"path": "copy"}, {}, {}, home=self.home))
        self.assertIn(f"重跑 local_film_setup.py install --home {home} --tier colab", steps)


    def hybrid_shots(self, plain, relay):
        names = []
        for i in range(plain + relay):
            shot = self.repo / "pipeline" / "x" / "out" / "h3" / f"S{i:02}"
            shot.mkdir(parents=True)
            spec = {"prompt": "p", "seed": i, **({"first_clip": "../S00/clip.mp4"} if i >= plain else {})}
            (shot / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
            names.append(f"pipeline/x/out/h3/S{i:02}")
        return names

    def test_relay_shots_do_not_count_toward_hybrid_min(self):
        with patch.object(local_film_setup, "hybrid_preflight_error", return_value=None), \
                patch.object(local_film_setup, "hybrid_machines_error", return_value=None), \
                patch.object(local_film_setup, "colab_exec", return_value="") as run, \
                patch.dict(local_film_setup.os.environ):
            for key in ("HYBRID_MIN", "COLAB_REUSE", "HYBRID_KEEP", "COLAB_NAME"):
                local_film_setup.os.environ.pop(key, None)
            shots = self.hybrid_shots(7, 3)
            self.colab(["hybrid", *shots, "--yes"])
            self.assertFalse(run.called)
            self.assertIn("不含接力鏡", self.screen)
            self.colab(["hybrid", *shots])
            self.assertIn("不含接力鏡", self.screen)
            self.assertEqual(local_film_setup.hybrid_shared_shots(self.repo, shots), 7)
            self.assertEqual(local_film_setup.hybrid_shared_shots(self.repo, shots + ["pipeline/x/out/h3/none"]), 8)

    def test_unreadable_hybrid_min_stops_before_anything(self):
        with patch.object(local_film_setup, "hybrid_preflight_error", return_value=None), \
                patch.object(local_film_setup, "hybrid_machines_error", return_value=None), \
                patch.dict(local_film_setup.os.environ, {"HYBRID_MIN": "abc"}):
            code, _, _, call = self.colab(["hybrid", "pipeline/x/out/h3/S01", "--yes"])
        self.assertEqual(code, 2)
        self.assertFalse(call.called)
        self.assertIn("HYBRID_MIN", self.screen)
        with patch.dict(local_film_setup.os.environ, {"HYBRID_MIN": " 3 "}):
            self.assertEqual(local_film_setup.hybrid_min(), 3)

    def test_install_rerun_repeats_this_run(self):
        args = argparse.Namespace(tier="auto", colab_cli=True, home=self.home)
        home = local_film_setup.shell_arg(str(self.home))
        self.assertEqual(local_film_setup.install_rerun(args, "runtime-eligible"),
                         f"local_film_setup.py install --home {home} --tier auto --colab-cli")
        self.assertEqual(local_film_setup.install_rerun(args, "colab"), f"local_film_setup.py install --home {home} --tier colab")
        plain = argparse.Namespace(tier="16gvram-32gram", colab_cli=False, home=local_film_setup.default_home())
        self.assertEqual(local_film_setup.install_rerun(plain, "local"), "local_film_setup.py install --tier 16gvram-32gram")

    def test_record_runtime_hint_keeps_the_home_option(self):
        empty = self.home.parent / "no install"
        with contextlib.redirect_stdout(io.StringIO()) as screen:
            local_film_setup.cmd_record_runtime(argparse.Namespace(home=empty, smoke_log="x"))
        self.assertIn(f"local_film_setup.py install --home {local_film_setup.shell_arg(str(empty))}。", screen.getvalue())

    def test_reuse_wording_on_interrupt_and_keep(self):
        steps, gate = local_film_setup.hybrid_stop_steps, local_film_setup.gate_stop_hint
        with patch.dict(local_film_setup.os.environ):
            for key in ("COLAB_NAME", "COLAB_REUSE", "HYBRID_KEEP"):
                local_film_setup.os.environ.pop(key, None)
            local_film_setup.os.environ["COLAB_REUSE"] = "1"
            interrupted, gated = steps(1, interrupted=True), gate("hybrid", "h3", 1)
            local_film_setup.os.environ.pop("COLAB_REUSE")
            local_film_setup.os.environ["HYBRID_KEEP"] = "1"
            kept = steps(1)
        self.assertIn("（如果有）會被上游沿用", interrupted)
        self.assertNotIn("做完連它一起關掉", interrupted)
        self.assertFalse(gated.startswith("開跑前腳本會先查同名機器"))
        self.assertIn("會互相干擾", kept)


    def test_missing_cli_hint_keeps_a_local_install_local(self):
        (self.home / local_film_setup.STATE_FILE).write_text(json.dumps(
            {"upstream": {"path": str(self.repo)}, "mode": "runtime-eligible", "selected_tier": "16gvram-32gram"}), encoding="utf-8")
        with patch.object(local_film_setup, "find_colab_cli", return_value=None), contextlib.redirect_stdout(io.StringIO()) as screen:
            self.assertEqual(local_film_setup.cmd_colab(argparse.Namespace(home=self.home, colab_args=["status"])), 2)
        self.assertIn("local_film_setup.py install --tier 16gvram-32gram --colab-cli", screen.getvalue())
        self.assertNotIn("--tier colab", screen.getvalue())

    def test_no_cloud_consent_line_matches_the_gate(self):
        with patch.object(local_film_setup, "hybrid_preflight_error", return_value=None), \
                patch.object(local_film_setup, "hybrid_machines_error", return_value=None), \
                patch.dict(local_film_setup.os.environ):
            for key in ("HYBRID_MIN", "HYBRID_CHUNK", "HYBRID_CLOUD_SHARE"):
                local_film_setup.os.environ.pop(key, None)
            self.colab(["hybrid", "--machines", "2", "pipeline/x/out/h3/S01", "--yes"])
        self.assertIn("已取得同意：hybrid（鏡頭（不含接力鏡）少於 8 支", self.screen)
        self.assertNotIn("單元／小時", self.screen)

    def test_unreadable_hybrid_numbers_stop_like_upstream(self):
        shots = [f"pipeline/x/out/h3/S{i:02}" for i in range(8)]
        with patch.object(local_film_setup, "hybrid_preflight_error", return_value=None), \
                patch.object(local_film_setup, "hybrid_machines_error", return_value=None), \
                patch.object(local_film_setup, "colab_exec", return_value=""):
            with patch.dict(local_film_setup.os.environ, {"HYBRID_CHUNK": "x"}):
                code, _, _, call = self.colab(["hybrid", "pipeline/x/out/h3/S01", "--yes"])
            self.assertEqual(code, 2)
            self.assertIn("HYBRID_CHUNK", self.screen)
            with patch.dict(local_film_setup.os.environ, {"HYBRID_CLOUD_SHARE": "most"}):
                local_film_setup.os.environ.pop("HYBRID_MIN", None)
                code, _, _, call = self.colab(["hybrid", *shots, "--yes"])
                self.assertEqual(code, 2)
                self.assertIn("HYBRID_CLOUD_SHARE", self.screen)
                code, _, _, call = self.colab(["hybrid", "pipeline/x/out/h3/S01", "--yes"])  # no Colab: upstream never reads it
                self.assertEqual(code, 0)

    def test_hybrid_check_that_could_not_reach_points_to_the_log(self):
        steps = local_film_setup.hybrid_stop_steps
        with patch.dict(local_film_setup.os.environ):
            for key in ("COLAB_NAME", "COLAB_REUSE", "HYBRID_KEEP"):
                local_film_setup.os.environ.pop(key, None)
            unreached, clean, mixed = steps(2, [], unknown=["h3_2"]), steps(1, [], unknown=[]), steps(2, ["h3"], unknown=["h3_2"])
        self.assertIn("（h3_2 沒查到）", unreached)
        self.assertIn("COLAB_REUSE=1 再跑", unreached)
        self.assertNotIn("同名 session", clean)
        self.assertTrue(clean.endswith("local_film_setup.py colab stop"))
        self.assertIn("h3 開跑前就開著", mixed)
        self.assertIn("（h3_2 沒查到）", mixed)

    def test_relay_check_reads_paths_like_upstream(self):
        relay = self.repo / "~" / "x"
        relay.mkdir(parents=True)
        (relay / "spec.json").write_text(json.dumps({"first_clip": "a.mp4"}), encoding="utf-8")
        self.assertEqual(local_film_setup.hybrid_shared_shots(self.repo, ["~/x"]), 0)

    def test_status_repeats_colab_cli_and_warns_about_runtime(self):
        (self.home / local_film_setup.STATE_FILE).write_text(json.dumps({
            "upstream": {"path": str(self.repo), "url": "https://example.invalid/x.git"}, "mode": "runtime-eligible",
            "selected_tier": "16gvram-32gram", "installed_at": "2026-11-12", "runtime_installed": True, "colab_cli": {"path": "colab"}}),
            encoding="utf-8")
        with patch.object(local_film_setup, "git", return_value=SimpleNamespace(stdout="aaaaaaa\n")), \
                patch.object(local_film_setup, "run", return_value="bbbbbbb\tHEAD"), \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            local_film_setup.main(["status", "--home", str(self.home)])
        home = local_film_setup.shell_arg(str(self.home))
        self.assertIn(f"local_film_setup.py install --home {home} --tier 16gvram-32gram --colab-cli", screen.getvalue())
        self.assertIn("record-runtime", screen.getvalue())


    def test_install_hints_keep_a_local_install_local(self):
        hint = local_film_setup.install_for_colab
        self.assertEqual(hint(None), "local_film_setup.py install --tier colab")
        self.assertEqual(hint({"mode": "colab"}), "local_film_setup.py install --tier colab")
        local = hint({"mode": "runtime-eligible", "selected_tier": "16gvram-32gram", "runtime_installed": True})
        self.assertTrue(local.startswith("local_film_setup.py install --tier 16gvram-32gram --colab-cli"))
        self.assertIn("record-runtime", local)
        (self.home / local_film_setup.STATE_FILE).write_text(json.dumps(
            {"upstream": {"path": str(self.home / "gone")}, "mode": "runtime-eligible", "selected_tier": "16gvram-32gram"}), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()) as screen:
            self.assertEqual(local_film_setup.cmd_colab(argparse.Namespace(home=self.home, colab_args=["status"])), 2)
        self.assertIn("install --tier 16gvram-32gram --colab-cli", screen.getvalue())


    def test_reinstall_note_says_what_a_reinstall_does(self):
        note = local_film_setup.reinstall_note
        here = {"upstream": {"path": str(self.repo)}}
        self.assertIn("git pull --ff-only", note(here))
        self.assertIn("重新下載副本", note({}))
        self.assertIn("重新下載副本", note({"upstream": {"path": str(self.repo / "gone")}}))
        self.assertNotIn("record-runtime", note(here))
        self.assertNotIn("Colab CLI", note(here))
        self.assertIn("順便更新 Colab CLI", note({**here, "mode": "colab"}))
        both = note({**here, "runtime_installed": True, "groq_pick": "enabled"})
        self.assertIn("record-runtime", both)
        self.assertIn("groq-pick", both)

    def test_shot_paths_are_not_expanded_like_upstream(self):
        self.assertEqual(local_film_setup.copy_relative(self.repo, "~/x"), self.repo / "~" / "x")
        self.assertEqual(local_film_setup.copy_relative(self.repo, "pipeline/x"), self.repo / "pipeline" / "x")


class ColabBatchRecordTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name) / "home"
        self.repo = Path(temporary.name) / "copy"
        self.pending = local_film_setup.batch_pending_file(self.home, "h3")
        self.jobs = {"000_S01": str(self.repo / "a" / "S01"), "001_S02": str(self.repo / "a" / "S02")}

    def run_batch(self, lines, code=0):
        class FakeProcess:
            stdout = iter(lines)
            terminated = False

            def wait(self):
                return code

            def terminate(self):
                FakeProcess.terminated = True

        with patch.object(local_film_setup.subprocess, "Popen", return_value=FakeProcess()), \
                patch.object(local_film_setup, "keep_awake"), patch.object(local_film_setup, "colab_env", return_value={}), \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            result = local_film_setup.run_batch("colab", ["x"], self.repo, None, "h3", self.jobs, self.home)
        self.terminated = FakeProcess.terminated
        return result, screen.getvalue()

    def test_job_ids_follow_upstream_naming(self):
        jobs = local_film_setup.batch_jobs(self.repo, ["--gpu", "G4", "a/S01/spec.json", "--stop-after", "shots/a b.json"])
        self.assertEqual(list(jobs), ["000_S01", "001_a_b"])
        self.assertEqual(jobs["001_a_b"], str((self.repo / "shots" / "a b").resolve()))

    def test_record_lasts_from_upload_until_outputs_are_back(self):
        upload = "[batch] 2 鏡，上傳 1.2 MB …\n"
        result, _ = self.run_batch([upload, "   000_S01: OK 80 秒\n", "[batch] 完成 2/2 鏡，200 秒；成品已存回各 spec 旁邊。\n"])
        self.assertEqual(result, 0)
        self.assertFalse(self.pending.exists())
        result, screen = self.run_batch([upload, "下載失敗：/content/jobs/b1_out.zip\n"], code=1)
        self.assertEqual(result, 1)
        info = json.loads(self.pending.read_text(encoding="utf-8"))
        self.assertIs(info["stop_after"], False)
        self.assertEqual((info["session"], info["jobs"]), ("h3", self.jobs))
        self.assertTrue(info["after"].startswith("b"))
        self.assertIn("batch-pull", screen)
        self.assertIn("不要重跑 batch", screen)
        self.pending.unlink()
        result, _ = self.run_batch([upload, "上傳失敗：/tmp/b1.zip\n"], code=1)
        self.assertFalse(self.pending.exists())
        result, _ = self.run_batch(["開機失敗\n"], code=1)
        self.assertEqual(result, 1)
        self.assertFalse(self.pending.exists())

    def test_a_machine_that_is_gone_ends_upstream_endless_polling(self):
        lines = ["[batch] 2 鏡，上傳 1.2 MB …\n", "[batch] 查進度沒拿到回應（VM 上照常在跑），下一輪再查：[colab] Session 'h3' not found.\n",
                 "never read\n"]
        result, screen = self.run_batch(lines, code=-15)
        self.assertEqual(result, 1)
        self.assertTrue(self.terminated)
        self.assertFalse(self.pending.exists())
        self.assertIn("已經不在", screen)

    def test_gone_words_after_a_cli_update_notice_still_end_the_wait(self):
        lines = ["[batch] 2 鏡，上傳 1.2 MB …\n",
                 "[batch] 查進度沒拿到回應（VM 上照常在跑），下一輪再查：[colab] A newer version of the Colab CLI is available.\n",
                 "[colab] Run 'uv tool install -U google-colab-cli' to update.\n", "\n", "[colab] Session 'h3' not found.\n", "never read\n"]
        result, screen = self.run_batch(lines, code=-15)
        self.assertEqual(result, 1)
        self.assertTrue(self.terminated)
        self.assertIn("已經不在", screen)
        notice = ["[batch] 查進度沒拿到回應（VM 上照常在跑），下一輪再查：[colab] A newer version is available.\n",
                  "[colab] Run 'colab update --install' to upgrade in place.\n", "\n", "Error: timeout\n"]
        with patch.object(local_film_setup, "vm_setup_state", return_value=("gone", {})) as state:
            result, _ = self.run_batch(["[batch] 2 鏡，上傳 1.2 MB …\n"] + notice * 25, code=-15)
        self.assertEqual((result, state.call_count), (1, 1))

    def test_long_silence_checks_whether_the_machine_is_still_there(self):
        miss = "[batch] 查進度沒拿到回應（VM 上照常在跑），下一輪再查：Error: something long\n"
        lines = ["[batch] 2 鏡，上傳 1.2 MB …\n"] + [miss] * 25
        with patch.object(local_film_setup, "vm_setup_state", return_value=("gone", {})) as state:
            result, _ = self.run_batch(lines, code=-15)
        self.assertEqual((result, state.call_count), (1, 1))
        self.assertTrue(self.terminated)
        with patch.object(local_film_setup, "vm_setup_state", return_value=("ok", {})) as state:
            result, _ = self.run_batch(lines, code=1)
        self.assertEqual(state.call_count, 1)
        self.assertTrue(self.pending.exists())

    def test_watchdog_ends_upstream_waits_that_cannot_finish(self):
        class Proc:
            terminated = False

            def terminate(self):
                self.terminated = True

        running = ("ok", {"batch": "b1", "running": True})
        cases = (([running, ("ok", {"batch": "b1", "running": False, "done": False})], {}, "dead"),
                 ([("gone", {})], {}, "gone"),
                 ([("ok", {"batch": None}), ("ok", {"batch": None, "uploaded_age": 700})], {}, "missing"),
                 ([running], {"limit": 0}, "timeout"))
        for states, options, expected in cases:
            proc, watch = Proc(), {"why": None}
            with self.subTest(expected=expected), patch.object(local_film_setup, "batch_state", side_effect=states + [running] * 5):
                local_film_setup.batch_watchdog("colab", "h3", "b0", ["000_S01"], proc, threading.Event(), watch, every=0.001, **options)
            self.assertEqual((watch["why"], proc.terminated), (expected, True))
        proc, watch, stop = Proc(), {"why": None}, threading.Event()
        stop.set()
        local_film_setup.batch_watchdog("colab", "h3", "b0", [], proc, stop, watch, every=0.001)
        self.assertEqual((watch["why"], proc.terminated), (None, False))
        proc, watch = Proc(), {"why": None}
        finished = [("ok", {"batch": "b1", "running": False, "done": True})] * 50
        with patch.object(local_film_setup, "batch_state", side_effect=finished):
            stop = threading.Event()
            threading.Timer(0.05, stop.set).start()
            local_film_setup.batch_watchdog("colab", "h3", "b0", [], proc, stop, watch, every=0.02, limit=0)
        self.assertFalse(proc.terminated)  # DONE is written: upstream is about to download, even past the limit

    def test_watchdog_leaves_retried_uploads_and_finished_batches_alone(self):
        class Proc:
            terminated = False

            def terminate(self):
                self.terminated = True

        unpacked_late = ("ok", {"batch": None, "uploaded_age": 700})
        for watch in ({"why": None, "retry_at": local_film_setup.time.monotonic()}, {"why": None, "done": True}):
            proc = Proc()
            with self.subTest(watch=sorted(watch)), patch.object(local_film_setup, "batch_state", side_effect=[unpacked_late] * 100):
                stop = threading.Event()
                threading.Timer(0.1, stop.set).start()
                local_film_setup.batch_watchdog("colab", "h3", "b0", [], proc, stop, watch, every=0.01)
            self.assertEqual((watch["why"], proc.terminated), (None, False))

    def test_a_batch_ended_after_its_outputs_came_back_still_succeeds(self):
        result, _ = self.run_batch(["[batch] 2 鏡，上傳 1.2 MB …\n", "[batch] 完成 2/2 鏡，200 秒；成品已存回各 spec 旁邊。\n"], code=-15)
        self.assertEqual(result, 0)
        self.assertFalse(self.pending.exists())

    def test_batch_pull_stops_the_machine_when_the_batch_asked_for_it(self):
        ended = ("ok", {"batch": "b1", "running": False, "done": True})
        record = {"session": "h3", "after": "b1", "jobs": self.jobs, "started": "2026-11-11 10:00", "stop_after": True}
        for film, stop_code, called, words in ((False, 0, True, "關機了"), (False, 1, True, "關機沒有成功"), (True, 0, False, "先不關機"),
                                               (False, 0, True, "已經不在")):
            self.pending.parent.mkdir(parents=True, exist_ok=True)
            self.pending.write_text(json.dumps(record), encoding="utf-8")
            if film:
                (self.home / "film-pending").mkdir(exist_ok=True)
                (self.home / "film-pending" / "pipeline__y.json").write_text(json.dumps({"session": "h3", "film": "pipeline/y"}), encoding="utf-8")
            with self.subTest(film=film, stop_code=stop_code), patch.object(local_film_setup.time, "sleep"), \
                    patch.object(local_film_setup, "keep_awake"), patch.object(local_film_setup, "colab_env", return_value={}), \
                    patch.object(local_film_setup, "batch_state", return_value=ended), \
                    patch.object(local_film_setup, "fetch_batch_out", return_value=(list(self.jobs), {})), \
                    patch.object(local_film_setup.subprocess, "run", return_value=SimpleNamespace(
                        returncode=stop_code, stdout="[colab] Session 'h3' not found." if words == "已經不在" else "stopped", stderr="")) as run, \
                    contextlib.redirect_stdout(io.StringIO()) as screen:
                self.assertEqual(local_film_setup.cmd_colab_batch_pull(self.home, ["batch-pull"], 0, "colab"), 0)
            self.assertEqual(run.called, called)
            if called:
                self.assertEqual(run.call_args[0][0], ["colab", "stop", "-s", "h3"])
            self.assertIn(words, screen.getvalue())
            if film:  # the whole next step for this case: pull that film, then stop
                self.assertIn("colab pull pipeline/y", screen.getvalue())
                self.assertIn("拿回來後再 local_film_setup.py colab stop", screen.getvalue())
            (self.home / "film-pending" / "pipeline__y.json").unlink(missing_ok=True)
        self.pending.write_text(json.dumps(record), encoding="utf-8")
        partial = ("ok", {"batch": "b1", "running": False, "done": False})
        with patch.object(local_film_setup.time, "sleep"), patch.object(local_film_setup, "keep_awake"), \
                patch.object(local_film_setup, "batch_state", return_value=partial), \
                patch.object(local_film_setup, "fetch_batch_out", return_value=(["000_S01"], {})), \
                patch.object(local_film_setup.subprocess, "run") as run, contextlib.redirect_stdout(io.StringIO()) as screen:
            self.assertEqual(local_film_setup.cmd_colab_batch_pull(self.home, ["batch-pull"], 0, "colab"), 1)
        self.assertFalse(run.called)  # a batch that did not finish keeps its machine for the retakes
        self.assertIn("先不關機", screen.getvalue())

    def test_batch_pull_next_steps_name_the_machine(self):
        pending = local_film_setup.batch_pending_file(self.home, "x")
        pending.parent.mkdir(parents=True, exist_ok=True)
        pending.write_text(json.dumps({"session": "x", "after": "b1", "jobs": self.jobs, "started": "2026-11-11 10:00",
                                       "stop_after": True}), encoding="utf-8")
        (self.home / "film-pending").mkdir(exist_ok=True)
        (self.home / "film-pending" / "pipeline__y.json").write_text(json.dumps({"session": "x", "film": "pipeline/y"}), encoding="utf-8")
        ended = ("ok", {"batch": "b1", "running": False, "done": True})
        with patch.object(local_film_setup.time, "sleep"), patch.object(local_film_setup, "keep_awake"), \
                patch.object(local_film_setup, "batch_state", return_value=ended), \
                patch.object(local_film_setup, "fetch_batch_out", return_value=(list(self.jobs), {})), \
                patch.object(local_film_setup.subprocess, "run") as run, contextlib.redirect_stdout(io.StringIO()) as screen:
            local_film_setup.cmd_colab_batch_pull(self.home, ["--name", "x", "batch-pull"], 2, "colab")
        self.assertFalse(run.called)
        self.assertIn("colab --name x pull pipeline/y", screen.getvalue())
        self.assertIn("再 local_film_setup.py colab --name x stop", screen.getvalue())

    def test_run_batch_reports_what_the_watchdog_found(self):
        for why, kept, words in (("dead", True, "批次程式停了"), ("timeout", True, "2 小時"), ("missing", False, "沒有開始拍"),
                                 ("gone", False, "已經不在")):
            released = threading.Event()

            class Proc:
                def __init__(self):
                    def lines():
                        yield "[batch] 2 鏡，上傳 1.2 MB …\n"
                        released.wait(5)
                    self.stdout = lines()

                def wait(self):
                    return -15

                def terminate(self):
                    released.set()

            def fake_watchdog(cli, session, after, ids, proc, stop, watch, every=300):
                watch["why"] = why
                proc.terminate()

            with self.subTest(why=why), patch.object(local_film_setup.subprocess, "Popen", return_value=Proc()), \
                    patch.object(local_film_setup, "batch_watchdog", side_effect=fake_watchdog), \
                    patch.object(local_film_setup, "keep_awake"), patch.object(local_film_setup, "colab_env", return_value={}), \
                    contextlib.redirect_stdout(io.StringIO()) as screen:
                result = local_film_setup.run_batch("colab", ["x"], self.repo, None, "h3", self.jobs, self.home)
            self.assertEqual(result, 1)
            self.assertEqual(self.pending.exists(), kept)
            self.assertIn(words, screen.getvalue())
            self.pending.unlink(missing_ok=True)

    def test_batch_pull_tells_a_replaced_machine_from_an_upload_that_never_finished(self):
        now = local_film_setup.time.time()
        self.pending.parent.mkdir(parents=True, exist_ok=True)
        record = {"session": "h3", "after": "b1", "jobs": self.jobs, "epoch": now, "started": "2026-11-11 10:00"}
        for extra, code, words in (({"boot": now + 3600}, 1, "送出之後才開的"), ({"boot": now - 3600, "jobs_dir": False}, 1, "送出之後才開的"),
                                   ({"boot": now - 3600, "jobs_dir": True}, 0, "上傳完成前就停了")):
            self.pending.write_text(json.dumps(record), encoding="utf-8")
            with self.subTest(extra=extra), patch.object(local_film_setup, "batch_state", return_value=("ok", {"batch": None, **extra})), \
                    patch.object(local_film_setup, "keep_awake"), contextlib.redirect_stdout(io.StringIO()) as screen:
                self.assertEqual(local_film_setup.cmd_colab_batch_pull(self.home, ["batch-pull"], 0, "colab"), code)
            self.assertIn(words, screen.getvalue())
            self.assertFalse(self.pending.exists())

    def test_stop_and_a_new_batch_wait_for_the_record(self):
        self.assertIsNone(local_film_setup.batch_pending_error(self.home, "h3"))
        self.pending.parent.mkdir(parents=True)
        self.pending.write_text(json.dumps({"jobs": self.jobs, "started": "2026-11-11 10:00"}), encoding="utf-8")
        self.assertIn("batch-pull", local_film_setup.batch_pending_error(self.home, "h3"))
        self.assertIsNone(local_film_setup.batch_pending_error(self.home, "a"))
        self.assertIn("batch-pending/", local_film_setup.stop_pending_error(self.home, "h3"))
        self.assertIn("--name a batch-pull", local_film_setup.batch_pull_command("a"))

    def pull(self, states, made=("000_S01", "001_S02"), rest=("batch-pull",), record=True, errs=None):
        if record:
            self.pending.parent.mkdir(parents=True, exist_ok=True)
            self.pending.write_text(json.dumps({"session": "h3", "after": "b20261111_100000", "jobs": self.jobs,
                                                "started": local_film_setup.dt.datetime.now().strftime("%Y-%m-%d %H:%M")}), encoding="utf-8")
        with patch.object(local_film_setup.time, "sleep"), patch.object(local_film_setup, "keep_awake"), \
                patch.object(local_film_setup, "batch_state", side_effect=list(states)), \
                patch.object(local_film_setup, "fetch_batch_out", return_value=None if made is None else (list(made), errs or {})) as fetch, \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            code = local_film_setup.cmd_colab_batch_pull(self.home, list(rest), 0, "colab")
        self.fetch_call = fetch.call_args
        return code, screen.getvalue()

    def test_batch_pull_waits_then_puts_outputs_back(self):
        running, ended = ("ok", {"batch": "b20261111_100005", "running": True}), ("ok", {"batch": "b20261111_100005", "running": False, "done": True})
        code, screen = self.pull([running, ("unreachable", {}), ended])
        self.assertEqual(code, 0)
        self.assertEqual(self.fetch_call[0][2], "b20261111_100005")
        self.assertFalse(self.pending.exists())
        self.assertIn("拿回 2 鏡", screen)
        code, screen = self.pull([("ok", {"batch": "b1", "running": False, "done": False})], made=["000_S01"],
                                 errs={"001_S02": "CUDA out of memory"})
        self.assertEqual(code, 1)
        self.assertIn("沒拍出來：001_S02", screen)
        self.assertIn("CUDA out of memory", screen)
        self.assertIn("沒有正常跑完", screen)
        code, _ = self.pull([ended], made=None)
        self.assertEqual(code, 1)
        self.assertTrue(self.pending.exists())

    def test_batch_pull_when_there_is_nothing_to_wait_for(self):
        self.assertEqual(self.pull([], record=False)[0], 0)
        code, screen = self.pull([("gone", {})])
        self.assertEqual(code, 1)
        self.assertFalse(self.pending.exists())
        code, screen = self.pull([("ok", {"batch": None})])
        self.assertEqual(code, 0)
        self.assertFalse(self.pending.exists())
        self.assertIn("可以重跑 batch", screen)
        code, _ = self.pull([("unreachable", {})] * 5)
        self.assertEqual(code, 1)
        self.assertTrue(self.pending.exists())

    def test_batch_pull_timeout_and_wait_option(self):
        running = ("ok", {"batch": "b1", "running": True})
        code, screen = self.pull([running] * 3, rest=("batch-pull", "--wait", "3"), made=["000_S01"])
        self.assertEqual(code, 1)
        self.assertTrue(self.pending.exists())
        self.assertIn("先拿回來", screen)
        self.assertIn("000_S01", screen)
        self.assertEqual(self.fetch_call[0][2], "b1")
        self.assertIn("--wait <分鐘>", screen)
        self.assertIn("約 0.4 單元", screen)
        for rest in (("batch-pull", "--wait", "0"), ("batch-pull", "extra")):
            self.assertEqual(self.pull([], rest=rest)[0], 2)

    def test_batch_outputs_land_next_to_their_specs_only(self):
        def download(cli, session, remote, local):
            with zipfile.ZipFile(local, "w") as archive:
                archive.writestr("000_S01/clip.mp4", "new")
                archive.writestr("000_S01/../evil.txt", "x")
                archive.writestr("999_X/clip.mp4", "x")
            return True

        answer = json.dumps({"made": ["000_S01"], "errs": {"001_S02": "boom"}})
        with patch.object(local_film_setup, "colab_exec", return_value=answer) as run, \
                patch.object(local_film_setup, "download_file", side_effect=download):
            self.assertEqual(local_film_setup.fetch_batch_out("colab", "h3", "b1", self.jobs), (["000_S01"], {"001_S02": "boom"}))
        sent = run.call_args[0][2]
        self.assertIn("progress.jsonl", sent)
        with tempfile.TemporaryDirectory() as temporary:  # run the VM side here: only finished jobs go into the zip
            root = Path(temporary)
            for jid, files in (("000_S01", ("clip.mp4",)), ("001_S02", ("partial.tmp",))):
                (root / "b1" / jid / "out").mkdir(parents=True)
                for name in files:
                    (root / "b1" / jid / "out" / name).write_text("x", encoding="utf-8")
            (root / "b1" / "progress.jsonl").write_text(json.dumps({"event": "job", "id": "000_S01", "ok": True}) + "\n", encoding="utf-8")
            code = sent.replace("'/content/jobs/'", repr(f"{root}/"))
            out = local_film_setup.subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True).stdout
            self.assertEqual(json.loads(out.split(local_film_setup.BATCH_MARK, 1)[1])["made"], ["000_S01"])
            with zipfile.ZipFile(root / "b1_pull.zip") as archive:
                self.assertEqual(archive.namelist(), ["000_S01/clip.mp4"])
        self.assertEqual((self.repo / "a" / "S01" / "clip.mp4").read_text(encoding="utf-8"), "new")
        self.assertFalse((self.repo / "a" / "evil.txt").exists())
        with patch.object(local_film_setup, "colab_exec", return_value=None):
            self.assertIsNone(local_film_setup.fetch_batch_out("colab", "h3", "b1", self.jobs))

    def test_batch_state_finds_the_recorded_batch(self):
        for answer, expected in ((None, "unreachable"), ("", "gone"), ('{"batch": "b1", "running": false}', "ok")):
            with self.subTest(answer=answer), patch.object(local_film_setup, "colab_exec", return_value=answer) as run:
                self.assertEqual(local_film_setup.batch_state("colab", "h3", "b20261111_100000", ["000_S01"])[0], expected)
            self.assertIn("run_batch.py", run.call_args[0][2])


class TimingAndGuardTests(unittest.TestCase):
    def test_continuous_and_frame24_have_distinct_trim_results(self):
        self.assertEqual(film_voice_reply.trim_window(0.02, 2.02, 2.05, "continuous"), (0.02, 2.02))
        self.assertEqual(film_voice_reply.trim_window(0.02, 2.02, 2.05, "frame24"), (0.0, 2.0))
        self.assertEqual(film_voice_reply.trim_window(0, 2.049, 2.049, "frame24")[1], 49 / 24)

    def test_invalid_trim_and_unknown_algorithm_stop(self):
        for start, end, duration, algorithm in [(2, 1, 3, "frame24"), (-1, 2, 3, "continuous"), (0, 2, 3, "unknown"), (0, float("inf"), 3, "frame24")]:
            with self.subTest(algorithm=algorithm, start=start):
                with self.assertRaises(ValueError):
                    film_voice_reply.trim_window(start, end, duration, algorithm)

    def test_unknown_runtime_is_not_predicted(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "make_film.py").write_text("FPS = 24\ndef edl():\n    return []\n")
            with self.assertRaisesRegex(ValueError, "未知"):
                film_voice_reply.runtime_timing(directory)

    def test_runtime_signature_is_read_without_execution(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            runtime = directory / "make_film.py"
            runtime.write_text("raise RuntimeError('must never execute')\nSR, FPS = 48000, 24\ndef edl():\n    return []\ndef frames_for(duration):\n    return 24\ndef shot_secs(shot, picks):\n    return 1\n")
            function = next(node for node in ast.parse(runtime.read_text()).body if isinstance(node, ast.FunctionDef))
            for node in ast.walk(function):
                if hasattr(node, "type_params"):
                    node._fields = tuple(field for field in node._fields if field != "type_params")
            signature = hashlib.sha256(ast.dump(function, include_attributes=False).encode()).hexdigest()
            helpers = {node.name: {film_voice_reply.function_signature(node)} for node in ast.parse(runtime.read_text()).body
                       if isinstance(node, ast.FunctionDef) and node.name in {"frames_for", "shot_secs"}}
            with patch.dict(film_voice_reply.TIMING_SIGNATURES, {signature: "frame24"}), patch.dict(film_voice_reply.TIMING_HELPERS, helpers, clear=True):
                self.assertEqual(film_voice_reply.runtime_timing(directory)["algorithm"], "frame24")
                runtime.write_text(runtime.read_text().replace("48000, 24", "48000, 30"))
                with self.assertRaisesRegex(ValueError, "未知"):
                    film_voice_reply.runtime_timing(directory)

    def guard_fixture(self, directory, mode="fixed", schema=2):
        voice = directory / film_voice_reply.VR_DIR
        voice.mkdir(parents=True)
        cfg = {"shots": [{"id": "shot-01", "line": {"who": "host", "text": "測試", "at": 0.2}}]}
        if mode is not None:
            cfg["voice_mode"] = mode
        (directory / "film.json").write_text(json.dumps(cfg))
        (directory / "make_film.py").write_text("runtime fixture")
        (voice / "manifest.json").write_text("{}")
        (directory / "out/voice_picks.json").write_text("{}")
        audio = voice / "line0.wav"
        audio.write_bytes(b"synthetic fixture")
        timing = {"algorithm": "frame24", "fps": 24, "sha256": "fixture"}
        files = [directory / "film.json", directory / "make_film.py", voice / "manifest.json", directory / "out/voice_picks.json", audio]
        report = {"schema": schema, "runtime_timing": timing, "ok": True,
                  "hashes": {filename.relative_to(directory).as_posix(): film_voice_reply.sha256(filename) for filename in files}}
        (voice / "check.json").write_text(json.dumps(report))
        return cfg, timing

    def test_old_report_and_default_mode_cannot_bypass_stage_guard(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            self.guard_fixture(directory, mode=None, schema=1)
            reason = local_film_setup.film_voice_guard(directory, ["film", str(directory), "h3"], 0)
            self.assertIn("fixed", reason)

    def test_stale_report_and_mutated_audio_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            _, timing = self.guard_fixture(directory, schema=1)
            with patch.object(film_voice_reply, "runtime_timing", return_value=timing):
                self.assertIn("過舊", film_voice_reply.checked_report_error(directory))
                report_path = directory / film_voice_reply.VR_DIR / "check.json"
                report = json.loads(report_path.read_text())
                report["schema"] = 2
                report_path.write_text(json.dumps(report))
                self.assertIsNone(local_film_setup.film_voice_guard(directory, ["film", str(directory), "h3"], 0))
                (directory / film_voice_reply.VR_DIR / "line0.wav").write_bytes(b"changed")
                self.assertIn("變更", film_voice_reply.checked_report_error(directory))

    def test_film_options_cannot_hide_protected_stages(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            self.guard_fixture(directory)
            for option in (["--en", "ONLY=shot-01"], ["--unknown=value"]):
                with self.subTest(option=option):
                    self.assertIsNotNone(local_film_setup.film_voice_guard(
                        directory, ["film", *option, str(directory), "voices"], 0))
            for option in (["--env", "ONLY=shot-01"], ["--env=ONLY=shot-01"], ["--"]):
                with self.subTest(option=option):
                    self.assertIn("BreezyVoice", local_film_setup.film_voice_guard(
                        directory, ["film", *option, str(directory), "voices"], 0))
            self.assertIsNotNone(local_film_setup.film_voice_guard(directory, ["film", "--env"], 0))

    def test_per_line_voice_override_and_voices_stage_stop(self):
        cfg = {"voice_mode": "fixed", "shots": [{"id": "shot", "line": {"voice_mode": "h3_ref"}}]}
        self.assertTrue(film_voice_reply.voice_mode_errors(cfg, film_voice_reply.film_lines(cfg)))
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            self.guard_fixture(directory)
            self.assertIn("BreezyVoice", local_film_setup.film_voice_guard(directory, ["film", str(directory), "voices"], 0))

    def test_film_folder_names_that_break_upstream_commands_are_refused(self):
        guard = local_film_setup.film_voice_guard
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            for name in ("牛頓(上)", "A&B之戰", "Bravo 之戰", "a;b", "a'b", "a$b"):
                with self.subTest(name=name):
                    (repo / "pipeline" / name).mkdir(parents=True)
                    self.assertIn("引號", guard(repo, ["film", f"pipeline/{name}", "h3"], 0))
            for name in ("牛頓之戰", "my_battle-2", "v1.2"):
                with self.subTest(name=name):
                    (repo / "pipeline" / name).mkdir(parents=True)
                    self.assertIsNone(guard(repo, ["film", f"pipeline/{name}", "h3"], 0))

    def test_battle_folder_needs_named_known_stages(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text("{}", encoding="utf-8")
            guard = local_film_setup.film_voice_guard
            self.assertIn("明列 stage", guard(directory, ["film", str(directory)], 0))
            self.assertIn("不認得", guard(directory, ["film", str(directory), "voices"], 0))
            self.assertIsNone(guard(directory, ["film", str(directory), "yue"], 0))
            self.assertIsNone(guard(directory, ["film", str(directory), "specs", "h3"], 0))
            self.assertIn("金鑰", guard(directory, ["film", "--env", "KIE_API_KEY=x", str(directory), "yue"], 0))

    def test_battle_stages_cannot_cross_a_human_gate(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text("{}", encoding="utf-8")
            guard = local_film_setup.film_voice_guard
            for stages in (["songs", "dj", "audio"], ["chars", "scenes"], ["frames"], ["cut", "review", "srt"],
                           ["audio", "specs", "h3"], ["audio", "cut", "review", "srt"], ["songtext", "yue"]):
                with self.subTest(stages=stages):
                    self.assertIsNone(guard(directory, ["film", str(directory), *stages], 0))
            for stages in (["audio", "chars"], ["h3", "cut"], ["yue", "songs"], ["audio", "specs", "h3", "cut"],
                           ["specs", "audio"], ["specs", "h3", "audio"], ["chars", "scenes", "frames"], ["scenes", "frames"],
                           ["frames", "specs"]):
                with self.subTest(stages=stages):
                    self.assertIn("一次只跑一段", guard(directory, ["film", str(directory), *stages], 0))
            for stages in (["audio", "h3", "specs"], ["scenes", "chars"], ["srt", "cut"], ["yue", "songtext"]):
                with self.subTest(stages=stages):
                    self.assertIn("順序", guard(directory, ["film", str(directory), *stages], 0))

    def test_battle_specs_and_cut_need_a_leading_audio_when_songs_are_local(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text(json.dumps({"rappers": {"A": {"song": "song/A_v2.mp3"}}}), encoding="utf-8")
            (directory / "song").mkdir()
            (directory / "song" / "A_v2.mp3").write_bytes(b"x")
            guard = local_film_setup.film_voice_guard
            for stages in (["specs", "h3"], ["cut", "review", "srt"], ["specs"]):
                with self.subTest(stages=stages):
                    self.assertIn("前面要帶 audio", guard(directory, ["film", str(directory), *stages], 0))
            for stages in (["audio", "specs", "h3"], ["audio", "cut", "review", "srt"], ["h3"], ["review", "srt"]):
                with self.subTest(stages=stages):
                    self.assertIsNone(guard(directory, ["film", str(directory), *stages], 0))

    def test_battle_audio_must_name_dj_tts_when_breezyvoice_lines_exist(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text("{}", encoding="utf-8")
            guard = local_film_setup.film_voice_guard
            self.assertIsNone(guard(directory, ["film", str(directory), "audio"], 0))
            (directory / "out" / "voice" / "bv").mkdir(parents=True)
            (directory / "out" / "voice" / "bv" / "dj_open.wav").write_bytes(b"x")
            self.assertIn("DJ_TTS", guard(directory, ["film", str(directory), "audio"], 0))
            self.assertIn("DJ_TTS", guard(directory, ["film", str(directory), "audio", "specs", "h3"], 0))
            self.assertIsNone(guard(directory, ["film", "--env", "DJ_TTS=breezyvoice", str(directory), "audio"], 0))
            self.assertIsNone(guard(directory, ["film", "--env=DJ_TTS=ming", str(directory), "audio"], 0))
            self.assertIn("DJ_TTS", guard(directory, ["film", str(directory), "dj"], 0))
            self.assertIsNone(guard(directory, ["film", "--env", "DJ_TTS=breezyvoice", str(directory), "dj"], 0))
            (directory / "out" / "voice" / "bv" / "dj_open.wav").unlink()
            (directory / "out" / "bv.json").write_text("{}", encoding="utf-8")
            for stages in (["dj"], ["dj", "audio"], ["audio", "specs", "h3"]):
                with self.subTest(stages=stages):
                    self.assertIn("DJ_TTS", guard(directory, ["film", str(directory), *stages], 0))
            self.assertIsNone(guard(directory, ["film", str(directory), "chars", "scenes"], 0))
            self.assertIsNone(guard(directory, ["film", str(directory), "frames"], 0))

    def test_battle_audio_stops_on_failed_dj_lines_until_cleared_or_allowed(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text("{}", encoding="utf-8")
            ming = directory / "out" / "voice" / "ming"
            ming.mkdir(parents=True)
            (ming / "asr_picks.json").write_text(json.dumps({"dj_open": {"needs_review": True}, "dj_end": {"needs_review": False}}), encoding="utf-8")
            (ming / "dj_open.wav").write_bytes(b"x")
            (ming / "dj_end.wav").write_bytes(b"x")
            guard = local_film_setup.film_voice_guard
            with patch.dict(local_film_setup.os.environ, {}, clear=False):
                local_film_setup.os.environ.pop("ALLOW_REVIEW", None)
                self.assertIn("dj_open", guard(directory, ["film", str(directory), "audio"], 0))
                self.assertIsNone(guard(directory, ["film", str(directory), "dj"], 0))
                self.assertIsNone(guard(directory, ["film", "--env", "ALLOW_REVIEW=1", str(directory), "audio"], 0))
                for env in (["--env", "ALLOW_REVIEW=1"], []):
                    with self.subTest(env=env):
                        if not env:
                            local_film_setup.os.environ["ALLOW_REVIEW"] = "1"
                        self.assertIn("單獨跑 dj", guard(directory, ["film", *env, str(directory), "dj"], 0))
                        self.assertIn("單獨跑 dj", guard(directory, ["film", *env, str(directory), "dj", "audio"], 0))
                local_film_setup.os.environ.pop("ALLOW_REVIEW", None)
                (ming / "dj_open.wav").unlink()
                self.assertIsNone(guard(directory, ["film", str(directory), "dj", "audio"], 0))

    def test_battle_h3_lists_shots_once_some_are_made(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text("{}", encoding="utf-8")
            guard = local_film_setup.film_voice_guard
            with patch.dict(local_film_setup.os.environ, {}, clear=False):
                local_film_setup.os.environ.pop("ONLY", None)
                self.assertIsNone(guard(directory, ["film", str(directory), "specs", "h3"], 0))
                for name in ("L01", "L02"):
                    (directory / "out" / "h3" / name).mkdir(parents=True)
                    (directory / "out" / "h3" / name / "spec.json").write_text("{}", encoding="utf-8")
                (directory / "out" / "h3" / "L01" / "clip.mp4").write_bytes(b"x")
                why = guard(directory, ["film", str(directory), "specs", "h3"], 0)
                self.assertIn("ONLY", why)
                self.assertIn("L02", why)
                self.assertIsNone(guard(directory, ["film", "--env", "ONLY=L02", str(directory), "specs", "h3"], 0))
                why = guard(directory, ["film", "--env", "ONLY=L01 L02", str(directory), "specs", "h3"], 0)
                self.assertIn("out/h3/L01/clip.mp4", why)
                self.assertNotIn("out/h3/L02", why)
                self.assertIsNone(guard(directory, ["film", str(directory), "specs"], 0))
                local_film_setup.os.environ["ONLY"] = "L02"
                self.assertIsNone(guard(directory, ["film", str(directory), "specs", "h3"], 0))

    def test_battle_forget_hints_name_the_machine_and_folder(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "b"
            (film / "out" / "h3" / "L01").mkdir(parents=True)
            (film / "battle.json").write_text("{}", encoding="utf-8")
            (film / "out" / "h3" / "L01" / "spec.json").write_text("{}", encoding="utf-8")
            (film / "out" / "h3" / "L01" / "clip.mp4").write_bytes(b"x")
            guard = local_film_setup.film_voice_guard
            with patch.dict(local_film_setup.os.environ, {}, clear=False):
                local_film_setup.os.environ.pop("ONLY", None)
                why = guard(repo, ["--name", "x", "film", "pipeline/b", "specs", "h3"], 2)
                self.assertIn("local_film_setup.py colab --name x forget pipeline/b out/h3/<鏡號>/clip.mp4", why)
                why = guard(repo, ["--name", "x", "film", "--env", "ONLY=L01", "pipeline/b", "specs", "h3"], 2)
                self.assertIn("local_film_setup.py colab --name x forget pipeline/b out/h3/L01/clip.mp4", why)
                self.assertNotRegex(why, r"local_film_setup\.py colab (start|stop|pull|batch-pull|forget)")

    def test_battle_dj_forget_command_runs_as_printed(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "b"
            ming = film / "out" / "voice" / "ming"
            ming.mkdir(parents=True)
            (film / "battle.json").write_text("{}", encoding="utf-8")
            (ming / "asr_picks.json").write_text(json.dumps({"dj_open": {"needs_review": True}}), encoding="utf-8")
            (ming / "dj_open.wav").write_bytes(b"x")
            with patch.dict(local_film_setup.os.environ, {}, clear=False), \
                    patch.object(local_film_setup, "on_windows", return_value=False):
                local_film_setup.os.environ.pop("ALLOW_REVIEW", None)
                why = local_film_setup.film_voice_guard(repo, ["--name", "x", "film", "pipeline/b", "audio"], 2)
        words = local_film_setup.shlex.split(why.split("後用 ", 1)[1].split(" 清掉", 1)[0])
        self.assertEqual(words[:5], ["local_film_setup.py", "colab", "--name", "x", "forget"])
        self.assertEqual(words[5:], ["pipeline/b", "out/voice/ming/dj_open.wav", "out/voice/ming/cand/dj_open_*",
                                     "out/voice/ming/cand_trunc/dj_open_*"])
        with tempfile.TemporaryDirectory() as temporary:
            (Path(temporary) / "pipeline" / "b").mkdir(parents=True)
            self.assertIsNone(local_film_setup.forget_targets(Path(temporary), words[5:])[2])

    def test_battle_dj_hint_sends_aligned_or_paused_films_to_dj_redo(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "b"
            ming = film / "out" / "voice" / "ming"
            ming.mkdir(parents=True)
            (film / "battle.json").write_text(json.dumps({"dj": {"lines": {"open": "開場", "verdict": "定論"}}}), encoding="utf-8")
            (film / "out" / "voice" / "ref_K.wav").write_bytes(b"designed reference")
            (ming / "asr_picks.json").write_text(json.dumps({"dj_open": {"needs_review": True}}), encoding="utf-8")
            for name in ("dj_open.wav", "dj_open_orig.wav", "dj_align.json", "dj_align_orig.json"):
                (ming / name).write_bytes(b"x")
            sha = local_film_setup.hashlib.sha256(b"x").hexdigest()
            settings = ming / "pause_settings.json"

            def guard():
                return local_film_setup.film_voice_guard(repo, ["film", "pipeline/b", "audio"], 0)

            with patch.dict(local_film_setup.os.environ, {}, clear=False), \
                    patch.object(local_film_setup, "on_windows", return_value=False):
                for key in ("ALLOW_REVIEW", "DJ_TTS"):
                    local_film_setup.os.environ.pop(key, None)
                why = guard()
                redo = local_film_setup.shlex.split(why.split("的電腦上跑：", 1)[1].split("。它會", 1)[0])
                self.assertEqual(redo[0], "python3")
                self.assertEqual(Path(redo[1]).name, "dj_redo.py")
                self.assertTrue(Path(redo[1]).is_file())
                self.assertEqual(redo[2:], [str(film.resolve()), "open"])
                self.assertIn("不要用 forget 清", why)
                self.assertNotIn("colab forget", why)
                self.assertIn("整個取代", why)
                self.assertIn("取代那台的舊資料夾", why)
                self.assertIn("在那台改過 battle.json", why)  # an edited dj.tts comes back too
                self.assertIn('--pause "open 字=秒', why)  # paused, and no saved setting yet
                settings.write_text(json.dumps({"pauses": {"open": {"args": ["開=0.3"], "wav": sha}}}), encoding="utf-8")
                self.assertNotIn("--pause", guard())  # the tool left this very recording: its setting is used
                settings.write_text(json.dumps({"pauses": {"open": {"args": ["開=0.3"], "wav": "older"}}}), encoding="utf-8")
                (ming / "dj_open_orig.wav").unlink()
                lost = guard()  # a recorded pause and no original any more: a new voice; audio would drop the pause
                self.assertIn("pause_settings.json 記著 open 的停頓", lost)
                self.assertIn(" --rebuild", lost)
                self.assertNotIn("colab forget", lost)
                settings.write_text(json.dumps({"pauses": {}, "approved": {"open": sha}}), encoding="utf-8")
                heard = guard()  # a person kept this take with --allow-review: do not send it to be recorded again
                self.assertIn("已經有人聽過", heard)
                self.assertIn("--env ALLOW_REVIEW=1", heard)
                self.assertNotIn("dj_redo.py", heard)
                both = local_film_setup.film_voice_guard(repo, ["film", "pipeline/b", "dj", "audio"], 0)
                self.assertIn("先單獨跑 dj", both)  # ALLOW_REVIEW=1 cannot ride along with dj
                (ming / "dj_verdict.wav").write_bytes(b"y")
                (ming / "asr_picks.json").write_text(json.dumps({"dj_open": {"needs_review": True}, "dj_verdict": {"needs_review": True}}),
                                                     encoding="utf-8")
                mixed = guard()
                command = local_film_setup.shlex.split(mixed.split("的電腦上跑：", 1)[1].split("。它會", 1)[0])
                self.assertEqual(command[2:], [str(film.resolve()), "verdict"])  # the take a person kept is not sent again
                self.assertIn("open 已經有人聽過留下", mixed)
                (ming / "dj_verdict.wav").unlink()
                (ming / "asr_picks.json").write_text(json.dumps({"dj_open": {"needs_review": True}}), encoding="utf-8")
                settings.write_text(json.dumps({"approved": {"open": "older"}}), encoding="utf-8")
                self.assertIn("dj_redo.py", guard())  # approved, but the file changed since
                settings.write_text(json.dumps({"pending": {"mode": "redo", "keys": ["open", "verdict"], "plan": {}, "stage": "dj"}}),
                                    encoding="utf-8")
                again = guard()
                self.assertIn("還沒做完", again)
                self.assertIn("取代那台的舊資料夾", again)  # both trips replace a whole folder
                self.assertIn("在那台改過 battle.json", again)  # an edited dj.tts comes back too
                command = local_film_setup.shlex.split(re.split(r"[（；]", again.split("接著做：", 1)[1])[0])
                self.assertEqual(command[2:], [str(film.resolve()), "open", "verdict"])
                self.assertNotIn("--allow-review", again)  # it did not stop at the ASR check
                self.assertNotIn("dj.tts", again)
                self.assertEqual(local_film_setup.shlex.split(again.split("就跑 ", 1)[1].split("。", 1)[0])[2:],
                                 [str(film.resolve()), "--abandon"])
                settings.write_text(json.dumps({"pending": {"mode": "redo", "keys": ["open", "verdict"], "plan": {}, "stage": "dj",
                                                            "failed": {"open": sha}}}), encoding="utf-8")
                stopped = guard()
                self.assertIn("--allow-review", stopped)
                self.assertIn("先改 battle.json 那幾句的 dj.tts", stopped)
                settings.write_text(json.dumps({"pending": {"mode": "redo", "keys": ["open", "verdict"], "plan": {}, "stage": "dj",
                                                            "cut": ["verdict"]}}), encoding="utf-8")
                cut = guard()
                self.assertIn("verdict，先改 battle.json 那幾句的 dj.tts", cut)  # every candidate cut short: new text first
                self.assertNotIn("--allow-review", cut)
                settings.write_text(json.dumps({"pending": {"mode": "redo", "keys": ["open", "verdict"], "plan": {}, "stage": "recording",
                                                            "failed": {"open": sha}}}), encoding="utf-8")
                self.assertNotIn("dj.tts", guard())  # stopped before the results were sorted out
                settings.write_text(json.dumps({"pending": {"mode": "redo", "keys": ["open", "verdict"], "plan": {}, "stage": "dj",
                                                            "failed": {"open": sha}, "missing": ["verdict"]}}), encoding="utf-8")
                self.assertNotIn("--allow-review", guard())  # dj_redo refuses it while a line was not recorded
                settings.write_text(json.dumps({"pending": {"mode": "redo", "keys": ["open", "verdict"], "plan": {}, "stage": "dj",
                                                            "failed": {"open": "saved again since"}}}), encoding="utf-8")
                self.assertNotIn("--allow-review", guard())  # the take changed after the stop: dj_redo refuses it
                for part in ("early", "cut"):
                    settings.write_text(json.dumps({"pending": {"mode": "redo", "keys": ["open", "verdict"], "plan": {}, "stage": "dj",
                                                                "failed": {"open": sha}, part: ["verdict"]}}), encoding="utf-8")
                    self.assertNotIn("--allow-review", guard())  # dj_redo refuses it while a line is unfinished or cut short
                for stages, stopped in ((["chars", "scenes"], False), (["frames"], False), (["audio", "specs", "h3"], True), (["dj", "audio"], True),
                                        (["audio", "cut", "review", "srt"], True), (["h3"], True), (["srt"], True)):
                    with self.subTest(stages=stages):  # an unfinished run stops every film that uses the DJ voice
                        why = local_film_setup.film_voice_guard(repo, ["film", "pipeline/b", *stages], 0)
                        self.assertEqual("還沒做完" in (why or ""), stopped)
                settings.write_text(json.dumps({"pending": {"mode": "rebuild", "plan": {}}}), encoding="utf-8")
                rebuild = guard()
                self.assertIn(" --rebuild", rebuild)
                self.assertNotIn("--allow-review", rebuild)  # dj_redo refuses it with --rebuild
                for name in ("dj_align.json", "dj_align_orig.json", "pause_settings.json"):
                    (ming / name).unlink()
                plain = guard()  # never aligned or paused: forget is enough
                self.assertIn("local_film_setup.py colab forget pipeline/b out/voice/ming/dj_open.wav", plain)
                self.assertNotIn("dj_redo.py", plain)

    def test_battle_film_waits_for_recorded_pauses_after_a_new_voice(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "b"
            ming = film / "out" / "voice" / "ming"
            ming.mkdir(parents=True)
            (film / "battle.json").write_text(json.dumps({"dj": {"lines": {"open": "開場", "verdict": "定論"}}}), encoding="utf-8")
            for name in ("dj_open.wav", "dj_verdict.wav"):
                (ming / name).write_bytes(b"new voice")
            (film / "out" / "voice" / "ref_K.wav").write_bytes(b"the new designed voice")
            settings = ming / "pause_settings.json"
            settings.write_text(json.dumps({"pauses": {"verdict": {"args": ["下毒=0.3"], "wav": "old voice"},
                                                       "open": {"args": [], "wav": "old voice"}}}), encoding="utf-8")

            def guard(*stages, **env):
                return local_film_setup.battle_film_error(film, list(stages), env)

            with patch.object(local_film_setup, "on_windows", return_value=False), patch.dict(local_film_setup.os.environ, {}, clear=False):
                for key in ("ALLOW_REVIEW", "DJ_TTS"):
                    local_film_setup.os.environ.pop(key, None)
                self.assertTrue(local_film_setup.dj_timing_used(film))  # only the settings are left
                why = guard("audio")
                self.assertIn("pause_settings.json 記著 verdict 的停頓", why)
                self.assertIn("取代那台的舊資料夾", why)  # both trips replace a whole folder
                self.assertIn("在那台改過 battle.json", why)  # an edited dj.tts comes back too
                self.assertNotIn("open", why.split("的停頓")[0])  # a line recorded without a pause is fine
                self.assertTrue(why.endswith("--pause verdict"))  # the command ends the message, nothing glued to it
                undo = local_film_setup.shlex.split(why.split("就在那台跑：", 1)[1])
                self.assertEqual(undo[2:], [str(film.resolve()), "--rebuild", "--pause", "verdict"])
                self.assertIn("--rebuild", guard("audio", "specs", "h3"))
                self.assertIsNone(guard("dj"))  # recording the new voice comes first
                self.assertIsNone(guard("chars", "scenes"))
                self.assertIsNone(guard("frames"))
                self.assertIsNone(guard("audio", DJ_TTS="breezyvoice"))
                (ming / "asr_picks.json").write_text(json.dumps({"dj_open": {"needs_review": True}}), encoding="utf-8")
                failed = guard("audio")
                redo = local_film_setup.shlex.split(failed.split("的電腦用 ", 1)[1].split(" 重念", 1)[0])
                self.assertEqual(redo[2:], [str(film.resolve()), "open"])
                self.assertIn("先改 battle.json 的 dj.tts", failed)
                self.assertIn("--env ALLOW_REVIEW=1", failed)  # a person may keep the take instead
                (ming / "dj_verdict.wav").unlink()  # every candidate cut short: no take at all
                both = guard("audio")
                redo = local_film_setup.shlex.split(both.split("的電腦用 ", 1)[1].split(" 重念", 1)[0])
                self.assertEqual(redo[2:], [str(film.resolve()), "open", "verdict"])
                self.assertIn("沒過聽寫的 open 人實際聽過", both)  # a person can hear only a line that has a take
                self.assertIn("verdict 要先照上面重念出口白", both)  # --rebuild needs every take
                self.assertTrue(both.endswith("--pause verdict"))
                (ming / "asr_picks.json").unlink()
                absent = guard("audio")
                self.assertIn("有句子沒有口白（verdict）", absent)
                self.assertNotIn("人實際聽過", absent)
                (ming / "asr_picks.json").write_text(json.dumps({"dj_open": {"needs_review": True}}), encoding="utf-8")
                (ming / "dj_verdict.wav").write_bytes(b"new voice")
                ledger = json.loads(settings.read_text(encoding="utf-8"))
                ledger["approved"] = {"open": local_film_setup.hashlib.sha256(b"new voice").hexdigest()}  # a person kept it
                settings.write_text(json.dumps(ledger), encoding="utf-8")
                kept = guard("audio")
                self.assertNotIn("有句子", kept)  # nothing to record again
                self.assertIn(" --rebuild", kept)
                ledger.pop("approved")
                settings.write_text(json.dumps(ledger), encoding="utf-8")
                (ming / "dj_verdict_orig.wav").write_bytes(b"untouched")  # the pause is back
                self.assertNotIn("pause_settings.json 記著", guard("audio") or "")
                (ming / "dj_verdict_orig.wav").unlink()
                (film / "battle.json").write_text(json.dumps({"dj": {"lines": {"open": "開場", "ending": "定論"}}}), encoding="utf-8")
                self.assertNotIn("pause_settings.json 記著", guard("audio") or "")  # verdict was renamed: its setting is moot

    def test_battle_dj_stops_while_the_reference_voice_is_missing_but_lines_have_takes(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "b"
            ming, bv = film / "out" / "voice" / "ming", film / "out" / "voice" / "bv"
            ming.mkdir(parents=True)
            (film / "battle.json").write_text(json.dumps({"dj": {"lines": {"open": "開場", "end": "收尾"}}}), encoding="utf-8")
            ref = film / "out" / "voice" / "ref_K.wav"

            def guard(*stages, **env):
                return local_film_setup.battle_film_error(film, list(stages), env, "x", "pipeline/b")

            with patch.object(local_film_setup, "on_windows", return_value=False), patch.dict(local_film_setup.os.environ, {}, clear=False):
                for key in ("ALLOW_REVIEW", "DJ_TTS"):
                    local_film_setup.os.environ.pop(key, None)
                self.assertIsNone(guard("dj"))  # a new film: upstream designs the reference, then records every line
                (ming / "dj_gone.wav").write_bytes(b"a renamed line")
                self.assertIsNone(guard("dj"))  # not in battle.json: upstream neither skips nor mixes it
                (ming / "dj_open.wav").write_bytes(b"old voice")
                why = guard("dj", "audio")  # forget took only the reference: a new one, and open skipped in the old voice
                self.assertIn("ref_K.wav 不在", why)
                self.assertIn("open 已經有口白", why)
                self.assertIn("forgotten/b/", why)
                words = local_film_setup.shlex.split(why.rsplit("先 ", 1)[1].split("，再跑 dj", 1)[0])
                self.assertEqual(words[:5], ["local_film_setup.py", "colab", "--name", "x", "forget"])
                self.assertEqual(words[5:], ["pipeline/b", "out/voice/ref_K.wav", "out/voice/ming/dj_*", "out/voice/ming/cand/dj_*",
                                             "out/voice/ming/cand_trunc/dj_*"])
                self.assertIsNone(local_film_setup.forget_targets(repo, words[5:])[2])
                self.assertNotIn("ref_K.wav 不在", guard("audio") or "")  # audio designs nothing
                ref.write_bytes(b"the voice open was recorded with")
                self.assertIsNone(guard("dj"))
                ref.unlink()
                bv.mkdir(parents=True)
                self.assertIsNone(guard("dj", DJ_TTS="breezyvoice"))  # BreezyVoice takes live in out/voice/bv
                (bv / "dj_end.wav").write_bytes(b"old voice")
                why = guard("dj", DJ_TTS="breezyvoice")
                self.assertIn("end 已經有口白", why)
                words = local_film_setup.shlex.split(why.rsplit("先 ", 1)[1].split("，再跑 dj", 1)[0])
                self.assertEqual(words[5:], ["pipeline/b", "out/voice/ref_K.wav", "out/voice/bv/dj_*", "out/voice/bv/cand/dj_*"])
                (bv / "dj_end.wav").unlink()
                (ming / "dj_align.json").write_bytes(b"{}")  # aligned: a pause may have been put in by hand
                why = guard("dj")
                dry = local_film_setup.shlex.split(why.split("的電腦跑 ", 1)[1].split("，它會列出", 1)[0])
                self.assertEqual(dry[2:], [str(film.resolve()), "--rebuild", "--dry-run"])
                words = local_film_setup.shlex.split(why.split("；再 ", 1)[1].split("，清完只跑 dj", 1)[0])
                self.assertEqual(words[5:], ["pipeline/b", "out/voice/ref_K.wav", "out/voice/ming/dj_*", "out/voice/ming/cand/dj_*",
                                             "out/voice/ming/cand_trunc/dj_*"])
                self.assertLess(why.index("--dry-run"), why.index("colab --name x forget"))  # listed before the originals are cleared
                self.assertIn("--rebuild（沒有紀錄的那幾句用 --pause 給）", why)
                self.assertIn("本機 runtime 在別台電腦的話", why)  # the dj_redo commands carry this computer's paths
                self.assertIn("取代那台的舊資料夾", why)  # a merge on the way there leaves the old voice's originals
                self.assertIn("在那台改過 battle.json", why)  # an edited dj.tts comes back too
                self.assertIn("中間不要再從這台帶", why)  # a trip between the redo and --rebuild would undo the redo
                self.assertIn("out/voice/ming 整個取代這台的", why)
                self.assertTrue(why.endswith("再跑 audio"))

    def test_battle_film_stops_on_broken_dj_notes_or_settings(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "b"
            ming = film / "out" / "voice" / "ming"
            ming.mkdir(parents=True)
            (film / "battle.json").write_text(json.dumps({"dj": {"lines": {"open": "開場"}}}), encoding="utf-8")
            (film / "out" / "voice" / "ref_K.wav").write_bytes(b"designed reference")
            (ming / "dj_open.wav").write_bytes(b"x")
            notes, settings = ming / "asr_picks.json", ming / "pause_settings.json"

            def guard(*stages, **env):
                return local_film_setup.battle_film_error(film, list(stages), env)

            with patch.object(local_film_setup, "on_windows", return_value=False), patch.dict(local_film_setup.os.environ, {}, clear=False):
                for key in ("ALLOW_REVIEW", "DJ_TTS"):
                    local_film_setup.os.environ.pop(key, None)
                notes.write_text('{"dj_op', encoding="utf-8")  # upstream stopped while writing it
                for stages in (["audio"], ["dj"], ["audio", "specs", "h3"]):
                    with self.subTest(stages=stages):
                        why = guard(*stages)
                        self.assertIn("asr_picks.json 壞了", why)
                        self.assertIn("dj_redo.py", why)
                self.assertIsNone(guard("chars", "scenes"))
                self.assertIsNone(guard("frames"))
                self.assertNotIn("asr_picks.json 壞了", guard("audio", DJ_TTS="breezyvoice") or "")  # BreezyVoice keeps its own notes
                notes.write_text(json.dumps({"dj_open": {"needs_review": False}}), encoding="utf-8")
                self.assertIsNone(guard("audio"))
                for body in ("[]", "{", '"text"'):
                    with self.subTest(body=body):
                        settings.write_text(body, encoding="utf-8")
                        why = guard("audio")
                        self.assertIn("pause_settings.json 壞了", why)
                        self.assertIn(".dj_redo_backup/", why)
                notes.write_text("", encoding="utf-8")
                both = guard("dj")
                self.assertIn("pause_settings.json 壞了", both)
                self.assertIn("asr_picks.json 壞了", both)
                settings.write_text(json.dumps({"pending": {"mode": "redo", "keys": ["open"], "stage": "recording"}}), encoding="utf-8")
                why = guard("audio")  # stopped while upstream wrote asr_picks.json: the tool finishes that itself
                self.assertIn("還沒做完", why)
                self.assertNotIn("asr_picks.json 壞了", why)

    def test_battle_guard_leaves_out_renamed_lines(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "b"
            ming = film / "out" / "voice" / "ming"
            ming.mkdir(parents=True)
            (film / "battle.json").write_text(json.dumps({"dj": {"lines": {"open": "開場", "ending": "收尾"}}}), encoding="utf-8")
            (film / "out" / "voice" / "ref_K.wav").write_bytes(b"designed reference")
            for name in ("dj_open.wav", "dj_ending.wav", "dj_end.wav", "dj_align.json", "dj_align_orig.json"):
                (ming / name).write_bytes(b"x")
            # end was renamed to ending: its old failed note is still in asr_picks.json (dj_redo.py keeps notes it does not own)
            (ming / "asr_picks.json").write_text(json.dumps({"dj_end": {"needs_review": True}, "dj_open": {"needs_review": False},
                                                             "dj_ending": {"needs_review": False}}), encoding="utf-8")

            def guard(*stages, **env):
                return local_film_setup.battle_film_error(film, list(stages), env)

            with patch.object(local_film_setup, "on_windows", return_value=False), patch.dict(local_film_setup.os.environ, {}, clear=False):
                for key in ("ALLOW_REVIEW", "DJ_TTS"):
                    local_film_setup.os.environ.pop(key, None)
                self.assertIsNone(guard("audio"))  # audio mixes only battle.json's lines
                (ming / "pause_settings.json").write_text(json.dumps({"pauses": {"open": {"args": ["開=0.3"], "wav": "old"}}}),
                                                          encoding="utf-8")
                lost = guard("audio")  # a new voice: the recorded pause has no original
                self.assertIn("pause_settings.json 記著 open 的停頓", lost)
                self.assertNotIn("有句子", lost)  # nothing to record again: end is not a line any more
                self.assertNotRegex(lost, r"dj_redo\.py \S+ end\b")
                (ming / "pause_settings.json").unlink()
                (ming / "asr_picks.json").write_text(json.dumps({"dj_end": {"needs_review": True}, "dj_open": {"needs_review": True}}),
                                                     encoding="utf-8")
                failed = guard("audio")
                redo = local_film_setup.shlex.split(failed.split("的電腦上跑：", 1)[1].split("。它會", 1)[0])
                self.assertEqual(redo[2:], [str(film.resolve()), "open"])  # the tool refuses a line battle.json does not have

    def test_battle_film_stops_audio_for_lines_with_every_candidate_cut_short(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "b"
            ming = film / "out" / "voice" / "ming"
            ming.mkdir(parents=True)
            (film / "battle.json").write_text(json.dumps({"dj": {"lines": {"open": "開場", "end": "收尾"}}}), encoding="utf-8")
            (ming / "dj_open.wav").write_bytes(b"x")
            none = {"pick": None, "n": 0, "needs_review": True}  # upstream's note when every candidate was cut short
            (ming / "asr_picks.json").write_text(json.dumps({"dj_open": {"needs_review": False}, "dj_end": none, "dj_gone": none}),
                                                 encoding="utf-8")

            def guard(*stages, **env):
                return local_film_setup.battle_film_error(film, list(stages), env)

            with patch.object(local_film_setup, "on_windows", return_value=False), patch.dict(local_film_setup.os.environ, {}, clear=False):
                for key in ("ALLOW_REVIEW", "DJ_TTS"):
                    local_film_setup.os.environ.pop(key, None)
                plain = guard("audio")
                self.assertIn("候選全被判句尾截斷、沒有口白檔：dj_end", plain)
                self.assertNotIn("dj_gone", plain)  # no longer in battle.json
                self.assertIn("cand_trunc/dj_end_*", plain)  # its cut-short candidates go too, or dj picks them again
                self.assertNotIn("ALLOW_REVIEW", plain)  # nothing a person can hear
                self.assertIn("截斷", guard("audio", ALLOW_REVIEW="1") or "")  # ALLOW_REVIEW does not make a take
                self.assertIn("截斷", guard("audio", "specs", "h3") or "")
                self.assertIsNone(guard("chars", "scenes"))
                self.assertIsNone(guard("frames"))
                (ming / "dj_align.json").write_text("{}", encoding="utf-8")  # aligned: dj_redo, with the cut line in its command
                timed = guard("audio")
                command = local_film_setup.shlex.split(timed.split("的電腦上跑：", 1)[1].split("。它會", 1)[0])
                self.assertEqual(command[2:], [str(film.resolve()), "end"])
                self.assertNotIn("ALLOW_REVIEW", timed)

    def test_dj_timing_used_sees_any_trace_of_alignment_or_pauses(self):
        with tempfile.TemporaryDirectory() as temporary:
            film = Path(temporary)
            ming = film / "out" / "voice" / "ming"
            ming.mkdir(parents=True)
            self.assertFalse(local_film_setup.dj_timing_used(film))
            (ming / "dj_open_orig.wav").write_bytes(b"x")  # a pause original alone
            self.assertTrue(local_film_setup.dj_timing_used(film))
            (ming / "dj_open_orig.wav").unlink()
            (ming / "pause_settings.json").write_text(json.dumps({"pauses": {"open": {"args": [], "wav": "x"}}}), encoding="utf-8")
            self.assertFalse(local_film_setup.dj_timing_used(film))  # recorded without a pause

    def test_battle_json_must_be_an_object(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text("[]", encoding="utf-8")
            self.assertIn("物件", local_film_setup.film_voice_guard(directory, ["film", str(directory), "h3"], 0))

    def test_battle_img25_is_refused_only_for_image_stages(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text('{"image_backend": "img25"}', encoding="utf-8")
            guard = local_film_setup.film_voice_guard
            for stage in ("chars", "scenes", "frames"):
                with self.subTest(stage=stage):
                    self.assertIn("img25", guard(directory, ["film", str(directory), stage], 0))
            self.assertIsNone(guard(directory, ["film", str(directory), "h3"], 0))

    def test_battle_broken_json_stops(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text("{", encoding="utf-8")
            self.assertIn("讀不出來", local_film_setup.film_voice_guard(directory, ["film", str(directory), "h3"], 0))

    def test_film_is_battle_skips_env_options(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "pipeline").mkdir()
            (directory / "pipeline" / "battle.json").write_text("{}", encoding="utf-8")
            self.assertTrue(local_film_setup.film_is_battle(directory, ["--env", "ONLY=A", "pipeline", "h3"]))
            self.assertFalse(local_film_setup.film_is_battle(directory, ["other", "h3"]))

    def test_unknown_stage_cannot_fall_through_to_a_full_run(self):
        guard = local_film_setup.film_voice_guard
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.assertIn("voice", guard(directory, ["film", str(directory), "voice"], 0))
            self.assertIn("Voices", guard(directory, ["film", str(directory), "h3", "Voices"], 0))
            self.assertIn("一次只跑一段", guard(directory, ["film", str(directory), "h3", "edl", "cut", "review"], 0))
            self.assertIn("明列 stage", guard(directory, ["film", str(directory)], 0))

    def test_short_film_runs_one_upstream_segment_per_call(self):
        guard = local_film_setup.film_voice_guard
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "film.json").write_text("{}", encoding="utf-8")
            bare = guard(directory, ["film", str(directory)], 0)
            self.assertIn("明列 stage", bare)
            for segment in ("chars masters frames", "voices", "h3", "amb edl music ending cut review"):
                self.assertIn(segment, bare)  # the message lists every segment in upstream's order
            for stages in (["chars", "masters", "frames"], ["frames"], ["voices"], ["h3"],
                           ["amb", "edl", "music", "ending", "cut", "review"], ["edl", "cut", "review"], ["cut"]):
                with self.subTest(stages=stages):
                    self.assertIsNone(guard(directory, ["film", str(directory), *stages], 0))
            for stages in (["frames", "voices"], ["voices", "h3"], ["h3", "amb"], ["h3", "edl", "cut", "review"],
                           ["chars", "masters", "frames", "voices", "h3"], ["masters", "review"]):
                with self.subTest(stages=stages):
                    why = guard(directory, ["film", str(directory), *stages], 0)
                    self.assertIn("一次只跑一段", why)
                    self.assertIn("人工關卡 2：抽格", why)
            self.assertIn("一次只跑一段", guard(directory, ["film", "--env", "ONLY=S2", str(directory), "h3", "edl"], 0))

    def test_short_film_gate_comes_before_the_voice_reply_check(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            self.guard_fixture(directory)
            guard = local_film_setup.film_voice_guard
            self.assertIn("voice-reply 的片不跑 voices", guard(directory, ["film", str(directory)], 0))
            self.assertIn("一次只跑一段", guard(directory, ["film", str(directory), "h3", "amb"], 0))
            self.assertIn("BreezyVoice", guard(directory, ["film", str(directory), "voices"], 0))

    def test_second_machine_needs_a_verified_local_runtime(self):
        check = local_film_setup.hybrid_machines_error
        self.assertIsNone(check({}, 1))
        self.assertIsNone(check({"runtime_installed": True}, 2))
        self.assertIn("record-runtime", check({}, 2))

    def _shot(self, repo, spec):
        shot = repo / "pipeline/f/out/h3/S01"
        shot.mkdir(parents=True)
        (shot / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
        return shot

    def test_batch_preflight_checks_paths_and_assets_before_boot(self):
        check = local_film_setup.batch_preflight_error
        rel = "pipeline/f/out/h3/S01/spec.json"
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            shot = self._shot(repo, {"first_frame": "kf.png", "audio": {"fixed": {"file": "g.wav"}}})
            self.assertIn("副本根", check(repo, ["out/h3/S01/spec.json"]))
            self.assertIn("kf.png", check(repo, [rel]))
            (shot / "kf.png").write_bytes(b"x")
            self.assertIn("g.wav", check(repo, ["--gpu", "G4", rel]))
            (shot / "g.wav").write_bytes(b"x")
            self.assertIsNone(check(repo, ["--gpu", "G4", "--stop-after", rel]))
            self.assertIsNone(check(repo, [str(repo / rel)]))

    def test_batch_preflight_rejects_cloud_paths_and_bad_json(self):
        check = local_film_setup.batch_preflight_error
        rel = "pipeline/f/out/h3/S01/spec.json"
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            shot = self._shot(repo, {"first_frame": "/content/AI/kf.png"})
            self.assertIn("/content/", check(repo, [rel]))
            (shot / "spec.json").write_text("[]", encoding="utf-8")
            self.assertIn("物件", check(repo, [rel]))
            (shot / "spec.json").write_text("{", encoding="utf-8")
            self.assertIn("讀不出來", check(repo, [rel]))

    def test_spec_assets_cover_every_upstream_field(self):
        spec = {"first_frame": "a", "last_frame": "b", "first_clip": "c", "camera_video": {"file": "d"},
                "audio": {"fixed": {"file": "e"}, "voice_ref": {"file": "f"}},
                "subjects": [{"identity_image": "h"}, {"identity_image": None}], "control": [{"file": "i"}]}
        self.assertEqual(sorted(local_film_setup.spec_assets(spec)), list("abcdefhi"))
        self.assertEqual(local_film_setup.spec_assets({"control": {"file": "j"}}), ["j"])
        self.assertEqual(local_film_setup.spec_assets({"audio": "x", "subjects": "y", "control": 3}), [])

    def test_hybrid_preflight_stops_before_any_boot(self):
        check = local_film_setup.hybrid_preflight_error
        rel = "pipeline/f/out/h3/S01"
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            shot = self._shot(repo, {})
            self.assertIn("--name", check(repo, ["--name", rel]))
            self.assertIn("鏡頭資料夾", check(repo, []))
            (shot / "spec.json").write_text(json.dumps({"first_clip": "later.mp4"}), encoding="utf-8")
            with patch.object(local_film_setup.urllib.request, "urlopen"):
                self.assertIsNone(check(repo, [rel]))
            self.assertIn("later.mp4", local_film_setup.batch_preflight_error(repo, [rel + "/spec.json"]))
            (shot / "spec.json").write_text("{}", encoding="utf-8")
            self.assertIn("spec.json", check(repo, ["out/h3/S01"]))
            with patch.object(local_film_setup.urllib.request, "urlopen", side_effect=OSError("refused")):
                self.assertIn("ComfyUI", check(repo, [rel]))
            with patch.object(local_film_setup.urllib.request, "urlopen"):
                self.assertIsNone(check(repo, [rel]))
                (shot / "clip.mp4").write_bytes(b"x")
                self.assertIn("clip.mp4", check(repo, [rel]))

    def test_cloud_preflight_stops_voice_refs_repeat_seeds_and_large_batches(self):
        check = local_film_setup.batch_preflight_error
        rel = "pipeline/f/out/h3/S01/spec.json"
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            shot = self._shot(repo, {"audio": {"voice_refs": [{"subject": "a", "file": "a.wav"}]}})
            self.assertIn("voice_refs", check(repo, [rel]))
            (shot / "spec.json").write_text(json.dumps({"seed": 7}), encoding="utf-8")
            self.assertIsNone(check(repo, [rel]))
            (shot / "meta.json").write_text(json.dumps({"ok": True, "seed": 7}), encoding="utf-8")
            self.assertIn("seed", check(repo, [rel]))
            (shot / "meta.json").write_text(json.dumps({"ok": False, "seed": 7}), encoding="utf-8")
            self.assertIsNone(check(repo, [rel]))
            (shot / "meta.json").write_text(json.dumps({"ok": True, "seed": 8}), encoding="utf-8")
            self.assertIsNone(check(repo, [rel]))
            self.assertIn("最多 10 鏡", check(repo, [rel] * 11))
            self.assertIsNone(check(repo, [rel] * 10))

    def test_film_guard_rejects_bad_stages_and_outside_folders(self):
        guard = local_film_setup.film_voice_guard
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "pipeline/f").mkdir(parents=True)
            self.assertIn("stage", guard(repo, ["film", "pipeline/f", "--", "--env", "OPENAI_API_KEY=x"], 0))
            self.assertIn("找不到", guard(repo, ["film", "pipeline/nope", "h3"], 0))
            self.assertIn("stage", guard(repo, ["film", "--", "--env", "OPENAI_API_KEY=x"], 0))
            self.assertIn("副本", guard(repo, ["film", "/etc", "h3"], 0))
            self.assertIsNone(guard(repo, ["film", "pipeline/f", "h3"], 0))
            self.assertIn("金鑰", guard(repo, ["film", "--env", "MY_AUTH=x", "pipeline/f", "h3"], 0))

    def test_hybrid_machines_are_limited_to_two(self):
        parse = local_film_setup.parse_hybrid_machines
        self.assertEqual(parse(["out/h3/S1"]), (["out/h3/S1"], 1, None))
        self.assertEqual(parse(["--machines", "2", "out/h3/S1"]), (["out/h3/S1"], 2, None))
        self.assertEqual(parse(["out/h3/S1", "--machines=2"]), (["out/h3/S1"], 2, None))
        for bad in (["--machines", "3"], ["--machines"], ["--machines=x"], ["--machines", "0"]):
            with self.subTest(bad=bad):
                self.assertIn("--machines", parse(bad)[2])

    def test_hybrid_env_only_repeats_the_signed_in_account(self):
        with patch.dict(local_film_setup.os.environ, {"HYBRID_COLAB_HOMES": "/other/account"}):
            one, two = local_film_setup.hybrid_env(1), local_film_setup.hybrid_env(2)
        self.assertNotIn("HYBRID_COLAB_HOMES", one)
        self.assertEqual(two["HYBRID_COLAB_HOMES"], local_film_setup.os.pathsep.join(["default", "default"]))

    def test_film_env_refuses_secret_names(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            for option in (["--env", "OPENAI_API_KEY=x"], ["--env=GROQ_api_key=x"], ["--env", "HF_TOKEN=x"]):
                with self.subTest(option=option):
                    self.assertIn("金鑰", local_film_setup.film_voice_guard(directory, ["film", *option, str(directory), "h3"], 0))
            self.assertIsNone(local_film_setup.film_voice_guard(directory, ["film", "--env", "ONLY=S2", str(directory), "h3"], 0))

    def test_colab_env_drops_key_and_extra_accounts(self):
        extra = {"OPENAI_API_KEY": "placeholder", "HYBRID_COLAB_HOMES": "default", "HYBRID_CLOUD_SHARE": "0.5"}
        with patch.dict(local_film_setup.os.environ, extra):
            env = local_film_setup.colab_env()
        self.assertNotIn("OPENAI_API_KEY", env)
        self.assertNotIn("HYBRID_COLAB_HOMES", env)
        self.assertEqual(env["HYBRID_CLOUD_SHARE"], "0.5")
        self.assertEqual(env["PYTHONUTF8"], "1")


class GroqPickHelperTests(unittest.TestCase):
    def pick(self, client, key=None, groq=None):
        """Two candidates through the picker's stand-in model: (texts, the asr_engine.json it writes)."""
        import groq_pick
        from types import SimpleNamespace as NS

        class Upstream:
            def transcribe(self, audio, language=None, **kwargs):
                return [NS(text="fw:" + Path(audio).stem)], None
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()), \
                patch.object(groq_pick, "load_key", return_value=key), \
                patch.object(groq_pick, "whisperx_client", return_value=client), \
                patch.object(groq_pick, "groq_transcribe", side_effect=groq), \
                patch.object(groq_pick.GroqFirstWhisper, "local_class", lambda *a, **k: Upstream()):
            spec = Path(tmp) / "bv.json"
            spec.write_text('{"out_dir": "."}', encoding="utf-8")
            model = groq_pick.GroqFirstWhisper("large-v3", device="cuda")
            texts = [model.transcribe(name, language="zh", beam_size=5)[0][0].text for name in ("a.wav", "b.wav")]
            groq_pick.write_engine_report(str(spec))
            return texts, json.loads((Path(tmp) / "asr_engine.json").read_text(encoding="utf-8"))

    @staticmethod
    def client(failure=None):
        from types import SimpleNamespace as NS

        class WhisperXFirst:
            def __init__(self, local):
                self.local, self.counts = local, {"whisperx": 0, "faster-whisper": 0}

            def transcribe(self, audio, language=None, **kwargs):
                self.counts["faster-whisper" if failure else "whisperx"] += 1
                return self.local().transcribe(audio) if failure else ([NS(text="wx:" + Path(audio).stem)], None)

            def engine_report(self):
                return {"counts": dict(self.counts), "whisperx_failure": failure}
        return NS(WhisperXFirst=WhisperXFirst)

    def test_groq_then_whisperx_then_faster_whisper(self):
        import groq_pick
        texts, report = self.pick(self.client(), key="k", groq=["groq:a", groq_pick.GroqUnavailable("HTTP 413")])
        self.assertEqual(texts, ["groq:a", "wx:b"])
        self.assertEqual((report["engine"], report["groq_failure"], report["whisperx_failure"]), ("groq+whisperx", "HTTP 413", None))
        texts, report = self.pick(self.client("whisperx-runtime-missing"))
        self.assertEqual(texts, ["fw:a", "fw:b"])
        self.assertEqual((report["engine"], report["whisperx_failure"]), ("faster-whisper", "whisperx-runtime-missing"))
        self.assertIn("no Groq key", report["groq_failure"])
        texts, report = self.pick(None)   # the skill folder is not on this computer
        self.assertEqual((texts, report["counts"]["faster-whisper"]), (["fw:a", "fw:b"], 2))
        self.assertEqual(report["whisperx_failure"], "whisperx_client.py-missing")

    def test_the_installed_copy_finds_the_shared_stand_in(self):
        import groq_pick
        self.assertTrue(hasattr(groq_pick.whisperx_client(), "WhisperXFirst"))

    def test_upstream_helpers_resolve_through_the_groq_picker(self):
        import importlib
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            tools = Path(tmp)
            (tools / "breezyvoice_pick_local.py").write_text("def norm(s):\n    return s.upper()\n", encoding="utf-8")
            shutil.copy(Path(local_film_setup.__file__).parent / "groq_pick.py", tools / "breezyvoice_pick.py")
            sys.path.insert(0, tmp)
            importlib.invalidate_caches()
            try:
                picker = importlib.import_module("breezyvoice_pick")
                self.assertEqual(picker.norm("a"), "A")
                self.assertFalse(hasattr(picker, "not_in_upstream"))
                namespace = {}
                exec("from breezyvoice_pick import norm", namespace)
                self.assertEqual(namespace["norm"]("b"), "B")
            finally:
                sys.path.remove(tmp)
                sys.modules.pop("breezyvoice_pick", None)
                sys.modules.pop("breezyvoice_pick_local", None)


class CloneRouteTests(unittest.TestCase):
    """make --dry-run picks one clone engine per --profile character; confidential lines skip Breeze Blue."""

    def run_make(self, engines: dict, consent: bool = True, secret: bool = True, prof: dict | None = None,
                 extra: tuple = (), fish_key: str = "") -> str:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            film = directory / "film"
            film.mkdir()
            (film / "film.json").write_text(json.dumps({"voice_mode": "fixed", "chars": {"C": {"name": "本人"}},
                                                        "shots": [{"id": "s1", "line": {"who": "C", "text": "機密測試"}}]}))
            profile = directory / "voices" / "P"
            profile.mkdir(parents=True)
            data = {"voice_id": "voc_x", "gender": "male", "local_clone_consent": consent} if prof is None else prof
            (profile / "breeze_voice.json").write_text(json.dumps(data))
            (directory / "engines.json").write_text(json.dumps(engines))
            env = {"VOICE_REPLY_PROFILES_DIR": str(directory / "voices"),
                   "VOICE_REPLY_ENGINES_CONFIG": str(directory / "engines.json"), "VOICE_REPLY_CMD": "voice-reply",
                   "FISH_API_KEY": fish_key, "VOICE_REPLY_FISH_KEY_FILE": str(directory / "no-key")}
            argv = ["make", str(film), "--profile", "C=P", "--dry-run", *extra] + (["--engine", "say"] if secret else [])
            out = io.StringIO()
            with patch.dict(film_voice_reply.os.environ, env), contextlib.redirect_stdout(out):
                self.assertEqual(film_voice_reply.main(argv), 0)
            return out.getvalue()

    def test_secret_clone_stops_when_ming_breezyvoice_voxcpm2_are_off(self):
        with self.assertRaisesRegex(SystemExit, "沒有打開 Ming、BreezyVoice、VoxCPM2.*機密台詞不走雲端克隆"):
            self.run_make({"ming": {"enabled": False}, "breezyvoice": {"enabled": False}, "voxcpm2": {"enabled": False}})

    def test_secret_clone_takes_ming_then_breezyvoice_then_voxcpm2(self):
        on = {"enabled": True, "local": True}
        cases = (({"ming": on, "breezyvoice": on}, "Ming-3.0-TTS"),
                 ({"breezyvoice": on, "voxcpm2": {"enabled": True}}, "BreezyVoice"),
                 ({"voxcpm2": {"enabled": True}}, "VoxCPM2"))
        for engines, name in cases:
            with self.subTest(name=name):
                out = self.run_make(engines)
                self.assertIn(f"C 用 P 的克隆聲音，{name}", out)
                self.assertIn("機密台詞，不走雲端克隆", out)
                self.assertNotIn("Breeze Blue", out)

    def test_secret_clone_skips_gpu_runner_not_marked_local(self):
        out = self.run_make({"ming": {"enabled": True}, "voxcpm2": {"enabled": True}})
        self.assertIn("C 用 P 的克隆聲音，VoxCPM2", out)

    def test_secret_clone_needs_local_consent(self):
        with self.assertRaisesRegex(SystemExit, "沒有 local_clone_consent.*機密台詞不走雲端克隆"):
            self.run_make({"ming": {"enabled": True}}, consent=False)

    def test_local_only_profile_clones_locally_and_never_on_breeze(self):
        on = {"enabled": True, "local": True}
        prof = {"gender": " Male ", "local_clone_consent": True}          # no voice_id: voice-reply 0.7.0 local-only
        out = self.run_make({"ming": on}, secret=False, prof=prof)
        self.assertIn("C 用 P 的克隆聲音，Ming-3.0-TTS", out)
        self.assertIn("只在本機的 profile，不走雲端克隆", out)
        self.assertNotIn("Breeze Blue", out)
        out = self.run_make({"voxcpm2": {"enabled": True}}, secret=False, prof=prof)
        self.assertIn("C 用 P 的克隆聲音，VoxCPM2", out)
        with self.assertRaisesRegex(SystemExit, "只在本機.*不改走雲端克隆"):
            self.run_make({}, secret=False, prof=prof)

    def test_local_only_profile_never_picks_a_remote_runner(self):
        prof = {"gender": "male", "local_clone_consent": True}
        out = self.run_make({"ming": {"enabled": True}, "voxcpm2": {"enabled": True}}, secret=False, prof=prof)
        self.assertIn("C 用 P 的克隆聲音，VoxCPM2", out)              # Ming is on but not marked local
        with self.assertRaisesRegex(SystemExit, "只在本機.*不改走雲端克隆"):
            self.run_make({"ming": {"enabled": True}, "breezyvoice": {"enabled": True}}, secret=False, prof=prof)

    def test_local_only_with_local_clone_follows_voice_reply_order(self):
        # voice-reply 0.7.0 has no --engine voxcpm2, so --local-clone cannot force VoxCPM2 past a local Ming: the
        # film layer plans the engine voice-reply will really use
        prof = {"gender": "male", "local_clone_consent": True}
        engines = {"ming": {"enabled": True, "local": True}, "voxcpm2": {"enabled": True}}
        out = self.run_make(engines, secret=False, prof=prof, extra=("--local-clone", "C"))
        self.assertIn("C 用 P 的克隆聲音，Ming-3.0-TTS", out)
        out = self.run_make({"voxcpm2": {"enabled": True}}, secret=False, prof=prof, extra=("--local-clone", "C"))
        self.assertIn("C 用 P 的克隆聲音，VoxCPM2", out)
        argv = self.clone_argv({"profile": "P", "engine": "ming", "gender": "male", "local_only": True})
        self.assertEqual(argv[argv.index("--engine") + 1], "ming")
        vr = self.voice_reply()
        with tempfile.TemporaryDirectory() as temporary:
            d = Path(temporary) / "P"
            d.mkdir()
            (d / "breeze_voice.json").write_text(json.dumps(prof))
            with patch.dict(film_voice_reply.os.environ, {"VOICE_REPLY_PROFILES_DIR": temporary}), \
                    patch.object(sys, "argv", ["voice_reply.py", *argv]):
                args = vr.parse_args()
                self.assertIsNone(vr.load_breeze_profile(args))
                self.assertEqual((args.clone_start, args.clone_local_only), ("ming", True))
            with patch.object(sys, "argv", ["voice_reply.py", "--engine", "voxcpm2", "--file", "t.txt"]), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                vr.parse_args()                                               # no --engine voxcpm2 to send

    def voice_reply(self):
        vr_dir = Path(__file__).resolve().parents[2] / "voice-reply" / "scripts"
        if not (vr_dir / "voice_reply.py").exists():
            self.skipTest("voice-reply is not installed next to this skill")
        sys.path.insert(0, str(vr_dir))
        try:
            import voice_reply
        finally:
            sys.path.remove(str(vr_dir))
        return voice_reply

    def test_chinese_profile_gender_is_read_like_voice_reply(self):
        for raw, want in (("女", "female"), ("女性", "female"), ("女聲", "female"), ("男", "male"), ("男性", "male"),
                          ("男聲", "male"), (" Male ", "male")):
            with self.subTest(raw=raw), tempfile.TemporaryDirectory() as temporary:
                d = Path(temporary) / "P"
                d.mkdir()
                (d / "breeze_voice.json").write_text(json.dumps({"gender": raw, "local_clone_consent": True}))
                with patch.dict(film_voice_reply.os.environ, {"VOICE_REPLY_PROFILES_DIR": temporary}):
                    p = film_voice_reply.load_profile("P")
                self.assertEqual((p["gender"], p["local_only"]), (want, True))

    def clone_argv(self, c: dict) -> list[str]:
        import subprocess as sp
        seen = []

        def fake_run(cmd, **_kwargs):
            seen.append(cmd)
            return sp.CompletedProcess(cmd, 1, "", "stop")
        with tempfile.TemporaryDirectory() as temporary, patch.object(film_voice_reply.subprocess, "run", fake_run):
            text = Path(temporary) / "t.txt"
            text.write_text("台詞", encoding="utf-8")
            film_voice_reply.synth_clone(["voice-reply"], c, text, Path(temporary) / "raw.wav")
        return seen[0][1:]

    def test_local_only_voxcpm2_sends_what_voice_reply_accepts(self):
        argv = self.clone_argv({"profile": "P", "engine": "voxcpm2", "gender": "male", "local_only": True})
        self.assertEqual(argv[argv.index("--engine") + 1], "auto")
        self.assertNotIn("breeze", argv[argv.index("--engine") + 1:argv.index("--engine") + 2])
        vr_dir = Path(__file__).resolve().parents[2] / "voice-reply" / "scripts"
        if not (vr_dir / "voice_reply.py").exists():
            self.skipTest("voice-reply is not installed next to this skill")
        sys.path.insert(0, str(vr_dir))
        try:
            import voice_reply
        finally:
            sys.path.remove(str(vr_dir))
        with tempfile.TemporaryDirectory() as temporary:
            d = Path(temporary) / "P"
            d.mkdir()
            (d / "breeze_voice.json").write_text(json.dumps({"gender": "男", "local_clone_consent": True}))
            with patch.dict(film_voice_reply.os.environ, {"VOICE_REPLY_PROFILES_DIR": temporary}), \
                    patch.object(sys, "argv", ["voice_reply.py", *argv]):
                args = voice_reply.parse_args()
                self.assertIsNone(voice_reply.load_breeze_profile(args))    # accepted, local chain
                self.assertTrue(args.clone_local_only)
            # the old argument (--engine breeze) is what voice-reply refuses for this profile
            bad = [a if a != "auto" else "breeze" for a in argv]
            with patch.dict(film_voice_reply.os.environ, {"VOICE_REPLY_PROFILES_DIR": temporary}), \
                    patch.object(sys, "argv", ["voice_reply.py", *bad]):
                self.assertIn("breeze-profile-local-only", voice_reply.load_breeze_profile(voice_reply.parse_args()))
        ordinary = self.clone_argv({"profile": "P", "engine": "voxcpm2", "gender": "male"})
        self.assertEqual(ordinary[ordinary.index("--engine") + 1], "breeze")   # profiles with a voice_id unchanged

    def test_profile_without_voice_id_needs_gender_and_consent(self):
        for prof in ({"gender": "male", "local_clone_consent": False}, {"local_clone_consent": True}):
            with self.subTest(prof=prof), self.assertRaisesRegex(SystemExit, "沒有 voice_id，也不是只在本機"):
                self.run_make({"ming": {"enabled": True, "local": True}}, secret=False, prof=prof)

    def test_profile_gender_is_stripped_and_lowered(self):
        with tempfile.TemporaryDirectory() as temporary:
            d = Path(temporary) / "P"
            d.mkdir()
            (d / "breeze_voice.json").write_text(json.dumps({"voice_id": "voc_x", "gender": "Male "}))
            with patch.dict(film_voice_reply.os.environ, {"VOICE_REPLY_PROFILES_DIR": temporary}):
                self.assertEqual(film_voice_reply.load_profile("P")["gender"], "male")
                (d / "breeze_voice.json").write_text(json.dumps({"voice_id": "voc_x", "gender": "boy"}))
                with self.assertRaisesRegex(SystemExit, "gender"):
                    film_voice_reply.load_profile("P")

    def test_clone_command_gets_the_lowered_gender(self):
        import subprocess as sp
        seen = []
        with tempfile.TemporaryDirectory() as temporary:
            raw = Path(temporary) / "raw.wav"
            text = Path(temporary) / "t.txt"
            text.write_text("台詞", encoding="utf-8")

            def fake_run(cmd, **_kwargs):
                seen.append(cmd)
                raw.write_bytes(b"RIFF")
                return sp.CompletedProcess(cmd, 0, f"mode=breeze-file profile=P model=m output={raw}\n", "")
            d = Path(temporary) / "P"
            d.mkdir()
            (d / "breeze_voice.json").write_text(json.dumps({"voice_id": "voc_x", "gender": "Male"}))
            with patch.dict(film_voice_reply.os.environ, {"VOICE_REPLY_PROFILES_DIR": temporary}), \
                    patch.object(film_voice_reply.subprocess, "run", fake_run):
                g = film_voice_reply.load_profile("P")["gender"]
                film_voice_reply.synth_clone(["voice-reply"], {"profile": "P", "engine": "breeze", "gender": g}, text, raw)
        cmd = seen[0]
        self.assertEqual(cmd[cmd.index("--voice-gender") + 1], "male")

    def test_ordinary_clone_still_uses_breeze_when_all_off(self):
        self.assertIn("C 用 P 的克隆聲音，Breeze Blue", self.run_make({}, secret=False))

    def test_clone_takes_fish_before_breeze_only_when_it_is_set_up(self):
        prof = {"voice_id": "voc_x", "gender": "male", "local_clone_consent": True, "fish_voice_id": "f1"}
        plain = {k: v for k, v in prof.items() if k != "fish_voice_id"}
        cases = (({}, prof, "k", "Fish Audio"), ({}, prof, "", "Breeze Blue"), ({}, plain, "k", "Breeze Blue"),
                 ({"fish": {"enabled": False}}, prof, "k", "Breeze Blue"),
                 ({"ming": {"enabled": True}}, prof, "k", "Ming-3.0-TTS"))
        for engines, profile, key, name in cases:
            with self.subTest(engines=engines, key=key, name=name):
                self.assertIn(f"C 用 P 的克隆聲音，{name}",
                              self.run_make(engines, secret=False, prof=profile, fish_key=key))

    def test_confidential_and_local_only_clones_never_take_fish(self):
        on = {"voxcpm2": {"enabled": True}}
        prof = {"voice_id": "voc_x", "gender": "male", "local_clone_consent": True, "fish_voice_id": "f1"}
        self.assertIn("C 用 P 的克隆聲音，VoxCPM2", self.run_make(on, prof=prof, fish_key="k"))
        prof.pop("voice_id")
        self.assertIn("C 用 P 的克隆聲音，VoxCPM2", self.run_make(on, secret=False, prof=prof, fish_key="k"))

    def test_local_drama3_lines_never_take_a_cloud_clone(self):
        prof = {"voice_id": "voc_x", "gender": "male", "local_clone_consent": True, "fish_voice_id": "f1"}
        with patch.dict(film_voice_reply.os.environ, {"VOICE_REPLY_DRAMA3_BACKEND": "local"}):
            out = self.run_make({"voxcpm2": {"enabled": True}}, secret=False, prof=prof, fish_key="k", extra=("--engine", "drama3"))
        self.assertIn("C 用 P 的克隆聲音，VoxCPM2", out)

    def test_exhausted_fish_credit_is_recognised_as_no_retry(self):
        import subprocess as sp
        with tempfile.TemporaryDirectory() as temporary:
            text = Path(temporary) / "t.txt"
            text.write_text("台詞", encoding="utf-8")
            done = sp.CompletedProcess([], 1, "", "stop=no-fallback reason=fish-credits-exhausted:HTTP 402:no-body\n")
            with patch.object(film_voice_reply.subprocess, "run", return_value=done):
                why = film_voice_reply.synth_clone(["voice-reply"], {"profile": "P", "engine": "fish", "gender": "male",
                                                                    "local_only": False}, text, Path(temporary) / "r.wav")
            self.assertTrue(why.startswith(film_voice_reply.CLONE_NO_RETRY), why)

    def test_film_starts_on_fish_only_with_a_key_and_a_voice_for_every_gender(self):
        with tempfile.TemporaryDirectory() as temporary:
            picked = Path(temporary) / "drama3_voices.json"
            env = {"VOICE_REPLY_DRAMA3_CONFIG": str(picked), "FISH_API_KEY": "k",
                   "VOICE_REPLY_ENGINES_CONFIG": str(Path(temporary) / "engines.json")}
            with patch.dict(film_voice_reply.os.environ, env):
                self.assertFalse(film_voice_reply.engine_ready("fish", ["male"]))
                picked.write_text(json.dumps({"male": {"voice_id": "v"}}))
                self.assertTrue(film_voice_reply.engine_ready("fish", ["male"]))
                self.assertFalse(film_voice_reply.engine_ready("fish", ["male", "female"]))

    def synth(self, printed_profile: str):
        import subprocess as sp
        with tempfile.TemporaryDirectory() as temporary:
            raw = Path(temporary) / "raw.wav"
            text = Path(temporary) / "t.txt"
            text.write_text("台詞", encoding="utf-8")

            def fake_run(cmd, **_kwargs):
                raw.write_bytes(b"RIFF")
                return sp.CompletedProcess(cmd, 0, f"mode=breeze-file profile={printed_profile} model=m output={raw}\n", "")

            c = {"profile": "P", "engine": "breeze", "gender": "male"}
            with patch.object(film_voice_reply.subprocess, "run", fake_run):
                return film_voice_reply.synth_clone(["voice-reply"], c, text, raw)

    def test_breeze_clone_success_is_checked_by_profile_name(self):
        self.assertEqual(self.synth("P")[:3], ("breeze-file", "breeze", "P"))

    def test_fish_clone_runs_alone_and_is_checked_by_profile_name(self):
        import subprocess as sp
        with tempfile.TemporaryDirectory() as temporary:
            raw, text, seen = Path(temporary) / "raw.wav", Path(temporary) / "t.txt", []
            text.write_text("台詞", encoding="utf-8")

            def fake_run(cmd, **_kwargs):
                seen.append(cmd)
                raw.write_bytes(b"RIFF")
                return sp.CompletedProcess(cmd, 0, f"mode=fish-file profile={name} model=m output={raw}\n", "")

            c = {"profile": "P", "engine": "fish", "gender": "male", "local_only": False}
            with patch.object(film_voice_reply.subprocess, "run", fake_run):
                name = "P"
                self.assertEqual(film_voice_reply.synth_clone(["voice-reply"], c, text, raw)[:3], ("fish-file", "fish", "P"))
                name = "Q"
                with self.assertRaisesRegex(SystemExit, "念的不是 profile P 的聲音"):
                    film_voice_reply.synth_clone(["voice-reply"], c, text, raw)
            self.assertIn("--no-fallback", seen[0])
            self.assertEqual(seen[0][seen[0].index("--engine") + 1], "fish")

    def test_breeze_clone_with_another_profile_stops(self):
        with self.assertRaisesRegex(SystemExit, "念的不是 profile P 的聲音"):
            self.synth("Q")


class ElevenLabsAskTests(unittest.TestCase):
    def test_exit_3_stops_the_film_instead_of_moving_on(self):
        import subprocess as sp
        with tempfile.TemporaryDirectory() as temporary:
            text = Path(temporary) / "t.txt"
            text.write_text("台詞", encoding="utf-8")
            done = sp.CompletedProcess(["voice-reply"], 3, "", "stop=elevenlabs-ask gender=female\n")
            err = io.StringIO()
            with patch.object(film_voice_reply.subprocess, "run", return_value=done), \
                    contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as stop:
                film_voice_reply.synth(["voice-reply"], "auto", "female", {}, text, Path(temporary) / "raw.wav")
            self.assertEqual(stop.exception.code, 3)
            self.assertIn("走到 ElevenLabs，要先問使用者", err.getvalue())


class EngineOrderTests(unittest.TestCase):
    def test_film_order_matches_voice_reply_narration_order(self):
        """film_voice_reply keeps its own ENGINES list; it must follow voice-reply's narration order."""
        import importlib.util
        script = Path(__file__).resolve().parents[2] / "voice-reply" / "scripts" / "voice_reply.py"
        spec = importlib.util.spec_from_file_location("voice_reply_for_order", script)
        vr = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(vr)
        auto = [e for e in film_voice_reply.ENGINES if e != "drama3"]   # drama3 is named-only
        self.assertEqual(auto, [*vr.NARRATION_ORDER, "edge", "say"])



class RunPodGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.home, self.repo = root / "home", root / "copy"
        (self.repo / "cloud").mkdir(parents=True)
        (self.repo / "cloud" / "colab_h3.py").write_text("", encoding="utf-8")
        (self.repo / "cloud" / "runpod_h3.py").write_text("", encoding="utf-8")
        shot = self.repo / "pipeline" / "f" / "out" / "h3" / "S01"
        shot.mkdir(parents=True)
        (shot / "first.png").write_bytes(b"x")
        (shot / "spec.json").write_text(json.dumps({"first_frame": "first.png", "seed": 7}), encoding="utf-8")
        self.spec = "pipeline/f/out/h3/S01/spec.json"
        self.home.mkdir()
        self.state = {"mode": "colab", "selected_tier": "colab", "upstream": {"path": str(self.repo)}}
        self.write_state()
        self.keyfile = root / "runpod_api_key"
        self.keyfile.write_text("not-a-real-key", encoding="utf-8")
        self.keyfile.chmod(0o600)
        self.upstream_state = root / ".shanshiba_runpod.json"
        self.guard = root / ".shanshiba_runpod_guard.json"
        self.patches = [patch.object(local_film_setup, "RUNPOD_KEY_FILE", self.keyfile),
                        patch.object(local_film_setup, "RUNPOD_UPSTREAM_STATE", self.upstream_state),
                        patch.object(local_film_setup, "RUNPOD_GUARD", self.guard)]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def write_state(self):
        (self.home / local_film_setup.STATE_FILE).write_text(json.dumps(self.state), encoding="utf-8")

    def read_state(self):
        return json.loads((self.home / local_film_setup.STATE_FILE).read_text(encoding="utf-8"))

    def last(self):
        return json.loads(self.guard.read_text(encoding="utf-8"))

    def acked(self):
        self.state["runpod_h3_region_ack"] = {"at": "now"}
        self.write_state()

    def remember(self, pod="old1", gpu="pro6000"):
        self.upstream_state.write_text(json.dumps({"id": pod, "gpu": gpu}), encoding="utf-8")

    def run_runpod(self, *args, env=None, code=0, rented=False, main=("runpod",), home=None, after=None, deleted=False):
        screen = io.StringIO()
        env = env or {}
        with patch.object(local_film_setup.os, "environ", {**{k: v for k, v in local_film_setup.os.environ.items()
                                                               if not k.startswith("RUNPOD_")}, **env}), \
                patch.object(local_film_setup, "runpod_run", side_effect=lambda *a: (self.apply_after(after), (code, rented, deleted))[1]) as call, \
                contextlib.redirect_stdout(screen):
            code = local_film_setup.main([*main, "--home", str(home or self.home), *args])
        return code, screen.getvalue(), call

    def apply_after(self, after):
        """What upstream left in its state file when the run ended: None = untouched, "gone" = deleted, dict = written."""
        if after == "gone":
            self.upstream_state.unlink(missing_ok=True)
        elif isinstance(after, dict):
            self.upstream_state.write_text(json.dumps(after), encoding="utf-8")

    def ack(self, *args):
        screen = io.StringIO()
        with contextlib.redirect_stdout(screen), contextlib.redirect_stderr(io.StringIO()):
            try:
                code = local_film_setup.main(["runpod-ack", "--home", str(self.home), *args])
            except SystemExit as stop:
                code = stop.code
        return code, screen.getvalue()

    def test_free_check_runs_without_ack_or_yes(self):
        code, out, call = self.run_runpod("check")
        self.assertEqual(code, 0)
        cmd, repo, env, limit = call.call_args.args
        self.assertIsNone(limit)
        self.assertEqual(cmd[-2:], ["cloud/runpod_h3.py", "check"])
        self.assertEqual(env["RUNPOD_KEY_FILE"], str(self.keyfile))
        self.assertEqual(repo, self.repo)

    def test_paid_needs_region_ack_then_yes(self):
        code, out, call = self.run_runpod("start", "--gpu", "pro6000")
        self.assertEqual(code, 3)
        self.assertIn("runpod-ack", out)
        call.assert_not_called()
        self.acked()
        code, out, call = self.run_runpod("start", "--gpu", "pro6000")
        self.assertEqual(code, 3)
        self.assertIn("US$2.82", out)
        call.assert_not_called()
        code, out, call = self.run_runpod("start", "--gpu", "pro6000", "--yes")
        self.assertEqual(code, 0)
        self.assertNotIn("--yes", call.call_args.args[0])
        self.assertIn("runpod", out.split("提醒")[-1])
        self.assertEqual(self.last()["code"], 0)
        self.assertEqual(call.call_args.args[3], local_film_setup.RUNPOD_START_LIMIT_MIN)

    def test_colab_ack_does_not_count_for_runpod(self):
        self.state["colab_h3_region_ack"] = {"at": "now"}
        self.write_state()
        code, out, call = self.run_runpod("start", "--yes")
        self.assertEqual(code, 3)
        call.assert_not_called()

    def test_batch_needs_an_explicit_stop_choice_and_drops_keep_flag(self):
        self.acked()
        code, out, call = self.run_runpod("batch", self.spec, "--yes")
        self.assertEqual(code, 2)
        self.assertIn("--stop-after", out)
        code, out, call = self.run_runpod("batch", self.spec, "--stop-after", "--keep-running", "--yes")
        self.assertEqual(code, 2)
        code, out, call = self.run_runpod("batch", self.spec, "--keep-running", "--yes")
        self.assertEqual(code, 0)
        self.assertNotIn("--keep-running", call.call_args.args[0])
        self.assertIn("提醒", out)
        code, out, call = self.run_runpod("batch", self.spec, "--stop-after", "--yes")
        self.assertEqual(code, 0)
        self.assertIn("--stop-after", call.call_args.args[0])
        self.assertNotIn("提醒", out)

    def test_refuses_abbreviations_unknown_subcommands_bad_disk_and_missing_assets(self):
        for args in (["batch", self.spec, "--stop", "--yes"], ["delete"], ["check", "--gpu", "5090"],
                     ["start", "--gpu", "a100"], ["start", self.spec], ["batch", "--stop-after"],
                     ["start", "--disk", "²"], ["start", "--disk", "40"], ["start", "--disk", "99999999"],
                     ["batch", *([self.spec] * (local_film_setup.BATCH_MAX_SPECS + 1)), "--stop-after"]):
            code, out, call = self.run_runpod(*args)
            self.assertEqual(code, 2, args)
            call.assert_not_called()
        (self.repo / "pipeline" / "f" / "out" / "h3" / "S01" / "first.png").unlink()
        code, out, call = self.run_runpod("batch", self.spec, "--stop-after", "--yes")
        self.assertEqual(code, 2)
        self.assertIn("first.png", out)

    def test_key_file_must_exist_and_be_private(self):
        self.keyfile.rename(self.keyfile.with_suffix(".moved"))
        code, out, call = self.run_runpod("check", env={"RUNPOD_KEY_FILE": str(self.keyfile.with_suffix(".moved"))})
        self.assertEqual(code, 2)
        self.assertIn("600", out)
        self.keyfile.with_suffix(".moved").rename(self.keyfile)
        self.keyfile.chmod(0o644)
        code, out, call = self.run_runpod("check")
        self.assertEqual(code, 2)
        self.assertIn("chmod 600", out)
        self.assertNotIn("not-a-real-key", out)
        call.assert_not_called()

    def test_only_the_secrets_key_file_reaches_upstream(self):
        code, out, call = self.run_runpod("check", env={"RUNPOD_API_KEY": "zzz", "RUNPOD_KEY_FILE": "/elsewhere/key"})
        self.assertEqual(code, 0)
        env = call.call_args.args[2]
        self.assertNotIn("RUNPOD_API_KEY", env)
        self.assertEqual(env["RUNPOD_KEY_FILE"], str(self.keyfile))

    def test_any_unfinished_run_blocks_even_without_an_upstream_record(self):
        # Upstream rents (billing starts) and only records the pod once it has an SSH address.
        self.acked()
        code, out, call = self.run_runpod("start", "--yes", code=1)
        self.assertEqual(code, 1)
        self.assertIn("Pods", out.split("提醒")[-1])
        self.assertFalse(self.upstream_state.exists())
        code, out, call = self.run_runpod("batch", self.spec, "--stop-after", "--yes")
        self.assertEqual(code, 2)
        self.assertIn("Terminate", out)
        call.assert_not_called()
        code, out, call = self.run_runpod("status")  # free commands still run
        self.assertEqual(code, 0)
        code, out, call = self.run_runpod("stop")  # stop alone does not clear: it cannot see an unrecorded pod
        code, out, call = self.run_runpod("start", "--yes")
        self.assertEqual(code, 2)
        self.assertEqual(self.ack("--clear-unfinished")[0], 0)
        code, out, call = self.run_runpod("start", "--yes")
        self.assertEqual(code, 0)
        call.assert_called_once()

    def test_a_killed_run_counts_as_unfinished(self):
        self.acked()
        self.guard.write_text(json.dumps({"sub": "batch", "code": None}), encoding="utf-8")
        code, out, call = self.run_runpod("start", "--yes")
        self.assertEqual(code, 2)
        call.assert_not_called()

    def test_replaced_pod_is_reported_and_blocks_until_cleared(self):
        self.acked()
        self.remember("old1", "pro6000")
        code, out, call = self.run_runpod("batch", self.spec, "--stop-after", "--yes", rented=True, after="gone")
        self.assertEqual(code, 0)
        self.assertIn("old1", out)
        last = self.last()
        self.assertEqual((last["code"], last["orphan"]), ("replaced", "old1"))
        code, out, call = self.run_runpod("start", "--yes")
        self.assertEqual(code, 2)
        self.assertIn("old1", out)
        self.ack("--clear-unfinished")
        code, out, call = self.run_runpod("start", "--yes")
        self.assertEqual(code, 0)

    def test_kept_pod_is_reused_and_priced_by_its_own_gpu(self):
        self.acked()
        code, out, call = self.run_runpod("batch", self.spec, "--keep-running", "--yes")
        self.assertEqual(code, 0)
        self.remember("keep1", "pro6000")
        code, out, call = self.run_runpod("batch", self.spec, "--stop-after", "--gpu", "5090")
        self.assertEqual(code, 3)
        self.assertIn("US$2.82", out)
        self.assertIn("keep1", out)
        code, out, call = self.run_runpod("batch", self.spec, "--stop-after", "--yes", after="gone")
        self.assertEqual(code, 0)
        self.assertNotIn("orphan", self.last())

    def test_unfinished_record_is_machine_wide_not_per_home(self):
        self.acked()
        self.run_runpod("start", "--yes", code=1)
        other = Path(self.tmp.name) / "home2"
        other.mkdir()
        (other / local_film_setup.STATE_FILE).write_text(json.dumps({**self.state}), encoding="utf-8")
        code, out, call = self.run_runpod("start", "--yes", home=other)
        self.assertEqual(code, 2)
        call.assert_not_called()

    def test_lost_old_pod_without_a_new_rental_is_still_reported(self):
        # upstream: the status query fails, it deletes its record, then finds no stock and exits without renting
        self.acked()
        self.remember("old9", "5090")
        code, out, call = self.run_runpod("start", "--yes", code=1, after="gone")
        self.assertEqual(self.last().get("orphan"), "old9")
        self.assertIn("old9", out)

    def test_options_go_before_specs_and_keep_flag_is_not_forwarded(self):
        self.acked()
        other = "pipeline/f/out/h3/S01/spec.json"
        code, out, call = self.run_runpod("batch", self.spec, "--stop-after", other, "--gpu", "pro6000", "--disk=150", "--yes")
        self.assertEqual(code, 0)
        cmd = call.call_args.args[0]
        tail = cmd[cmd.index("cloud/runpod_h3.py") + 1:]
        self.assertEqual(tail, ["batch", "--gpu", "pro6000", "--disk", "150", "--stop-after", self.spec, other])
        self.assertEqual(call.call_args.args[3], local_film_setup.RUNPOD_START_LIMIT_MIN + 2 * local_film_setup.RUNPOD_SHOT_LIMIT_MIN)

    def test_runpod_run_ends_a_stuck_upstream_after_the_limit(self):
        class StuckProcess:
            def __init__(self):
                import threading as th
                self.released = th.Event()
                self.terminated = False

                def gen():
                    yield "[runpod] 已租 5090（pod p3）\n"
                    self.released.wait(5)
                self.stdout = gen()

            def terminate(self):
                self.terminated = True
                self.released.set()

            def wait(self, timeout=None):
                return -15

            def kill(self):
                pass

        proc = StuckProcess()
        screen = io.StringIO()
        with patch.object(local_film_setup.subprocess, "Popen", return_value=proc), \
                patch.object(local_film_setup.time, "monotonic", side_effect=[0.0, 0.0, 10_000.0, 10_000.0]), \
                contextlib.redirect_stdout(screen):
            code, rented, deleted = local_film_setup.runpod_run(["x"], self.repo, {}, 1)
        self.assertEqual((code, rented, deleted), (124, True, False))
        self.assertTrue(proc.terminated)

    def test_runpod_run_ends_upstream_that_keeps_printing_past_the_limit(self):
        class ChattyProcess:
            terminated = False

            def __init__(self):
                def gen():
                    while not self.terminated:
                        yield "[setup] still going\n"
                self.stdout = gen()

            def terminate(self):
                self.terminated = True

            def wait(self, timeout=None):
                return -15

            def kill(self):
                pass

        clock = iter([0.0] + [float(n) for n in range(1, 10_000, 30)])
        proc = ChattyProcess()
        with patch.object(local_film_setup.subprocess, "Popen", return_value=proc), \
                patch.object(local_film_setup.time, "monotonic", side_effect=lambda: next(clock)), \
                contextlib.redirect_stdout(io.StringIO()):
            code, rented, deleted = local_film_setup.runpod_run(["x"], self.repo, {}, 1)
        self.assertEqual((code, rented, deleted), (124, False, False))
        self.assertTrue(proc.terminated)

    def test_failed_stop_after_batch_that_deleted_its_pod_is_not_an_orphan(self):
        self.acked()
        self.remember("old1", "5090")
        code, out, call = self.run_runpod("batch", self.spec, "--stop-after", "--yes", code=1, after="gone", deleted=True)
        self.assertEqual(code, 1)
        self.assertNotIn("orphan", self.last())
        self.assertEqual(self.last()["code"], 1)

    def test_clear_refuses_while_the_last_run_may_still_be_going(self):
        now = local_film_setup.dt.datetime.now().astimezone().isoformat(timespec="seconds")
        self.guard.write_text(json.dumps({"sub": "batch", "code": None, "at": now}), encoding="utf-8")
        self.assertEqual(self.ack("--clear-unfinished")[0], 2)
        self.assertNotIn("cleared", self.last())
        self.assertEqual(self.ack("--clear-unfinished", "--process-gone")[0], 0)
        self.assertIn("cleared", self.last())

    def test_status_lists_a_remembered_pod_and_an_unfinished_run_offline(self):
        self.assertEqual(local_film_setup.runpod_status_lines(self.home), [])
        self.remember("keep7", "pro6000")
        self.guard.write_text(json.dumps({"sub": "start", "code": 1}), encoding="utf-8")
        lines = local_film_setup.runpod_status_lines(self.home)
        self.assertEqual(len(lines), 2)
        self.assertIn("keep7", lines[0])
        self.assertIn("沒有正常結束", lines[1])

    def test_key_file_symlink_is_refused(self):
        real = Path(self.tmp.name) / "elsewhere_key"
        self.keyfile.rename(real)
        self.keyfile.symlink_to(real)
        code, out, call = self.run_runpod("check")
        self.assertEqual(code, 2)
        self.assertIn("symlink", out)
        call.assert_not_called()

    def test_clear_treats_an_unknown_start_time_as_possibly_running(self):
        self.guard.write_text(json.dumps({"sub": "start", "code": None}), encoding="utf-8")
        self.assertEqual(self.ack("--clear-unfinished")[0], 2)

    def test_ack_options_must_be_exact(self):
        code, out = self.ack("--acc")
        self.assertNotEqual(code, 0)
        self.assertNotIn("runpod_h3_region_ack", self.read_state())
        self.assertEqual(self.ack("--accept-h3-region-risk")[0], 0)
        self.assertIn("runpod_h3_region_ack", self.read_state())

    def test_runpod_run_echoes_output_and_notices_a_new_rental(self):
        class FakeProcess:
            def __init__(self, lines):
                self.stdout = iter(lines)

            def wait(self, timeout=None):
                return 0

        screen = io.StringIO()
        for lines, expected in ((["[runpod] 沿用已開好的 5090（p1）\n"], (False, False)),
                                (["[runpod] 已租 5090（SECURE，US$1.39/小時，pod p2）\n", "done\n"], (True, False)),
                                (["[runpod] 已刪除 pod p1（停止計費；pod 上的模型與檔案一併刪除）。\n"], (False, True))):
            with patch.object(local_film_setup.subprocess, "Popen", return_value=FakeProcess(lines)), \
                    contextlib.redirect_stdout(screen):
                self.assertEqual(local_film_setup.runpod_run(["x"], self.repo, {}), (0, *expected))
        self.assertIn("pod p2", screen.getvalue())

    def test_old_copy_without_runpod_tool_stops(self):
        (self.repo / "cloud" / "runpod_h3.py").unlink()
        code, out, call = self.run_runpod("check")
        self.assertEqual(code, 2)
        self.assertIn("install --tier colab", out)
        call.assert_not_called()


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_TESTS_TEST_TIMING_AND_GUARD_PY_184DF8F840

# local-ai-short-film/tests/test_voice_reply_stop_hint.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/local-ai-short-film/tests/test_voice_reply_stop_hint.py")"
cat > "{{SYNC_ROOT}}/skills/local-ai-short-film/tests/test_voice_reply_stop_hint.py" <<'AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_TESTS_TEST_VOICE_REPLY_STOP_HINT_PY_8F66E52608'
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import film_voice_reply as fvr  # noqa: E402


class StopHint(unittest.TestCase):
    """voice-reply exit 3 has several reasons; the message names the real one."""

    def test_each_stop_reason_gets_its_own_hint(self):
        self.assertIn("臺語", fvr.ask_hint("voice-reply: stop=taigi-ask"))
        self.assertIn("參考音", fvr.ask_hint("stop=ref-ask"))
        self.assertIn("ElevenLabs", fvr.ask_hint("stop=elevenlabs-ask"))
        self.assertNotIn("ElevenLabs", fvr.ask_hint("stop=taigi-ask"))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_LOCAL_AI_SHORT_FILM_TESTS_TEST_VOICE_REPLY_STOP_HINT_PY_8F66E52608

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
  printf '%s\n' "local-ai-short-film：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "local-ai-short-film：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "local-ai-short-film：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "local-ai-short-film：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/local-ai-short-film/SKILL.md" && echo "local-ai-short-film installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
