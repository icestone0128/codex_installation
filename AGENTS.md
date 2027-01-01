# codex_installation — AGENTS.md

本檔只放本專案的固定邊界。全域規則（不可逆操作、commit 前檢查、三 Agent 契約、記憶寫入路由、skill 白名單、同步義務、新專案模式）由三個 Agent 的原生入口載入 `codex_symlink/core-rules.md`，本檔不重複；主題由誰負責見 `codex_symlink/knowledge/agent-execution-strategy.md`〈主題主版本表〉。

## 專案入口

- 專案名稱：codex_installation
- 用途：Codex、Claude、AntiGravity 的安裝、連線、工作模式與專案初始化設定，以及公開 LazyPack 的發布 repo。
- 工作資料夾：`{{SETUP_REPO}}`
- GitHub：`icestone0128/codex_installation`（Public，2026-12-13 起；2026-10-03～12-13 為 Private），預設 branch `main`，remote `origin https://github.com/icestone0128/codex_installation.git`
- Obsidian：vault `{{OBSIDIAN_VAULT}}`，專案駕駛艙 `專案庫/codex_installation/專案工作流程.md`（vault 內的筆記，不是工作資料夾的檔案）
- Firebase：既有 project `codex-4e80b`；本 repo 只有 Firestore rules（`.firebaserc`、`firebase.json`、`firestore.rules`），沒有 Hosting。
- Netlify：未使用
- Cloudflare：未使用（根目錄 `.wrangler/` 只是 Wrangler 帳號快取，不代表部署在 Cloudflare）
- Apps Script：未使用
- Supabase：未使用
- Railway：未使用
- 部署：未啟用。GitHub Pages 已關閉；`200_Reference/past-work/docs/index.html` 只保留為本地過往入口檔。

## 開工與收工

- 開工用 `startup-sync`，收工用 `shutdown-sync`；兩者的步驟、chezmoi 閘門與必讀清單寫在各自的 skill，不在本檔重複。
- 專案狀態只寫在根目錄 `HANDOFF.md`（Current state、Next action、Blockers、Last verified）；決定紀錄（各輪「已自動決定」與 Arry 的決定）寫在駕駛艙同資料夾的 `決策紀錄.md`，`HANDOFF.md` 只留一行指標；多主題待辦與長程序步驟放 `100_Todo/backlog.md`，HANDOFF 每項一行加連結。
- 不自動 pull；commit 與 push 依 `core-rules.md`〈commit 與 push 的現行處理〉。

## 本 repo 專屬：LazyPack 發布規則

`200_Reference/lazy-pack/` 是可公開下載安裝的自含式 LazyPack，不是 skill 主版本（主版本是 `codex_symlink/skills`）。同步義務與執行程序見 `core-rules.md`〈同步義務〉與 `shutdown-sync` 第 5 步；本 repo 另外固定：

- **不寫死任何軟體版本**（2026-09-22 使用者決定）：安裝器一律在安裝當下抓最新版（npm `@latest`、pip／uv 不加 `==` 並用 `--upgrade`、GitHub release 用 API 查最新版並以 release 公布的 SHA-256 驗證、git 來源追蹤上游預設分支），文件也不寫「目前版本是 X」。例外只有五類：上游要求的 Python 直譯器相容上限（如 `--python 3.12`，要寫明理由）、產生的 HTML／影片範本裡的 CDN 函式庫網址、最低需求寫法（「X 以上」）、上游審查紀錄的 commit 與內嵌快照版本、上游新版已拿掉某種載入格式時保留舊格式的相容上限（例如 three.js 的傳統 script 版只到 r160，`code-animation-video` 的 3D 格用 r149；要寫明理由與哪一版起拿掉，2026-11-23 使用者決定）。任何 LazyPack 變更後都要跑 `200_Reference/scripts/check-lazypack-version-pins.py`，必須是 `0 version pin(s)`；要修就修主版本，不直接改產生出來的內嵌內容。
- **結構可以和全域 skills 不同**：一份序號文件可以包多個 skills，也可以包含 MCP、plugin、Obsidian、GitHub、Firebase、NotebookLM 等非 skill 項目；但 README 的安裝總表必須清楚標出哪些是完整內嵌安裝、哪些只是外部依賴或必裝檢查。
- **序號不重排**：新項目接在現有最大序號之後，舊序號不回收；退場的項目留空號。下載者和他的 Agent 可能已經存下檔名與連結，重排會讓它們全部失效。
- **個人專用 skill 不公開**：`future-coach`、`waki-brain`、`upstream-refresh` 這類含個人記憶或身份設定的 skill 不放入 LazyPack，也不算缺口。
- 同步後實際比對 `codex_symlink/skills`、三個 Agent 原生入口、LazyPack 對應序號文件內嵌的 skill 名稱、README 安裝總表與 Obsidian `全域 Skills 同步.md`；LazyPack 變更納入本 repo 的 commit。
- 新專案初始化的固定參考檔是 `200_Reference/lazy-pack/10-專案初始化工作模式.md`。

## 每週更新檢查

`200_Reference/scripts/weekly-update-check.sh` 是本機所有 CLI、MCP runtime 與 App 的更新入口；引擎是全域 skill `weekly-update-check`（LazyPack Item 58），本機專屬的安裝器、LaunchAgent 重啟、檢查項目與 npm 放行清單在同資料夾的 `weekly-update-check.conf`。要調整範圍或檢查改設定檔，不改引擎，改完先跑 `--print-config` 與 `--dry-run`。由 Claude 排程任務 `weekly-update-check` 每週日 04:00 執行（App 會固定晚幾分鐘，實際約 04:08；2026-12-02 起從 06:00 提前：它會重啟 MCP、關閉 Obsidian，避開 Codex 週日 06:00 的 Obsidian 重整與 Waki Brain 更新）；手動跑也一律用這支腳本，不自己下 brew／npm／uv 指令。

規則（2026-09-23 使用者決定）：

- 範圍是**所有** Homebrew formula 與 cask（含 `--greedy` 才看得到的自動更新 cask）、所有 npm 全域套件、uv 工具與 uv 管理的 Python、Google Workspace MCP runtime，以及本機工具 HyperFrames（CLI 經技能的 launcher 更新到最新版，接著用 `browser ensure` 備好 CLI 釘的 render 瀏覽器；2026-11-29、2026-12-13 Arry 指示）。HyperFrames 技能的整合在同一輪接著跑 `upstream-refresh` 的 `vendor` 群組（深度核對、整合、驗收）。
- **所有更新都直接安裝，包含大版本**，不事前詢問；排程任務事後讀大版本的升級說明並回報不相容變更。
- 不執行 `sudo`。有改到 repo 檔案時照 `core-rules.md`〈commit 與 push 的現行處理〉commit 並推送（2026-11-29 Arry 決定所有排程都要 commit，取代 09-23 的不 commit）。
- `--dry-run` 不安裝、不重啟，但不是完全唯讀：仍會跑 `brew update`、設定檔的全部檢查與 `claude mcp list`，其中 Edge-TTS 檢查會把一句固定測試文字送到微軟合成。報告與 log 在 `~/.local/share/agent-tools/weekly-update-check/`；結束代碼 0 是全部成功，1 是至少一步失敗。各步驟的實際行為見 skill 與設定檔。

## 專案結構

- `AGENTS.md`、`CLAUDE.md`（只含 `@AGENTS.md`）、`HANDOFF.md`、`README.md`、`.gitignore`
- `000_Agent/`：只保留指向 `codex_symlink` 的說明，不存放真實個人記憶或偏好。
- `100_Todo/`：草稿、進行中專案、`backlog.md` 與封存；命名與歸檔規則見 `100_Todo/README.md`。
- `200_Reference/lazy-pack/`：公開 LazyPack 發布資料夾，跟著本 repo commit／push。
- `200_Reference/scripts/`：`sync-health.sh`（唯讀跨裝置同步健康檢查）、`check-lazypack-version-pins.py`、`sync-lazypack-embeds.py`、`verify-lazypack-embeds.py`、`weekly-update-check.sh` 與 `.conf`。
- `200_Reference/templates/`：安全設定範本；`codex-config.template.toml` 用佔位符遮蔽金鑰，不同步真實 `{{CODEX_HOME}}/config.toml`。
- `200_Reference/past-work/docs/`：過往本地文件入口備份，目前不部署。

## 不要做

- 不要把每日進度、目前狀態或全域規則寫進本檔。
- 不要自動納入無關 git 變更；收工時接手其他 Agent 已完成的工作照 `core-rules.md`〈commit 與 push 的現行處理〉。
- 不要把 API key、token、密碼、`.env`、Admin 憑證、學員真實姓名或不必要的個資寫進 repo 或 Obsidian。
