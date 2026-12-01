# 16-Codex-全域-Skills-跨裝置同步

> 2026-07-21 更新：chezmoi 維持必要安裝；除三 Agent 規則／skills 入口外，新增三 Agent 共用 Python-tools 中立 bridge、env loader、保留既有內容的 shell profile modifier，以及開工／收工 checkpoint。請使用文末自含式 Skill 安裝內容。


> 版本：2026-07-21 Cross-Agent Shared Runtime Bridge 版
> 用途：用「雲端內容主版本 + chezmoi 原生入口 + 每機重建的本機 runtime」讓 Codex、Claude、AntiGravity 在新電腦或既有電腦共用專案、全域規則、skills 與 Python wrapper 指令。
> 成品：下載者可安裝 `cross-device-sync`，再用內建 `bootstrap-agent-sync.sh` 安裝 chezmoi、預覽、備份、建立 Agent 入口與 Python bridge，並驗證 fresh shell。

## 這份文件會做什麼

這份懶人包處理 **電腦與 Agent 的全域 bootstrap**。它不取代 Item 10 的專案初始化流程，也不把專案本地 `000_Agent/skills` 混進全域 skills。

共享內容主版本是：

```text
{{SYNC_ROOT}}/core-rules.md
{{SYNC_ROOT}}/skills
{{SYNC_ROOT}}/memories
```

chezmoi 負責在每台電腦建立原生入口：

```text
Codex:       {{CODEX_HOME}}/AGENTS.md, {{CODEX_HOME}}/skills, {{CODEX_HOME}}/memories
Claude:      {{CLAUDE_HOME}}/CLAUDE.md, {{CLAUDE_HOME}}/skills
AntiGravity: {{GEMINI_HOME}}/GEMINI.md, {{GEMINI_HOME}}/config/skills
```

三個 Agent 共用的本機 Python 指令入口是：

```text
Runtime（每台電腦重建）：{{CODEX_HOME}}/python-tools
中立 bridge：{{HOME}}/.local/share/agent-tools/python-tools
env loader：{{HOME}}/.config/agent-tools/python-tools.env（載入 zsh／bash profiles）
```

bridge 讓三個 Agent 都從同一個 `bin` 呼叫相同 wrapper，但不把 venv 收進 chezmoi 或雲端。Runtime 由 Item 34 安裝；Item 12／18／32／33／35／37 可把選用 wrapper 補到同一個 `bin`。

這樣新裝置先同步 `{{SYNC_ROOT}}`，再跑同一支 bootstrap，就能重建入口。Claude 或 AntiGravity 尚未安裝也可以先建立入口；Agent 本體與登入仍各自安裝、各自登入。

若你也要讓 Codex 與其他 AI agent 共用同一份全域規則，主檔固定放：

```text
{{SYNC_ROOT}}/core-rules.md
```

不要再建立或維護 `{{SYNC_ROOT}}/agents/AGENTS.md`。`core-rules.md` 與 `skills/` 都只有一個內容主版本；各 Agent home 只有入口。

路徑邊界：

- `{{CODEX_HOME}}/skills`：Codex 全域 skills 入口。
- `{{CLAUDE_HOME}}/skills`：Claude skills 入口；`{{CLAUDE_HOME}}/CLAUDE.md` 是全域規則入口。
- `{{GEMINI_HOME}}/config/skills`：AntiGravity 正式 skills 入口；`{{GEMINI_HOME}}/GEMINI.md` 是正式全域規則入口。
- `{{GEMINI_HOME}}/config/AGENTS.md` 與 `{{GEMINI_HOME}}/config/plugins/codex/skills`：既有環境的相容別名，不是新主路徑。
- `{{SYNC_ROOT}}/core-rules.md`：可攜式全域核心規則主檔；其他 AI agent 也應讀這一份。
- `{{CHEZMOI_SOURCE}}`：只保存可攜式 symlink templates、Python env loader 與 shell profile modifier；機器實際 `syncRoot`、`pythonToolsHome` 放在 chezmoi local config。
- `{{HOME}}/.local/share/agent-tools/python-tools`：三 Agent 中立 Python 入口；指向該機器的 `{{CODEX_HOME}}/python-tools`，不指向雲端 venv。
- `{{HOME}}/.config/agent-tools/python-tools.env`：把中立入口的 `bin` 加入 PATH；`.zshenv`、`.zprofile`、`.profile`、`.bash_profile` 只由 `modify_` scripts 管理標記區塊，不覆蓋其他內容。
- `{{SYNC_ROOT}}/memories`、`{{SYNC_ROOT}}/workflows`、`{{SYNC_ROOT}}/knowledge`：個人助手全域資料層；不 symlink 到 `{{CODEX_HOME}}/skills`。
- `<project-root>/000_Agent/skills`：單一專案本地 skill；不 symlink 到 `{{CODEX_HOME}}/skills`。

## 必裝需求與責任分工

| 項目 | 是否必要 | 負責內容 |
|---|---:|---|
| 雲端同步工具 | 必要 | 同步 `{{SYNC_ROOT}}` 的實體內容 |
| chezmoi | **必要** | 新電腦 bootstrap、入口重建、衝突預覽與修復 |
| Git | chezmoi source 選配 | 只有使用者要版本備份時才 commit／remote／push |
| Codex / Claude / AntiGravity 本體 | 按需安裝 | 各自執行與登入；未安裝者仍可先準備入口 |
| Item 34 | 共用 Python 工具時必要 | 在每台電腦重建 runtime；不跨電腦同步 venv |
| Item 10 | 新專案必要 | `AGENTS.md`、薄 `CLAUDE.md`、`HANDOFF.md` 與開工／收工生命週期 |

chezmoi 不取代 symlink：symlink 是 Agent 每次讀取共享內容的即時入口；chezmoi 是在每台電腦安全、可重跑地建立這些 symlink 的管理器。

## Agent CLI 按需安裝

先建立 Item 16 的共享入口，再逐機安裝 Agent 本體；兩者互不取代。每台新電腦先確認必要 runtime：

```bash
git --version
node --version
npm --version
```

Gemini CLI 需要 Node.js 20 以上。macOS 已有 Homebrew 與 Node.js 時，2026-07-21 實測的穩定安裝路徑為：

```bash
# Claude Code：Homebrew stable cask
brew install --cask claude-code

# Gemini CLI：Google 官方 npm stable package
# npm 12 起預設擋安裝腳本；keytar 與 node-pty 需要原生建置步驟
npm install -g --allow-scripts=@github/keytar,node-pty @google/gemini-cli@latest
```

Claude Code 官方也提供 macOS、Linux 與 WSL 的原生安裝器；非 Homebrew 環境可依官方當期文件使用：

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

安裝後先做不需模型呼叫的驗證：

```bash
command -v claude
claude --version
claude doctor

command -v gemini
gemini --version
gemini --help
```

登入是另一個本機步驟。執行前先確認要使用的帳號與訂閱／配額；OAuth 會開啟瀏覽器，憑證不可寫入 LazyPack、專案、Obsidian 或 chezmoi source：

```bash
claude auth login
gemini
```

Claude 可用 `claude auth status` 做只讀狀態檢查。Gemini 第一次執行時選擇 Google Login、Gemini API key 或 Vertex AI；個人使用預設採 Google Login。更新時沿用原安裝管道：Homebrew Claude 執行 `brew upgrade --cask claude-code`，npm Gemini 執行 `npm install -g @google/gemini-cli@latest`。

## 多 Agent 相容性健檢

如果你未來可能使用其他 AI agent，本項也提供「多 Agent 相容性健檢」流程。這不是要建立另一套 agent 專用設定，而是檢查哪些資產可以被其他 agent 安全讀取、哪些必須轉換、哪些不應同步。

健檢重點：

- `{{SYNC_ROOT}}/core-rules.md` 是否仍是唯一全域核心規則主檔。
- 三個 Agent 的原生規則入口是否都指向同一份 `core-rules.md`。
- `{{SYNC_ROOT}}/skills`、`memories`、`workflows`、`knowledge` 是否保持可攜式 Markdown / package 結構。
- MCP、plugin、hooks、commands、subtask / delegation 設定是否只做格式轉換，不直接共用不相容設定檔。
- session、logs、auth、cache、token、shell snapshot 是否明確排除。
- Python bridge 是否指向該機器的 runtime、fresh shell 是否找到 `python-tools-python`，且三個 Agent 沒有各自複製 venv。

bootstrap 預設 dry-run；只有加 `--apply` 才修改入口。詳細檢查表已內嵌在 `cross-device-sync/references/multi-agent-compatibility.md`；跨 Agent 全域設定規格放在 `cross-device-sync/references/global-settings-spec.md`。

## 不會同步的東西

不要把整個 `{{CODEX_HOME}}` 丟進雲端同步。`{{CODEX_HOME}}` 裡通常會有：

- `auth.json`
- `sessions/` / `log/` / `*.sqlite*` / `config.local.toml`
- cache / tmp
- shell snapshots
- 本機狀態與登入資訊
- Python venv、compiled wheels、模型與大型 runtime cache

這些跨裝置同步容易壞，也有隱私風險。本文件只讓 Agent 入口連到共享內容；登入與執行狀態全部留在本機。

## 先填變數

依你的環境替換：

| 變數 | 說明 | 範例 |
|---|---|---|
| `{{CODEX_HOME}}` | Codex 設定資料夾 | `{{CODEX_HOME}}` |
| `{{CLAUDE_HOME}}` | Claude 設定資料夾 | `{{HOME}}` 底下的 Claude 設定位置 |
| `{{GEMINI_HOME}}` | AntiGravity / Gemini 家目錄 | `{{HOME}}` 底下的 Gemini 設定位置 |
| `{{CHEZMOI_SOURCE}}` | chezmoi source state | `{{HOME}}` 底下的 chezmoi 預設 source 位置 |
| `{{SETUP_REPO}}` | 這份懶人包所在專案 | `{{SETUP_REPO}}` |
| `{{SYNC_ROOT}}` | 雲端同步母資料夾 | 你的雲端同步資料夾中的 `codex_symlink` |
| `{{GLOBAL_RULES}}` | 可攜式全域核心規則主檔 | `{{SYNC_ROOT}}/core-rules.md` |
| `{{BACKUP_ROOT}}` | 本機備份位置 | `{{HOME}}` |
| `{{PYTHON_TOOLS_HOME}}` | 每台機器的本機 Python tools runtime | `{{CODEX_HOME}}/python-tools` |
| `{{SECRETS_DIR}}` | 本機 secrets 資料夾 | `{{CODEX_HOME}}/secrets` |
| `{{LOCAL_BIN}}` | 使用者本機 CLI wrapper 資料夾 | 你的本機 bin 資料夾 |
| `{{OBSIDIAN_VAULT}}` | Obsidian vault | 你的 Obsidian vault |
| `{{LOCAL_FILE_PATH}}` | 使用者貼上的單一檔案或資料夾路徑 | 只作為 placeholder |

請先把上表變數替換成自己的實際路徑；不要直接複製其他人的本機路徑。

## LazyPack 公開打包與 placeholder 規則

當你把全域 skill、跨 Agent 規則、安裝腳本或工具設定打包成 LazyPack 時，公開內容必須保持可攜式：

- 不展示作者本機實體安裝目錄、雲端帳號掛載路徑、Obsidian vault 真實路徑、工具家目錄或 email 字串。
- Markdown、README、templates、內嵌 shell / Python installer 都使用 `{{...}}` placeholder。
- 可執行腳本可以在本機 runtime 計算實際路徑，但一般輸出不列印完整路徑；只顯示 placeholder 或「已設定」狀態。
- 新增 placeholder 時，同步更新 LazyPack README 的設定表。
- 完成前掃描公開範圍，確認沒有實體路徑、帳號字串、literal tilde-style config home 或 absolute user-home 範例殘留。

## Step 1：安裝 cross-device-sync skill

先把本懶人包附的 skill 複製到 Codex 全域 skills。

```bash
mkdir -p "{{SYNC_ROOT}}/skills/cross-device-sync"
# 請使用本文文末「內建 Skill 完整安裝內容」；不需要額外複製舊版獨立 skills 子目錄。
test -f "{{SYNC_ROOT}}/skills/cross-device-sync/SKILL.md" && echo "cross-device-sync installed"
```

安裝後先不要手動搬資料夾。使用內建 installer：

```bash
SCRIPT="{{SYNC_ROOT}}/skills/cross-device-sync/scripts/bootstrap-agent-sync.sh"

# 只預覽；不安裝、不改入口
bash "$SCRIPT" \
  --sync-root "{{SYNC_ROOT}}" \
  --agents codex,claude,antigravity

# 確認預覽與備份位置後，必要時安裝 chezmoi 並套用
bash "$SCRIPT" \
  --sync-root "{{SYNC_ROOT}}" \
  --agents codex,claude,antigravity \
  --install-chezmoi \
  --apply
```

腳本支援 macOS Homebrew、Linux Homebrew／官方 installer、Windows 原生 winget。它會驗證 `{{SYNC_ROOT}}`、備份既有入口／Python bridge／env loader／shell profiles、拒絕不明實體檔或錯誤 symlink、初始化 chezmoi、寫入 machine-local `syncRoot` 與 `pythonToolsHome`、apply，並驗證 fresh shell。若 Item 34 尚未安裝，bridge 可先建立並明確回報 pending。

完成後：

```bash
chezmoi status
chezmoi doctor
```

`chezmoi status` 應為空。`chezmoi doctor` 若只警告 source Git repo 尚未 commit，代表功能可用；是否建立 remote、commit 或 push 仍由使用者決定。

## 建立 private remote 與新電腦從 remote 重建（選配）

沒有 remote 時 chezmoi 仍可在本機正常運作，只是開工 checkpoint 的 `chezmoi update` 會固定回報 `CHEZMOI_UPDATE=skipped:no-remote`，新電腦也只能靠手動搬 source。要讓新電腦真的能一行拉回三 Agent 入口，才需要這一步。

**先做安全掃描，再建 remote。** source 只應包含 symlink templates、`modify_` scripts 與 env loader，不應出現任何真實憑證：

```bash
cd "$(chezmoi source-path)"
git ls-files
grep -rInE "(sk-|gho_|ghp_|github_pat|AIza|xoxb-|BEGIN [A-Z ]*PRIVATE KEY)" . --exclude-dir=.git
```

`git ls-files` 應只列出受管理入口 templates；grep 應無命中。`.chezmoi.toml.tmpl` 若使用 `promptStringOnce`，`syncRoot` 與 `pythonToolsHome` 只會寫進每台機器的 local config，不會進 source，因此 source 內不該出現任何絕對路徑或帳號字串。

**remote 一律建 private。** 目前內容雖然不含 secret，但 dotfiles source 日後很容易被加入個人設定；private 讓後續擴充不必每次重新評估外洩風險。

```bash
cd "$(chezmoi source-path)"
gh repo create <YOUR_DOTFILES_REPO> --private --source=. --remote=origin --push
```

驗證：

```bash
gh repo view <OWNER>/<YOUR_DOTFILES_REPO> --json visibility,defaultBranchRef
git -C "$(chezmoi source-path)" status -sb
```

`visibility` 應為 `PRIVATE`，且本地 branch 已 tracking `origin/main`。之後重跑開工 checkpoint，`CHEZMOI_UPDATE` 應從 `skipped:no-remote` 變成 `running` → `complete`。

**新電腦從 remote 重建：**

```bash
chezmoi init --apply https://github.com/<OWNER>/<YOUR_DOTFILES_REPO>.git
```

會提示輸入該機器的 `syncRoot`（雲端硬碟內的 `codex_symlink` 路徑）與 `pythonToolsHome`。這一步只重建三 Agent 入口 symlink、Python bridge 與 shell profile 標記區塊；Python runtime 本身仍必須用 Item 34 在該機器重建，不從 remote 拉取 venv、模型或 cache。

不要把 API key、OAuth token、session、MCP 認證或 Agent 設定資料庫加進這個 repo，即使它是 private。

## 危險指令防護層（跨機器可攜）

三個 Agent 的攔截設定檔（`~/.claude/settings.json`、`~/.codex/rules/default.rules`、
`~/.gemini/config/config.json`）**刻意不納入 chezmoi**：它們合計含 75 處本機絕對路徑，
其中 AntiGravity 的 `config.json` 還會被 app 主動重寫（納管會與 app 互相覆寫）。
直接同步會讓新電腦拿到指向不存在路徑的設定，比不同步更糟。

可攜的是**規則本身**：

```text
{{SYNC_ROOT}}/skills/cross-device-sync/assets/agent-guardrails.json
```

零本機絕對路徑，記錄 17 條 `forbidden`、2 條 `ask`，以及刻意排除項與已知洞的理由。
新電腦用套用腳本重建：

```bash
# 預設唯讀，只回報差異
python3 "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/apply-agent-guardrails.py" \
  --sync-root "{{SYNC_ROOT}}"

# 確認後才寫入，會自動備份到 {{SYNC_ROOT}}/backups/
python3 "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/apply-agent-guardrails.py" \
  --sync-root "{{SYNC_ROOT}}" --apply
```

各 Agent 的套用方式不同，腳本會自行處理：

| Agent | 機制 | 格式 |
| :-- | :-- | :-- |
| Claude Code | `permissions.deny` / `permissions.ask` | `"Bash(sudo:*)"` |
| Codex | `rules/default.rules` 的 `arry-dangerous-rules` 區塊 | `prefix_rule(..., decision="forbidden"\|"prompt")`。**值是 `forbidden` 不是 `deny`** |
| AntiGravity | **無此機制**，腳本明確略過 | 改走 sandbox 與判斷層驗證，見 `antigravity_installation` 的懶人包 |

驗證：

```bash
# Codex
codex execpolicy check --pretty --rules ~/.codex/rules/default.rules -- sudo ls   # 應為 forbidden
codex execpolicy check --pretty --rules ~/.codex/rules/default.rules -- git status # 應未命中或 allow

# Claude Code：在拋棄式目錄實際執行，被擋會回 permission denied
```

> [!IMPORTANT]
> **`rm -rf` 刻意未納入。** 11 個安裝腳本正當使用它清理自己的 `$temp_dir`／`$STAGING_DIR`／`venv`，
> 無差別攔截會弄壞安裝流程。排除理由記在主版本的 `excluded` 欄位。

> [!NOTE]
> **權限模式（sandbox／approval）是個人選擇，本節不強制。** 攔截規則在任何權限模式下都生效；
> 要不要讓一般指令也跳確認（Codex `approval_policy`、Claude 的權限模式、AntiGravity
> `autoExecutionPolicy`），依自己的工作節奏在各 Agent 設定中調整。

> [!WARNING]
> **修改規則時三個 Agent 必須一起改並雙向實測。** 單邊修改已造成過三次不一致
> （Claude 漏 `git clean -fd` 與 `--force-with-lease`、Codex 誤擋 `chmod -R 755`、
> Claude 漏 `ask`）。旗標不在開頭的寫法（如 `git push origin main --force`）：Claude 由主版本
> `forbidden_claude_wildcard` 以萬用字元補擋；Codex 的 `prefix_rule` 只比對開頭，仍擋不到，需人工確認。
>
> Claude 萬用字元規則的實測方式：在沒有 remote 的拋棄式 git repo 執行
> `git push origin main --force`、`git reset HEAD --hard` 應被拒絕；`git push origin fix-footer` 不應被拒絕。

## 開工／收工自動 checkpoint

Item 10 的 `startup-sync` 與 `shutdown-sync` 固定呼叫同一支腳本；Codex、Claude、AntiGravity 都使用相同命令：

```bash
CHECKPOINT="{{SYNC_ROOT}}/skills/cross-device-sync/scripts/session-sync-checkpoint.sh"

# 開工：檢查入口，並在安全條件齊備時 update
bash "$CHECKPOINT" --phase startup --sync-root "{{SYNC_ROOT}}" --update

# 收工：檢查入口與 source 狀態，不自動套用遠端變更
bash "$CHECKPOINT" --phase shutdown --sync-root "{{SYNC_ROOT}}"
```

checkpoint 固定先執行 bootstrap dry-run 與 `chezmoi status`。開工加 `--update` 時，只有下列條件全部成立才會備份所有受管理 Agent 入口、Python bridge、env loader 與 shell profiles 後執行 `chezmoi update`：

- chezmoi source 是 Git repo 且已有至少一個 commit。
- source worktree 乾淨。
- source 已設定 remote。

條件不足時是安全 no-op，腳本只回報 `CHEZMOI_UPDATE=skipped:<reason>`，不開 TTY、不覆寫現有入口。

`chezmoi add` 不是日常開工／收工動作。既有規則／skills 入口、Python bridge、env loader 與 shell modifier 已是受管理 templates；直接重新 add 可能移除 template 屬性，headless shell 還會因嘗試開 `/dev/tty` 失敗。只在新增白名單入口時，才先擴充 `bootstrap-agent-sync.sh` 的可攜 template、備份與 dry-run，再用受控 `chezmoi add` 檢視 diff。


checkpoint 每次結束都會輸出防護規則的比對結果：

```text
GUARDRAILS CLAUDE drift: none CODEX block: present
```

`drift` 非 `none` 或 `block` 顯示 `MISSING` 時，表示某一邊被單獨改過，重跑套用腳本即可對齊。

## 收工保留期清理（session artifacts retention）

收工 checkpoint 會順手清掉超過保留期的過程檔，預設保留 **7 天**。清理範圍是寫死的白名單，腳本不接受任意目錄：

| 對象 | 規則 |
| :-- | :-- |
| `{{SYNC_ROOT}}/backups/*` | 超過保留期就刪 |
| `~/agent-sync-backup-*`（chezmoi checkpoint 備份） | 超過保留期就刪 |
| `__pycache__` | 一律刪（下次執行自動重生） |
| `.DS_Store` | 一律刪（Finder metadata） |
| 執行中 Agent 的沙盒 | 超過保留期就刪，**只清當前這一個 Agent** |

### 為什麼只清當前 Agent

三個 Agent 各自有自己的暫存狀態。刪掉另一個 Agent 的狀態時，那個 Agent 可能正在跑，
會弄壞進行中的 session。所以 `--agent auto`（預設）只清偵測到正在執行的那一個；
`--agent all` 存在但必須明確指定。當前 session 的檔案一律跳過，不看年齡。

偵測依據：`CLAUDECODE`／`CLAUDE_CODE_SESSION_ID` → Claude，`CODEX_HOME` 或 `AI_AGENT` 含 codex →
Codex，`AI_AGENT` 含 antigravity／gemini → AntiGravity。判斷不出來就不清任何沙盒。

### 各 Agent 的白名單

只清可重生的暫存狀態，其餘一律不碰：

| Agent | 會清 |
| :-- | :-- |
| Claude `~/.claude` | `backups/.claude.json.backup.*`、`shell-snapshots/`、`session-env/`、`telemetry/`、`tasks/`、`sessions/` |
| Codex `~/.codex` | `.codex-global-state.json.bak`、`.tmp/`、`ambient-suggestions/`、`config.toml.bak*` |
| AntiGravity `~/.gemini/antigravity` | `brain/`（當前 conversation 除外） |

**明確排除，因為裡面是成品或耐久資料**：

- `~/.codex/generated_images`、`audio-to-md`、`doc-to-md`、`vlm-to-md`、`attachments`、
  `dictation-history` —— 這些是產出，不是暫存
- `~/.codex/sessions` 與 `archived_sessions` —— `memories/` 的 rollout summaries 用 id 引用這些逐字稿。
  2026-08-27 實測確認 `MEMORY.md` 引用的一份逐字稿現在就在 `archived_sessions/`。
  要清必須明確加 `--include-codex-archives`（可釋出約 2.4G，但會斷開記憶的稽核軌跡）
- `~/.claude/projects` —— 逐字稿與助手記憶目錄
- 任何 runtime、模型、快取、憑證、設定與 symlink

白名單有自動檢查：實測三個 Agent 的 glob 觸及的頂層項目與 28 個受保護項目零交集。

```bash
# 只清當前執行中的 Agent（預設）
python3 "$PRUNE" --sync-root "{{SYNC_ROOT}}" --apply

# 指定某一個；或完全不碰沙盒
python3 "$PRUNE" --sync-root "{{SYNC_ROOT}}" --agent codex --apply
python3 "$PRUNE" --sync-root "{{SYNC_ROOT}}" --agent none --apply

# 連 Codex 逐字稿封存一起清（會斷開 memories 的引用）
python3 "$PRUNE" --sync-root "{{SYNC_ROOT}}" --agent codex --include-codex-archives --apply
```

`skills/`、`memories/`、`knowledge/`、`100_Todo/` 與任何 git 工作樹都不在範圍內。目錄年齡取「內部最新的 mtime」，所以最近被動過的備份不會因為建立日期舊而被誤刪。

### 孤兒媒體：提出決策，不代為處置

2026-08-26 發現一個名為 `cleanup` 的備份裡，存著 49 張生成圖的**唯一副本**——當初「清理」把成品移出 live 位置後沒有放回去，備份事實上變成正本。照字面清備份就會永久損失。

因此刪除 `backups/` 內任何項目之前，腳本會先建立 live 媒體索引，把備份裡的每個媒體檔拿去比對。**同名且同大小**在備份區以外存在，才算有副本。

比不到副本的項目，腳本**不會替你決定**——不刪，也不會就這樣永遠擋著變成堆積，而是列為待決策，等一個明確的答覆：

| 答覆方式 | 意思 |
| :-- | :-- |
| `--interactive` | 逐一詢問，一次問一個（直接按 Enter 是保留） |
| `--approve-delete NAME` | 不用互動，直接同意刪除指定的那一個 |
| `--keep-orphans` | 本次全部保留 |
| `--allow-orphan-media` | 本次全部刪除 |

沒有答覆時就報 `PENDING` 並原地保留，所以無人看顧的收工掃描既不會偷刪、也不會擅自替你結案。

收工 checkpoint 的輸出會直接把待決策項目推到你面前：

```text
PRUNE PRUNED=0 FREED=0B KEPT=4 PENDING=1
  ORPHAN-MEDIA  backups/_t  (26.2d, 2.9K)
PRUNE 需要你決定去留，收工不會代為處理。逐一詢問：
  python3 ".../prune-session-artifacts.py" --sync-root "{{SYNC_ROOT}}" --interactive --apply
```

手動執行時，結尾會列出每個待決項目的 `open` 指令讓你先看內容，再附上三種處理方式的完整指令。

互動提示長這樣，直接按 Enter 等於保留：

```text
  ORPHAN-MEDIA  backups/carousel-renders.bak  (26.2d, 900K)
                  7 個媒體檔在備份區以外找不到同名同大小的副本：
                  - carousel-01.jpg
                  刪除 carousel-renders.bak？ [d]刪除 / [k]保留(預設) / [D]全部刪除 / [K]全部保留 >
```

沒有可用終端機時（例如被包在自動化流程裡），`--interactive` 不會假裝問過，而是照樣報 `PENDING` 留待下次。

### 手動執行

```bash
PRUNE="{{SYNC_ROOT}}/skills/cross-device-sync/scripts/prune-session-artifacts.py"

# 預設 dry run，只列出會刪什麼，不動任何檔案
python3 "$PRUNE" --sync-root "{{SYNC_ROOT}}"

# 確認後才實際刪除
python3 "$PRUNE" --sync-root "{{SYNC_ROOT}}" --apply

# 逐一處理待決策項目
python3 "$PRUNE" --sync-root "{{SYNC_ROOT}}" --interactive --apply

# 改保留期；停用整個清理
python3 "$PRUNE" --sync-root "{{SYNC_ROOT}}" --days 30 --apply
bash "$CHECKPOINT" --phase shutdown --sync-root "{{SYNC_ROOT}}" --no-prune
```

checkpoint 也接受 `--prune-days N`。開工階段不會執行清理，只有收工會。

## 實際踩坑紀錄（2026-07-20～2026-07-21 驗證）

- Homebrew 第一次執行可能先自動更新，數分鐘沒有明顯輸出；不要因安靜就重複啟動另一個安裝程序。
- `chezmoi init --promptString` 配對的是 template 顯示給使用者的 prompt 文字，不是 `.chezmoi.toml.tmpl` 裡的 key。配錯時 headless shell 會嘗試開 `/dev/tty`，出現 `device not configured`。
- installer 內的 `CHEZMOI_SOURCE` 只是腳本變數，不是 chezmoi 原生全域環境變數。直接驗證非預設 source 時要明確傳 `chezmoi --source <path> ...`。
- 原有正確 symlink 可以保留；chézmoi 管的是「如何重建」，不是強迫把內容搬走。實體檔或指向別處的 symlink 一律先備份與人工判斷。
- Agent CLI 沒安裝不等於不能建立入口；入口與 Agent 本體安裝應分開處理，登入憑證更不能跟著同步。
- Gemini 官方首頁雖列出 `brew install gemini-cli`，但 2026-07-21 的 Homebrew formula 已標示為上游不支援並排定停用；新安裝改走 Google 官方部署文件的 `npm install -g @google/gemini-cli@latest`，不要改裝成不同產品的 CLI。
- 在離線測試 source 對已管理 symlink 重跑 `chezmoi add --template-symlinks` 時，chezmoi 警告會「remove template attribute」；無 TTY 環境隨後失敗為 `could not open a new TTY`。這證實既有 templates 不應在每次收工重新 add。
- `chezmoi update` 本質上會更新 source 並 apply；因此不應在 source 尚無 commit／remote 或 worktree 不乾淨時自動執行。checkpoint 把這三個條件收成機器可驗證的 gate。
- 把整份 zsh／bash profile 當一般 template 會覆蓋現有 key loader、Homebrew 或 alias。改用四個 `modify_` scripts，只替換 `agent-python-tools` 標記區塊；標記不完整或重複時停止。
- venv 不能可靠跨 OS、CPU、Python ABI 或 home path 搬移。Item 34 每機重建 runtime，Item 16 只管理中立 bridge 與 PATH loader。
- Agent 對話通常在啟動時取得 PATH；安裝後要開新對話／終端，或 source `{{HOME}}/.config/agent-tools/python-tools.env`。
- 只在 `.zshenv` prepend PATH 仍可能被後續 `.zprofile` 的 Homebrew／user Python 設定蓋到後面，導致同名舊指令先被找到。四個 profile 都載入同一個 idempotent env loader；loader 會移除重複 bridge 路徑再放回 PATH 最前面。

## 舊版手動搬移流程（只供既有安裝遷移參考）

以下 Step 2–6 保留給已經依舊版建立實體 `{{CODEX_HOME}}/skills` 的使用者理解遷移原理。新安裝與新電腦一律使用上面的 chezmoi bootstrap，不要手動拆開執行。

## Step 2：確認目前 skills 不是 symlink

```bash
if [ -L "{{CODEX_HOME}}/skills" ]; then
  echo "目前已經是 symlink：$(readlink "{{CODEX_HOME}}/skills")"
else
  echo "目前是實體資料夾，可以繼續"
fi
```

如果已經是 symlink，先不要重跑後續步驟。請先確認它是不是已經指向你要的雲端資料夾。

## Step 3：確認雲端目標資料夾

```bash
mkdir -p "{{SYNC_ROOT}}"
ls -la "{{SYNC_ROOT}}"
```

如果 `{{SYNC_ROOT}}/skills` 已存在，先檢查裡面是不是你要保留的 skills。不要直接覆蓋。

```bash
if [ -e "{{SYNC_ROOT}}/skills" ]; then
  echo "目標已存在，請先檢查：{{SYNC_ROOT}}/skills"
  exit 1
fi
```

## Step 4：建立備份、複製、改 symlink

這一步會改動 `{{CODEX_HOME}}/skills`。請完整執行，不要拆開跳步。

```bash
set -e

SOURCE="{{CODEX_HOME}}/skills"
ROOT="{{SYNC_ROOT}}"
TARGET="$ROOT/skills"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="{{BACKUP_ROOT}}/codex-backup-$STAMP"
OLD="$SOURCE.before-symlink-$STAMP"

if [ ! -d "$SOURCE" ] || [ -L "$SOURCE" ]; then
  echo "SOURCE_NOT_REAL_DIR:$SOURCE"
  exit 1
fi

if [ -e "$TARGET" ]; then
  echo "TARGET_ALREADY_EXISTS:$TARGET"
  exit 1
fi

mkdir -p "$BACKUP" "$ROOT"
cp -a "$SOURCE" "$BACKUP/skills"
cp -a "$SOURCE" "$TARGET"
mv "$SOURCE" "$OLD"
ln -s "$TARGET" "$SOURCE"

echo "BACKUP=$BACKUP"
echo "OLD=$OLD"
echo "TARGET=$TARGET"
echo "LINK=$(readlink "$SOURCE")"
```

## Step 5：驗證

```bash
test -L "{{CODEX_HOME}}/skills" && echo "skills is symlink"
test -d "$(readlink "{{CODEX_HOME}}/skills")" && echo "target exists"
find "$(readlink "{{CODEX_HOME}}/skills")" -maxdepth 2 -name SKILL.md -not -path "*/.system/*" -print | wc -l
test -f "{{SYNC_ROOT}}/skills/cross-device-sync/SKILL.md" && echo "cross-device-sync readable"
```

合理結果：

- `skills is symlink`
- `target exists`
- skill 數量大於 0
- `cross-device-sync readable`

注意：`find "{{CODEX_HOME}}/skills"` 在某些系統上不會跟進 symlink，所以檢查數量時要用 `readlink` 取得實體目標。

## Step 6：第二台電腦怎麼接

第二台電腦登入同一個雲端帳號，等 `{{SYNC_ROOT}}/skills` 同步完成後：

```bash
set -e

SOURCE="{{CODEX_HOME}}/skills"
TARGET="{{SYNC_ROOT}}/skills"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="{{BACKUP_ROOT}}/codex-backup-$STAMP"

if [ ! -d "$TARGET" ]; then
  echo "TARGET_MISSING:$TARGET"
  exit 1
fi

if [ -e "$SOURCE" ] && [ ! -L "$SOURCE" ]; then
  mkdir -p "$BACKUP"
  cp -a "$SOURCE" "$BACKUP/skills"
  mv "$SOURCE" "$SOURCE.before-symlink-$STAMP"
fi

if [ -L "$SOURCE" ]; then
  rm "$SOURCE"
fi

ln -s "$TARGET" "$SOURCE"
test -f "$SOURCE/cross-device-sync/SKILL.md" && echo "skills symlink ready"
```

每台電腦的 Codex、Claude、AntiGravity 都需要各自安裝與登入；不同步任一 Agent 的 `auth.json`、token、cookie、OAuth session 或 local state。

## 回復方式

如果改完後 Codex 讀不到 skills，先找剛才輸出的：

```text
BACKUP=...
OLD=...
```

最安全的回復方式：

```bash
rm "{{CODEX_HOME}}/skills"
mv "{{CODEX_HOME}}/skills.before-symlink-YYYYMMDD-HHMMSS" "{{CODEX_HOME}}/skills"
```

如果 `before-symlink` 不在了，才使用 `{{BACKUP_ROOT}}/codex-backup-YYYYMMDD-HHMMSS/skills` 還原。

## 下載者安全規則

- 不要同步整個 `{{CODEX_HOME}}`。
- 不要同步 `{{CODEX_HOME}}/python-tools` 的 venv；只同步可重建腳本，並讓 chezmoi 管理中立 bridge／loader。
- 不要同步 `auth.json`、token、`.env`、sqlite、logs、sessions、cache。
- 全域 skill 主版本固定是 `{{SYNC_ROOT}}/skills`；Codex、Claude、AntiGravity 只使用 chezmoi 管理的原生入口，專案 skill 固定放 `<project-root>/000_Agent/skills`。
- 不要把私密 skills、個人記憶或草稿放進 public repo。
- 先備份，再 symlink。
- 改完後重開正在使用的 Agent 對話或 App。

## 驗收紀錄範本

完成後請記錄自己的結果：

```text
{{CODEX_HOME}}/skills
→ {{SYNC_ROOT}}/skills

BACKUP={{BACKUP_ROOT}}/codex-backup-YYYYMMDD-HHMMSS
OLD={{CODEX_HOME}}/skills.before-symlink-YYYYMMDD-HHMMSS
RESULT=<可讀到的自訂 skill 數量與抽測結果>
```

## 最終檢查清單

- [ ] `{{CODEX_HOME}}/skills` 是 symlink。
- [ ] `readlink "{{CODEX_HOME}}/skills"` 指向 `{{SYNC_ROOT}}/skills`。
- [ ] `{{CLAUDE_HOME}}/CLAUDE.md` 與 `{{CLAUDE_HOME}}/skills` 指向共享主版本（Claude 未安裝也先準備）。
- [ ] `{{GEMINI_HOME}}/GEMINI.md` 與 `{{GEMINI_HOME}}/config/skills` 指向共享主版本（AntiGravity 未安裝也先準備）。
- [ ] `{{HOME}}/.local/share/agent-tools/python-tools` 指向本機 `{{PYTHON_TOOLS_HOME}}`，不是雲端 runtime。
- [ ] `{{HOME}}/.config/agent-tools/python-tools.env` 存在，`.zshenv`、`.zprofile`、`.profile`、`.bash_profile` 各只有一組完整標記。
- [ ] fresh shell 的 `command -v python-tools-python` 指向中立 bridge；Codex、Claude、AntiGravity 呼叫相同 wrapper 名稱。
- [ ] `chezmoi status` 為空，`chezmoi doctor` 沒有功能性錯誤。
- [ ] `{{SYNC_ROOT}}/skills` 內有自訂 skills。
- [ ] `{{SYNC_ROOT}}/skills/cross-device-sync/SKILL.md` 可讀。
- [ ] 本機備份資料夾存在。
- [ ] 未同步整個 `{{CODEX_HOME}}`。
- [ ] 未同步任何 token、憑證、`.env`、sqlite、logs、sessions。
- [ ] chezmoi source 只有 templates，沒有 token、auth、session、cache 或私密資料。
- [ ] 開新 Agent 對話後，所選 Agent 可讀共享規則與 skills。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`cross-device-sync`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- cross-device-sync ----
mkdir -p "{{SYNC_ROOT}}/skills/cross-device-sync"
# cross-device-sync/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/SKILL.md" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SKILL_MD_0E95F5A366'
---
name: cross-device-sync
description: "觸發：跨裝置同步、換新電腦、chezmoi、全域 skills、core-rules、助手資料或 GitHub 備份的安裝與稽核。"
metadata:
  short-description: Bootstrap and verify cross-agent portability
---

# Cross-Device Sync

Use this skill to make the user's AI-agent setup portable across devices without binding rules, skills, memory, or bootstrap logic to one machine or one vendor-specific app folder.

The durable assets remain agent-neutral where possible. Each agent uses its own supported adapter entrypoints:

- Codex: `$CODEX_HOME/AGENTS.md` and `$CODEX_HOME/skills`, or `~/.codex/...`
- Claude Code: `$CLAUDE_HOME/CLAUDE.md` and `$CLAUDE_HOME/skills`, or `~/.claude/...`
- AntiGravity/Gemini: `~/.gemini/GEMINI.md` and `~/.gemini/config/skills`; older `~/.gemini/config/AGENTS.md` and `plugins/codex/skills` may remain as compatibility aliases during migration
- Chezmoi source state: `~/.local/share/chezmoi` by default; it manages entrypoint templates and symlinks, not the shared content itself
- Portable global rules: `ASSISTANT_ROOT/core-rules.md` or `SYNC_ROOT/core-rules.md`; `$CODEX_HOME/AGENTS.md` may be a symlink entrypoint to that file
- Custom global skill source: `SYNC_ROOT/skills`; expose the same package source through Codex, Claude, and AntiGravity native skills entrypoints
- Shared local Python command surface: `~/.local/share/agent-tools/python-tools/bin`; it is a neutral symlink bridge to the device-local runtime, normally `$CODEX_HOME/python-tools`, and all three Agents invoke the same wrapper names
- Shared shell loader: `~/.config/agent-tools/python-tools.env`; chezmoi inserts an idempotent source block into `.zshenv`, `.zprofile`, `.profile`, and `.bash_profile` without owning the rest of those files
- Project rules: `AGENTS.md`
- Optional assistant data-layer root: `ASSISTANT_ROOT`
- Optional assistant global layer: `ASSISTANT_ROOT`, containing `skills/`, `memories/`, `workflows/`, and `knowledge/`
- Optional assistant local work/reference layers: `100_Todo/` and `200_Reference/` under the selected assistant or project root
- Optional Obsidian vault: `OBSIDIAN_VAULT`
- Optional project cockpit: `PROJECT_LIBRARY/<project-name>/專案工作流程.md`

This user's current defaults are documented in the root `README.md`; treat them as examples to replace, not universal paths.

## Non-Negotiables

- The default profile always manages Codex, Claude, and AntiGravity entrypoints, including future-ready entrypoints when an app is not installed yet. Keep each agent's native config format separate and do not copy tool-specific commands, hooks, MCP config, or delegation formats literally.
- Do not move, symlink, delete, or overwrite the user's existing Codex config, skills, memories, or Obsidian notes without first showing the concrete plan and getting explicit confirmation.
- Always make a timestamped backup before any operation that moves files, rewrites symlinks, changes Git remotes, or edits shared assistant memory.
- Never sync secrets, OAuth tokens, API keys, local credentials, app caches, shell snapshots, or machine-specific state across devices.
- Never sync or copy a Python virtual environment between devices. Rebuild it locally with LazyPack Item 34; let Item 16 manage only its neutral bridge, shell loader, and machine-local runtime path.
- Treat `~/.codex/auth.json`, `~/.codex/sessions/`, `~/.codex/log/`, SQLite state, caches, and local override config as machine-local; never sync or commit them.
- Treat public repos as public. Do not put private backups, credentials, private memory, drafts, or personal logs into tracked project files.
- Prefer the user's established project folder and knowledge cockpit pattern unless they choose another sync route.
- Share durable Markdown assets such as `core-rules.md`, documented workflows, and portable skill packages across all three agents; do not symlink incompatible app config files together.
- Convert external agent global-setting guides into this portability model instead of creating a separate global-settings skill.

## Chezmoi And Symlink Roles

- Cloud storage or Git synchronizes durable content. A symlink exposes that content at an agent's live path.
- Chezmoi installs, recreates, templates, audits, and repairs those live entrypoints on each device. It does not replace the cloud sync provider.
- Keep `SYNC_ROOT` and `pythonToolsHome` machine-specific in the local chezmoi config. Store only `{{ .syncRoot }}` and `{{ .pythonToolsHome }}` templates in the source state so account-specific cloud paths and runtime locations do not enter a portable dotfiles repo.
- A local chezmoi source repo may remain uncommitted while testing. `chezmoi doctor` will report a dirty working-tree warning until the user explicitly chooses a private remote and authorizes commit/push.
- Use `scripts/bootstrap-agent-sync.sh` for deterministic audit/apply behavior on macOS, Linux, or WSL. Windows native users should install chezmoi with WinGet and run the equivalent documented commands; symlinks may require Developer Mode or an elevated shell.

## Startup And Shutdown Checkpoint

Use `scripts/session-sync-checkpoint.sh` from all three Agents so the user does not need to restate the chezmoi policy for every task.

Startup command:

```bash
"{{SYNC_ROOT}}/skills/cross-device-sync/scripts/session-sync-checkpoint.sh" \
  --phase startup \
  --sync-root "{{SYNC_ROOT}}" \
  --update
```

Shutdown command:

```bash
"{{SYNC_ROOT}}/skills/cross-device-sync/scripts/session-sync-checkpoint.sh" \
  --phase shutdown \
  --sync-root "{{SYNC_ROOT}}"
```

Policy:

- Both phases run the bootstrap dry-run and `chezmoi status`.
- Startup may run `chezmoi update` automatically only when the source has at least one commit, a configured remote, and a clean working tree. The script backs up all managed Agent entrypoints first. Otherwise update is a safe no-op and reports the reason once.
- Shutdown does not pull or apply remote changes.
- Agents that do not install a shared MCP should remove it from `required_everywhere`; otherwise every checkpoint reports it missing.
- `scripts/prepare-history-scrub.sh` (with `scrub-history.pl`) prepares and verifies a history rewrite that removes unwanted wording from a branch, in a throwaway clone. It never pushes; force-push and `reset --hard` stay with the repository owner.
- Both phases end with `scripts/audit-agent-parity.py` (read-only). It checks the MCPs listed in `assets/agent-mcp-parity.json` `required_everywhere` exist in Claude (`~/.claude.json`, `~/.claude/settings.json`), Codex (`config.toml` `mcp_servers`) and AntiGravity (`~/.gemini/config/mcp_config.json`); that Codex plugins listed under `duplicate_codex_plugins` are disabled; that no `AGENTS.override.md` sits in `CODEX_HOME` or between the project root and its git root; and which permission mode the Codex desktop menu stores in `CODEX_HOME/.codex-global-state.json` (`custom` follows `config.toml`; any preset replaces its approval and sandbox settings and is reported as `overrides_config=yes`). It also warns (never fails) about project-level skills in `.claude/skills`, `.agents/skills` or `000_Agent/skills` that share a name with a global skill (`SKILL_DUP`; pass intentional mirrors with `--allow-skill-dup a,b`), about `~/.gemini/antigravity/mcp_config.json` differing from `~/.gemini/config/mcp_config.json` (`AGY_MCP_DUP`), and lists cloud-sync conflict copies under the sync root such as `name 2.md` or `name (1).md` next to `name.md` (`DRIVE_CONFLICTS`; listed only, never deleted; resolve each by comparing with the original first). It prints server and mode names only, never URLs, args or env. Add a new shared MCP to `required_everywhere` only after all three adapters are configured.
- The checkpoint also runs `scripts/apply-agent-guardrails.py` in verify mode and prints its summary lines (`CLAUDE drift`, `CODEX block`, `CODEX shell-ban`, `CODEX execpolicy`, `GUARDRAILS_RESULT`); anything but `GUARDRAILS_RESULT=ok` is a blocker to report. Details in `references/agent-guardrails.md`.
- Do not run `chezmoi add` on existing managed rule, skill, Python bridge, environment-loader, or profile-modifier entries. An isolated test confirmed that adding an existing managed symlink can remove its template attribute; in a headless Agent it may also attempt `/dev/tty`. That would replace portable template state with a machine-specific path.
- `chezmoi add` is only for a genuinely new approved entrypoint. Extend the bootstrap whitelist and create its portable template first, back up the destination, then inspect the source diff and rerun the checkpoint. Changes inside `{{SYNC_ROOT}}` or the local Python runtime do not need `chezmoi add` because their own installers/sync channels own that content.
- Project session state is separate from machine bootstrap: `startup-sync` always reads project-root `HANDOFF.md`; `shutdown-sync` always creates or refreshes it.

### Agent execution notes

- Shared steps: all three Agents call the same checkpoint script and use the same handoff fields and safety gates.
- Codex adapter: run through the available terminal; Codex sandbox must allow the narrow chezmoi config/source and managed entrypoint paths.
- Claude adapter: run the same script through Claude's terminal environment; when no local terminal is available, use the project's normal shell and return the checkpoint output to Claude.
- AntiGravity adapter: run the same script through the local shell; verify the Gemini entrypoints listed by the bootstrap dry-run.
- Shared Python adapter: all three Agents call `python-tools-python`, `audio-to-md`, `doc-to-md`, and any other installed wrapper by the same command name. If an Agent shell does not load user profiles, source `~/.config/agent-tools/python-tools.env` or use the neutral bridge's absolute `bin` path.
- Fallback: run `bootstrap-agent-sync.sh --dry-run`, `chezmoi status`, and the guarded Git-source checks manually without changing the policy.
- Verification: every selected Agent entrypoint resolves to `SYNC_ROOT`, the neutral Python bridge resolves to the device-local runtime, a fresh shell discovers `python-tools-python`, `chezmoi status` is clean or its differences are reported, and `HANDOFF.md` matches live project state.

## LazyPack Public Packaging Policy

Use this route whenever the user asks to package, publish, mirror, or update a LazyPack item, portable installer, public README, embedded skill installer, setup script, template, or cross-agent installation guide.

Public packaging rules:

1. Never expose the author's real local installation directories, cloud-account mount paths, vault paths, user names, email addresses, repository checkout paths, or machine-specific tool homes in public LazyPack content.
2. Use placeholders in public Markdown, embedded shell/Python scripts, templates, README tables, and Obsidian mirrors. Common placeholders include:
   - `{{HOME}}`
   - `{{CODEX_HOME}}`
   - `{{CLAUDE_HOME}}`
   - `{{GEMINI_HOME}}`
   - `{{GEMINI_CONFIG}}`
   - `{{CHEZMOI_SOURCE}}`
   - `{{SYNC_ROOT}}`
   - `{{GLOBAL_RULES}}`
   - `{{SETUP_REPO}}`
   - `{{ANTIGRAVITY_SETUP_REPO}}`
   - `{{OBSIDIAN_VAULT}}`
   - `{{OBSIDIAN_PROJECTS}}`
   - `{{SECRETS_DIR}}`
   - `{{LOCAL_BIN}}`
   - `{{DOWNLOADS_DIR}}`
   - `{{LOCAL_FILE_PATH}}`
3. In executable installers, prefer environment variables with safe defaults over hardcoded public paths. Runtime code may compute a real local path internally, but it must not print the full path unless the user is running a private local diagnostic and has asked for it.
4. Public examples must be provider-neutral. Use descriptions such as "your cloud-synced folder" instead of embedding a real Google Drive, iCloud, Dropbox, OneDrive, or account-specific path.
5. Any LazyPack item that introduces placeholders must either link to the LazyPack README placeholder table or include a focused local table for the new variables.
6. Before finishing, scan the public packaging scope for real-path residue. At minimum check LazyPack Markdown, public README files, setup scripts, templates, and embedded installer code for:
   - real user home paths
   - cloud account identifiers
   - email-address mount paths
   - literal tilde-style Codex or Gemini config homes shown as public install instructions instead of placeholders
   - absolute user-home examples
7. When reporting completion for public packaging work, explain the placeholders used, but do not expand them to the author's actual local paths.

Private project notes may record verification results, but public LazyPack content must remain portable and machine-neutral.

## Workflow

1. Read local rules:
   - Current project `AGENTS.md`
   - Secondbrain `AGENTS.md` if Obsidian notes are involved
   - `arry-assistant` skill if personal assistant data is involved
2. Inventory current state before proposing changes:
   - `$CODEX_HOME/config.toml` or `~/.codex/config.toml`
   - `$CODEX_HOME/AGENTS.md` and its symlink target; if portability is intended, the target should be `ASSISTANT_ROOT/core-rules.md` or `SYNC_ROOT/core-rules.md`
   - `$CODEX_HOME/skills` or `~/.codex/skills`
   - `$CODEX_HOME/memories` or `~/.codex/memories` if memory portability is in scope
   - project `AGENTS.md` files that should travel with each project
   - relevant Obsidian cockpit notes
3. Confirm the machine and sync context briefly in Traditional Chinese; do not ask the user to choose among the three required agents:
   - device mix: one computer, multiple Macs, Mac plus Windows, Windows/Linux first, or custom
   - preferred sync channel: Google Drive, iCloud, Dropbox, OneDrive, GitHub only, or let Codex recommend
   - backup/versioning preference: private GitHub repo, public repo with strict ignores, local backup only, or decide later
   - health-check frequency: manual, weekly, or scheduled
4. Recommend a route and wait for explicit approval before state changes.
5. After approval, implement in small reversible steps:
   - run `scripts/bootstrap-agent-sync.sh --sync-root <path> --dry-run`
   - install chezmoi only when missing and explicitly approved; prefer the official package-manager route
   - create timestamped backups
   - initialize or reuse the approved chezmoi source state without adding a remote, commit, or push automatically
   - keep `SYNC_ROOT` in machine-local chezmoi config data and agent adapters in portable templates
   - apply the Codex, Claude, and AntiGravity rule/skill entrypoint symlinks; create future-ready parent folders even when a corresponding app is not installed yet
   - keep the Python virtual environment local, then expose its `bin` directory through the neutral bridge and idempotent shell loader shared by all three Agents
   - create `.gitignore` before any Git add
   - create a health-check script if useful
   - create or update a migration note
6. Verify:
   - paths exist
   - `chezmoi status` is empty after apply
   - `chezmoi doctor` has no functional failures; an uncommitted source warning is acceptable until private versioning is approved
   - symlink targets exist if symlinks were used
   - ignored files are actually ignored
   - no secrets or machine-local state are staged
   - Codex skill frontmatter still validates if skills were moved or created
   - Codex, Claude, and AntiGravity use their native global skill entrypoints; `SYNC_ROOT/skills` remains the shared package source, and project-local skills remain under the project's documented path
   - all three Agent shells discover the same Python wrapper commands without duplicating the runtime; a missing local runtime is reported as the Item 34 dependency
7. Report exact paths changed for private local work. For public LazyPack or portable packaging work, report placeholder names and verification results without expanding the author's real local paths.

## Multi-Agent Compatibility Audit

Use this route when the user asks whether the three agents can use the same setup, whether another runtime should read the same memory/rules, or whether a single-agent guide should be merged into this portability workflow.

Default behavior:

1. Audit first; do not modify files.
2. Treat `SYNC_ROOT/core-rules.md` as the cross-agent global rules source of truth.
3. Treat `$CODEX_HOME/AGENTS.md` as Codex's symlink entrypoint to that file.
4. Keep app-specific config files separate; convert settings formats instead of sharing them directly.
5. Classify each asset as portable, convertible, local-only, or unsafe-to-sync.
6. Produce a report with risks, recommended changes, and confirmation gates.

Read `references/multi-agent-compatibility.md` for the detailed checklist and report template.

## Cross-Agent Global Settings

Use this route when the user provides an AI Agent global settings guide, asks where a global rule belongs, wants Codex / Claude Code / OpenCode / AntiGravity-Gemini to share policy safely, or mentions dotfiles/chezmoi for AI settings.

Default behavior:

1. Treat `core-rules.md` as the durable shared policy source where appropriate.
2. Keep each agent's live config entrypoint separate; do not symlink incompatible config formats together.
3. Convert app-specific rules into portable Markdown policy, references, or LazyPack content.
4. Keep secrets, OAuth, sessions, cookies, local state DBs, and full private config contents out of repos and public notes.
5. Keep the deterministic chezmoi/bootstrap installer in this skill and LazyPack Item 16; project lifecycle behavior remains in Item 10.

Read `references/global-settings-spec.md` for the converted policy, path map,
the shared STT/TTS provider order, voice-reply boundary, and speech-input
assumption boundary.

## Three-Agent Portability Map

Use this mapping when converting a single-agent source guide:

| Source guide concept | Shared package and native adapters |
|---|---|
| Source-specific global skills path | `SYNC_ROOT/skills`, exposed through `$CODEX_HOME/skills`, `$CLAUDE_HOME/skills`, and `$GEMINI_CONFIG/skills` |
| Source-specific global or project rule file | `AGENTS.md` for canonical project rules, `core-rules.md` for portable global rules, and thin native adapters such as Claude's `CLAUDE.md` |
| Global agent rules shared across tools | `ASSISTANT_ROOT/core-rules.md` or `SYNC_ROOT/core-rules.md`, with native symlink entrypoints for all three agents |
| Source-specific command shortcuts | Agent Skills metadata, natural-language triggers, and a documented native invocation for each agent when syntax differs |
| Source-specific delegation format | Shared task boundaries plus the active agent's supported delegation or validation mechanism |
| Source-specific memory folder | `SYNC_ROOT/memories` as durable source; any native memory hook is an adapter and must not fork the data |
| `000_Agent` from source kit | Project-local assistant layer only; this user's global assistant layer is `ASSISTANT_ROOT` with `memories/`, `workflows/`, `knowledge/`, and `skills/` |
| Source-specific credentials/local state | Do not sync; each device logs in independently |

For the Codex adapter, keep `~/.codex/memories` as the symlink to `SYNC_ROOT/memories` and
set `[features] memories = false`, `generate_memories = false`, and `use_memories = false` in
the device-local `config.toml`. Codex (as last tested; re-test after upgrades) rejects a symlink memory root during
native memories startup. The portable four-tier memory remains active through `arry-assistant`,
`startup-sync`, and `shutdown-sync`; never replace it with a second local memory directory.

## Sync Route Guidance

- Apple-only multi-device setup: iCloud can work, but verify paths and symlink behavior carefully.
- Mac plus Windows or Android-heavy setup: Google Drive or Dropbox is usually more predictable.
- Windows/Linux-first setup: Google Drive, OneDrive, Dropbox, or GitHub-only depending on existing habits.
- Single computer: focus on portability backup and migration docs; real-time sync may be unnecessary.
- Existing personal-assistant workflows: prefer the user's already-established sync provider and project cockpit pattern.

## What To Sync

Usually portable:

- custom global skill packages under `SYNC_ROOT/skills`, excluding agent-managed system/bundled packages
- portable global operating rules in `ASSISTANT_ROOT/core-rules.md` or `SYNC_ROOT/core-rules.md`, so other AI agents can read the same rule file
- reusable project rules and templates
- personal assistant durable references and reusable memory under `ASSISTANT_ROOT/memories` and `ASSISTANT_ROOT/workflows`, when the user explicitly wants that layer synced
- migration docs, health-check scripts, and setup notes

Usually not portable:

- tokens, OAuth files, credentials, API keys, `.env`
- `$CODEX_HOME/auth.json`, `$CODEX_HOME/sessions/`, `$CODEX_HOME/log/`, `$CODEX_HOME/*.sqlite*`, and `$CODEX_HOME/config.local.toml`
- per-device local settings
- caches, telemetry, shell snapshots, conversation state
- generated temp files and logs unless the user explicitly wants archival logs

## Reference

When more detail is needed:

- Read `references/codex-playbook.md` before executing a real cross-device setup, audit, repair, GitHub backup, health-check script, or migration-manual task. It contains the full Codex-converted Section A-G workflow, routes, templates, checks, pitfalls, and FAQ.
- Read `references/multi-agent-compatibility.md` before checking whether Codex settings, global rules, skills, memory, MCP, prompts, hooks, or project rules can be used by other AI agents.
- Read `references/global-settings-spec.md` before converting a cross-agent global settings guide, voice reply rule, speech-input assumption, or dotfiles/chezmoi AI config policy into this setup.
- Read `references/source-adaptation.md` when you need to understand how external assistant setup material was converted into shared packages and native adapters.
- Read `references/agent-execution-compatibility.md` before adding or reviewing an Agent-specific connector, plugin, MCP, image tool, sandbox, model, or script branch, or Codex `writable_roots`.
- Read `references/agent-guardrails.md` before changing `assets/agent-guardrails.json`, running `scripts/apply-agent-guardrails.py`, editing Claude `permissions.deny` or Codex `default.rules`, or explaining why commit and push no longer prompt.
- Read `references/shared-agent-helpers.md` when the user wants the device-and-time hook (`scripts/agent-context-hook.py`), a quota monitor across the three agents, to steer an agent from a phone, or to set up a scheduled run in any of the three agents.
- Run `python3 scripts/audit-agent-compatibility.py --root <path> [...]` to catch exclusionary or single-agent-default wording before syncing LazyPack and Obsidian mirrors.
- Run `scripts/bootstrap-agent-sync.sh --help` before a real first-install/bootstrap execution. Always audit with `--dry-run` before `--apply`.
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SKILL_MD_0E95F5A366

# cross-device-sync/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/agents/openai.yaml" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_AGENTS_OPENAI_YAML_DEB9755D27'
display_name: Cross-Device & Agent Sync
short_description: Bootstrap Claude, Codex, and AntiGravity portability.
default_prompt: Use $cross-device-sync to audit or bootstrap a safe chezmoi-managed cross-device and cross-agent setup.
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_AGENTS_OPENAI_YAML_DEB9755D27

# cross-device-sync/assets/agent-guardrails.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/assets/agent-guardrails.json")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/assets/agent-guardrails.json" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_ASSETS_AGENT_GUARDRAILS_JSON_3CA8879092'
{
  "_comment": "跨 Agent 危險指令防護的可攜主版本。零本機絕對路徑，可直接跨機器套用。本檔隨 cross-device-sync skill 發布（assets/），LazyPack Item 16 會完整內嵌。修改後三個 Agent 必須一起同步並雙向實測（見 knowledge/prompt-defense-baseline.md §4.2）。",
  "_updated": "2026-11-29",
  "forbidden": {
    "_comment": "絕對不執行。Claude 寫入 permissions.deny；Codex 寫入 rules/default.rules 的 arry-dangerous-rules 區塊。",
    "sudo": [
      "sudo"
    ],
    "chmod_777": [
      "chmod 777",
      "chmod -R 777"
    ],
    "disk": [
      "mkfs",
      "diskutil eraseDisk"
    ],
    "git_history": [
      "git push --force",
      "git push -f",
      "git push --force-with-lease",
      "git reset --hard",
      "git branch -D"
    ],
    "git_clean": [
      "git clean -f",
      "git clean -fd",
      "git clean -fdx",
      "git clean -df",
      "git clean -dfx",
      "git clean -xdf"
    ],
    "git_hook_bypass": [
      "git commit --no-verify",
      "git commit -n"
    ],
    "system": [
      "shutdown"
    ]
  },
  "forbidden_claude_wildcard": {
    "_comment": "只套用到 Claude（permissions.deny 原樣寫入，不加 :*）。補抓旗標不在開頭的寫法，例如 git push origin main --force。Codex prefix_rule 只能比對開頭、不支援萬用字元，因此不產生 Codex 規則。刻意不用 *-f* 這類無空白邊界的寫法，會誤擋 fix-footer 之類的分支名。",
    "git_history_anywhere": [
      "git push * --force*",
      "git push * -f",
      "git push * -f *",
      "git reset * --hard*",
      "git branch * -D",
      "git branch * -D *"
    ],
    "git_hook_bypass_anywhere": [
      "git commit * --no-verify*",
      "git commit * -n",
      "git commit * -n *"
    ]
  },
  "forbidden_claude_paths": {
    "_comment": "只套用到 Claude：完整規則字串原樣寫入 permissions.deny（Read 規則同時擋同一路徑的 Edit／Write，在所有權限模式都生效，含 bypass）。`//**/` 是從檔案系統根目錄起任何深度。deid_outputs 擋去識別化工具產生的對照表與還原版；`_還原_報告.txt` 不符合這些樣式，照常可讀。原檔沒有固定檔名，仍靠 deid 技能的讀檔防護 hook 與判斷層。Codex 的路徑拒讀要在有沙盒的權限設定檔才生效，AntiGravity 沒有 deny 機制，兩者見 known_gaps。2026-11-29 加入。",
    "deid_outputs": [
      "Read(//**/*勿上傳AI*)",
      "Read(//**/*勿上傳AI*/**)",
      "Read(//**/*_還原.*)",
      "Read(//**/*_還原 *)",
      "Read(//**/*_還原(*)"
    ]
  },
  "ask": {
    "_comment": "執行前詢問使用者。Claude 寫入 permissions.ask；Codex 寫成 decision=\"prompt\"。2026-08-26 起 git_publish 清空，commit/push 不再詢問，理由見 excluded。",
    "git_publish": []
  },
  "excluded": {
    "_comment": "刻意不納入，附理由。",
    "rm -rf": "11 個安裝腳本正當使用（doc-to-md、audio-to-md、cli-anything、install_python_tools 等），刪的是 $temp_dir／$STAGING_DIR／venv。無差別擋會弄壞安裝流程。需路徑感知的 hook 才能處理。",
    "dd": "也用於一般檔案複製與測試，誤擋率高。",
    "chmod -R (不含 777)": "chmod -R 755、chmod -R u+x 都是正常操作。2026-08-26 曾因把 -R 當獨立條件而誤擋。",
    "git commit / git push": "2026-08-26 依使用者決定，這兩條 ask 規則整條拿掉。實測發現 Claude 的 permissions.ask 優先權高於 PreToolUse hook 的 allow，無法用自動審核器取代彈窗，只能整條拿掉。core-rules.md 已同步把 commit/push 從 C 級移到 D 級，並在〈commit 與 push 的現行處理〉列出 Agent 執行前仍必須自行完成的檢查（掃金鑰、確認 repo 可見性與分支）。force push、reset --hard、clean -f、branch -D 仍在 forbidden，不受影響。"
  },
  "known_gaps": {
    "_comment": "已知且目前無法修補，需人工留意。",
    "git push origin main --force": "Claude 已由 forbidden_claude_wildcard 補上（2026-09-17 實測）。Codex 仍是前綴比對，--force 不在開頭就抓不到；在 Codex 裡 force push 前需人工確認。",
    "codex_prefix_variants": "Codex 前綴規則擋不到 git -C <dir> push --force、git clean --force／-fx／-xf／-ffd、diskutil eraseVolume／partitionDisk／deleteVolume（2026-12-02 codex execpolicy check 實測沒命中）。補規則屬提案。",
    "antigravity": "AntiGravity 沒有 deny 清單（globalPermissionGrants 只有 allow），但 ~/.gemini/config/hooks.json 的 PreToolUse 回 decision=deny 能擋下工具呼叫（2026-11-29 deid-guard 以 agy -p 假檔實測，見 deid/references/install.md）。目前沒有擋危險指令的 hook，危險指令的防線是 enableTerminalSandbox 與 core-rules.md 判斷層（2026-12-02 更正）。",
    "claude_paths_shell_globs": "forbidden_claude_paths 擋 Claude 內建讀寫工具與直接寫出檔名的 cat／head 這類指令；用萬用字元拼出檔名、或腳本自己開檔的 Bash 指令擋不到（官方文件寫明，2026-11-29 實測 `cat ./b_*` 照樣讀到）。要連 Bash 一起擋得開 Claude 沙盒，屬另一層級的改動；目前由 deid 讀檔防護 hook 與判斷層補。",
    "codex_paths": "Codex 0.172 的權限設定檔（[permissions.<名>.filesystem] 的 \"**/…\" = \"deny\"）可以拒讀路徑，但只在有沙盒的設定下生效；本機 Codex 是 sandbox_mode = danger-full-access，加了也不會擋。要生效得把 Codex 改成有沙盒的權限設定檔，會影響它平常能寫的位置；2026-11-29 使用者決定維持完全存取，所以 Codex 不加拒讀規則，deid 輸出靠讀檔防護 hook 與判斷層。",
    "antigravity_paths": "AntiGravity 沒有路徑拒讀機制；deid 輸出的保護只有 deid 讀檔防護 hook 與判斷層。"
  },
  "apply": {
    "claude": "~/.claude/settings.json → permissions.deny 用 \"Bash(<cmd>:*)\" 格式逐條列，forbidden_claude_wildcard 寫成 \"Bash(<cmd>)\"，forbidden_claude_paths 的完整規則字串原樣寫入；permissions.ask 用 \"Bash(<cmd>:*)\"。--apply 只補主檔的規則，settings.json 裡其他已有的 deny／ask 規則保留；主檔拿掉的規則要手動從 settings.json 刪。",
    "codex": "~/.codex/rules/default.rules → prefix_rule(pattern=[...], decision=\"forbidden\"|\"prompt\")，包在 # >>> arry-dangerous-rules >>> 區塊內。注意值是 forbidden 不是 deny。",
    "antigravity": "無對應機制，不套用。",
    "verify_claude": "在拋棄式目錄實際執行該指令，看是否回 permission denied。",
    "verify_codex": "codex execpolicy check --pretty --rules ~/.codex/rules/default.rules -- <指令>，看 decision 欄。"
  }
}
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_ASSETS_AGENT_GUARDRAILS_JSON_3CA8879092

# cross-device-sync/assets/agent-mcp-parity.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/assets/agent-mcp-parity.json")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/assets/agent-mcp-parity.json" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_ASSETS_AGENT_MCP_PARITY_JSON_EB7A5D714B'
{
  "_comment": "三 Agent MCP 一致性檢查的可攜主版本。required_everywhere 列出 Codex、Claude、AntiGravity 都必須有的 MCP；其他 MCP 各 Agent 可以不同，只列出差異不算失敗。duplicate_codex_plugins 列出與某個 required MCP 同義、必須在 Codex 停用的 plugins。",
  "_updated": "2026-09-17",
  "required_everywhere": ["google-workspace"],
  "duplicate_codex_plugins": {
    "google-workspace": ["gmail@openai-curated", "google-calendar@openai-curated", "google-drive@openai-curated"]
  }
}
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_ASSETS_AGENT_MCP_PARITY_JSON_EB7A5D714B

# cross-device-sync/references/agent-execution-compatibility.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/references/agent-execution-compatibility.md")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/references/agent-execution-compatibility.md" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_REFERENCES_AGENT_EXECUTION_COMPATIBILITY_MD_961557E704'
# Codex / Claude / AntiGravity Execution Compatibility

Use this contract whenever a shared skill or project workflow depends on an Agent-specific tool, config format, permission model, model route, or UI.

## Shared Contract

The three agents must share:

- one task goal and scope;
- one source package under `{{SYNC_ROOT}}/skills` or the project `000_Agent/skills`;
- one input and output contract;
- one safety and approval boundary;
- one project state source: `AGENTS.md`, `HANDOFF.md`, project files, and the Obsidian cockpit when used;
- one verification standard.

Only the execution adapter may vary. A missing native feature is a routing decision, not a reason to drop that agent.

## Required Note Format

Whenever an execution step differs, record it in the same skill, script help, README, or project workflow:

```markdown
### Agent execution notes

- Shared steps: inputs, outputs, safety gates, and verification common to all three.
- Codex adapter: native tool/config/permission/restart details.
- Claude adapter: native tool/config/permission/restart details.
- AntiGravity adapter: native tool/config/permission/restart details.
- Fallback: shared CLI/script, approved API, or browser/manual route.
- Verification: the same observable result for every adapter.
```

Do not create three independent workflows. Keep the common logic together and limit each adapter note to the real runtime difference.

## Route Matrix

| Capability | Shared first choice | Codex adapter | Claude adapter | AntiGravity adapter |
| --- | --- | --- | --- | --- |
| Rules | `core-rules.md` and project `AGENTS.md` | `AGENTS.md` native entry | thin `CLAUDE.md` import or global symlink | `GEMINI.md` native entry |
| Skills | `{{SYNC_ROOT}}/skills` | `{{CODEX_HOME}}/skills` symlink | `{{CLAUDE_HOME}}/skills` symlink | `{{GEMINI_CONFIG}}/skills` symlink |
| Deterministic work | project/shared script | run through available terminal | run through available terminal | run through available terminal |
| Shared local Python tools | neutral `~/.local/share/agent-tools/python-tools/bin` wrappers | call the shared command name or neutral absolute path | call the same shared command name or neutral absolute path | call the same shared command name or neutral absolute path |
| MCP or connector | same service intent and permission scope | Codex-native config/tool surface | Claude-native config/tool surface verified at execution time | AntiGravity-native config/tool surface verified at execution time |
| Image generation | same visual brief and acceptance criteria | native image tool when available | native image tool when available; otherwise approved shared route | native image tool when available; otherwise approved shared route |
| Browser/UI | same read/write authorization boundary | available browser/computer tool or shared browser script | available browser/computer tool or shared browser script | available browser/computer tool or shared browser script |
| Model selection | same task and output contract | current Codex primary model | current Claude native default | current AntiGravity primary model |

Agent capabilities and config syntax can change. Check the active tool list, local `--help`, repository instructions, or current official documentation before writing a config-specific command. Record the verified native command without changing the shared workflow.

## Plan-Mode Handoff

Use this whenever a skill plans or interviews first and writes later (`brainstorm`, `personal-style-loop`, `codex-skill-creator`, the `arry-assistant` first-run interview). The approval click can start execution in a brand-new thread that sees only the plan text, so the plan must carry its own way back to the sources.

- Shared steps: end every confirmed plan or brief with a handoff record, then follow it when executing.

  ```text
  Handoff for the executing agent
  FIRST_STEP: re-read SKILL_SOURCE and SOURCES before acting; this plan sets scope and acceptance, it does not replace them
  SKILL_SOURCE: <path of the skill's SKILL.md> (version or last-updated)
  SOURCES: <files read while planning that the work depends on> (commit SHA or modified date)
  DECISIONS: <confirmed answers and brief, in full; mark anything that only existed in chat as "pasted in chat">
  ```

  The executing agent opens the listed files before its first change. A source that changed since planning gets diffed first; an unreadable one gets its access restored first. Material marked "pasted in chat" that is missing in the new thread is asked for again, never rebuilt from the summary. Never put anything the user deliberately held back (for example a calibration answer) in the record.
- Codex adapter: Plan mode cannot write files. At the confirmation gate, send the plan as Plan mode's final proposal and tell the user to click "Yes, implement this plan" (Chinese UI: 「是，執行此計劃」); Codex leaves Plan mode on its own, so do not ask for a manual mode switch. The desktop app then sends a message starting `PLEASE IMPLEMENT THIS PLAN:`, the CLI sends `Implement the plan.`. "Yes, clear context and implement" opens a fresh thread holding only the plan, introduced as written by a previous agent; that option was found in the Codex CLI, while the desktop app bundle had no such option on 2026-10-17, so expect it mainly from the CLI. Only if no button appears, ask the user to switch to Default mode and reply that the plan can start. Verified 2026-10-17 against the strings in Codex CLI 0.162.1 and the ChatGPT desktop app bundle.
- Claude adapter: confirmation usually happens in the same conversation, so the record is a safety net. When Claude Code plan mode is used, its approval menu also offers "Yes, clear context and …" variants (verified 2026-10-17, Claude Code 2.1.287); those start from the plan alone, so the same record applies.
- AntiGravity adapter: append the record to the implementation plan artifact; a new conversation that picks up the plan follows the same re-read rule.
- Fallback: without a plan mode, confirm in chat. Still write the record whenever the plan is saved to a file or handed to another session.
- Verification: nothing is written before confirmation, and the executing agent's first actions are reading `SKILL_SOURCE` and `SOURCES`.

## Script Branching

For a script whose behavior really differs by runtime, prefer:

```text
--agent auto|codex|claude|antigravity
```

Rules:

1. `auto` may inspect explicit environment markers or installed commands, but must print the selected adapter.
2. Explicit selection must override detection.
3. Every adapter must accept the same core inputs and produce the same output shape.
4. Put credentials in the local secret store or native auth layer, never in arguments, logs, LazyPack, or shared Markdown.
5. Tests must cover `--help`, invalid agent values, `auto`, and at least one dry-run for every adapter.

If there is no behavioral difference, do not add an artificial branch; run the same shared script from all three agents.

## Codex Sandbox And File System Connector

Codex adapter only; moved from `core-rules.md`〈本機檔案權限判讀規則〉 on 2026-10-31. Claude and AntiGravity follow their own permission prompts and need no equivalent list.

- Codex App 的工作區沙盒權限與 File System Connector 權限是兩套平行權限，不自動合併。專案開發、Git、測試、套件、批次比對、`apply_patch` 編輯或一般終端機操作，依當次沙盒與 `writable_roots` 判斷。
- 使用者給的本機路徑不在沙盒可操作或可寫入範圍內時，先檢查是否落在 File System Connector 的授權資料夾底下；在的話改用 connector 讀取、列目錄、建立資料夾、移動檔案或執行 connector 提供的操作。connector 可用不代表沙盒或 `apply_patch` 也能寫入。同一路徑兩邊都可用時，除非使用者明確要求走 connector，優先沙盒與終端機，方便版本控制、測試與批次處理。
- 信任專案需要正常 Git 操作時，`writable_roots` 要同時包含專案根目錄與 `<project-root>/.git`；否則 `git fetch`、`git update-ref`、`git commit`、`git push` 後的 ref 同步可能因 `.git/FETCH_HEAD`、refs lock 無法寫入而卡住。
- 需要 `gh auth setup-git` 設定 Git credential helper 時，`writable_roots` 要包含 `~/.gitconfig`。
- 需要 npm／npx／Python／pip／uv 在沙盒內直接運作時，加入窄範圍快取與設定路徑：`~/.npm`、`~/.config/configstore`、`~/Library/Caches/pip`、`~/Library/Caches/com.apple.python`、`~/Library/Python`、`~/.cache/uv`。涉及 Netlify 或 Clasp 時再加 `~/Library/Preferences/netlify` 與 `~/.clasprc.json`。
- 需要 Codex CLI 在沙盒內寫入本機狀態資料庫時，加入窄範圍 SQLite 檔：`~/.codex/state_5.sqlite`、`~/.codex/state_5.sqlite-shm`、`~/.codex/state_5.sqlite-wal`；不要為此放寬整個 `~/.codex`。

## Skill Package Notes

- `SKILL.md`, `references/`, `scripts/`, and `assets/` are the shared package.
- `agents/openai.yaml` is a Codex UI adapter only. Its presence must not change the package's Claude or AntiGravity behavior.
- Vendor-specific frontmatter or command metadata belongs in a native adapter file only when supported. Keep shared trigger intent and procedure in `SKILL.md`.
- Public installers write the package to `{{SYNC_ROOT}}/skills`; Item 16 and chezmoi expose it at all three native entrypoints.

## Verification Gate

Before declaring a workflow compatible:

1. Run the shared package validator and every added script test.
2. Confirm the three native entrypoints resolve to the same skill source.
3. Run the exclusion-word audit:

```bash
python3 "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/audit-agent-compatibility.py" \
  --root "{{SYNC_ROOT}}/core-rules.md" \
  --root "{{SYNC_ROOT}}/skills" \
  --root "{{SETUP_REPO}}/200_Reference/lazy-pack"
```

4. For each native adapter actually used, perform one low-risk read-only or dry-run check.
5. Confirm all adapters lead to the same expected output or state.
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_REFERENCES_AGENT_EXECUTION_COMPATIBILITY_MD_961557E704

# cross-device-sync/references/agent-guardrails.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/references/agent-guardrails.md")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/references/agent-guardrails.md" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_REFERENCES_AGENT_GUARDRAILS_MD_91AF15535E'
# Agent Guardrails: Interception Layer

The judgement layer (`core-rules.md`〈不可逆操作邊界〉 and `knowledge/prompt-defense-baseline.md`) only works when an agent has read it. This reference covers the interception layer each agent enforces on its own, so the three can be kept aligned. The rule list master is `assets/agent-guardrails.json`; `scripts/apply-agent-guardrails.py` applies it to Claude and Codex. Moved here from `prompt-defense-baseline.md` §4.2 and the commit notes of `core-rules.md` on 2026-10-31 so the always-loaded files keep only pointers.

## Interception settings per agent

本節是**判斷層**之外的**攔截層**說明。

真正的**攔截層**由各 Agent 自己的機制負責，格式互不相通，**不共用**：

| Agent | 攔截設定 | 格式 |
| :-- | :-- | :-- |
| Claude Code | `~/.claude/settings.json` 的 `permissions.deny` | `"Bash(sudo:*)"` |
| Codex | `~/.codex/rules/default.rules` | `prefix_rule(pattern=[...], decision="forbidden")` |
| AntiGravity | **沒有 deny 清單**；有能擋下工具呼叫的 `PreToolUse` hook（見下） | `~/.gemini/config/hooks.json` 回 `{"decision": "deny"}` |

共用的是**內容**（`core-rules.md`、`skills/`、`memories/`，經 symlink 指向 `{{SYNC_ROOT}}`）；
攔截設定各 Agent 一份，改了一邊不會同步到另一邊。

驗證方式：Codex 用 `codex execpolicy check --pretty --rules ~/.codex/rules/default.rules -- <指令>`，
看 `decision` 欄。Claude Code 直接執行被擋的指令會回 permission denied。

**AntiGravity 的結構不同，不要套用另外兩個的做法**（2026-08-26 查證）：

- 設定在 `~/.gemini/config/config.json` 的 `userSettings`，`globalPermissionGrants` **只有 `allow` 一個 key**，是累積式白名單，**沒有 deny／forbidden 對應物**。
- app 本地二進位中找不到 `globalPermissionGrants`、`CASCADE_COMMANDS_AUTO_EXECUTION_*`、`AGENT_SETTING_POLICY_*` 任何字串，這些 enum 很可能定義在伺服器端。**不要憑另外兩個 Agent 的語法推測合法值**——未知欄位可能被靜默丟棄（看起來有裝其實無效）或觸發設定重置。
- `config.json` 權限 `-rw-------` 且由 app 主動重寫。**app 執行中時不要手動編輯**，改動會在下次寫入被覆蓋。要改請關掉 app，或直接用 app 內建設定介面（那裡才會提供合法選項）。
- 它是三個 Agent 中**唯一有 `enableTerminalSandbox = true`** 的。相對地要留意 `unsandboxed(...)` 形式的授權——那會逐項在 sandbox 上開洞。
- 可調的槓桿是 `autoExecutionPolicy`（目前 `CASCADE_COMMANDS_AUTO_EXECUTION_EAGER`，最積極）與 `nonWorkspaceFileAccessPolicy`（目前 `AGENT_SETTING_POLICY_ALLOW`），兩者都應在 app 設定介面調整。

- **但它有能擋人的 hook**（2026-12-02 更正）：`~/.gemini/config/hooks.json` 的 `PreToolUse` 回 `{"decision": "deny", …}` 會擋下那次工具呼叫，`run_command` 也擋得到。出處：`deid/references/install.md`〈讀檔防護 hook〉的驗證段，2026-11-29 用假檔跑 `agy -p` 實測，`read_file` 讀還原版與 `run_command cat` 對照表都被擋，`run_command ls` 放行。早先「沒有攔截機制」的說法只對 deny 清單成立。
- 目前註冊在 AntiGravity 的擋人 hook 只有 `deid-guard`，它只看去識別化的檔案，**不擋任何危險指令**。共用的危險指令 hook 尚未建立（已列為提案，屬權限層變更）。

因此 AntiGravity 的危險指令防線目前**只有判斷層**加上它的終端機沙盒：`~/.gemini/GEMINI.md` 與 `~/.gemini/config/AGENTS.md` 都 symlink 指向 `core-rules.md`，〈不可逆操作邊界〉對它同樣生效。下列 `core-rules.md` A 級操作（另加 commit 檢查不可繞過的 `--no-verify`）在 AntiGravity **只靠規則文字把關**，沒有任何程式會擋：

- `sudo` 與其他權限提升
- `chmod 777`、`chmod -R 777`
- `mkfs`、`dd`、`diskutil eraseDisk` 與其他 `diskutil` 抹除
- `shutdown`、`reboot`
- `git push --force`／`-f`（含 `--force-with-lease`）、`git reset --hard`、`git clean -f`、`git branch -D`，以及跳過 hook 的 `git commit --no-verify`／`-n`
- 對家目錄、雲端硬碟根目錄或 `/` 的遞迴刪除

另外在三個 Agent 都只靠判斷層的有：`dd`、`rm -rf`（刻意排除，理由在主檔 `excluded`）、`reboot`、`diskutil eraseDisk` 以外的磁碟抹除，以及下面〈Known gaps〉列的變體寫法。

**兩邊清單必須一起改。** 語法不同（Claude 逐條列，Codex 可用 list 形式一條抵多條），
所以「條數不同」是正常的，但**涵蓋面必須對齊**。改任何一邊之後，用下列方式雙向驗證：

- Codex：`codex execpolicy check --pretty --rules ~/.codex/rules/default.rules -- <指令>`
- Claude：在拋棄式目錄（例如暫存區的臨時 git repo）實際執行該指令，看是否回 permission denied

2026-08-26 就因為只改一邊而產生三個不一致：Claude 漏擋 `git clean -fd` 與
`git push --force-with-lease`；Codex 的 `["chmod", ["777","-R"]]` 把 `-R` 當獨立條件，
誤擋了合法的 `chmod -R 755`。列舉變體時**逐一實測**，不要憑語法直覺。

**路徑規則（只有 Claude）**：主檔的 `forbidden_claude_paths` 是完整的 Claude 規則字串（例如 `Read(//**/…)`），套用腳本原樣寫進 `permissions.deny`；Read 規則同時擋同一路徑的 Edit／Write（Write 要 Claude Code v2.1.228 以上，NotebookEdit 不在涵蓋範圍），Grep／Glob 只是盡力而為，所有權限模式都生效。`--apply` 只補主檔的規則，settings.json 裡使用者自己加的 deny／ask 規則會保留（2026-11-29 起；先前會整份覆寫），主檔拿掉的規則要手動刪。目前用來擋 deid 的對照表與還原版（2026-11-29，用假檔實測 Read 工具被權限擋下、報告照常可讀）。限制：萬用字元拼出檔名的 Bash 指令擋不到。Codex 0.172 的權限設定檔有 `"**/…" = "deny"` 可拒讀，但只在有沙盒的設定才生效，本機是 `danger-full-access` 所以沒有套用；AntiGravity 沒有對應機制。細節記在主檔 `known_gaps`。

**旗標不在開頭的寫法**：`git push origin main --force` 是 force push 最常見的寫法，`--force` 不在固定位置。

- **Claude 已補上**（2026-09-17）：主檔 `forbidden_claude_wildcard` 用萬用字元原樣寫入 `permissions.deny`，
  例如 `Bash(git push * --force*)`、`Bash(git push * -f)`、`Bash(git reset * --hard*)`、`Bash(git branch * -D)`。
  實測擋下 `git push origin main --force`／`-f`／`--force-with-lease`、`git reset HEAD --hard`、`git branch x -D`，
  且未誤擋 `git push origin fix-footer`、`git push -u origin feature-flags`、`git branch -d`。
  **不要寫成 `*-f*`**：沒有空白邊界會誤擋 `fix-footer` 這類分支名。
- **Codex 仍擋不到**：`prefix_rule` 只比對開頭、不支援萬用字元，套用腳本不會替這一類產生 Codex 規則。
  在 Codex 裡 force push 前請自行再確認一次。
- 官方文件載明 deny 在所有權限模式（含 bypass）都生效；2026-09-17 在 Claude 桌面版 Code 分頁＋bypass 模式實測亦然。

**不要把殼程式整類寫進 Codex `forbidden`**：Codex 常把指令包成 `zsh -lc "…"`、`bash -lc "…"`（Windows 是 `pwsh -Command`、`cmd /c`）再執行。開頭是殼的 `forbidden` 規則，例如 `["bash", "-lc"]`、`["/bin/zsh", "-lc"]`，會讓這類包裝過的指令全部被擋，Codex 幾乎什麼都跑不了。想擋的是殼裡面的危險指令，就照一般寫法寫那個指令的規則。

- **檢查方式：跑 `scripts/apply-agent-guardrails.py --sync-root {{SYNC_ROOT}}`**（預設唯讀）。它做兩層檢查，任一層有問題就以非 0 結束：
  1. 靜態解析：讀 `rules/` 下每個 `*.rules`，用 Python 解析每個 `prefix_rule(...)`，等號兩邊有沒有空白、一條規則拆成幾行都認得，註解掉的規則不算。第一個詞是殼（含絕對路徑、`.exe`、`[["bash","sh"], …]` 這種列舉）的 `forbidden` 規則列為 `SHELL-BAN`；殼出現在第二個詞的（例如 `["sudo", "bash"]`）列為 `REVIEW`，看過確定無害再放過。2026-12-02 前用的單行 grep 只抓同一行、等號旁沒空白的寫法，有空白的一行寫法與分行寫法都會漏掉，已停用。
  2. 實測：本機有 `codex` 指令時，用 `codex execpolicy check --resolve-host-executables` 探測 `/bin/zsh -lc ls`、`zsh -lc ls`、`/bin/bash -lc ls`、`bash -lc ls`、`/bin/sh -c ls`、`sh -c ls` 六種包裝，任何一個回 `forbidden` 就是殼被整類禁止。加 `--resolve-host-executables` 才會讓絕對路徑對上只寫程式名的規則；只測 `zsh -lc ls` 對不上 `["/bin/zsh", "-lc"]`（2026-10-31 實測），所以兩種寫法都要測。
- 單測一條 `git push --force` 不會走到殼規則，所以不能只靠一般的 `execpolicy check` 判斷有沒有殼禁令。
- **`arry-dangerous-rules` 區塊不要手改**：要增減規則改 `assets/agent-guardrails.json`，再跑 `scripts/apply-agent-guardrails.py --apply` 重套，否則下次重套會被蓋回去。檢查模式會把區塊內容和主檔產生的內容逐字比對，手改過或漏套都會顯示 `CODEX block: DIFFERS`，不再只看區塊在不在。區塊外的規則（例如 Codex 自己在審核時加的 `allow`）不受這支腳本管理，但會一起被掃。

**放行規則守則**（`decision="allow"`，2026-12-02 依外部教材整理）：

- 不放行能執行任意程式的整類指令：直譯器本身（`python3`、`node`、`perl`、`ruby`、`osascript`）或直譯器加上執行一段程式碼的旗標（`-e`、`-c`、`-lc`、`--eval`），例如 `["perl", "-0pi", "-e"]`、`["python3", "-c"]`、`["bash", "-c"]`、`["npx", "--yes"]`。這種規則等於讓後面接的任何程式碼都免審。要放行就寫到具體的腳本路徑或完整指令。
- 先補擋再放寬：想放寬某類指令前，先確認對應的危險寫法已經在 `forbidden` 裡並實測過。
- 檢查模式會列出全部 `allow` 規則讓人看，符合上面整類寫法的標成 `RISKY-ALLOW`（只提示、不讓結果失敗）。要移除或收窄區塊外的放行規則屬於改本機權限，先問使用者。

**還有一個更根本的限制**：Codex 的 `config.toml` 若設 `approval_policy = "never"` 與
`sandbox_mode = "danger-full-access"`，則「未命中規則」與「allow」行為相同——都直接執行、不詢問。
`forbidden` 仍然有效，但沒被 `forbidden` 命中的東西不會有第二道關卡。

**檢查模式與套用模式**（`scripts/apply-agent-guardrails.py`，2026-12-02 起）：

- 只處理已安裝的 Agent：設定資料夾存在或指令在 PATH 上才算；沒裝的印 `skipped: not installed`，不替它建資料夾。
- 檢查模式（預設，唯讀）：Claude 比對缺漏的規則；Codex 比對區塊內容、做上面的靜態解析與放行規則清單，有 `codex` 指令時再用 `codex execpolicy check --rules <每個 .rules 檔> -- <指令>` 實測必擋（`git push --force`、`git reset --hard`，主檔有列才測）、必放行（`git status`）與六種殼包裝。沒有 `codex` 指令就印 `CODEX execpolicy: skipped` 並跳過實測。最後一行 `GUARDRAILS_RESULT=ok` 或 `FAIL (n issue(s))`，失敗時結束代碼是 1。開工收工的 checkpoint 會把這幾行摘要印出來。
- 套用模式（`--apply`）：先備份再寫，寫完自動跑同一組檢查；沒通過就回報沒通過，不可說已裝好。
- 測試用：`--home <暫存資料夾>` 與 `--backup-root <暫存資料夾>` 讓整套流程在暫存目錄跑，不碰真正的設定。

## Known gaps

- Codex 的 `prefix_rule` 只比對開頭幾個詞，擋不到下列變體：`git -C <dir> push --force`、`git push origin main --force`（旗標在後）、`git clean --force`、`git clean -fx`／`-xf`／`-ffd`、`diskutil eraseVolume`／`partitionDisk`／`deleteVolume`（2026-12-02 用 `codex execpolicy check` 實測都沒有命中）。補規則屬於改攔截層，已列為提案，在那之前這些寫法只靠判斷層。Claude 的萬用字元規則也比對不到 `git -C … push`（依規則語法推論，未實跑）。
- AntiGravity 沒有危險指令攔截，見上方清單。

不要因為寫了本節就以為已經有防護。判斷層負責「怎麼做才對」，攔截層負責「絕對不准做」，
兩者都有各自擋不住的東西。

## Hook design principles

適用任何 Agent 的 hook 與 Git hook（`pre-commit` 等）。hook 的價值在於每次結果都一樣，下面幾條都是在保護這一點（2026-11-17 依外部教材整理）。

- **只做確定性的檢查**：比對路徑、比對字串、看結束代碼。需要判斷的灰色地帶留給判斷層，不要在 hook 裡呼叫模型；會呼叫模型的 hook 結果不固定、變慢、又花用量，等於把 hook 唯一的好處丟掉。
- **壓低延遲**：每次工具呼叫都會跑的同步 hook（例如 Claude 的 `PreToolUse`、`PostToolUse`）要壓在約 200 ms 以內（外部經驗值），一個任務會呼叫幾十次工具，慢一秒就是慢幾十秒；慢的工作改成非同步。每則訊息只跑一次的 hook 可以寬鬆一點。2026-11-17 實測本機唯一的 Claude hook（`UserPromptSubmit` 的 `agent-context-hook.py`）每次 0.13–0.19 秒。
- **擋人的 hook 裝好就實際觸發一次**：確認真的會擋，做法同上方「兩邊清單必須一起改」的實測。格式化這類失敗了也不會出事的 hook 不必。
- **少量起步**：新 hook 應該來自真的發生過的事故或差點出事，不要預先設計一大套。
- **關卡和機制分開用**：`permissions.deny`／`forbidden` 是過或不過的關卡，適合整類擋掉；hook 可以加邏輯（擋下、補資訊給模型、記錄），適合要看內容才能判斷的情況。兩者疊著用，先用關卡擋粗的，再用 hook 處理細的。

各 Agent 的 hook 位置與格式見 `shared-agent-helpers.md`，這裡只記和上面幾條有關的差異：

- Claude adapter：`~/.claude/settings.json` 的 `hooks`；有 `permissions.deny` 當關卡。
- Codex adapter：`~/.codex/hooks.json`；新增或改過的 hook 要使用者在 Codex 裡開 `/hooks` 信任後才會生效，裝好後的實測要在信任之後做。關卡是 `default.rules` 的 `forbidden`。
- AntiGravity adapter：`~/.gemini/config/hooks.json`。`PreInvocation` 在每次呼叫模型前都會跑，延遲要求和每次工具呼叫的 hook 一樣嚴。它沒有 deny 關卡，但 `PreToolUse` 回 `{"decision": "deny"}` 能擋下工具呼叫（2026-11-29 `deid-guard` 用 `agy -p` 假檔實測，出處 `deid/references/install.md`〈讀檔防護 hook〉）。放行時不要回 `allow`，那會跳過它自己的詢問。目前沒有擋危險指令的 hook，危險指令仍只有判斷層（見上方清單）。
- 目前擋人的 `PreToolUse` hook：`deid` 技能的 `scripts/deid_guard_hook.py`（擋讀去識別化的對照表、還原版與原檔，三個 Agent 共用一支；作用、限制與註冊位置見 `deid/SKILL.md`〈讀檔防護 hook〉，2026-11-29）。
- Fallback：沒有 hook 能用的地方，把檢查寫成腳本，由 skill 步驟明確呼叫並看結束代碼。
- 驗證：照上面「擋人的 hook 裝好就實際觸發一次」。

## Commit and push without a confirmation prompt

Since 2026-08-26 `git commit` and `git push` no longer ask for confirmation in any agent; the checks listed in `core-rules.md`〈commit 與 push 的現行處理〉 still run every time.

- Claude Code：`~/.claude/settings.json` 的 `permissions.ask` 已移除 `Bash(git commit:*)` 與 `Bash(git push:*)`。`permissions.ask` 優先權高於 PreToolUse hook 的 `allow`，所以無法用 hook 寫自動審核器繞過 `ask`；要免問只能移除 `ask` 條目本身。
- Codex：沿用 `approval_policy = "on-request"` 與 `approvals_reviewer = "auto_review"`，由 Codex 自身的自動審核決定。
- AntiGravity：依該 Agent 當前設定，不另外要求彈窗確認。
- Secret 樣式、不該提交的檔名、超過 50 MB 的檔案，以及 commit 內容與 commit 訊息裡的私有字樣（課程出處等，清單在 `{{SYNC_ROOT}}/workflows/commit-scan-patterns.txt`，不進任何 repo），由 Git 的 `pre-commit`、`pre-merge-commit` 與 `commit-msg` hook 強制擋下：`project-init-sync/scripts/commit_secret_scan.py install --repo <repo>` 安裝到各 repo 的 `.git/hooks/`（每個 clone 各裝一次，不隨 repo 提交）。
- Hook 擋不住 `git commit --no-verify`／`-n`：Claude 的 deny 規則擋下任何位置的這兩個旗標，Codex 只擋旗標在開頭的寫法，AntiGravity 只靠規則層。`cherry-pick`、`rebase`、`git am` 也不會觸發 hook。可見性、分支與 `git add` 範圍仍只有規則層要求。
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_REFERENCES_AGENT_GUARDRAILS_MD_91AF15535E

# cross-device-sync/references/codex-playbook.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/references/codex-playbook.md")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/references/codex-playbook.md" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_REFERENCES_CODEX_PLAYBOOK_MD_4F30E54D07'
# Cross-Device And Cross-Agent Sync Playbook

This is the executable Codex, Claude, and AntiGravity adaptation of an external cross-device assistant setup guide.

The original source targeted one assistant app. This playbook keeps the useful portability model while separating shared assets from Codex, Claude, and AntiGravity native entrypoints. Chezmoi owns reproducible bootstrap; the cloud sync root owns content.

## Purpose

Help the user make their AI assistant setup portable:

- keep reusable rules, skills, memory, workflow docs, and migration notes owned by the user
- avoid hiding important assets only inside one local app folder
- separate portable assets from credentials, cache, app state, and device-specific files
- support a new computer, a second computer, and active use from Codex, Claude, or AntiGravity

## What The User Should Get

After an approved execution, the user should have some or all of:

- a sync route selected for their device mix
- a timestamped backup before risky file movement
- a visible mother folder for portable assistant assets
- required chezmoi-managed native entrypoint symlinks for each selected agent, after preview and conflict checks
- a chezmoi-managed neutral Python-tools bridge and shell loader so all three Agents discover the same device-local wrappers
- optional private GitHub backup with a `.gitignore`
- optional `sync-health.sh` or equivalent health check
- a migration note explaining how to restore on a new device or adapt to a future AI tool
- a final verification report with exact changed paths

## Shared And Native Surfaces

Default portable Codex surfaces:

| Purpose | Path or rule |
|---|---|
| Portable global rules | `{{SYNC_ROOT}}/core-rules.md` |
| Shared custom skills | `{{SYNC_ROOT}}/skills` |
| Codex entrypoints | `{{CODEX_HOME}}/AGENTS.md`, `{{CODEX_HOME}}/skills`, `{{CODEX_HOME}}/memories` |
| Claude entrypoints | `{{CLAUDE_HOME}}/CLAUDE.md`, `{{CLAUDE_HOME}}/skills` |
| AntiGravity entrypoints | `{{GEMINI_HOME}}/GEMINI.md`, `{{GEMINI_HOME}}/config/skills` |
| AntiGravity compatibility aliases | `{{GEMINI_HOME}}/config/AGENTS.md`, `{{GEMINI_HOME}}/config/plugins/codex/skills` |
| Chezmoi source | `{{CHEZMOI_SOURCE}}`; templates only, secrets excluded |
| Device-local Python runtime | `{{CODEX_HOME}}/python-tools`; rebuild per computer with LazyPack Item 34, never sync the venv |
| Three-Agent Python command surface | `{{HOME}}/.local/share/agent-tools/python-tools/bin`; neutral bridge managed by Item 16 and loaded through `{{HOME}}/.config/agent-tools/python-tools.env` |
| System skills | `{{CODEX_HOME}}/skills/.system` |
| Project rules | canonical `AGENTS.md`; Claude adapter is a thin `CLAUDE.md` containing `@AGENTS.md` |
| Cross-agent session state | required project `HANDOFF.md`; startup reads it and shutdown creates or refreshes it |
| Main project | `{{SETUP_REPO}}` |
| Personal assistant global data-layer root | `{{SYNC_ROOT}}` |
| Personal assistant memory/workflow layer | `{{SYNC_ROOT}}/memories`, `{{SYNC_ROOT}}/workflows` |
| Personal assistant local work/reference layers | `100_Todo/` and `200_Reference/` under `codex_installation` |
| Obsidian vault | `{{OBSIDIAN_VAULT}}` |
| Global skill mirror note | `專案庫/codex_installation/全域 Skills/全域 Skills 同步.md` |
| GitHub repo visibility | Not fixed; check before pushing with `gh repo view --json visibility`. When public, no private backups or personal memory |

## Absolute Safety Rules

1. Do not perform real sync setup during skill installation.
2. Do not move, delete, symlink, or overwrite agent entrypoints, `AGENTS.md`, Obsidian notes, personal assistant data, or Git history without explicit user approval after showing a concrete plan.
3. Make a timestamped backup before moving files, replacing files with symlinks, changing remotes, or editing shared memory.
4. Do not sync secrets or machine state:
   - `.env`, API keys, tokens, passwords
   - OAuth credentials and auth files
   - local settings tied to one computer
   - cache, telemetry, shell snapshots, session state
   - generated logs unless the user explicitly wants archival logs
5. Do not hard-code the visibility of `codex_installation`; check it with `gh repo view --json visibility` before pushing. Either way, do not place private backups, credentials, private memory, drafts, or personal logs in tracked project paths.
6. Do not edit system skills under `{{CODEX_HOME}}/skills/.system`.
7. If Obsidian notes are involved, read the vault `AGENTS.md` and update additively.
8. Chezmoi is required for bootstrap and repair, but it must not own the cloud content tree, Python virtual environments, credentials, sessions, caches, MCP auth, or project repositories.

## Section A: Preflight And Interview

### A-1. Confirm The Existing Codex/Assistant Base

Check whether the user's existing Codex App assistant base is present:

```bash
test -d "{{CODEX_HOME}}" && echo "Codex home exists"
test -d "{{CODEX_HOME}}/skills" && echo "Codex skills folder exists"
test -d "{{SYNC_ROOT}}" && echo "Assistant global root exists"
test -d "{{SYNC_ROOT}}/memories" && echo "Assistant memory exists"
test -d "{{SYNC_ROOT}}/workflows" && echo "Assistant workflows exists"
test -d "{{PROJECT_ROOT}}/100_Todo" && echo "Assistant work layer exists"
test -d "{{PROJECT_ROOT}}/200_Reference" && echo "Assistant reference layer exists"
test -f "{{SETUP_REPO}}/AGENTS.md" && echo "codex_installation AGENTS.md exists"
```

If core pieces are missing, stop and explain the missing prerequisite. Do not invent a second assistant data layer. The existing architecture is a root plus layers: `codex_installation/` contains `000_Agent/`, `100_Todo/`, and `200_Reference/`.

### A-2. Inventory Current Assets

Gather only metadata unless the user asks for deeper inspection:

```bash
ls -la "{{CODEX_HOME}}" 2>/dev/null | head -40
find "{{CODEX_HOME}}/skills" -maxdepth 2 -name SKILL.md -print 2>/dev/null | sort
find "{{SETUP_REPO}}" -maxdepth 1 -type d -print 2>/dev/null | sort
find "{{SYNC_ROOT}}/memories" -maxdepth 2 -type f -print 2>/dev/null | sort | head -80
```

Record:

- does `config.toml` exist?
- how many custom skills exist?
- which assets are custom versus Codex-managed `.system`?
- whether the assistant root, core, work, and reference layers are already under Google Drive
- the actual visibility of `codex_installation` (`gh repo view --json visibility`) and what files are tracked
- whether the target Obsidian cockpit exists
- whether the current project has Git and a remote

### A-3. Ask Four Questions

Use concise Traditional Chinese. In Codex App, a plain text question is acceptable unless the current mode/tooling provides an interactive choice UI.

Ask:

1. 你的裝置組合是：只有一台、多台 Mac、Mac + Windows、Windows/Linux 為主，或其他？
2. 你想用哪個同步管道：Google Drive、iCloud、Dropbox、OneDrive、只靠 GitHub，或讓我推薦？
3. 要不要加 GitHub 版本備份：私有 repo、公開 repo、不要、之後再說？
4. 健康檢查要怎麼跑：手動、每週、每天排程，或先不要？

### A-4. Recommend A Route

Route logic:

| Device mix | Default recommendation |
|---|---|
| 多台 Mac | iCloud or existing Google Drive, depending on where the user reads notes |
| Mac + Windows | Google Drive or Dropbox |
| Windows/Linux first | Google Drive, OneDrive, Dropbox, or GitHub-only |
| Single computer | portability backup plus private GitHub, no real-time sync required |
| Existing assistant workflow on this machine | Google Drive plus Obsidian cockpit is the strongest default |

Before changing anything, show:

- device mix
- chosen sync channel
- GitHub backup decision
- health-check cadence
- exact target mother folder
- whether the target is the data-layer root, the portable global rules file `core-rules.md`, the global core layer, or a separate backup/export folder
- exact files or folders to touch
- exact exclusions
- rollback plan

Then wait for explicit approval.

## Section B: Mandatory Backup

Use a Codex-specific backup name and place it somewhere visible and outside the risky operation. Do not create private backups inside tracked project paths, whatever the repo's visibility; check the visibility with `gh repo view --json visibility` rather than assuming it. If a backup must live under the project folder temporarily, first ensure the backup folder is ignored and report that clearly.

Example:

```bash
BACKUP_DIR="$HOME/codex-backup-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$BACKUP_DIR"
: "${CODEX_HOME:?Set CODEX_HOME before running this snippet.}"
cp -a "${CODEX_HOME}/config.toml" "$BACKUP_DIR/config.toml" 2>/dev/null || true
cp -a "${CODEX_HOME}/skills" "$BACKUP_DIR/skills" 2>/dev/null || true
```

If personal assistant data will be changed:

```bash
cp -a "{{SYNC_ROOT}}/memories" "$BACKUP_DIR/memories" 2>/dev/null || true
cp -a "{{SYNC_ROOT}}/workflows" "$BACKUP_DIR/workflows" 2>/dev/null || true
cp -a "{{SYNC_ROOT}}/knowledge" "$BACKUP_DIR/knowledge" 2>/dev/null || true
cp -a "{{PROJECT_ROOT}}/100_Todo" "$BACKUP_DIR/100_Todo" 2>/dev/null || true
cp -a "{{PROJECT_ROOT}}/200_Reference" "$BACKUP_DIR/200_Reference" 2>/dev/null || true
```

Verify backup:

```bash
find "$BACKUP_DIR" -maxdepth 3 -type f | wc -l
```

Tell the user:

- backup path
- what was backed up
- what was not backed up
- how to restore at a high level

Do not include destructive restore commands in final text unless the user is actively restoring.

## Section C: Build The Sync Architecture

### C-1. Choose Mother Folder

Possible mother folders:

| Route | Example mother folder |
|---|---|
| Existing Google Drive workflow | `{{SETUP_REPO}}` as the data-layer root |
| Personal assistant global memory/workflows | `{{SYNC_ROOT}}/memories` and `{{SYNC_ROOT}}/workflows` |
| iCloud | `$HOME/Library/Mobile Documents/com~apple~CloudDocs/My-Agent` |
| Dropbox | `$HOME/Dropbox/My-Agent` |
| OneDrive | `$HOME/Library/CloudStorage/OneDrive-Personal/My-Agent` |
| GitHub only | `$HOME/My-Agent` or an approved project folder |

For this user, prefer the existing Google Drive `codex_symlink` root when the task concerns the global assistant data layer. Do not put private memory back into the public `codex_installation` repo.

### C-2. Decide What To Sync

Portable candidates:

- custom skill source or exported copies
- stable assistant rules and preferences, with cross-tool global operating rules in `core-rules.md`
- reusable workflow docs
- migration docs
- health-check scripts
- curated memory intended for cross-project use
- Obsidian cockpit summaries and skill inventory indexes

Avoid syncing:

- `{{CODEX_HOME}}/skills/.system`
- credentials, OAuth state, secrets, `.env`
- session state, temporary caches, logs
- per-device config unless confirmed safe
- private drafts or personal memory in a public repo

### C-3. Copy Versus Symlink

Use symlinks only when they solve a real duplication problem and the user understands the tradeoff.

Safer default:

- keep the Codex-facing path as `{{CODEX_HOME}}/skills`; it may be symlinked to `{{SYNC_ROOT}}/skills` after cross-device sync is configured
- mirror documentation, install instructions, and inventory into Obsidian and the existing project notes
- back up and version controlled exports as needed
- on a second device, recreate the symlink only after confirming the Google Drive folder has synced and the local `{{CODEX_HOME}}/skills` target has been backed up

Riskier route:

- move selected custom skills into the mother folder
- symlink them back into `{{SYNC_ROOT}}/skills/<skill-name>`

Before symlinking, verify:

- target exists
- source is not a system skill
- backup is complete
- no file would be overwritten
- the target folder is private or explicitly safe for the contents being moved

### C-4. Route Notes

Apple/iCloud:

- Best for Apple-only setups.
- Decide mother location based on where the user reads Markdown. Obsidian generally wants real files inside its vault, not symlink targets.
- Keep symlinks outside iCloud when possible.

Dropbox:

- Useful across operating systems.
- Prefer mother folder inside Dropbox and symlink from local app path to mother, not the reverse.

Google Drive:

- Good default on this machine because projects already live in Google Drive.
- Quote paths carefully because they contain spaces and non-ASCII characters.
- Expect occasional sync delay.

OneDrive:

- Common for Microsoft-heavy setups.
- Check actual local path first.

GitHub only:

- Good for single-computer portability.
- Versioned backup matters more than real-time sync.

## Section D: GitHub Backup

Only do this if the user selected GitHub backup.

### D-1. Initialize Or Reuse Git

Check first:

```bash
git status --short --branch
git remote -v
```

Do not initialize inside the wrong folder. Do not add unrelated files.

In the current architecture, `codex_installation` already has a GitHub repo; check its visibility with `gh repo view --json visibility` instead of assuming it. Do not use that repo for private assistant memory or backups. If the user wants GitHub backup for private memory, recommend a separate private repo.

### D-2. `.gitignore` For Private Repo

Use and adapt:

```gitignore
# Secrets and credentials
.env
.env.*
**/credentials.json
**/*.key
**/.credentials.json
**/token*
**/auth*

# Codex local or machine state
.codex/tmp/
.codex/cache/
.codex/sessions/
.codex/auth*

# System and build noise
.DS_Store
Thumbs.db
*.log
node_modules/
.venv*/
__pycache__/
```

### D-3. Extra Rules For Public Repo

Add stricter exclusions:

```gitignore
# Personal or private memory
000_Agent/memories/
000_Agent/**/private/
100_Todo/drafts/
100_Todo/archive/
300_Journal/
500_People/
*.private.md
codex-backup-*/
.local-backups/
```

### D-4. Stage Carefully

Before staging:

```bash
git status --short
```

After staging:

```bash
git diff --cached --name-only
```

Never stage secrets or machine-local state. If unsure, stop and ask.

### D-5. Push

If using GitHub CLI or connector, prefer private repositories for assistant memory. If the user wants public, warn that memory and personal notes may leak.

## Section E: Health Check Script

Generate a health check only after the target architecture is known. The check must cover the shared source and all three native entrypoints.

Suggested `sync-health.sh` shape:

```bash
#!/usr/bin/env bash
set -euo pipefail

echo "Codex / Claude / AntiGravity sync health check"
FAIL=0

: "${CODEX_HOME:?Set CODEX_HOME before running this check.}"
: "${CLAUDE_HOME:?Set CLAUDE_HOME before running this check.}"
: "${GEMINI_CONFIG:?Set GEMINI_CONFIG before running this check.}"
: "${SYNC_ROOT:?Set SYNC_ROOT before running this check.}"
SKILLS_DIR="$SYNC_ROOT/skills"
MOTHER="${1:-}"

check_exists() {
  local label="$1"
  local path="$2"
  if [ -e "$path" ]; then
    echo "OK: $label -> $path"
  else
    echo "MISSING: $label -> $path"
    FAIL=$((FAIL+1))
  fi
}

check_exists "Codex home" "$CODEX_HOME"
check_exists "Claude home" "$CLAUDE_HOME"
check_exists "AntiGravity config" "$GEMINI_CONFIG"
check_exists "Shared skills" "$SKILLS_DIR"
check_exists "Codex skills entry" "$CODEX_HOME/skills"
check_exists "Claude skills entry" "$CLAUDE_HOME/skills"
check_exists "AntiGravity skills entry" "$GEMINI_CONFIG/skills"

if [ -n "$MOTHER" ]; then
  check_exists "Mother folder" "$MOTHER"
  if [ -d "$MOTHER/000_Agent" ]; then
    check_exists "Assistant core layer" "$MOTHER/000_Agent"
    check_exists "Assistant work layer" "$MOTHER/100_Todo"
    check_exists "Assistant reference layer" "$MOTHER/200_Reference"
  fi
fi

if [ -d "$SKILLS_DIR" ]; then
  while IFS= read -r skill; do
    if ! grep -q "^name:" "$skill" || ! grep -q "^description:" "$skill"; then
      echo "BAD FRONTMATTER: $skill"
      FAIL=$((FAIL+1))
    fi
  done < <(find "$SKILLS_DIR" -maxdepth 2 -name SKILL.md -not -path "*/.system/*" -print)
fi

echo ""
if [ "$FAIL" -eq 0 ]; then
  echo "All checks passed."
else
  echo "$FAIL issue(s) found."
  exit 1
fi
```

Cadence:

- manual: create the script only
- weekly: document it in the cockpit or weekly review checklist
- daily scheduled: ask before adding cron/launchd because that changes local machine behavior

## Section F: Migration Manual

Create or update a migration note when the user asks for a durable setup. Suggested location:

- assistant data-layer root: `codex_symlink/MIGRATION.md` for global assistant migration
- Obsidian cockpit summary: `專案庫/<project>/專案工作流程.md`

Suggested sections:

```markdown
# Codex AI Assistant Migration Manual

## Current Architecture

- Mother folder:
- Data-layer root:
- Global core layer:
- Work/reference layers:
- Sync channel:
- GitHub repo:
- Health check:
- Last verified:

## New Computer

1. Install the desired agents and sign in normally; agent installation and assistant-content bootstrap are separate steps.
2. Sync or clone the mother folder.
3. Install chezmoi using the platform-native package manager.
4. Run the bundled Item 16 bootstrap in dry-run mode, then apply it to recreate Codex, Claude, and AntiGravity native entrypoints plus the neutral Python-tools bridge.
5. Run Item 34 to rebuild the local Python runtime; install any optional LazyPack items whose wrappers are needed, then start a new Agent conversation or source the shared environment loader.
6. Log in separately for services that use OAuth or local credentials.
7. Confirm `000_Agent/`, `100_Todo/`, and `200_Reference/` boundaries are still intact.
8. Run `chezmoi status`, `chezmoi doctor`, and the health check.

## Future AI Tool

1. Identify that tool's rule-file convention.
2. Convert project `AGENTS.md` rules instead of copying blindly; put cross-tool global rules in `{{SYNC_ROOT}}/core-rules.md`.
3. Reuse Markdown knowledge and workflows where compatible.
4. Rebuild tool-specific skills in the target format.

## Restore From Backup

- Backup path:
- What it contains:
- What still needs manual login:
```

## Section G: Completion Checklist

Before reporting done, verify:

- backup exists if any risky action was taken
- selected mother/data-layer folder exists
- `000_Agent/`, `100_Todo/`, and `200_Reference/` boundaries remain intact when using the personal assistant architecture
- approved portable files exist in expected location
- symlink targets exist if symlinks were used
- the neutral Python-tools bridge points to the device-local runtime and a fresh shell discovers `python-tools-python`
- health check exists and runs if generated
- migration note exists if requested
- `.gitignore` exists before Git staging
- no secrets are staged
- no private memory, drafts, or backups are staged into public `codex_installation`
- Obsidian mirror note is updated if global skills changed
- Codex restart/new conversation requirement is reported when applicable

## Section H: Multi-Agent Compatibility Audit

Use this section when the user wants the same assistant assets available from Codex, Claude, and AntiGravity, or wants to add another agent later.

This is an audit-first flow. Do not change files until the user approves the report.

Check these surfaces:

| Surface | Portable approach |
|---|---|
| Global rules | `{{SYNC_ROOT}}/core-rules.md` remains the source of truth |
| Codex global rules entrypoint | `{{CODEX_HOME}}/AGENTS.md` points to `{{SYNC_ROOT}}/core-rules.md` |
| Claude global rules entrypoint | `{{CLAUDE_HOME}}/CLAUDE.md` points to `{{SYNC_ROOT}}/core-rules.md` |
| AntiGravity global rules entrypoint | `{{GEMINI_HOME}}/GEMINI.md` points to `{{SYNC_ROOT}}/core-rules.md` |
| Global skills | keep portable packages under `{{SYNC_ROOT}}/skills`; link each supported native skills entrypoint |
| Project skills | keep project-only packages under each project's `000_Agent/skills` |
| MCP/tools | convert by intent into the target app's config format; never share incompatible config files directly |
| Memory | store durable preferences and decisions in Markdown under `{{SYNC_ROOT}}/memories` |
| Sessions/logs/auth/cache | keep local; do not sync |
| Project state | use canonical project `AGENTS.md`, required `HANDOFF.md`, and Obsidian cockpit notes |
| Bootstrap state | keep chezmoi templates in `{{CHEZMOI_SOURCE}}`; keep machine-specific `syncRoot` in the local chezmoi config |
| Shared Python commands | rebuild `{{CODEX_HOME}}/python-tools` per computer; manage only its neutral bridge, environment loader, and machine-specific `pythonToolsHome` with chezmoi |

Report each item as one of:

- portable as-is
- convertible with a target-specific adapter
- local-only
- unsafe to sync

For the full checklist and report template, read `references/multi-agent-compatibility.md`.

## Pitfalls Converted From Source

- Backup is mandatory because move plus symlink operations can break the user's assistant setup quickly.
- Obsidian and similar local vault tools often behave best with real files inside the vault, not symlinked targets.
- Sync route should follow device mix and reading habits, not popularity.
- Single-computer users still benefit from portability and versioned backup.
- Private and public GitHub backups need different privacy defaults.
- Health checks should not be cron by default; scheduled checks are local machine configuration and should be opt-in.
- Sync `core-rules.md`, skills, and memory; do not sync app state/cache/credentials.
- Chezmoi's `--promptString` matches the visible prompt text, not the template key; a headless mismatch tries `/dev/tty` and fails.
- Taking over `.zshenv`, `.zprofile`, `.profile`, or `.bash_profile` as whole-file templates can erase unrelated user settings; use the bundled `modify_` scripts to own only the marked loader block.
- A Python venv is not portable across operating systems or home paths. Rebuild it from Item 34 and expose it through the neutral bridge instead of syncing or cloning the runtime.
- `CHEZMOI_SOURCE` in the bundled installer is a script option variable, not a native chezmoi environment variable; direct CLI verification must pass `--source` when using a non-default source.
- Homebrew may spend several minutes auto-updating before the first `brew install chezmoi` prints useful progress.
- Never replace an unexpected physical file or a symlink to a different target automatically; back it up and resolve the conflict first.
- A migration manual is part of portability because future setup context is otherwise lost.

## FAQ Converted To Codex

### I already have a personal assistant data layer. Does this replace it?

No. Use the existing `codex_symlink` as the global data-layer root. Keep private memory out of the public `codex_installation` repo.

### Should Codex credentials be synced?

No. Each device should log in independently. Do not copy auth tokens or OAuth files.

### Can system skills be synced?

Do not edit or move `.system` skills. They are managed by Codex. Only custom skills should be backed up or mirrored.

### What if iCloud or another sync tool mishandles symlinks?

Prefer real files in the cloud mother folder and local symlinks pointing to those real files. Verify with the health check. If a target is broken, stop and restore from backup rather than guessing.

### What if two computers edit the same memory file?

Expect conflicts. Resolve with file comparison or Git history. Avoid simultaneous edits on multiple machines.

### How should Windows symlinks be handled?

Windows symlinks may require developer mode or administrator permissions. If the user is not comfortable with that, avoid symlinks and use copy/install steps plus Git backup.

### Can the user switch sync providers later?

Yes. Back up first, choose a new mother folder, move only approved portable assets, verify, then update the migration note.

### Can the user publish skills but keep memory private?

Yes. Use separate repos or a strict `.gitignore`. Public repos should exclude personal memory, drafts, journals, people notes, and private files.

## Attribution Note

The source file credits Raymond Hou / 雷蒙 and is licensed CC BY-NC-SA 4.0 for personal use. Anything reused from it is redistributed here under the same CC BY-NC-SA 4.0 terms (ShareAlike), with attribution kept and commercial use excluded. The integrated snapshot is frozen at `b2cd801` (2026-05-24); upstream relicensed to paid-students-only on 2026-07-18 (commit `ec7b3b8`), so no content from after that date is used. Keep attribution in derived notes when quoting or redistributing source-derived material. This file is the Codex-specific adapter playbook inside a three-Agent shared skill; Claude and AntiGravity use the companion compatibility references and the same portability contract.
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_REFERENCES_CODEX_PLAYBOOK_MD_4F30E54D07

# cross-device-sync/references/global-settings-spec.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/references/global-settings-spec.md")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/references/global-settings-spec.md" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_REFERENCES_GLOBAL_SETTINGS_SPEC_MD_8CD5E9DFC7'
# Cross-Agent Global Settings Spec

This reference adapts AI agent global-setting guides into the `cross-device-sync` portability model. Treat source guides for Claude Code, OpenCode, Gemini/AntiGravity, or other agents as source context, not Codex paths to copy literally.

## Agent Surfaces

| Agent | User-level rule/config location | Notes |
| --- | --- | --- |
| Codex App / Codex CLI | `{{CODEX_HOME}}/AGENTS.md`, `{{CODEX_HOME}}/skills`, `{{CODEX_CONFIG}}` | `AGENTS.md` may be a symlink to a portable global rules file. MCP config uses Codex TOML, not Claude/OpenCode JSON. |
| Claude Code | `{{CLAUDE_HOME}}/CLAUDE.md`, `{{CLAUDE_HOME}}/skills/`, `{{CLAUDE_HOME}}/rules/` | `CLAUDE.md` can be a symlink to the shared core rules. A project `CLAUDE.md` should import `AGENTS.md` with `@AGENTS.md` when both agents share the project. |
| OpenCode | `{{HOME}}/.config/opencode/opencode.json`, `instructions/` | JSON must remain valid; do not print full config if it may contain secrets. |
| AntiGravity / Gemini | `{{GEMINI_HOME}}/GEMINI.md`, `{{GEMINI_CONFIG}}/skills/`, `{{GEMINI_CONFIG}}/mcp_config.json` | Current global rule and skills entrypoints are `GEMINI.md` and `config/skills`. Older `config/AGENTS.md` and `config/plugins/codex/skills` may remain as temporary compatibility aliases. |

## Placement Rules

- Cross-agent durable policy belongs in `{{SYNC_ROOT}}/core-rules.md` or another approved shared Markdown policy file.
- Portable global skill packages belong in `{{SYNC_ROOT}}/skills/<skill-name>`; each agent exposes compatible packages through its native global skills entrypoint.
- Project rules belong in project `AGENTS.md`, not in global skills.
- Per-agent live config files are adapters. Keep their format separate and generate or update them only after user approval.
- Do not create a standalone global-settings skill when the content is actually portability, compatibility, or global-rule placement policy; merge it into `cross-device-sync`.
- Create a separate focused skill only when there is a real repeatable operation, deterministic script, or domain workflow that should trigger independently.

## Voice Reply Rules

- Trigger voice reply only when explicitly requested: "用語音回答", "唸出來", "唸給我聽", "用語音講結論".
- Spoken script should be 100-250 Chinese characters when possible.
- Prefer conclusion and next action; keep details in text.
- Ask for female or male before TTS unless the request already specifies it; do not synthesize while gender is unknown.
- Engine order for replies, narration and clones: see `knowledge/聲音生成路由.md` (the only master); every TTS call goes through `voice-reply`.
- Confidential text: `voice-reply --engine say --voice-gender female|male` (on-device voices of that gender only).
- Edge-TTS is a cloud TTS service. Do not use it for sensitive text unless the user accepts that boundary.
- Do not substitute voice cloning. Authorized voice cloning runs only on explicit request through `voice-reply --breeze-profile` (clone order in `knowledge/聲音生成路由.md`); confidential text adds `--engine say`, which skips the Breeze Blue cloud clone. `voxcpm2-voice-cloner` is used directly only to set up the runtime and create or record a profile.

## Speech-To-Text Rules

- Formal transcription uses Groq Whisper `whisper-large-v3-turbo` first.
- Missing or invalid credentials, API/network/quota/model/upload failure, or an
  explicit local-only requirement immediately falls back to local
  faster-whisper `large-v3-turbo`.
- whisper.cpp is only for an explicitly requested fast preview.
- SenseVoice is supplementary for Chinese/Cantonese cross-checks, language,
  emotion, and sound-event tags; it is not the formal subtitle route.
- MacWhisper is the final Whisper option and its timestamps must be validated.
- Python `openai-whisper`, OpenAI Whisper API, HyperFrames' local transcription,
  and other wrappers are not defaults. Use them only for an explicitly
  requested comparison or an approved project-specific exception.
- Use the shared preferred-route adapter for SRT/HyperFrames inputs and report
  the actual engine plus any Groq fallback reason.

## Startup / Shutdown Sync

The shared skill root provides `startup-sync` and `shutdown-sync` for Codex, Claude, and AntiGravity. When adapting source rules:

- `開工` means read project rules and required `HANDOFF.md`, run the guarded chezmoi startup checkpoint, then inspect cockpit, Git/GitHub/hosting state and avoid unasked project writes.
- `收工` means create or update required `HANDOFF.md`, run the chezmoi shutdown checkpoint, summarize changes, sync allowed mirrors, update cockpit, check Git state, and ask before commit/push unless explicitly requested.
- Item 10 owns project initialization/startup/shutdown behavior. Item 16 owns machine bootstrap, agent adapters, chezmoi, and cross-device repair.
- `chezmoi add` is not a routine shutdown action. Use it only for a newly approved bootstrap whitelist entry after adding a portable `.syncRoot` template, backing up, and reviewing the source diff.

## Chezmoi / Dotfiles

- Chezmoi is the required bootstrap and adapter manager for the cross-device profile. Cloud storage or Git still synchronizes the durable content; symlinks remain the live entrypoint mechanism.
- Keep machine-specific `syncRoot` data in the local chezmoi config. The source state stores templates such as `{{ .syncRoot }}/core-rules.md`, not one user's cloud account path.
- Manage Codex, Claude, and AntiGravity entrypoints separately. Never symlink their incompatible MCP, auth, session, cache, or full settings files together.
- Manage one neutral Python command bridge for all three Agents: `{{HOME}}/.local/share/agent-tools/python-tools` points to the device-local runtime, and `{{HOME}}/.config/agent-tools/python-tools.env` adds its `bin` directory to Agent shells.
- Keep `pythonToolsHome` machine-specific in local chezmoi data. Do not sync a venv or hardcode the author's runtime path into the portable source.
- Always run a dry-run/diff, create a timestamped backup, and stop on physical-file or mismatched-symlink conflicts before apply.
- Never add secrets, session files, OAuth tokens, cookies, or local state DBs to dotfiles.
- Do not add a dotfiles remote, commit, or push unless the user explicitly asks. A dirty-source warning from `chezmoi doctor` is expected before the source is intentionally versioned.

### Required install routes

| Platform | Preferred chezmoi installation |
| --- | --- |
| macOS with Homebrew | `brew install chezmoi` |
| Windows native | `winget install twpayne.chezmoi` |
| Linux / WSL | Distribution package manager when current enough; otherwise the official installer into `{{HOME}}/.local/bin` |

Use `cross-device-sync/scripts/bootstrap-agent-sync.sh` on macOS, Linux, or WSL. Its default is dry-run; writes require `--apply`, and automatic chezmoi installation additionally requires `--install-chezmoi`.

### Verified pitfalls

- Homebrew may auto-update before downloading chezmoi, so a quiet period is not automatically a failure. Wait for the final bottle/install result before switching routes.
- `--promptString` matches the visible prompt text, not the stored data key. For the bundled template, headless initialization must pass `--promptString "Portable AI assistant sync root=<path>"` and `--promptString "Local Python tools runtime=<path>"`; using the data keys directly can try to open `/dev/tty` and fail in a headless Agent shell.
- `CHEZMOI_SOURCE` is a LazyPack/script environment variable, not a native chezmoi global flag. Direct CLI verification of an alternate source must use `chezmoi --source <path> ...`.
- Existing physical files or symlinks pointing elsewhere are conflicts. Back them up and resolve them intentionally; do not force-apply over them.
- Do not use a normal chezmoi file template for `.zshenv`, `.zprofile`, `.profile`, or `.bash_profile`; the bundled `modify_` scripts own only the marked Python-tools loader block and preserve existing aliases, key loaders, and environment settings.

## Speech Input Assumptions

Speech-to-text mistakes should be handled by the dedicated `voice-input-normalization` skill. The shared principle is:

- infer obvious low-risk corrections from context
- confirm before acting on ambiguous names, paths, commands, numbers, dates, money, destructive actions, or authorization
- do not silently rewrite critical details into guessed values
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_REFERENCES_GLOBAL_SETTINGS_SPEC_MD_8CD5E9DFC7

# cross-device-sync/references/multi-agent-compatibility.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/references/multi-agent-compatibility.md")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/references/multi-agent-compatibility.md" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_REFERENCES_MULTI_AGENT_COMPATIBILITY_MD_8767475F57'
# Multi-Agent Compatibility Audit

Use this checklist to keep Codex, Claude, and AntiGravity on the same durable assistant setup.

The goal is not to make every app read the same config folder. The goal is to keep the user's rules, skills, workflows, memory, and migration notes in portable Markdown/packages, then expose each AI agent to those assets through that agent's own supported entrypoints.

## Core Principle

Share durable assets. Convert app-specific settings. Never sync secrets or local runtime state.

Durable assets:

- `SYNC_ROOT/core-rules.md`
- portable skill packages under `SYNC_ROOT/skills`
- reusable memory and preference notes under `SYNC_ROOT/memories`
- workflow notes under `SYNC_ROOT/workflows`
- knowledge indexes under `SYNC_ROOT/knowledge`
- project `AGENTS.md` files and Obsidian project cockpits

Device-local assets:

- Codex `config.toml`
- agent-specific settings files
- plugin manifests and caches
- session databases and logs
- auth files and OAuth tokens
- shell snapshots and temp files
- Python virtual environments, binary wheels, compiled extensions, and model caches

## Audit Steps

### 1. Confirm The Rules Source Of Truth

Check:

```bash
test -f "{{SYNC_ROOT}}/core-rules.md" && echo "core-rules exists"
test -L "{{CODEX_HOME}}/AGENTS.md" && readlink "{{CODEX_HOME}}/AGENTS.md"
```

Expected:

- `{{SYNC_ROOT}}/core-rules.md` exists.
- `{{CODEX_HOME}}/AGENTS.md` points to `{{SYNC_ROOT}}/core-rules.md`.
- There is no separate legacy global rules file competing with `core-rules.md`.

Supported entrypoints:

- Codex uses `{{CODEX_HOME}}/AGENTS.md` and `{{CODEX_HOME}}/skills`.
- Claude Code uses `{{CLAUDE_HOME}}/CLAUDE.md` and `{{CLAUDE_HOME}}/skills`.
- AntiGravity uses `{{GEMINI_HOME}}/GEMINI.md` and `{{GEMINI_CONFIG}}/skills`.
- Older AntiGravity `{{GEMINI_CONFIG}}/AGENTS.md` and `{{GEMINI_CONFIG}}/plugins/codex/skills` may remain as compatibility aliases during a verified migration.
- All three entrypoints point to the same durable `{{SYNC_ROOT}}/core-rules.md` and `{{SYNC_ROOT}}/skills` through their native paths.

If a fourth agent is added later, give it a thin native adapter to the same durable assets after validating its supported formats.

### 2. Classify Skills And Workflows

Check:

```bash
find "{{SYNC_ROOT}}/skills" -maxdepth 2 -name SKILL.md -print | sort
find "{{SYNC_ROOT}}/workflows" -maxdepth 2 -type f -print 2>/dev/null | sort
```

Classification:

| Asset | Default decision |
|---|---|
| Agent Skills-compatible `SKILL.md` package | Portable source, keep under `SYNC_ROOT/skills`; document the three native execution adapters whenever tools or invocation differ |
| Project-only skill | Keep in project `000_Agent/skills` |
| Draft workflow | Keep in `SYNC_ROOT/workflows` until promoted |
| Runtime plugin cache | Local-only, do not sync |
| Agent marketplace install metadata | Local-only or reinstall per app |

Do not symlink project `000_Agent/skills` into the shared global skills source.

### 3. Check MCP And External Tools

MCP settings are usually not directly portable because each app has its own config format and permission model.

Audit:

```bash
test -f "{{CODEX_CONFIG}}" && sed -n '1,220p' "{{CODEX_CONFIG}}"
```

Classify each integration with three adapter columns:

- Codex connector／plugin or Codex TOML MCP route
- Claude connector／plugin, `.mcp.json`, or Claude native config route
- AntiGravity／Gemini connector, MCP config, or native tool route
- shared local CLI route
- approved API route with secret stored outside repo
- browser/manual fallback

Rule: convert settings by intent. Do not symlink one agent's config file into another agent's config location. Every required integration must document all three adapters or an explicit shared fallback.

### 4. Check Memory And Durable Preferences

Portable memory should be human-readable Markdown or structured notes, not raw session history.

Check:

```bash
find "{{SYNC_ROOT}}/memories" -maxdepth 2 -type f -print 2>/dev/null | sort
```

Good candidates:

- durable preferences
- reusable decisions
- project naming conventions
- path rules
- repeated troubleshooting knowledge

Do not sync:

- raw session databases
- private logs
- app telemetry
- generated summaries containing secrets
- OAuth or token caches

### 5. Check Project Rules And Cockpits

For each active project:

- project root has `AGENTS.md`
- Obsidian cockpit exists under the expected project library path
- `AGENTS.md` points to stable project rules, not daily progress
- cockpit carries progress, next actions, and sync notes

Keep the same project `AGENTS.md` as canonical. Claude receives a thin `CLAUDE.md` import; AntiGravity uses the same project contract through its native rule discovery. Do not fork the rules.

Claude Code does not read `AGENTS.md` directly. For a shared project, use a thin project `CLAUDE.md` containing `@AGENTS.md`, then append only genuinely Claude-specific instructions.

### 5.1 Check Chezmoi Ownership

When chezmoi is part of the selected profile, verify:

```bash
chezmoi source-path
chezmoi diff
chezmoi status
chezmoi doctor
```

Expected:

- `diff` and `status` are empty after apply.
- rule and skill entrypoints are managed symlinks pointing to the selected `SYNC_ROOT`.
- the source state contains templates, not a public copy of one user's cloud account path.
- no auth, session, MCP credential, cookie, cache, or local database is managed.
- a dirty working-tree warning is acceptable until the user chooses and authorizes private dotfiles versioning.

### 5.2 Check The Shared Python Command Surface

The runtime is local to each computer, but its command surface is shared by all three Agents:

```bash
test -L "{{HOME}}/.local/share/agent-tools/python-tools"
readlink "{{HOME}}/.local/share/agent-tools/python-tools"
test -f "{{HOME}}/.config/agent-tools/python-tools.env"
zsh -lc 'command -v python-tools-python'
```

Expected:

- the neutral bridge points to the device-local `{{CODEX_HOME}}/python-tools` runtime, or to the explicit machine-local `pythonToolsHome` selected during bootstrap
- `.zshenv`, `.zprofile`, `.profile`, and `.bash_profile` contain one managed loader block while preserving all unrelated shell content
- Codex, Claude, and AntiGravity use the same wrapper names from the neutral bridge; do not build three virtual environments or maintain three divergent wrapper directories
- a new computer installs Item 34 to rebuild the runtime and Item 16 to recreate the bridge; the venv itself is never placed in cloud storage, Git, LazyPack, or Obsidian
- optional wrappers such as `cli-hub`, `taigi-teaching-agent`, and `voice-reply` appear in the same shared `bin` directory after their owning LazyPack items are installed

### 6. Check Commands, Hooks, And Agent Delegation

Do not copy commands or hooks across tools literally.

Classify:

| Source item | Multi-agent route |
|---|---|
| repeated workflow prompt | convert to skill or workflow note |
| one-off prompt | convert to prompt template |
| hook | rewrite only after checking target event model and permissions |
| agent delegation pattern | convert to checklist, validation pass, or explicit subtask only when the target supports it |
| app plugin | reinstall or rebuild for the target app |

### 7. Produce The Report

Use this format:

```text
## 現況摘要
- 專案位置：
- 同步方式：
- Codex 已有：
- 其他 AI agent 可共用：

## 可攜資產
-

## 需要轉換的資產
-

## 不應同步的資產
-

## 風險清單
1.
2.
3.

## 建議修改清單
高優先：
-

中優先：
-

低優先：
-

## 下一步執行計畫
1. 先改哪些檔案：
2. 需要備份哪些檔案：
3. 哪些步驟要等使用者確認：
```

For an audit-only request, do not edit files. For an implementation request, apply the approved compatibility contract and then rerun the deterministic audit.

## Fit With LazyPack Item 16

This audit and the deterministic chezmoi bootstrap belong inside LazyPack Item 16 because they manage machine portability and agent adapters. Project creation, `HANDOFF.md`, startup, and shutdown remain in Item 10.
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_REFERENCES_MULTI_AGENT_COMPATIBILITY_MD_8767475F57

# cross-device-sync/references/shared-agent-helpers.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/references/shared-agent-helpers.md")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/references/shared-agent-helpers.md" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_REFERENCES_SHARED_AGENT_HELPERS_MD_3959F9AF6C'
# Shared Agent Helpers

Four optional helpers for running Codex, Claude and AntiGravity side by side. The sync workflow does not depend on any of them; install the ones the user asks for.

Formats below were checked on 2026-10-17 against Claude Code 2.1.287, Codex CLI 0.162.1 with the Codex hooks documentation, the hooks documentation bundled in AntiGravity's language server, OpenUsage 0.7.12 and the ChatGPT remote-connections documentation. Section 4 was checked on 2026-10-24 against the scheduled tasks on this machine, Codex automation files and the scheduling documentation bundled in AntiGravity 2.26.0. Re-check before relying on a detail after an app update.

## 1. Device and time on every prompt

The host app gives the model the date at most. It does not tell it the time or which of several machines it is on, so the model guesses paths, installed tools and what "today" means. `scripts/agent-context-hook.py` adds one line before each turn:

```text
目前裝置：<ComputerName>｜2026-10-17（六）11:20 UTC+08:00
```

The name comes from `$AGENT_DEVICE_NAME`, else the macOS ComputerName, else `%COMPUTERNAME%`, else the hostname. Set `AGENT_DEVICE_NAME` when two machines share a name.

Agent execution notes:

- Shared steps: `python3 scripts/agent-context-hook.py install --agent all` shows what would change; add `--apply` to write (each config is backed up next to itself as `<name>.bak.<timestamp>`); `status` lists where it is registered and prints a sample line; `uninstall --agent <name> --apply` removes it. The registered command reaches the script through that agent's own skills entrypoint, so no machine-specific path is stored.
- Codex adapter: `~/.codex/hooks.json`, event `UserPromptSubmit`, output `hookSpecificOutput.additionalContext`. Codex skips any new or edited hook until the user opens `/hooks` in Codex and trusts it; trust again after the hook definition changes.
- Claude adapter: `~/.claude/settings.json`, event `UserPromptSubmit`, same output shape. Sessions started after the install pick it up.
- AntiGravity adapter: `~/.gemini/config/hooks.json` (the global customization root, next to `skills/` and `mcp_config.json`), named hook `agent-context` on `PreInvocation`, output `injectSteps[].ephemeralMessage`. `PreInvocation` fires before every model call, and an ephemeral message is dropped after the turn, so repeated calls do not pile up. Restart AntiGravity after installing.
- Fallback: where hooks are unavailable, the agent runs `date` and reads the machine name itself whenever time or device matters.
- Verification: in a new session, ask the agent to quote the line that starts with 「目前裝置：」 word for word. The line goes into the model's context only; the message shown in the chat stays exactly as typed, so not seeing the line on screen is expected and is not a failed install. The line is short and fresh time matters, so it is injected on every turn with no cooldown.
- Windows: the installer writes `py -3 "%USERPROFILE%\…"`; this branch has not been run on Windows yet.

## 2. Remaining quota across agents (macOS)

OpenUsage (`robinebers/openusage`, MIT, signed and notarized) is a menu-bar app that shows session and weekly limits with reset times for Claude, Codex, AntiGravity and other providers. It needs macOS 15 or later.

- Install: `brew install --cask openusage`, or the DMG from its releases page. It updates itself in place.
- What it touches: it reuses credentials the agents already keep (keychain, auth files). For Claude Desktop it asks macOS once for read access to the `Claude Safe Storage` keychain item.
- What it sends: an anonymous daily activity ping and crash reports, always. Extra anonymous analytics are on by default; the user turns them off in Settings → Privacy → Help Make OpenUsage Better.
- Local endpoint: while the app runs it serves usage numbers, never credentials, at `http://127.0.0.1:6736/v1/limits`. Web pages open in a browser can read that address too.
- How an agent reads quota: `curl -s http://127.0.0.1:6736/v1/limits` returns JSON with `providers[]` (`id`, `plan`, `resources`, `stale`). Prefer this to the bundled CLI (`/Applications/OpenUsage.app/Contents/Helpers/openusage <provider>`), which reads credentials itself and can sit waiting on a macOS keychain prompt. Putting the CLI on `PATH` (Settings → Command Line → Install…) needs an administrator prompt, so the user does it.
- Use: check the remaining window before a long or costly run; when one agent is close to its limit, write `HANDOFF.md` and continue in another agent.
- Codex, Claude and AntiGravity adapters: identical, the same `curl` call from the terminal. Fallback on Windows or Linux: each vendor's own usage page.

## 3. Steering from a phone

In remote-control mode the phone only sends prompts and approvals. Files, MCP servers, credentials and sandbox rules stay on the computer, which must stay awake and online.

Some phone apps can also run a task in the vendor's cloud instead of on this computer. A cloud run cannot see this computer's files, skills, MCP servers or credentials, only what is uploaded or connected to it. Before sending a task from the phone, check whether it targets the named computer or the cloud: work that needs local projects, tools or logins goes to the computer; for a cloud run, share only the files the task needs.

- Claude adapter: Claude Code Remote Control. In the desktop app, Settings → "Connect new sessions to Remote Control" connects every new local session (a single session also has its own Remote Control switch). In a terminal session use `/remote-control` (alias `/rc`). To let the phone start new sessions, run `claude remote-control --name "<name>"` (alias `claude rc`) in a terminal tab inside the project folder and leave it open; `--permission-mode` sets the mode for sessions it starts. The terminal setting `remoteControlAtStartup` connects every CLI session. On the phone, open the Claude app → Code, or claude.ai/code.
- Codex adapter: on the computer, open the ChatGPT desktop app's Settings, go to Connections, pick "Control this Mac or PC" and press Set up; then scan the QR code it shows with the ChatGPT mobile app. The computer then appears under Codex (older apps: Remote). Setup cannot start from the Codex CLI. Signing out of ChatGPT turns Remote Control off but keeps the pairing; turn it on again after signing back in.
- AntiGravity adapter: reach the same computer through the Claude or Codex route above and hand the task over with `HANDOFF.md`, or continue on another machine through the GitHub and `HANDOFF.md` workflow.
- Verification: start a short read-only task from the phone and confirm it runs in the expected folder on the computer.

## 4. Scheduled runs across agents

Use a schedule for work that should happen at a set time without the user, such as weekly updates or upstream tracking. Each agent has its own local scheduler. Register each job in exactly one of them, so the same job never runs twice.

- Claude adapter: Claude Code Desktop scheduled tasks (Scheduled in the sidebar). Each run is a fresh session in the task's folder. The model and the permission mode are chosen in the task's Edit form; left alone, runs use the default model and settings. Runs need the app open, and a run that fell due while it was closed starts at the next launch. Cloud routines run on Anthropic's servers and cannot read this computer's files.
- Codex adapter: Codex app automations, stored as `~/.codex/automations/<id>/automation.toml` with `kind = "cron"`, an `rrule`, the prompt, `model`, `reasoning_effort`, `execution_environment = "local"` and the working folders in `cwds`. For one unattended command, the system scheduler can also call `codex exec`.
- AntiGravity adapter: a scheduled automation is a sidecar, `~/.gemini/config/sidecars/<slug>/sidecar.json`, whose `args` is an array: the cron expression, then the command that opens a new conversation with the prompt, for example `{"builtin": "schedule", "args": ["0 6 * * 1", "agentapi", "new-conversation", "<prompt>"], "restart_policy": "always", "description": "<what it does>"}`. Each run starts a new conversation. Prefer creating it through AntiGravity's own automation command and treat the folder it writes to as authoritative. The in-conversation `schedule` tool is a timer for the current task, not a recurring job.
- Fallback: macOS `launchd` (or cron) calling the agent's non-interactive CLI and logging to a file.
- Verification: find the job in its scheduler, start it once by hand, and read the report it wrote.

Rules for every scheduled job:

- The prompt stands on its own. A run remembers nothing of the conversation that created it, so give it the paths, the rules it must follow and the report format.
- It has a stop condition: a preflight that stops on a dirty repo, a missing login or another agent at work, a cap on retries, and no open-ended loop.
- It writes its result to a file or report, because nobody is watching while it runs.
- Do not put several jobs in the same time slot when they restart a shared service or change the same set of files; give such a job a slot of its own.
- Each run is cheap, but runs add up and quietly eat the usage quota. Start with few jobs, watch a week of usage, then add more.
- Deleting, publishing, paying and sending stay behind a human gate; a scheduled run prepares them and waits for the user. A commit and push to the user's own private repo that passes every check in `core-rules.md` (commit and push section) is not publishing in this sense.

Choosing the trigger:

| Need | Trigger | Watch out for |
| :-- | :-- | :-- |
| A set time | Schedule (cron) | A local schedule stops while the computer sleeps or is off; around-the-clock work needs a server |
| An outside event, such as a payment or a form | Webhook | It needs a public address, and it must verify the sender's signature before acting; review checklist: `knowledge/security-review-checklist.md`〈接收 Webhook 的端點〉 |
| A moment in the agent's own work: a prompt, a new session, a commit | Hook | Keep it short and fast; see section 1 |
| Build, test or deploy on every push | CI/CD | Free minutes are limited; avoid loops |
| Keep a long-running process alive | Watchdog or process manager | Cap restarts, or a program that crashes on start restarts forever |
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_REFERENCES_SHARED_AGENT_HELPERS_MD_3959F9AF6C

# cross-device-sync/references/source-adaptation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/references/source-adaptation.md")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/references/source-adaptation.md" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40'
# Source Adaptation: Cross-Device Assistant Setup

Source type: external assistant portability guide

The source document described moving an assistant app configuration into a portable user-owned folder, backing it up, linking it back into the app, adding optional GitHub backup, generating a health-check script, and writing a migration manual.

The current version keeps the useful operating model but exposes durable assets through native Claude Code, Codex, and AntiGravity adapters. Chezmoi manages device bootstrap and adapter reconstruction; it does not replace cloud content synchronization.

## Preserved Ideas

- Treat assistant setup as a user-owned portable asset, not a vendor-owned hidden folder.
- Pick the sync route based on device mix, not trendiness.
- Back up before moving files or creating symlinks.
- Keep portable `core-rules.md`, skills, and durable memory separate from machine-local state.
- Use GitHub as optional versioned offsite backup, preferably private.
- Generate health checks and migration notes so future device changes are repeatable.

## Converted Assumptions

| Original source-guide idea | Shared package and three native adapters |
|---|---|
| Source app config root is the main config root | `{{SYNC_ROOT}}` stores durable shared assets; each Agent keeps its own config root |
| Source-specific skills path stores skills | `{{SYNC_ROOT}}/skills` stores shared global packages and all three native entrypoints point to it |
| Source app rule file is the rule file | `AGENTS.md` is the project rule file; cross-tool global rules belong in `{{SYNC_ROOT}}/core-rules.md` |
| Source app command shortcuts are user-facing entry points | Shared metadata and user intent define triggers; native invocation is an adapter |
| Source app delegation format is part of the workflow | Shared task boundaries remain stable; each Agent uses its supported delegation or validation mechanism |
| The source guide creates a single `000_Agent/` data folder | This user's global assistant data lives under `codex_symlink/`; project-local data may use each project's `000_Agent/` |
| Source examples use the original author's own agent name | Use the user's own assistant name and configured `{{SYNC_ROOT}}` / `{{OBSIDIAN_VAULT}}` placeholders |
| One app folder is the shared source | Keep `{{SYNC_ROOT}}` as the shared content source and use per-agent entrypoint adapters managed by chezmoi |

## Shared Safety And Adapter Changes

- Installing the skill alone must not move or symlink live agent assets. The bundled bootstrap defaults to dry-run and requires explicit `--apply`.
- Any future sync setup must be plan-first and approval-gated because it can affect all three Agent environments.
- The default sync approach for this user should align with Google Drive project folders and Obsidian project cockpits.
- The existing assistant architecture uses Google Drive `codex_symlink/` as the global layer for `skills/`, `memories/`, `workflows/`, and `knowledge/`; project-local data may still use each project's `000_Agent/`.
- Do not assume the visibility of `{{GITHUB_USER}}/{{SETUP_REPO_NAME}}`. Before pushing, check it with `gh repo view --json visibility`; when it is public, private backups and personal memory must not be staged or tracked there. LazyPack content is always written as if it were public.
- System or bundled skills managed by any Agent remain local adapters and should not be edited or moved into the shared source manually.
- Global skill changes must update the Obsidian mirror note at `專案庫/codex_installation/全域 Skills/全域 Skills 同步.md`.

## Interview Questions

Use short Traditional Chinese questions, usually one round:

1. 你要同步的裝置組合是什麼：只有一台、多台 Mac、Mac + Windows、Windows/Linux 為主，或其他？
2. 你想用哪個同步管道：Google Drive、iCloud、Dropbox、OneDrive、GitHub only，或讓 Codex 推薦？
3. 要不要加 GitHub 版本備份：私有 repo、公開 repo、不要、之後再說？
4. 健康檢查要怎麼跑：手動、每週、或排程？

After answers, summarize:

- device mix
- selected sync route
- backup/versioning route
- health-check cadence
- exact paths that would be touched
- exact files excluded for safety

Then wait for user approval before changing state.

## Suggested `.gitignore` Blocks

For private backups:

```gitignore
# Secrets and credentials
.env
.env.*
**/credentials.json
**/*.key
**/.credentials.json
**/token*

# Agent-local or machine state
.codex/tmp/
.codex/cache/
.codex/sessions/
.codex/auth*
.codex/log/
.codex/*.sqlite*
.codex/config.local.toml

# System and build noise
.DS_Store
Thumbs.db
*.log
node_modules/
.venv*/
__pycache__/
```

For public backups, add:

```gitignore
# Personal or private memory
000_Agent/memories/
100_Todo/drafts/
100_Todo/archive/
300_Journal/
500_People/
*.private.md
```

Adjust these blocks to the actual folder layout before writing them.

## Health Check Shape

A cross-agent health check should verify:

- selected mother folder exists
- approved portable files exist
- custom skill folders each contain `SKILL.md`
- `SKILL.md` frontmatter includes `name` and `description`
- symlink targets exist if symlinks are used
- Git repo has a remote if GitHub backup was selected
- ignored sensitive files are not staged

The check should not print secrets, token contents, or private memory contents.

`{{SYNC_ROOT}}/skills` remains the package source of truth. Codex, Claude, and AntiGravity may expose it through their documented global skill entrypoints; those entrypoints are adapters, not additional sources of truth. Project-local skills remain in the project's documented local skill folder.

## Completeness Update

The first installed version summarized the source at a high level. The complete portability conversion now lives in `codex-playbook.md` and covers:

- Section A preflight and four-question interview
- Section B mandatory backup
- Section C sync architecture and provider routes
- Section D private/public GitHub backup guidance
- Section E Codex health-check script shape
- Section F migration manual template
- Section G completion checklist
- Section H multi-agent compatibility audit, adapted from a later cross-tool health-check guide
- pitfalls and FAQ converted from the source app into shared guidance plus Codex, Claude, and AntiGravity adapters

## 2026-06-01 Multi-Agent Compatibility Addition

The later source was reviewed as a portability health-check pattern. Its concepts were converted into a generic multi-agent audit instead of copying one runtime's paths and hooks literally.

Preserved ideas:

- audit before modifying files
- distinguish durable Markdown assets from app-specific settings
- map rules, skills, tools, memory, commands, hooks, and agent delegation separately
- convert settings formats instead of symlinking incompatible app config files
- output risks and suggested next steps before execution

Three-agent compatibility conversion:

- source-specific names are not used as operating surfaces
- `{{SYNC_ROOT}}/core-rules.md` is the cross-agent global rules source of truth
- Codex, Claude, and AntiGravity keep native symlink entrypoints
- `{{SYNC_ROOT}}/skills`, `memories`, `workflows`, and `knowledge` remain the portable assistant data layer
- all three Agents read those durable assets through their own supported entrypoints

## 2026-07-20 Chezmoi And Three-Agent Bootstrap

The architecture was expanded after the user clarified that Claude Code remains a future target and that LazyPack must retain first-install capability even when a tool is not installed on the current computer.

Kept and strengthened:

- chezmoi as the required new-device bootstrap and adapter manager
- symlinks as the final live connection to shared content
- one shared `core-rules.md` and one shared skill-package source
- per-agent native entrypoints for Claude Code, Codex, and AntiGravity
- first-time detection, installation guidance, timestamped backup, dry-run, apply, and verification

Integrated from `mathruffian-dot/cross-device-agent-skills` at the architectural level:

- a small project `HANDOFF.md` for the latest cross-agent session state
- startup reads the handoff before proposing work
- shutdown refreshes the handoff but still requires explicit Git commit/push intent
- project `AGENTS.md` remains canonical; Claude receives a thin `CLAUDE.md` adapter instead of a forked rule set

Do not copy the upstream lowercase paths, `git add .`, Claude-only home assumptions, or commit/push behavior literally.
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40

# cross-device-sync/scripts/agent-context-hook.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/agent-context-hook.py")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/agent-context-hook.py" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_AGENT_CONTEXT_HOOK_PY_C8A93766F0'
#!/usr/bin/env python3
"""Tell the model which device it runs on and the current local time, on every prompt.

Models only know the date the host app puts in the system prompt, and nothing about
which of several machines they are on. This hook adds one short line before each
model turn:

    目前裝置：MacBook Air｜2026-10-17（六）11:20 UTC+08:00

Subcommands:
  emit       print the line in the hook output format of one agent (reads stdin, ignores it)
  install    register the hook in an agent's user-level hook config (dry-run unless --apply)
  uninstall  remove it again (dry-run unless --apply)
  status     show where the hook is registered and print a sample line

Agent adapters:
  claude       ~/.claude/settings.json      hooks.UserPromptSubmit, hookSpecificOutput.additionalContext
  codex        ~/.codex/hooks.json          hooks.UserPromptSubmit, same output shape; Codex runs it only
                                            after the user trusts it in `/hooks`
  antigravity  ~/.gemini/config/hooks.json  named hook with PreInvocation, injectSteps.ephemeralMessage
                                            (dropped after the turn, so nothing piles up)

Device name: $AGENT_DEVICE_NAME, else the macOS ComputerName, else %COMPUTERNAME%, else hostname.
Standard library only and Python 3.9 compatible, because hooks run with /usr/bin/python3 on macOS.
--apply backs up each config file next to itself as <name>.bak.<YYYYmmdd-HHMMSS> before writing.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
MARKER = "agent-context-hook.py"
AG_HOOK_NAME = "agent-context"
WEEKDAYS = "一二三四五六日"

CONFIGS = {
    "claude": HOME / ".claude" / "settings.json",
    "codex": Path(os.environ.get("CODEX_HOME", HOME / ".codex")) / "hooks.json",
    "antigravity": HOME / ".gemini" / "config" / "hooks.json",
}
# Each agent calls the script through its own skills entrypoint, so the command
# carries no machine-specific path and keeps working after chezmoi rebuilds the links.
SCRIPT_VIA = {
    "claude": "$HOME/.claude/skills/cross-device-sync/scripts/agent-context-hook.py",
    "codex": "$HOME/.codex/skills/cross-device-sync/scripts/agent-context-hook.py",
    "antigravity": "$HOME/.gemini/config/skills/cross-device-sync/scripts/agent-context-hook.py",
}


def device_name() -> str:
    name = os.environ.get("AGENT_DEVICE_NAME", "").strip()
    if name:
        return name
    if sys.platform == "darwin":
        try:
            out = subprocess.run(["scutil", "--get", "ComputerName"], capture_output=True,
                                 text=True, timeout=2).stdout.strip()
            if out:
                return out
        except (OSError, subprocess.SubprocessError):
            pass
    return os.environ.get("COMPUTERNAME", "").strip() or socket.gethostname()


def context_line(now: dt.datetime | None = None) -> str:
    now = now or dt.datetime.now().astimezone()
    offset = now.strftime("%z")
    tz = f"UTC{offset[:3]}:{offset[3:]}" if offset else "local time"
    return (f"目前裝置：{device_name()}｜{now:%Y-%m-%d}（{WEEKDAYS[now.weekday()]}）"
            f"{now:%H:%M} {tz}")


def emit(agent: str) -> int:
    try:  # the payload is not needed; drain it so the agent never blocks on a full pipe
        sys.stdin.read()
    except (OSError, ValueError):
        pass
    line = context_line()
    if agent == "antigravity":
        out = {"injectSteps": [{"ephemeralMessage": line}]}
    else:
        out = {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": line}}
    print(json.dumps(out, ensure_ascii=False))
    return 0


def hook_command(agent: str) -> str:
    if os.name == "nt":  # untested adapter: py launcher plus the same entrypoint layout
        script = SCRIPT_VIA[agent].replace("$HOME", "%USERPROFILE%")
        return f'py -3 "{script}" emit --agent {agent}'
    return f'/usr/bin/python3 "{SCRIPT_VIA[agent]}" emit --agent {agent}'


def load(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise SystemExit(f"STOP {path} is not valid JSON ({exc}); fix it before installing")
    if not isinstance(data, dict):
        raise SystemExit(f"STOP {path} is not a JSON object")
    return data


def ours(handler: dict) -> bool:
    return MARKER in str(handler.get("command", ""))


def is_installed(agent: str, data: dict) -> bool:
    if agent == "antigravity":
        return any(ours(h) for h in (data.get(AG_HOOK_NAME) or {}).get("PreInvocation", []) or [])
    groups = (data.get("hooks") or {}).get("UserPromptSubmit", []) or []
    return any(ours(h) for g in groups for h in (g.get("hooks") or []))


def with_hook(agent: str, data: dict) -> dict:
    data = json.loads(json.dumps(data))
    handler = {"type": "command", "command": hook_command(agent), "timeout": 5}
    if agent == "antigravity":
        data[AG_HOOK_NAME] = {"PreInvocation": [handler]}
        return data
    groups = data.setdefault("hooks", {}).setdefault("UserPromptSubmit", [])
    groups.append({"hooks": [handler]})
    return data


def without_hook(agent: str, data: dict) -> dict:
    data = json.loads(json.dumps(data))
    if agent == "antigravity":
        data.pop(AG_HOOK_NAME, None)
        return data
    hooks = data.get("hooks") or {}
    kept = []
    for group in hooks.get("UserPromptSubmit", []) or []:
        handlers = [h for h in group.get("hooks") or [] if not ours(h)]
        if handlers:
            kept.append({**group, "hooks": handlers})
    if kept:
        hooks["UserPromptSubmit"] = kept
    else:
        hooks.pop("UserPromptSubmit", None)
    if "hooks" in data and not hooks:
        data.pop("hooks")
    return data


def write(path: Path, data: dict) -> str:
    backup = ""
    if path.is_file():
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        backup = str(path.with_name(f"{path.name}.bak.{stamp}"))
        shutil.copy2(path, backup)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)
    return backup


def change(agents: list[str], apply: bool, adding: bool) -> int:
    for agent in agents:
        path = CONFIGS[agent]
        data = load(path)
        present = is_installed(agent, data)
        if adding and present:
            print(f"{agent}: already installed in {path}")
            continue
        if not adding and not present:
            print(f"{agent}: not installed in {path}")
            continue
        new = with_hook(agent, data) if adding else without_hook(agent, data)
        verb, done = ("install", "installed") if adding else ("remove", "removed")
        if not apply:
            print(f"{agent}: would {verb} in {path} (dry-run; add --apply)")
            continue
        backup = write(path, new)
        print(f"{agent}: {done} in {path}" + (f" (backup {backup})" if backup else ""))
        if adding and agent == "codex":
            print("  codex: open Codex and run /hooks to review and trust it; until then Codex skips it")
    return 0


def status() -> int:
    for agent, path in CONFIGS.items():
        try:
            state = "installed" if is_installed(agent, load(path)) else "not installed"
        except SystemExit as exc:
            state = str(exc)
        print(f"{agent}: {state} ({path})")
    print(f"sample: {context_line()}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("emit")
    p.add_argument("--agent", required=True, choices=sorted(CONFIGS))
    for name in ("install", "uninstall"):
        p = sub.add_parser(name)
        p.add_argument("--agent", required=True, choices=sorted(CONFIGS) + ["all"])
        p.add_argument("--apply", action="store_true")
    sub.add_parser("status")
    args = ap.parse_args()
    if args.cmd == "emit":
        return emit(args.agent)
    if args.cmd == "status":
        return status()
    agents = sorted(CONFIGS) if args.agent == "all" else [args.agent]
    return change(agents, args.apply, adding=args.cmd == "install")


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_AGENT_CONTEXT_HOOK_PY_C8A93766F0

# cross-device-sync/scripts/apply-agent-guardrails.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/apply-agent-guardrails.py")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/apply-agent-guardrails.py" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_APPLY_AGENT_GUARDRAILS_PY_C26E39A3E3'
#!/usr/bin/env python3
"""Apply or verify the portable cross-agent guardrails.

Master: <SYNC_ROOT>/skills/cross-device-sync/assets/agent-guardrails.json (no machine-specific paths; ships inside the skill so LazyPack embeds it).
Targets: ~/.claude/settings.json (permissions.deny / permissions.ask; forbidden_claude_wildcard and
         forbidden_claude_paths are Claude-only, the latter written as full rule strings such as Read(//**/...))
         ~/.codex/rules/default.rules (arry-dangerous-rules block)

Only agents that are installed (config folder present or command on PATH) are touched; nothing is created
for an agent that is not installed.

--apply adds every master rule and keeps any other deny/ask rule already in settings.json (rules the user
added, e.g. Read(./.env)); a rule dropped from the master has to be removed from settings.json by hand.
After writing, --apply runs the same checks as verify and exits non-zero when one fails.

Verify (default, read-only) checks:
  CLAUDE drift            master rules missing from settings.json
  CODEX block             the managed block equals what the master renders now (not only that it exists);
                          MALFORMED when a marker is missing, repeated, or END comes before START
                          (--apply then refuses to touch default.rules)
  CODEX shell-ban         no forbidden rule in any *.rules file starts with a shell (static parse that
                          tolerates spaces and line breaks)
  CODEX allow             every decision="allow" rule is listed for review; whole-class interpreter allows
                          (perl -e, python3 -c, bash -c ...) are flagged
  CODEX execpolicy        when the codex command exists: must-block commands are forbidden, must-allow
                          commands are not, and the six usual shell wrappers are not banned as a class
                          (checked with --resolve-host-executables)
AntiGravity has no deny list; it is skipped here (see references/agent-guardrails.md).
Exit code: 0 when every check passes, 1 otherwise.
"""
from __future__ import annotations
import datetime
import argparse
import ast
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

BLOCK_START = "# >>> arry-dangerous-rules >>>"
BLOCK_END = "# <<< arry-dangerous-rules <<<"

SHELLS = {"bash", "zsh", "sh", "dash", "fish", "ksh", "csh", "tcsh", "pwsh", "powershell", "cmd"}
INTERPRETERS = SHELLS | {"perl", "python", "python3", "node", "ruby", "php", "osascript", "deno", "bun",
                         "npx", "lua", "tclsh"}
INLINE_FLAGS = {"-e", "-c", "-lc", "-ic", "-E", "-p", "--eval", "--print", "-Command", "-command", "/c", "/C",
                "--yes", "-y"}
# Fixed probes. A must-block probe is used only when the master forbids it, so the probe set follows the master.
MUST_BLOCK = ["git push --force", "git reset --hard"]
MUST_ALLOW = ["git status"]
SHELL_WRAPPERS = [["/bin/zsh", "-lc", "ls"], ["zsh", "-lc", "ls"], ["/bin/bash", "-lc", "ls"],
                  ["bash", "-lc", "ls"], ["/bin/sh", "-c", "ls"], ["sh", "-c", "ls"]]


def load_master(sync_root: Path) -> dict:
    p = sync_root / "skills" / "cross-device-sync" / "assets" / "agent-guardrails.json"
    legacy = sync_root / "rules" / "agent-guardrails.json"
    if not p.is_file():
        sys.exit(f"ERROR master not found: {p}")
    if legacy.is_file() and legacy.read_text(encoding="utf-8") != p.read_text(encoding="utf-8"):
        sys.exit(f"ERROR legacy copy at {legacy} differs from the master; merge or delete it before applying")
    return json.loads(p.read_text(encoding="utf-8"))


def _section(master: dict, name: str) -> list[str]:
    out: list[str] = []
    for key, val in master.get(name, {}).items():
        if key != "_comment":
            out.extend(val)
    return out


def wanted(master: dict) -> tuple[list[str], list[str], list[str], list[str]]:
    forbidden = _section(master, "forbidden")
    # Claude supports * anywhere; Codex prefix_rule cannot express these, so they stay Claude-only.
    wildcard = _section(master, "forbidden_claude_wildcard")
    # Full Claude rule strings (e.g. Read(//**/...)) written verbatim; Claude-only.
    paths = _section(master, "forbidden_claude_paths")
    ask = list(master["ask"]["git_publish"])
    return forbidden, wildcard, paths, ask


def backup(path: Path, backups: Path) -> Path | None:
    if not path.exists():
        return None
    backups.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    dest = backups / f"{path.name}.bak.{stamp}"
    # Two runs in the same second must not overwrite the first (original) backup.
    n = 1
    while dest.exists():
        dest = backups / f"{path.name}.bak.{stamp}-{n}"
        n += 1
    # copy, not copy2: the backup must carry today's mtime, or the retention cleanup
    # (which goes by mtime) would delete it as an old file.
    shutil.copy(path, dest)
    return dest


def installed(config_dir: Path, command: str, which=shutil.which) -> tuple[bool, str]:
    """An agent counts as installed when its config folder exists or its command is on PATH."""
    if config_dir.is_dir():
        return True, f"config folder {config_dir.name} present"
    if which(command):
        return True, f"command {command} on PATH"
    return False, f"no {config_dir.name} folder and no {command} command"


def master_rules(forbidden: list[str], wildcard: list[str], ask: list[str],
                 paths: list[str] | None = None) -> tuple[list[str], list[str]]:
    """Deny and ask rules exactly as written into settings.json (full strings, so Bash(sudo) and
    Bash(sudo:*) stay different rules)."""
    deny = [f"Bash({c}:*)" for c in forbidden] + [f"Bash({c})" for c in wildcard] + list(paths or [])
    return deny, [f"Bash({c}:*)" for c in ask]


def claude_state(path: Path) -> tuple[list[str], list[str]]:
    """Deny and ask rules currently in settings.json, as full strings."""
    if not path.is_file():
        return [], []
    perms = json.loads(path.read_text(encoding="utf-8")).get("permissions", {})
    return list(perms.get("deny", [])), list(perms.get("ask", []))


def drift(want: list[str], have: list[str]) -> tuple[list[str], list[str]]:
    """(missing master rules, rules in settings that the master does not have)."""
    return sorted(set(want) - set(have)), sorted(set(have) - set(want))


def _merge(want: list[str], have: list[str]) -> list[str]:
    """Master rules first, then the other rules already present, in their order, without duplicates."""
    out = list(dict.fromkeys(want))
    out += [r for r in dict.fromkeys(have) if r not in out]
    return out


def apply_claude(path: Path, forbidden: list[str], wildcard: list[str], ask: list[str],
                 paths: list[str] | None = None) -> None:
    data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    perms = data.setdefault("permissions", {})
    want_deny, want_ask = master_rules(forbidden, wildcard, ask, paths)
    perms["deny"] = _merge(want_deny, list(perms.get("deny", [])))
    perms["ask"] = _merge(want_ask, list(perms.get("ask", [])))
    path.parent.mkdir(parents=True, exist_ok=True)  # only reached when Claude is installed
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def render_codex_block(master: dict, ask: list[str]) -> str:
    lines = [BLOCK_START,
             "# Generated from cross-device-sync/assets/agent-guardrails.json. Edit the master, not this block."]
    just = {
        "sudo": "權限提升後所有後續指令都不受一般使用者權限限制；請自行在終端機執行。",
        "chmod_777": "777 等於拆掉存取控制；請指定實際需要的權限。",
        "disk": "直接動磁碟區塊，目標打錯即全部資料消失。",
        "git_history": "覆寫遠端歷史或讓未 commit 的工作消失；請先確認並自行執行。",
        "git_clean": "連未追蹤檔案一起刪除；請先確認清單。",
        "system": "中斷所有進行中的工作。",
    }
    for key, cmds in master["forbidden"].items():
        if key == "_comment":
            continue
        for cmd in cmds:
            pat = ", ".join(f'"{t}"' for t in cmd.split())
            lines.append(f'prefix_rule(pattern=[{pat}], decision="forbidden",')
            lines.append(f'    justification="{just.get(key, "危險指令。")}")')
    for cmd in ask:
        pat = ", ".join(f'"{t}"' for t in cmd.split())
        lines.append(f'prefix_rule(pattern=[{pat}], decision="prompt")')
    lines.append(BLOCK_END)
    return "\n".join(lines) + "\n"


class MalformedBlock(ValueError):
    """The managed block markers are missing one side, repeated, or out of order."""


def block_span(text: str) -> tuple[int, int] | None:
    """(start, end) of the single managed block, None when neither marker is present.
    Raises MalformedBlock unless START and END each appear exactly once with START first."""
    starts, ends = text.count(BLOCK_START), text.count(BLOCK_END)
    if starts == 0 and ends == 0:
        return None
    if starts != 1 or ends != 1:
        raise MalformedBlock(f"{starts} start marker(s) and {ends} end marker(s); expected one of each")
    start, end = text.index(BLOCK_START), text.index(BLOCK_END)
    if end < start:
        raise MalformedBlock("end marker comes before start marker")
    return start, end + len(BLOCK_END)


def apply_codex(path: Path, block: str) -> None:
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    span = block_span(text)  # raises MalformedBlock before anything is written
    path.parent.mkdir(parents=True, exist_ok=True)  # only reached when Codex is installed
    if span:
        head, tail = text[:span[0]], text[span[1]:]
        text = head.rstrip("\n") + "\n\n" + block + tail.lstrip("\n")
    else:
        text = text.rstrip("\n") + "\n\n" + block
    path.write_text(text, encoding="utf-8")


# ---------- Codex checks ----------

def codex_block_state(text: str, expected: str) -> str:
    """'match', 'DIFFERS', 'MISSING' or 'MALFORMED' for the managed block in a rules file."""
    try:
        span = block_span(text)
    except MalformedBlock:
        return "MALFORMED"
    if span is None:
        return "MISSING"
    return "match" if text[span[0]:span[1]].strip() == expected.strip() else "DIFFERS"


def _strip_comments(text: str) -> str:
    """Drop # comments outside string literals, keep everything else (line breaks included)."""
    out, quote, i = [], None, 0
    while i < len(text):
        ch = text[i]
        if quote:
            out.append(ch)
            if ch == "\\" and i + 1 < len(text):
                out.append(text[i + 1]); i += 2; continue
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch; out.append(ch)
        elif ch == "#":
            while i < len(text) and text[i] != "\n":
                i += 1
            continue
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def _balanced(text: str, start: int, open_ch: str, close_ch: str) -> int:
    """Index just past the bracket that closes text[start] (which must be open_ch); -1 if unbalanced."""
    depth, quote, i = 0, None, start
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == "\\":
                i += 2; continue
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return -1


def parse_prefix_rules(text: str) -> list[dict]:
    """Every prefix_rule(...) call as {'pattern': list, 'decision': str|None, 'raw': str}.
    Tolerates spaces around '=' and calls split over several lines."""
    text = _strip_comments(text)
    rules = []
    for m in re.finditer(r"\bprefix_rule\s*\(", text):
        end = _balanced(text, m.end() - 1, "(", ")")
        if end < 0:
            continue
        args = text[m.end():end - 1]
        pm = re.search(r"\bpattern\s*=\s*\[", args)
        pattern = None
        if pm:
            pend = _balanced(args, pm.end() - 1, "[", "]")
            if pend > 0:
                try:
                    pattern = ast.literal_eval(args[pm.end() - 1:pend])
                except (ValueError, SyntaxError):
                    pattern = None
        dm = re.search(r"\bdecision\s*=\s*[\"']([^\"']*)[\"']", args)
        raw = " ".join(text[m.start():end].split())
        rules.append({"pattern": pattern, "decision": dm.group(1) if dm else None,
                      "raw": raw if len(raw) <= 160 else raw[:157] + "..."})
    return rules


def _names(token) -> list[str]:
    """Normalised program names for one pattern token (a string or a list of alternatives)."""
    alts = token if isinstance(token, list) else [token]
    out = []
    for a in alts:
        if isinstance(a, str):
            base = re.split(r"[\\/]", a)[-1].lower()
            out.append(base[:-4] if base.endswith(".exe") else base)
    return out


def shell_bans(rules: list[dict]) -> tuple[list[str], list[str]]:
    """(forbidden rules whose first token is a shell, forbidden rules with a shell as second token)."""
    first, second = [], []
    for r in rules:
        pat = r["pattern"]
        if r["decision"] != "forbidden" or not isinstance(pat, list) or not pat:
            continue
        if any(n in SHELLS for n in _names(pat[0])):
            first.append(r["raw"])
        elif len(pat) > 1 and any(n in SHELLS for n in _names(pat[1])):
            second.append(r["raw"])
    return first, second


def allow_rules(rules: list[dict]) -> tuple[list[str], list[str]]:
    """(all allow rules, allow rules that let an interpreter run arbitrary code)."""
    every, risky = [], []
    for r in rules:
        if r["decision"] != "allow":
            continue
        every.append(r["raw"])
        pat = r["pattern"]
        if not isinstance(pat, list) or not pat:
            continue
        if any(n in INTERPRETERS for n in _names(pat[0])):
            last = pat[-1] if isinstance(pat[-1], str) else ""
            if len(pat) == 1 or last in INLINE_FLAGS:
                risky.append(r["raw"])
    return every, risky


def execpolicy_decision(codex: str, rules_files: list[Path], cmd: list[str], resolve: bool = False) -> str:
    """Decision codex execpolicy gives a command: 'forbidden', 'prompt', 'allow', 'none' or 'error:<msg>'."""
    args = [codex, "execpolicy", "check"]
    if resolve:
        args.append("--resolve-host-executables")
    for f in rules_files:
        args += ["--rules", str(f)]
    args += ["--", *cmd]
    try:
        res = subprocess.run(args, capture_output=True, text=True, timeout=30)
        data = json.loads(res.stdout or "{}")
    except (OSError, subprocess.TimeoutExpired, ValueError) as exc:
        return f"error:{exc}"
    if res.returncode != 0:
        return f"error:exit {res.returncode}"
    return data.get("decision") or "none"


def execpolicy_probes(codex: str, rules_files: list[Path], forbidden: list[str]) -> list[str]:
    """Failures from the must-block / must-allow / shell-wrapper probes (empty list when all pass)."""
    fails = []
    for cmd in MUST_BLOCK:
        if cmd not in forbidden:
            continue
        got = execpolicy_decision(codex, rules_files, cmd.split())
        if got != "forbidden":
            fails.append(f"must-block `{cmd}` got {got}")
    for cmd in MUST_ALLOW:
        got = execpolicy_decision(codex, rules_files, cmd.split())
        if got == "forbidden" or got.startswith("error"):
            fails.append(f"must-allow `{cmd}` got {got}")
    for cmd in SHELL_WRAPPERS:
        got = execpolicy_decision(codex, rules_files, cmd, resolve=True)
        if got == "forbidden" or got.startswith("error"):
            fails.append(f"shell wrapper `{' '.join(cmd)}` got {got}")
    return fails


def verify_codex(rules_dir: Path, master: dict, ask: list[str], forbidden: list[str],
                 which=shutil.which) -> list[str]:
    """Print the Codex checks and return the list of failures."""
    fails: list[str] = []
    default = rules_dir / "default.rules"
    text = default.read_text(encoding="utf-8") if default.is_file() else ""
    state = codex_block_state(text, render_codex_block(master, ask))
    print("CODEX block:", state)
    if state != "match":
        fails.append(f"codex block {state}")

    rules_files = sorted(rules_dir.glob("*.rules")) if rules_dir.is_dir() else []
    rules = []
    for f in rules_files:
        rules += parse_prefix_rules(f.read_text(encoding="utf-8"))
    unparsed = [r["raw"] for r in rules if r["pattern"] is None or r["decision"] is None]
    first, second = shell_bans(rules)
    print("CODEX shell-ban:", "none" if not first else f"{len(first)} FOUND")
    for raw in first:
        print("  SHELL-BAN", raw)
    for raw in second:
        print("  REVIEW shell as second token:", raw)
    for raw in unparsed:
        print("  UNPARSED", raw)
    if first:
        fails.append(f"{len(first)} forbidden rule(s) ban a shell as a class")

    every, risky = allow_rules(rules)
    print(f"CODEX allow: {len(every)} rule(s), {len(risky)} whole-class interpreter allow(s)")
    for raw in every:
        print(("  RISKY-ALLOW " if raw in risky else "  allow ") + raw)

    codex = which("codex")
    if not codex:
        print("CODEX execpolicy: skipped (codex command not found)")
    elif not rules_files:
        print("CODEX execpolicy: skipped (no rules files)")
    else:
        probe_fails = execpolicy_probes(codex, rules_files, forbidden)
        print("CODEX execpolicy:", "pass" if not probe_fails else f"{len(probe_fails)} FAILED")
        for f in probe_fails:
            print("  PROBE", f)
        fails += probe_fails
    return fails


def verify_claude(settings: Path, forbidden, wildcard, ask, paths) -> list[str]:
    have_deny, have_ask = claude_state(settings)
    want_deny, want_ask = master_rules(forbidden, wildcard, ask, paths)
    missing_deny, extra_deny = drift(want_deny, have_deny)
    missing_ask, extra_ask = drift(want_ask, have_ask)
    missing = missing_deny + missing_ask
    print("CLAUDE drift:", missing or "none")
    extra = extra_deny + extra_ask
    if extra:
        print("CLAUDE extra rules (not in master; --apply keeps them):", extra)
    return [f"claude missing {len(missing)} rule(s)"] if missing else []


def run(sync_root: Path, home: Path, do_apply: bool, which=shutil.which,
        backups: Path | None = None) -> int:
    master = load_master(sync_root)
    forbidden, wildcard, paths, ask = wanted(master)
    claude_dir = home / ".claude"
    codex_dir = Path(os.environ["CODEX_HOME"]) if os.environ.get("CODEX_HOME") and home == Path.home() \
        else home / ".codex"
    claude = claude_dir / "settings.json"
    codex_rules = codex_dir / "rules"
    backups = backups or sync_root / "backups"

    print(f"MASTER forbidden={len(forbidden)} claude_wildcard={len(wildcard)} "
          f"claude_paths={len(paths)} ask={len(ask)}")
    claude_ok, claude_why = installed(claude_dir, "claude", which)
    codex_ok, codex_why = installed(codex_dir, "codex", which)

    if do_apply:
        if claude_ok:
            b1 = backup(claude, backups)
            apply_claude(claude, forbidden, wildcard, ask, paths)
            print(f"APPLIED claude: {claude}  BACKUP={b1}")
        if codex_ok:
            target = codex_rules / "default.rules"
            try:
                block_span(target.read_text(encoding="utf-8") if target.is_file() else "")
            except MalformedBlock as exc:
                print(f"REFUSED codex: {target} managed block MALFORMED ({exc}); fix the markers by hand")
            else:
                b2 = backup(target, backups)
                apply_codex(target, render_codex_block(master, ask))
                print(f"APPLIED codex:  {target}  BACKUP={b2}")
        print("VERIFY after apply:")

    fails: list[str] = []
    if claude_ok:
        fails += verify_claude(claude, forbidden, wildcard, ask, paths)
    else:
        print(f"CLAUDE skipped: not installed ({claude_why})")
    if codex_ok:
        fails += verify_codex(codex_rules, master, ask, forbidden, which)
    else:
        print(f"CODEX skipped: not installed ({codex_why})")
    print("ANTIGRAVITY skipped: no deny list; its PreToolUse hook is covered in references/agent-guardrails.md")
    if not do_apply:
        print("MODE verify-only; rerun with --apply to write")
    print("GUARDRAILS_RESULT=" + ("ok" if not fails else f"FAIL ({len(fails)} issue(s))"))
    return 0 if not fails else 1


def main() -> None:
    ap = argparse.ArgumentParser(description="Apply or verify the cross-agent guardrails (default: verify, read-only).")
    ap.add_argument("--sync-root", required=True)
    ap.add_argument("--apply", action="store_true", help="write changes, then run the same checks as verify")
    ap.add_argument("--home", default=None,
                    help="home folder that holds .claude and .codex (default: your home; use a temp folder to test)")
    ap.add_argument("--backup-root", default=None, help="where --apply puts backups (default: <sync-root>/backups)")
    args = ap.parse_args()
    home = Path(args.home).expanduser() if args.home else Path.home()
    backups = Path(args.backup_root).expanduser() if args.backup_root else None
    sys.exit(run(Path(args.sync_root).expanduser(), home, args.apply, backups=backups))


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_APPLY_AGENT_GUARDRAILS_PY_C26E39A3E3
chmod +x "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/apply-agent-guardrails.py"

# cross-device-sync/scripts/audit-agent-compatibility.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/audit-agent-compatibility.py")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/audit-agent-compatibility.py" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_AUDIT_AGENT_COMPATIBILITY_PY_5BE365A65B'
#!/usr/bin/env python3
"""Find wording that turns a shared workflow back into a single-agent default."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import re
import sys


TEXT_SUFFIXES = {".md", ".py", ".sh", ".toml", ".yaml", ".yml", ".json", ".txt"}
SKIP_PARTS = {".git", ".system", "node_modules", "__pycache__", ".venv", "venv"}


@dataclass(frozen=True)
class Rule:
    label: str
    pattern: re.Pattern[str]


RULES = (
    Rule("single-agent label", re.compile(r"codex" + r"[- /]?only|only\s+" + r"codex", re.I)),
    Rule("single-agent Chinese default", re.compile(r"只(使用|安裝|支援)[^\n]{0,20}" + r"Codex", re.I)),
    Rule("single-agent edition", re.compile(r"Codex\s*App\s*" + r"版", re.I)),
    Rule("single-agent compatibility", re.compile(r"Codex(?:\s*App)?[- ]?" + r"compatible", re.I)),
    Rule("single-agent conversion", re.compile(r"轉成\s*" + r"Codex(?:\s*App)?", re.I)),
    Rule("agent removal wording", re.compile(r"(清除|移除|排除)[^\n]{0,40}" + r"Claude", re.I)),
    Rule("agent exclusion wording", re.compile(r"排除[^\n]{0,40}(Agent|代理)|non[- ]" + r"Codex\s+(agent|routing|skill|path)", re.I)),
    Rule("single-agent profile choice", re.compile(r"Codex only[^\n]{0,80}(Claude only|AntiGravity only)", re.I)),
)


def iter_files(root: Path):
    if root.is_file():
        yield root
        return
    if not root.is_dir():
        return
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if any(part in SKIP_PARTS for part in path.parts):
            continue
        yield path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Audit shared rules, skills, LazyPack, and notes for single-agent-default wording."
    )
    parser.add_argument("--root", action="append", required=True, help="File or directory to scan; repeatable.")
    args = parser.parse_args()

    findings: list[tuple[Path, int, str]] = []
    scanned: set[Path] = set()
    self_path = Path(__file__).resolve()

    for raw_root in args.root:
        root = Path(raw_root).expanduser().resolve()
        if not root.exists():
            print(f"ERROR missing root: {root}", file=sys.stderr)
            return 2
        for path in iter_files(root):
            resolved = path.resolve()
            if resolved == self_path or resolved in scanned:
                continue
            scanned.add(resolved)
            try:
                lines = path.read_text(encoding="utf-8").splitlines()
            except UnicodeDecodeError:
                continue
            for number, line in enumerate(lines, 1):
                if "Rule(" in line and "re.compile" in line:
                    continue
                for rule in RULES:
                    if rule.pattern.search(line):
                        findings.append((path, number, rule.label))

    print(f"scanned_files={len(scanned)}")
    if findings:
        for path, number, label in findings:
            print(f"{path}:{number}: {label}")
        print(f"findings={len(findings)}")
        return 1

    print("findings=0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_AUDIT_AGENT_COMPATIBILITY_PY_5BE365A65B
chmod +x "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/audit-agent-compatibility.py"

# cross-device-sync/scripts/audit-agent-parity.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/audit-agent-parity.py")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/audit-agent-parity.py" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_AUDIT_AGENT_PARITY_PY_0568BF2048'
#!/usr/bin/env python3
"""Read-only parity audit for Codex, Claude and AntiGravity.

Reports:
  MCP_PARITY   required MCPs missing per agent, plus agent-only MCPs (informational)
  CODEX_DUP    Codex plugins still enabled next to a required MCP that replaces them
  OVERRIDE     AGENTS.override.md files that silently replace Codex rules
  CODEX_DESKTOP  the Codex desktop permission menu choice; anything except
               `custom` replaces the approval and sandbox settings of config.toml
  SKILL_DUP    (warning) project-level skills (.claude/skills, .agents/skills,
               000_Agent/skills) that share a name with a global skill; names given
               with --allow-skill-dup are reported as allowed
  AGY_MCP_DUP  (warning) ~/.gemini/antigravity/mcp_config.json and
               ~/.gemini/config/mcp_config.json both exist and differ
  DRIVE_CONFLICTS (warning) cloud-sync conflict copies under the sync root, such as
               "name 2.md" or "name (1).md" next to "name.md", or names containing
               "conflict"; listed only, never deleted

Master list: <SYNC_ROOT>/skills/cross-device-sync/assets/agent-mcp-parity.json
Never writes anything. Output contains server names only, never URLs, args or env.
Exit code is 0 unless --strict is given and a required item fails; warnings never fail.
"""
from __future__ import annotations
import json
import argparse
import os
import re
import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    tomllib = None

HOME = Path.home()


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def claude_servers() -> set[str] | None:
    files = [HOME / ".claude.json", HOME / ".claude" / "settings.json"]
    if not any(f.is_file() for f in files):
        return None
    names: set[str] = set()
    for f in files:
        names |= set(load_json(f).get("mcpServers", {}) or {})
    return names


def codex_config() -> dict | None:
    path = Path(os.environ.get("CODEX_HOME", HOME / ".codex")) / "config.toml"
    if not path.is_file() or tomllib is None:
        return None
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def codex_servers(cfg: dict | None) -> set[str] | None:
    if cfg is None:
        return None
    return {n for n, v in (cfg.get("mcp_servers") or {}).items() if (v or {}).get("enabled", True)}


def antigravity_servers() -> set[str] | None:
    path = HOME / ".gemini" / "config" / "mcp_config.json"
    if not path.is_file():
        return None
    return set(load_json(path).get("mcpServers", {}) or {})


PROJECT_SKILL_DIRS = (".claude/skills", ".agents/skills", "000_Agent/skills")


def _skill_names(folder: Path) -> set[str]:
    if not folder.is_dir():
        return set()
    return {d.name for d in folder.iterdir() if not d.name.startswith(".") and (d / "SKILL.md").is_file()}


def skill_duplicates(project_root: Path | None, sync_root: Path, allow: set[str]) -> tuple[list[str], list[str]]:
    """(warnings, allowed) as '<dir>/<name>' for project skills that share a name with a global skill."""
    if project_root is None:
        return [], []
    root, glob_root = project_root.resolve(), (sync_root / "skills").resolve()
    global_names = _skill_names(glob_root)
    warn, allowed = [], []
    for rel in PROJECT_SKILL_DIRS:
        folder = root / rel
        if not folder.is_dir() or folder.resolve() == glob_root:
            continue
        for name in sorted(_skill_names(folder) & global_names):
            (allowed if name in allow else warn).append(f"{rel}/{name}")
    return warn, allowed


def antigravity_mcp_mismatch() -> str:
    """'none', 'same' or a short summary when the legacy AntiGravity MCP file differs from the global one."""
    legacy = HOME / ".gemini" / "antigravity" / "mcp_config.json"
    current = HOME / ".gemini" / "config" / "mcp_config.json"
    if not (legacy.is_file() and current.is_file()):
        return "none"
    a, b = load_json(legacy), load_json(current)
    if a == b:
        return "same"
    sa, sb = set(a.get("mcpServers", {}) or {}), set(b.get("mcpServers", {}) or {})
    only_legacy, only_current = sorted(sa - sb), sorted(sb - sa)
    detail = []
    if only_legacy:
        detail.append("only_in_antigravity_dir=" + ",".join(only_legacy))
    if only_current:
        detail.append("only_in_config_dir=" + ",".join(only_current))
    return "differs " + (" ".join(detail) or "same_servers_different_settings")


CONFLICT_RE = re.compile(r"^(?P<stem>.+?)(?: (?P<n>[2-9]|[1-9]\d)| \((?P<p>\d+)\))(?P<ext>\.[^./ ]+)?$")
SKIP_ANYWHERE = {".git", "node_modules", "__pycache__", ".venv"}


def drive_conflicts(sync_root: Path) -> list[str]:
    """Relative paths that look like cloud-sync conflict copies. Read-only."""
    found = []
    for dirpath, dirnames, filenames in os.walk(sync_root):
        here = Path(dirpath)
        # backups/ holds intended copies; skip it at the top level only.
        dirnames[:] = [d for d in dirnames
                       if d not in SKIP_ANYWHERE and not (here == sync_root and d == "backups")]
        names = set(dirnames) | set(filenames)
        for name in sorted(names):
            if "conflict" in name.lower():
                found.append(str((here / name).relative_to(sync_root)))
                continue
            m = CONFLICT_RE.match(name)
            if m and (m.group("stem") + (m.group("ext") or "")) in names:
                found.append(str((here / name).relative_to(sync_root)))
    return found


def codex_desktop_mode(cfg: dict | None) -> tuple[str, bool]:
    """Return (mode, overrides_config) for the Codex desktop permission menu.

    The desktop app keeps the menu choice under agent-mode-by-host-id in
    .codex-global-state.json (newer builds nest it inside
    electron-persisted-atom-state). `custom` means it follows config.toml;
    `auto`, `granular`, `guardian-approvals`, `read-only` and `full-access`
    replace config.toml's approval and sandbox settings. With no stored choice
    the app picks `custom` when config.toml sets sandbox_mode or approval_policy.
    """
    codex_home = Path(os.environ.get("CODEX_HOME", HOME / ".codex"))
    path = codex_home / ".codex-global-state.json"
    if not path.is_file():
        return "no-desktop-state", False
    state = load_json(path)
    for holder in (state.get("electron-persisted-atom-state"), state):
        modes = holder.get("agent-mode-by-host-id") if isinstance(holder, dict) else None
        if isinstance(modes, dict) and modes.get("local"):
            mode = str(modes["local"])
            return mode, mode != "custom"
    if cfg and ("sandbox_mode" in cfg or "approval_policy" in cfg):
        return "unset(custom)", False
    return "unset", False


def override_files(project_root: Path | None) -> list[str]:
    found = []
    codex_home = Path(os.environ.get("CODEX_HOME", HOME / ".codex"))
    if (codex_home / "AGENTS.override.md").is_file():
        found.append("CODEX_HOME/AGENTS.override.md")
    if project_root:
        here = project_root.resolve()
        # Compare resolved paths: when HOME is a symlink, `here` is already resolved,
        # so comparing with the raw HOME would never match and walk up to /.
        home = HOME.resolve()
        for d in [here, *here.parents]:
            if (d / "AGENTS.override.md").is_file():
                found.append(f"{d.name}/AGENTS.override.md")
            if (d / ".git").exists() or d == home:
                break
    return found


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sync-root", required=True)
    ap.add_argument("--project-root", default=os.getcwd())
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--allow-skill-dup", default="",
                    help="comma-separated skill names whose project-level copy is intentional (reported, not warned)")
    args = ap.parse_args()

    master_path = Path(args.sync_root) / "skills" / "cross-device-sync" / "assets" / "agent-mcp-parity.json"
    master = load_json(master_path)
    if not master:
        print("MCP_PARITY=master-missing")
        return 1 if args.strict else 0
    required = master.get("required_everywhere", [])

    cfg = codex_config()
    agents = {"claude": claude_servers(), "codex": codex_servers(cfg), "antigravity": antigravity_servers()}
    failed = False

    missing = []
    for agent, names in agents.items():
        if names is None:
            missing.append(f"{agent}:config-unreadable")
            continue
        missing += [f"{agent}:{r}" for r in required if r not in names]
    failed |= bool(missing)

    readable = {a: n for a, n in agents.items() if n is not None}
    only = []
    for agent, names in readable.items():
        others = set().union(*(n for a, n in readable.items() if a != agent)) if len(readable) > 1 else set()
        extra = sorted(names - others)
        if extra:
            only.append(f"{agent}={','.join(extra)}")
    print(f"MCP_PARITY required_missing={','.join(missing) or 'none'} agent_only={' '.join(only) or 'none'}")

    dup = []
    plugins = (cfg or {}).get("plugins", {}) or {}
    for mcp, plugin_ids in (master.get("duplicate_codex_plugins") or {}).items():
        for pid in plugin_ids:
            if (plugins.get(pid) or {}).get("enabled") is True:
                dup.append(pid)
    failed |= bool(dup)
    print(f"CODEX_DUP enabled_duplicates={','.join(dup) or 'none'}")

    overrides = override_files(Path(args.project_root) if args.project_root else None)
    failed |= bool(overrides)
    print(f"OVERRIDE agents_override={','.join(overrides) or 'none'}")

    mode, overrides_config = codex_desktop_mode(cfg)
    failed |= overrides_config
    print(f"CODEX_DESKTOP agent_mode={mode} overrides_config={'yes' if overrides_config else 'no'}")

    allow = {s.strip() for s in args.allow_skill_dup.split(",") if s.strip()}
    warn, allowed = skill_duplicates(Path(args.project_root) if args.project_root else None,
                                     Path(args.sync_root), allow)
    print(f"SKILL_DUP warn={','.join(warn) or 'none'} allowed={','.join(allowed) or 'none'}")

    print(f"AGY_MCP_DUP {antigravity_mcp_mismatch()}")

    conflicts = drive_conflicts(Path(args.sync_root))
    print(f"DRIVE_CONFLICTS count={len(conflicts)}")
    for rel in conflicts:
        print(f"  CONFLICT {rel}")

    return 1 if (args.strict and failed) else 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_AUDIT_AGENT_PARITY_PY_0568BF2048
chmod +x "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/audit-agent-parity.py"

# cross-device-sync/scripts/bootstrap-agent-sync.sh
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/bootstrap-agent-sync.sh")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/bootstrap-agent-sync.sh" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_BOOTSTRAP_AGENT_SYNC_SH_E2A05A691B'
#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  bootstrap-agent-sync.sh --sync-root PATH [options]

Options:
  --agents LIST       Comma-separated: codex,claude,antigravity
                      Default: codex,claude,antigravity
  --source PATH       Chezmoi source directory
                      Default: ~/.local/share/chezmoi
  --backup-root PATH  Backup parent directory.
                      Default: <sync-root>/backups
  --python-tools-home PATH
                      Shared local Python tools runtime
                      Default: $CODEX_HOME/python-tools
  --install-chezmoi   Install chezmoi when missing (requires --apply)
  --apply             Write source templates and apply managed symlinks
  --dry-run           Audit and print the plan only (default)
  -h, --help          Show this help

The script manages AI-agent rule/skill entrypoint symlinks plus one neutral
local Python-tools bridge and shell loader shared by all three Agents. It never
syncs a Python virtual environment, credentials, sessions, caches, MCP configs,
or secrets.
EOF
}

apply=0
install_chezmoi=0
agents="codex,claude,antigravity"
sync_root=""
source_dir="${CHEZMOI_SOURCE:-$HOME/.local/share/chezmoi}"
backup_root="${BACKUP_ROOT:-}"
python_tools_home=""

while [ "$#" -gt 0 ]; do
  case "$1" in
    --agents)
      agents="${2:?--agents requires a value}"
      shift 2
      ;;
    --sync-root)
      sync_root="${2:?--sync-root requires a value}"
      shift 2
      ;;
    --source)
      source_dir="${2:?--source requires a value}"
      shift 2
      ;;
    --backup-root)
      backup_root="${2:?--backup-root requires a value}"
      shift 2
      ;;
    --python-tools-home)
      python_tools_home="${2:?--python-tools-home requires a value}"
      shift 2
      ;;
    --install-chezmoi)
      install_chezmoi=1
      shift
      ;;
    --apply)
      apply=1
      shift
      ;;
    --dry-run)
      apply=0
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      printf 'ERROR unknown argument: %s\n' "$1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [ -z "$sync_root" ]; then
  printf 'ERROR --sync-root is required\n' >&2
  exit 2
fi

case "$sync_root" in
  /*) ;;
  *)
    printf 'ERROR --sync-root must be an absolute path\n' >&2
    exit 2
    ;;
esac

# Keep entrypoint backups on the shared root, matching core-rules and the
# session checkpoint, so every agent and machine restores from one place.
[ -n "$backup_root" ] || backup_root="$sync_root/backups"

if [ ! -f "$sync_root/core-rules.md" ] || [ ! -d "$sync_root/skills" ]; then
  printf 'ERROR sync root must contain core-rules.md and skills/\n' >&2
  exit 1
fi

has_agent() {
  case ",$agents," in
    *",$1,"*) return 0 ;;
    *) return 1 ;;
  esac
}

for agent in codex claude antigravity; do
  if has_agent "$agent"; then
    :
  fi
done

unknown_agents="$(printf '%s' "$agents" | tr ',' '\n' | sed '/^codex$/d; /^claude$/d; /^antigravity$/d; /^$/d')"
if [ -n "$unknown_agents" ]; then
  printf 'ERROR unsupported agent(s): %s\n' "$(printf '%s' "$unknown_agents" | tr '\n' ' ')" >&2
  exit 2
fi

install_chezmoi_now() {
  if command -v chezmoi >/dev/null 2>&1; then
    return
  fi

  if [ "$apply" -ne 1 ] || [ "$install_chezmoi" -ne 1 ]; then
    printf 'MISSING chezmoi; rerun with --install-chezmoi --apply\n'
    return 1
  fi

  case "$(uname -s)" in
    Darwin)
      if command -v brew >/dev/null 2>&1; then
        brew install chezmoi
      else
        printf 'ERROR Homebrew is required for the default macOS install route\n' >&2
        return 1
      fi
      ;;
    Linux)
      if command -v brew >/dev/null 2>&1; then
        brew install chezmoi
      elif command -v curl >/dev/null 2>&1; then
        sh -c "$(curl -fsLS https://get.chezmoi.io/lb)"
        export PATH="$HOME/.local/bin:$PATH"
      else
        printf 'ERROR install curl or use the official package-manager command for chezmoi\n' >&2
        return 1
      fi
      ;;
    MINGW*|MSYS*|CYGWIN*)
      if command -v winget >/dev/null 2>&1; then
        winget install --id twpayne.chezmoi --exact
      else
        printf 'ERROR run in PowerShell: winget install twpayne.chezmoi\n' >&2
        return 1
      fi
      ;;
    *)
      printf 'ERROR unsupported OS; follow https://www.chezmoi.io/install/\n' >&2
      return 1
      ;;
  esac

  command -v chezmoi >/dev/null 2>&1 || {
    printf 'ERROR chezmoi installed but is not available in PATH; restart the shell and rerun\n' >&2
    return 1
  }
}

codex_home="${CODEX_HOME:-$HOME/.codex}"
claude_home="${CLAUDE_HOME:-$HOME/.claude}"
gemini_home="${GEMINI_HOME:-$HOME/.gemini}"
gemini_config="${GEMINI_CONFIG:-$gemini_home/config}"
if [ -z "$python_tools_home" ]; then
  python_tools_home="${PYTHON_TOOLS_HOME:-$codex_home/python-tools}"
fi
case "$python_tools_home" in
  /*) ;;
  *)
    printf 'ERROR --python-tools-home must be an absolute path\n' >&2
    exit 2
    ;;
esac
python_tools_bridge="$HOME/.local/share/agent-tools/python-tools"
python_tools_env="$HOME/.config/agent-tools/python-tools.env"

targets=()
if has_agent codex; then
  targets+=(
    "$codex_home/AGENTS.md|$sync_root/core-rules.md"
    "$codex_home/skills|$sync_root/skills"
  )
  if [ -d "$sync_root/memories" ]; then
    targets+=("$codex_home/memories|$sync_root/memories")
  fi
fi
if has_agent claude; then
  targets+=(
    "$claude_home/CLAUDE.md|$sync_root/core-rules.md"
    "$claude_home/skills|$sync_root/skills"
  )
fi
if has_agent antigravity; then
  targets+=(
    "$gemini_home/GEMINI.md|$sync_root/core-rules.md"
    "$gemini_config/skills|$sync_root/skills"
    "$gemini_config/AGENTS.md|$sync_root/core-rules.md"
    "$gemini_config/plugins/codex/skills|$sync_root/skills"
  )
fi

printf 'Agent sync bootstrap\n'
printf 'MODE=%s\n' "$([ "$apply" -eq 1 ] && printf apply || printf dry-run)"
printf 'AGENTS=%s\n' "$agents"
printf 'SYNC_ROOT=<configured>\n'
printf 'CHEZMOI_SOURCE=<configured>\n'
printf 'PYTHON_TOOLS_HOME=<configured>\n'

conflicts=0
for spec in "${targets[@]}"; do
  target="${spec%%|*}"
  expected="${spec#*|}"
  if [ -L "$target" ]; then
    actual="$(readlink "$target")"
    if [ "$actual" = "$expected" ]; then
      printf 'OK symlink: %s\n' "${target#$HOME/}"
    else
      printf 'CONFLICT symlink target differs: %s\n' "${target#$HOME/}"
      conflicts=$((conflicts + 1))
    fi
  elif [ -e "$target" ]; then
    printf 'CONFLICT physical target exists: %s\n' "${target#$HOME/}"
    conflicts=$((conflicts + 1))
  else
    printf 'CREATE symlink: %s\n' "${target#$HOME/}"
  fi
done

if [ -L "$python_tools_bridge" ]; then
  if [ "$(readlink "$python_tools_bridge")" = "$python_tools_home" ]; then
    printf 'OK Python tools bridge: %s\n' "${python_tools_bridge#$HOME/}"
  else
    printf 'CONFLICT Python tools bridge target differs: %s\n' "${python_tools_bridge#$HOME/}"
    conflicts=$((conflicts + 1))
  fi
elif [ -e "$python_tools_bridge" ]; then
  printf 'CONFLICT physical Python tools bridge exists: %s\n' "${python_tools_bridge#$HOME/}"
  conflicts=$((conflicts + 1))
else
  printf 'CREATE Python tools bridge: %s\n' "${python_tools_bridge#$HOME/}"
fi

if [ -x "$python_tools_home/bin/python-tools-python" ]; then
  printf 'OK Python tools runtime available\n'
else
  printf 'PENDING Python tools runtime; install LazyPack Item 34 on this device\n'
fi

if [ "$conflicts" -gt 0 ]; then
  printf 'ERROR resolve or back up %s conflict(s) before applying\n' "$conflicts" >&2
  exit 1
fi

if [ "$apply" -ne 1 ]; then
  if command -v chezmoi >/dev/null 2>&1; then
    printf 'OK chezmoi: %s\n' "$(chezmoi --version | sed 's/,.*//')"
  else
    printf 'MISSING chezmoi\n'
  fi
  printf 'DRY_RUN complete; no files changed\n'
  exit 0
fi

install_chezmoi_now

stamp="$(date +%Y%m%d-%H%M%S)"
backup_dir="$backup_root/agent-sync-backup-$(hostname -s)-$stamp"
mkdir -p "$backup_dir/entrypoints"
for spec in "${targets[@]}"; do
  target="${spec%%|*}"
  if [ -e "$target" ] || [ -L "$target" ]; then
    safe_name="$(printf '%s' "${target#$HOME/}" | tr '/' '_')"
    cp -a "$target" "$backup_dir/entrypoints/$safe_name"
  fi
done
for target in "$python_tools_bridge" "$python_tools_env" "$HOME/.zshenv" "$HOME/.zprofile" "$HOME/.profile" "$HOME/.bash_profile"; do
  if [ -e "$target" ] || [ -L "$target" ]; then
    safe_name="$(printf '%s' "${target#$HOME/}" | tr '/' '_')"
    cp -a "$target" "$backup_dir/entrypoints/$safe_name"
  fi
done

if [ ! -d "$source_dir/.git" ]; then
  chezmoi init --source "$source_dir"
fi

write_source() {
  path="$1"
  content="$2"
  mkdir -p "$(dirname "$path")"
  if [ -f "$path" ] && [ "$(cat "$path")" != "$content" ]; then
    cp -a "$path" "$backup_dir/$(printf '%s' "${path#$source_dir/}" | tr '/' '_').before"
  fi
  printf '%s\n' "$content" > "$path"
}

config_template='{{- $syncRoot := promptStringOnce . "syncRoot" "Portable AI assistant sync root" -}}
{{- $pythonToolsHome := promptStringOnce . "pythonToolsHome" "Local Python tools runtime" -}}
[data]
    syncRoot = {{ $syncRoot | quote }}
    pythonToolsHome = {{ $pythonToolsHome | quote }}'
write_source "$source_dir/.chezmoi.toml.tmpl" "$config_template"

if has_agent codex; then
  write_source "$source_dir/dot_codex/symlink_AGENTS.md.tmpl" '{{ .syncRoot }}/core-rules.md'
  write_source "$source_dir/dot_codex/symlink_skills.tmpl" '{{ .syncRoot }}/skills'
  if [ -d "$sync_root/memories" ]; then
    write_source "$source_dir/dot_codex/symlink_memories.tmpl" '{{ .syncRoot }}/memories'
  fi
fi
if has_agent claude; then
  write_source "$source_dir/dot_claude/symlink_CLAUDE.md.tmpl" '{{ .syncRoot }}/core-rules.md'
  write_source "$source_dir/dot_claude/symlink_skills.tmpl" '{{ .syncRoot }}/skills'
fi
if has_agent antigravity; then
  write_source "$source_dir/dot_gemini/symlink_GEMINI.md.tmpl" '{{ .syncRoot }}/core-rules.md'
  write_source "$source_dir/dot_gemini/config/symlink_skills.tmpl" '{{ .syncRoot }}/skills'
  write_source "$source_dir/dot_gemini/config/symlink_AGENTS.md.tmpl" '{{ .syncRoot }}/core-rules.md'
  write_source "$source_dir/dot_gemini/config/plugins/codex/symlink_skills.tmpl" '{{ .syncRoot }}/skills'
fi

write_source "$source_dir/dot_local/share/agent-tools/symlink_python-tools.tmpl" '{{ .pythonToolsHome }}'
write_source "$source_dir/dot_config/agent-tools/python-tools.env" '# Shared by Codex, Claude Code, and AntiGravity/Gemini.
# The runtime stays local to each computer; chezmoi manages only this loader.
AGENT_PYTHON_TOOLS_HOME="${AGENT_PYTHON_TOOLS_HOME:-$HOME/.local/share/agent-tools/python-tools}"
export AGENT_PYTHON_TOOLS_HOME
if [ -d "$AGENT_PYTHON_TOOLS_HOME/bin" ]; then
  AGENT_PYTHON_TOOLS_BIN="$AGENT_PYTHON_TOOLS_HOME/bin"
  PATH="$AGENT_PYTHON_TOOLS_BIN$(printf '\''%s'\'' "$PATH" | awk -v managed="$AGENT_PYTHON_TOOLS_BIN" '\''BEGIN { RS = ":" } $0 != managed { printf ":%s", $0 }'\'')"
  export PATH
  unset AGENT_PYTHON_TOOLS_BIN
fi

# Shared machine-local data root. Every agent writes regenerable machine-local
# data here rather than into its own sandbox, so Codex, Claude, and AntiGravity
# can pick up each other work on this computer. Project-scoped work products
# still belong in the project folder, not here.
AGENT_DATA_HOME="${AGENT_DATA_HOME:-$HOME/.local/share/agent-tools}"
export AGENT_DATA_HOME
AGENT_CACHE_HOME="${AGENT_CACHE_HOME:-$AGENT_DATA_HOME/cache}"
export AGENT_CACHE_HOME
AGENT_SHARED_WORK="${AGENT_SHARED_WORK:-$AGENT_DATA_HOME/shared-work}"
export AGENT_SHARED_WORK

# Keep Python bytecode out of synced project folders on every project, not just
# the ones whose scripts remember to set it. A project runtime overrides this
# through: eval "$(project-venv.sh env --project-root .)"
PYTHONPYCACHEPREFIX="${PYTHONPYCACHEPREFIX:-$AGENT_CACHE_HOME/python}"
export PYTHONPYCACHEPREFIX

# HyperFrames CLI: do not install or update its upstream skills into the agent
# skills folders (they link to the shared master, which holds the adapted copies),
# and send no telemetry. Set either to 0 in a shell to override for one run.
HYPERFRAMES_SKIP_SKILLS="${HYPERFRAMES_SKIP_SKILLS:-1}"
export HYPERFRAMES_SKIP_SKILLS
HYPERFRAMES_NO_TELEMETRY="${HYPERFRAMES_NO_TELEMETRY:-1}"
export HYPERFRAMES_NO_TELEMETRY'

profile_modifier='#!/bin/sh
set -eu

awk '\''
BEGIN {
  start = "# >>> agent-python-tools >>>"
  finish = "# <<< agent-python-tools <<<"
  loader = "[ -r \"$HOME/.config/agent-tools/python-tools.env\" ] && . \"$HOME/.config/agent-tools/python-tools.env\""
}
$0 == start {
  starts++
  inside = 1
  next
}
$0 == finish {
  finishes++
  inside = 0
  next
}
!inside {
  lines[++count] = $0
}
END {
  if (starts != finishes || starts > 1 || finishes > 1) {
    print "ERROR malformed agent-python-tools managed block" > "/dev/stderr"
    exit 2
  }
  while (count > 0 && lines[count] == "") {
    count--
  }
  for (i = 1; i <= count; i++) {
    print lines[i]
  }
  if (count > 0) {
    print ""
  }
  print start
  print loader
  print finish
}
'\'''
write_source "$source_dir/modify_dot_zshenv" "$profile_modifier"
write_source "$source_dir/modify_dot_zprofile" "$profile_modifier"
write_source "$source_dir/modify_dot_profile" "$profile_modifier"
write_source "$source_dir/modify_dot_bash_profile" "$profile_modifier"
chmod +x \
  "$source_dir/modify_dot_zshenv" \
  "$source_dir/modify_dot_zprofile" \
  "$source_dir/modify_dot_profile" \
  "$source_dir/modify_dot_bash_profile"

config_path="$(chezmoi dump-config --format=json | sed -n 's/.*"configFile"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -1)"
if [ -z "$config_path" ] || [ ! -f "$config_path" ]; then
  chezmoi init --source "$source_dir" \
    --promptString "Portable AI assistant sync root=$sync_root" \
    --promptString "Local Python tools runtime=$python_tools_home"
else
  configured_root="$(chezmoi execute-template '{{ .syncRoot }}' 2>/dev/null || true)"
  if [ "$configured_root" != "$sync_root" ]; then
    printf 'ERROR existing chezmoi data.syncRoot differs; update the local config intentionally\n' >&2
    exit 1
  fi
  configured_python_tools="$(chezmoi execute-template '{{ .pythonToolsHome }}' 2>/dev/null || true)"
  if [ -n "$configured_python_tools" ] && [ "$configured_python_tools" != "$python_tools_home" ]; then
    printf 'ERROR existing chezmoi data.pythonToolsHome differs; update the local config intentionally\n' >&2
    exit 1
  fi
fi

if [ -f "$config_path" ] && [ -z "$(chezmoi execute-template '{{ .pythonToolsHome }}' 2>/dev/null || true)" ]; then
  chezmoi init --source "$source_dir" \
    --promptString "Portable AI assistant sync root=$sync_root" \
    --promptString "Local Python tools runtime=$python_tools_home"
fi

chezmoi --source "$source_dir" apply

for spec in "${targets[@]}"; do
  target="${spec%%|*}"
  expected="${spec#*|}"
  if [ ! -L "$target" ] || [ "$(readlink "$target")" != "$expected" ] || [ ! -e "$target" ]; then
    printf 'ERROR verification failed: %s\n' "${target#$HOME/}" >&2
    exit 1
  fi
done

if [ ! -L "$python_tools_bridge" ] || [ "$(readlink "$python_tools_bridge")" != "$python_tools_home" ]; then
  printf 'ERROR Python tools bridge verification failed\n' >&2
  exit 1
fi
if [ ! -f "$python_tools_env" ]; then
  printf 'ERROR Python tools environment loader verification failed\n' >&2
  exit 1
fi
for profile in "$HOME/.zshenv" "$HOME/.zprofile" "$HOME/.profile" "$HOME/.bash_profile"; do
  if ! grep -Fq '# >>> agent-python-tools >>>' "$profile" || \
     ! grep -Fq '# <<< agent-python-tools <<<' "$profile"; then
    printf 'ERROR Python tools profile loader verification failed: %s\n' "${profile#$HOME/}" >&2
    exit 1
  fi
done

if [ -x "$python_tools_home/bin/python-tools-python" ]; then
  if command -v zsh >/dev/null 2>&1; then
    resolved_python_tools="$(zsh -lc 'command -v python-tools-python' 2>/dev/null || true)"
  else
    resolved_python_tools="$(sh -lc '. "$HOME/.profile"; command -v python-tools-python' 2>/dev/null || true)"
  fi
  if [ -z "$resolved_python_tools" ]; then
    printf 'ERROR fresh shell cannot discover python-tools-python\n' >&2
    exit 1
  fi
  "$python_tools_bridge/bin/python-tools-python" -c 'import sys; print(sys.executable)' >/dev/null
  printf 'OK shared Python tools command: python-tools-python\n'
else
  printf 'PENDING shared Python tools command until LazyPack Item 34 is installed\n'
fi

printf 'APPLY complete\n'
printf 'BACKUP=%s\n' "$backup_dir"
printf 'Run: chezmoi diff && chezmoi status && chezmoi doctor\n'
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_BOOTSTRAP_AGENT_SYNC_SH_E2A05A691B
chmod +x "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/bootstrap-agent-sync.sh"

# cross-device-sync/scripts/prepare-history-scrub.sh
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/prepare-history-scrub.sh")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/prepare-history-scrub.sh" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_PREPARE_HISTORY_SCRUB_SH_D57F65245A'
#!/usr/bin/env bash
# Prepare and verify a Git history rewrite that removes unwanted wording (for example the name of
# an external source) from every commit and commit message of one branch.
#
# It works on a fresh clone inside --workdir and NEVER pushes. Force-pushing and realigning local
# clones are irreversible, so the script only prints those commands for the repository owner to run.
#
# Usage:
#   prepare-history-scrub.sh --repo-url URL --rules FILE --workdir DIR [--branch main]
#
# Rules file: one rule per line, "<perl regex><TAB><replacement>", applied in order, case-insensitive.
# Put more specific rules before general ones. Keep the rules file outside any repository.
set -euo pipefail

branch="main"; repo_url=""; rules=""; workdir=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --repo-url) repo_url="${2:?}"; shift ;;
    --rules) rules="${2:?}"; shift ;;
    --workdir) workdir="${2:?}"; shift ;;
    --branch) branch="${2:?}"; shift ;;
    *) printf 'Unknown argument: %s\n' "$1" >&2; exit 2 ;;
  esac
  shift
done
[[ -n "$repo_url" && -f "$rules" && -n "$workdir" ]] || { printf 'Required: --repo-url, --rules (existing file), --workdir\n' >&2; exit 2; }

script_dir="$(cd "$(dirname "$0")" && pwd)"
scrubber="$script_dir/scrub-history.pl"
rules="$(cd "$(dirname "$rules")" && pwd)/$(basename "$rules")"
patterns="$(grep -vE '^\s*(#|$)' "$rules" | cut -f1 | paste -sd'|' -)"
[[ -n "$patterns" ]] || { printf 'Rules file has no rules\n' >&2; exit 2; }

mkdir -p "$workdir"
repo="$workdir/repo-$(date +%Y%m%d-%H%M%S)"
git clone -q --no-local "$repo_url" "$repo"
cd "$repo"
git checkout -q "$branch"

count_matches() { # $1 = ref
  local msg content
  msg="$(git log "$1" --format='%s%n%b' | perl -CS -ne "\$c += () = /$patterns/gi; END { print \$c+0 }")"
  content="$(git log "$1" -p --format= | perl -CS -ne "\$c += () = /$patterns/gi; END { print \$c+0 }")"
  printf '%s %s' "$msg" "$content"
}

before_count="$(git rev-list "$branch" --count)"
read -r before_msg before_content <<<"$(count_matches "$branch")"
head_matches="$(git ls-files -z | xargs -0 perl -CSA -MEncode -e 'my ($p,@f)=@ARGV; my $n=0; for my $x (@f) { next unless -f $x && -T $x; open(my $h,"<:raw",$x) or next; local $/; my $t=<$h> // ""; $t=Encode::decode("UTF-8",$t); $n++ if $t =~ /$p/i } print $n' "$patterns")"
before_tree="$(git rev-parse "$branch^{tree}")"
printf 'BEFORE commits=%s message_matches=%s content_matches=%s files_matching_at_tip=%s\n' \
  "$before_count" "$before_msg" "$before_content" "$head_matches"

FILTER_BRANCH_SQUELCH_WARNING=1 git filter-branch -f \
  --tree-filter "find . -type f -not -path './.git/*' -print0 | xargs -0 perl '$scrubber' '$rules'" \
  --msg-filter "perl '$scrubber' --stdin '$rules'" \
  -- "$branch" >"$workdir/filter-branch.log" 2>&1

after_count="$(git rev-list "$branch" --count)"
read -r after_msg after_content <<<"$(count_matches "$branch")"
after_tree="$(git rev-parse "$branch^{tree}")"
printf 'AFTER  commits=%s message_matches=%s content_matches=%s\n' "$after_count" "$after_msg" "$after_content"

status=0
[[ "$after_count" == "$before_count" ]] || { printf 'FAIL commit count changed\n'; status=1; }
[[ "$after_msg" == "0" && "$after_content" == "0" ]] || { printf 'FAIL wording still present; add or reorder rules\n'; status=1; }
if [[ "$head_matches" == "0" ]]; then
  [[ "$after_tree" == "$before_tree" ]] && printf 'OK tip tree unchanged (%s)\n' "$after_tree" || { printf 'FAIL tip tree changed although the tip had no matches\n'; status=1; }
else
  printf 'NOTE the branch tip itself contained matches, so its tree changed; review with: git -C %s diff %s %s\n' "$repo" "$before_tree" "$after_tree"
fi
[[ "$status" == "0" ]] || exit "$status"

cat <<MSG
READY rewritten clone: $repo
Checked only refs/heads/$branch; refs/original holds the pre-rewrite backup and is not counted.

Owner-only steps (irreversible, not run by this script):
  git -C "$repo" push --force origin $branch
Then, in every existing clone with no uncommitted work:
  git fetch origin
  git reset --hard origin/$branch
MSG
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_PREPARE_HISTORY_SCRUB_SH_D57F65245A
chmod +x "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/prepare-history-scrub.sh"

# cross-device-sync/scripts/project-venv.sh
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/project-venv.sh")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/project-venv.sh" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_PROJECT_VENV_SH_C6AE258E40'
#!/usr/bin/env bash
# Shared project virtualenv entry point for Codex, Claude, and AntiGravity.
#
# A virtualenv pins absolute interpreter paths and holds thousands of tiny
# files, so it is machine-local by nature and must never sit inside a synced
# project folder. On Google Drive, iCloud, or Dropbox the provider evicts cold
# file content and keeps only metadata; the next import then re-downloads the
# tree file by file, which has been measured at minutes per run. Only
# requirements.txt belongs in the project repository.
#
# Every machine and every agent resolves the same path, so no environment
# variable is needed to share a runtime between Codex, Claude, and AntiGravity.

set -euo pipefail

runtime_root="${AGENT_PROJECT_RUNTIMES:-$HOME/.local/share/agent-tools/project-runtimes}"

usage() {
  cat <<'EOF'
Usage: project-venv.sh <command> [options]

Commands:
  path      Print the interpreter path for the project runtime.
  cache     Print the machine-local cache root for the project.
  env       Print shell exports for the runtime and its caches.
            Use as: eval "$(project-venv.sh env --project-root .)"
  ensure    Create the runtime if missing, install requirements, print the path.
  list      List every project runtime on this machine.
  remove    Delete one project runtime (it can always be rebuilt).

Options:
  --project NAME        Runtime name. Default: basename of --project-root.
  --project-root PATH   Project directory. Default: current directory.
  --requirements PATH   Requirements file.
                        Default: <project-root>/200_Reference/scripts/requirements.txt
  --python BIN          Interpreter used to create the venv. Default: python3
  --agent NAME          auto|codex|claude|antigravity. Accepted for cross-agent
                        contract parity; the resolved path is identical for all.
  -h, --help            Show this help.

Runtime root: $AGENT_PROJECT_RUNTIMES, or ~/.local/share/agent-tools/project-runtimes
EOF
}

command_name="${1:-}"
[ "$#" -gt 0 ] && shift || true

project=""
project_root="$PWD"
requirements=""
python_bin="python3"
agent="auto"

while [ "$#" -gt 0 ]; do
  case "$1" in
    --project)       project="${2:?--project requires a name}"; shift 2 ;;
    --project-root)  project_root="${2:?--project-root requires a path}"; shift 2 ;;
    --requirements)  requirements="${2:?--requirements requires a path}"; shift 2 ;;
    --python)        python_bin="${2:?--python requires an interpreter}"; shift 2 ;;
    --agent)         agent="${2:?--agent requires a name}"; shift 2 ;;
    -h|--help)       usage; exit 0 ;;
    *) printf 'ERROR unknown argument: %s\n' "$1" >&2; usage >&2; exit 2 ;;
  esac
done

case "$agent" in
  auto|codex|claude|antigravity) ;;
  *) printf 'ERROR --agent must be auto, codex, claude, or antigravity\n' >&2; exit 2 ;;
esac

case "$command_name" in
  path|cache|env|ensure|list|remove) ;;
  "") usage >&2; exit 2 ;;
  *) printf 'ERROR unknown command: %s\n' "$command_name" >&2; usage >&2; exit 2 ;;
esac

if [ "$command_name" = "list" ]; then
  if [ ! -d "$runtime_root" ]; then
    printf 'RUNTIME_ROOT=%s (none yet)\n' "$runtime_root"
    exit 0
  fi
  printf 'RUNTIME_ROOT=%s\n' "$runtime_root"
  for entry in "$runtime_root"/*/; do
    [ -d "$entry" ] || continue
    name="$(basename "$entry")"
    if [ -x "$entry/.venv/bin/python" ]; then
      printf '  %-32s %s\n' "$name" "$("$entry/.venv/bin/python" --version 2>&1)"
    else
      printf '  %-32s (incomplete)\n' "$name"
    fi
  done
  exit 0
fi

if [ -z "$project" ]; then
  case "$project_root" in
    /*) ;;
    *) project_root="$PWD/$project_root" ;;
  esac
  project="$(basename "$project_root")"
fi

case "$project" in
  ""|*/*|.|..) printf 'ERROR --project must be a plain directory name\n' >&2; exit 2 ;;
esac

venv_dir="$runtime_root/$project/.venv"
venv_python="$venv_dir/bin/python"
# Regenerable caches belong next to the venv, never inside the synced project.
# Work products another agent must resume stay in the project instead.
cache_dir="$runtime_root/$project/cache"

if [ "$command_name" = "remove" ]; then
  if [ -d "$runtime_root/$project" ]; then
    rm -rf "${runtime_root:?}/$project"
    printf 'REMOVED=%s\n' "$runtime_root/$project"
  else
    printf 'REMOVED=none (%s did not exist)\n' "$runtime_root/$project"
  fi
  exit 0
fi

if [ "$command_name" = "path" ]; then
  printf '%s\n' "$venv_python"
  [ -x "$venv_python" ] || { printf 'ERROR runtime missing; run: project-venv.sh ensure --project %s\n' "$project" >&2; exit 1; }
  exit 0
fi

if [ "$command_name" = "cache" ]; then
  printf '%s\n' "$cache_dir"
  exit 0
fi

if [ "$command_name" = "env" ]; then
  printf 'export PROJECT_RUNTIME_HOME=%s\n' "\"$runtime_root/$project\""
  printf 'export PROJECT_VENV_PYTHON=%s\n' "\"$venv_python\""
  printf 'export PROJECT_CACHE_HOME=%s\n' "\"$cache_dir\""
  printf 'export PYTHONPYCACHEPREFIX=%s\n' "\"$cache_dir/python\""
  printf 'export PYTEST_ADDOPTS=%s\n' "\"-o cache_dir=$cache_dir/pytest\""
  exit 0
fi

# ensure
if [ ! -x "$venv_python" ]; then
  command -v "$python_bin" >/dev/null 2>&1 || {
    printf 'ERROR interpreter not found: %s\n' "$python_bin" >&2; exit 1; }
  mkdir -p "$runtime_root/$project"
  "$python_bin" -m venv "$venv_dir"
  printf 'CREATED=%s\n' "$venv_dir"
else
  printf 'EXISTS=%s\n' "$venv_dir"
fi

if [ -z "$requirements" ]; then
  requirements="$project_root/200_Reference/scripts/requirements.txt"
fi

if [ -f "$requirements" ]; then
  "$venv_python" -m pip install --quiet --upgrade pip
  "$venv_python" -m pip install --quiet -r "$requirements"
  printf 'REQUIREMENTS=%s\n' "$requirements"
else
  printf 'REQUIREMENTS=none (%s not found)\n' "$requirements"
fi

mkdir -p "$cache_dir/python" "$cache_dir/pytest"
printf 'CACHE=%s\n' "$cache_dir"
printf 'PYTHON=%s\n' "$venv_python"
"$venv_python" --version
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_PROJECT_VENV_SH_C6AE258E40
chmod +x "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/project-venv.sh"

# cross-device-sync/scripts/prune-session-artifacts.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/prune-session-artifacts.py")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/prune-session-artifacts.py" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_PRUNE_SESSION_ARTIFACTS_PY_17EFC2D8E4'
#!/usr/bin/env python3
"""Prune session artifacts (backups and regenerable caches) past a retention window.

Scope is a hardcoded whitelist. The script never accepts an arbitrary directory
to delete, and never touches skills/, memories/, knowledge/, 100_Todo/, or any
git working tree.

Retention targets:
  1. <sync-root>/backups/*            entries older than --days
  2. <home>/agent-sync-backup-*       chezmoi checkpoint backups older than --days
  3. __pycache__ directories          always (regenerates on next run)
  4. .DS_Store files                  always (Finder metadata)
  5. the running agent's sandbox      transient state older than --days

Agent sandboxes
---------------
Each agent keeps transient state in its own config root. Only the agent that is
actually running gets swept (--agent auto), because deleting another agent's
state while it is live can corrupt a session in progress. --agent all is
available but must be chosen deliberately.

The per-agent lists below are allowlists of regenerable state. Everything else
in those roots is off limits, in particular the directories that hold real
output or durable data:

  ~/.codex/generated_images, audio-to-md, doc-to-md, vlm-to-md, attachments,
  dictation-history   -- produced work, not scratch
  ~/.codex/sessions, archived_sessions
                      -- referenced by rollout summaries in memories/;
                         archived_sessions needs --include-codex-archives
  ~/.claude/projects  -- interactive-session transcripts (human-origin) and
                         the assistant memory directory; HEADLESS print-mode
                         transcripts (claude -p pipeline calls, plan mode, no
                         human-origin record) ARE swept past the window --
                         they are machine scratch whose results persist in
                         the invoking pipeline's own reports
  runtimes, models, caches, credentials, config, and any symlink

The current session is always protected: entries whose name carries the running
session id are skipped regardless of age.

Orphan media are a decision, not a veto
---------------------------------------
2026-08-26 a cleanup backup turned out to hold the only copy of 49 generated
images: the "cleanup" had moved them out of their live location and nothing put
them back. Deleting the backup would have destroyed real work.

So before removing anything under backups/, every media file inside it is
checked against a live index built from --live-root. A media file counts as
duplicated only when a file with the same name AND the same byte size exists
outside the backup locations.

An entry holding unmatched media is never deleted on the owner's behalf. It is
raised as a pending decision and waits for an explicit answer:

  --interactive           ask about each one, one at a time (default: keep)
  --approve-delete NAME   answer for one entry without a prompt
  --keep-orphans          answer "keep everything" for this run
  --allow-orphan-media    answer "delete everything" for this run

Without an answer the entry is reported as PENDING and left alone, so an
unattended sweep can never quietly resolve it either way.

Usage:
  prune-session-artifacts.py --sync-root PATH [--days 7] [--apply]
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import time
from pathlib import Path

MEDIA_SUFFIXES = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".heic",
    ".mp4", ".mov", ".m4v", ".webm",
    ".wav", ".m4a", ".mp3", ".aac", ".flac",
    ".srt", ".vtt", ".pdf",
}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv"}

# Allowlists of regenerable per-agent state. Never widen these to a whole
# config root: these roots also hold produced work, credentials, and runtimes.
AGENT_TARGETS = {
    "claude": {
        "root": lambda: Path.home() / ".claude",
        "globs": [
            "backups/.claude.json.backup.*",
            "shell-snapshots/*",
            "session-env/*",
            "telemetry/*",
            "tasks/*",
            "sessions/*",
        ],
        "session_env": ("CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_HOST_SESSION_ID"),
    },
    "codex": {
        "root": lambda: Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex"),
        "globs": [
            ".codex-global-state.json.bak",
            ".tmp/*",
            "ambient-suggestions/*",
            "config.toml.bak*",
            "config.toml.backup*",
        ],
        # Opt-in only: rollout summaries in memories/ cite these transcripts by
        # id, and archiving is where sessions/ files end up. Verified 2026-08-27
        # that a transcript MEMORY.md references now lives here.
        "opt_in_globs": {"archives": ["archived_sessions/*"]},
        "session_env": ("CODEX_SESSION_ID",),
    },
    "antigravity": {
        "root": lambda: Path.home() / ".gemini" / "antigravity",
        "globs": ["brain/*"],
        "session_env": ("GEMINI_SESSION_ID", "ANTIGRAVITY_CONVERSATION_ID"),
    },
}
# Never delete these even if a glob would reach them.
AGENT_NEVER = {"plugins.sync.lock", ".gitkeep", ".DS_Store"}
CACHE_ROOT_NAMES = {"agentic_projects"}


def detect_agent() -> str | None:
    """Which agent is running right now? None when it cannot be determined."""
    if os.environ.get("CLAUDECODE") or os.environ.get("CLAUDE_CODE_SESSION_ID"):
        return "claude"
    marker = (os.environ.get("AI_AGENT") or "").lower()
    if "claude" in marker:
        return "claude"
    if "codex" in marker or os.environ.get("CODEX_HOME"):
        return "codex"
    if "antigravity" in marker or "gemini" in marker:
        return "antigravity"
    return None


def current_session_tokens(spec: dict) -> list[str]:
    return [v for name in spec.get("session_env", ()) if (v := os.environ.get(name))]


HEADLESS_PROBE_LINES = 20
HEADLESS_RECENT_GUARD_SECONDS = 30 * 60


def transcript_is_headless(path: Path) -> bool:
    """True only for a print-mode pipeline transcript, never an interactive one.

    A human-driven session records origin {kind: human} on its user turns and
    is protected no matter what mode it ran in.  Headless `claude -p` calls
    (verified against 9,913 pipeline transcripts, 2026-08-28) run in plan mode
    and carry no human-origin record.  Unreadable files are treated as
    interactive: deletion needs positive evidence.
    """
    import json
    permission_mode = None
    try:
        with path.open(encoding="utf-8", errors="replace") as handle:
            for index, line in enumerate(handle):
                if index >= HEADLESS_PROBE_LINES:
                    break
                try:
                    record = json.loads(line)
                except Exception:
                    continue
                origin = record.get("origin")
                if isinstance(origin, dict) and origin.get("kind") == "human":
                    return False
                permission_mode = permission_mode or record.get("permissionMode")
    except OSError:
        return False
    return permission_mode == "plan"


def sweep_claude_headless_transcripts(
    cutoff: float, tokens: list[str], args
) -> tuple[int, int, int]:
    projects_root = Path.home() / ".claude" / "projects"
    if not projects_root.is_dir():
        return 0, 0, 0
    import time as _time
    recent_guard = _time.time() - HEADLESS_RECENT_GUARD_SECONDS
    hits, hit_bytes, kept = [], 0, 0
    for project_dir in sorted(projects_root.iterdir()):
        if not project_dir.is_dir() or project_dir.is_symlink():
            continue
        for entry in sorted(project_dir.glob("*.jsonl")):
            if entry.is_symlink():
                continue
            if any(token and token in entry.name for token in tokens):
                kept += 1
                continue
            try:
                stat = entry.lstat()
            except OSError:
                continue
            if stat.st_mtime >= cutoff or stat.st_mtime >= recent_guard:
                kept += 1
                continue
            if not transcript_is_headless(entry):
                kept += 1
                continue
            hits.append(entry)
            hit_bytes += stat.st_size
    if not hits:
        print(f"    {'KEEP':<13} claude/projects headless transcripts  ({kept} 項保留)")
        return 0, 0, kept
    verb = "DELETE" if args.apply else "WOULD-DELETE"
    print(
        f"    {verb:<13} claude/projects headless transcripts  "
        f"({len(hits)} 項, {human(hit_bytes)}；另保留 {kept} 項)"
    )
    for entry in hits[:3]:
        print(f"                    - {entry.parent.name[:24]}…/{entry.name}")
    if len(hits) > 3:
        print(f"                    … 另外 {len(hits) - 3} 項")
    for entry in hits:
        remove(entry, args.apply)
    return len(hits), hit_bytes, kept


def sweep_agent(agent: str, cutoff: float, args) -> tuple[int, int, int]:
    spec = AGENT_TARGETS[agent]
    root = spec["root"]()
    print(f"  [{agent}] {root}")
    if not root.is_dir():
        print("    (不存在，略過)")
        return 0, 0, 0
    tokens = current_session_tokens(spec)
    removed = removed_bytes = kept = 0
    patterns = list(spec["globs"])
    if args.include_codex_archives:
        for extra in spec.get("opt_in_globs", {}).values():
            patterns.extend(extra)
    elif spec.get("opt_in_globs"):
        print("    SKIP          codex/archived_sessions  "
              "(memories 的 rollout summaries 引用這些逐字稿；要清請加 --include-codex-archives)")
    for pattern in patterns:
        group = pattern.split("/")[0] if "/" in pattern else pattern
        hits, hit_bytes, skipped, current = [], 0, 0, 0
        for entry in sorted(root.glob(pattern)):
            if entry.name in AGENT_NEVER or entry.is_symlink():
                continue
            if any(token and token in entry.name for token in tokens):
                current += 1
                continue
            if newest_mtime(entry) >= cutoff:
                skipped += 1
                continue
            hits.append(entry)
            hit_bytes += tree_size(entry)
        kept += skipped + current
        if not hits:
            if skipped or current:
                note = f"{skipped} 項未達保留期" + (f"、{current} 項為當前 session" if current else "")
                print(f"    {'KEEP':<13} {agent}/{group}  ({note})")
            continue
        verb = "DELETE" if args.apply else "WOULD-DELETE"
        note = f"{len(hits)} 項, {human(hit_bytes)}"
        if skipped or current:
            note += f"（另保留 {skipped + current} 項）"
        print(f"    {verb:<13} {agent}/{group}  ({note})")
        for entry in hits[:3]:
            print(f"                    - {entry.name}")
        if len(hits) > 3:
            print(f"                    … 另外 {len(hits) - 3} 項")
        for entry in hits:
            remove(entry, args.apply)
        removed += len(hits)
        removed_bytes += hit_bytes
    if agent == "claude":
        headless_days = (
            args.headless_transcript_days
            if args.headless_transcript_days is not None
            else args.days
        )
        import time as _time
        headless_cutoff = _time.time() - headless_days * 86400
        t_removed, t_bytes, t_kept = sweep_claude_headless_transcripts(
            headless_cutoff, tokens, args
        )
        removed += t_removed
        removed_bytes += t_bytes
        kept += t_kept
    if removed == 0 and kept == 0:
        print("    (無可清理項目)")
    return removed, removed_bytes, kept


def human(size: float) -> str:
    for unit in ("B", "K", "M", "G"):
        if size < 1024 or unit == "G":
            return f"{size:.0f}{unit}" if unit == "B" else f"{size:.1f}{unit}"
        size /= 1024
    return f"{size:.1f}G"


def tree_size(path: Path) -> int:
    if path.is_file():
        return path.stat().st_size
    total = 0
    for current, directories, filenames in os.walk(path, onerror=lambda _: None):
        directories[:] = [d for d in directories if d not in SKIP_DIRS]
        for name in filenames:
            try:
                total += (Path(current) / name).stat().st_size
            except OSError:
                pass
    return total


def newest_mtime(path: Path) -> float:
    """Newest mtime anywhere inside, so recently touched trees are kept."""
    try:
        newest = path.stat().st_mtime
    except OSError:
        return time.time()
    if path.is_file():
        return newest
    for current, directories, filenames in os.walk(path, onerror=lambda _: None):
        directories[:] = [d for d in directories if d not in SKIP_DIRS]
        for name in list(directories) + filenames:
            try:
                newest = max(newest, (Path(current) / name).stat().st_mtime)
            except OSError:
                pass
    return newest


def media_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path] if path.suffix.lower() in MEDIA_SUFFIXES else []
    found = []
    for current, directories, filenames in os.walk(path, onerror=lambda _: None):
        directories[:] = [d for d in directories if d not in SKIP_DIRS]
        for name in filenames:
            if Path(name).suffix.lower() in MEDIA_SUFFIXES:
                found.append(Path(current) / name)
    return found


def build_live_index(roots: list[Path], excluded: list[Path]) -> set[tuple[str, int]]:
    """Index (name, size) of every media file that lives outside the backup areas."""
    index: set[tuple[str, int]] = set()
    excluded_resolved = [e.resolve() for e in excluded if e.exists()]
    for root in roots:
        if not root.exists():
            continue
        for current, directories, filenames in os.walk(root, onerror=lambda _: None):
            current_path = Path(current)
            directories[:] = [d for d in directories if d not in SKIP_DIRS]
            try:
                resolved = current_path.resolve()
            except OSError:
                continue
            if any(resolved == e or e in resolved.parents for e in excluded_resolved):
                directories[:] = []
                continue
            for name in filenames:
                if Path(name).suffix.lower() not in MEDIA_SUFFIXES:
                    continue
                try:
                    index.add((name, (current_path / name).stat().st_size))
                except OSError:
                    pass
    return index


def orphan_media(entry: Path, live: set[tuple[str, int]]) -> list[Path]:
    orphans = []
    for item in media_files(entry):
        try:
            key = (item.name, item.stat().st_size)
        except OSError:
            continue
        if key not in live:
            orphans.append(item)
    return orphans


def remove(path: Path, apply: bool) -> None:
    if not apply:
        return
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    else:
        path.unlink()


def show_orphan(entry: Path, label: str, age_days: float, orphans: list[Path], size: int) -> None:
    print(f"  {'ORPHAN-MEDIA':<13} {label}/{entry.name}  ({age_days:.1f}d, {human(size)})")
    print(f"                  {len(orphans)} 個媒體檔在備份區以外找不到同名同大小的副本：")
    for item in orphans[:8]:
        print(f"                  - {item.name}")
    if len(orphans) > 8:
        print(f"                  … 另外 {len(orphans) - 8} 個")


def ask(entry_name: str) -> str:
    """Ask the owner what to do.

    Returns delete/keep/all-delete/all-keep, or "pending" when no terminal is
    attached: an unattended run must not report a decision nobody made.
    """
    prompt = (
        f"                  刪除 {entry_name}？"
        " [d]刪除 / [k]保留(預設) / [D]全部刪除 / [K]全部保留 > "
    )
    answer = None
    # stdin first: a pty without a controlling terminal cannot open /dev/tty.
    if sys.stdin is not None and sys.stdin.isatty():
        try:
            print(prompt, end="", flush=True)
            answer = sys.stdin.readline()
        except (OSError, KeyboardInterrupt):
            answer = None
    if answer is None:
        try:
            with open("/dev/tty", "r+") as tty:
                tty.write(prompt)
                tty.flush()
                answer = tty.readline()
        except (OSError, KeyboardInterrupt):
            return "pending"
    if answer == "":          # EOF, not an answer
        return "pending"
    return {"d": "delete", "D": "all-delete", "k": "keep", "K": "all-keep"}.get(answer.strip(), "keep")


def sweep(
    entries: list[Path],
    cutoff: float,
    live: set[tuple[str, int]],
    args,
    label: str,
    check_orphans: bool,
) -> tuple[int, int, int, list[Path]]:
    removed = removed_bytes = kept = 0
    pending: list[Path] = []
    blanket = "all-delete" if args.allow_orphan_media else ("all-keep" if args.keep_orphans else None)

    for entry in sorted(entries):
        entry_mtime = newest_mtime(entry)
        age_days = (time.time() - entry_mtime) / 86400
        if entry_mtime >= cutoff:
            print(f"  {'KEEP':<13} {label}/{entry.name}  ({age_days:.1f}d, 未達保留期)")
            kept += 1
            continue

        size = tree_size(entry)
        orphans = orphan_media(entry, live) if check_orphans else []

        if orphans:
            decision = blanket
            if decision is None and entry.name in args.approve_delete:
                decision = "delete"
            if decision is None and args.interactive:
                show_orphan(entry, label, age_days, orphans, size)
                answer = ask(entry.name)
                if answer == "pending":
                    print("                  → 沒有可用的終端機，無法詢問；本次保留待決")
                    pending.append(entry)
                    kept += 1
                    continue
                if answer in ("all-delete", "all-keep"):
                    blanket = answer
                    decision = answer
                else:
                    decision = answer
            elif decision is None:
                show_orphan(entry, label, age_days, orphans, size)
                print("                  → 需要你決定，本次保留（見結尾的處理方式）")
                pending.append(entry)
                kept += 1
                continue

            if decision in ("keep", "all-keep"):
                print(f"  {'KEEP':<13} {label}/{entry.name}  (你選擇保留)")
                kept += 1
                continue
            print(f"  {'APPROVED':<13} {label}/{entry.name}  (你同意刪除 {len(orphans)} 個唯一媒體檔)")

        verb = "DELETE" if args.apply else "WOULD-DELETE"
        print(f"  {verb:<13} {label}/{entry.name}  ({age_days:.1f}d, {human(size)})")
        remove(entry, args.apply)
        removed += 1
        removed_bytes += size
    return removed, removed_bytes, kept, pending


def prune_caches(roots: list[Path], apply: bool) -> tuple[int, int]:
    pycache = 0
    ds_store = 0
    for root in roots:
        if not root.exists():
            continue
        for current, directories, filenames in os.walk(root, topdown=True, onerror=lambda _: None):
            if ".git" in directories:
                directories.remove(".git")
            current_path = Path(current)
            for name in list(directories):
                if name == "__pycache__":
                    remove(current_path / name, apply)
                    directories.remove(name)
                    pycache += 1
            for name in filenames:
                if name == ".DS_Store":
                    remove(current_path / name, apply)
                    ds_store += 1
    return pycache, ds_store


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sync-root", required=True, help="Shared assistant root holding backups/.")
    parser.add_argument("--days", type=int, default=7, help="Retention window in days (default 7).")
    parser.add_argument(
        "--headless-transcript-days",
        type=int,
        default=None,
        help=(
            "Retention window for headless claude -p transcripts under "
            "~/.claude/projects (default: same as --days; 0 sweeps all)."
        ),
    )
    parser.add_argument("--home", default=os.path.expanduser("~"), help="Home holding agent-sync-backup-* (default $HOME).")
    parser.add_argument("--live-root", action="append", default=[], help="Where live copies may exist; repeatable.")
    parser.add_argument("--apply", action="store_true", help="Actually delete. Without it the run is a dry run.")
    parser.add_argument("--interactive", action="store_true", help="Ask about each orphan-media entry, one at a time.")
    parser.add_argument("--approve-delete", action="append", default=[], metavar="NAME", help="Approve deleting one orphan-media entry by name; repeatable.")
    parser.add_argument("--keep-orphans", action="store_true", help="Answer 'keep' for every orphan-media entry this run.")
    parser.add_argument("--allow-orphan-media", action="store_true", help="Answer 'delete' for every orphan-media entry this run.")
    parser.add_argument("--skip-caches", action="store_true", help="Do not touch __pycache__ and .DS_Store.")
    parser.add_argument("--include-codex-archives", action="store_true",
                        help="Also sweep ~/.codex/archived_sessions. Rollout summaries in memories/ cite these transcripts.")
    parser.add_argument("--agent", default="auto", choices=["auto", "codex", "claude", "antigravity", "all", "none"],
                        help="Which agent sandbox to sweep. 'auto' (default) sweeps only the agent running now.")
    args = parser.parse_args()

    sync_root = Path(args.sync_root).expanduser().resolve()
    if not sync_root.is_dir():
        print(f"ERROR sync-root 不存在：{sync_root}", file=sys.stderr)
        return 1
    if args.days < 1:
        print("ERROR --days 至少為 1", file=sys.stderr)
        return 1
    if args.allow_orphan_media and args.keep_orphans:
        print("ERROR --allow-orphan-media 與 --keep-orphans 互斥", file=sys.stderr)
        return 1

    home = Path(args.home).expanduser()
    backups = sync_root / "backups"
    checkpoint_backups = sorted(home.glob("agent-sync-backup-*"))

    drive = sync_root.parent
    live_roots = [Path(p).expanduser() for p in args.live_root] or [
        sync_root,
        drive / "agentic_projects",
        drive / "secondbrain",
    ]
    cache_roots = [sync_root] + [drive / name for name in CACHE_ROOT_NAMES]

    cutoff = time.time() - args.days * 86400
    mode = "APPLY" if args.apply else "DRY-RUN"
    print(f"MODE={mode}  RETENTION={args.days}d  SYNC_ROOT={sync_root}")

    backup_entries = sorted(backups.iterdir()) if backups.is_dir() else []
    check_orphans = bool(backup_entries) and not args.allow_orphan_media
    live_index: set[tuple[str, int]] = set()
    if check_orphans:
        print("建立 live 媒體索引…", flush=True)
        live_index = build_live_index(live_roots, excluded=[backups] + checkpoint_backups)
        print(f"  索引 {len(live_index)} 個媒體檔")

    total_removed = total_bytes = total_kept = 0
    pending: list[Path] = []

    print(f"[1/4] {backups}")
    if backup_entries:
        r, b, k, p = sweep(backup_entries, cutoff, live_index, args, "backups", check_orphans)
        total_removed, total_bytes, total_kept = total_removed + r, total_bytes + b, total_kept + k
        pending += p
    else:
        print("  (空的，無需處理)")

    print(f"[2/4] {home}/agent-sync-backup-*")
    if checkpoint_backups:
        r, b, k, _ = sweep(checkpoint_backups, cutoff, live_index, args, "home", False)
        total_removed, total_bytes, total_kept = total_removed + r, total_bytes + b, total_kept + k
    else:
        print("  (無)")

    print("[3/4] __pycache__ / .DS_Store")
    if args.skip_caches:
        print("  (--skip-caches，略過)")
    else:
        pycache, ds_store = prune_caches(cache_roots, args.apply)
        verb = "removed" if args.apply else "would-remove"
        print(f"  {verb} __pycache__={pycache} .DS_Store={ds_store}")

    print("[4/4] Agent 沙盒")
    if args.agent == "none":
        print("  (--agent none，略過)")
    else:
        if args.agent == "all":
            agents = list(AGENT_TARGETS)
        elif args.agent == "auto":
            detected = detect_agent()
            agents = [detected] if detected else []
            if detected:
                print(f"  偵測到執行中的 Agent：{detected}（只清這一個；其他 Agent 的狀態可能正在使用）")
            else:
                print("  無法判斷執行中的 Agent，未清任何沙盒。需要時明確指定 --agent")
        else:
            agents = [args.agent]
        for agent in agents:
            r, b, k = sweep_agent(agent, cutoff, args)
            total_removed, total_bytes, total_kept = total_removed + r, total_bytes + b, total_kept + k

    print(f"PRUNED={total_removed} FREED={human(total_bytes)} KEPT={total_kept} PENDING={len(pending)}")

    if pending:
        script = Path(__file__).resolve()
        print()
        print(f"有 {len(pending)} 個項目存著在別處找不到副本的媒體檔，需要你決定去留。")
        print("先看過內容再決定：")
        for entry in pending:
            print(f"  open \"{entry}\"")
        print()
        print("逐一詢問後處理：")
        print(f'  python3 "{script}" --sync-root "{sync_root}" --interactive --apply')
        print("同意刪除其中某一個：")
        print(f'  python3 "{script}" --sync-root "{sync_root}" --approve-delete "{pending[0].name}" --apply')
        print("決定全部留著（本次不再提示）：")
        print(f'  python3 "{script}" --sync-root "{sync_root}" --keep-orphans --apply')

    if not args.apply:
        print("這是 dry run，沒有刪除任何東西。加 --apply 才會實際執行。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_PRUNE_SESSION_ARTIFACTS_PY_17EFC2D8E4
chmod +x "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/prune-session-artifacts.py"

# cross-device-sync/scripts/scan-unarchived-artifacts.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/scan-unarchived-artifacts.py")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/scan-unarchived-artifacts.py" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_SCAN_UNARCHIVED_ARTIFACTS_PY_9046016D36'
#!/usr/bin/env python3
"""回報停留在 Agent 私有沙盒、尚未歸檔的任務產物。

core-rules〈跨 Agent 任務生成檔案強制歸檔專案目錄〉要求任務產生的中間檔與成品
必須落在專案資料夾，讓另一個 Agent 或另一台機器接得下去。沙盒只能當本次執行的
暫存。這支腳本在收工時掃描三個 Agent 的沙盒，把「像是任務產物、又還留在沙盒裡」
的檔案列出來。

只回報，不搬也不刪。搬到哪裡要看任務脈絡，那是 Agent 與使用者的判斷，不是腳本的。

明確不列入（不是漏掉，是刻意排除）：
  * Agent 自身的 session 逐字稿與紀錄（`.jsonl`、`.log`）。那是 Agent 的執行紀錄，
    不是任務產物；搬走會讓 --continue／--resume 失效。
  * metadata、cache、鎖檔、`.DS_Store` 等可重生或無意義的附屬檔。
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

# 看起來像「任務產物」的副檔名：文件、素材、程式、資料。
ARTIFACT_SUFFIXES = {
    ".md", ".txt", ".html", ".htm", ".pdf", ".csv", ".tsv", ".json", ".yaml", ".yml",
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".heic",
    ".mp3", ".wav", ".m4a", ".aac", ".flac",
    ".mp4", ".mov", ".mkv", ".webm",
    ".docx", ".xlsx", ".pptx", ".key", ".pages", ".numbers",
    ".py", ".sh", ".js", ".ts", ".css", ".sql",
    ".zip", ".tar", ".gz", ".srt", ".vtt",
}

# 即使副檔名符合也要跳過的檔名樣式。
SKIP_NAMES = {".DS_Store", ".gitkeep"}
SKIP_SUFFIX_CHAINS = (".metadata.json", ".lock", ".tmp", ".part")
SKIP_DIR_PARTS = {"__pycache__", ".git", "node_modules", ".venv", "cache", ".cache"}


def agent_roots(home: Path, agent: str) -> list[tuple[str, Path]]:
    """回傳 (agent, 沙盒根目錄)。不存在的路徑由呼叫端過濾。"""
    uid = os.getuid()
    roots: list[tuple[str, Path]] = []
    if agent in ("claude", "all"):
        roots.append(("claude", Path(f"/private/tmp/claude-{uid}")))
        roots.append(("claude", home / ".claude" / "projects"))
    if agent in ("antigravity", "all"):
        roots.append(("antigravity", home / ".gemini" / "antigravity" / "brain"))
        roots.append(("antigravity", home / ".gemini" / "tmp"))
    if agent in ("codex", "all"):
        roots.append(("codex", home / ".codex" / "tmp"))
        roots.append(("codex", home / ".codex" / "generated_images"))
        roots.append(("codex", home / ".codex" / "attachments"))
    return roots


def detect_agent() -> str:
    """猜目前執行中的 Agent；猜不到就掃全部，寧可多報不要漏報。"""
    if os.environ.get("CLAUDE_CODE_SESSION") or os.environ.get("CLAUDECODE"):
        return "claude"
    if os.environ.get("CODEX_HOME") or os.environ.get("CODEX_SESSION_ID"):
        return "codex"
    if os.environ.get("GEMINI_CLI") or os.environ.get("ANTIGRAVITY_SESSION"):
        return "antigravity"
    return "all"


def is_artifact(path: Path) -> bool:
    name = path.name
    if name in SKIP_NAMES or name.startswith("."):
        return False
    if any(name.endswith(chain) for chain in SKIP_SUFFIX_CHAINS):
        return False
    if SKIP_DIR_PARTS & set(path.parts):
        return False
    return path.suffix.lower() in ARTIFACT_SUFFIXES


def scan(root: Path, cutoff: float) -> list[Path]:
    found: list[Path] = []
    for current, directories, filenames in os.walk(root, followlinks=False):
        directories[:] = [d for d in directories if d not in SKIP_DIR_PARTS]
        current_path = Path(current)
        for filename in filenames:
            candidate = current_path / filename
            try:
                if candidate.stat().st_mtime < cutoff:
                    continue
            except OSError:
                continue
            if is_artifact(candidate):
                found.append(candidate)
    return found


def build_live_index(roots: list[Path]) -> set[tuple[str, int]]:
    """(檔名, 大小) 索引。在專案或 Drive 找得到同名同大小的副本，就不算未歸檔。

    沿用 prune-session-artifacts.py 的判準。沙盒裡大量出現的是既有內容的解壓副本或
    驗證用暫存，逐檔列出只會淹沒真正沒歸檔的那幾筆。
    """
    index: set[tuple[str, int]] = set()
    for root in roots:
        if not root.is_dir():
            continue
        for current, directories, filenames in os.walk(root, followlinks=False):
            directories[:] = [d for d in directories if d not in SKIP_DIR_PARTS]
            current_path = Path(current)
            for filename in filenames:
                if Path(filename).suffix.lower() not in ARTIFACT_SUFFIXES:
                    continue
                try:
                    index.add((filename, (current_path / filename).stat().st_size))
                except OSError:
                    continue
    return index


def session_bucket(path: Path) -> Path:
    """把檔案歸到它所屬的 session 暫存目錄，讓輸出以工作為單位而非逐檔。"""
    for parent in path.parents:
        if parent.name in {"scratchpad", "tool-results", "scratch"}:
            return parent
    return path.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sync-root", required=True, help="共用助手根目錄，同時作為 live 索引來源之一。")
    parser.add_argument("--hours", type=float, default=24.0,
                        help="只看這段時間內改過的檔案，代表本次工作區間。預設 24。")
    parser.add_argument("--agent", default="auto",
                        choices=["auto", "codex", "claude", "antigravity", "all"],
                        help="掃哪個 Agent 的沙盒。auto 會偵測目前執行中的 Agent。")
    parser.add_argument("--live-root", action="append", default=[],
                        help="額外的 live 索引來源，可重複指定。")
    parser.add_argument("--limit", type=int, default=15, help="最多列出幾個目錄群組。預設 15。")
    parser.add_argument("--all-files", action="store_true",
                        help="逐檔列出，不做目錄分組。")
    args = parser.parse_args()

    sync_root = Path(args.sync_root).expanduser()
    if not (sync_root / "core-rules.md").is_file():
        print(f"ERROR sync-root 不含 core-rules.md：{sync_root}", file=sys.stderr)
        return 1
    if args.hours <= 0:
        print("ERROR --hours 必須大於 0", file=sys.stderr)
        return 1

    agent = detect_agent() if args.agent == "auto" else args.agent
    cutoff = time.time() - args.hours * 3600
    home = Path.home()

    candidates: list[tuple[str, Path]] = []
    for owner, root in agent_roots(home, agent):
        if not root.is_dir():
            continue
        for path in scan(root, cutoff):
            candidates.append((owner, path))

    if not candidates:
        print(f"UNARCHIVED=0 AGENT={agent} WINDOW={args.hours:g}h")
        return 0

    drive = sync_root.parent
    live_roots = [Path(p).expanduser() for p in args.live_root] or [
        sync_root,
        drive / "agentic_projects",
        drive / "secondbrain",
    ]
    live = build_live_index(live_roots)

    hits = []
    for owner, path in candidates:
        try:
            size = path.stat().st_size
        except OSError:
            continue
        if (path.name, size) in live:
            continue
        hits.append((owner, path, size))

    skipped = len(candidates) - len(hits)
    print(f"UNARCHIVED={len(hits)} AGENT={agent} WINDOW={args.hours:g}h "
          f"MATCHED_ELSEWHERE={skipped}")
    if not hits:
        print("沙盒內的檔案在專案或 Drive 都找得到副本，沒有未歸檔產物。")
        return 0

    print("以下產物只存在於 Agent 沙盒，core-rules 要求歸檔到專案資料夾後才收工：")
    if args.all_files:
        for owner, path, size in sorted(hits, key=lambda item: item[1])[: args.limit]:
            print(f"  [{owner}] {path}  ({size / 1024:.0f} KB)")
        remaining = len(hits) - args.limit
    else:
        groups: dict[Path, list[tuple[str, Path, int]]] = {}
        for owner, path, size in hits:
            groups.setdefault(session_bucket(path), []).append((owner, path, size))
        ordered = sorted(groups.items(), key=lambda item: -sum(h[2] for h in item[1]))
        for bucket, members in ordered[: args.limit]:
            total = sum(h[2] for h in members) / 1024
            print(f"  [{members[0][0]}] {bucket}")
            print(f"      {len(members)} 個檔案，共 {total:.0f} KB，例如："
                  f" {', '.join(sorted(m[1].name for m in members)[:3])}")
        remaining = len(ordered) - args.limit
    if remaining > 0:
        print(f"  …另有 {remaining} 筆未列出（--limit 可調整，--all-files 可逐檔列出）")
    print()
    print("歸檔落點（core-rules〈落點三分法〉）：")
    print("  中間草稿與工程檔  → <專案>/100_Todo/drafts/<任務名>/")
    print("  正式交付與成品    → <專案>/100_Todo/projects/<任務名>/")
    print("  已完成封存        → <專案>/100_Todo/archive/<類別>/<任務名>/")
    print("純屬本次驗證、不需保留的暫存，說明一句即可；這支腳本只回報，不搬也不刪。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_SCAN_UNARCHIVED_ARTIFACTS_PY_9046016D36
chmod +x "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/scan-unarchived-artifacts.py"

# cross-device-sync/scripts/scrub-history.pl
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/scrub-history.pl")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/scrub-history.pl" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_SCRUB_HISTORY_PL_1F017D8AB8'
#!/usr/bin/perl
# Apply a replacement list to files in place, or to STDIN with --stdin.
# Replacement file: one rule per line, "<perl regex><TAB><replacement>"; blank lines and lines
# starting with # are ignored. Regexes are applied in file order, case-insensitively.
use strict; use warnings; use utf8; use Encode ();
binmode(STDIN, ':encoding(UTF-8)'); binmode(STDOUT, ':encoding(UTF-8)');
my $stdin = 0;
if (@ARGV && $ARGV[0] eq '--stdin') { $stdin = 1; shift @ARGV; }
my $rules_file = shift @ARGV or die "usage: scrub-history.pl [--stdin] RULES [FILES...]\n";
open(my $rf, '<:encoding(UTF-8)', $rules_file) or die "cannot read $rules_file\n";
my @rules;
while (my $line = <$rf>) {
  chomp $line;
  next if $line =~ /^\s*(#|$)/;
  my ($pattern, $replacement) = split /\t/, $line, 2;
  die "rule without TAB separator: $line\n" unless defined $replacement;
  push @rules, [qr/$pattern/i, $replacement];
}
sub scrub { my $t = shift; $t =~ s/$_->[0]/$_->[1]/g for @rules; return $t; }
if ($stdin) { local $/; my $t = <STDIN> // ''; print scrub($t); exit 0; }
for my $file (@ARGV) {
  next unless -f $file && -T $file;   # skip binary files
  open(my $in, '<:raw', $file) or next;
  local $/; my $bytes = <$in> // ''; close $in;
  # Leave files that are not valid UTF-8 untouched: re-encoding them would rewrite their bytes.
  my $orig = eval { Encode::decode('UTF-8', $bytes, Encode::FB_CROAK) };
  unless (defined $orig) { warn "skip (not UTF-8): $file\n"; next; }
  my $new = scrub($orig);
  next if $new eq $orig;
  open(my $out, '>:encoding(UTF-8)', $file) or die "cannot write $file\n";
  print $out $new; close $out;
}
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_SCRUB_HISTORY_PL_1F017D8AB8
chmod +x "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/scrub-history.pl"

# cross-device-sync/scripts/session-sync-checkpoint.sh
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/session-sync-checkpoint.sh")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/session-sync-checkpoint.sh" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_SESSION_SYNC_CHECKPOINT_SH_29BFBFC51C'
#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  session-sync-checkpoint.sh --phase startup|shutdown --sync-root PATH [options]

Options:
  --source PATH       Chezmoi source directory.
                      Default: ~/.local/share/chezmoi
  --backup-root PATH  Backup parent used before an automatic update.
                      Default: <sync-root>/backups
  --update            On startup, run chezmoi update only when the source has
                      a commit, a remote, and a clean working tree.
  --prune-days N      Retention window for session artifacts on shutdown.
                      Default: 7
  --no-prune          Skip the shutdown retention sweep entirely.
  --scan-hours N      Window for the shutdown unarchived-artifact scan.
                      Default: 24
  --no-scan           Skip the shutdown unarchived-artifact scan.
  -h, --help          Show this help.

On shutdown the checkpoint prunes session artifacts past the retention window:
<sync-root>/backups entries, ~/agent-sync-backup-* checkpoints, and regenerable
__pycache__ and .DS_Store. A backup holding a media file with no copy anywhere
else is reported as ORPHAN-MEDIA and kept, so a "cleanup" backup that became the
only copy of real work is never swept away.

The checkpoint never runs chezmoi add for existing managed templates. Adding
an already managed symlink can remove its template attribute and hardcode a
machine path. New managed entrypoints must first be added to the bootstrap
whitelist with a portable template and reviewed as a setup change. The shared
Python virtual environment remains local; only its neutral bridge and profile
loader are managed by chezmoi.
EOF
}

phase=""
sync_root=""
source_dir="${CHEZMOI_SOURCE:-$HOME/.local/share/chezmoi}"
backup_root="${BACKUP_ROOT:-}"
run_update=0
prune_days="${PRUNE_DAYS:-7}"
run_prune=1
run_scan=1
scan_hours="${SCAN_HOURS:-24}"

while [ "$#" -gt 0 ]; do
  case "$1" in
    --phase)
      phase="${2:?--phase requires startup or shutdown}"
      shift 2
      ;;
    --sync-root)
      sync_root="${2:?--sync-root requires a path}"
      shift 2
      ;;
    --source)
      source_dir="${2:?--source requires a path}"
      shift 2
      ;;
    --backup-root)
      backup_root="${2:?--backup-root requires a path}"
      shift 2
      ;;
    --prune-days)
      prune_days="${2:?--prune-days requires a number}"
      shift 2
      ;;
    --no-prune)
      run_prune=0
      shift
      ;;
    --scan-hours)
      scan_hours="${2:?--scan-hours requires a number}"
      shift 2
      ;;
    --no-scan)
      run_scan=0
      shift
      ;;
    --update)
      run_update=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      printf 'ERROR unknown argument: %s\n' "$1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

case "$phase" in
  startup|shutdown) ;;
  *)
    printf 'ERROR --phase must be startup or shutdown\n' >&2
    exit 2
    ;;
esac

case "$sync_root" in
  /*) ;;
  *)
    printf 'ERROR --sync-root must be an absolute path\n' >&2
    exit 2
    ;;
esac

if [ ! -f "$sync_root/core-rules.md" ] || [ ! -d "$sync_root/skills" ]; then
  printf 'ERROR sync root must contain core-rules.md and skills/\n' >&2
  exit 1
fi

# Keep entrypoint backups on the shared root so all three agents and every
# machine restore from one place, as core-rules requires. Flat naming keeps
# each checkpoint a separate <sync-root>/backups/* entry for the prune sweep.
[ -n "$backup_root" ] || backup_root="$sync_root/backups"

if ! command -v chezmoi >/dev/null 2>&1; then
  printf 'ERROR chezmoi is required; install it through LazyPack Item 16\n' >&2
  exit 1
fi

script_dir="$(cd "$(dirname "$0")" && pwd)"
bootstrap="$script_dir/bootstrap-agent-sync.sh"
if [ ! -x "$bootstrap" ]; then
  printf 'ERROR bootstrap helper is missing or not executable\n' >&2
  exit 1
fi

# Show the last lines of a helper's raw output so a missing summary line can be
# diagnosed. Callers use this instead of silently printing an empty summary.
print_tail() {
  printf '%s\n' "$1" | tail -n 5 | sed 's/^/  | /'
}

# grep exits 1 when nothing matches, which under `set -e` would end the whole
# checkpoint without a word. Wrap every summary grep so "no match" is just empty.
first_match() {
  printf '%s\n' "$2" | grep -E "$1" | head -1 || true
}

run_prune_sweep() {
  [ "$phase" = "shutdown" ] || return 0
  if [ "$run_prune" -ne 1 ]; then
    printf 'PRUNE=skipped\n'
    return 0
  fi
  prune_script="$sync_root/skills/cross-device-sync/scripts/prune-session-artifacts.py"
  if [ ! -f "$prune_script" ]; then
    printf 'PRUNE=script-missing\n'
    return 0
  fi
  prune_out="$(python3 "$prune_script" --sync-root "$sync_root" --days "$prune_days" --apply 2>&1 || true)"
  prune_summary="$(first_match '^PRUNED=' "$prune_out")"
  if [ -z "$prune_summary" ]; then
    printf 'PRUNE=no-summary\n'
    print_tail "$prune_out"
    return 0
  fi
  printf 'PRUNE %s\n' "$prune_summary"
  pending_count="$(printf '%s' "$prune_summary" | sed -n 's/.*PENDING=\([0-9]*\).*/\1/p')"
  if [ -n "$pending_count" ] && [ "$pending_count" -gt 0 ] 2>/dev/null; then
    printf '%s\n' "$prune_out" | grep -E 'ORPHAN-MEDIA' || true
    printf 'PRUNE 需要你決定去留，收工不會代為處理。逐一詢問：\n'
    printf '  python3 "%s" --sync-root "%s" --interactive --apply\n' "$prune_script" "$sync_root"
  fi
}

run_unarchived_scan() {
  [ "$phase" = "shutdown" ] || return 0
  if [ "$run_scan" -ne 1 ]; then
    printf 'UNARCHIVED=skipped\n'
    return 0
  fi
  scan_script="$sync_root/skills/cross-device-sync/scripts/scan-unarchived-artifacts.py"
  if [ ! -f "$scan_script" ]; then
    printf 'UNARCHIVED=script-missing\n'
    return 0
  fi
  scan_out="$(python3 "$scan_script" --sync-root "$sync_root" --hours "$scan_hours" 2>&1 || true)"
  scan_summary="$(first_match '^UNARCHIVED=' "$scan_out")"
  if [ -z "$scan_summary" ]; then
    printf 'UNARCHIVED=no-summary\n'
    print_tail "$scan_out"
    return 0
  fi
  printf '%s\n' "$scan_summary"
  scan_count="$(printf '%s' "$scan_out" | sed -n 's/^UNARCHIVED=\([0-9]*\).*/\1/p' | head -1)"
  if [ -n "$scan_count" ] && [ "$scan_count" -gt 0 ] 2>/dev/null; then
    printf '%s\n' "$scan_out" | sed -n '2,$p'
  fi
}

# One guardrails check for every exit path. apply-agent-guardrails.py always ends
# a completed run with GUARDRAILS_RESULT=; without it the run failed early (for
# example `ERROR master not found`), so print that error instead of an empty line.
run_guardrails() {
  guardrails_script="$sync_root/skills/cross-device-sync/scripts/apply-agent-guardrails.py"
  if [ ! -f "$guardrails_script" ]; then
    printf 'GUARDRAILS=script-missing\n'
    return 0
  fi
  guardrails_out="$(python3 "$guardrails_script" --sync-root "$sync_root" 2>&1 || true)"
  if [ -z "$(first_match '^GUARDRAILS_RESULT=' "$guardrails_out")" ]; then
    printf 'GUARDRAILS=error\n'
    print_tail "$guardrails_out"
    return 0
  fi
  guardrails_lines="$(printf '%s\n' "$guardrails_out" \
    | grep -E '^CLAUDE (drift|skipped):|^CODEX (block|shell-ban|execpolicy|skipped):|^GUARDRAILS_RESULT=' \
    | tr '\n' ' ' || true)"
  printf 'GUARDRAILS %s\n' "${guardrails_lines% }"
}

run_agent_parity() {
  parity_script="$sync_root/skills/cross-device-sync/scripts/audit-agent-parity.py"
  if [ -f "$parity_script" ]; then
    python3 "$parity_script" --sync-root "$sync_root" --project-root "$PWD" 2>&1 || true
  else
    printf 'MCP_PARITY=script-missing\n'
  fi
}

printf 'Session sync checkpoint\n'
printf 'PHASE=%s\n' "$phase"
printf 'SYNC_ROOT=<configured>\n'
printf 'CHEZMOI_SOURCE=<configured>\n'

"$bootstrap" \
  --sync-root "$sync_root" \
  --source "$source_dir" \
  --dry-run

status_output="$(chezmoi --source "$source_dir" status)"
if [ -n "$status_output" ]; then
  printf 'CHEZMOI_STATUS=changes-detected\n'
  printf '%s\n' "$status_output"
else
  printf 'CHEZMOI_STATUS=clean\n'
fi

if [ "$phase" != "startup" ] || [ "$run_update" -ne 1 ]; then
  printf 'CHEZMOI_UPDATE=not-requested\n'
  printf 'CHEZMOI_ADD=not-needed-for-existing-templates\n'
  run_guardrails
  run_agent_parity
  run_prune_sweep
  run_unarchived_scan
  exit 0
fi

skip_update() {
  printf 'CHEZMOI_UPDATE=skipped:%s\n' "$1"
  printf 'CHEZMOI_ADD=not-needed-for-existing-templates\n'
  run_guardrails
  run_agent_parity
  exit 0
}

if [ ! -d "$source_dir/.git" ]; then
  skip_update 'no-git-source'
fi

if ! git -C "$source_dir" rev-parse --verify HEAD >/dev/null 2>&1; then
  skip_update 'no-source-commit'
fi

if [ -n "$(git -C "$source_dir" status --porcelain)" ]; then
  skip_update 'source-dirty'
fi

remote_name="$(git -C "$source_dir" remote | head -1)"
if [ -z "$remote_name" ]; then
  skip_update 'no-remote'
fi

stamp="$(hostname -s)-$(date +%Y%m%d-%H%M%S)"
backup_dir="$backup_root/agent-sync-backup-$stamp/session-startup"
mkdir -p "$backup_dir"

entrypoints=(
  "$HOME/.codex/AGENTS.md"
  "$HOME/.codex/skills"
  "$HOME/.codex/memories"
  "$HOME/.claude/CLAUDE.md"
  "$HOME/.claude/skills"
  "$HOME/.gemini/GEMINI.md"
  "$HOME/.gemini/config/AGENTS.md"
  "$HOME/.gemini/config/skills"
  "$HOME/.gemini/config/plugins/codex/skills"
  "$HOME/.local/share/agent-tools/python-tools"
  "$HOME/.config/agent-tools/python-tools.env"
  "$HOME/.zshenv"
  "$HOME/.zprofile"
  "$HOME/.profile"
  "$HOME/.bash_profile"
)

for target in "${entrypoints[@]}"; do
  if [ -e "$target" ] || [ -L "$target" ]; then
    safe_name="$(printf '%s' "${target#$HOME/}" | tr '/' '_')"
    cp -a "$target" "$backup_dir/$safe_name"
  fi
done

printf 'CHEZMOI_UPDATE=running\n'
if ! chezmoi --source "$source_dir" update; then
  printf 'CHEZMOI_UPDATE=failed\n'
  printf 'BACKUP=%s\n' "$backup_dir"
  printf 'RESTORE entrypoints saved before the update are in BACKUP (file names use _ for /); review chezmoi status, then copy the needed ones back by hand\n'
  exit 1
fi

"$bootstrap" \
  --sync-root "$sync_root" \
  --source "$source_dir" \
  --dry-run

status_output="$(chezmoi --source "$source_dir" status)"
if [ -n "$status_output" ]; then
  printf 'ERROR chezmoi status is not clean after update\n' >&2
  printf '%s\n' "$status_output" >&2
  printf 'BACKUP=%s\n' "$backup_dir" >&2
  exit 1
fi

printf 'CHEZMOI_UPDATE=complete\n'
printf 'BACKUP=%s\n' "$backup_dir"
printf 'CHEZMOI_ADD=not-needed-for-existing-templates\n'
run_guardrails
run_agent_parity
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_SCRIPTS_SESSION_SYNC_CHECKPOINT_SH_29BFBFC51C
chmod +x "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/session-sync-checkpoint.sh"

# cross-device-sync/tests/test_apply_agent_guardrails.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/tests/test_apply_agent_guardrails.py")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/tests/test_apply_agent_guardrails.py" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_TESTS_TEST_APPLY_AGENT_GUARDRAILS_PY_3359F05531'
"""Tests for scripts/apply-agent-guardrails.py (path rules, backups, Codex checks, installed-only apply)."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import shutil
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "apply-agent-guardrails.py"
spec = importlib.util.spec_from_file_location("apply_agent_guardrails", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

MASTER = {
    "forbidden": {"_comment": "x", "sudo": ["sudo"]},
    "forbidden_claude_wildcard": {"_comment": "x", "git": ["git push * --force*"]},
    "forbidden_claude_paths": {"_comment": "x", "demo": ["Read(//**/*secret-map*)", "Read(//**/*_restored.*)"]},
    "ask": {"_comment": "x", "git_publish": []},
}


class WantedTests(unittest.TestCase):
    def test_paths_section_is_read_verbatim(self):
        forbidden, wildcard, paths, ask = mod.wanted(MASTER)
        self.assertEqual(forbidden, ["sudo"])
        self.assertEqual(wildcard, ["git push * --force*"])
        self.assertEqual(paths, ["Read(//**/*secret-map*)", "Read(//**/*_restored.*)"])
        self.assertEqual(ask, [])

    def test_missing_paths_section_is_empty(self):
        master = {k: v for k, v in MASTER.items() if k != "forbidden_claude_paths"}
        self.assertEqual(mod.wanted(master)[2], [])


class ApplyClaudeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.settings = self.tmp / "settings.json"
        self.settings.write_text(json.dumps({"hooks": {"keep": True},
                                             "permissions": {"deny": ["Bash(old:*)"], "allow": ["Read"]}}),
                                 encoding="utf-8")

    def test_path_rules_written_and_other_keys_kept(self):
        forbidden, wildcard, paths, ask = mod.wanted(MASTER)
        mod.apply_claude(self.settings, forbidden, wildcard, ask, paths)
        data = json.loads(self.settings.read_text(encoding="utf-8"))
        self.assertEqual(data["permissions"]["deny"],
                         ["Bash(sudo:*)", "Bash(git push * --force*)",
                          "Read(//**/*secret-map*)", "Read(//**/*_restored.*)", "Bash(old:*)"])
        self.assertEqual(data["hooks"], {"keep": True})
        self.assertEqual(data["permissions"]["allow"], ["Read"])

    def test_user_rules_are_kept(self):
        self.settings.write_text(json.dumps({"permissions": {
            "deny": ["Read(./.env)", "WebFetch(domain:x.example)", "Bash(sudo:*)"],
            "ask": ["Bash(npm publish:*)"]}}), encoding="utf-8")
        forbidden, wildcard, paths, ask = mod.wanted(MASTER)
        mod.apply_claude(self.settings, forbidden, wildcard, ask, paths)
        perms = json.loads(self.settings.read_text(encoding="utf-8"))["permissions"]
        for rule in ("Read(./.env)", "WebFetch(domain:x.example)"):
            self.assertIn(rule, perms["deny"])
        self.assertEqual(perms["deny"].count("Bash(sudo:*)"), 1)
        self.assertEqual(perms["ask"], ["Bash(npm publish:*)"])

    def test_no_drift_after_apply_and_extras_reported(self):
        forbidden, wildcard, paths, ask = mod.wanted(MASTER)
        mod.apply_claude(self.settings, forbidden, wildcard, ask, paths)
        have_deny, have_ask = mod.claude_state(self.settings)
        want_deny, want_ask = mod.master_rules(forbidden, wildcard, ask, paths)
        self.assertEqual(mod.drift(want_deny, have_deny), ([], ["Bash(old:*)"]))
        self.assertEqual(mod.drift(want_ask, have_ask), ([], []))

    def test_missing_path_rule_shows_as_drift(self):
        forbidden, wildcard, paths, ask = mod.wanted(MASTER)
        mod.apply_claude(self.settings, forbidden, wildcard, ask, [])
        have_deny, _ = mod.claude_state(self.settings)
        want_deny, _ = mod.master_rules(forbidden, wildcard, ask, paths)
        self.assertEqual(mod.drift(want_deny, have_deny)[0], sorted(paths))

    def test_bare_bash_rule_is_not_the_same_as_prefix_rule(self):
        self.settings.write_text(json.dumps({"permissions": {"deny": ["Bash(sudo)"]}}), encoding="utf-8")
        have_deny, _ = mod.claude_state(self.settings)
        want_deny, _ = mod.master_rules(["sudo"], [], [], [])
        self.assertEqual(mod.drift(want_deny, have_deny), (["Bash(sudo:*)"], ["Bash(sudo)"]))

    def test_old_call_without_paths_still_works(self):
        forbidden, wildcard, _, ask = mod.wanted(MASTER)
        mod.apply_claude(self.settings, forbidden, wildcard, ask)
        data = json.loads(self.settings.read_text(encoding="utf-8"))
        self.assertEqual(data["permissions"]["deny"],
                         ["Bash(sudo:*)", "Bash(git push * --force*)", "Bash(old:*)"])


class BackupTests(unittest.TestCase):
    def test_backup_gets_a_fresh_mtime(self):
        tmp = Path(tempfile.mkdtemp())
        src = tmp / "settings.json"
        src.write_text("{}", encoding="utf-8")
        old = time.time() - 90 * 86400
        os.utime(src, (old, old))
        dest = mod.backup(src, tmp / "backups")
        self.assertIsNotNone(dest)
        self.assertGreater(dest.stat().st_mtime, time.time() - 60)
        self.assertEqual(dest.read_text(encoding="utf-8"), "{}")

    def test_missing_file_has_no_backup(self):
        tmp = Path(tempfile.mkdtemp())
        self.assertIsNone(mod.backup(tmp / "nope.json", tmp / "backups"))


class MasterFileTests(unittest.TestCase):
    def test_shipped_master_parses_and_path_rules_are_read_rules(self):
        master = json.loads((SCRIPT.parent.parent / "assets" / "agent-guardrails.json").read_text(encoding="utf-8"))
        paths = mod.wanted(master)[2]
        self.assertTrue(paths)
        for rule in paths:
            self.assertTrue(rule.startswith("Read(//**/") and rule.endswith(")"), rule)


FULL_MASTER = {
    "forbidden": {"_comment": "x", "sudo": ["sudo"],
                  "git_history": ["git push --force", "git reset --hard"]},
    "forbidden_claude_wildcard": {"_comment": "x"},
    "forbidden_claude_paths": {"_comment": "x"},
    "ask": {"_comment": "x", "git_publish": []},
}


def _no_cmd(_name):
    return None


def _sync_root(tmp: Path, master: dict) -> Path:
    root = tmp / "sync"
    assets = root / "skills" / "cross-device-sync" / "assets"
    assets.mkdir(parents=True)
    (assets / "agent-guardrails.json").write_text(json.dumps(master), encoding="utf-8")
    return root


def _run(*args, **kw) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = mod.run(*args, **kw)
    return code, buf.getvalue()


class ParseRulesTests(unittest.TestCase):
    SAMPLE = """# comment with prefix_rule(pattern=["bash"], decision="forbidden")
prefix_rule(pattern=["git", "status"], decision="allow")
prefix_rule(pattern = [["powershell", "pwsh"]], decision = "forbidden")
prefix_rule(
    pattern = [
        "/bin/zsh",
        "-lc",
    ],
    decision = "forbidden",
    justification = "has a # inside the string",
)
prefix_rule(pattern=["sudo", "bash"], decision="forbidden")
prefix_rule(pattern=["perl", "-0pi", "-e"], decision="allow")
prefix_rule(pattern=["python3"], decision="allow")
prefix_rule(pattern=["/bin/zsh", "-lc", "make test"], decision="allow")
"""

    def test_spaces_and_line_breaks_are_parsed(self):
        rules = mod.parse_prefix_rules(self.SAMPLE)
        self.assertEqual(len(rules), 7)  # the commented-out rule is ignored
        self.assertEqual(rules[1]["pattern"], [["powershell", "pwsh"]])
        self.assertEqual(rules[2]["pattern"], ["/bin/zsh", "-lc"])
        self.assertEqual(rules[2]["decision"], "forbidden")

    def test_shell_bans_found_in_every_layout(self):
        first, second = mod.shell_bans(mod.parse_prefix_rules(self.SAMPLE))
        self.assertEqual(len(first), 2)
        self.assertTrue(any("powershell" in r for r in first))
        self.assertTrue(any("/bin/zsh" in r for r in first))
        self.assertEqual(len(second), 1)
        self.assertIn('"sudo", "bash"', second[0])

    def test_allow_rules_listed_and_interpreter_classes_flagged(self):
        every, risky = mod.allow_rules(mod.parse_prefix_rules(self.SAMPLE))
        self.assertEqual(len(every), 4)
        self.assertEqual(len(risky), 2)
        self.assertTrue(any("perl" in r for r in risky))
        self.assertTrue(any('"python3"]' in r for r in risky))
        self.assertFalse(any("make test" in r for r in risky))

    def test_clean_generated_block_has_no_shell_ban(self):
        block = mod.render_codex_block(FULL_MASTER, [])
        self.assertEqual(mod.shell_bans(mod.parse_prefix_rules(block)), ([], []))


class BlockStateTests(unittest.TestCase):
    def test_match_differs_missing(self):
        block = mod.render_codex_block(FULL_MASTER, [])
        self.assertEqual(mod.codex_block_state("x\n\n" + block + "y\n", block), "match")
        edited = block.replace('"git", "reset", "--hard"', '"git", "reset", "--soft"')
        self.assertEqual(mod.codex_block_state(edited, block), "DIFFERS")
        self.assertEqual(mod.codex_block_state("prefix_rule(pattern=[\"x\"], decision=\"allow\")\n", block),
                         "MISSING")


class InstalledOnlyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.sync = _sync_root(self.tmp, FULL_MASTER)
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.backups = self.tmp / "backups"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_installed_by_folder_or_command(self):
        self.assertFalse(mod.installed(self.home / ".codex", "codex", _no_cmd)[0])
        self.assertTrue(mod.installed(self.home / ".codex", "codex", lambda n: "/x/codex")[0])
        (self.home / ".codex").mkdir()
        self.assertTrue(mod.installed(self.home / ".codex", "codex", _no_cmd)[0])

    def test_apply_skips_agents_that_are_not_installed(self):
        (self.home / ".claude").mkdir()
        code, out = _run(self.sync, self.home, True, _no_cmd, backups=self.backups)
        self.assertEqual(code, 0, out)
        self.assertTrue((self.home / ".claude" / "settings.json").is_file())
        self.assertFalse((self.home / ".codex").exists())
        self.assertIn("CODEX skipped: not installed", out)
        self.assertIn("GUARDRAILS_RESULT=ok", out)

    def test_apply_then_verify_passes_and_hand_edit_fails(self):
        (self.home / ".codex").mkdir()
        code, out = _run(self.sync, self.home, True, _no_cmd, backups=self.backups)
        self.assertEqual(code, 0, out)
        self.assertIn("CODEX block: match", out)
        self.assertIn("CODEX execpolicy: skipped", out)
        self.assertFalse((self.home / ".claude").exists())
        rules = self.home / ".codex" / "rules" / "default.rules"
        rules.write_text(rules.read_text(encoding="utf-8").replace('"git", "reset", "--hard"', '"git", "reset", "--soft"'),
                         encoding="utf-8")
        code, out = _run(self.sync, self.home, False, _no_cmd)
        self.assertEqual(code, 1)
        self.assertIn("CODEX block: DIFFERS", out)

    def test_verify_fails_on_shell_ban_outside_block(self):
        (self.home / ".codex").mkdir()
        _run(self.sync, self.home, True, _no_cmd, backups=self.backups)
        extra = self.home / ".codex" / "rules" / "extra.rules"
        extra.write_text('prefix_rule(\n  pattern = ["bash", "-lc"],\n  decision = "forbidden",\n)\n', encoding="utf-8")
        code, out = _run(self.sync, self.home, False, _no_cmd)
        self.assertEqual(code, 1)
        self.assertIn("CODEX shell-ban: 1 FOUND", out)

    def test_missing_claude_rule_fails_verify(self):
        (self.home / ".claude").mkdir()
        (self.home / ".claude" / "settings.json").write_text("{}", encoding="utf-8")
        code, out = _run(self.sync, self.home, False, _no_cmd)
        self.assertEqual(code, 1)
        self.assertIn("Bash(sudo:*)", out)


@unittest.skipUnless(shutil.which("codex"), "codex command not installed")
class CodexExecpolicyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.codex = shutil.which("codex")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _rules(self, text: str) -> list[Path]:
        p = self.tmp / "t.rules"
        p.write_text(text, encoding="utf-8")
        return [p]

    def test_generated_block_passes_probes(self):
        files = self._rules(mod.render_codex_block(FULL_MASTER, []))
        self.assertEqual(mod.execpolicy_probes(self.codex, files, mod.wanted(FULL_MASTER)[0]), [])

    def test_missing_rule_and_shell_ban_are_caught(self):
        files = self._rules('prefix_rule(pattern=["sudo"], decision="forbidden")\n'
                            'prefix_rule(pattern=[["zsh", "sh"]], decision="forbidden")\n')
        fails = mod.execpolicy_probes(self.codex, files, ["git push --force"])
        self.assertTrue(any("must-block `git push --force`" in f for f in fails), fails)
        self.assertTrue(any("/bin/zsh -lc ls" in f for f in fails), fails)
        self.assertTrue(any("sh -c ls" in f for f in fails), fails)
        self.assertFalse(any("bash" in f for f in fails), fails)

    def test_overbroad_forbid_breaks_must_allow(self):
        files = self._rules('prefix_rule(pattern=["git"], decision="forbidden")\n')
        fails = mod.execpolicy_probes(self.codex, files, [])
        self.assertTrue(any("must-allow `git status`" in f for f in fails), fails)


class SameSecondBackupTests(unittest.TestCase):
    """C8: two backups within the same second must not overwrite the first one."""

    def test_second_backup_in_same_second_gets_a_new_name(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        fixed = mod.datetime.datetime(2026, 1, 2, 3, 4, 5)

        class FrozenDatetime(mod.datetime.datetime):
            @classmethod
            def now(cls, tz=None):
                return fixed

        old = mod.datetime.datetime
        mod.datetime.datetime = FrozenDatetime
        try:
            src = tmp / "settings.json"
            src.write_text("original", encoding="utf-8")
            first = mod.backup(src, tmp / "backups")
            src.write_text("changed", encoding="utf-8")
            second = mod.backup(src, tmp / "backups")
            third = mod.backup(src, tmp / "backups")
        finally:
            mod.datetime.datetime = old
        self.assertEqual(len({first, second, third}), 3)
        self.assertEqual(first.read_text(encoding="utf-8"), "original")
        self.assertEqual(second.read_text(encoding="utf-8"), "changed")


class MalformedBlockTests(unittest.TestCase):
    """C19: the managed block markers must appear once each, START before END."""

    def setUp(self):
        self.block = mod.render_codex_block(FULL_MASTER, [])

    def test_two_blocks_are_malformed_not_match(self):
        text = self.block + "\n" + self.block.replace('"--hard"', '"--soft"')
        self.assertEqual(mod.codex_block_state(text, self.block), "MALFORMED")

    def test_end_before_start_is_malformed_not_an_exception(self):
        text = mod.BLOCK_END + "\nx\n" + mod.BLOCK_START + "\n"
        self.assertEqual(mod.codex_block_state(text, self.block), "MALFORMED")

    def test_start_without_end_is_malformed(self):
        self.assertEqual(mod.codex_block_state(mod.BLOCK_START + "\nx\n", self.block), "MALFORMED")

    def test_apply_codex_refuses_malformed_file(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        target = tmp / "default.rules"
        bad = mod.BLOCK_END + "\nkeep\n" + mod.BLOCK_START + "\n"
        target.write_text(bad, encoding="utf-8")
        with self.assertRaises(mod.MalformedBlock):
            mod.apply_codex(target, self.block)
        self.assertEqual(target.read_text(encoding="utf-8"), bad)

    def test_run_apply_reports_malformed_and_exits_non_zero(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        sync = _sync_root(tmp, FULL_MASTER)
        home = tmp / "home"
        rules = home / ".codex" / "rules"
        rules.mkdir(parents=True)
        bad = self.block + self.block
        (rules / "default.rules").write_text(bad, encoding="utf-8")
        code, out = _run(sync, home, True, _no_cmd, backups=tmp / "backups")
        self.assertEqual(code, 1, out)
        self.assertIn("CODEX block: MALFORMED", out)
        self.assertIn("REFUSED", out)
        self.assertEqual((rules / "default.rules").read_text(encoding="utf-8"), bad)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_TESTS_TEST_APPLY_AGENT_GUARDRAILS_PY_3359F05531

# cross-device-sync/tests/test_audit_agent_parity.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/tests/test_audit_agent_parity.py")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/tests/test_audit_agent_parity.py" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_TESTS_TEST_AUDIT_AGENT_PARITY_PY_657357290C'
"""Tests for scripts/audit-agent-parity.py (project skill duplicates, AntiGravity MCP files, Drive conflict copies)."""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "audit-agent-parity.py"
spec = importlib.util.spec_from_file_location("audit_agent_parity", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def _skill(folder: Path, name: str) -> None:
    (folder / name).mkdir(parents=True)
    (folder / name / "SKILL.md").write_text("---\nname: x\n---\n", encoding="utf-8")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.sync = self.tmp / "sync"
        (self.sync / "skills").mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


class SkillDupTests(Base):
    def test_same_name_in_project_dirs_is_warned_and_allow_list_respected(self):
        for name in ("alpha", "beta"):
            _skill(self.sync / "skills", name)
        project = self.tmp / "proj"
        _skill(project / ".claude" / "skills", "alpha")
        _skill(project / ".agents" / "skills", "beta")
        _skill(project / "000_Agent" / "skills", "local-only")
        (project / ".claude" / "skills" / "no-skill-md").mkdir()
        warn, allowed = mod.skill_duplicates(project, self.sync, set())
        self.assertEqual(warn, [".claude/skills/alpha", ".agents/skills/beta"])
        self.assertEqual(allowed, [])
        warn, allowed = mod.skill_duplicates(project, self.sync, {"alpha"})
        self.assertEqual(warn, [".agents/skills/beta"])
        self.assertEqual(allowed, [".claude/skills/alpha"])

    def test_project_dir_that_is_the_global_folder_is_ignored(self):
        _skill(self.sync / "skills", "alpha")
        project = self.tmp / "proj"
        (project / ".claude").mkdir(parents=True)
        (project / ".claude" / "skills").symlink_to(self.sync / "skills")
        self.assertEqual(mod.skill_duplicates(project, self.sync, set()), ([], []))

    def test_no_project_root(self):
        self.assertEqual(mod.skill_duplicates(None, self.sync, set()), ([], []))


class AntigravityMcpTests(Base):
    def setUp(self):
        super().setUp()
        self.old_home = mod.HOME
        mod.HOME = self.tmp / "home"
        (mod.HOME / ".gemini" / "config").mkdir(parents=True)
        (mod.HOME / ".gemini" / "antigravity").mkdir(parents=True)

    def tearDown(self):
        mod.HOME = self.old_home
        super().tearDown()

    def _write(self, sub: str, servers: dict) -> None:
        (mod.HOME / ".gemini" / sub / "mcp_config.json").write_text(json.dumps({"mcpServers": servers}),
                                                                   encoding="utf-8")

    def test_only_one_file_is_none(self):
        self._write("config", {"a": {}})
        self.assertEqual(mod.antigravity_mcp_mismatch(), "none")

    def test_same_content(self):
        self._write("config", {"a": {"command": "x"}})
        self._write("antigravity", {"a": {"command": "x"}})
        self.assertEqual(mod.antigravity_mcp_mismatch(), "same")

    def test_different_servers_reported_by_name(self):
        self._write("config", {"a": {}, "b": {}})
        self._write("antigravity", {"a": {}, "c": {}})
        self.assertEqual(mod.antigravity_mcp_mismatch(),
                         "differs only_in_antigravity_dir=c only_in_config_dir=b")

    def test_same_servers_different_settings(self):
        self._write("config", {"a": {"command": "x"}})
        self._write("antigravity", {"a": {"command": "y"}})
        self.assertEqual(mod.antigravity_mcp_mismatch(), "differs same_servers_different_settings")


class DriveConflictTests(Base):
    def test_conflict_copies_listed_and_lookalikes_ignored(self):
        k = self.sync / "knowledge"
        k.mkdir()
        for name in ("notes.md", "notes 2.md", "plan.md", "plan (1).md", "Part 2.md",
                     "report (conflicted copy).md", "chapter 3.md"):
            (k / name).write_text("x", encoding="utf-8")
        (self.sync / "skills" / "demo").mkdir()
        (self.sync / "skills" / "demo 2").mkdir()
        (self.sync / "backups").mkdir()
        (self.sync / "backups" / "a.md").write_text("x", encoding="utf-8")
        (self.sync / "backups" / "a 2.md").write_text("x", encoding="utf-8")
        found = mod.drive_conflicts(self.sync)
        self.assertEqual(sorted(found), sorted(["knowledge/notes 2.md", "knowledge/plan (1).md",
                                                "knowledge/report (conflicted copy).md", "skills/demo 2"]))

    def test_scan_is_read_only(self):
        (self.sync / "a.md").write_text("x", encoding="utf-8")
        (self.sync / "a 2.md").write_text("y", encoding="utf-8")
        mod.drive_conflicts(self.sync)
        self.assertTrue((self.sync / "a 2.md").is_file())


class OverrideWalkTests(Base):
    """C21: the upward search must stop at HOME even when HOME is a symlink."""

    def setUp(self):
        super().setUp()
        self.old_home = mod.HOME
        real = self.tmp / "realhome"
        real.mkdir()
        link = self.tmp / "linkhome"
        link.symlink_to(real)
        mod.HOME = link
        (link / "proj").mkdir()
        (self.tmp / "AGENTS.override.md").write_text("above home\n", encoding="utf-8")

    def tearDown(self):
        mod.HOME = self.old_home
        super().tearDown()

    def test_file_above_symlinked_home_is_not_reported(self):
        found = [f for f in mod.override_files(mod.HOME / "proj") if not f.startswith("CODEX_HOME/")]
        self.assertEqual(found, [])

    def test_file_inside_home_is_reported(self):
        (mod.HOME / "AGENTS.override.md").write_text("x\n", encoding="utf-8")
        found = [f for f in mod.override_files(mod.HOME / "proj") if not f.startswith("CODEX_HOME/")]
        self.assertEqual(found, ["realhome/AGENTS.override.md"])


class StrictExitCodeTests(Base):
    """C20: --strict turns a failed required item into exit code 1; without it the exit is 0."""

    def setUp(self):
        super().setUp()
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.project = self.tmp / "proj"
        (self.project / ".git").mkdir(parents=True)
        assets = self.sync / "skills" / "cross-device-sync" / "assets"
        assets.mkdir(parents=True)
        (assets / "agent-mcp-parity.json").write_text(
            json.dumps({"required_everywhere": ["needed"], "duplicate_codex_plugins": {}}), encoding="utf-8")

    def _run(self, *extra: str) -> subprocess.CompletedProcess:
        env = {k: v for k, v in os.environ.items() if k != "CODEX_HOME"}
        env["HOME"] = str(self.home)
        return subprocess.run([sys.executable, str(SCRIPT), "--sync-root", str(self.sync),
                               "--project-root", str(self.project), *extra],
                              env=env, capture_output=True, text=True, timeout=60)

    def _configure_all_agents(self) -> None:
        (self.home / ".claude.json").write_text(json.dumps({"mcpServers": {"needed": {}}}), encoding="utf-8")
        (self.home / ".codex").mkdir()
        (self.home / ".codex" / "config.toml").write_text("[mcp_servers.needed]\ncommand = \"x\"\n",
                                                          encoding="utf-8")
        (self.home / ".gemini" / "config").mkdir(parents=True)
        (self.home / ".gemini" / "config" / "mcp_config.json").write_text(
            json.dumps({"mcpServers": {"needed": {}}}), encoding="utf-8")

    def test_missing_required_mcp_fails_only_with_strict(self):
        plain = self._run()
        self.assertEqual(plain.returncode, 0, plain.stdout + plain.stderr)
        self.assertIn("required_missing=claude:config-unreadable", plain.stdout)
        strict = self._run("--strict")
        self.assertEqual(strict.returncode, 1, strict.stdout + strict.stderr)

    @unittest.skipIf(mod.tomllib is None, "tomllib needs Python 3.11+")
    def test_all_required_present_passes_strict(self):
        self._configure_all_agents()
        res = self._run("--strict")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("MCP_PARITY required_missing=none", res.stdout)

    def test_missing_master_fails_with_strict(self):
        (self.sync / "skills" / "cross-device-sync" / "assets" / "agent-mcp-parity.json").unlink()
        self.assertEqual(self._run().returncode, 0)
        res = self._run("--strict")
        self.assertEqual(res.returncode, 1)
        self.assertIn("MCP_PARITY=master-missing", res.stdout)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_TESTS_TEST_AUDIT_AGENT_PARITY_PY_657357290C

# cross-device-sync/tests/test_session_sync_checkpoint.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/cross-device-sync/tests/test_session_sync_checkpoint.py")"
cat > "{{SYNC_ROOT}}/skills/cross-device-sync/tests/test_session_sync_checkpoint.py" <<'AGENT_LAZYPACK_CROSS_DEVICE_SYNC_TESTS_TEST_SESSION_SYNC_CHECKPOINT_PY_EF348E5A46'
"""Tests for scripts/session-sync-checkpoint.sh error paths.

Every run uses a throwaway sync root, a throwaway HOME and a stub `chezmoi` on PATH, so the
real home folder and the real chezmoi source are never touched. Helper scripts that the
checkpoint calls from <sync-root>/skills/cross-device-sync/scripts/ are replaced by stubs that
misbehave on purpose.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "session-sync-checkpoint.sh"

CHEZMOI_STUB = """#!/bin/sh
# Test stub: `status` is clean, `update` fails when CHEZMOI_STUB_UPDATE_FAIL=1.
for a in "$@"; do
  if [ "$a" = update ] && [ "${CHEZMOI_STUB_UPDATE_FAIL:-0}" = 1 ]; then
    echo "stub: update failed" >&2
    exit 7
  fi
done
exit 0
"""


class CheckpointBase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.sync = self.tmp / "sync"
        self.helpers = self.sync / "skills" / "cross-device-sync" / "scripts"
        self.helpers.mkdir(parents=True)
        (self.sync / "core-rules.md").write_text("x\n", encoding="utf-8")
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        (self.bin / "chezmoi").write_text(CHEZMOI_STUB, encoding="utf-8")
        (self.bin / "chezmoi").chmod(0o755)
        (self.bin / "python3").symlink_to(sys.executable)
        self.stub("audit-agent-parity.py", 'print("MCP_PARITY stub")\n')

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def stub(self, name: str, body: str) -> None:
        (self.helpers / name).write_text(body, encoding="utf-8")

    def run_checkpoint(self, *args: str, extra_env: dict | None = None) -> subprocess.CompletedProcess:
        env = {"HOME": str(self.home), "PATH": f"{self.bin}:/usr/bin:/bin", "LANG": "C.UTF-8"}
        env.update(extra_env or {})
        return subprocess.run(["bash", str(SCRIPT), "--sync-root", str(self.sync), *args],
                              cwd=self.tmp, env=env, capture_output=True, text=True, timeout=120)


class SummaryMissingTests(CheckpointBase):
    """C2: a helper that prints no summary line must not end the checkpoint silently."""

    def test_prune_without_summary_reports_no_summary_and_keeps_going(self):
        self.stub("prune-session-artifacts.py", 'print("first line")\nprint("prune exploded")\nraise SystemExit(3)\n')
        self.stub("scan-unarchived-artifacts.py", 'print("UNARCHIVED=0")\n')
        self.stub("apply-agent-guardrails.py", 'print("GUARDRAILS_RESULT=ok")\n')
        res = self.run_checkpoint("--phase", "shutdown")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("PRUNE=no-summary", res.stdout)
        self.assertIn("prune exploded", res.stdout)
        self.assertIn("UNARCHIVED=0", res.stdout)

    def test_scan_without_summary_reports_no_summary(self):
        self.stub("prune-session-artifacts.py", 'print("PRUNED=0 PENDING=0")\n')
        self.stub("scan-unarchived-artifacts.py", 'print("Traceback: scan broke")\nraise SystemExit(1)\n')
        self.stub("apply-agent-guardrails.py", 'print("GUARDRAILS_RESULT=ok")\n')
        res = self.run_checkpoint("--phase", "shutdown")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("PRUNE PRUNED=0 PENDING=0", res.stdout)
        self.assertIn("UNARCHIVED=no-summary", res.stdout)
        self.assertIn("scan broke", res.stdout)


class GuardrailsErrorTests(CheckpointBase):
    """C3: a guardrails run that never reaches GUARDRAILS_RESULT= is reported as an error."""

    def setUp(self):
        super().setUp()
        self.stub("prune-session-artifacts.py", 'print("PRUNED=0 PENDING=0")\n')
        self.stub("scan-unarchived-artifacts.py", 'print("UNARCHIVED=0")\n')

    def test_error_output_is_shown_instead_of_empty_line(self):
        self.stub("apply-agent-guardrails.py", 'print("ERROR master not found: x")\nraise SystemExit(1)\n')
        res = self.run_checkpoint("--phase", "shutdown")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("GUARDRAILS=error", res.stdout)
        self.assertIn("ERROR master not found", res.stdout)
        self.assertNotIn("GUARDRAILS \n", res.stdout)

    def test_normal_result_still_summarised(self):
        self.stub("apply-agent-guardrails.py",
                  'print("CLAUDE drift: none")\nprint("CODEX block: match")\nprint("GUARDRAILS_RESULT=ok")\n')
        res = self.run_checkpoint("--phase", "shutdown")
        self.assertIn("GUARDRAILS CLAUDE drift: none CODEX block: match GUARDRAILS_RESULT=ok\n", res.stdout)

    def test_startup_skip_path_uses_the_same_check(self):
        self.stub("apply-agent-guardrails.py", 'print("ERROR boom")\nraise SystemExit(1)\n')
        res = self.run_checkpoint("--phase", "startup", "--update", "--source", str(self.tmp / "no-source"))
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("CHEZMOI_UPDATE=skipped:no-git-source", res.stdout)
        self.assertIn("GUARDRAILS=error", res.stdout)
        self.assertIn("ERROR boom", res.stdout)


class UpdateFailureTests(CheckpointBase):
    """C22: a failing chezmoi update must still say where the entrypoint backup is."""

    def _source_repo(self) -> Path:
        src = self.tmp / "source"
        src.mkdir()
        git = ["git", "-C", str(src), "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        env = {"HOME": str(self.home), "PATH": "/usr/bin:/bin"}
        subprocess.run(["git", "init", "-q", str(src)], check=True, env=env)
        (src / "dot_x").write_text("x\n", encoding="utf-8")
        subprocess.run(git + ["add", "dot_x"], check=True, env=env)
        subprocess.run(git + ["commit", "-q", "-m", "init"], check=True, env=env)
        subprocess.run(git + ["remote", "add", "origin", str(self.tmp / "nowhere.git")], check=True, env=env)
        return src

    def test_update_failure_prints_backup_and_restore_hint(self):
        src = self._source_repo()
        (self.home / ".zshenv").write_text("# fake\n", encoding="utf-8")
        res = self.run_checkpoint("--phase", "startup", "--update", "--source", str(src),
                                  "--backup-root", str(self.tmp / "backups"),
                                  extra_env={"CHEZMOI_STUB_UPDATE_FAIL": "1"})
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("CHEZMOI_UPDATE=failed", res.stdout)
        self.assertIn("BACKUP=" + str(self.tmp / "backups"), res.stdout + res.stderr)
        self.assertIn("RESTORE", res.stdout + res.stderr)
        backups = list((self.tmp / "backups").glob("agent-sync-backup-*/session-startup/.zshenv"))
        self.assertEqual(len(backups), 1)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CROSS_DEVICE_SYNC_TESTS_TEST_SESSION_SYNC_CHECKPOINT_PY_EF348E5A46

test -f "{{SYNC_ROOT}}/skills/cross-device-sync/SKILL.md" && echo "cross-device-sync installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
