# 54-Data-Review-Bridge Skill 安裝

> 2026-10-11 建立。把一個公開的私密資料審核橋接工具（出處見〈授權〉）包成 Codex／Claude／AntiGravity 三 Agent 共用的 `data-review-bridge` skill。
> 用途是讓 AI Agent 幫忙批次審核文字、表格、圖片、影片、錄音，但它自己讀不到資料：判斷由開源模型千問（Qwen）做，Agent 只寫審核標準、搬運資料、轉交判定。審核模型在本機跑得動就用本機；跑不動才租 Google Colab 的 G4 顯卡。

## 這個 Item 解決什麼

上游的隱私設計很完整，但直接照它安裝會遇到幾個問題：

- 上游給 Claude Code 的防讀取 hook 用 `python` 啟動，macOS 與多數 Linux 只有 `python3`。hook 找不到指令時，Claude Code 只當成一般錯誤、照樣放行，上游自己的 `check` 卻仍回報「已設定」，保護在這些系統上會默默失效。
- 上游預設在 repo 底下的 `private/` 放原始資料。如果把 repo 放進 Google Drive、iCloud、Dropbox、OneDrive 這類同步資料夾，資料會被同步上雲，正好違背這個工具的目的。
- 沒登入 Colab 時，CLI 會停在等使用者貼授權碼，Agent 會卡住。
- 開機、上傳資料都是一個指令就做了，沒有先擋下來問使用者花費與資料去向。
- 上游的 agent 規則只對 Claude Code 有 hook，Codex 與 AntiGravity 沒有對應做法。

本 Item 安裝三樣東西：

- **`data-review-bridge` skill**（寫入 `{{SYNC_ROOT}}/skills/data-review-bridge`）：一支跨平台的 `review_bridge_setup.py`（`detect`／`install`／`status`／`bridge`／`local`）、三 Agent adapter，以及三份改寫過的參考文件（隱私與限制、審核標準寫法、本機或 Colab）。
- **上游工作資料夾**（由 `install` 從 GitHub clone 到本機、不在雲端同步資料夾的位置）與一個小 venv（Pillow、python-docx，放在 `$AGENT_DATA_HOME/data-review-bridge`）。
- **Google Colab CLI**（審核要上 Colab 時才裝）：用 `uv tool install -U google-colab-cli`，Windows 自動套上游的啟動修補。

## 這個 Item 不解決什麼

| 項目 | 說明 |
| :-- | :-- |
| 運算單元 | 要使用者自己的 Google AI 方案附的單元、Colab Pro 或隨用隨付 |
| 替使用者登入 Colab | 登入一定由使用者本人在終端機做；Agent 不經手授權碼 |
| 本機審核伺服器 | 有 16GB 以上 NVIDIA 顯卡時，要使用者自己起相容 OpenAI 介面的伺服器（vLLM 或 llama.cpp）；上游還沒實測這條路，本機語音辨識也還沒接好 |
| 保證 Agent 讀不到 | hook 只是護欄；要技術上保證，讓 Agent 用另一個系統帳號執行，見 skill 的 `references/privacy-and-limits.md` |
| 法規判斷 | 學生或客戶資料能不能送到國外雲端，要使用者依個資法與所屬單位規範自行確認 |
| 去識別化以外的改寫 | 要把個資換成代號再交給 AI 處理，用 Item 49 的 `deid` |

## 前置條件

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}`。
- Python 3.9 以上（跑 `review_bridge_setup.py`；上游工具用 venv 裡的 Python 3.10 以上，由 uv 準備）。
- Git 與 uv。沒有的話：Git 用 `winget install --id Git.Git -e`（Windows）或 `xcode-select --install`（macOS）；uv 用 `curl -LsSf https://astral.sh/uv/install.sh | sh`（macOS／Linux）或 `winget install --id astral-sh.uv -e`（Windows）。
- ffmpeg（做假資料的影片與錄音、跑上游離線測試）：macOS `brew install ffmpeg`；Windows `winget install --id Gyan.FFmpeg -e`。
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

## 三 Agent adapter

- 共用步驟：三個 Agent 都呼叫同一支 `review_bridge_setup.py`；`bridge`、`local` 後面的參數原樣交給上游工具，但子指令前只接受完整的 `--config`。會開 Colab 或上傳資料的 `start`、`run`、`submit` 沒有 `--yes` 就停下並印出花費與資料去向；沒登入時，會呼叫 Colab CLI 的指令一律停下；上游訊息裡 `private/` 的檔名會換成 `<已遮蔽>`。工作資料夾裡的上游 `AGENTS.md` 教的是直接跑 `bridge/bridge.py`，沒有這些關卡；兩者不同時以 skill 為準。
- Claude adapter：處理真資料時在工作資料夾開新的 Claude Code 對話，上游 hook（`.claude/settings.json`，`install` 已改成這台能執行的直譯器）與加強 hook（`.claude/settings.local.json`）才會生效；`start`、`run` 要幾分鐘，用背景執行。
- Codex adapter：加強 hook 寫在工作資料夾的 `.codex/hooks.json`。Codex 要使用者信任這個專案，並在 `codex` 的 `/hooks` 審核、信任這個 hook 才會執行（hook 指令改了要重新信任）；實測沒信任前完全不擋。sandbox 要能寫工作資料夾、`$AGENT_DATA_HOME/data-review-bridge`、`~/.config/colab-cli`，並連 github.com、pypi.org 與 Colab（`colab.research.google.com`、`*.googleapis.com`）。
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

- **去識別化**：文字資料先用上游的 `local deidentify`（對照表留在本機，`restore --deid-map` 換回）；要把資料交給 AI 做其他事，用 Item 49 的 `deid`。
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

## 授權

- `review_bridge_setup.py` 與 skill 結構：本 LazyPack 作者撰寫。
- skill 的說明文字改寫自 GitHub 帳號 mathruffian-dot 的 colab-qwen-review-bridge（<https://github.com/mathruffian-dot/colab-qwen-review-bridge>）。上游程式碼 MIT，文件以姓名標示－非商業性條款釋出（CC BY-NC 4.0，授權連結 <https://creativecommons.org/licenses/by-nc/4.0/>）；本 skill 已改寫、重組並加入三 Agent adapter、安裝位置檢查、hook 修正與花費關卡，文字同樣只限非商業使用。
- 審核模型 Qwen3.8-27B、語音辨識 Qwen3-ASR-1.7B 依 Hugging Face 模型卡為 Apache-2.0，由使用者從官方來源下載；Google Colab CLI 為 Apache-2.0；Google Colab 依 Google 條款使用。

## 移除

- skill：把 `{{SYNC_ROOT}}/skills/data-review-bridge` 移到垃圾桶。
- 工作資料夾：先 `bridge stop` 確認沒有開著的機器；`private/` 裡是使用者的資料與結果，先請使用者決定要不要保留，再把整個工作資料夾移到垃圾桶。
- venv 與狀態檔：把 `$AGENT_DATA_HOME/data-review-bridge`（Windows `%LOCALAPPDATA%\agent-tools\data-review-bridge`）移到垃圾桶。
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

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`data-review-bridge`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- data-review-bridge ----
mkdir -p "{{SYNC_ROOT}}/skills/data-review-bridge"
# data-review-bridge/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/data-review-bridge/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/data-review-bridge/SKILL.md" <<'AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_SKILL_MD_0E95F5A366'
---
name: data-review-bridge
description: "觸發：批次審核學生資料、照片影片能否公開、檔案有沒有個資，又不讓 AI 讀到原始資料時。"
metadata:
  short-description: "讓 Colab 或本機的千問照標準審核資料，Agent 只看得到編號與判定"
  version: "0.2.0"
  last-updated: "2026-10-12"
---

# 私密資料審核橋接

把一個公開的審核橋接工具（出處見〈授權〉）接進三個 Agent。使用者把文字、表格、圖片、影片、錄音放進本機的 `private/inbox/`，由開源模型千問（Qwen3.8-27B 看內容、Qwen3-ASR 把語音轉文字）照使用者定的 yes／no 審核標準逐筆判斷。Agent 的工作只有三件：寫審核標準、搬運資料、轉交判定。它看得到的只有筆數、編號（item_0001）、判定與沒過的項目代號，看不到資料本身與模型給的理由。

審核模型要一張大顯卡。這台電腦跑得動（NVIDIA 16GB 以上）就在本機起伺服器；跑不動才租 Google Colab 的 G4。

## 什麼時候用

- 一批資料要照固定標準篩：作業或表單裡有沒有個資、照片影片能不能公開、錄音有沒有說出電話地址、表格欄位對不對。
- 資料敏感，不想讓雲端 Agent（以及它背後的服務）讀到原文，但想讓 Agent 幫忙寫標準、跑流程。
- 安裝、更新、檢查這套橋接，或用假資料驗證審得準不準。

## 什麼時候不要用

- 要把個資換成代號後再交給 AI 處理：用 `deid`（本機去識別化）。
- 只有一兩份檔案、使用者自己看就好：不必開 Colab。
- 看得到臉的照片影片、聽得出是誰的錄音，而這台電腦跑不動本機審核：建議不送 Colab（理由見 [references/privacy-and-limits.md](references/privacy-and-limits.md)），改到有 GPU 的電腦跑。
- 要 Agent 自己讀內容、寫摘要或改寫：這套工具的設計就是不讓 Agent 讀內容。
- 學校或公司規定資料不得出境，又沒有本機 GPU：先停，請使用者確認規範。

## 需要的輸入

- 安裝：不需要。腳本自己量顯卡與記憶體。
- 審核：資料的類型與數量、要判斷的事（寫成 yes／no 問題）、哪些算「不通過」、哪些算「待人工」。使用者自己把檔案放進工作資料夾的 `private/inbox/`；Agent 不經手檔案內容。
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
- 用 uv 建一個小 venv（Pillow、python-docx），放在 `$AGENT_DATA_HOME/data-review-bridge`（Windows 在 `%LOCALAPPDATA%\agent-tools`）。
- 上游給 Claude Code 的防讀取 hook 用 `python` 啟動；macOS 與多數 Linux 只有 `python3`，hook 會找不到指令而**默默放行**。`install` 把它改成 `python3`（Windows 沒有 `python` 時改成 `py -3`）；更新上游前會先還原這個修改。
- 上游 hook 只擋直接寫出 `private/` 的讀法；`find .`、`ls -R`、`pri*` 這類萬用字元、沒給路徑的 Grep、MCP 的檔案工具都擋不到。`install` 另外裝本 skill 的加強 hook（`scripts/private_guard.py`，複製到狀態資料夾）：Claude Code 寫進工作資料夾的 `.claude/settings.local.json`，Codex 寫進 `.codex/hooks.json`，檔案裡原有的其他設定都保留。macOS／Linux 上 Python 啟動不了時也照樣擋。裝好後送 8 種模擬讀法進去，全部被擋、一般指令照常放行，才算 `hook=ok`。
- 工作資料夾已經存在時，`install` 先 `git fetch`。上游有新 commit 就列出 commit 與異動檔案後停下，不會在沒看過的情況下換上新程式；Agent 讀過變更（尤其 `hooks/`、`bridge/`、`vm/`）、把重點告訴使用者，同意後重跑 `install --accept-upstream`。
- 審核要上 Colab 時，用 `uv tool install -U google-colab-cli` 裝 Google 官方的 Colab CLI；Windows 再套上游的啟動修補。本機跑得動時不裝，要裝加 `--colab-cli`。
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

- `start`、`run`、`submit`（＝pack＋start＋run）沒有 `--yes` 會停下，印出花費與資料去向。把那段話告訴使用者，取得同意才加 `--yes`。
- 子指令前面只能放完整的 `--config 檔案`（或 `--config=檔案`）。上游接受 `--conf` 這類縮寫，縮寫會讓腳本看錯子指令、繞過關卡，所以其他寫法一律停下。
- `run`／`submit` 加 `--local`（本機審核）時不花單元、不需要 Colab CLI，但 `--endpoint` 要在這台電腦上（127.0.0.1、localhost），而且腳本會先查 `/models` 確認真的是相容 OpenAI 的審核伺服器。上游預設的 127.0.0.1:8000 常被別的服務佔用（本套設定的 Google Workspace MCP 就在這裡），本機伺服器請開在別的埠，例如 `--endpoint http://127.0.0.1:8012/v1`。`--endpoint` 指向別台機器等於把資料送出去，沒有 `--yes` 會停下。
- 會呼叫 Colab CLI 的指令（`check`、`start`、`run`、`submit`、`stop`、`status`、`fetch-logs`）在沒登入時直接停下，避免 CLI 卡在等授權碼。
- 上游印出的訊息轉給 Agent 之前，腳本會把 `private/`（與 `--inbox` 指定的資料夾）裡出現過的檔名、資料夾名換成 `<已遮蔽>`，因為上游的錯誤訊息會帶出完整路徑；`public/` 也有的名字、run_id 與 item 編號照常顯示。
- 新標準先用假資料或使用者給的幾筆範例跑一輪，`local score_fake <run_id>` 對答案，請使用者看 `review_for_user.csv` 確認方向，再跑全部。寫法見 [references/criteria-guide.md](references/criteria-guide.md)。
- 含個資的文字檔，先請使用者跑 `local deidentify …`，送出去的只剩代號；對照表留在本機，`restore --deid-map` 時再換回來。

## Agent 的角色與絕對規則

- **`private/` 裡的一切都不讀**：使用者放的原檔、打包後的 zip、記錄檔，以及結果檔（給使用者看的 `review_for_user.csv`、逐筆細節 `details.jsonl`、逐字稿 `transcripts.jsonl`、檔名對照 `mapping.json`）。Claude Code 與 Codex 由 hook 把關（Codex 要先信任，見〈三 Agent adapter〉），AntiGravity 只能自律。
- 碰到資料一律用這支腳本的 `bridge`／`local`。上游 `bridge/bridge.py` 只有不碰 Colab 的 `lint`、`preview`、`pack`、`results`、`restore` 可以單獨一行直接跑（例如要帶 `private/` 路徑的 `restore --deid-map`）；`check`、`start`、`run`、`submit`、`stop`、`status`、`fetch-logs` 一律經腳本，直接跑會繞過登入檢查與 `--yes` 關卡，加強 hook 也會擋。不加管線、轉向，也不串其他指令。
- 在工作資料夾不列目錄樹、不用萬用字元或不給路徑的搜尋；要看檔案就指定 `bridge/`、`docs/`、`criteria/`、`public/runs/` 這類子資料夾。
- 不改上游程式去多印東西來除錯真資料；除錯一律用假資料。
- 審核標準只放 `criteria/`，不放進 `private/`，也不把真資料的內容寫進標準當例子。
- 使用者問「第 N 筆為什麼沒過」：請使用者自己打開 `review_for_user.csv`，Agent 不代讀。
- 每次開機、跑真資料、刪資料前都先問使用者；用完一定 `bridge stop`，並回報剩餘單元。

## 停止條件

- `install` 印出 `STOP：`（工作資料夾在雲端同步資料夾、目錄被別的東西佔用、hook 設定有本 skill 以外的修改、`git pull --ff-only` 失敗）。
- `install` 列出上游的新 commit 並停下：讀過變更、告訴使用者，使用者同意後才加 `--accept-upstream`。
- `RESULT` 不是 `hook=ok tests=ok`，而使用者要處理真資料。
- 要在 Codex 處理真資料，但工作資料夾或 hook 還沒在 Codex 信任。
- 使用者還沒同意這次的花費與資料去向（腳本會停）；還沒登入 Colab（腳本會停）。
- 資料含臉或可辨識的聲音，而且只能上 Colab：先說明風險，使用者明確同意才繼續。
- 上游離線測試或第一次 Colab 自我測試失敗：回報哪一步，不往下跑真資料。

## 驗收

- 安裝：`RESULT` 的 `hook=ok tests=ok`；`status` 顯示同一個 commit，hook 實測每一項都是 ✓。
- Colab：使用者登入後 `bridge check` 印出餘額；第一次跑假資料，`local score_fake <run_id>` 命中預期答案，`bridge stop` 後回報剩餘單元。
- 一批真資料：使用者看過 `review_for_user.csv` 並填了自己的判斷；Agent 的回報只有編號、判定與項目代號。

## 三 Agent adapter

- 共用步驟：三個 Agent 都呼叫同一支 `review_bridge_setup.py`。工作資料夾裡的上游 `AGENTS.md` 是寫給直接操作上游工具的人看的，教的是直接跑 `bridge/bridge.py start`，沒有本 skill 的登入檢查、`--yes` 關卡與輸出遮蔽；兩者不同時以本 skill 為準。
- Claude adapter：處理真資料時，在**工作資料夾**開新的 Claude Code 對話，上游 hook（`.claude/settings.json`）與加強 hook（`.claude/settings.local.json`）才會生效；在其他資料夾的對話（例如本 skill 所在的專案）只能透過腳本跑，而且沒有 hook 保護。`start`、`run` 要幾分鐘，用背景執行等完成通知。
- Codex adapter：加強 hook 寫在工作資料夾的 `.codex/hooks.json`，但 Codex 要兩道信任才會執行：在 Codex 開啟工作資料夾時選擇信任這個專案；在工作資料夾執行 `codex`、輸入 `/hooks`，審核並信任 data-review-bridge 的 hook（hook 指令改了要重新信任）。實測沒信任前完全不擋，`status` 只查得到第一項。sandbox 要能寫工作資料夾、`$AGENT_DATA_HOME/data-review-bridge`、`~/.config/colab-cli`，並連 github.com、pypi.org 與 Colab（`colab.research.google.com`、`*.googleapis.com`）。
- AntiGravity adapter：用終端機工具執行；沒有驗證過的 hook，不讀 `private/` 靠規則自守。資料含臉、可辨識的聲音或學生個資時，建議改在 Claude Code 或已信任 hook 的 Codex 處理。
- Fallback：Agent 不能執行 shell 時，使用者自己在終端機跑指令，把輸出貼回對話（輸出只有筆數、編號與判定）。要技術上保證 Agent 讀不到，讓 Agent 用另一個系統帳號執行、`private/` 只給使用者自己的帳號讀，`pack` 與 `restore` 由使用者自己跑，Agent 只跑 `start`／`run`／`results`／`stop`。
- 驗證：`status` 與 `RESULT` 行，見〈驗收〉。

## 授權

`scripts/` 由本 skill 作者撰寫。說明文字改寫自 GitHub 帳號 mathruffian-dot 的 colab-qwen-review-bridge（<https://github.com/mathruffian-dot/colab-qwen-review-bridge>）。上游程式碼 MIT，文件以姓名標示－非商業性條款釋出（CC BY-NC 4.0，<https://creativecommons.org/licenses/by-nc/4.0/>）；本 skill 已改寫、重組，並加上三 Agent adapter、安裝位置檢查、hook 修正與加強 hook、更新審閱、花費關卡與輸出遮蔽，文字同樣只限非商業使用。兩個審核模型（Qwen3.8-27B、Qwen3-ASR-1.7B）依各自的 Hugging Face 模型卡為 Apache-2.0；Colab CLI 是 Google 以 Apache-2.0 釋出的套件，Google Colab 依 Google 條款使用。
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

整理自上游 `docs/colab.md`、`docs/models.md`、`docs/status.md`（2026-10-11 版）與本 skill 的安裝實測。Colab 的方案、價格與可用顯卡隨時會變，以當下為準。

## 判斷順序

1. **本機跑得動就用本機。** 上游說 Qwen3.8-27B 的 4-bit 版約需 16GB 顯存，所以 NVIDIA 16GB 以上的電腦 `detect` 會判 `local-capable`。資料不離開這台電腦，也不花運算單元。
2. **跑不動才用 Colab。** Mac、一般筆電、小顯卡都屬於這類，`install` 會裝 Colab CLI。Apple Silicon 記憶體 32GB 以上，或許能用 llama.cpp 跑 4-bit，但上游與本 skill 都沒驗證，預設仍走 Colab。

## 本機審核

上游還沒把這條路做完，第一次用要預留除錯時間：

- 使用者自己在本機起一個相容 OpenAI 介面的伺服器（vLLM 或 llama.cpp），載入審核模型。
- 伺服器不要開在 8000 埠：本套設定的 Google Workspace MCP 佔著 127.0.0.1:8000，而上游的預設 `--endpoint` 正好是它。改開在別的埠，例如 8012。
- `bridge run <run_id> --local --endpoint http://127.0.0.1:8012/v1`：打包好的資料直接交給本機伺服器，不需要 Colab CLI，也不需要 `--yes`。腳本會先查 `/models`，不是相容 OpenAI 的伺服器就停下；`--endpoint` 指向別台機器時要 `--yes`，因為資料會送出這台電腦。
- 本機的語音辨識還沒接好：錄音與影片的語音部分，這條路目前做不了。
- 上游沒有實測過本機模式。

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

省單元：資料一次整批跑，跑完立刻 `stop`；重開一台就要重新安裝。

## 模型

| 用途 | 模型 | 說明 |
| :-- | :-- | :-- |
| 看文字、圖片、影片畫面並作答 | Qwen/Qwen3.8-27B | 上游選它是因為能看圖與影片、上下文長，Apache-2.0；BF16 約 54GB，G4 放得下 |
| 語音轉文字 | Qwen/Qwen3-ASR-1.7B | 開源的 Qwen 3.6／3.8 不能直接聽聲音；輸出簡體，上游用 OpenCC 轉台灣繁體 |

`config.json` 可以換模型、開關思考模式（預設關，判斷照標準不需要長思考）、調影片抽幾張畫面。上游建議第一次在 Colab 跑成功後，把 `vllm_spec` 固定成當時的版本；這是使用者自己工作資料夾的設定，不是本 skill 的檔案。

## 上游還沒測的

- 超過 5 分鐘的長影片與長錄音、大量 docx／pdf／xlsx、真實照片（只測了畫的圖與 AI 生成照片）。
- 開思考模式、換備選模型、FP8 版。
- 本機審核與本機語音辨識。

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
- **輸出遮蔽**：`bridge`、`local` 轉印上游訊息時，把 `private/` 裡出現過的檔名與資料夾名換成 `<已遮蔽>`。上游的錯誤訊息（例如打包時遇到沒有權限的檔案）會印出完整路徑，實測會帶出學生姓名當檔名的檔案。
- **更新先審閱**：上游有新版時 `install` 先列出變更並停下，讀過、使用者同意後才換上新程式。
- **本機審核也查去向**：`--local` 的 `--endpoint` 不在這台電腦上就要 `--yes`；在這台電腦上也要先確認真的是審核伺服器，避免資料送進佔用同一個埠的其他服務。

## 一定要知道的限制

- **hook 只防不小心，不是安全邊界。** 上游 hook 加上加強 hook，擋得住上面列的常見讀法；擋不住刻意繞路，例如先寫一支會讀檔的程式再執行、用編碼或字串拼接組出路徑。Codex 要使用者信任專案與 hook 之後才會執行（實測沒信任前完全不擋）；AntiGravity 沒有驗證過的 hook，只能靠規則。
- **輸出遮蔽只換名字。** 它認得的是 `private/` 裡實際存在的檔名與資料夾名；`public/` 也有的名字、run_id 與 item 編號不會遮。上游刻意只印固定代碼，資料內容本來就不該出現在畫面上。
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
| 含學生個資的文字或表格 | 先在本機跑 `local deidentify`，送出去的只剩代號 |
| 看得到臉的照片影片、聽得出是誰的錄音 | 建議不上 Colab，改用本機審核（見 [colab-and-local.md](colab-and-local.md)） |

學校或公司對學生、客戶資料送到國外雲端可能有規定（個資法、內部規範、家長同意書），先請使用者確認。

## 技術上保證 Agent 讀不到

讓 Agent 用另一個系統帳號執行，`private/` 只給使用者自己的帳號讀（macOS／Linux `chmod 700`、Windows NTFS 權限）。`pack` 與 `restore` 由使用者自己執行，Agent 只跑 `start`、`run`、`results`、`stop`。或改用本機審核，資料完全不出門。
AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_REFERENCES_PRIVACY_AND_LIMITS_MD_1F14114493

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
  local    run one of the upstream local/ tools (make_fake_data, deidentify, score_fake) the same way

Standard library only, Python 3.9+, macOS / Linux / Windows.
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
import urllib.parse
import urllib.request
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SKILL_VERSION = "0.2.0"
REPO_NAME = "colab-qwen-review-bridge"
REPO_URL = f"https://github.com/mathruffian-dot/{REPO_NAME}.git"
COLAB_PACKAGE = "google-colab-cli"
STATE_FILE = "install-state.json"
VENV_PACKAGES = ["pillow", "python-docx"]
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


def reviewer_mode(gpu: dict, ram: float) -> tuple[str, list[str]]:
    """'local-capable' when this machine can plausibly host the reviewer, else 'colab'."""
    notes = []
    if gpu.get("vendor") == "nvidia" and gpu.get("vram_gb", 0) >= 15:
        notes.append("NVIDIA 16GB 以上：上游說 Qwen3.8-27B 4-bit 約需 16GB，可以在本機起 OpenAI 相容伺服器，"
                     "用 bridge run <id> --local；本機語音辨識上游還沒接好（錄音、影片的語音要上 Colab 或略過）")
        return "local-capable", notes
    if gpu.get("vendor") == "apple" and ram >= 32:
        notes.append(f"Apple Silicon {ram}GB：用 llama.cpp 跑 4-bit 也許可行，上游與本 skill 都沒驗證；預設仍走 Colab")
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
    print("工具：" + "、".join(f"{k} {'✓' if v else '✗'}" for k, v in tools.items()))
    print("=== 判斷 ===")
    print(f"審核模型在哪跑：{'可以在本機（自己起伺服器）' if mode == 'local-capable' else 'Google Colab'}")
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
    print(f"審核模型在哪跑：{'本機（自己起伺服器）' if mode == 'local-capable' else 'Google Colab'}")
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
    print(f"venv（Pillow、python-docx）：{venv}")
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


def option_given(args: list[str], name: str) -> tuple[bool, str | None]:
    """Whether a long option (or an abbreviation argparse would accept) is present, and its value."""
    for k, tok in enumerate(args):
        if tok == "--":
            break
        key, eq, value = tok.partition("=")
        if len(key) >= 3 and key.startswith("--") and name.startswith(key):
            if eq:
                return True, value
            return True, args[k + 1] if k + 1 < len(args) else None
    return False, None


def endpoint_problem(endpoint: str) -> tuple[bool, str | None]:
    """(stays on this machine, reason it cannot be used). The reviewer has to be an OpenAI-compatible server."""
    host = (urllib.parse.urlparse(endpoint).hostname or "").lower()
    if host not in LOOPBACK:
        return False, None
    url = endpoint.rstrip("/") + "/models"
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            data = json.loads(resp.read(200000).decode("utf-8", "replace"))
        if isinstance(data, dict) and isinstance(data.get("data"), list):
            return True, None
        why = "回應不是 OpenAI 相容的模型清單"
    except Exception as exc:
        why = type(exc).__name__
    return True, (f"{endpoint} 不是可用的審核伺服器（GET /models：{why}）。127.0.0.1:8000 常被別的服務佔用"
                  "（例如 Google Workspace MCP）；請使用者把審核伺服器開在別的埠，例如 "
                  "--endpoint http://127.0.0.1:8012/v1。")


SAFE_NAME = re.compile(r"^(r\d{8}_\d{6}.*|item_\d+.*|inbox|runs|out|logs|deid|tmp|\..*)$", re.I)


def sensitive_names(ws: Path, extra_dirs: list[Path]) -> list[str]:
    """File and folder names from private/ (and an --inbox outside it) that must not reach the agent."""
    root = Path(ws / "private")
    try:
        cfg = json.loads((ws / "config.json").read_text(encoding="utf-8"))
        root = (ws / cfg.get("private_root", "private")).resolve()
    except (OSError, ValueError, AttributeError):
        pass
    public = set()
    for base, dirs, files in os.walk(ws / "public"):
        public.update(dirs + files)
    names: set[str] = set()
    for top in [root, *extra_dirs]:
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
    return sorted(names, key=len, reverse=True)


def run_masked(cmd: list[str], ws: Path, extra_dirs: list[Path]) -> int:
    """Run an upstream tool and pass on what it prints with private/ names replaced by <已遮蔽>.

    Upstream error messages can quote a path inside private/ (for example a permission error while
    packing), which would put a student's file name in front of the agent.
    """
    names = sensitive_names(ws, extra_dirs)
    pattern = re.compile("|".join(re.escape(n) for n in names)) if names else None
    stdin = None if sys.stdin and sys.stdin.isatty() else subprocess.DEVNULL
    proc = subprocess.Popen(cmd, cwd=str(ws), env=tool_env(), stdin=stdin, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
    assert proc.stdout is not None
    for line in proc.stdout:
        print(pattern.sub("<已遮蔽>", line) if pattern else line, end="", flush=True)
    return proc.wait()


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
    after = rest[idx + 1:]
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
    print("[data-review-bridge] bridge.py " + " ".join(rest), flush=True)
    inbox = option_given(after, "--inbox")[1]
    code = run_masked(cmd, ws, [expand_path(ws / inbox)] if inbox else [])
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
    cmd = py + [str(ws / "local" / f"{rest[0]}.py")] + rest[1:]
    print(f"[data-review-bridge] local/{rest[0]}.py " + " ".join(rest[1:]), flush=True)
    return run_masked(cmd, ws, [])


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    # bridge / local pass everything through untouched (the upstream tools have their own options).
    if argv[:1] == ["bridge"]:
        return cmd_bridge(argv[1:])
    if argv[:1] == ["local"]:
        return cmd_local(argv[1:])
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("bridge", help="run upstream bridge/bridge.py: bridge <args> [--yes]")
    sub.add_parser("local", help="run an upstream local/ tool: local <make_fake_data|deidentify|score_fake> <args>")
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

test -f "{{SYNC_ROOT}}/skills/data-review-bridge/SKILL.md" && echo "data-review-bridge installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
