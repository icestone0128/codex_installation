# 58-Weekly Update Check Skill 安裝

> 2026-10-17 建立。作者原本只放在自己 repo 的每週更新腳本，改寫成可設定的可攜版本 `weekly-update-check`：
> 通用引擎進全域 skill，每台機器不同的部分（自己的安裝器、要重啟的服務、要檢查的連線、npm 放行清單）全部放在設定檔。

## 這個 Item 解決什麼

本機的 CLI、runtime 與 App 越裝越多，手動一個一個更新很容易漏，大版本更新又可能悄悄改掉預設行為。

本 Item 安裝 `weekly-update-check`：一支腳本把 Homebrew formula 與 cask、npm 全域套件、uv 工具與 Python 都更新到最新，再跑你在設定檔裡定義的安裝器、重啟與檢查，最後產生一份報告。所有更新都直接安裝（包括大版本），報告列出變了什麼，讓 Agent 事後讀升級說明、找不相容變更。

## 這個 Item 不解決什麼

| 需求 | 用哪個 |
| :-- | :-- |
| 只更新某一個工具 | 該工具的官方更新方式 |
| 需要 `sudo` 的系統更新 | 使用者自己處理；本 skill 從不用 `sudo` |
| Windows 的套件更新 | 尚未支援；Linux 上 Homebrew formula、npm、uv 可用，cask 與關閉 App 會自動略過 |

## 前置條件

- macOS 加 Homebrew；要更新的套件管理器（npm、uv）已經裝好。
- Python 3（解析 Homebrew 與 npm 的 JSON 輸出）。
- 已完成 README 設定表，知道 `{{SYNC_ROOT}}` 位置。

## 安裝方式

複製文末「內建 Skill 完整安裝內容」的整段腳本執行。package 只寫入共用主版本，Item 16 與 chezmoi 負責三個 Agent 的原生入口。

## 安裝後的第一次試跑

1. 建立自己的設定檔（已存在就不覆蓋），預設在 `~/.config/agent-tools/weekly-update.conf`：

   ```bash
   bash "{{SYNC_ROOT}}/skills/weekly-update-check/scripts/weekly_update_check.sh" --init-config
   ```

2. 依設定檔裡的註解修改：npm 被擋的安裝腳本要列進 `NPM_ALLOW_SCRIPTS`；自己的安裝器、要重啟的服務、要檢查的項目各自用「標籤｜指令」加進 `EXTRA_INSTALLERS`、`RESTART_COMMANDS`、`CHECKS`（標籤前加 `warn:` 只警告不算失敗）；brew、npm、uv 管不到、只想看有沒有新版而不自動升級的工具，用「標籤｜指令」加進 `STATUS_COMMANDS`（PyPI 套件可用內建的 `pypi_status PYTHON 套件名`）。設定檔會被 bash `source`，只放自己寫的內容。
3. 確認設定讀對了，再跑一次只看不改的：

   ```bash
   bash "{{SYNC_ROOT}}/skills/weekly-update-check/scripts/weekly_update_check.sh" --print-config
   bash "{{SYNC_ROOT}}/skills/weekly-update-check/scripts/weekly_update_check.sh" --dry-run
   ```

4. 報告各區都合理後，用 `--apply` 正式安裝。
5. 要每週自動跑，照 skill 的 `references/scheduling.md`：Claude 用桌面版排程任務、Codex 用 App 排程任務，或用 launchd 範本讓 macOS 自己跑、Agent 事後讀報告。三種擇一。

## 驗證

- `--print-config` 顯示的設定與你的意圖一致。
- `--dry-run` 的報告有 Homebrew、npm、uv、自訂安裝器、驗證、版本各區（有設 `STATUS_COMMANDS` 時另有「其他工具的版本（只回報）」區），結束碼 0。
- `--apply` 後報告列出每個升級項目；失敗與警告都有原因；沒有任何 App 被強制結束。
- 結束碼：0 全部成功、1 至少一步失敗、2 參數或設定檔有問題。

## 踩坑修正

- **npm 12 起預設封鎖安裝腳本**：沒列進 `NPM_ALLOW_SCRIPTS` 的套件會裝不完整，報告會寫「安裝腳本仍被擋」；確認套件可信後再加。
- **Homebrew 換預設 Python 小版本時**，`python3` 可能退回 macOS 內建的 3.9，用到 `tomllib` 或 PyYAML 的腳本會壞；檢查只回報、不自動修。
- **App 關不掉就跳過**該 cask 並記成失敗，下次再跑；不要改成強制結束。
- **報告放在本機可重生資料夾**（預設 `~/.local/share/agent-tools/weekly-update-check/`），不要放進專案、Git 或雲端同步資料夾。
- **只用一種排程**；同時設兩種會撞到報告資料夾裡的 `.lock`。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`weekly-update-check`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- weekly-update-check ----
mkdir -p "{{SYNC_ROOT}}/skills/weekly-update-check"
# weekly-update-check/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/weekly-update-check/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/weekly-update-check/SKILL.md" <<'AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_SKILL_MD_0E95F5A366'
---
name: weekly-update-check
description: "觸發：每週更新、更新所有工具、檢查 CLI 或 App 有沒有新版、設定每週自動更新。先 dry-run 再安裝。"
metadata:
  short-description: 每週更新 Homebrew、npm、uv 與自訂工具並驗證回報
  version: "0.2.1"
  last-updated: "2026-12-16"
---

# 每週更新檢查（weekly-update-check）

一支腳本把本機的 CLI、runtime 與 App 更新到最新，再跑你自己定義的安裝器和檢查，最後產生一份報告。通用的部分在 `scripts/weekly_update_check.sh`；每台機器不同的部分（自己的安裝器、要重啟的服務、要檢查的連線、npm 放行清單）全部放在設定檔，腳本本身可以公開。

適用 macOS 加 Homebrew。Linux 上 Homebrew formula、npm 與 uv 的部分照樣能跑，cask 與關閉 App 的步驟會自動略過。

## 何時使用

- 「跑每週更新」「把工具都更新一下」「看看哪些 CLI 有新版」。
- 想把每週自動更新排進 Agent 的排程，或換了新電腦要重設。
- 每週更新的報告有失敗或警告，要判斷原因。

## 何時不要用

- 只想更新某一個工具：直接用那個工具的官方更新方式。
- 需要 `sudo` 的系統更新（macOS 系統更新、驅動程式）：本 skill 從不使用 `sudo`，請使用者自己處理。
- 正在做重要工作、不能讓 App 被關閉重開的時段：改天再跑，或設定 `QUIT_AND_REOPEN_APPS=0`。

## 會更新什麼

| 範圍 | 怎麼做 | 設定開關 |
| :-- | :-- | :-- |
| Homebrew formula | `brew upgrade --formula` | `UPDATE_BREW` |
| Homebrew cask | 先用可續傳的 curl 下載並比對官方 SHA-256，再 `brew upgrade --cask`；預設連自動更新的 cask 也升 | `UPDATE_BREW_CASKS`、`CASK_GREEDY`、`PREFETCH_CASKS` |
| 執行中的 App | 升級對應 cask 前用 AppleScript 正常關閉、升級後開回來；超過時間關不掉就跳過，絕不強制結束 | `QUIT_AND_REOPEN_APPS`、`APP_QUIT_TIMEOUT` |
| npm 全域套件 | 逐一 `npm install -g <pkg>@latest`；npm 12 起被擋的安裝腳本要列進放行清單 | `UPDATE_NPM`、`NPM_ALLOW_SCRIPTS` |
| uv | `uv tool upgrade --all`，再升級每個已安裝的 Python 小版本 | `UPDATE_UV`、`UPDATE_UV_PYTHON` |
| 你自己的東西 | 設定檔裡的安裝器、重啟指令與檢查 | `EXTRA_INSTALLERS`、`RESTART_COMMANDS`、`CHECKS` |
| 只看版本、不更新的工具 | brew、npm、uv 管不到的工具（例如另一個 venv 裡的 Python 套件），列出已裝版本與最新版，從不安裝；PyPI 套件用內建的 `pypi_status PYTHON 套件名` | `STATUS_COMMANDS` |

所有更新都直接安裝，包括大版本；報告會列出變了什麼，方便事後讀升級說明。

## 第一次設定

1. 建立設定檔（已存在就不覆蓋）：

   ```bash
   bash scripts/weekly_update_check.sh --init-config
   ```

   預設路徑是 `~/.config/agent-tools/weekly-update.conf`，也可以用 `WEEKLY_UPDATE_CONFIG` 或 `--config` 指定。
2. 依 `assets/weekly-update.example.conf` 裡的說明修改。設定檔會被 bash `source`，只放自己寫的內容。自己的安裝器要選「每次都抓最新版」的那種。
3. 檢查設定有沒有讀對：`bash scripts/weekly_update_check.sh --print-config`。
4. 先跑一次不安裝的：`bash scripts/weekly_update_check.sh --dry-run`，確認報告各區都合理。`--dry-run` 不安裝、不升級、不重啟 App，但不是完全唯讀：有啟用 Homebrew 時會先跑 `brew update`（更新 Homebrew 本身與 tap 資料），設定檔的 `CHECKS` 也會全部執行，`CHECK_CLAUDE_MCP=1` 時還會跑 `claude mcp list`（會啟動各 MCP 做連線檢查）。檢查項目會呼叫外部服務時（例如做一次雲端 TTS 合成），dry-run 一樣會呼叫；設定 `CHECKS` 時要把這點講清楚，機密內容不要放進檢查。`STATUS_COMMANDS` 只查版本（例如問 PyPI 最新版），兩種模式和 `--quick` 都會跑。
5. 再正式安裝：`--apply`。
6. 要每週自動跑，照 `references/scheduling.md` 設定排程。

## 每週跑一次的順序

先把下面的項目列成清單，做完一項勾一項；跳過的留在清單上寫原因，回報時逐項交代。三個 Agent 各用什麼列清單，見 `../codex-skill-creator/SKILL.md`〈Design Quality Rules〉的 Checklist first。

- 執行前：`--print-config` 看設定、`--dry-run` 看這次會動什麼（〈第一次設定〉第 3、4 步；排程已經設好、設定檔沒改過時可以略過）。
- 執行：`--apply`，記下結束碼與報告路徑。
- 讀報告：下一節「Agent 讀完報告後要做的事」第 1～5 項，每項各列一行。
- 碰到〈停止條件〉的情況：停在那一項，其餘標「未做」。

## 跑完之後怎麼讀報告

腳本最後一行印出報告路徑，結束碼 0 代表全部成功、1 代表至少一步失敗（或另一次執行還佔著鎖）、2 代表參數或設定檔有問題；設定檔有語法錯誤時會指出行號並且什麼都不執行，免得錯誤之後的安裝器與檢查被默默跳過。報告旁邊有各步驟的 log（`.brew.log`、`.npm.log`、`.uv.log`、`.installers.log`、`.checks.log`），出錯時才需要細看。

Agent 讀完報告後要做的事：

1. 列出這次實際升級了什麼，分成 Homebrew、npm、uv／Python、自訂安裝器四區，寫出版本由多少變成多少。
2. 針對**跨大版本**的更新，到上游的 CHANGELOG 或 release notes 找不相容變更（最低 Node／Python 需求、指令或參數改名、預設路徑或行為改變、安全修補），判斷會不會影響本機設定或文件。
3. 失敗與警告逐條說明原因與建議；npm 報告「安裝腳本仍被擋」時，確認套件可信後才建議加進 `NPM_ALLOW_SCRIPTS`。
4. 「其他工具的版本（只回報）」區：✅ 已是最新、🆕 有新版（不算警告）、⚠️ 查不到版本（算警告）。🆕 照設定檔標籤寫的方式處理；標籤寫「只回報」的工具列給使用者決定，不要自己升級，這類工具通常是刻意釘版，或改版會改變輸出（例如轉錄引擎）。
5. 需要改文件、skill 或設定時只列待辦，不自動改。

## 停止條件

- 腳本要求 `sudo`、密碼或互動確認：停下來請使用者自己處理，不要想辦法繞過。
- 同一時間已有另一次執行（報告資料夾裡有 `.lock`，腳本回 1 並說明）：不要刪鎖硬跑。先看最新的報告與 `ps` 確認上一次是否還在進行；確定沒有在跑（例如當機或重開機後留下的）才請使用者自己移除那個空資料夾。
- `python3` 變成系統內建版或缺少模組：只回報，不自動修，請使用者決定。
- 升級後某個關鍵服務起不來：回報為阻塞問題，不要自行降版。

## 驗收標準

- 在本 skill 根目錄以 `python3 -m unittest discover -s scripts/tests` 執行報告回歸；只使用合成設定與暫存檔，不更新工具或重啟 App。涵蓋成功、警告、失敗、Python 版本訊息、dry-run／apply 的計數及退出碼，以及只回報版本區與 `pypi_status` 的版本比對（用假的 curl 與 dist-info，不連網）。中文標點緊接 shell 變數時，使用 `${name}` 明確界定名稱。
- `--print-config` 顯示的設定與使用者的意圖一致。
- `--dry-run` 不安裝、不升級、不重啟任何東西，報告各區都有內容或明確寫「已是最新」。它仍會跑 `brew update`、全部 `CHECKS` 與 `claude mcp list` 連線檢查（各自要設定檔有開才跑，見步驟 4），驗收時不要把這些副作用當成異常；只想看落後清單時加 `--quick`，三者都略過（只能搭配 `--dry-run`；`STATUS_COMMANDS` 照跑）。
- `--apply` 的報告列出每個升級項目、每個失敗與警告都有原因；結束碼與報告最後一行的失敗數一致。
- 沒有強制結束任何 App，沒有使用 `sudo`，報告與 log 都留在本機的報告資料夾，不進專案、Git 或同步資料夾。

## 三 Agent 執行

- 共用步驟：同一支腳本、同一份設定檔、同一個報告資料夾；三個 Agent 讀到的是同一份報告。
- Codex adapter：在終端機執行腳本；要排程時用 ChatGPT 桌面 App 裡的 Codex 的排程任務，見 `references/scheduling.md`。沙盒需要能寫入 Homebrew、npm 全域與報告資料夾，否則改請使用者在終端機跑。
- Claude adapter：用 Bash 執行；排程用 Claude 桌面版的排程任務，並在 `~/.claude/settings.json` 只放行這一支腳本的路徑。
- AntiGravity adapter：在終端機執行腳本並讀報告；沒有可用的排程時，用 launchd 範本讓 macOS 自己每週跑，AntiGravity 只負責事後讀報告。
- Fallback：任何 Agent 都不能跑時，使用者可以在終端機自己執行同一支腳本，再請 Agent 讀報告。
- 驗證：三種方式產生的報告格式一致，結束碼意義相同。
AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_SKILL_MD_0E95F5A366

# weekly-update-check/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/weekly-update-check/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/weekly-update-check/agents/openai.yaml" <<'AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "每週更新檢查"
  short_description: "更新 Homebrew、npm、uv 與自訂工具，驗證後產生報告"
  default_prompt: "Use $weekly-update-check to run a dry-run of this week's updates and summarize what would change."
AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_AGENTS_OPENAI_YAML_DEB9755D27

# weekly-update-check/assets/weekly-update.example.conf
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/weekly-update-check/assets/weekly-update.example.conf")"
cat > "{{SYNC_ROOT}}/skills/weekly-update-check/assets/weekly-update.example.conf" <<'AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_ASSETS_WEEKLY_UPDATE_EXAMPLE_CONF_74C2D24914'
# weekly-update-check config. This file is sourced by bash, so keep only your own content here.
# Copy it with: weekly_update_check.sh --init-config   (default path ~/.config/agent-tools/weekly-update.conf)
# CONFIG_DIR is set to this file's folder before it is sourced, so relative paths can use it.

# Where reports and step logs go (local, rebuildable data; not for Git or a synced drive).
# REPORT_DIR="$HOME/.local/share/agent-tools/weekly-update-check"

# Extra folders to put in front of PATH, colon-separated (for example your own tool bins).
EXTRA_PATH="$HOME/.local/bin"

# Homebrew. CASK_GREEDY=1 also upgrades casks that update themselves.
UPDATE_BREW=1
UPDATE_BREW_CASKS=1
CASK_GREEDY=1
PREFETCH_CASKS=1          # resumable download + SHA-256 check before brew upgrade
QUIT_AND_REOPEN_APPS=1    # quit a running app normally before its cask upgrade, reopen after
APP_QUIT_TIMEOUT=40       # seconds; an app that will not quit is skipped, never force-killed

# npm global packages. npm 12 blocks install scripts unless the package is listed here.
# Add a name only after the report shows it blocked and you trust it.
UPDATE_NPM=1
NPM_ALLOW_SCRIPTS=""      # for example "netlify-cli,esbuild,sharp"

# uv tools and every installed uv-managed Python minor series.
UPDATE_UV=1
UPDATE_UV_PYTHON=1

# Your own installers, run only with --apply. Each entry is "label|command".
# Use installers that always fetch the newest release.
EXTRA_INSTALLERS=(
  # "My tool|bash \"$CONFIG_DIR/install_my_tool.sh\""
)

# Restarts after updating (only with --apply), "label|command".
RESTART_COMMANDS=(
  # "My LaunchAgent|launchctl kickstart -k \"gui/$UID/com.example.my-agent\" && wait_for_port 8000 60"
)

# Checks run in both modes, "label|command"; prefix the label with warn: to report without failing.
# Helpers available: port_listening PORT, wait_for_port PORT SECONDS.
CHECKS=(
  # "Local MCP is listening on 8000|port_listening 8000"
  # "warn:Optional tool still works|my-tool --version"
)

# Versions to report without upgrading, run in both modes (with --quick too), "label|command".
# For tools that brew, npm and uv do not manage. The command prints one line; exit 0 = current,
# 1 = a newer release exists (listed, not counted), anything else = could not check (a warning).
# Helper available: pypi_status PYTHON PACKAGE compares the package installed for that
# interpreter with the newest PyPI release.
STATUS_COMMANDS=(
  # "yt-dlp|pypi_status python3 yt-dlp"
)

# python3 sanity check: fail when python3 is macOS's built-in one, older than PYTHON_MIN,
# or missing a module. Set PYTHON_MIN="" to turn it off.
PYTHON_MIN="3.12"
PYTHON_MODULES="yaml tomllib"

# Count connected and failing MCP servers with `claude mcp list` when Claude Code is installed.
CHECK_CLAUDE_MCP=1

# Commands whose --version goes into the report.
VERSION_COMMANDS="brew git node npm python3 uv gh chezmoi codex claude"
AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_ASSETS_WEEKLY_UPDATE_EXAMPLE_CONF_74C2D24914

# weekly-update-check/assets/weekly-update.launchd.plist.template
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/weekly-update-check/assets/weekly-update.launchd.plist.template")"
cat > "{{SYNC_ROOT}}/skills/weekly-update-check/assets/weekly-update.launchd.plist.template" <<'AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_ASSETS_WEEKLY_UPDATE_LAUNCHD_PLIST_TEMPLATE_FDB38A2EA9'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<!-- Fallback scheduler for macOS: runs the update every Sunday at 04:30 without an agent.
     Pick a slot no other scheduled job uses: this run restarts shared services and may close apps.
     To move it, edit Hour and Minute under StartCalendarInterval.
     Replace {{SKILL_DIR}} and {{HOME}}, save as ~/Library/LaunchAgents/local.weekly-update-check.plist,
     then: launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/local.weekly-update-check.plist -->
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>local.weekly-update-check</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/bash</string>
    <string>{{SKILL_DIR}}/scripts/weekly_update_check.sh</string>
    <string>--apply</string>
  </array>
  <key>StartCalendarInterval</key>
  <dict>
    <key>Weekday</key><integer>0</integer>
    <key>Hour</key><integer>4</integer>
    <key>Minute</key><integer>30</integer>
  </dict>
  <key>StandardOutPath</key>
  <string>{{HOME}}/.local/share/agent-tools/weekly-update-check/launchd.out.log</string>
  <key>StandardErrorPath</key>
  <string>{{HOME}}/.local/share/agent-tools/weekly-update-check/launchd.err.log</string>
</dict>
</plist>
AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_ASSETS_WEEKLY_UPDATE_LAUNCHD_PLIST_TEMPLATE_FDB38A2EA9

# weekly-update-check/references/scheduling.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/weekly-update-check/references/scheduling.md")"
cat > "{{SYNC_ROOT}}/skills/weekly-update-check/references/scheduling.md" <<'AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_REFERENCES_SCHEDULING_MD_D5270E7B0E'
# 排程：讓每週更新自動跑

建議時間是每週一次、使用者通常不在電腦前的時段（例如週日清晨）。電腦要開著而且沒有睡眠。下面三種方式擇一，不要同時設，否則會撞到報告資料夾裡的 `.lock`。

## Claude adapter：Claude 桌面版排程任務

1. 在 Claude 桌面版建立一個每週的排程任務，提示詞重點：
   - 執行 `bash "<skill 或你的轉接腳本路徑>" --apply`，用背景執行並定期回報進度，因為下載可能很久。
   - 讀報告全文；出錯時再讀旁邊的 `.brew.log`、`.npm.log`、`.uv.log`、`.installers.log`、`.checks.log`。
   - 依 SKILL.md〈跑完之後怎麼讀報告〉整理成回報，跨大版本要查上游的不相容變更。
   - 不用 `sudo`，不強制結束 App；只更新工具時沒有 repo 變更，不用 commit。同一輪有改到 repo 檔案（例如接著整合工具附帶的 skill）時，照 commit 前檢查（secret、repo 可見性、分支、只 add 本輪檔案、50 MB）全部通過才 commit 並推送；其他要改的文件或 skill 列待辦。
2. 在 `~/.claude/settings.json` 的 `permissions.allow` 只放行這一支腳本，例如 `Bash(bash "<腳本完整路徑>":*)`，不要放行整個 `brew`、`npm`。設定變更要重開 App 才生效。
3. 用「立即執行」跑一次，確認任務真的能啟動腳本並讀到報告。

## Codex adapter：ChatGPT 桌面 App 裡的 Codex 排程任務

1. 在 ChatGPT 桌面 App 裡的 Codex 建立每週的排程任務，提示詞同上。
2. 確認排程執行時的權限設定能寫入 Homebrew、npm 全域安裝位置與報告資料夾；權限不夠時，改用 launchd 讓系統跑腳本，Codex 只負責事後讀報告。
3. 手動觸發一次確認。

## AntiGravity adapter 與通用備援：macOS launchd

沒有 Agent 排程、或 Agent 的權限不夠寫入套件管理器時，讓 macOS 自己跑腳本：

1. 複製 `assets/weekly-update.launchd.plist.template`，把 `{{SKILL_DIR}}` 換成本 skill 的實際路徑、`{{HOME}}` 換成家目錄，存成 `~/Library/LaunchAgents/local.weekly-update-check.plist`。要用自己的設定檔時，在 `ProgramArguments` 加上 `--config` 與路徑。範本預設每週日 04:30；要換時段就改 `StartCalendarInterval` 的 `Hour` 與 `Minute`，挑一個沒有其他排程在跑的時間，因為這支腳本會重啟共用服務。
2. 載入：`launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/local.weekly-update-check.plist`。
3. 立刻試跑一次：`launchctl kickstart -k gui/$(id -u)/local.weekly-update-check`，再看報告資料夾有沒有新報告。
4. 之後請任一 Agent（包括 AntiGravity）讀最新的報告並整理回報。

這一步會在使用者的系統留下常駐設定，執行前先取得同意；要移除時用 `launchctl bootout gui/$(id -u)/local.weekly-update-check` 再把 plist 移到垃圾桶。

## 驗證

- 排程跑完後，報告資料夾裡有新的 `*-apply.md`，最後一行寫著失敗與警告數。
- 沒有殘留的 `.lock`（腳本結束時會自動移除）。如果排程回報「Another run holds …/.lock」，代表上一次還在跑或曾異常中斷：不要自動刪鎖，回報給使用者。
- 結束碼 2 代表參數或設定檔有問題（包括語法錯誤），這時什麼都沒執行，要當成阻塞問題回報。
- 回報內容符合 SKILL.md 的四區格式。
AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_REFERENCES_SCHEDULING_MD_D5270E7B0E

# weekly-update-check/scripts/weekly_update_check.sh
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/weekly-update-check/scripts/weekly_update_check.sh")"
cat > "{{SYNC_ROOT}}/skills/weekly-update-check/scripts/weekly_update_check.sh" <<'AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_SCRIPTS_WEEKLY_UPDATE_CHECK_SH_35426F08C8'
#!/usr/bin/env bash
# Weekly update check for locally installed CLIs, runtimes and apps (macOS + Homebrew).
#
# Updates every outdated Homebrew formula and cask (auto-updating casks included when
# CASK_GREEDY=1), every global npm package and every uv tool and uv-managed Python,
# then runs your own installers, restarts and checks from the config file. Every update
# is applied, major versions included; the report lists what changed so a person or an
# agent can read the release notes afterwards. Tools that none of these manage can still
# report their installed and newest version (STATUS_COMMANDS) without being upgraded.
#
# Slow downloads: outdated cask archives are pre-fetched with a resumable curl and
# verified against Homebrew's published SHA-256 before `brew upgrade` runs.
# Running GUI apps that belong to an outdated cask are quit normally (AppleScript, never
# a force kill) and reopened afterwards; an app that will not quit is skipped.
#
# Usage:
#   weekly_update_check.sh [--dry-run]          report only: install, upgrade and restart nothing (default);
#                                               still runs brew update, every CHECK and the Claude MCP check
#                                               (each only when the config enables it)
#   weekly_update_check.sh --dry-run --quick    the same report without brew update, CHECKS or the MCP check:
#                                               nothing is contacted beyond the read-only outdated listings
#                                               (STATUS_COMMANDS lookups included)
#   weekly_update_check.sh --apply              install updates
#   weekly_update_check.sh --config FILE        use this config instead of the default
#   weekly_update_check.sh --report-dir DIR     write reports here
#   weekly_update_check.sh --print-config       show the effective settings and exit
#   weekly_update_check.sh --init-config        copy the example config to the default path
#
# Default config: $WEEKLY_UPDATE_CONFIG, else ~/.config/agent-tools/weekly-update.conf.
# The config is a bash file that this script sources, so keep only your own content in it.
# Never runs sudo. Exit code 0 = finished, 1 = at least one step failed, 2 = bad usage.

set -uo pipefail

ENGINE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
EXAMPLE_CONFIG="$ENGINE_DIR/../assets/weekly-update.example.conf"
DEFAULT_CONFIG="${WEEKLY_UPDATE_CONFIG:-${XDG_CONFIG_HOME:-$HOME/.config}/agent-tools/weekly-update.conf}"

MODE="dry-run"
QUICK=0
CONFIG=""
REPORT_DIR_ARG=""
ACTION="run"
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) MODE="dry-run" ;;
    --apply) MODE="apply" ;;
    --quick) QUICK=1 ;;
    --config|--report-dir)
      if [ $# -lt 2 ] || [ -z "$2" ]; then printf '%s requires a value\n' "$1" >&2; exit 2; fi
      if [ "$1" = "--config" ]; then CONFIG="$2"; else REPORT_DIR_ARG="$2"; fi
      shift ;;
    --print-config) ACTION="print" ;;
    --init-config) ACTION="init" ;;
    -h|--help) awk 'NR == 1 { next } /^#/ { sub(/^# ?/, ""); print; next } { exit }' "$0"; exit 0 ;;
    *) printf 'Unknown argument: %s\n' "$1" >&2; exit 2 ;;
  esac
  shift
done
if [ "$QUICK" = 1 ] && [ "$MODE" = apply ]; then
  printf '%s\n' '--quick only works with --dry-run' >&2; exit 2
fi

if [ "$ACTION" = "init" ]; then
  target="${CONFIG:-$DEFAULT_CONFIG}"
  if [ -e "$target" ]; then
    printf 'Config already exists, left unchanged: %s\n' "$target"
    exit 0
  fi
  mkdir -p "$(dirname "$target")"
  cp "$EXAMPLE_CONFIG" "$target"
  printf 'Wrote %s; edit it, then run with --print-config to check.\n' "$target"
  exit 0
fi

# ------------------------------------------------------------------ defaults ---
REPORT_DIR="${WEEKLY_UPDATE_REPORT_DIR:-${AGENT_DATA_HOME:-$HOME/.local/share/agent-tools}/weekly-update-check}"
EXTRA_PATH="$HOME/.local/bin"
UPDATE_BREW=1
UPDATE_BREW_CASKS=1
CASK_GREEDY=1
PREFETCH_CASKS=1
QUIT_AND_REOPEN_APPS=1
APP_QUIT_TIMEOUT=40
UPDATE_NPM=1
NPM_ALLOW_SCRIPTS=""
UPDATE_UV=1
UPDATE_UV_PYTHON=1
EXTRA_INSTALLERS=()
RESTART_COMMANDS=()
CHECKS=()
STATUS_COMMANDS=()
PYTHON_MIN="3.12"
PYTHON_MODULES="yaml tomllib"
CHECK_CLAUDE_MCP=1
VERSION_COMMANDS="brew git node npm python3 uv gh chezmoi codex claude"

# Helpers a config may use inside RESTART_COMMANDS or CHECKS.
port_listening() { lsof -nP -iTCP:"$1" -sTCP:LISTEN >/dev/null 2>&1; }
wait_for_port() {
  local port="$1" seconds="${2:-60}" waited=0
  while [ "$waited" -lt "$seconds" ]; do
    port_listening "$port" && return 0
    sleep 3; waited=$((waited + 3))
  done
  return 1
}
# For STATUS_COMMANDS: the PACKAGE version installed for interpreter PYTHON against the newest
# PyPI release. Prints one line; exit 0 = current, 1 = PyPI has a newer one, 2 = could not check.
pypi_status() {
  local py="$1" dist="$2" json=""
  command -v "$py" >/dev/null 2>&1 || { printf '找不到 %s\n' "$py"; return 2; }
  json="$(curl -fsS --max-time 20 "https://pypi.org/pypi/$dist/json" 2>/dev/null)" || json=""
  printf '%s' "$json" | "$py" -c '
import importlib.metadata as md, json, re, sys
dist = sys.argv[1]
try:
    have = md.version(dist)
except md.PackageNotFoundError:
    print(f"{dist} 沒有裝在這個 Python"); sys.exit(2)
try:
    latest = json.load(sys.stdin)["info"]["version"]
except Exception:
    print(f"{dist} {have}，查不到 PyPI 的最新版"); sys.exit(2)
def older(a, b):
    try:
        from packaging.version import Version
        return Version(a) < Version(b)
    except Exception:  # no packaging module, or a version it cannot parse
        num = lambda v: tuple(int(x) for x in re.findall(r"\d+", v))
        return num(a) < num(b)
if older(have, latest):
    print(f"{dist} {have}，PyPI 有 {latest}"); sys.exit(1)
print(f"{dist} {have}（PyPI 最新 {latest}）")
' "$dist"
}

CONFIG_FILE="${CONFIG:-$DEFAULT_CONFIG}"
CONFIG_DIR=""
if [ -f "$CONFIG_FILE" ]; then
  # A syntax error would make bash stop reading the file halfway and silently fall back to
  # defaults for everything after it, so refuse to run instead.
  if ! syntax_err="$(bash -n "$CONFIG_FILE" 2>&1)"; then
    printf 'Config has a syntax error, nothing was run: %s\n%s\n' "$CONFIG_FILE" "$syntax_err" >&2
    exit 2
  fi
  CONFIG_DIR="$(cd "$(dirname "$CONFIG_FILE")" && pwd)"
  # shellcheck disable=SC1090
  . "$CONFIG_FILE"
elif [ -n "$CONFIG" ]; then
  printf 'Config not found: %s\n' "$CONFIG" >&2
  exit 2
fi
[ -n "$REPORT_DIR_ARG" ] && REPORT_DIR="$REPORT_DIR_ARG"

[ -x /opt/homebrew/bin/brew ] && eval "$(/opt/homebrew/bin/brew shellenv)"
[ -x /usr/local/bin/brew ] && ! command -v brew >/dev/null 2>&1 && eval "$(/usr/local/bin/brew shellenv)"
[ -n "$EXTRA_PATH" ] && export PATH="$EXTRA_PATH:$PATH"

if [ "$ACTION" = "print" ]; then
  printf 'config file      %s\n' "$([ -f "$CONFIG_FILE" ] && echo "$CONFIG_FILE" || echo "(none, built-in defaults)")"
  printf 'report dir       %s\n' "$REPORT_DIR"
  printf 'extra PATH       %s\n' "${EXTRA_PATH:-(none)}"
  printf 'homebrew         formulae=%s casks=%s greedy=%s prefetch=%s quit/reopen=%s (timeout %ss)\n' \
    "$UPDATE_BREW" "$UPDATE_BREW_CASKS" "$CASK_GREEDY" "$PREFETCH_CASKS" "$QUIT_AND_REOPEN_APPS" "$APP_QUIT_TIMEOUT"
  printf 'npm              %s  allow-scripts=%s\n' "$UPDATE_NPM" "${NPM_ALLOW_SCRIPTS:-(none)}"
  printf 'uv               tools=%s pythons=%s\n' "$UPDATE_UV" "$UPDATE_UV_PYTHON"
  printf 'python3 check    min=%s modules=%s\n' "${PYTHON_MIN:-(off)}" "${PYTHON_MODULES:-(none)}"
  printf 'claude mcp check %s\n' "$CHECK_CLAUDE_MCP"
  for e in "${EXTRA_INSTALLERS[@]:-}"; do [ -n "$e" ] && printf 'installer        %s\n' "${e%%|*}"; done
  for e in "${RESTART_COMMANDS[@]:-}"; do [ -n "$e" ] && printf 'restart          %s\n' "${e%%|*}"; done
  for e in "${CHECKS[@]:-}"; do [ -n "$e" ] && printf 'check            %s\n' "${e%%|*}"; done
  for e in "${STATUS_COMMANDS[@]:-}"; do [ -n "$e" ] && printf 'status           %s\n' "${e%%|*}"; done
  printf 'versions         %s\n' "$VERSION_COMMANDS"
  exit 0
fi

mkdir -p "$REPORT_DIR"
STAMP="$(date +%Y%m%d-%H%M%S)"
REPORT="$REPORT_DIR/$STAMP-$MODE.md"
n=2
while [ -e "$REPORT" ]; do REPORT="$REPORT_DIR/$STAMP-$n-$MODE.md"; n=$((n + 1)); done
LOCK="$REPORT_DIR/.lock"
FAILURES=0
WARNINGS=0
REOPEN_APPS=()

if ! mkdir "$LOCK" 2>/dev/null; then
  printf 'Another run holds %s; exiting. If no run is active (for example after a crash or a\n' "$LOCK" >&2
  printf 'restart), check the newest report first, then remove that empty folder yourself.\n' >&2
  exit 1
fi
trap 'rmdir "$LOCK" 2>/dev/null' EXIT

say() { printf '%s\n' "$*" | tee -a "$REPORT"; }
log() { printf '[weekly-update] %s\n' "$*" >&2; }
step_failed() { FAILURES=$((FAILURES + 1)); say "- ⛔ $1"; }
step_warned() { WARNINGS=$((WARNINGS + 1)); say "- ⚠️ $1"; }
applying() { [ "$MODE" = "apply" ]; }
file_size() { wc -c <"$1" | tr -d ' '; }

say "# 每週更新檢查 $STAMP"
say ""
say "模式：\`$MODE\`／主機：$(scutil --get ComputerName 2>/dev/null || hostname)／設定檔：$([ -f "$CONFIG_FILE" ] && basename "$CONFIG_FILE" || echo 預設值)"
say ""

# ---------------------------------------------------------------- Homebrew ---
if [ "$UPDATE_BREW" = 1 ] || [ "$UPDATE_BREW_CASKS" = 1 ]; then
  say "## Homebrew"
  say ""
  if command -v brew >/dev/null 2>&1; then
    if [ "$QUICK" = 1 ]; then
      log "--quick: skipped brew update; outdated lists use the cached metadata"
    else
      brew update >/dev/null 2>&1 || log "brew update reported an error; continuing with cached metadata"
    fi
    outdated_formulae=""
    outdated_casks=""
    [ "$UPDATE_BREW" = 1 ] && outdated_formulae="$(brew outdated --formula --quiet 2>/dev/null)"
    if [ "$UPDATE_BREW_CASKS" = 1 ] && [ "$(uname -s)" = "Darwin" ]; then
      if [ "$CASK_GREEDY" = 1 ]; then
        outdated_casks="$(brew outdated --cask --greedy --quiet 2>/dev/null)"
      else
        outdated_casks="$(brew outdated --cask --quiet 2>/dev/null)"
      fi
    fi
    say "落後的 formula：$(printf '%s' "$outdated_formulae" | grep -c . || true) 個"
    say "落後的 cask：$(printf '%s' "$outdated_casks" | grep -c . || true) 個"
    say ""
    [ -n "$outdated_formulae" ] && say '```' && say "$outdated_formulae" && say '```' && say ""
    [ -n "$outdated_casks" ] && say '```' && say "$outdated_casks" && say '```' && say ""

    # Pre-fetch a cask archive with a resumable download and verify its checksum.
    prefetch_cask() {
      local token="$1" meta url sha base cache part total got
      meta="$(brew info --cask --json=v2 "$token" 2>/dev/null)" || return 1
      read -r url sha < <(printf '%s' "$meta" | python3 -c "
import sys, json
c = json.load(sys.stdin)['casks'][0]
print(c.get('url') or '', c.get('sha256') or '')
") || return 1
      [ -n "$url" ] || return 1
      case "$sha" in ''|no_check) log "$token has no published checksum; letting brew fetch it"; return 1 ;; esac
      base="$(python3 -c "
import hashlib, sys, os, urllib.parse
url = sys.argv[1]
print(hashlib.sha256(url.encode()).hexdigest() + '--' + os.path.basename(urllib.parse.urlparse(url).path))
" "$url")"
      cache="$(brew --cache)/downloads/$base"
      part="$cache.incomplete"
      if [ -f "$cache" ] && [ "$(shasum -a 256 "$cache" | awk '{print $1}')" = "$sha" ]; then
        return 0
      fi
      total="$(curl -sIL --max-time 60 "$url" | tr -d '\r' | awk 'tolower($1)=="content-length:"{s=$2} END{print s}')"
      [ -n "$total" ] || return 1
      mkdir -p "$(dirname "$part")"
      for attempt in 1 2 3 4 5 6 7 8 9 10; do
        [ -f "$part" ] && [ "$(file_size "$part")" -ge "$total" ] && break
        log "$token: resumable download attempt $attempt"
        curl --location --fail --retry 5 --retry-delay 5 --retry-all-errors \
             --speed-time 120 --speed-limit 1024 \
             --continue-at - --output "$part" "$url" && break
        sleep 15
      done
      [ -f "$part" ] && [ "$(file_size "$part")" -eq "$total" ] || return 1
      got="$(shasum -a 256 "$part" | awk '{print $1}')"
      if [ "$got" != "$sha" ]; then
        log "$token: checksum mismatch, discarding pre-fetch"
        rm -f "$part"
        return 1
      fi
      mv "$part" "$cache"
      return 0
    }

    # Quit any running GUI app that belongs to the cask; remember it for reopening.
    quit_apps_for_cask() {
      local token="$1" app name waited
      while IFS= read -r app; do
        [ -n "$app" ] || continue
        name="${app%.app}"
        if pgrep -x "$name" >/dev/null 2>&1; then
          log "quitting $name for cask $token"
          osascript -e "tell application \"$name\" to quit" >/dev/null 2>&1
          waited=0
          while pgrep -x "$name" >/dev/null 2>&1 && [ "$waited" -lt "$APP_QUIT_TIMEOUT" ]; do
            sleep 2; waited=$((waited + 2))
          done
          if pgrep -x "$name" >/dev/null 2>&1; then
            say "- ⚠️ $name 沒有在 ${APP_QUIT_TIMEOUT} 秒內關閉，跳過 ${token}，不強制結束"
            return 1
          fi
          REOPEN_APPS+=("$name")
        fi
      done < <(brew info --cask --json=v2 "$token" 2>/dev/null | python3 -c "
import sys, json
for artifact in json.load(sys.stdin)['casks'][0].get('artifacts', []):
    for app in (artifact.get('app') or []) if isinstance(artifact, dict) else []:
        if isinstance(app, str):
            print(app)
")
      return 0
    }

    if applying; then
      if [ -n "$outdated_formulae" ]; then
        if brew upgrade --formula >>"$REPORT.brew.log" 2>&1; then
          say "- ✅ formula 已升級"
        else
          step_failed "formula 升級失敗，詳見 $REPORT.brew.log"
        fi
      fi
      for token in $outdated_casks; do
        [ "$PREFETCH_CASKS" = 1 ] && { prefetch_cask "$token" || log "$token: pre-fetch skipped; brew will download it"; }
        if [ "$QUIT_AND_REOPEN_APPS" = 1 ] && ! quit_apps_for_cask "$token"; then
          step_failed "$token 因為 App 無法正常關閉而略過"
          continue
        fi
        greedy=""; [ "$CASK_GREEDY" = 1 ] && greedy="--greedy"
        if brew upgrade --cask $greedy "$token" >>"$REPORT.brew.log" 2>&1; then
          say "- ✅ cask $token 已升級"
        else
          step_failed "cask $token 升級失敗，詳見 $REPORT.brew.log"
        fi
      done
      for name in "${REOPEN_APPS[@]:-}"; do
        [ -n "$name" ] || continue
        open -a "$name" >/dev/null 2>&1 && say "- ↩️ 已重新開啟 $name"
      done
    fi
  else
    step_failed "找不到 brew"
  fi
  say ""
fi

# --------------------------------------------------------------------- npm ---
if [ "$UPDATE_NPM" = 1 ]; then
  say "## npm 全域套件"
  say ""
  if command -v npm >/dev/null 2>&1; then
    npm_outdated="$(npm -g outdated --json 2>/dev/null | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
except Exception:
    data = {}
for name, info in data.items():
    print(f\"{name} {info.get('current','?')} -> {info.get('latest','?')}\")
")"
    if [ -n "$npm_outdated" ]; then
      say '```'; say "$npm_outdated"; say '```'; say ""
      if applying; then
        allow=(); [ -n "$NPM_ALLOW_SCRIPTS" ] && allow=(--allow-scripts="$NPM_ALLOW_SCRIPTS")
        while IFS= read -r line; do
          pkg="${line%% *}"
          [ -n "$pkg" ] || continue
          npm_out="$(npm install -g "${allow[@]+"${allow[@]}"}" "$pkg@latest" 2>&1)"
          npm_rc=$?
          printf '%s\n' "$npm_out" >>"$REPORT.npm.log"
          if [ "$npm_rc" -eq 0 ]; then
            say "- ✅ $pkg 已升級"
            blocked="$(printf '%s\n' "$npm_out" | awk '/install scripts blocked/{f=1;next} f&&/^npm warn install-scripts   [^ ]/{print $4} f&&!/^npm warn install-scripts/{f=0}' | sort -u | tr '\n' ' ')"
            if [ -n "$blocked" ]; then
              step_warned "$pkg 的安裝腳本仍被擋：${blocked}（確認可信後加進設定檔的 NPM_ALLOW_SCRIPTS 再重跑）"
            fi
          else
            step_failed "npm $pkg 升級失敗，詳見 $REPORT.npm.log"
          fi
        done <<<"$npm_outdated"
      fi
    else
      say "全部已是最新。"
    fi
  else
    step_failed "找不到 npm"
  fi
  say ""
fi

# ---------------------------------------------------------------------- uv ---
if [ "$UPDATE_UV" = 1 ]; then
  say "## uv 工具與 Python"
  say ""
  if command -v uv >/dev/null 2>&1; then
    uv_outdated="$(uv tool list --outdated 2>/dev/null | grep -v '^-' || true)"
    if [ -n "$uv_outdated" ]; then
      say '```'; say "$uv_outdated"; say '```'
    else
      say "uv 工具全部已是最新。"
    fi
    say ""
    if applying; then
      if uv tool upgrade --all >>"$REPORT.uv.log" 2>&1; then
        say "- ✅ uv 工具已升級"
      else
        step_failed "uv tool upgrade 失敗，詳見 $REPORT.uv.log"
      fi
      if [ "$UPDATE_UV_PYTHON" = 1 ]; then
        # Upgrade each installed minor series in place; venvs follow the symlink.
        while IFS= read -r series; do
          [ -n "$series" ] || continue
          uv python upgrade "$series" >>"$REPORT.uv.log" 2>&1 \
            && say "- ✅ uv Python $series 已檢查／升級" \
            || step_failed "uv python upgrade $series 失敗"
        done < <(uv python list --only-installed 2>/dev/null \
                 | awk '{print $1}' | sed -n 's/^cpython-\([0-9]*\.[0-9]*\)\..*/\1/p' | sort -u)
      fi
    fi
  else
    step_failed "找不到 uv"
  fi
  say ""
fi

# ------------------------------------------------- your own installers ---
if [ "${#EXTRA_INSTALLERS[@]}" -gt 0 ]; then
  say "## 自訂安裝器"
  say ""
  for entry in "${EXTRA_INSTALLERS[@]}"; do
    label="${entry%%|*}"; cmd="${entry#*|}"
    if applying; then
      if (eval "$cmd") >>"$REPORT.installers.log" 2>&1; then
        say "- ✅ $label"
      else
        step_failed "$label 失敗，詳見 $REPORT.installers.log"
      fi
    else
      say "- （dry-run：不執行）$label"
    fi
  done
  say ""
fi

# ------------------------------------------------ report-only versions ---
# Tools that brew, npm and uv do not manage: installed against newest, in both modes (and with
# --quick: read-only lookups), never installed here. The command prints one line; exit 0 =
# current, 1 = a newer release exists (listed, not counted), anything else = could not check
# (a warning). Runs after the installers, so an --apply report shows what they left behind.
if [ "${#STATUS_COMMANDS[@]}" -gt 0 ]; then
  say "## 其他工具的版本（只回報）"
  say ""
  for entry in "${STATUS_COMMANDS[@]}"; do
    [ -n "$entry" ] || continue
    label="${entry%%|*}"; cmd="${entry#*|}"
    out="$(eval "$cmd" 2>&1)"; rc=$?
    out="$(printf '%s\n' "$out" | awk 'NF { print; exit }')"
    case "$rc" in
      0) say "- ✅ ${label}：${out:-已是最新}" ;;
      1) say "- 🆕 ${label}：${out:-有新版}" ;;
      *) step_warned "${label}：${out:-查不到版本}" ;;
    esac
  done
  say ""
fi

# ------------------------------------------------------------ verification ---
say "## 驗證"
say ""
if applying; then
  for entry in "${RESTART_COMMANDS[@]:-}"; do
    [ -n "$entry" ] || continue
    label="${entry%%|*}"; cmd="${entry#*|}"
    if eval "$cmd" >>"$REPORT.checks.log" 2>&1; then
      say "- ↻ 已重啟：$label"
    else
      step_failed "重啟失敗：$label"
    fi
  done
fi

[ "$QUICK" = 1 ] && [ "${#CHECKS[@]}" -gt 0 ] && say "- ⏭️ --quick：略過 ${#CHECKS[@]} 項 CHECKS"
for entry in "${CHECKS[@]:-}"; do
  [ "$QUICK" = 1 ] && break
  [ -n "$entry" ] || continue
  label="${entry%%|*}"; cmd="${entry#*|}"
  warn_only=0
  case "$label" in warn:*) warn_only=1; label="${label#warn:}" ;; esac
  if eval "$cmd" >>"$REPORT.checks.log" 2>&1; then
    say "- ✅ $label"
  elif [ "$warn_only" = 1 ]; then
    step_warned "${label}（詳見 $REPORT.checks.log）"
  else
    step_failed "${label}（詳見 $REPORT.checks.log）"
  fi
done

# A Homebrew Python minor-version switch can leave python3 pointing at macOS's 3.9,
# which breaks scripts that need tomllib or PyYAML. Report it; never fix it silently.
if [ -n "$PYTHON_MIN" ]; then
  py3="$(command -v python3 2>/dev/null)"
  py3_ver="$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null)"
  need_major="${PYTHON_MIN%%.*}"; need_minor="${PYTHON_MIN#*.}"
  if [ "$py3" = "/usr/bin/python3" ] || ! python3 -c "import sys; sys.exit(sys.version_info < ($need_major, $need_minor))" 2>/dev/null; then
    step_failed "python3 指到 ${py3:-（找不到）}（${py3_ver:-?}），低於 $PYTHON_MIN 或是系統內建版；先 brew install python，再補需要的套件"
  else
    missing=""
    for mod in $PYTHON_MODULES; do
      python3 -c "import $mod" 2>/dev/null || missing="$missing $mod"
    done
    if [ -n "$missing" ]; then
      step_failed "python3 $py3_ver 缺少模組：$missing"
    else
      say "- ✅ python3 是 ${py3_ver}（${py3}）${PYTHON_MODULES:+，模組 $PYTHON_MODULES 可用}"
    fi
  fi
fi

[ "$CHECK_CLAUDE_MCP" = 1 ] && [ "$QUICK" = 1 ] && say "- ⏭️ --quick：略過 Claude MCP 連線檢查"
if [ "$CHECK_CLAUDE_MCP" = 1 ] && [ "$QUICK" != 1 ] && command -v claude >/dev/null 2>&1; then
  mcp_list="$(claude mcp list 2>/dev/null)"
  claude_ok="$(printf '%s' "$mcp_list" | grep -cE '✔|✓' || true)"
  claude_bad="$(printf '%s' "$mcp_list" | grep -cE '✘|✗' || true)"
  say "- Claude MCP：$claude_ok 個連線正常，$claude_bad 個失敗"
  [ "${claude_bad:-0}" -gt 0 ] && step_failed "有 Claude MCP 連線失敗"
fi
say ""

# ---------------------------------------------------------------- versions ---
say "## 現在的版本"
say ""
say '```'
for c in $VERSION_COMMANDS; do
  if command -v "$c" >/dev/null 2>&1; then
    say "$(printf '%-10s %s' "$c" "$("$c" --version 2>&1 | head -1)")"
  fi
done
say '```'
say ""
say "失敗步驟：${FAILURES}／警告：$WARNINGS"

printf '%s\n' "$REPORT"
[ "$FAILURES" -eq 0 ] || exit 1
AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_SCRIPTS_WEEKLY_UPDATE_CHECK_SH_35426F08C8
chmod +x "{{SYNC_ROOT}}/skills/weekly-update-check/scripts/weekly_update_check.sh"

# weekly-update-check/scripts/tests/test_reports.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/weekly-update-check/scripts/tests/test_reports.py")"
cat > "{{SYNC_ROOT}}/skills/weekly-update-check/scripts/tests/test_reports.py" <<'AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_SCRIPTS_TESTS_TEST_REPORTS_PY_1BBD1AA34D'
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import unittest


ENGINE = Path(os.environ.get("WEEKLY_UPDATE_ENGINE", Path(__file__).resolve().parents[1] / "weekly_update_check.sh"))
BASH = os.environ.get("BASH_BIN", "/bin/bash")


class ReportTests(unittest.TestCase):
    def run_report(self, extra="", mode="--dry-run", python_check=False, prepare=None):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        config = root / "test.conf"
        binary = root / "bin"
        binary.mkdir()
        python = binary / "python3"
        python.write_text('#!/bin/sh\ncase "$*" in *print*) printf "3.12\\n";; esac\nexit 0\n')
        python.chmod(0o755)
        if prepare:
            prepare(root, binary)
        config.write_text(
            "UPDATE_BREW=0\nUPDATE_BREW_CASKS=0\nUPDATE_NPM=0\n"
            "UPDATE_UV=0\nUPDATE_UV_PYTHON=0\nQUIT_AND_REOPEN_APPS=0\n"
            "CHECK_CLAUDE_MCP=0\nPYTHON_MODULES=''\nVERSION_COMMANDS=''\n"
            f"EXTRA_PATH={shlex.quote(str(binary))}\n"
            f"PYTHON_MIN={'3.12' if python_check else ''}\n"
            "EXTRA_INSTALLERS=()\nRESTART_COMMANDS=()\nCHECKS=()\n"
            + extra
        )
        result = subprocess.run(
            [BASH, str(ENGINE), "--config", str(config), "--report-dir", str(root / "reports"), *mode.split()],
            text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=20,
        )
        reports = list((root / "reports").glob("*.md"))
        self.assertEqual(len(reports), 1, result.stdout + result.stderr)
        report = reports[0].read_text()
        self.assertNotIn("unbound variable", result.stderr)
        return result, report, root

    def test_empty_dry_run_has_zero_counters_and_report_path(self):
        result, report, _ = self.run_report()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("失敗步驟：0／警告：0", report)
        self.assertTrue(Path(result.stdout.strip().splitlines()[-1]).is_file())

    def test_warning_keeps_success_exit_and_chinese_label(self):
        result, report, _ = self.run_report('CHECKS=("warn:缺少測試能力|false")\n')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("缺少測試能力（詳見", report)
        self.assertIn("失敗步驟：0／警告：1", report)

    def test_quick_dry_run_skips_checks_and_mcp(self):
        result, report, _ = self.run_report('CHECKS=("必要服務|false")\nCHECK_CLAUDE_MCP=1\n', mode="--dry-run --quick")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("略過 1 項 CHECKS", report)
        self.assertIn("略過 Claude MCP 連線檢查", report)
        self.assertIn("失敗步驟：0／警告：0", report)

    def test_quick_refuses_apply(self):
        result = subprocess.run([BASH, str(ENGINE), "--apply", "--quick"], text=True, capture_output=True, timeout=20)
        self.assertEqual(result.returncode, 2)

    def test_failure_is_reported_with_failure_exit(self):
        result, report, _ = self.run_report('CHECKS=("無法連接測試服務|false")\n')
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("無法連接測試服務（詳見", report)
        self.assertIn("失敗步驟：1／警告：0", report)

    def test_mixed_checks_keep_separate_counters(self):
        result, report, _ = self.run_report(
            'CHECKS=("warn:可選服務|false" "必要服務|false" "正常服務|true")\n'
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("失敗步驟：1／警告：1", report)
        self.assertIn("✅ 正常服務", report)

    def test_python_version_report_has_bounded_variables(self):
        result, report, _ = self.run_report(python_check=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("python3 是 3.12（", report)

    def test_apply_runs_only_the_supplied_fixture_installer(self):
        result, report, root = self.run_report(
            'EXTRA_INSTALLERS=("本機合成安裝|printf done > \\"$CONFIG_DIR/marker\\"")\n',
            mode="--apply",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((root / "marker").read_text(), "done")
        self.assertIn("失敗步驟：0／警告：0", report)

    def test_dry_run_does_not_run_fixture_installer(self):
        result, report, root = self.run_report(
            'EXTRA_INSTALLERS=("本機合成安裝|printf done > \\"$CONFIG_DIR/marker\\"")\n'
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((root / "marker").exists())
        self.assertIn("dry-run：不執行", report)

    def test_installer_failure_reaches_the_final_summary(self):
        result, report, _ = self.run_report('EXTRA_INSTALLERS=("合成失敗|false")\n', mode="--apply")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("合成失敗 失敗", report)
        self.assertIn("失敗步驟：1／警告：0", report)

    def test_status_commands_list_current_newer_and_unknown(self):
        result, report, _ = self.run_report(
            'STATUS_COMMANDS=("工具甲|echo 甲 1.0" "工具乙|echo 乙 1.0，有 2.0; exit 1" "工具丙|echo 查不到; exit 2")\n',
            mode="--dry-run --quick",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("## 其他工具的版本（只回報）", report)
        self.assertIn("- ✅ 工具甲：甲 1.0", report)
        self.assertIn("- 🆕 工具乙：乙 1.0，有 2.0", report)
        self.assertIn("- ⚠️ 工具丙：查不到", report)
        self.assertIn("失敗步驟：0／警告：1", report)

    def test_pypi_status_compares_installed_package_with_index(self):
        # Offline: a fake curl in EXTRA_PATH answers for the index, dist-info folders on
        # PYTHONPATH are the installed packages, and the interpreter running the tests reads them.
        def prepare(root, binary):
            site = root / "site"
            for name, version in [("fakeold", "1.0"), ("fakedate", "2026.12.06"), ("fakeoffline", "1.0")]:
                info = site / f"{name}-{version}.dist-info"
                info.mkdir(parents=True)
                (info / "METADATA").write_text(f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n")
            curl = binary / "curl"
            curl.write_text(
                '#!/bin/sh\ncase "$*" in\n'
                '  */fakeold/json*) printf \'{"info":{"version":"2.0"}}\' ;;\n'
                '  */fakedate/json*) printf \'{"info":{"version":"2026.12.6"}}\' ;;\n'
                '  */fakegone/json*) printf \'{"info":{"version":"1.0"}}\' ;;\n'
                '  *) exit 22 ;;\nesac\n'
            )
            curl.chmod(0o755)

        py = shlex.quote(sys.executable)
        entries = " ".join(
            f'"{label}|PYTHONPATH=\\"$CONFIG_DIR/site\\" pypi_status {py} {name}"'
            for label, name in [("舊版", "fakeold"), ("日期版", "fakedate"), ("離線", "fakeoffline"), ("沒裝", "fakegone")]
        )
        result, report, _ = self.run_report(f"STATUS_COMMANDS=({entries})\n", prepare=prepare)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("- 🆕 舊版：fakeold 1.0，PyPI 有 2.0", report)
        self.assertIn("- ✅ 日期版：fakedate 2026.12.06（PyPI 最新 2026.12.6）", report)
        self.assertIn("- ⚠️ 離線：fakeoffline 1.0，查不到 PyPI 的最新版", report)
        self.assertIn("- ⚠️ 沒裝：fakegone 沒有裝在這個 Python", report)
        self.assertIn("失敗步驟：0／警告：2", report)

    def test_no_bare_shell_variable_touches_non_ascii_text(self):
        ambiguous = []
        for number, line in enumerate(ENGINE.read_text().splitlines(), 1):
            if re.search(r"\$[A-Za-z_][A-Za-z0-9_]*[^\x00-\x7f]", line):
                ambiguous.append(number)
        self.assertEqual(ambiguous, [])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_SCRIPTS_TESTS_TEST_REPORTS_PY_1BBD1AA34D

test -f "{{SYNC_ROOT}}/skills/weekly-update-check/SKILL.md" && echo "weekly-update-check installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
