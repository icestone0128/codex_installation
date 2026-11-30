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

只檢查下列環境變數有沒有設定，不可印出值。清單涵蓋認證、Account、profile、儲存方式與 OAuth／API 端點覆寫（依目前版本的原始碼與官方文件整理）；清單外的變數在報告寫「未檢查」，不要寫成「沒有任何覆寫」。

macOS、Linux、WSL：

```bash
for name in CLOUDFLARE_API_TOKEN CLOUDFLARE_API_KEY CLOUDFLARE_EMAIL CLOUDFLARE_ACCOUNT_ID CLOUDFLARE_AUTH_PROFILE CLOUDFLARE_AUTH_USE_KEYRING CLOUDFLARE_API_BASE_URL WRANGLER_AUTH_DOMAIN; do
  if printenv "$name" >/dev/null; then
    printf '%s=set\n' "$name"
  else
    printf '%s=unset\n' "$name"
  fi
done
# 只列檔名、不開檔：Wrangler 也會從專案資料夾的 .env 讀這些變數
find . -maxdepth 1 -name '.env*' -print
```

Windows PowerShell：

```powershell
$names = @(
  "CLOUDFLARE_API_TOKEN",
  "CLOUDFLARE_API_KEY",
  "CLOUDFLARE_EMAIL",
  "CLOUDFLARE_ACCOUNT_ID",
  "CLOUDFLARE_AUTH_PROFILE",
  "CLOUDFLARE_AUTH_USE_KEYRING",
  "CLOUDFLARE_API_BASE_URL",
  "WRANGLER_AUTH_DOMAIN"
)
$names | ForEach-Object {
  $value = [Environment]::GetEnvironmentVariable($_)
  if ($null -eq $value) { "$_=unset" } else { "$_=set" }
}
Get-ChildItem -Force -Name -Filter '.env*'
```

任何一項是 `set`，或資料夾裡有 `.env` 檔，先釐清它是否指向目標帳號：不開檔、不回顯值，請使用者自己確認。依官方文件，`CLOUDFLARE_API_TOKEN` 與 `CLOUDFLARE_API_KEY`／`CLOUDFLARE_EMAIL` 優先於 `wrangler login` 存下的 OAuth；`CLOUDFLARE_AUTH_PROFILE` 會切到命名 profile；`.env` 是官方建議設定這些變數的地方之一。這些沒釐清前，後面的 `whoami` 與 D1 結果都不能代表 default OAuth。本文舊版列的 `WRANGLER_PROFILE` 在目前版本不存在，不要拿它判斷。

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

### 與 Cloudflare 官方新 CLI `cf` 的關係（2026-10-24 補充）

Cloudflare 另外推出了給 AI Agent 用的官方 CLI `cf`（open beta，之後會接手 Wrangler）。本 Item 的 D1 專案與既有授權**繼續用 Wrangler**，不需要改裝：

- 專案裡已有 `wrangler.toml`／`wrangler.json`／`wrangler.jsonc` 時，不要讓 Agent 直接跑 `cf deploy`。`cf` 只在有人回答提示時才轉換這類專案；Agent 的執行沒有互動，不會轉換，部署結果可能和 Wrangler 設定描述的不一樣。要改用 `cf`，先取得同意、在分支上跑 `cf migrate` 並檢查差異。
- 新的靜態網站或小型 Workers 專案要用 `cf` 時，照 Item 12 內嵌的 `tool-integration-workflow` 路線清單〈Cloudflare through `cf`〉：先比對 Node 版本（不符時 npm 只會警告、不會擋）、由本人 `cf auth login` 登入並用 `cf auth whoami` 確認；Agent 部署一律加 `--no-provision`。`cf deploy --dry-run` 不連帳號，只能預覽本機建置，看不到帳號上會建立或改變什麼；需要確認遠端狀態的部署，由本人在自己的終端機執行。

## 四、Wrangler OAuth 讀寫授權

### 1. 先檢查既有授權

```bash
wrangler whoami --json
wrangler whoami
wrangler auth list
```

`whoami --json` 沒登入時以非 0 結束；它可能包含電子郵件與 Account ID，只在本機確認是否符合 `{{CLOUDFLARE_ACCOUNT_NAME}}`，報告只寫「相符」或「不相符」，不抄錄個資與 ID。同一份輸出的 `authType` 要是 `OAuth Token`，`tokenPermissions` 是這個 token 拿到的權限；`authType` 若是 API Token 或 Global API Key，代表環境變數或 `.env` 蓋過了 OAuth，回上一節釐清。不帶 `--json` 的 `whoami` 會印出 `Credentials are stored in:` 一行說明憑證放在哪。`auth list` 是 experimental，只列 profiles；不存在就跳過，不因此破壞現有授權。

若帳號、權限與加密儲存都正確，直接前往 D1 清單驗收。帳號與權限正確、只是憑證還是明文檔時，不要重新登入：依官方文件，第一次開啟 keychain 儲存時 Wrangler 會把既有明文檔加密成 `.enc` 並刪掉明文檔。先用 `wrangler auth keyring`（不帶參數只顯示目前設定與存放位置）說明現況，取得同意後跑 `wrangler auth keyring enable`，再用 `wrangler whoami` 看儲存那一行（依文件與 `--help`，未實跑）。若需取代現有授權，先說明 `wrangler logout` 會使當前 OAuth token 失效並刪除儲存憑證（keychain 模式連 keychain 項目一起刪），取得明確同意後才登出。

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
wrangler whoami --json
wrangler whoami
wrangler d1 list --json
```

驗收準則：

- `whoami` 顯示的帳號與 Account 符合使用者選定目標；`whoami --json` 的 `authType` 是 `OAuth Token`。
- `tokenPermissions` 除了 `offline_access`，只有 `account:read`、`user:read`、`d1:write`，和同意的範圍一致；多出別的權限就回報差異，不自行重登或撤權。
- 限定 scopes 後，不帶 `--json` 的 `whoami` 會印 `Wrangler is missing some expected Oauth scopes`，列出一長串並建議重跑 `wrangler login`：它是拿全部預設 scopes 來比（原始碼確認），這是預期現象，不照做。
- 不帶 `--json` 的 `whoami` 印出 `Credentials are stored in: Encrypted file (…) with key in macOS Keychain …`（Windows 是 Credential Manager，Linux 是 secret-tool）。報告分開寫兩件事：啟動登入時有沒有帶 `CLOUDFLARE_AUTH_USE_KEYRING=true`，以及最後實際存在哪裡。
- 目前資料夾沒有綁到別的 profile（登入時沒有出現 profile 警告，`CLOUDFLARE_AUTH_PROFILE` 是 unset）。
- `d1 list --json` 呼叫成功。結果是 `[]` 或 0 個資料庫仍為成功。
- 不為了證明 write scope 而建立測試資料庫。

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
4. 已結束才用狀態指令檢查：Wrangler 用 `wrangler whoami --json`；Codex 用 `codex mcp list`；Claude 用 `claude mcp get cloudflare-api`。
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
# 使 Wrangler OAuth token 失效，並刪除當前儲存憑證
wrangler logout

# 只清除 Codex 內的 Cloudflare MCP OAuth
codex mcp logout cloudflare-api

# 再移除 Codex 的 server 設定；這不等於先 logout
codex mcp remove cloudflare-api

# Claude Code 對應操作
claude mcp logout cloudflare-api
claude mcp remove --scope user cloudflare-api
```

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
