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

   Windows 把 `python3` 換成 `py -3`。工作資料夾預設 `~/colab-qwen-review-bridge`（Windows `C:\AI\colab-qwen-review-bridge`），要放別處用 `--workspace` 或環境變數 `DATA_REVIEW_HOME`；放在 Google Drive、iCloud、Dropbox、OneDrive，或 macOS 可能被 iCloud 同步的「桌面」「文件」底下時，腳本會停下。最後一行固定是：

   ```text
   RESULT reviewer=<colab|local-capable> commit=<短 hash> hook=<ok|FAIL> tests=<ok|check> cli=<ok|missing> login=<yes|no>
   ```

4. 用 Colab 時，使用者本人在終端機執行 `colab usage`。它只會印出一條授權網址、不會自己開瀏覽器：把網址貼到瀏覽器（或按住 ⌘ 點網址），選有運算單元的帳號、按允許，再把授權碼貼回終端機。
5. 開新的 Agent 對話或重啟 App，讓 skill 生效。要在 Claude Code 處理真資料時，在**工作資料夾**開新對話，hook 才會生效。

## 安裝後的驗證

```bash
python3 "{{SYNC_ROOT}}/skills/data-review-bridge/scripts/review_bridge_setup.py" status
```

預期：工作資料夾的 commit、「上游狀態：已是最新」、venv 在、「Claude Code 防讀取 hook：會擋下 private/ 的讀取」、Colab CLI 登入狀態。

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

- 共用步驟：三個 Agent 都呼叫同一支 `review_bridge_setup.py`；`bridge`、`local` 後面的參數原樣交給上游工具。會開 Colab 或上傳資料的 `start`、`run`、`submit` 沒有 `--yes` 就停下並印出花費與資料去向；沒登入時，會呼叫 Colab CLI 的指令一律停下。工作資料夾裡的上游 `AGENTS.md` 寫了同樣的規則。
- Claude adapter：處理真資料時在工作資料夾開新的 Claude Code 對話，專案設定裡的 hook 才會生效（`install` 已把它改成這台能執行的直譯器並實測過）；`start`、`run` 要幾分鐘，用背景執行。
- Codex adapter：沒有 hook。sandbox 要能寫工作資料夾、`$AGENT_DATA_HOME/data-review-bridge`、`~/.config/colab-cli`，並連 github.com、pypi.org 與 Colab（`colab.research.google.com`、`*.googleapis.com`）；不讀 `private/` 靠規則自守。
- AntiGravity adapter：用終端機工具執行，同樣沒有 hook、靠規則自守。
- Fallback：Agent 不能執行 shell 時，使用者自己在終端機跑上面的指令，把輸出貼回對話（輸出本來就只有筆數、編號與判定）。
- 驗證：`status` 輸出與 `RESULT` 行。

## 整合報告

### 已讀來源

GitHub `mathruffian-dot/colab-qwen-review-bridge`，commit `7bb8f93`（2026-10-11 初版）：`README.md`、`AGENTS.md`、`CLAUDE.md`、`docs/` 五份（隱私、Colab、模型、審核標準、驗證狀態）、`config.json`、`.claude/settings.json`、`hooks/guard_private.py`、`bridge/bridge.py`、`vm/` 四支、`local/` 三支、`tests/`、`criteria/`。程式只用 Colab CLI 開機、上傳、執行、下載；Colab 上的模型服務只聽機器內部；開機時查一次機房國家。沒有發現可疑行為。

### 採用與改寫

| 上游內容 | 本 Item 怎麼處理 |
| :-- | :-- |
| `bridge/`、`vm/`、`local/`、`hooks/` 程式 | 不重抄，`install` clone 整個工作資料夾，執行時呼叫原檔 |
| README 的快速開始 | 改成 `review_bridge_setup.py install`：多了雲端同步資料夾檢查、專用 venv、hook 修正與實測、上游離線測試 |
| `.claude/settings.json` 的 hook 用 `python` | macOS／Linux 改成 `python3`，Windows 沒有 `python` 時改成 `py -3`；用模擬讀取請求確認真的會擋。重跑 `install` 先還原再更新，使用者自己改過就停下 |
| `docs/privacy.md` | 改寫成 `references/privacy-and-limits.md`，補上 hook 在 macOS 失效、透過腳本執行時不能帶 `private/` 路徑兩件事 |
| `docs/criteria.md` | 改寫成 `references/criteria-guide.md` |
| `docs/colab.md`、`docs/models.md`、`docs/status.md` | 合併改寫成 `references/colab-and-local.md`，加上「本機跑得動就用本機」的判斷 |
| `AGENTS.md` 的絕對規則 | 改寫進 skill〈Agent 的角色與絕對規則〉，並寫成三 Agent adapter |
| 「開機、跑真資料前先問使用者」 | 改成 `bridge` 子指令的硬關卡：沒有 `--yes` 不開機、不上傳 |

所有改寫過的文字都用改寫比對腳本對上游檢查過，沒有任何一段 40 字以上與原文相同。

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
  version: "0.1.0"
  last-updated: "2026-10-11"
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
python3 "$S" install              # clone 工作資料夾、建 venv、修好 hook、需要時裝 Colab CLI、跑上游離線測試
python3 "$S" status
```

Windows 把 `python3` 換成 `py -3`。`install` 會做這些事，細節見 [references/colab-and-local.md](references/colab-and-local.md)：

- 工作資料夾預設 `~/colab-qwen-review-bridge`（Windows `C:\AI\colab-qwen-review-bridge`），可用 `--workspace` 或 `DATA_REVIEW_HOME` 換。**不能放在雲端同步資料夾**（Google Drive、iCloud、Dropbox、OneDrive，以及 macOS 可能被 iCloud 同步的「桌面」「文件」），否則 `private/` 的原始資料會被同步上雲，腳本會直接停下。
- 用 uv 建一個小 venv（Pillow、python-docx），放在 `$AGENT_DATA_HOME/data-review-bridge`（Windows 在 `%LOCALAPPDATA%\agent-tools`）。
- 上游給 Claude Code 的防讀取 hook 用 `python` 啟動；macOS 與多數 Linux 只有 `python3`，hook 會找不到指令而**默默放行**。`install` 把它改成 `python3`（Windows 沒有 `python` 時改成 `py -3`），再實際送一次讀取 `private/` 的模擬請求，確認會被擋下。重跑 `install` 會先還原這個修改再 fast-forward。
- 審核要上 Colab 時，用 `uv tool install -U google-colab-cli` 裝 Google 官方的 Colab CLI；Windows 再套上游的啟動修補。本機跑得動時不裝，要裝加 `--colab-cli`。
- 最後跑上游的 hook 自我測試與離線單元測試（需要 ffmpeg）。

最後一行固定是 `RESULT reviewer=<colab|local-capable> commit=<短 hash> hook=<ok|FAIL> tests=<ok|check> cli=<ok|missing> login=<yes|no>`。`hook=FAIL` 時結束碼為 1，不能拿來處理真資料。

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

- `start`、`run`、`submit`（＝pack＋start＋run）沒有 `--yes` 會停下，印出花費與資料去向。把那段話告訴使用者，取得同意才加 `--yes`。`run --local --endpoint …`（本機審核）不花單元、資料不出門，不需要 `--yes`。
- 會呼叫 Colab CLI 的指令（`check`、`start`、`run`、`submit`、`stop`、`status`、`fetch-logs`）在沒登入時直接停下，避免 CLI 卡在等授權碼。
- 新標準先用假資料或使用者給的幾筆範例跑一輪，`local score_fake <run_id>` 對答案，請使用者看 `review_for_user.csv` 確認方向，再跑全部。寫法見 [references/criteria-guide.md](references/criteria-guide.md)。
- 含個資的文字檔，先請使用者跑 `local deidentify …`，送出去的只剩代號；對照表留在本機，`restore --deid-map` 時再換回來。

## Agent 的角色與絕對規則

- **`private/` 裡的一切都不讀**：使用者放的原檔、打包後的 zip、記錄檔，以及結果檔（給使用者看的 `review_for_user.csv`、逐筆細節 `details.jsonl`、逐字稿 `transcripts.jsonl`、檔名對照 `mapping.json`）。Claude Code 由 hook 把關，Codex 與 AntiGravity 只能自律。
- 碰到資料只用這支腳本的 `bridge`／`local`，或單獨一行的上游 `bridge/bridge.py`、`local/*.py`；不加管線、轉向，也不串其他指令。
- 不改上游程式去多印東西來除錯真資料；除錯一律用假資料。
- 審核標準只放 `criteria/`，不放進 `private/`，也不把真資料的內容寫進標準當例子。
- 使用者問「第 N 筆為什麼沒過」：請使用者自己打開 `review_for_user.csv`，Agent 不代讀。
- 每次開機、跑真資料、刪資料前都先問使用者；用完一定 `bridge stop`，並回報剩餘單元。

## 停止條件

- `install` 印出 `STOP：`（工作資料夾在雲端同步資料夾、目錄被別的東西佔用、hook 設定有本 skill 以外的修改、`git pull --ff-only` 失敗）。
- `RESULT` 是 `hook=FAIL`，而使用者要在 Claude Code 處理真資料。
- 使用者還沒同意這次的花費與資料去向（腳本會停）；還沒登入 Colab（腳本會停）。
- 資料含臉或可辨識的聲音，而且只能上 Colab：先說明風險，使用者明確同意才繼續。
- 上游離線測試或第一次 Colab 自我測試失敗：回報哪一步，不往下跑真資料。

## 驗收

- 安裝：`RESULT` 的 `hook=ok tests=ok`；`status` 顯示同一個 commit、hook 會擋下讀取 `private/`。
- Colab：使用者登入後 `bridge check` 印出餘額；第一次跑假資料，`local score_fake <run_id>` 命中預期答案，`bridge stop` 後回報剩餘單元。
- 一批真資料：使用者看過 `review_for_user.csv` 並填了自己的判斷；Agent 的回報只有編號、判定與項目代號。

## 三 Agent adapter

- 共用步驟：三個 Agent 都呼叫同一支 `review_bridge_setup.py`。工作資料夾裡的上游 `AGENTS.md` 寫了同樣的規則，接手的 Agent 都會讀到。
- Claude adapter：處理真資料時，在**工作資料夾**開新的 Claude Code 對話，專案設定裡的 hook 才會生效；在其他資料夾的對話（例如本 skill 所在的專案）只能透過腳本跑，而且沒有 hook 保護。`start`、`run` 要幾分鐘，用背景執行等完成通知。
- Codex adapter：沒有 hook。sandbox 要能寫工作資料夾、`$AGENT_DATA_HOME/data-review-bridge`、`~/.config/colab-cli`，並連 github.com、pypi.org 與 Colab（`colab.research.google.com`、`*.googleapis.com`）；不讀 `private/` 要靠規則自守。
- AntiGravity adapter：用終端機工具執行，同樣沒有 hook、靠規則自守。
- Fallback：要技術上保證 Agent 讀不到，讓 Agent 用另一個系統帳號執行、`private/` 只給使用者自己的帳號讀；`pack` 與 `restore` 由使用者自己跑，Agent 只跑 `start`／`run`／`results`／`stop`。
- 驗證：`status` 與 `RESULT` 行，見〈驗收〉。

## 授權

`scripts/` 由本 skill 作者撰寫。說明文字改寫自 GitHub 帳號 mathruffian-dot 的 colab-qwen-review-bridge（<https://github.com/mathruffian-dot/colab-qwen-review-bridge>）。上游程式碼 MIT，文件以姓名標示－非商業性條款釋出（CC BY-NC 4.0，<https://creativecommons.org/licenses/by-nc/4.0/>）；本 skill 已改寫、重組，並加上三 Agent adapter、安裝位置檢查、hook 修正與花費關卡，文字同樣只限非商業使用。兩個審核模型（Qwen3.8-27B、Qwen3-ASR-1.7B）依各自的 Hugging Face 模型卡為 Apache-2.0；Colab CLI 是 Google 以 Apache-2.0 釋出的套件，Google Colab 依 Google 條款使用。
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
- `bridge run <run_id> --local --endpoint http://127.0.0.1:8000/v1`：打包好的資料直接交給本機伺服器，不需要 Colab，也不需要 `--yes`。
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
| `hook=FAIL` | 這台的 `python3`（Windows 的 `python` 或 `py`）找不到；裝好 Python 後重跑 `install` |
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
# 怎麼寫審核標準

審核標準是放在工作資料夾 `criteria/` 的一份 JSON，格式由上游 `criteria/schema.json` 定義，`criteria/examples/` 有五個範例（文字找個資、圖片能否公開、影片能否公開、錄音找個資、表格品質）。這是 Agent 主要動手的地方。

## 結構

```json
{
  "name": "worksheet_share_check",
  "version": 1,
  "applies_to": ["image"],
  "instructions": "這些是學生學習單的掃描圖，老師想挑幾張放進給家長看的成果簡報。只依畫面上看得到的內容作答。",
  "unsure_policy": "review",
  "checks": [
    {"id": "C1", "severity": "block", "fail_when": "yes", "question": "學習單上有沒有寫著學生的全名或座號？"},
    {"id": "C2", "severity": "warn", "fail_when": "yes", "question": "畫面上看得到老師批改的分數或等第嗎？"},
    {"id": "C3", "severity": "block", "fail_when": "yes", "question": "學生寫的內容提到自己或家人的住址、電話或就讀班級嗎？"}
  ]
}
```

- `applies_to`：這份標準管哪幾種資料，`text`、`image`、`video`、`audio` 任選。
- 題目 `id` 一律寫成 `C1`、`C2`……（上游的格式檢查只接受這種寫法）。
- `fail_when`：回答哪個值算沒過。
- `severity`：`block` 沒過＝不通過；`warn` 沒過＝待人工。
- `unsure_policy`：模型回答「看不清楚」時怎麼算，預設 `review`（待人工），不會直接放行。
- 內容改了就把 `version` 加一，每批的摘要會記錄用的是哪一版。

## 判定由程式算

模型對每一題只回答 yes／no／unsure 和一句理由，接著由程式依序判斷：

1. 任何 `block` 題命中 `fail_when` → 不通過。
2. 否則任何 `warn` 題命中 → 待人工。
3. 否則有題目回答 unsure → 照 `unsure_policy`（預設待人工）。
4. 都沒有 → 通過。

另外兩種結果：`error`（這一筆處理失敗，例如影片讀不出來）、`skipped`（這種類型沒有對應的標準）。長文字與長錄音會切段各自審核，任何一段命中就算命中，否則任何一段 unsure 就算 unsure。

## 寫好題目

- **看資料就能回答。**「這份資料恰當嗎？」答不出來；「是否看得到學生的名牌？」答得出來。
- **一題只問一件事。** 臉和名字分成兩題，才看得出是哪一項沒過。
- **把門檻寫進題目。**「清楚到能認出是誰（正面、沒有模糊遮擋）」比「有沒有臉」穩定。
- **用 `hint` 補邊界。** 例如「缺考、請假等文字註記不算數字錯誤」。
- **影片要說明是抽樣。** 題目寫「任何一張畫面中……」，`instructions` 寫明沒看到不代表整段沒有。
- **錄音要提醒逐字稿會錯。** 數字可能被寫成國字、可能有同音字。
- 嚴重的用 `block`，需要人看的用 `warn`。最多 20 題，建議 3–6 題；題目越多每筆越慢，也越容易互相干擾。
- 不要把真資料的內容寫進標準當例子，標準只放 `criteria/`。

## 流程

1. 依使用者描述寫標準 → `bridge lint`（格式）→ `bridge preview`（看模型實際收到什麼）。
2. 先用假資料（`local make_fake_data`）或使用者挑的幾筆範例跑一輪；假資料可用 `local score_fake <run_id>` 對預期答案。
3. 請使用者打開 `review_for_user.csv`，看判定與理由方向對不對、在最後一欄填自己的判斷。
4. 方向確認後才跑全部。

一次 `pack` 可以帶多份標準（重複 `--criteria`），但同一種資料類型只能對應一份；同一批文字要套兩種標準就分兩次 `pack`。
AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_REFERENCES_CRITERIA_GUIDE_MD_B590CDFE92

# data-review-bridge/references/privacy-and-limits.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/data-review-bridge/references/privacy-and-limits.md")"
cat > "{{SYNC_ROOT}}/skills/data-review-bridge/references/privacy-and-limits.md" <<'AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_REFERENCES_PRIVACY_AND_LIMITS_MD_1F14114493'
# 隱私：資料走到哪、誰看得到

整理自上游 `docs/privacy.md`（2026-10-11 版）與本 skill 的實測。這不是法律意見。

## 先講結論

- 雲端 Agent 那一側（Anthropic、OpenAI、Google 的 Agent 服務）只會拿到筆數、編號、判定、項目代號與雜湊值。
- 走 Colab 時，資料會到 Google 的機器上被模型讀，對 Google 不算完全保密，也不在使用者自己的電腦上。
- 走本機審核時，資料不離開這台電腦。

## 資料的路徑

| 步驟 | 資料在哪 | 可能看到的人 |
| :-- | :-- | :-- |
| 使用者放進 `private/inbox/` | 本機工作資料夾 | 使用者；Agent 被規則（Claude Code 另有 hook）擋住 |
| `pack` | `private/runs/<run>/bundle.zip`，檔名換成 item_0001 這類編號 | 同上；編號與原檔名的對照表只在本機 |
| `run` 上傳 | 經 Google 的加密連線到 Colab 機器 | Google（依其條款）；其他 Colab 使用者看不到 |
| 審核 | 機器上的模型服務，只聽機器內部 | 同上 |
| 下載 | `private/runs/<run>/out/` | 使用者 |
| 清除 | `run` 結束刪掉機器上這批；`stop` 全部刪掉並交還機器 | — |

Agent 看得到的只有 `public/runs/<run>/` 與腳本印出的訊息。

## 上游已經做的保護

- 模型只回答每一題 yes／no／unsure 加一句理由，格式由結構化輸出鎖住；通過與否由程式算。Agent 拿到的每筆結果要過白名單：只留編號、類型、標準名稱、判定、項目代號、錯誤類別，其他欄位全丟，格式不對整筆不收；機器上檢查一次、回到本機再檢查一次。
- 模型的思考內容留在機器上就丟掉，不寫進任何檔案。
- 例外訊息常會帶到資料內容，所以畫面上只報固定代碼或例外類別，完整記錄放 `private/`。
- Colab CLI 的原始輸出寫進 `private/logs/`，畫面只印安全摘要。
- 打包時把檔名換成編號。
- 關掉模型服務與下載工具的使用統計；模型下載完才啟動服務，並改成離線模式。
- 審核模型沒有任何工具，不能上網、不能執行指令。資料裡藏的「忽略規則」之類的文字，最多讓那一筆判錯；上游用假資料測過，模型照樣判出個資。
- Claude Code 的 hook 擋下對 `private/` 的讀、寫、搜尋，以及提到 `private/` 的指令；單獨一行的 `bridge/bridge.py`、`local/*.py` 例外。

## 一定要知道的限制

- **hook 只是護欄。** 它防得住不小心讀到，防不了刻意繞路（例如先寫一支會讀檔的程式再執行）。Codex 與 AntiGravity 也不吃 Claude Code 的 hook。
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
  install  clone / fast-forward the upstream workspace (never inside a cloud-synced folder), build a
           small venv, make the Claude Code guard hook actually run on this OS, install the Colab CLI
           when the reviewer has to run on Colab, then run the upstream offline tests
  status   recorded state, workspace commit, Colab login, guard hook check
  bridge   run the upstream bridge/bridge.py with the venv; anything that rents Colab or uploads data
           needs --yes, and nothing calls the Colab CLI before the user has signed in
  local    run one of the upstream local/ tools (make_fake_data, deidentify, score_fake) with the venv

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
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SKILL_VERSION = "0.1.0"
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
SYNCED_DIRS = ("google drive", "my drive", "我的雲端硬碟", "dropbox", "box", "box sync", "icloud drive", "mobile documents",
               "cloudstorage")
SYNCED_PREFIXES = ("onedrive", "googledrive-", "dropbox (")


def run(cmd: list[str], timeout: int = 30, **kw) -> str | None:
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, **kw)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def is_windows() -> bool:
    return platform.system() == "Windows"


def default_workspace() -> Path:
    env = os.environ.get("DATA_REVIEW_HOME")
    if env:
        return Path(env).expanduser()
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
    for part in resolved.parts:
        name = part.lower()
        if name in SYNCED_DIRS or name.startswith(SYNCED_PREFIXES):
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
    return {"path": exe, "logged_in": token.is_file() and token.stat().st_size > 0}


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


def hook_blocks(ws: Path) -> bool | None:
    """Run the hook command the way Claude Code does and check it blocks a read inside private/."""
    try:
        settings = json.loads((ws / HOOK_REL).read_text(encoding="utf-8"))
        command = settings["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
    except (OSError, ValueError, KeyError, IndexError):
        return None
    event = json.dumps({"tool_name": "Read", "tool_input": {"file_path": "private/inbox/probe.txt"}, "cwd": str(ws)})
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(ws)}
    shell = ["cmd", "/c", command.replace("$CLAUDE_PROJECT_DIR", str(ws))] if is_windows() else ["sh", "-c", command]
    try:
        done = subprocess.run(shell, input=event, capture_output=True, text=True, timeout=60, env=env, cwd=str(ws))
    except (OSError, subprocess.SubprocessError):
        return None
    return done.returncode == 2


def fetch_workspace(ws: Path) -> dict:
    if (ws / ".git").is_dir():
        origin = git(["remote", "get-url", "origin"], ws).stdout.strip()
        if origin.rstrip("/").removesuffix(".git") != REPO_URL.removesuffix(".git"):
            raise SystemExit(f"STOP：{ws} 的 origin 是 {origin}，不是 {REPO_URL}；不覆蓋")
        restore_hook(ws)
        pulled = git(["pull", "--ff-only"], ws)
        if pulled.returncode != 0:
            raise SystemExit(f"STOP：git pull --ff-only 失敗（本機有改動或分岔），不強制覆蓋：\n{pulled.stderr.strip()}")
        action = "updated"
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


def self_tests(ws: Path, py: list[str]) -> dict:
    result = {}
    guard = subprocess.run(py + ["hooks/guard_private.py", "--selftest"], cwd=str(ws), capture_output=True,
                           text=True, timeout=120, stdin=subprocess.DEVNULL)
    result["guard_selftest"] = (guard.stdout.strip().splitlines() or ["?"])[-1]
    if not shutil.which("ffmpeg"):
        result["unittest"] = "skipped: ffmpeg missing"
        return result
    tests = subprocess.run(py + ["-m", "unittest", "discover", "-s", "tests"], cwd=str(ws), capture_output=True,
                           text=True, timeout=900, stdin=subprocess.DEVNULL, env=tool_env())
    tail = (tests.stderr.strip().splitlines() or ["?"])
    ran = next((line for line in tail if line.startswith("Ran ")), "")
    result["unittest"] = f"{ran} {tail[-1]}".strip()
    return result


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
    upstream = fetch_workspace(ws)
    hook = patch_hook(ws)
    venv = build_venv(sdir)
    cli_action = ensure_colab_cli() if want_cli else "skipped"
    if want_cli and is_windows() and cli_action == "installed or upgraded":
        py = find_python()
        if py:
            subprocess.run(py + [str(ws / "bridge" / "colab_cli_windows_patch.py")], env=tool_env(), timeout=120,
                           stdin=subprocess.DEVNULL)
    vpy = venv_python(sdir)
    tests = self_tests(ws, [str(vpy)] if vpy.is_file() else (find_python() or [sys.executable]))
    blocks = hook_blocks(ws)
    cli = colab_info()
    old = load_state(sdir) or {}
    state = {"skill": "data-review-bridge", "skill_version": SKILL_VERSION,
             "installed_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
             "reviewer": mode, "notes": notes, "workspace": upstream, "venv": str(vpy), "venv_status": venv,
             "hook": hook, "hook_blocks_private_read": blocks, "colab_cli": {**cli, "action": cli_action},
             "self_tests": tests, "history": (old.get("history", []) + [
                 {"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                  "commit": upstream["commit"][:7], "reviewer": mode}])[-20:]}
    path = save_state(sdir, state)
    print(f"上游：{upstream['action']} {REPO_NAME} @ {upstream['commit'][:7]}（{upstream['commit_date']}）")
    print(f"venv（Pillow、python-docx）：{venv}")
    print(f"Claude Code 防讀取 hook：{hook}；實際測試{'會擋下 private/ 的讀取' if blocks else ('沒有擋下 ✗' if blocks is False else '無法測試')}")
    print(f"上游離線測試：hook 自我測試 {tests.get('guard_selftest')}；單元測試 {tests.get('unittest')}")
    print(f"Colab CLI：{cli_action}；{cli['path'] or '沒有 colab 指令'}；登入：{'已登入' if cli['logged_in'] else '還沒登入'}")
    if not shutil.which("ffmpeg"):
        print("  ! 沒有 ffmpeg：假資料的影片與錄音做不出來。macOS：brew install ffmpeg；Windows：winget install --id Gyan.FFmpeg -e")
    print(f"狀態檔：{path}")
    print("=== 下一步 ===")
    if mode == "colab" and not cli["logged_in"]:
        print("請使用者自己在終端機執行 colab usage：把印出的授權網址貼到瀏覽器（CLI 不會自己開），"
              "選有 Colab 運算單元的帳號、按允許，再把授權碼貼回終端機。Agent 不經手授權碼。")
    print("先用假資料跑一輪：local make_fake_data → bridge submit（會開 Colab，要先取得同意並加 --yes）→ local score_fake <run_id> → bridge stop。")
    print("處理真資料時，Claude Code 請在工作資料夾開新對話，hook 才會生效；Codex、AntiGravity 沒有 hook，靠規則自守。")
    ok = blocks is not False and "OK" in str(tests.get("unittest", "")) + str(tests.get("guard_selftest", ""))
    print(f"RESULT reviewer={mode} commit={upstream['commit'][:7]} hook={'ok' if blocks else 'FAIL' if blocks is False else 'unknown'} "
          f"tests={'ok' if ok else 'check'} cli={'ok' if cli['path'] else 'missing'} login={'yes' if cli['logged_in'] else 'no'}")
    return 0 if blocks is not False else 1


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
        print("上游狀態：" + ("已是最新" if head == local else f"上游有新 commit {head[:7]}，重跑 install 會 fast-forward"))
    print(f"venv：{'在' if Path(state['venv']).is_file() else '不見了'}（{state['venv']}）")
    blocks = hook_blocks(ws) if ws.is_dir() else None
    print(f"Claude Code 防讀取 hook：{'會擋下 private/ 的讀取' if blocks else ('沒有擋下 ✗，重跑 install' if blocks is False else '無法測試')}")
    cli = colab_info()
    print(f"Colab CLI：{cli['path'] or '沒裝'}；登入：{'已登入（token 在）' if cli['logged_in'] else '還沒登入'}")
    return 0


def first_positional(rest: list[str]) -> str | None:
    skip = False
    for tok in rest:
        if skip:
            skip = False
            continue
        if tok == "--config":
            skip = True
            continue
        if not tok.startswith("-"):
            return tok
    return None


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
    sub = first_positional(rest)
    if sub is None:
        print("用法：bridge <check|lint|preview|pack|start|run|submit|results|restore|stop|status|fetch-logs> [參數] [--yes]")
        return 2
    rt = runtime()
    if not rt:
        return 2
    state, ws, py = rt
    local = "--local" in rest
    if sub in COLAB_CMDS and not (sub == "run" and local):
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
    print("[data-review-bridge] " + " ".join(cmd), flush=True)
    stdin = None if sys.stdin and sys.stdin.isatty() else subprocess.DEVNULL
    code = subprocess.call(cmd, cwd=str(ws), env=tool_env(), stdin=stdin)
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
    print("[data-review-bridge] " + " ".join(cmd), flush=True)
    stdin = None if sys.stdin and sys.stdin.isatty() else subprocess.DEVNULL
    return subprocess.call(cmd, cwd=str(ws), env=tool_env(), stdin=stdin)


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
            p.add_argument("--workspace", type=Path, default=default_workspace(),
                           help=f"local folder for the upstream workspace (env DATA_REVIEW_HOME; default ~/{REPO_NAME})")
        if name == "install":
            p.add_argument("--dry-run", action="store_true")
            p.add_argument("--colab-cli", action="store_true", help="also install the Colab CLI on a local-capable machine")
            p.add_argument("--no-cli", action="store_true", help=f"never run uv tool install {COLAB_PACKAGE}")
    args = parser.parse_args(argv)
    return {"detect": cmd_detect, "install": cmd_install, "status": cmd_status}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_DATA_REVIEW_BRIDGE_SCRIPTS_REVIEW_BRIDGE_SETUP_PY_932D7178FE

test -f "{{SYNC_ROOT}}/skills/data-review-bridge/SKILL.md" && echo "data-review-bridge installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
