# Cloudflare + D1 OAuth 讀寫安裝與驗收

> 版本：1.1
> 修訂日期：2026-11-30
> 用途：讓 Wrangler CLI 與桌面 AI Agent 透過 Cloudflare 官方 OAuth 連上指定帳號的 D1，授予讀寫權限，但安裝驗收只進行唯讀查詢。
> 實測環境：macOS arm64、zsh；Node.js、npm、Wrangler、Codex CLI 皆為安裝當下最新版（用各自的 `--version` 確認）。

## 來源與本版差異

本文的主要轉換來源是下列上游提示詞 v1.1（MIT License），實測時釘定的 commit 寫在同一個區塊：

```text
上游：https://github.com/mathruffian-dot/cloudflare-d1-oauth-agent-guide
commit：addbbadff948baec3bd8ca836dfc7f54a904e770
```

本 LazyPack 沒有逐字內嵌上游提示詞，而是保留其四層分工、階段式同意、憑證分級、最小權限與 OAuth 防重複原則，再加入這次實際安裝紀錄。2026-11-30 對同一個 commit 做深度核對，補上 OAuth 啟動前檢核、環境變數與 `.env` 覆寫檢查、明文憑證遷移、命名 profile、Windows 執行細節與 Agent 工具逾時，並用 Wrangler 原始碼、`--help` 與官方文件重新查證旗標。

上游預設是 D1 唯讀；本版的「實測複製設定」依使用者明確要求改為 D1 讀寫：

- Wrangler OAuth：`account:read`、`user:read`、`d1:write`。當前實測版本沒有獨立 `d1:read`；`d1:write` 的說明同時包含查看與變更 D1。
- Cloudflare API MCP OAuth：三個必要權限加上 `D1 Metadata Read`、`D1 Read`、`D1 Write`，總共六項。
- 驗收仍只列出 D1 清單；不建立資料庫、不執行 SQL、不建立 binding、不部署 Worker。

執行時仍應重新查看當前官方文件與本機 `--help`；不得把本文的版本、參數或授權頁面計數當成永久不變的規格。

## 完成後會得到什麼

| 層次 | 完成狀態 | 不代表什麼 |
| --- | --- | --- |
| Cloudflare 網站 | 使用者已在正確的 Dashboard 帳號與 Account | 不代表 CLI 或 MCP 已授權 |
| Wrangler CLI | OAuth 有效、憑證是加密檔且金鑰放在 OS keychain、可列出 D1 | 不代表 Agent MCP 已連線 |
| Agent MCP | 官方 Cloudflare API MCP 已設定、OAuth 有效、六項權限已核准 | 不代表已建立 D1 或修改資料 |
| 應用程式 | 本 Item 預設不執行 | 不代表 Worker 已有 D1 binding |

## 安全邊界

- 密碼、Google 驗證碼、MFA、OAuth code、token、cookie、Account ID、完整 callback URL 與 keychain 內容不貼到聊天、repo、Obsidian、log 或截圖。
- 帳號條款、Google 帳號選擇、MFA 與 OAuth 核准由使用者本人在瀏覽器操作；Agent 可以導航和說明，不可代填認證資料。
- 禁止執行會印出憑證的 `wrangler auth token`，也不讀取 Wrangler、Codex、Claude 或 AntiGravity 的 OAuth 儲存內容。
- 發現既有授權時，先比對帳號、Account、權限與儲存方式；符合就沿用，不強制重登。
- 登出、重新授權、覆蓋設定、改用其他帳號，都必須先說明影響並取得明確同意。
- 寫入權限只是未來可用能力，不是當下執行寫入的同意。任何 D1 create、execute、migration、delete 或 binding 都要另行確認目標與變更內容。
- 一次只保留一個正在等待的 OAuth 程序；不在舊程序還活著時重開新授權。
- OAuth 失敗或被拒時，不改用 API token、Global API Key、別人的 token 或非官方外掛。Wrangler 在授權被拒時的錯誤訊息會建議改設 `CLOUDFLARE_API_TOKEN`，那不是本 Item 的路線，先停下來回報。
- 不替 Wrangler 加全域旗標 `--install-skills`：它會把 Cloudflare 的 skills 寫進偵測到的各 Agent 全域 skills 資料夾。那些資料夾若是共用主版本的 symlink，就等於繞過自己的 skill 管理流程。官方 MCP 頁面推薦的 Cloudflare Skills plugin 也是另一件事，本 Item 不裝。

## 一、選擇使用模式

在安裝或產生短效 OAuth URL 之前，先確定本次是哪一種：

1. 首次註冊：使用者要以自己選定的 Google 帳號建立 Cloudflare 帳號。本機若已有別的帳號授權，先問清楚要保留、另開命名 profile，還是取代 default；釐清前只做辨識衝突用的狀態檢查，不列那個帳號的 D1。
2. 沿用授權：已有 Cloudflare 帳號，先檢查現有 Wrangler 與 MCP 狀態。
3. 重演授權：只重做 Wrangler、只重做 MCP、兩者都重做，或真的從零示範首次註冊。

如果使用者沒有 Cloudflare 帳號，先開啟 [Cloudflare Dashboard](https://dash.cloudflare.com/) 由本人完成註冊。不要從 Gmail 地址推測是否已註冊，也不要因為本機有其他 Cloudflare 授權就自動覆蓋。

選「從零示範首次註冊」時先講清楚：登出既有帳號重現不了首次註冊；無痕視窗只隔開網站登入，CLI 與 MCP 的授權還在；換個工作資料夾也隔不開全域憑證。要乾淨示範，需要另一個系統使用者或乾淨的測試環境，加上本人持有、還沒註冊過的 Google 帳號，要不要這樣做由使用者決定。

命名 profile 的現況（2026-11-30 以 `--help` 與實跑確認）：`wrangler login` 不接受 `--profile`，只更新 default；命名 profile 要用 experimental 的 `wrangler auth create <name>`，而它沒有 `--device` 也沒有 `--use-keyring`（加 `--device` 會回 `Unknown argument: device`），加密儲存只能靠 `CLOUDFLARE_AUTH_USE_KEYRING=true` 或已開啟的 keychain 偏好。所以命名 profile 只在本人能於自己的終端機跑 localhost 回呼流程時才列為可選方案。`wrangler auth activate <name> [dir]` 會把 profile 綁到某個資料夾；之後在那個資料夾跑 `wrangler login`，Wrangler 會警告它只更新 default、不是綁定的那個 profile。

## 二、執行前只讀檢查

### 1. 查官方文件

每次執行先核對下列官方頁面（網址放在區塊裡方便複製；頁面搬家就從官方文件導覽找新位置）：

```text
Wrangler 安裝與更新：https://developers.cloudflare.com/workers/wrangler/install-and-update/
Wrangler 通用指令、OAuth 與 keychain：https://developers.cloudflare.com/workers/wrangler/commands/general/
Wrangler 系統環境變數：https://developers.cloudflare.com/workers/wrangler/system-environment-variables/
Wrangler D1 指令：https://developers.cloudflare.com/workers/wrangler/commands/d1/
Cloudflare 官方 MCP servers：https://developers.cloudflare.com/agents/model-context-protocol/cloudflare/servers-for-cloudflare/
Codex MCP：https://learn.chatgpt.com/docs/extend/mcp?surface=cli
Claude Code MCP：https://code.claude.com/docs/en/mcp
Google AntiGravity MCP：https://antigravity.google/docs/mcp
```

Cloudflare 官方建議在 Worker 專案內以 dev dependency 安裝 Wrangler。這次為了讓多個專案共用 CLI，實測採全域安裝。下載者要複製本次效果就選全域路線；要固定單一 Worker 專案版本則選專案路線。

### 2. 檢查版本、來源與現有狀態

macOS、Linux、WSL：

```bash
node --version
npm --version
command -v wrangler || true
wrangler --version 2>/dev/null || true
wrangler login --help 2>/dev/null || true
wrangler login --scopes-list 2>/dev/null || true
```

Windows PowerShell：

```powershell
node --version
npm --version
Get-Command wrangler -ErrorAction SilentlyContinue
wrangler --version
wrangler login --help
wrangler login --scopes-list
```

只檢查環境變數有沒有設定，不可印出值。Wrangler 除了 `CLOUDFLARE_API_TOKEN`、`CLOUDFLARE_API_KEY`／`CLOUDFLARE_EMAIL`、`CLOUDFLARE_ACCOUNT_ID`、`CLOUDFLARE_AUTH_PROFILE`、`CLOUDFLARE_AUTH_USE_KEYRING`、`CLOUDFLARE_API_BASE_URL`、`WRANGLER_AUTH_DOMAIN`，還會讀舊名 `CF_API_TOKEN`、`CF_API_KEY`、`CF_EMAIL`、`CF_ACCOUNT_ID`、`CF_API_BASE_URL`，以及 `WRANGLER_API_ENVIRONMENT`、`WRANGLER_AUTH_URL`、`WRANGLER_TOKEN_URL`、`WRANGLER_CLIENT_ID`、`CLOUDFLARE_API_HEADERS`、`CLOUDFLARE_COMPLIANCE_REGION` 這類會改端點或帳號的變數（依目前版本原始碼）。新版還會再加，所以一律列出所有 `CLOUDFLARE_`、`CF_`、`WRANGLER_` 開頭的變數名稱：

macOS、Linux、WSL：

```bash
env | grep -E '^((CLOUDFLARE|CF|WRANGLER)_[A-Za-z0-9_]*|[Hh][Tt][Tt][Pp][Ss]?_[Pp][Rr][Oo][Xx][Yy])=' | cut -d= -f1
find . -maxdepth 1 -iname '.env*' -print
```

第一個指令只印變數名稱、不印值（代理伺服器變數會讓請求與 token 經過另一台主機，也一起列）。第二個只列檔名、不開檔：Wrangler 也會從專案資料夾的 `.env` 讀這些變數；macOS、Windows 的檔名不分大小寫。

Windows PowerShell：

```powershell
Get-ChildItem Env: | Where-Object Name -match '^((CLOUDFLARE|CF|WRANGLER)_|HTTPS?_PROXY$)' | Select-Object -ExpandProperty Name
Get-ChildItem -Force -Name -Filter '.env*'
```

沒有任何輸出就是全部沒設定。`WRANGLER_HIDE_BANNER`、`WRANGLER_SEND_METRICS`、`WRANGLER_LOG` 這類輸出與記錄開關，以及 Cloudflare Pages 建置與 Cloud Foundry 的 `CF_PAGES*`、`CF_INSTANCE_*` 可以不管；其他名稱的變數沒有檢查。

任何一項是 `set`，或資料夾裡有 `.env` 檔，先釐清它是否指向目標帳號：不開檔、不回顯值，請使用者自己確認。依官方文件，`CLOUDFLARE_API_TOKEN` 與 `CLOUDFLARE_API_KEY`／`CLOUDFLARE_EMAIL` 優先於 `wrangler login` 存下的 OAuth；`CLOUDFLARE_AUTH_PROFILE` 會切到命名 profile；`.env` 是官方建議設定這些變數的地方之一。這些沒釐清前，後面的 `whoami` 與 D1 結果都不能代表 default OAuth。本文舊版列的 `WRANGLER_PROFILE` 在目前版本不存在，不要拿它判斷。

也可以改用附錄〈唯讀檢查程式〉做同一件事：它列出所有這三種開頭的變數名稱與 `.env` 檔名，結束碼 0 是全部沒設定、3 是有變數或 `.env` 要本人確認（三個平台都能跑，Windows 把 `python3` 換成 `python`）：

```bash
python3 check_wrangler_auth.py env --dir .
```

## 三、安裝 Wrangler

### 實測複製路線：全域安裝

先預覽會從 npm 下載並修改全域 Node 套件；取得同意後才執行：

```bash
npm install -g --allow-scripts=esbuild,workerd,fsevents wrangler@latest
wrangler --version
command -v wrangler
```

npm 12 起預設擋下相依套件的安裝腳本；Wrangler 需要 `esbuild`、`workerd`（macOS 另有 `fsevents`）的安裝步驟，所以用 `--allow-scripts` 明列。舊版 npm 會忽略這個參數。

一律安裝 `@latest`，不指定版本；每次安裝或升級後都重跑下方的 help gate，確認參數仍然相同。

### Cloudflare 官方建議路線：專案本地安裝

```bash
cd "{{PROJECT_ROOT}}"
npm install --save-dev wrangler@latest
npm approve-scripts --allow-scripts-pending
npm exec --no -- wrangler --version
```

npm 12 起，專案內安裝會默默跳過相依套件的安裝腳本，只在最後列出被跳過的套件；在專案安裝加 `--allow-scripts` 會直接失敗（`EALLOWSCRIPTS`，2026-11-30 實跑）。`--allow-scripts-pending` 只列出還沒核准的套件、不改檔。確認名單是 `esbuild`、`workerd`（macOS 可能還有 `fsevents`）後，取得同意再跑 `npm approve-scripts <套件…>` 寫進 `package.json` 的 `allowScripts`，接著用 `npm rebuild <套件…>` 補跑它們的安裝腳本。

選這條後，下文所有 `wrangler` 指令都改成 `npm exec --no -- wrangler`：

- 不用 `npx wrangler`。依 npm 文件，標準輸入不是 TTY（Agent 執行時就是這樣）時 `npx` 會自動當成 `--yes`，找不到套件就直接下載，不會停下來問。
- `--no` 讓 npm 找不到套件時直接失敗；`--` 不能省略，否則 `wrangler` 會被當成 `--no` 的值，`--version` 印出的變成 npm 自己的版本（2026-11-30 實跑）。
- 在專案外執行時，`npm exec --no` 會改用全域安裝的 Wrangler；PATH 找不到 `wrangler` 也不代表專案裡沒裝。回報時寫明實際用的是專案版還是全域版，不要同時用兩種而沒有記錄來源。

### 與 Cloudflare 官方新 CLI `cf` 的關係（2026-10-24 補充，2026-12-16 更新）

Cloudflare 另外推出了給 AI Agent 用的官方 CLI `cf`（2026-12-08 正式推出，官方建議新舊專案都以它為預設；Wrangler 在那之後還會維護 18 個月，推算約到 2028 年 6 月）。本 Item 的 D1 專案與既有授權**先繼續用 Wrangler**，這是本文件的選擇，維護期結束前再排遷移：

- 專案裡已有 `wrangler.toml`／`wrangler.json`／`wrangler.jsonc` 時，繼續用 Wrangler。Agent 在這類專案跑 `cf deploy` 會停下、不改檔，並提示先遷移。要改用 `cf`，先用 `cf migrate --dry-run` 預覽，取得同意後在分支上、工作區乾淨時跑 `cf migrate` 並檢查差異；不要拿正式部署當測試。
- 新的靜態網站或小型 Workers 專案要用 `cf` 時，照 Item 12 內嵌的 `tool-integration-workflow` 路線清單〈Cloudflare through `cf`〉：先比對 Node 版本（不符時 npm 只會警告、不會擋）、由本人 `cf auth login` 登入並用 `cf auth whoami` 確認；Agent 部署一律加 `--no-provision`。`cf deploy --dry-run` 不連帳號，只能預覽本機建置，看不到帳號上會建立或改變什麼；需要確認遠端狀態的部署，由本人在自己的終端機執行。

## 四、Wrangler OAuth 讀寫授權

### 1. 先檢查既有授權

```bash
wrangler whoami --json | python3 check_wrangler_auth.py whoami --account-name "{{CLOUDFLARE_ACCOUNT_NAME}}"
wrangler whoami | python3 check_wrangler_auth.py storage
```

`whoami` 不論帶不帶 `--json`，單獨跑都會印出電子郵件、帳號名稱與 Account ID，不帶 `--json` 的還會印出含家目錄的憑證路徑；Agent 單獨跑，這些就會進對話紀錄。所以一律接到附錄的檢查程式，它只印「相符／不相符」、權限名稱與判定。不想讓帳號名稱留在指令紀錄裡，就把名稱寫進一個檔案、改用 `--account-name-file <檔案>`。`whoami --json` 沒登入時以非 0 結束，檢查程式會判成沒有登入。同一份輸出的 `authType` 要是 `OAuth Token`，`tokenPermissions` 是這個 token 拿到的權限；`authType` 若是 API Token 或 Global API Key，代表環境變數或 `.env` 蓋過了 OAuth，回上一節釐清。不帶 `--json` 的 `whoami` 會印出 `Credentials are stored in:` 一行說明憑證放在哪。要看有哪些 profile 時，由本人在自己的終端機跑 `wrangler auth list`（experimental；會印出每個 profile 綁定資料夾的完整路徑，不要讓 Agent 跑、也不要貼進對話）；用不用 default profile 由檢查程式的 `profile=` 判斷。

若帳號、權限與加密儲存都正確，直接前往 D1 清單驗收。帳號與權限正確、只是憑證還是明文檔時，不要重新登入：依官方文件，第一次開啟 keychain 儲存時 Wrangler 會把既有明文檔加密成 `.enc` 並刪掉明文檔。先請本人在自己的終端機跑 `wrangler auth keyring`（不帶參數只顯示目前設定與存放位置；會印出含家目錄的路徑，Agent 只轉述是否已啟用），取得同意後跑 `wrangler auth keyring enable`，再用 `wrangler whoami | python3 check_wrangler_auth.py storage` 確認變成 `storage=encrypted`（依文件與 `--help`，未實跑）。若需取代現有授權，先說明 `wrangler logout` 會使當前 OAuth token 失效並刪除儲存憑證（keychain 模式連 keychain 項目一起刪），取得明確同意後才登出。

### 2. 確認權限名稱

```bash
wrangler login --scopes-list
```

本次實測可用項目包含：

- `account:read`：讀取 Account 與 membership 資訊。
- `user:read`：讀取使用者基本資訊。
- `d1:write`：查看與變更 D1 Databases。

當前 Wrangler 如果不傳 `--scopes`，預設會要求清單上的全部 scopes，其中包含可查看與修改帳單、付款方式的 `billing:write`，不符合這個安裝檔的限定範圍。Wrangler 會自己加上換新 token 用的 `offline_access`，不必另外列。

### 3. 啟動 OAuth 前檢核（MCP 也照做一次）

下面每一項都成立，才產生短效代碼或授權網址。這是 Agent 自己的檢查，不是要使用者逐條再按一次同意；已取得、範圍也沒變的同意直接沿用。

- 目標帳號與 Account 已確定；環境變數、`.env`、命名 profile 或既有授權的衝突已經釐清。
- Wrangler 已安裝，版本與實際執行來源核對過；需要的下載（含 Windows 的 keychain 元件）在授權前做完，不在等待核准的那幾分鐘才下載。
- 已向使用者列出要求的權限與用途，並講明 `d1:write` 是寫入權限。
- 登入指令把 `CLOUDFLARE_AUTH_USE_KEYRING=true` 套在真正執行登入的那個程序上（見下方指令）。
- 使用者已在平常用的瀏覽器與同一個設定檔登入目標 Dashboard，並回答「已登入，可以開始授權」。自動化瀏覽器、Agent 內建瀏覽器與無痕視窗都不會共用日常瀏覽器的登入狀態，不能拿來代替。
- 跑登入的終端機使用者看得到。Agent 用自己的工具代跑時，工具逾時至少設十分鐘（例如 Claude Code 的 Bash 工具上限是 600000 毫秒），做不到就請使用者在自己的終端機跑。拉長工具逾時不會延長代碼的有效時間；啟動器結束也不等於登入程序結束。
- 沒有另一個還在等待的 OAuth 程序。
- MCP 的 OAuth 憑證由各客戶端自己保存，Agent 證實不了是否加密；啟動 MCP OAuth 前把這點講清楚，使用者接受了才繼續。

### 4. 啟動一個可見的 device flow

macOS、Linux、WSL：

```bash
CLOUDFLARE_AUTH_USE_KEYRING=true wrangler login --device --browser=false --use-keyring --scopes account:read --scopes user:read --scopes d1:write
```

`--use-keyring` 只是記住偏好，keychain 不能用時會退回明文檔、只警告一次；`CLOUDFLARE_AUTH_USE_KEYRING=true` 會讓這一次在 keychain 不可用時直接報錯（官方文件與原始碼一致）。看到 `CLOUDFLARE_AUTH_USE_KEYRING is set but …` 就停下來回報，不要拿掉這個變數重跑。2026-11-30 用同一組旗標再加一個假的 scope 實跑，Wrangler 只指出假的那個無效，代表三個 scope 名稱與旗標寫法都被接受。

Windows PowerShell：

```powershell
$env:CLOUDFLARE_AUTH_USE_KEYRING = "true"
wrangler.cmd login --device --browser=false --use-keyring --scopes account:read --scopes user:read --scopes d1:write
Remove-Item Env:CLOUDFLARE_AUTH_USE_KEYRING
```

Windows 補充：

- 用 `wrangler.cmd`（`npm.cmd`、`npx.cmd` 同理），不先碰 `wrangler.ps1`。`.ps1` 被執行原則擋下是 shell 的問題，不是帳號或 OAuth 失敗；不改 Execution Policy，也不寫臨時 `.ps1` 包裝登入。
- 環境變數只為這次登入設定，結束後用 `Remove-Item` 拿掉，不寫進使用者或系統的永久環境變數。
- Windows 的 keychain 是 Credential Manager，要靠 `@napi-rs/keyring`。Wrangler 只在互動式終端機第一次開啟時自動安裝（約 2 MB，算下載，要先取得同意）；非互動執行（Agent 代跑）會直接報錯並印出手動安裝指令。所以 Windows 這一步由使用者在自己的終端機跑。

操作原則：

1. 終端必須保持開啟，不在背景靜默跑 OAuth。
2. Wrangler 會印出驗證網址與短效代碼。開啟該網址，在 Cloudflare 官方頁面輸入代碼並由使用者核准；代碼是輸入網頁的代碼欄位，不是輸入終端機，也不是貼回聊天。
3. 代碼不貼進聊天或截圖；瀏覽器已預填時只需核對後核准。
4. Wrangler 最多等五分鐘，Cloudflare 給的期限更短就以更短為準（官方文件與原始碼一致）。如果過期，先等原程序確定結束，再由使用者同意重試。
5. 只有原指令回報成功才算 OAuth 完成；使用者說「已核准」還需搭配 CLI 結果。

### 5. 驗收 Wrangler

```bash
wrangler whoami --json | python3 check_wrangler_auth.py whoami --account-name "{{CLOUDFLARE_ACCOUNT_NAME}}"
wrangler whoami | python3 check_wrangler_auth.py storage
wrangler d1 list --json
```

驗收準則：

- `whoami` 顯示的帳號與 Account 符合使用者選定目標；`whoami --json` 的 `authType` 是 `OAuth Token`。
- `tokenPermissions` 除了 `offline_access`，只有 `account:read`、`user:read`、`d1:write`，和同意的範圍一致；多出別的權限就回報差異，不自行重登或撤權。
- 限定 scopes 後，不帶 `--json` 的 `whoami` 會印 `Wrangler is missing some expected Oauth scopes`，列出一長串並建議重跑 `wrangler login`：它是拿全部預設 scopes 來比（原始碼確認），這是預期現象，不照做。
- 不帶 `--json` 的 `whoami` 印出 `Credentials are stored in: Encrypted file (…) with key in macOS Keychain …`（Windows 是 Credential Manager，Linux 是 secret-tool）。報告分開寫兩件事：啟動登入時有沒有帶 `CLOUDFLARE_AUTH_USE_KEYRING=true`，以及最後實際存在哪裡。
- 目前資料夾沒有綁到別的 profile：檢查程式 `storage` 印 `profile=default`，`env` 沒有列出 `CLOUDFLARE_AUTH_PROFILE`。
- `d1 list --json` 呼叫成功。結果是 `[]` 或 0 個資料庫仍為成功。
- 不為了證明 write scope 而建立測試資料庫。
- 檢查程式三項都是結束碼 0：`env`、`whoami`（`auth_type=oauth`、`account=match`、只有三項權限加 `offline_access`）、`storage`（`profile=default`、`storage=encrypted`）。結束碼 2 是有問題、3 是要本人確認、4 是參數錯誤；不要為了讓它通過而改權限或重登。

## 五、Cloudflare API MCP

官方 endpoint 固定使用：

```text
https://mcp.cloudflare.com/mcp
```

這是 Cloudflare API MCP：`search()`、`execute()` 用來找 API 與呼叫 API，另有 `docs()` 查官方文件。不要另外接文件查詢端點 `https://docs.mcp.cloudflare.com/mcp`；上游列過的 Workers Bindings 端點 `https://bindings.mcp.cloudflare.com/mcp` 已不在官方 MCP 頁面（標示 2026-10-27 更新）的清單上，也不要用。`docs()` 查文件成功只代表連上了 server，不代表帳號或 D1 可讀。

### 授權頁面要精確選六項

連線官方 MCP 後，Cloudflare 授權頁面可能預選很多權限。2026-09-15 實測曾顯示 194 / 384；這個計數會變，不可當作驗收條件。

選擇步驟：

1. 確認目標 Account。
2. 選 `Custom`。
3. 按 `Deselect all`。
4. 搜尋 `D1`。
5. 勾選三個 D1 權限：
   - `D1 Metadata Read`（scope ID：`d1.metadata_read`）
   - `D1 Read`（scope ID：`d1.read`）
   - `D1 Write`（scope ID：`d1.write`）
6. 確認必要權限仍在：
   - `User`
   - `Account`
   - `Offline access`
7. 送出前以「六個名稱」為準，不以頁面上的總項目數為準；不得殘留其他 Cloudflare 產品權限。

### Codex adapter（本次已實測）

1. 先確認當前 CLI 支援指令：

```bash
codex --version
codex mcp --help
codex mcp add --help
codex mcp login --help
```

2. 在修改前備份 `{{CODEX_CONFIG}}`。下列 placeholder 必須先換成下載者自己的路徑：

```bash
mkdir -p "{{BACKUP_ROOT}}"
if [ -f "{{CODEX_CONFIG}}" ]; then
  stamp="$(date +%Y%m%d-%H%M%S)"
  cp "{{CODEX_CONFIG}}" "{{BACKUP_ROOT}}/codex-config.toml.bak.$stamp"
fi
```

備份不加 `-p`：讓備份檔的修改時間是備份當下，依修改時間清理舊備份時才不會被當成舊檔刪掉。

3. 先查是否已有同名設定：

```bash
codex mcp get cloudflare-api
```

已有正確 URL 就不重複 `add`。已有錯誤設定時，先展示要改的差異並取得同意。

4. 尚未設定才新增：

```bash
codex mcp add cloudflare-api --url https://mcp.cloudflare.com/mcp
```

`add` 可能當場啟動 OAuth（`--oauth-client-registration` 的說明寫的就是「這次立即登入」），所以第四節〈啟動 OAuth 前檢核〉要在 `add` 之前完成。若已開始，就在同一個程序完成上述六項選權；不同時再跑 `login`。

5. 只在設定已存在但狀態是未登入、而且沒有其他 OAuth 正在等待時，才執行：

```bash
codex mcp login cloudflare-api
```

6. 由使用者在 Cloudflare 頁面選六項權限、登入正確帳號並核准。不轉傳完整 callback URL、`code`、`state` 或 PKCE 參數。`codex mcp login --no-browser` 會要使用者把回呼網址貼回去：只貼回那個終端機的提示，不貼進聊天。

7. 驗收本機設定：

```bash
codex mcp get cloudflare-api
codex mcp list
```

通過條件是 URL 正確、server 為 enabled、Auth 為 OAuth。OAuth 完成不足以推論一定使用 macOS Keychain；只可回報「由當前 Codex 客戶端管理 OAuth」，儲存實作要依當前版本另行查證。

8. 新增 MCP 後，當前對話可能不會動態載入新工具。開新 Codex 對話後驗收，不要把 OAuth 再做一次。

### Claude Code adapter（指令已查證，本帳號未實做 Cloudflare OAuth）

Claude Code 支援 HTTP MCP 與 `login`（先用 `claude mcp --help` 確認當前版本的參數）。只有在使用者選擇 Claude adapter 時才新增：

```bash
claude --version
claude mcp add --help
claude mcp login --help
claude mcp get cloudflare-api
claude mcp add --transport http --scope user cloudflare-api https://mcp.cloudflare.com/mcp
claude mcp login cloudflare-api
claude mcp get cloudflare-api
```

如果 `add` 已啟動 OAuth，同樣不重複跑 `login`。在 Cloudflare 頁面仍選同一組六項權限。Claude 的 OAuth 儲存由 Claude Code 管理；不直接讀憑證檔來驗證。依 `claude mcp --help`，`get` 與 `list` 會實際連線做健康檢查，瀏覽器還沒準備好之前不要拿它們反覆試；`login --no-browser` 要把轉址後的網址貼回終端機提示，同樣不貼進聊天。

### AntiGravity adapter（官方路徑已查證，本帳號未實做 Cloudflare OAuth）

1. 在 AntiGravity 開啟 `Settings` → `Customizations` → `MCP Servers`。
2. 先在 MCP Store 搜尋 Cloudflare；若已有官方項目，核對 endpoint 必須是 `https://mcp.cloudflare.com/mcp`。
3. 若需自訂 server，可以用 AntiGravity CLI 新增（2026-11-30 在暫存 HOME 實跑，寫出的就是下方的 `serverUrl` 欄位；CLI 這一步本身沒有啟動 OAuth，App 重新整理或第一次連線時才會要求授權）：

```bash
agy mcp list
agy mcp add cloudflare-api https://mcp.cloudflare.com/mcp
```

`agy mcp add` 是「新增或更新」，同名項目會被蓋掉，所以先用 `agy mcp list` 看有沒有同名設定；旗標要放在名稱前面。要手動編輯時，用 `Manage MCP Servers` → `View raw config` 在 `{{GEMINI_CONFIG}}/mcp_config.json` 的既有 `mcpServers` 物件中合併下列項目，不覆蓋整份檔案：

```json
{
  "mcpServers": {
    "cloudflare-api": {
      "serverUrl": "https://mcp.cloudflare.com/mcp"
    }
  }
}
```

4. 當前 AntiGravity 官方 schema 的遠端連線欄位是 `serverUrl`，不是舊式 `url` 或 `httpUrl`。
5. 第四節〈啟動 OAuth 前檢核〉都成立後，才按 Refresh、對 `cloudflare-api` 按 Authenticate，完成瀏覽器授權並選六項權限。
6. 官方文件記載 OAuth token 由 AntiGravity 儲存在它的本機 token 檔；不開啟、不複製、不同步該檔到雲端或 Git。

## 六、OAuth 逾時或跳回登入頁的處理

實際安裝遇過兩種相似情況：Wrangler device flow 在核准前逾時，以及 MCP 按 Continue 後先跳到 Cloudflare 登入驗證，導致原本的本機 callback 程序過期。

固定處理順序：

1. 不根據瀏覽器看到「核准」就宣告成功。
2. 回到啟動 OAuth 的原終端，確認程序是成功、失敗、逾時，或仍在等待。
3. 原程序仍在等待時不開第二個。
4. 已結束才用狀態指令檢查：Wrangler 用 `wrangler whoami --json | python3 check_wrangler_auth.py whoami`（不要單獨跑 `whoami`，會印出個資）；Codex 用 `codex mcp list`；Claude 用 `claude mcp get cloudflare-api`。
5. 若顯示未登入，先請使用者在同一個瀏覽器 profile 登入正確的 Cloudflare Dashboard。
6. 重新預告通道、目標帳號、權限與儲存方式，取得一次新的重試同意。
7. 只啟動一個新 flow，重新選六項權限，完成後再用原程序與狀態指令交叉驗證。

不要留下「看似已核准，但本機還是 Not logged in」的半完成狀態。

## 七、開新對話進行 MCP 唯讀驗收

新對話只給這個任務：

```text
請只使用 cloudflare-api MCP，對目標 Cloudflare Account 進行唯讀驗收：
1. 確認目標 Account 相符，回報時不列出 email 或 Account ID。
2. 只列出 D1 資料庫清單與數量。
3. 只允許 GET；不建立、修改、刪除資源，不執行 SQL。
4. 清單為空仍視為連線與唯讀驗收成功。
5. 只有 docs() 查文件成功不算；要用 execute() 對目標 Account 實際列出 D1。
6. 回報實際使用的 HTTP method、完成與未驗證項目。
```

驗收必須與 Wrangler 交叉比對：

| 檢查 | 通過條件 |
| --- | --- |
| Wrangler Account | 與使用者選定 Account 相符 |
| Wrangler D1 | 列表成功；0 個也通過 |
| MCP Account | 與 Wrangler 目標相符 |
| MCP D1 | 列表成功，數量與 Wrangler 相容 |
| 變更行為 | 本次只有 GET，無雲端資源異動 |
| D1 Write | scope 已授予，但寫入行為未驗證 |

2026-09-15 的實測結果是：Wrangler 與 Codex MCP 都對到同一個 Cloudflare Account，D1 均為 0 個、空清單，MCP 全程只使用 GET，沒有重新登入或修改任何資源。這是連線成功的正式通過範例，不是「還沒有驗收」。

## 八、完成證據與交接格式

報告每一項時必須加上證據級別：

1. `已實測`：本次指令、MCP tool 或 HTTP method 有實際結果。
2. `使用者確認`：使用者在瀏覽器完成登入或核准。
3. `官方文件說明`：文件有記載，但本環境尚未實做。
4. `尚未驗證`：沒有實際證據；不能改寫成已完成。

必要時可用下列無敏感資料交接：

```markdown
## Cloudflare + D1 交接

- 目標 Account：已核對，不記錄 email 或 Account ID。
- Wrangler：版本與來源已記錄；OAuth 狀態：已登入／未登入。
- Wrangler scopes：account:read、user:read、d1:write。
- Wrangler D1 驗收：成功／失敗；資料庫數量：<N>。
- MCP client：Codex／Claude／AntiGravity；server：cloudflare-api。
- MCP URL：https://mcp.cloudflare.com/mcp
- MCP 權限：User、Account、Offline access、D1 Metadata Read、D1 Read、D1 Write。
- MCP 狀態：已登入／未登入；是否需開新對話：是／否。
- MCP D1 驗收：成功／失敗；資料庫數量：<N>；HTTP method：GET-only／未知。
- 未執行：D1 建立、SQL、migration、binding、Worker 部署。
- 敏感資料：未寫入交接。
```

## 九、登出、移除與撤銷

這些都會改變現有連線狀態，不屬於安裝驗收的自動收尾。只在使用者明確要求後執行。

```bash
wrangler logout

codex mcp logout cloudflare-api

codex mcp remove cloudflare-api

claude mcp logout cloudflare-api
claude mcp remove --scope user cloudflare-api
```

依序是：`wrangler logout` 使 Wrangler OAuth token 失效，並刪除當前儲存憑證；`codex mcp logout` 只清除 Codex 內的 Cloudflare MCP OAuth；`codex mcp remove` 再移除 Codex 的 server 設定（這不等於先 logout）；最後兩行是 Claude Code 的對應操作。

AntiGravity 從 `Settings` → `Customizations` → `Installed MCP Servers` 移除或清除認證。要從 Cloudflare 伺服器端撤銷第三方應用時，使用當前 Dashboard 的授權管理界面，先核對只會撤銷目標應用，不刪除 Cloudflare Account 或 D1 資源。

## 十、常見問題

| 症狀 | 判斷 | 處理 |
| --- | --- | --- |
| `wrangler` 不存在 | 未安裝或 PATH 未載入 | 確認 Node/npm，取得下載同意後依全域或專案路線安裝 |
| `login` 參數不存在 | 文件與已安裝版本不一致 | 以本機 `wrangler login --help` 為執行依據；需升級時先取得同意 |
| 看到很多預選 MCP 權限 | Cloudflare API MCP 可接觸很多 API | 選 Custom、Deselect all，只留六個目標名稱 |
| 按 Continue 後要重登 Cloudflare | 瀏覽器 session 不在正確 Dashboard | 先完成本人登入；若本機 OAuth 已逾時，等原程序結束後再取得重試同意 |
| 瀏覽器說成功，CLI 說逾時 | callback 沒有在時限內回到原程序 | 以 CLI 為準，查狀態，不直接宣告成功；必要時單次重試 |
| `codex mcp list` 是 `Not logged in` | server 已加入但 OAuth 未完成 | 確認沒有舊 flow、預登入 Dashboard、取得同意後跑一次 `codex mcp login cloudflare-api` |
| 現在對話看不到新 MCP tools | 客戶端沒有動態載入 | 保留無敏感資料交接，開新對話進行唯讀驗收 |
| D1 清單是空的 | 帳號尚無資料庫 | 這仍證明清單 API 可讀；不需建立測試 DB |
| 已授 `D1 Write` 卻沒有寫入證據 | 本 Item 故意不對雲端做變更 | 回報「scope 已授予，write 行為尚未驗證」；不把授權說成寫入實測 |
| `whoami` 印出 `Wrangler is missing some expected Oauth scopes` | 它拿全部預設 scopes 比對，本 Item 故意只要三項 | 預期現象，不重登；只核對三項目標權限都在 |
| `CLOUDFLARE_AUTH_USE_KEYRING is set but …` | keychain 不可用（Linux 缺 secret-tool、Windows 缺 keyring 元件等） | 停下來回報，不拿掉變數改存明文 |
| `whoami --json` 的 `authType` 不是 `OAuth Token` | 環境變數或 `.env` 的 API token／Global API Key 蓋過 OAuth | 回第二節，只看是否存在、不印值，由使用者處理 |
| `npm error code EALLOWSCRIPTS` | 專案內安裝加了 `--allow-scripts` | 改用 `npm approve-scripts` 寫進 `package.json`，再 `npm rebuild` |
| `Unknown argument: device`（`wrangler auth create`） | 命名 profile 指令沒有 device flow | 回第一節的命名 profile 說明，不硬套 `login` 的旗標 |
| Windows 說 `.ps1` 無法載入 | PowerShell 執行原則擋下 npm 的 `.ps1` 包裝 | 改跑 `wrangler.cmd`，不改執行原則 |

## 十一、可直接交給 Agent 的執行提示詞

```text
請使用這份 LazyPack Item 46 協助我完成 Cloudflare + D1 讀寫 OAuth 安裝。

必須實際推進，不只寫教學文。執行前先用當前官方文件與本機 --help 查證參數，再分階段處理：Cloudflare 網站帳號、Wrangler OAuth、目前 Agent 的 Cloudflare API MCP OAuth、新對話唯讀驗收。

本次目標是「可讀寫，但驗收只讀」：
- Wrangler 限定 account:read、user:read、d1:write，使用 device flow 與 OS keychain。
- MCP 授權頁面選 Custom、Deselect all，只留 User、Account、Offline access、D1 Metadata Read、D1 Read、D1 Write 六項。
- 驗收只列出 D1；只允許 GET，不建立或修改資源，不執行 SQL。

先判斷我是首次註冊、沿用授權或重演授權。已有正確授權就沿用，不強制重登。安裝、登出、覆蓋設定、啟動 CLI OAuth 和啟動 MCP OAuth 都要分別先說明影響與權限，但同一範圍已取得的同意不重複詢問。環境變數與 .env 只看是否存在，不印值、不開檔。每次啟動 OAuth 前先過一遍 Item 46〈啟動 OAuth 前檢核〉，等我回答「已登入，可以開始授權」才產生代碼。

我會自己處理 Google 帳號選擇、密碼、MFA、條款與授權核准。不讀取或印出 token、cookie、keychain、OAuth code、Account ID 或完整 callback URL。一次只啟動一個 OAuth flow；逾時時先確認原程序已結束與實際狀態，再取得新的重試同意。授權失敗不改用 API token；whoami 警告缺少其他 scopes 是預期現象，不重登。

最後用「已實測／使用者確認／官方文件說明／尚未驗證」四級證據回報，並明確列出所用 Agent adapter、Wrangler 版本與來源、D1 數量、MCP HTTP method、未執行的寫入與應用 binding。
```

## 十二、本 Item 的驗收清單

- [ ] 上游來源、commit、授權與本版差異已記錄。
- [ ] Wrangler 參數已用當前 `--help` 核對，版本與實際 path 已記錄。
- [ ] 環境只檢查變數名稱是否存在（含 `CLOUDFLARE_AUTH_PROFILE`），`.env` 只看檔名，沒有回顯值或開檔。
- [ ] 每次啟動 OAuth 前，〈啟動 OAuth 前檢核〉逐項成立，使用者回答過「已登入，可以開始授權」。
- [ ] Wrangler 使用 keychain、device flow 與三個限定 scopes。
- [ ] Wrangler `whoami` 與 `d1 list --json` 實際通過，`authType` 是 `OAuth Token`、權限除 `offline_access` 外只有三項，個資不寫入報告。
- [ ] MCP endpoint 為 `https://mcp.cloudflare.com/mcp`。
- [ ] MCP 只核准六項目標權限，其他產品權限為未選。
- [ ] MCP 在新對話以 GET-only 列出 D1，並與 Wrangler 結果相容。
- [ ] 已準確回報「D1 Write scope 已授予，寫入行為未驗證」。
- [ ] 未建立 D1、未執行 SQL/migration、未建立 binding、未部署 Worker。
- [ ] 沒有任何 token、email、Account ID、callback code、實體家目錄或使用者專屬資料被寫入公開檔案。
- [ ] 附錄檢查程式的 `env`、`whoami --account-name`、`storage` 三項結束碼都是 0。

## 附錄：唯讀檢查程式

`check_wrangler_auth.py` 只用 Python 標準函式庫（3.9 以上），只讀它拿到的輸入，不連網、不讀憑證檔，輸出不含 email、帳號名稱、Account ID、token 或檔案路徑，出錯也不印 traceback。三個子指令：`env`（所有 `CLOUDFLARE_`、`CF_`、`WRANGLER_` 開頭的變數有沒有設、`.env` 檔名）、`whoami`（判讀 `wrangler whoami --json`）、`storage`（判讀 `wrangler whoami` 用的是不是 default profile、憑證是不是加密檔）。結束碼：0 通過、1 讀不到輸入、2 有問題、3 要本人確認、4 參數錯誤或內部錯誤。

使用方式：把下面的程式碼存成 `check_wrangler_auth.py`，放在專案資料夾以外的地方（例如自己的工具資料夾），用 `python3 <路徑>/check_wrangler_auth.py <子指令>` 執行；這台電腦的主版本在 `{{SETUP_REPO}}/200_Reference/scripts/cloudflare/check_wrangler_auth.py`，測試在同資料夾的 `tests/`。三個 Agent 都用同一支程式與同樣的指令；Windows 把 `python3` 換成 `python`。Windows PowerShell 5.1 的管線會把非 ASCII 字元換成 `?`（帳號名稱會比對不到），所以在 Windows 用 `cmd /c "wrangler whoami --json | python check_wrangler_auth.py whoami --account-name-file account.txt"`，或改用 PowerShell 7.4 以上（較早的版本管線仍會依主控台字碼頁轉碼）；`--account-name-file` 的檔案要存成 UTF-8（PowerShell 5.1 的 `Set-Content` 與 cmd 的 `echo >` 預設不是 UTF-8，中文帳號會比對不到）。程式本身用 UTF-8 讀入，也讀得懂帶 BOM 的 UTF-16 檔。

<!-- BEGIN EMBEDDED_SCRIPT:check_wrangler_auth.py -->

```python
#!/usr/bin/env python3
"""Read-only checks for the Cloudflare D1 OAuth setup (LazyPack Item 46).

Three checks, each one reads only what it is given and prints a verdict that
never contains an e-mail address, account name, account ID, token or file path:

  env      Which variables Wrangler may read for auth, account, profile or API
           endpoints are set (names only, never values): every CLOUDFLARE_*,
           CF_* and WRANGLER_* variable and the proxy variables Wrangler
           honours, plus the .env files in the project folder (names only; the
           files are never opened). They can override the OAuth login or route
           the token through another host. Variables outside those names are
           not checked.
  whoami   Judge the output of `wrangler whoami --json` (stdin or --file):
           logged in, authType is "OAuth Token", the token holds exactly
           account:read, user:read and d1:write (plus offline_access), and,
           with an account name, whether that account is one of the accounts.
  storage  Judge the plain `wrangler whoami` output (stdin or --file): the
           default profile is in use, and the credentials are an encrypted file
           with the key in the OS key store rather than a plaintext file.

Pipe Wrangler straight into this script: run on their own, both whoami forms
print the e-mail address and account IDs.

Exit codes: 0 passed; 1 the input could not be read; 2 a problem was found;
3 something the user has to confirm; 4 wrong arguments or an internal error.

Examples:
  python3 check_wrangler_auth.py env --dir .
  wrangler whoami --json | python3 check_wrangler_auth.py whoami --account-name "My Account"
  wrangler whoami | python3 check_wrangler_auth.py storage
"""

from __future__ import annotations  # "list[str] | None" hints on Python 3.9

import argparse
import json
import os
import re
import sys
from pathlib import Path

PASSED, UNREADABLE, PROBLEM, CONFIRM, USAGE = 0, 1, 2, 3, 4

# Named so a reader can see what is checked; any other CLOUDFLARE_*, CF_* or
# WRANGLER_* variable that is set is reported too (Wrangler keeps adding them,
# and the CF_* names are still read as deprecated aliases).
KNOWN_VARIABLES = (
    "CLOUDFLARE_API_TOKEN", "CLOUDFLARE_API_KEY", "CLOUDFLARE_EMAIL", "CLOUDFLARE_ACCOUNT_ID",
    "CLOUDFLARE_AUTH_PROFILE", "CLOUDFLARE_AUTH_USE_KEYRING", "CLOUDFLARE_API_BASE_URL",
    "CLOUDFLARE_API_HEADERS", "CLOUDFLARE_COMPLIANCE_REGION", "WRANGLER_AUTH_DOMAIN",
    "WRANGLER_AUTH_URL", "WRANGLER_TOKEN_URL", "WRANGLER_CLIENT_ID", "WRANGLER_API_ENVIRONMENT",
    "WRANGLER_CF_AUTHORIZATION_TOKEN", "CF_API_TOKEN", "CF_API_KEY", "CF_EMAIL", "CF_ACCOUNT_ID",
    "CF_API_BASE_URL",
)
WATCHED_PREFIXES = ("CLOUDFLARE_", "CF_", "WRANGLER_")
# Wrangler sends its API requests, token included, through these when set.
PROXY_VARIABLES = ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy")
# Output and logging switches that cannot change who is logged in or where requests go.
HARMLESS_VARIABLES = frozenset({
    "WRANGLER_HIDE_BANNER", "WRANGLER_SEND_METRICS", "WRANGLER_LOG", "WRANGLER_LOG_PATH",
    "WRANGLER_LOG_SANITIZE", "WRANGLER_OUTPUT_FILE_DIRECTORY", "WRANGLER_OUTPUT_FILE_PATH",
})
# Set by Cloudflare Pages builds and by Cloud Foundry; they share the CF_ prefix only.
HARMLESS_PREFIXES = ("CF_PAGES", "CF_INSTANCE_")
REQUIRED_SCOPES = frozenset({"account:read", "user:read", "d1:write"})
ALLOWED_EXTRA_SCOPES = frozenset({"offline_access"})
SCOPE_SHAPE = re.compile(r"[a-z0-9_.-]+(?::[a-z0-9_.-]+)?")
OAUTH_AUTH_TYPE = "OAuth Token"
STORAGE_MARKER = "credentials are stored in:"
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
KEY_STORES = (("macos keychain", "macOS Keychain"), ("windows credential manager", "Windows Credential Manager"),
              ("secret-tool", "Linux secret-tool"), ("os keyring", "OS keyring"))
TOKEN_FROM_ENV = ("the api token is read from", "global api key")


def _say(out, line: str) -> None:
    out.write(line + "\n")


def check_env(folder: Path, environ, out) -> int:
    """Report watched variables by name and the names of .env files in folder."""
    flagged = []
    for name in KNOWN_VARIABLES:
        present = name in environ
        _say(out, f"{name}={'set' if present else 'unset'}")
        if present:
            flagged.append(name)
    for name in sorted(environ):
        if name in KNOWN_VARIABLES or not name.upper().startswith(WATCHED_PREFIXES):
            continue
        if name.upper() in HARMLESS_VARIABLES or name.upper().startswith(HARMLESS_PREFIXES):
            _say(out, f"{name}=set (not auth-related, ignored)")
            continue
        _say(out, f"{name}=set (other)")
        flagged.append(name)
    for name in PROXY_VARIABLES:
        if name in environ:
            _say(out, f"{name}=set (proxy: requests and the token pass through it)")
            flagged.append(name)
    try:
        # macOS and Windows file names ignore case, so Wrangler also reads ".ENV".
        dotenv = sorted(p.name for p in folder.iterdir() if p.name.lower().startswith(".env"))
    except OSError as error:
        _say(out, f"summary=UNREADABLE 讀不到資料夾（{type(error).__name__}）")
        return UNREADABLE
    for name in dotenv:
        _say(out, f"dotenv_file={name}")
    if not dotenv:
        _say(out, "dotenv_file=none")
    if flagged or dotenv:
        _say(out, "summary=CONFIRM 有變數已設定或資料夾裡有 .env：請本人確認它們指向選定的帳號與官方端點"
                  "（不要開檔、不要印出值）；沒釐清前，whoami 與 D1 結果不能代表 default OAuth")
        return CONFIRM
    _say(out, "summary=PASS 除了不影響認證的輸出開關，沒有設定 CLOUDFLARE_、CF_、WRANGLER_ 開頭的變數或代理伺服器，"
              "資料夾沒有 .env（其他名稱的變數未檢查）")
    return PASSED


def check_whoami(text: str, account_name: str | None, out) -> int:
    """Judge `wrangler whoami --json`; prints scope names but no personal data."""
    try:
        data = json.loads(text)
    except ValueError:
        _say(out, "summary=UNREADABLE 不是 JSON；請用 `wrangler whoami --json` 的輸出")
        return UNREADABLE
    if not isinstance(data, dict):
        _say(out, "summary=UNREADABLE JSON 最外層不是物件")
        return UNREADABLE
    if data.get("loggedIn") is not True:
        _say(out, "logged_in=no")
        _say(out, "summary=PROBLEM 沒有登入；照〈Wrangler OAuth 讀寫授權〉登入，不要改用 API token")
        return PROBLEM
    _say(out, "logged_in=yes")
    problems = []
    auth_type = data.get("authType")
    if auth_type == OAUTH_AUTH_TYPE:
        _say(out, "auth_type=oauth")
    else:
        _say(out, f"auth_type={'missing' if auth_type is None else 'other'}")
        problems.append("authType 不是 OAuth Token：環境變數或 .env 蓋過了 OAuth，先跑 env 檢查釐清")
    raw_scopes = data.get("tokenPermissions")
    if not isinstance(raw_scopes, list):
        _say(out, "scopes=missing")
        problems.append("輸出沒有 tokenPermissions 清單，無法核對權限範圍")
    else:
        # Wrangler prints plain scope strings; anything else is not something to trust or echo.
        scopes = {s.strip() for s in raw_scopes if isinstance(s, str) and SCOPE_SHAPE.fullmatch(s.strip())}
        odd = len(raw_scopes) - sum(1 for s in raw_scopes if isinstance(s, str) and SCOPE_SHAPE.fullmatch(s.strip()))
        _say(out, "scopes=" + ",".join(sorted(scopes)))
        if odd:
            _say(out, f"scopes_unrecognized={odd}")
            problems.append(f"有 {odd} 項權限不是一般的權限名稱，無法確認範圍")
        missing = sorted(REQUIRED_SCOPES - scopes)
        extra = sorted(scopes - REQUIRED_SCOPES - ALLOWED_EXTRA_SCOPES)
        if missing:
            problems.append("缺少權限：" + "、".join(missing))
        if extra:
            problems.append("多出權限：" + "、".join(extra) + "（回報差異，不自行重登或撤權）")
    accounts = data.get("accounts")
    accounts = accounts if isinstance(accounts, list) else []
    _say(out, f"accounts={len(accounts)}")
    if not accounts:
        problems.append("這個登入看不到任何帳號")
    if account_name is None:
        _say(out, "account=not-checked")
    else:
        wanted = account_name.strip().casefold()
        names = [a.get("name") for a in accounts if isinstance(a, dict)]
        matched = bool(wanted) and any(isinstance(n, str) and n.strip().casefold() == wanted for n in names)
        _say(out, f"account={'match' if matched else 'mismatch'}")
        if not matched:
            problems.append("選定的帳號不在這個登入可用的帳號裡")
    if problems:
        for problem in problems:
            _say(out, f"problem={problem}")
        _say(out, "summary=PROBLEM")
        return PROBLEM
    _say(out, "summary=PASS 已用 OAuth 登入，權限只有 account:read、user:read、d1:write（與 offline_access）")
    return PASSED


def _stored_file(where: str) -> str:
    """File name inside 'Encrypted file (<path>) with key in …', or of the plaintext path.

    The path may hold spaces or brackets (a Windows user folder such as
    "Wang (Work)"), so the encrypted form is cut at " with key in ", and a
    plaintext line is the whole path.
    """
    match = re.match(r"encrypted file \((.*)\) with key in ", where)
    path = match.group(1) if match else where
    return re.split(r"[\\/]", path.strip())[-1]


def check_storage(text: str, out) -> int:
    """Judge the profile and credential store that plain `wrangler whoami` reports."""
    plain = ANSI.sub("", text)
    lowered_text = plain.lower()
    if "missing some expected oauth scopes" in lowered_text:
        _say(out, "note=限定權限後出現 missing some expected Oauth scopes 是預期現象，不要照提示重新登入")
    if any(marker in lowered_text for marker in TOKEN_FROM_ENV):
        _say(out, "summary=PROBLEM 用的是 API token 或 Global API Key，不是 OAuth：先跑 env 檢查釐清")
        return PROBLEM
    line = next((ln for ln in plain.splitlines() if STORAGE_MARKER in ln.lower()), None)
    if line is None:
        _say(out, "summary=UNREADABLE 輸出沒有「Credentials are stored in:」：可能沒登入，或不是不帶 --json 的 whoami 輸出")
        return UNREADABLE
    where = line.lower().split(STORAGE_MARKER, 1)[1].strip()
    problems = []
    file_name = _stored_file(where)
    account_field = re.search(r"account=([^,)\s]+)", where)
    non_default = ("active profile:" in lowered_text
                   or file_name not in ("default.enc", "default.toml")
                   or (account_field is not None and account_field.group(1) != "default"))
    _say(out, f"profile={'non-default' if non_default else 'default'}")
    if non_default:
        problems.append("用的不是 default profile（`CLOUDFLARE_AUTH_PROFILE`、目錄綁定或 API 環境切換）；"
                        "先釐清，必要時在專案外的資料夾重跑")
    if where.startswith("encrypted file") and " with key in " in where:
        key_store = next((label for needle, label in KEY_STORES if needle in where), "other")
        _say(out, "storage=encrypted")
        _say(out, f"key_store={key_store}")
    else:
        _say(out, "storage=plaintext")
        problems.append("憑證還是明文檔：先跑 `wrangler auth keyring` 說明現況，取得同意後才 "
                        "`wrangler auth keyring enable`，不要重新登入")
    if problems:
        for problem in problems:
            _say(out, f"problem={problem}")
        _say(out, "summary=PROBLEM")
        return PROBLEM
    _say(out, "summary=PASS default profile，憑證是加密檔，金鑰放在系統的金鑰儲存")
    return PASSED


def _decode(raw: bytes) -> str:
    """UTF-8 (with or without BOM) or UTF-16 with a BOM, whatever the console code page is."""
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16", "replace")
    return raw.decode("utf-8-sig", "replace")


def _read_input(path: str | None) -> str | None:
    try:
        raw = Path(path).read_bytes() if path else sys.stdin.buffer.read()
    except OSError:
        return None
    return _decode(raw)


class _Parser(argparse.ArgumentParser):
    def error(self, message):  # argparse would exit 2, which means "problem found" here
        self.print_usage(sys.stderr)
        sys.stderr.write(f"參數錯誤：{message}\n")
        raise SystemExit(USAGE)


def _run(argv, out, environ) -> int:
    cli = _Parser(description=(__doc__ or "").split("\n\n", 1)[0],
                  epilog="結束碼：0 通過；1 讀不到輸入；2 有問題；3 要本人確認；4 參數錯誤或內部錯誤",
                  formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = cli.add_subparsers(dest="check", parser_class=_Parser)
    env_cli = sub.add_parser("env", help="列出 CLOUDFLARE_、CF_、WRANGLER_ 開頭的變數有沒有設定，以及 .env 檔名（不讀值、不開檔）")
    env_cli.add_argument("--dir", default=".", help="要看 .env 的專案資料夾（預設目前資料夾）")
    who_cli = sub.add_parser("whoami", help="判讀 `wrangler whoami --json`（從 stdin 或 --file）")
    account_args = who_cli.add_mutually_exclusive_group()
    account_args.add_argument("--account-name", help="選定的 Cloudflare 帳號名稱（不分大小寫）；只回報相符或不相符")
    account_args.add_argument("--account-name-file",
                              help="改從這個 UTF-8 檔案的第一行讀帳號名稱，名稱就不會留在指令紀錄裡")
    who_cli.add_argument("--file", help="改從檔案讀（UTF-8 或帶 BOM 的 UTF-16）")
    store_cli = sub.add_parser("storage", help="判讀不帶 --json 的 `wrangler whoami` 的 profile 與憑證存放位置")
    store_cli.add_argument("--file", help="改從檔案讀（UTF-8 或帶 BOM 的 UTF-16）")
    args = cli.parse_args(argv)
    if args.check is None:
        cli.error("要指定 env、whoami 或 storage")
    if args.check == "env":
        return check_env(Path(args.dir), os.environ if environ is None else environ, out)
    text = _read_input(args.file)
    if text is None or not text.strip():
        _say(out, "summary=UNREADABLE 沒有讀到輸入")
        return UNREADABLE
    if args.check == "whoami":
        account = args.account_name
        if args.account_name_file:
            try:
                lines = _decode(Path(args.account_name_file).read_bytes()).splitlines()
            except OSError:
                lines = []
            if not lines or not lines[0].strip():
                _say(out, "summary=UNREADABLE 讀不到帳號名稱檔")
                return UNREADABLE
            account = lines[0]
        return check_whoami(text, account, out)
    return check_storage(text, out)


def main(argv: list | None = None, out=None, environ=None) -> int:
    if out is None:
        reconfigure = getattr(sys.stdout, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")  # a cp1252 console cannot print the verdicts
            except (ValueError, OSError):
                pass
        out = sys.stdout
    try:
        return _run(argv, out, environ)
    except SystemExit:
        raise
    except Exception as error:  # never let a traceback print local paths
        _say(out, f"summary=ERROR 內部錯誤（{type(error).__name__}）")
        return USAGE


if __name__ == "__main__":
    raise SystemExit(main())
```

<!-- END EMBEDDED_SCRIPT:check_wrangler_auth.py -->
