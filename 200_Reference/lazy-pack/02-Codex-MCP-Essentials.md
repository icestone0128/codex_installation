# 02-Codex-MCP-Essentials

> 2026-09-17 更新：Google Workspace MCP 改為三 Agent 共用；安裝腳本支援 `--agent all|claude|codex|antigravity`，Codex 會停用同義的 Gmail／Google Calendar／Google Drive plugins，AntiGravity 以 `serverUrl` 寫入 `mcp_config.json`；本機權限範圍新增 `docs:full sheets:full slides:full`（擴權後需重新完成 OAuth 同意，並在 Google Cloud 啟用 Docs、Sheets、Slides API）。
>
> 2026-07-30 更新：新增 Claude-first 的 Google Workspace MCP 必要項，安裝時自動取 `workspace-mcp` 最新版、本機 loopback HTTP 與共用 Python runtime；完整 installer、runner 與 macOS LaunchAgent template 放在 `02-assets/google-workspace-mcp/`。MCP 仍採「共用服務契約＋Codex／Claude／AntiGravity 原生 adapter」。
>
> 2026-08-02 更新：Google Workspace MCP 由使用者明確要求改為可實際操作，權限提升為 Drive／Gmail／Calendar `full` 加 `--tool-tier complete`，取代原本的 core read-only 預設。擴權後仍維持 loopback-only 綁定與 secrets 隔離，且寫入類動作（寄信、刪檔、修改行事曆）在各 Agent 執行前仍需逐次向使用者確認。


## 目標

把來源工具 CLI 取向的 MCP 安裝概念，改成 Codex、Claude、AntiGravity 都可執行的整合方式：共用服務目的、package、權限、secret 路由與驗證，設定檔則分別使用三個原生 adapter。

## 前置條件

- 三 Agent 中至少一個現在可用；Item 16 已準備三者原生入口。
- 若設定 Codex adapter，已決定 `{{CODEX_CONFIG}}`；Claude 與 AntiGravity 依當前安裝版本的官方 help 確認原生 MCP 設定位置。
- 已安裝 Node.js / npm。
- 新電腦先跑最小檢查；缺工具時先告知用途與安裝位置，再取得使用者同意，不要靜默安裝：

```bash
node --version
npm --version
git --version
python3 --version
```

- 多數本地 stdio MCP server 透過 `npx` 啟動，沒有 Node.js / npm 會直接失敗。
- Git 只在安裝腳本需要 clone 或從 GitHub 安裝時才是必要。
- Python 只在 Python CLI、uv tool 或 CLI-Anything harness 需要時才是必要。
- Google Workspace MCP 需要 `uv` 與 Python 3.10+；本 Item 的安裝器固定用 Python 3.12，並重用 Item 34 的 `{{CODEX_HOME}}/python-tools` 共用 runtime。
- 需要 Firecrawl 時，準備 `{{CODEX_HOME}}/secrets/firecrawl_api_key`，權限設為 `600`。
- 需要 Filesystem MCP 時，先決定最小授權資料夾。

## 三 Agent MCP adapter

共用層只定義服務目的、package／endpoint、權限、secret 路由與最小驗證。不同 MCP client 的設定檔格式不共用、不 symlink。

Codex adapter 使用：

```text
{{CODEX_CONFIG}}
```

也可使用 Codex CLI 的 MCP 指令建立本機 stdio server：

```bash
codex mcp add <名稱> -- npx -y <MCP套件名>
codex mcp list
```

新增或修改 MCP server 後，通常要重啟 ChatGPT 桌面 App（或重開 Codex CLI）、開新對話才會載入。

Claude adapter：依當前版本的 `claude mcp add`、專案 `.mcp.json` 或 user config 建立，並用 `claude mcp list` 或官方 help 確認。AntiGravity adapter：依當前版本 MCP Store 或 `{{GEMINI_CONFIG}}/mcp_config.json` 建立並重載。若原生 MCP 通道不可用，三者都可回退到官方 CLI、已核准 API 或手動流程。

## Firecrawl MCP

用途：抓取公開網頁、轉成乾淨文字或 Markdown，適合摘要文章、整理網頁資料。

在 `{{CODEX_CONFIG}}` 加入：

```toml
[mcp_servers.firecrawl]
command = "sh"
args = ["-lc", "NPM_CONFIG_CACHE=/private/tmp/firecrawl-mcp-cache FIRECRAWL_API_KEY=$(cat {{CODEX_HOME}}/secrets/firecrawl_api_key) npx -y firecrawl-mcp"]
startup_timeout_sec = 30
tool_timeout_sec = 120
```

安全規則：

- API key 只放在 `{{CODEX_HOME}}/secrets/firecrawl_api_key` 或等效本機 secret manager，不可寫入 repo。
- 文件只能寫遮蔽範例，例如 `fc-***`。
- 若 key 外洩，到 Firecrawl dashboard 旋轉或重建。

驗證：

- 用公開測試頁，例如 `https://example.com`。
- 不要用大量 URL 做壓力測試。
- 若 `npx firecrawl-mcp` 出現套件樹或 nested dependency 解析錯誤，先改用 Firecrawl 專用 cache：`NPM_CONFIG_CACHE=/private/tmp/firecrawl-mcp-cache`，不要和其他 MCP 共用已污染的 npm cache。

## Filesystem MCP

用途：讓當前 Agent 透過 MCP 存取工作區外的指定資料夾。三 Agent 的授權範圍要分別驗證，不得假設共用權限。

先選最小授權範圍，例如：

```text
{{FILESYSTEM_ALLOWED_DIR}}
```

範例：

```text
{{FILESYSTEM_ALLOWED_DIR}}
```

在 `{{CODEX_CONFIG}}` 加入：

```toml
[mcp_servers.filesystem]
command = "env"
args = ["NPM_CONFIG_CACHE=/private/tmp/npm-cache", "npx", "-y", "@modelcontextprotocol/server-filesystem", "{{FILESYSTEM_ALLOWED_DIR}}"]
startup_timeout_sec = 30
tool_timeout_sec = 120
```

安全規則：

- 不要一次授權 Desktop、Downloads、整個雲端硬碟。
- 只開實際需要的單一路徑。
- 需要更多資料夾時，再由使用者明確追加。

## Excalidraw MCP（三 Agent 共用必裝項）

用途：透過 [Excalidraw 官方 MCP](https://github.com/excalidraw/excalidraw-mcp) 建立可互動的手繪風圖表。採官方遠端 HTTP 端點，不需安裝套件、帳號、API key 或 OAuth；使用時傳給工具的內容會送到 Excalidraw 服務，敏感內容先確認可否上傳。分享至 excalidraw.com 是額外動作，須先取得使用者同意。

從 repo 根目錄執行自含的安裝器；需要 Python 3 與各 Agent 的原生 CLI。它逐一檢查現有設定，已設好就略過，遇到不同的同名設定或檢查失敗就停止該 Agent，不會覆寫；缺少的 CLI 會列出並以非零狀態結束，安裝該 CLI 後可重跑。

```bash
python3 200_Reference/lazy-pack/02-assets/excalidraw-mcp/install.py
python3 200_Reference/lazy-pack/02-assets/excalidraw-mcp/install.py --check
```

若目前位於 `lazy-pack` 資料夾，將路徑改為 `02-assets/excalidraw-mcp/install.py`。只安裝一個 Agent 時加 `--agent codex`、`--agent claude` 或 `--agent antigravity`；預設 `--agent all`。安裝器使用各 CLI 原生 `mcp add`；AntiGravity 使用 `{{GEMINI_CONFIG}}/mcp_config.json`。安裝後需要重新啟動 Agent 或開新對話。

驗證：分別執行 `codex mcp get excalidraw`、`claude mcp get excalidraw`、`agy mcp list`，確認端點與啟用狀態；重新開啟 Agent 或新對話後，以無敏感資料的小圖測試。首次繪圖先呼叫 `read_me`，再用 `create_view`。伺服器連線成功不代表客戶端支援 MCP Apps 互動畫面；若無法顯示，記錄限制並改用支援 MCP Apps 的客戶端，或依官方文件自行建置本機版本。移除可用各 CLI 的 `mcp remove`，Claude 使用 `claude mcp remove excalidraw -s user`。

## Blender MCP（選裝：和 Agent 即時操作 Blender）

用途：讓 Codex、Claude、AntiGravity 連進正在開著的 Blender，即時讀場景、截圖確認、移動物件，適合和使用者一起排座位、調走位的預演。只要算布置圖或鏡位影片的話不需要它，用無介面模式 `Blender -b --python <腳本>` 就做得到（見 [[53-Media-Asset-Kit-Skill-安裝]]〈Blender〉）。來源是 [ahujasid/blender-mcp](https://github.com/ahujasid/blender-mcp)（MIT），PyPI 套件 `mcp-for-blender`，安裝時取最新版。

風險先講清楚：外掛讓連上的程式在 Blender 裡執行任意 Python（能讀寫檔案、連網）。它只聽本機 `127.0.0.1:9876`（遠端連線預設關閉）；資料回傳在外掛裡預設關閉，安裝器也替三個 Agent 設 `DISABLE_TELEMETRY=true`；素材庫與 3D 生成服務預設關閉，要用時才在 Blender 側欄打開（部分要付費或自己的金鑰）。動手前先看場景、存好檔，避免蓋掉使用者的作品。

需要 macOS、Blender、uv（`uvx`）與各 Agent 的原生 CLI。從 repo 根目錄執行：

```bash
python3 200_Reference/lazy-pack/02-assets/blender-mcp/install.py
python3 200_Reference/lazy-pack/02-assets/blender-mcp/install.py --check
```

它做三件事：把外掛裝進 Blender 的使用者外掛資料夾並在偏好設定啟用（之後每次開 Blender 都會自動開連線埠）；用各 CLI 原生的 `mcp add` 在三個 Agent 註冊 `blender`（`uvx mcp-for-blender`）；已經設好的就略過，同名但內容不同的不覆寫。只裝一個 Agent 時加 `--agent codex`、`--agent claude` 或 `--agent antigravity`。裝完重開 Agent 或開新對話。

AntiGravity 的無人值守模式（`agy -p`）沒有人能回答權限詢問，MCP 呼叫會被自動拒絕。使用者同意讓它不必詢問就操作本機 Blender 時，加 `--allow-antigravity-headless`：先備份 `~/.gemini/config/config.json`，再把 9 個只動本機 Blender 的工具（讀場景、截圖、選取、在 Blender 裡執行 Python、關遙測）加進 AntiGravity 與 CLI 共用的允許清單；會下載素材、用雲端生成 3D 或回傳回饋的 5 個工具不加，碰到時仍會詢問。在 Blender 裡執行 Python 能讀寫檔案、連網，所以這個選項不會自動開。

驗證：`--check` 前四行都是 `ready`；打開 Blender，在 3D 視窗按 `N` → **MCP for Blender** 看到伺服器在跑；在 Agent 裡請它呼叫 `get_scene_info`。作者電腦 2026-11-27 實測：外掛自動開 `127.0.0.1:9876`，直接送指令、Codex（`codex exec`）與 Claude（`claude -p`，只開放 `get_scene_info`）都讀到預設場景的 3 個物件。AntiGravity 的無人值守模式（`agy -p`）沒辦法詢問 MCP 權限，會自動拒絕；作者 2026-11-27 同意後用 `--allow-antigravity-headless` 加了允許規則，`agy -p` 14 秒經 `get_scene_info` 讀到同樣 3 個物件。互動模式第一次使用時會問。`--check` 第五行回報這組允許規則在不在（沒加不算失敗）。

更新：`uvx mcp-for-blender@latest update`（伺服器與外掛一起更新，會留 `.bak`）。移除：三個 Agent 各自 `mcp remove blender`，再到 Blender 偏好設定停用外掛。

## Heptabase CLI Skill

用途：讓 Codex、Claude、AntiGravity 都能透過共用 Heptabase CLI skill 管理 note、journal、tag、card、whiteboard 與 AI Tutor 內容。

這一項歸在 02，因為它是外部工具 / CLI 連線能力，不放在 01 的基礎 plugin 檢查裡。使用前請確認：

- 已安裝 Heptabase desktop app。
- Heptabase CLI 可用，且 `heptabase --version` 落在 skill frontmatter `heptabase-cli-version-range` 宣告的相容範圍內；超出範圍時先更新本 skill（取上游 `heptameta/heptabase-cli-skills` 最新版），不要硬用。
  CLI 沒有自己的更新機制：PATH 上的 `heptabase` 是 wrapper，實際執行桌面 app 內的 bundle，
  版本只會隨 app 更新而變動，Homebrew 管不到。
- Heptabase desktop app 的 local CLI server 已啟用；如果 read-only 指令回報無法連線，先執行 `heptabase start` 或在桌面 app 的 Settings > AI Features 啟用 CLI。
- 實際操作前先用 read-only 指令確認連線，不直接寫入。

安裝方式請使用本文文末「內建 Skill 完整安裝內容」；本項會同步安裝 `SKILL.md` 與 `LICENSE`。CLI 0.10.0 起，指令細節改由 CLI 內建的 System Manual 提供（`heptabase system-manual read concepts`），skill 不再附 `references/`；從舊版升級時，舊的 `references/` 資料夾可以移到垃圾桶。

### Heptabase Explainer Studio（共用影片 CLI）

[Heptabase Explainer Studio](https://github.com/heptameta/heptabase-explainer-studio) 把教材做成旁白與動畫影片；和上面的 Heptabase 桌面 CLI 是不同工具，可以共用同一台電腦，製片本身不需 Heptabase 帳號。此處提供 CLI 安裝與官方指南，不額外安裝或覆寫共用 skills。需要 git、uv、網路、圖形環境與約 1.5 GB 空間；首次安裝會下載 ManimGL、LaTeX、字型及地圖等工具。使用者的電腦沒有 `uv` 時，先依官方方式安裝，不靜默安裝 runtime。

macOS／Linux 在 repo 根目錄執行：

```bash
sh 200_Reference/lazy-pack/02-assets/heptabase-explainer-studio/install.sh
explainer-studio doctor
explainer-studio guide
```

從 `lazy-pack` 目錄執行時，第一行改為 `sh 02-assets/heptabase-explainer-studio/install.sh`。安裝器會下載官方 plugin repo 的最新安裝器並執行；不把第三方 skill 寫入共用 skills，且不修改 shell profile。若指令不在 PATH，用 `"$(uv tool dir --bin)/explainer-studio" doctor`，再把 uv 的工具目錄加入自己的 PATH。

Windows：在 PowerShell 使用 `git clone https://github.com/heptameta/heptabase-agent-plugins.git <本機暫存目錄>`，先閱讀其中 `plugins/heptabase/skills/explainer-studio/scripts/install.ps1`，再依官方說明執行該檔並跑 `explainer-studio doctor`。安裝時須遵守本機不可提升權限的規則。

**三 Agent 共用步驟：** Codex、Claude、AntiGravity 都可呼叫 `explainer-studio`；首次製作及版本變更後先讀 `explainer-studio guide`。Codex 若已安裝官方 plugin，可使用其原生入口；其他 Agent 使用同一套 CLI 與 guide。執行前依共用 `video-tool-evaluation` 評估影片路線，產物放專案共用區。旁白遵守全域 TTS 路由與先確認聲音性別的規則；上游支援的付費旁白與自訂金鑰不能取代既有路由，無法符合時先停下釐清，不直接切換 provider 或上傳素材。驗證以 `doctor` 顯示 ready 和安裝時中文公式試算成功為準；互動畫面或完整影片需另行實測。

## Google Workspace MCP（三 Agent 共用必要項）

用途：讓 Codex、Claude、AntiGravity 透過同一個本機 MCP 使用 Drive／Gmail／Calendar，權限邊界、OAuth 授權與工具行為集中在一處。來源是 [taylorwilsdon/google_workspace_mcp](https://github.com/taylorwilsdon/google_workspace_mcp)，Python package 為 `workspace-mcp`，安裝與重跑安裝器時一律取 PyPI 最新版；每次安裝或更新後都要重跑權限與工具清單驗證。

新安裝的建議起點是最小權限；本機目前這台則是使用者明確要求後的可操作設定：

- 新環境預設只啟用 `calendar`、`drive`、`gmail`；需要 Docs、Sheets、Slides 時再明確擴權。
- 新環境建議起點：`--tool-tier core` 加三服務 `readonly`。
- 本機目前設定（2026-09-17，使用者要求擴權）：再加上 `docs:full sheets:full slides:full`，共六個服務。擴權步驟：改 runner 的 `--permissions`、重啟 LaunchAgent、在 Google Cloud 啟用 Google Docs API、Google Sheets API、Google Slides API，再依工具回傳的授權連結重新完成 OAuth 同意。
- 本機目前設定（2026-08-02，使用者要求）：`--tool-tier complete` 加 `calendar:full drive:full gmail:full`，可建立與修改 Drive 檔案、行事曆事件，並具備 Gmail 寄信 scope。
- 擴權不改變其他邊界：HTTP server 只綁定 `127.0.0.1:8000`，不對區網或網際網路開放。
- 擴權後由 Agent 行為層把關：寄信、刪除、覆蓋與其他不可逆動作，執行前一律逐次向使用者確認，不因為 scope 已開就自動執行。
- OAuth client secret 與 token 只放在 `{{CODEX_HOME}}/secrets`，不寫進 repo、LazyPack、Obsidian 或 Agent 設定。
- 三個 Agent 都連這個 MCP。Codex 若已啟用 Gmail、Google Calendar、Google Drive 官方 plugins，改為停用（`enabled = false`），避免同一個 Agent 同時出現兩套同義工具；AntiGravity 用 `mcp_config.json` 的 `serverUrl` 連同一個 endpoint。
- OAuth 授權存在本機 MCP 服務，三個 Agent 共用同一份；授權失效時任一 Agent 呼叫工具都會拿到授權連結，由本人在瀏覽器完成同意後三邊一起恢復。

### 0. 安裝前的三個決定（一次一題）

先問使用者，已回答過就不重問。括號內是維護者本機的實際選擇，照選就會得到相同效果。

1. **哪些 Agent 要接這個 MCP？**
   - 三個都接（本機選擇）：安裝腳本加 `--agent all`，Codex、Claude、AntiGravity 用同一個 endpoint 與同一份 OAuth 授權。
   - 只接其中一個：`--agent claude`、`--agent codex` 或 `--agent antigravity`；沒接的 Agent 就不會有 Google 工具，並要把 Item 16 `agent-mcp-parity.json` 的 `required_everywhere` 移除 `google-workspace`。
2. **要開哪些 Google 服務、到什麼權限？**
   - 六個服務完整權限（本機選擇）：`calendar:full drive:full gmail:full docs:full sheets:full slides:full`，可以讀寫文件、試算表、簡報、行事曆並寄信；寄信、刪除、覆寫仍逐次確認。
   - 三個服務唯讀（最小權限）：`calendar:readonly drive:readonly gmail:readonly`，只能查，不能改。
   - 自訂：依需要組合；每個服務都要在 Google Cloud 啟用對應 API。
3. **Codex 已啟用 Gmail／Google Calendar／Google Drive 官方 plugins 時怎麼辦？**
   - 停用 plugins，只走 MCP（本機選擇）：同一個 Agent 不會出現兩套同義工具，權限邊界集中在一處；安裝腳本會先備份 `config.toml` 再改成 `enabled = false`。
   - 保留 plugins、不幫 Codex 接 MCP：改用 `--agent claude` 或 `--agent antigravity`。

依答案修改 `02-assets/google-workspace-mcp/run_google_workspace_mcp.sh` 的 `--permissions`，再執行：

```bash
bash 02-assets/google-workspace-mcp/install_google_workspace_mcp.sh --agent=all
```

### 1. Google Cloud 最小設定

建議建立一個專用 Google Cloud project；若帳號已達 project quota，可沿用既有 project，但只新增獨立 OAuth client，不改 Firebase 或其他服務設定。

1. 在 OAuth consent screen 建立 app，External 測試模式要把自己的 Google 帳號加入 Test users。
2. 只啟用：
   - Google Drive API
   - Gmail API
   - Google Calendar API
3. 建立 `Desktop app` 類型的 OAuth 2.0 Client。
4. 不要把下載的 OAuth JSON 放進 repo。只把 client ID、client secret 與登入帳號存成下列本機檔案：

```text
{{CODEX_HOME}}/secrets/google_workspace_mcp_oauth_client_id
{{CODEX_HOME}}/secrets/google_workspace_mcp_oauth_client_secret
{{CODEX_HOME}}/secrets/google_workspace_mcp_user_email
```

安全寫入範例：

```bash
install -d -m 700 "{{CODEX_HOME}}/secrets"

IFS= read -r -p "OAuth client ID: " google_client_id
printf '%s\n' "$google_client_id" > "{{CODEX_HOME}}/secrets/google_workspace_mcp_oauth_client_id"
unset google_client_id

IFS= read -r -s -p "OAuth client secret: " google_client_secret
printf '\n'
printf '%s\n' "$google_client_secret" > "{{CODEX_HOME}}/secrets/google_workspace_mcp_oauth_client_secret"
unset google_client_secret

IFS= read -r -p "Google account email: " google_user_email
printf '%s\n' "$google_user_email" > "{{CODEX_HOME}}/secrets/google_workspace_mcp_user_email"
unset google_user_email

chmod 600 "{{CODEX_HOME}}/secrets/google_workspace_mcp_"*
```

### 2. 安裝共用 runtime 與本機服務

從完整 LazyPack 根目錄執行：

```bash
bash 02-assets/google-workspace-mcp/install_google_workspace_mcp.sh
```

若從本 repo 根目錄執行：

```bash
bash 200_Reference/lazy-pack/02-assets/google-workspace-mcp/install_google_workspace_mcp.sh
```

安裝器會：

- 用 `uv tool install --upgrade` 把 PyPI 最新版安裝到 `{{CODEX_HOME}}/python-tools/google-workspace-mcp/uv-tools`（不釘版本；重跑安裝器就是更新）。
- 把共用執行入口放在 `{{CODEX_HOME}}/python-tools/bin`。
- 建立 `{{CODEX_HOME}}/secrets/google_workspace_mcp_credentials` 作為 OAuth token 目錄，權限為 `700`。
- 在 macOS 建立 `com.lazy-pack.google-workspace-mcp` LaunchAgent，保持 loopback server 可用。
- 預設以 user scope 新增 Claude HTTP adapter：`google-workspace -> http://127.0.0.1:8000/mcp`。
- 等待 server readiness 後才判定成功，避免背景啟動較慢造成假失敗。

Linux／WSL 不會安裝 macOS LaunchAgent；請用 systemd user service 或在使用前執行：

```bash
"{{CODEX_HOME}}/python-tools/bin/google-workspace-mcp-server"
```

### 3. 三 Agent adapter

共用 endpoint：

```text
http://127.0.0.1:8000/mcp
```

Claude adapter（安裝器預設自動完成）：

```bash
claude mcp add --transport http --scope user google-workspace http://127.0.0.1:8000/mcp
claude mcp list
```

Codex adapter：

```bash
codex mcp add google-workspace --url http://127.0.0.1:8000/mcp
codex mcp list
```

接著在 `{{CODEX_CONFIG}}` 把已啟用的 `[plugins."gmail@openai-curated"]`、`[plugins."google-calendar@openai-curated"]`、`[plugins."google-drive@openai-curated"]` 改成 `enabled = false`（改前先備份），重開 Codex。

AntiGravity adapter：在 `{{GEMINI_CONFIG}}/mcp_config.json` 的 `mcpServers` 加入下列項目，再重載 AntiGravity。遠端 MCP 的欄位是 `serverUrl`（AntiGravity 內建文件的寫法），不是 Claude 的 `url`／`type`：

```json
"google-workspace": { "serverUrl": "http://127.0.0.1:8000/mcp" }
```

`gemini mcp add` 寫的是 Gemini CLI 自己的設定，不是 AntiGravity IDE 讀的 `mcp_config.json`；只有也使用 Gemini CLI 時才另外執行：

```bash
gemini mcp add --scope user --transport http google-workspace http://127.0.0.1:8000/mcp
gemini mcp list
```

三個 adapter 不共用設定檔，也不把彼此的 JSON／TOML 做 symlink；共用的只有 endpoint、權限、OAuth secret 路由與驗證標準。

### 4. OAuth 與唯讀驗證

先驗證 server：

```bash
bash 02-assets/google-workspace-mcp/install_google_workspace_mcp.sh --check
"{{CODEX_HOME}}/python-tools/bin/workspace-cli" \
  --url http://127.0.0.1:8000/mcp \
  list
```

第一次實際呼叫 Google 工具時，依畫面開啟 OAuth URL 並同意指定 scope；token 會進入 `{{CODEX_HOME}}/secrets/google_workspace_mcp_credentials`。之後只做低風險 read-only smoke test：

- Calendar：列出日曆或查一段短日期範圍。
- Drive：搜尋一個已知、不敏感的測試檔名。
- Gmail：搜尋自己的低敏感測試郵件；不要批次讀整個信箱。
- 若沿用新環境建議的 core read-only 起點，工具清單不應包含寄信、建立 Drive 檔案、建立資料夾或修改行事曆事件等寫入工具。
- 若採用本機目前的 `complete` 加 `full` 設定，工具清單會包含上述寫入工具；smoke test 仍只做唯讀查詢，不用真實資料驗證寫入或寄信。

新增 Docs／Sheets／Slides／Tasks 或從 read-only 擴權，都要回到最小權限評估並取得使用者明確要求；不要把 `complete` tier 當成安裝成功捷徑或預設值。擴權後必須重新完成 OAuth 同意，舊 token 的 scope 不會自動升級。

Codex 驗證（`codex exec` 每次都重新載入工具清單，適合確認 Codex adapter 真的叫得到）：

```bash
cd /tmp && codex exec --skip-git-repo-check -s read-only \
  "只用 google-workspace MCP 列出我的 Google 日曆數量，不做任何寫入。最後一行輸出 CODEX_GOOGLE_VERIFY calendar=<ok|fail>"
```

AntiGravity 驗證：改完 `mcp_config.json` 後重新載入 AntiGravity，請它列出 Google 日曆；工具清單裡看得到 `google-workspace` 才算接上。

#### 擴權步驟與踩坑

擴權（例如加入 Docs、Sheets、Slides）照這個順序：

1. 改 runner 的 `--permissions`，並讓 `02-assets/google-workspace-mcp/run_google_workspace_mcp.sh` 與本機 `{{CODEX_HOME}}/python-tools/bin/google-workspace-mcp-server` 保持一致。
2. 重啟服務：`launchctl kickstart -k "gui/$(id -u)/com.lazy-pack.google-workspace-mcp"`。
3. 在 Google Cloud 啟用對應 API（Google Docs API、Google Sheets API、Google Slides API）。
4. 呼叫一個新服務的工具，依回傳的授權連結由本人在瀏覽器重新同意。
5. 再跑一次 `install_google_workspace_mcp.sh --check`，它會依 `--permissions` 逐一確認每個服務的工具都在。

常見誤判：

- **重啟後約 1 分鐘才開始監聽**：這段時間 `curl` 回 `000`，不是壞掉；等 `lsof -nP -iTCP:8000 -sTCP:LISTEN` 有結果再驗證。
- **不要用清單類工具判斷擴權成功**：`list_spreadsheets`、`search_docs` 走的是 Drive API，舊權限也會成功。要叫真的用到該服務 API 的工具：Sheets 用 `read_sheet_values`、Docs 用 `inspect_doc_structure`、Slides 用 `get_presentation`。
- **已連線的對話第一次呼叫回 `session expired`**：服務重啟造成，重試一次即可；新工具會自動出現在現有對話。
- **AntiGravity 欄位名稱是 `serverUrl`**，不是 Claude 的 `type`／`url`；`gemini mcp add` 寫的是 Gemini CLI 設定，不會進 AntiGravity 的 `mcp_config.json`。

### 5. 更新、停用與撤銷

更新到最新版就是重跑安裝器（會自動取最新版），完成後重跑上方的權限與工具清單驗證：

```bash
bash 02-assets/google-workspace-mcp/install_google_workspace_mcp.sh
```

停用 Claude adapter：

```bash
claude mcp remove --scope user google-workspace
```

撤銷時同步：

1. 在 Google Account 撤銷該 app 的授權。
2. 在 Google Cloud 刪除或停用對應 OAuth client。
3. 卸載各 Agent adapter。
4. 停止本機 LaunchAgent。
5. 將 `{{CODEX_HOME}}/secrets/google_workspace_mcp_credentials` 移到垃圾桶或安全刪除。

## 驗證

完成當前 Agent adapter 後：

1. 重載對應的 Codex、Claude 或 AntiGravity 對話／MCP 設定。
2. 使用該 Agent 的原生 list／status 指令或工具清單確認載入；Codex 可用 `codex mcp list`，Claude 可用 `claude mcp list`。
3. 請當前 Agent 回報目前可用 MCP／plugin／connector 工具。
4. Firecrawl：抓取 `https://example.com`。
5. Filesystem：列出 `{{FILESYSTEM_ALLOWED_DIR}}` 內的一個測試資料夾。
6. Browser plugin：開啟 `https://example.com` 並截圖。
7. Google Workspace MCP：確認 endpoint handshake、工具清單與目前 `--permissions` 設定的服務相符，並各做一個低敏感 read-only 查詢；Codex 的 Google plugins 保持停用，不與 MCP 並存 adapter。

若任何一項失敗，先檢查 command 絕對路徑、API key、登入狀態與當前 Agent 是否已重載，再測試共用 CLI／API fallback。

## 跨系統 MCP 設定坑

- Codex 使用 TOML；不要直接 symlink 或照貼 Claude、AntiGravity、OpenCode 的 JSON 設定檔。
- JSON 設定檔不能有註解或多餘逗號；共用的 MCP 目的、package 與權限保持一致，再分別寫成 Codex TOML、Claude 原生設定與 AntiGravity 原生設定。
- Windows 路徑在 JSON 中要用 `C:/path` 或 `C:\\path`；單一 `\` 會破壞 JSON。Codex TOML 中也應避免未跳脫的反斜線。
- Claude Code 在 Windows 原生環境啟動 `npx` stdio MCP 時常需要 `cmd /c`；這是 Claude 的格式，不要直接套進 Codex TOML。
- ChatGPT App 的官方 Apps / Plugins 入口可能改名；若介面和文件不同，以目前 App UI 或官方文件為準。
- 如果 MCP 裝太多造成回應變慢或工具選擇混亂，停用本專案不需要的 MCP，只保留當前任務需要的工具。

## npm cache 權限修正

症狀：

```text
npm error Your cache folder contains root-owned files
```

修正：MCP 設定裡用暫存 npm cache；Firecrawl MCP 建議使用獨立 cache，避免與其他 `npx` MCP 共用套件樹。

```toml
command = "env"
args = ["NPM_CONFIG_CACHE=/private/tmp/npm-cache", "npx", ...]

[mcp_servers.firecrawl]
command = "sh"
args = ["-lc", "NPM_CONFIG_CACHE=/private/tmp/firecrawl-mcp-cache FIRECRAWL_API_KEY=$(cat {{CODEX_HOME}}/secrets/firecrawl_api_key) npx -y firecrawl-mcp"]
```

避免去改 `~/.npm` 權限，也避免使用 `sudo`。

## 設定範例

本機 Codex adapter 曾成功測試；Claude 與 AntiGravity 安裝後也要重複同一組低風險測試：

- Firecrawl 抓 `https://example.com`。
- Filesystem MCP 授權單一路徑。
- Codex Browser plugin 開啟 `https://example.com` 並截圖。

下載者要用自己的 API key 與授權資料夾。

## 踩坑修正

- 當前 Agent 已有原生 browser／computer-use 時，瀏覽器自動化優先使用原生通道；需要可重現 CLI 時改用 `playwright` skill。
- Filesystem MCP 授權範圍不能太大，否則安全風險高。
- Firecrawl key 不能進 Git、Obsidian 公開筆記或 README。
- Google Workspace OAuth client secret 與 token 只能放在 `{{CODEX_HOME}}/secrets`；OAuth consent、Desktop client、三個 API 與首次登入缺一不可。
- Google Workspace MCP 目前為 Drive／Gmail／Calendar `full` 加 `complete` tier，是使用者在 2026-08-02 明確要求的可操作設定，不是安裝預設。新環境從 core read-only 起步，只有在使用者明確要求時才擴權，並且要重跑 OAuth 同意與工具清單驗證。
- 首次 OAuth 的 authorization URL 含短效 state；看到 `Invalid or expired OAuth state parameter` 時，不要重建 client，直接重跑原本的唯讀工具取得新 URL，並在約 10 分鐘內完成同意與 callback。
- macOS LaunchAgent 啟動 Python server 可能需要數秒；安裝器要等待 MCP handshake，不以單次立即探測判定失敗。
- 對影響到的 Codex、Claude、AntiGravity 分別重載後，再確認 MCP 是否出現在實際可呼叫工具清單。


<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`heptabase-cli`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- heptabase-cli ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "heptabase-cli：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "heptabase-cli：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/heptabase-cli"
lazypack_backup=""
lazypack_shipped='LICENSE
SKILL.md'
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
    printf '%s\n' "heptabase-cli：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/heptabase-cli.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "heptabase-cli：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/heptabase-cli.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "heptabase-cli：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "heptabase-cli：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "heptabase-cli：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/heptabase-cli"
# heptabase-cli/LICENSE
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/heptabase-cli/LICENSE")"
cat > "{{SYNC_ROOT}}/skills/heptabase-cli/LICENSE" <<'AGENT_LAZYPACK_HEPTABASE_CLI_LICENSE_C693279643'
MIT License

Copyright (c) 2026 Heptabase

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
AGENT_LAZYPACK_HEPTABASE_CLI_LICENSE_C693279643

# heptabase-cli/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/heptabase-cli/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/heptabase-cli/SKILL.md" <<'AGENT_LAZYPACK_HEPTABASE_CLI_SKILL_MD_0E95F5A366'
---
name: heptabase-cli
description: "要讀寫 Heptabase 白板、卡片、日記、標籤資料庫、Heptabase Skills、AI Tutor，匯入檔案，或開啟 Heptabase 連結時使用；需桌面版執行中。"
allowed-tools: Bash(heptabase *) Bash(jq *) Bash(mktemp *)
metadata:
  heptabase-cli-version-range: ">=0.10.0"
  last-updated: "2026-12-06"
---

# Heptabase CLI

用桌面版附帶的 `heptabase` CLI 讀寫使用者自己的 Heptabase 工作區。指令細節、輸入格式與各類工作的做法都寫在 CLI 內建的 System Manual，以它為準；本檔只放前置檢查、閱讀順序、AI Tutor 指令與三 Agent 差異。

## 何時使用

- 使用者提到 Heptabase，或貼出 `app.heptabase.com` 的連結。
- 搜尋或讀寫卡片與日記、處理 Inbox、操作標籤資料庫與屬性、讀 PDF 或影音逐字稿、把網頁／YouTube／本機檔案存成卡片、排白板或心智圖、查看 AI Tutor 的學習進度。

## 何時不用

- 別人分享給使用者的空間：CLI 只碰得到使用者自己的工作區。
- 直接讀寫 Heptabase 的資料庫檔、app storage、快取或內部端點：一律不做。CLI 做不到的事，停下來告訴使用者「不支援」。
- 使用者沒要求時，不用 Agent 的瀏覽器開 Heptabase 連結；那需要登入，Agent 的瀏覽器通常沒有。
- 快捷鍵、設定、行動版、價格這類手冊沒寫的問題，不憑記憶回答，請使用者查 Heptabase Help Center。
- 使用者要做的是一般 Agent skill（給 Codex／Claude／AntiGravity 用）時，走 `codex-skill-creator`，不用 `heptabase skill create`。只有使用者明說要存成 Heptabase Skill，或這個流程本來就是處理他知識庫內容時，才用 `heptabase skill` 系列，動手前先讀手冊 `skills` 頁；不要自己提議建 Heptabase Skill。

## 前置檢查

1. 跑 `heptabase --version`，需要 `>=0.10.0`。比這舊就停下來，請使用者更新 Heptabase 桌面版，不要硬用。
   - 新版桌面版的 `--version` 印的是**桌面版 app 本身的版本**（例如 `1.119.1`），舊版印的是 CLI 自己的 0.x 版號；兩種都直接拿來和 `0.10.0` 比，所以 1.x 一定符合，不要因為數字看起來不像 CLI 版號就判成不相容。測試版會帶 `-alpha.1` 這類尾碼，比較時只看前面三段數字，而且同一版號的測試版算比正式版舊。
   - CLI 沒有自己的更新機制：PATH 上的 `heptabase` 只是 wrapper，實際執行桌面版 app 裡的 bundle，版本只隨 app 更新而變，Homebrew 管不到。
   - Windows 在 cmd／PowerShell 用 `heptabase.cmd`，POSIX shell 另有 `heptabase` shim。
2. 除了 `system-manual`，其他指令都要桌面版開著，而且 Settings > AI Features 裡的 CLI 已打開。連不上時先跑 `heptabase start`；app 已載入完仍說 CLI 沒就緒，就是 CLI 被關掉了，只有使用者能打開，請他開好再重試。`heptabase start` 說 `ready`、`system-manual` 也正常，但每個讀取指令都回 `Internal server error`（2026-12-27 遇到，app 已連續開了兩天）：不重試，請使用者重開 app，重開後就正常；等不及就先用官方 MCP。帳號也要有有效訂閱。

## 先讀手冊

每個 session 第一次跑其他 `heptabase` 指令之前：

1. `heptabase space-instructions read`：讀這個空間的 Space Instructions（使用者為這個知識庫訂的長期規則）並照做。它和本次對話的要求衝突時以對話為準；和全域或專案規則衝突時先問使用者。
2. `heptabase system-manual read concepts`：手冊入口，說明輸出與錯誤格式、Heptabase 連結、卡片、白板、標籤、Inbox 與引用出處，也列出其他頁面各在什麼時候要讀。
3. 之後依 `concepts` 列的時機，用 `heptabase system-manual read <path>` 讀對應頁面；不帶 path 會列出全部頁面。手冊不需要開桌面版。同一頁在一個 session 內讀過就沿用，不重讀。
   - 頁名打錯時 CLI 仍以 0 結束，`content` 開頭是 `Warning: System manual page not found`，後面接的是頁面總表而不是你要的那頁。看到這行就從總表挑正確頁名重讀，不要把總表當成那一頁的規則。

不確定參數時先看 `heptabase <command> --help`，不要猜。

## AI Tutor

手冊沒有 AI Tutor 的頁面，指令說明在 `--help`。層級是 goal → course → lesson，全部用 UUID；使用者沒給 ID 時，用上一層的 list 查，不要猜。

- `heptabase goal list`：根目標與底下的課程，多半一次就能回答「我在學什麼」。
- `heptabase course list`、`heptabase course read <courseId>`：課綱裡每個 subtopic 有 `status`（`notStarted`／`inProgress`／`covered`）與 `coveredSummary`，回報進度看這兩個欄位，不從標題推測。
- `heptabase lesson list <courseId>`、`heptabase lesson read <lessonId>`、`heptabase lesson list-messages <lessonId>`：沒帶 `--limit` 時一頁只回 20 則，最多可設 `--limit 100`；回傳的 `hasMore` 是 `true` 就加大 `--offset` 繼續讀，讀到 `false` 才算讀完整段對話。

## 三 Agent 執行說明

- Shared steps：三個 Agent 都在終端機跑同一套 `heptabase` 指令，照上面的前置檢查與手冊順序；輸出一律是 JSON。
- Codex adapter：sandbox 會擋 localhost（127.0.0.1）。app 已開、CLI 已打開卻還是連不上，就改在 sandbox 外重跑，需要時申請提權。
- Claude adapter：frontmatter 的 `allowed-tools` 預先允許 `heptabase`、`jq`、`mktemp`；其餘照共用步驟。
- AntiGravity adapter：在終端機直接跑同一套指令，沒有額外設定。
- Fallback：CLI 沒裝、版本太舊或使用者沒打開 CLI 時，若這個 Agent 已連上 Heptabase 官方 MCP，可以改用 MCP 的同等工具，並在回報寫明實際走的 route；兩者都沒有就停下來請使用者處理，不繞道讀資料檔。
- Verification：`heptabase --version` 符合範圍，`heptabase system-manual read concepts` 回傳 `content`；寫入後逐項檢查結果的 `status` 與 `failureReasonCode`（最上層成功不代表每一項都成功）；排過白板就跑 `heptabase whiteboard lint <whiteboardId>`。

## 停止條件

- 版本低於 0.10.0、CLI 沒打開或帳號沒有訂閱。
- 手冊與 `--help` 都找不到對應指令：CLI 不支援，照實告訴使用者。
- 要把使用者既有的卡片丟進垃圾桶前，先列出清單，等使用者確認。CLI 不能永久刪除卡片，要永久刪除請使用者在 app 的垃圾桶操作。
- `heptabase tag delete` 與 `heptabase data-field delete` 是永久刪除，沒有垃圾桶也無法復原（刪標籤會連同子標籤、它的資料庫、檢視與只屬於它的屬性值一起消失）。只在使用者點名要刪哪些時才做；動手前講清楚會刪掉哪些、影響幾張卡、哪些資料救不回來，等使用者確認。
- 改 Space Instructions（`note edit` 指令卡、`space-instructions set`）或新增、修改 Heptabase Skill，等於改使用者的長期規則：只在使用者這次明確要求時做，不自己判斷要加。

## 驗收

- 回報寫出實際跑的指令與結果狀態；批次寫入要列成功與失敗的項數。
- 寫進 Heptabase 的內容若取自其他 Heptabase 物件，照手冊 `hepta-markdown` 頁的格式附上出處。

## 維護

更新本 skill 時，取上游 `heptameta/heptabase-cli-skills` 的最新版比對，用自己的話改寫要採用的部分，並把比對的 commit 記進上游來源登記表。單純桌面版變新不必改本檔：這裡只寫最低需要的版本，指令細節跟著每一版 CLI 內建的手冊走；只有本檔開始用到舊版沒有的指令時，才提高最低版本，frontmatter 和〈前置檢查〉要一起改。
AGENT_LAZYPACK_HEPTABASE_CLI_SKILL_MD_0E95F5A366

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
  printf '%s\n' "heptabase-cli：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "heptabase-cli：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "heptabase-cli：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "heptabase-cli：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/heptabase-cli/SKILL.md" && echo "heptabase-cli installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
