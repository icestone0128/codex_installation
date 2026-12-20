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
- 之後要更新，重跑第一行即可，既有登入不受影響。`nlm login --check` 顯示 `Authentication valid` 才算完成。
- 以 `command -v notebooklm-mcp` 的輸出當作 `{{NOTEBOOKLM_MCP_COMMAND}}`。

### 共用契約：登入信任邊界與有限修復

這個第三方工具以專用瀏覽器的 Cookie session 連接 NotebookLM，不是 Google Workspace MCP 的 OAuth。兩者不能共用憑證或互相修復；本流程不提高 Google Workspace 的 permissions。Agent 介面上的 MCP OAuth／授權按鈕對它沒有作用，不要引導本人去按。

1. 先唯讀檢查 `nlm --help`、`nlm login --help`、`nlm login --check`、`nlm auth storage status`（目前是 plain file 還是 protected）與三個 Agent 的既有 MCP command／下載設定。不要只看 server 名稱就認定缺少安裝：任何 server 的 `command` 檔名是 `notebooklm-mcp` 就算已設定。AntiGravity 要看 `{{GEMINI_CONFIG}}/mcp_config.json`、`{{GEMINI_HOME}}/antigravity/mcp_config.json`，以及專案裡若有的 `.agents/mcp_config.json`。
   - macOS 上先跑附錄的 `python3 <路徑>/check_notebooklm.py --project .`，一次看完 CLI、登入資料檔、三個 Agent 的 MCP 與下載資料夾；它不連網，所以登入有沒有過期仍要接著跑 `nlm login --check`。
   - `nlm doctor` 可以補看安裝路徑、預設 profile、儲存模式與瀏覽器。它會載入登入資料（protected 模式可能跳鑰匙圈視窗）並印出帳號 email，回報時去敏；它的「AI Tool Configurations」段只檢查少數客戶端，不含 Codex 與 AntiGravity，那裡寫沒設定不能當成缺 MCP 的證據。
   - `nlm doctor auth-replay` 不是唯讀檢查：它會逼 Google 換發一次 Cookie，預設還會拿專用瀏覽器 profile 開一個無頭瀏覽器比對。遇到「重開 profile 就被登出」的 Workspace 帳號，這一步本身就可能讓登入失效。只有本人同意才跑；這類帳號加 `--no-cdp` 只做前兩項，或乾脆不跑。
   - `nlm login --check` 失敗要看原因：「Credentials have expired」「No saved credentials」才是登入失效；「Could not verify NotebookLM credentials」是網路或連線問題，認證可能還有效，先查網路或稍後再試，不要因此要求重新登入。
   - 已有登入資料、卻顯示失效時，重登前先請本人用平常的瀏覽器打開 NotebookLM（可能轉到 `notebook.google.com`），確認同一個帳號能正常使用。網站本身就進不去，多半是帳號年齡、地區或 Workspace 管理員政策擋下，這時停止並請本人找管理員，Agent 不設法繞過，也不重登。
2. 只有驗證失效且本人同意時，執行一次可視 `nlm login`，由本人選帳號及完成授權。登入要在本人看得到的一般終端機視窗執行，不在 Agent 的背景、headless 或 sandbox 終端機裡反覆嘗試（那裡開不出登入瀏覽器，只會一再逾時）；本人登入完只要回一句「登入完成」。瀏覽器沒開或開錯瀏覽器時，可請本人用 `nlm config set auth.browser chrome`（或環境變數 `NLM_BROWSER`）指定後只重試一次，仍不行就停止並記下 CLI 原始錯誤。不讀取、複製或要求貼出 Cookie、瀏覽器 profile、登入畫面中的 token。用 Chrome 系瀏覽器登入前，請本人先把該瀏覽器完全結束（macOS 按 Cmd+Q），否則會出現 remote debugging 錯誤。不使用 `nlm login --manual`／`--file` 手動匯入 Cookie，也不用 MCP 的 `save_auth_tokens` 代貼 Cookie。這個 MCP 伺服器自帶的說明會叫 Agent 一遇到認證錯誤就自己跑 `nlm login`、失敗再改用 `save_auth_tokens`；兩者衝突時以本條為準，不照它做。登入只用內建方式：`--provider openclaw` 與 `--cdp-url` 會改接一個外部管理、開著除錯埠的瀏覽器，直接用那裡已登入的 Google 帳號，Agent 不加這兩個參數，也不替本人打開任何瀏覽器的 remote debugging。`NOTEBOOKLM_RPC_TRANSPORT=cdp` 是實驗功能，改由專用瀏覽器代送每個請求；上游只建議在 `nlm doctor auth-replay` 判定 `browser_bound_replay` 時才開，要不要開由本人決定，不預先寫進三個 adapter 的 `env`。
3. 登入後只再跑一次 `nlm login --check`。仍失敗就停止，回報失敗在哪一階段、去敏後錯誤、CLI 路徑、已做過的檢查與唯一的下一步；不以反覆重裝、刪除 profile、新增第二個 MCP 或改用別的 NotebookLM 套件代替診斷，也不改成要本人搬運筆記本內容。
4. 本人重新登入後，正在跑的 MCP 可能還拿著舊的登入：先呼叫 MCP 的 `refresh_auth` 讓它重讀，仍不行再重載 Agent。CLI 通過但 Agent 工具未載入，合併原有設定並只重載受影響的 Agent；保留原下載位置與既有帳號，不另建立同義 server。
5. 以工具可用性與本人指定的測試 notebook 做最小唯讀驗收；安裝成功不代表登入成功。列出筆記本時先只回報連線成功與數量，本人沒要求就不念出私人筆記本標題；建立、上傳來源、分享、下載或刪除前，先說明影響並取得同意。

儲存選項以當前 `nlm login --help` 為準，支援時優先 OS keystore 的 protected storage；不擅自搬移既有認證；如果 `~/.notebooklm-mcp-cli` 已經在同一台電腦上被搬過位置，由本人跑 `nlm auth storage relocate` 更新安裝身分。要改裝比現在更舊的版本之前，先由本人把每個 protected profile 轉回 file（舊版看不懂 `credentials.enc`）。無人值守的 refresh 仍受同一失敗停止邊界約束，不把它當成無限重登迴圈。

### 共用契約：認證存放位置與 protected 模式

- **位置**：CLI 與 MCP 的設定、登入資料與專用瀏覽器 profile 都在本機 `~/.notebooklm-mcp-cli/`（`profiles/<名稱>/` 放登入資料，`chrome-profiles/` 放已登入 Google 的專用瀏覽器）。整個資料夾不放進 Google Drive、chezmoi、Git、LazyPack、Obsidian 或雲端備份，也不複製到別台電腦。
- **兩種模式**：plain file 模式把 Cookie 存成可讀的 `profiles/<名稱>/cookies.json`（權限 `0600`；預設帳號另有根目錄 `auth.json` 鏡像，很舊的版本留下的 profile 裡也可能還有一份 `auth.json`）；protected 模式把 Cookie 加密成 `credentials.enc`，金鑰放 macOS 鑰匙圈，磁碟上沒有明文 Cookie。新帳號第一次 `nlm login` 會問要哪一種，或用 `--storage protected` 直接指定。
- **protected 防不到的對象**：它擋的是備份、雲端同步資料夾或資料夾外流讓 Cookie 被讀走；同一個 Mac 使用者帳號底下跑的其他程式，仍然可以向鑰匙圈要金鑰，所以不要把它當成對抗本機惡意程式的防線。
- **改模式要本人同意**：`nlm auth storage set protected|file` 會加密或解密並刪掉另一種格式的檔案，屬於改動既有認證，由本人決定後才跑；`nlm setup` 精靈裡的 Credential protection 選項做的是同一件事，規則相同。存了好幾個登入時，`set` 沒帶 `--profile` 和精靈都會跳出勾選清單；新版在一個都沒勾的情況下按 Enter，會直接改掉游標停著的那一個登入，不想改就按 Esc 離開。`NLM_AUTH_STORAGE` 環境變數會暫時強制儲存模式，只供測試，不寫進 shell 設定或三個 adapter 的 `env`；它和磁碟上的設定不一致時，`set` 與 `resolve` 會拒絕執行。`nlm auth storage resolve`（含 `--discard-inaccessible`、`--clear-marker`）、`nlm login --clear`、`nlm login profile delete` 會刪除登入資料或瀏覽器 profile，`nlm login profile rename` 在 plain file 模式會把整個登入資料夾連同專用瀏覽器 profile 搬到新名稱，改的是預設帳號時連設定檔也一起改（protected 模式的 profile 目前直接拒絕改名），這幾個 Agent 都不自行執行。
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

不用 `nlm setup add antigravity` 代替：它寫的是另一個檔 `{{GEMINI_HOME}}/antigravity/mcp_config.json`，寫入的項目沒有 `NOTEBOOKLM_DOWNLOAD_DIR`，而且只認得 `gemini-notebook-mcp`、`notebooklm-mcp`（以及 command 指向 `notebooklm-mcp` 的 `notebooklm`）這幾個名稱，自訂名稱的既有 server 會被當成沒設定而再加一份。`nlm setup add` 對其他客戶端同樣不設下載資料夾。若 `{{GEMINI_HOME}}/antigravity/mcp_config.json` 已經有 NotebookLM 項目，給它同樣的 `env`，讓兩份一致，不再新增第三份。

## 可選：安裝 NotebookLM 內容製作 Skills

如果下載者要用 NotebookLM 做架構控制或簡報工作流，可安裝：

```bash
for skill in notebooklm-architecture presentation-workflow; do
  mkdir -p "{{SYNC_ROOT}}/skills/$skill"
  # 請使用本文文末「內建 Skill 完整安裝內容」；不需要額外複製舊版獨立 skills 子目錄。
  test -f "{{SYNC_ROOT}}/skills/$skill/SKILL.md" && echo "$skill installed"
done
```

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
python3 <路徑>/check_notebooklm.py --project . --json   # 給程式讀
```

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
    if version:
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

````bash
set -e

# ---- notebooklm-architecture ----
mkdir -p "{{SYNC_ROOT}}/skills/notebooklm-architecture"
# notebooklm-architecture/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/notebooklm-architecture/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/notebooklm-architecture/SKILL.md" <<'AGENT_LAZYPACK_NOTEBOOKLM_ARCHITECTURE_SKILL_MD_0E95F5A366'
---
name: notebooklm-architecture
description: "觸發：NotebookLM／Gemini Notebook 控制提示、Soul／Body Framework、來源檔、YAML 設定。建立可重用的架構來源檔。"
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

4. Check the deliverable before handing it over: save it as a file and run `python3 scripts/check_framework.py <file> --expect soul|body|both`. Fix every ERROR until it prints `FRAMEWORK VALID`. Write each section's content under its header, before the next heading of the same or higher level; a section holding only `[...]` counts as empty.

5. If the user asks to modify an existing framework document, edit it in place only when it is available and writable, and follow the global irreversible-action rules first: back up an existing file (including any Obsidian vault note) to `{{SYNC_ROOT}}/backups/`, and show the diff and get consent before changing content the user already relies on. For Google Docs use the local `google-workspace` MCP. Remind the user that NotebookLM can sync from the modified document.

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

## Presentation Architecture Pattern

When creating NotebookLM framework sources for presentation analysis or presentation generation, prefer a paired framework set:

- Soul Framework: define the AI as a Presentation Architect that can reverse-engineer visual sources and generate narrative slide structures.
- Body Framework: require YAML output with `global_design_specification` and `slide_planning`.
- Keep visual extraction and slide planning explicit: atmosphere, color scheme, typography, layout rules, page type, layout style, visual description, content, and generation prompt.
- Require valid YAML: two-space indentation, quoted string values, and no blank fields when a professional inference can be made.
- If the user asks for generated slide content, remove source item numbering and avoid naming specific fonts unless the user explicitly asks for font names.

## Saving And Delivering

- Save the file in the current project's `100_Todo/drafts/<task>/`; for a NotebookLM download or when there is no project, use `~/Documents/NotebookLM/docs/`. Do not leave the only copy in an Agent sandbox.
- The conversion steps below assume the content appears as a NotebookLM chat answer (its 儲存至記事 button). When an Agent produced the file outside NotebookLM, there is no such button: tell the teacher to add the text between the two markers as a NotebookLM source (貼上文字, or upload it as a `.md`／`.txt` file), or to put it into a Google Doc and add that from Drive. The Agent uploads or creates the Google Doc itself only when the user asks, through the `gemini-notebook-mcp` MCP or the local `google-workspace` MCP.
- Chat prompts must stay short. NotebookLM's chat (web chat box, `nlm notebook query`, MCP `notebook_query`) rejects long prompts with `INVALID_ARGUMENT`; the cut-off follows token count, so treat 3,500 characters as the safe ceiling (measured on 2026-12-13: 6,000 characters of symbol-heavy Markdown was rejected, plain text of the same length passed). A framework is usually longer than that: never paste it into the chat as a control prompt or ask the chat to repeat it. Add it as a text source (貼上文字, a `.md`／`.txt` upload, MCP `source_add` with `source_type=text`, or `nlm source add <notebook-id> --text`／`--file`), then send a short chat instruction that names the source, such as 「請依來源〈<框架名稱>〉的規則回答」. `check_framework.py` prints a WARN for each framework over the ceiling; the WARN does not fail the check.
- The YAML shape in `references/framework-spec.md` (`global_design_specification`, `slide_planning`) is what NotebookLM outputs under that Body Framework. It is not the `global_design`／`slides` style file that `presentation-workflow` lints and uploads.

## NotebookLM Conversion Steps

When the teacher will paste the content into NotebookLM chat (or asks for these steps), include them unless the user explicitly asks for content only:

框架超過 3,500 字元（`check_framework.py` 印 WARN）時不走這四步：聊天框收不下，改照〈Saving And Delivering〉直接當文字來源加入。

1. 點擊下方「儲存至記事 (Save to Note)」。
2. 進入記事後選擇「轉換成來源」。
3. 進入記事後選擇「匯出至 Google 文件」。
4. 於目標筆記本點擊「新增來源」，從 Google 雲端硬碟匯入該文件；之後可修改文件並讓 NotebookLM 同步。

## Stopping Conditions And Acceptance

- Stop and ask when the role, audience or required output structure is missing and would change the framework.
- Accepted only when `check_framework.py` prints `FRAMEWORK VALID` with the expected kinds, and the reply says where the file was saved.

## Agent Execution Notes

- Shared steps: the same declarations, wrapper, `python3 scripts/check_framework.py` and saving location in all three Agents; the script resolves relative to this skill folder and only reads the file.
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

Include these sections:

- `[身分設定]`
- `[邏輯約束]`
- `[知識處理態度]`
- `[對話風格]`

## Body Framework Core Sections

Include these sections when relevant:

- `[結構比例]`
- `[視覺格式]`
- `[編號規範]`

Add any requested structure, table, checklist, or output sections as explicit rules.

## Teacher Workflow

After producing framework content, guide the teacher to turn it into a NotebookLM source:

1. 點擊下方「儲存至記事 (Save to Note)」。
2. 進入記事後選擇「轉換成來源」。
3. 進入記事後選擇「匯出至 Google 文件」。
4. 於目標筆記本點擊「新增來源」，從 Google 雲端硬碟匯入該文件，可以修改後在別的筆記本使用。

If changes are needed later, edit the document directly and sync it in NotebookLM.
AGENT_LAZYPACK_NOTEBOOKLM_ARCHITECTURE_REFERENCES_FRAMEWORK_SPEC_MD_496FAB806B

# notebooklm-architecture/scripts/check_framework.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/notebooklm-architecture/scripts/check_framework.py")"
cat > "{{SYNC_ROOT}}/skills/notebooklm-architecture/scripts/check_framework.py" <<'AGENT_LAZYPACK_NOTEBOOKLM_ARCHITECTURE_SCRIPTS_CHECK_FRAMEWORK_PY_B5D1EDF593'
"""Check a NotebookLM framework deliverable before handing it over.

  python3 scripts/check_framework.py <交付檔.md> [--expect soul|body|both]

檢查：有成對的 ---檔案內容開始---／---檔案內容結束---、每段第一行是固定宣告句、沒有留下 [名稱]／
[framework content] 佔位字、靈魂框架四個段落齊全且有內容、格式框架至少一個有內容的段落或 code fence。
段落內容寫在段落下面、下一個同級或更高級標題之前；只有 [..] 不算內容。
通過回 0；不通過回 1；讀不到檔或用法錯回 2。只讀，不改檔。

NotebookLM 的聊天提示太長會被拒絕（3,500 字元以內是安全值）。某一段框架超過時印 WARN：
這一段要當文字來源加入筆記本，不要貼進聊天框。WARN 不影響結束碼。
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

START = "---檔案內容開始---"
END = "---檔案內容結束---"
KINDS = {"靈魂": "soul", "格式": "body"}
TAILS = {"靈魂": "決定AI的角色定位與思考邏輯", "格式": "按照以下的結構與格式要求做輸出"}
DECLARATION = re.compile(r"^此為\s*(?P<name>.*?)\s*(?P<kind>靈魂|格式)框架\s*[,，]\s*勾選此資料則(?P<tail>.+?)。$")
SOUL_SECTIONS = ("身分設定", "邏輯約束", "知識處理態度", "對話風格")
LEFTOVERS = ("[名稱]", "[framework content]")
BRACKET_SECTION = re.compile(r"^\s*(#{1,6}\s*)?(?:\d+[.、]\s*)?(\*\*)?\[([^\[\]]+)\](?!\()\s*[:：]?\s*(?:\*\*)?\s*[:：]?\s*(.*)$")
KNOWN_SECTIONS = ("身分設定", "邏輯約束", "知識處理態度", "對話風格", "結構比例", "視覺格式", "編號規範")
HEADING = re.compile(r"^\s*(#{1,6})\s+(\S.*)$")
FENCE = re.compile(r"^\s*(```|~~~)")
# 聊天提示的安全長度：上限其實看 token 數，符號密的 Markdown 會更早被拒，所以用保守值。
CHAT_PROMPT_SAFE_CHARS = 3500


def blocks(text: str) -> tuple[list[tuple[int, list[str]]], list[str]]:
    found: list[tuple[int, list[str]]] = []
    errors: list[str] = []
    current: list[str] | None = None
    started = 0
    for number, line in enumerate(text.splitlines(), 1):
        mark = line.strip()
        if mark == START:
            if current is not None:
                errors.append(f"第 {number} 行：前一段還沒結束又出現開始標記。")
            current, started = [], number
        elif mark == END:
            if current is None:
                errors.append(f"第 {number} 行：結束標記前面沒有開始標記。")
            else:
                found.append((started, current))
                current = None
        elif current is not None:
            current.append(line)
    if current is not None:
        errors.append(f"第 {started} 行開始的段落沒有結束標記。")
    if not found and not errors:
        errors.append(f"找不到 {START}／{END} 包住的框架內容。")
    return found, errors


def has_text(value: str) -> bool:
    """去掉 [..] 之後還有文字或數字才算內容（只剩 **、冒號或佔位字不算）。"""
    return bool(re.search(r"[^\W_]", re.sub(r"\[[^\[\]]*\]", "", value)))


def sections(lines: list[str]) -> tuple[dict[str, bool], bool]:
    """回傳（[段落名] -> 是否有內容, 段落以外是否有帶內容的 markdown 標題段落或 code fence）。"""
    result: dict[str, bool] = {}
    current: str | None = None
    level = 7  # 目前段落的標題層級；不是標題寫法的段落當 7，任何標題都會結束它
    in_heading = False
    other_content = False
    fenced = False
    blank_before = True
    for line in lines:
        text = line.strip()
        if FENCE.match(line):
            fenced = not fenced
            blank_before = False
            continue
        bracket = None if fenced else BRACKET_SECTION.match(line)
        heading = None if fenced else HEADING.match(line)
        if bracket:
            name = bracket.group(3).strip()
            # 段落內容也可能用 [題號] 開頭：只有固定段落名、標題／粗體寫法，或前面空一行且上一段已有內容時才算新段落。
            starts = (name in KNOWN_SECTIONS or bracket.group(1) or bracket.group(2) or current is None
                      or (blank_before and result[current]))
            if not starts:
                bracket = None
        if bracket:
            current, in_heading = bracket.group(3).strip(), False
            level = len(bracket.group(1).strip()) if bracket.group(1) else 7
            result[current] = result.get(current, False) or has_text(bracket.group(4))
        elif heading:
            in_heading = True
            if current is not None and len(heading.group(1)) <= level:
                current = None
        elif text:
            if current is not None and has_text(text):
                result[current] = True
            if (in_heading or fenced) and re.search(r"[^\W_]", text):
                other_content = True
        blank_before = not text
    return result, other_content


def check(text: str, expect: str | None = None) -> tuple[list[str], list[str]]:
    found, errors = blocks(text)
    kinds: list[str] = []
    for started, lines in found:
        where = f"第 {started} 行的框架"
        body = [line for line in lines if line.strip()]
        if not body:
            errors.append(f"{where}是空的。")
            continue
        for leftover in LEFTOVERS:
            if any(leftover in line for line in lines):
                errors.append(f"{where}還留著佔位字 {leftover}。")
        match = DECLARATION.match(body[0].strip())
        if not match or re.sub(r"\s", "", match["tail"]) != TAILS[match["kind"]]:
            errors.append(f"{where}第一行不是固定宣告句（見 SKILL.md〈Required Declarations〉）。")
            continue
        if re.sub(r"[\W_]+", "", match["name"]) in ("", "名稱", "框架名稱"):
            errors.append(f"{where}沒有框架名稱。")
        kind = KINDS[match["kind"]]
        kinds.append(kind)
        first = next(index for index, line in enumerate(lines) if line.strip())
        named, other_content = sections(lines[first + 1:])
        for name, filled in named.items():
            if not filled:
                errors.append(f"{where}的 [{name}] 段落沒有內容（只有 [..]、符號，或內容寫在下一個標題之後都不算）。")
        if kind == "soul":
            for name in SOUL_SECTIONS:
                if name not in named:
                    errors.append(f"{where}（靈魂框架）缺少 [{name}]。")
        elif not any(named.values()) and not other_content:
            errors.append(f"{where}（格式框架）沒有任何帶內容的段落，例如 [結構比例]、[視覺格式]、[編號規範]。")
    wanted = {"soul": ["soul"], "body": ["body"], "both": ["soul", "body"]}.get(expect or "", [])
    for kind in wanted:
        if kind not in kinds:
            errors.append(f"預期要有{'靈魂' if kind == 'soul' else '格式'}框架，檔案裡沒有。")
    return errors, kinds


def long_blocks(text: str) -> list[tuple[int, int]]:
    """回傳超過聊天提示安全長度的框架：（開始標記的行號, 標記之間的字元數）。"""
    found, _ = blocks(text)
    sizes = ((started, len("\n".join(lines).strip())) for started, lines in found)
    return [(started, size) for started, size in sizes if size > CHAT_PROMPT_SAFE_CHARS]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("deliverable", type=Path)
    parser.add_argument("--expect", choices=("soul", "body", "both"), help="這次應該交出哪一種框架")
    args = parser.parse_args()
    try:
        text = args.deliverable.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as error:
        print(f"讀取失敗：{error}", file=sys.stderr)
        return 2
    errors, kinds = check(text, args.expect)
    for error in errors:
        print(f"ERROR：{error}")
    for started, size in long_blocks(text):
        print(f"WARN：第 {started} 行的框架有 {size} 字元，超過聊天提示 {CHAT_PROMPT_SAFE_CHARS} 字元的安全長度；"
              "不要貼進 NotebookLM 聊天框，改成當文字來源加入（貼上文字或上傳 .md／.txt），聊天只送短指令。")
    print("FRAMEWORK INVALID" if errors else f"FRAMEWORK VALID kinds={','.join(kinds)}")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_NOTEBOOKLM_ARCHITECTURE_SCRIPTS_CHECK_FRAMEWORK_PY_B5D1EDF593

# notebooklm-architecture/tests/test_check_framework.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/notebooklm-architecture/tests/test_check_framework.py")"
cat > "{{SYNC_ROOT}}/skills/notebooklm-architecture/tests/test_check_framework.py" <<'AGENT_LAZYPACK_NOTEBOOKLM_ARCHITECTURE_TESTS_TEST_CHECK_FRAMEWORK_PY_3CD446F8C0'
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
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


class FrameworkTests(unittest.TestCase):
    def errors(self, text, expect=None):
        return checker.check(text, expect)[0]

    def test_good_pair(self):
        self.assertEqual(checker.check("前言\n" + SOUL + "\n" + BODY + "\n步驟", "both"), ([], ["soul", "body"]))

    def test_fullwidth_comma_accepted(self):
        self.assertEqual(self.errors(SOUL.replace("框架, 勾選", "框架，勾選")), [])

    def test_documented_declarations_pass_once_named(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        lines = re.findall(r"^此為 \[名稱\].+。$", text, re.M)
        self.assertEqual(len(lines), 2)
        for line in lines:
            self.assertTrue(checker.DECLARATION.match(line.replace("[名稱]", "測試")), line)
            block = f"{checker.START}\n{line}\n[結構比例]\n內容\n{checker.END}\n"
            self.assertTrue(any("[名稱]" in error for error in self.errors(block)), line)

    def test_unfilled_wrapper_template_fails(self):
        spec = (SKILL / "references" / "framework-spec.md").read_text(encoding="utf-8")
        block = re.search(r"```text\n(---檔案內容開始---.*?)```", spec, re.S).group(1)
        self.assertTrue(self.errors(block))

    def test_no_wrapper_and_unclosed(self):
        self.assertTrue(any("找不到" in error for error in self.errors("[身分設定]\n你是老師")))
        self.assertTrue(any("沒有結束標記" in error for error in self.errors(SOUL.replace(checker.END, ""))))
        self.assertTrue(any("沒有開始標記" in error for error in self.errors(SOUL.replace(checker.START, ""))))

    def test_wrong_or_misplaced_declaration(self):
        self.assertTrue(any("宣告句" in error for error in self.errors(SOUL.replace("此為", "這是", 1))))
        swapped = SOUL.replace("決定 AI 的角色定位與思考邏輯", "按照以下的結構與格式要求做輸出")
        self.assertTrue(any("宣告句" in error for error in self.errors(swapped)))
        late = SOUL.replace(checker.START + "\n", checker.START + "\n先寫一段\n")
        self.assertTrue(any("宣告句" in error for error in self.errors(late)))

    def test_soul_missing_or_empty_section(self):
        self.assertTrue(any("缺少 [對話風格]" in error for error in self.errors(SOUL.replace("[對話風格]：語氣溫和，一次一問。", ""))))
        empty = SOUL.replace("你是國中數學提問教練。", "")
        self.assertTrue(any("[身分設定] 段落沒有內容" in error for error in self.errors(empty)))

    def test_section_inside_code_fence_does_not_count(self):
        fenced = SOUL.replace("[身分設定]\n你是國中數學提問教練。", "```\n[身分設定]\n你是教練\n```")
        self.assertTrue(any("缺少 [身分設定]" in error for error in self.errors(fenced)))

    def test_body_needs_content(self):
        bare = f"{checker.START}\n此為 空 格式框架, 勾選此資料則按照以下的結構與格式要求做輸出。\n{checker.END}\n"
        self.assertTrue(any("沒有任何帶內容" in error for error in self.errors(bare)))
        headed = bare.replace(checker.END, "### 1. 全域設計規範\n氛圍用三個形容詞。\n" + checker.END)
        self.assertEqual(self.errors(headed), [])

    def test_bold_colon_and_following_heading_do_not_fill_empty_section(self):
        for empty in ("**[知識處理態度]：**", "**[知識處理態度]**:", "[知識處理態度]\n**"):
            text = SOUL.replace("**[知識處理態度]**\n只依已勾選的來源回答。", empty)
            self.assertTrue(any("[知識處理態度] 段落沒有內容" in error for error in self.errors(text)), empty)
        for heading in ("## 備註", "### 備註"):
            text = SOUL.replace("你是國中數學提問教練。\n", f"\n{heading}\n其他說明。\n")
            self.assertTrue(any("[身分設定] 段落沒有內容" in error for error in self.errors(text)), heading)

    def test_subheading_under_heading_section_counts(self):
        text = SOUL.replace("## [邏輯約束]\n", "## [邏輯約束]\n### 順序\n")
        self.assertEqual(self.errors(text), [])

    def test_content_lines_starting_with_brackets(self):
        for content in ("題號格式如下：\n[題號]\n[題幹]", "[題號] 用阿拉伯數字。", "如下\n\n[題號]\n後面接 [題幹] 文字"):
            self.assertEqual(self.errors(BODY.replace("題號用阿拉伯數字。", content)), [], content)
        nested = SOUL.replace("你是國中數學提問教練。", "[角色]\n你是國中數學提問教練。")
        self.assertEqual(self.errors(nested), [])

    def test_placeholder_only_section_fails(self):
        for content in ("[請填寫]", "[題號]\n[題幹]"):
            text = BODY.replace("題號用阿拉伯數字。", content)
            self.assertTrue(any("[編號規範] 段落沒有內容" in error for error in self.errors(text)), content)

    def test_custom_empty_section_after_blank_line_fails(self):
        text = BODY.replace("題號用阿拉伯數字。", "題號用阿拉伯數字。\n\n[輸出章節]")
        self.assertTrue(any("[輸出章節] 段落沒有內容" in error for error in self.errors(text)))

    def test_bracketed_name_placeholders(self):
        for name in ("【名稱】", "［名稱］", "(名稱)", "〔框架名稱〕"):
            text = SOUL.replace("國中數學提問教練 靈魂", f"{name} 靈魂")
            self.assertTrue(any("框架名稱" in error for error in self.errors(text)), name)

    def test_body_with_only_spec_yaml_fence(self):
        spec = (SKILL / "references" / "framework-spec.md").read_text(encoding="utf-8")
        shape = re.search(r"```yaml\n.*?```", spec, re.S).group(0)
        head = f"{checker.START}\n此為 簡報 格式框架, 勾選此資料則按照以下的結構與格式要求做輸出。\n"
        self.assertEqual(self.errors(f"{head}{shape}\n{checker.END}\n"), [])
        self.assertTrue(self.errors(f"{head}```yaml\n```\n{checker.END}\n"))

    def test_expect_both(self):
        self.assertTrue(any("格式框架" in error for error in self.errors(SOUL, "both")))

    def test_long_framework_warns_without_failing(self):
        self.assertEqual(checker.long_blocks(SOUL + BODY), [])
        long_soul = SOUL.replace("一次一問。", "一次一問。" + "補充規則。" * 800)
        found = checker.long_blocks(long_soul + "\n" + BODY)
        self.assertEqual([started for started, _ in found], [1])
        self.assertGreater(found[0][1], checker.CHAT_PROMPT_SAFE_CHARS)
        self.assertEqual(self.errors(long_soul, "soul"), [])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "out.md"
            path.write_text(long_soul, encoding="utf-8")
            script = str(SKILL / "scripts" / "check_framework.py")
            result = subprocess.run([sys.executable, script, str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("WARN：第 1 行的框架", result.stdout)
            self.assertIn("文字來源", result.stdout)
            self.assertEqual(result.stdout.strip().splitlines()[-1], "FRAMEWORK VALID kinds=soul")
            path.write_text(SOUL, encoding="utf-8")
            short = subprocess.run([sys.executable, script, str(path)], capture_output=True, text=True)
            self.assertNotIn("WARN", short.stdout)

    def test_cli_exit_codes(self):
        script = str(SKILL / "scripts" / "check_framework.py")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "f.md"
            run = lambda: subprocess.run([sys.executable, script, str(path)], capture_output=True, text=True)
            self.assertEqual(run().returncode, 2)
            path.write_text(SOUL, encoding="utf-8")
            self.assertIn("FRAMEWORK VALID kinds=soul", run().stdout)
            path.write_text("沒有包裝", encoding="utf-8")
            self.assertEqual(run().returncode, 1)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_NOTEBOOKLM_ARCHITECTURE_TESTS_TEST_CHECK_FRAMEWORK_PY_3CD446F8C0

test -f "{{SYNC_ROOT}}/skills/notebooklm-architecture/SKILL.md" && echo "notebooklm-architecture installed for Codex, Claude, and AntiGravity"

# ---- presentation-workflow ----
mkdir -p "{{SYNC_ROOT}}/skills/presentation-workflow"
# presentation-workflow/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/presentation-workflow/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/presentation-workflow/SKILL.md" <<'AGENT_LAZYPACK_PRESENTATION_WORKFLOW_SKILL_MD_0E95F5A366'
---
name: presentation-workflow
description: "觸發：簡報、規劃或健檢簡報、NotebookLM／Gemini Notebook 簡報、YAML 控制簡報風格、參考圖萃取風格；要產 .pptx／.html 時轉交 SOIL 簡報技能。"
---

# Presentation Workflow

Use this skill to analyze, plan and revise presentations, and to control NotebookLM-generated decks. When the task involves NotebookLM, treat YAML as a design specification file that tells NotebookLM how to generate the deck's visual style and page-by-page structure.

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。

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
   - Lint before handing it over: `python3 scripts/check_notebooklm_yaml.py style_spec_<name>.yaml --pages <N>` (style-only files without `slides`: `--style-only`; one of the two is required). Fix every ERROR, including unfilled `[...]` template placeholders, duplicate keys and unquoted values cut off at ` #`; WARN lines are usually missing quotes, hex codes or a leftover bracket.
6. Generate or revise in NotebookLM (see 〈NotebookLM 操作路線〉):
   - Add the linted `.txt` upload copy as a source (NotebookLM rejects `.yaml`) and prompt NotebookLM to follow it.
   - After generation, review slide by slide and update only the pages that need improvement.
7. Preserve the best version:
   - Lock slides that already work.
   - Iterate weak slides two or three times, then assemble the best pages into the final deck.

## NotebookLM 操作路線

- 先唯讀確認登入：`nlm login --check`。失效時要本人同意才跑一次可視的 `nlm login`，不讀取或要求貼出 Cookie（安裝與信任邊界見 LazyPack Item 07）。
- 上傳前：確認來源沒有學生個資或不能外流的內容，並取得使用者同意把這些檔案送進 NotebookLM；生成會用掉額度。
- NotebookLM 不收 `.yaml`／`.yml`。先跑 `python3 scripts/check_notebooklm_yaml.py style_spec_<name>.yaml --pages <N> --upload-copy`，只上傳它印出的 `UPLOAD_COPY`（`style_spec_<name>.yaml.txt`），提示詞裡寫這個來源檔名。改過 YAML 就重跑一次再上傳。
- 有 `gemini-notebook-mcp` MCP 時：`source_add`（`source_type=file`、`file_path=<UPLOAD_COPY>`、`wait=true`）→ `studio_create`（`artifact_type=slide_deck`、`language=zh-TW`、`focus_prompt` 用 [notebooklm-yaml-style.md](references/notebooklm-yaml-style.md)〈NotebookLM Usage Prompt〉；使用者同意設定後才帶 `confirm=true`）→ `studio_status` 等完成 → `download_artifact`（`artifact_type=slide_deck`、`output_path=slides/<name>.pdf`；要 PPTX 加 `slide_deck_format=pptx` 並改副檔名）。
- 沒有 MCP 時用 `nlm` CLI：`nlm source add <notebook-id> --file <UPLOAD_COPY> --wait` → `nlm slides create <notebook-id> --language zh-TW --focus "<提示詞>" --confirm`（同樣要先取得同意）→ `nlm studio status <notebook-id>` → `nlm download slide-deck <notebook-id> --format pdf --output ~/Documents/NotebookLM/slides/<name>.pdf`。
- 聊天提示要短：網頁聊天框、`nlm notebook query` 與 MCP `notebook_query` 的提示詞太長會被拒絕（`INVALID_ARGUMENT`）。以 3,500 字元為安全上限；超過時（整份 YAML、很多頁的逐頁修正回饋）把長內容存成 `.txt` 當來源加入（MCP `source_add` 的 `source_type=text`＋`text`＋`title`，或 `source_type=file`；CLI `nlm source add <notebook-id> --text "<內容>" --title <名稱>` 或 `--file`），聊天只送指名那個來源的短指令。要送的提示詞先存檔，用 `check_notebooklm_yaml.py … --chat-prompt <提示詞檔>` 量，超過會印 WARN。實測數字見 [notebooklm-yaml-style.md](references/notebooklm-yaml-style.md)〈Chat Prompt Length〉。
- 逐頁審圖用的頁圖直接下載，不必先拿 PDF 再轉：MCP `download_artifact`（`artifact_type=slide_deck`、`slide_deck_format=png` 或 `jpg`、`output_path=slides/<name>_pages`，只要幾頁加 `pages="1,4-5"`）；CLI `nlm download slide-deck <notebook-id> --format png --output ~/Documents/NotebookLM/slides/<name>_pages`（同樣可加 `--pages '1,4-5'`）。`output_path`／`--output` 給資料夾時，裡面是 `slide_01.png`、`slide_02.png`…；要省空間或給視覺模型看用 `jpg`。下載失敗或頁數不對時，退回下載 PDF 再照〈Presentation Analysis〉第 1 步轉圖。
- 成品放 `~/Documents/NotebookLM/slides/`。MCP 的 `output_path` 是相對於 `NOTEBOOKLM_DOWNLOAD_DIR`；檔案跑到 `~/Downloads/gemini-notebook` 代表該 Agent 沒設這個變數，搬過去並提醒使用者補設定。

## NotebookLM YAML Pattern

Read [notebooklm-yaml-style.md](references/notebooklm-yaml-style.md) when the user asks for YAML, NotebookLM slide control, or a reusable style template.

Use two major sections:

- `global_design`: the deck-wide design system.
- `slides`: the page-by-page construction plan.

The minimum useful global design fields are:

- `atmosphere`: three adjectives that define the whole tone.
- `color_scheme`: background, text, accent, and secondary colors.
- `typography`: heading, body, and data text rules.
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

1. Read it: extract text (`markitdown` or the `doc-to-md` skill) and get page images. For a deck that still lives in NotebookLM, first download the per-slide PNG／JPG images (〈NotebookLM 操作路線〉); they are NotebookLM's own rendering, so no local font substitution is involved. Fall back to PDF → page images only when that download fails, and for any `.pptx`／`.pdf` file the user hands over, render pages locally. Before rendering a `.pptx` or `.pdf`, apply the global font rule (`core-rules.md`〈文件轉圖、截圖與列印的字型〉): use the document's own fonts when installed, otherwise the closest local font, and note substitutions (check and render tools: `knowledge/文件轉圖字型.md`〈工具〉). For a `.pptx`, also run the read-only `python-tools-python ../soil-general-deck/scripts/check_pptx.py --pptx <file>` and read its 「中文實際用的字型」 line: Chinese runs that only name a Latin font fall back to the theme's font in PowerPoint and to a font LibreOffice picks in the render, so judge typography by that line, not by the picture.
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
3. Update the YAML instead of regenerating from vague comments, and lint it again.
4. Use Canva or PowerPoint for small typo or font fixes when faster than another NotebookLM generation.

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
- Codex adapter: use the `gemini-notebook-mcp` MCP server configured for Codex (LazyPack Item 07); review NotebookLM decks from the per-slide image download; render other decks with the in-app tools or the shared `soffice`/`pdftoppm` route.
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
- 超過時：長內容存成 `.txt` 加成來源（修正回饋可以存成 `revision_<name>_r2.txt`），聊天只寫「請依來源 revision_<name>_r2.txt 的逐頁回饋修改」。被拒的同一段文字改成來源後，用一行短指令就查得到（同日實測）。
- 生成簡報時 `studio_create` 的 `focus_prompt`（CLI `--focus`）不走聊天，不受這個上限管；仍然保持精簡，細節放進 YAML 來源。
- `check_notebooklm_yaml.py <規格> --pages <N> --chat-prompt <提示詞檔>` 會量提示詞長度，超過印 WARN；規格本身超過 3,500 字元時印一行 NOTE，提醒整份走來源上傳。

## Revision Prompt Pattern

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
- Use a project template in AI workspace project or a similar AI workspace to turn long style discussions into YAML automatically.
AGENT_LAZYPACK_PRESENTATION_WORKFLOW_REFERENCES_STYLE_EXTRACTION_WORKFLOW_MD_2331D8CD04

# presentation-workflow/scripts/check_notebooklm_yaml.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/presentation-workflow/scripts/check_notebooklm_yaml.py")"
cat > "{{SYNC_ROOT}}/skills/presentation-workflow/scripts/check_notebooklm_yaml.py" <<'AGENT_LAZYPACK_PRESENTATION_WORKFLOW_SCRIPTS_CHECK_NOTEBOOKLM_YAML_PY_C2758FF7CE'
"""Lint a NotebookLM YAML style specification before adding it as a source.

  python3 scripts/check_notebooklm_yaml.py style_spec_<name>.yaml --pages N [--upload-copy]
  python3 scripts/check_notebooklm_yaml.py style_spec_<name>.yaml --style-only [--upload-copy]   # 只有 global_design 的風格檔

檢查：YAML 能解析且沒有重複的 key、global_design 必要欄位都有值（沒加引號的 #色碼 會被 YAML 當成註解而變空值）、
沒有被行內「 #」截斷的未加引號值、沒有留下範本的 [佔位字]、slides 的頁碼 key 從 p1 連續且等於宣告頁數、每頁必要欄位齊全。
ERROR 回 1；WARN 建議修正；讀不到檔、缺 PyYAML 或用法錯回 2。--style-only 的檔案不可含 slides。

NotebookLM 不收 .yaml／.yml 上傳；--upload-copy 在通過時另寫一份 <檔名>.txt，只上傳那一份。

聊天提示（網頁聊天框、nlm notebook query、MCP notebook_query）太長會被拒絕；3,500 字元以內是安全值。
規格本身超過時印一行 NOTE（提醒整份走來源上傳，不貼進聊天）；--chat-prompt <文字檔> 另外量要送進聊天的那段
提示詞，超過時印 WARN（提示詞檔是空的也印 WARN）。兩者都不影響結束碼；提示詞檔讀不到回 2。
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

try:
    import yaml
except ImportError:
    print("需要 PyYAML；請使用已配置 PyYAML 的共享 Python runtime。", file=sys.stderr)
    raise SystemExit(2)

GLOBAL_REQUIRED = {
    "color_scheme": ("background", "text", "accent", "secondary"),
    "typography": ("heading", "body"),
    "layout_rules": ("navigation", "image_style", "layout_design", "decorative_elements"),
}
SLIDE_REQUIRED = ("type", "layout_style", "visual_description", "content")
HEX = re.compile(r"#(?:[0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})(?![0-9A-Za-z_])")
UNQUOTED = re.compile(r"^\s*[\w-]+:\s+([^\s'\"\[{|>&*!#-][^#]*?)\s*$")
BRACKET = re.compile(r"\[[^\[\]]*\]")
PLAIN_LITERAL = re.compile(r"-?\d+(\.\d+)?|true|false|null|~", re.I)
KEY_THEN_COMMENT = re.compile(r"^(\s*)(?:-\s+)?[^\s#'\"\[\]{}-][^#'\"]*?:\s+#")
ITEM_THEN_COMMENT = re.compile(r"^(\s*)-\s+#")
# 聊天提示的安全長度：上限其實看 token 數，符號密的 Markdown 會更早被拒，所以用保守值。
CHAT_PROMPT_SAFE_CHARS = 3500


class UniqueKeyLoader(yaml.SafeLoader):
    """PyYAML 預設讓後面的重複 key 蓋掉前面的（整頁會無聲消失），這裡改成報錯。"""


def _unique_mapping(loader: UniqueKeyLoader, node: yaml.MappingNode, deep: bool = False) -> dict:
    seen: set[str] = set()
    for key_node, _ in node.value:
        if isinstance(key_node, yaml.ScalarNode) and key_node.value != "<<":
            if key_node.value in seen:
                raise yaml.constructor.ConstructorError(
                    None, None, f"重複的 key {key_node.value!r}（第 {key_node.start_mark.line + 1} 行）", key_node.start_mark
                )
            seen.add(key_node.value)
    return yaml.SafeLoader.construct_mapping(loader, node, deep=deep)


UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _unique_mapping)


def load_spec(text: str) -> object:
    return yaml.load(text, Loader=UniqueKeyLoader)


def placeholders(value: object, where: str = "") -> tuple[list[str], list[str], list[str]]:
    """回傳（整個值只有 [佔位字] 的位置, 值裡夾著 [..] 的位置, 自我參照別名的位置）。"""
    whole: list[str] = []
    partial: list[str] = []
    cycles: list[str] = []
    done: set[int] = set()
    open_nodes: set[int] = set()

    def visit(node: object, at: str) -> None:
        if isinstance(node, str):
            if BRACKET.search(node):
                # 括號外只剩標點（例如多一個句號）仍然是沒填的佔位字。
                (partial if re.search(r"[^\W_]", BRACKET.sub("", node)) else whole).append(at)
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

    visit(value, where)
    return whole, partial, cycles


def empty(value: object) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, list):
        return all(empty(item) for item in value)
    if isinstance(value, dict):
        return not value
    return False


def check(data: object, pages: int | None, style_only: bool) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(data, dict):
        return ["根節點必須是 mapping（global_design 與 slides）。"], []
    checked = {key: value for key, value in data.items() if not (style_only and key == "slides")}
    whole, partial, cycles = placeholders(checked)
    if cycles:
        return [f"{where} 是指向自己的 YAML 別名，改成直接寫值。" for where in cycles], []
    if style_only and "slides" in data:
        errors.append("--style-only 只給只有 global_design 的風格檔；這個檔含 slides，改用 --pages <N> 檢查整份。")
    errors.extend(f"{where} 還是範本佔位字（整個值是 [..]），要換成實際內容。" for where in whole)
    warnings.extend(f"{where} 裡有 [..]，確認不是沒填完的佔位字。" for where in partial)
    design = data.get("global_design")
    if not isinstance(design, dict):
        errors.append("缺少 global_design mapping。")
        design = {}
    atmosphere = design.get("atmosphere")
    if empty(atmosphere):
        errors.append("global_design.atmosphere 是空的（要三個形容詞）。")
    elif isinstance(atmosphere, str) and len([part for part in re.split(r"[,，、]", atmosphere) if part.strip()]) != 3:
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
            elif section == "color_scheme" and isinstance(value, str) and not HEX.search(value):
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
        match = re.fullmatch(r"p(\d+)", str(key))
        if not match:
            errors.append(f"slides 的 key {key!r} 要寫成 p1、p2 這種頁碼。")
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
        if not empty(content) and not isinstance(content, dict):
            errors.append(f"slides.{key}.content 要寫成 mapping（title 或 generation_prompt）。")
        elif isinstance(content, dict) and empty(content.get("title")) and empty(content.get("generation_prompt")):
            errors.append(f"slides.{key}.content 要有 title 或 generation_prompt。")
    return errors, warnings


def scalar_tokens(text: str) -> tuple[list[yaml.ScalarToken], set[int]]:
    """回傳所有純量 token，以及屬於多行字串內部的行號（0 起算；那些行不是 YAML 語法）。"""
    tokens = [token for token in yaml.scan(text, Loader=yaml.SafeLoader) if isinstance(token, yaml.ScalarToken)]
    inside: set[int] = set()
    for token in tokens:
        last = token.end_mark.line - (1 if token.end_mark.column == 0 else 0)
        inside.update(range(token.start_mark.line + 1, last + 1))
    return tokens, inside


def truncated_lines(text: str) -> list[int]:
    """未加引號的值後面接「 #」時，# 之後會被 YAML 當註解丟掉。回傳這種行號（1 起算）。"""
    tokens, inside = scalar_tokens(text)
    lines = text.split("\n")
    found: set[int] = set()
    for token in tokens:
        if token.style is None and not PLAIN_LITERAL.fullmatch(token.value):
            row, column = token.end_mark.line, token.end_mark.column
            if row < len(lines) and re.match(r"[ \t]+#", lines[row][column:]):
                found.add(row + 1)
    for row, line in enumerate(lines):
        if row in inside:
            continue
        key = KEY_THEN_COMMENT.match(line)
        match = key or ITEM_THEN_COMMENT.match(line)
        if not match:
            continue
        indent = len(match.group(1))
        following = next((item for item in lines[row + 1:] if item.strip() and not item.lstrip().startswith("#")), "")
        deeper = len(following) - len(following.lstrip())
        nested = following and (deeper > indent or (key and deeper == indent and following.lstrip().startswith("- ")))
        if not nested:
            found.add(row + 1)
    return sorted(found)


def unquoted_lines(text: str) -> list[int]:
    _, inside = scalar_tokens(text)
    lines = []
    for number, line in enumerate(text.split("\n"), 1):
        if number - 1 in inside:
            continue
        match = UNQUOTED.match(line.rstrip("\r"))
        if match and not PLAIN_LITERAL.fullmatch(match.group(1)):
            lines.append(number)
    return lines


def over_chat_limit(text: str) -> int:
    """超過聊天提示安全長度時回傳字元數（去掉頭尾空白後），否則回 0。"""
    size = len(text.strip())
    return size if size > CHAT_PROMPT_SAFE_CHARS else 0


def chat_prompt_warning(prompt_text: str | None) -> str | None:
    """--chat-prompt 的提示詞太長或是空的時回傳 WARN 內容；沒給或沒問題回 None。"""
    if prompt_text is None:
        return None
    if not prompt_text.strip():
        return "聊天提示詞檔是空的，沒有量到任何內容；確認 --chat-prompt 指到正確的檔案。"
    size = over_chat_limit(prompt_text)
    if size:
        return (f"聊天提示詞 {size} 字元，超過 {CHAT_PROMPT_SAFE_CHARS} 字元的安全長度，NotebookLM 可能直接拒絕；"
                "把長內容存成文字來源上傳，聊天只送指向那個來源檔名的短指令。")
    return None


def stale_notice(spec: Path) -> None:
    copy = spec.with_name(spec.name + ".txt")
    if copy.exists():
        print(f"沒有更新上傳副本；{copy.name} 是舊版，不要上傳。")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--pages", type=int, help="預定頁數（完整規格必填）；slides 頁數要相符")
    parser.add_argument("--style-only", action="store_true", help="只檢查 global_design")
    parser.add_argument("--upload-copy", action="store_true", help="通過時另寫 <檔名>.txt 供上傳 NotebookLM")
    parser.add_argument("--chat-prompt", type=Path, metavar="文字檔",
                        help=f"要送進 NotebookLM 聊天的提示詞；超過 {CHAT_PROMPT_SAFE_CHARS} 字元印 WARN")
    args = parser.parse_args()
    if args.pages is None and not args.style_only:
        parser.error("完整規格要帶 --pages <預定頁數>；只有 global_design 的風格檔用 --style-only")
    prompt_text = None
    if args.chat_prompt is not None:
        try:
            prompt_text = args.chat_prompt.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as error:
            print(f"讀取聊天提示詞失敗：{error}", file=sys.stderr)
            if args.upload_copy:
                stale_notice(args.spec)
            return 2
    prompt_warning = chat_prompt_warning(prompt_text)
    try:
        text = args.spec.read_text(encoding="utf-8-sig")
        data = load_spec(text)
    except (OSError, UnicodeDecodeError) as error:
        print(f"讀取失敗：{error}", file=sys.stderr)
        if args.upload_copy:
            stale_notice(args.spec)
        return 2
    except (yaml.YAMLError, ValueError, OverflowError, RecursionError) as error:
        print(f"ERROR：YAML 解析失敗（縮排、引號、不存在的日期或巢狀過深）：{error}")
        if prompt_warning:
            print(f"WARN：{prompt_warning}")
        print("NOTEBOOKLM YAML INVALID")
        if args.upload_copy:
            stale_notice(args.spec)
        return 1
    errors, warnings = check(data, args.pages, args.style_only)
    cut = truncated_lines(text)
    if cut:
        shown = "、".join(str(number) for number in cut[:8]) + ("…" if len(cut) > 8 else "")
        errors.append(f"第 {shown} 行沒加引號的值被「 #」截斷（# 之後被當註解丟掉）；整個值加雙引號，真的是註解就移到獨立一行。")
    loose = unquoted_lines(text)
    if loose:
        shown = "、".join(str(number) for number in loose[:8]) + ("…" if len(loose) > 8 else "")
        warnings.append(f"第 {shown} 行的值沒加引號；風格值一律用雙引號包起來，避免冒號、# 或逗號被誤讀。")
    if prompt_warning:
        warnings.append(prompt_warning)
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
                copy.write_text(text, encoding="utf-8")
            except OSError as error:
                print(f"寫入上傳副本失敗：{error}", file=sys.stderr)
                return 2
            print(f"UPLOAD_COPY={copy}")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_PRESENTATION_WORKFLOW_SCRIPTS_CHECK_NOTEBOOKLM_YAML_PY_C2758FF7CE

# presentation-workflow/tests/test_check_notebooklm_yaml.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/presentation-workflow/tests/test_check_notebooklm_yaml.py")"
cat > "{{SYNC_ROOT}}/skills/presentation-workflow/tests/test_check_notebooklm_yaml.py" <<'AGENT_LAZYPACK_PRESENTATION_WORKFLOW_TESTS_TEST_CHECK_NOTEBOOKLM_YAML_PY_6047066414'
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
        self.assertTrue(all("佔位字" in error for error in errors), errors)
        self.assertTrue(any(error.startswith("slides.p1.content.title ") for error in errors), errors)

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
        within = [
            ("\ufeff  " + "字" * limit + " \r\n\r\n").encode("utf-8"),  # BOM 與頭尾空白不算
            ("😀" * limit).encode("utf-8"),  # 算字元，不算位元組
            ("字\r\n" * (limit // 2)).encode("utf-8"),  # CRLF 當一個換行
        ]
        for data in within:
            prompt.write_bytes(data)
            result, _ = self.cli(GOOD, "--pages", "2", "--chat-prompt", str(prompt))
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertNotIn("WARN", result.stdout, data[:12])
        prompt.write_bytes(("字\r\n" * (limit // 2 + 1)).encode("utf-8"))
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

    def test_missing_pyyaml_returns_two(self):
        result = subprocess.run([sys.executable, "-I", "-S", "-B", str(SKILL / "scripts" / "check_notebooklm_yaml.py"), "x.yaml", "--pages", "1"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("PyYAML", result.stderr)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_PRESENTATION_WORKFLOW_TESTS_TEST_CHECK_NOTEBOOKLM_YAML_PY_6047066414

test -f "{{SYNC_ROOT}}/skills/presentation-workflow/SKILL.md" && echo "presentation-workflow installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
