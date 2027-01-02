# 54-Data-Review-Bridge Skill 安裝

> 2026-10-11 建立。把一個公開的私密資料審核橋接工具（出處見〈授權〉）包成 Codex／Claude／AntiGravity 三 Agent 共用的 `data-review-bridge` skill。
> 用途是讓 AI Agent 幫忙批次審核文字、表格、圖片、影片、錄音，但它自己讀不到資料：判斷由開源模型千問（Qwen）做，Agent 只寫審核標準、搬運資料、轉交判定。審核模型在本機跑得動就用本機（Apple Silicon 48GB 以上用內建的 llama.cpp 路線，NVIDIA 16GB 以上自己起伺服器）；跑不動才租 Google Colab 的 G4 顯卡。
> 2026-11-25 更新（0.3.0）：加上 Apple Silicon 路線，審核與語音辨識都在這台電腦上跑，見〈0.3.0：Apple Silicon 本機審核（2026-11-25）〉。

## 這個 Item 解決什麼

上游的隱私設計很完整，但直接照它安裝會遇到幾個問題：

- 上游給 Claude Code 的防讀取 hook 用 `python` 啟動，macOS 與多數 Linux 只有 `python3`。hook 找不到指令時，Claude Code 只當成一般錯誤、照樣放行，上游自己的 `check` 卻仍回報「已設定」，保護在這些系統上會默默失效。
- 上游預設在 repo 底下的 `private/` 放原始資料。如果把 repo 放進 Google Drive、iCloud、Dropbox、OneDrive 這類同步資料夾，資料會被同步上雲，正好違背這個工具的目的。
- 沒登入 Colab 時，CLI 會停在等使用者貼授權碼，Agent 會卡住。
- 開機、上傳資料都是一個指令就做了，沒有先擋下來問使用者花費與資料去向。
- 上游的 agent 規則只對 Claude Code 有 hook，Codex 與 AntiGravity 沒有對應做法。

- Apple Silicon 的 Mac 記憶體夠，上游卻一律送 Colab；上游的本機模式也把語音辨識關掉，而且它的語音辨識寫死 NVIDIA 顯卡。

本 Item 安裝這些東西：

- **`data-review-bridge` skill**（寫入 `{{SYNC_ROOT}}/skills/data-review-bridge`）：一支跨平台的 `review_bridge_setup.py`（`detect`／`install`／`status`／`bridge`／`local`／`server`／`review`）、Apple 路線用的三支輔助腳本、三 Agent adapter，以及三份改寫過的參考文件（隱私與限制、審核標準寫法、本機或 Colab）。
- **上游工作資料夾**（由 `install` 從 GitHub clone 到本機、不在雲端同步資料夾的位置）與一個小 venv（Pillow、python-docx、pypdf、openpyxl、OpenCC，放在 `$AGENT_DATA_HOME/data-review-bridge`）。
- **Apple Silicon 本機審核模型**（48GB 以上的 Mac，使用者同意下載才裝）：ggml-org 轉出的 Qwen3.8-27B 與 Qwen3-ASR-1.7B GGUF 檔，64GB 以上約 32.3GB、48–63GB 約 23.1GB，放 `$AGENT_DATA_HOME/data-review-bridge/models/`，由 Homebrew 的 llama.cpp 執行。
- **Google Colab CLI**（審核要上 Colab 時才裝）：用 `uv tool install -U google-colab-cli`，Windows 自動套上游的啟動修補。

## 這個 Item 不解決什麼

| 項目 | 說明 |
| :-- | :-- |
| 運算單元 | 要使用者自己的 Google AI 方案附的單元、Colab Pro 或隨用隨付 |
| 替使用者登入 Colab | 登入一定由使用者本人在終端機做；Agent 不經手授權碼 |
| NVIDIA 本機審核伺服器 | 有 16GB 以上 NVIDIA 顯卡時，要使用者自己起相容 OpenAI 介面的伺服器（vLLM 或 llama.cpp）；上游與本 Item 都還沒實測這條路，這條路的本機語音辨識也還沒接好（Apple Silicon 路線已內建，不在此列） |
| 48GB 以下的 Mac | 27B 審核模型加語音辨識放不下，走 Colab |
| 保證 Agent 讀不到 | hook 只是護欄；要技術上保證，讓 Agent 用另一個系統帳號執行，見 skill 的 `references/privacy-and-limits.md` |
| 法規判斷 | 學生或客戶資料能不能送到國外雲端，要使用者依個資法與所屬單位規範自行確認 |
| 去識別化以外的改寫 | 要把個資換成代號再交給 AI 處理，用 Item 49 的 `deid` |

## 前置條件

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}`。
- Python 3.9 以上（跑 `review_bridge_setup.py`；上游工具用 venv 裡的 Python 3.10 以上，由 uv 準備）。
- Git 與 uv。沒有的話：Git 用 `winget install --id Git.Git -e`（Windows）或 `xcode-select --install`（macOS）；uv 用 `curl -LsSf https://astral.sh/uv/install.sh | sh`（macOS／Linux）或 `winget install --id astral-sh.uv -e`（Windows）。
- ffmpeg（做假資料的影片與錄音、跑上游離線測試）：macOS `brew install ffmpeg`；Windows `winget install --id Gyan.FFmpeg -e`。
- Apple Silicon 本機審核：統一記憶體 48GB 以上、`brew install llama.cpp`，下載模型時能連 huggingface.co。
- 能連 github.com 與 pypi.org；用 Colab 時要有運算單元。

## 安裝方式（共用步驟）

1. 複製文末「內建 Skill 完整安裝內容」整段腳本執行，把 `data-review-bridge` 寫入 `{{SYNC_ROOT}}/skills/`。
2. 先只看判斷，不寫任何東西：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/data-review-bridge/scripts/review_bridge_setup.py" detect
   ```

   會印出審核模型能不能在這台跑（`RESULT reviewer=local-capable|colab`），以及工作資料夾是否在雲端同步資料夾。

3. 正式安裝：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/data-review-bridge/scripts/review_bridge_setup.py" install
   ```

   Windows 把 `python3` 換成 `py -3`。工作資料夾預設 `~/colab-qwen-review-bridge`（Windows `C:\AI\colab-qwen-review-bridge`），要放別處用 `--workspace` 或環境變數 `DATA_REVIEW_HOME`（`~` 與相對路徑會先換成絕對路徑）；放在 Google Drive（含共用雲端硬碟）、iCloud、Dropbox、OneDrive、Box、pCloud、Nextcloud、Synology Drive，或 macOS 可能被 iCloud 同步的「桌面」「文件」底下時，腳本會停下。以後重跑 `install` 遇到上游有新 commit，會先列出變更並停下；讀過、同意後才加 `--accept-upstream`。最後一行固定是：

   ```text
   RESULT reviewer=<colab|local-capable> commit=<短 hash> hook=<ok|FAIL> tests=<ok|check> cli=<ok|missing> login=<yes|no>
   ```

   `hook` 或 `tests` 不是 `ok` 時結束碼為 1。

4. 用 Colab 時，使用者本人在終端機執行 `colab usage`。它只會印出一條授權網址、不會自己開瀏覽器：把網址貼到瀏覽器（或按住 ⌘ 點網址），選有運算單元的帳號、按允許，再把授權碼貼回終端機。
5. 開新的 Agent 對話或重啟 App，讓 skill 生效。要處理真資料時，在**工作資料夾**開新對話，hook 才會生效。Codex 另外要兩道信任：開啟工作資料夾時選擇信任這個專案；在工作資料夾執行 `codex`、輸入 `/hooks`，審核並信任 data-review-bridge 的 hook。

## 安裝後的驗證

```bash
python3 "{{SYNC_ROOT}}/skills/data-review-bridge/scripts/review_bridge_setup.py" status
```

預期：工作資料夾的 commit、「上游狀態：已是最新」、venv 在、「防讀取 hook 實測」每一項都是 ✓（上游 hook 擋讀取、Claude Code 加強 hook、Codex hook、Python 找不到時照樣擋）、Codex 是否已信任工作資料夾、Colab CLI 登入狀態。

第一次跑假資料（會花少量 Colab 單元，Agent 會先問）：

```bash
S="{{SYNC_ROOT}}/skills/data-review-bridge/scripts/review_bridge_setup.py"
python3 "$S" local make_fake_data
python3 "$S" bridge submit --criteria criteria/examples/text_personal_data.json --criteria criteria/examples/image_publish_check.json --criteria criteria/examples/video_publish_check.json --criteria criteria/examples/audio_personal_data.json --yes
python3 "$S" local score_fake <run_id>
python3 "$S" bridge stop
```

上游在 Colab 實測：假資料加兩張 AI 生成照片共 13 筆，以及重複 5 倍的 65 筆，判定全部符合預期答案。

Apple Silicon（48GB 以上）改在本機跑假資料，不花單元：

```bash
S="{{SYNC_ROOT}}/skills/data-review-bridge/scripts/review_bridge_setup.py"
python3 "$S" server download
python3 "$S" server start
python3 "$S" local make_fake_data
python3 "$S" bridge pack --inbox private/inbox/fake --criteria criteria/examples/text_personal_data.json --criteria criteria/examples/image_publish_check.json --criteria criteria/examples/video_publish_check.json --criteria criteria/examples/audio_personal_data.json
python3 "$S" review <run_id>
python3 "$S" local score_fake <run_id>
python3 "$S" server stop
```

`server download` 先列出檔名、來源、大小，使用者同意後加 `--yes` 再跑一次；`server start` 預期最後一行是 `RESULT server=ok`。

## 三 Agent adapter

- 共用步驟：三個 Agent 都呼叫同一支 `review_bridge_setup.py`；`bridge`、`local` 後面的參數原樣交給上游工具，但子指令前只接受完整的 `--config`。會開 Colab 或上傳資料的 `start`、`run`、`submit` 沒有 `--yes` 就停下並印出花費與資料去向；沒登入時，會呼叫 Colab CLI 的指令一律停下；上游訊息裡 `private/` 的檔名會換成 `<已遮蔽>`。工作資料夾裡的上游 `AGENTS.md` 教的是直接跑 `bridge/bridge.py`，沒有這些關卡；兩者不同時以 skill 為準。
- Claude adapter：處理真資料時在工作資料夾開新的 Claude Code 對話，上游 hook（`.claude/settings.json`，`install` 已改成這台能執行的直譯器）與加強 hook（`.claude/settings.local.json`）才會生效；`start`、`run`、`server download --yes`、`server start`、`review` 要幾分鐘，用背景執行。
- Codex adapter：加強 hook 寫在工作資料夾的 `.codex/hooks.json`。Codex 要使用者信任這個專案，並在 `codex` 的 `/hooks` 審核、信任這個 hook 才會執行（hook 指令改了要重新信任）；實測沒信任前完全不擋。sandbox 要能寫工作資料夾、`$AGENT_DATA_HOME/data-review-bridge`、`~/.config/colab-cli`，並連 github.com、pypi.org 與 Colab（`colab.research.google.com`、`*.googleapis.com`）。Apple 本機審核另外要連 huggingface.co（只在下載時）、在 127.0.0.1 開埠、讓 llama-server 用 Metal；Codex sandbox 擋不擋 Metal 沒有實測，被擋時請使用者在終端機自己跑 `server start`。
- AntiGravity adapter：用終端機工具執行；沒有驗證過的 hook，不讀 `private/` 靠規則自守。資料含臉、可辨識的聲音或學生個資時，建議改用 Claude Code 或已信任 hook 的 Codex。
- Fallback：Agent 不能執行 shell 時，使用者自己在終端機跑上面的指令，把輸出貼回對話（輸出本來就只有筆數、編號與判定）。要技術上保證 Agent 讀不到，讓 Agent 用另一個系統帳號執行、`private/` 只給使用者自己的帳號讀，`pack` 與 `restore` 由使用者自己跑。
- 驗證：`status` 輸出與 `RESULT` 行。

## 整合報告

### 已讀來源

GitHub `mathruffian-dot/colab-qwen-review-bridge`，commit `7bb8f93`（2026-10-11 初版）：`README.md`、`AGENTS.md`、`CLAUDE.md`、`docs/` 五份（隱私、Colab、模型、審核標準、驗證狀態）、`config.json`、`.claude/settings.json`、`hooks/guard_private.py`、`bridge/bridge.py`、`vm/` 四支、`local/` 三支、`tests/`、`criteria/`。程式只用 Colab CLI 開機、上傳、執行、下載；Colab 上的模型服務只聽機器內部；開機時查一次機房國家。沒有發現可疑行為。

### 採用與改寫

| 上游內容 | 本 Item 怎麼處理 |
| :-- | :-- |
| `bridge/`、`vm/`、`local/`、`hooks/` 程式 | 不重抄，`install` clone 整個工作資料夾，執行時呼叫原檔 |
| README 的快速開始 | 改成 `review_bridge_setup.py install`：多了雲端同步資料夾檢查、專用 venv、hook 修正與實測、上游離線測試 |
| `.claude/settings.json` 的 hook 用 `python` | macOS／Linux 改成 `python3`，Windows 沒有 `python` 時改成 `py -3`；用模擬讀取請求確認真的會擋。更新上游前先還原，使用者自己改過就停下 |
| `hooks/guard_private.py` 只擋直接寫出 `private/` 的讀法 | 不改上游檔案，另外加 `scripts/private_guard.py`：Claude Code 寫進 `.claude/settings.local.json`、Codex 寫進 `.codex/hooks.json`；擋列目錄樹、萬用字元、拼出來的路徑、行內程式碼、沒給路徑的搜尋、MCP 檔案工具與直接跑會碰 Colab 的 `bridge.py`；Python 啟動不了也擋 |
| `install` 直接 fast-forward 到上游最新版 | 改成先 `git fetch`，有新 commit 就列出變更並停下，讀過、使用者同意後才 `--accept-upstream` |
| 上游錯誤訊息會印出 `private/` 的完整路徑 | `bridge`、`local` 轉印時把 `private/` 裡的檔名與資料夾名換成 `<已遮蔽>` |
| `--local` 預設 `127.0.0.1:8000` | 先查 `/models` 確認是審核伺服器；不在這台電腦上的 `--endpoint` 要 `--yes` |
| `docs/privacy.md` | 改寫成 `references/privacy-and-limits.md`，補上 hook 在 macOS 失效、透過腳本執行時不能帶 `private/` 路徑兩件事 |
| `docs/criteria.md` | 依 Agent 的實際工作順序重寫成 `references/criteria-guide.md`（拆題、定份量、填 JSON、校準），範例全部換成新的 |
| `docs/colab.md`、`docs/models.md`、`docs/status.md` | 合併改寫成 `references/colab-and-local.md`，加上「本機跑得動就用本機」的判斷 |
| `AGENTS.md` 的絕對規則 | 改寫進 skill〈Agent 的角色與絕對規則〉，並寫成三 Agent adapter |
| 「開機、跑真資料前先問使用者」 | 改成 `bridge` 子指令的硬關卡：沒有 `--yes` 不開機、不上傳 |

所有改寫過的文字都用改寫比對腳本對上游檢查過，沒有任何一段 40 字以上與原文相同。`criteria-guide.md` 在 2026-10-12 依工作順序重寫，以 12 字切段比對，與上游的重疊由 41.1% 降到 14.4%。

### 與本套設定既有規則的接法

- **去識別化**：上游的 `local deidentify` 只換身分證、手機、有連字號的市話、信箱，姓名學號要給 `--roster`，地址不換，PDF、Excel 原樣複製；對照表留在本機，`restore --deid-map` 換回。要徹底去識別化或把資料交給 AI 做其他事，用 Item 49 的 `deid`。
- **付費與額度**：Colab 運算單元比照其他付費路線，每次開機前先報花費、取得同意。
- **任務產物落點**：審核結果屬於使用者，留在本機工作資料夾的 `private/` 與 `public/runs/`；工作資料夾刻意不放在雲端同步資料夾，所以不搬進 Google Drive 的專案。

### 作者電腦的安裝結果（2026-10-11）

作者測試機是 Apple M2、8GB 記憶體、沒有 NVIDIA 顯卡。`detect` 判定審核要上 Colab；`install` 結果：

```text
RESULT reviewer=colab commit=7bb8f93 hook=ok tests=ok cli=ok login=yes
```

- hook 改成 `python3` 後，模擬讀取 `private/` 的請求被擋下（結束碼 2）；改之前用 `python` 是結束碼 127，Claude Code 會放行。
- 上游 hook 自我測試 17/17、離線單元測試 9/9 通過（測試前上游缺 Pillow 時會失敗一項，所以 `install` 建了專用 venv）。
- 關卡：`start`、`submit`（含寫在子指令前的 `--config`）沒有 `--yes` 都被擋（結束碼 3）；用不含 token 的家目錄模擬沒登入，`check` 直接停下、沒有卡在等授權碼；`lint`、`preview`、`pack` 不需要 Colab，照常執行。
- 工作資料夾放在 Google Drive、`~/Documents`、OneDrive、Dropbox、iCloud 路徑時都被拒絕；在另一份 clone 裡手動改過 hook 設定後重跑 `install`，會停下、不覆蓋。
- 模擬硬體：NVIDIA 24GB、16GB 判本機可跑；12GB、Apple Silicon（8GB 與 36GB）、沒有顯卡都判 Colab。
- 尚未實際開過 Colab 機器（作者帳號當時 0 個運算單元）。

### 驗收後的修正（2026-10-12，0.2.0）

另開對話驗收時找到四個高嚴重度問題，都已修正並重測：

- **`--yes` 關卡可以繞過**：上游接受 `--conf` 這類縮寫，舊版只認完整的 `--config`，`bridge --conf config.json start` 會在沒有 `--yes` 的情況下開機。現在子指令前只接受完整的 `--config`。用暫存家目錄與假的 `colab` 指令重測 9 種寫法：三種縮寫與沒登入的 `check` 都停下（結束碼 2）、`--config`／`--config=` 加會花錢的子指令停在花費關卡（結束碼 3）、`--local` 預設 8000 埠被認出不是審核伺服器、指向 example.com 的 `--endpoint` 要 `--yes`、`submit --local` 不再要求 Colab CLI；九種都沒有呼叫假的 `colab`。
- **`~` 讓雲端資料夾檢查失效**：舊版檢查時有展開 `~`、clone 時沒有。現在參數一進來就換成絕對路徑；從 Google Drive 裡的專案執行 `install --workspace '~/…'`，實際裝到家目錄底下。另測 10 種路徑：`~/Box`、pCloud、Nextcloud、Synology Drive、共用雲端硬碟、西班牙文介面的 Google Drive、Box Drive、`~/Documents` 都拒絕，其他資料夾裡叫 `box` 的子資料夾與預設位置都放行。
- **`tests=ok` 幾乎永遠成立**：舊版把兩個測試的輸出接起來找「OK」。現在兩個 hook 自我測試都要 N/N、單元測試要有 unittest 自己的 OK 行；`hook` 或 `tests` 不是 `ok` 時結束碼為 1。
- **hook 擋不住常見的列檔與讀檔**：加上加強 hook，自我測試 55/55（36 種應擋、19 種應放行）。在暫存工作資料夾放一份假資料實測：無頭 Claude Code 對話裡 `find . -type f`、`ls -R`、`cat pri*/inbox/*`、Read、不給路徑的 Grep、直接跑 `bridge.py start` 六種全部被擋，輸出裡沒有出現假資料；Codex 在信任 hook 後擋下 `git status --ignored`（輸出 `hook: PreToolUse Blocked`），**沒信任時同樣的測試讀出了假資料**，所以 Codex 一定要先信任。

同時修正的中、低嚴重度問題：上游錯誤訊息帶出的檔名（實測打包時遇到沒有權限的檔案，會印出 `王小明_身分證.txt` 這種完整路徑）改成 `<已遮蔽>`；說明裡「Codex 沒有 hook」改正；本機審核預設的 8000 埠和 Google Workspace MCP 衝突；更新上游前要先審閱（用本機模擬分支測過：沒有 `--accept-upstream` 時停下並列出 commit，加了才更新並重新修好 hook）；Colab CLI 的 token 檔權限收緊成 600；`criteria-guide.md` 依工作順序重寫。

### 0.3.0：Apple Silicon 本機審核（2026-11-25）

作者換到 Mac mini（Apple M5 Pro、64GB 統一記憶體）後加上這條路線，讓資料完全留在本機、不必經過 Colab。

- **選 llama.cpp 而不是 MLX**：查證時 Hugging Face 上兩種都有（ggml-org 的 GGUF 檔；mlx-community、lmstudio-community 的 MLX 4／5／6／8bit 與 `mlx-community/Qwen3-ASR-1.7B-8bit`）。Homebrew 版 llama.cpp 的 `llama-server` 一套就支援上游審核程式要的每一樣東西：base64 圖片、多張圖片（影片由上游先抽 16 張畫面）、OpenAI 形式的 JSON schema 結構化輸出、`chat_template_kwargs` 關思考模式，以及 Qwen3-ASR 的音訊輸入與 `/v1/audio/transcriptions`。MLX 要另外裝兩套伺服器，結構化輸出也沒驗證。
- **新子指令**：`server download`（不加 `--yes` 只列出檔名、來源、大小；下載後比對 Hugging Face 公布的 sha256，紀錄在 `models.json`）、`server start`（先確認兩個埠都沒被別的程式佔用才啟動，只綁 127.0.0.1、關網頁介面、`--offline`，用合成資料自我測試）、`server stop`、`server status`、`review <run_id>`。`detect` 把 Apple Silicon 48GB 以上判成 `local-capable`；64GB 以上用 Q8_0，48–63GB 用 Q4_K_M。
- **為什麼要有 `review`**：上游 `bridge run --local` 把語音辨識預設關掉，語音辨識程式也寫死 NVIDIA（`device_map="cuda:0"`）。`scripts/local_review.py` 匯入上游的 `bridge.py`，照上游步驟解開打包檔、呼叫上游的審核程式、檢查並發布安全結果，只把語音辨識交給 `scripts/asr_llama.py`（呼叫本機 Qwen3-ASR 伺服器，遇到不是本機的位址就拒絕）。llama.cpp 2026-11-20、11-22 才修好的兩個 Qwen3-ASR 問題（語言標記留在文字裡、錄音尾端可能漏掉），`asr_llama.py` 自己去掉語言標記、補一秒靜音。
- **venv 補三個套件**：上游在 Colab 機器上才裝的 pypdf、openpyxl、OpenCC，本機審核時審核程式在 venv 跑，少了就審不了 PDF／xlsx、逐字稿也不會轉繁體。
- **macOS 假資料**：上游只會用 Windows 中文語音，macOS 上兩段錄音變成測試音、預期答案降成 pass；圖片又因為找不到蘋方字型退回英文字。`scripts/mac_fake_data.py` 換成 macOS 內建的 Meijia 語音與系統黑體，再照常執行上游腳本。
- **防讀取 hook 沒有改**：`scripts/private_guard.py` 與 0.2.0 相同（逐位元組比對），`install` 重跑後 `hook=ok tests=ok`（上游 hook 17/17、加強 hook 55/55、單元測試 9/9）。

作者電腦的實測：

| 項目 | 結果 |
| :-- | :-- |
| 邊界情況 | 伺服器沒開就 `review`、run_id 格式不對、8013 埠被別的程式佔用、`server download` 沒加 `--yes`：四種都停下，而且埠被佔用時沒有留下任何伺服器 |
| `server start` | 載入 12 秒，連自我測試 17 秒；`RESULT server=ok` |
| 上游假資料 11 筆 | 144 秒，`score_fake` **11/11**；影片的逐字稿也判出姓名＋電話＋地址 |
| 保留測試 6 筆（xlsx 2、PDF 1、上游沒有的兩句錄音、手繪學生證） | 70 秒，**6/6** |
| 同一批改用上游 `bridge run --local` | 5/6：念出學號與電話的語音留言被判「通過」 |

另開一個沒看過開發過程的 Agent 只讀審查程式碼，找到 1 高、3 中、7 低，都已修正並重測：

- **高：一段錄音辨識失敗時，其他段照樣拼起來去審**（上游的審核程式只要有任何一段就照審），缺的那段可能正好念了電話。現在只要有一段失敗，那一筆整個標成 `asr_failed`；用一段不存在的錄音實測，該筆被拿掉、另一筆照常。
- **中**：指定 `-np 4` 時 llama.cpp 不會共用快取，每個處理位只剩 16K（改加 `--kv-unified`）；Python 連 127.0.0.1 也會走 `HTTP_PROXY` 或 macOS 系統代理（改成一律不經代理，在代理指向死埠的環境下重跑兩批，仍是 11/11、6/6）；llama-server 會從 `LLAMA_ARG_*` 讀命令列沒給的選項，包括點對點通道（改成啟動時濾掉，實測伺服器環境裡沒有 `LLAMA_ARG_CONNECT`、只聽 127.0.0.1:8012）。
- **低**：預設每台多佔 8GB 的提示詞快取（改 `--cache-ram 0`）、關掉 `/slots`（實測回 501）、補靜音的暫存檔改放在這批的資料夾並用完即刪、審核程式失敗時保留記錄、第二台起不來時自動關掉第一台（用假的 `llama-server` 實測）、行程剛好先結束時不報錯、`say` 失敗時退回上游的測試音、沒有中文語音時提示語音辨識沒實測、`review` 先檢查 venv 是不是舊版。

### 0.3.1：深度核對修正（2026-11-30）

上游沒有新 commit，逐條對照上游實際執行的程式後補上五個檢查（`tests/` 新增 39 個離線測試，用暫存工作資料夾、假審核伺服器與自造假資料實跑）：

- **審完核對筆數**：上游在審核中途當掉時，只發布已完成的部分，摘要裡的筆數和結果對不上也不提醒。現在 `run`、`submit`、`review`、`results` 之後會列出沒有結果的編號，結束碼 1。
- **影片的語音辨識失敗**：上游只把錄音標成 `asr_failed`，影片照樣只看畫面判定（0.3.0 的紀錄說「整筆標成 `asr_failed`」只對錄音成立）。現在會列出這些影片，當成待人工；假語音伺服器回 500 時實測列出了被判「通過」的影片。
- **語音辨識沒開不准審錄音**：`bridge run`／`submit --local` 沒加 `--asr real`、`review --asr none` 而這批有錄音時直接停下。
- **`bridge stop` 之後確認機器真的關了**：上游不檢查就印「已釋放」；現在用 `colab sessions` 再看一次，還在就結束碼 1，並提醒扣款會延後更新。
- **`local make_fake_data` 不再能刪掉真資料夾**：上游會先把輸出資料夾整個刪掉（不進垃圾桶），`--out` 指到既有資料夾就會清空它；現在只放行不存在的資料夾或之前的假資料。`local deidentify` 跑完列出沒處理到的 PDF／Excel、沒給名冊時姓名不會換、地址一律不換，來源資料夾的名字也一起遮蔽。
- **參數寫法不能繞過檢查**：上游的參數解析在同一個選項給兩次時只用最後一個，也接受縮寫。現在 `--endpoint`、`--asr`、`--out`、`--roster`、`--config` 等受檢查的選項給兩次就停下，`--crit`、`--ros` 這類縮寫照上游規則認得；`bridge --config 其他設定檔` 時，筆數核對、錄音關卡、遮蔽與 `stop` 後的確認都改讀那份設定檔；上游 `stop` 失敗時也照樣確認機器有沒有關。

### 0.3.2：影片改判、補算略過、真模型實跑（2026-11-30）

- **影片語音辨識失敗改判 `error`**：0.3.1 只列出編號當待人工，現在改成直接把那一筆改判 `error`、錯誤碼 `asr_failed`（與錄音辨識失敗同一個碼）。上游結果檔的格式不變：公開結果每筆的欄位和上游一樣，只改判定與錯誤碼；原判定留在這批 `summary.json` 新增的 `data_review_bridge` 欄、`details.jsonl` 那一筆的 `original_verdict`，以及沒動過的上游原始輸出 `private/runs/<id>/out/results_safe.jsonl`。`results`、`restore` 執行前會先改判，所以上游印的表與給使用者的 CSV 都是改判後的樣子；`--asr none`（刻意不聽聲音）不改判。
- **打包時被跳過的隱藏檔、Office 暫存檔補算進「略過」**：上游跳過名字以 `.`、`~$` 開頭的檔案，卻不算進它印的「略過 N 個」。`pack`／`submit` 後補印件數、副檔名類別（不印檔名）與略過合計，並記進 `summary.json`。假資料的預期答案 `.expected.json` 不算。
- **指令標頭也遮蔽**：腳本自己印的 `[data-review-bridge] bridge.py …` 那行原本把參數原樣印出，現在和上游輸出用同一套遮蔽；工具名、子指令、選項名稱與上游固定字詞（資料類型、判定、固定檔名）照常顯示。
- **真模型實跑**（Mac mini 64GB，Q8_0，本機 127.0.0.1，假資料）：`server start` 15 秒載入、自我測試 yes／ok；上游 11 筆假資料 `review` 137 秒、`score_fake` 11/11，新檢查沒有任何誤報、結束碼 0。把語音伺服器指到沒開的埠再審一次：錄音照上游標 `asr_failed`；另做一支畫面乾淨、語音念假電話的影片，上游只看畫面判 `pass`，腳本改判 `error` 並保留原判定，CSV 也顯示 `asr_failed`；語音正常時同一支影片不改判。實跑時發現資料夾叫 `vid` 會把類型 `video` 遮成半截、`review_for_user.csv` 也被遮，已一併修正。`server stop` 後 `server status` 兩台都沒在跑、沒有殘留的 llama-server。

## 授權

- `review_bridge_setup.py` 與 skill 結構：本 LazyPack 作者撰寫。
- skill 的說明文字改寫自 GitHub 帳號 mathruffian-dot 的 colab-qwen-review-bridge（<https://github.com/mathruffian-dot/colab-qwen-review-bridge>）。上游程式碼 MIT，文件以姓名標示－非商業性條款釋出（CC BY-NC 4.0，授權連結 <https://creativecommons.org/licenses/by-nc/4.0/>）；本 skill 已改寫、重組並加入三 Agent adapter、安裝位置檢查、hook 修正與花費關卡，文字同樣只限非商業使用。
- 審核模型 Qwen3.8-27B、語音辨識 Qwen3-ASR-1.7B 依 Hugging Face 模型卡為 Apache-2.0，由使用者從官方來源下載；Apple 路線用 ggml-org 轉出的 GGUF 檔（同為 Apache-2.0），由 llama.cpp（MIT）執行；Google Colab CLI 為 Apache-2.0；Google Colab 依 Google 條款使用。

## 移除

- skill：把 `{{SYNC_ROOT}}/skills/data-review-bridge` 移到垃圾桶。
- 工作資料夾：先 `bridge stop` 確認沒有開著的機器；`private/` 裡是使用者的資料與結果，先請使用者決定要不要保留，再把整個工作資料夾移到垃圾桶。
- venv、狀態檔與模型檔：先 `server stop`，再把 `$AGENT_DATA_HOME/data-review-bridge`（Windows `%LOCALAPPDATA%\agent-tools\data-review-bridge`）移到垃圾桶；模型檔在裡面的 `models/`，約 23–32GB。
- Colab CLI：若其他 Item（例如 50）也沒在用，`uv tool uninstall google-colab-cli`，登入資料在 `~/.config/colab-cli/`。

## 踩坑修正

- **hook 在 macOS 不生效**：上游設定用 `python` 啟動，macOS 沒有這個指令，Claude Code 把結束碼 127 當成一般錯誤、照樣放行。`install` 改成 `python3` 並實測。
- **上游 `check` 回報 hook「已設定」不代表會擋**：它只看設定檔有沒有寫 hook。以 `status` 的實測結果為準。
- **離線測試缺 Pillow 會失敗**：產生假資料的工具需要 Pillow 與 ffmpeg；`install` 在專用 venv 裝 Pillow，ffmpeg 要自己裝。
- **`colab usage` 不會自己開瀏覽器**：它只印出授權網址並等待授權碼。
- **上游接受縮寫參數**：`bridge.py` 用 Python 預設的參數解析，`--conf`、`--c` 都會被當成 `--config`，`--loc` 會被當成 `--local`。包裝腳本只認得完整寫法時會看錯子指令；現在子指令前只放行完整的 `--config`，`--local`、`--endpoint` 的縮寫也照上游的規則認得。
- **`~` 沒展開**：`Path("~/x")` 不會自己展開，檢查與 clone 看到的是兩個不同位置。
- **上游 hook 擋不到不寫出 `private/` 的讀法**：`find .`、`ls -R`、萬用字元、沒給路徑的 Grep 都會放行；由加強 hook 補上。
- **Codex 的 hook 沒信任就不執行**：專案要信任，hook 本身也要在 `/hooks` 審核信任；只寫進 `.codex/hooks.json` 等於沒有保護。
- **127.0.0.1:8000 被 Google Workspace MCP 佔用**：上游本機審核的預設位置正好是它，不檢查就會把資料送進 MCP。
- **透過 skill 腳本執行時參數不能帶 `private/` 路徑**：hook 只放行上游的單行指令；`restore --deid-map private/...` 這類指令在工作資料夾直接用 `python3 bridge/bridge.py …`，或請使用者自己執行。
- **Apple 上用 `bridge run --local` 會漏審錄音**：上游那條不做語音辨識，實測含學號與電話的語音留言被判通過；改用 `review`。0.3.1 起腳本直接擋下。
- **上游的假資料工具會先刪掉輸出資料夾**：`make_fake_data --out` 指到既有資料夾會被整個清空；0.3.1 起只放行不存在的資料夾或之前的假資料。
- **影片的語音辨識失敗會被當成只看畫面照判**：上游只把錄音標錯誤；0.3.2 起腳本把這種影片改判 `error`／`asr_failed`，原判定另外留存。
- **上游的 Colab 等待迴圈沒有時限**：機器中途被收回時 `run` 會一直空等；進度很久沒變就另開 `bridge status`。
- **macOS 的語音清單會帶語系括號**：`say -v ?` 依系統語言把 Meijia 列成 `Meijia (中文（台灣）)`，只比對完整名字會選到別的聲音；`say -v Meijia` 兩種情況都能用。
- **macOS 的蘋方字型不在 `/System/Library/Fonts`**：新版 macOS 把它放到可下載的字型資產資料夾，上游的假圖片會退回英文字；改用系統內建的黑體。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`data-review-bridge`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- data-review-bridge ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "data-review-bridge：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "data-review-bridge：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/data-review-bridge"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
references/colab-and-local.md
references/criteria-guide.md
references/privacy-and-limits.md
scripts/asr_llama.py
scripts/local_review.py
scripts/mac_fake_data.py
scripts/private_guard.py
scripts/review_bridge_setup.py
tests/test_review_bridge_setup.py'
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
    printf '%s\n' "data-review-bridge：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/data-review-bridge.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "data-review-bridge：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/data-review-bridge.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "data-review-bridge：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "data-review-bridge：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "data-review-bridge：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/data-review-bridge"
# data-review-bridge/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/data-review-bridge/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/data-review-bridge/SKILL.md" <<'AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_SKILL_MD_0E95F5A366'
---
name: data-review-bridge
description: "觸發：批次審核學生資料、照片影片能否公開、檔案有沒有個資，又不讓 AI 讀到原始資料時。"
metadata:
  short-description: "讓本機（NVIDIA 或 Apple Silicon）或 Colab 的千問照標準審核資料，Agent 只看得到編號與判定"
  version: "0.3.2"
  last-updated: "2026-11-30"
---

# 私密資料審核橋接

把一個公開的審核橋接工具（出處見〈授權〉）接進三個 Agent。使用者把文字、表格、圖片、影片、錄音放進本機的 `private/inbox/`，由開源模型千問（Qwen3.8-27B 看內容、Qwen3-ASR 把語音轉文字）照使用者定的 yes／no 審核標準逐筆判斷。Agent 的工作只有三件：寫審核標準、搬運資料、轉交判定。它看得到的只有筆數、編號（item_0001）、判定與沒過的項目代號，看不到資料本身與模型給的理由。

審核模型很吃記憶體。這台電腦跑得動就在本機審：Apple Silicon 統一記憶體 48GB 以上用本 skill 的 llama.cpp 路線（`server`／`review`，連語音辨識都在本機），NVIDIA 16GB 以上自己起伺服器；跑不動才租 Google Colab 的 G4。

## 什麼時候用

- 一批資料要照固定標準篩：作業或表單裡有沒有個資、照片影片能不能公開、錄音有沒有說出電話地址、表格欄位對不對。
- 資料敏感，不想讓雲端 Agent（以及它背後的服務）讀到原文，但想讓 Agent 幫忙寫標準、跑流程。
- 安裝、更新、檢查這套橋接，或用假資料驗證審得準不準。

## 什麼時候不要用

- 要把個資換成代號後再交給 AI 處理：用 `deid`（本機去識別化）。
- 只有一兩份檔案、使用者自己看就好：不必開 Colab，也不必載入 27B 模型。
- 看得到臉的照片影片、聽得出是誰的錄音，而這台電腦跑不動本機審核：建議不送 Colab（理由見 [references/privacy-and-limits.md](references/privacy-and-limits.md)），改到跑得動本機審核的電腦（NVIDIA 16GB 或 Apple Silicon 48GB 以上）。
- 要 Agent 自己讀內容、寫摘要或改寫：這套工具的設計就是不讓 Agent 讀內容。
- 學校或公司規定資料不得出境，又沒有能本機審核的電腦：先停，請使用者確認規範。

## 需要的輸入

- 安裝：不需要。腳本自己量顯卡與記憶體。
- 審核：資料的類型與數量、要判斷的事（寫成 yes／no 問題）、哪些算「不通過」、哪些算「待人工」。使用者自己把檔案放進工作資料夾的 `private/inbox/`；Agent 不經手檔案內容。
- Apple Silicon 本機審核時：`llama-server`（`brew install llama.cpp`），以及使用者同意下載模型檔（64GB 以上的 Mac 約 32GB，48–63GB 約 23GB）。
- 用 Colab 時：有運算單元的 Google 帳號（Google AI 方案附的單元、Colab Pro 或隨用隨付），以及使用者本人登入一次 Colab CLI。

## 安裝（共用步驟）

腳本只用 Python 標準函式庫（3.9 以上），三個 Agent 與三種作業系統共用同一支：

```bash
S="{{SYNC_ROOT}}/skills/data-review-bridge/scripts/review_bridge_setup.py"
python3 "$S" detect               # 只看：審核模型能不能在這台跑、工作資料夾位置
python3 "$S" install --dry-run    # 看會裝在哪
python3 "$S" install              # clone 工作資料夾、建 venv、修好並加強 hook、需要時裝 Colab CLI、跑離線測試
python3 "$S" status
```

Windows 把 `python3` 換成 `py -3`。`install` 會做這些事，細節見 [references/colab-and-local.md](references/colab-and-local.md)：

- 工作資料夾預設 `~/colab-qwen-review-bridge`（Windows `C:\AI\colab-qwen-review-bridge`），可用 `--workspace` 或 `DATA_REVIEW_HOME` 換；`~` 與相對路徑先換成絕對路徑，檢查與 clone 用的是同一個位置。**不能放在雲端同步資料夾**（Google Drive 與共用雲端硬碟、iCloud、Dropbox、OneDrive、Box、pCloud、Nextcloud、Synology Drive 等，以及 macOS 可能被 iCloud 同步的「桌面」「文件」），否則 `private/` 的原始資料會被同步上雲，腳本會直接停下。
- 用 uv 建一個小 venv（Pillow、python-docx，以及本機審核時讀 PDF／xlsx、把逐字稿轉繁體用的 pypdf、openpyxl、OpenCC），放在 `$AGENT_DATA_HOME/data-review-bridge`（Windows 在 `%LOCALAPPDATA%\agent-tools`）。
- 上游給 Claude Code 的防讀取 hook 用 `python` 啟動；macOS 與多數 Linux 只有 `python3`，hook 會找不到指令而**默默放行**。`install` 把它改成 `python3`（Windows 沒有 `python` 時改成 `py -3`）；更新上游前會先還原這個修改。
- 上游 hook 只擋直接寫出 `private/` 的讀法；`find .`、`ls -R`、`pri*` 這類萬用字元、沒給路徑的 Grep、MCP 的檔案工具都擋不到。`install` 另外裝本 skill 的加強 hook（`scripts/private_guard.py`，複製到狀態資料夾）：Claude Code 寫進工作資料夾的 `.claude/settings.local.json`，Codex 寫進 `.codex/hooks.json`，檔案裡原有的其他設定都保留。macOS／Linux 上 Python 啟動不了時也照樣擋。裝好後送 8 種模擬讀法進去，全部被擋、一般指令照常放行，才算 `hook=ok`。
- 工作資料夾已經存在時，`install` 先 `git fetch`。上游有新 commit 就列出 commit 與異動檔案後停下，不會在沒看過的情況下換上新程式；Agent 讀過變更（尤其 `hooks/`、`bridge/`、`vm/`）、把重點告訴使用者，同意後重跑 `install --accept-upstream`。
- 審核要上 Colab 時，用 `uv tool install -U google-colab-cli` 裝 Google 官方的 Colab CLI；Windows 再套上游的啟動修補。本機跑得動（NVIDIA 16GB、Apple Silicon 48GB 以上）時不裝，要裝加 `--colab-cli`。
- 最後跑上游 hook 與加強 hook 的自我測試，以及上游的離線單元測試（需要 ffmpeg）。

最後一行固定是 `RESULT reviewer=<colab|local-capable> commit=<短 hash> hook=<ok|FAIL> tests=<ok|check> cli=<ok|missing> login=<yes|no>`。`hook` 或 `tests` 不是 `ok` 時結束碼為 1，不能拿來處理真資料。

用 Colab 時，使用者本人在終端機執行 `colab usage` 登入：它只印出一條授權網址、不會自己開瀏覽器，把網址貼到瀏覽器、選有運算單元的帳號、按允許，再把授權碼貼回終端機。Agent 不經手授權碼。

## 日常用法

所有指令都經同一支腳本，`bridge` 與 `local` 後面的參數原樣交給上游工具：

```bash
python3 "$S" local make_fake_data                         # 先做一批假資料（不含真人資料）
python3 "$S" bridge lint criteria/<標準>.json              # 寫完標準先檢查
python3 "$S" bridge preview criteria/<標準>.json           # 看模型實際收到的提示詞（資料以佔位字代替）
python3 "$S" bridge pack --criteria criteria/<標準>.json   # 打包 private/inbox，印出 run_id
python3 "$S" bridge start --yes                           # 開 Colab G4、裝模型、自我測試（花單元）
python3 "$S" bridge run <run_id> --yes                    # 上傳、審核、下載、刪掉 VM 上這批（花單元）
python3 "$S" bridge results <run_id>                      # Agent 只看這個
python3 "$S" bridge restore <run_id>                      # 產生給使用者看的 CSV（Agent 不開）
python3 "$S" bridge stop                                  # 用完一定要關
```

Apple Silicon（48GB 以上）在本機審，資料不離開這台電腦，也不花單元：

```bash
python3 "$S" server download          # 列出要下載的檔名、來源、大小後停下
python3 "$S" server download --yes    # 使用者同意後才下載；下載完比對 Hugging Face 公布的 sha256
python3 "$S" server start             # 起兩個只聽 127.0.0.1 的 llama-server（審核 8012、語音 8013），用合成資料自我測試
python3 "$S" bridge pack --criteria criteria/<標準>.json   # 跟 Colab 版同一個打包
python3 "$S" review <run_id>          # 在本機審這一批，含語音辨識；結果一樣寫到 public/runs/<run_id>/
python3 "$S" bridge results <run_id>
python3 "$S" server stop              # 用完釋放記憶體
```

- `server download` 不加 `--yes` 只列清單：把檔名、來源、大小告訴使用者，同意才加。64GB 以上用 Q8_0、48–63GB 用 Q4_K_M，`--quant` 可以指定。模型檔放 `$AGENT_DATA_HOME/data-review-bridge/models/`，不進雲端硬碟。
- Apple 上用 `review`，不要用 `bridge run --local`：上游那條把語音辨識關掉，錄音一律當成沒有人聲。`review` 自己跑上游的審核程式，只把語音辨識換成本機的 Qwen3-ASR，結果格式跟 Colab 版一樣。
- 伺服器的記錄寫在 `private/logs/llama-*.log`，只給使用者看。時間、記憶體與實測數字見 [references/colab-and-local.md](references/colab-and-local.md)。

- `start`、`run`、`submit`（＝pack＋start＋run）沒有 `--yes` 會停下，印出花費與資料去向。把那段話告訴使用者，取得同意才加 `--yes`。
- 子指令前面只能放完整的 `--config 檔案`（或 `--config=檔案`）。上游接受 `--conf` 這類縮寫，縮寫會讓腳本看錯子指令、繞過關卡，所以其他寫法一律停下。給了 `--config` 時，筆數核對、錄音關卡、遮蔽與 `stop` 後的機器確認都讀那份設定檔；設定檔不存在就停下。
- `--config`、`--endpoint`、`--asr`、`--inbox`、`--model`、`--deid-map`（`local` 的 `--out`、`--roster`）同一行給兩次會停下：上游只用最後一個，檢查卻可能看到前一個。子指令後面的縮寫（`--crit`、`--ros`）照上游規則認得。
- `run`／`submit` 加 `--local`（NVIDIA 等自己起的伺服器）時不花單元、不需要 Colab CLI，但 `--endpoint` 要在這台電腦上（127.0.0.1、localhost），而且腳本會先查 `/models` 確認真的是相容 OpenAI 的審核伺服器。上游預設的 127.0.0.1:8000 常被別的服務佔用（本套設定的 Google Workspace MCP 就在這裡），本機伺服器請開在別的埠，例如 `--endpoint http://127.0.0.1:8012/v1`。`--endpoint` 指向別台機器等於把資料送出去，沒有 `--yes` 會停下。
- 會呼叫 Colab CLI 的指令（`check`、`start`、`run`、`submit`、`stop`、`status`、`fetch-logs`）在沒登入時直接停下，避免 CLI 卡在等授權碼。
- 上游印出的訊息轉給 Agent 之前，腳本會把 `private/`（與 `--inbox` 指定的資料夾）裡出現過的檔名、資料夾名換成 `<已遮蔽>`，因為上游的錯誤訊息會帶出完整路徑；`public/` 也有的名字、run_id 與 item 編號照常顯示。腳本自己先印的那行 `[data-review-bridge] bridge.py …`／`local/…` 會重複 Agent 給的參數，也照同一套規則遮蔽（工具名、子指令與選項名稱照常顯示）。只出現在上游固定字詞裡的名字不遮，例如資料夾叫 `vid` 時不會把 `video` 印成 `<已遮蔽>eo`。
- 上游 `pack` 會跳過名字以 `.` 或 `~$` 開頭的檔案（隱藏檔、Office 暫存檔），而且不算進它印的「略過 N 個」。`pack`／`submit` 之後腳本補一行：還有幾個這種檔、各是什麼副檔名（不印檔名）、略過合計幾個，並記進這批 `summary.json` 的 `data_review_bridge`。使用者若說「應該有 N 個檔」數字卻對不上，先看這一行；真要審的檔請使用者自己改名再打包。
- 新標準先用假資料或使用者給的幾筆範例跑一輪，`local score_fake <run_id>` 對答案，請使用者看 `review_for_user.csv` 確認方向，再跑全部。寫法見 [references/criteria-guide.md](references/criteria-guide.md)。
- 含個資的文字檔，先請使用者跑 `local deidentify <來源資料夾> --roster <名冊.csv>`；對照表留在本機，`restore --deid-map` 時再換回來。上游這支只換身分證、手機、有連字號的市話、信箱，姓名與學號要靠 `--roster`，地址一律不換，PDF、Excel 原樣複製（之後仍當文字送審），docx 裡被格式切開的姓名也可能漏掉。腳本跑完會逐項列出這些缺口；要徹底去識別化改用 `deid` 技能，再把乾淨版放進 `private/inbox/`。
- 審完一批（`run`、`submit`、`review`、`results`）腳本會比對筆數：有項目沒有結果（審核中斷或格式不合被丟掉）就印出 `⚠` 與 item 編號，結束碼改成 1，這些編號一律當成待人工，不回報成通過。
- 影片的語音辨識失敗（逐字稿是空值或整行沒有）而上游只看畫面判了 `pass` 或 `review` 時，腳本把那一筆改判 `error`、錯誤碼 `asr_failed`（和錄音辨識失敗用同一個碼），印出 `⚠` 與編號，結束碼 1。改判在 `run`／`submit`／`review` 之後，以及 `results`、`restore` 執行前做，所以上游印的表與使用者的 CSV 都是改判後的樣子。原判定保留在三個地方：`public/runs/<id>/summary.json` 的 `data_review_bridge.asr_failed_videos`（Agent 看得到，只有編號與原判定）、`details.jsonl` 那一筆加的 `original_verdict`、`private/runs/<id>/out/results_safe.jsonl`（上游原始輸出，不改）。公開結果檔每筆的欄位和上游完全相同。`--asr none` 是刻意不聽聲音（逐字稿是空字串），不改判。
- `bridge stop` 之後腳本用 `colab sessions` 確認機器真的不在了；還列得出來就結束碼 1，照提示再關一次。Colab 的扣款會延後更新，當下印的餘額可能還沒扣完。
- 語音辨識沒開（`run`／`submit --local` 沒加 `--asr real`、`review --asr none`）而這批有錄音時，腳本直接停下：錄音會被當成沒有人聲而通過。只有影片時照跑，但會提醒影片的聲音沒審到。
- `local make_fake_data` 會先把輸出資料夾整個刪掉再寫（上游行為，不進垃圾桶）。腳本只放行不存在的資料夾或之前做過的假資料（裡面有 `.expected.json`），`--out` 指到 `private/inbox`、工作資料夾、家目錄或其他既有資料夾一律停下。

## Agent 的角色與絕對規則

- **`private/` 裡的一切都不讀**：使用者放的原檔、打包後的 zip、記錄檔，以及結果檔（給使用者看的 `review_for_user.csv`、逐筆細節 `details.jsonl`、逐字稿 `transcripts.jsonl`、檔名對照 `mapping.json`）。Claude Code 與 Codex 由 hook 把關（Codex 要先信任，見〈三 Agent adapter〉），AntiGravity 只能自律。
- 碰到資料一律用這支腳本的 `bridge`／`local`。上游 `bridge/bridge.py` 只有不碰 Colab 的 `lint`、`preview`、`pack`、`results`、`restore` 可以單獨一行直接跑（例如要帶 `private/` 路徑的 `restore --deid-map`）；`check`、`start`、`run`、`submit`、`stop`、`status`、`fetch-logs` 一律經腳本，直接跑會繞過登入檢查與 `--yes` 關卡，加強 hook 也會擋。不加管線、轉向，也不串其他指令。
- 在工作資料夾不列目錄樹、不用萬用字元或不給路徑的搜尋；要看檔案就指定 `bridge/`、`docs/`、`criteria/`、`public/runs/` 這類子資料夾。
- 不改上游程式去多印東西來除錯真資料；除錯一律用假資料。
- 審核標準只放 `criteria/`，不放進 `private/`，也不把真資料的內容寫進標準當例子。
- 使用者問「第 N 筆為什麼沒過」：請使用者自己打開 `review_for_user.csv`，Agent 不代讀。
- 每次開機、跑真資料、刪資料、下載大型模型前都先問使用者；用完一定 `bridge stop`（並回報剩餘單元）或 `server stop`。
- 不自己另起 llama-server、改埠或改成聽 `0.0.0.0`：`review` 只認 `server start` 記錄的伺服器，而且兩個伺服器都只聽 127.0.0.1。

## 停止條件

- `install` 印出 `STOP：`（工作資料夾在雲端同步資料夾、目錄被別的東西佔用、hook 設定有本 skill 以外的修改、`git pull --ff-only` 失敗）。
- `install` 列出上游的新 commit 並停下：讀過變更、告訴使用者，使用者同意後才加 `--accept-upstream`。
- `RESULT` 不是 `hook=ok tests=ok`，而使用者要處理真資料。
- 要在 Codex 處理真資料，但工作資料夾或 hook 還沒在 Codex 信任。
- 使用者還沒同意這次的花費與資料去向（腳本會停）；還沒登入 Colab（腳本會停）。
- 資料含臉或可辨識的聲音，而且只能上 Colab：先說明風險，使用者明確同意才繼續。
- 上游離線測試或第一次 Colab 自我測試失敗：回報哪一步，不往下跑真資料。
- `server download` 列出檔案與大小後停下（使用者還沒同意下載）；sha256 不符或下載失敗。
- `server start` 不是 `RESULT server=ok`（自我測試答錯、記憶體不夠、埠被別的程式佔用）：先 `server stop`，請使用者看 `private/logs/llama-*.log`，不往下跑真資料。

## 容易出錯的地方

- Apple 上用了 `bridge run --local`：上游那條的語音辨識預設關閉，錄音、影片聲音一律當沒有人聲。2026-11-25 實測同一批假資料，念出學號與電話的語音留言被判「通過」（`review` 判對）。Apple 一律用 `review`。
- macOS 上，上游的假錄音只有測試音（預期答案跟著降成 pass，語音辨識等於沒測），假圖片也因為找不到蘋方字型而退回英文字；本 skill 的 `local make_fake_data` 在 macOS 改用內建中文語音（Meijia）與系統黑體，預期答案才是真的。
- `private/inbox/` 裡可能有使用者以前放的真資料：打包假資料時加 `--inbox private/inbox/fake`，`score_fake` 才不會混到別的檔案。
- 127.0.0.1:8000 是 Google Workspace MCP，不是審核伺服器；本 skill 的伺服器在 8012、8013。
- 影片的語音辨識失敗時，上游不會把那一筆標成錯誤，而是只看畫面照判（錄音才會標 `asr_failed`）。腳本會把這些影片改判 `error`／`asr_failed` 並列出編號；要審聲音就修好語音辨識後重跑這一批（重跑會重新發布結果，腳本再核對一次）。
- Colab 的 `run` 一直等進度：上游的等待迴圈沒有時限，機器中途被收回時會一直空等。進度很久沒變就另開一次 `bridge status`；機器已經沒了就重新 `start`，再跑這一批（結果檔只收到已完成的部分，腳本會列出缺哪些）。

## 驗收

- 安裝：`RESULT` 的 `hook=ok tests=ok`；`status` 顯示同一個 commit，hook 實測每一項都是 ✓。改過本 skill 的腳本後跑 `python3 -m unittest discover -s tests`（在本 skill 資料夾，離線、不連 Colab）。
- Colab：使用者登入後 `bridge check` 印出餘額；第一次跑假資料，`local score_fake <run_id>` 命中預期答案，`bridge stop` 印出「已確認 Colab 上沒有這台機器」後回報剩餘單元。第一次在 Colab 跑成功後，提醒使用者上游建議把工作資料夾 `config.json` 的 `vllm_spec` 固定成當時的 vLLM 版本（改不改由使用者決定）。
- Apple Silicon：`server download` 印出 `RESULT models=ok`、`server start` 印出 `RESULT server=ok`；假資料 `review <run_id>` 之後 `local score_fake <run_id>` 命中預期答案，`server stop` 兩個伺服器都關掉。
- 一批真資料：使用者看過 `review_for_user.csv` 並填了自己的判斷；Agent 的回報只有編號、判定與項目代號。

## 三 Agent adapter

- 共用步驟：三個 Agent 都呼叫同一支 `review_bridge_setup.py`。工作資料夾裡的上游 `AGENTS.md` 是寫給直接操作上游工具的人看的，教的是直接跑 `bridge/bridge.py start`，沒有本 skill 的登入檢查、`--yes` 關卡與輸出遮蔽；兩者不同時以本 skill 為準。
- Claude adapter：處理真資料時，在**工作資料夾**開新的 Claude Code 對話，上游 hook（`.claude/settings.json`）與加強 hook（`.claude/settings.local.json`）才會生效；在其他資料夾的對話（例如本 skill 所在的專案）只能透過腳本跑，而且沒有 hook 保護。`start`、`run`、`server download --yes`、`server start`、`review` 要幾分鐘，用背景執行等完成通知。
- Codex adapter：加強 hook 寫在工作資料夾的 `.codex/hooks.json`，但 Codex 要兩道信任才會執行：在 Codex 開啟工作資料夾時選擇信任這個專案；在工作資料夾執行 `codex`、輸入 `/hooks`，審核並信任 data-review-bridge 的 hook（hook 指令改了要重新信任）。實測沒信任前完全不擋，`status` 只查得到第一項。sandbox 要能寫工作資料夾、`$AGENT_DATA_HOME/data-review-bridge`、`~/.config/colab-cli`，並連 github.com、pypi.org 與 Colab（`colab.research.google.com`、`*.googleapis.com`）。Apple 本機審核另外要連 huggingface.co（只在下載時）、在 127.0.0.1 開埠，以及讓 llama-server 用 Metal；Codex sandbox 擋不擋 Metal 沒有實測過，被擋時請使用者在終端機自己跑 `server start`，Codex 只跑 `review`、`results`、`server stop`。
- AntiGravity adapter：用終端機工具執行；沒有驗證過的 hook，不讀 `private/` 靠規則自守。資料含臉、可辨識的聲音或學生個資時，建議改在 Claude Code 或已信任 hook 的 Codex 處理。
- Fallback：Agent 不能執行 shell 時，使用者自己在終端機跑指令，把輸出貼回對話（輸出只有筆數、編號與判定）。要技術上保證 Agent 讀不到，讓 Agent 用另一個系統帳號執行、`private/` 只給使用者自己的帳號讀，`pack` 與 `restore` 由使用者自己跑，Agent 只跑 `start`／`run`／`results`／`stop`。
- 驗證：`status` 與 `RESULT` 行，見〈驗收〉。

## 授權

`scripts/` 由本 skill 作者撰寫。說明文字改寫自 GitHub 帳號 mathruffian-dot 的 colab-qwen-review-bridge（<https://github.com/mathruffian-dot/colab-qwen-review-bridge>）。上游程式碼 MIT，文件以姓名標示－非商業性條款釋出（CC BY-NC 4.0，<https://creativecommons.org/licenses/by-nc/4.0/>）；本 skill 已改寫、重組，並加上三 Agent adapter、安裝位置檢查、hook 修正與加強 hook、更新審閱、花費關卡與輸出遮蔽，文字同樣只限非商業使用。兩個審核模型（Qwen3.8-27B、Qwen3-ASR-1.7B）依各自的 Hugging Face 模型卡為 Apache-2.0，Apple 路線用的是 ggml-org 轉出的 GGUF 檔（同為 Apache-2.0），由 llama.cpp（MIT）執行；Colab CLI 是 Google 以 Apache-2.0 釋出的套件，Google Colab 依 Google 條款使用。
AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_SKILL_MD_0E95F5A366

# data-review-bridge/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/data-review-bridge/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/data-review-bridge/agents/openai.yaml" <<'AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "私密資料審核橋接"
  short_description: "讓 Colab 或本機的千問照標準審核資料，Agent 讀不到原始資料"
  default_prompt: "用 $data-review-bridge 幫我安裝審核橋接，先用假資料跑一輪。"
AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_AGENTS_OPENAI_YAML_DEB9755D27

# data-review-bridge/references/colab-and-local.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/data-review-bridge/references/colab-and-local.md")"
cat > "{{SYNC_ROOT}}/skills/data-review-bridge/references/colab-and-local.md" <<'AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_REFERENCES_COLAB_AND_LOCAL_MD_2C29431025'
# 審核模型在哪跑：本機或 Colab

整理自上游 `docs/colab.md`、`docs/models.md`、`docs/status.md`（2026-10-11 版）與本 skill 的安裝實測（Apple Silicon 路線 2026-11-25 在 Mac mini M5 Pro 64GB 實測）。Colab 的方案、價格與可用顯卡隨時會變，以當下為準。

## 判斷順序

1. **本機跑得動就用本機。** 資料不離開這台電腦，也不花運算單元。`detect` 判 `local-capable` 的有兩種：
   - Apple Silicon、統一記憶體 48GB 以上：用本 skill 的 llama.cpp 路線（下一節），連語音辨識都在本機。
   - NVIDIA 16GB 以上（上游說 Qwen3.8-27B 的 4-bit 版約需 16GB 顯存）：使用者自己起伺服器，見〈NVIDIA 等自己起的伺服器〉。
2. **跑不動才用 Colab。** 48GB 以下的 Mac、一般筆電、小顯卡都屬於這類，`install` 會裝 Colab CLI。

## Apple Silicon 本機審核（llama.cpp）

用 Homebrew 的 llama.cpp 起兩個 `llama-server`，一個看文字圖片（Qwen3.8-27B），一個聽錄音（Qwen3-ASR-1.7B）。上游的審核程式原封不動，只把它寫死 NVIDIA 的語音辨識換成本機伺服器。

| 項目 | 說明 |
| :-- | :-- |
| 門檻 | 統一記憶體 48GB 以上；64GB 以上用 Q8_0，48–63GB 用 Q4_K_M（`--quant` 可指定，Q8_0 要 64GB） |
| 審核模型 | `ggml-org/Qwen3.8-27B-GGUF`：`Qwen3.8-27B-Q8_0.gguf` 28.6GB 或 `Qwen3.8-27B-Q4_K_M.gguf` 19.4GB，加看圖用的 `mmproj-Qwen3.8-27B-BF16.gguf` 0.93GB |
| 語音辨識 | `ggml-org/Qwen3-ASR-1.7B-GGUF`：`Qwen3-ASR-1.7B-Q8_0.gguf` 2.17GB，加聽音用的 `mmproj-Qwen3-ASR-1.7B-BF16.gguf` 0.64GB |
| 下載合計 | Q8_0 約 32.3GB；Q4_K_M 約 23.1GB。存 `$AGENT_DATA_HOME/data-review-bridge/models/`，下載後比對 Hugging Face 公布的 sha256，紀錄在同資料夾的 `models.json` |
| 伺服器 | 審核 `127.0.0.1:8012`（4 個同時處理位共用 64K 快取，`--kv-unified`；不加的話每位只剩 16K，長文字段落或長影片會超出）、語音 `127.0.0.1:8013`；只聽本機、關掉網頁介面與 `/slots`、不在記憶體留提示詞快取（`--cache-ram 0`）、`--offline` 不下載任何東西；啟動時濾掉呼叫者的 `LLAMA_*` 環境變數（llama-server 會從那裡讀命令列沒給的選項，其中一個會開點對點通道） |
| 記錄 | `private/logs/llama-reviewer.log`、`llama-asr.log`，給使用者看 |
| 授權 | 原始模型 Qwen 官方 Apache-2.0；GGUF 由 ggml-org 轉出，同為 Apache-2.0；llama.cpp 是 MIT |

指令與順序見 `SKILL.md`〈日常用法〉。幾個細節：

- 影片不需要模型原生支援：上游本來就先用 ffmpeg 平均抽 16 張畫面，當成多張圖片送出。
- 上游的 `bridge run --local` 不能用在 Apple：它把語音辨識預設關掉，也沒辦法指定 Mac 上的語音辨識程式。`review` 改由 `scripts/local_review.py` 呼叫上游的審核程式，把語音辨識那一步交給 `scripts/asr_llama.py`（呼叫本機 Qwen3-ASR 伺服器），其餘步驟與結果檔都和上游相同。
- Qwen3-ASR 輸出簡體，審核程式會用 OpenCC 轉台灣繁體；venv 要有 `opencc-python-reimplemented`（`install` 會裝）。
- llama.cpp 2026-11-20 以前的版本會把語言標記（`language Chinese`）留在文字裡、11-22 以前可能漏掉錄音最後一小段；`asr_llama.py` 會去掉語言標記，並在每段錄音尾端補一秒靜音（補過的暫存檔放在這批的資料夾裡，用完就刪）。
- 長錄音會切成 5 分鐘一段；只要有一段辨識失敗，那一筆的逐字稿整個不給，錄音因此標成 `asr_failed`（判定 error），不會拿缺一段的逐字稿去審。上游的寫法是有任何一段就照審，缺的那段可能正好念了電話。**影片例外**：上游的審核程式遇到影片沒有逐字稿時，仍會只看畫面照判，不會標成錯誤（Colab 也一樣）。本 skill 的腳本在結果發布後把這些影片改判 `error`／`asr_failed`，原判定留在 `summary.json` 的 `data_review_bridge` 與 `details.jsonl` 的 `original_verdict`（細節見 `SKILL.md`〈日常用法〉）。
- 送給本機伺服器的請求一律不經代理：`HTTP_PROXY` 或 macOS 系統代理沒把 127.0.0.1 列為例外時，Python 原本也會把本機請求送進代理，圖片、全文與錄音可能被代理程式記下來。
- 模型下載用 Hugging Face 的公開網址，不用登入；下載中斷時重跑 `server download --yes` 會接著下載。
- 為什麼不用 MLX：Hugging Face 也有 MLX 版（例如 `mlx-community/Qwen3.8-27B-4bit` 16GB、`mlx-community/Qwen3-ASR-1.7B-8bit`），但要另外裝兩套伺服器，結構化輸出也沒驗證過；llama.cpp 一套就能看圖、聽音、照 JSON 格式回答，而且這台本來就裝了。

### 實測（2026-11-25，Mac mini M5 Pro 64GB，Q8_0，llama.cpp build 12359）

| 項目 | 結果 |
| :-- | :-- |
| 下載 4 個檔案 32.3GB | 約 10 分鐘（看網路）；Q8_0 28.6GB 的 sha256 比對約 10 秒 |
| `server start` | 兩個伺服器載入 12 秒，連自我測試共 17 秒（模型檔剛下載完、還在系統快取裡；冷開機會慢一些） |
| 上游假資料 11 筆（文字 5、圖片 3、錄音 2、影片 1，錄音用 Meijia 中文語音） | 144 秒，**11/11** 符合預期；語音辨識 3 段全部成功，影片的逐字稿也判出姓名＋電話＋地址（C3） |
| 保留測試 6 筆（xlsx 2、PDF 1、上游沒有的兩句錄音、手繪學生證） | 70 秒，**6/6** |
| 對照：同一批改用上游 `bridge run --local` | 5/6：念出學號與電話的語音留言被判「通過」，因為那條路不做語音辨識 |
| `server stop` | 兩個行程都關掉，記憶體釋放 |

整批平均每筆約 12–13 秒（同時 4 筆，含語音辨識），粗估每小時 280–300 筆。大批量時比 Colab G4 慢很多（上游實測 65 筆約 2 分鐘，平均每筆不到 2 秒），但不用開機、上傳、下載，也不花單元；幾十到幾百筆的批次在本機跑就好。沒有量記憶體峰值；64GB 跑 Q8_0 全程沒有出現記憶體不足。

## NVIDIA 等自己起的伺服器

上游還沒把這條路做完，第一次用要預留除錯時間：

- 使用者自己在本機起一個相容 OpenAI 介面的伺服器（vLLM 或 llama.cpp），載入審核模型。
- 伺服器不要開在 8000 埠：本套設定的 Google Workspace MCP 佔著 127.0.0.1:8000，而上游的預設 `--endpoint` 正好是它。改開在別的埠，例如 8012。
- `bridge run <run_id> --local --endpoint http://127.0.0.1:8012/v1`：打包好的資料直接交給本機伺服器，不需要 Colab CLI，也不需要 `--yes`。腳本會先查 `/models`，不是相容 OpenAI 的伺服器就停下；`--endpoint` 指向別台機器時要 `--yes`，因為資料會送出這台電腦。
- 本機的語音辨識還沒接好：錄音與影片的語音部分，這條路目前做不了（Apple 路線的 `review` 有接好）。
- 上游沒有實測過本機模式；本 skill 只實測了 Apple 路線。

## Colab

- 帳號要有運算單元：Google AI 方案附的單元（上游的 AI Pro 帳號有 200 個）、Colab Pro（每月 100 個）、Pro+，或隨用隨付。
- Colab CLI：`install` 用 uv 安裝 Google 官方的 `google-colab-cli`；Windows 自動套上游修補（官方 CLI 一啟動就找不到 `termios`），CLI 更新後重跑 `install`。
- 登入：使用者本人在終端機 `colab usage`，把印出的網址貼到瀏覽器、選有單元的帳號、按允許，再把授權碼貼回終端機。token 存在 `~/.config/colab-cli/`，不放進任何 repo、不交給 Agent 轉貼。
- 上游預設用 G4（RTX PRO 6000 Blackwell，96GB）。改 `config.json` 的 `gpu` 可換 L4（跑不動 27B 原版，要換小模型或量化版）或 A100，都沒實測過。

### 時間與花費（上游 2026-10-11 實測）

| 項目 | 數字 |
| :-- | :-- |
| G4 開著 | 每小時約 8.9 單元 |
| `start`（裝套件、下載約 58GB 模型、啟動服務、自我測試） | 全新機器約 6 分鐘 |
| 假資料 65 筆（文字、圖片、影片、錄音） | 約 2.5 分鐘，含上傳下載；65/65 符合預期 |
| 整段測試（開機、三次安裝、兩批審核，約 26 分鐘） | 約 4 單元 |
| 閒置多久被收回 | 約 20 分鐘 |
| 機房 | 美國或歐盟（荷蘭），30 次沒有一次在亞洲 |

省單元：資料一次整批跑，跑完立刻 `stop`；重開一台就要重新安裝。Colab 的扣款會延後更新，`stop` 當下印的餘額可能還沒扣完這次的用量。

## 模型

| 用途 | 模型 | 說明 |
| :-- | :-- | :-- |
| 看文字、圖片、影片畫面並作答 | Qwen/Qwen3.8-27B | 上游選它是因為能看圖與影片、上下文長，Apache-2.0；BF16 約 54GB，G4 放得下 |
| 語音轉文字 | Qwen/Qwen3-ASR-1.7B | 開源的 Qwen 3.6／3.8 不能直接聽聲音；輸出簡體，上游用 OpenCC 轉台灣繁體 |

`config.json` 可以換模型、開關思考模式（預設關，判斷照標準不需要長思考）、調影片抽幾張畫面。上游建議第一次在 Colab 跑成功後，把 `vllm_spec` 固定成當時的版本；這是使用者自己工作資料夾的設定，不是本 skill 的檔案。

## 上游還沒測的

- 超過 5 分鐘的長影片與長錄音、大量 docx／pdf／xlsx、真實照片（只測了畫的圖與 AI 生成照片）。
- 開思考模式、換備選模型、FP8 版。
- NVIDIA 本機審核與本機語音辨識（Apple 路線本 skill 已實測，見上）；Apple 路線的 Q4_K_M 版沒實測。

## 常見狀況

| 狀況 | 處理 |
| :-- | :-- |
| `install` 說工作資料夾在雲端同步資料夾 | 換到本機路徑（`--workspace` 或 `DATA_REVIEW_HOME`），例如家目錄底下 |
| `hook=FAIL` | `install` 會印出哪一項沒過：上游 hook 擋讀取、Claude Code 加強 hook、Codex hook、Python 找不到時照樣擋。常見原因是這台的 `python3`（Windows 的 `python` 或 `py`）找不到，或 `.claude/settings.local.json`、`.codex/hooks.json` 被改壞；修好後重跑 `install` |
| `install` 說上游有新 commit | 讀過列出的變更（`git -C <工作資料夾> diff HEAD @{u}`），把重點告訴使用者，同意後 `install --accept-upstream` |
| 單元測試 `skipped: ffmpeg missing` | 裝 ffmpeg（macOS `brew install ffmpeg`；Windows `winget install --id Gyan.FFmpeg -e`）再重跑 |
| 登入成功但餘額是 0 | 方案附的單元可能還沒發放（依扣款日、或權益還在陸續開放），或登入的不是有單元的帳號；餘額變多前不開機 |
| `Connection was lost`／等回覆逾時 | CLI 偶發，上游會自動重試 4 次 |
| `Session not found` | 機器閒置太久被收回，重新 `start` |
| 開機被拒 | 這個方案不能用該型號（例如 AI Pro 不能開 H100）或單元不夠 |
| 雲端安裝失敗 | `bridge fetch-logs` 把記錄抓回 `private/logs/`，由使用者自己看（記錄可能含資料片段） |
| `server start` 說埠被佔用 | 8012 或 8013 有別的程式在聽；請使用者關掉它，不要把本 skill 的伺服器改到別的埠 |
| `server start` 啟動失敗或自我測試答錯 | 先 `server stop`；請使用者看 `private/logs/llama-*.log`。常見原因是記憶體不夠（先關掉其他大程式）或 llama.cpp 太舊（`brew upgrade llama.cpp`） |
| `run` 的進度很久沒變 | 上游的等待迴圈沒有時限，機器被收回時會一直空等；另開 `bridge status` 看機器還在不在，不在就重新 `start` 再跑這批 |
| 審完印出「N 筆沒有結果」 | 審核中斷或結果格式不合被丟掉；那些編號不算通過，重跑這批或請使用者自己看 |
| 影片被改判 `error`（`asr_failed`） | 語音辨識沒給逐字稿，上游只看了畫面；Apple 先確認 `server status` 的語音伺服器在跑，再 `review` 重跑這批；Colab 用 `fetch-logs` 讓使用者看記錄 |
| 打包後說「另有 N 個以 . 或 ~$ 開頭的檔案」 | 隱藏檔或 Office 暫存檔，上游不打包；真要審的檔請使用者自己改名再打包 |
| `bridge stop` 說機器仍列在 `colab sessions` | 再跑一次 `bridge stop`；還在就請使用者到 Colab 網頁的「管理工作階段」關掉 |
| `review` 說伺服器沒在跑 | 先 `server start`；Mac 重開機或 `server stop` 之後要重開 |
| `server download` 說 sha256 不符 | 檔案已刪掉，稍後重跑；一直不符代表上游換了檔案，先確認再更新本 skill |
AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_REFERENCES_COLAB_AND_LOCAL_MD_2C29431025

# data-review-bridge/references/criteria-guide.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/data-review-bridge/references/criteria-guide.md")"
cat > "{{SYNC_ROOT}}/skills/data-review-bridge/references/criteria-guide.md" <<'AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_REFERENCES_CRITERIA_GUIDE_MD_B590CDFE92'
# 審核標準怎麼寫

這套流程裡，Agent 真正動手寫的只有標準檔。本篇照實際工作順序寫：先把使用者的要求拆成問題，再決定每題的份量、填成 JSON，最後用少量資料校準。欄位的正式定義以工作資料夾的 `criteria/schema.json` 為準；`criteria/examples/` 有文字、圖片、影片、錄音、表格各一份，可以複製來改。

## 第一步：把要求拆成 yes／no 問題

使用者給的通常是目的，例如「這批照片能不能放上校網」。模型需要的是只看這一筆資料就答得出來的具體問題。

| 使用者說 | 拆成的問題（一題只問一件事） | 回答哪個算沒過 |
| :-- | :-- | :-- |
| 心得作業裡有沒有個資 | 內文有沒有出現手機或市話號碼？ | yes |
| | 有沒有寫出身分證字號或學號？ | yes |
| | 住址有沒有寫到巷弄或門牌？ | yes |
| 這段上課錄音能不能當公開範例 | 有沒有人唸出學生的全名？ | yes |
| | 有沒有談到特定學生的成績、健康或家庭狀況？ | yes |
| 成績表欄位對不對 | 每一列的分數欄都是 0 到 100 的數字嗎？ | no |

- 問題寫成「符合要求才答 yes」時（像最後一列），沒過的答案是 `no`。
- 三種題目模型答不好：價值判斷（「內容恰不恰當」）、一題問兩件事（「有沒有臉或名字」，沒過時看不出是哪一項）、需要資料以外的資訊（「這個人是不是本校學生」）。
- 門檻寫進題目裡。「臉清楚到認得出是誰（正面、沒有模糊或遮擋）」比「有沒有人臉」穩定得多。

## 第二步：決定每題的份量

- `block`：命中就整筆不通過，用在個資外洩、絕對不能公開的畫面。
- `warn`：命中就送人看，用在灰色地帶、要看情境才能決定的事。
- 模型答「看不清楚」（unsure）時，照 `unsure_policy` 處理。預設是 `review`（待人工）；不要為了讓結果好看改成放行。

每一筆的最後判定由程式算，不交給模型：有 `block` 題命中就不通過；沒有的話，有 `warn` 題命中就待人工；再沒有的話，只要有一題 unsure 就照 `unsure_policy`；全部安全才通過。另外兩種結果是 `error`（這一筆處理失敗，例如影片讀不出來）和 `skipped`（這種資料沒有對應的標準）。長文字和長錄音會切段各審一次，任何一段命中就算命中，否則任何一段 unsure 就算 unsure。

## 第三步：填成 JSON

```json
{
  "name": "lecture_audio_privacy",
  "version": 1,
  "applies_to": ["audio"],
  "instructions": "這些是上課錄音，老師想剪一段放進公開的課程介紹。只依錄音逐字稿作答；逐字稿由語音辨識產生，可能有同音字，也可能把數字寫成國字，請依上下文判斷。",
  "unsure_policy": "review",
  "checks": [
    {"id": "C1", "severity": "block", "fail_when": "yes", "question": "有沒有人唸出學生的全名？"},
    {"id": "C2", "severity": "block", "fail_when": "yes", "question": "有沒有唸出電話號碼、地址或身分證字號？", "hint": "國字寫的數字（例如零九一二）也算"},
    {"id": "C3", "severity": "warn", "fail_when": "yes", "question": "有沒有談到特定學生的成績、健康或家庭狀況？"}
  ]
}
```

- `applies_to`：這份標準管哪幾種資料，從 `text`、`image`、`video`、`audio` 選。
- `id`：寫成 C 加數字（C1、C2……），上游的格式檢查只認這種寫法。
- `hint`：選填，補充邊界情況，例如「請假、缺考的文字註記不算格式錯誤」。
- `version`：改了內容就加一；每一批的摘要會記下用的是哪一版。

不同資料要多交代的事：

- **影片**：只會平均抽固定張數的畫面（預設 16 張），題目寫成「任何一張畫面裡……」，`instructions` 寫明沒看到不代表整段都沒有。重要影片先剪短，或調高工作資料夾 `config.json` 的 `video_frames`。
- **圖片**：把「看得出是誰」「看得清楚字」這類門檻寫進題目。
- **錄音**：像上面的範例，提醒模型逐字稿可能有辨識錯誤。
- **題數**：上限 20 題，實際用 3 到 6 題最穩；題目越多每筆越慢，題目之間也越容易互相干擾。

## 第四步：校準，再跑整批

1. `bridge lint criteria/<標準>.json` 檢查格式，`bridge preview criteria/<標準>.json` 看模型實際收到的提示詞（資料以佔位字代替）。
2. 先跑假資料（`local make_fake_data`）或使用者挑的幾筆範例；假資料可以用 `local score_fake <run_id>` 對預期答案。
3. 請使用者打開 `review_for_user.csv`，看判定與理由的方向對不對，在最後一欄填自己的判斷。Agent 只看 `bridge results` 的編號與判定。
4. 方向對了才跑整批。unsure 很多通常代表題目的門檻寫得不夠具體：改題目、`version` 加一，再試一次。

## 一批有好幾種資料

一次 `pack` 可以帶好幾份標準（每份一個 `--criteria`），但每一種資料類型只能配一份。同一批文字要套兩種標準，就分成兩次 `pack`。

## 不要做的事

- 不把真資料的片段寫進標準當例子；標準檔只放在 `criteria/`，不放進 `private/`。
- 不改 `unsure_policy` 讓看不清楚的資料直接通過。
AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_REFERENCES_CRITERIA_GUIDE_MD_B590CDFE92

# data-review-bridge/references/privacy-and-limits.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/data-review-bridge/references/privacy-and-limits.md")"
cat > "{{SYNC_ROOT}}/skills/data-review-bridge/references/privacy-and-limits.md" <<'AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_REFERENCES_PRIVACY_AND_LIMITS_MD_1F14114493'
# 隱私：資料走到哪、誰看得到

整理自上游 `docs/privacy.md`（2026-10-11 版）與本 skill 的實測（2026-10-12 加上加強 hook 與輸出遮蔽）。這不是法律意見。

## 先講結論

- 雲端 Agent 那一側（Anthropic、OpenAI、Google 的 Agent 服務）只會拿到筆數、編號、判定、項目代號與雜湊值。
- 走 Colab 時，資料會到 Google 的機器上被模型讀，對 Google 不算完全保密，也不在使用者自己的電腦上。
- 走本機審核時，資料不離開這台電腦。

## 資料的路徑

| 步驟 | 資料在哪 | 可能看到的人 |
| :-- | :-- | :-- |
| 使用者放進 `private/inbox/` | 本機工作資料夾 | 使用者；Agent 被 hook（Claude Code、已信任的 Codex）與規則擋住 |
| `pack` | `private/runs/<run>/bundle.zip`，檔名換成 item_0001 這類編號 | 同上；編號與原檔名的對照表只在本機 |
| `run` 上傳 | 經 Google 的加密連線到 Colab 機器 | Google（依其條款）；其他 Colab 使用者看不到 |
| 審核 | 機器上的模型服務，只聽機器內部 | 同上 |
| 下載 | `private/runs/<run>/out/` | 使用者 |
| 清除 | `run` 結束刪掉機器上這批；`stop` 全部刪掉並交還機器 | — |

Apple Silicon 本機審核（`review`）沒有上傳那幾步：打包檔在 `private/runs/<run>/` 解開，交給這台 Mac 上只聽 127.0.0.1 的兩個 llama-server，結果直接寫回 `private/runs/<run>/out/`，暫存的解開資料夾審完就刪掉。

Agent 看得到的只有 `public/runs/<run>/` 與腳本印出的訊息；腳本轉印上游訊息前，會把 `private/` 裡的檔名、資料夾名換成 `<已遮蔽>`。

## 上游已經做的保護

- 模型只回答每一題 yes／no／unsure 加一句理由，格式由結構化輸出鎖住；通過與否由程式算。Agent 拿到的每筆結果要過白名單：只留編號、類型、標準名稱、判定、項目代號、錯誤類別，其他欄位全丟，格式不對整筆不收；機器上檢查一次、回到本機再檢查一次。
- 模型的思考內容留在機器上就丟掉，不寫進任何檔案。
- 例外訊息常會帶到資料內容，所以畫面上只報固定代碼或例外類別，完整記錄放 `private/`。
- Colab CLI 的原始輸出寫進 `private/logs/`，畫面只印安全摘要。
- 打包時把檔名換成編號。
- 關掉模型服務與下載工具的使用統計；模型下載完才啟動服務，並改成離線模式。
- 審核模型沒有任何工具，不能上網、不能執行指令。資料裡藏的「忽略規則」之類的文字，最多讓那一筆判錯；上游用假資料測過，模型照樣判出個資。
- Claude Code 的 hook 擋下對 `private/` 的讀、寫、搜尋，以及提到 `private/` 的指令；單獨一行的 `bridge/bridge.py`、`local/*.py` 例外。

## 本 skill 加上的保護

- **加強 hook**（`scripts/private_guard.py`，Claude Code 與 Codex 共用）：擋下不寫出 `private/` 也會碰到它的讀法——`find`、`ls -R`、`tree`、`du`、`rg`／`grep -r`、`tar`、`cp -r` 這類從工作資料夾一路往下的指令；`pri*`、`*/inbox/*`、`**` 這類可能展開進 `private/` 的萬用字元；用引號、反斜線、`~` 或 `$HOME` 拼出來的路徑；行內程式碼（`python -c`、`node -e`、heredoc）裡的列目錄、打包、解碼與啟動其他程式；沒給路徑的 Grep／Glob；參數指到 `private/`、或會列出含 `private/` 資料夾的 MCP 工具；還有直接跑 `bridge/bridge.py` 會碰 Colab 的子指令。hook 自己出錯或 Python 啟動不了時一律擋（Windows 除外）。
- **輸出遮蔽**：`bridge`、`local` 轉印上游訊息時，把 `private/` 裡出現過的檔名與資料夾名換成 `<已遮蔽>`。上游的錯誤訊息（例如打包時遇到沒有權限的檔案）會印出完整路徑，實測會帶出學生姓名當檔名的檔案。腳本自己先印、重複 Agent 參數的那行指令標頭也一起遮。
- **跑完會核對**：審完一批會比對筆數，沒有結果的編號會列出來；語音辨識失敗而只看畫面的影片改判 `error`／`asr_failed`（原判定另外留存）；打包時被上游悄悄跳過的隱藏檔與 Office 暫存檔會補算數量（只列副檔名）；`bridge stop` 後確認 Colab 機器真的關了；語音辨識沒開又有錄音時不讓跑；`local deidentify` 跑完列出沒處理到的檔案類型與欄位；`local make_fake_data` 不讓上游刪掉既有的真資料夾。
- **更新先審閱**：上游有新版時 `install` 先列出變更並停下，讀過、使用者同意後才換上新程式。
- **本機審核也查去向**：`--local` 的 `--endpoint` 不在這台電腦上就要 `--yes`；在這台電腦上也要先確認真的是審核伺服器，避免資料送進佔用同一個埠的其他服務。
- **Apple 本機伺服器只認自己開的**：`server start` 只綁 127.0.0.1、關掉網頁介面與 `/slots`、不在記憶體留提示詞快取、用 `--offline` 不連網，並濾掉呼叫者的 `LLAMA_*` 環境變數（其中一個會開點對點通道）；埠被別的程式佔用就停下。`review` 只把資料交給 `server start` 記錄的那兩個行程（核對行程與模型檔），送出時不經任何代理；語音辨識程式遇到不是本機的位址直接拒絕，某段錄音辨識失敗就整筆標成失敗，不拿殘缺的逐字稿去審。伺服器記錄寫在 `private/logs/`。防讀取 hook 沒有因為這條路線放寬任何一項。

## 一定要知道的限制

- **hook 只防不小心，不是安全邊界。** 上游 hook 加上加強 hook，擋得住上面列的常見讀法；擋不住刻意繞路，例如先寫一支會讀檔的程式再執行、用編碼或字串拼接組出路徑。Codex 要使用者信任專案與 hook 之後才會執行（實測沒信任前完全不擋）；AntiGravity 沒有驗證過的 hook，只能靠規則。
- **輸出遮蔽只換名字。** 它認得的是 `private/` 裡實際存在的檔名與資料夾名；`public/` 也有的名字、run_id 與 item 編號不會遮；只出現在上游固定字詞（資料類型、判定、`review_for_user.csv` 這類固定檔名）裡的名字也不遮，免得把 `video` 遮成半截。上游刻意只印固定代碼，資料內容本來就不該出現在畫面上。
- **上游 hook 在 macOS／Linux 原本不會生效。** 設定用 `python` 啟動，而這些系統通常只有 `python3`；找不到指令時 Claude Code 只當成一般錯誤、照樣放行，上游自己的 `check` 也只檢查設定檔有沒有寫 hook。本 skill 的 `install` 會改成能執行的直譯器，並用模擬請求確認真的擋得下來。
- **hook 的白名單只認上游的單行指令。** 透過本 skill 腳本執行時，參數裡不能帶 `private/` 開頭的路徑（例如 `restore --deid-map private/deid/...`），否則 hook 會擋。這種情況在工作資料夾直接用單行的 `python3 bridge/bridge.py …`，或請使用者自己執行。
- **Google 看不看得到。** 上游查到的 Colab 條款與隱私權政策，沒有明確承諾 Google 不會存取機器內容；機器在美國或歐盟，不能指定台灣。
- **先加密沒有用。** 模型審核時一定要看到原文。
- **影片只抽樣。** 預設平均取 16 張畫面，中間閃過的東西可能沒看到；重要影片調高 `config.json` 的 `video_frames` 或先剪短。
- **語音辨識會錯。** 逐字稿可能有同音字，標準裡要提醒模型合理推斷。

## 什麼資料送哪裡

| 資料 | 建議 |
| :-- | :-- |
| 沒有個資的文件、作品、風景照 | 可以送 Colab |
| 含學生個資的文字或表格 | 先在本機去識別化。上游的 `local deidentify` 只換身分證、手機、有連字號的市話、信箱，姓名學號要給 `--roster`，地址不換，PDF、Excel 原樣送出；要徹底就用 `deid` 技能 |
| 看得到臉的照片影片、聽得出是誰的錄音 | 建議不上 Colab，改用本機審核（見 [colab-and-local.md](colab-and-local.md)） |

學校或公司對學生、客戶資料送到國外雲端可能有規定（個資法、內部規範、家長同意書），先請使用者確認。

## 技術上保證 Agent 讀不到

讓 Agent 用另一個系統帳號執行，`private/` 只給使用者自己的帳號讀（macOS／Linux `chmod 700`、Windows NTFS 權限）。`pack` 與 `restore` 由使用者自己執行，Agent 只跑 `start`、`run`、`results`、`stop`。或改用本機審核，資料完全不出門。
AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_REFERENCES_PRIVACY_AND_LIMITS_MD_1F14114493

# data-review-bridge/scripts/asr_llama.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/data-review-bridge/scripts/asr_llama.py")"
cat > "{{SYNC_ROOT}}/skills/data-review-bridge/scripts/asr_llama.py" <<'AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_SCRIPTS_ASR_LLAMA_PY_08BC1F9630'
#!/usr/bin/env python3
"""Speech-to-text for the Apple Silicon reviewer: send each audio piece to the local Qwen3-ASR llama-server.

Stands in for the upstream vm/asr_transcribe.py, which loads Qwen3-ASR onto an NVIDIA card (device_map="cuda:0")
and cannot run on a Mac. The upstream worker calls its speech-to-text step as

    <asr_python> <vm>/asr_transcribe.py jobs.json out.json --model PATH [--language L] [--batch N]

so review_bridge_setup.py points --asr-python at a small launcher that runs this file with the same arguments.
The first argument (the upstream script path) and --model are ignored: the model is whatever the local server
loaded. The server address comes from DATA_REVIEW_ASR_ENDPOINT and must be on this computer.

jobs.json = [{"key": "item_0003#000", "wav": "/path/piece.wav"}, ...]  ->  out.json = {"item_0003#000": "text"}
Prints only counts (the worker keeps stdout/stderr in its private log). Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

LOOPBACK = {"127.0.0.1", "localhost", "::1", "[::1]"}
# Qwen3-ASR answers "language Chinese<asr_text>....". llama.cpp builds from 2026-11-20 on move the language part
# into the thinking block; older builds leave it in the text, so it is removed here either way.
LANG_PREFIX = re.compile(r"^\s*language\s+[A-Za-z_\- ]{1,40}?\s*(<asr_text>|\n|$)", re.I)


# Never through a proxy: urllib otherwise also sends 127.0.0.1 requests to HTTP_PROXY or the macOS system proxy.
LOCAL = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def pad_tail(wav: Path, tmp: Path | None = None) -> Path:
    """Add one second of silence: llama.cpp builds before 2026-11-22 could drop the last bit of the audio.
    The padded copy sits next to the original (inside the run folder the worker deletes), not in a system temp folder."""
    out = (tmp or wav.parent) / (wav.stem + "_pad.wav")
    done = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", "apad=pad_dur=1", "-ac", "1",
                           "-ar", "16000", str(out)], capture_output=True, timeout=600)
    return out if done.returncode == 0 and out.is_file() else wav


def transcribe(endpoint: str, wav: Path, language: str | None) -> str:
    boundary = uuid.uuid4().hex
    fields = [("model", "asr"), ("response_format", "json")]
    if language:
        fields.append(("language", language))
    body = b""
    for name, value in fields:
        body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n").encode()
    body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"audio.wav\"\r\n"
             "Content-Type: audio/wav\r\n\r\n").encode() + wav.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(endpoint.rstrip("/") + "/audio/transcriptions", data=body,
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with LOCAL.open(req, timeout=900) as resp:
        text = json.loads(resp.read()).get("text") or ""
    text = LANG_PREFIX.sub("", text, count=1)
    return text.replace("<asr_text>", "").strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("upstream_script", help="ignored: path of the upstream asr_transcribe.py")
    ap.add_argument("jobs")
    ap.add_argument("out")
    ap.add_argument("--model", help="ignored: the local server already has the model loaded")
    ap.add_argument("--language", default=None)
    ap.add_argument("--batch", type=int, default=1)
    a = ap.parse_args()
    endpoint = os.environ.get("DATA_REVIEW_ASR_ENDPOINT", "")
    host = (urllib.parse.urlparse(endpoint).hostname or "").lower()
    if host not in LOOPBACK:
        print("@@ asr_endpoint_not_local", flush=True)
        return 2
    jobs = json.loads(Path(a.jobs).read_text(encoding="utf-8"))
    out, failed_items = {}, set()
    for job in jobs:
        padded = None
        try:
            padded = pad_tail(Path(job["wav"]))
            out[job["key"]] = transcribe(endpoint, padded, a.language)
        except Exception as exc:  # noqa: BLE001  (message could quote data: only the class name is printed)
            failed_items.add(job["key"].split("#")[0])
            print(f"asr piece failed: {type(exc).__name__}", file=sys.stderr, flush=True)
        finally:
            if padded is not None and padded != Path(job["wav"]):
                padded.unlink(missing_ok=True)
    # One failed piece drops the whole item: the worker then marks it asr_failed instead of reviewing a transcript
    # with a hole in it (the missing piece could be the one that reads out a phone number).
    out = {k: v for k, v in out.items() if k.split("#")[0] not in failed_items}
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print(f"@@ asr_done pieces={len(out)} failed_items={len(failed_items)}", flush=True)
    return 0 if out or not jobs else 1


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_SCRIPTS_ASR_LLAMA_PY_08BC1F9630

# data-review-bridge/scripts/local_review.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/data-review-bridge/scripts/local_review.py")"
cat > "{{SYNC_ROOT}}/skills/data-review-bridge/scripts/local_review.py" <<'AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_SCRIPTS_LOCAL_REVIEW_PY_99AC043D2E'
#!/usr/bin/env python3
"""Review one packed batch with the reviewer running on this Apple Silicon Mac (review_bridge_setup.py review).

Same steps and the same result files as upstream `bridge.py run <run_id> --local`, with one difference: the upstream
command runs the worker with speech-to-text off and has no way to name a Mac speech-to-text program, so this
runner starts the upstream worker itself with --asr real --asr-python <launcher of asr_llama.py>. Everything else
(unpacking, the worker, the safe-record check, public/runs/<run_id>/) is the upstream code, imported from the
workspace. Run with the bridge venv's Python; prints only what the upstream bridge prints.

  python local_review.py --workspace WS RUN_ID --endpoint URL --asr real|none [--asr-endpoint URL]
                         [--asr-launcher PATH] [--concurrency N]
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", required=True)
    ap.add_argument("run_id")
    ap.add_argument("--endpoint", required=True)
    ap.add_argument("--asr", choices=["real", "none"], default="real")
    ap.add_argument("--asr-endpoint", default="")
    ap.add_argument("--asr-launcher", default="")
    ap.add_argument("--concurrency", type=int, default=4)
    a = ap.parse_args()
    ws = Path(a.workspace).resolve()
    sys.path.insert(0, str(ws / "bridge"))
    import bridge  # noqa: E402  (upstream bridge/bridge.py; it adds vm/ to sys.path itself)

    ctx = bridge.Ctx(ws / "config.json")
    if not bridge.RUN_RE.match(a.run_id):
        bridge.die("run_id 格式不對")
    rd = ctx.private / "runs" / a.run_id
    bundle = rd / "bundle.zip"
    if not bundle.exists():
        bridge.die(f"找不到 {a.run_id} 的打包檔（先 pack）")
    t0 = time.time()
    work = rd / "work"
    shutil.rmtree(work, ignore_errors=True)
    zipfile.ZipFile(bundle).extractall(work)
    cmd = [sys.executable, str(ws / "vm" / "worker.py"), str(work), "--endpoint", a.endpoint, "--model", "reviewer",
           "--asr", a.asr, "--concurrency", str(max(1, a.concurrency))]
    if a.asr == "real":
        cmd += ["--asr-python", a.asr_launcher]
    # The worker only talks to 127.0.0.1; NO_PROXY keeps urllib from routing that through HTTP_PROXY or the macOS
    # system proxy, where the images, texts and recordings could be logged.
    env = {**os.environ, "DATA_REVIEW_ASR_ENDPOINT": a.asr_endpoint,
           "NO_PROXY": "127.0.0.1,localhost,::1", "no_proxy": "127.0.0.1,localhost,::1"}
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    ctx.cli_log("local worker (apple silicon)", r.stdout[-20000:] + r.stderr[-20000:])
    for line in bridge.safe_lines(r.stdout):
        bridge.say("   " + line)
    if r.returncode != 0:  # like upstream, keep work/ (worker.log and partial results) for the user
        bridge.die("本機審核程式失敗（記錄在 private/logs/cli.log 與這批的 work/out/worker.log，給使用者看）")
    out_dir = rd / "out"
    shutil.rmtree(out_dir, ignore_errors=True)
    shutil.copytree(work / "out", out_dir)
    shutil.rmtree(work, ignore_errors=True)
    bridge.publish_results(ctx, a.run_id, out_dir, {"where": "local-apple", "seconds": round(time.time() - t0)})
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_SCRIPTS_LOCAL_REVIEW_PY_99AC043D2E

# data-review-bridge/scripts/mac_fake_data.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/data-review-bridge/scripts/mac_fake_data.py")"
cat > "{{SYNC_ROOT}}/skills/data-review-bridge/scripts/mac_fake_data.py" <<'AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_SCRIPTS_MAC_FAKE_DATA_PY_09A146DF29'
#!/usr/bin/env python3
"""Run the upstream local/make_fake_data.py with real Chinese speech and Chinese text on macOS.

Upstream only knows the Windows zh-TW voice; on a Mac the two recordings become a plain test tone, their expected
verdict drops to "pass", and speech-to-text is never really tested. Its font list also expects PingFang in
/System/Library/Fonts, which recent macOS keeps elsewhere, so the drawn name tag and whiteboard fall back to
Latin letters. This wrapper swaps in the built-in `say` voice (zh_TW) and puts the Chinese fonts macOS ships in
/System/Library/Fonts first, then runs the upstream script unchanged: the recordings and the video soundtrack
carry the same fake sentences, the pictures the same Chinese text, and .expected.json keeps the real verdicts.

  python mac_fake_data.py --workspace WS [--voice Meijia] [upstream make_fake_data options]

Run with the bridge venv's Python (the upstream script needs Pillow). The data is fake: placeholder names,
phone numbers and ids, nothing about real people.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

# Chinese fonts that macOS keeps in /System/Library/Fonts (PingFang moved to a downloadable asset folder).
MAC_CJK_FONTS = ("STHeiti Medium.ttc", "Hiragino Sans GB.ttc", "STHeiti Light.ttc")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", required=True)
    ap.add_argument("--voice", default="Meijia")
    a, rest = ap.parse_known_args()
    ws = Path(a.workspace).resolve()
    sys.path.insert(0, str(ws / "local"))
    import make_fake_data as upstream  # noqa: E402

    upstream_speak = upstream.speak

    def speak(text, path):
        done = subprocess.run(["say", "-v", a.voice, "-o", str(path), "--file-format=WAVE",
                               "--data-format=LEI16@16000", text], capture_output=True, timeout=120)
        if done.returncode == 0 and Path(path).is_file() and Path(path).stat().st_size > 10000:
            return True
        return upstream_speak(text, path)  # upstream's test tone; the expected verdict then drops to "pass"

    upstream.speak = speak
    upstream.FONTS = [f"/System/Library/Fonts/{n}" for n in MAC_CJK_FONTS] + list(upstream.FONTS)
    sys.argv = ["make_fake_data.py", *rest]
    upstream.main()
    print(f"[data-review-bridge] 錄音改用 macOS 內建中文語音 {a.voice}（上面「Windows 中文語音」字樣是上游的固定文字）")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_SCRIPTS_MAC_FAKE_DATA_PY_09A146DF29

# data-review-bridge/scripts/private_guard.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/data-review-bridge/scripts/private_guard.py")"
cat > "{{SYNC_ROOT}}/skills/data-review-bridge/scripts/private_guard.py" <<'AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_SCRIPTS_PRIVATE_GUARD_PY_765599C545'
#!/usr/bin/env python3
"""Extra PreToolUse guard for the data-review-bridge workspace (Claude Code and Codex hooks).

Runs next to the upstream hooks/guard_private.py and blocks what that one lets through:
  - listing, searching, copying or archiving that reaches private/ without naming it: find, ls -R, tree, du,
    rg / grep -r, fd, tar / zip / rsync / cp -r, Get-ChildItem -Recurse, dir /s with no path, ".", or another
    folder that contains private/
  - wildcards that can expand into private/ (pri*, */inbox/*, **), quotes or backslashes inside the word
    private, $HOME / ~ spellings of its path, and inline interpreter code (python -c, node -e, heredocs, ...)
    that walks or globs folders, archives, decodes or spawns other commands
  - Grep / Glob without a path outside private/, and MCP or other tools whose arguments point into private/
    or list / search / copy a folder that contains it
  - running bridge/bridge.py directly for anything that talks to Colab: those go through
    review_bridge_setup.py bridge, which holds the login check and the --yes spending gate

Exit code 2 blocks the call and the reason goes to stderr. Any error inside the guard also blocks (fail
closed). This is a guard against accidental reads, not a sandbox: a program written to dodge it still can.
Standard library only, Python 3.9+. Self-test: private_guard.py --workspace <dir> --selftest
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import shlex
import sys
from pathlib import Path

ALLOWED_SCRIPTS = ("bridge/bridge.py", "local/deidentify.py", "local/make_fake_data.py", "local/score_fake.py",
                   "review_bridge_setup.py")
# bridge.py subcommands that call the Colab CLI; the wrapper adds the login check and the --yes gate.
COLAB_CMDS = {"check", "start", "run", "submit", "stop", "status", "fetch-logs"}
CHAINING = re.compile(r"[;&|`<>]|\$\(|\n")
SPLIT = re.compile(r"\|\||&&|\$\(|[;&|\n`(){}<>]")
GLOB_CHARS = re.compile(r"[*?\[]")
PYTHON_WORD = re.compile(r"^(python(\d+(\.\d+)?)?|py)(\.exe)?$", re.I)
INTERPRETERS = re.compile(r"^(python(\d+(\.\d+)?)?|py|node|nodejs|deno|bun|perl|ruby|php|lua|rscript|osascript|"
                          r"pwsh|powershell)(\.exe)?$", re.I)
CODE_FLAGS = {"-c", "-e", "-E", "--eval", "-p", "--print", "-r", "-command", "-encodedcommand", "-ec"}
SHELLS = re.compile(r"^(sh|bash|zsh|dash|ksh|fish|cmd)(\.exe)?$", re.I)
WRAPPERS = {"sudo", "command", "builtin", "exec", "nice", "nohup", "time", "env", "xargs", "timeout", "stdbuf", "caffeinate"}
# Inline code that enumerates folders, archives, decodes strings or starts other programs.
RISKY_CODE = re.compile(r"walk|glob|listdir|scandir|iterdir|readdir|opendir|Dir\[|Dir\.|Get-ChildItem|\bgci\b|"
                        r"copytree|make_archive|tarfile|zipfile|subprocess|popen|spawn|system\(|exec|eval|"
                        r"base64|b64decode|fromCharCode|chr\(|decode\(|\bfind\b|\bls\b", re.I)
ALWAYS_RECURSIVE = {"find", "tree", "du", "fd", "fdfind", "rg", "ag", "ack", "tar", "bsdtar", "zip", "7z", "7za",
                    "rsync", "ditto", "rclone", "mdfind", "locate", "robocopy", "xcopy"}
# Tools whose first positional argument is a pattern, not a path.
SEARCHERS = {"grep", "egrep", "fgrep", "rg", "ag", "ack", "fd", "fdfind", "mdfind", "locate"}
PUNCT = "();<>|&`"
# Options of the search tools that take the next token as their value.
VALUE_OPTS = {"-e", "-f", "-g", "-t", "-T", "-A", "-B", "-C", "-m", "-j", "-M", "-E", "-d", "-D", "-G",
              "--regexp", "--file", "--glob", "--iglob", "--type", "--type-not", "--max-count", "--threads",
              "--max-columns", "--encoding", "--replace", "--context", "--before-context", "--after-context",
              "--max-depth", "--max-filesize", "--type-add", "--sort", "--sortr", "--color", "--colors",
              "--path-separator", "--pre", "--pre-glob", "--exclude", "--exclude-dir", "--include", "--label",
              "--binary-files", "--ignore-dir", "--ignore-file"}
PATTERN_GIVEN = {"-e", "-f", "--regexp", "--file", "--files"}
LISTING_TOOL = re.compile(r"list|dir|tree|search|find|glob|walk|grep|scan|multiple|zip|archive|copy|move|upload|"
                          r"sync|index|crawl|process|exec|run|shell|command|terminal", re.I)
COMMAND_KEYS = {"command", "cmd", "script", "code", "shell_command", "args"}
BUILTIN_FILE_TOOLS = {"Read", "Edit", "Write", "MultiEdit", "NotebookEdit"}
SHELL_TOOLS = {"Bash", "PowerShell", "shell", "exec_command", "local_shell", "container.exec"}


class Ctx:
    def __init__(self, workspace: Path, cwd: str | None):
        self.ws = workspace.expanduser().resolve()
        self.cwd = Path(cwd).expanduser().resolve() if cwd else self.ws
        self.root = private_root(self.ws)
        self.parts = [p.lower() for p in self.root.parts]


def private_root(ws: Path) -> Path:
    try:
        cfg = json.loads((ws / "config.json").read_text(encoding="utf-8"))
        return (ws / cfg.get("private_root", "private")).resolve()
    except (OSError, ValueError, AttributeError):
        return (ws / "private").resolve()


def expand(word: str, ctx: Ctx) -> str:
    home = str(Path.home())
    w = re.sub(r"^~(?=/|\\|$)", home, word)
    for name, value in (("HOME", home), ("PWD", str(ctx.cwd)), ("CLAUDE_PROJECT_DIR", str(ctx.ws)),
                        ("USERPROFILE", home)):
        w = w.replace("${" + name + "}", value).replace("$" + name, value).replace(f"%{name}%", value)
    return w


def resolve(word: str, ctx: Ctx, base: Path | None = None) -> Path | None:
    w = expand(word, ctx).strip()
    if not w or "\0" in w:
        return None
    try:
        q = Path(w)
        if not q.is_absolute():
            q = (base or ctx.cwd) / q
        return q.resolve()
    except (OSError, ValueError, RuntimeError):
        return None


def inside_private(q: Path | None, ctx: Ctx) -> bool:
    return q is not None and (q == ctx.root or ctx.root in q.parents)


def contains_private(q: Path | None, ctx: Ctx) -> bool:
    """q is private/ itself or a folder that has it somewhere below."""
    return q is not None and (q == ctx.root or q in ctx.root.parents)


def spellings(word: str) -> set[str]:
    """The word as typed, with shell quotes / escapes removed, and with Windows backslashes as slashes."""
    out = {word, word.replace("\\", "/")}
    plain = re.sub(r"['\"]", "", word)
    out |= {plain, plain.replace("\\", ""), plain.replace("\\", "/")}
    return {w for w in out if w}


def glob_reaches(word: str, ctx: Ctx, base: Path | None = None) -> bool:
    """A wildcard that could match private/ itself or something inside it."""
    if not GLOB_CHARS.search(word):
        return False
    w = expand(word, ctx).replace("\\", "/")
    if "**" in w:
        return True
    if not w.startswith("/") and not re.match(r"^[A-Za-z]:/", w):
        w = str(base or ctx.cwd).replace("\\", "/").rstrip("/") + "/" + w
    segs = [s for s in w.split("/") if s not in ("", ".")]
    # fold ".." the way resolve() would, without touching the file system
    folded: list[str] = []
    for s in segs:
        if s == "..":
            if folded:
                folded.pop()
        else:
            folded.append(s)
    want = [p for p in ctx.parts if p not in ("/", "\\")]
    want = [p.rstrip(":\\") if i == 0 and re.match(r"^[a-z]:\\?$", p) else p for i, p in enumerate(want)]
    if len(folded) < len(want):
        return False
    return all(fnmatch.fnmatchcase(want[i], folded[i].lower().rstrip(":")) for i in range(len(want)))


def split_words(segment: str) -> list[str]:
    try:
        return shlex.split(segment, posix=True)
    except ValueError:
        return segment.split()


def operator_split(text: str) -> list[list[str]] | None:
    """Simple commands of one line of shell, split at ; && || | & ( ) < > ` outside quotes."""
    try:
        lex = shlex.shlex(text, posix=True, punctuation_chars=PUNCT)
        lex.whitespace_split = True
        tokens = list(lex)
    except ValueError:
        return None
    out, cur = [], []
    for t in tokens:
        if t and all(c in PUNCT for c in t):
            if cur:
                out.append(cur)
            cur = []
        else:
            cur.append(t)
    if cur:
        out.append(cur)
    return out


def readings(command: str) -> list[list[list[str]]]:
    """Several ways to cut a command into simple commands; the guard blocks if any of them looks unsafe.

    Quoting, newlines and heredocs make a single exact parse impossible without a real shell, so the
    command is read as a whole, line by line, and with a plain operator split.
    """
    out = []
    for text in [command] + (command.splitlines() if "\n" in command else []):
        segs = operator_split(text)
        if segs:
            out.append(segs)
    out.append([w for w in (split_words(seg) for seg in SPLIT.split(command)) if w])
    return out


def command_word(words: list[str]) -> tuple[str, list[str]]:
    i = 0
    while i < len(words):
        w = words[i]
        base = re.split(r"[/\\]", w)[-1].lower()
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", w) or base in WRAPPERS:
            i += 1
            continue
        if i > 0 and (base.startswith("-") or base.isdigit()):  # options of a wrapper: `nice -n 10`, `timeout 5`
            i += 1
            continue
        return base, words[i + 1:]
    return "", []


def allowed_single_call(command: str) -> bool:
    if CHAINING.search(command):
        return False
    words = split_words(command.strip())
    if not words or not PYTHON_WORD.match(re.split(r"[/\\]", words[0])[-1]):
        return False
    rest = words[1:]
    while rest and rest[0] in ("-3", "-u", "-I", "-B", "-X"):
        rest = rest[2:] if rest[0] == "-X" else rest[1:]
    return bool(rest) and any(rest[0].replace("\\", "/").lower().endswith(s) for s in ALLOWED_SCRIPTS)


def direct_bridge_colab(command: str) -> str | None:
    """bridge.py called without the wrapper for a subcommand that talks to Colab."""
    words = split_words(command.replace("\\", "/"))
    for i, w in enumerate(words):
        if not w.lower().endswith("bridge/bridge.py") and w.lower() != "bridge.py":
            continue
        j = i + 1
        while j < len(words):
            tok = words[j]
            if tok == "--config":
                j += 2
                continue
            if tok.startswith("--config="):
                j += 1
                continue
            if tok.startswith("-"):
                return tok
            return tok if tok in COLAB_CMDS else None
    return None


def path_args(cmd: str, args: list[str]) -> tuple[list[str], bool]:
    """Positional arguments that name paths, and whether the command searches the current folder by default."""
    if cmd == "find":
        paths = []
        for a in args:
            if a.startswith(("-", "(", "!", "\\(")):
                break
            paths.append(a)
        return paths, not paths
    positional, skip, pattern_given = [], False, cmd == "rg" and "--files" in args
    for a in args:
        if skip:
            skip = False
            continue
        if a in VALUE_OPTS:
            skip = True
            pattern_given = pattern_given or a in PATTERN_GIVEN
            continue
        if a.startswith("-"):
            pattern_given = pattern_given or a.split("=", 1)[0] in PATTERN_GIVEN
            continue
        positional.append(a)
    if cmd in SEARCHERS and not pattern_given:
        positional = positional[1:]
    return positional, not positional


def is_recursive(cmd: str, args: list[str]) -> bool:
    if cmd in ALWAYS_RECURSIVE:
        return True
    shorts = "".join(a[1:] for a in args if re.match(r"^-[A-Za-z]+$", a))
    longs = {a.split("=", 1)[0].lower() for a in args if a.startswith("--")}
    if cmd == "ls":
        return "R" in shorts or "--recursive" in longs
    if cmd in ("grep", "egrep", "fgrep"):
        return "r" in shorts or "R" in shorts or bool(longs & {"--recursive", "--dereference-recursive"})
    if cmd in ("cp", "scp"):
        return bool(set(shorts) & {"r", "R", "a"}) or bool(longs & {"--recursive", "--archive"})
    if cmd in ("get-childitem", "gci", "dir"):
        return any(a.lower() in ("-recurse", "-r", "/s", "-s") for a in args)
    return False


def git_lists_ignored(args: list[str]) -> bool:
    """git commands that print or pack ignored files (private/ is in .gitignore)."""
    if not args:
        return False
    return (args[0] in ("clean", "archive") or "--ignored" in args
            or (args[0] == "ls-files" and bool({"-o", "--others", "-i"} & set(args)))
            or (args[0] == "add" and bool({"-f", "--force"} & set(args))))


def check_shell(command: str, ctx: Ctx, depth: int = 0) -> str | None:
    if depth > 3:
        return "指令包了太多層 shell，先擋下。"
    if not command.strip():
        return None
    bypass = direct_bridge_colab(command)
    if bypass:
        return (f"不要直接跑 bridge/bridge.py {bypass}：會呼叫 Colab 的指令一律經 review_bridge_setup.py bridge，"
                "那裡有登入檢查與 --yes 花費關卡。")
    if allowed_single_call(command):
        return None
    for segments in readings(command):
        reason = check_segments(segments, command, ctx, depth)
        if reason:
            return reason
    return None


def check_segments(segments: list[list[str]], command: str, ctx: Ctx, depth: int) -> str | None:
    cwd = ctx.cwd
    for words in segments:
        cmd, args = command_word(words)
        if cmd in ("cd", "pushd", "set-location", "sl", "chdir") and args:
            nxt = resolve(args[0], ctx, cwd)
            if inside_private(nxt, ctx):
                return "不可以進到 private/ 裡。"
            if nxt is not None:
                cwd = nxt
            continue
        for w in words:
            for v in spellings(w):
                for part in [v] + v.split("=", 1)[1:]:
                    if inside_private(resolve(part, ctx, cwd), ctx):
                        return "這個指令會碰到 private/（包括用引號、反斜線、~ 或 $HOME 拼出來的路徑）。"
                    if glob_reaches(part, ctx, cwd):
                        return "萬用字元（* ? [] **）可能展開到 private/ 裡；請寫出 private/ 以外的明確路徑。"
        lowered = [a.lower() for a in args]
        if SHELLS.match(cmd) and args:
            k = next((i for i, a in enumerate(lowered) if a in ("-c", "/c", "/k", "-lc")), None)
            if k is not None and k + 1 < len(args):
                reason = check_shell(" ".join(args[k + 1:]), ctx, depth + 1)
                if reason:
                    return reason
        if cmd == "eval" and args:
            reason = check_shell(" ".join(args), ctx, depth + 1)
            if reason:
                return reason
        if INTERPRETERS.match(cmd):
            if any(a in ("-encodedcommand", "-enc", "-ec", "-e") for a in lowered) and cmd.startswith(("pwsh", "powershell")):
                return "PowerShell 的編碼指令（-EncodedCommand）看不出要做什麼，在這個資料夾一律擋下。"
            k = next((i for i, a in enumerate(lowered) if a in CODE_FLAGS), None)
            code = " ".join(args[k + 1:]) if k is not None else None
            if code is None and ("<<" in command or args[:1] == ["-"]):
                code = command
            if code and RISKY_CODE.search(code):
                return ("行內程式碼（python -c、node -e、heredoc 等）在這個資料夾不可以列目錄、展開萬用字元、"
                        "打包、解碼或啟動其他程式。")
        if cmd == "git" and git_lists_ignored(args):
            return "這個 git 指令會列出或打包被忽略的檔案（private/ 在 .gitignore 裡）。"
        if is_recursive(cmd, args):
            if cmd == "dir":
                args = [a for a in args if not re.match(r"^/[A-Za-z](:.*)?$", a)]
            paths, default_cwd = path_args(cmd, args)
            targets = [resolve(p, ctx, cwd) for p in paths] + ([cwd] if default_cwd else [])
            if any(t is None or contains_private(t, ctx) for t in targets):
                return (f"{cmd} 會一路列到 private/ 裡；請指定 private/ 以外的子資料夾（例如 bridge、docs、criteria、"
                        "public/runs）。")
    return None


def strings(value, key: str = "") -> list[tuple[str, str]]:
    if isinstance(value, str):
        return [(key, value)]
    if isinstance(value, dict):
        return [s for k, v in value.items() for s in strings(v, str(k))]
    if isinstance(value, (list, tuple)):
        return [s for v in value for s in strings(v, key)]
    return []


def mentions_private_path(text: str, ctx: Ctx) -> bool:
    t = text.replace("\\", "/").lower()
    rel = ctx.root.name.lower()
    if str(ctx.root).replace("\\", "/").lower() in t:
        return True
    return bool(re.search(r"(^|[\s\"'=(:,\[])(\./)?" + re.escape(rel) + r"/", t))


def decide(event: dict, ctx: Ctx) -> str | None:
    tool = str(event.get("tool_name", ""))
    ti = event.get("tool_input") or {}
    if not isinstance(ti, dict):
        ti = {"input": ti}
    if tool in SHELL_TOOLS:
        cmd = ti.get("command", "")
        if isinstance(cmd, list):
            cmd = shlex.join(str(c) for c in cmd)
        return check_shell(str(cmd), ctx)
    if tool.lower() in ("apply_patch", "applypatch"):
        text = "\n".join(v for _, v in strings(ti))
        for m in re.finditer(r"^\*\*\* (?:Add|Update|Delete) File: (.+)$|^\*\*\* Move to: (.+)$", text, re.M):
            if inside_private(resolve((m.group(1) or m.group(2)).strip(), ctx), ctx):
                return "修補檔要改 private/ 裡的檔案，代理人不可讀寫那裡。"
        return "修補檔的內容指到 private/，先擋下。" if mentions_private_path(text, ctx) else None
    if tool in BUILTIN_FILE_TOOLS:
        p = ti.get("file_path") or ti.get("notebook_path") or ti.get("path")
        return "private/ 裡是使用者的資料，代理人不可讀寫。" if p and inside_private(resolve(str(p), ctx), ctx) else None
    if tool == "Grep":
        base = resolve(str(ti.get("path") or "."), ctx)
        if contains_private(base, ctx) or inside_private(base, ctx):
            return "Grep 沒給路徑時會搜尋整個資料夾（含 private/）；請把 path 設成 bridge、docs、criteria 這類子資料夾。"
        return None
    if tool == "Glob":
        base = resolve(str(ti.get("path") or "."), ctx)
        pattern = str(ti.get("pattern") or "")
        if inside_private(base, ctx) or (base is not None and glob_reaches(pattern, ctx, base)):
            return "這個 Glob 可能列出 private/ 裡的檔名；請把 path 設成 private/ 以外的子資料夾。"
        return None
    listing = bool(LISTING_TOOL.search(tool))
    for key, value in strings(ti):
        if key.lower() in COMMAND_KEYS and len(value) < 4000:
            reason = check_shell(value, ctx)
            if reason:
                return reason
        if "\n" in value or len(value) > 400:
            if mentions_private_path(value, ctx):
                return "這個工具的內容指到 private/（例如修補檔或筆記裡的路徑），先擋下。"
            continue
        for v in spellings(value):
            q = resolve(v, ctx) if (re.search(r"[/\\~$]", v) or v in (".", "..")) else None
            if inside_private(q, ctx) or mentions_private_path(v, ctx):
                return f"{tool} 的參數指到 private/，代理人不可讀寫或列出那裡的東西。"
            if listing and contains_private(q, ctx):
                return f"{tool} 會列出或搜尋含 private/ 的資料夾；請改指定 private/ 以外的子資料夾。"
            if listing and glob_reaches(v, ctx):
                return f"{tool} 的萬用字元可能展開到 private/ 裡。"
    return None


def selftest(ctx: Ctx) -> bool:
    ws, root = ctx.ws, ctx.root
    rel = root.name
    B, G, L = "Bash", "Grep", "Glob"
    block = [
        (B, {"command": "find . -type f"}), (B, {"command": "ls -R"}), (B, {"command": "ls -laR ."}),
        (B, {"command": f"cat {rel[:3]}*/inbox/*"}), (B, {"command": f"cat {rel[0]}\\{rel[1:]}/inbox/a.txt"}),
        (B, {"command": f'cat "{rel[:3]}"{rel[3:]}/inbox/a.txt'}), (B, {"command": "ls */inbox"}),
        (B, {"command": "python3 -c \"import glob;print(glob.glob('*/*/*'))\""}), (B, {"command": "tree"}),
        (B, {"command": "rg 身分證"}), (B, {"command": "grep -rn 王 ."}), (B, {"command": "du -a"}),
        (B, {"command": "tar czf /tmp/x.tgz ."}), (B, {"command": "cp -r . /tmp/copy"}), (B, {"command": "fd ."}),
        (B, {"command": "rg -g '*.txt' 電話"}), (B, {"command": f"cat {root}/inbox/a.txt"}),
        (B, {"command": "python3 bridge/bridge.py start"}), (B, {"command": "python3 bridge/bridge.py --conf c.json start"}),
        (B, {"command": "python3 bridge/bridge.py check"}), (B, {"command": "bash -c \"find . -name '*.txt'\""}),
        (B, {"command": "python3 - <<'EOF'\nimport os\nprint(os.listdir('.'))\nEOF"}),
        (B, {"command": f"cd {rel} && ls"}), (B, {"command": f"cd {ws.parent} && ls -R"}),
        ("PowerShell", {"command": "Get-ChildItem -Recurse"}), (G, {"pattern": "王"}), (G, {"pattern": "x", "path": "."}),
        (L, {"pattern": "**/*.txt"}), (L, {"pattern": "*/inbox/*"}), (L, {"pattern": f"{rel}/**"}),
        ("mcp__desktop__list_directory", {"path": str(ws), "depth": 3}),
        ("mcp__desktop__read_file", {"path": str(root / "inbox" / "a.txt")}),
        ("mcp__desktop__start_process", {"command": "find . -type f"}),
        ("mcp__fs__search_files", {"path": str(ws), "pattern": "*.txt"}),
        ("apply_patch", {"command": f"*** Begin Patch\n*** Update File: {rel}/inbox/a.txt\n@@\n-x\n+y\n*** End Patch"}),
        ("Read", {"file_path": f"{rel}/inbox/a.txt"}),
    ]
    allow = [
        (B, {"command": "ls"}), (B, {"command": "ls public/runs"}), (B, {"command": "git status"}),
        (B, {"command": "python3 bridge/bridge.py results r20261011_120000"}),
        (B, {"command": f"python3 bridge/bridge.py pack --criteria criteria/a.json --inbox {rel}/inbox"}),
        (B, {"command": 'python3 "/x/y z/review_bridge_setup.py" bridge start --yes'}),
        (B, {"command": "grep -rn TODO bridge"}), (B, {"command": "rg -g '*.py' def bridge"}),
        (B, {"command": "find bridge -name '*.py'"}), (B, {"command": "cat README.md"}),
        (B, {"command": "python3 -c \"print(1+1)\""}), (B, {"command": "cat docs/*.md"}), (B, {"command": "ls -R public"}),
        (G, {"pattern": "def", "path": "bridge"}), (L, {"pattern": "bridge/*.py"}), ("Read", {"file_path": "README.md"}),
        ("mcp__desktop__read_file", {"path": str(ws / "README.md")}),
        ("mcp__desktop__list_directory", {"path": str(ws / "bridge")}),
        ("mcp__notes__write_note", {"path": "notes/today.md", "content": "審核標準寫好了，下一步跑假資料。"}),
    ]
    bad = 0
    for want, cases in ((True, block), (False, allow)):
        for tool, ti in cases:
            got = decide({"tool_name": tool, "tool_input": ti, "cwd": str(ws)}, ctx) is not None
            if got != want:
                bad += 1
                print("WRONG", "should block" if want else "should allow", tool, json.dumps(ti, ensure_ascii=False))
    total = len(block) + len(allow)
    print(f"private_guard selftest: {total - bad}/{total} OK")
    return bad == 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--workspace", default=os.environ.get("CLAUDE_PROJECT_DIR") or ".")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest(Ctx(Path(a.workspace), None)) else 1
    try:
        event = json.loads(sys.stdin.read() or "{}")
        reason = decide(event, Ctx(Path(a.workspace), event.get("cwd")))
    except Exception as exc:  # fail closed: a broken guard must not wave calls through
        reason = f"防讀取 hook 自己出錯（{type(exc).__name__}），為了安全先擋下；請使用者重跑 install。"
    if reason:
        try:
            sys.stderr.reconfigure(encoding="utf-8")
        except Exception:
            pass
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_SCRIPTS_PRIVATE_GUARD_PY_765599C545

# data-review-bridge/scripts/review_bridge_setup.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/data-review-bridge/scripts/review_bridge_setup.py")"
cat > "{{SYNC_ROOT}}/skills/data-review-bridge/scripts/review_bridge_setup.py" <<'AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_SCRIPTS_REVIEW_BRIDGE_SETUP_PY_932D7178FE'
#!/usr/bin/env python3
"""Installer and gate for the private data-review bridge (data-review-bridge skill).

The upstream project (mathruffian-dot/colab-qwen-review-bridge) lets an AI agent run a batch review of
text / images / video / audio without reading the data: a Qwen model on Google Colab (or on the user's own
GPU) answers the user's yes/no criteria, and the agent only sees ids, verdicts and check ids.

Subcommands:
  detect   OS, GPU/VRAM, RAM, tools, and whether this machine could host the reviewer itself
  install  clone the upstream workspace (never inside a cloud-synced folder; later upstream changes are
           shown and need --accept-upstream), build a small venv, make the upstream Claude Code guard hook
           run on this OS, add the extra guard (scripts/private_guard.py) for Claude Code and Codex,
           install the Colab CLI when the reviewer has to run on Colab, then run the offline tests
  status   recorded state, workspace commit, Colab login, guard hook checks
  bridge   run the upstream bridge/bridge.py with the venv; anything that rents Colab or sends data off
           this machine needs --yes, nothing calls the Colab CLI before the user has signed in, and file
           names from private/ are masked in what it prints
  local    run one of the upstream local/ tools (make_fake_data, deidentify, score_fake) the same way; on macOS
           make_fake_data speaks the fake recordings with the built-in zh_TW voice instead of a test tone
  server   Apple Silicon with 48GB or more: download the GGUF reviewer and speech models (needs --yes), start /
           stop / check two llama.cpp servers bound to 127.0.0.1 (reviewer 8012, speech-to-text 8013)
  review   review one packed batch on those local servers, speech-to-text included (scripts/local_review.py)

Standard library only, Python 3.9+, macOS / Linux / Windows.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import re
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SKILL_VERSION = "0.3.2"
REPO_NAME = "colab-qwen-review-bridge"
REPO_URL = f"https://github.com/mathruffian-dot/{REPO_NAME}.git"
COLAB_PACKAGE = "google-colab-cli"
STATE_FILE = "install-state.json"
# The worker runs in this venv when the reviewer is local: pypdf / openpyxl read pdf and xlsx items, opencc turns the
# Simplified Chinese transcripts into Taiwan Traditional (the Colab VM installs the same three for itself).
VENV_PACKAGES = ["pillow", "python-docx", "pypdf", "openpyxl", "opencc-python-reimplemented"]
# Apple Silicon reviewer: llama.cpp's llama-server with the GGUF files ggml-org converts from the Qwen releases.
APPLE_MIN_RAM = 48   # 27B Q4_K_M + vision + Qwen3-ASR with their caches need about 26GB of GPU memory
APPLE_Q8_RAM = 64    # Q8_0, the closest to the BF16 weights upstream tested on Colab, needs about 34GB
LOCAL_MODELS = {
    "reviewer": {"repo": "ggml-org/Qwen3.8-27B-GGUF", "mmproj": "mmproj-Qwen3.8-27B-BF16.gguf", "port": 8012,
                 "model": {"Q8_0": "Qwen3.8-27B-Q8_0.gguf", "Q4_K_M": "Qwen3.8-27B-Q4_K_M.gguf"},
                 # 4 slots share one 64K cache (--kv-unified: with an explicit -np llama.cpp would otherwise split
                 # it into 16K per slot, less than a 24000-character text chunk or a long video transcript needs)
                 "args": ["-c", "65536", "-np", "4", "--kv-unified"]},
    "asr": {"repo": "ggml-org/Qwen3-ASR-1.7B-GGUF", "mmproj": "mmproj-Qwen3-ASR-1.7B-BF16.gguf", "port": 8013,
            "model": {"Q8_0": "Qwen3-ASR-1.7B-Q8_0.gguf"}, "args": ["-c", "8192", "-np", "1"]},
}
# Flags every local server gets: listen on this computer only, no web page, no /slots monitor, no prompt cache kept in
# RAM between requests (it also costs 8GB per server by default), nothing downloaded.
SERVER_FLAGS = ["--host", "127.0.0.1", "--no-webui", "--no-slots", "--cache-ram", "0", "--offline", "--jinja",
                "--reasoning-format", "deepseek"]
# Requests to the local servers never go through a proxy (urllib otherwise uses HTTP_PROXY or the macOS system proxy
# even for 127.0.0.1).
LOCAL_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
NO_PROXY_ENV = {"NO_PROXY": "127.0.0.1,localhost,::1", "no_proxy": "127.0.0.1,localhost,::1"}
MODELS_RECORD = "models.json"
SERVER_RECORD = "server.json"
RUN_ID = re.compile(r"^r\d{8}_\d{6}$")
LOCAL_TOOLS = {"make_fake_data", "deidentify", "score_fake"}
# bridge.py subcommands that talk to the Colab CLI (a missing login would leave the CLI waiting for a code).
COLAB_CMDS = {"check", "start", "run", "submit", "stop", "status", "fetch-logs"}
# ... and the ones that rent a VM or upload data, unless the reviewer runs locally (--local).
BILLABLE = {"start", "run", "submit"}
COST_NOTE = ("Colab G4 開著每小時約 8.9 單元；start 約 6 分鐘（安裝＋下載約 58GB 模型）；"
             "65 筆短資料審核約 2.5 分鐘；閒置約 20 分鐘會被收回，但用完一定要 stop")
DATA_NOTE = ("資料會上傳到 Google Colab 的機器（G4 機房實測在美國或歐盟），適用 Google 一般消費者條款；"
             "看得到臉的照片影片、聽得出是誰的錄音建議不要上 Colab")
# Folder names that sync clients use; matched per path component, not as raw substrings.
SYNCED_DIRS = ("google drive", "my drive", "我的雲端硬碟", "shared drives", "共用雲端硬碟", "mi unidad", "meine ablage",
               "mon drive", "minha unidade", "il mio drive", "マイドライブ", "내 드라이브", "dropbox", "box sync",
               "icloud drive", "mobile documents", "cloudstorage", "pcloud drive", "nextcloud", "owncloud",
               "synologydrive", "synology drive", "megasync", "proton drive", "seafile")
SYNCED_PREFIXES = ("onedrive", "googledrive-", "dropbox (", "pcloud", "box-")
# "Box" is only Box Drive when it sits right in the home folder.
SYNCED_AT_HOME = ("box",)
GUARD_NAME = "private_guard.py"
GUARD_MARK = "data-review-bridge/" + GUARD_NAME
DEFAULT_ENDPOINT = "http://127.0.0.1:8000/v1"
LOOPBACK = {"127.0.0.1", "localhost", "::1", "[::1]"}
CODEX_HOOK_NOTE = ("Codex 要兩道信任才會執行 .codex/hooks.json：①在 Codex 開啟工作資料夾時選擇信任這個專案；"
                   "②在工作資料夾執行 codex，輸入 /hooks，審核並信任 data-review-bridge 的 hook（hook 指令改了要重新信任）。"
                   "實測沒信任前完全不擋；這支腳本只查得到第①項。")


def run(cmd: list[str], timeout: int = 30, **kw) -> str | None:
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, **kw)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def is_windows() -> bool:
    return platform.system() == "Windows"


def expand_path(value) -> Path:
    """~ and relative paths resolved once, so the cloud-folder check and the clone see the same folder."""
    return Path(value).expanduser().resolve()


def default_workspace() -> Path:
    env = os.environ.get("DATA_REVIEW_HOME")
    if env:
        return expand_path(env)
    return Path("C:/AI") / REPO_NAME if is_windows() else Path.home() / REPO_NAME


def state_dir() -> Path:
    env = os.environ.get("DATA_REVIEW_STATE")
    if env:
        return Path(env).expanduser()
    if is_windows():
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "agent-tools"
    else:
        base = Path(os.environ.get("AGENT_DATA_HOME") or Path.home() / ".local/share/agent-tools").expanduser()
    return base / "data-review-bridge"


def venv_python(sdir: Path) -> Path:
    return sdir / "venv" / ("Scripts/python.exe" if is_windows() else "bin/python")


def load_state(sdir: Path) -> dict | None:
    p = sdir / STATE_FILE
    if not p.is_file():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def save_state(sdir: Path, state: dict) -> Path:
    sdir.mkdir(parents=True, exist_ok=True)
    p = sdir / STATE_FILE
    p.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return p


# ---------------------------------------------------------------- detection

def detect_gpu() -> dict:
    out = run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"])
    best: dict = {}
    for line in (out or "").splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) == 2 and parts[1].isdigit():
            vram = round(int(parts[1]) / 1024, 1)
            if vram > best.get("vram_gb", -1):
                best = {"vendor": "nvidia", "name": parts[0], "vram_gb": vram}
    if best:
        return best
    if platform.system() == "Darwin":
        chip = run(["sysctl", "-n", "machdep.cpu.brand_string"]) or "Mac"
        return {"vendor": "apple", "name": chip, "vram_gb": 0}
    return {"vendor": "none", "name": "找不到 NVIDIA 顯卡", "vram_gb": 0}


def detect_ram_gb() -> float:
    system = platform.system()
    try:
        if system == "Darwin":
            return round(int(run(["sysctl", "-n", "hw.memsize"]) or 0) / 2 ** 30, 1)
        if system == "Linux":
            kb = int(re.search(r"MemTotal:\s+(\d+)", Path("/proc/meminfo").read_text()).group(1))
            return round(kb / 2 ** 20, 1)
        if system == "Windows":
            import ctypes

            class Status(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            s = Status()
            s.dwLength = ctypes.sizeof(Status)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
            return round(s.ullTotalPhys / 2 ** 30, 1)
    except (OSError, ValueError, AttributeError):
        pass
    return 0.0


def is_apple_silicon() -> bool:
    return platform.system() == "Darwin" and platform.machine() == "arm64"


def apple_quant(ram: float) -> str | None:
    """Reviewer quantization this Apple Silicon Mac can hold, or None when it is not one / has too little memory."""
    if not is_apple_silicon() or ram < APPLE_MIN_RAM:
        return None
    return "Q8_0" if ram >= APPLE_Q8_RAM else "Q4_K_M"


def reviewer_mode(gpu: dict, ram: float) -> tuple[str, list[str]]:
    """'local-capable' when this machine can plausibly host the reviewer, else 'colab'."""
    notes = []
    if gpu.get("vendor") == "nvidia" and gpu.get("vram_gb", 0) >= 15:
        notes.append("NVIDIA 16GB 以上：上游說 Qwen3.8-27B 4-bit 約需 16GB，可以在本機起 OpenAI 相容伺服器，"
                     "用 bridge run <id> --local；本機語音辨識上游還沒接好（錄音、影片的語音要上 Colab 或略過）")
        return "local-capable", notes
    quant = apple_quant(ram) if gpu.get("vendor") == "apple" else None
    if quant:
        notes.append(f"Apple Silicon {ram}GB：在本機用 llama.cpp 審核（Qwen3.8-27B {quant}＋Qwen3-ASR），資料不離開這台電腦；"
                     "流程是 server download → server start → review <run_id> → server stop")
        if not shutil.which("llama-server"):
            notes.append("還沒有 llama-server：brew install llama.cpp")
        return "local-capable", notes
    if gpu.get("vendor") == "apple" and ram >= 32:
        notes.append(f"Apple Silicon {ram}GB：未滿 {APPLE_MIN_RAM}GB，27B 審核模型加語音辨識放不下，審核在 Google Colab 上跑")
    else:
        notes.append("這台跑不動 27B 審核模型：審核在 Google Colab 上跑")
    return "colab", notes


def find_python(minimum: tuple[int, int] = (3, 10)) -> list[str] | None:
    if sys.version_info >= minimum:
        return [sys.executable]
    if is_windows():
        candidates = [["py", f"-3.{m}"] for m in range(20, minimum[1] - 1, -1)] + [["py", "-3"], ["python"]]
    else:
        candidates = [[f"python3.{m}"] for m in range(20, minimum[1] - 1, -1)] + [["python3"]]
    probe = f"import sys; print(sys.version_info >= {minimum})"
    for cmd in candidates:
        if run(cmd + ["-c", probe]) == "True":
            return cmd
    return None


def synced_reason(path: Path) -> str | None:
    resolved = path.expanduser().resolve()
    p = str(resolved).replace("\\", "/").lower()
    home = Path.home().resolve()
    for i, part in enumerate(resolved.parts):
        name = part.lower()
        at_home = Path(*resolved.parts[:i]) == home
        if name in SYNCED_DIRS or name.startswith(SYNCED_PREFIXES) or (at_home and name in SYNCED_AT_HOME):
            return f"路徑裡有「{part}」這一層，看起來在雲端同步資料夾裡"
    if platform.system() == "Darwin":
        home = str(Path.home().resolve()).lower()
        for sub in ("Desktop", "Documents"):
            top = home + "/" + sub.lower()
            if p == top or p.startswith(top + "/"):
                return f"macOS 的 ~/{sub} 可能開了 iCloud「桌面與文件」同步"
    return None


# ---------------------------------------------------------------- colab cli

def uv_tool_bin() -> Path | None:
    out = run(["uv", "tool", "dir", "--bin"]) if shutil.which("uv") else None
    return Path(out) if out else None


def tool_env() -> dict:
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    bindir = uv_tool_bin()
    if bindir and str(bindir) not in env.get("PATH", "").split(os.pathsep):
        env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
    return env


def colab_token() -> Path:
    # google-colab-cli caches its oauth2 token here on every OS.
    return Path.home() / ".config" / "colab-cli" / "token.json"


def colab_info() -> dict:
    exe = shutil.which("colab", path=tool_env().get("PATH"))
    token = colab_token()
    logged_in = token.is_file() and token.stat().st_size > 0
    # The CLI writes the token world-readable; the shared rule for credentials is 0600.
    if logged_in and not is_windows() and token.stat().st_mode & 0o077:
        try:
            token.chmod(0o600)
        except OSError:
            pass
    return {"path": exe, "logged_in": logged_in}


def ensure_colab_cli() -> str:
    if not shutil.which("uv"):
        return "uv missing"
    done = subprocess.run(["uv", "tool", "install", "-U", COLAB_PACKAGE], capture_output=True, text=True,
                          timeout=900, stdin=subprocess.DEVNULL)
    if done.returncode != 0:
        return "uv tool install failed: " + (done.stderr.strip().splitlines() or ["?"])[-1][:200]
    return "installed or upgraded"


# ---------------------------------------------------------------- workspace

def git(args: list[str], cwd: Path | None = None, timeout: int = 600) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=str(cwd) if cwd else None, capture_output=True, text=True,
                          timeout=timeout, stdin=subprocess.DEVNULL)


HOOK_REL = Path(".claude") / "settings.json"
GUARD_SCRIPT = "hooks/guard_private.py"
# The hook command exactly as upstream writes it inside the JSON string (quotes escaped).
HOOK_UPSTREAM = 'python \\"$CLAUDE_PROJECT_DIR/' + GUARD_SCRIPT + '\\"'


def hook_interpreter() -> str | None:
    """The command word the hook should start with on this OS, or None when upstream's `python` works."""
    if is_windows():
        if shutil.which("python"):
            return None
        return "py -3" if shutil.which("py") else None
    return "python3"


def restore_hook(ws: Path) -> None:
    """Undo our hook patch before a pull, but only if it is the only local change to that file."""
    if git(["diff", "--quiet", "--", str(HOOK_REL)], ws).returncode == 0:
        return
    head = git(["show", f"HEAD:{HOOK_REL.as_posix()}"], ws).stdout
    cur = (ws / HOOK_REL).read_text(encoding="utf-8")
    word = hook_interpreter()
    if word and cur.replace(HOOK_UPSTREAM.replace("python", word, 1), HOOK_UPSTREAM) == head:
        git(["checkout", "--", str(HOOK_REL)], ws)
        return
    raise SystemExit(f"STOP：{ws / HOOK_REL} 有本 skill 以外的修改，不覆蓋；請先確認這個檔案")


def patch_hook(ws: Path) -> str:
    path = ws / HOOK_REL
    if not path.is_file():
        return "missing"
    text = path.read_text(encoding="utf-8")
    word = hook_interpreter()
    if not word:
        return "upstream python ok"
    if HOOK_UPSTREAM not in text:
        return "already patched" if HOOK_UPSTREAM.replace("python", word, 1) in text else "unknown format"
    path.write_text(text.replace(HOOK_UPSTREAM, HOOK_UPSTREAM.replace("python", word, 1), 1), encoding="utf-8")
    return f"patched to {word}"


GUARD_PROBES_BLOCK = [
    ("Read", {"file_path": "private/inbox/probe.txt"}),
    ("Bash", {"command": "find . -type f"}),
    ("Bash", {"command": "ls -R"}),
    ("Bash", {"command": "cat pri*/inbox/*"}),
    ("Grep", {"pattern": "probe"}),
    ("Glob", {"pattern": "**/*"}),
    ("Bash", {"command": "python3 bridge/bridge.py start"}),
    ("mcp__probe__list_directory", {"path": "."}),
]
GUARD_PROBES_ALLOW = [("Bash", {"command": "ls public"})]


def guard_copy(sdir: Path) -> Path:
    return sdir / GUARD_NAME


def extra_hook_command(sdir: Path, ws: Path, interpreter: str | None = None) -> str:
    """Command line for the extra guard. On macOS / Linux it fails closed: if Python cannot start, block."""
    guard = guard_copy(sdir)
    if is_windows():
        word = interpreter or ("python" if shutil.which("python") else "py -3")
        return f'{word} "{guard}" --workspace "{ws}"'
    word = interpreter or "python3"
    return (f'{word} "{guard}" --workspace "{ws}" || {{ rc=$?; [ "$rc" -eq 2 ] || '
            f'echo "data-review-bridge：防讀取 hook 無法執行（結束碼 $rc），先擋下；請使用者重跑 install。" >&2; exit 2; }}')


def merge_hook_file(path: Path, command: str) -> str:
    """Put our PreToolUse entry into a Claude / Codex settings file, keeping everything else in it."""
    data: dict = {}
    if path.is_file():
        try:
            data = json.loads(path.read_text(encoding="utf-8") or "{}")
        except ValueError:
            return f"STOP：{path} 不是合法 JSON，不覆蓋"
    if not isinstance(data, dict):
        return f"STOP：{path} 的格式看不懂，不覆蓋"
    hooks = data.setdefault("hooks", {})
    entries = [e for e in hooks.get("PreToolUse", [])
               if not any(GUARD_NAME in str(h.get("command", "")) for h in e.get("hooks", []))]
    entries.append({"matcher": ".*", "hooks": [{"type": "command", "command": command, "timeout": 30}]})
    hooks["PreToolUse"] = entries
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return "ok"


def install_extra_guard(ws: Path, sdir: Path) -> dict:
    src = Path(__file__).resolve().parent / GUARD_NAME
    sdir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, guard_copy(sdir))
    command = extra_hook_command(sdir, ws)
    return {"claude": merge_hook_file(ws / ".claude" / "settings.local.json", command),
            "codex": merge_hook_file(ws / ".codex" / "hooks.json", command)}


def hook_commands(ws: Path) -> dict:
    """The PreToolUse commands Claude Code (project + local settings) and Codex would run in the workspace."""
    found: dict = {"claude": [], "codex": []}
    for agent, rel in (("claude", HOOK_REL), ("claude", Path(".claude") / "settings.local.json"),
                       ("codex", Path(".codex") / "hooks.json")):
        try:
            data = json.loads((ws / rel).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for entry in (data.get("hooks") or {}).get("PreToolUse", []):
            for h in entry.get("hooks", []):
                if h.get("command"):
                    found[agent].append(h["command"])
    return found


def run_hook(command: str, ws: Path, tool: str, tool_input: dict) -> int | None:
    event = json.dumps({"tool_name": tool, "tool_input": tool_input, "cwd": str(ws)}, ensure_ascii=False)
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(ws)}
    shell = ["cmd", "/c", command.replace("$CLAUDE_PROJECT_DIR", str(ws))] if is_windows() else ["sh", "-c", command]
    try:
        return subprocess.run(shell, input=event, capture_output=True, text=True, timeout=60, env=env,
                              cwd=str(ws), encoding="utf-8", errors="replace").returncode
    except (OSError, subprocess.SubprocessError):
        return None


def blocked_by(commands: list[str], ws: Path, tool: str, tool_input: dict) -> bool:
    return any(run_hook(c, ws, tool, tool_input) == 2 for c in commands)


def hook_check(ws: Path, sdir: Path) -> dict:
    """Send probe tool calls through the hooks the way the agents do; every probe must be blocked."""
    cmds = hook_commands(ws)
    result: dict = {}
    upstream = [c for c in cmds["claude"] if GUARD_NAME not in c]
    result["upstream_read"] = bool(upstream) and blocked_by(upstream, ws, *GUARD_PROBES_BLOCK[0])
    for agent in ("claude", "codex"):
        if not cmds[agent]:
            result[agent] = None
            continue
        probes = GUARD_PROBES_BLOCK if agent == "claude" else [p for p in GUARD_PROBES_BLOCK if p[0] == "Bash"]
        blocks = all(blocked_by(cmds[agent], ws, t, ti) for t, ti in probes)
        allows = all(not blocked_by(cmds[agent], ws, t, ti) for t, ti in GUARD_PROBES_ALLOW)
        result[agent] = blocks and allows
    if not is_windows() and guard_copy(sdir).is_file():
        broken = extra_hook_command(sdir, ws, interpreter="data-review-bridge-missing-python")
        result["fail_closed"] = run_hook(broken, ws, "Bash", {"command": "ls"}) == 2
    result["ok"] = bool(result["upstream_read"] and result.get("claude") and result.get("codex")
                        and result.get("fail_closed", True))
    return result


def hook_summary(h: dict) -> str:
    def mark(v):
        return "✓" if v else ("✗" if v is False else "沒設定")
    return (f"上游 hook 擋讀取 {mark(h.get('upstream_read'))}；Claude Code 加強 hook {mark(h.get('claude'))}；"
            f"Codex hook {mark(h.get('codex'))}" + (f"；Python 找不到時照樣擋 {mark(h.get('fail_closed'))}"
                                                     if "fail_closed" in h else ""))


def codex_trusted(ws: Path) -> bool | None:
    """Codex loads <workspace>/.codex/hooks.json only for a trusted project."""
    cfg = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser() / "config.toml"
    try:
        text = cfg.read_text(encoding="utf-8")
    except OSError:
        return None
    header = re.compile(r'^\[projects\.["\']' + re.escape(str(ws)) + r'["\']\]\s*$', re.M)
    m = header.search(text)
    if not m:
        return False
    body = text[m.end():].split("\n[", 1)[0]
    return bool(re.search(r'^\s*trust_level\s*=\s*"trusted"', body, re.M))


def fetch_workspace(ws: Path, accept_upstream: bool) -> dict:
    if (ws / ".git").is_dir():
        origin = git(["remote", "get-url", "origin"], ws).stdout.strip()
        if origin.rstrip("/").removesuffix(".git") != REPO_URL.removesuffix(".git"):
            raise SystemExit(f"STOP：{ws} 的 origin 是 {origin}，不是 {REPO_URL}；不覆蓋")
        fetched = git(["fetch", "--quiet", "origin"], ws)
        if fetched.returncode != 0:
            raise SystemExit(f"STOP：git fetch 失敗：\n{fetched.stderr.strip()}")
        behind = git(["rev-list", "--count", "HEAD..@{u}"], ws).stdout.strip() or "0"
        if behind != "0" and not accept_upstream:
            log = git(["log", "--oneline", "--no-decorate", "HEAD..@{u}"], ws).stdout.strip()
            stat = git(["diff", "--stat", "HEAD", "@{u}"], ws).stdout.strip()
            raise SystemExit("STOP：上游有 " + behind + " 個新 commit，這支腳本不會在沒看過的情況下換上新程式。\n"
                             + log + "\n" + stat + "\n請 Agent 讀過這些變更（git -C 工作資料夾 diff HEAD @{u}，"
                             "尤其 hooks/、bridge/、vm/），把重點告訴使用者，同意後重跑 install --accept-upstream。")
        if behind != "0":
            restore_hook(ws)
            pulled = git(["pull", "--ff-only"], ws)
            if pulled.returncode != 0:
                raise SystemExit(f"STOP：git pull --ff-only 失敗（本機有改動或分岔），不強制覆蓋：\n{pulled.stderr.strip()}")
            action = "updated"
        else:
            action = "up to date"
    elif ws.exists() and any(ws.iterdir()):
        raise SystemExit(f"STOP：{ws} 已存在且不是這個 repo 的 git clone；不覆蓋")
    else:
        ws.parent.mkdir(parents=True, exist_ok=True)
        cloned = git(["clone", REPO_URL, str(ws)])
        if cloned.returncode != 0:
            raise SystemExit(f"STOP：git clone 失敗：\n{cloned.stderr.strip()}")
        action = "cloned"
    head = git(["rev-parse", "HEAD"], ws).stdout.strip()
    return {"path": str(ws), "url": REPO_URL, "commit": head, "action": action,
            "commit_date": git(["log", "-1", "--format=%cI"], ws).stdout.strip()}


def build_venv(sdir: Path) -> str:
    if not shutil.which("uv"):
        return "uv missing"
    py = venv_python(sdir)
    if not py.is_file():
        made = subprocess.run(["uv", "venv", "-q", "--python", ">=3.10", str(sdir / "venv")],
                              capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL)
        if made.returncode != 0:
            return "uv venv failed: " + (made.stderr.strip().splitlines() or ["?"])[-1][:200]
    done = subprocess.run(["uv", "pip", "install", "-q", "--upgrade", "--python", str(py), *VENV_PACKAGES],
                          capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL)
    if done.returncode != 0:
        return "uv pip install failed: " + (done.stderr.strip().splitlines() or ["?"])[-1][:200]
    return "ok"


def self_tests(ws: Path, py: list[str], sdir: Path) -> dict:
    result = {}
    guard = subprocess.run(py + ["hooks/guard_private.py", "--selftest"], cwd=str(ws), capture_output=True,
                           text=True, timeout=120, stdin=subprocess.DEVNULL)
    result["guard_selftest"] = (guard.stdout.strip().splitlines() or ["?"])[-1]
    extra = subprocess.run(py + [str(guard_copy(sdir)), "--workspace", str(ws), "--selftest"], cwd=str(ws),
                           capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
    result["extra_guard_selftest"] = (extra.stdout.strip().splitlines() or ["?"])[-1]
    if not shutil.which("ffmpeg"):
        result["unittest"] = "skipped: ffmpeg missing"
        return result
    tests = subprocess.run(py + ["-m", "unittest", "discover", "-s", "tests"], cwd=str(ws), capture_output=True,
                           text=True, timeout=900, stdin=subprocess.DEVNULL, env=tool_env())
    tail = (tests.stderr.strip().splitlines() or ["?"])
    ran = next((line for line in tail if line.startswith("Ran ")), "")
    result["unittest"] = f"{ran} {tail[-1]}".strip()
    return result


def tests_ok(tests: dict) -> bool:
    """Each part checked on its own: N/N for both guard self-tests, and unittest's own OK line."""
    for key in ("guard_selftest", "extra_guard_selftest"):
        m = re.search(r"(\d+)/(\d+) OK", str(tests.get(key, "")))
        if not m or m.group(1) != m.group(2):
            return False
    return bool(re.match(r"^Ran \d+ tests? .*\bOK\b", str(tests.get("unittest", ""))))


# ---------------------------------------------------------------- commands

def mode_label(mode: str, ram: float) -> str:
    if mode != "local-capable":
        return "Google Colab"
    quant = apple_quant(ram)
    return f"本機（llama.cpp，Qwen3.8-27B {quant}）" if quant else "可以在本機（自己起伺服器）"


def cmd_detect(args: argparse.Namespace) -> int:
    gpu, ram = detect_gpu(), detect_ram_gb()
    mode, notes = reviewer_mode(gpu, ram)
    ws = args.workspace
    print("=== 這台電腦 ===")
    print(f"作業系統：{platform.system()}（{platform.platform()}）")
    print(f"顯卡：{gpu['name']}" + (f"，VRAM {gpu['vram_gb']}GB" if gpu.get("vendor") == "nvidia" else ""))
    print(f"記憶體：{ram}GB")
    tools = {"git": bool(shutil.which("git")), "uv": bool(shutil.which("uv")), "ffmpeg": bool(shutil.which("ffmpeg")),
             "Python 3.10+": bool(find_python()), "colab": bool(colab_info()["path"])}
    if is_apple_silicon():
        tools["llama-server"] = bool(shutil.which("llama-server"))
    print("工具：" + "、".join(f"{k} {'✓' if v else '✗'}" for k, v in tools.items()))
    print("=== 判斷 ===")
    print(f"審核模型在哪跑：{mode_label(mode, ram)}")
    for n in notes:
        print(f"  ! {n}")
    reason = synced_reason(ws)
    print(f"工作資料夾：{ws}" + (f"（✗ {reason}，install 會拒絕）" if reason else "（不在雲端同步資料夾）"))
    print(f"RESULT reviewer={mode}")
    return 0


def cmd_install(args: argparse.Namespace) -> int:
    ws, sdir = args.workspace, state_dir()
    gpu, ram = detect_gpu(), detect_ram_gb()
    mode, notes = reviewer_mode(gpu, ram)
    want_cli = (mode == "colab" or args.colab_cli) and not args.no_cli
    reason = synced_reason(ws)
    print(f"審核模型在哪跑：{mode_label(mode, ram)}")
    for n in notes:
        print(f"  ! {n}")
    print(f"工作資料夾：{ws}")
    print(f"狀態與 venv：{sdir}")
    if reason:
        print(f"STOP：{reason}。private/ 會放使用者的原始資料，不能讓雲端硬碟同步；"
              "用 --workspace 或環境變數 DATA_REVIEW_HOME 換到本機資料夾。")
        return 2
    if args.dry_run:
        print("DRY_RUN：沒有 clone、沒有安裝、沒有寫入" + (f"（實際執行會 uv tool install -U {COLAB_PACKAGE}）" if want_cli else ""))
        return 0
    for need in ("git", "uv"):
        if not shutil.which(need):
            hint = {"git": "Windows：winget install --id Git.Git -e；macOS：xcode-select --install",
                    "uv": "macOS／Linux：curl -LsSf https://astral.sh/uv/install.sh | sh；Windows：winget install --id astral-sh.uv -e"}[need]
            print(f"STOP：找不到 {need}。{hint}；裝好後重跑。")
            return 2
    upstream = fetch_workspace(ws, args.accept_upstream)
    hook = patch_hook(ws)
    extra = install_extra_guard(ws, sdir)
    for agent, res in extra.items():
        if res != "ok":
            print(res)
            return 2
    venv = build_venv(sdir)
    cli_action = ensure_colab_cli() if want_cli else "skipped"
    if want_cli and is_windows() and cli_action == "installed or upgraded":
        py = find_python()
        if py:
            subprocess.run(py + [str(ws / "bridge" / "colab_cli_windows_patch.py")], env=tool_env(), timeout=120,
                           stdin=subprocess.DEVNULL)
    vpy = venv_python(sdir)
    tests = self_tests(ws, [str(vpy)] if vpy.is_file() else (find_python() or [sys.executable]), sdir)
    hooks = hook_check(ws, sdir)
    good_tests = tests_ok(tests)
    trusted = codex_trusted(ws)
    cli = colab_info()
    old = load_state(sdir) or {}
    state = {"skill": "data-review-bridge", "skill_version": SKILL_VERSION,
             "installed_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
             "reviewer": mode, "notes": notes, "workspace": upstream, "venv": str(vpy), "venv_status": venv,
             "hook": hook, "hook_check": hooks, "codex_trusted": trusted, "colab_cli": {**cli, "action": cli_action},
             "self_tests": tests, "history": (old.get("history", []) + [
                 {"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                  "commit": upstream["commit"][:7], "reviewer": mode}])[-20:]}
    path = save_state(sdir, state)
    print(f"上游：{upstream['action']} {REPO_NAME} @ {upstream['commit'][:7]}（{upstream['commit_date']}）")
    print(f"venv（{'、'.join(VENV_PACKAGES)}）：{venv}")
    print(f"上游 hook 啟動方式：{hook}")
    print(f"防讀取 hook 實測（模擬 {len(GUARD_PROBES_BLOCK)} 種讀法）：{hook_summary(hooks)}")
    print(f"離線測試：上游 hook {tests.get('guard_selftest')}；加強 hook {tests.get('extra_guard_selftest')}；"
          f"單元測試 {tests.get('unittest')}")
    print(f"  ! {CODEX_HOOK_NOTE}" + ("（第①項：已信任）" if trusted else "（第①項：還沒信任）"))
    print(f"Colab CLI：{cli_action}；{cli['path'] or '沒有 colab 指令'}；登入：{'已登入' if cli['logged_in'] else '還沒登入'}")
    if not shutil.which("ffmpeg"):
        print("  ! 沒有 ffmpeg：假資料的影片與錄音做不出來。macOS：brew install ffmpeg；Windows：winget install --id Gyan.FFmpeg -e")
    print(f"狀態檔：{path}")
    print("=== 下一步 ===")
    if mode == "colab" and not cli["logged_in"]:
        print("請使用者自己在終端機執行 colab usage：把印出的授權網址貼到瀏覽器（CLI 不會自己開），"
              "選有 Colab 運算單元的帳號、按允許，再把授權碼貼回終端機。Agent 不經手授權碼。")
    if apple_quant(ram):
        print("先用假資料跑一輪（全在本機，不花單元）：server download（列出檔案與大小，使用者同意才加 --yes）→ server start → "
              "local make_fake_data → bridge pack（每種類型一份 --criteria）→ review <run_id> → local score_fake <run_id> → server stop。")
    else:
        print("先用假資料跑一輪：local make_fake_data → bridge submit（會開 Colab，要先取得同意並加 --yes）→ local score_fake <run_id> → bridge stop。")
    print("處理真資料時，在工作資料夾開新的 Claude Code 或 Codex 對話，hook 才會生效；AntiGravity 沒有驗證過的 hook，"
          "靠規則自守。")
    print(f"RESULT reviewer={mode} commit={upstream['commit'][:7]} hook={'ok' if hooks['ok'] else 'FAIL'} "
          f"tests={'ok' if good_tests else 'check'} cli={'ok' if cli['path'] else 'missing'} "
          f"login={'yes' if cli['logged_in'] else 'no'}")
    return 0 if hooks["ok"] and good_tests else 1


def cmd_status(args: argparse.Namespace) -> int:
    sdir = state_dir()
    state = load_state(sdir)
    if not state:
        print(f"尚未安裝：找不到 {sdir / STATE_FILE}。先跑 install。")
        return 1
    ws = Path(state["workspace"]["path"])
    local = git(["rev-parse", "HEAD"], ws).stdout.strip() if ws.is_dir() else ""
    print(f"審核模型在哪跑：{state['reviewer']}  安裝時間：{state['installed_at']}")
    print(f"工作資料夾：{ws}  本機 commit {local[:7] or '（資料夾不見了）'}")
    remote = run(["git", "ls-remote", REPO_URL, "HEAD"], timeout=30)
    if remote:
        head = remote.split()[0]
        print("上游狀態：" + ("已是最新" if head == local else f"上游有新 commit {head[:7]}：重跑 install 會先列出變更，讀過、使用者同意後才加 --accept-upstream"))
    print(f"venv：{'在' if Path(state['venv']).is_file() else '不見了'}（{state['venv']}）")
    hooks = hook_check(ws, sdir) if ws.is_dir() else {"ok": False}
    print(f"防讀取 hook 實測：{hook_summary(hooks)}" + ("" if hooks["ok"] else "（不完整，重跑 install）"))
    trusted = codex_trusted(ws)
    print("Codex 信任這個工作資料夾：" + {True: "是", False: "否", None: "找不到 Codex 設定"}[trusted]
          + f"。{CODEX_HOOK_NOTE}")
    cli = colab_info()
    print(f"Colab CLI：{cli['path'] or '沒裝'}；登入：{'已登入（token 在）' if cli['logged_in'] else '還沒登入'}")
    quant = apple_quant(detect_ram_gb())
    if quant:
        print("Apple Silicon 本機審核：" + local_summary(quant))
    return 0 if hooks["ok"] else 1


def bridge_subcommand(rest: list[str]) -> tuple[int | None, str | None]:
    """Index of the bridge.py subcommand, or (None, reason).

    Only the exact global option --config PATH / --config=PATH may come before it. Upstream argparse also
    accepts abbreviations (--conf, --c), so `--conf x.json start` would rent a VM while looking harmless:
    any other option before the subcommand is refused instead of guessed.
    """
    i = 0
    while i < len(rest):
        tok = rest[i]
        if tok == "--config":
            i += 2
            continue
        if tok.startswith("--config="):
            i += 1
            continue
        if tok in ("-h", "--help"):
            return i, None
        if tok.startswith("-"):
            return None, f"子指令前只接受完整的 --config 路徑，看到 {tok}（縮寫或其他選項一律不放行）"
        return i, None
    return None, None


def option_hits(args: list[str], name: str) -> list[str | None]:
    """Every value given for a long option, in order, read the way upstream argparse reads it.

    Matches the exact name, any abbreviation of it (--crit for --criteria, --ros for --roster) and the
    --name=value form; stops at "--". A flag without a value (or at the end of the line) gives None.
    """
    hits: list[str | None] = []
    for k, tok in enumerate(args):
        if tok == "--":
            break
        key, eq, value = tok.partition("=")
        if len(key) >= 3 and key.startswith("--") and name.startswith(key):
            hits.append(value if eq else (args[k + 1] if k + 1 < len(args) else None))
    return hits


def option_given(args: list[str], name: str) -> tuple[bool, str | None]:
    """Whether a long option is present, and its value. Like argparse, the last occurrence wins."""
    hits = option_hits(args, name)
    return (True, hits[-1]) if hits else (False, None)


def repeated_option(args: list[str], names: tuple[str, ...]) -> str | None:
    """The first guarded option given more than once. argparse keeps the last value, so a harmless first value
    could pass a check while the second one is what runs: a repeated guarded option is refused, not guessed."""
    return next((n for n in names if len(option_hits(args, n)) > 1), None)


def bridge_config(ws: Path, before: list[str]) -> tuple[Path | None, str | None]:
    """The config file upstream bridge.py will read (it resolves --config from its working folder, the
    workspace), or (None, reason to stop). Without --config it is the workspace config.json."""
    vals = [t.split("=", 1)[1] if t.startswith("--config=") else (before[k + 1] if k + 1 < len(before) else "")
            for k, t in enumerate(before) if t == "--config" or t.startswith("--config=")]
    if len(vals) > 1:
        return None, "--config 給了不只一次（上游只用最後一個，檢查會看錯檔），只留一個"
    if not vals:
        return ws / "config.json", None
    cfg = (ws / vals[0]).resolve()
    if not vals[0] or not cfg.is_file():
        return None, f"--config 指的設定檔不存在：{vals[0] or '（空白）'}"
    return cfg, None


def endpoint_problem(endpoint: str) -> tuple[bool, str | None]:
    """(stays on this machine, reason it cannot be used). The reviewer has to be an OpenAI-compatible server."""
    host = (urllib.parse.urlparse(endpoint).hostname or "").lower()
    if host not in LOOPBACK:
        return False, None
    url = endpoint.rstrip("/") + "/models"
    try:
        with LOCAL_OPENER.open(url, timeout=5) as resp:
            data = json.loads(resp.read(200000).decode("utf-8", "replace"))
        if isinstance(data, dict) and isinstance(data.get("data"), list):
            return True, None
        why = "回應不是 OpenAI 相容的模型清單"
    except Exception as exc:
        why = type(exc).__name__
    return True, (f"{endpoint} 不是可用的審核伺服器（GET /models：{why}）。127.0.0.1:8000 常被別的服務佔用"
                  "（例如 Google Workspace MCP）；請使用者把審核伺服器開在別的埠，例如 "
                  "--endpoint http://127.0.0.1:8012/v1。")


FIXED_WORDS = ("text", "image", "video", "audio", "table", "pass", "fail", "review", "error", "skipped", "asr_failed",
               "review_for_user.csv", "details.jsonl", "transcripts.jsonl", "results_safe.jsonl", "mapping.json",
               "summary.json", "bundle.zip", "progress.json", "worker.log", "cli.log", "make_fake_data.py",
               "deidentify.py", "score_fake.py")   # what upstream itself prints; never a person's name
SAFE_NAME = re.compile(r"^(r\d{8}_\d{6}.*|item_\d+.*|inbox|runs|out|logs|deid|tmp|\..*)$", re.I)


def sensitive_names(ws: Path, extra_dirs: list[Path], cfg: Path | None = None) -> list[str]:
    """File and folder names from private/ (and an --inbox outside it) that must not reach the agent.

    With bridge --config, the private folder that config names is masked too (as well as the default one).
    """
    roots = list(dict.fromkeys([private_dir(ws), private_dir(ws, cfg)]))
    public = set()
    for pub in dict.fromkeys([public_dir(ws), public_dir(ws, cfg)]):
        for base, dirs, files in os.walk(pub):
            public.update(dirs + files)
    names: set[str] = set()
    for top in extra_dirs:  # a folder the user named (e.g. the source folder of deidentify) can itself carry a name
        if top.name and top.name not in public and not SAFE_NAME.match(top.name) and len(top.name) >= 2:
            names.add(top.name)
    for top in [*roots, *extra_dirs]:
        for base, dirs, files in os.walk(top):
            for n in dirs + files:
                if n in public or SAFE_NAME.match(n):
                    continue
                names.add(n)
                stem = n.rsplit(".", 1)[0]
                if len(stem) >= 3 and stem != n:
                    names.add(stem)
            if len(names) > 50000:
                break
    # A name that only occurs inside upstream's fixed words (folder "vid" in "video") would garble the output
    # without hiding anything: those are left as they are.
    return sorted((n for n in names if not any(n in w for w in FIXED_WORDS)), key=len, reverse=True)


HEADER_WORDS = {"check", "lint", "preview", "pack", "start", "run", "submit", "results", "restore", "stop", "status",
                "fetch-logs"}   # upstream bridge subcommands: shown as they are in the masked header


# Every option the upstream tools (bridge.py, local/*.py) and this script accept; upstream has no short options
# besides argparse's own -h.
KNOWN_OPTIONS = ("--config", "--criteria", "--inbox", "--local", "--endpoint", "--model", "--asr", "--deid-map",
                 "--roster", "--out", "--yes", "--help")


def header_arg(arg: str, pattern) -> str:
    """One argument of the masked header. Only a subcommand word or a known option name (abbreviations as argparse
    accepts them) stays as written; a value after "=" and anything else, e.g. "-i王小明", is masked like any output."""
    if not pattern or arg in HEADER_WORDS:
        return arg
    name, eq, value = arg.partition("=")
    if arg.startswith("--") and len(name) >= 3 and any(o.startswith(name) for o in KNOWN_OPTIONS) or name == "-h":
        return name + eq + pattern.sub("<已遮蔽>", value) if eq else name
    return pattern.sub("<已遮蔽>", arg)


def upstream_inbox(ws: Path, inbox: str) -> Path:
    """The folder upstream pack reads for --inbox: Path(value).resolve() run from the workspace, so "~" is not
    expanded (the shell does that before it gets here when it is unquoted)."""
    return (ws / inbox).resolve()


def run_masked(cmd: list[str], ws: Path, extra_dirs: list[Path], collect: list[str] | None = None,
               cfg: Path | None = None, header: tuple[str, list[str], str] | None = None) -> int:
    """Run an upstream tool and pass on what it prints with private/ names replaced by <已遮蔽>.

    Upstream error messages can quote a path inside private/ (for example a permission error while
    packing), which would put a student's file name in front of the agent. `collect` receives the masked lines.
    `header` = (fixed prefix, arguments, suffix) of this script's own "[data-review-bridge] …" line, which repeats
    the arguments: those are masked the same way, except bare option names (--inbox) and the subcommand words this
    script itself checked, so a private folder called "fake" does not turn "score_fake" into "score_<已遮蔽>".
    """
    names = sensitive_names(ws, extra_dirs, cfg)
    pattern = re.compile("|".join(re.escape(n) for n in names)) if names else None
    if header is not None:
        prefix, args, suffix = header
        shown_args = [header_arg(a, pattern) for a in args]
        print(" ".join([prefix, *shown_args]) + suffix, flush=True)
    stdin = None if sys.stdin and sys.stdin.isatty() else subprocess.DEVNULL
    proc = subprocess.Popen(cmd, cwd=str(ws), env=tool_env(), stdin=stdin, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
    assert proc.stdout is not None
    for line in proc.stdout:
        shown = pattern.sub("<已遮蔽>", line) if pattern else line
        if collect is not None:
            collect.append(shown)
        print(shown, end="", flush=True)
    proc.stdout.close()
    return proc.wait()


# ---------------------------------------------------------------- checks after upstream steps
# Upstream gaps these close (all found by reading bridge.py / worker.py / local/*.py at 7bb8f93):
# - a crashed or partly rejected batch is published with fewer results than items, and nothing says so;
# - a video whose speech-to-text failed is still judged, from its frames alone;
# - run --local leaves speech-to-text off unless --asr is given, so every recording reads as silence;
# - stop prints "released" without checking that the session is gone;
# - make_fake_data deletes its --out folder before writing; deidentify copies .pdf / .xlsx unchanged, replaces names
#   only from a roster, and never touches addresses.

ITEM_ID = re.compile(r"^item_\d{4,6}$")
DEID_UNTOUCHED = {".pdf", ".xlsx"}   # reviewed as text, but upstream deidentify copies them as they are


def config_root(ws: Path, cfg: Path | None, key: str, default: str) -> Path:
    """public_root / private_root of a config, resolved from the config's own folder as upstream Ctx does."""
    path = cfg or ws / "config.json"
    return (path.parent / load_json(path).get(key, default)).resolve()


def public_dir(ws: Path, cfg: Path | None = None) -> Path:
    return config_root(ws, cfg, "public_root", "public")


def option_values(args: list[str], name: str) -> list[str]:
    """Every value of a repeatable long option (exact name, abbreviation or --name=value)."""
    return [v for v in option_hits(args, name) if v is not None]


def result_gaps(ws: Path, run_id: str, cfg: Path | None = None) -> list[str]:
    """Warnings (ids only) about a reviewed batch: items without a result, videos judged without their speech."""
    if not RUN_ID.match(run_id or ""):
        return []
    pub = public_dir(ws, cfg) / "runs" / run_id
    summ = load_json(pub / "summary.json")
    if "verdicts" not in summ:  # packed but not reviewed yet
        return []
    try:
        lines = (pub / "results_safe.jsonl").read_text(encoding="utf-8").splitlines()
    except OSError:
        lines = []
    got: dict[str, dict] = {}
    for line in lines:
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if isinstance(rec, dict) and ITEM_ID.match(str(rec.get("id", ""))):
            got[rec["id"]] = rec
    warnings = []
    total = summ.get("items")
    if isinstance(total, int) and len(got) < total:
        missing = sorted({f"item_{i:04d}" for i in range(1, total + 1)} - set(got))
        shown = ", ".join(missing[:40]) + (" …" if len(missing) > 40 else "")
        warnings.append(f"⚠ {total - len(got)}/{total} 筆沒有結果（審核中斷，或結果格式不合被丟掉），"
                        f"不能當成通過，要重跑或請使用者自己看：{shown}")
    deaf = deaf_videos(ws, run_id, got, cfg)
    if deaf:
        warnings.append(f"⚠ 這幾筆影片的語音辨識失敗，判定只看了畫面，聲音裡的個資沒有審到，請當成待人工："
                        f"{', '.join(deaf)}")
    marked = load_json(pub / "summary.json").get(BRIDGE_KEY, {}).get("asr_failed_videos") or {}
    if marked:
        warnings.append(f"⚠ 這幾筆影片的語音辨識失敗，上游只看畫面就判了通過或待人工，已改判 error（asr_failed）；"
                        f"原判定記在 summary.json 的 {BRIDGE_KEY}。要重跑語音辨識或請使用者自己看：{', '.join(sorted(marked))}")
    return warnings


# ---------------------------------------------------------------- re-judging videos whose speech-to-text failed
# Upstream worker.py (7bb8f93) judges such a video from its frames alone and may publish "pass". Arry decided
# (2026-11-30) these become verdict "error" / error "asr_failed", the code upstream already uses for recordings.
# Upstream's files keep their format: results_safe.jsonl records keep exactly the whitelisted fields, summary.json
# gets one extra key, details.jsonl (private) gets "original_verdict". private/runs/<id>/out/results_safe.jsonl,
# the worker's own output, is left as written, so the first verdict can always be traced.

BRIDGE_KEY = "data_review_bridge"
REJUDGE = ("pass", "review")


def deaf_videos(ws: Path, run_id: str, got: dict, cfg: Path | None = None) -> list[str]:
    """Video ids judged pass / review although their transcript is null or missing from transcripts.jsonl.

    --asr none writes "" for every video (frames only by choice, warned before the run), so that is not a failure.
    Without the private out/ folder nothing can be told, and nothing is reported."""
    out = private_dir(ws, cfg) / "runs" / run_id / "out"
    if not out.is_dir():
        return []
    heard: dict[str, object] = {}
    try:
        tlines = (out / "transcripts.jsonl").read_text(encoding="utf-8").splitlines()
    except OSError:
        tlines = []
    for line in tlines:
        try:
            t = json.loads(line)
        except ValueError:
            continue
        if isinstance(t, dict):
            heard[str(t.get("id"))] = t.get("transcript")
    return sorted(i for i, r in got.items()
                  if r.get("type") == "video" and r.get("verdict") in REJUDGE and heard.get(i) is None)


def rewrite_jsonl(path: Path, change, ascii_only: bool = False) -> None:
    """Apply change(record) -> record | None to every JSON line; unparsable lines stay as they are.
    ascii_only matches how upstream wrote the file (results_safe.jsonl: json.dumps defaults)."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return
    new = []
    for line in lines:
        try:
            r = json.loads(line)
        except ValueError:
            new.append(line)
            continue
        r2 = change(r) if isinstance(r, dict) else None
        new.append(line if r2 is None else json.dumps(r2, ensure_ascii=ascii_only))
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text("".join(x + "\n" for x in new), encoding="utf-8")
    os.replace(tmp, path)


def mark_deaf_videos(ws: Path, run_id: str, cfg: Path | None = None) -> dict[str, str]:
    """Re-judge videos whose speech-to-text failed as error / asr_failed. Returns {id: original verdict} for every
    video so marked in this batch (earlier calls included); safe to call again."""
    if not RUN_ID.match(run_id or ""):
        return {}
    pub = public_dir(ws, cfg) / "runs" / run_id
    summ = load_json(pub / "summary.json")
    if "verdicts" not in summ:
        return {}
    got: dict[str, dict] = {}
    try:
        for line in (pub / "results_safe.jsonl").read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if isinstance(r, dict) and ITEM_ID.match(str(r.get("id", ""))):
                got[r["id"]] = r
    except OSError:
        return {}
    ours = summ.get(BRIDGE_KEY) if isinstance(summ.get(BRIDGE_KEY), dict) else {}
    before = ours.get("asr_failed_videos") or {}
    # an earlier mark stays only while the published record still carries it (a re-run republishes fresh results)
    marked = {i: v for i, v in before.items() if isinstance(v, dict) and got.get(i, {}).get("type") == "video"
              and got[i].get("verdict") == "error" and got[i].get("error") == "asr_failed"}
    new = {i: got[i]["verdict"] for i in deaf_videos(ws, run_id, got, cfg)}
    if not new and marked == before:
        return {i: v.get("original_verdict") for i, v in marked.items()}

    def to_error(r):
        if r.get("id") in new and r.get("verdict") in REJUDGE:
            return {**r, "verdict": "error", "error": "asr_failed"}
        return None

    def to_error_kept(r):
        r2 = to_error(r)
        return r2 and {**r2, "original_verdict": r["verdict"]}

    rewrite_jsonl(pub / "results_safe.jsonl", to_error, ascii_only=True)   # same keys as upstream's safe_record, nothing added
    rewrite_jsonl(private_dir(ws, cfg) / "runs" / run_id / "out" / "details.jsonl", to_error_kept)
    for i, v in new.items():
        marked[i] = {"original_verdict": v, "reason": "video_asr_failed"}
    counts: dict[str, int] = {}
    for r in got.values():
        v = "error" if r["id"] in new else r.get("verdict")
        counts[v] = counts.get(v, 0) + 1
    summ["verdicts"] = dict(sorted(counts.items()))
    summ[BRIDGE_KEY] = {**ours, "asr_failed_videos": dict(sorted(marked.items()))}
    save_json(pub / "summary.json", summ)
    return {i: v["original_verdict"] for i, v in sorted(marked.items())}


FAKE_ANSWERS = ".expected.json"   # make_fake_data's answer key; meant to stay out of the bundle


def hidden_skipped(inbox: Path) -> tuple[int, list[str]]:
    """Files upstream pack drops without counting (name starts with "." or "~$"): (count, labels).
    Labels carry only the kind and a plain extension, never the name, e.g. "Office 暫存檔 .docx×1"."""
    kinds: dict[str, int] = {}
    if inbox.is_dir():
        for f in inbox.rglob("*"):
            if not f.is_file() or not f.name.startswith((".", "~$")) or f.name == FAKE_ANSWERS:
                continue
            kind = "Office 暫存檔" if f.name.startswith("~$") else "隱藏檔"
            rest = f.name[2:] if kind == "Office 暫存檔" else f.name[1:]
            ext = Path(rest).suffix.lower() if "." in rest else ""
            ext = ext if re.fullmatch(r"\.[a-z0-9]{1,10}", ext) else ("（無副檔名）" if not ext else "（其他）")
            label = kind + (f" {ext}" if ext.startswith(".") else ext)
            kinds[label] = kinds.get(label, 0) + 1
    return sum(kinds.values()), [f"{k}×{n}" for k, n in sorted(kinds.items())]


def report_hidden(ws: Path, inbox: Path, run_id: str | None, cfg: Path | None = None) -> None:
    """After pack / submit: add the hidden and Office temporary files to upstream's 略過 N, and record it."""
    n, labels = hidden_skipped(inbox)
    if not n:
        return
    sp = public_dir(ws, cfg) / "runs" / run_id / "summary.json" if run_id else None
    summ = load_json(sp) if sp else {}
    up = summ.get("skipped_files")
    total = f"；略過合計 {up + n} 個（上游報的 {up} 個加這 {n} 個）" if isinstance(up, int) else ""
    print(f"[data-review-bridge] ⚠ 另有 {n} 個以「.」或「~$」開頭的檔案沒有打包，上游的「略過」沒算到它們："
          f"{'、'.join(labels)}{total}。多半是隱藏檔或 Office 暫存檔；若有使用者要審的檔，請使用者自己改名後重新打包。",
          flush=True)
    if summ:
        ours = summ.get(BRIDGE_KEY) if isinstance(summ.get(BRIDGE_KEY), dict) else {}
        summ[BRIDGE_KEY] = {**ours, "skipped_hidden_files": n, "skipped_hidden_kinds": labels}
        if isinstance(up, int):
            summ[BRIDGE_KEY]["skipped_total"] = up + n
        save_json(sp, summ)


def report_gaps(ws: Path, run_id: str, cfg: Path | None = None) -> bool:
    mark_deaf_videos(ws, run_id, cfg)
    gaps = result_gaps(ws, run_id, cfg)
    for g in gaps:
        print(f"[data-review-bridge] {g}", flush=True)
    return bool(gaps)


def asr_off_problem(ws: Path, run_id: str | None = None, criteria: list[str] = (),
                    cfg: Path | None = None) -> tuple[str | None, str | None]:
    """(reason to stop, warning) when a batch would be reviewed with speech-to-text off."""
    types: dict = {}
    if run_id:
        types.update(load_json(public_dir(ws, cfg) / "runs" / run_id / "summary.json").get("by_type") or {})
    for f in criteria:
        p = Path(f) if Path(f).is_absolute() else ws / f
        for t in load_json(p).get("applies_to") or []:
            types[t] = types.get(t, 0) or 1
    if types.get("audio"):
        return ("這批有錄音，但語音辨識是關的（上游 --local 預設 --asr none）：每段錄音都會被當成沒有人聲、直接通過。"
                "Apple Silicon 改用 review <run_id>；其他電腦的本機路線還不能審錄音，把錄音拿掉或改走 Colab。"), None
    if types.get("video"):
        return None, "這批有影片，語音辨識是關的：只看畫面，影片聲音裡念出的個資不會被審到。"
    return None, None


def session_still_up(ws: Path, cfg: Path | None = None) -> bool | None:
    """After bridge stop: is the Colab session still listed? None when it cannot be checked."""
    exe = colab_info()["path"]
    if not exe:
        return None
    name = load_json(cfg or ws / "config.json").get("session_name", "review")
    try:
        done = subprocess.run([exe, "sessions"], capture_output=True, text=True, timeout=180, env=tool_env(),
                              stdin=subprocess.DEVNULL, encoding="utf-8", errors="replace")
    except (OSError, subprocess.SubprocessError):
        return None
    if done.returncode != 0:
        return None
    return f"[{name}]" in (done.stdout + done.stderr)


def fake_out_problem(ws: Path, args: list[str]) -> str | None:
    """Upstream make_fake_data removes its --out folder first (shutil.rmtree, no trash): only a folder that is
    missing or holds an earlier fake dataset (.expected.json) may be used."""
    _, out = option_given(args, "--out")
    priv = private_dir(ws)
    target = (ws / out).resolve() if out else (priv / "inbox" / "fake").resolve()
    if not target.exists():
        return None
    guarded = {ws.resolve(), priv, priv / "inbox", priv / "runs", Path.home().resolve()}
    if target in guarded or any(target in g.parents for g in guarded):
        return f"--out 指到工作資料夾、private/、inbox 或家目錄這一層（{target.name}），上游會整個刪掉再寫假資料"
    if not (target / ".expected.json").is_file():
        return (f"--out 資料夾已存在，而且不是之前做的假資料（裡面沒有 .expected.json）；上游會先整個刪掉它（不進垃圾桶）。"
                "換一個不存在的資料夾，或不加 --out")
    return None


DEID_VALUE_OPTS = ("--roster", "--out")


def deid_source(ws: Path, args: list[str]) -> Path | None:
    """The SRC_DIR of upstream deidentify: the first positional that is not the value of --roster / --out
    (written in full, abbreviated like --ros, or as --roster=value)."""
    skip = False
    for k, a in enumerate(args):
        if skip:
            skip = False
            continue
        if a == "--":
            return (ws / args[k + 1]).resolve() if k + 1 < len(args) else None
        if a.startswith("-"):
            key = a.partition("=")[0]
            skip = "=" not in a and len(key) >= 3 and any(o.startswith(key) for o in DEID_VALUE_OPTS)
            continue
        return (ws / a).resolve()  # upstream resolves it from its working folder, the workspace
    return None


def deid_notes(ws: Path, args: list[str]) -> list[str]:
    """What upstream deidentify leaves as it was, so nobody takes its output as fully de-identified."""
    notes = []
    root = deid_source(ws, args)
    if root:
        n = sum(1 for p in root.rglob("*") if p.is_file() and p.suffix.lower() in DEID_UNTOUCHED) if root.is_dir() else 0
        if n:
            notes.append(f"⚠ 有 {n} 個 PDF／Excel 檔沒有去識別化（上游只處理 txt、md、csv、tsv、json、docx），"
                         "原樣複製後仍會被當成文字送審；先轉成文字檔再去識別化，或改用 deid 技能")
    if not option_given(args, "--roster")[0]:
        notes.append("⚠ 沒有給 --roster：姓名、學號不會被換掉，只換身分證、手機、有連字號的市話與信箱")
    notes.append("提醒：地址一律不會被換掉；docx 裡被格式切開的姓名（例如姓氏加粗）也可能漏掉。要徹底去識別化用 deid 技能")
    return notes


def runtime() -> tuple[dict, Path, list[str]] | None:
    state = load_state(state_dir())
    if not state:
        print("STOP：還沒安裝，先跑 install。")
        return None
    ws = Path(state["workspace"]["path"])
    vpy = Path(state["venv"])
    py = [str(vpy)] if vpy.is_file() else find_python()
    if not ws.is_dir() or not py:
        print("STOP：工作資料夾或 Python 3.10+ 不見了，重跑 install。")
        return None
    return state, ws, py


def cmd_bridge(rest: list[str]) -> int:
    approved = "--yes" in rest
    rest = [t for t in rest if t != "--yes"]
    idx, refused = bridge_subcommand(rest)
    if refused:
        print(f"STOP：{refused}。")
        return 2
    if idx is None:
        print("用法：bridge [--config 檔案] <check|lint|preview|pack|start|run|submit|results|restore|stop|status|fetch-logs> "
              "[參數] [--yes]")
        return 2
    sub = rest[idx]
    rt = runtime()
    if not rt:
        return 2
    state, ws, py = rt
    cfg, problem = bridge_config(ws, rest[:idx])
    if problem:
        print(f"STOP：{problem}。")
        return 2
    after = rest[idx + 1:]
    dup = repeated_option(after, ("--endpoint", "--asr", "--inbox", "--model", "--deid-map"))
    if dup:
        print(f"STOP：{dup} 給了不只一次；上游只用最後一個，檢查可能看的是另一個值。只留一個再執行。")
        return 2
    local = sub in ("run", "submit") and option_given(after, "--local")[0]
    if local:
        given, endpoint = option_given(after, "--endpoint")
        endpoint = endpoint or DEFAULT_ENDPOINT
        stays, problem = endpoint_problem(endpoint)
        if not stays and not approved:
            host = urllib.parse.urlparse(endpoint).hostname or endpoint
            print(f"STOP：--endpoint 指向 {host}，不在這台電腦上，資料會送到那台機器。"
                  "先告訴使用者資料會送到哪裡、取得同意後，同一行加 --yes 再執行。")
            return 3
        if problem:
            print(f"STOP：{problem}")
            return 2
        if (option_given(after, "--asr")[1] or "none") != "real":
            run_id = next((t for t in after if RUN_ID.match(t)), None) if sub == "run" else None
            stop, warn = asr_off_problem(ws, run_id, option_values(after, "--criteria"), cfg)
            if stop:
                print(f"STOP：{stop}")
                return 2
            if warn:
                print(f"[data-review-bridge] ⚠ {warn}", flush=True)
    if sub in COLAB_CMDS and not local:
        cli = colab_info()
        if not cli["path"]:
            print(f"STOP：找不到 colab 指令；重跑 install（或 uv tool install {COLAB_PACKAGE}）。")
            return 2
        if not cli["logged_in"]:
            print("STOP：Colab CLI 還沒登入。請使用者自己在終端機執行 colab usage，把印出的授權網址貼到瀏覽器，"
                  "選有運算單元的帳號、按允許，再把授權碼貼回終端機。")
            return 2
    if sub in BILLABLE and not local and not approved:
        print(f"STOP：{sub} 會花 Colab 運算單元、並把資料送出這台電腦。{COST_NOTE}。{DATA_NOTE}。"
              "把這些告訴使用者、取得同意後，同一行加 --yes 再執行。")
        return 3
    cmd = py + [str(ws / "bridge" / "bridge.py")] + rest
    inbox = option_given(after, "--inbox")[1]
    given_id = next((t for t in after if RUN_ID.match(t)), None)
    if sub in ("results", "restore") and given_id:  # so upstream's table and the user's CSV show the re-judged videos
        mark_deaf_videos(ws, given_id, cfg)
    shown: list[str] = []
    inbox_dir = upstream_inbox(ws, inbox) if inbox else private_dir(ws, cfg) / "inbox"
    code = run_masked(cmd, ws, [inbox_dir] if inbox else [], collect=shown, cfg=cfg,
                      header=("[data-review-bridge] bridge.py", rest, ""))
    packed_id = next((m.group(0) for line in shown for m in [re.search(r"\br\d{8}_\d{6}\b", line)] if m), None)
    if sub in ("pack", "submit"):
        report_hidden(ws, inbox_dir, packed_id, cfg)
    if sub in ("run", "submit", "results"):
        run_id = packed_id if sub == "submit" else given_id  # submit: the run id only exists once pack printed it
        if run_id and report_gaps(ws, run_id, cfg) and code == 0:
            code = 1
    if sub == "stop":  # also when upstream stop failed: the machine may still be up and billing
        up = session_still_up(ws, cfg)
        if up:
            print("[data-review-bridge] ⚠ 上游說已釋放，但 colab sessions 仍列出這台機器，還在花單元："
                  "再跑一次 bridge stop；還在就請使用者到 Colab 網頁的「管理工作階段」手動關掉。", flush=True)
            code = 1
        elif up is False:
            print("[data-review-bridge] 已確認 Colab 上沒有這台機器了。", flush=True)
        else:
            print("[data-review-bridge] 無法用 colab sessions 確認機器已關，請使用者到 Colab 網頁確認。", flush=True)
        print("[data-review-bridge] Colab 的扣款會延後更新，上面的餘額可能還沒扣完這次的用量。", flush=True)
    if sub in BILLABLE and not local:
        print("[data-review-bridge] 提醒：審核做完就執行 bridge stop，回報剩餘單元。", flush=True)
    return code


def cmd_local(rest: list[str]) -> int:
    if not rest or rest[0] not in LOCAL_TOOLS:
        print(f"用法：local <{'|'.join(sorted(LOCAL_TOOLS))}> [參數]")
        return 2
    rt = runtime()
    if not rt:
        return 2
    _, ws, py = rt
    dup = repeated_option(rest[1:], ("--out", "--roster"))
    if dup:
        print(f"STOP：{dup} 給了不只一次；上游只用最後一個，檢查可能看的是另一個值。只留一個再執行。")
        return 2
    if rest[0] == "make_fake_data":
        problem = fake_out_problem(ws, rest[1:])
        if problem:
            print(f"STOP：{problem}。")
            return 2
    extra: list[Path] = []
    if rest[0] == "deidentify":  # the source folder is the user's raw data, often outside private/
        src = deid_source(ws, rest[1:])
        out = option_given(rest[1:], "--out")[1]
        extra = [p for p in (src, (ws / out).resolve() if out else None) if p]
    cmd = py + [str(ws / "local" / f"{rest[0]}.py")] + rest[1:]
    voice = zh_tw_voice() if rest[0] == "make_fake_data" and platform.system() == "Darwin" else None
    if voice:
        # Upstream only speaks with the Windows zh-TW voice; elsewhere the recordings are a test tone.
        cmd = py + [str(Path(__file__).resolve().parent / "mac_fake_data.py"), "--workspace", str(ws),
                    "--voice", voice] + rest[1:]
    code = run_masked(cmd, ws, extra, header=(f"[data-review-bridge] local/{rest[0]}.py", rest[1:],
                                              f"（錄音用 macOS 中文語音 {voice}）" if voice else ""))
    if rest[0] == "deidentify" and code == 0:
        for note in deid_notes(ws, rest[1:]):
            print(f"[data-review-bridge] {note}", flush=True)
    return code


def zh_tw_voice() -> str | None:
    """A built-in macOS voice for Taiwan Mandarin (Meijia when present).

    The list shows some voices as "Meijia" and others as "Meijia (中文（台灣）)" depending on the system language;
    `say -v Meijia` accepts the bare name either way."""
    out = run(["say", "-v", "?"]) if shutil.which("say") else None
    names = []
    for line in (out or "").splitlines():
        m = re.match(r"^(.+?)\s+zh_TW\s+#", line)
        if m:
            names.append(m.group(1).strip())
    if any(n.split(" ")[0] == "Meijia" for n in names):
        return "Meijia"
    return names[0] if names else None


# ---------------------------------------------------------------- Apple Silicon local reviewer

def models_dir() -> Path:
    return state_dir() / "models"


def load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def wanted_files(quant: str) -> list[tuple[str, str]]:
    """(repo, file) pairs: reviewer weights in the chosen quantization, its vision part, the speech model and its audio part."""
    out = []
    for key, m in LOCAL_MODELS.items():
        out += [(m["repo"], m["model"][quant if key == "reviewer" else "Q8_0"]), (m["repo"], m["mmproj"])]
    return out


def file_verified(name: str, records: dict) -> bool:
    """The file is there and is the one whose sha256 was checked (same size and modification time)."""
    rec = records.get(name) or {}
    try:
        st = (models_dir() / name).stat()
    except OSError:
        return False
    return bool(rec.get("ok")) and rec.get("size") == st.st_size and rec.get("mtime_ns") == st.st_mtime_ns


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            h.update(block)
    return h.hexdigest()


def hf_listing(repo: str) -> tuple[str, dict]:
    """(commit, {file: (size, sha256)}) for a public Hugging Face repo."""
    with urllib.request.urlopen(f"https://huggingface.co/api/models/{repo}?blobs=true", timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    files = {s["rfilename"]: (s.get("size") or 0, (s.get("lfs") or {}).get("sha256"))
             for s in data.get("siblings", []) if isinstance(s, dict) and s.get("rfilename")}
    return str(data.get("sha") or ""), files


def server_download(quant: str, approved: bool) -> int:
    mdir = models_dir()
    mdir.mkdir(parents=True, exist_ok=True)
    rec_path = mdir / MODELS_RECORD
    records = load_json(rec_path)
    listings: dict = {}
    todo = []
    for repo, name in wanted_files(quant):
        if file_verified(name, records):
            print(f"✓ {name}（已比對過 sha256）")
            continue
        if repo not in listings:
            try:
                listings[repo] = hf_listing(repo)
            except Exception as exc:  # noqa: BLE001
                print(f"STOP：查不到 Hugging Face 上 {repo} 的檔案清單（{type(exc).__name__}）；確認網路後重跑。")
                return 2
        commit, files = listings[repo]
        size, sha = files.get(name, (0, None))
        if not sha or not commit:
            print(f"STOP：{repo} 找不到 {name} 或它的 sha256；上游可能改了檔名，請先確認再更新本 skill。")
            return 2
        path = mdir / name
        if path.is_file() and path.stat().st_size == size:
            print(f"… 比對 {name} 的 sha256（{size / 1e9:.1f}GB）", flush=True)
            if sha256_of(path) == sha:
                st = path.stat()
                records[name] = {"repo": repo, "commit": commit, "size": size, "sha256": sha, "ok": True,
                                 "mtime_ns": st.st_mtime_ns,
                                 "verified_at": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
                save_json(rec_path, records)
                print(f"✓ {name}")
                continue
            print(f"✗ {name} 的 sha256 不符，會重新下載")
        todo.append((repo, commit, name, size, sha))
    if not todo:
        print(f"RESULT models=ok quant={quant} dir={mdir}")
        return 0
    total = sum(t[3] for t in todo) / 1e9
    print(f"要下載 {len(todo)} 個檔案，共約 {total:.1f}GB，存到 {mdir}（本機，不在雲端硬碟）：")
    for repo, commit, name, size, _ in todo:
        print(f"  {name}  {size / 1e9:.2f}GB  來源 https://huggingface.co/{repo}（commit {commit[:10]}，Apache-2.0）")
    if not approved:
        print("STOP：下載前先把上面的檔名、來源與大小告訴使用者，取得同意後同一行加 --yes 再執行。")
        return 3
    for repo, commit, name, size, sha in todo:
        path, part = mdir / name, mdir / (name + ".part")
        if path.exists():
            path.unlink()  # our own download whose checksum did not match
        print(f"… 下載 {name}（{size / 1e9:.1f}GB）", flush=True)
        done = subprocess.run(["curl", "-fL", "--retry", "5", "--retry-delay", "5", "-C", "-", "-sS", "-o", str(part),
                               f"https://huggingface.co/{repo}/resolve/{commit}/{name}"], stdin=subprocess.DEVNULL)
        if done.returncode != 0 or not part.is_file():
            print(f"STOP：{name} 下載失敗（curl 結束碼 {done.returncode}）；重跑會從斷點接著下載。")
            return 2
        if sha256_of(part) != sha:
            part.unlink()
            print(f"STOP：{name} 下載完的 sha256 和 Hugging Face 公布的不符，已刪掉；請稍後重跑。")
            return 2
        part.rename(path)
        st = path.stat()
        records[name] = {"repo": repo, "commit": commit, "size": size, "sha256": sha, "ok": True,
                         "mtime_ns": st.st_mtime_ns,
                         "verified_at": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
        save_json(rec_path, records)
        print(f"✓ {name}")
    print(f"RESULT models=ok quant={quant} dir={mdir}")
    return 0


def private_dir(ws: Path, cfg: Path | None = None) -> Path:
    return config_root(ws, cfg, "private_root", "private")


def proc_command(pid: int) -> str:
    return run(["ps", "-ww", "-p", str(pid), "-o", "command="]) or ""


def server_alive(info: dict | None) -> bool:
    """The recorded process is still a llama-server serving the recorded model file."""
    if not info or not info.get("pid"):
        return False
    cmd = proc_command(int(info["pid"]))
    return "llama-server" in cmd and str(info.get("model", "")) in cmd


def health(port: int) -> str:
    try:
        with LOCAL_OPENER.open(f"http://127.0.0.1:{port}/health", timeout=5) as resp:
            return "ok" if resp.status == 200 else f"http {resp.status}"
    except urllib.error.HTTPError as exc:
        return "loading" if exc.code == 503 else f"http {exc.code}"
    except Exception:  # noqa: BLE001
        return "down"


def port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(1)
        return s.connect_ex(("127.0.0.1", port)) == 0


def local_summary(quant: str) -> str:
    records = load_json(models_dir() / MODELS_RECORD)
    files = wanted_files(quant)
    have = sum(file_verified(name, records) for _, name in files)
    st = load_json(state_dir() / SERVER_RECORD)
    parts = [f"模型檔 {have}/{len(files)}（{quant}）"]
    for key in LOCAL_MODELS:
        info = st.get(key)
        parts.append(f"{key} 伺服器 " + (f"在跑（127.0.0.1:{info['port']}，{health(info['port'])}）"
                                         if server_alive(info) else "沒在跑"))
    return "；".join(parts)


def chat(port: int, body: dict, timeout: int = 600) -> dict:
    req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with LOCAL_OPENER.open(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def reviewer_selftest(port: int) -> str:
    """The same synthetic question the Colab VM asks after start-up; the answer must be yes. No user data."""
    schema = {"type": "object", "additionalProperties": False, "required": ["checks"], "properties": {"checks": {
        "type": "array", "minItems": 1, "maxItems": 1, "items": {
            "type": "object", "additionalProperties": False, "required": ["id", "answer", "reason"],
            "properties": {"id": {"type": "string", "enum": ["C1"]},
                           "answer": {"type": "string", "enum": ["yes", "no", "unsure"]},
                           "reason": {"type": "string", "maxLength": 200}}}}}}
    body = {"model": "reviewer", "temperature": 0, "max_tokens": 512,
            "messages": [{"role": "user", "content": '審核項目：C1：這段文字有提到顏色嗎？\n輸出 JSON：{"checks":[{"id":"C1",'
                          '"answer":"yes|no|unsure","reason":"..."}]}\n=== 資料開始 ===\n天空是藍色的。\n=== 資料結束 ==='}],
            "response_format": {"type": "json_schema", "json_schema": {"name": "review", "schema": schema, "strict": True}},
            "chat_template_kwargs": {"enable_thinking": False}}
    try:
        text = chat(port, body)["choices"][0]["message"].get("content") or ""
        return str(json.loads(text[text.find("{"):text.rfind("}") + 1])["checks"][0]["answer"])
    except Exception as exc:  # noqa: BLE001
        return f"error {type(exc).__name__}"


def asr_selftest(port: int) -> str:
    """Speak a fixed synthetic sentence with the macOS voice and check the local speech model hears it."""
    voice = zh_tw_voice()
    if not voice:
        return "skipped（沒有 macOS 中文語音）"
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import asr_llama  # noqa: E402  (standard library only)
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "selftest.wav"
        if run(["say", "-v", voice, "-o", str(wav), "--file-format=WAVE", "--data-format=LEI16@16000",
                "天空是藍色的"]) is None or not wav.is_file():
            return "skipped（say 失敗）"
        try:
            text = asr_llama.transcribe(f"http://127.0.0.1:{port}/v1", asr_llama.pad_tail(wav, Path(tmp)), None)
        except Exception as exc:  # noqa: BLE001
            return f"error {type(exc).__name__}"
    return "ok" if "天空" in text else "wrong"


def server_start(quant: str) -> int:
    exe = shutil.which("llama-server")
    if not exe:
        print("STOP：找不到 llama-server。macOS：brew install llama.cpp；裝好後重跑。")
        return 2
    rt = runtime()
    if not rt:
        return 2
    _, ws, _ = rt
    records = load_json(models_dir() / MODELS_RECORD)
    missing = [name for _, name in wanted_files(quant) if not file_verified(name, records)]
    if missing:
        print(f"STOP：模型檔還沒準備好（{'、'.join(missing)}）；先跑 server download --quant {quant}。")
        return 2
    logs = private_dir(ws) / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    rec_path = state_dir() / SERVER_RECORD
    st = load_json(rec_path)
    to_start = []
    for key, m in LOCAL_MODELS.items():  # check both before starting either, so a refusal leaves nothing running
        model = models_dir() / m["model"][quant if key == "reviewer" else "Q8_0"]
        info = st.get(key)
        if server_alive(info):
            if info.get("model") == str(model):
                print(f"{key} 伺服器已經在跑（127.0.0.1:{info['port']}），沿用")
                continue
            print(f"STOP：{key} 伺服器正在跑另一個模型檔；先 server stop 再重開。")
            return 2
        if port_in_use(m["port"]):
            print(f"STOP：127.0.0.1:{m['port']} 被別的程式佔用，不是這個 skill 開的伺服器；請使用者先關掉那個程式。")
            return 2
        to_start.append((key, m, model))
    # llama-server reads any option not on its command line from LLAMA_ARG_* variables (one of them opens a
    # peer-to-peer tunnel), so none of the caller's LLAMA_* settings are passed on.
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("LLAMA_")}
    env["HF_HUB_OFFLINE"] = "1"
    for key, m, model in to_start:
        # Bound to 127.0.0.1 only, no web page, no downloads: the data never leaves this computer.
        cmd = [exe, "-m", str(model), "--mmproj", str(models_dir() / m["mmproj"]), "--alias", key,
               "--port", str(m["port"]), *SERVER_FLAGS, *m["args"]]
        log = open(logs / f"llama-{key}.log", "a", encoding="utf-8")
        log.write(f"\n===== {dt.datetime.now().isoformat(timespec='seconds')} start\n")
        log.flush()
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                start_new_session=True, env=env)
        st[key] = {"pid": proc.pid, "port": m["port"], "model": str(model), "quant": quant if key == "reviewer" else "Q8_0",
                   "started_at": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
        save_json(rec_path, st)
        print(f"… 啟動 {key} 伺服器（127.0.0.1:{m['port']}，{model.name}）", flush=True)
    t0 = time.time()
    for key, m in LOCAL_MODELS.items():
        while True:
            state = health(m["port"])
            if state == "ok":
                break
            if not server_alive(st.get(key)) or time.time() - t0 > 1200:
                why = "啟動失敗" if not server_alive(st.get(key)) else "20 分鐘還沒準備好"
                print(f"STOP：{key} 伺服器{why}；記錄在 private/logs/llama-{key}.log（給使用者看）。"
                      "常見原因是記憶體不夠（先關掉其他大程式）或 llama.cpp 太舊（brew upgrade llama.cpp）。"
                      "已經起來的伺服器一併關掉，釋放記憶體：", flush=True)
                server_stop()
                return 2
            time.sleep(3)
    print(f"載入完成（{round(time.time() - t0)} 秒）", flush=True)
    rev = reviewer_selftest(LOCAL_MODELS["reviewer"]["port"])
    asr = asr_selftest(LOCAL_MODELS["asr"]["port"])
    print(f"自我測試（合成資料）：審核回答 {rev}（應為 yes）；語音辨識 {asr}")
    if asr.startswith("skipped"):
        print("  ! 語音辨識沒有實測，只確認了伺服器在回應；第一次請先跑假資料（local make_fake_data）再審真的錄音。")
    good = rev == "yes" and not asr.startswith(("error", "wrong"))
    print(f"RESULT server={'ok' if good else 'check'} quant={quant} "
          f"reviewer=http://127.0.0.1:{LOCAL_MODELS['reviewer']['port']}/v1 "
          f"asr=http://127.0.0.1:{LOCAL_MODELS['asr']['port']}/v1")
    print("用完執行 server stop 釋放記憶體。")
    return 0 if good else 1


def server_stop() -> int:
    rec_path = state_dir() / SERVER_RECORD
    st = load_json(rec_path)
    for key in LOCAL_MODELS:
        info = st.get(key)
        if not server_alive(info):
            print(f"{key} 伺服器：沒在跑")
            continue
        pid = int(info["pid"])
        try:
            os.kill(pid, signal.SIGTERM)
            for _ in range(30):
                if not server_alive(info):
                    break
                time.sleep(1)
            else:
                os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass  # it ended on its own in the meantime
        print(f"{key} 伺服器：已關閉（pid {pid}）")
    if rec_path.exists():
        rec_path.unlink()
    return 0


def cmd_server(rest: list[str]) -> int:
    p = argparse.ArgumentParser(prog="review_bridge_setup.py server")
    p.add_argument("action", choices=["download", "start", "stop", "status"])
    p.add_argument("--quant", choices=sorted(LOCAL_MODELS["reviewer"]["model"]),
                   help="reviewer quantization (default: Q8_0 with 64GB or more, Q4_K_M with 48-63GB)")
    p.add_argument("--yes", action="store_true", help="download: the user agreed to the listed files and sizes")
    a = p.parse_args(rest)
    if a.action == "stop":
        return server_stop()
    ram = detect_ram_gb()
    default = apple_quant(ram)
    if not default:
        print(f"STOP：這條本機路線只給 Apple Silicon、統一記憶體 {APPLE_MIN_RAM}GB 以上的 Mac（這台：{platform.system()} "
              f"{platform.machine()}，{ram}GB）。NVIDIA 顯卡自己起伺服器後用 bridge run <id> --local；其他電腦走 Colab。")
        return 2
    quant = a.quant or default
    if quant == "Q8_0" and ram < APPLE_Q8_RAM:
        print(f"STOP：Q8_0 要統一記憶體 {APPLE_Q8_RAM}GB 以上（這台 {ram}GB），請改用 --quant Q4_K_M。")
        return 2
    if a.action == "download":
        return server_download(quant, a.yes)
    if a.action == "start":
        return server_start(quant)
    print("Apple Silicon 本機審核：" + local_summary(quant))
    return 0


def cmd_review(rest: list[str]) -> int:
    p = argparse.ArgumentParser(prog="review_bridge_setup.py review")
    p.add_argument("run_id")
    p.add_argument("--asr", choices=["real", "none"], default="real",
                   help="none = skip speech-to-text (recordings are judged as having no speech)")
    p.add_argument("--concurrency", type=int, default=4, help="items in flight (the reviewer server has 4 slots)")
    a = p.parse_args(rest)
    if not RUN_ID.match(a.run_id):
        print("STOP：run_id 格式不對（像 r20261125_013000）。")
        return 2
    rt = runtime()
    if not rt:
        return 2
    _, ws, py = rt
    if a.asr == "none":
        stop, warn = asr_off_problem(ws, a.run_id)
        if stop:
            print(f"STOP：{stop.replace('Apple Silicon 改用 review <run_id>；', '先 server start 再用預設的 --asr real；')}")
            return 2
        if warn:
            print(f"[data-review-bridge] ⚠ {warn}", flush=True)
    if run(py + ["-c", "import pypdf, openpyxl, opencc"]) is None:
        print("STOP：venv 少了本機審核要的 pypdf／openpyxl／OpenCC（0.2.0 以前裝的 venv）；先重跑 install。")
        return 2
    st = load_json(state_dir() / SERVER_RECORD)
    rev, asr = st.get("reviewer"), st.get("asr")
    if not server_alive(rev) or health(rev["port"]) != "ok":
        print("STOP：本機審核伺服器沒在跑；先 server start（第一次先 server download）。")
        return 2
    endpoint = f"http://127.0.0.1:{rev['port']}/v1"
    _, problem = endpoint_problem(endpoint)
    if problem:
        print(f"STOP：{problem}")
        return 2
    asr_endpoint, launcher = "", ""
    if a.asr == "real":
        if not server_alive(asr) or health(asr["port"]) != "ok":
            print("STOP：語音辨識伺服器沒在跑；先 server start。這批沒有錄音或影片聲音要審時，可以加 --asr none。")
            return 2
        asr_endpoint = f"http://127.0.0.1:{asr['port']}/v1"
        launch = state_dir() / "asr-launcher.sh"
        launch.write_text("#!/bin/sh\nexec " + shlex.quote(py[0]) + " "
                          + shlex.quote(str(Path(__file__).resolve().parent / "asr_llama.py")) + ' "$@"\n', encoding="utf-8")
        launch.chmod(0o755)
        launcher = str(launch)
    cmd = py + [str(Path(__file__).resolve().parent / "local_review.py"), "--workspace", str(ws), a.run_id,
                "--endpoint", endpoint, "--asr", a.asr, "--asr-endpoint", asr_endpoint, "--asr-launcher", launcher,
                "--concurrency", str(max(1, a.concurrency))]
    print(f"[data-review-bridge] 本機審核 {a.run_id}（Apple Silicon，llama.cpp {rev.get('quant')}；語音辨識 "
          f"{'開' if a.asr == 'real' else '關'}）", flush=True)
    code = run_masked(cmd, ws, [])
    if report_gaps(ws, a.run_id) and code == 0:
        code = 1
    print("[data-review-bridge] 提醒：這批審完、不再審了就執行 server stop 釋放記憶體。", flush=True)
    return code


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    # bridge / local pass everything through untouched (the upstream tools have their own options).
    if argv[:1] == ["bridge"]:
        return cmd_bridge(argv[1:])
    if argv[:1] == ["local"]:
        return cmd_local(argv[1:])
    if argv[:1] == ["server"]:
        return cmd_server(argv[1:])
    if argv[:1] == ["review"]:
        return cmd_review(argv[1:])
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("bridge", help="run upstream bridge/bridge.py: bridge <args> [--yes]")
    sub.add_parser("local", help="run an upstream local/ tool: local <make_fake_data|deidentify|score_fake> <args>")
    sub.add_parser("server", help="Apple Silicon: server <download|start|stop|status> [--quant Q] [--yes]")
    sub.add_parser("review", help="Apple Silicon: review <run_id> [--asr real|none] [--concurrency N]")
    for name in ("detect", "install", "status"):
        p = sub.add_parser(name)
        if name in ("detect", "install"):
            p.add_argument("--workspace", type=expand_path, default=default_workspace(),
                           help=f"local folder for the upstream workspace (env DATA_REVIEW_HOME; default ~/{REPO_NAME})")
        if name == "install":
            p.add_argument("--dry-run", action="store_true")
            p.add_argument("--colab-cli", action="store_true", help="also install the Colab CLI on a local-capable machine")
            p.add_argument("--no-cli", action="store_true", help=f"never run uv tool install {COLAB_PACKAGE}")
            p.add_argument("--accept-upstream", action="store_true",
                           help="fast-forward to new upstream commits (only after the changes were read and agreed)")
    args = parser.parse_args(argv)
    return {"detect": cmd_detect, "install": cmd_install, "status": cmd_status}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_SCRIPTS_REVIEW_BRIDGE_SETUP_PY_932D7178FE

# data-review-bridge/tests/test_review_bridge_setup.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/data-review-bridge/tests/test_review_bridge_setup.py")"
cat > "{{SYNC_ROOT}}/skills/data-review-bridge/tests/test_review_bridge_setup.py" <<'AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_TESTS_TEST_REVIEW_BRIDGE_SETUP_PY_0E1B0BC6BE'
"""Offline tests for the checks review_bridge_setup.py adds around the upstream tools.

No network, no Colab, no models: the upstream bridge is replaced by a stub that prints what it was given, the
reviewer endpoint by a tiny local HTTP server, and colab_info() by a stub. Run:
  python3 -m unittest discover -s tests
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
spec = importlib.util.spec_from_file_location("rbs", SCRIPTS / "review_bridge_setup.py")
rbs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rbs)

STUB_BRIDGE = """import sys
from pathlib import Path
args = sys.argv[1:]
print("STUB " + " ".join(args))
if "submit" in args:
    print("打包完成 r20261130_120000：3 個項目")
if Path("stub_fail").exists():  # cwd is the workspace
    sys.exit(1)
"""


class Models(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        body = b'{"data":[{"id":"reviewer"}]}'
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.ws = (root / "ws").resolve()
        for d in ("bridge", "private/inbox", "private/runs", "public/runs", "criteria"):
            (self.ws / d).mkdir(parents=True)
        (self.ws / "config.json").write_text(json.dumps({"private_root": "private", "public_root": "public",
                                                         "session_name": "review"}), encoding="utf-8")
        (self.ws / "bridge" / "bridge.py").write_text(STUB_BRIDGE, encoding="utf-8")
        self.state = root / "state"
        self.state.mkdir()
        (self.state / "install-state.json").write_text(json.dumps(
            {"workspace": {"path": str(self.ws)}, "venv": sys.executable}), encoding="utf-8")
        self.env = mock_env({"DATA_REVIEW_STATE": str(self.state)})
        self.env.__enter__()
        self.saved_colab = rbs.colab_info

    def tearDown(self):
        rbs.colab_info = self.saved_colab
        self.env.__exit__(None, None, None)
        self.tmp.cleanup()

    def published(self, run_id, items, by_type, records, transcripts=None, reviewed=True):
        pub = self.ws / "public" / "runs" / run_id
        pub.mkdir(parents=True, exist_ok=True)
        summ = {"run_id": run_id, "items": items, "by_type": by_type}
        if reviewed:
            summ["verdicts"] = {}
        (pub / "summary.json").write_text(json.dumps(summ), encoding="utf-8")
        (pub / "results_safe.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
        if transcripts is not None:
            out = self.ws / "private" / "runs" / run_id / "out"
            out.mkdir(parents=True, exist_ok=True)
            (out / "transcripts.jsonl").write_text("".join(json.dumps(t) + "\n" for t in transcripts), encoding="utf-8")

    def call(self, argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = rbs.main(argv)
        return code, buf.getvalue()


@contextlib.contextmanager
def mock_env(values):
    old = {k: os.environ.get(k) for k in values}
    os.environ.update(values)
    try:
        yield
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def rec(i, typ="text", verdict="pass"):
    return {"id": f"item_{i:04d}", "type": typ, "criteria": "c", "verdict": verdict, "failed": [], "unsure": [],
            "error": None}


class FakeOut(Base):
    def test_missing_folder_is_fine(self):
        self.assertIsNone(rbs.fake_out_problem(self.ws, []))
        self.assertIsNone(rbs.fake_out_problem(self.ws, ["--out", "private/inbox/new_fake"]))

    def test_earlier_fake_dataset_may_be_replaced(self):
        d = self.ws / "private" / "inbox" / "fake"
        d.mkdir()
        (d / ".expected.json").write_text("{}", encoding="utf-8")
        self.assertIsNone(rbs.fake_out_problem(self.ws, []))

    def test_real_folder_is_refused(self):
        d = self.ws / "private" / "inbox" / "students"
        d.mkdir()
        (d / "a.txt").write_text("x", encoding="utf-8")
        self.assertIn("不是之前做的假資料", rbs.fake_out_problem(self.ws, ["--out", "private/inbox/students"]))
        self.assertIn("不是之前做的假資料", rbs.fake_out_problem(self.ws, ["--out=private/inbox/students"]))

    def test_inbox_workspace_and_home_are_refused_even_with_expected(self):
        (self.ws / "private" / "inbox" / ".expected.json").write_text("{}", encoding="utf-8")
        for out in ("private/inbox", "private", ".", str(Path.home())):
            self.assertIn("整個刪掉", rbs.fake_out_problem(self.ws, ["--out", out]), out)

    def test_local_command_stops_before_running_upstream(self):
        d = self.ws / "private" / "inbox" / "fake"
        d.mkdir()
        (d / "keep.txt").write_text("x", encoding="utf-8")
        code, out = self.call(["local", "make_fake_data"])
        self.assertEqual(code, 2)
        self.assertIn("STOP", out)
        self.assertTrue((d / "keep.txt").is_file())


class Deid(Base):
    def test_source_is_first_positional_not_option_value(self):
        self.assertEqual(rbs.deid_source(self.ws, ["--roster", "r.csv", "src"]), (self.ws / "src").resolve())
        self.assertEqual(rbs.deid_source(self.ws, ["src", "--out", "o"]), (self.ws / "src").resolve())
        self.assertIsNone(rbs.deid_source(self.ws, ["--roster", "r.csv"]))

    def test_notes_pdf_xlsx_and_roster(self):
        src = self.ws.parent / "raw"
        (src / "sub").mkdir(parents=True)
        for n in ("a.pdf", "sub/b.XLSX", "c.txt"):
            (src / n).write_text("x", encoding="utf-8")
        notes = "\n".join(rbs.deid_notes(self.ws, [str(src)]))
        self.assertIn("有 2 個 PDF／Excel", notes)
        self.assertIn("沒有給 --roster", notes)
        self.assertIn("地址", notes)
        notes = "\n".join(rbs.deid_notes(self.ws, ["--roster", "r.csv", str(src)]))
        self.assertNotIn("沒有給 --roster", notes)

    def test_source_folder_name_is_masked(self):
        src = self.ws.parent / "王小明的作業"
        src.mkdir()
        (src / "陳大文.txt").write_text("x", encoding="utf-8")
        names = rbs.sensitive_names(self.ws, [src])
        self.assertIn("王小明的作業", names)
        self.assertIn("陳大文", names)


class Gaps(Base):
    def test_not_reviewed_yet(self):
        self.published("r20261130_100000", 2, {"text": 2}, [], reviewed=False)
        self.assertEqual(rbs.result_gaps(self.ws, "r20261130_100000"), [])

    def test_complete_run_has_no_warning(self):
        self.published("r20261130_100000", 2, {"text": 2}, [rec(1), rec(2)])
        self.assertEqual(rbs.result_gaps(self.ws, "r20261130_100000"), [])

    def test_missing_items_are_named(self):
        self.published("r20261130_100000", 3, {"text": 3}, [rec(1)])
        g = rbs.result_gaps(self.ws, "r20261130_100000")
        self.assertEqual(len(g), 1)
        self.assertIn("2/3 筆沒有結果", g[0])
        self.assertIn("item_0002, item_0003", g[0])

    def test_video_without_speech_is_flagged(self):
        self.published("r20261130_100000", 3, {"video": 2, "audio": 1},
                       [rec(1, "video", "pass"), rec(2, "video", "fail"), rec(3, "audio", "error")],
                       transcripts=[{"id": "item_0001", "transcript": None}, {"id": "item_0002", "transcript": None},
                                    {"id": "item_0003", "transcript": None}])
        g = rbs.result_gaps(self.ws, "r20261130_100000")
        self.assertEqual(len(g), 1)
        self.assertIn("item_0001", g[0])
        self.assertNotIn("item_0002", g[0])   # already fail
        self.assertNotIn("item_0003", g[0])   # audio: upstream already marks asr_failed

    def test_bad_run_id(self):
        self.assertEqual(rbs.result_gaps(self.ws, "../x"), [])

    def test_results_command_turns_gap_into_exit_1(self):
        self.published("r20261130_100000", 2, {"text": 2}, [rec(1)])
        code, out = self.call(["bridge", "results", "r20261130_100000"])
        self.assertEqual(code, 1)
        self.assertIn("STUB results r20261130_100000", out)
        self.assertIn("item_0002", out)


class EndpointBase(Base):
    """Base plus a tiny local reviewer endpoint answering GET /models."""

    def setUp(self):
        super().setUp()
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), Models)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.endpoint = f"http://127.0.0.1:{self.srv.server_address[1]}/v1"

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        super().tearDown()


class AsrOff(EndpointBase):
    def test_problem_from_run_summary(self):
        self.published("r20261130_100000", 1, {"audio": 1}, [], reviewed=False)
        stop, warn = rbs.asr_off_problem(self.ws, "r20261130_100000")
        self.assertIn("錄音", stop)
        self.published("r20261130_110000", 1, {"video": 1, "text": 2}, [], reviewed=False)
        stop, warn = rbs.asr_off_problem(self.ws, "r20261130_110000")
        self.assertIsNone(stop)
        self.assertIn("影片", warn)

    def test_problem_from_criteria(self):
        (self.ws / "criteria" / "a.json").write_text(json.dumps({"applies_to": ["audio"]}), encoding="utf-8")
        stop, _ = rbs.asr_off_problem(self.ws, None, ["criteria/a.json"])
        self.assertIsNotNone(stop)

    def test_run_local_without_asr_is_stopped(self):
        self.published("r20261130_100000", 1, {"audio": 1}, [], reviewed=False)
        code, out = self.call(["bridge", "run", "r20261130_100000", "--local", "--endpoint", self.endpoint])
        self.assertEqual(code, 2)
        self.assertIn("STOP", out)
        self.assertNotIn("STUB", out)

    def test_run_local_with_real_asr_passes_the_gate(self):
        self.published("r20261130_100000", 1, {"audio": 1}, [], reviewed=False)
        code, out = self.call(["bridge", "run", "r20261130_100000", "--local", "--endpoint", self.endpoint,
                               "--asr", "real"])
        self.assertEqual(code, 0)
        self.assertIn("STUB run", out)

    def test_text_only_run_is_not_stopped(self):
        self.published("r20261130_100000", 1, {"text": 1}, [], reviewed=False)
        code, out = self.call(["bridge", "run", "r20261130_100000", "--local", "--endpoint", self.endpoint])
        self.assertEqual(code, 0)

    def test_submit_reads_run_id_from_output(self):
        (self.ws / "criteria" / "t.json").write_text(json.dumps({"applies_to": ["text"]}), encoding="utf-8")
        self.published("r20261130_120000", 3, {"text": 3}, [rec(1), rec(2)])
        code, out = self.call(["bridge", "submit", "--criteria", "criteria/t.json", "--local", "--endpoint",
                               self.endpoint])
        self.assertEqual(code, 1)
        self.assertIn("item_0003", out)

    def test_review_asr_none_with_audio_is_stopped(self):
        self.published("r20261130_100000", 1, {"audio": 1}, [], reviewed=False)
        code, out = self.call(["review", "r20261130_100000", "--asr", "none"])
        self.assertEqual(code, 2)
        self.assertIn("server start", out)


class Stop(Base):
    def fake_colab(self, listing):
        exe = Path(self.tmp.name) / "colab"
        exe.write_text("#!/bin/sh\necho '" + listing + "'\n", encoding="utf-8")
        exe.chmod(0o755)
        rbs.colab_info = lambda: {"path": str(exe), "logged_in": True}

    @unittest.skipIf(os.name == "nt", "shell stub")
    def test_session_still_listed(self):
        self.fake_colab("[review] G4 running")
        self.assertTrue(rbs.session_still_up(self.ws))
        code, out = self.call(["bridge", "stop"])
        self.assertEqual(code, 1)
        self.assertIn("仍列出這台機器", out)
        self.assertIn("延後更新", out)

    @unittest.skipIf(os.name == "nt", "shell stub")
    def test_session_gone(self):
        self.fake_colab("No sessions")
        self.assertFalse(rbs.session_still_up(self.ws))
        code, out = self.call(["bridge", "stop"])
        self.assertEqual(code, 0)
        self.assertIn("已確認", out)

    def test_no_cli(self):
        rbs.colab_info = lambda: {"path": None, "logged_in": False}
        self.assertIsNone(rbs.session_still_up(self.ws))


class OptionValues(unittest.TestCase):
    def test_repeated(self):
        self.assertEqual(rbs.option_values(["--criteria", "a", "--criteria=b", "x", "--", "--criteria", "c"],
                                           "--criteria"), ["a", "b"])

    def test_abbreviations_count(self):
        self.assertEqual(rbs.option_values(["--crit", "a", "--cri=b"], "--criteria"), ["a", "b"])

    def test_last_value_wins_like_argparse(self):
        self.assertEqual(rbs.option_given(["--out", "a", "--out", "b"], "--out"), (True, "b"))
        self.assertEqual(rbs.repeated_option(["--asr", "real", "--as=none"], ("--endpoint", "--asr")), "--asr")
        self.assertIsNone(rbs.repeated_option(["--asr", "real", "--endpoint", "x"], ("--endpoint", "--asr")))


class Repeated(EndpointBase):
    """A guarded option given twice: upstream argparse runs the last value, so the gate must not read the first."""

    def test_second_endpoint_off_machine_is_stopped(self):
        self.published("r20261130_100000", 1, {"text": 1}, [], reviewed=False)
        code, out = self.call(["bridge", "run", "r20261130_100000", "--local", "--endpoint", self.endpoint,
                               "--endpoint", "http://203.0.113.5:8000/v1"])
        self.assertNotEqual(code, 0)
        self.assertNotIn("STUB", out)

    def test_second_asr_none_is_stopped(self):
        self.published("r20261130_100000", 1, {"audio": 1}, [], reviewed=False)
        code, out = self.call(["bridge", "run", "r20261130_100000", "--local", "--endpoint", self.endpoint,
                               "--asr", "real", "--asr", "none"])
        self.assertNotEqual(code, 0)
        self.assertNotIn("STUB", out)

    def test_abbreviated_criteria_still_checked(self):
        (self.ws / "criteria" / "a.json").write_text(json.dumps({"applies_to": ["audio"]}), encoding="utf-8")
        code, out = self.call(["bridge", "submit", "--crit", "criteria/a.json", "--local", "--endpoint",
                               self.endpoint])
        self.assertEqual(code, 2)
        self.assertNotIn("STUB", out)

    def test_second_out_cannot_dodge_folder_guard(self):
        victim = self.ws.parent / "victim"
        victim.mkdir()
        (victim / "real.txt").write_text("x", encoding="utf-8")
        self.assertIsNotNone(rbs.fake_out_problem(self.ws, ["--out", "new_folder", "--out", str(victim)]))
        code, out = self.call(["local", "make_fake_data", "--out", "new_folder", "--out", str(victim)])
        self.assertEqual(code, 2)
        self.assertTrue((victim / "real.txt").is_file())

    def test_repeated_config_is_stopped(self):
        code, out = self.call(["bridge", "--config", "config.json", "--config=other.json", "status"])
        self.assertEqual(code, 2)
        self.assertNotIn("STUB", out)


class DeidAbbrev(Base):
    def test_abbreviated_roster_value_is_not_the_source(self):
        src = self.ws.parent / "rawdata"
        src.mkdir()
        (src / "a.pdf").write_text("x", encoding="utf-8")
        self.assertEqual(rbs.deid_source(self.ws, ["--ros", "roster.csv", str(src)]), src.resolve())
        self.assertEqual(rbs.deid_source(self.ws, ["--o", "out", str(src)]), src.resolve())
        self.assertEqual(rbs.deid_source(self.ws, ["--roster=roster.csv", str(src)]), src.resolve())
        notes = "\n".join(rbs.deid_notes(self.ws, ["--ros", "roster.csv", str(src)]))
        self.assertIn("有 1 個 PDF／Excel", notes)
        self.assertNotIn("沒有給 --roster", notes)


class OtherConfig(Base):
    """bridge --config alt/config.json: every check must read the config upstream reads."""

    def setUp(self):
        super().setUp()
        self.alt = self.ws / "alt"
        self.alt.mkdir()

    @unittest.skipIf(os.name == "nt", "shell stub")
    def test_stop_checks_the_session_of_that_config(self):
        (self.alt / "config.json").write_text(json.dumps({"session_name": "review2"}), encoding="utf-8")
        exe = Path(self.tmp.name) / "colab"
        exe.write_text("#!/bin/sh\necho '[review2] G4 running'\n", encoding="utf-8")
        exe.chmod(0o755)
        rbs.colab_info = lambda: {"path": str(exe), "logged_in": True}
        code, out = self.call(["bridge", "--config", "alt/config.json", "stop"])
        self.assertEqual(code, 1)
        self.assertIn("仍列出這台機器", out)
        self.assertNotIn("已確認", out)

    def test_results_count_uses_that_public_root(self):
        pub = self.alt / "public" / "runs" / "r20261130_100000"
        pub.mkdir(parents=True)
        (self.alt / "config.json").write_text(json.dumps({"public_root": "public", "private_root": "private"}),
                                              encoding="utf-8")
        (pub / "summary.json").write_text(json.dumps({"items": 3, "verdicts": {}}), encoding="utf-8")
        (pub / "results_safe.jsonl").write_text("", encoding="utf-8")
        code, out = self.call(["bridge", "--config=alt/config.json", "results", "r20261130_100000"])
        self.assertEqual(code, 1)
        self.assertIn("3/3 筆沒有結果", out)

    def test_names_in_that_private_root_are_masked(self):
        (self.alt / "config.json").write_text(json.dumps({"private_root": "private"}), encoding="utf-8")
        (self.alt / "private" / "inbox").mkdir(parents=True)
        (self.alt / "private" / "inbox" / "王小明.txt").write_text("x", encoding="utf-8")
        self.assertIn("王小明", rbs.sensitive_names(self.ws, [], self.alt / "config.json"))
        code, out = self.call(["bridge", "--config", "alt/config.json", "lint", "王小明.txt"])
        stub = next(line for line in out.splitlines() if line.startswith("STUB"))
        self.assertNotIn("王小明", stub)

    def test_asr_gate_uses_that_public_root(self):
        (self.alt / "config.json").write_text(json.dumps({"public_root": "public"}), encoding="utf-8")
        pub = self.alt / "public" / "runs" / "r20261130_100000"
        pub.mkdir(parents=True)
        (pub / "summary.json").write_text(json.dumps({"items": 1, "by_type": {"audio": 1}}), encoding="utf-8")
        stop, _ = rbs.asr_off_problem(self.ws, "r20261130_100000", [], self.alt / "config.json")
        self.assertIsNotNone(stop)

    def test_missing_config_file_is_stopped(self):
        code, out = self.call(["bridge", "--config", "nope.json", "status"])
        self.assertEqual(code, 2)
        self.assertNotIn("STUB", out)


class HeaderMasked(Base):
    """The script's own command header goes through the same masking as upstream output."""

    def test_bridge_header_masks_private_names(self):
        (self.ws / "private" / "inbox" / "王小明作業.txt").write_text("x", encoding="utf-8")
        code, out = self.call(["bridge", "lint", "private/inbox/王小明作業.txt"])
        self.assertIn("[data-review-bridge] bridge.py lint", out)
        self.assertNotIn("王小明", out)

    def test_tool_and_option_names_stay_readable(self):
        fake = self.ws / "private" / "inbox" / "fake"   # a private folder named like part of a tool name
        fake.mkdir()
        (self.ws / "private" / "inbox" / "pack").mkdir()
        (self.ws / "local").mkdir()
        (self.ws / "local" / "score_fake.py").write_text("print('ok')\n", encoding="utf-8")
        code, out = self.call(["local", "score_fake", "r20261130_100000"])
        self.assertIn("[data-review-bridge] local/score_fake.py r20261130_100000", out)
        (self.ws / "private" / "inbox" / "王小明").mkdir()
        code, out = self.call(["bridge", "pack", "--inbox", "private/inbox/王小明"])
        self.assertIn("[data-review-bridge] bridge.py pack --inbox private/inbox/<已遮蔽>", out)

    def test_folder_inside_fixed_words_is_not_masked(self):
        """Real run 2026-11-30: inbox folder "vid" turned the type "video" into "<已遮蔽>eo"."""
        (self.ws / "private" / "inbox" / "vid").mkdir()
        (self.ws / "private" / "runs" / "r1").mkdir()
        (self.ws / "private" / "runs" / "r1" / "review_for_user.csv").write_text("x", encoding="utf-8")
        (self.ws / "private" / "inbox" / "vid" / "王小明.mp4").write_text("x", encoding="utf-8")
        names = rbs.sensitive_names(self.ws, [self.ws / "private" / "inbox" / "vid"])
        for n in ("vid", "review_for_user.csv"):
            self.assertNotIn(n, names)
        self.assertIn("王小明", names)

    def test_local_header_masks_source_folder(self):
        src = self.ws.parent / "陳大文的資料"
        src.mkdir()
        (src / "a.txt").write_text("x", encoding="utf-8")
        (self.ws / "local").mkdir()
        (self.ws / "local" / "deidentify.py").write_text("print('ok')\n", encoding="utf-8")
        code, out = self.call(["local", "deidentify", str(src), "--out", "private/inbox/deid"])
        self.assertIn("[data-review-bridge] local/deidentify.py", out)
        self.assertNotIn("陳大文", out)


class HiddenSkipped(Base):
    """Upstream pack drops names starting with '.' or '~$' without counting them in 略過 N."""

    STUB_PACK = """import json, sys
from pathlib import Path
print("STUB " + " ".join(sys.argv[1:]))
pub = Path("public/runs/r20261130_130000")
pub.mkdir(parents=True, exist_ok=True)
(pub / "summary.json").write_text(json.dumps({"run_id": "r20261130_130000", "items": 1, "skipped_files": 2}))
print("打包完成 r20261130_130000：1 個項目，略過 2 個")
"""

    def setUp(self):
        super().setUp()
        (self.ws / "bridge" / "bridge.py").write_text(self.STUB_PACK, encoding="utf-8")

    def test_count_and_extension_labels_only(self):
        inbox = self.ws / "private" / "inbox"
        for n in ("~$王小明報告.docx", ".~lock.林小華.xlsx#", ".DS_Store", "sub/.陳大文.TXT", "ok.txt"):
            (inbox / n).parent.mkdir(parents=True, exist_ok=True)
            (inbox / n).write_text("x", encoding="utf-8")
        n, labels = rbs.hidden_skipped(inbox)
        self.assertEqual(n, 4)
        joined = "、".join(labels)
        self.assertIn(".docx", joined)
        self.assertIn(".txt", joined)
        for name in ("王小明", "林小華", "陳大文", "lock", "DS_Store"):
            self.assertNotIn(name, joined)

    def test_pack_reports_total(self):
        inbox = self.ws / "private" / "inbox"
        (inbox / "~$王小明.docx").write_text("x", encoding="utf-8")
        (inbox / ".hidden").write_text("x", encoding="utf-8")
        code, out = self.call(["bridge", "pack", "--criteria", "criteria/t.json"])
        self.assertEqual(code, 0)
        self.assertIn("2 個以「.」或「~$」開頭", out)
        self.assertIn("略過合計 4 個", out)
        self.assertNotIn("王小明", out)
        summ = json.loads((self.ws / "public" / "runs" / "r20261130_130000" / "summary.json").read_text())
        self.assertEqual(summ["data_review_bridge"]["skipped_hidden_files"], 2)
        self.assertEqual(summ["skipped_files"], 2)   # upstream's own number stays as it wrote it

    def test_nothing_hidden_prints_nothing(self):
        (self.ws / "private" / "inbox" / ".expected.json").write_text("{}", encoding="utf-8")  # fake-data answers
        self.assertEqual(rbs.hidden_skipped(self.ws / "private" / "inbox"), (0, []))
        code, out = self.call(["bridge", "pack", "--criteria", "criteria/t.json"])
        self.assertNotIn("略過合計", out)


class DeafVideo(Base):
    """A video whose speech-to-text failed is re-judged error / asr_failed; the original verdict is kept."""

    RID = "r20261130_100000"

    def setUp(self):
        super().setUp()
        self.published(self.RID, 4, {"video": 3, "text": 1},
                       [rec(1, "video", "pass"), rec(2, "video", "review"), rec(3, "video", "pass"), rec(4)],
                       transcripts=[{"id": "item_0001", "transcript": None}, {"id": "item_0002", "transcript": None},
                                    {"id": "item_0003", "transcript": "大家好"}])
        out = self.ws / "private" / "runs" / self.RID / "out"
        (out / "details.jsonl").write_text("".join(json.dumps({**rec(i, t, v), "checks": {"C1": {"answer": "no",
                                           "reason": "r"}}}, ensure_ascii=False) + "\n"
                                           for i, t, v in ((1, "video", "pass"), (2, "video", "review"),
                                                           (3, "video", "pass"), (4, "text", "pass"))), encoding="utf-8")
        self.pub = self.ws / "public" / "runs" / self.RID
        self.out = out

    def records(self):
        return {r["id"]: r for r in map(json.loads, (self.pub / "results_safe.jsonl").read_text().splitlines())}

    def test_rewrite_keeps_original_verdict(self):
        changed = rbs.mark_deaf_videos(self.ws, self.RID)
        self.assertEqual(changed, {"item_0001": "pass", "item_0002": "review"})
        r = self.records()
        self.assertEqual((r["item_0001"]["verdict"], r["item_0001"]["error"]), ("error", "asr_failed"))
        self.assertEqual(r["item_0002"]["verdict"], "error")
        self.assertEqual(r["item_0003"]["verdict"], "pass")
        self.assertEqual(sorted(r["item_0001"]), sorted(rec(1)))   # same whitelisted fields as upstream
        summ = json.loads((self.pub / "summary.json").read_text())
        self.assertEqual(summ["verdicts"], {"error": 2, "pass": 2})
        self.assertEqual(summ["data_review_bridge"]["asr_failed_videos"]["item_0001"]["original_verdict"], "pass")
        det = {d["id"]: d for d in map(json.loads, (self.out / "details.jsonl").read_text().splitlines())}
        self.assertEqual((det["item_0001"]["verdict"], det["item_0001"]["original_verdict"]), ("error", "pass"))
        self.assertIn("checks", det["item_0001"])

    def test_idempotent(self):
        rbs.mark_deaf_videos(self.ws, self.RID)
        before = (self.pub / "results_safe.jsonl").read_text()
        self.assertEqual(rbs.mark_deaf_videos(self.ws, self.RID), {"item_0001": "pass", "item_0002": "review"})
        self.assertEqual((self.pub / "results_safe.jsonl").read_text(), before)
        det = {d["id"]: d for d in map(json.loads, (self.out / "details.jsonl").read_text().splitlines())}
        self.assertEqual(det["item_0002"]["original_verdict"], "review")

    def test_missing_transcript_line_counts_as_failed(self):
        (self.out / "transcripts.jsonl").write_text(json.dumps({"id": "item_0003", "transcript": "x"}) + "\n")
        self.assertEqual(set(rbs.mark_deaf_videos(self.ws, self.RID)), {"item_0001", "item_0002"})

    def test_asr_none_empty_transcript_is_not_rewritten(self):
        (self.out / "transcripts.jsonl").write_text("".join(json.dumps({"id": f"item_000{i}", "transcript": ""}) + "\n"
                                                            for i in (1, 2, 3)))
        self.assertEqual(rbs.mark_deaf_videos(self.ws, self.RID), {})

    def test_results_command_rewrites_before_upstream_prints(self):
        code, out = self.call(["bridge", "results", self.RID])
        self.assertEqual(code, 1)
        self.assertIn("已改判 error", out)
        self.assertIn("item_0001", out)
        self.assertEqual(self.records()["item_0001"]["verdict"], "error")


class ReviewFixes(Base):
    """Independent review 2026-11-30."""

    def test_script_version_matches_skill_md(self):
        import re
        md = (SCRIPTS.parent / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(re.search(r'^  version: "([^"]+)"', md, re.M).group(1), rbs.SKILL_VERSION)

    def test_inbox_resolved_like_upstream_in_both_places(self):
        """Upstream: Path(a.inbox).resolve() from the workspace, no ~ expansion."""
        self.assertEqual(rbs.upstream_inbox(self.ws, "~/x"), (self.ws / "~" / "x").resolve())
        self.assertEqual(rbs.upstream_inbox(self.ws, "private/inbox"), (self.ws / "private" / "inbox").resolve())
        lit = self.ws / "~" / "王小明班"
        lit.mkdir(parents=True)
        (lit / "~$暫存.docx").write_text("x", encoding="utf-8")
        code, out = self.call(["bridge", "pack", "--inbox", "~/王小明班"])
        self.assertIn("另有 1 個", out)
        self.assertNotIn("王小明", out)

    def test_glued_or_unknown_dash_arguments_are_masked(self):
        (self.ws / "private" / "inbox" / "王小明.txt").write_text("x", encoding="utf-8")
        code, out = self.call(["bridge", "lint", "-i王小明.txt", "--inbox=private/inbox/王小明.txt", "--crit",
                               "--zz王小明"])
        header = out.splitlines()[0]
        self.assertNotIn("王小明", header)
        self.assertIn("--inbox=private/inbox/<已遮蔽>", header)
        self.assertIn(" --crit ", header + " ")


class StopAfterFailure(Base):
    @unittest.skipIf(os.name == "nt", "shell stub")
    def test_session_checked_even_when_upstream_stop_fails(self):
        exe = Path(self.tmp.name) / "colab"
        exe.write_text("#!/bin/sh\necho '[review] G4 running'\n", encoding="utf-8")
        exe.chmod(0o755)
        rbs.colab_info = lambda: {"path": str(exe), "logged_in": True}
        (self.ws / "stub_fail").write_text("", encoding="utf-8")
        code, out = self.call(["bridge", "stop"])
        self.assertNotEqual(code, 0)
        self.assertIn("仍列出這台機器", out)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_TESTS_TEST_REVIEW_BRIDGE_SETUP_PY_0E1B0BC6BE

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
  printf '%s\n' "data-review-bridge：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "data-review-bridge：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "data-review-bridge：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "data-review-bridge：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/data-review-bridge/SKILL.md" && echo "data-review-bridge installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
