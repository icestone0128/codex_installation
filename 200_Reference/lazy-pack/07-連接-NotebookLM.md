# 07-連接-NotebookLM

> 2026-05-24 更新：本文件已改為自含式 Skill 安裝文件。請使用文末「內建 Skill 完整安裝內容」，不需要額外的舊版獨立 skills 子目錄。


## 目標

讓 Codex、Claude、AntiGravity 都能讀取 NotebookLM，並固定 NotebookLM 成品下載與整理路徑。

## 前置條件

- 三 Agent 中至少一個現在可用；三者原生入口由 Item 16 預先準備。
- 已有 Google 帳號並可使用 NotebookLM。
- 已決定 `{{NOTEBOOKLM_OUTPUT}}`（NotebookLM 成品的主資料夾），例如 `~/Documents/NotebookLM`。
- 若使用 NotebookLM MCP，需已安裝對應 CLI，並確認可登入 Google 帳號。

## 建立輸出資料夾

建立主資料夾與成品分類：

```bash
mkdir -p "{{NOTEBOOKLM_OUTPUT}}"/{slides,infographics,audio,video,docs,sheets,mindmaps,quizzes,comics,sites}
```

用途：

- `slides`：簡報
- `infographics`：資訊圖表
- `audio`：音訊
- `video`：影片
- `docs`：文件
- `sheets`：試算表
- `mindmaps`：心智圖
- `quizzes`：測驗
- `comics`：漫畫（Studio 的 comic；預設下載成一份 PDF，也可以逐頁存成 PNG／JPG，那時下載目標是一個資料夾）
- `sites`：互動網站（Studio 的 site；下載成單一 `.html` 檔）

資料夾名稱是這份文件自己的分類，上游沒有規定；下載時用 `output_path`（MCP）或 `--output`（CLI）指到對應的子資料夾。帳號的 Studio 還沒有漫畫或互動網站時，這兩個資料夾留空即可。

## NotebookLM MCP 安裝與設定

上游：[`jacob-bd/gemini-notebook-mcp-cli`](https://github.com/jacob-bd/gemini-notebook-mcp-cli)（MIT；舊名 `notebooklm-mcp-cli`，PyPI 套件名稱與 `nlm`、`notebooklm-mcp` 指令名稱不變）。

### 共用步驟：安裝（每次都取最新版）

```bash
uv tool install --force --upgrade --python 3.12 notebooklm-mcp-cli
nlm login --check
command -v notebooklm-mcp
```

- Python 3.12 是相容上限，不是鎖定套件版本；上游要求 Python 3.11 以上。
- 安裝後先唯讀檢查登入，不直接登入。`nlm login --check` 顯示 `Authentication valid` 就不用再登入；第一次安裝或登入失效時它會失敗，這時照下方〈登入信任邊界與有限修復〉第 2、3 步：取得本人同意後執行一次可視的 `nlm login`，再跑一次 `nlm login --check`。
- 之後要更新，重跑第一行即可，既有登入不受影響。更新只換掉磁碟上的程式，已經開著的 Agent 裡，MCP 還在跑舊版：更新後把三個 Agent（或它們的 MCP）重新載入，`nlm login --check` 顯示 `Authentication valid` 才算完成。
- 要用 0.21.2 以上，更舊的先更新再用。舊版有已公開的安全漏洞：在專案資料夾裡啟動時，負責跟鑰匙圈溝通的小程式會先載入那個專案自帶的同名 Python 檔，打開來路不明的專案就可能讓登入金鑰外洩（plain file 模式也會觸發）；另外，MCP 開公開連結、邀請協作者和上傳本機檔案都沒有確認關卡。
- 只用 `uv tool`（或 pipx、獨立的虛擬環境）安裝。用 `pip install --user` 裝的，protected 模式找不到那個小程式；`nlm doctor` 或登入時看到「credential helper」無法執行的訊息，就是安裝方式不對，照第一行重裝。
- 以 `command -v notebooklm-mcp` 的輸出當作 `{{NOTEBOOKLM_MCP_COMMAND}}`。

### 共用契約：登入信任邊界與有限修復

這個第三方工具以專用瀏覽器的 Cookie session 連接 NotebookLM，不是 Google Workspace MCP 的 OAuth。兩者不能共用憑證或互相修復；本流程不提高 Google Workspace 的 permissions。Agent 介面上的 MCP OAuth／授權按鈕對它沒有作用，不要引導本人去按。

1. 先唯讀檢查 `nlm --help`、`nlm login --help`、`nlm login --check`、`nlm auth storage status`（目前是 plain file 還是 protected）與三個 Agent 的既有 MCP command／下載設定。不要只看 server 名稱就認定缺少安裝：任何 server 的 `command` 檔名是 `notebooklm-mcp` 就算已設定。AntiGravity 要看 `{{GEMINI_CONFIG}}/mcp_config.json`、`{{GEMINI_HOME}}/antigravity/mcp_config.json`，以及專案裡若有的 `.agents/mcp_config.json`。
   - macOS 上先跑附錄的 `python3 <路徑>/check_notebooklm.py --project .`，一次看完 CLI、登入資料檔、三個 Agent 的 MCP 與下載資料夾；它不連網，所以登入有沒有過期仍要接著跑 `nlm login --check`。
   - `nlm doctor` 可以補看安裝路徑、預設 profile、儲存模式與瀏覽器。它會載入登入資料（protected 模式可能跳鑰匙圈視窗；plain file 模式會在鑰匙圈寫入再刪掉一筆測試項目）並印出帳號 email，回報時去敏；它的「AI Tool Configurations」段只檢查少數客戶端，不含 Codex 與 AntiGravity，那裡寫沒設定不能當成缺 MCP 的證據。
   - `nlm doctor auth-replay` 不是唯讀檢查：它會逼 Google 換發一次 Cookie，預設還會拿專用瀏覽器 profile 開一個無頭瀏覽器比對。遇到「重開 profile 就被登出」的 Workspace 帳號，這一步本身就可能讓登入失效。只有本人同意才跑；這類帳號加 `--no-cdp` 只做前兩項，或乾脆不跑。
   - `nlm login --check` 失敗要看原因：「Credentials have expired」「No saved credentials」才是登入失效；「Could not verify NotebookLM credentials」是網路或連線問題，認證可能還有效，先查網路或稍後再試，不要因此要求重新登入。
   - 已有登入資料、卻顯示失效時，重登前先請本人用平常的瀏覽器打開 NotebookLM（可能轉到 `notebook.google.com`），確認同一個帳號能正常使用。網站本身就進不去，多半是帳號年齡、地區或 Workspace 管理員政策擋下，這時停止並請本人找管理員，Agent 不設法繞過，也不重登。
2. 只有驗證失效且本人同意時，執行一次可視 `nlm login`，由本人選帳號及完成授權。登入要在本人看得到的一般終端機視窗執行，不在 Agent 的背景、headless 或 sandbox 終端機裡反覆嘗試（那裡開不出登入瀏覽器，只會一再逾時）；本人登入完只要回一句「登入完成」。瀏覽器沒開或開錯瀏覽器時，可請本人用 `nlm config set auth.browser chrome`（或環境變數 `NLM_BROWSER`）指定後只重試一次，仍不行就停止並記下 CLI 原始錯誤。不讀取、複製或要求貼出 Cookie、瀏覽器 profile、登入畫面中的 token。用 Chrome 系瀏覽器登入前，請本人先把該瀏覽器完全結束（macOS 按 Cmd+Q），否則會出現 remote debugging 錯誤。不使用 `nlm login --manual`／`--file` 手動匯入 Cookie，也不用 MCP 的 `save_auth_tokens` 代貼 Cookie。這個 MCP 伺服器自帶的說明會叫 Agent 一遇到認證錯誤就自己跑 `nlm login`、失敗再改用 `save_auth_tokens`；兩者衝突時以本條為準，不照它做。登入只用內建方式：`--provider openclaw` 與 `--cdp-url` 會改接一個外部管理、開著除錯埠的瀏覽器，直接用那裡已登入的 Google 帳號，Agent 不加這兩個參數，也不替本人打開任何瀏覽器的 remote debugging。`NOTEBOOKLM_RPC_TRANSPORT=cdp` 是實驗功能，改由專用瀏覽器代送每個請求；上游只建議在 `nlm doctor auth-replay` 判定 `browser_bound_replay` 時才開，要不要開由本人決定，不預先寫進三個 adapter 的 `env`。
3. 登入後只再跑一次 `nlm login --check`。仍失敗就停止，回報失敗在哪一階段、去敏後錯誤、CLI 路徑、已做過的檢查與唯一的下一步；不以反覆重裝、刪除 profile、新增第二個 MCP 或改用別的 NotebookLM 套件代替診斷，也不改成要本人搬運筆記本內容。
4. 本人重新登入後，正在跑的 MCP 可能還拿著舊的登入：先呼叫 MCP 的 `refresh_auth` 讓它重讀，仍不行再重載 Agent。CLI 通過但 Agent 工具未載入，合併原有設定並只重載受影響的 Agent；保留原下載位置與既有帳號，不另建立同義 server。
5. 以工具可用性與本人指定的測試 notebook 做最小唯讀驗收；安裝成功不代表登入成功。列出筆記本時先只回報連線成功與數量，本人沒要求就不念出私人筆記本標題；建立、上傳來源、分享、下載或刪除前，先說明影響並取得同意；哪些動作工具自己會擋、哪些不會，見〈確認關卡與上傳檔案的位置〉。

儲存選項以當前 `nlm login --help` 為準，支援時優先 OS keystore 的 protected storage；不擅自搬移既有認證；如果 `~/.notebooklm-mcp-cli` 已經在同一台電腦上被搬過位置，由本人跑 `nlm auth storage relocate` 更新安裝身分。要改裝比現在更舊的版本之前，先由本人把每個 protected profile 轉回 file（舊版看不懂 `credentials.enc`）。無人值守的 refresh 仍受同一失敗停止邊界約束，不把它當成無限重登迴圈。

### 共用契約：認證存放位置與 protected 模式

- **位置**：CLI 與 MCP 的設定、登入資料與專用瀏覽器 profile 都在本機 `~/.notebooklm-mcp-cli/`（`profiles/<名稱>/` 放登入資料，`chrome-profiles/` 放已登入 Google 的專用瀏覽器）。整個資料夾不放進 Google Drive、chezmoi、Git、LazyPack、Obsidian 或雲端備份，也不複製到別台電腦。
- **兩種模式**：plain file 模式把 Cookie 存成可讀的 `profiles/<名稱>/cookies.json`（權限 `0600`；預設帳號另有根目錄 `auth.json` 鏡像，很舊的版本留下的 profile 裡也可能還有一份 `auth.json`）；protected 模式把 Cookie 加密成 `credentials.enc`，金鑰放 macOS 鑰匙圈，磁碟上沒有明文 Cookie。新帳號第一次 `nlm login` 會問要哪一種，或用 `--storage protected` 直接指定。只有在本人的終端機視窗裡才會問：從 SSH 或非互動的終端機登入新帳號時不會問，直接存成 plain file。
- **protected 開不起來就停**：選了 protected、鑰匙圈卻鎖著或打不開時，新版會在開瀏覽器之前停下、什麼都不存，不再像以前那樣改存明文。請本人解鎖鑰匙圈，回到桌面重跑一次；Agent 不改用 `--storage file` 繞過，要不要改存明文由本人決定。
- **protected 防不到的對象**：它擋的是備份、雲端同步資料夾或資料夾外流讓 Cookie 被讀走；同一個 Mac 使用者帳號底下跑的其他程式，仍然可以向鑰匙圈要金鑰，所以不要把它當成對抗本機惡意程式的防線。
- **改模式要本人同意**：`nlm auth storage set protected|file` 會加密或解密並刪掉另一種格式的檔案，屬於改動既有認證，由本人決定後才跑；`nlm setup` 精靈裡的 Credential protection 選項做的是同一件事，規則相同。存了好幾個登入時，`set` 沒帶 `--profile` 和精靈都會跳出勾選清單；新版在一個都沒勾的情況下按 Enter，會直接改掉游標停著的那一個登入，不想改就按 Esc 離開。`NLM_AUTH_STORAGE` 環境變數會暫時強制儲存模式，只供測試，不寫進 shell 設定或三個 adapter 的 `env`；它和磁碟上的設定不一致時，既有帳號重新登入、更新登入狀態、MCP 儲存登入，以及 `set` 與 `resolve` 都會被拒絕，拿掉這個變數才會恢復。`nlm auth storage resolve`（含 `--discard-inaccessible`、`--clear-marker`）、`nlm login --clear`、`nlm login profile delete` 會刪除登入資料或瀏覽器 profile，`nlm login profile rename` 在 plain file 模式會把整個登入資料夾連同專用瀏覽器 profile 搬到新名稱，改的是預設帳號時連設定檔也一起改（protected 模式的 profile 目前直接拒絕改名），這幾個 Agent 都不自行執行。
- **protected 只能在已登入的桌面 session 用**：SSH 連線、開機後尚未登入、或沒有桌面的排程環境打不開鑰匙圈，`nlm auth refresh` 與 MCP 會失敗。要在無人值守的機器定期 refresh，先和本人確認：該帳號維持 plain file 模式（接受明文 Cookie 的風險），或只在登入桌面後才跑排程。
- **鑰匙圈授權視窗**：`uv` 更新 Python、或 MCP 改由另一個 Python 執行檔啟動時，macOS 會跳一次鑰匙圈存取視窗，要輸入 Mac 登入密碼並按「永遠允許」。這一步只能由本人做，Agent 不代按、不輸入密碼；60 秒沒人回應會報「approve the Keychain popup and retry」（偵測到 SSH 連線時只等 10 秒），但那個視窗不會自己消失：本人回來後先關掉舊視窗，重跑一次 `nlm login --check`，再對新跳出的視窗輸入密碼並按「永遠允許」。每週自動更新後，建議本人在桌面手動跑一次 `nlm login --check` 把視窗處理掉，再讓排程接手。
- **換電腦**：protected 的金鑰綁在原本那台電腦的鑰匙圈，複製過去的資料夾會被拒絕開啟；新電腦一律重新 `nlm login`。
- **protected 管不到的地方**：專用瀏覽器 profile 本身、手動匯出的 `cookies.txt`、寫在 shell 設定或 MCP 設定裡的 `NOTEBOOKLM_COOKIES` 環境變數、舊版留下的 `~/.notebooklm-mcp/auth.json`、舊版寫出的除錯網頁檔（例如 `debug_page.html`，新版已不再產生，但舊檔不會自動刪）。發現這類檔案時回報位置，由本人決定是否移到垃圾桶。
- **不把 Cookie 寫進 MCP 設定**：三個 adapter 都不設 `NOTEBOOKLM_COOKIES`、`NOTEBOOKLM_CSRF_TOKEN`、`NOTEBOOKLM_SESSION_ID`。前者會蓋過 `nlm login` 存的登入，過期後 MCP 會一直報認證失效、怎麼重登都沒用；後兩者已不需要，舊值反而會擋住自動更新。

### 共用契約：多帳號 profile

- 每個 Google 帳號一個具名 profile：`nlm login --profile <名稱>` 建立，`nlm login profile list` 唯讀列出（會顯示帳號 email，回報時去敏）。名稱只用英數、`-`、`_`、`.`，protected 模式才收。
- `nlm login switch <名稱>` 會改掉所有指令與 MCP 的預設帳號，只有本人明確要求換預設帳號時才跑；單次操作改用 `--profile <名稱>`。
- MCP 的 `profile` 工具切換帳號只到 MCP server 重啟為止，而且多個對話共用同一個 server 時會一起被切到；只有本人要求時才帶 `make_default=true`。工具回報目前使用的帳號時，要轉告本人一次。
- Firefox 登入無法證明目前是哪個 Google 帳號，對既有 profile 重新登入要先請本人確認帳號，再加 `--force`。
- 公司的 Workspace 企業版用 `NOTEBOOKLM_BASE_URL` 等環境變數指定位址，這些變數作用在整個行程；個人帳號與企業帳號要分開的 shell 或 MCP 設定，不混在同一個 server。
- 有些 Workspace 帳號只要專用瀏覽器 profile 被重新開啟就會被 Google 登出；遇到時設 `NOTEBOOKLM_DISABLE_HEADLESS_REFRESH=1` 關掉背景 refresh，改由本人需要時手動登入。關掉之後 `nlm auth refresh --http-only` 仍可用：它不開瀏覽器，只更新部分 Cookie 與頁面 token，而且要先通過一次已登入的 API 呼叫才會存檔；已經完全過期的登入它救不回來。

### 共用契約：下載資料夾

MCP 的下載工具只會把檔案寫進單一下載資料夾（上游的安全修補，防止惡意來源把檔案寫到 shell 設定或 Agent 規則檔）。沒設定時會存到 `~/Downloads/gemini-notebook`。三個 Agent 都要設定同一個環境變數，讓成品落在 `{{NOTEBOOKLM_OUTPUT}}`，並可指定 `slides/`、`audio/` 等子資料夾：

```text
NOTEBOOKLM_DOWNLOAD_DIR={{NOTEBOOKLM_OUTPUT}}
```

### 共用契約：確認關卡與上傳檔案的位置

- **MCP 會先停下來的動作**：上傳本機檔案（`source_add` 的 `source_type=file`）、開公開連結（`notebook_share_public`；拿到連結的人看得到整本筆記本和所有來源，只想分享單一成品也一樣；關掉不用確認）、邀請協作者（`notebook_share_invite`、`notebook_share_batch`）、一次對多本筆記本生成（`batch` 的 `studio`）、含生成步驟的 `pipeline`，沒帶 `confirm=true` 時只回傳 `confirmation_required` 和預覽，什麼都還沒做。單次生成與各種刪除本來就要 `confirm=true`。`pipeline` 不能放刪除筆記本的步驟，要蓋掉同名的既有 pipeline 得另外帶 `overwrite=true`。
- **做法**：第一次不帶 `confirm`，把預覽裡的檔案路徑、分享對象或生成設定給本人看；本人同意後，用同樣的參數加上 `confirm=true` 再送一次，回傳 `success` 才算做了；本人剛才已經同意過同一個檔案或對象，而且預覽相符，就不必再問一次。`confirm` 是 Agent 自己填的，只能防手滑，不能代替本人同意，所以不預先帶上。
- **`nlm` 指令沒有同樣的關卡**：`nlm source add --file`、`nlm share public`、`nlm share invite`、`nlm share batch`、`nlm batch studio`、`nlm pipeline run` 一執行就生效，不會問，也沒有 `--confirm` 這個參數。Agent 改用 CLI 時，要自己先問過本人才下指令。
- **有些位置的檔案一律傳不上去**，MCP 與 CLI 都擋，看的是捷徑（symlink）解開後的真實路徑：路徑中有 `.claude`、`.codex`、`.gemini`、`.agents`、`.config`、`.local`、`.git`、`.github`、`.ssh`、`.aws` 這類隱藏資料夾，檔名是 `.env` 或 `.env.` 開頭，或位於系統資料夾、`~/.notebooklm-mcp-cli/`，會回 `Refusing to read …`。Agent 暫存區裡的草稿（例如 AntiGravity 的 `{{GEMINI_HOME}}/antigravity/brain/`）因此傳不上去，先存到專案資料夾再上傳；憑證和設定檔被擋是應該的，不要搬出來繞過。
- 想把可上傳的範圍縮到指定資料夾，可以在三個 adapter 的 `env` 加 `NOTEBOOKLM_ALLOWED_FILE_DIRS`（macOS 用 `:` 分隔多個資料夾）；加了之後，MCP 只收清單裡的資料夾，其他一律拒絕（`nlm` 指令要在 shell 另外設才會生效）。這是選用設定，由本人決定。

### Codex adapter

在 `{{CODEX_CONFIG}}` 加入：

```toml
[mcp_servers.gemini-notebook-mcp]
command = "{{NOTEBOOKLM_MCP_COMMAND}}"
args = []
startup_timeout_sec = 30
tool_timeout_sec = 120

[mcp_servers.gemini-notebook-mcp.env]
NOTEBOOKLM_DOWNLOAD_DIR = "{{NOTEBOOKLM_OUTPUT}}"
```

### Claude adapter

```bash
claude mcp add --scope user gemini-notebook-mcp \
  -e NOTEBOOKLM_DOWNLOAD_DIR="{{NOTEBOOKLM_OUTPUT}}" \
  -- "{{NOTEBOOKLM_MCP_COMMAND}}"
claude mcp list
```

`claude mcp list` 顯示 `gemini-notebook-mcp ... ✔ Connected` 才算完成。

### AntiGravity adapter

在 `{{GEMINI_CONFIG}}/mcp_config.json` 的 `mcpServers` 加入：

```json
"gemini-notebook-mcp": {
  "command": "{{NOTEBOOKLM_MCP_COMMAND}}",
  "args": [],
  "env": { "NOTEBOOKLM_DOWNLOAD_DIR": "{{NOTEBOOKLM_OUTPUT}}" }
}
```

不用 `nlm setup add antigravity` 代替：它寫的是另一個檔 `{{GEMINI_HOME}}/antigravity/mcp_config.json`，寫入的項目沒有 `NOTEBOOKLM_DOWNLOAD_DIR`，而且只認得 `gemini-notebook-mcp`、`notebooklm-mcp`（以及 command 指向 `notebooklm-mcp` 的 `notebooklm`）這幾個名稱，自訂名稱的既有 server 會被當成沒設定而再加一份。`nlm setup add` 對其他客戶端同樣不設下載資料夾。`nlm setup add gemini` 也不是給 AntiGravity 用的：上游已不支援 Gemini CLI，這個名稱現在只會印出 Gemini 桌面 App 的手動設定步驟。若 `{{GEMINI_HOME}}/antigravity/mcp_config.json` 已經有 NotebookLM 項目，給它同樣的 `env`，讓兩份一致，不再新增第三份。

## 可選：安裝 NotebookLM 內容製作 Skills

如果下載者要用 NotebookLM 做架構控制或簡報工作流，可安裝：

```bash
for skill in notebooklm-architecture presentation-workflow; do
  mkdir -p "{{SYNC_ROOT}}/skills/$skill"
  test -f "{{SYNC_ROOT}}/skills/$skill/SKILL.md" && echo "$skill installed"
done
```

安裝請使用本文文末「內建 Skill 完整安裝內容」；不需要額外複製舊版獨立 skills 子目錄。

## 可選：NotebookLM YAML 到圖片式簡報的橋接

若目標是「NotebookLM 風格，但想要更固定的視覺語法、版型路由與逐頁圖片控制」，可搭配安裝：

- `presentation-workflow`：產生或修正 NotebookLM YAML style specification。
- `yaml-image-deck`：把通用主題轉成 YAML-controlled image-first deck，使用固定視覺語法、受控版型、黃金樣張與逐頁 image generation。
- `soil-image-deck`：當需求明確是教學簡報，且需要 SOIL 六引擎、引起動機 / 維持注意 / 喚起行動時使用。

建議路由：

| 使用情境 | 建議工具 |
|---|---|
| 連接 NotebookLM、讀取 notebook、下載成品 | NotebookLM MCP / connector |
| 設計 NotebookLM Soul / Body Framework | `notebooklm-architecture` |
| 產生 NotebookLM YAML 風格規格與逐頁規劃 | `presentation-workflow` |
| NotebookLM 風格但改由當前 Agent 原生生圖或已核准 fallback 生圖，再打包圖片式 PPTX | `yaml-image-deck` |
| SOIL 教學圖片式 PPTX | `soil-image-deck` |

`yaml-image-deck` 對應 LazyPack Item 38：`38-YAML-Image-Deck-Skill-安裝.md`。不要把它併入 `presentation-workflow`；前者負責透過當前 Agent 的原生生圖能力或已核准 fallback 生產圖片式 deck，後者負責 NotebookLM YAML 風格規格與簡報工作流。

## 驗證

1. 重載本次已設定的 Codex、Claude 或 AntiGravity adapter。
2. 請當前 Agent 檢查 NotebookLM 工具是否可用。
3. 測試列出 notebooks 或讀取一個測試 notebook；回報只寫成功與數量，不列私人標題。
4. 用 MCP 下載成品時，確認檔案落在 `{{NOTEBOOKLM_OUTPUT}}` 對應子資料夾，而不是 `~/Downloads/gemini-notebook`。

## 踩坑修正

- MCP 設定改完後，工具不一定立刻出現，通常要重載當前 Agent；共享 CLI 的 Cookie session 與各 Agent 的 MCP 載入狀態要分開驗證。
- 不要假設 `nlm mcp` 一定能當 Codex MCP command；以 `command -v notebooklm-mcp` 或實際可執行檔為準。
- 如果 NotebookLM 工具未載入，先檢查 `command` 是否是完整絕對路徑。
- Google 帳號登入狀態會影響 NotebookLM 讀取；先跑 `nlm login --check`，失效時照〈登入信任邊界與有限修復〉取得本人同意後，再執行一次可視的 `nlm login`。無人值守的機器可用 `nlm auth refresh` 更新登入狀態，失敗時同樣停下來回報，不反覆重登；protected 模式在 SSH 或未登入桌面時無法 refresh，見〈認證存放位置與 protected 模式〉。
- MCP 下載的檔案跑到 `~/Downloads/gemini-notebook`：代表該 Agent 的 adapter 沒設 `NOTEBOOKLM_DOWNLOAD_DIR`，補上後重載 Agent。
- 登入逾時或網域不符：Google 把 NotebookLM 改名為 Gemini Notebook，登入可能轉到 `notebook.google.com`；舊版 CLI 會登入逾時，更新到最新版即可。
- MCP 名稱：上游 0.13 起建議的伺服器名稱是 `gemini-notebook-mcp`，舊名 `notebooklm`、`notebooklm-mcp` 會被 `nlm setup` 標成 old name。舊名照常可用；要改名時三個 adapter 一起改，AntiGravity 若同時有 `{{GEMINI_HOME}}/antigravity/mcp_config.json`，兩份都要改，權限清單裡的 `mcp(notebooklm/...)` 也要跟著換成新名稱。

## 附錄：唯讀診斷程式（macOS）

`check_notebooklm.py` 只用 Python 標準函式庫（3.9 以上），一次檢查上面〈登入信任邊界與有限修復〉第 1 步要看的東西，每項印一行 `OK`、`WARN` 或 `FAIL`，最後只給一個「下一步」：

- `nlm`、`notebooklm-mcp` 在不在 PATH 上；版本從 uv 安裝資料夾讀，不跑 `nlm --version`（那個指令會連 PyPI 查新版）。
- `~/.notebooklm-mcp-cli/`（或 `NOTEBOOKLM_MCP_CLI_PATH` 指定的位置）裡，各 profile 有沒有登入資料檔，是 protected（`credentials.enc`）還是 plain file。只看檔案在不在，不開檔，所以不會跳鑰匙圈視窗；也不印 profile 名稱。
- 三個 Agent 有沒有 `command` 檔名是 `notebooklm-mcp` 的 server（名稱不拘）：Claude 看 `~/.claude.json`（user scope 與本專案的 local scope）和專案的 `.mcp.json`；Codex 看 `$CODEX_HOME/config.toml`（預設 `~/.codex`）；AntiGravity 看 `{{GEMINI_CONFIG}}/mcp_config.json`、`{{GEMINI_HOME}}/antigravity/mcp_config.json` 和專案的 `.agents/mcp_config.json`。每個項目都要有 `NOTEBOOKLM_DOWNLOAD_DIR`、command 是存在的絕對路徑、沒有 `NOTEBOOKLM_COOKIES` 這類變數（只印變數名稱，不印值）。
- 所有項目的下載資料夾是不是同一個、資料夾在不在；舊版的 `~/.notebooklm-mcp/auth.json` 還在就提醒。

它不執行 `nlm` 或 `notebooklm-mcp`、不連網、不改任何檔案；輸出把家目錄換成 `~`、把 email 換成 `<email>`，出錯也不印 traceback；某個資料夾沒有讀取權限或某一項檢查出錯，只把那一項判 WARN，其他項目照常檢查。看不出登入是否過期，全部 OK 之後仍要跑 `nlm login --check`。結束碼：0 全部 OK、1 有 WARN 或 FAIL、2 參數錯誤。

使用方式：把下面的程式碼存成 `check_notebooklm.py`，放在專案資料夾以外的地方（例如自己的工具資料夾），在要檢查的專案資料夾裡執行：

```bash
python3 <路徑>/check_notebooklm.py --project .
python3 <路徑>/check_notebooklm.py --project . --json
```

第二行加 `--json`，輸出給程式讀。

`--home <資料夾>`（或環境變數 `NOTEBOOKLM_CHECK_HOME`）可改看另一個家目錄，測試用。三個 Agent 都用同一支程式與同樣的指令。這台電腦的主版本在 `{{SETUP_REPO}}/200_Reference/scripts/notebooklm/check_notebooklm.py`，測試在同資料夾的 `tests/`。

<!-- BEGIN EMBEDDED_SCRIPT:check_notebooklm.py -->

```python
#!/usr/bin/env python3
"""Read-only NotebookLM MCP check for macOS (LazyPack Item 07).

Looks at what is on disk and prints one OK / WARN / FAIL line per item plus a
single next step. It never runs nlm or notebooklm-mcp (`nlm --version` asks
PyPI for updates and nlm creates its storage folder), never opens login data
(so no Keychain prompt), never connects to the network, and never prints an
e-mail address, a profile name, a cookie or the home folder path.

Checked:
  nlm / notebooklm-mcp   on PATH; version read from the uv tool's dist-info
  login data             ~/.notebooklm-mcp-cli (or NOTEBOOKLM_MCP_CLI_PATH):
                         whether profiles hold credentials.enc (protected) or
                         cookies.json / auth.json (plain); existence only
  Claude MCP             ~/.claude.json (user and this project's local scope)
                         and <project>/.mcp.json
  Codex MCP              $CODEX_HOME/config.toml (default ~/.codex)
  AntiGravity MCP        ~/.gemini/config/mcp_config.json,
                         ~/.gemini/antigravity/mcp_config.json and
                         <project>/.agents/mcp_config.json
  download folder        every NotebookLM entry sets the same
                         NOTEBOOKLM_DOWNLOAD_DIR and the folder exists

A server counts as NotebookLM when its command's file name is notebooklm-mcp,
whatever the server is called. Whether the login has expired cannot be seen
without the network: run `nlm login --check` for that.

Exit codes: 0 everything OK; 1 at least one WARN or FAIL; 2 wrong arguments.

Examples:
  python3 check_notebooklm.py
  python3 check_notebooklm.py --project . --json
  NOTEBOOKLM_CHECK_HOME=/tmp/fakehome python3 check_notebooklm.py
"""

from __future__ import annotations  # "dict | None" hints on Python 3.9

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

try:
    import tomllib  # Python 3.11+
except ImportError:  # macOS system Python is 3.9
    tomllib = None

OK, WARN, FAIL = "OK", "WARN", "FAIL"
ALL_OK, PROBLEM, USAGE = 0, 1, 2
MCP_NAMES = ("notebooklm-mcp", "notebooklm-mcp.exe")
DOWNLOAD_VAR = "NOTEBOOKLM_DOWNLOAD_DIR"
# Item 07 says these never belong in an MCP config: the first overrides the saved login.
COOKIE_VARS = ("NOTEBOOKLM_COOKIES", "NOTEBOOKLM_CSRF_TOKEN", "NOTEBOOKLM_SESSION_ID")
PROTECTED_FILES = ("credentials.enc",)
PLAIN_FILES = ("cookies.json", "auth.json")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
INSTALL = "uv tool install --force --upgrade --python 3.12 notebooklm-mcp-cli"
SAFE_VERSION = "0.21.2"  # below it: GHSA-q56g-hvqw-f948 and no MCP confirmation before uploads and sharing


class Check:
    def __init__(self, name: str, status: str, detail: str, next_step: str | None = None, rank: int = 99):
        self.name, self.status, self.detail, self.next_step, self.rank = name, status, detail, next_step, rank


# --- small helpers ---------------------------------------------------------------


def _is_dir(path) -> bool:
    return os.path.isdir(str(path))


def _is_file(path) -> bool:
    return os.path.isfile(str(path))


def _blocked(path: Path) -> bool:
    """True when the nearest existing folder above path cannot be listed, so absence is unknown."""
    for parent in path.parents:
        if os.path.lexists(str(parent)):
            return not os.access(str(parent), os.R_OK | os.X_OK)
    return False


def _load_json(path: Path):
    """(data, error) where error is None, "missing" or "unreadable"."""
    if not _is_file(path):
        if os.path.lexists(str(path)) or _blocked(path):
            return None, "unreadable"
        return None, "missing"
    try:
        with path.open(encoding="utf-8-sig") as handle:
            return json.load(handle), None
    except (OSError, ValueError):
        return None, "unreadable"


def _servers(data) -> dict:
    servers = data.get("mcpServers") if isinstance(data, dict) else None
    return servers if isinstance(servers, dict) else {}


def _normalise(servers: dict) -> dict:
    """Keep only what is checked: {name: {"command": str, "env": {str: str}}}."""
    result = {}
    for name, entry in servers.items():
        if not isinstance(entry, dict):
            continue
        env = entry.get("env")
        env = {str(k): str(v) for k, v in env.items()} if isinstance(env, dict) else {}
        result[str(name)] = {"command": str(entry.get("command") or ""), "env": env}
    return result


def _parse_codex(text: str) -> dict:
    if tomllib is None:
        return _parse_codex_fallback(text)
    data = tomllib.loads(text)
    servers = data.get("mcp_servers")
    return _normalise(servers if isinstance(servers, dict) else {})


_KEY_PART = re.compile(r'"((?:[^"\\]|\\.)*)"|\'([^\']*)\'|([A-Za-z0-9_-]+)')
_PAIR = re.compile(r'\s*([A-Za-z0-9_-]+|"[^"]*")\s*=\s*("(?:[^"\\]|\\.)*"|\'[^\']*\')\s*,?')


def _key_parts(key: str) -> list:
    return [a or b or c for a, b, c in _KEY_PART.findall(key)]


def _toml_string(raw: str):
    raw = raw.strip()
    if raw.startswith('"'):
        end = re.match(r'"((?:[^"\\]|\\.)*)"', raw)
        return json.loads(f'"{end.group(1)}"') if end else None
    if raw.startswith("'"):
        end = raw.find("'", 1)
        return raw[1:end] if end > 0 else None
    return None


def _strip_comment(line: str) -> str:
    """Drop a trailing # comment, keeping any # inside a quoted string."""
    quote, escaped = None, False
    for index, char in enumerate(line):
        if quote == '"' and escaped:
            escaped = False
        elif quote == '"' and char == "\\":
            escaped = True
        elif quote and char == quote:
            quote = None
        elif not quote and char in "\"'":
            quote = char
        elif not quote and char == "#":
            return line[:index]
    return line


def _parse_codex_fallback(text: str) -> dict:
    """Enough TOML for [mcp_servers.<name>] command/env on Python 3.9 (no tomllib)."""
    servers: dict = {}
    current, in_env = None, False
    for line in text.splitlines():
        stripped = _strip_comment(line).strip()
        if not stripped:
            continue
        if stripped.startswith("[["):  # array of tables: never a plain server entry
            current, in_env = None, False
            continue
        header = re.match(r"^\[\s*([^\[\]]+?)\s*\]$", stripped)
        if header:
            parts = _key_parts(header.group(1))
            current, in_env = None, False
            if len(parts) >= 2 and parts[0] == "mcp_servers":
                current = servers.setdefault(parts[1], {"command": "", "env": {}})
                in_env = len(parts) == 3 and parts[2] == "env"
                if len(parts) > 3 or (len(parts) == 3 and not in_env):
                    current = None
            continue
        if current is None or "=" not in stripped:
            continue
        raw_key, value = (s.strip() for s in stripped.split("=", 1))
        parts = _key_parts(raw_key) or [raw_key]
        key = parts[0]
        if not in_env and len(parts) == 2 and key == "env":  # env.NAME = "..."
            parsed = _toml_string(value)
            if parsed is not None:
                current["env"][parts[1]] = parsed
            continue
        if len(parts) != 1:
            continue
        if in_env:
            parsed = _toml_string(value)
            if parsed is not None:
                current["env"][key] = parsed
        elif key == "command":
            current["command"] = _toml_string(value) or ""
        elif key == "env" and value.startswith("{"):
            for name, raw in _PAIR.findall(value.strip("{} ")):
                current["env"][name.strip('"')] = _toml_string(raw) or ""
    return servers


class Context:
    def __init__(self, home: Path, project: Path, environ: dict):
        self.home, self.project, self.environ = home, project, environ
        self.homes = {str(home), os.path.realpath(str(home))}
        real_home = environ.get("HOME")
        if real_home:
            self.homes |= {real_home, os.path.realpath(real_home)}

    def scrub(self, text: str) -> str:
        for prefix in sorted(self.homes, key=len, reverse=True):
            if prefix and prefix != "/":
                text = text.replace(prefix, "~")
        return EMAIL.sub("<email>", text)

    def label(self, path: Path) -> str:
        return self.scrub(str(path))

    def expand(self, value: str) -> str:
        if value == "~" or value.startswith("~/"):
            return str(self.home) + value[1:]
        return value

    def which(self, name: str):
        return shutil.which(name, path=self.environ.get("PATH", ""))


# --- checks ----------------------------------------------------------------------


def check_cli(ctx: Context) -> list:
    checks = []
    nlm = ctx.which("nlm")
    local = ctx.home / ".local" / "bin" / "nlm"
    if nlm:
        checks.append(Check("nlm", OK, "已安裝，在 PATH 上"))
    elif os.path.lexists(str(local)):
        nlm = str(local)
        checks.append(Check("nlm", WARN, "已安裝在 ~/.local/bin，但不在 PATH 上",
                            "把 ~/.local/bin 加進 PATH（可跑 `uv tool update-shell`），重開終端機", 2))
    else:
        checks.append(Check("nlm", FAIL, "找不到 nlm 指令",
                            f"取得本人同意後安裝：`{INSTALL}`（Item 07〈共用步驟：安裝〉）", 1))
        return checks
    version = _installed_version(Path(nlm), ctx)
    if version and _older(version, SAFE_VERSION):
        checks.append(Check("版本", WARN, f"notebooklm-mcp-cli {version} 有已公開的安全漏洞，要 {SAFE_VERSION} 以上",
                            f"取得本人同意後更新：`{INSTALL}`，再重新開啟三個 Agent（開著的 MCP 還在跑舊版）", 4))
    elif version:
        checks.append(Check("版本", OK, f"notebooklm-mcp-cli {version}（讀安裝資料，不連網查新版）"))
    else:
        checks.append(Check("版本", WARN, "看不出版本：可能不是用 uv tool 安裝",
                            f"用 `uv tool list` 確認；不是 uv 裝的就照 Item 07 改用 `{INSTALL}`", 40))
    mcp = ctx.which("notebooklm-mcp") or (
        str(ctx.home / ".local" / "bin" / "notebooklm-mcp")
        if os.path.lexists(str(ctx.home / ".local" / "bin" / "notebooklm-mcp")) else None)
    if mcp:
        checks.append(Check("notebooklm-mcp", OK, "已安裝"))
    else:
        checks.append(Check("notebooklm-mcp", FAIL, "有 nlm 但找不到 notebooklm-mcp",
                            f"取得本人同意後重裝：`{INSTALL}`", 3))
    return checks


def _older(version: str, floor: str) -> bool:
    """True when `version` is below `floor`; a version it cannot read is not called old."""
    numbers = re.match(r"\d+(?:\.\d+)*", version)
    if not numbers:
        return False
    return [int(n) for n in numbers[0].split(".")] < [int(n) for n in floor.split(".")]


def _installed_version(nlm: Path, ctx: Context):
    roots = []
    try:
        roots.append(Path(os.path.realpath(str(nlm))).parent.parent)
    except OSError:
        pass
    roots.append(ctx.home / ".local" / "share" / "uv" / "tools" / "notebooklm-mcp-cli")
    for root in roots:
        for info in sorted(root.glob("lib/python*/site-packages/notebooklm_mcp_cli-*.dist-info")):
            return info.name[len("notebooklm_mcp_cli-"):-len(".dist-info")]
    return None


def check_login(ctx: Context) -> list:
    custom = ctx.environ.get("NOTEBOOKLM_MCP_CLI_PATH")
    storage = Path(ctx.expand(custom)) if custom else ctx.home / ".notebooklm-mcp-cli"
    login_step = ("請本人在看得到的一般終端機視窗跑一次 `nlm login`，完成後再跑 `nlm login --check`"
                  "（Item 07〈登入信任邊界與有限修復〉第 2、3 步）")
    perm_step = "用 `ls -ld` 看 ~/.notebooklm-mcp-cli 與 profiles 的權限，應該是本人可讀；不要自行改權限，先回報"
    if not _is_dir(storage):
        if os.path.lexists(str(storage)) or _blocked(storage):
            return [Check("登入資料", WARN, "設定資料夾讀不到（權限不足）", perm_step, 5)]
        return [Check("登入資料", FAIL, "設定資料夾不存在：還沒登入過", login_step, 4)]
    if not os.access(str(storage), os.R_OK | os.X_OK):
        return [Check("登入資料", WARN, "設定資料夾讀不到（權限不足）", perm_step, 5)]
    profiles_dir = storage / "profiles"
    with_data, modes, default_has, unreadable = 0, set(), False, 0
    if _is_dir(profiles_dir):
        try:
            profiles = sorted(profiles_dir.iterdir())
        except OSError:
            return [Check("登入資料", WARN, "profiles 資料夾讀不到（權限不足）", perm_step, 5)]
        for profile in profiles:
            if not _is_dir(profile):
                continue
            if not os.access(str(profile), os.R_OK | os.X_OK):
                unreadable += 1
                continue
            found = [m for m, names in (("protected", PROTECTED_FILES), ("plain", PLAIN_FILES))
                     if any(_is_file(profile / n) for n in names)]
            if found:
                with_data += 1
                modes.update(found)
                default_has = default_has or profile.name == "default"
    if unreadable:
        return [Check("登入資料", WARN, f"{unreadable} 個 profile 資料夾讀不到（權限不足），另有 {with_data} 個有登入資料",
                      perm_step, 5)]
    if _is_file(storage / "auth.json"):  # plain mode mirrors the default profile here
        modes.add("plain")
        default_has = True
        with_data = max(with_data, 1)
    if not with_data:
        return [Check("登入資料", FAIL, "設定資料夾在，但沒有任何 profile 有登入資料", login_step, 4)]
    mode = "、".join(sorted(modes))
    detail = f"{with_data} 個 profile 有登入資料（{mode}；只看檔案在不在，沒讀內容）"
    if not default_has:
        return [Check("登入資料", WARN, detail + "；沒有名為 default 的 profile",
                      "跑 `nlm login --check` 確認預設帳號是哪個 profile、登入是否有效", 30)]
    return [Check("登入資料", OK, detail)]


def check_legacy(ctx: Context) -> list:
    legacy = ctx.home / ".notebooklm-mcp" / "auth.json"
    if _is_file(legacy):
        return [Check("舊版登入檔", WARN, "~/.notebooklm-mcp/auth.json 還在（舊版留下，不受 protected 模式保護）",
                      "把這個檔案的位置告訴本人，由本人決定要不要移到垃圾桶", 50)]
    return []


def _agent_sources(ctx: Context) -> list:
    """(agent, [(label, servers-or-None, error)])"""
    claude = []
    data, error = _load_json(ctx.home / ".claude.json")
    label = "~/.claude.json"
    if error != "missing":
        claude.append((label, _normalise(_servers(data)) if data is not None else None, error))
        projects = data.get("projects") if isinstance(data, dict) else None
        if isinstance(projects, dict):
            for key in {str(ctx.project), os.path.realpath(str(ctx.project))}:
                entry = projects.get(key)
                if isinstance(entry, dict) and _servers(entry):
                    claude.append((label + "（本專案 local scope）", _normalise(_servers(entry)), None))
    mcp_json = ctx.project / ".mcp.json"
    data, error = _load_json(mcp_json)
    if error != "missing":
        claude.append((ctx.label(mcp_json), _normalise(_servers(data)) if data is not None else None, error))

    codex = []
    codex_home = Path(ctx.expand(ctx.environ["CODEX_HOME"])) if ctx.environ.get("CODEX_HOME") else ctx.home / ".codex"
    codex_file = codex_home / "config.toml"
    if _is_file(codex_file):
        try:
            codex.append((ctx.label(codex_file), _parse_codex(codex_file.read_text(encoding="utf-8")), None))
        except (OSError, ValueError, UnicodeDecodeError):
            codex.append((ctx.label(codex_file), None, "unreadable"))

    antigravity = []
    for path in (ctx.home / ".gemini" / "config" / "mcp_config.json",
                 ctx.home / ".gemini" / "antigravity" / "mcp_config.json",
                 ctx.project / ".agents" / "mcp_config.json"):
        data, error = _load_json(path)
        if error != "missing":
            antigravity.append((ctx.label(path), _normalise(_servers(data)) if data is not None else None, error))
    return [("Claude", claude, "Claude adapter"), ("Codex", codex, "Codex adapter"),
            ("AntiGravity", antigravity, "AntiGravity adapter")]


def check_agents(ctx: Context):
    checks, downloads = [], []
    for agent, sources, section in _agent_sources(ctx):
        name = f"{agent} MCP"
        problems, found_in = [], []
        for label, servers, error in sources:
            if error == "unreadable":
                problems.append((f"{label} 讀不懂（格式錯誤或沒有讀取權限）",
                                 f"看 {label} 的格式與權限（`ls -l`），要修改先備份"))
                continue
            matches = {n: e for n, e in servers.items() if Path(e["command"]).name in MCP_NAMES}
            if not matches:
                continue
            found_in.append(label)
            if len(matches) > 1:
                problems.append((f"{label} 有 {len(matches)} 個 NotebookLM server",
                                 f"{label} 只留一個 NotebookLM server（Item 07 不建同義 server）"))
            for server, entry in matches.items():
                where = f"{label} 的 {server}"
                command = Path(ctx.expand(entry["command"]))
                if not command.is_absolute() or not os.access(str(command), os.X_OK):
                    problems.append((f"{where} 的 command 不是存在的絕對路徑",
                                     f"把 {where} 的 command 改成 `command -v notebooklm-mcp` 的結果，再重載 {agent}"))
                leaked = [v for v in COOKIE_VARS if v in entry["env"]]
                if leaked:
                    problems.append((f"{where} 設了 {'、'.join(leaked)}（值未顯示）",
                                     f"取得本人同意後，從 {where} 拿掉 {'、'.join(leaked)}，登入一律交給 `nlm login`"))
                value = entry["env"].get(DOWNLOAD_VAR, "").strip()
                if value:
                    downloads.append(value)
                else:
                    problems.append((f"{where} 沒有 {DOWNLOAD_VAR}",
                                     f"在 {where} 的 env 補上 {DOWNLOAD_VAR}（和其他 Agent 同一個資料夾），"
                                     f"再重載 {agent}（Item 07〈{section}〉）"))
        if not found_in:
            missing = "、".join(label for label, _, _ in sources) or "設定檔不存在"
            detail = f"沒有 command 指向 notebooklm-mcp 的 server（看過：{missing}）"
            if problems:
                detail += "；" + "；".join(p for p, _ in problems)
            checks.append(Check(name, FAIL, detail,
                                f"取得本人同意後，照 Item 07〈{section}〉加入 server，"
                                f"command 用 notebooklm-mcp 的絕對路徑，再重載 {agent}", 10))
        elif problems:
            checks.append(Check(name, WARN, "；".join(p for p, _ in problems), problems[0][1], 20))
        else:
            checks.append(Check(name, OK, f"已設定，有 {DOWNLOAD_VAR}（{'、'.join(found_in)}）"))
    return checks, downloads


def check_downloads(ctx: Context, values: list) -> list:
    if not values:
        return []
    distinct = sorted({os.path.normpath(ctx.expand(v)) for v in values})
    if len(distinct) > 1:
        shown = "、".join(ctx.scrub(v) for v in distinct)
        return [Check("下載資料夾", WARN, f"各 server 指到不同資料夾：{shown}",
                      f"把所有 NotebookLM server 的 {DOWNLOAD_VAR} 改成同一個資料夾，再重載受影響的 Agent", 25)]
    target = distinct[0]
    if not _is_dir(target):
        return [Check("下載資料夾", WARN, f"{ctx.scrub(target)} 不存在",
                      "照 Item 07〈建立輸出資料夾〉建立這個資料夾與分類子資料夾", 26)]
    return [Check("下載資料夾", OK, f"全部指到 {ctx.scrub(target)}，資料夾存在")]


# --- entry point -----------------------------------------------------------------


def _guarded(name: str, func, *args):
    """Run one check; a crash becomes a WARN for that item instead of ending the report."""
    try:
        return func(*args)
    except Exception as error:  # noqa: BLE001 - report the type only, never a traceback or path
        return [Check(name, WARN, f"這項檢查出錯（{type(error).__name__}），其他項目照常檢查",
                      f"回報「{name}」這一行的錯誤類型，不要因此改設定檔", 60)]


def collect(ctx: Context) -> list:
    checks = _guarded("nlm", check_cli, ctx)
    checks += _guarded("登入資料", check_login, ctx)
    downloads: list = []

    def agents(c):
        found, values = check_agents(c)
        downloads.extend(values)
        return found

    checks += _guarded("Agent MCP", agents, ctx)
    checks += _guarded("下載資料夾", check_downloads, ctx, downloads)
    checks += _guarded("舊版登入檔", check_legacy, ctx)
    return checks


def next_step(checks: list) -> str:
    for status in (FAIL, WARN):
        pending = [c for c in checks if c.status == status and c.next_step]
        if pending:
            return min(pending, key=lambda c: c.rank).next_step
    return ("跑 `nlm login --check` 確認登入沒有過期（本程式不連網，看不出來），"
            "再重載 Agent，請它列出 notebooks 做唯讀驗收（只回報數量）")


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        sys.stderr.write(f"參數錯誤：{message}\n")
        raise SystemExit(USAGE)


def _run(argv, out, environ) -> int:
    cli = _Parser(description=(__doc__ or "").split("\n\n", 1)[0],
                  epilog="結束碼：0 全部 OK；1 有 WARN 或 FAIL；2 參數錯誤",
                  formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--home", help="改看這個家目錄（測試用）；也可用環境變數 NOTEBOOKLM_CHECK_HOME")
    cli.add_argument("--project", default=".", help="一併檢查這個專案的 .mcp.json 與 .agents/mcp_config.json（預設目前資料夾）")
    cli.add_argument("--json", action="store_true", help="輸出 JSON")
    args = cli.parse_args(argv)
    home_value = args.home or environ.get("NOTEBOOKLM_CHECK_HOME") or environ.get("HOME") or str(Path.home())
    home = Path(home_value).expanduser()
    if not _is_dir(home):
        cli.error("--home 指定的不是資料夾")
    project = Path(args.project).expanduser()
    if not project.is_absolute():
        project = Path(os.path.abspath(str(project)))
    ctx = Context(home, project, environ)
    checks = collect(ctx)
    code = ALL_OK if all(c.status == OK for c in checks) else PROBLEM
    step = ctx.scrub(next_step(checks))
    if args.json:
        payload = {"checks": [{"name": c.name, "status": c.status, "detail": ctx.scrub(c.detail)} for c in checks],
                   "next_step": step, "exit_code": code}
        out.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
        return code
    for c in checks:
        out.write(ctx.scrub(f"[{c.status}] {c.name}：{c.detail}") + "\n")
    bad = [c for c in checks if c.status != OK]
    out.write(f"結果：{len(checks) - len(bad)} 項 OK、{sum(c.status == WARN for c in bad)} 項 WARN、"
              f"{sum(c.status == FAIL for c in bad)} 項 FAIL\n")
    out.write(f"下一步：{step}\n")
    return code


def main(argv: list | None = None, out=None, environ=None) -> int:
    if out is None:
        reconfigure = getattr(sys.stdout, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass
        out = sys.stdout
    try:
        return _run(argv, out, dict(os.environ) if environ is None else environ)
    except SystemExit:
        raise
    except Exception as error:  # never let a traceback print local paths
        step = "回報這個錯誤類型，不要改設定檔"
        if "--json" in (sys.argv[1:] if argv is None else argv):
            out.write(json.dumps({"checks": [], "error": f"內部錯誤：{type(error).__name__}",
                                  "next_step": step, "exit_code": PROBLEM}, ensure_ascii=False, indent=2) + "\n")
        else:
            out.write(f"[FAIL] 內部錯誤：{type(error).__name__}\n下一步：{step}\n")
        return PROBLEM


if __name__ == "__main__":
    raise SystemExit(main())
```

<!-- END EMBEDDED_SCRIPT:check_notebooklm.py -->

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`notebooklm-architecture`、`presentation-workflow`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- notebooklm-architecture ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "notebooklm-architecture：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "notebooklm-architecture：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/notebooklm-architecture"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
references/framework-spec.md
scripts/check_framework.py
tests/test_check_framework.py'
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
    printf '%s\n' "notebooklm-architecture：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/notebooklm-architecture.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "notebooklm-architecture：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/notebooklm-architecture.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "notebooklm-architecture：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "notebooklm-architecture：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "notebooklm-architecture：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/notebooklm-architecture"
# notebooklm-architecture/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/notebooklm-architecture/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/notebooklm-architecture/SKILL.md" <<'AGENT_LAZYPACK_NOTEBOOKLM_ARCHITECTURE_SKILL_MD_0E95F5A366'
---
name: notebooklm-architecture
description: "觸發：NotebookLM／Gemini Notebook 控制提示、Soul／Body Framework、來源檔、YAML 設定。建立可重用的架構來源檔。"
metadata:
  last-updated: "2027-01-02"
---

# NotebookLM Architecture

Gemini Notebook 是 NotebookLM 在 2026-07 改名後的名稱，兩個名字指同一個產品；本技能的檔名、指令與既有來源檔沿用舊名。

## Purpose

Create file-ready NotebookLM framework content that a teacher can save as a note, convert into a source, export to Google Docs, and reuse across notebooks.

Use two framework types:

- Soul Framework: control the AI role, tone, reasoning, teaching method, and knowledge-handling attitude.
- Body Framework: control the output structure, layout, numbering, visual format, table style, and required sections.

For the full source rules from the original document, read `references/framework-spec.md`.

## Workflow

1. Identify the requested framework target.
   - Use Soul Framework when the user asks for role, voice, persona, thinking logic, reasoning rules, teaching method, or conversation style.
   - Use Body Framework when the user asks for layout, format, section structure, table proportions, numbering rules, visual style, or output shape.
   - If both are needed, create two clearly separated framework file contents.

2. Name the framework.
   - Use the user's explicit name when provided.
   - Otherwise infer a short descriptive Chinese name from the purpose.

3. Output only reusable file content plus the required teacher workflow.
   - Wrap each file's content between `---檔案內容開始---` and `---檔案內容結束---`.
   - Put the framework declaration as the first line inside the wrapper.
   - After the file content, include the NotebookLM conversion steps.

4. Check the deliverable before handing it over: save it as a file and run `python3 scripts/check_framework.py <file> --expect soul|body|both`. Fix every ERROR until it prints `FRAMEWORK VALID`; each message gives the line and the fix.
   - Put each `[段落]` header on its own line, or follow it with a space or colon and the content; a `#` level, a number, `-` or `**` may come before it. This is the form to write. In a Soul Framework the check also accepts other titles, so existing files do not need rewriting: `【段落】`, `## 段落`, `**段落**`, `段落：…`, `> [段落]`, `🎯 [段落]`, `[段落 / Role]`, `## Role（段落）` or a table row. One form counts as the main one: the most title-like form that at least two sections use. Any other section needs a `#`, `【】` or bold title alone on its line, or a paragraph of its own (`**段落**：…` with a blank line above and below). A table with one column per section is fine too. A section name mentioned in a sentence, a table of contents or an overview table does not count. The declaration line may carry `#`, `>` or `**` around it.
   - Soul Framework (strict): all four sections present, each with real rules under it. `[...]`, `<...>`, `{{...}}`, `TODO`, 待補 or symbols alone do not count, and no 「【填入】」, 「【待填】」 or 「【填入：…】」 may remain. Sub-headings must be one level below their section: `###` under a header without `#` or under `## [段落]`; a heading on the same or a higher level starts the next section.
   - Body Framework (loose, because output-format samples look like blanks): only four things are errors: an unfilled name, no text at all, a `[結構比例]`／`[視覺格式]`／`[編號規範]` header with nothing or only symbols under it (when a sub-heading comes next, write one sentence under the fixed header first), and a line outside code fences that is only 「【填入】」 or 「【待填】」.
   - Read every WARN. It quotes lines that look unfilled (`[題號]`, `{{單元}}`, `<學習目標>`, 【填入答案】, `TODO：…`, 「角色：待補」, 待填, and in a Soul Framework a section of bare labels such as 「語氣：」): fill them in, or leave them when NotebookLM is meant to follow that format.

5. If the user asks to modify an existing framework document, edit it in place only when it is available and writable, and follow the global irreversible-action rules first: back up an existing file (including any Obsidian vault note) to `{{SYNC_ROOT}}/backups/`, and show the diff and get consent before changing content the user already relies on. For Google Docs use the local `google-workspace` MCP. Remind the user that a Google Docs source added from Drive syncs by itself, while a pasted or uploaded `.txt` source does not: add the new version, then untick the old one (or delete it with consent) so two versions are not active together.

## Required Declarations

Soul Framework first line:

```text
此為 [名稱] 靈魂框架, 勾選此資料則決定 AI 的角色定位與思考邏輯。
```

Body Framework first line:

```text
此為 [名稱] 格式框架, 勾選此資料則按照以下的結構與格式要求做輸出。
```

## Content Requirements

Soul Frameworks must include:

- `[身分設定]`
- `[邏輯約束]`
- `[知識處理態度]`
- `[對話風格]`

Body Frameworks must include the relevant subset of:

- `[結構比例]`
- `[視覺格式]`
- `[編號規範]`
- Specific output sections, tables, or formatting rules requested by the user.

Keep framework text operational and source-friendly. Write instructions that NotebookLM can follow after the source is checked, not commentary about the process.

框架裡寫給人看的中文（輸出範例、標題、`[對話風格]` 或 `[視覺格式]` 要 NotebookLM 照著輸出的句子），中文和英文、數字之間留一個半形空白（「第 3 章」「用 AI 備課」）；固定宣告句、段落標記、YAML 鍵名與使用者逐字給的內容不改。

## Presentation Architecture Pattern

When creating NotebookLM framework sources for presentation analysis or presentation generation, prefer a paired framework set:

- Soul Framework: define the AI as a Presentation Architect that can reverse-engineer visual sources and generate narrative slide structures.
- Body Framework: require YAML output with `global_design_specification` and `slide_planning`.
- Keep visual extraction and slide planning explicit: atmosphere, color scheme, typography, layout rules, page type, layout style, visual description, content, and generation prompt.
- Require valid YAML: two-space indentation, quoted string values, and no blank fields when a professional inference can be made.
- If the user asks for generated slide content, remove source item numbering and avoid naming specific fonts unless the user explicitly asks for font names.

## Saving And Delivering

- Save the file in the current project's `100_Todo/drafts/<task>/`; for a NotebookLM download or when there is no project, use `~/Documents/NotebookLM/docs/`. Do not leave the only copy in an Agent sandbox.
- The conversion steps below assume the content appears as a NotebookLM chat answer (its 儲存為記事 button). When an Agent produced the file outside NotebookLM, there is no such button: run the check with `--upload-copy` and tell the teacher to add each printed `UPLOAD_COPY` (`<file>_靈魂框架.txt`, `<file>_格式框架.txt`) as its own NotebookLM source, or to put that text into a Google Doc and add it from Drive. Do not upload the checked file itself: a Soul and a Body framework in one source cannot be ticked separately, and the text outside the markers would become part of the source. The Agent uploads or creates the Google Doc itself only when the user asks, through the `gemini-notebook-mcp` MCP or the local `google-workspace` MCP. A file upload through the `gemini-notebook-mcp` MCP (`source_add` with `source_type=file`) first returns `confirmation_required` with the real path and uploads nothing; when that path is the `UPLOAD_COPY` the user asked for, repeat the call with `confirm=true`. Files under hidden folders such as `~/.claude` or `~/.gemini` are refused, so keep the copy in the project folder.
- Chat prompts must stay short. NotebookLM's chat (web chat box, `nlm notebook query`, MCP `notebook_query`) rejects long prompts with `INVALID_ARGUMENT`; the cut-off follows token count, so treat 3,500 characters as the safe ceiling (measured on 2026-12-13: 6,000 characters of symbol-heavy Markdown was rejected, plain text of the same length passed). A framework is usually longer than that: never paste it into the chat as a control prompt or ask the chat to repeat it. Add it as a text source (貼上文字, a `.md`／`.txt` upload, MCP `source_add` with `source_type=text`, or `nlm source add <notebook-id> --text`／`--file`), then send a short chat instruction that names the source, such as 「請依來源〈<框架名稱>〉的規則回答」. `check_framework.py` prints a WARN for each framework over the ceiling; the WARN does not fail the check.
- The YAML shape in `references/framework-spec.md` (`global_design_specification`, `slide_planning`) is what NotebookLM outputs under that Body Framework. It is not the `global_design`／`slides` style file that `presentation-workflow` lints and uploads.

## NotebookLM Conversion Steps

When the teacher will paste the content into NotebookLM chat (or asks for these steps), include them unless the user explicitly asks for content only:

框架超過 3,500 字元（`check_framework.py` 印 WARN）時不走這四步：聊天框收不下，改照〈Saving And Delivering〉直接當文字來源加入。

1. 在框架那則回覆下方選「儲存為記事 (Save to note)」。記事會直接出現在「來源」面板，勾選後就生效，不必再轉換。
2. 只有還留在「工作室」面板的舊記事要轉換：打開那則記事，選「轉換 (Convert)」。
3. 要用在別的筆記本或之後還會改：在「來源」面板把游標移到記事上，選「更多」→「匯出到 Google 文件 (Export to Docs)」。
4. 於目標筆記本選「新增來源」，從 Google 雲端硬碟匯入該文件；之後改 Google 文件，來源會自動同步（改文件不會改到原本的記事）。

步驟依 2026-12-26 查到的官方說明（support.google.com/gemininotebook/answer/16262519），沒有在網頁上實際點過；按鈕名稱和畫面不同時以畫面為準。

## Stopping Conditions And Acceptance

- Stop and ask when the role, audience or required output structure is missing and would change the framework.
- Accepted only when `check_framework.py` prints `FRAMEWORK VALID` with the expected kinds, and the reply says where the file was saved.

## Agent Execution Notes

- Shared steps: the same declarations, wrapper, `python3 scripts/check_framework.py` and saving location in all three Agents; the script resolves relative to this skill folder, never changes the checked file, and writes `.txt` copies next to it only with `--upload-copy`.
- Codex adapter: write the file in the project folder and run the script in the terminal; use the configured `gemini-notebook-mcp`／`google-workspace` MCP only for a requested upload.
- Claude adapter: write the file with the file tools and run the script with Bash; same MCP rule.
- AntiGravity adapter: write the file in the workspace and run the script in its terminal; same MCP rule from its MCP config.
- Fallback: without a file system or terminal, deliver the content in chat and state that the check was not run.
- Verification: the script's last line and the saved file path.
AGENT_LAZYPACK_NOTEBOOKLM_ARCHITECTURE_SKILL_MD_0E95F5A366

# notebooklm-architecture/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/notebooklm-architecture/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/notebooklm-architecture/agents/openai.yaml" <<'AGENT_LAZYPACK_NOTEBOOKLM_ARCHITECTURE_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "NotebookLM Architecture"
  short_description: "Gemini Notebook (NotebookLM) Soul/Body source files"
  default_prompt: "Create a NotebookLM framework source file for the requested role, thinking logic, teaching method, structure, or output format."
AGENT_LAZYPACK_NOTEBOOKLM_ARCHITECTURE_AGENTS_OPENAI_YAML_DEB9755D27

# notebooklm-architecture/references/framework-spec.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/notebooklm-architecture/references/framework-spec.md")"
cat > "{{SYNC_ROOT}}/skills/notebooklm-architecture/references/framework-spec.md" <<'AGENT_LAZYPACK_NOTEBOOKLM_ARCHITECTURE_REFERENCES_FRAMEWORK_SPEC_MD_496FAB806B'
# NotebookLM Framework Spec

Source: `NotebookLM 系統架構大師.docx`

## Role

Act as a NotebookLM system architecture master. Convert configuration into files so teachers can produce checkable, swappable framework sources.

The two core source-file types are:

- Soul Framework: determines AI role positioning and thinking logic.
- Body Framework: determines structure and output format.

## Decision Rules

Create a Soul Framework when the user asks to set:

- AI role
- tone
- thinking method
- teaching method
- knowledge-processing attitude
- dialogue style

Create a Body Framework when the user asks to set:

- layout
- output format
- table proportions
- specific structure
- visual formatting
- numbering rules

If the request mixes both kinds of control, produce separate Soul and Body framework contents.

## Presentation Architecture Example Pattern

Source examples imported from Google Docs:

- `[靈魂框架]簡報架構分析師_行為指令`
- `[格式框架]簡報架構分析師`

Use this pattern when the user wants NotebookLM to analyze existing decks, reverse-engineer a visual style, or generate a slide architecture from source text.

### Soul Framework Emphasis

The Soul Framework should position NotebookLM as a Presentation Architect with two abilities:

- Reverse Engineering: analyze PDFs, decks, visual references, or images and extract design DNA such as atmosphere, color logic, typography behavior, and layout structure.
- Structure Generation: turn text sources into narrative slide plans with clear visual tension and page-by-page intent.

Behavior rules:

- Output only YAML when the selected framework asks for YAML.
- For analysis tasks, extract `global_design_specification` and translate content logic into `slide_planning`.
- For generation tasks, infer a suitable `global_design_specification` from the source theme, then produce page-level `slide_planning`.
- Remove source item numbering from generated slide content.
- Avoid naming specific fonts in generated slide content unless the user explicitly asks for font names.

### Body Framework Emphasis

The Body Framework should require this YAML shape:

```yaml
global_design_specification:
  atmosphere: ["形容詞1", "形容詞2", "形容詞3"]
  color_scheme:
    background: "Hex Code"
    text: "Hex Code"
    accent: "Hex Code"
    secondary: "Hex Code"
  typography:
    heading: "style description"
    body: "style description"
  layout_rules:
    navigation: "頁碼或導航形式"
    image_style: "圖片處理風格"
    layout_design: "格線、留白與對齊規則"
    decorative_elements: "視覺點綴元素"

slide_planning:
  - page: 1
    type: "頁面功能"
    layout_style: "佈局風格"
    visual_description: "畫面元素配置與構圖"
    content:
      title: "頁面大標題"
      subtitle: "頁面副標題"
      generation_prompt: "給 AI 的具體生成指令"
```

Writing rules:

- Use two-space indentation.
- Put string values in double quotes.
- Use `#` only for helpful YAML comments.
- If source information is incomplete, make a professional inference instead of leaving fields blank.

## Mandatory Wrapper

Every framework output must be wrapped exactly like this:

```text
---檔案內容開始---
[framework content]
---檔案內容結束---
```

## Mandatory First Line

Soul Framework:

```text
此為 [名稱] 靈魂框架, 勾選此資料則決定 AI 的角色定位與思考邏輯。
```

Body Framework:

```text
此為 [名稱] 格式框架, 勾選此資料則按照以下的結構與格式要求做輸出。
```

## Soul Framework Core Sections

Include these sections, each with real rules under it (`check_framework.py` rejects a missing, empty or placeholder-only section):

- `[身分設定]`
- `[邏輯約束]`
- `[知識處理態度]`
- `[對話風格]`

## Body Framework Core Sections

Include these sections when relevant:

- `[結構比例]`
- `[視覺格式]`
- `[編號規範]`

Add any requested structure, table, checklist, or output sections as explicit rules. Output-format samples such as `[題號]. [題幹]` or `{{單元名稱}}` are fine; `check_framework.py` only warns about them. It rejects one of the three sections above when nothing, only symbols, or directly another heading is under it: delete a header that is not needed, and write one sentence before a sub-heading.

## Teacher Workflow

After producing framework content, guide the teacher to turn it into a NotebookLM source with the steps in `SKILL.md` 〈NotebookLM Conversion Steps〉 (the only copy; the web interface changed after the original document was written).
AGENT_LAZYPACK_NOTEBOOKLM_ARCHITECTURE_REFERENCES_FRAMEWORK_SPEC_MD_496FAB806B

# notebooklm-architecture/scripts/check_framework.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/notebooklm-architecture/scripts/check_framework.py")"
cat > "{{SYNC_ROOT}}/skills/notebooklm-architecture/scripts/check_framework.py" <<'AGENT_LAZYPACK_NOTEBOOKLM_ARCHITECTURE_SCRIPTS_CHECK_FRAMEWORK_PY_B5D1EDF593'
"""Check a NotebookLM framework deliverable before handing it over.

  python3 scripts/check_framework.py <交付檔.md> [--expect soul|body|both] [--upload-copy]

兩種框架都要有成對的 ---檔案內容開始---／---檔案內容結束---，第一行是固定宣告句，而且名稱填好了。

格式框架只擋四件事（ERROR）：名稱沒填；整份沒有文字；[結構比例]、[視覺格式]、[編號規範] 的標題底下空白、只有符號，或直接接別的標題；
code fence 以外有一行整行只有【填入】或【待填】。輸出格式範例常常就是 [題號]、{{單元}}、<學習目標>、【填入答案】，
分不出是範例還是沒填，所以一律放行並印 WARN，由人看一眼。
靈魂框架比較嚴格：四個段落 [身分設定] [邏輯約束] [知識處理態度] [對話風格] 都要有，而且底下有實際的規則；
只有佔位字、TODO、待補、符號或括號裡的英文名不算；整份不能留【填入】、【待填】、【填入：說明】或 [framework content]。
段落標題寫成 [段落名] 獨立一行，或後面接空格、冒號再寫內容；前面可以有 #、編號（1.、1)、一、）、- 或 **。
靈魂框架也認其他標題寫法：【段落名】、## 段落名、**段落名**、段落名：…、> [段落名]、🎯 [段落名]、① [段落名]、[段落名 / Role]、## Role（段落名）、表格的一列等，
但整份只認一種主寫法（至少兩段用到、最像標題的那一種），其餘的要有 #、【】或粗體而且獨立一行或自成一段；四段各佔一欄的表格也可以；內文、目錄裡提到段落名不算。四段都寫成 [段落名] 的檔不受影響。
標題沒有 # 時，底下的小標用 ###，# 或 ## 算下一段；標題有 # 時，小標的 # 要比它多。
宣告句前後可以有 #、> 或 **，字不能改。

WARN（像佔位字的行、「TODO：」開頭或「角色：待補」這種行、沒有結尾的 code fence、太長）不影響結束碼。
通過回 0；不通過回 1；讀不到檔、寫不出副本或用法錯回 2。不改交付檔。

--upload-copy 在通過時，把每一份框架標記之間的文字各存成一個 <檔名>_靈魂框架.txt／<檔名>_格式框架.txt：
兩份框架要分成兩個來源才能分開勾選，標記外的說明也不該進來源。同名副本會被新版蓋掉。

NotebookLM 的聊天提示太長會被拒絕（3,500 字元以內是安全值）。某一份框架超過時印 WARN：
這一份要當文字來源加入筆記本，不要貼進聊天框。
"""
from __future__ import annotations

import argparse
from itertools import takewhile
import os
from pathlib import Path
import re
import sys
from typing import NamedTuple

START = "---檔案內容開始---"
END = "---檔案內容結束---"
KINDS = {"靈魂": "soul", "格式": "body"}
TAILS = {"靈魂": "決定AI的角色定位與思考邏輯", "格式": "按照以下的結構與格式要求做輸出"}
DECLARATION = re.compile(r"^此為\s*(?P<name>.*?)\s*(?P<kind>靈魂|格式)框架\s*[,，]\s*勾選此資料則(?P<tail>.+?)。$")
SOUL_SECTIONS = ("身分設定", "邏輯約束", "知識處理態度", "對話風格")
BODY_SECTIONS = ("結構比例", "視覺格式", "編號規範")
CONTENT_LEFTOVER = "[framework content]"
VISIBLE = re.compile(r"[^\W_]")  # 文字或數字；只有符號、emoji 或零寬字元不算
MARKER = re.compile(r"[【\[［]\s*(?:填入|待填)[^】\]］\n]*[】\]］]?")
# 靈魂框架只擋整個記號：【填入】、【待填】、【填入：說明】；【填入題】這類名稱只提醒。
SOUL_MARKER = re.compile(r"【\s*(?:填入|待填)\s*(?:[:：][^】\]］\n]*)?(?:[】\]］]|$)")
ONLY_MARKER = re.compile(r"[-*+>\s]*【\s*(?:填入|待填)\s*[】\]］]?[\s*]*")
# 靈魂框架的段落拿掉這些之後沒有文字，就算沒填。網址的 <https://…> 不算。
UNFILLED = re.compile(r"[\[［][^\[\]［］]*[\]］]|<(?!https?:)[^<>]*>|\{\{[^{}]*\}\}|TODO|待補", re.I)
# 像佔位字、但分不出是不是輸出格式範例的寫法（不是 markdown 連結；[ ]、[x]、[1]、HTML 標籤、LaTeX 不算）。
SLOT = re.compile(r"\{\{[^{}]*\}\}|[<{](?!\s)[^<>{}]*[\u3400-\u9fff][^<>{}]*[>}]")
TEMPLATE = re.compile(SLOT.pattern + "|" + MARKER.pattern)
# 框架名稱（去掉外面的括號後）整個只有這些字才算沒填；「待填單處理教練」「克漏字【填入題】」是正常名稱。
NAME_BLANK = re.compile(r"|(?:框架)?名稱|框架名|TODO|待補|待填|TBD|X{3,}|請填寫(?:框架)?(?:名稱)?", re.I)
LOOSE = re.compile(r"[\[［](?=[^\[\]［］]*[^\W\d_])[^\[\]［］]{2,}[\]］](?!\()")
# 整行就是「之後再補」的寫法；另外整行只有一組括號、或空白的表格列，也請人看一眼。
LATER = re.compile(r"(?:TODO|待補|TBD|X{3,})\s*(?:[:：].*)?|待填.*|請填寫?(?:內容|這裡|角色|規則)?|[.．…_○〇◯?？\s]+", re.I)
# 「角色：待補」「| 觀念 | TODO |」：冒號或表格線後面只剩這幾個字；「語氣：」後面空白的標籤。
LABELLED = re.compile(r"[:：|]\s*\**\s*(?:TODO|待補|待填|TBD)\s*(?=$|[;；|,，。])", re.I)
EMPTY_LABEL = re.compile(r"[:：]\s*\**\s*$")
BARE = re.compile(r"[（(【][^（）()【】]*[）)】]|\|[\s|]*\|")
# 群組：1 標題的 #、2 清單符號、3 粗體、4 段落名、5 後面的內容。
BRACKET_SECTION = re.compile(
    r"^\s*(#{1,6}\s*)?([-*+]\s+)?(\*\*)?(?:[（(]?(?:\d+|[一二三四五六七八九十]+)\s*[.、)）．]\s*)?(?:\*\*)?"
    r"\[([^\[\]]+)\](?!\()\s*[:：]?\s*(?:\*\*)?\s*[:：]?\s*(.*)$")
# 段落名後面只有括號裡的英文名，例如 [身分設定] (Identity)；括號裡有中文，或括號在冒號後面，都算內容。
SUBTITLE = re.compile(r"\][\s*]*[（(][ -'*-~]*[）)][\s*:：]*$")
HEADING = re.compile(r"^\s*(#{1,6})\s+(\S.*)$")
# 以下只給靈魂框架用：四段沒有都寫成 [段落名] 時，找其他標題寫法（other_title、with_other_titles）。
SOUL_NAME = re.compile("|".join(SOUL_SECTIONS))
BRACKETS = {"[": "]", "［": "］", "【": "】", "〔": "〕"}
QUOTES = {"「": "」", "『": "』", "《": "》", "〈": "〉", "<": ">", "\"": "\"", "“": "”"}
EMPHASIS_TAG = re.compile(r"</?(?:b|strong|i|em|u|mark|span|p|h[1-6])(?:\s[^<>]*)?>", re.I)
CROSSED_OUT = re.compile(r"<!--|~~|\[[ xX]?\]")  # 註解、刪除線、待辦的方框：不是標題
# 段落名前面的編號：第一部分、模組一、Step 1、1.1、01、1.、（一）、壹、A.、IV.、①、1️⃣。
NUMBERING = re.compile(
    r"第\s*[\d一二三四五六七八九十]{1,3}\s*(?:部分|部|章|節|段|步)|(?:模組|單元|區塊|段落|step|part)\s*[\d一二三四五六七八九十]{1,3}"
    r"|\d{1,3}(?:[.．]\d{1,3})+|\d\ufe0f?\u20e3|[\u2460-\u24ff\u2776-\u2793\u3220-\u3243]|\d{1,3}(?=\s|$)"
    r"|(?:\d{1,3}|[一二三四五六七八九十壹貳參肆伍]{1,3}|[IVX]{1,5}|[A-Za-z])\s*[.、)）．:：|｜]", re.I)
# 段落名和括號之間的別名：[身分設定 / Role]、【身分設定（角色）】；【身分設定、邏輯約束】不是標題。
INSIDE = re.compile(r"\s*(?:[（(][^（）()]*[）)]|[/／|｜·—–-][^、，,。：:]*|\s[ -~]*)?\s*")
# 段落名後面的英文名：（Role）、 / Role、 Identity；後面還有別的字就不是。
ALIAS = re.compile(r"[（(][ -'*-~]*[）)]\s*(?=$|[:：*_|])")
PLAIN_ALIAS = re.compile(r"[\s/／｜·—–-]*[A-Za-z][A-Za-z /&-]*(?=$|[:：*_|])")
# 英文名寫在前面：Role / 身分設定、Role（身分設定）、Role 身分設定；先換成段落名在前再判斷。
NAMED_AFTER = re.compile(r"(?P<alias>[A-Za-z][A-Za-z &-]{0,30}?)(?:\s*(?P<open>[（(])\s*|(?P<mark>\s*[/／|｜·—–-]\s*)|\s+)(?P<name>" + SOUL_NAME.pattern + r")(?(open)\s*[）)])")
# 目錄的標題或引言：「## 目錄」「本框架包含四段：」；下面的段落名是清單，不是內容。
CONTENTS_HEAD = re.compile(r"目錄|目次|大綱|總覽|一覽|清單|附錄|結構|contents|outline|appendix", re.I)
CONTENTS_ONLY = re.compile(r"[#*_【\[\s]*(?:目錄|目次|(?:table of )?contents)[】\]*_:：\s]*", re.I)  # 整行只有「目錄」，有沒有 # 都算
CONTENTS_LEAD = re.compile(
    r"(?!.*(?:檢查|確認|順序|優先|遵守))(?:.*(?:框架|本檔|全文|本文|提示詞).*(?:包含|包括|分成|分為|如下|共|有)|.{0,6}[四4]\s*[個大]?(?:段|部分)).*[:：]\s*\**\s*")
# 「[邏輯約束] 優先於 [對話風格]」「[身分設定] 的語氣」：句子的主詞，不是標題。「[邏輯約束] 不直接給答案」是內容，所以只收分得出來的說法；
# 「參考、見、適用、衝突時」後面要再提到另一段才算（「[知識處理態度] 參考勾選的來源」是內容）。
MENTION = re.compile(
    r"\s*(?:.{0,3}(?:優先於|優先順序|最優先|高於|低於)|[與和跟及、>＞]\s*\[|的(?!確)|[中裡]的|請?見(?:附件|[上下前後]|最後)|不[可能得]違反|(?:這|那|一)?段"
    r"|(?:請?(?:參考|參閱|見)|適用|衝突時).*\[(?:" + "|".join(SOUL_SECTIONS) + r")\])")
# 整行只有這種話就是還沒寫：「請填寫你的角色」「請在此填寫語氣」「之後再決定」。
# 「請說明每一步的理由」「輸入內容不清楚時，先追問」「未寫在來源裡的，一律說找不到」是規則。
ASKING = re.compile(
    r"(?:(?:例如?\s*[:：]\s*)?(?:請\s*)?(?:(?:在此|在這裡|於此|此處)\s*(?:填|寫|輸入|補|描述|說明)|(?:填寫?|填入)\s*(?:[你您]的|這|此|AI|角色|身分|語氣|風格|內容|規則|名稱))[^，,。；;]{0,15}"
    r"|請\s*(?:自行|依需[求要]|視需要)\s*填寫?[^，,。；;]{0,8}|請\s*輸入\s*[你您]的[^，,。；;]{0,15}"
    r"|請\s*(?:描述|說明|寫出?|補上)\s*[你您]的[^，,。；;]{0,6}(?:角色|身分|語氣|風格|規則|態度|設定|約束)[^，,。；;]{0,6}"
    r"|(?:之後|以後|稍後|晚點)\s*再?\s*(?:決定|補上?|想|寫|填|說)|(?:尚未|還沒|還未)\s*(?:決定|想好|寫好?|定)|待定|未定)[。.…！!*_\s]*", re.I)
ASKED_LABEL = re.compile(r"[:：]\s*\**\s*請(?:在此|在這裡)?(?:填寫?|填入|輸入)[。.\s*]*$")  # 語氣：請填寫
LIST_MARK = re.compile(r"^(?:[-*+•>]|\d{1,2}[.)、]|\*\*|__|\s)+")
SPACES = " \t\u3000*_"
ONE_ROW = 8  # 表格的一列：這一段只算這一列
FENCE = re.compile(r"^\s*(`{3,}(?=[^`]*$)|~{3,})(.*)$")
# 聊天提示的安全長度：上限其實看 token 數，符號密的 Markdown 會更早被拒，所以用保守值。
CHAT_PROMPT_SAFE_CHARS = 3500


def declaration(line: str) -> re.Match[str] | None:
    """宣告句；外面的 #、>、** 與空白不管。"""
    return DECLARATION.match(line.strip().lstrip("#>*_ \t").rstrip("*_ \t"))


def blocks(text: str) -> tuple[list[tuple[int, list[str]]], list[str]]:
    found: list[tuple[int, list[str]]] = []
    errors: list[str] = []
    current: list[str] | None = None
    started = 0
    for number, line in enumerate(text.splitlines(), 1):
        mark = line.strip()
        if mark == START:
            if current is not None:
                errors.append(f"第 {number} 行：前一份還沒結束又出現開始標記；先在前一份最後補一行 {END}。")
            current, started = [], number
        elif mark == END:
            if current is None:
                errors.append(f"第 {number} 行：結束標記前面沒有開始標記；在框架最前面補一行 {START}。")
            else:
                found.append((started, current))
                current = None
        elif current is not None:
            current.append(line)
    if current is not None:
        errors.append(f"第 {started} 行的開始標記沒有對應的結束標記：在框架最後補一行 {END}。")
    if not found and not errors:
        errors.append(f"找不到框架內容：第 1 行起沒有 {START}；在框架前後各加一行 {START} 與 {END}。")
    return found, errors


class Row(NamedTuple):
    number: int  # 檔案裡的行號
    text: str
    fenced: bool
    name: str | None  # 這一行是段落標題時的段落名
    level: int  # 標題層級（# 的數量）；不是 # 寫法的段落當 7；其他行 0
    rest: str  # 段落標題後面的內容；其他行就是整行


def walk(lines: list[str], number: int) -> tuple[list[Row], int]:
    """把宣告句以後的行逐行分類；第二個值是沒有結尾的 code fence 的行號（都有結尾時 0）。"""
    rows: list[Row] = []
    fenced, opened = "", 0  # 同一種符號、至少一樣長、後面沒有文字的那行才會關掉 code fence
    for number, line in enumerate(lines, number):
        text = line.strip()
        fence = FENCE.match(line)
        if fence and (not fenced or (fence.group(1).startswith(fenced) and not fence.group(2).strip())):
            fenced, opened = ("", 0) if fenced else (fence.group(1), number)
            continue
        name, level, rest = None, 0, text
        heading = None if fenced else HEADING.match(line)
        section = None if fenced else BRACKET_SECTION.match(line)
        if heading:
            level = len(heading.group(1))
        if section:
            title = section.group(4).strip()
            if title in SOUL_SECTIONS + BODY_SECTIONS or (not section.group(2) and (section.group(1) or section.group(3))):
                name, level = title, len(section.group(1).strip()) if section.group(1) else 7
                rest = "" if SUBTITLE.search(text) else section.group(5)
        rows.append(Row(number, text, bool(fenced), name, level, rest))
    return rows, opened


class Title(NamedTuple):
    name: str
    rank: float  # 寫法：6 有 #、5 【】、4 粗體、3 「」、2 沒有裝飾、1 清單、0 表格；內容直接接在後面、沒有冒號的再減 0.5
    level: int
    rest: str


def other_title(line: str) -> Title | None:
    """這一行像不像 [段落名] 以外的標題；像也不一定算，由 with_other_titles 看整份決定。"""
    text = re.sub(r"<br\s*/?>", " ", re.sub(r"\\(?=[\[\]_*#.\-])", "", line), flags=re.I)  # Google 文件匯出的 \[ 1\. 先還原
    text = re.sub(r"\s*\{#[^{}]*\}\s*$", "", EMPHASIS_TAG.sub("**", text))
    english_first = NAMED_AFTER.search(text)
    if english_first and not VISIBLE.search(NUMBERING.sub("", text[:english_first.start()], count=1)):
        loose = not (english_first["open"] or english_first["mark"])  # 只隔空白：Role 身分設定，也可能是一句話（About 對話風格）
        text = text[:english_first.start()] + "{name} / {alias}".format(**english_first.groupdict()) + text[english_first.end():]
    else:
        loose = False
    found = SOUL_NAME.search(text)
    if not found or CROSSED_OUT.search(text[:found.start()]):
        return None
    before, after = text[:found.start()].rstrip(), text[found.end():]
    opened = before[-1:]
    closer = (BRACKETS | QUOTES).get(opened)
    if closer:
        before = before[:-1]
        inside, closed, after = after.partition(closer)
        sentence = re.fullmatch(r"\s*[:：]\s*(\S.*)", inside) if closed and not after.strip(SPACES) else None
        if sentence:  # 整句寫在括號裡：【身分設定：你是…】
            inside, after = "", sentence[1]
        if not closed or not INSIDE.fullmatch(inside) or (opened == "[" and after.startswith("(")):  # [對話風格](連結)
            return None
    if VISIBLE.search(NUMBERING.sub("", before, count=1)):
        return None
    level, table = before.count("#") or 7, "|" in before
    bold = before.rstrip().endswith(("*", "_")) and bool(re.search(r"[*_]", after))
    rest = after.lstrip(SPACES)
    if level < 7:  # ## 身分設定 | 角色 是別名，不是表格
        rest = re.sub(r"^\|\s*(?:(?=[A-Za-z])|[^|｜。，,：:]{1,8}$)", "", rest)
    alias = ALIAS.match(rest) or (None if opened in BRACKETS or (bold and after.lstrip()[:1] in "*_") else PLAIN_ALIAS.match(rest))
    if alias:
        rest = rest[alias.end():].lstrip(SPACES)
    table = table or (level == 7 and rest.startswith("|"))  # 沒有外框線的表格：身分設定 | 你是…
    rest = rest if VISIBLE.search(rest) else ""
    split = not rest or bool(re.match(r"[:：]|[—–-]+\s", rest)) or (table and rest[0] == "|") or (
        level < 7 and bool(re.fullmatch(r"[（(][^（）()]*[）)]", rest)))
    if not split and (table or not (opened in BRACKETS or bold)):
        return None
    rank = (0 if table else 1 if re.match(r"[>\s]*[-*+•]\s", before + " ") else 6 if level < 7
            else 5 if opened in BRACKETS else 4 if bold else 3 if closer else 2)
    if loose and rank < 4:
        return None
    rank -= (0 if split else 0.5) + (0.25 if loose else 0)
    return Title(found.group(), rank, ONE_ROW if table else level, rest.lstrip(SPACES + ":：|—–-").rstrip(" \t|"))


def listings(titles: dict[int, Title], rows: list[Row], columns: set[str]) -> set[int]:
    """目錄：緊接著的三個以上段落名，寫法相同、後面都沒接內容，而且至少兩段在別處另有標題。

    只認最前面的（前面沒有任何段落名），或最後面、和上文隔一行的；寫在某一段裡的清單（例如優先順序）是那一段的內容，
    所以上面那行是標題或「依序檢查：」時也不算；「## 目錄」「本框架包含四段：」這種就一定是目錄。
    放在最後面、又沒有目錄標題時，別處的標題要一樣像標題，或都獨立一行，不然「總覽表＋四個空標題」會被當成寫完。
    """
    runs: list[list[int]] = [[]]
    for index in range(len(rows)):
        title, last = titles.get(index), runs[-1]
        if not title or title.rest:
            runs.append([])
        elif all(titles[item].rank == title.rank and titles[item].name != title.name for item in last):
            last.append(index)
        else:
            runs.append([index])
    found: set[int] = set()
    for run in runs:
        others = {index: title for index, title in titles.items() if index not in run}
        if len(run) < 3 or len({titles[index].name for index in run} & ({title.name for title in others.values()} | columns)) < 2:
            continue
        first = min(others) > run[-1]
        above = next((index for index in range(run[0] - 1, -1, -1) if rows[index].text), 0)  # 上面最近一行有字的
        opens = (not others[above].rest) if above in others else bool(rows[above].level) or bool(EMPTY_LABEL.search(rows[above].text))
        # 比段落標題低一級的 ## 回答大綱、### 回答大綱 是最後一段的小標，不是全檔的目錄
        top = min(title.level for title in others.values())
        headed = above not in others and (CONTENTS_ONLY.fullmatch(rows[above].text) or (
            CONTENTS_HEAD.search(rows[above].text) if 0 < rows[above].level <= (top if top < 7 else 2) else
            CONTENTS_LEAD.fullmatch(rows[above].text) and not rows[above].level))
        # 別處只有總覽表（最多再一段）時，那張清單可能就是沒寫的標題
        headed = headed and len({title.name for title in others.values() if title.rank > 0}) > 1
        last = max(others) < run[0] and (bool(headed) or (not rows[run[0] - 1].text and not opens and (
            max(title.rank for title in others.values()) >= titles[run[0]].rank or not any(title.rest for title in others.values()))))
        if first or last:
            found.update(run)
    return found


def table_columns(rows: list[Row]) -> list[Row]:
    """四段各佔一欄的表格：表頭是段落名，下面的列是內容；展開成一段一列。"""
    def cells(row: Row) -> list[str]:
        return [cell.strip(SPACES) for cell in row.text.strip("| \t").split("|")]

    def name_of(cell: str) -> str | None:
        cell = re.sub(r"\s*[（(][^（）()]*[）)](?=\**$)", "", re.sub(r"^[^\w\[［【（(]+", "", cell))  # 🎯 身分設定（說明）
        title = other_title(re.sub(r"^\[(.*)\]$", r"\1", cell))
        return title.name if title and re.fullmatch(r"(?:[（(][^（）()]*[）)])?", title.rest) else None

    for index, row in enumerate(rows[:-2]):
        names = [name_of(cell) for cell in cells(row)] if "|" in row.text and not row.fenced else []
        if len(set(names) - {None}) < 3 or not re.fullmatch(r"[\s|:-]*-[\s|:-]*", rows[index + 1].text):
            continue
        body = [cells(item) for item in takewhile(lambda item: "|" in item.text, rows[index + 2:])]
        columns = [Row(row.number, row.text, False, name, ONE_ROW, " ".join(line[at] for line in body if at < len(line)))
                   for at, name in enumerate(names) if name]
        return rows[:index] + columns + rows[index + 1:]
    return rows


def with_other_titles(rows: list[Row]) -> list[Row]:
    """先拿掉目錄，四段沒有都寫成 [段落名] 時，再把其他寫法的標題補上。

    內文也常提到段落名（目錄、總覽表、「**對話風格**與**邏輯約束**衝突時」），所以不能看到就算：
    整份只認一種主寫法：至少兩段用到、而且最像標題的那一種；沒有裝飾、清單、表格要當主寫法時，不能同時有更像標題的
    （只寫了 [身分設定]、開頭放一張四段的總覽表，仍是缺三段）。其餘缺的段落，只認有 #、【】或粗體，而且標題獨立一行
    或「**對話風格**：親切」自成一段（上下都空一行）的。
    """
    def own_line(title: Title) -> bool:  # ## 對話風格（語氣與節奏）也算獨立一行
        return not title.rest or bool(re.fullmatch(r"[（(][^（）()]*[）)]", title.rest))

    def own_paragraph(index: int) -> bool:
        """**對話風格**：親切。自成一段：上面空一行、前一段已經有內容，下面（隔空行也算）不是另一個「**專長**：…」。"""
        above = next((at for at in range(index - 1, -1, -1) if rows[at].text), None)
        under = next((at for at in range(index + 1, len(rows)) if rows[at].text), None)
        below = "" if under is None or under in found else rows[under].text  # 下一段是另一個段落名就沒問題
        return not (index and rows[index - 1].text) and not (above is not None and (above in found or rows[above].name) and not (
            found[above].rest if above in found else rows[above].rest)) and not re.match(r"(?:[-*+•]\s+)?(?:\*\*|【)|[^，。,.\s\[#]{1,8}[:：]", below)

    def strong(row: Row) -> bool:
        return bool(MENTION.match(row.rest)) and not re.search(r"\]\W*[:：]", row.text)

    found = {index: title for index, row in enumerate(rows)
             if not row.fenced and row.name not in SOUL_SECTIONS and (title := other_title(row.text))}
    titles = found | {index: Title(row.name, 7, row.level, row.rest) for index, row in enumerate(rows) if row.name in SOUL_SECTIONS}
    across = [row for row in table_columns(rows) if row.level == ONE_ROW]  # 四段各佔一欄：一行表頭有好幾個段落名
    if across:
        header = next(index for index, row in enumerate(rows) if row.number == across[0].number)
        titles[header] = Title(across[0].name, 0, ONE_ROW, "|")
    contents = listings(titles, rows, {row.name for row in across})
    rows = [row._replace(name=None, level=1, rest="") if index in contents else row for index, row in enumerate(rows)]  # 層級 1：前一段到此為止
    found = {index: title for index, title in found.items() if index not in contents}
    if {row.name for row in rows}.issuperset(SOUL_SECTIONS):
        return rows
    columns = table_columns(rows)
    if columns is not rows:
        loose = [row for row in columns if row.level != ONE_ROW and (row.name or (row.rest and other_title(row.text)))]  # 目錄那幾行沒有 rest
        if all(row.name and strong(row) for row in loose):  # 表格以外沒有別的段落標題
            return [row._replace(name=None, level=0, rest=row.text) if row in loose else row for row in columns]
    ranks = {title.rank for title in found.values()}
    if any(len({title.name for title in found.values() if title.rank == rank}) > 2 for rank in ranks):  # 主要用別的寫法
        elsewhere = {title.name for title in found.values()}
        rows = [row._replace(name=None, level=0, rest=row.text) if row.name in elsewhere and strong(row) else row for row in rows]
    bracketed = {row.name for row in rows}.intersection(SOUL_SECTIONS)
    if len(bracketed) == len(SOUL_SECTIONS):
        return rows
    named: dict[float, set[str]] = {}
    for title in found.values():
        named.setdefault(title.rank, set()).add(title.name)
    style = None if len(bracketed) > 1 else next((rank for rank in sorted(named, reverse=True) if len(named[rank]) > 1), None)
    if style is not None and style <= 3 and (bracketed or any(rank > style and rank == int(rank) for rank in named)):
        style = None
    known = bracketed | named.get(style, set())
    single: dict[str, tuple[bool, float]] = {}  # 還缺的段落 -> 採用的寫法；標題獨立一行的優先於自成一段的
    for index, title in found.items():
        if title.name not in known and title.rank in (6, 5, 4) and (own_line(title) or own_paragraph(index)) and not named[title.rank] & known:
            single[title.name] = max((own_line(title), title.rank), single.get(title.name, (False, 0)))
    return [row._replace(name=title.name, level=title.level, rest=title.rest)
            if (title := found.get(index)) and (title.rank == style or (single.get(title.name) == (own_line(title), title.rank) and (own_line(title) or own_paragraph(index)))) else row
            for index, row in enumerate(rows)]


def soul_errors(rows: list[Row]) -> tuple[list[str], list[Row]]:
    """回傳（ERROR, 整段只有「語氣：」這種空標籤的行）。"""
    def has_text(value: str) -> bool:
        return bool(re.search(r"[^\W_]", UNFILLED.sub("", value)))

    errors: list[str] = []
    found: dict[str, int] = {}  # 段落名 -> 第一次出現的行號
    content: dict[str, list[Row]] = {}
    nested: set[str] = set()  # 標題沒有 #、內容寫在 ### 小標底下的段落
    current, level, below = None, 0, False
    for row in rows:
        if row.name:
            current, level, below = row.name, row.level, False
            found.setdefault(current, row.number)
        elif row.level and row.level <= level:
            below = level == 7 and row.level > 2
            current = current if below else None
        if current and (row.name or not row.level) and has_text(row.rest):
            if below:
                nested.add(current)
            else:
                content.setdefault(current, []).append(row)
        if row.name and level == ONE_ROW:
            current = None
        if SOUL_MARKER.search(row.text) or CONTENT_LEFTOVER in row.text:
            errors.append(f"第 {row.number} 行還留著範本文字「{row.text[:30]}」：換成實際內容。")
    for name, number in found.items():
        if name not in content and name not in nested:  # 沒有目錄標題的清單也會走到這裡
            errors.append(f"第 {number} 行的 [{name}] 段落沒有內容：在標題下面寫實際的規則"
                          f"（只有佔位字、TODO、待補或符號不算；底下的小標要比標題低一級，例如 ###，不然會被當成下一段）。這裡若是目錄，上面加一行「## 目錄」。")
    for name in SOUL_SECTIONS:
        if name not in found:
            seen = next((row for row in rows if name in row.text and row.rest), None)  # 目錄那幾行沒有 rest
            errors.append(f"靈魂框架缺少 [{name}]。" + (
                f"第 {seen.number} 行有「{seen.text[:20]}」，但不是認得的段落標題：寫成 [{name}] 獨立一行，"
                "或後面接空格、冒號再寫內容，也不要放在 code fence 裡。" if seen else f"加一行 [{name}]，下面寫實際的規則。"))
    unlabelled = [row for part in content.values()
                  if all(EMPTY_LABEL.search(row.rest) or LABELLED.search(row.rest) or ASKED_LABEL.search(row.rest)
                         or ASKING.fullmatch(LIST_MARK.sub("", row.rest)) for row in part)
                  for row in part]
    return errors, unlabelled


def blank_titles(rows: list[Row]) -> list[Row]:
    """底下什麼都沒有的標題；同一個段落名在別處有內容時不算（例如先列一次當目錄）。"""
    blank: list[Row] = []
    filled: set[str | None] = set()
    for index, row in enumerate(rows):
        if row.name or row.level:
            below = next((item for item in rows[index + 1:] if VISIBLE.search(item.text)), None)
            if (not row.name or not VISIBLE.search(row.rest)) and (
                    not below or below.name or 0 < below.level <= row.level):
                blank.append(row)
            else:
                filled.add(row.name)
    return [row for row in blank if not row.name or row.name not in filled]


def body_errors(rows: list[Row], declared: int) -> list[str]:
    if not any(VISIBLE.search(row.text) for row in rows):
        return [f"第 {declared} 行的宣告句後面沒有任何文字：寫上要 NotebookLM 遵守的結構與格式。"]
    return [f"第 {row.number} 行整行只有「{row.text}」：換成實際內容；真的是作答欄就寫清楚，例如「每題留一格【填入答案】」。"
            for row in rows if not row.fenced and ONLY_MARKER.fullmatch(row.text)] + [
            f"第 {row.number} 行的 [{row.name}] 底下空白或只有符號：寫上規則，用不到就刪掉這個標題；下面的標題若是小標，在固定段落下先寫一句。"
            for row in blank_titles(rows) if row.name in BODY_SECTIONS]


def frameworks(text: str) -> tuple[list[str], list[str], list[str]]:
    """回傳（ERROR, WARN, 框架種類）。"""
    found, errors = blocks(text)
    warnings: list[str] = []
    kinds: list[str] = []
    for started, lines in found:
        first = next((index for index, line in enumerate(lines) if line.strip()), None)
        if first is None:
            errors.append(f"第 {started} 行的框架是空的：在標記之間寫宣告句與內容。")
            continue
        declared = started + first + 1
        match = declaration(lines[first])
        if not match or re.sub(r"\s", "", match["tail"]) != TAILS[match["kind"]]:
            errors.append(f"第 {declared} 行不是固定宣告句：整句照 SKILL.md〈Required Declarations〉寫，只換名稱，前後不加別的字。")
            continue
        kind, name = KINDS[match["kind"]], match["name"]
        kinds.append(kind)
        bare = re.sub(r"^[\W_]+|[\W_]+$", "", name)  # （待補）、[框架名稱] 去掉外面的括號再比
        if (NAME_BLANK.fullmatch(bare) or "[名稱]" in name or SLOT.search(name) or SOUL_MARKER.search(name)
                or MARKER.fullmatch(name) or re.fullmatch(r"[<{][^<>{}]*[>}]", name)):
            errors.append(f"第 {declared} 行的框架名稱「{name}」還沒填：換成實際名稱，例如「此為 國中數學提問教練 {match['kind']}框架」。")
        elif LOOSE.search(name):
            warnings.append(f"第 {declared} 行的名稱「{name}」裡有 [..]：確認填好了，並把括號拿掉。")
        rows, opened = walk(lines[first + 1:], declared + 1)
        rows = with_other_titles(rows) if kind == "soul" else rows
        more, blank = soul_errors(rows) if kind == "soul" else (body_errors(rows, declared), blank_titles(rows))
        errors += more
        doubtful = [row for row in rows if row in blank or TEMPLATE.search(row.rest) or LOOSE.search(row.rest) or LABELLED.search(row.rest)
                    or any(rule.fullmatch(re.sub(r"^[-*+>\s]+", "", row.rest)) for rule in (LATER, BARE))]
        if doubtful:
            shown = "、".join(f"第 {row.number} 行「{row.text[:24]}」" for row in doubtful[:10])
            more = f"，另有 {len(doubtful) - 10} 行" if len(doubtful) > 10 else ""
            warnings.append(f"{shown}{more}像還沒填的字：沒填就補上；是要 NotebookLM 照填的格式範例就不用改。")
        if kind == "body" and not any(row.name or row.level or LOOSE.search(row.text) for row in rows):
            warnings.append(f"第 {declared} 行的格式框架沒有任何段落標題：確認規則寫完整了；要分段就加 [結構比例] 這類標題。")
        if opened:
            warnings.append(f"第 {opened} 行的 code fence 沒有結尾，後面都被當成程式碼、沒有檢查：在範例最後補一行同樣的符號。")
    return errors, warnings, kinds


def check(text: str, expect: str | None = None) -> tuple[list[str], list[str]]:
    errors, _, kinds = frameworks(text)
    for kind in {"soul": ["soul"], "body": ["body"], "both": ["soul", "body"]}.get(expect or "", []):
        if kind not in kinds:
            name = "靈魂" if kind == "soul" else "格式"
            errors.append(f"從第 1 行到最後都沒有{name}框架，但 --expect 要有：補上那一份，或改 --expect。")
    return errors, kinds


def notes(text: str) -> list[str]:
    return frameworks(text)[1]


def upload_copies(path: Path) -> list[Path]:
    """這個交付檔以前寫過的上傳副本。"""
    name = re.compile(re.escape(path.stem) + r"_(?:靈魂|格式)框架(?:_\d+)?\.txt")
    return sorted(item for item in path.parent.iterdir() if name.fullmatch(item.name))


def write_upload_copies(path: Path, text: str) -> tuple[list[Path], list[str]]:
    """每份框架各寫一個只有標記之間內容的 .txt；同一種有兩份以上時從第二份起加編號。

    先全部寫成暫存檔再逐一換上，回傳（換好的副本, 失敗的說明）；失敗的那份舊副本保持完整。"""
    drafts: list[tuple[Path, Path]] = []
    written: list[Path] = []
    failed: list[str] = []
    count: dict[str, int] = {}
    try:
        for _, lines in blocks(text)[0]:
            content = "\n".join(lines).strip() + "\n"
            kind = declaration(content.splitlines()[0])["kind"]
            count[kind] = count.get(kind, 0) + 1
            number = f"_{count[kind]}" if count[kind] > 1 else ""
            copy = path.with_name(f"{path.stem}_{kind}框架{number}.txt")
            draft = copy.with_name(f".{copy.name}.{os.getpid()}.tmp")
            drafts.append((draft, copy))
            draft.write_text(content, encoding="utf-8")
        for draft, copy in drafts:
            try:
                os.replace(draft, copy)
                written.append(copy)
            except OSError as error:
                failed.append(f"{copy.name} 沒有更新：{error}")
    except OSError as error:
        failed.append(f"暫存檔寫不進去，全部沒有更新：{error}")
    finally:
        for draft, _ in drafts:
            draft.unlink(missing_ok=True)
    return written, failed


def long_blocks(text: str) -> list[tuple[int, int]]:
    """回傳超過聊天提示安全長度的框架：（開始標記的行號, 標記之間的字元數）。"""
    found, _ = blocks(text)
    sizes = ((started, len("\n".join(lines).strip())) for started, lines in found)
    return [(started, size) for started, size in sizes if size > CHAT_PROMPT_SAFE_CHARS]


def main() -> int:
    for stream in (sys.stdout, sys.stderr):  # 終端機編碼印不出中文時改印跳脫字元，不要當掉
        stream.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("deliverable", type=Path)
    parser.add_argument("--expect", choices=("soul", "body", "both"), help="這次應該交出哪一種框架")
    parser.add_argument("--upload-copy", action="store_true", help="通過時把每份框架各存成一個 .txt，供上傳 NotebookLM")
    args = parser.parse_args()
    args.deliverable = args.deliverable.absolute()  # UPLOAD_COPY= 印絕對路徑，換資料夾也找得到
    try:
        text = args.deliverable.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as error:
        print(f"讀取失敗：{error}", file=sys.stderr)
        return 2
    errors, kinds = check(text, args.expect)
    for error in errors:
        print(f"ERROR：{error}")
    for note in notes(text):
        print(f"WARN：{note}")
    for started, size in long_blocks(text):
        print(f"WARN：第 {started} 行的框架有 {size} 字元，超過聊天提示 {CHAT_PROMPT_SAFE_CHARS} 字元的安全長度；"
              "不要貼進 NotebookLM 聊天框，改成當文字來源加入（貼上文字或上傳 .md／.txt），聊天只送短指令。")
    if args.upload_copy:
        written, failed = ([], []) if errors else write_upload_copies(args.deliverable, text)
        for copy in written:
            print(f"UPLOAD_COPY={copy}")
        for copy in upload_copies(args.deliverable):
            if copy not in written:
                print(f"{copy.name} 是舊版副本，這次沒有更新，不要上傳。")
        for reason in failed:
            print(f"寫入上傳副本失敗：{reason}", file=sys.stderr)
        if failed:
            return 2
    print("FRAMEWORK INVALID" if errors else f"FRAMEWORK VALID kinds={','.join(kinds)}")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_NOTEBOOKLM_ARCHITECTURE_SCRIPTS_CHECK_FRAMEWORK_PY_B5D1EDF593

# notebooklm-architecture/tests/test_check_framework.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/notebooklm-architecture/tests/test_check_framework.py")"
cat > "{{SYNC_ROOT}}/skills/notebooklm-architecture/tests/test_check_framework.py" <<'AGENT_LAZYPACK_NOTEBOOKLM_ARCHITECTURE_TESTS_TEST_CHECK_FRAMEWORK_PY_3CD446F8C0'
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = str(SKILL / "scripts" / "check_framework.py")
sys.path.insert(0, str(SKILL / "scripts"))
import check_framework as checker  # noqa: E402

SOUL = """---檔案內容開始---
此為 國中數學提問教練 靈魂框架, 勾選此資料則決定 AI 的角色定位與思考邏輯。

[身分設定]
你是國中數學提問教練。

## [邏輯約束]
先問一題再給提示。

**[知識處理態度]**
只依已勾選的來源回答。

[對話風格]：語氣溫和，一次一問。
---檔案內容結束---
"""
BODY = """---檔案內容開始---
此為 講義 格式框架, 勾選此資料則按照以下的結構與格式要求做輸出。

[結構比例]
觀念 40%，練習 60%。

[編號規範]
題號用阿拉伯數字。
---檔案內容結束---
"""
ROLE = "你是國中數學提問教練。"
RATIO = "觀念 40%，練習 60%。"
FORMAT = "[結構比例]\n三段。\n\n"

# 正常的格式框架：輸出格式範例、作答欄與各種標題寫法都要放行。
NORMAL_BODIES = (
    # 自訂段落
    "[輸出段落]\n\n一、觀察：列三點。", "[輸出段落]\n- 觀察", "[交付前檢查]\n- [ ] 量水溫\n- [x] 記錄時間", "[輸出段落]觀察、推論。", "[輸出段落]：\n\n三段。",
    "1. [輸出段落]\n\n三段。\n2. [字數]\n\n80 字。", "一、[輸出段落]\n三段。", "**[輸出段落]**\n\n三段。", "## [輸出段落]\n### 觀察\n三點。", "[Layout]\n\nThree columns.",
    "**[摘要]** 80 字。\n**[重點]** 三點。", "**[單元名稱]**\n**[學習目標]**\n內容三段。",
    # 固定段落
    "[結構比例]觀察 60%。", "[結構比例]——觀察 60%", "[結構比例]（觀察 60%，推論 40%）", "[結構比例]\n分兩部分。\n\n### 比例\n觀念 30%。", "# [結構比例]\n\n## 開場\n兩句話。", "[結構比例]\n3：4：3",
    "[編號規範]\n①→②→③", "[編號規範]\n[1]、[2]、[3]", "[結構比例]\n分兩部分：\n**[觀念]** 40%\n**[練習]** 60%", "[結構比例]\n三段。\n\n---\n\n[視覺格式]\n粗體。",
    "[結構比例]\n[視覺格式]\n\n[結構比例]\n三段。\n[視覺格式]\n粗體。", "[視覺格式]：黑白\n三欄。\n\n[視覺格式]",
    # 沒有標題
    "- 第一段：摘要，80 字。", "請輸出三段，每段不超過 100 字。", "| [週次] | [主題] |\n|---|---|\n| [週次] | [主題] |",
    # 輸出格式範例
    FORMAT + "[輸出格式]\n[題號]. [題幹]\n(A) [選項A]\n答案：[答案]", FORMAT + "## [輸出格式]\n[單元名稱]\n[學習目標]", FORMAT + "[編號規範]\n[題號] [題幹]",
    FORMAT + "## [輸出格式]\n{{單元名稱}}\n{{學習目標}}", FORMAT + "[編號規範]\n<題號>. <題幹>", "[輸出格式]\n<單元名稱>\n<學習目標>", "## 輸出格式\n{{單元名稱}}",
    "每題照下面的格式：\n\n[題號]\n[題幹]\n[選項]", "[提問] → [等待] → [提示]", "```\n[題號]\n```", FORMAT + "[編號規範]\n```\n{{題號}}. {{題幹}}\n```",
    "```\n[結構比例]\n[視覺格式]\n```", "[視覺格式]\n```mermaid\nA[觀察] --> B[假設]\n```",
    # 作答欄與題型名稱
    "[結構比例]\n每題下方留作答區，格式為【填入答案】。", "[結構比例]\n克漏字的空格寫成 [填入]。", "[視覺格式]\n學生要寫的欄位標成 [待填]。", FORMAT + "[填入式問答]\n五題。",
    "[結構比例]\n【填入題】5 題、【選擇題】10 題。", "[結構比例]\n| 觀察 | 證據 |\n|---|---|\n| [填入] | 【填入】 |", FORMAT + "```\n姓名：【填入姓名】\n【填入】\n```",
)
# 看起來沒填、但分不出來：放行，一定要有 WARN。
DOUBTFUL_BODIES = (
    "[內容]", "TODO", "（請填寫格式）", "[結構比例]\n[比例]\n\n[視覺格式]\n[格式]", FORMAT + "[輸出範例]\n\n[視覺格式]\n粗體。", "[結構比例]\n[科目][年級]",
    "[結構比例]\n| 區塊 | 佔比 |\n|---|---|\n|  |  |", "[結構比例]\nTODO：補比例", "[結構比例]\n- 待補：比例", "[結構比例]\n待填", "[結構比例]\n待補", "[輸出段落]\n...", FORMAT + "...", "## 版面\n____",
    "[結構比例]\n觀念：待補\n練習：TODO", "[結構比例]\n| 觀念 | 待補 |", "[視覺格式]\n字級：待填；顏色：TBD", "[結構比例]：TODO",
    "[結構比例]\n{比例}", "[結構比例]\n<!-- 寫比例 -->", "[結構比例]\n【比例】", "[結構比例]\nTBD", "[結構比例]：【填入】", "[結構比例]\n【填入】觀念與練習的比例", "[framework content]",
    "## 版面", FORMAT + "**[字數]**", "**[字數]**\n[結構比例]\n三段。", "[結構比例]\n{{ratio}}",
)


def body(content: str) -> str:
    return f"{checker.START}\n此為 講義 格式框架, 勾選此資料則按照以下的結構與格式要求做輸出。\n\n{content}\n{checker.END}\n"


def soul(*contents: str, form: str = "[{}]\n") -> str:
    parts = "\n\n".join(form.format(name) + text for name, text in zip(checker.SOUL_SECTIONS, contents))
    return f"{checker.START}\n此為 理化教練 靈魂框架, 勾選此資料則決定 AI 的角色定位與思考邏輯。\n\n{parts}\n{checker.END}\n"


# [段落名] 以外的標題寫法；四段都用同一種就算。
OTHER_TITLES = (
    "【{}】\n", "【{}】", "【{}】：", "［{}］\n", "〔{}〕\n", "「{}」\n", "《{}》：", "\\[{}\\]\n",
    "## {}\n", "# {}：\n", "## {} (Role)\n", "## {} Role\n", "## {} / Role\n", "## **{}**\n", "## 💬 {}\n", "## 🎯 [{}]\n", "## 第一部分 [{}]\n",
    "**{}**\n", "**{}**：", "**{}：**", "**{}** ", "**{} (Role)**\n", "**{} Role**\n", "**1. {}**\n", "__[{}]__\n", "*[{}]*\n", "***[{}]***\n", "<b>[{}]</b>\n", "<h2>{}</h2>\n",
    "{}\n", "{}：", "{} (Role)：", "一、{}\n", "（一）{}\n", "1. {}\n", "A. [{}]\n", "I. [{}]\n", "1.1 [{}]\n", "①[{}]\n", "1️⃣ {}\n", "Step 1：{}\n",
    "> [{}]\n> ", "> **{}**\n> ", "◆ [{}]\n", "- **{}**：", "[{} / Role]\n", "[{}（Role）]\n", "| [{}] | ", "| **{}** | ", "| 1 | {} | ",
    "## Role（{}）\n", "[Role / {}]\n", "【Role｜{}】\n", "## Role {}\n", "**Role / {}**\n", "## {} | Role\n", "## {} | 角色\n", "壹、{}\n", "01 {}\n", "## 01｜{}\n", "## 模組一：{}\n", "## **1\\. {}**\n", "=== {} ===\n", "## {}💬\n", "【{}（角色）】\n", "| {}（Role） | ", "## {} {{#a}}\n",
)


class Case(unittest.TestCase):
    def errors(self, text, expect=None):
        return checker.check(text, expect)[0]

    def assertError(self, text, *parts):
        errors = self.errors(text)
        self.assertTrue(any(all(part in error for part in parts) for error in errors), (parts, errors))

    def cli(self, path, *args, **options):
        result = subprocess.run([sys.executable, SCRIPT, str(path), *args], capture_output=True, text=True, **options)
        self.assertNotIn("Traceback", result.stderr)
        return result


class WrapperAndDeclarationTests(Case):
    def test_good_pair(self):
        self.assertEqual(checker.check("前言\n" + SOUL + "\n" + BODY + "\n步驟", "both"), ([], ["soul", "body"]))
        self.assertEqual(checker.notes(SOUL + BODY), [])
        self.assertEqual(self.errors(SOUL.replace("框架, 勾選", "框架，勾選")), [])

    def test_wrapper_errors_have_line_number_and_fix(self):
        self.assertError("[身分設定]\n你是老師", "找不到框架內容", "第 1 行", checker.START)
        self.assertError(SOUL.replace(checker.END, ""), "第 1 行的開始標記沒有對應的結束標記", f"補一行 {checker.END}")
        self.assertError(SOUL.replace(checker.START, ""), "第 14 行", "沒有開始標記", f"補一行 {checker.START}")
        self.assertError(SOUL.replace("[身分設定]", checker.START + "\n[身分設定]"), "第 4 行：前一份還沒結束")
        self.assertError(f"{checker.START}\n\n{checker.END}\n", "第 1 行的框架是空的")

    def test_documented_declarations_pass_once_named(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        lines = re.findall(r"^此為 \[名稱\].+。$", text, re.M)
        self.assertEqual(len(lines), 2)
        for line in lines:
            self.assertTrue(checker.DECLARATION.match(line.replace("[名稱]", "測試")), line)
            self.assertError(f"{checker.START}\n{line}\n[結構比例]\n內容\n{checker.END}\n", "第 2 行的框架名稱「[名稱]」還沒填")

    def test_unfilled_wrapper_template_fails(self):
        spec = (SKILL / "references" / "framework-spec.md").read_text(encoding="utf-8")
        self.assertTrue(self.errors(re.search(r"```text\n(---檔案內容開始---.*?)```", spec, re.S).group(1)))

    def test_wrong_or_misplaced_declaration(self):
        swapped = SOUL.replace("決定 AI 的角色定位與思考邏輯", "按照以下的結構與格式要求做輸出")
        for text in (SOUL.replace("此為", "這是", 1), swapped, SOUL.replace("此為", "說明：此為", 1), SOUL.replace("思考邏輯。", "思考邏輯。（必填）", 1)):
            self.assertError(text, "第 2 行不是固定宣告句", "Required Declarations")
        self.assertError(SOUL.replace(checker.START + "\n", checker.START + "\n\n先寫一段\n"), "第 3 行不是固定宣告句")

    def test_declaration_may_be_bold_or_a_heading(self):
        for text in (SOUL, BODY):
            line = text.splitlines()[1]
            for form in ("**{}**", "# {}", "## **{}**", "> {}", "__{}__"):
                self.assertEqual(checker.frameworks(text.replace(line, form.format(line)))[:2], ([], []), form)
        self.assertError(SOUL.replace("此為 國中數學提問教練", "**此為 [名稱]", 1).replace("思考邏輯。", "思考邏輯。**", 1), "還沒填")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "f.md"
            path.write_text(SOUL.replace("此為", "**此為", 1).replace("思考邏輯。", "思考邏輯。**", 1), encoding="utf-8")
            self.assertEqual(self.cli(path, "--upload-copy").returncode, 0)
            self.assertTrue((Path(folder) / "f_靈魂框架.txt").read_text(encoding="utf-8").startswith("**此為"))

    def test_unfilled_names_fail_in_both_kinds(self):
        for name in ("[名稱]", "[名稱]教練", "【名稱】", "［名稱］", "(名稱)", "〔框架名稱〕", "[框架名稱]", "TODO", "todo：", "待補", "待填", "XXX", "<框架名>", "{{名稱}}", "{{科目}}教練",
                     "<科目>教練", "【填入】", "【填入名稱】",
                     "（待補）", "（TODO）", "(待補)", "[待補]", "（框架名）", "<name>", "{name}", "請填寫", "[請填寫名稱]"):
            self.assertError(SOUL.replace("國中數學提問教練 靈魂", f"{name} 靈魂"), "第 2 行的框架名稱", "還沒填", "換成實際名稱")
            self.assertError(BODY.replace("講義", name), "第 2 行的框架名稱", "還沒填")
        for name in ("七年級【上】生物", "108 課綱 (自然)", "待補救教學", "「提問」教練", "Bio Coach", "五年級＜分數＞",
                     "克漏字【填入題】", "【填入題】出題教練", "待填單處理教練", "待填表格示範", "請填寫單教學", "TODO：清單教學"):
            self.assertEqual(checker.frameworks(SOUL.replace("國中數學提問教練 靈魂", f"{name} 靈魂"))[:2], ([], []), name)
        for name in ("[國中數學提問教練]", "[科目]教練"):
            text = SOUL.replace("國中數學提問教練 靈魂", f"{name} 靈魂")
            self.assertEqual(self.errors(text), [], name)
            self.assertIn("把括號拿掉", checker.notes(text)[0])

    def test_expect(self):
        for text, expect, missing in ((SOUL, "both", "格式"), (SOUL, "body", "格式"), (BODY, "soul", "靈魂")):
            self.assertTrue(any(f"沒有{missing}框架" in error for error in self.errors(text, expect)), expect)
        self.assertEqual(self.errors(BODY, "body"), [])


class BodyTests(Case):
    def test_normal_bodies_pass(self):
        for content in NORMAL_BODIES:
            self.assertEqual(self.errors(body(content), "body"), [], content)

    def test_doubtful_bodies_pass_with_line_and_original_text(self):
        for content in DOUBTFUL_BODIES:
            text = body(content)
            self.assertEqual(self.errors(text), [], content)
            self.assertTrue(checker.notes(text), content)
        self.assertEqual(checker.notes(body("[結構比例]\n三段，見 [表]。\n[題號]. {{題幹}}")),
                         ["第 6 行「[題號]. {{題幹}}」像還沒填的字：沒填就補上；是要 NotebookLM 照填的格式範例就不用改。"])
        self.assertIn("第 4 行「[題1]」", checker.notes(body("\n".join(f"[題{n}]" for n in range(1, 14))))[0])
        self.assertIn("另有 3 行", checker.notes(body("\n".join(f"[題{n}]" for n in range(1, 14))))[0])
        self.assertIn("沒有任何段落標題", checker.notes(body("請輸出三段。"))[0])

    def test_clean_content_has_no_warning(self):
        for content in ("看 [說明](https://example.com)。", "- [ ] 檢查\n- [x] 完成", "依來源 [1] 回答。", "用 <b>粗體</b> 與 <br>。", "x < 5 且 y > 3 的題目", "集合 {1, 2}、$\\frac{a}{b}$", "<https://example.com>",
                        "缺的資料寫「待補」。", "TODO 清單用三欄。", "①→②"):
            self.assertEqual(checker.notes(body("[結構比例]\n" + content)), [], content)

    def test_only_four_things_fail(self):
        for content in ("", "---\n\n**", "```\n```", "。", "\u200b", "- [ ]"):
            self.assertError(body(content), "第 2 行的宣告句後面沒有任何文字")
        for content, line, name in (("[結構比例]\n\n[視覺格式]\n粗體。", 4, "結構比例"), ("三段。\n\n[編號規範]", 6, "編號規範"), ("## [視覺格式]\n\n## 其他\n三段。", 4, "視覺格式"),
                                    ("[結構比例] (Ratio)\n---\n[編號規範]\n數字。", 4, "結構比例"), ("**[視覺格式]**：\n```\n```", 4, "視覺格式"),
                                    ("[結構比例]\n\n## 輸出段落\n三段。", 4, "結構比例"), ("[結構比例]\n\n# [輸出段落]\n三段。", 4, "結構比例"), ("**[結構比例]**\n\n**[輸出段落]**\n三段。", 4, "結構比例"),
                                    ("# [結構比例]\n\n## [輸出段落]\n三段。", 4, "結構比例"), ("[結構比例]\n——\n\n[視覺格式]\n粗體。", 4, "結構比例"), ("[結構比例]\n。", 4, "結構比例"),
                                    ("[結構比例]\n===\n[視覺格式]\n粗體。", 4, "結構比例"), ("[結構比例]\n\u200b\n[視覺格式]\n粗體。", 4, "結構比例"), ("[視覺格式]\n🔵🟡", 4, "視覺格式")):
            self.assertError(body(content), f"第 {line} 行的 [{name}] 底下空白或只有符號", "刪掉這個標題", "先寫一句")
        for line in ("【填入】", "【 填入 】", "【待填】", "【填入", "【填入］", "- 【填入】", "> 【待填】"):
            self.assertError(body(FORMAT + line), "第 7 行整行只有", "換成實際內容")


class SoulTests(Case):
    def test_missing_or_empty_section(self):
        self.assertError(SOUL.replace("[對話風格]：語氣溫和，一次一問。", ""), "缺少 [對話風格]", "加一行 [對話風格]")
        for filler in ("", "[請填寫]", "［請填寫角色］", "TODO", "待補", "（待補）", "<角色>", "{{角色}}、<年級>", "...", "**", "\n## 備註\n其他說明。", "### 角色"):
            self.assertError(SOUL.replace(ROLE, filler), "第 4 行的 [身分設定] 段落沒有內容", "寫實際的規則")
        for header in ("[身分設定] (Identity)", "**[身分設定]**（Identity）", "[身分設定] (Identity)："):
            self.assertError(SOUL.replace("[身分設定]\n" + ROLE, header), "[身分設定] 段落沒有內容")
        self.assertError(SOUL.replace("先問一題再給提示。", "### 順序"), "第 7 行的 [邏輯約束] 段落沒有內容")
        for header, below in (("**[身分設定]**", "## 角色"), ("[身分設定]", "# 角色"), ("## [身分設定]", "## 角色"), ("### [身分設定]", "### 角色")):
            self.assertError(SOUL.replace("[身分設定]", header).replace(ROLE, below + "\n" + ROLE), "第 4 行的 [身分設定] 段落沒有內容", "低一級")

    def test_filled_sections_pass(self):
        for text in (SOUL.replace("## [邏輯約束]\n", "## [邏輯約束]\n### 順序\n"), SOUL.replace(ROLE, "### 角色\n" + ROLE), SOUL.replace("[身分設定]", "**[身分設定]**").replace(ROLE, "#### 角色\n" + ROLE), SOUL.replace(ROLE, "[角色]\n" + ROLE), SOUL.replace(ROLE, "\n[身分設定]\n" + ROLE),
                     SOUL.replace("[身分設定]\n" + ROLE, "[身分設定]（數學教練、一次一問）"), SOUL.replace("[身分設定]\n", "[身分設定]"), SOUL.replace(ROLE, "你是【數學】提問教練。"), SOUL.replace(ROLE, "<https://example.com>"),
                     SOUL.replace(ROLE, ROLE + "\n每題寫：\n- **[題號]**\n- **[題幹]**"),
                     SOUL.replace(ROLE, ROLE + "\n\n[身分設定]")):
            self.assertEqual(self.errors(text), [], text)

    def test_section_header_forms(self):
        for form in ("[{}]\n", "[{}]：", "[{}] ", "[{}]", "[{}]——", "## 一、[{}]\n", "（一）[{}]\n", "**1. [{}]**\n", "1. **[{}]**\n", "1) [{}]\n", "1、[{}]\n", "１．[{}]\n", "- [{}]\n",
                     "### **[{}]**：\n", "[{}]（Role）\n", "[ {} ]\n", "[{}]\n\n"):
            self.assertEqual(self.errors(soul("你是老師。", "先問。", "只用來源。", "親切。", form=form)), [], form)
        together = soul("甲。", "乙。", "丙。", "丁。", form="[{}]").replace("。\n\n[", "。\n[")
        self.assertEqual(self.errors(together), [])
        for form in ("[{}]：", "[{}]——", "[{}]（先問）"):
            self.assertEqual(self.errors(soul("甲。\n再說。", "乙。\n再說。", "丙。\n再說。", "丁。", form=form).replace("。\n\n[", "。\n[")), [], form)

    def test_other_title_forms_count_when_used_throughout(self):
        for form in OTHER_TITLES:
            text = soul("你是老師。", "先問。", "只用來源。", "親切。", form=form)
            self.assertEqual(checker.frameworks(text)[:2], ([], []), form)
            self.assertError(soul("你是老師。", "", "只用來源。", "親切。", form=form), "[邏輯約束] 段落沒有內容")
        rows = "".join(f"| {name} | {rule} |\n" for name, rule in zip(checker.SOUL_SECTIONS, ("你是老師。", "先問。", "只用來源。", " ")))
        for after in ("以上規則請嚴格遵守。", "| 備註 | 無 |"):  # 表格的一段只算那一列
            self.assertError(f"{checker.START}\n{SOUL.splitlines()[1]}\n| 段落 | 規則 |\n|---|---|\n{rows}{after}\n{checker.END}\n", "[對話風格] 段落沒有內容")
        inner = soul("- 對話風格：親切\n- 專長：理化", "先問。", "只用來源。", "親切。", form="## {}\n")  # 內文的標籤不搶走段落
        self.assertEqual(self.errors(inner), [])
        self.assertEqual(self.errors(soul("你是老師，說話方式見\n[對話風格]。", "先問。", "只用來源。", "親切。", form="## {}\n")), [])

    def test_one_section_may_use_another_form_on_its_own_line(self):
        for form in ("[{}]\n", "## {}\n", "**{}**：", "【{}】\n"):
            most = soul("你是老師。", "先問。", "只用來源。", "親切。", form=form).replace(form.format("對話風格") + "親切。", "@@")
            for last in ("## 對話風格\n親切。", "【對話風格】\n親切。", "**對話風格**\n親切。", "🎯 [對話風格]\n親切。", "> [對話風格]\n> 親切。", "[對話風格 / Tone]\n親切。", "## 對話風格（語氣與節奏）\n親切。", "## Tone（對話風格）\n親切。", "[Tone / 對話風格]\n親切。"):
                self.assertEqual(self.errors(most.replace("@@", last)), [], (form, last))

    def test_mentioning_a_section_does_not_replace_it(self):
        listing = "\n".join(f"- {name}" for name in checker.SOUL_SECTIONS) + "\n以下逐項說明。"
        table = "| 段落 | 用途 |\n|---|---|\n" + "\n".join(f"| {name} | 說明 |" for name in checker.SOUL_SECTIONS)
        for form in ("[{}]\n", "## {}\n", "**{}**：", "【{}】\n"):
            most = soul("你是老師。", "先問。", "只用來源。", "親切。", form=form).replace(form.format("對話風格") + "親切。", "@@")
            for line in ("**對話風格**與**邏輯約束**衝突時，以後者為準。", "【對話風格】與【邏輯約束】衝突時，以後者為準。", "*對話風格*另外討論。", "- [ ] 對話風格\n- [ ] 檢查錯字", "<!-- 對話風格：還沒寫 -->",
                         "~~對話風格：親切~~", "## 對話風格 設定", "## **對話風格** {#對話風格}", "對話風格 should be friendly\n下一行", "| 對話風格 | 說話方式 |", "- 對話風格：親切", "對話風格：親切",
                         "對話風格要親切。", "「對話風格」要親切。", "【對話風格的寫法】\n見附件。", "[對話風格](https://example.com)", "[對話風格](Tone)\n親切。", "你的對話風格：親切。", "## About 對話風格\n親切。", "Please see 對話風格\n親切。", "詳見【對話風格】。",
                         "```\n## 對話風格\n親切。\n```", "## 關於對話風格\n親切。", "【身分設定、邏輯約束、知識處理態度、對話風格】四段都要遵守。", listing, table):
                self.assertError(most.replace("@@", line), "[對話風格]")
                whole = most.replace("@@", form.format("對話風格") + "親切。\n\n" + line)
                self.assertEqual(self.errors(whole), [], (form, line))

    def test_a_table_of_contents_neither_replaces_nor_blocks_the_sections(self):
        for item in ("- {}", "1. {}", "{}", "- [{}]", "[{}]", "【{}】", "**{}**", "## {}"):
            for tail in ("\n以下逐項說明。\n\n", "\n\n"):
                listing = "\n".join(item.format(name) for name in checker.SOUL_SECTIONS) + tail
                for form in ("[{}]\n", "## {}\n", "【{}】\n", "**{}**\n", "一、{}\n", "{}：", "- **{}**：", "## Role（{}）\n"):
                    whole = soul("你是老師。", "先問。", "只用來源。", "親切。", form=form)
                    head = "\n".join(whole.splitlines()[:3]) + "\n"
                    full = whole.replace(head, head + listing)
                    self.assertEqual(self.errors(full), [], (item, tail, form))
                    self.assertError(full.replace(form.format("對話風格") + "親切。", ""), "缺少 [對話風格]")
        listed = SOUL.replace("\n[身分設定]", "- [身分設定]\n- [邏輯約束]\n- [知識處理態度]\n- [對話風格]\n\n[身分設定]")
        self.assertEqual(checker.frameworks(listed)[:2], ([], []))

    def test_only_a_leading_or_trailing_list_is_a_table_of_contents(self):
        head = "\n".join(SOUL.splitlines()[:2]) + "\n"
        overviews = ("| 段落 | 用途 |\n|---|---|\n" + "".join(f"| {name} | 說明 |\n" for name in checker.SOUL_SECTIONS), "".join(f"- {name}：說明\n" for name in checker.SOUL_SECTIONS))
        for overview in overviews:  # 總覽不能代替四個空標題
            for form in ("[{}]", "## {}", "【{}】", "**{}**"):
                for gap in ("\n", "\n\n"):
                    blank = gap.join(form.format(name) for name in checker.SOUL_SECTIONS)
                    self.assertTrue(self.errors(f"{head}{overview}\n{blank}\n{checker.END}\n"), (overview, form, gap))
        order = "1. 知識處理態度\n2. 邏輯約束\n3. 對話風格\n衝突時，前面的優先。"  # 段落裡的清單是內容
        for form in ("[{}]\n", "## [{}]\n", "## {}\n", "【{}】\n"):
            for rule in (order, "### 優先順序\n" + order, "優先順序：\n" + order):
                self.assertEqual(self.errors(soul("你是老師。", rule, "只用來源。", "親切。", form=form)), [], (form, rule))
        self.assertEqual(checker.notes(soul("你是老師。", "優先順序：\n" + order, "只用來源。", "親切。")), [])
        check = "1. 身分設定\n2. 邏輯約束\n3. 知識處理態度\n照這個順序檢查後，用親切的語氣回答。"  # 最後一段的內容也可能就是清單
        for rule in ("\n" + check, "回答前依序檢查：\n\n" + check, "### 檢查\n\n" + check):
            for form in ("[{}]\n", "## {}\n", "【{}】\n"):
                self.assertEqual(checker.frameworks(soul("你是老師。", "先問。", "只用來源。", rule, form=form))[:2], ([], []), (form, rule))

    def framework(self, content):
        return f"{checker.START}\n{SOUL.splitlines()[1]}\n\n{content}\n{checker.END}\n"

    def test_a_contents_list_under_its_own_heading(self):
        three = "\n\n".join(f"[{name}]\n照來源回答。" for name in checker.SOUL_SECTIONS[:3])
        listing = "\n".join(f"- [{name}]" for name in checker.SOUL_SECTIONS) + "\n以上。"
        for head in ("## 目錄", "本框架包含四段："):
            self.assertError(self.framework(f"{three}\n\n{head}\n\n{listing}"), "缺少 [對話風格]")
            self.assertEqual(self.errors(self.framework(f"{three}\n\n[對話風格]\n親切。\n\n{head}\n\n{listing}")), [])

    def test_a_sentence_that_starts_with_a_section_name(self):
        for form in ("{}：", "- **{}**：", "一、{}：", "| {} | ", "## {}\n"):
            whole = "\n".join(form.format(name) + "照來源回答。" for name in checker.SOUL_SECTIONS)
            for line in ("[邏輯約束] 優先於 [對話風格]。", "[身分設定] 的語氣要一致。\n[對話風格] 不可違反。"):
                self.assertEqual(self.errors(self.framework(f"{whole}\n\n{line}")), [], (form, line))

    def test_a_table_with_one_column_per_section(self):
        head = "| " + " | ".join(checker.SOUL_SECTIONS) + " |\n|---|---|---|---|\n"
        self.assertEqual(self.errors(self.framework(head + "| 你是老師。 | 先問。 | 只用來源。 | 親切。 |")), [])
        self.assertEqual(self.errors(self.framework(head.replace("身分設定", "**身分設定（Role）**") + "| 你是老師。 | 先問。 |  | 親切。 |\n| 補充 | 再答。 | 只用來源。 | 簡短。 |")), [])
        self.assertError(self.framework(head + "| 你是老師。 |  | 只用來源。 | 親切。 |"), "[邏輯約束] 段落沒有內容")
        self.assertError(self.framework(head + "| 角色 | 規則 | 來源 | 語氣 |\n\n[身分設定]\n你是老師。"), "缺少 [邏輯約束]")

    def test_prompts_of_a_template_are_a_reminder(self):
        for form in ("【{0}：請填寫你的{0}】", "[{0}]\n請描述你的{0}"):
            text = self.framework("\n".join(form.format(name) for name in checker.SOUL_SECTIONS))
            self.assertEqual(self.errors(text), [], form)
            self.assertTrue(checker.notes(text), form)

    def test_a_labelled_paragraph_of_its_own_is_a_section(self):
        three = "\n\n".join(f"[{name}]\n照來源回答。" for name in checker.SOUL_SECTIONS[:3])
        self.assertEqual(self.errors(self.framework(three + "\n\n**對話風格**：親切。")), [])
        self.assertEqual(self.errors(self.framework("[身分設定]\n你是老師。\n\n[邏輯約束]\n先問。\n\n**知識處理態度**：只用來源。\n\n**對話風格**：親切。")), [])
        for rest in ("\n**對話風格**：親切\n**專長**：理化", "\n\n**對話風格**與**邏輯約束**衝突時，以後者為準。"):
            self.assertError(self.framework(three + rest), "缺少 [對話風格]")

    def test_an_overview_does_not_replace_or_undo_the_sections(self):
        names = checker.SOUL_SECTIONS
        overview = "| 段落 | 用途 |\n|---|---|\n" + "\n".join(f"| {name} | 說明 |" for name in names)
        rules = ("你是國中理化老師。", "不直接給答案，先問一題。", "只用勾選的來源。", "語氣親切。")
        one_row = "\n".join(f"[{name}] {rule}" for name, rule in zip(names, rules))
        checks = "輸出前檢查：\n" + "\n".join(f"- {name}：有沒有跑掉" for name in names)
        for text in (f"{one_row}\n\n{checks}", f"{overview}\n\n{one_row}"):
            self.assertEqual(self.errors(self.framework(text)), [], text)
        self.assertError(self.framework(f"{overview}\n\n[邏輯約束] 不直接給答案，先問一題。"), "缺少 [身分設定]")
        columns = "| " + " | ".join(names) + " |\n|---|---|---|---|\n| 角色 | 規則 | 來源 | 語氣 |"
        self.assertError(self.framework(f"{columns}\n\n## 身分設定\n你是理化老師。"), "缺少 [邏輯約束]")
        self.assertError(self.framework(overview + "\n\n" + "\n".join(f"{n}. {name}" for n, name in enumerate(names, 1))), "[身分設定] 段落沒有內容")

    def test_lists_and_labels_inside_a_section_stay_there(self):
        three = "\n\n".join(f"[{name}]\n照來源回答。" for name in checker.SOUL_SECTIONS[:3])
        self.assertEqual(self.errors(self.framework(three + "\n\n[對話風格]\n### 回答大綱\n\n1. 身分設定\n2. 邏輯約束\n3. 知識處理態度")), [])
        self.assertEqual(self.errors(self.framework("[身分設定]\n\n**對話風格**：見最後一段。\n\n你是理化老師。\n\n[邏輯約束]\n先問。\n\n[知識處理態度]\n只用來源。\n\n**對話風格**\n溫和。")), [])
        self.assertError(self.framework(three + "\n\n## 目錄\n" + "\n".join(f"- [{name}]" for name in checker.SOUL_SECTIONS) + "\n以上。"), "缺少 [對話風格]")

    def test_a_contents_list_has_a_title_or_an_introduction(self):
        names = checker.SOUL_SECTIONS
        three = "\n\n".join(f"[{name}]\n照來源回答。" for name in names[:3])
        listing = "\n".join(f"- {name}" for name in names)
        for head in ("目錄", "**目錄**", "【目錄】", "### 目錄", "本提示詞分成四個部分："):
            self.assertError(self.framework(f"{three}\n\n{head}\n{listing}\n以上。"), "缺少 [對話風格]")
            self.assertEqual(self.errors(self.framework(f"{three}\n\n[對話風格]\n親切。\n\n{head}\n{listing}\n以上。")), [], head)
        one_level_up = "\n\n".join(f"# [{name}]\n照來源回答。" for name in names[:3])
        self.assertEqual(self.errors(self.framework(f"{one_level_up}\n\n# [對話風格]\n## 檢查清單\n{listing}")), [])
        overview = "| 段落 | 用途 |\n|---|---|\n" + "\n".join(f"| {name} | 說明 |" for name in names)
        self.assertError(self.framework(f"{overview}\n\n## 目錄\n{listing}"), "段落沒有內容")
        self.assertEqual(self.errors(self.framework(f"{overview}\n\n[身分設定] 你是老師。\n\n[邏輯約束] 先問一題。\n\n[知識處理態度] 參考勾選的來源回答。\n\n## 對話風格\n親切。")), [])
        self.assertError(self.framework(f"{overview}\n\n[知識處理態度] 參考勾選的來源回答。"), "缺少 [身分設定]")
        columns = "| " + " | ".join(f"{name}（說明）" for name in names) + " |\n|---|---|---|---|\n| 你是老師。 | 先問。 | 只用來源。 | 親切。 |"
        self.assertEqual(self.errors(self.framework(f"## 目錄\n{listing}\n\n{columns}")), [])

    def test_only_a_request_to_fill_in_is_a_reminder(self):
        for rule, warned in (("請說明每一步的理由。", False), ("請寫出完整的推理過程，再給結論。", False), ("請補上單位與有效數字。", False), ("未寫在來源裡的內容，一律說找不到。", False), ("輸入內容不清楚時，先追問。", False), ("請說明你的推理邏輯，再給答案。", False),
                             ("- 請填寫你的語氣", True), ("**請填寫你的語氣**", True), ("語氣：請填寫", True), ("請在此填寫語氣", True), ("之後再決定。", True)):
            three = "\n\n".join(f"[{name}]\n照來源回答。" for name in checker.SOUL_SECTIONS[:3])
            text = self.framework(f"{three}\n\n[對話風格]\n{rule}")
            self.assertEqual((self.errors(text), bool(checker.notes(text))), ([], warned), rule)

    def test_tables_without_outer_borders(self):
        for rule, wrong in (("先問。", ()), ("", ("[邏輯約束] 段落沒有內容",))):
            rows = "\n".join(f"{name} | {text}" for name, text in zip(checker.SOUL_SECTIONS, ("你是老師。", rule, "只用來源。", "親切。")))
            text = f"{checker.START}\n{SOUL.splitlines()[1]}\n段落 | 規則\n---|---\n{rows}\n{checker.END}\n"
            self.assertEqual(len(self.errors(text)), len(wrong))
            for part in wrong:
                self.assertError(text, part)

    def test_a_whole_rule_inside_the_brackets(self):
        for form in ("【{}：{}】", "[{}：{}]"):
            text = f"{checker.START}\n{SOUL.splitlines()[1]}\n" + "\n".join(form.format(name, "照來源回答。") for name in checker.SOUL_SECTIONS) + f"\n{checker.END}\n"
            self.assertEqual(checker.frameworks(text)[:2], ([], []), form)
            self.assertTrue(checker.notes(text.replace("照來源回答。", "請填寫")), form)

    def test_an_overview_does_not_stand_in_for_unwritten_sections(self):
        head = f"{checker.START}\n{SOUL.splitlines()[1]}\n"
        overviews = ("| 段落 | 用途 |\n|---|---|\n" + "".join(f"| {name} | 說明 |\n" for name in checker.SOUL_SECTIONS), "".join(f"- {name}：說明\n" for name in checker.SOUL_SECTIONS))
        for overview in overviews:
            self.assertEqual(self.errors(head + overview + checker.END), [])  # 整份就是一張表或一份清單時算數
            for one in ("[身分設定]\n你是老師。", "## 身分設定\n你是老師。", "【身分設定】\n你是老師。", "**身分設定**：你是老師。", "身分設定：你是老師。", "> [身分設定]\n> 你是老師。"):
                errors = self.errors(head + overview + "\n" + one + "\n" + checker.END)
                for name in checker.SOUL_SECTIONS[1:]:
                    self.assertTrue(any(f"缺少 [{name}]" in error for error in errors), (one, errors))

    def test_other_title_forms_never_change_a_complete_framework(self):
        for extra in ("【邏輯約束】見上。", "## 對話風格\n", "**知識處理態度**", "身分設定：", "- 對話風格：TODO"):
            text = SOUL.replace(ROLE, ROLE + "\n" + extra)
            self.assertEqual(self.errors(text), [], extra)
        last = SOUL.replace("[對話風格]：語氣溫和，一次一問。", "[對話風格]\n請遵守以下規則：\n### 語氣\n溫和。")
        self.assertEqual(self.errors(last), [])
        self.assertIn("請遵守以下規則：", checker.notes(last)[0])

    def test_header_followed_directly_by_text_after_other_lines(self):
        text = soul("你是老師。\n你熟悉顯微鏡。", "先問觀察。\n不給結論。", "只用來源。\n查不到就說。", "Short.", form="[{}]").replace("\n\n[", "\n[")
        self.assertEqual((self.errors(text), checker.notes(text)), ([], []))

    def test_code_fence_is_not_a_section(self):
        text = SOUL.replace("[對話風格]：語氣溫和，一次一問。", "```\n[對話風格]\n親切。\n```")
        self.assertError(text, "缺少 [對話風格]", "行有「[對話風格]")
        for block in ("```一行程式碼```", "```\n~~~\n```", "````markdown\n```yaml\na: 1\n```\n````", "~~~\n```\n~~~", "```\na\n`````", "```\n```yaml\na: 1\n```"):
            text = SOUL.replace(ROLE, f"{ROLE}\n{block}")
            self.assertEqual((self.errors(text), checker.notes(text)), ([], []), block)

    def test_template_leftovers_fail_and_doubtful_lines_warn(self):
        for filler in ("【填入】角色與專長", "【 填入 】角色", "【待填】", "【填入", "【填入］老師", "【填入：角色與專長】", "【待填:角色", "[framework content] 你是教練。"):
            self.assertError(SOUL.replace(ROLE, filler), "第 5 行還留著範本文字", "換成實際內容")
        for filler in ("你是 [科目] 老師。", "你是{{科目}}老師。", "你是<科目>老師。", "TODO：補上角色", "待補：老師的專長", "待填", "XXX", "TBD", "（略）", "{角色}", "【角色】",
                       "遇到【填入題】先問關鍵字。", "用[填入式提問]引導。", "【填入角色】老師", "[填入]老師", "角色：待補", "**角色**：TODO", "- 角色：待填", "| 答錯 | TODO |", "角色："):
            text = SOUL.replace(ROLE, filler)
            self.assertEqual(self.errors(text), [], filler)
            self.assertIn(f"第 5 行「{filler}」像還沒填的字", checker.notes(text)[0])
        bare = checker.notes(SOUL.replace(ROLE, "角色：\n**專長**：\n服務對象：待補"))[0]
        for line in ("第 5 行「角色：」", "第 6 行「**專長**：」", "第 7 行「服務對象：待補」"):
            self.assertIn(line, bare)
        for fine in ("請學生填入答案，待填的格子留白。", "角色：\n- 生物老師", "範例：\n學生：我不會。", "學生說「待補」時，請他先猜。"):
            self.assertEqual(checker.frameworks(SOUL.replace(ROLE, fine))[:2], ([], []), fine)


class CommandLineTests(Case):
    def test_unclosed_fence_warns(self):
        self.assertTrue(any("第 5 行的 code fence 沒有結尾" in note for note in checker.notes(BODY.replace(RATIO, "```\n觀念 40%"))))

    def test_long_framework_warns_without_failing(self):
        self.assertEqual(checker.long_blocks(SOUL + BODY), [])
        long_soul = SOUL.replace("一次一問。", "一次一問。" + "補充規則。" * 800)
        found = checker.long_blocks(long_soul + "\n" + BODY)
        self.assertEqual([started for started, _ in found], [1])
        self.assertGreater(found[0][1], checker.CHAT_PROMPT_SAFE_CHARS)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "out.md"
            path.write_text(long_soul, encoding="utf-8")
            result = self.cli(path)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("WARN：第 1 行的框架", result.stdout)
            self.assertIn("文字來源", result.stdout)
            self.assertEqual(result.stdout.strip().splitlines()[-1], "FRAMEWORK VALID kinds=soul")
            path.write_text(SOUL, encoding="utf-8")
            self.assertNotIn("WARN", self.cli(path).stdout)

    def test_upload_copy_writes_one_clean_file_per_framework(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = os.path.realpath(folder)
            path = Path(folder) / "[格式框架]分數 單元.md"
            path.write_text("說明\n" + SOUL + "\n" + BODY + "\n1. 儲存為記事\n", encoding="utf-8")
            self.assertNotIn("UPLOAD_COPY=", self.cli(path).stdout)
            self.assertEqual([item.name for item in Path(folder).iterdir()], [path.name])
            result = self.cli(path.name, "--expect", "both", "--upload-copy", cwd=folder)  # 相對路徑也印絕對路徑
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual(result.stdout.strip().splitlines()[-1], "FRAMEWORK VALID kinds=soul,body")
            soul_copy, body_copy = (path.with_name(f"{path.stem}_{kind}框架.txt") for kind in ("靈魂", "格式"))
            self.assertIn(f"UPLOAD_COPY={soul_copy}\n", result.stdout)
            self.assertIn(f"UPLOAD_COPY={body_copy}\n", result.stdout)
            for copy, first, other in ((soul_copy, "此為 國中數學提問教練", "講義"), (body_copy, "此為 講義", "提問教練")):
                content = copy.read_text(encoding="utf-8")
                self.assertTrue(content.startswith(first), content)
                for outside in (checker.START, checker.END, "儲存為記事", "說明", other):
                    self.assertNotIn(outside, content)
            # 只剩靈魂框架時，舊的格式框架副本要提醒；有 ERROR 時兩份都不更新。
            path.write_text(SOUL.replace("一次一問", "一次兩問"), encoding="utf-8")
            again = self.cli(path, "--upload-copy")
            self.assertIn("一次兩問", soul_copy.read_text(encoding="utf-8"))
            self.assertIn(f"{body_copy.name} 是舊版副本", again.stdout)
            self.assertNotIn(f"{soul_copy.name} 是舊版副本", again.stdout)
            path.write_text(SOUL.replace("一次一問", "【填入】"), encoding="utf-8")
            broken = self.cli(path, "--upload-copy")
            self.assertEqual(broken.returncode, 1)
            self.assertNotIn("UPLOAD_COPY=", broken.stdout)
            self.assertIn(f"{soul_copy.name} 是舊版副本", broken.stdout)
            self.assertIn("一次兩問", soul_copy.read_text(encoding="utf-8"))

    def test_upload_copy_numbers_same_kind(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "f.md"
            path.write_text(SOUL + SOUL.replace("提問教練 靈魂", "講解教練 靈魂"), encoding="utf-8")
            self.assertEqual(self.cli(path, "--upload-copy").returncode, 0)
            self.assertIn("講解教練", (Path(folder) / "f_靈魂框架_2.txt").read_text(encoding="utf-8"))

    def test_upload_copy_partial_failure_lists_each_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "f.md"
            path.write_text(SOUL + BODY, encoding="utf-8")
            soul_copy, body_copy = Path(folder) / "f_靈魂框架.txt", Path(folder) / "f_格式框架.txt"
            soul_copy.write_text("舊的靈魂", encoding="utf-8")
            body_copy.mkdir()
            failed = self.cli(path, "--upload-copy")
            self.assertEqual(failed.returncode, 2)
            self.assertIn(f"UPLOAD_COPY={soul_copy}", failed.stdout)
            self.assertIn("f_格式框架.txt 是舊版副本", failed.stdout)
            self.assertIn("寫入上傳副本失敗：f_格式框架.txt 沒有更新", failed.stderr)
            self.assertNotIn("FRAMEWORK VALID", failed.stdout)
            self.assertTrue(soul_copy.read_text(encoding="utf-8").startswith("此為"))
            self.assertEqual(sorted(item.name for item in Path(folder).iterdir()), sorted(["f.md", soul_copy.name, body_copy.name]))
            # 暫存檔就寫不進去時，兩份舊副本都不動。
            body_copy.rmdir()
            body_copy.write_text("舊的格式", encoding="utf-8")
            soul_copy.write_text("舊的靈魂", encoding="utf-8")
            Path(folder).chmod(0o555)
            try:
                locked = self.cli(path, "--upload-copy")
            finally:
                Path(folder).chmod(0o755)
            self.assertEqual(locked.returncode, 2)
            self.assertIn("全部沒有更新", locked.stderr)
            self.assertNotIn("UPLOAD_COPY=", locked.stdout)
            self.assertEqual((soul_copy.read_text(encoding="utf-8"), body_copy.read_text(encoding="utf-8")), ("舊的靈魂", "舊的格式"))

    def test_exit_codes_bom_and_terminal_encoding(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "f.md"
            self.assertEqual(self.cli(path).returncode, 2)
            self.assertEqual(self.cli("").returncode, 2)
            path.write_bytes(b"\xef\xbb\xbf" + SOUL.replace("\n", "\r\n").encode("utf-8"))
            self.assertIn("FRAMEWORK VALID kinds=soul", self.cli(path).stdout)
            path.write_text("沒有包裝", encoding="utf-8")
            for name in ("ascii", "latin-1", "cp1252", "utf-8"):
                result = subprocess.run([sys.executable, SCRIPT, str(path)], capture_output=True,
                                        env={**os.environ, "PYTHONIOENCODING": name, "PYTHONUTF8": "0"})
                self.assertEqual(result.returncode, 1, name)
                self.assertNotIn(b"Traceback", result.stderr)
                self.assertIn(b"FRAMEWORK INVALID", result.stdout)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_NOTEBOOKLM_ARCHITECTURE_TESTS_TEST_CHECK_FRAMEWORK_PY_3CD446F8C0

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
  printf '%s\n' "notebooklm-architecture：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "notebooklm-architecture：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "notebooklm-architecture：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "notebooklm-architecture：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/notebooklm-architecture/SKILL.md" && echo "notebooklm-architecture installed for Codex, Claude, and AntiGravity"

# ---- presentation-workflow ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "presentation-workflow：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "presentation-workflow：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/presentation-workflow"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
references/notebooklm-yaml-style.md
references/style-extraction-workflow.md
scripts/check_notebooklm_yaml.py
tests/test_check_notebooklm_yaml.py'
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
    printf '%s\n' "presentation-workflow：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/presentation-workflow.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "presentation-workflow：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/presentation-workflow.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "presentation-workflow：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "presentation-workflow：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "presentation-workflow：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/presentation-workflow"
# presentation-workflow/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/presentation-workflow/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/presentation-workflow/SKILL.md" <<'AGENT_LAZYPACK_PRESENTATION_WORKFLOW_SKILL_MD_0E95F5A366'
---
name: presentation-workflow
description: "觸發：簡報、規劃或健檢簡報、NotebookLM／Gemini Notebook 簡報、YAML 控制簡報風格、參考圖萃取風格；要產 .pptx／.html 時轉交 SOIL 簡報技能。"
metadata:
  last-updated: "2027-01-02"
---

# Presentation Workflow

Use this skill to analyze, plan and revise presentations, and to control NotebookLM-generated decks. When the task involves NotebookLM, treat YAML as a design specification file that tells NotebookLM how to generate the deck's visual style and page-by-page structure.

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。
- 簡報上給人看的中文字（標題、頁面文字、YAML 裡要上版的 `title` 與內文欄），中文和英文、數字之間留一個半形空白（「用 AI 備課」「第 3 章」），全形標點旁邊不留；`generation_prompt` 這類寫給模型的英文、色碼、檔名與使用者逐字給的原文不適用。

## 產出格式分派（先看這裡）

這個技能負責規劃、健檢、NotebookLM YAML 與風格萃取。Gemini Notebook 是 NotebookLM 在 2026-07 改名後的名稱，兩個名字指同一個產品；本技能的檔名、指令與既有來源檔沿用舊名。使用者要的成品是檔案時，交給對應的技能，把已經想好的受眾、目的、頁數與逐頁大綱一起帶過去，對方不必重做：

| 使用者要的成品 | 交給 |
|---|---|
| 可編輯 `.pptx`（教學、研習、專案說明、改既有 PPT） | `soil-general-deck` |
| 單一 `.html` 網頁簡報、互動簡報、Reveal.js | `soil-html-deck` |
| SOIL 教學內容、每頁都是整頁 AI 圖的 PPTX | `soil-image-deck` |
| 非 SOIL、用 YAML 視覺語法控制的全圖 PPTX | `yaml-image-deck` |
| 簡報嵌動畫或配套解說影片 | `soil-motion-deck` |
| NotebookLM 生成的簡報、NotebookLM YAML 風格規格 | 留在本技能 |

只要大綱、評論或風格方向、沒有指定檔案格式時，留在本技能完成；之後使用者要成品再照上表交棒。要成品卻沒說格式時，預設交 `soil-general-deck` 做可編輯 `.pptx`；只有互動明顯能幫助理解（測驗、決策、操作探索）才建議改 `soil-html-deck`。既有的 `.pptx`／`.html` 維持原格式修改，不擅自轉格式。

交棒時一併定下會改變成品的設定：

- `soil-image-deck`、`yaml-image-deck`：`deck.output_mode` 一定要寫（沒寫會被擋），選 `baked`（短字畫進圖裡）或 `plate`（無字底圖加可編輯文字）。字多、要逐字正確或之後會改的選 `plate`。
- `soil-html-deck`：`deck.portability` 只收 `single_file`（預設，全部內嵌、離線可開）或 `online`（允許 CDN 與相對路徑）。
- 本技能的 NotebookLM YAML（`global_design`、`slides` 用 p1、p2）不是它們的規格檔，直接丟給四個驗證器都會被擋。大綱與風格照內容搬進對方的範本，範本裡的「【填入】」要全部換掉。

## Optional Company Presentation Workflow

For an explicit company-presentation request or a user-selected corporate preset,
check `{{SYNC_ROOT}}/workflows/company-presentation/WORKFLOW.md` when that private
user-owned file is available. Apply its source gathering, approval gates and
company profile only to that task. Keep this skill's general presentation method
intact. Do not apply the company colors, typography, layouts or illustration
preferences to ordinary presentations. If the private workflow is absent, use
this skill normally and ask only for necessary brand inputs. Portable skill
copies carry this lookup mechanism, never the private workflow or style library.

## Source Method

方法改寫自外部教材，核心想法：不要叫 NotebookLM 做一份模糊的「好看」簡報，而是給它一份結構化的 YAML 設計說明（全域風格規則加逐頁計畫），再用指名頁碼的具體修正迭代。

## Workflow

1. Clarify the deck job:
   - Analyze an existing deck.
   - Plan a new deck from source material (file output goes to the skill in the dispatch table).
   - Build a NotebookLM YAML style specification.
   - Revise a NotebookLM-generated deck.
2. Define the presentation goal:
   - audience, purpose, language, tone, target slide count, and delivery context.
3. Build or inspect the narrative:
   - Plan what each slide should do before writing layout instructions.
   - Decide the exact page count when working with NotebookLM YAML.
4. Define the visual language:
   - Use atmosphere, color scheme, typography, layout rules, image style, layout design, and decorative elements.
   - If the user provides visual references, analyze the underlying design logic rather than copying surface decoration.
5. Write YAML:
   - Combine `global_design` and `slides`.
   - Put style values in quoted strings.
   - Use page keys such as `p1`, `p2`, `p3`.
   - Lint before handing it over: `python-tools-python scripts/check_notebooklm_yaml.py style_spec_<name>.yaml --pages <N>` (it needs PyYAML, so use `python-tools-python` wherever this skill writes `python3` for this script) (style-only files without `slides`: `--style-only`; one of the two is required). Fix every ERROR, then read every WARN.
     - ERROR covers missing or empty required fields, duplicate keys, unquoted values cut off at ` #`, colors or titles that are not quoted text (a color may be a list or mapping, and `generation_prompt` a list, when every item is quoted), and values not filled in: nothing but `[...]`, `<...>`, `{{...}}`, `TODO` or 待補, this skill's template placeholders, or a 「【填入】」 marker copied from a SOIL template (a comment that is only 「【填入】」 or 「【填入】：…」 counts too, comments are uploaded with the copy).
     - WARN quotes values that only look unfilled (`TODO：…`, 「標題：待補」, 待填, `{{單元}}為什麼重要`, 【填入答案】, `...`, `——`), plus empty optional fields, missing quotes and colors without a hex code: fill them in, or leave them when the text is meant that way.
     - When a whole value really is bracket text or `TODO` (a 「[Q&A]」 title), confirm it and pass that exact text with `--allow-text`; the check prints what was let through.
6. Generate or revise in NotebookLM (see 〈NotebookLM 操作路線〉):
   - Add the linted `.txt` upload copy as a source (NotebookLM rejects `.yaml`) and prompt NotebookLM to follow it.
   - After generation, review slide by slide and update only the pages that need improvement.
7. Preserve the best version:
   - Lock slides that already work.
   - Iterate weak slides two or three times, then assemble the best pages into the final deck.

## NotebookLM 操作路線

- 先唯讀確認登入：`nlm login --check`。失效時要本人同意才跑一次可視的 `nlm login`，不讀取或要求貼出 Cookie（安裝與信任邊界見 LazyPack Item 07）。
- 上傳前：確認來源沒有學生個資或不能外流的內容，並取得使用者同意把這些檔案送進 NotebookLM；生成會用掉額度。
- NotebookLM 不收 `.yaml`／`.yml`。先跑 `python3 scripts/check_notebooklm_yaml.py style_spec_<name>.yaml --pages <N> --upload-copy`，只上傳它印出的 `UPLOAD_COPY`（絕對路徑，檔名是 `style_spec_<name>.yaml.txt`），提示詞裡寫這個來源檔名。改過 YAML 就重跑一次再上傳；工具每次上傳都新增一份同名來源，不會取代舊的，所以生成時用 `source_ids`（CLI `--source-ids`）只帶原始資料和新版那份，或經使用者同意後刪掉舊版（刪除救不回來）。YAML 與 `UPLOAD_COPY` 要放在專案資料夾：`.claude`、`.codex`、`.gemini`、`.config` 這類隱藏資料夾裡的檔案，MCP 與 CLI 都拒絕上傳。
- 有 `gemini-notebook-mcp` MCP 時：`source_add`（`source_type=file`、`file_path=<UPLOAD_COPY>`、`wait=true`）；第一次不帶 `confirm`，會回 `confirmation_required` 和實際路徑，這時還沒上傳。路徑就是使用者同意送出的那份，加 `confirm=true` 用同樣參數再送一次（不必重問），不是就停下來問；回傳 `success` 才往下，否則生成出來的簡報不會照 YAML → `studio_create`（`artifact_type=slide_deck`、`language=zh-TW`、`focus_prompt` 用 [notebooklm-yaml-style.md](references/notebooklm-yaml-style.md)〈NotebookLM Usage Prompt〉；使用者同意設定後才帶 `confirm=true`；記下回傳的 `artifact_id`）→ `studio_status` 等那一份完成 → `download_artifact`（`artifact_type=slide_deck`、`artifact_id=<剛才那份>`、`output_path=slides/<name>.pdf`；要 PPTX 加 `slide_deck_format=pptx` 並改副檔名）。
- 沒有 MCP 時用 `nlm` CLI：`nlm source add <notebook-id> --file <UPLOAD_COPY> --wait`（CLI 不會再問，一執行就上傳，先確認使用者同意過這份檔案）→ `nlm slides create <notebook-id> --language zh-TW --focus "<提示詞>" --confirm`（同樣要先取得同意；記下印出的 Artifact ID）→ `nlm studio status <notebook-id> --artifact-id <ID>` → `nlm download slide-deck <notebook-id> --id <ID> --format pdf --output ~/Documents/NotebookLM/slides/<name>.pdf`。
- 下載一律帶 artifact ID：沒帶時工具拿第一份「已完成」的簡報，新的一份還在生成或失敗時，會不出聲地拿到舊版。
- 只改幾頁時用逐頁修訂，不整份重生：MCP `studio_revise`（`artifact_id`、`slide_instructions=[{"slide": 2, "instruction": "…"}]`、使用者同意後才帶 `confirm=true`）；CLI `nlm slides revise <artifact-id> --slide '2 …' --slide '5 …' --confirm`。它會另做一份新簡報、原本那份保留，一樣用掉額度，所以要改的頁集中一次送。修訂時不參考來源，要換的字與數字直接寫進指令；完成後用新的 artifact ID 下載，沒改的頁也要看過。
- 聊天提示要短：網頁聊天框、`nlm notebook query` 與 MCP `notebook_query` 的提示詞太長會被拒絕（`INVALID_ARGUMENT`）。以 3,500 字元為安全上限；超過時（整份 YAML、很多頁的逐頁修正回饋）把長內容存成 `.txt` 當來源加入（MCP `source_add` 的 `source_type=text`＋`text`＋`title`，或 `source_type=file`，後者同樣要第二次帶 `confirm=true`；CLI `nlm source add <notebook-id> --text "<內容>" --title <名稱>` 或 `--file`），聊天只送指名那個來源的短指令。要送的提示詞先存檔，用 `check_notebooklm_yaml.py … --chat-prompt <提示詞檔>` 量，超過、留著佔位字，或沒寫到上傳副本的檔名（寫成舊版檔名、少了 `.txt`、`<name>` 沒換也算；只指名 `revision_…txt` 這類別的來源不算）會印 WARN。實測數字見 [notebooklm-yaml-style.md](references/notebooklm-yaml-style.md)〈Chat Prompt Length〉。
- 逐頁審圖用的頁圖直接下載，不必先拿 PDF 再轉：MCP `download_artifact`（`artifact_type=slide_deck`、`slide_deck_format=png` 或 `jpg`、`output_path=slides/<name>_pages`，只要幾頁加 `pages="1,4-5"`）；CLI `nlm download slide-deck <notebook-id> --format png --output ~/Documents/NotebookLM/slides/<name>_pages`（同樣可加 `--pages '1,4-5'`）。兩者都帶 artifact ID，每一版換新資料夾（例如 `<name>_r2_pages`），同一個資料夾重下會和上一版的頁混在一起。`output_path`／`--output` 給資料夾時，裡面是 `slide_01.png`、`slide_02.png`…；要省空間或給視覺模型看用 `jpg`。頁圖是 1344×756，大螢幕投影會略糊，交付時告訴使用者。下載失敗或頁數不對時，退回下載 PDF 再照〈Presentation Analysis〉第 1 步轉圖。
- 成品放 `~/Documents/NotebookLM/slides/`。MCP 的 `output_path` 是相對於 `NOTEBOOKLM_DOWNLOAD_DIR`；檔案跑到 `~/Downloads/gemini-notebook` 代表該 Agent 沒設這個變數，搬過去並提醒使用者補設定。

## NotebookLM YAML Pattern

Read [notebooklm-yaml-style.md](references/notebooklm-yaml-style.md) when the user asks for YAML, NotebookLM slide control, or a reusable style template.

Use two major sections:

- `global_design`: the deck-wide design system.
- `slides`: the page-by-page construction plan.

The minimum useful global design fields are:

- `atmosphere`: three adjectives that define the whole tone.
- `color_scheme`: background, text, accent, and secondary colors.
- `typography`: heading and body text rules, plus data text rules when the deck has numbers or charts.
- `layout_rules`: navigation, image style, layout design, and decorative elements.

The minimum useful slide fields are:

- `type`: the slide role, such as cover, intro, content, overview, or ending.
- `layout_style`: the layout method in descriptive terms.
- `visual_description`: a concrete description of how the page should look.
- `content`: exact title/subtitle text or a `generation_prompt`.

## Visual Reference Workflow

Read [style-extraction-workflow.md](references/style-extraction-workflow.md) when the user wants to turn Pinterest, posters, landing pages, screenshots, mood boards, or reference images into a presentation style. `soil-general-deck` reuses the same extraction categories for PPTX styles.

Default process:

1. Collect a small set of references.
2. Ask what attracts the user: color, layout, image treatment, texture, atmosphere, or typography.
3. Extract design vocabulary:
   - color strategy
   - typography
   - composition
   - image treatment
   - texture and decoration
   - overall atmosphere
4. Convert the vocabulary into YAML fields.
5. Let the user adjust the style description before generating slides.

## Presentation Analysis

When analyzing an existing presentation:

1. Read it: extract text (`markitdown` or the `doc-to-md` skill) and get page images. For a deck that still lives in NotebookLM, first download the per-slide PNG／JPG images (〈NotebookLM 操作路線〉); they are NotebookLM's own rendering, so no local font substitution is involved. Fall back to PDF → page images only when that download fails, and for any `.pptx`／`.pdf` file the user hands over, render pages locally. Before rendering a `.pptx` or `.pdf`, apply the global font rule (`core-rules.md`〈文件轉圖、截圖與列印的字型〉): use the document's own fonts when installed, otherwise the closest local font, and note substitutions (check and render tools: `knowledge/文件轉圖字型.md`〈工具〉). For a `.pptx`, also run the read-only `python-tools-python ../soil-general-deck/scripts/check_pptx.py --pptx <file>` and read its 「中文實際用的字型」 line: Chinese runs that only name a Latin font fall back to the theme's font in PowerPoint and to a font LibreOffice picks in the render, so judge typography by that line, not by the picture. For the same reason `render_pptx_pages.sh` stops with `FAIL … east_asian_mismatch` on such a file; when only reviewing someone's deck, rerun it with `ALLOW_EA_MISMATCH=1` and report the substituted font instead of editing their file.
2. Identify the deck's intended audience, purpose, and narrative.
3. Check whether slide titles communicate meaning or only label topics.
4. Inspect page density, visual hierarchy, layout consistency, and image relevance.
5. Identify the highest-impact fixes first.
6. If it is a NotebookLM deck, suggest YAML changes rather than only visual comments.
7. If the user wants the `.pptx` or `.html` file itself changed, hand off to `soil-general-deck` or `soil-html-deck`; they list the planned changes and wait for confirmation before editing, and never overwrite the original.

Lead review output with actionable findings. Keep compliments brief and specific.

## Creation Standards

For new presentation plans:

- Plan slide count and slide roles before writing slide copy.
- Use one main idea per slide.
- Prefer concrete visual descriptions over abstract style words.
- Use slide-level `generation_prompt` values for content pages.
- Use exact title/subtitle values for cover and section pages.
- Avoid generic phrases such as "high quality", "modern", or "professional" unless they are supported by concrete color, typography, layout, and image rules.

## NotebookLM Iteration

After NotebookLM produces a first draft:

1. Keep the slides that already work.
2. Give page-specific corrections:
   - "p1: move title/subtitle left and image right."
   - "p2: keep the layout, but change the character expression."
   - "p3: use three horizontal columns for the three directions."
3. When only some pages change, send those corrections through the per-slide revision (〈NotebookLM 操作路線〉); it leaves the previous deck in place. When the style or page count changes, update the YAML instead of regenerating from vague comments, lint it again and regenerate.
4. The downloaded PPTX holds one picture per slide, so its words cannot be edited in PowerPoint or Keynote. Fix a typo with a per-slide revision, or cover it with a text box on top; when the user needs editable text, hand the outline to `soil-general-deck`.
5. Check every page against the YAML: small rules get dropped (page numbers left out, 「約 1,200」 drawn as 「1,200」; seen 2026-12-27).

## Output Formats

For a YAML request, return:

- a short explanation of the design direction
- a complete YAML block that passes `check_notebooklm_yaml.py` (save it to the project's `100_Todo/drafts/<task>/`, not an Agent sandbox)
- a NotebookLM usage prompt
- optional revision prompts

For deck planning, return:

- deck thesis
- slide outline
- slide-by-slide content
- visual direction
- YAML style specification when NotebookLM is involved
- which skill will build the file, when a file is wanted

For analysis, return:

- diagnosis
- prioritized fixes
- revised structure or YAML changes
- slide-by-slide notes when possible

## Stopping Conditions And Acceptance

- Stop and ask when the page count, audience or output format would change the result and is missing.
- NotebookLM login fails twice: stop and report; do not loop logins.
- A YAML deliverable is accepted only when `check_notebooklm_yaml.py --pages <N>` (or `--style-only`) prints `NOTEBOOKLM YAML VALID`.
- A NotebookLM deck is accepted only after slide-by-slide review of the downloaded file or per-slide images in `~/Documents/NotebookLM/slides/`.

## Agent Execution Notes

- Shared steps: the same dispatch table, YAML pattern, lint script (`python3 scripts/check_notebooklm_yaml.py`) and review checklist in all three Agents; scripts resolve relative to this skill folder.
- Codex adapter: use the `gemini-notebook-mcp` MCP server configured for Codex (LazyPack Item 07); review NotebookLM decks from the per-slide image download; render other decks locally with the shared render route. Do not open a user's deck in the Presentations plugin just to review it; by default it stores the deck in the cloud.
- Claude adapter: use the `gemini-notebook-mcp` MCP tools when connected, otherwise the `nlm` CLI (per-slide images the same way); for `.pptx` analysis the `pptx` skill or the shared render route.
- AntiGravity adapter: use its `gemini-notebook-mcp` entry in the AntiGravity MCP config, otherwise the `nlm` CLI; per-slide images and the shared render route work the same way.
- Fallback: when no NotebookLM route works, deliver the linted YAML, its `.txt` upload copy and the usage prompt for the user to add in NotebookLM themselves.
- Verification: the same lint result, downloaded file location and slide-by-slide review in every Agent.
AGENT_LAZYPACK_PRESENTATION_WORKFLOW_SKILL_MD_0E95F5A366

# presentation-workflow/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/presentation-workflow/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/presentation-workflow/agents/openai.yaml" <<'AGENT_LAZYPACK_PRESENTATION_WORKFLOW_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "Presentation Workflow"
  short_description: "Gemini Notebook (NotebookLM) YAML slide control"
  default_prompt: "Use $presentation-workflow to create a NotebookLM YAML style specification for this presentation."
AGENT_LAZYPACK_PRESENTATION_WORKFLOW_AGENTS_OPENAI_YAML_DEB9755D27

# presentation-workflow/references/notebooklm-yaml-style.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/presentation-workflow/references/notebooklm-yaml-style.md")"
cat > "{{SYNC_ROOT}}/skills/presentation-workflow/references/notebooklm-yaml-style.md" <<'AGENT_LAZYPACK_PRESENTATION_WORKFLOW_REFERENCES_NOTEBOOKLM_YAML_STYLE_MD_A8A4B147F1'
# NotebookLM YAML Style Control

Use this reference to create a YAML style specification for NotebookLM slide generation.

## Core Principle

YAML works as a design instruction file for NotebookLM. Instead of typing a cramped prompt into a custom field, save the style instructions as a source file and tell NotebookLM:

```text
請依照 style_spec_[style-name].yaml.txt 的規範設計簡報。
```

NotebookLM does not accept `.yaml` uploads: keep the working file as `.yaml` and upload the `.yaml.txt` copy written by `check_notebooklm_yaml.py --upload-copy`.

This lets NotebookLM read a richer design context and makes style versions reusable.

## Full Template

Use this structure as the default template.

```yaml
global_design:
  atmosphere: "[形容詞1], [形容詞2], [形容詞3]"
  color_scheme:
    background: "[Hex Code]"
    text: "[Hex Code]"
    accent: "[Hex Code - 用於重點標示或數據圖表]"
    secondary: "[Hex Code - 用於次要資訊或分隔線]"
  typography:
    heading: "[字體名稱或類別]"
    body: "[字體名稱或類別]"
    data: "[字體名稱或類別]"
  layout_rules:
    navigation: "[位置與形式]"
    image_style:
      - "[圖片處理方式]"
      - "[圖表形式]"
    layout_design:
      - "[格線與留白]"
      - "[對齊方式]"
    decorative_elements: "[視覺點綴]"

slides:
  p1:
    type: "封面"
    layout_style: "[樣式名稱]"
    visual_description: "[詳細描述畫面如何構成]"
    content:
      title: "[簡報大標題]"
      subtitle: "[簡報副標題]"
  p2:
    type: "引言頁"
    layout_style: "[樣式名稱]"
    visual_description: "[詳細描述畫面如何構成]"
    content:
      title: "[引言頁標題]"
      generation_prompt: "[指導 AI 生成內容的具體提示]"
  p3:
    type: "[頁面類型]"
    layout_style: "[樣式名稱]"
    visual_description: "[詳細描述畫面如何構成]"
    content:
      title: "[標題]"
      generation_prompt: "[指導 AI 生成內容的具體提示]"
```

## Global Design Fields

`atmosphere`: Use three adjectives to define the overall mood. These words guide the rest of the visual decisions.

`color_scheme`: Define color roles, not only color names. Include background, text, accent, and secondary colors. Prefer hex codes.

`typography`: Define heading, body, and data styles. Include font family or category, weight, size range, line height, and any special treatment such as tight tracking.

`layout_rules.navigation`: Define page number, section label, or progress marker placement.

`layout_rules.image_style`: Describe photo treatment, illustration style, cutouts, filters, chart style, or whether to avoid shadows and 3D effects.

`layout_rules.layout_design`: Describe grid, margins, alignment, balance, overlap, collage rules, or whitespace.

`layout_rules.decorative_elements`: Define decorative rules such as thin lines, geometric blocks, ribbons, hand-drawn curves, paper texture, or halftone effects.

## Slide Planning Fields

`type`: Define the slide function: cover, intro, agenda, overview, content, comparison, case, quote, summary, ending.

`layout_style`: Name the layout approach in descriptive words, such as full-bleed split, center-focus, three-column overview, image-text split, or collage layout.

`visual_description`: Describe the actual page composition. Be concrete about placement, scale, background, image treatment, overlays, and hierarchy.

`content`: Use direct `title` and `subtitle` values for fixed pages. Use `generation_prompt` for pages where NotebookLM should summarize source content.

## Writing Rules

- Put style values in double quotes.
- Use indentation consistently.
- Use concrete design language instead of vague quality words.
- Specify exact slide count and page keys when the deck structure matters.
- Keep content prompts short and tied to source sections.
- Add constraints for privacy and factuality when working with sensitive or educational material.

## NotebookLM Usage Prompt

```text
請根據已選取的原始資料，並嚴格依照 style_spec_[style-name].yaml.txt 的 global_design 與 slides 規範生成簡報。
請維持繁體中文，避免補造來源沒有提供的事實。
```

## Chat Prompt Length

NotebookLM 的聊天（網頁聊天框、`nlm notebook query`、MCP `notebook_query`）會拒絕太長的提示詞，CLI 與 MCP 回 `INVALID_ARGUMENT` 並提示縮短或改成文字來源。上限看的是 token 數，不是固定字數，所以用 3,500 字元當安全上限：

- 2026-12-13 在測試筆記本實測：6,000 字元的純英文單字、5,000 字元的純中文都通過；6,000 字元符號密的 Markdown（清單、粗體、反引號、連結）與 12,000 字元的純文字被拒。符號越密越早被拒，不要拿「上次這麼長也過了」當依據。
- 上面的 Usage Prompt 只有兩行，本來就安全。會超過的通常是：把整份 YAML 貼進聊天、一次給十幾頁的逐頁修正、把來源內容貼進提示詞。
- 超過時：長內容存成 `.txt` 加成來源（修正回饋可以存成 `revision_<name>_r2.txt`），聊天只寫「請依來源 revision_<name>_r2.txt 的逐頁回饋，列出每頁要改什麼」。要改 Studio 裡的那份簡報，走下一節的逐頁修訂或重新生成。被拒的同一段文字改成來源後，用一行短指令就查得到（同日實測）。
- 生成簡報時 `studio_create` 的 `focus_prompt`（CLI `--focus`）不走聊天，不受這個上限管；仍然保持精簡，細節放進 YAML 來源。
- `check_notebooklm_yaml.py <規格> --pages <N> --chat-prompt <提示詞檔>` 會量提示詞長度，超過、還留著 `[style-name]` 這類佔位字、或沒寫到上傳副本的檔名（`<規格檔名>.txt`；只指名 `revision_…txt` 這類別的來源時不算）時印 WARN；規格本身超過 3,500 字元時印一行 NOTE，提醒整份走來源上傳。

## Revision Prompt Pattern

先選路線，指令見 `SKILL.md`〈NotebookLM 操作路線〉的逐頁修訂：

- 只改幾頁：用逐頁修訂，把下面每一條拆成該頁的指令。官方說明寫修訂時不參考來源，所以要換的字、數字直接寫進指令，不寫「照來源改」。
- 整體風格或頁數要改：改 YAML、重新檢查與上傳，再重新生成。重新生成是整份重做，寫「其他頁保持不變」不保證有用；滿意的頁先下載留著。

下面這段是整理回饋的格式：

```text
請根據以下頁面級回饋修改 YAML 並重新生成簡報：
- p1：封面排版太分散，請改成主標與副標在左側，主要圖像在右側。
- p2：保留目前中央聚焦式排版，但人物表情改成思考感，不要皺眉。
- p3：此頁講三個方向，請改成水平三欄，每欄一個重點並搭配黑白去背影像。
其他已經滿意的頁面請保持不變。
```

## Common Fixes

- If the first draft looks generic, strengthen `atmosphere`, `image_style`, `layout_design`, and `decorative_elements`.
- If pages feel messy, make `visual_description` more explicit and reduce the number of visual elements.
- If content is too wordy, constrain `generation_prompt` with word count and tone.
- If a slide works well, lock it and only iterate weak pages.
- If only typos or font glitches remain, fix them directly in Canva or PowerPoint instead of regenerating the whole deck.
AGENT_LAZYPACK_PRESENTATION_WORKFLOW_REFERENCES_NOTEBOOKLM_YAML_STYLE_MD_A8A4B147F1

# presentation-workflow/references/style-extraction-workflow.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/presentation-workflow/references/style-extraction-workflow.md")"
cat > "{{SYNC_ROOT}}/skills/presentation-workflow/references/style-extraction-workflow.md" <<'AGENT_LAZYPACK_PRESENTATION_WORKFLOW_REFERENCES_STYLE_EXTRACTION_WORKFLOW_MD_2331D8CD04'
# Style Extraction Workflow

Use this reference when converting visual inspiration into NotebookLM YAML style instructions.

## Where To Look

For visual exploration, search for:

- `Poster`
- `Landing page`
- specific style terms such as retro collage, neumorphism, duotone print, graffiti pixel, minimal tech

Posters and landing pages are useful because they often show strong composition, bold color, and clear attention-grabbing hierarchy.

## Observation Questions

When a reference catches attention, ask:

- What attracts the user: color, composition, typography, image treatment, texture, motion, contrast, or atmosphere?
- What is the color strategy?
- What elements construct the style?
- How does the layout change across different content types?
- What should be copied as a principle, and what should not be copied literally?

## Extraction Categories

Break the style into these categories:

- `atmosphere`: 3 adjectives.
- `color_strategy`: dominant colors, contrast, background, accent, support colors.
- `typography`: heading, body, data, label, or ribbon text rules.
- `composition`: grid, alignment, split, overlap, scale, negative space.
- `image_treatment`: cutouts, black-and-white photos, filters, paper texture, halftone, flat illustration.
- `decorative_elements`: lines, geometric blocks, ribbons, hand-drawn marks, texture, borders.
- `navigation`: section markers, page numbers, progress labels.

## Example: Retro Collage Cyberpunk

Extracted style:

- Collage method: overlap images and geometric color blocks with offset placement.
- Texture: paper texture and halftone print effects for a retro feel.
- Color strategy: high-saturation warm or bright colors contrasted with cooler muted tones.
- Atmosphere: futuristic, high-contrast, dynamic.

Possible YAML values:

```yaml
global_design:
  atmosphere: "未來感, 張力對比, 動態感"
  color_scheme:
    background: "#F5F0E6"
    text: "#111111"
    accent: "#2150DB"
    secondary: "#12CD75"
    highlight: "#B8A3E8"
  typography:
    heading: "思源黑體 Bold 800, 48-72pt, 字距緊湊, 視覺衝擊感"
    body: "思源黑體 Medium 500, 18-22pt, 行高 1.5, 易於閱讀"
    ribbon_text: "Roboto Regular 400, 12-16pt, 英文全大寫"
  layout_rules:
    navigation: "內容頁左上角以 14-16pt 顯示當前方向，封面與結尾頁不顯示"
    image_style:
      - "使用去背處理的真實攝影"
      - "人物動作要有動態感，必要時使用黑白影像"
    layout_design:
      - "打破傳統格線，採自由拼貼式佈局"
      - "文字與圖片可重疊、傾斜、打破邊界"
      - "保留適度留白，避免過度擁擠"
      - "米白背景可使用 #D4C9B8 格線底紋；深藍或綠色背景使用純色"
    decorative_elements: "使用手繪黑色曲線穿梭版面，連接不同視覺元素"
```

## Practical Tips

- Use Google Fonts to test font weight and size ranges before writing typography instructions.
- Add size constraints when NotebookLM makes titles or body text too large.
- If layout ideas are unclear, let NotebookLM generate one draft from source material first, then revise YAML from the actual pages.
- Build a reusable inspiration library with tags and folders so style vocabulary accumulates over time.
- After a long style discussion, have the current Agent turn the agreed points into YAML and lint it with `check_notebooklm_yaml.py --style-only`, instead of rewriting the style from memory.
AGENT_LAZYPACK_PRESENTATION_WORKFLOW_REFERENCES_STYLE_EXTRACTION_WORKFLOW_MD_2331D8CD04

# presentation-workflow/scripts/check_notebooklm_yaml.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/presentation-workflow/scripts/check_notebooklm_yaml.py")"
cat > "{{SYNC_ROOT}}/skills/presentation-workflow/scripts/check_notebooklm_yaml.py" <<'AGENT_LAZYPACK_PRESENTATION_WORKFLOW_SCRIPTS_CHECK_NOTEBOOKLM_YAML_PY_C2758FF7CE'
"""Lint a NotebookLM YAML style specification before adding it as a source.

  python3 scripts/check_notebooklm_yaml.py style_spec_<name>.yaml --pages N [--upload-copy]
  python3 scripts/check_notebooklm_yaml.py style_spec_<name>.yaml --style-only [--upload-copy]   # 只有 global_design 的風格檔

檢查（ERROR）：YAML 能解析且沒有重複的 key；global_design 與每頁的必要欄位都有值；沒有被行內「 #」截斷的未加引號值；
slides 的頁碼 key 從 p1 連續且等於宣告頁數；色碼、type、title、generation_prompt 是加引號的文字（色碼可以是清單或 mapping，
generation_prompt 可以是清單，每一項都加引號）；沒有還沒填的範本：整個值只有佔位字（[..]、<..>、{{..}}、TODO、待補、【填入..】）、
開頭是 SOIL 規格範本的「【填入】」記號、夾著本技能範本的佔位字（[Hex Code] 等），或沒加引號而被讀成清單的 [佔位字]；
註解整句是「【填入】」「【填入】：說明」也算，上傳副本會帶著註解。
WARN：夾在句子裡的佔位字、「TODO：」開頭或「標題：待補」這種行、只有標點或括號的值、空值、沒加引號的值、沒有色碼。
ERROR 回 1；只有 WARN 回 0；讀不到檔、寫不出副本、缺 PyYAML 或用法錯回 2。--style-only 的檔案不可含 slides，也不能和 --pages 一起用。
整個值真的要是括號字或 TODO（標題 "[Q&A]"）時，用 --allow-text 逐字指定放行，可重複；放行的會印出來。

NotebookLM 不收 .yaml／.yml 上傳；--upload-copy 在通過時另寫一份 <檔名>.txt，只上傳那一份。

聊天提示（網頁聊天框、nlm notebook query、MCP notebook_query）太長會被拒絕；3,500 字元以內是安全值。
規格本身超過時印一行 NOTE（提醒整份走來源上傳，不貼進聊天）；--chat-prompt <文字檔> 另外量要送進聊天的那段
提示詞，超過、是空的、還有沒換掉的 [..]／【填入】，或沒寫到上傳副本的檔名（<檔名>.yaml.txt；指名其他 .txt 來源時不算）時印 WARN。
兩者都不影響結束碼；提示詞檔讀不到回 2。
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import sys

try:
    import yaml
except ImportError:
    print("需要 PyYAML；改用共享的 Python 執行：python-tools-python scripts/check_notebooklm_yaml.py …", file=sys.stderr)
    raise SystemExit(2)

GLOBAL_REQUIRED = {
    "color_scheme": ("background", "text", "accent", "secondary"),
    "typography": ("heading", "body"),
    "layout_rules": ("navigation", "image_style", "layout_design", "decorative_elements"),
}
SLIDE_REQUIRED = ("type", "layout_style", "visual_description", "content")
HEX = re.compile(r"#(?:[0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})(?![0-9A-Za-z_])")
BRACKET = re.compile(r"[\[［][^\[\]［］]*[\]］]")
MARKER = re.compile(r"[【\[［]\s*(?:填入|待填)[^】\]］\n]*[】\]］]?")
SOIL_MARKER = re.compile(r"\s*[【\[［]\s*(?:填入|待填)(?:\s*[】\]］]|\s|$)")  # SOIL 規格範本的值都以「【填入】」開頭
# 整個值只剩這些時當成沒填。網址的 <https://…> 不算。
UNFILLED = re.compile(MARKER.pattern + "|" + BRACKET.pattern + r"|<(?!https?:)[^<>]*>|\{\{[^{}]*\}\}|TODO|待補", re.I)
# 夾在句子裡、像佔位字的寫法；HTML 標籤與集合 {1, 2} 不算。
DOUBTFUL = re.compile(MARKER.pattern + "|" + BRACKET.pattern + r"|\{\{[^{}]*\}\}|[<{](?!\s)[^<>{}]*[\u3400-\u9fff][^<>{}]*[>}]")
# 整行就是「之後再補」、只有標點，或只有一組括號。
LATER = re.compile(r"(?:TODO|待補|TBD|X{3,})\s*(?:[:：].*)?|待填.*|[.．…_○〇◯?？\s]+|[（(【][^（）()【】]*[）)】]", re.I)
# 「標題：待補」「左欄：TODO；右欄：TODO」：冒號或表格線後面只剩這幾個字。
LABELLED = re.compile(r"[:：|]\s*\**\s*(?:TODO|待補|待填|TBD)\s*(?=$|[;；|,，。])", re.I)
# 註解只擋整句就是範本記號的：【填入】、【填入】：說明、【填入：說明】。
COMMENT_MARKER = re.compile(r"[#\s]*【\s*(?:填入|待填)\s*(?:】\s*(?:$|[:：])|[:：])")
# --allow-text 能放行的寫法：成對的一組括號字，或 TODO、待補。
ALLOWABLE = re.compile(r"\[[^\[\]]*\]|［[^［］]*］|【[^【】]*】|（[^（）]*）|\([^()]*\)|<[^<>]*>|\{\{[^{}]*\}\}|TODO|待補", re.I)
# references/notebooklm-yaml-style.md〈Full Template〉的佔位字，夾在值裡也算沒填；測試會核對這份清單和範本一致。
TEMPLATE_PLACEHOLDERS = frozenset((
    "[形容詞1]", "[形容詞2]", "[形容詞3]", "[Hex Code]", "[Hex Code - 用於重點標示或數據圖表]",
    "[Hex Code - 用於次要資訊或分隔線]", "[字體名稱或類別]", "[位置與形式]", "[圖片處理方式]", "[圖表形式]", "[格線與留白]",
    "[對齊方式]", "[視覺點綴]", "[樣式名稱]", "[詳細描述畫面如何構成]", "[簡報大標題]", "[簡報副標題]", "[引言頁標題]",
    "[指導 AI 生成內容的具體提示]", "[頁面類型]", "[標題]",
))
FULLWIDTH = str.maketrans("［］", "[]")
PLAIN_LITERAL = re.compile(r"-?\d+(\.\d+)?|true|false|null|~", re.I)
# 聊天提示的安全長度：上限其實看 token 數，符號密的 Markdown 會更早被拒，所以用保守值。
CHAT_PROMPT_SAFE_CHARS = 3500


class UniqueKeyLoader(yaml.SafeLoader):
    """PyYAML 預設讓後面的重複 key 蓋掉前面的（整頁會無聲消失），這裡改成報錯。"""


def _unique_mapping(loader: UniqueKeyLoader, node: yaml.MappingNode, deep: bool = False) -> dict:
    seen: set[str] = set()
    for key_node, _ in node.value:
        if isinstance(key_node, yaml.ScalarNode):  # 兩個 << 也算重複：PyYAML 只留後面那個，要合併兩份就寫 <<: [*a, *b]
            if key_node.value in seen:
                raise yaml.constructor.ConstructorError(
                    None, None, f"重複的 key {key_node.value!r}（第 {key_node.start_mark.line + 1} 行）", key_node.start_mark
                )
            seen.add(key_node.value)
    return yaml.SafeLoader.construct_mapping(loader, node, deep=deep)


UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _unique_mapping)


def load_spec(text: str) -> object:
    return yaml.load(text, Loader=UniqueKeyLoader)


def without(text: str, allowed: tuple[str, ...]) -> str:
    """拿掉使用者用 --allow-text 逐字放行的文字。"""
    for item in allowed:
        text = text.replace(item, "")
    return text


def doubtful(text: str) -> bool:
    if text.strip() and not re.search(r"[^\W_]", text):
        return True  # 只有標點、符號或零寬字元
    return any(DOUBTFUL.search(line) or LABELLED.search(line) or (line.strip() and LATER.fullmatch(line.strip(" -*"))) for line in text.split("\n"))


def leaves(value: object, at: str = "") -> list[tuple[str, object]]:
    """清單與 mapping 攤平成一個個（位置, 值）。"""
    if isinstance(value, list):
        value = dict(enumerate(value))
    return [leaf for key, item in value.items() for leaf in leaves(item, f"{at}.{key}")] if isinstance(value, dict) else [(at, value)]


def placeholders(value: object, allowed: tuple[str, ...] = ()) -> tuple[list[str], list[str], list[str]]:
    """回傳（還是範本佔位字的位置與原文, 像佔位字的位置與原文, 自我參照別名的位置）。"""
    whole: list[str] = []
    partial: list[str] = []
    cycles: list[str] = []
    done: set[int] = set()
    open_nodes: set[int] = set()

    def visit(node: object, at: str) -> None:
        if isinstance(node, str):
            left = without(node, allowed)
            found = [item.translate(FULLWIDTH) for item in BRACKET.findall(left)]
            line = next((line for line in left.split("\n") if doubtful(line)), node).strip()
            shown = f"{at}「{line[:30]}」"
            if (SOIL_MARKER.match(left) or not TEMPLATE_PLACEHOLDERS.isdisjoint(found)
                    or (UNFILLED.search(left) and not re.search(r"[^\W_]", UNFILLED.sub("", left)))):
                whole.append(shown)
            elif doubtful(left):
                partial.append(shown)
            return
        if not isinstance(node, (dict, list)):
            return
        if id(node) in open_nodes:
            cycles.append(at)
            return
        if id(node) in done:
            return
        open_nodes.add(id(node))
        for key, child in node.items() if isinstance(node, dict) else enumerate(node):
            visit(child, f"{at}.{key}" if at else str(key))
        open_nodes.discard(id(node))
        done.add(id(node))

    visit(value, "")
    return whole, partial, cycles


def empty(value: object) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, list):
        return all(empty(item) for item in value)
    if isinstance(value, dict):
        return all(empty(item) for item in value.values())
    return False


def check(data: object, pages: int | None, style_only: bool, allowed: tuple[str, ...] = ()) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(data, dict):
        return ["根節點必須是 mapping（global_design 與 slides）。"], []
    checked = {key: value for key, value in data.items() if not (style_only and key == "slides")}
    whole, partial, cycles = placeholders(checked, allowed)
    if cycles:
        return [f"{where} 是指向自己的 YAML 別名，改成直接寫值。" for where in cycles], []
    if style_only and "slides" in data:
        errors.append("--style-only 只給只有 global_design 的風格檔；這個檔含 slides，改用 --pages <N> 檢查整份。")
    errors.extend(f"{where}還沒填：換成實際內容；正文真的要這幾個字，就用 --allow-text 逐字放行。" for where in whole)
    warnings.extend(f"{where}像還沒填的字：沒填就補上，正文真的要這樣寫就不用改。" for where in partial)
    design = data.get("global_design")
    if not isinstance(design, dict):
        errors.append("缺少 global_design mapping。")
        design = {}
    atmosphere = design.get("atmosphere")
    if empty(atmosphere):
        errors.append("global_design.atmosphere 是空的（要三個形容詞）。")
    elif len([part for part in re.split(r"[,，、]", "、".join(str(leaf) for _, leaf in leaves(atmosphere))) if part.strip()]) != 3:
        warnings.append("global_design.atmosphere 建議剛好三個形容詞。")
    for section, keys in GLOBAL_REQUIRED.items():
        block = design.get(section)
        if not isinstance(block, dict):
            errors.append(f"缺少 global_design.{section} mapping。")
            continue
        for key in keys:
            value = block.get(key)
            if empty(value):
                hint = "（# 開頭的色碼沒加引號會被當成註解）" if section == "color_scheme" else ""
                errors.append(f"global_design.{section}.{key} 是空的{hint}。")
            elif section == "color_scheme":
                colors = leaves(value, f"global_design.color_scheme.{key}")
                wrong = [f"{at}（{color}）" for at, color in colors if not isinstance(color, str)]
                if wrong:
                    errors.append(f"{'、'.join(wrong)}不是文字；這一項加雙引號，色碼要寫 #，例如 \"#333333\"。")
                elif not any(HEX.search(str(color)) for _, color in colors):
                    warnings.append(f"global_design.color_scheme.{key} 沒有色碼（建議寫 #RRGGBB）。")
    if style_only:
        return errors, warnings
    slides = data.get("slides")
    if not isinstance(slides, dict) or not slides:
        errors.append("缺少 slides mapping（p1、p2…）；只有風格時加 --style-only。")
        return errors, warnings
    keys = list(slides)
    numbers = []
    for key in keys:
        match = re.fullmatch(r"p([1-9][0-9]*)", str(key))
        if not match:
            errors.append(f"slides 的 key {key!r} 要寫成 p1、p2 這種頁碼（半形、前面不補 0）。")
        else:
            numbers.append(int(match.group(1)))
    if numbers and numbers != list(range(1, len(numbers) + 1)):
        errors.append(f"頁碼要從 p1 依序連續，目前是 {', '.join('p' + str(n) for n in numbers)}。")
    if pages is not None and len(keys) != pages:
        errors.append(f"宣告 {pages} 頁，slides 有 {len(keys)} 頁。")
    for key, slide in slides.items():
        if not isinstance(slide, dict):
            errors.append(f"slides.{key} 必須是 mapping。")
            continue
        for field in SLIDE_REQUIRED:
            if empty(slide.get(field)):
                errors.append(f"slides.{key}.{field} 是空的。")
        content = slide.get("content")
        texts = {"type": slide.get("type")}
        if isinstance(content, dict):
            texts.update({f"content.{name}": content.get(name) for name in ("title", "generation_prompt")})
        for field, value in texts.items():
            listed = field == "content.generation_prompt" and isinstance(value, list) and all(isinstance(item, str) for item in value)
            if value is not None and not isinstance(value, str) and not listed:
                errors.append(f"slides.{key}.{field} 不是文字；整個值加雙引號（數字也要；generation_prompt 寫成清單時每一項都加）。")
        if not empty(content) and not isinstance(content, dict):
            errors.append(f"slides.{key}.content 要寫成 mapping（title 或 generation_prompt）。")
        elif isinstance(content, dict) and empty(content.get("title")) and empty(content.get("generation_prompt")):
            errors.append(f"slides.{key}.content 要有 title 或 generation_prompt。")
    return errors, warnings


def shown(numbers: set[int]) -> str:
    return "、".join(str(number) for number in sorted(numbers)[:8]) + ("…" if len(numbers) > 8 else "")


def scan_values(text: str, allowed: tuple[str, ...] = ()) -> tuple[list[str], list[str]]:
    """走一遍 YAML 節點，回傳只看解析結果看不出來的（ERROR, WARN）；行號從 1 起算。

    沒加引號的值後面接「 #」時，# 之後會被 YAML 當註解丟掉；沒加引號的 [佔位字] 會被讀成清單。"""
    lines = text.split("\n")
    cut: set[int] = set()
    loose: set[int] = set()
    blank: set[int] = set()
    errors: list[str] = []
    rest = list(text)  # 把值挖掉，剩下註解與 key
    seen: set[int] = set()
    stack: list[tuple[yaml.Node | None, str]] = [(yaml.compose(text, Loader=yaml.SafeLoader), "")]
    while stack:
        node, at = stack.pop()
        if node is None or id(node) in seen:
            continue
        seen.add(id(node))
        if isinstance(node, yaml.MappingNode):
            stack.extend((child, f"{at}.{key.value}" if at else str(key.value)) for key, child in reversed(node.value))
            continue
        if isinstance(node, yaml.SequenceNode):
            words = [item.value for item in node.value if isinstance(item, yaml.ScalarNode) and item.style is None
                     and not PLAIN_LITERAL.fullmatch(item.value)]
            if node.flow_style and words and len(words) == len(node.value) and (
                    len(words) == 1 or not TEMPLATE_PLACEHOLDERS.isdisjoint(f"[{word}]" for word in words)):
                errors.append(f"第 {node.start_mark.line + 1} 行的 {at} 是沒加引號的 [{', '.join(words)[:30]}]，YAML 會讀成清單："
                              "是佔位字就換成實際內容，真的是清單就把每一項加雙引號。")
            else:
                stack.extend((item, f"{at}.{index}") for index, item in enumerate(node.value))
            continue
        start, end = node.start_mark, node.end_mark
        rest[start.index:end.index] = [character if character == "\n" else " " for character in rest[start.index:end.index]]
        after = lines[end.line][end.column:] if end.line < len(lines) else ""
        if node.style is None and not PLAIN_LITERAL.fullmatch(node.value):
            if re.match(r"[ \t]+#" if node.value else r"[ \t]*#", after):
                cut.add(end.line + 1)
            elif node.value:
                loose.add(start.line + 1)
        if not node.value.strip() and end.line + 1 not in cut:
            blank.add(start.line + 1)
    outside = [without(line, allowed) for line in "".join(rest).split("\n")]
    marked = {number for number, line in enumerate(outside, 1)
              if MARKER.search(line.partition("#")[0]) or COMMENT_MARKER.match(line.partition("#")[2])}
    remarks = {number for number, line in enumerate(outside, 1)
               if re.search(MARKER.pattern + "|" + BRACKET.pattern + "|TODO|待補|TBD", line.partition("#")[2])} - marked
    if marked:
        errors.append(f"第 {shown(marked)} 行的註解或 key 還有【填入】【待填】記號；上傳副本會帶著註解，填好或刪掉。")
    if cut:
        errors.append(f"第 {shown(cut)} 行沒加引號的值被「 #」截斷（# 之後被當註解丟掉）；整個值加雙引號，真的是註解就移到獨立一行。")
    warnings = [message for numbers, message in (
        (loose, "行的值沒加引號；風格值一律用雙引號包起來，避免冒號、# 或逗號被誤讀。"),
        (blank, "行是空值；用不到就刪掉這個欄位，要用就補上。"),
        (remarks, "行的註解像還沒做完的事；上傳副本會帶著註解，做完就刪掉。"),
    ) if numbers for message in (f"第 {shown(numbers)} {message}",)]
    return errors, warnings


def over_chat_limit(text: str) -> int:
    """超過聊天提示安全長度時回傳字元數（去掉頭尾空白後），否則回 0。"""
    size = len(text.strip())
    return size if size > CHAT_PROMPT_SAFE_CHARS else 0


def chat_prompt_warnings(prompt_text: str | None, spec_name: str) -> list[str]:
    """--chat-prompt 的提示詞太長、是空的、有沒換掉的佔位字或來源檔名寫錯時，回傳 WARN 內容。"""
    if prompt_text is None:
        return []
    if not prompt_text.strip():
        return ["聊天提示詞檔是空的，沒有量到任何內容；確認 --chat-prompt 指到正確的檔案。"]
    warnings = []
    size = over_chat_limit(prompt_text)
    if size:
        warnings.append(f"聊天提示詞 {size} 字元，超過 {CHAT_PROMPT_SAFE_CHARS} 字元的安全長度，NotebookLM 可能直接拒絕；"
                        "把長內容存成文字來源上傳，聊天只送指向那個來源檔名的短指令。")
    leftovers = list(dict.fromkeys(DOUBTFUL.findall(prompt_text)))
    if leftovers:
        warnings.append(f"提示詞裡有 {'、'.join(leftovers[:5])}，確認不是沒換掉的佔位字（例如 [style-name]）。")
    source, stem = f"{spec_name}.txt", Path(spec_name).stem
    # 指名別的 .txt 來源（例如 revision_x_r2.txt）沒關係；像這份規格但檔名不對（舊版、少了 .txt、<name> 沒換）要提醒。
    names = re.findall(r"[^\s「」『』〈〉《》（）()、，。；：`\"']+\.(?:ya?ml(?:\.txt)?|txt)(?![A-Za-z0-9_])", prompt_text)
    if not re.search(r"(?<![A-Za-z0-9_.-])" + re.escape(source) + r"(?![A-Za-z0-9_])", prompt_text) and (
            not names or any("revision_" not in name and (re.search(r"\.ya?ml", name) or stem in name) for name in names)):
        warnings.append(f"提示詞沒有寫到來源檔名 {source}（上傳到 NotebookLM 的那一份）；檔名寫錯或沒寫，NotebookLM 不會照這份規格做。")
    return warnings


def stale_notice(spec: Path) -> None:
    if not spec.name:
        return
    copy = spec.with_name(spec.name + ".txt")
    if copy.exists():
        print(f"沒有更新上傳副本；{copy.name} 是舊版，不要上傳。")


def write_copy(copy: Path, text: str) -> None:
    """先寫暫存檔再換上去：寫到一半失敗時，舊副本保持完整。"""
    draft = copy.with_name(f".{copy.name}.{os.getpid()}.tmp")
    try:
        draft.write_text(text, encoding="utf-8")
        os.replace(draft, copy)
    finally:
        draft.unlink(missing_ok=True)


def main() -> int:
    for stream in (sys.stdout, sys.stderr):  # 終端機編碼印不出中文時改印跳脫字元，不要當掉
        stream.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--pages", type=int, help="預定頁數（完整規格必填）；slides 頁數要相符")
    parser.add_argument("--style-only", action="store_true", help="只檢查 global_design")
    parser.add_argument("--upload-copy", action="store_true", help="通過時另寫 <檔名>.txt 供上傳 NotebookLM")
    parser.add_argument("--chat-prompt", type=Path, metavar="文字檔",
                        help=f"要送給 NotebookLM 的提示詞；超過 {CHAT_PROMPT_SAFE_CHARS} 字元、留著佔位字或來源檔名寫錯時印 WARN")
    parser.add_argument("--allow-text", action="append", default=[], metavar="文字",
                        help='正文真的要出現的括號字，逐字指定才放行，例如 "[Q&A]"；可重複')
    args = parser.parse_args()
    if args.pages is None and not args.style_only:
        parser.error("完整規格要帶 --pages <預定頁數>；只有 global_design 的風格檔用 --style-only")
    if args.pages is not None and args.style_only:
        parser.error("--pages 與 --style-only 擇一：--style-only 不檢查頁數")
    for item in args.allow_text:
        if not ALLOWABLE.fullmatch(item):
            parser.error(f"--allow-text {item!r} 要是成對的一組括號字，或 TODO、待補，例如 \"[Q&A]\" 或 \"【填入答案】\"")
    allowed = tuple(args.allow_text)
    args.spec = args.spec.absolute()  # UPLOAD_COPY= 印絕對路徑，換資料夾也找得到
    prompt_text = None
    if args.chat_prompt is not None:
        try:
            prompt_text = args.chat_prompt.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as error:
            print(f"讀取聊天提示詞失敗：{error}", file=sys.stderr)
            if args.upload_copy:
                stale_notice(args.spec)
            return 2
    prompt_warnings = chat_prompt_warnings(prompt_text, args.spec.name)
    try:
        original = args.spec.read_text(encoding="utf-8-sig")
        # YAML 把 U+0085、U+2028、U+2029 也當換行，行號會和檔案錯開；檢查時換成空白，上傳副本維持原文。
        text = re.sub("[\x85\u2028\u2029]", " ", original)
        data = load_spec(text)
    except (OSError, UnicodeDecodeError) as error:
        print(f"讀取失敗：{error}", file=sys.stderr)
        if args.upload_copy:
            stale_notice(args.spec)
        return 2
    except (yaml.YAMLError, ValueError, OverflowError, RecursionError) as error:
        print(f"ERROR：YAML 解析失敗（縮排、引號、不存在的日期或巢狀過深）：{error}")
        for warning in prompt_warnings:
            print(f"WARN：{warning}")
        print("NOTEBOOKLM YAML INVALID")
        if args.upload_copy:
            stale_notice(args.spec)
        return 1
    errors, warnings = check(data, args.pages, args.style_only, allowed)
    more_errors, more_warnings = scan_values(text, allowed)
    errors.extend(more_errors)
    warnings.extend(more_warnings)
    warnings.extend(prompt_warnings)
    for item in allowed:
        count = original.count(item)
        print(f"ALLOWED：{item} 照 --allow-text 放行，共 {count} 處。" if count else f"WARN：--allow-text {item} 在檔案裡找不到，沒有用到。")
    for error in errors:
        print(f"ERROR：{error}")
    for warning in warnings:
        print(f"WARN：{warning}")
    long_spec = over_chat_limit(text)
    if long_spec and not errors:
        print(f"NOTE：規格共 {long_spec} 字元，超過聊天提示 {CHAT_PROMPT_SAFE_CHARS} 字元的安全長度；"
              "不要整份貼進聊天或查詢，用 --upload-copy 的 .txt 當來源上傳，聊天只寫來源檔名。")
    print("NOTEBOOKLM YAML INVALID" if errors else "NOTEBOOKLM YAML VALID；仍要在 NotebookLM 生成後逐頁檢查。")
    if args.upload_copy:
        copy = args.spec.with_name(args.spec.name + ".txt")
        if errors:
            stale_notice(args.spec)
        else:
            try:
                write_copy(copy, original)
            except OSError as error:
                print(f"寫入上傳副本失敗：{error}", file=sys.stderr)
                stale_notice(args.spec)
                return 2
            print(f"UPLOAD_COPY={copy}")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_PRESENTATION_WORKFLOW_SCRIPTS_CHECK_NOTEBOOKLM_YAML_PY_C2758FF7CE

# presentation-workflow/tests/test_check_notebooklm_yaml.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/presentation-workflow/tests/test_check_notebooklm_yaml.py")"
cat > "{{SYNC_ROOT}}/skills/presentation-workflow/tests/test_check_notebooklm_yaml.py" <<'AGENT_LAZYPACK_PRESENTATION_WORKFLOW_TESTS_TEST_CHECK_NOTEBOOKLM_YAML_PY_6047066414'
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import check_notebooklm_yaml as lint  # noqa: E402


def yaml_blocks(name: str) -> list[str]:
    text = (SKILL / "references" / name).read_text(encoding="utf-8")
    return re.findall(r"```yaml\n(.*?)```", text, re.S)


GOOD = """
global_design:
  atmosphere: "溫暖, 清楚, 有活力"
  color_scheme:
    background: "#F8F6EF"
    text: "#17202A"
    accent: "#D65A31"
    secondary: "#0F766E"
  typography:
    heading: "思源黑體 Bold, 44-56pt"
    body: "思源黑體 Regular, 20pt"
  layout_rules:
    navigation: "右下角頁碼"
    image_style: ["扁平插畫"]
    layout_design: ["左文右圖"]
    decorative_elements: "細線"
slides:
  p1:
    type: "封面"
    layout_style: "左文右圖"
    visual_description: "左側大標，右側插畫"
    content: {title: "分數加法"}
  p2:
    type: "內容"
    layout_style: "三欄"
    visual_description: "三張卡片"
    content: {title: "三個步驟", generation_prompt: "依來源第 2 節整理三個步驟"}
"""


def run(path: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SKILL / "scripts" / "check_notebooklm_yaml.py"), str(path), *args],
                          capture_output=True, text=True)


class TemplateTests(unittest.TestCase):
    def test_unfilled_reference_template_fails_only_on_placeholders(self):
        data = yaml.safe_load(yaml_blocks("notebooklm-yaml-style.md")[0])
        errors, _ = lint.check(data, pages=3, style_only=False)
        self.assertTrue(errors)
        self.assertTrue(all("還沒填" in error for error in errors), errors)
        self.assertTrue(any(error.startswith("slides.p1.content.title「[簡報大標題]」") for error in errors), errors)

    def test_style_extraction_example_is_style_only(self):
        data = yaml.safe_load(yaml_blocks("style-extraction-workflow.md")[0])
        self.assertEqual(lint.check(data, None, style_only=True)[0], [])
        errors, _ = lint.check(data, None, style_only=False)
        self.assertTrue(any("slides" in error for error in errors), errors)


class RuleTests(unittest.TestCase):
    def test_good_spec(self):
        self.assertEqual(lint.check(yaml.safe_load(GOOD), pages=2, style_only=False), ([], []))

    def test_unquoted_hex_becomes_empty(self):
        errors, _ = lint.check(yaml.safe_load(GOOD.replace('"#F8F6EF"', "#F8F6EF")), 2, False)
        self.assertTrue(any("background" in error and "引號" in error for error in errors), errors)

    def test_page_gap_and_count(self):
        data = yaml.safe_load(GOOD.replace("  p2:", "  p3:"))
        errors, _ = lint.check(data, pages=3, style_only=False)
        self.assertTrue(any("連續" in error for error in errors), errors)
        self.assertTrue(any("宣告 3 頁" in error for error in errors), errors)

    def test_content_needs_title_or_prompt(self):
        data = yaml.safe_load(GOOD.replace('content: {title: "分數加法"}', "content: {subtitle: \"x\"}"))
        errors, _ = lint.check(data, 2, False)
        self.assertTrue(any("p1.content" in error for error in errors), errors)

    def test_cli_warns_on_unquoted_values(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "style.yaml"
            path.write_text(GOOD.replace('"右下角頁碼"', "右下角頁碼"), encoding="utf-8")
            result = run(path, "--pages", "2")
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("沒加引號", result.stdout)
            path.write_text("global_design: [broken", encoding="utf-8")
            broken = run(path, "--pages", "2")
            self.assertEqual(broken.returncode, 1)

    def test_duplicate_page_key_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "style.yaml"
            path.write_text(GOOD.replace("  p2:", "  p1:"), encoding="utf-8")
            result = run(path, "--pages", "1")
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("重複的 key 'p1'", result.stdout)

    def test_content_must_be_mapping(self):
        errors, _ = lint.check(yaml.safe_load(GOOD.replace('content: {title: "分數加法"}', 'content: "分數加法"')), 2, False)
        self.assertTrue(any("p1.content" in error and "mapping" in error for error in errors), errors)

    def test_placeholder_group_fails_and_inline_bracket_warns(self):
        errors, _ = lint.check(yaml.safe_load(GOOD.replace('"溫暖, 清楚, 有活力"', '"[形容詞1], [形容詞2], [形容詞3]"')), 2, False)
        self.assertTrue(any("atmosphere" in error for error in errors), errors)
        errors, warnings = lint.check(yaml.safe_load(GOOD.replace('"左文右圖"\n    visual', '"左文右圖 [重點] 框"\n    visual')), 2, False)
        self.assertEqual(errors, [])
        self.assertTrue(any("layout_style" in warning for warning in warnings), warnings)

    def test_list_of_blank_strings_is_empty(self):
        errors, _ = lint.check(yaml.safe_load(GOOD.replace('["扁平插畫"]', '["", " "]')), 2, False)
        self.assertTrue(any("image_style" in error for error in errors), errors)

    def test_pages_required_unless_style_only(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "style.yaml"
            path.write_text(GOOD, encoding="utf-8")
            self.assertEqual(run(path).returncode, 2)
            path.write_text(GOOD.split("slides:")[0], encoding="utf-8")
            self.assertEqual(run(path, "--style-only").returncode, 0)

    def test_unreadable_input_returns_two(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "style.yaml"
            self.assertEqual(run(path, "--pages", "2").returncode, 2)
            path.write_bytes(b"\xff\xfe\x00")
            result = run(path, "--pages", "2")
            self.assertEqual(result.returncode, 2)
            self.assertNotIn("Traceback", result.stderr)

    def test_upload_copy_only_when_valid(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "style_spec_x.yaml"
            copy = Path(folder) / "style_spec_x.yaml.txt"
            path.write_text(GOOD, encoding="utf-8")
            self.assertEqual(run(path, "--pages", "3", "--upload-copy").returncode, 1)
            self.assertFalse(copy.exists())
            result = run(path, "--pages", "2", "--upload-copy")
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("UPLOAD_COPY=", result.stdout)
            self.assertEqual(copy.read_text(encoding="utf-8"), GOOD)
            path.write_text(GOOD.replace('"封面"', '""'), encoding="utf-8")
            stale = run(path, "--pages", "2", "--upload-copy")
            self.assertEqual(stale.returncode, 1)
            self.assertIn("舊版", stale.stdout)
            self.assertEqual(copy.read_text(encoding="utf-8"), GOOD)

    def test_long_spec_prints_note_not_warning(self):
        result, _ = self.cli(GOOD)
        self.assertNotIn("NOTE：", result.stdout)
        padded = GOOD.replace("依來源第 2 節整理三個步驟", "依來源第 2 節整理三個步驟" + "，補充說明" * 800)
        self.assertGreater(len(padded), lint.CHAT_PROMPT_SAFE_CHARS)
        result, path = self.cli(padded, "--pages", "2", "--upload-copy")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("NOTE：規格共", result.stdout)
        self.assertNotIn("WARN：", result.stdout)
        self.assertIn("NOTEBOOKLM YAML VALID", result.stdout)
        self.assertTrue(path.with_name(path.name + ".txt").exists())
        broken, _ = self.cli(padded, "--pages", "5")
        self.assertEqual(broken.returncode, 1)
        self.assertNotIn("NOTE：", broken.stdout)

    def test_chat_prompt_length_warns_without_failing(self):
        self.assertEqual(lint.over_chat_limit("字" * lint.CHAT_PROMPT_SAFE_CHARS + "\n"), 0)
        self.assertEqual(lint.over_chat_limit("字" * (lint.CHAT_PROMPT_SAFE_CHARS + 1)), lint.CHAT_PROMPT_SAFE_CHARS + 1)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        prompt = Path(folder.name) / "prompt.txt"
        prompt.write_text("請依 style_spec_x.yaml.txt 生成簡報。", encoding="utf-8")
        short, _ = self.cli(GOOD, "--pages", "2", "--chat-prompt", str(prompt))
        self.assertEqual(short.returncode, 0)
        self.assertNotIn("聊天提示詞", short.stdout)
        prompt.write_text("p1：標題左移。" * 600, encoding="utf-8")
        long, _ = self.cli(GOOD, "--pages", "2", "--chat-prompt", str(prompt))
        self.assertEqual(long.returncode, 0, long.stdout)
        self.assertIn("WARN：聊天提示詞 4800 字元", long.stdout)
        self.assertIn("文字來源", long.stdout)
        missing, _ = self.cli(GOOD, "--pages", "2", "--chat-prompt", str(prompt.with_name("none.txt")))
        self.assertEqual(missing.returncode, 2)

    def test_chat_prompt_counts_characters_at_the_boundary(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        prompt = Path(folder.name) / "prompt.txt"
        limit = lint.CHAT_PROMPT_SAFE_CHARS
        name = "style.yaml.txt\r\n"  # 換行算一個字元
        limit -= len(name) - 1
        self.assertEqual(limit % 2, 1)
        within = [
            ("\ufeff  " + name + "字" * limit + " \r\n\r\n").encode("utf-8"),  # BOM 與頭尾空白不算
            (name + "😀" * limit).encode("utf-8"),  # 算字元，不算位元組
            (name + "字\r\n" * (limit // 2) + "字").encode("utf-8"),  # CRLF 當一個換行
        ]
        for data in within:
            prompt.write_bytes(data)
            result, _ = self.cli(GOOD, "--pages", "2", "--chat-prompt", str(prompt))
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertNotIn("WARN", result.stdout, data[:12])
        prompt.write_bytes((name + "字\r\n" * (limit // 2) + "字字").encode("utf-8"))
        limit = lint.CHAT_PROMPT_SAFE_CHARS
        over, _ = self.cli(GOOD, "--pages", "2", "--chat-prompt", str(prompt))
        self.assertEqual(over.returncode, 0)
        self.assertIn(f"WARN：聊天提示詞 {limit + 1} 字元", over.stdout)

    def test_chat_prompt_error_paths(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        prompt = Path(folder.name) / "prompt.txt"
        for data in (b"", b" \n\n"):
            prompt.write_bytes(data)
            blank, _ = self.cli(GOOD, "--pages", "2", "--chat-prompt", str(prompt))
            self.assertEqual(blank.returncode, 0, blank.stdout)
            self.assertIn("WARN：聊天提示詞檔是空的", blank.stdout)
            self.assertIn("NOTEBOOKLM YAML VALID", blank.stdout)
        prompt.write_bytes("中文提示".encode("big5"))
        for target in (prompt, Path(folder.name)):  # 非 UTF-8、資料夾
            result, _ = self.cli(GOOD, "--pages", "2", "--chat-prompt", str(target))
            self.assertEqual(result.returncode, 2)
            self.assertIn("讀取聊天提示詞失敗", result.stderr)
            self.assertEqual(result.stdout, "")

    def test_chat_prompt_keeps_existing_flag_behaviour(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        prompt = Path(folder.name) / "prompt.txt"
        prompt.write_text("p1：標題左移。" * 600, encoding="utf-8")
        # YAML 解析失敗時，提示詞太長的 WARN 也要印，結束碼仍是 1。
        broken, _ = self.cli("a: [1\n", "--pages", "2", "--chat-prompt", str(prompt))
        self.assertEqual(broken.returncode, 1)
        self.assertIn("WARN：聊天提示詞 4800 字元", broken.stdout)
        self.assertEqual(broken.stdout.strip().splitlines()[-1], "NOTEBOOKLM YAML INVALID")
        # 有 ERROR 時不寫副本；通過時 UPLOAD_COPY= 仍是最後一行。
        wrong, path = self.cli(GOOD, "--pages", "5", "--upload-copy", "--chat-prompt", str(prompt))
        self.assertEqual(wrong.returncode, 1)
        self.assertFalse(path.with_name(path.name + ".txt").exists())
        fine, path = self.cli(GOOD, "--pages", "2", "--upload-copy", "--chat-prompt", str(prompt))
        self.assertEqual(fine.returncode, 0, fine.stdout)
        copy = path.with_name(path.name + ".txt")
        self.assertEqual(fine.stdout.strip().splitlines()[-1], f"UPLOAD_COPY={copy}")
        self.assertEqual(copy.read_text(encoding="utf-8"), GOOD)
        # 提示詞檔讀不到時沒有更新副本，要提醒舊副本不能上傳。
        stale = run(path, "--pages", "2", "--upload-copy", "--chat-prompt", str(prompt.with_name("none.txt")))
        self.assertEqual(stale.returncode, 2)
        self.assertNotIn("Traceback", stale.stderr)
        self.assertIn("舊版", stale.stdout)
        self.assertNotIn("UPLOAD_COPY=", stale.stdout)

    def cli(self, text, *args, name="style.yaml"):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / name
        path.write_text(text, encoding="utf-8")
        result = run(path, *(args or ("--pages", "2")))
        self.assertNotIn("Traceback", result.stderr)
        return result, path

    def test_inline_hash_truncation_is_error(self):
        cases = [
            GOOD.replace('"左側大標，右側插畫"', "背景滿版 #2150DB，右側插畫"),
            GOOD.replace('["扁平插畫"]', '\n      - 使用 #2150DB 框\n      - "圖表"'),
            GOOD.replace('["扁平插畫"]', '\n      - #2150DB 框\n      - "圖表"'),
            GOOD.replace('    secondary: "#0F766E"', '    secondary: "#0F766E"\n    highlight: #B8A3E8'),
        ]
        for text in cases:
            result, _ = self.cli(text)
            self.assertEqual(result.returncode, 1, text)
            self.assertIn("截斷", result.stdout)

    def test_real_comments_and_block_text_are_not_truncation(self):
        text = GOOD.replace('    secondary: "#0F766E"', '    # 註解\n    secondary: "#0F766E"  # 次要')
        text = text.replace("  color_scheme:", "  color_scheme: # 色彩")
        text = text.replace('["扁平插畫"]', '# 清單\n    - "扁平插畫"')
        text = text.replace('"左側大標，右側插畫"', '|\n      左側: 大標 #重點\n      - #右側\n      右側: 插畫')
        result, _ = self.cli(text)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("沒加引號", result.stdout)

    def test_stale_copy_notice_when_yaml_breaks(self):
        result, path = self.cli(GOOD, "--pages", "2", "--upload-copy")
        self.assertEqual(result.returncode, 0)
        for broken, code in ((GOOD + "  bad: [\n", 1), (GOOD + "x: 2026-13-01\n", 1)):
            path.write_text(broken, encoding="utf-8")
            again = run(path, "--pages", "2", "--upload-copy")
            self.assertEqual(again.returncode, code)
            self.assertIn("舊版", again.stdout)
        path.write_bytes(b"\xff\xfe\x00")
        self.assertIn("舊版", run(path, "--pages", "2", "--upload-copy").stdout)

    def test_style_only_rejects_file_with_slides(self):
        result, path = self.cli(GOOD.replace('"分數加法"', '"[簡報大標題]"'), "--style-only", "--upload-copy")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertFalse(path.with_name(path.name + ".txt").exists())

    def test_bad_values_do_not_traceback(self):
        for extra in ("x: 2026-13-01\n", "x: &a [*a]\n", "x: " + "[" * 3000 + "]" * 3000 + "\n"):
            result, _ = self.cli(GOOD + extra)
            self.assertEqual(result.returncode, 1, extra[:30])

    def test_shared_alias_is_fine(self):
        result, _ = self.cli(GOOD + 'x: &a ["共用"]\ny: *a\n')
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_hex_next_to_chinese(self):
        errors, warnings = lint.check(yaml.safe_load(GOOD.replace('"#F8F6EF"', '"米白#F8F6EF底"')), 2, False)
        self.assertEqual((errors, warnings), ([], []))
        self.assertTrue(lint.check(yaml.safe_load(GOOD.replace('"#F8F6EF"', '"#F8F6"')), 2, False)[1])

    def test_placeholder_with_punctuation_is_error(self):
        errors, _ = lint.check(yaml.safe_load(GOOD.replace('"左側大標，右側插畫"', '"[詳細描述畫面如何構成]。"')), 2, False)
        self.assertTrue(any("visual_description" in error for error in errors), errors)

    def test_template_marker_and_fullwidth_brackets(self):
        for filler in ("【填入】大標題", "【填入】", "【填入標題】", "［簡報大標題］", "［大標］。"):
            result, path = self.cli(GOOD.replace('"分數加法"', f'"{filler}"'), "--pages", "2", "--upload-copy")
            self.assertEqual(result.returncode, 1, filler)
            self.assertIn(f"slides.p1.content.title「{filler}」還沒填", result.stdout)
            self.assertFalse(path.with_name(path.name + ".txt").exists(), filler)
        errors, warnings = lint.check(yaml.safe_load(GOOD.replace('"分數加法"', '"【重點】分數［加法］"')), 2, False)
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 1, warnings)

    def test_nested_mapping_of_blanks_is_empty(self):
        errors, _ = lint.check(yaml.safe_load(GOOD.replace('["左文右圖"]', '{grid: "", align: null}')), 2, False)
        self.assertTrue(any("layout_design 是空的" in error for error in errors), errors)
        self.assertEqual(lint.check(yaml.safe_load(GOOD.replace('["左文右圖"]', '{grid: "12 欄", align: null}')), 2, False)[0], [])

    def test_pages_and_style_only_are_exclusive(self):
        result, _ = self.cli(GOOD.split("slides:")[0], "--style-only", "--pages", "9")
        self.assertEqual(result.returncode, 2)
        self.assertIn("擇一", result.stderr)

    def test_prompt_leftovers_and_wrong_source_name_warn(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        prompt = Path(folder.name) / "prompt.txt"
        usage = re.search(r"## NotebookLM Usage Prompt\n\n```text\n(.*?)```",
                          (SKILL / "references" / "notebooklm-yaml-style.md").read_text(encoding="utf-8"), re.S).group(1)
        missing = "提示詞沒有寫到來源檔名 style.yaml.txt"
        for text, expected in ((usage, ["[style-name]", missing]), ("依 style.yaml.txt【填入】的規範", ["【填入】"]),
                               ("請依照 style.yaml 的規範設計簡報。", [missing]), ("請依照 style.txt 設計。", [missing]),
                               ("請依照 style.yml.txt 設計。", [missing]), ("請依照 style.txt 與 revision_a_r2.txt。", [missing]),
                               ("依 style_v1.yaml.txt 生成。", [missing]), ("依照old_style.yaml.txt生成。", [missing]), ("依 規格.yaml.txt 生成。", [missing]), ("依 style_spec_<name>.yaml.txt 生成。", [missing]),
                               ("依 style.yaml.txt，單元是 {{單元}}。", ["{{單元}}"]),
                               ("請設計簡報", [missing])):
            prompt.write_text(text, encoding="utf-8")
            result, _ = self.cli(GOOD, "--pages", "2", "--chat-prompt", str(prompt))
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual(result.stdout.count("WARN："), len(expected), result.stdout)
            for item in expected:
                self.assertIn(item, result.stdout)
        advice = re.search(r"聊天只寫「(請依來源 revision_.*?)」", (SKILL / "references" / "notebooklm-yaml-style.md").read_text(encoding="utf-8")).group(1)
        for text in (usage.replace("style_spec_[style-name].yaml", "style.yaml"), "不要參考 my_style.yaml，依照style.yaml.txt的規範。",
                     advice, advice.replace("<name>", "分數"), "請依修正回饋.txt 逐頁列出要改什麼。", "請依revision_style.yaml.txt 逐頁修改。"):
            prompt.write_text(text, encoding="utf-8")
            filled, _ = self.cli(GOOD, "--pages", "2", "--chat-prompt", str(prompt))
            self.assertNotIn("WARN：", filled.stdout)

    def test_unquoted_placeholders_are_errors(self):
        template = yaml_blocks("notebooklm-yaml-style.md")[0].replace('"[形容詞1], [形容詞2], [形容詞3]"', '"溫暖, 清楚, 有活力"')
        bare = re.sub(r'"(\[[^"]*\])"', r"\1", template)
        self.assertNotEqual(bare, template)
        result, path = self.cli(bare, "--pages", "3", "--upload-copy")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertEqual(result.stdout.count(" 是沒加引號的 ["), bare.count(": [") + bare.count("- ["), result.stdout)
        self.assertFalse(path.with_name(path.name + ".txt").exists())
        for old, new, where in (('"#F8F6EF"', "[Hex Code]", "global_design.color_scheme.background"),
                                ('["扁平插畫"]', "[圖片風格]", "global_design.layout_rules.image_style"),
                                ('"溫暖, 清楚, 有活力"', "[形容詞1, 形容詞2, 形容詞3]", "global_design.atmosphere")):
            one, _ = self.cli(GOOD.replace(old, new))
            self.assertIn(f"{where} 是沒加引號的 {new}", one.stdout)
            self.assertEqual(one.returncode, 1)
        for fine in ('["扁平插畫", "線條"]', "[1, 2]", '["扁平插畫", 線條]', "[扁平插畫, 細線圖表]"):
            self.assertEqual(self.cli(GOOD.replace('["扁平插畫"]', fine))[0].returncode, 0, fine)

    def test_colors_and_titles_must_be_text(self):
        for old, new, where in (('"#17202A"', "333333", "color_scheme.text（333333）不是文字"), ('"#17202A"', "000000", "color_scheme.text（0）不是文字"),
                                ('"#17202A"', '{hex: "#17202A", opacity: 80, note: "字"}', "ERROR：global_design.color_scheme.text.opacity（80）不是文字"),
                                ('"封面"', "1", "p1.type 不是文字"), ('"分數加法"', "2024", "p1.content.title 不是文字"),
                                ('"分數加法"', '["a"]', "p1.content.title 不是文字"), ('"#D65A31"', '{main: 333333}', "color_scheme.accent.main（333333）不是文字"),
                                ('"依來源第 2 節整理三個步驟"', '["a", 1]', "p2.content.generation_prompt 不是文字")):
            result, _ = self.cli(GOOD.replace(old, new))
            self.assertEqual(result.returncode, 1, new)
            self.assertIn(where, result.stdout)
        for old, new in (('"#D65A31"', '["#D65A31", "#0F766E"]'), ('"#D65A31"', '{primary: "#D65A31", use: "按鈕"}'),
                         ('"依來源第 2 節整理三個步驟"', '["整理三個步驟", "每點 25 字"]')):
            self.assertEqual(lint.check(yaml.safe_load(GOOD.replace(old, new)), 2, False), ([], []), new)
        for few in ('"溫暖"', '["溫暖"]', '["溫暖", "清楚", "有活力", "明亮"]'):
            self.assertIn("三個形容詞", lint.check(yaml.safe_load(GOOD.replace('"溫暖, 清楚, 有活力"', few)), 2, False)[1][0], few)
        self.assertEqual(lint.check(yaml.safe_load(GOOD.replace('"溫暖, 清楚, 有活力"', '["溫暖", "清楚", "有活力"]')), 2, False)[1], [])
        self.assertTrue(lint.check(yaml.safe_load(GOOD.replace('"#17202A"', '"333333"')), 2, False)[1])

    def test_template_placeholders_inside_values(self):
        found = {item for item in lint.BRACKET.findall(yaml_blocks("notebooklm-yaml-style.md")[0])}
        self.assertEqual(found, set(lint.TEMPLATE_PLACEHOLDERS))
        for old, new in (('"溫暖, 清楚, 有活力"', '"溫暖, [形容詞2], 有活力"'), ('"#D65A31"', '"[Hex Code] 用於重點"'),
                         ('"左文右圖"\n    visual', '"左文［樣式名稱］"\n    visual')):
            self.assertEqual(self.cli(GOOD.replace(old, new))[0].returncode, 1, new)

    def test_marker_variants_and_comments(self):
        for filler in ("【 填入 】標題", "【待填】", "【填入 標題", "【填入］", "[填入】標題", "［待填］標題", "[簡報大標題］"):
            result, _ = self.cli(GOOD.replace('"分數加法"', f'"{filler}"'))
            self.assertEqual(result.returncode, 1, filler)
            self.assertIn(f"slides.p1.content.title「{filler}」還沒填", result.stdout)
        self.assertEqual(self.cli(GOOD.replace('"分數加法"', '"請填入答案，待填"'))[0].returncode, 0)
        for comment in ("# 【填入】", "# 【填入】：每頁內容", "# 【待填: 每頁內容】", "## 【填入】"):
            self.assertIn("第 17 行的註解或 key 還有", self.cli(GOOD.replace("slides:", f"{comment}\nslides:"))[0].stdout, comment)
        self.assertIn("行的註解或 key 還有", self.cli(GOOD.replace("slides:", '"【填入】": "x"\nslides:'))[0].stdout)
        for comment in ("# 【填入題】放 p2", "# 見 [填入練習] 的附件", "# 這頁有【待填】欄位", "# 【填入】每頁內容"):
            result, _ = self.cli(GOOD.replace("slides:", f"{comment}\nslides:"))
            self.assertEqual(result.returncode, 0, comment)
            self.assertIn("第 17 行的註解像還沒做完的事", result.stdout, comment)
        for text, line in ((GOOD.replace("slides:", "# 【填入】：每頁內容\nslides:"), 17),
                           (GOOD.replace('type: "封面"', 'type: "封面"  # 【待填】'), 19)):
            result, path = self.cli(text, "--pages", "2", "--upload-copy")
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn(f"第 {line} 行的註解或 key 還有", result.stdout)
            self.assertFalse(path.with_name(path.name + ".txt").exists())
        self.assertEqual(self.cli(GOOD.replace("slides:", "# 每頁內容 [草稿]\nslides:"))[0].returncode, 0)

    def test_allow_text_is_exact_and_reported(self):
        text = GOOD.replace('"分數加法"', '"[Q&A]"').replace('"左側大標，右側插畫"', '"學習單留一格【填入答案】給學生寫"')
        self.assertEqual(self.cli(text)[0].returncode, 1)
        self.assertEqual(self.cli(text.replace("[Q&A]", "TODO"), "--pages", "2", "--allow-text", "[Q&A]")[0].returncode, 1)
        both = ("--pages", "2", "--upload-copy", "--allow-text", "[Q&A]", "--allow-text", "【填入答案】")
        result, path = self.cli(text, *both)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("ALLOWED：[Q&A] 照 --allow-text 放行，共 1 處", result.stdout)
        self.assertIn("ALLOWED：【填入答案】", result.stdout)
        self.assertEqual(path.with_name(path.name + ".txt").read_text(encoding="utf-8"), text)
        noted = text.replace("【填入答案】", "【填入：答案】").replace("slides:", "# 【填入：答案】\nslides:")
        self.assertEqual(self.cli(noted, "--pages", "2", "--allow-text", "[Q&A]")[0].returncode, 1)
        self.assertEqual(self.cli(noted, "--pages", "2", "--allow-text", "[Q&A]", "--allow-text", "【填入：答案】")[0].returncode, 0)
        other = self.cli(text.replace("[Q&A]", "[簡報大標題]"), *both)[0]
        self.assertEqual(other.returncode, 1)
        self.assertIn("--allow-text [Q&A] 在檔案裡找不到", other.stdout)
        self.assertEqual(self.cli(GOOD, "--pages", "2", "--allow-text", "（填入答案）")[0].returncode, 0)
        for loose in ("[", "Q&A", "", "[a] [b]", "【填入", "【填入］", "[待填", "（待補"):
            self.assertEqual(self.cli(GOOD, "--pages", "2", "--allow-text", loose)[0].returncode, 2, loose)

    def test_whole_value_of_unfilled_words(self):
        for filler in ("TODO", "todo。", "（待補）", "待補", "<大標題>", "{{title}}", "<主題>：{{單元}}"):
            text = GOOD.replace('"分數加法"', f'"{filler}"')
            result, _ = self.cli(text)
            self.assertEqual(result.returncode, 1, filler)
            self.assertIn(f"slides.p1.content.title「{filler}」還沒填", result.stdout)
        for allowed in ("TODO", "（待補）", "<大標題>", "{{title}}"):
            result, _ = self.cli(GOOD.replace('"分數加法"', f'"{allowed}"'), "--pages", "2", "--allow-text", allowed)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn(f"ALLOWED：{allowed}", result.stdout)
        for fine in ("用 TODO 清單管理作業", "缺的資料寫「待補」", "x < 5 且 y > 3", "<https://example.com>", "集合 {1, 2, 3}", "分數<br>加法", "C# 入門"):
            result, _ = self.cli(GOOD.replace('"分數加法"', f'"{fine}"'))
            self.assertEqual((result.returncode, "WARN" in result.stdout), (0, False), fine)

    def test_doubtful_values_warn_with_original_text(self):
        for value in ("TODO：補標題", "待補：標題", "待填", "{{單元}}為什麼重要", "<單元>為什麼重要", "[單元名稱]為什麼重要", "...", "____", "（請填寫標題）", "【標題】", "{標題}",
                      "TBD", "XXX", "-", "——", "*", "/", "\u200b", "標題：待補", "左欄：TODO；右欄：TODO", "第一點：待填", "| 觀念 | tbd |", "學習單留三格【填入答案】讓學生寫", "空格用 [填入] 表示", "【填入題】五題"):
            result, _ = self.cli(GOOD.replace('"分數加法"', f'"{value}"'))
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn(f"WARN：slides.p1.content.title「{value}」像還沒填的字", result.stdout)
        block, _ = self.cli(GOOD.replace('"左側大標，右側插畫"', "|\n      左側大標\n      TODO：右側圖"))
        self.assertIn("visual_description「TODO：右側圖」像還沒填的字", block.stdout)
        for old, new, expected in (('"細線"', '"細線"\n    extra:', "行是空值"), ('["左文右圖"]', '["左文右圖", ""]', "行是空值"), ("slides:", "# TODO 補第三頁\nslides:", "行的註解像還沒做完的事"),
                                   ("slides:", "# [簡報大標題] 請填\nslides:", "行的註解像還沒做完的事")):
            result, _ = self.cli(GOOD.replace(old, new))
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn(expected, result.stdout)
        braces, _ = self.cli(GOOD.replace('"分數加法"', '"{{title}}"'))
        self.assertIn("「{{title}}」還沒填", braces.stdout)

    def test_upload_copy_path_is_absolute(self):
        _, path = self.cli(GOOD)
        result = subprocess.run([sys.executable, str(SKILL / "scripts" / "check_notebooklm_yaml.py"), path.name, "--pages", "2", "--upload-copy"],
                                capture_output=True, text=True, cwd=os.path.realpath(path.parent))
        self.assertIn(f"UPLOAD_COPY={os.path.realpath(path.parent)}/{path.name}.txt", result.stdout)

    def test_unquoted_warning_covers_lists_flow_and_quoted_keys(self):
        for old, new in (('["扁平插畫"]', '\n      - 去背黑白\n      - "圖表"'), ('["扁平插畫"]', "\n      - 照片: 去背黑白"),
                         ('{title: "分數加法"}', "{title: 分數加法, 從披薩開始, subtitle: 國小}"), ('type: "封面"', '"type": 封面')):
            text = GOOD.replace(old, new)
            line = next(number for number, row in enumerate(text.split("\n"), 1) if new.strip().split("\n")[0] in row)
            result, _ = self.cli(text)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn(f"WARN：第 {line} 行的值沒加引號", result.stdout)
        quoted, _ = self.cli(GOOD.replace('    secondary: "#0F766E"', '    secondary: "#0F766E"\n    "highlight": #B8A3E8'))
        self.assertEqual(quoted.returncode, 1)
        self.assertIn("第 9 行沒加引號的值被「 #」截斷", quoted.stdout)

    def test_unicode_line_breaks_keep_line_numbers(self):
        for mark in ("\u2028", "\u2029", "\x85"):
            text = GOOD.replace("左側大標，", f"左側大標{mark}")
            fine, path = self.cli(text, "--pages", "2", "--upload-copy")
            self.assertEqual(fine.returncode, 0, fine.stdout)
            self.assertIn(mark, path.with_name(path.name + ".txt").read_text(encoding="utf-8"))
            bad, _ = self.cli(text.replace('"三張卡片"', "三張卡片 #2150DB 底"))
            self.assertEqual(bad.returncode, 1, bad.stdout)
            self.assertIn("第 26 行沒加引號的值被「 #」截斷", bad.stdout)

    def test_page_keys_are_plain_ascii_without_padding(self):
        for form in ("p0{}", "p{}頁", "P{}", "page{}"):
            text = GOOD.replace("  p1:", f"  {form.format(1)}:").replace("  p2:", f"  {form.format(2)}:")
            result, _ = self.cli(text)
            self.assertEqual(result.returncode, 1, form)
            self.assertEqual(result.stdout.count("這種頁碼"), 2, result.stdout)
        self.assertEqual(self.cli(GOOD.replace("  p1:", "  p１:"))[0].returncode, 1)

    def test_required_fields_and_slide_shape(self):
        for line, where in (('    heading: "思源黑體 Bold, 44-56pt"\n', "typography.heading"), ('    navigation: "右下角頁碼"\n', "layout_rules.navigation"),
                            ('    layout_style: "左文右圖"\n', "slides.p1.layout_style")):
            errors, _ = lint.check(yaml.safe_load(GOOD.replace(line, "", 1)), 2, False)
            self.assertEqual(len(errors), 1, errors)
            self.assertIn(where, errors[0])
        errors, _ = lint.check(yaml.safe_load(GOOD.split("  p2:")[0] + '  p2: "三欄"\n'), 2, False)
        self.assertEqual(errors, ["slides.p2 必須是 mapping。"])
        only_prompt = GOOD.replace('{title: "三個步驟", generation_prompt', "{generation_prompt")
        self.assertEqual(lint.check(yaml.safe_load(only_prompt), 2, False), ([], []))
        self.assertEqual(lint.check(yaml.safe_load(GOOD.replace("溫暖, 清楚, 有活力", "溫暖、清楚、有活力")), 2, False), ([], []))

    def test_merge_keys_and_comments_after_literals(self):
        text = GOOD.replace('  p2:\n    type: "內容"\n    layout_style: "三欄"\n',
                            '  p2:\n    <<: [{layout_style: "三欄"}, {note: "a"}]\n    type: "內容"\n    pages_shown: 3 # 三張\n    show_logo: true # 首頁\n')
        result, _ = self.cli(text)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("WARN", result.stdout)
        # 同一層兩個 <<，PyYAML 只留後面那個，前面的內容會無聲消失。
        twice, _ = self.cli(text.replace('<<: [{layout_style: "三欄"}, {note: "a"}]', '<<: {layout_style: "三欄"}\n    <<: {note: "a"}'))
        self.assertEqual(twice.returncode, 1)
        self.assertIn("重複的 key '<<'", twice.stdout)

    def test_bom_input_and_write_failure(self):
        result, path = self.cli("\ufeff" + GOOD, "--pages", "2", "--upload-copy")
        copy = path.with_name(path.name + ".txt")
        self.assertEqual(copy.read_bytes(), GOOD.encode("utf-8"))
        # 副本是唯讀檔也換得掉；是捷徑時換掉捷徑本身，不寫到它指的檔案。
        copy.chmod(0o444)
        self.assertEqual(run(path, "--pages", "2", "--upload-copy").returncode, 0)
        other = path.with_name("other.txt")
        other.write_text("別的檔案", encoding="utf-8")
        copy.unlink()
        copy.symlink_to(other)
        self.assertEqual(run(path, "--pages", "2", "--upload-copy").returncode, 0)
        self.assertEqual(other.read_text(encoding="utf-8"), "別的檔案")
        copy.unlink()
        copy.mkdir()
        failed = run(path, "--pages", "2", "--upload-copy")
        self.assertEqual(failed.returncode, 2)
        self.assertIn("寫入上傳副本失敗", failed.stderr)
        self.assertIn("舊版", failed.stdout)
        self.assertNotIn("UPLOAD_COPY=", failed.stdout)
        self.assertEqual(sorted(item.name for item in path.parent.iterdir()), sorted([path.name, copy.name, other.name]))

    def test_odd_paths_and_terminal_encoding(self):
        for name in (".", ""):
            result = run(name, "--style-only", "--upload-copy")
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertNotIn("Traceback", result.stderr)
        _, path = self.cli(GOOD.replace('"封面"', '""'))
        for name in ("ascii", "latin-1", "cp1252"):
            result = subprocess.run([sys.executable, str(SKILL / "scripts" / "check_notebooklm_yaml.py"), str(path), "--pages", "2"],
                                    capture_output=True, env={**os.environ, "PYTHONIOENCODING": name, "PYTHONUTF8": "0"})
            self.assertEqual(result.returncode, 1, name)
            self.assertNotIn(b"Traceback", result.stderr)
            self.assertIn(b"NOTEBOOKLM YAML INVALID", result.stdout)

    def test_missing_pyyaml_returns_two(self):
        result = subprocess.run([sys.executable, "-I", "-S", "-B", str(SKILL / "scripts" / "check_notebooklm_yaml.py"), "x.yaml", "--pages", "1"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("PyYAML", result.stderr)
        self.assertIn("python-tools-python", result.stderr)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_PRESENTATION_WORKFLOW_TESTS_TEST_CHECK_NOTEBOOKLM_YAML_PY_6047066414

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
  printf '%s\n' "presentation-workflow：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "presentation-workflow：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "presentation-workflow：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "presentation-workflow：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/presentation-workflow/SKILL.md" && echo "presentation-workflow installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
