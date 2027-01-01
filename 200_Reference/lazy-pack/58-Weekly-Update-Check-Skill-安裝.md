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

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- weekly-update-check ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "weekly-update-check：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "weekly-update-check：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/weekly-update-check"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
assets/weekly-update.example.conf
assets/weekly-update.launchd.plist.template
references/rollback.md
references/scheduling.md
scripts/repeat_warnings.py
scripts/tests/test_repeat_warnings.py
scripts/tests/test_reports.py
scripts/weekly_update_check.sh'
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
    printf '%s\n' "weekly-update-check：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/weekly-update-check.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "weekly-update-check：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/weekly-update-check.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "weekly-update-check：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "weekly-update-check：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "weekly-update-check：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/weekly-update-check"
# weekly-update-check/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/weekly-update-check/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/weekly-update-check/SKILL.md" <<'AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_SKILL_MD_0E95F5A366'
---
name: weekly-update-check
description: "觸發：每週更新、更新所有工具、檢查 CLI 或 App 有沒有新版、設定每週自動更新。先 dry-run 再安裝。"
metadata:
  short-description: 每週更新 Homebrew、npm、uv 與自訂工具並驗證回報
  version: "0.7.3"
  last-updated: "2027-01-01"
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
| Homebrew formula | `brew upgrade --formula`；被釘住（`brew pin`）的另列、不算落後。升級回 0 後再查一次落後清單，仍落後的標「brew 回報成功但沒有升級」（警告） | `UPDATE_BREW` |
| Homebrew cask | 先用可續傳的 curl 下載並比對官方 SHA-256，再 `brew upgrade --cask`；預設連自動更新的 cask 也升（`--greedy`），`version :latest` 的 cask（例如字型）因此每週重裝一次，報告寫「已重新安裝（:latest，沒有版本可比）」，不列進〈跨大版本〉；被釘住的不升級、不關 App；brew 印「Not upgrading」（例如停用的 cask）算警告，不算已升級 | `UPDATE_BREW_CASKS`、`CASK_GREEDY`、`PREFETCH_CASKS` |
| 執行中的 App | 升級對應 cask 前用 AppleScript 正常關閉、升級後開回來；用 App 的執行檔名稱（`Info.plist` 的 `CFBundleExecutable`，例如 LibreOffice 是 `soffice`）找程序；cask 用 `target` 把 App 裝成別的名字時，照裝好的名字與位置找；超過時間關不掉就跳過，絕不強制結束；開不回來算警告 | `QUIT_AND_REOPEN_APPS`、`APP_QUIT_TIMEOUT` |
| npm 全域套件 | 逐一 `npm install -g <pkg>@latest`；npm 12 起被擋的安裝腳本要列進放行清單。已裝版本比 latest 新（預覽版、自己編的）或安裝位置是 `npm link` 的連結時不換，列成警告 | `UPDATE_NPM`、`NPM_ALLOW_SCRIPTS` |
| uv | `uv tool upgrade --all`（回 0 卻仍落後的標「uv 回報成功但沒有升級」），再升級每個 uv 自己裝的 Python 小版本（`--managed-python`，不碰系統與 Homebrew 的 Python）；`+freethreaded`、`+debug` 這類變體不升級、只列在報告，免得另外裝一份一般版本 | `UPDATE_UV`、`UPDATE_UV_PYTHON` |
| 你自己的東西 | 設定檔裡的安裝器、重啟指令與檢查；每一項有時間上限，超過就連同它開的程序一起停掉，報告寫「逾時」 | `EXTRA_INSTALLERS`、`RESTART_COMMANDS`、`CHECKS`、`*_TIMEOUT` |
| 只看版本、不更新的工具 | brew、npm、uv 管不到的工具（例如另一個 venv 裡的 Python 套件），列出已裝版本與最新版，從不安裝；PyPI 套件用內建的 `pypi_status PYTHON 套件名` | `STATUS_COMMANDS` |

所有更新都直接安裝，包括大版本。報告列出每個落後項目的現有版本與最新版，另有〈跨大版本〉一節標出第一個數字變了的大版本，以及 0.x 工具的次版號變動（0.x 的次版號也可能不相容），方便事後讀升級說明。`--apply` 時這一輪沒裝上的（失敗、略過、brew 說沒升級）移到這一節最後，標「這次沒有升級（不用讀升級說明）」與原因。

## 第一次設定

1. 建立設定檔（已存在就不覆蓋）：

   ```bash
   bash scripts/weekly_update_check.sh --init-config
   ```

   預設路徑是 `~/.config/agent-tools/weekly-update.conf`，也可以用 `WEEKLY_UPDATE_CONFIG` 或 `--config` 指定；指定的檔案不存在時回 2，不會改用全開的內建預設值。
2. 依 `assets/weekly-update.example.conf` 裡的說明修改。設定檔會被 bash `source`，只放自己寫的內容。自己的安裝器要選「每次都抓最新版」的那種。`CHECKS` 的每一項都要能自己結束：工具有備援路線時加它「只用這一條」的選項（例如 `voice-reply --no-fallback`），否則主要路線失敗後會改走備援，一項卡住就讓整輪等到它的時間上限。時間上限（秒，0 是不限）：`VERSION_TIMEOUT` 60、`STATUS_TIMEOUT` 120、`CHECK_TIMEOUT` 300（檢查與重啟）、`INSTALLER_TIMEOUT` 1800、`MCP_LIST_TIMEOUT` 120；brew、npm、uv 的升級本身不設上限（下載可能很久）。上限靠 `/usr/bin/perl` 執行，找不到時照舊不限時，並在報告寫一條警告。
3. 檢查設定有沒有讀對：`bash scripts/weekly_update_check.sh --print-config`。
4. 先跑一次不安裝的：`bash scripts/weekly_update_check.sh --dry-run`，確認報告各區都合理。`--dry-run` 不安裝、不升級、不重啟 App，但不是完全唯讀：有啟用 Homebrew 時會先跑 `brew update`（更新 Homebrew 本身與 tap 資料），設定檔的 `CHECKS` 也會全部執行，`CHECK_CLAUDE_MCP=1` 時還會跑 `claude mcp list`（會啟動各 MCP 做連線檢查）。檢查項目會呼叫外部服務時（例如做一次雲端 TTS 合成），dry-run 一樣會呼叫；設定 `CHECKS` 時要把這點講清楚，機密內容不要放進檢查。`STATUS_COMMANDS` 只查版本（例如問 PyPI 最新版），兩種模式和 `--quick` 都會跑。
5. 再正式安裝：`--apply`。`--apply` 一定要有設定檔，找不到就不跑（回 2）。
6. 要每週自動跑，照 `references/scheduling.md` 設定排程。

## 每週跑一次的順序

先把下面的項目列成清單，做完一項勾一項；跳過的留在清單上寫原因，回報時逐項交代。三個 Agent 各用什麼列清單，見 `../codex-skill-creator/SKILL.md`〈Design Quality Rules〉的 Checklist first。

- 執行前：`--print-config` 看設定、`--dry-run` 看這次會動什麼（〈第一次設定〉第 3、4 步；排程已經設好、設定檔沒改過時可以略過）。
- 執行：`--apply`，記下結束碼與報告路徑。
- 讀報告：下一節「Agent 讀完報告後要做的事」第 1～5 項，每項各列一行。
- 碰到〈停止條件〉的情況：停在那一項，其餘標「未做」。

## 跑完之後怎麼讀報告

腳本最後一行印出報告路徑（被中斷時也一樣），結束碼 0 代表全部成功、1 代表至少一步失敗（或另一次執行還佔著鎖，或 `--init-config` 寫不進設定檔）、128 加訊號編號代表被外部中斷（INT 130、QUIT 131、HUP 129、TERM 143，USR1、ALRM、PIPE 也算；報告結尾有一行「這次執行被中斷」，已經為了升級關掉的 App 會開回來，記在那一行後面）、2 代表參數、設定檔或報告資料夾有問題（指名的設定檔不存在、`--apply` 沒有設定檔、報告資料夾建不起來或不能寫）；設定檔有語法錯誤，或載入時中斷（用到沒定義的變數、裡面有 `exit`）時，會指出原因並且什麼都不執行，免得錯誤之後的安裝器與檢查被默默跳過。查不到落後清單（`brew outdated`、`npm -g outdated`（包括結束碼不是 0 卻沒列出任何套件）、`uv tool list --outdated`、`uv python list` 失敗）、找不到 brew／npm／uv，或 `claude mcp list` 跑不起來都算失敗；設定要檢查 MCP 卻找不到 `claude`、`uv python list` 的內容看不懂，算警告。這些都不會寫成「已是最新」或「落後 0 個」（Homebrew 那兩行會寫「查不到」，沒開的寫「這次沒有檢查」）；`brew update` 失敗算警告，因為落後清單用的是舊資料。超過時間上限的步驟（版本查詢、只回報版本、檢查、重啟、安裝器、`claude mcp list`）會連同它開的程序一起被停掉，報告在那一項寫「逾時」並算失敗（`warn:` 檢查與只回報版本算警告）。重啟指令與 `CHECKS` 在子 shell 裡跑：設定檔函式裡的 `exit`、`trap … EXIT` 或少帶參數只會結束那一項，不會讓整輪提早結束或留下鎖。整批升級（formula、uv 工具）失敗時會再查一次落後清單，仍落後的才標「這次沒有升級」，再查也失敗就標「無法確認這次有沒有升級」；成功時也再查一次，仍落後的標「brew／uv 回報成功但沒有升級」（警告），再查失敗只記一條警告。執行被中斷時（TERM、HUP、INT、QUIT、USR1、ALRM、PIPE），報告結尾寫「這次執行被中斷」與當時的失敗數，後面可能接著 App 有沒有開回來的紀錄。報告旁邊有各步驟的 log（`.brew.log`、`.npm.log`、`.uv.log`、`.installers.log`、`.checks.log`；沒有內容、報告也沒提到的不留），出錯時細看；uv Python 與自訂安裝器的版本變化只記在 `.uv.log`、`.installers.log`。

Agent 讀完報告後要做的事：

1. 列出這次實際升級了什麼，分成 Homebrew、npm、uv／Python、自訂安裝器四區，寫出版本由多少變成多少（Homebrew、npm、uv 工具看報告；uv Python 與自訂安裝器看 `.uv.log`、`.installers.log`）。
2. 報告〈跨大版本〉一節列的每一項（標「這次沒有升級」的除外；標「無法確認」的先看 `.brew.log`／`.uv.log` 確認裝上了沒），到上游的 CHANGELOG 或 release notes 找不相容變更（最低 Node／Python 需求、指令或參數改名、預設路徑或行為改變、安全修補），判斷會不會影響本機設定或文件。自訂安裝器升級的套件不在這一節，從 `.installers.log` 自己找第一個數字變了的。同一輪 Homebrew 升了 `node` 時，這一節的 npm 大版本跳動多半是 node 內附的舊版 npm 蓋回 `/opt/homebrew/bin/npm`、接著 npm 步驟又升回來：先比對上一份報告〈現在的版本〉的 npm，新版號已經是上次的版號就寫「上週已讀過」，不用重讀。
3. 失敗與警告逐條說明原因與建議，每條另外寫兩件事：**下次什麼時候再看**（通常是下一輪排程；要先等別的事才看得出結果的，寫等什麼），以及**到什麼情況要立刻通知使用者、不等下一輪**（可能遺失資料、已經影響到正在用的功能、同一項從警告變成失敗，或快照還原檢查失敗）。先跑 `python3 scripts/repeat_warnings.py`（唯讀，比對報告資料夾裡每週最後一份 `--apply` 報告；版本號、日期與時間不同不算新的一條，但整數和 `@` 後面的數字照原樣比，`node@22` 與 `node@24` 是兩條；連續幾週看報告日期，前後兩份相隔超過 10 天或中間有一份讀不到就從那裡重算；最新一份讀不到時結束碼 2）：`NEW` 的照常說明；`REPEAT weeks=N` 的只寫一行「同上週，第 N 週」加這一條的名稱，不重貼原因；`escalate=yes`（預設連續三週）的不能再只寫同上週，改列成這次要處理的事，寫出這三週為什麼沒解決、建議怎麼收掉（修好、調整檢查，或由使用者決定接受並拿掉這個檢查）。npm 報告「安裝腳本仍被擋」時，確認套件可信後才建議加進 `NPM_ALLOW_SCRIPTS`。Claude MCP 那行的「其他狀態」：本機設定的伺服器（名稱不以 `claude.ai` 開頭）沒連上算警告；`claude.ai` 連接器沒連上只列出來，有些是使用者刻意不登入的，不要自己去登入。
4. 「其他工具的版本（只回報）」區：✅ 已是最新、🆕 有新版（不算警告）、⚠️ 查不到版本（算警告；指令出錯，例如 traceback 或沒定義的變數，也算這一類，不會寫成 🆕）。🆕 照設定檔標籤寫的方式處理；標籤寫「只回報」的工具列給使用者決定，不要自己升級，這類工具通常是刻意釘版，或改版會改變輸出（例如轉錄引擎）。
5. 需要改文件、skill 或設定時，預設只列待辦、不自動改；排程的提示詞明確授權直接修改的範圍（例如設定檔的 `NPM_ALLOW_SCRIPTS`），照提示詞做完並回報。

回報裡的數字照 `../agent-weekly-review/SKILL.md`〈報告紀律〉的「數字不混算」：失敗與警告的去向分成動手修好的、沒動手自己恢復的（複查時已經正常）、還沒好的，三欄各自數；檢查次數和問題件數不相除。

## 常見踩坑

- `npm -g outdated` 有落後套件時本來就以 1 結束，結束碼分不出成敗；出錯時它在標準輸出印 `{"error": {...}}`。引擎只認帶版本欄位的項目，其餘一律算查詢失敗、不安裝任何東西。
- `brew outdated` 要加 `--verbose` 才有「現有版本 < 最新版」；`--quiet` 只有名稱，看不出跨大版本。
- `claude mcp list` 的「! Needs authentication」既不是 ✔ 也不是 ✗，只數這兩種會把它漏掉。
- 檢查項目卡住時整輪會等到它的時間上限（見〈第一次設定〉第 2 步）才繼續，`--dry-run` 也一樣；上限設 0 或沒有 perl 時會一直等。
- launchd 不會替 `StandardOutPath` 建資料夾：新電腦載入排程前先 `mkdir -p` log 資料夾（見 `references/scheduling.md`）。
- `uv python list --only-installed` 會連 macOS 與 Homebrew 的 Python 一起列；對那些小版本跑 `uv python upgrade` 等於新裝一份 uv 的 Python，所以要加 `--managed-python`。
- 被釘住的 cask 指名升級會失敗，停用的 cask 則是 brew 印「Not upgrading」卻回 0；只看結束碼會誤判。
- macOS 內建的 bash 3.2 跑 `bash -n` 遇到語法錯誤仍回 0，只能看有沒有印出錯誤訊息。

## 停止條件

- 腳本要求 `sudo`、密碼或互動確認：停下來請使用者自己處理，不要想辦法繞過。
- 同一時間已有另一次執行（腳本回 1，印出佔著的鎖與它 `owner` 檔裡的 PID、主機、開始時間）：不要刪鎖硬跑。每次執行（`--dry-run --quick` 也是）都要拿固定位置的全域鎖 `~/.local/state/weekly-update-check/run.lock` 與報告資料夾裡的 `.lock`；同一台電腦上佔著鎖的那次已經不在時，下一次會自動接手，報告開頭寫「接手了過期的鎖」；鎖裡的 `takeover` 子資料夾（接手到一半留下的）會在下列情況被清掉重試，終端機印 `WARNING: cleared …/takeover`，報告開頭寫「清掉了留下來的 …/takeover」：它的 `owner` 記的那次執行已經不在；或它沒有 `owner` 檔、`owner` 是空的（舊版留下的，或建好資料夾、還沒寫 `owner` 就被強制結束），而且整把鎖的那次執行已經不在、資料夾超過 600 秒沒有變動（`find -mmin +10`；macOS 實測 595 秒不算、601 秒算）、`ps` 列得出全部程序，而且確定這台電腦上沒有其他正在跑的 `weekly_update_check.sh`（自己、呼叫它的上層程序與自己的子 shell 不算）。時間讀不到或在未來、`ps` 列不出來、找其他執行的那一步失敗或沒有明確回答「沒有」、有別的執行在跑，都照舊擋住。要刪 `takeover/owner` 之前會再讀一次，內容和剛才判斷的不同（別的執行剛寫進去）就不動；沒有 `owner` 檔時只移除空資料夾。仍被擋表示那次還在跑、有別的執行在跑，或鎖來自另一台電腦、鎖本身沒有 `owner` 檔（舊版留下的）：先看最新的報告與 `ps` 確認，確定沒有在跑才請使用者自己移除那個資料夾。
- `python3` 變成系統內建版或缺少模組：只回報，不自動修，請使用者決定。
- 升級後某個關鍵服務起不來：回報為阻塞問題，不要自行降版；把退回方式與驗證準備好（見〈要退回上一版時〉），由使用者決定。

## 要退回上一版時

所有更新都直接裝，所以動手前就要知道裝壞了怎麼退、退完怎麼驗。逐類的退回指令、哪些退不了、怎麼不被下週再升上去，見 `references/rollback.md`。原則三條：

- 舊版號在那一輪的報告與 log 裡（各區的「現有版本 < 最新版」）；先確認問題是這次升級造成的，上游已有修正或繞過方式時優先用那個。
- 退不退由使用者決定。Agent 列出要跑的指令、會影響什麼、退完用哪個檢查確認，不自己降版，也不自己釘住或暫停更新。
- 退完重跑當初失敗的檢查，回報寫清楚從哪一版退到哪一版、有沒有釘住、什麼條件下再升級；釘住或暫停的項目記進專案交接檔。

## 驗收標準

- 在本 skill 根目錄以 `python3 -m unittest discover -s scripts/tests < /dev/null` 執行報告回歸（同一個資料夾的 `test_repeat_warnings.py` 測重複警告的比對：連續週數、中斷後重算、漏跑一週後重算、同一週只算一份、套件名裡的數字不混在一起、報告讀不到時的訊息與結束碼、dry-run 不混入、唯讀）（`BASH_BIN=/opt/homebrew/bin/bash` 再跑一次測 bash 5）；測試跑的是拿掉三行 `brew shellenv`（Apple 晶片、Intel、Linux 三個位置）的引擎複本，環境從零建立：HOME 是暫存資料夾，PATH 只有放假指令與守門指令（記錄後失敗）的資料夾加上系統資料夾，沒有 Homebrew 的資料夾；每份測試設定的開頭都是全部關閉的安全設定。所以參數或設定檢查改壞了，也碰不到真的 brew／npm／uv，不會更新工具或重啟 App。涵蓋成功、警告、失敗、Python 版本訊息、dry-run／apply 的計數及退出碼、只回報版本區與 `pypi_status` 的版本比對（用假的 curl 與 dist-info，不連網），以及反向情況：查詢失敗不能寫成已是最新或 0 個、npm 的錯誤物件不能被當成套件安裝、npm 不降版也不覆蓋 link、uv 只升級自己的 Python、釘住與停用的套件不算已升級、App 開不回來算警告、大版本標示、MCP 其他狀態、設定函式裡的 `exit`／`trap`、設定檔語法錯誤與載入中斷、鎖被佔、`--init-config` 不覆寫，以及後續修正的：全域鎖（不同報告資料夾互擋、`owner` 內容、過期鎖接手、三個同時搶只有一個接手、別台與沒有 `owner` 的鎖不動、`ps` 讀不到程序表時不接手、接手到一半被強制結束留下的 `takeover` 資料夾會被清掉；沒有 `owner` 的 `takeover` 只在超過 600 秒沒動、確定沒有別的執行、`ps` 列得出程序時才清，剛建的、時間在未來的、有別的執行、`ps` 或找其他執行的 awk 失敗時照舊擋住，清之前別人剛寫進去的 `owner` 不刪，上層程序帶引擎檔名不算別的執行；這組測試用獨一無二檔名的引擎複本，不受電腦上其他程序影響）、各步驟的時間上限（連同子程序一起停、沒有 perl 的警告、受限的步驟照舊在前景跑：Ctrl-C 送得到、設定函式裡的 `wait` 不會等看門狗、只對引擎送 TERM 時最多等到該步的上限、很短的步驟不會讓看門狗盯錯程序、上一步晚到的看門狗不會把下一步判成逾時、留在背景的程序佔住輸出時上限照樣有效）、整批升級成功後仍落後、cask 的 `target` 名稱、uv Python 變體、launchd log 資料夾、Linux 的 Homebrew 位置，還有第二輪審查的：整批升級失敗後只標仍落後的、相似名稱不互相誤判、npm 回非 0 的空物件、指名的設定檔不存在與 `--apply` 沒有設定檔、用執行檔名稱找 App、迴圈裡的指令不吃掉清單、TERM／HUP 中斷的結尾。中文標點緊接 shell 變數時，使用 `${name}` 明確界定名稱。
- `--print-config` 顯示的設定與使用者的意圖一致。
- `--dry-run` 不安裝、不升級、不重啟任何東西，報告各區都有內容或明確寫「已是最新」。它仍會跑 `brew update`、全部 `CHECKS` 與 `claude mcp list` 連線檢查（各自要設定檔有開才跑，見步驟 4），驗收時不要把這些副作用當成異常；只想看落後清單時加 `--quick`，三者都略過，也關掉 Homebrew 的自動更新（只能搭配 `--dry-run`；`STATUS_COMMANDS` 與 `VERSION_COMMANDS` 照跑）。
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
# It is loaded under `set -u`: an unset variable (or an exit) here stops the run with exit code 2
# before anything is installed, so write ${NAME:-} for variables that may be missing.
# --apply never runs without a config file. Variables inside double-quoted entries below are expanded
# when this file is loaded: $REPORT_DIR there is this file's value, before --report-dir applies; read
# such variables inside a function (as CHECKS may) to get the values of the run itself.

# Where reports and step logs go (local, rebuildable data; not for Git or a synced drive).
# REPORT_DIR="$HOME/.local/share/agent-tools/weekly-update-check"

# Extra folders to put in front of PATH, colon-separated (for example your own tool bins).
EXTRA_PATH="$HOME/.local/bin"

# Homebrew. CASK_GREEDY=1 also upgrades casks that update themselves, and reinstalls casks with
# `version :latest` (fonts, for example) every week; the report calls those "reinstalled". Pinned packages (brew pin)
# are listed apart and never upgraded; their apps are not quit.
UPDATE_BREW=1
UPDATE_BREW_CASKS=1
CASK_GREEDY=1
PREFETCH_CASKS=1          # resumable download + SHA-256 check before brew upgrade
QUIT_AND_REOPEN_APPS=1    # quit a running app normally before its cask upgrade, reopen after
APP_QUIT_TIMEOUT=40       # seconds; an app that will not quit is skipped, never force-killed

# npm global packages. npm 12 blocks install scripts unless the package is listed here.
# Add a name only after the report shows it blocked and you trust it.
# A package whose installed version is newer than npm's latest (a prerelease, your own build) or
# that is an `npm link` folder is not replaced; the report lists it as a warning.
UPDATE_NPM=1
NPM_ALLOW_SCRIPTS=""      # for example "netlify-cli,esbuild,sharp"

# uv tools and every Python minor series that uv itself installed (`--managed-python`); the
# Pythons from macOS or Homebrew that uv can also see are left alone. UPDATE_UV_PYTHON only takes
# effect with UPDATE_UV=1.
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
# A check must end on its own: when a tool falls back to another route on failure, call it with its
# no-fallback option, or a stuck check holds the whole run (and its locks) until CHECK_TIMEOUT stops it.
# Restarts and checks each run in a subshell: they can read every setting (MODE, REPORT_DIR, ...),
# and an exit or trap inside one ends only that step; variables they set are not kept.
# Helpers available: port_listening PORT, wait_for_port PORT SECONDS.
CHECKS=(
  # "Local MCP is listening on 8000|port_listening 8000"
  # "warn:Optional tool still works|my-tool --version"
)

# Versions to report without upgrading, run in both modes (with --quick too), "label|command".
# For tools that brew, npm and uv do not manage. The command prints one line on standard output;
# exit 0 = current, 1 = a newer release exists (listed, not counted), anything else = could not
# check (a warning). Exit 1 with nothing on standard output is taken as a crash: could not check.
# Helper available: pypi_status PYTHON PACKAGE compares the package installed for that
# interpreter with the newest PyPI release.
STATUS_COMMANDS=(
  # "yt-dlp|pypi_status python3 yt-dlp"
)

# python3 sanity check: fail when python3 is macOS's built-in one, older than PYTHON_MIN,
# or missing a module. Set PYTHON_MIN="" to turn it off.
PYTHON_MIN="3.12"
PYTHON_MODULES="yaml tomllib"

# Count connected and failing MCP servers with `claude mcp list`. When `claude` is not installed this
# is a warning, so set it to 0 on a computer without Claude Code.
CHECK_CLAUDE_MCP=1

# Commands whose --version goes into the report.
VERSION_COMMANDS="brew git node npm python3 uv gh chezmoi codex claude"

# Time limits in seconds, 0 = none. A step that runs over is stopped together with the processes it
# started, and the report marks it 逾時 (a failure; for a warn: check or a STATUS_COMMANDS entry, a
# warning). brew, npm and uv upgrades never get a limit: a large download may take long. The limits use
# TIMEOUT_PERL (macOS ships /usr/bin/perl); when it is missing the run warns and goes on without them.
VERSION_TIMEOUT=60        # each --version above
STATUS_TIMEOUT=120        # each STATUS_COMMANDS entry (they may ask PyPI more than once)
CHECK_TIMEOUT=300         # each CHECKS and RESTART_COMMANDS entry
INSTALLER_TIMEOUT=1800    # each EXTRA_INSTALLERS entry
MCP_LIST_TIMEOUT=120      # claude mcp list
# TIMEOUT_PERL="/usr/bin/perl"
AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_ASSETS_WEEKLY_UPDATE_EXAMPLE_CONF_74C2D24914

# weekly-update-check/assets/weekly-update.launchd.plist.template
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/weekly-update-check/assets/weekly-update.launchd.plist.template")"
cat > "{{SYNC_ROOT}}/skills/weekly-update-check/assets/weekly-update.launchd.plist.template" <<'AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_ASSETS_WEEKLY_UPDATE_LAUNCHD_PLIST_TEMPLATE_FDB38A2EA9'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<!-- Fallback scheduler for macOS: runs the update every Sunday at 04:30 without an agent.
     Pick a slot no other scheduled job uses: this run restarts shared services and may close apps.
     To move it, edit Hour and Minute under StartCalendarInterval.
     It needs a config file: the apply run refuses to start without one. Create it first with the
     engine's init-config option (default path ~/.config/agent-tools/weekly-update.conf), or add the
     config option and a path to ProgramArguments.
     Replace {{SKILL_DIR}} and {{HOME}}, save as ~/Library/LaunchAgents/local.weekly-update-check.plist.
     launchd does not create the folder of the two log files below, and on a new computer it is not
     there until the first run, so create it first:
       mkdir -p ~/.local/share/agent-tools/weekly-update-check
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

# weekly-update-check/references/rollback.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/weekly-update-check/references/rollback.md")"
cat > "{{SYNC_ROOT}}/skills/weekly-update-check/references/rollback.md" <<'AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_REFERENCES_ROLLBACK_MD_61F41DC0E4'
# 要退回上一版時

每週更新直接裝最新版，所以要先知道裝壞了怎麼退、退完怎麼確認。退不退由使用者決定；Agent 只準備好指令與驗證方式，不自己降版（`SKILL.md`〈停止條件〉）。

下面每一類的指令都用本機的 `--help` 核對過寫法（2026-12-29）；標「依文件，未實跑」的沒有真的退過一次。

## 先做的三件事

1. **找到舊版號**：那一輪的報告在各區寫「現有版本 < 最新版」，升級前的版本就是左邊那個；uv Python 與自訂安裝器看報告旁的 `.uv.log`、`.installers.log`。
2. **確認是這次升級造成的**：對照上一份報告，同一個檢查上週是 ✅、這週同一個工具剛升級，才往退版想；上週就已經警告的，退版多半沒用。
3. **先看上游有沒有修**：升級說明或 issue 已經有修正版或繞過方式時，優先照那個做，不退版。

## 各類怎麼退

| 類別 | 退回方式 | 退不了或要注意的 |
| :-- | :-- | :-- |
| Homebrew formula | 有帶版本的 formula 時（`brew search <名稱>@` 查得到，例如 `<名稱>@<大版本>`）改裝那一個。沒有的話 Homebrew 不提供「裝指定舊版」的一般指令 | `brew upgrade` 結束後預設會清掉舊版（`brew upgrade --help`：沒設 `HOMEBREW_NO_INSTALL_CLEANUP` 就跑 cleanup），所以舊版通常已經不在本機。`brew extract` 能從歷史做出舊版 formula，但它是開發者指令，執行就會把 Homebrew 切到開發者模式（連看 `--help` 也會；實測），之後 `brew update` 改追主線；用完要 `brew developer off` |
| Homebrew cask（App） | 沒有通用的退版指令。到該 App 官方網站下載舊版安裝檔，由使用者自己裝 | 自動更新的 App 可能自己再升上去 |
| npm 全域套件 | `npm view <套件> versions` 看有哪些版本，`npm install -g <套件>@<舊版號>` 裝回去 | 引擎每週對落後的套件裝最新版，沒有單一套件的保留清單：退回後下週會再升上來。要留在舊版，上游修好前只能把 `UPDATE_NPM` 設 0（所有 npm 套件都暫停），或每週再退一次 |
| uv 工具 | `uv tool install '<套件>==<舊版號>' --force`（依文件，未實跑） | 裝的時候帶了版本限制，之後 `uv tool upgrade` 會照那個限制走（`uv help tool upgrade`），所以每週更新不會再把它升上去；要解除就不帶版本再裝一次 |
| uv 管的 Python | `uv python install <完整版號>` 裝回舊的小版本（依文件，未實跑） | 用到它的 venv 要確認指到哪一個版本；NotebookLM CLI 那類綁鑰匙圈的工具換直譯器後要重新登入檢查 |
| 自訂安裝器（`EXTRA_INSTALLERS`） | 各安裝器自己的方式：從 `.installers.log` 找舊版號，用同一個套件管理工具指名舊版裝回去 | 安裝器設計成每次抓最新版，下週會再升；要保留得暫時把那一項從設定檔拿掉 |

## 不想被再升上去時

- Homebrew：`brew pin <名稱>`（formula 與 cask 都能釘，`brew pin --help`）。引擎把被釘住的另外列出、不升級也不關 App；修好後 `brew unpin <名稱>`。
- 其他類別見上表右欄。釘住或暫停都是暫時的：在專案的交接檔記下「釘了什麼、為什麼、什麼條件下解除」，否則會一直留在舊版。

## 退完怎麼驗

1. 那個工具自己的版本指令，確認版號是舊的那個。
2. 重跑當初失敗的那個檢查；不知道是哪個指令時，跑 `--dry-run`（會跑設定檔的全部檢查，副作用見 `SKILL.md`〈第一次設定〉第 4 步），看那一項回到 ✅。
3. 回報寫清楚：退了什麼、從哪一版退到哪一版、有沒有釘住或暫停、什麼時候再試一次升級。
AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_REFERENCES_ROLLBACK_MD_61F41DC0E4

# weekly-update-check/references/scheduling.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/weekly-update-check/references/scheduling.md")"
cat > "{{SYNC_ROOT}}/skills/weekly-update-check/references/scheduling.md" <<'AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_REFERENCES_SCHEDULING_MD_D5270E7B0E'
# 排程：讓每週更新自動跑

建議時間是每週一次、使用者通常不在電腦前的時段（例如週日清晨）。電腦要開著而且沒有睡眠。下面三種方式擇一，不要同時設：同一時間只會有一次執行拿到鎖（固定位置的全域鎖 `~/.local/state/weekly-update-check/run.lock` 與報告資料夾裡的 `.lock`），另一次會直接結束。

## Claude adapter：Claude 桌面版排程任務

1. 在 Claude 桌面版建立一個每週的排程任務，提示詞重點：
   - 執行 `bash "<skill 或你的轉接腳本路徑>" --apply`，用背景執行並定期回報進度，因為下載可能很久。
   - 讀報告全文；出錯時再讀旁邊的 `.brew.log`、`.npm.log`、`.uv.log`、`.installers.log`、`.checks.log`。
   - 依 SKILL.md〈跑完之後怎麼讀報告〉整理成回報；報告〈跨大版本〉一節的每一項要查上游的不相容變更。
   - 不用 `sudo`，不強制結束 App；只更新工具時沒有 repo 變更，不用 commit。同一輪有改到 repo 檔案（例如接著整合工具附帶的 skill）時，照 commit 前檢查（secret、repo 可見性、分支、只 add 本輪檔案、50 MB）全部通過才 commit 並推送；其他要改的文件或 skill 列待辦，提示詞另外授權直接修改的範圍除外。
   - 有裝 `agent-weekly-review` 時，讓排程自己留執行紀錄（排程 App 只知道「有開始」，被鎖擋下或設定檔有錯而提早停下時狀態仍是成功）：提示詞第一步跑 `python3 "<skills 資料夾>/agent-weekly-review/scripts/schedule_runlog.py" start weekly-update-check`；腳本結束碼 2、被鎖擋下或其他提早停下時跑 `… stop weekly-update-check --reason "<原因>"`；回報前跑 `… finish weekly-update-check --result ok|warn|fail`。週報的 `SCHEDULE_RUNS` 會列出提早停下、有開始沒結束與該跑沒紀錄的日子（說明在該技能 `references/small-checks.md`；排程名要和它 `assets/schedule-expected.json` 裡的一致）。Codex 與 launchd 的排程用同一組指令。
2. 在 `~/.claude/settings.json` 的 `permissions.allow` 只放行這一支腳本，例如 `Bash(bash "<腳本完整路徑>":*)`，不要放行整個 `brew`、`npm`。設定變更要重開 App 才生效。
3. 用「立即執行」跑一次，確認任務真的能啟動腳本並讀到報告。

## Codex adapter：ChatGPT 桌面 App 裡的 Codex 排程任務

1. 在 ChatGPT 桌面 App 裡的 Codex 建立每週的排程任務，提示詞同上。
2. 確認排程執行時的權限設定能寫入 Homebrew、npm 全域安裝位置與報告資料夾；權限不夠時，改用 launchd 讓系統跑腳本，Codex 只負責事後讀報告。
3. 手動觸發一次確認。

## AntiGravity adapter 與通用備援：macOS launchd

沒有 Agent 排程、或 Agent 的權限不夠寫入套件管理器時，讓 macOS 自己跑腳本：

1. 先確定設定檔存在（`--init-config` 建立，`--print-config` 檢查）：`--apply` 沒有設定檔就不跑。複製 `assets/weekly-update.launchd.plist.template`，把 `{{SKILL_DIR}}` 換成本 skill 的實際路徑、`{{HOME}}` 換成家目錄，存成 `~/Library/LaunchAgents/local.weekly-update-check.plist`。要用自己的設定檔時，在 `ProgramArguments` 加上 `--config` 與路徑。範本預設每週日 04:30；要換時段就改 `StartCalendarInterval` 的 `Hour` 與 `Minute`，挑一個沒有其他排程在跑的時間，因為這支腳本會重啟共用服務。
2. 先建 log 資料夾，再載入。範本把 launchd 的輸出寫進報告資料夾，launchd 不會自己建資料夾，新電腦在第一次執行前還沒有它：

   ```bash
   mkdir -p ~/.local/share/agent-tools/weekly-update-check
   launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/local.weekly-update-check.plist
   ```

   改過範本裡 `StandardOutPath`、`StandardErrorPath` 的話，`mkdir -p` 換成那兩個路徑所在的資料夾。
3. 立刻試跑一次：`launchctl kickstart -k gui/$(id -u)/local.weekly-update-check`，再看報告資料夾有沒有新報告。
4. 之後請任一 Agent（包括 AntiGravity）讀最新的報告並整理回報。

這一步會在使用者的系統留下常駐設定，執行前先取得同意；要移除時用 `launchctl bootout gui/$(id -u)/local.weekly-update-check` 再把 plist 移到垃圾桶。

## 驗證

- 排程跑完後，報告資料夾裡有新的 `*-apply.md`，最後一行寫著失敗與警告數。
- 沒有殘留的鎖（`run.lock` 與 `.lock`，腳本結束時會自動移除）。鎖裡的 `owner` 檔寫著那一次執行的 PID、主機名稱與開始時間；那一次在這台電腦上已經不在了（當機、被強制結束、重開機），下一次會自動接手，報告開頭有一行「接手了過期的鎖」（警告），要轉告並看上一份報告有沒有跑完；「清掉了留下來的 …/takeover」（警告）也一樣轉告，條件見 SKILL.md〈停止條件〉。排程回報「Another run holds …」時，代表另一次還在跑，或鎖來自另一台電腦、沒有 `owner` 檔（舊版留下的）：不要自動刪鎖，回報給使用者。
- 報告裡寫「逾時」的步驟被時間上限停掉了（版本查詢 60 秒、只回報版本 120 秒、檢查與重啟 300 秒、安裝器 1800 秒、`claude mcp list` 120 秒，設定檔可改）：照失敗回報，並看對應的 log 找卡住的原因。
- 結束碼 2 代表參數、設定檔或報告資料夾有問題（包括語法錯誤、載入時因沒定義的變數或 `exit` 而中斷、指名的設定檔不存在、`--apply` 沒有設定檔、報告資料夾建不起來或不能寫），這時什麼都沒執行，要當成阻塞問題回報。
- 結束碼是 128 加訊號編號（例如 TERM 143、HUP 129、INT 130、QUIT 131），報告結尾有「這次執行被中斷（收到 …）」那一行時，排程或系統在中途停掉了這一輪：照當時的失敗數回報，說明後面的步驟沒有跑；報告裡「中斷前為了升級關掉的 … 已重新開啟／沒能重新開啟」那幾行也要轉告。
- 回報內容符合 SKILL.md 的四區格式。
AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_REFERENCES_SCHEDULING_MD_D5270E7B0E

# weekly-update-check/scripts/repeat_warnings.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/weekly-update-check/scripts/repeat_warnings.py")"
cat > "{{SYNC_ROOT}}/skills/weekly-update-check/scripts/repeat_warnings.py" <<'AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_SCRIPTS_REPEAT_WARNINGS_PY_093178F570'
#!/usr/bin/env python3
"""Which warnings in the newest weekly report were already there in earlier weeks.

The engine writes every warning again each week, so the same line can be reported to the
user week after week. This helper compares the newest report with the earlier ones and says,
for each warning or failure line, whether it is new or how many weekly reports in a row have
carried it. It reads the report folder and writes nothing.

Reports are grouped by ISO week; a week with several reports counts once, by its last one.
"In a row" goes by the reports' dates, not by how many reports there are: walking back from
the newest, the count stops at the first week that lacks the warning, at a report that cannot
be read, or where two neighbouring weekly reports are more than 10 days apart (a week in which
nothing ran is not a week the warning was seen).

Two lines are the same warning when they sit under the same heading and their text matches
after the trailing log pointer is dropped and version numbers, dates and times are replaced by
"#". Only those are replaced: a dotted number (1.20.0, v2.3-rc1), YYYYmmdd-HHMMSS, YYYY-MM-DD
and HH:MM[:SS]. A plain whole number stays, and so does a number right after "@", because
there it names the thing itself: node@22 and node@24, or python@3.12 and python@3.13, are
different packages and their failures are different warnings.

Output:
  REPORT <file> earlier_weeks=<n>
  NEW    <mark> [<heading>] <text>
  REPEAT weeks=<n> since=<YYYY-MM-DD> escalate=yes|no <mark> [<heading>] <text>
  SUMMARY new=<n> repeated=<n> escalate=<n>
weeks counts the newest report too, so weeks=2 means "also last week".
Exit codes: 0 done (also when nothing repeats), 2 bad arguments or no report to read (none in
the folder, the folder cannot be listed, or the newest report cannot be opened). An earlier
report that cannot be opened ends the count there and is named on stderr; the exit code stays 0.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import sys
from pathlib import Path

REPORT_NAME = re.compile(r"^(\d{8})-(\d{6})(?:-\d+)?-(apply|dry-run)\.md$")
MARKS = ("⚠️", "⛔")
LOG_POINTER = re.compile(r"（詳見 [^（）]*）\s*$")
DEFAULT_ESCALATE_WEEKS = 3
# Weekly runs are 7 days apart; a late or manual run can add a few days. Beyond this a week was missed.
MAX_GAP_DAYS = 10
# What changes from week to week without making it another warning.
VOLATILE = re.compile(
    r"\d{8}-\d{6}"                              # report and log stamps
    r"|\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2})?)?"  # dates, with or without a time
    r"|(?<![\d:])\d{1,2}:\d{2}(?::\d{2})?(?![\d:])"  # times
    r"|(?<![\w.@])v?\d+(?:\.\d+)+(?:[-_+][0-9A-Za-z.]+)*"  # dotted versions, not right after @
)


def warning_key(heading: str, mark: str, text: str) -> str:
    return heading + "|" + mark + "|" + VOLATILE.sub("#", text)


def default_report_dir() -> Path:
    if os.environ.get("WEEKLY_UPDATE_REPORT_DIR"):
        return Path(os.environ["WEEKLY_UPDATE_REPORT_DIR"])
    base = os.environ.get("AGENT_DATA_HOME") or str(Path.home() / ".local/share/agent-tools")
    return Path(base) / "weekly-update-check"


def weekly_reports(folder: Path, mode: str) -> list[tuple[dt.datetime, Path]]:
    """One report per ISO week (the last one of that week), newest first."""
    per_week: dict[tuple[int, int], tuple[dt.datetime, Path]] = {}
    for entry in sorted(folder.iterdir()) if folder.is_dir() else []:  # OSError is the caller's to report
        m = REPORT_NAME.match(entry.name)
        if not m or not entry.is_file() or (mode != "any" and m.group(3) != mode):
            continue
        try:
            when = dt.datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S")
        except ValueError:
            continue
        week = tuple(when.isocalendar()[:2])
        if week not in per_week or (when, entry.name) > (per_week[week][0], per_week[week][1].name):
            per_week[week] = (when, entry)
    return sorted(per_week.values(), key=lambda item: item[0], reverse=True)


def warning_lines(report: Path) -> list[tuple[str, str, str, str]]:
    """(key, mark, heading, text) for each warning or failure bullet, in file order, without duplicates."""
    found, seen, heading = [], set(), ""
    for raw in report.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if line.startswith("## "):
            heading = line[3:].strip()
            continue
        if not line.startswith("- "):
            continue
        body = line[2:].lstrip()
        mark = next((m for m in MARKS if body.startswith(m)), None)
        if mark is None:
            continue
        text = LOG_POINTER.sub("", body[len(mark):].strip())
        key = warning_key(heading, mark, text)
        if key not in seen:
            seen.add(key)
            found.append((key, mark, heading, text))
    return found


def compare(reports: list[tuple[dt.datetime, Path]], escalate_weeks: int = DEFAULT_ESCALATE_WEEKS,
            unreadable: list[Path] | None = None) -> list[dict]:
    """One row per warning of the newest report. Raises OSError when that report cannot be read;
    an earlier one that cannot be read is appended to `unreadable` and ends the chain there."""
    newest = warning_lines(reports[0][1])
    chain = []  # (date, keys) of the earlier weekly reports that follow one another without a missed week
    previous = reports[0][0]
    for when, path in reports[1:]:
        if (previous.date() - when.date()).days > MAX_GAP_DAYS:
            break
        try:
            keys = {item[0] for item in warning_lines(path)}
        except OSError:
            if unreadable is not None:
                unreadable.append(path)
            break
        chain.append((when, keys))
        previous = when
    rows = []
    for key, mark, heading, text in newest:
        weeks, since = 1, reports[0][0]
        for when, keys in chain:
            if key not in keys:
                break
            weeks, since = weeks + 1, when
        rows.append({"mark": mark, "heading": heading, "text": text, "weeks": weeks,
                     "since": since.date().isoformat(), "escalate": weeks >= escalate_weeks})
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Tell new warnings in the newest weekly report from ones repeated "
                                             "from earlier weeks (read-only).")
    ap.add_argument("--report-dir", help="folder with the weekly reports (default: $WEEKLY_UPDATE_REPORT_DIR, else "
                                         "${AGENT_DATA_HOME:-~/.local/share/agent-tools}/weekly-update-check)")
    ap.add_argument("--mode", choices=("apply", "dry-run", "any"), default="apply",
                    help="which reports to compare (default apply: a dry run skips installs, so its warnings differ)")
    ap.add_argument("--escalate-weeks", type=int, default=DEFAULT_ESCALATE_WEEKS,
                    help=f"mark a warning escalate=yes from this many weeks in a row (default {DEFAULT_ESCALATE_WEEKS})")
    args = ap.parse_args(argv)
    if args.escalate_weeks < 2:
        ap.error("--escalate-weeks must be 2 or more")
    folder = Path(args.report_dir).expanduser() if args.report_dir else default_report_dir()
    try:
        reports = weekly_reports(folder, args.mode)
    except OSError as err:
        print(f"cannot list the report folder {folder}: {err.strerror or err.__class__.__name__}", file=sys.stderr)
        return 2
    if not reports:
        print(f"no {args.mode} report found in {folder}", file=sys.stderr)
        return 2
    unreadable: list[Path] = []
    try:
        rows = compare(reports, args.escalate_weeks, unreadable)
    except OSError as err:
        print(f"cannot read the newest report {reports[0][1]}: {err.strerror or err.__class__.__name__}", file=sys.stderr)
        return 2
    for path in unreadable:
        print(f"note: earlier report could not be read, weeks are counted only back to it: {path}", file=sys.stderr)
    print(f"REPORT {reports[0][1]} earlier_weeks={len(reports) - 1}")
    for row in rows:
        label = f"{row['mark']} [{row['heading']}] {row['text']}"
        if row["weeks"] == 1:
            print(f"NEW    {label}")
        else:
            print(f"REPEAT weeks={row['weeks']} since={row['since']} escalate={'yes' if row['escalate'] else 'no'} {label}")
    repeated = [row for row in rows if row["weeks"] > 1]
    print(f"SUMMARY new={len(rows) - len(repeated)} repeated={len(repeated)} escalate={sum(row['escalate'] for row in rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_SCRIPTS_REPEAT_WARNINGS_PY_093178F570

# weekly-update-check/scripts/weekly_update_check.sh
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/weekly-update-check/scripts/weekly_update_check.sh")"
cat > "{{SYNC_ROOT}}/skills/weekly-update-check/scripts/weekly_update_check.sh" <<'AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_SCRIPTS_WEEKLY_UPDATE_CHECK_SH_35426F08C8'
#!/usr/bin/env bash
# Weekly update check for locally installed CLIs, runtimes and apps (macOS + Homebrew).
#
# Updates every outdated Homebrew formula and cask (auto-updating casks included when
# CASK_GREEDY=1, which also reinstalls `version :latest` casks every week), every global npm package and every uv tool and uv-managed Python,
# then runs your own installers, restarts and checks from the config file. Every update
# is applied, major versions included; the report lists what changed so a person or an
# agent can read the release notes afterwards. Tools that none of these manage can still
# report their installed and newest version (STATUS_COMMANDS) without being upgraded.
#
# Slow downloads: outdated cask archives are pre-fetched with a resumable curl and
# verified against Homebrew's published SHA-256 before `brew upgrade` runs.
# Running GUI apps that belong to an outdated cask are quit normally (AppleScript, never
# a force kill) and reopened afterwards, also when the run is stopped halfway by a signal;
# an app that will not quit is skipped.
#
# Usage:
#   weekly_update_check.sh [--dry-run]          report only: install, upgrade and restart nothing (default);
#                                               still runs brew update, every CHECK and the Claude MCP check
#                                               (each only when the config enables it)
#   weekly_update_check.sh --dry-run --quick    the same report without brew update, CHECKS or the MCP check:
#                                               nothing is contacted beyond the read-only outdated listings
#                                               (STATUS_COMMANDS lookups included); Homebrew's automatic
#                                               update is switched off for the listings. VERSION_COMMANDS
#                                               (each tool's --version) still run
#   weekly_update_check.sh --apply              install updates; needs a config file (see --init-config)
#   weekly_update_check.sh --config FILE        use this config instead of the default
#   weekly_update_check.sh --report-dir DIR     write reports here
#   weekly_update_check.sh --print-config       show the effective settings and exit
#   weekly_update_check.sh --init-config        copy the example config to the default path
#
# Default config: $WEEKLY_UPDATE_CONFIG, else ~/.config/agent-tools/weekly-update.conf. A config named by
# --config or WEEKLY_UPDATE_CONFIG that is not there is an error; without any config a dry run uses the
# built-in defaults, and --apply refuses to run.
# The config is a bash file that this script sources, so keep only your own content in it.
# The report lists installed and newest versions and a section of major-version jumps, whose
# release notes are read afterwards. A listing that fails (brew outdated, npm outdated, uv tool
# list, claude mcp list) is a failed step, never an empty "all current" list.
# One run at a time: besides the report folder's .lock, every run (--dry-run --quick too) takes a global
# lock at ${XDG_STATE_HOME:-~/.local/state}/weekly-update-check/run.lock. A lock names the pid, host and
# start time of its run; when that run is gone (a crash, kill -9, a restart) on this computer, the next
# run takes the lock over with a WARNING (a takeover folder left by a run killed while taking over is
# cleared the same way; one with no owner file, from an older engine or a run killed before naming itself,
# only once it is untouched for over 10 minutes and no other run of this script is on this computer).
# Time limits (seconds, set in the config; 0 = none): VERSION_TIMEOUT 60 for each --version,
# STATUS_TIMEOUT 120 for each STATUS_COMMANDS entry, CHECK_TIMEOUT 300 for each check and restart,
# INSTALLER_TIMEOUT 1800 for each installer, MCP_LIST_TIMEOUT 120 for `claude mcp list`. A step that
# runs over is stopped with the processes it started and counts as failed, marked 逾時. brew, npm and uv
# upgrades have no limit. The limits need /usr/bin/perl (TIMEOUT_PERL); without it they are off (WARNING).
# Never runs sudo. Exit code 0 = finished, 1 = at least one step failed, another run holds the lock,
# or --init-config could not write the config; 2 = bad usage, a missing config, a report folder that
# cannot be written, or a config with a syntax error or one that stops while loading (for example an
# unset variable); nothing was run. 128 + the signal number (130 INT, 131 QUIT, 129 HUP, 143 TERM, also
# USR1, ALRM, PIPE) = stopped from outside: the report gets a line saying so (lines about apps it had
# closed and reopened may follow it), and the report path is still printed last.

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
# Nothing here reads standard input; give every command /dev/null, so one that would wait for an
# answer gets end-of-file instead. (Commands inside `while read` loops get their own </dev/null.)
exec </dev/null

if [ "$ACTION" = "init" ]; then
  target="${CONFIG:-$DEFAULT_CONFIG}"
  if [ -e "$target" ]; then
    printf 'Config already exists, left unchanged: %s\n' "$target"
    exit 0
  fi
  if ! mkdir -p "$(dirname "$target")" || ! cp "$EXAMPLE_CONFIG" "$target"; then
    printf 'Could not write the config: %s\n' "$target" >&2
    exit 1
  fi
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
# Time limits in seconds (0 = none) for steps that can hang; brew, npm and uv upgrades never get one.
VERSION_TIMEOUT=60
STATUS_TIMEOUT=120
CHECK_TIMEOUT=300
INSTALLER_TIMEOUT=1800
MCP_LIST_TIMEOUT=120
TIMEOUT_PERL="/usr/bin/perl"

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
# The Python part answers 0, 10 (newer) or 2; anything else (a traceback, an interpreter that does not
# start) becomes 2 here, so a crash never reads as "a newer release exists".
pypi_status() {
  local py="${1:-}" dist="${2:-}" json="" out="" rc=0
  if [ -z "$py" ] || [ -z "$dist" ]; then
    printf 'pypi_status 要兩個參數：PYTHON 套件名\n'; return 2
  fi
  command -v "$py" >/dev/null 2>&1 || { printf '找不到 %s\n' "$py"; return 2; }
  json="$(curl -fsS --max-time 20 "https://pypi.org/pypi/$dist/json" 2>/dev/null)" || json=""
  out="$(printf '%s' "$json" | "$py" -c '
import sys
dist = sys.argv[1]
try:
    import importlib.metadata as md, json, re
    try:
        have = md.version(dist)
    except md.PackageNotFoundError:
        print(f"{dist} 沒有裝在這個 Python"); sys.exit(2)
    if not have:
        print(f"{dist} 讀不到已裝的版本"); sys.exit(2)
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
        print(f"{dist} {have}，PyPI 有 {latest}"); sys.exit(10)
    print(f"{dist} {have}（PyPI 最新 {latest}）")
except SystemExit:
    raise
except BaseException as error:
    print(f"{dist} 查版本時出錯：{type(error).__name__}"); sys.exit(2)
' "$dist" 2>&1)"; rc=$?
  case "$rc" in
    0) printf '%s\n' "$out"; return 0 ;;
    10) printf '%s\n' "$out"; return 1 ;;
    2) printf '%s\n' "$out"; return 2 ;;
    *) printf '%s 查不到版本（%s 結束碼 %s）：%s\n' "$dist" "$py" "$rc" \
         "$(printf '%s\n' "$out" | awk 'NF { last = $0 } END { print last }')"
       return 2 ;;
  esac
}

CONFIG_FILE="${CONFIG:-$DEFAULT_CONFIG}"
CONFIG_DIR=""
if [ -f "$CONFIG_FILE" ]; then
  # A syntax error would make bash stop reading the file halfway and silently fall back to
  # defaults for everything after it, so refuse to run instead. Checked by the bash that runs this
  # script ($BASH): another bash on PATH may accept syntax this one does not. Any message counts as
  # an error, because macOS's bash 3.2 prints the syntax error but still exits 0 for `bash -n`.
  syntax_err="$("$BASH" -n "$CONFIG_FILE" 2>&1)"; syntax_rc=$?
  if [ "$syntax_rc" -ne 0 ] || [ -n "$syntax_err" ]; then
    printf 'Config has a syntax error, nothing was run: %s\n%s\n' "$CONFIG_FILE" "$syntax_err" >&2
    exit 2
  fi
  CONFIG_DIR="$(cd "$(dirname "$CONFIG_FILE")" && pwd)"
  # An unset variable (set -u) or an exit inside the config ends the script while it is being
  # loaded; turn that into exit code 2 (a config problem, nothing was run) instead of a bare 1.
  trap 'printf "Config stopped while loading (see the message above), nothing was run: %s\n" "$CONFIG_FILE" >&2; exit 2' EXIT
  cli_mode="$MODE"; cli_quick="$QUICK"; cli_ifs="$IFS"
  # shellcheck disable=SC1090
  . "$CONFIG_FILE"
  trap - EXIT
  # MODE and QUICK come from the command line, and IFS has to stay bash's own; a config cannot change them.
  if [ "$MODE" != "$cli_mode" ] || [ "$QUICK" != "$cli_quick" ] || [ "${IFS-__wuc_unset__}" != "$cli_ifs" ]; then
    printf 'WARNING: the config sets MODE, QUICK or IFS; ignored (they come from the command line): %s\n' "$CONFIG_FILE" >&2
  fi
  MODE="$cli_mode"; QUICK="$cli_quick"; IFS="$cli_ifs"
elif [ -n "$CONFIG" ] || [ -n "${WEEKLY_UPDATE_CONFIG:-}" ]; then
  # A config that was named (--config or WEEKLY_UPDATE_CONFIG) but is not there is a mistake, not a
  # request for the built-in defaults, which turn everything on.
  printf 'Config not found, nothing was run: %s\n' "$CONFIG_FILE" >&2
  exit 2
fi
if [ "$ACTION" = run ] && [ "$MODE" = apply ] && [ ! -f "$CONFIG_FILE" ]; then
  printf 'No config at %s, so --apply was not run. Create one with --init-config, check it with\n' "$CONFIG_FILE" >&2
  printf '%s\n' '--print-config and --dry-run, or name one with --config.' >&2
  exit 2
fi
[ -n "$REPORT_DIR_ARG" ] && REPORT_DIR="$REPORT_DIR_ARG"

[ -x /opt/homebrew/bin/brew ] && eval "$(/opt/homebrew/bin/brew shellenv)"
[ -x /usr/local/bin/brew ] && ! command -v brew >/dev/null 2>&1 && eval "$(/usr/local/bin/brew shellenv)"
[ -x /home/linuxbrew/.linuxbrew/bin/brew ] && ! command -v brew >/dev/null 2>&1 && eval "$(/home/linuxbrew/.linuxbrew/bin/brew shellenv)"
[ -n "$EXTRA_PATH" ] && export PATH="$EXTRA_PATH:$PATH"
WUC_PERL=""
[ -n "$TIMEOUT_PERL" ] && [ -x "$TIMEOUT_PERL" ] && WUC_PERL="$TIMEOUT_PERL"
timeouts_wanted() {
  local t
  for t in "$VERSION_TIMEOUT" "$STATUS_TIMEOUT" "$CHECK_TIMEOUT" "$INSTALLER_TIMEOUT" "$MCP_LIST_TIMEOUT"; do
    case "$t" in ''|*[!0-9]*|0) ;; *) return 0 ;; esac
  done
  return 1
}

if [ "$ACTION" = "print" ]; then
  printf 'config file      %s\n' "$([ -f "$CONFIG_FILE" ] && echo "$CONFIG_FILE" || echo "(none, built-in defaults)")"
  printf 'report dir       %s\n' "$REPORT_DIR"
  printf 'extra PATH       %s\n' "${EXTRA_PATH:-(none)}"
  printf 'homebrew         formulae=%s casks=%s greedy=%s prefetch=%s quit/reopen=%s (timeout %ss)\n' \
    "$UPDATE_BREW" "$UPDATE_BREW_CASKS" "$CASK_GREEDY" "$PREFETCH_CASKS" "$QUIT_AND_REOPEN_APPS" "$APP_QUIT_TIMEOUT"
  printf 'npm              %s  allow-scripts=%s\n' "$UPDATE_NPM" "${NPM_ALLOW_SCRIPTS:-(none)}"
  printf 'uv               tools=%s pythons=%s\n' "$UPDATE_UV" \
    "$([ "$UPDATE_UV" = 1 ] && echo "$UPDATE_UV_PYTHON" || echo "0 (UPDATE_UV=0 turns it off)")"
  printf 'python3 check    min=%s modules=%s\n' "${PYTHON_MIN:-(off)}" "${PYTHON_MODULES:-(none)}"
  printf 'claude mcp check %s\n' "$CHECK_CLAUDE_MCP"
  for e in "${EXTRA_INSTALLERS[@]:-}"; do [ -n "$e" ] && printf 'installer        %s\n' "${e%%|*}"; done
  for e in "${RESTART_COMMANDS[@]:-}"; do [ -n "$e" ] && printf 'restart          %s\n' "${e%%|*}"; done
  for e in "${CHECKS[@]:-}"; do [ -n "$e" ] && printf 'check            %s\n' "${e%%|*}"; done
  for e in "${STATUS_COMMANDS[@]:-}"; do [ -n "$e" ] && printf 'status           %s\n' "${e%%|*}"; done
  printf 'versions         %s\n' "$VERSION_COMMANDS"
  printf 'time limits      version=%s status=%s check=%s installer=%s mcp-list=%s (seconds, 0 = none; %s)\n' \
    "$VERSION_TIMEOUT" "$STATUS_TIMEOUT" "$CHECK_TIMEOUT" "$INSTALLER_TIMEOUT" "$MCP_LIST_TIMEOUT" \
    "$([ -n "$WUC_PERL" ] && echo "perl $WUC_PERL" || echo "no perl at ${TIMEOUT_PERL:-(TIMEOUT_PERL empty)}: no limits")"
  exit 0
fi

if ! mkdir -p "$REPORT_DIR" 2>/dev/null || [ ! -d "$REPORT_DIR" ] || [ ! -w "$REPORT_DIR" ]; then
  printf 'Cannot create or write the report folder, nothing was run: %s\n' "$REPORT_DIR" >&2
  exit 2
fi
STAMP="$(date +%Y%m%d-%H%M%S)"
REPORT="$REPORT_DIR/$STAMP-$MODE.md"
n=2
while [ -e "$REPORT" ]; do REPORT="$REPORT_DIR/$STAMP-$n-$MODE.md"; n=$((n + 1)); done
LOCK="$REPORT_DIR/.lock"
GLOBAL_LOCK="${XDG_STATE_HOME:-$HOME/.local/state}/weekly-update-check/run.lock"
FAILURES=0
WARNINGS=0
REOPEN_APPS=()
# Apps this run asked to quit ("name<TAB>process" lines) and the ones it opened again, so a run that is
# stopped halfway can still reopen what it closed.
QUIT_SENT=""
REOPENED=""

# Locks: the global one keeps runs with different report folders apart, the report folder's .lock is kept
# as before. Each lock folder holds an "owner" file naming its run. A run that is gone (on this computer)
# loses its lock to the next run, with a WARNING; a lock without an owner file (an older engine's) or one
# from another computer is never taken over. A takeover folder inside a lock is cleared (WARNING, and a
# line in the report) when the run it names is gone, or, naming none, when it is old and no other run is
# alive; otherwise it still blocks.
LOCK_HOST="$(scutil --get ComputerName 2>/dev/null </dev/null || hostname 2>/dev/null </dev/null || echo unknown)"
LOCK_OWNER="$(printf 'pid=%s\nhost=%s\nstarted=%s\nscript=%s' "$$" "$LOCK_HOST" "$(date '+%Y-%m-%d %H:%M:%S')" \
  "${BASH_SOURCE[0]##*/}")"
LOCKS_HELD=""
LOCKS_TAKEN_OVER=""
LOCKS_CLEARED=""
# A run writes takeover/owner right after creating the folder, so a takeover folder with no owner in it
# that has not changed for this long was left behind (a stopped or sleeping run is still found by ps).
# `find -mmin +10` holds after 600 seconds (macOS, measured: 595 no, 601 yes).
TAKEOVER_STALE_MINUTES=10
lock_field() { printf '%s\n' "$1" | sed -n "s/^$2=//p" | head -n 1; }
# The owner is still running when its pid exists and runs this script: a pid that a restart handed to some
# other program does not count. ps also sees other users' processes. ps exits 1 with no output for a pid
# that does not exist, but it fails the same way when it cannot read the process table; so that answer
# counts only when ps can see this very run, and anything else counts as alive: a lock is never taken by
# mistake.
lock_owner_alive() {
  local cmd rc
  cmd="$(ps -ww -p "$1" -o command= 2>/dev/null </dev/null)"; rc=$?
  if [ "$rc" -ne 0 ] || [ -z "$cmd" ]; then
    [ "$rc" -eq 1 ] && [ -z "$cmd" ] && [ -n "$(ps -p "$$" -o pid= 2>/dev/null </dev/null)" ] && return 1
    return 0
  fi
  case "$cmd" in *"${2:-weekly_update_check}"*) return 0 ;; esac
  return 1
}
# Another run of this script on this computer, or ps cannot list the processes: 0. This run, the
# processes above it (a wrapper, the shell that started it) and its own subshells do not count. Only the
# awk's explicit "none" means no other run: an awk that fails or prints nothing counts as one.
other_run_alive() {
  local list verdict
  list="$(ps -A -ww -o pid= -o ppid= -o command= 2>/dev/null </dev/null)" || return 0
  [ -n "$list" ] || return 0
  verdict="$(WUC_SELF="$$" WUC_NAME="${BASH_SOURCE[0]##*/}" awk '
    { up[$1] = $2; if (index($0, ENVIRON["WUC_NAME"])) hit[$1] = 1 }
    END {
      self = ENVIRON["WUC_SELF"]
      if (!(self in up)) { print "this run is not listed"; exit }
      for (p = up[self]; (p in up) && !(p in mine); p = up[p]) mine[p] = 1
      for (p in hit) {
        if (p in mine) continue
        n = 0; q = p
        while (q != self && (q in up) && up[q] != q && n++ < 1000) q = up[q]
        if (q != self) { print p; exit }
      }
      print "none"
    }' <<<"$list" 2>/dev/null)"
  [ "$verdict" != "none" ]
}
# The takeover folder in DIR has not changed for over TAKEOVER_STALE_MINUTES (an unreadable or future time
# does not count).
takeover_untouched() {
  [ -n "$(find "$1/takeover" -maxdepth 0 -type d -mmin +"$TAKEOVER_STALE_MINUTES" 2>/dev/null </dev/null)" ]
}
# clear_takeover DIR OWNER WARNING REPORT_LINE: remove DIR/takeover, say so, and keep a line for the report.
# Its owner file is removed only while it still reads OWNER (a run that wrote its own meanwhile keeps it);
# without an owner file only the empty folder is removed.
clear_takeover() {
  if [ -e "$1/takeover/owner" ] || [ -L "$1/takeover/owner" ]; then
    [ "$(cat "$1/takeover/owner" 2>/dev/null)" = "$2" ] || return 1
    rm -f "$1/takeover/owner"
  fi
  rmdir "$1/takeover" 2>/dev/null || return 1
  printf 'WARNING: cleared %s/takeover, %s\n' "$1" "$3" >&2
  LOCKS_CLEARED="${LOCKS_CLEARED}${1}/takeover"$'\t'"${4}"$'\n'
}
# take_lock DIR: 0 = this run holds it, 1 = another run holds it (LOCK_INFO names it), 2 = cannot create it.
take_lock() {
  local dir="$1" tries=0 owner pid err taker
  LOCK_INFO=""
  while :; do
    if err="$(mkdir "$dir" 2>&1)"; then
      if printf '%s\n' "$LOCK_OWNER" >"$dir/owner"; then
        LOCKS_HELD="${LOCKS_HELD}${dir}"$'\n'; return 0
      fi
      rmdir "$dir" 2>/dev/null; LOCK_INFO="cannot write $dir/owner"; return 2
    fi
    [ -d "$dir" ] || { LOCK_INFO="$err"; return 2; }
    owner="$(cat "$dir/owner" 2>/dev/null)"
    pid="$(lock_field "$owner" pid)"
    LOCK_INFO="$(printf '%s\n' "$owner" | awk 'NF { printf "%s%s", (n++ ? " " : ""), $0 }')"
    if [ -n "$pid" ]; then
      if [ "$(lock_field "$owner" host)" != "$LOCK_HOST" ] || lock_owner_alive "$pid" "$(lock_field "$owner" script)"; then
        return 1
      fi
      # Gone: take it over. Only the run that creates the takeover folder may, and only from that owner.
      # The folder names its taker, so one left by a run killed while taking over can be cleared later.
      if mkdir "$dir/takeover" 2>/dev/null; then
        printf '%s\n' "$LOCK_OWNER" >"$dir/takeover/owner"
        if [ "$(cat "$dir/owner" 2>/dev/null)" = "$owner" ] && printf '%s\n' "$LOCK_OWNER" >"$dir/owner.new" \
           && mv -f "$dir/owner.new" "$dir/owner"; then
          rm -f "$dir/takeover/owner"; rmdir "$dir/takeover"
          LOCKS_HELD="${LOCKS_HELD}${dir}"$'\n'
          LOCKS_TAKEN_OVER="${LOCKS_TAKEN_OVER}${dir}"$'\t'"${LOCK_INFO}"$'\n'
          printf 'WARNING: took over the lock %s from a run that is gone (%s)\n' "$dir" "$LOCK_INFO" >&2
          return 0
        fi
        rm -f "$dir/owner.new" "$dir/takeover/owner"; rmdir "$dir/takeover" 2>/dev/null
      else
        taker="$(cat "$dir/takeover/owner" 2>/dev/null)"
        if [ -n "$(lock_field "$taker" pid)" ]; then
          if [ "$(lock_field "$taker" host)" = "$LOCK_HOST" ] \
             && ! lock_owner_alive "$(lock_field "$taker" pid)" "$(lock_field "$taker" script)"; then
            clear_takeover "$dir" "$taker" "left by a run that died while taking the lock over" \
              "接手到一半就停掉的那次執行（$(printf '%s\n' "$taker" | awk 'NF { printf "%s%s", (n++ ? " " : ""), $0 }')）已經不在了"
          fi
        # No owner in it: an older engine's, or a run killed after creating it and before naming itself.
        # Cleared only when it has not changed for a while and no other run could still be writing it.
        elif takeover_untouched "$dir" && ! other_run_alive; then
          clear_takeover "$dir" "$taker" "left by an older engine or a run killed before naming itself (no owner file, untouched for over ${TAKEOVER_STALE_MINUTES} minutes, no other run of ${BASH_SOURCE[0]##*/} on this computer)" \
            "裡面沒有寫明是哪一次執行（舊版留下的，或建好資料夾、還沒寫 owner 就被強制結束），超過 ${TAKEOVER_STALE_MINUTES} 分鐘沒有變動，這台電腦上也沒有其他正在跑的 ${BASH_SOURCE[0]##*/}"
        fi
      fi
    fi
    # No owner file (a run that is starting or ending, or an older engine's lock) or another run is taking
    # it over: look again a few times, then leave it alone.
    tries=$((tries + 1))
    [ "$tries" -gt 3 ] && { LOCK_INFO="${LOCK_INFO:-no owner file}"; return 1; }
    sleep 1
  done
}
# Remove the locks this run still owns (one taken over by another run in the meantime stays).
release_locks() {
  local dir
  while IFS= read -r dir; do
    [ -n "$dir" ] || continue
    [ "$(lock_field "$(cat "$dir/owner" 2>/dev/null)" pid)" = "$$" ] || continue
    rm -f "$dir/owner"; rmdir "$dir" 2>/dev/null
  done <<<"$LOCKS_HELD"
}
# At exit: the locks, and the time limits' temp folder (made below, after the locks).
on_exit() {
  release_locks
  if [ -n "$WUC_TMP" ]; then rm -f "$WUC_TMP"/*; rmdir "$WUC_TMP" 2>/dev/null; fi
}
WUC_TMP=""
trap on_exit EXIT
for lock_dir in "$GLOBAL_LOCK" "$LOCK"; do
  [ "$lock_dir" = "$GLOBAL_LOCK" ] && ! mkdir -p "${GLOBAL_LOCK%/*}" 2>/dev/null && {
    printf 'Could not create the lock folder %s, nothing was run\n' "${GLOBAL_LOCK%/*}" >&2; exit 2; }
  take_lock "$lock_dir"
  case "$?" in
    0) ;;
    1) printf 'Another run holds %s (%s); exiting. If no run is active (for example after a crash or a\n' \
         "$lock_dir" "$LOCK_INFO" >&2
       printf 'restart), check the newest report first, then remove that folder yourself.\n' >&2
       exit 1 ;;
    *) printf 'Could not create the lock %s, nothing was run: %s\n' "$lock_dir" "$LOCK_INFO" >&2
       exit 2 ;;
  esac
done
# The time limits' watchdog marks a stopped step with a file in a folder of this run's own.
if [ -n "$WUC_PERL" ] && ! WUC_TMP="$(mktemp -d "${TMPDIR:-/tmp}/weekly-update.XXXXXX" 2>/dev/null)"; then
  WUC_TMP=""
fi

# The wuc_ prefix keeps these out of the way of the system's `say` and `log`: restarts and checks run in
# subshells that inherit every function defined here.
wuc_say() { printf '%s\n' "$*" | tee -a "$REPORT"; }
wuc_log() { printf '[weekly-update] %s\n' "$*" >&2; }
step_failed() { FAILURES=$((FAILURES + 1)); wuc_say "- ⛔ $1"; }
step_warned() { WARNINGS=$((WARNINGS + 1)); wuc_say "- ⚠️ $1"; }

# Time limits. A step that hangs (a check waiting on a dead service, a --version that never returns)
# would hold the whole run and its locks. wuc_limited SECONDS LOG COMMAND... runs the command in a
# subshell in the foreground, as before (config functions, settings, signals and traps behave the same),
# and that subshell first starts a perl watchdog and waits until it has noted the subshell's pid and
# forked away (so a very short step cannot end first and leave it watching whatever adopts it, and a
# `wait` in a config function does not wait for it). The watchdog watches the subshell; past the limit,
# if the step is still there, it writes the step's own flag file and stops the step with every process it
# started (TERM, KILL 5 seconds later); it ends by itself when the step ends. Returns 124 after a stop
# (WUC_TIMED_OUT=1 in this shell), else the command's exit code. LOG gets the command's output appended;
# with LOG "" (inside a command substitution) standard output goes through a temp file, so a process the
# step leaves running in the background cannot hold the substitution open. With no perl, no temp folder
# or a limit of 0 the command runs without a limit, as before.
WUC_WATCHDOG_PL='
use Time::HiRes qw(time);
my ($limit, $flag) = @ARGV;
my $step = getppid();
exit 0 if $step <= 1;
my $pid = fork();
exit 0 if !defined $pid || $pid;
my $end = time + $limit;
my $nap = 0.02;
while (kill 0, $step) {
  if (time >= $end) {
    my %kids;
    for (`ps -A -o pid= -o ppid=`) { my ($p, $pp) = split; push @{ $kids{$pp} }, $p if defined $pp }
    exit 0 unless kill 0, $step;
    my @tree = ($step);
    for (my $i = 0; $i < @tree; $i++) { push @tree, grep { $_ != $$ } @{ $kids{ $tree[$i] } || [] } }
    if (open(my $fh, ">", $flag)) { print $fh "timed out\n"; close $fh; }
    kill "TERM", @tree;
    for (1 .. 50) { last unless grep { kill 0, $_ } @tree; select undef, undef, undef, 0.1 }
    kill "KILL", grep { kill 0, $_ } @tree;
    exit 0;
  }
  select undef, undef, undef, $nap;
  $nap *= 1.5 if $nap < 0.5;
}
exit 0;
'
WUC_TIMED_OUT=0
limits_on() { [ -n "$WUC_PERL" ] && [ -n "$WUC_TMP" ]; }
wuc_limited() {
  local limit="$1" log="$2" rc flag out=""
  shift 2
  WUC_TIMED_OUT=0
  case "$limit" in ''|*[!0-9]*) limit=0 ;; esac
  flag=""
  if limits_on && [ "$limit" -gt 0 ]; then
    flag="$(mktemp "$WUC_TMP/flag.XXXXXX" 2>/dev/null)" || flag=""
    [ -n "$flag" ] && [ -z "$log" ] && { out="$(mktemp "$WUC_TMP/out.XXXXXX" 2>/dev/null)" || out=""; }
  fi
  if [ -z "$flag" ] || { [ -z "$log" ] && [ -z "$out" ]; }; then
    [ -n "$flag" ] && rm -f "$flag"
    if [ -n "$log" ]; then ( "$@" ) >>"$log" 2>&1; else ( "$@" ); fi
    return
  fi
  if [ -n "$log" ]; then
    ( "$WUC_PERL" -e "$WUC_WATCHDOG_PL" "$limit" "$flag" </dev/null >/dev/null 2>&1 & wait $!
      "$@" ) >>"$log" 2>&1
    rc=$?
  else
    ( "$WUC_PERL" -e "$WUC_WATCHDOG_PL" "$limit" "$flag" </dev/null >/dev/null 2>&1 & wait $!
      "$@" ) >"$out"
    rc=$?
    cat "$out"; rm -f "$out"
  fi
  if [ -s "$flag" ]; then rc=124; WUC_TIMED_OUT=1; fi
  rm -f "$flag"
  return "$rc"
}
# A limited step whose standard error belongs with its output (the --version lines).
wuc_with_stderr() { "$@" 2>&1; }

# Stopped from outside (the scheduler, a closed terminal, Ctrl-C): end the report with a line saying so,
# so a half report is never read as a finished one; reopen the apps this run closed and has not opened
# again; print the report path; exit with 128 + the signal number. Written straight to the file (the
# terminal may be gone); further signals are ignored meanwhile; the EXIT trap still removes the locks.
stopped() {
  local entry name proc
  trap '' INT QUIT TERM HUP USR1 ALRM PIPE
  printf '\n- ⛔ 這次執行被中斷（收到 %s），到這裡為止失敗步驟：%s／警告：%s\n' "$1" "$FAILURES" "$WARNINGS" >>"$REPORT"
  while IFS= read -r entry; do
    [ -n "$entry" ] || continue
    name="${entry%%$'\t'*}"; proc="${entry#*$'\t'}"
    printf '%s\n' "$REOPENED" | grep -qxF -- "$name" && continue
    pgrep -x "$proc" >/dev/null 2>&1 </dev/null && continue  # it never quit
    if open -a "$name" >/dev/null 2>&1 </dev/null; then
      printf -- '- ↩️ 中斷前為了升級關掉的 %s 已重新開啟\n' "$name" >>"$REPORT"
    else
      printf -- '- ⚠️ 中斷前為了升級關掉的 %s 沒能重新開啟，請手動打開\n' "$name" >>"$REPORT"
    fi
  done <<<"$QUIT_SENT"
  printf '%s\n' "$REPORT" 2>/dev/null
  exit $((128 + $(kill -l "$1")))
}
for sig in INT QUIT TERM HUP USR1 ALRM PIPE; do
  trap "stopped $sig" "$sig"
done
applying() { [ "$MODE" = "apply" ]; }
file_size() { wc -c <"$1" | tr -d ' '; }

# Keep only `brew outdated --verbose` package lines: "name (installed[, ...]) < newest" (formulae) or
# "!= newest" (casks), either one possibly followed by " [pinned at version]".
brew_outdated_lines() { awk '/^[^ ]+ \(.*\) (<|!=) [^ ]+/'; }
# Split those lines: pinned packages are never upgraded (brew skips or refuses them), so they are
# listed apart and kept out of the upgrade and the major-version section.
brew_unpinned_lines() { awk 'NF && !/ \[pinned at [^]]*\]$/'; }
brew_pinned_names() { awk '/ \[pinned at [^]]*\]$/ { printf "%s%s", (n++ ? "、" : ""), $1 }'; }
count_lines() { awk 'NF { n++ } END { print n + 0 }'; }

# Lines brew wrote to its step log after byte offset $1 that say it left a package alone, for example
# "Not upgrading foo, it is disabled" (brew still exits 0). The pinned-package note of a full
# `brew upgrade --formula` is expected (pinned formulae are listed apart) and not returned.
brew_log_size() { if [ -f "$REPORT.brew.log" ]; then file_size "$REPORT.brew.log"; else echo 0; fi; }
brew_skipped_since() {
  tail -c +"$(($1 + 1))" "$REPORT.brew.log" 2>/dev/null | awk 'tolower($0) ~ /not upgrading/ && $0 !~ /pinned package/'
}

# A package listing failed or its manager is missing: note the exit code in the step log (when one is
# given) and mark the major-version section as incomplete, since it is built from these listings.
LISTINGS_FAILED=0
listing_failed() {
  LISTINGS_FAILED=1
  [ -n "${3:-}" ] && printf '[weekly-update] %s exited %s\n' "$2" "$1" >>"$3"
  return 0
}

# Packages from the outdated lists that this run did not upgrade ("kind<TAB>name<TAB>reason" lines):
# the major-version section lists them apart, since there are no release notes to read for them yet.
NOT_UPGRADED=""
not_upgraded() { NOT_UPGRADED="${NOT_UPGRADED}$1"$'\t'"$2"$'\t'"$3"$'\n'; }

# After a batch upgrade that failed or skipped something, part of the batch may still be installed:
# list again and mark only the NAMES that are still outdated (exact names: ffmpeg is not ffmpeg-full).
# When that listing fails, mark them all as unconfirmed (reason starting with "?") rather than as
# not upgraded. Usage: note_leftovers KIND REASON NAMES LISTING_FUNCTION
note_leftovers() {
  local kind="$1" reason="$2" names="$3" listing="$4" still name
  [ -n "$names" ] || return 0
  if still="$("$listing")"; then
    for name in $names; do
      printf '%s\n' "$still" | grep -qxF -- "$name" && not_upgraded "$kind" "$name" "$reason"
    done
  else
    for name in $names; do not_upgraded "$kind" "$name" "?升級後重查落後清單失敗，請看 log"; done
  fi
  return 0
}
# After a batch upgrade that exited 0 with nothing skipped: list again, and any NAMES still outdated were
# not upgraded although the manager said it succeeded (a warning). A failed listing is a warning too: the
# upgrade itself reported success, so its packages stay in the major-version section.
# Usage: note_unchanged KIND WHO NAMES LISTING_FUNCTION STEP_LOG
note_unchanged() {
  local kind="$1" who="$2" names="$3" listing="$4" log="$5" still name left=""
  [ -n "$names" ] || return 0
  if ! still="$("$listing")"; then
    step_warned "${who} 升級後重查落後清單失敗，無法確認是否全部升級（詳見 ${log}）"
    return 0
  fi
  for name in $names; do
    if printf '%s\n' "$still" | grep -qxF -- "$name"; then
      left="${left:+${left}、}${name}"
      not_upgraded "$kind" "$name" "${who} 回報成功但沒有升級"
    fi
  done
  [ -n "$left" ] && step_warned "${who} 回報成功但沒有升級：${left}（詳見 ${log}）"
  return 0
}
brew_formulae_still_outdated() {
  local out
  out="$(brew outdated --formula --verbose 2>>"$REPORT.brew.log")" || return 1
  printf '%s\n' "$out" | brew_outdated_lines | brew_unpinned_lines | awk '{ print $1 }'
}
uv_tools_still_outdated() {
  local out
  out="$(uv tool list --outdated 2>>"$REPORT.uv.log")" || return 1
  printf '%s\n' "$out" | grep -v '^-' | awk 'NF { print $1 }'
}

# Collect "kind<TAB>name<TAB>installed<TAB>newest" rows from each manager's outdated lines, so the
# report can list the major-version jumps whose release notes have to be read afterwards.
VERSION_NOTES=""
note_versions() {
  local kind="$1" text="$2" rows
  [ -n "$text" ] || return 0
  rows="$(printf '%s\n' "$text" | awk -v kind="$kind" '
    NF < 4 { next }
    kind == "npm" { print kind "\t" $1 "\t" $2 "\t" $4; next }
    kind == "uv" { old = $2; sub(/^v/, "", old); new = $NF; sub(/\]$/, "", new); sub(/^v/, "", new)
                   print kind "\t" $1 "\t" old "\t" new; next }
    { s = $0; sub(/ \[pinned at .*\]$/, "", s); n = split(s, f, " ")
      old = f[n - 2]; gsub(/[()]/, "", old); sub(/,$/, "", old); print kind "\t" $1 "\t" old "\t" f[n] }')"
  [ -n "$rows" ] && VERSION_NOTES="${VERSION_NOTES}${rows}"$'\n'
  return 0
}
# A jump in the first number is a major version. Under 0.x the second number plays that role
# (semver lets 0.x minors break things), listed separately so a weekly 0.x CLI does not read as major.
# Input: "!held<TAB>kind<TAB>name<TAB>reason" lines (from NOT_UPGRADED) first, then the version rows;
# a jump this run did not install is listed last, with the reason, instead of as one to read up on;
# one whose result could not be checked (reason starting with "?") says so.
major_version_lines() {
  awk -F '\t' '
    function part(v, i,   s, n) {
      s = v; n = 0
      while (match(s, /[0-9]+/)) {
        n++
        if (n == i) return substr(s, RSTART, RLENGTH) + 0
        s = substr(s, RSTART + RLENGTH)
      }
      return -1
    }
    $1 == "!held" { held[$2 "\t" $3] = $4; next }
    NF == 4 {
      a = part($3, 1); b = part($4, 1)
      if (a < 0 || b < 0) next
      if (a != b) kind = "major"
      else if (a == 0 && part($3, 2) != part($4, 2)) kind = "zero"
      else next
      line = $2 "（" $1 "）" $3 " → " $4
      key = $1 "\t" $2
      if ((key in held) && substr(held[key], 1, 1) == "?") unsure = unsure "- 無法確認這次有沒有升級：" line "：" substr(held[key], 2) "\n"
      else if (key in held) kept = kept "- 這次沒有升級（不用讀升級說明）：" line "：" held[key] "\n"
      else if (kind == "major") majors = majors "- 大版本：" line "\n"
      else zeros = zeros "- 0.x 次版號（可能有不相容變更）：" line "\n"
    }
    END { printf "%s%s%s%s", majors, zeros, unsure, kept }'
}

# Reads `npm -g outdated --json` on stdin, npm's exit code in argv[1]. Prints one line per package:
# "ok<TAB>name current -> latest" to install, or "skip<TAB>name current -> latest<TAB>reason" when
# installing latest would go backwards (the installed version is a newer prerelease or a build of
# your own) or would overwrite an `npm link` folder (its location is a symlink).
# Exits 3 on an npm error object, output that is not a package list, or a failed npm (non-zero exit)
# that lists no package.
NPM_OUTDATED_PARSER='
import json, os, re, sys
SEMVER = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$")
def semver_key(text):
    """Sort key for a semantic version; a prerelease sorts before its release. None if unreadable."""
    match = SEMVER.match(str(text or ""))
    if not match:
        return None
    numbers = tuple(int(x) for x in match.group(1, 2, 3))
    if match.group(4) is None:
        return numbers + ((1,),)
    ids = tuple((0, int(p), "") if p.isdigit() else (1, 0, p) for p in match.group(4).split("."))
    return numbers + ((0, ids),)
def skip_reason(info):
    location = info.get("location")
    if isinstance(location, str) and location and os.path.islink(location):
        return "安裝位置是連結（npm link 的開發版），不覆蓋"
    current, latest = semver_key(info.get("current")), semver_key(info.get("latest"))
    if current is None or latest is None:
        return "版本號看不懂，不自動換成 latest"
    if latest <= current:
        return "已裝的版本比 npm 的 latest 新或一樣（預覽版或自己編的），不換成 latest"
    return ""
rc = int(sys.argv[1])
raw = sys.stdin.read().strip()
if not raw:
    if rc != 0:
        print("npm outdated exited %d without output" % rc, file=sys.stderr)
    sys.exit(0 if rc == 0 else 3)
try:
    data = json.loads(raw)
except ValueError:
    print("npm outdated did not print JSON", file=sys.stderr)
    sys.exit(3)
if not isinstance(data, dict):
    print("npm outdated printed JSON that is not an object", file=sys.stderr)
    sys.exit(3)
version_keys = {"current", "wanted", "latest"}
err = data.get("error")
if isinstance(err, dict) and not version_keys & set(err):
    print("npm outdated failed: %s %s" % (err.get("code", ""), err.get("summary", "")), file=sys.stderr)
    sys.exit(3)
if rc != 0 and not data:
    # npm exits 1 when something is outdated; exiting non-zero with no package at all is an error
    # (for example EACCES), whatever JSON it printed.
    print("npm outdated exited %d without listing any package" % rc, file=sys.stderr)
    sys.exit(3)
valid = re.compile(r"^(@[a-z0-9][a-z0-9._~-]*/)?[a-z0-9][a-z0-9._~-]*$", re.I)
lines = []
for name, info in sorted(data.items()):
    if isinstance(info, list) and info:
        info = info[0]
    if not valid.match(name) or not isinstance(info, dict) or not version_keys & set(info):
        print("npm outdated listed an entry that is not a package: %r" % (name,), file=sys.stderr)
        sys.exit(3)
    shown = "%s %s -> %s" % (name, info.get("current", "?"), info.get("latest", "?"))
    reason = skip_reason(info)
    lines.append("skip\t%s\t%s" % (shown, reason) if reason else "ok\t%s" % shown)
print("\n".join(lines))
'

wuc_say "# 每週更新檢查 $STAMP"
wuc_say ""
wuc_say "模式：\`$MODE\`／主機：$(scutil --get ComputerName 2>/dev/null || hostname)／設定檔：$([ -f "$CONFIG_FILE" ] && basename "$CONFIG_FILE" || echo 預設值)"
wuc_say ""
# Only on an unusual start: a takeover folder cleared or a lock taken over from a run that is gone, or no
# perl for the time limits.
start_notes=0
while IFS="$(printf '\t')" read -r lock_dir lock_info; do
  [ -n "$lock_dir" ] || continue
  step_warned "清掉了留下來的 ${lock_dir}：${lock_info}"
  start_notes=1
done <<<"$LOCKS_CLEARED"
while IFS="$(printf '\t')" read -r lock_dir lock_info; do
  [ -n "$lock_dir" ] || continue
  step_warned "接手了過期的鎖 ${lock_dir}：上一次執行（${lock_info}）已經不在了，可能當機、被強制結束或重開機；看一下上一份報告有沒有跑完"
  start_notes=1
done <<<"$LOCKS_TAKEN_OVER"
if [ -z "$WUC_PERL" ] && [ -n "$TIMEOUT_PERL" ] && timeouts_wanted; then
  printf 'WARNING: no perl at %s, so steps run without time limits this time\n' "$TIMEOUT_PERL" >&2
  step_warned "找不到 ${TIMEOUT_PERL}，這次的版本查詢、檢查、安裝器與 MCP 檢查都沒有逾時保護，卡住就會停在那裡"
  start_notes=1
elif [ -n "$WUC_PERL" ] && [ -z "$WUC_TMP" ] && timeouts_wanted; then
  printf 'WARNING: could not create a temp folder in %s, so steps run without time limits this time\n' \
    "${TMPDIR:-/tmp}" >&2
  step_warned "在 ${TMPDIR:-/tmp} 建不了暫存資料夾，這次的版本查詢、檢查、安裝器與 MCP 檢查都沒有逾時保護，卡住就會停在那裡"
  start_notes=1
fi
[ "$start_notes" = 1 ] && wuc_say ""

# ---------------------------------------------------------------- Homebrew ---
if [ "$UPDATE_BREW" = 1 ] || [ "$UPDATE_BREW_CASKS" = 1 ]; then
  wuc_say "## Homebrew"
  wuc_say ""
  if command -v brew >/dev/null 2>&1; then
    if [ "$QUICK" = 1 ]; then
      # Homebrew may update itself before a command once its auto-update interval has passed;
      # --quick promises read-only listings, so switch that off for this run.
      export HOMEBREW_NO_AUTO_UPDATE=1
      wuc_log "--quick: skipped brew update; outdated lists use the cached metadata"
    elif ! brew update >>"$REPORT.brew.log" 2>&1; then
      # Stale metadata makes the outdated lists short or empty, so say so in the report.
      step_warned "brew update 失敗，落後清單用的是上次的資料，可能漏掉新版（詳見 $REPORT.brew.log）"
    fi
    # --verbose lines read "name (installed) < newest" (formulae) or "name (installed) != newest"
    # (casks); only such lines count, so a stray message is never taken for a package name.
    # A failed listing is a failed step: an empty list would otherwise read as "all current".
    # *_state: ok, failed (listing failed) or off (not checked this run).
    outdated_formulae=""; formula_versions=""; formula_pinned=""; formula_state="off"
    outdated_casks=""; cask_versions=""; cask_pinned=""; cask_state="off"; cask_latest=""
    if [ "$UPDATE_BREW" = 1 ]; then
      if formula_versions="$(brew outdated --formula --verbose 2>>"$REPORT.brew.log")"; then
        formula_state="ok"
        formula_versions="$(printf '%s\n' "$formula_versions" | brew_outdated_lines)"
        formula_pinned="$(printf '%s\n' "$formula_versions" | brew_pinned_names)"
        outdated_formulae="$(printf '%s\n' "$formula_versions" | brew_unpinned_lines | awk '{ print $1 }')"
      else
        listing_failed "$?" "brew outdated --formula" "$REPORT.brew.log"
        formula_state="failed"; formula_versions=""
        step_failed "brew outdated --formula 查詢失敗，這次不升級 formula（詳見 $REPORT.brew.log）"
      fi
    fi
    greedy=""
    if [ "$UPDATE_BREW_CASKS" = 1 ] && [ "$(uname -s)" = "Darwin" ]; then
      [ "$CASK_GREEDY" = 1 ] && greedy="--greedy"
      if cask_versions="$(brew outdated --cask $greedy --verbose 2>>"$REPORT.brew.log")"; then
        cask_state="ok"
        cask_versions="$(printf '%s\n' "$cask_versions" | brew_outdated_lines)"
        cask_pinned="$(printf '%s\n' "$cask_versions" | brew_pinned_names)"
        # Casks with `version :latest` ("name (latest) != latest") have no version to compare: --greedy
        # reinstalls them every week, so the report says reinstalled, not upgraded.
        cask_latest="$(printf '%s\n' "$cask_versions" | awk '/ != latest$/ { print $1 }')"
        outdated_casks="$(printf '%s\n' "$cask_versions" | brew_unpinned_lines | awk '{ print $1 }')"
      else
        listing_failed "$?" "brew outdated --cask" "$REPORT.brew.log"
        cask_state="failed"; cask_versions=""
        step_failed "brew outdated --cask 查詢失敗，這次不升級 cask（詳見 $REPORT.brew.log）"
      fi
    fi
    for kind in formula cask; do
      if [ "$kind" = formula ]; then
        state="$formula_state"; names="$outdated_formulae"; pinned="$formula_pinned"
      else
        state="$cask_state"; names="$outdated_casks"; pinned="$cask_pinned"
      fi
      case "$state" in
        ok) wuc_say "落後的 ${kind}：$(printf '%s\n' "$names" | count_lines) 個${pinned:+（另有被釘住、不升級的：${pinned}）}" ;;
        failed) wuc_say "落後的 ${kind}：查不到（見上面的失敗步驟）" ;;
        *) wuc_say "落後的 ${kind}：這次沒有檢查（設定關閉或不是 macOS）" ;;
      esac
    done
    wuc_say ""
    [ -n "$formula_versions" ] && wuc_say '```' && wuc_say "$formula_versions" && wuc_say '```' && wuc_say ""
    [ -n "$cask_versions" ] && wuc_say '```' && wuc_say "$cask_versions" && wuc_say '```' && wuc_say ""
    note_versions formula "$(printf '%s\n' "$formula_versions" | brew_unpinned_lines)"
    note_versions cask "$(printf '%s\n' "$cask_versions" | brew_unpinned_lines)"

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
      case "$sha" in ''|no_check) wuc_log "$token has no published checksum; letting brew fetch it"; return 1 ;; esac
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
        wuc_log "$token: resumable download attempt $attempt"
        curl --location --fail --retry 5 --retry-delay 5 --retry-all-errors \
             --speed-time 120 --speed-limit 1024 \
             --continue-at - --output "$part" "$url" && break
        sleep 15
      done
      [ -f "$part" ] && [ "$(file_size "$part")" -eq "$total" ] || return 1
      got="$(shasum -a 256 "$part" | awk '{print $1}')"
      if [ "$got" != "$sha" ]; then
        wuc_log "$token: checksum mismatch, discarding pre-fetch"
        rm -f "$part"
        return 1
      fi
      mv "$part" "$cache"
      return 0
    }

    # The process name of an installed app is its CFBundleExecutable, which can differ from the app's
    # name (LibreOffice.app runs as soffice); falls back to the app name when the plist is unreadable.
    # $1 is the app as brew lists it: a name ("Foo.app", looked up in /Applications and ~/Applications)
    # or the full path it was installed to.
    app_process_name() {
      local app="$1" base="${1##*/}" plist exe
      for plist in "$app/Contents/Info.plist" "/Applications/$base/Contents/Info.plist" \
                   "$HOME/Applications/$base/Contents/Info.plist"; do
        case "$plist" in /*) ;; *) continue ;; esac
        [ -f "$plist" ] || continue
        exe="$(plutil -extract CFBundleExecutable raw -o - "$plist" 2>/dev/null </dev/null)" && [ -n "$exe" ] \
          && { printf '%s\n' "$exe"; return 0; }
      done
      printf '%s\n' "${base%.app}"
    }

    # Quit any running GUI app that belongs to the cask; remember it for reopening.
    quit_apps_for_cask() {
      local token="$1" app name proc waited
      while IFS= read -r app; do
        [ -n "$app" ] || continue
        name="${app##*/}"; name="${name%.app}"
        proc="$(app_process_name "$app")"
        if pgrep -x "$proc" >/dev/null 2>&1 </dev/null; then
          wuc_log "quitting $name for cask $token"
          QUIT_SENT="${QUIT_SENT}${name}"$'\t'"${proc}"$'\n'
          osascript -e "tell application \"$name\" to quit" >/dev/null 2>&1 </dev/null
          waited=0
          while pgrep -x "$proc" >/dev/null 2>&1 </dev/null && [ "$waited" -lt "$APP_QUIT_TIMEOUT" ]; do
            sleep 2; waited=$((waited + 2))
          done
          if pgrep -x "$proc" >/dev/null 2>&1 </dev/null; then
            step_warned "$name 沒有在 ${APP_QUIT_TIMEOUT} 秒內關閉，跳過 ${token}，不強制結束"
            return 1
          fi
          REOPEN_APPS+=("$name")
        fi
      # An app installed under another name has a target: brew's JSON puts the installed path next to the
      # list (app: [Foo.app], target: /Applications/Foo.app) and the stanza's own target inside it
      # (app: [Foo.app, {target: Bar.app}]). Printed: that target, else the name in the download.
      done < <(brew info --cask --json=v2 "$token" 2>/dev/null | python3 -c "
import os, sys, json
for artifact in json.load(sys.stdin)['casks'][0].get('artifacts', []):
    apps = artifact.get('app') if isinstance(artifact, dict) else None
    if not isinstance(apps, list):
        continue
    target = artifact.get('target')
    if not isinstance(target, str) or not target.endswith('.app'):
        target = next((a['target'] for a in apps if isinstance(a, dict) and isinstance(a.get('target'), str)), None)
    if target:
        print(os.path.expanduser(target))
    else:
        for app in apps:
            if isinstance(app, str):
                print(app)
")
      return 0
    }

    if applying; then
      if [ -n "$outdated_formulae" ]; then
        # Without names, as before: brew upgrades every outdated formula with its dependencies and
        # leaves the pinned ones alone. "Not upgrading" lines (other than the pinned note) are warnings.
        log_start="$(brew_log_size)"
        if brew upgrade --formula >>"$REPORT.brew.log" 2>&1; then
          wuc_say "- ✅ formula 已升級"
          skipped="$(brew_skipped_since "$log_start")"
          if [ -n "$skipped" ]; then
            step_warned "brew 有 formula 沒有升級：$(printf '%s\n' "$skipped" | head -n 3 | tr '\n' ' ')（詳見 $REPORT.brew.log）"
            note_leftovers formula "brew 沒有升級" "$outdated_formulae" brew_formulae_still_outdated
          else
            note_unchanged formula brew "$outdated_formulae" brew_formulae_still_outdated "$REPORT.brew.log"
          fi
        else
          step_failed "formula 升級失敗，詳見 $REPORT.brew.log"
          note_leftovers formula "formula 升級失敗" "$outdated_formulae" brew_formulae_still_outdated
        fi
      fi
      for token in $outdated_casks; do
        [ "$PREFETCH_CASKS" = 1 ] && { prefetch_cask "$token" || wuc_log "$token: pre-fetch skipped; brew will download it"; }
        if [ "$QUIT_AND_REOPEN_APPS" = 1 ] && ! quit_apps_for_cask "$token"; then
          step_failed "$token 因為 App 無法正常關閉而略過"
          not_upgraded cask "$token" "App 關不掉，略過"
          continue
        fi
        log_start="$(brew_log_size)"
        if brew upgrade --cask $greedy "$token" >>"$REPORT.brew.log" 2>&1; then
          skipped="$(brew_skipped_since "$log_start")"
          if [ -n "$skipped" ]; then
            # For example a disabled cask: brew says "Not upgrading" and still exits 0.
            step_warned "cask ${token} 沒有升級：$(printf '%s\n' "$skipped" | head -n 1)（詳見 $REPORT.brew.log）"
            not_upgraded cask "$token" "brew 沒有升級"
          else
            if printf '%s\n' "$cask_latest" | grep -qxF -- "$token"; then
              wuc_say "- ✅ cask $token 已重新安裝（:latest，沒有版本可比）"
            else
              wuc_say "- ✅ cask $token 已升級"
            fi
          fi
        else
          step_failed "cask $token 升級失敗，詳見 $REPORT.brew.log"
          not_upgraded cask "$token" "升級失敗"
        fi
      done
      for name in "${REOPEN_APPS[@]:-}"; do
        [ -n "$name" ] || continue
        REOPENED="${REOPENED}${name}"$'\n'
        if open -a "$name" >/dev/null 2>&1; then
          wuc_say "- ↩️ 已重新開啟 $name"
        else
          step_warned "升級前關掉的 ${name} 沒能重新開啟，請手動打開"
        fi
      done
    fi
  else
    listing_failed 127 "brew" ""
    step_failed "找不到 brew"
  fi
  wuc_say ""
fi

# --------------------------------------------------------------------- npm ---
if [ "$UPDATE_NPM" = 1 ]; then
  wuc_say "## npm 全域套件"
  wuc_say ""
  if command -v npm >/dev/null 2>&1; then
    # npm outdated exits 1 whenever something is outdated, so its exit code cannot tell an
    # error apart; on an error (offline registry, broken npm) it prints {"error": {...}} instead.
    # Anything but a clean package list fails the step, so no error key is ever installed.
    npm_json="$(npm -g outdated --json 2>>"$REPORT.npm.log")"; npm_rc=$?
    npm_parsed="$(printf '%s' "$npm_json" | python3 -c "$NPM_OUTDATED_PARSER" "$npm_rc" 2>>"$REPORT.npm.log")"
    npm_parse_rc=$?
    # "ok" rows are installed; "skip" rows (latest would go backwards, or an npm link folder) are not.
    npm_outdated="$(printf '%s\n' "$npm_parsed" | awk -F '\t' '$1 == "ok" { print $2 }')"
    npm_skipped="$(printf '%s\n' "$npm_parsed" | awk -F '\t' '$1 == "skip" { print $2 "\t" $3 }')"
    if [ "$npm_parse_rc" -ne 0 ]; then
      listing_failed "$npm_rc" "npm -g outdated --json" "$REPORT.npm.log"
      npm_outdated=""
      step_failed "npm -g outdated 查詢失敗，這次不升級 npm 套件（詳見 $REPORT.npm.log）"
    elif [ -n "$npm_outdated" ] || [ -n "$npm_skipped" ]; then
      note_versions npm "$npm_outdated"
      wuc_say '```'
      [ -n "$npm_outdated" ] && wuc_say "$npm_outdated"
      [ -n "$npm_skipped" ] && wuc_say "$(printf '%s\n' "$npm_skipped" | awk -F '\t' '{ print $1 "  （不升級）" }')"
      wuc_say '```'; wuc_say ""
      while IFS="$(printf '\t')" read -r shown reason; do
        [ -n "$shown" ] || continue
        step_warned "npm ${shown%% *} 不升級：${reason}（${shown#* }）"
      done <<<"$npm_skipped"
      if applying && [ -n "$npm_outdated" ]; then
        allow=(); [ -n "$NPM_ALLOW_SCRIPTS" ] && allow=(--allow-scripts="$NPM_ALLOW_SCRIPTS")
        while IFS= read -r line; do
          pkg="${line%% *}"
          [ -n "$pkg" ] || continue
          npm_out="$(npm install -g "${allow[@]+"${allow[@]}"}" "$pkg@latest" 2>&1 </dev/null)"
          npm_rc=$?
          printf '%s\n' "$npm_out" >>"$REPORT.npm.log"
          if [ "$npm_rc" -eq 0 ]; then
            wuc_say "- ✅ $pkg 已升級"
            blocked="$(printf '%s\n' "$npm_out" | awk '/install scripts blocked/{f=1;next} f&&/^npm warn install-scripts   [^ ]/{print $4} f&&!/^npm warn install-scripts/{f=0}' | sort -u | tr '\n' ' ')"
            if [ -n "$blocked" ]; then
              step_warned "$pkg 的安裝腳本仍被擋：${blocked}（確認可信後加進設定檔的 NPM_ALLOW_SCRIPTS 再重跑）"
            fi
          else
            step_failed "npm $pkg 升級失敗，詳見 $REPORT.npm.log"
            not_upgraded npm "$pkg" "升級失敗"
          fi
        done <<<"$npm_outdated"
      fi
    else
      wuc_say "全部已是最新。"
    fi
  else
    listing_failed 127 "npm" ""
    step_failed "找不到 npm"
  fi
  wuc_say ""
fi

# ---------------------------------------------------------------------- uv ---
if [ "$UPDATE_UV" = 1 ]; then
  wuc_say "## uv 工具與 Python"
  wuc_say ""
  if command -v uv >/dev/null 2>&1; then
    if uv_list="$(uv tool list --outdated 2>>"$REPORT.uv.log")"; then
      # Lines starting with "-" are a tool's executables, not tools.
      uv_outdated="$(printf '%s\n' "$uv_list" | grep -v '^-' | grep . || true)"
      if [ -n "$uv_outdated" ]; then
        wuc_say '```'; wuc_say "$uv_outdated"; wuc_say '```'
        note_versions uv "$uv_outdated"
      else
        wuc_say "uv 工具全部已是最新。"
      fi
    else
      listing_failed "$?" "uv tool list --outdated" "$REPORT.uv.log"
      step_failed "uv tool list --outdated 查詢失敗，看不到哪些工具落後（詳見 $REPORT.uv.log）"
    fi
    wuc_say ""
    if applying; then
      if uv tool upgrade --all >>"$REPORT.uv.log" 2>&1; then
        wuc_say "- ✅ uv 工具已升級"
        note_unchanged uv uv "$(printf '%s\n' "${uv_outdated:-}" | awk 'NF { print $1 }')" uv_tools_still_outdated \
          "$REPORT.uv.log"
      else
        step_failed "uv tool upgrade 失敗，詳見 $REPORT.uv.log"
        note_leftovers uv "uv tool upgrade 失敗" "$(printf '%s\n' "${uv_outdated:-}" | awk 'NF { print $1 }')" \
          uv_tools_still_outdated
      fi
      if [ "$UPDATE_UV_PYTHON" = 1 ]; then
        # Upgrade each minor series that uv itself installed, in place; venvs follow the symlink.
        # --managed-python matters: without it the list also shows macOS's and Homebrew's Pythons, and
        # `uv python upgrade` for such a series installs a new uv copy instead of upgrading anything.
        if uv_pythons="$(uv python list --only-installed --managed-python 2>>"$REPORT.uv.log")"; then
          # Plain builds only ("cpython-3.14.2-macos-..."). A variant ("cpython-3.14.2+freethreaded-...",
          # "+debug") is not its plain series: `uv python upgrade 3.14` would install a plain 3.14 next to it.
          py_series="$(printf '%s\n' "$uv_pythons" \
                       | awk '{print $1}' | sed -n 's/^cpython-\([0-9]*\.[0-9]*\)\.[0-9][^+-]*-.*/\1/p' | sort -u)"
          py_variants="$(printf '%s\n' "$uv_pythons" | awk '{print $1}' \
                         | sed -n 's/^cpython-\([0-9]*\.[0-9]*\)\.[0-9][^+-]*\(+[^-]*\)-.*/\1\2/p' | sort -u \
                         | awk 'NF { printf "%s%s", (n++ ? "、" : ""), $0 }')"
          [ -n "$py_variants" ] && wuc_say "- ℹ️ uv Python 的變體不在這裡升級（只升級一般版本）：${py_variants}"
          if [ -n "$(printf '%s' "$uv_pythons" | tr -d '[:space:]')" ] && [ -z "$py_series" ] && [ -z "$py_variants" ]; then
            # Listed something, but not as "cpython-X.Y.Z-..." names: a changed uv output format.
            step_warned "uv python list 的內容看不懂，這次沒有升級 uv 的 Python（詳見 $REPORT.uv.log）"
            printf '%s\n' "$uv_pythons" >>"$REPORT.uv.log"
          fi
          while IFS= read -r series; do
            [ -n "$series" ] || continue
            if uv python upgrade "$series" >>"$REPORT.uv.log" 2>&1 </dev/null; then
              wuc_say "- ✅ uv Python $series 已檢查／升級"
            else
              step_failed "uv python upgrade $series 失敗"
            fi
          done <<<"$py_series"
        else
          step_failed "uv python list 查詢失敗，這次不升級 uv 的 Python（詳見 $REPORT.uv.log）"
        fi
      fi
    fi
  else
    listing_failed 127 "uv" ""
    step_failed "找不到 uv"
  fi
  wuc_say ""
fi

# ------------------------------------------------------ major versions ---
# Built from the outdated lists above (pinned packages and npm rows that are not installed left out).
# With --apply, a jump that this run did not install (failed, skipped, brew said "Not upgrading", or still
# listed after a batch that reported success) moves to the end with its reason, so only what really
# changed is up for reading release notes.
if [ "$UPDATE_BREW" = 1 ] || [ "$UPDATE_BREW_CASKS" = 1 ] || [ "$UPDATE_NPM" = 1 ] || [ "$UPDATE_UV" = 1 ]; then
  wuc_say "## 跨大版本（升級後要讀升級說明）"
  wuc_say ""
  majors="$({ printf '%s' "$NOT_UPGRADED" | awk 'NF { print "!held\t" $0 }'; printf '%s' "$VERSION_NOTES"; } | major_version_lines)"
  if [ -n "$majors" ]; then
    wuc_say "$majors"
  elif [ "$LISTINGS_FAILED" = 0 ]; then
    wuc_say "這次沒有跨大版本的更新。"
  fi
  [ "$LISTINGS_FAILED" = 1 ] && step_warned "有落後清單查詢失敗或找不到套件管理器（見上面的失敗步驟），這一節不完整"
  wuc_say ""
fi

# ------------------------------------------------- your own installers ---
if [ "${#EXTRA_INSTALLERS[@]}" -gt 0 ]; then
  wuc_say "## 自訂安裝器"
  wuc_say ""
  for entry in "${EXTRA_INSTALLERS[@]}"; do
    label="${entry%%|*}"; cmd="${entry#*|}"
    if applying; then
      if wuc_limited "$INSTALLER_TIMEOUT" "$REPORT.installers.log" eval "$cmd"; then
        wuc_say "- ✅ $label"
      elif [ "$WUC_TIMED_OUT" = 1 ]; then
        printf '[weekly-update] %s：逾時（%s 秒），已停止\n' "$label" "$INSTALLER_TIMEOUT" >>"$REPORT.installers.log"
        step_failed "$label 逾時（${INSTALLER_TIMEOUT} 秒）已停止，詳見 $REPORT.installers.log"
      else
        step_failed "$label 失敗，詳見 $REPORT.installers.log"
      fi
    else
      wuc_say "- （dry-run：不執行）$label"
    fi
  done
  wuc_say ""
fi

# ------------------------------------------------ report-only versions ---
# Tools that brew, npm and uv do not manage: installed against newest, in both modes (and with
# --quick: read-only lookups), never installed here. The command prints one line on standard output;
# exit 0 = current, 1 = a newer release exists (listed, not counted), anything else = could not check
# (a warning). Exit 1 with nothing on standard output is a crash (for example bash's "unbound variable"
# or a Python traceback, which go to standard error), so it counts as could not check too.
# Runs after the installers, so an --apply report shows what they left behind.
if [ "${#STATUS_COMMANDS[@]}" -gt 0 ]; then
  wuc_say "## 其他工具的版本（只回報）"
  wuc_say ""
  status_err="$(mktemp "${TMPDIR:-/tmp}/weekly-update-status.XXXXXX")" || status_err="/dev/null"
  for entry in "${STATUS_COMMANDS[@]}"; do
    [ -n "$entry" ] || continue
    label="${entry%%|*}"; cmd="${entry#*|}"
    out="$(wuc_limited "$STATUS_TIMEOUT" "" eval "$cmd" 2>"$status_err")"; rc=$?
    out="$(printf '%s\n' "$out" | awk 'NF { print; exit }')"
    err="$(awk 'NF { last = $0 } END { print last }' "$status_err" 2>/dev/null)"
    # 124 is a stop by the time limit (wuc_limited ran in the command substitution, so only its code is here).
    [ "$rc" -eq 124 ] && limits_on && [ "$STATUS_TIMEOUT" != 0 ] && { out=""; err="逾時（${STATUS_TIMEOUT} 秒）已停止，查不到版本"; }
    case "$rc" in
      0) wuc_say "- ✅ ${label}：${out:-${err:-已是最新}}" ;;
      1) if [ -n "$out" ]; then
           wuc_say "- 🆕 ${label}：${out}"
         else
           step_warned "${label}：查不到版本（指令出錯：${err:-沒有輸出}）"
         fi ;;
      *) step_warned "${label}：${out:-${err:-查不到版本}}" ;;
    esac
  done
  [ "$status_err" = /dev/null ] || rm -f "$status_err"
  wuc_say ""
fi

# ------------------------------------------------------------ verification ---
wuc_say "## 驗證"
wuc_say ""
# Restarts and checks run in a subshell, like the installers: an `exit` or a `trap ... EXIT` inside a
# config function, or a forgotten argument under set -u, then ends only that one step (counted as
# its result), never the whole run, its report or its lock. Global variables are still readable.
if applying; then
  for entry in "${RESTART_COMMANDS[@]:-}"; do
    [ -n "$entry" ] || continue
    label="${entry%%|*}"; cmd="${entry#*|}"
    if wuc_limited "$CHECK_TIMEOUT" "$REPORT.checks.log" eval "$cmd"; then
      wuc_say "- ↻ 已重啟：$label"
    elif [ "$WUC_TIMED_OUT" = 1 ]; then
      printf '[weekly-update] %s：逾時（%s 秒），已停止\n' "$label" "$CHECK_TIMEOUT" >>"$REPORT.checks.log"
      step_failed "重啟失敗：${label}（逾時 ${CHECK_TIMEOUT} 秒，已停止）"
    else
      step_failed "重啟失敗：$label"
    fi
  done
fi
# A check stopped by its time limit says so in the report and in the step log.
check_timeout_note() {
  [ "$WUC_TIMED_OUT" = 1 ] || return 0
  printf '[weekly-update] %s：逾時（%s 秒），已停止\n' "$1" "$CHECK_TIMEOUT" >>"$REPORT.checks.log"
  printf '逾時 %s 秒，已停止；' "$CHECK_TIMEOUT"
}

[ "$QUICK" = 1 ] && [ "${#CHECKS[@]}" -gt 0 ] && wuc_say "- ⏭️ --quick：略過 ${#CHECKS[@]} 項 CHECKS"
for entry in "${CHECKS[@]:-}"; do
  [ "$QUICK" = 1 ] && break
  [ -n "$entry" ] || continue
  label="${entry%%|*}"; cmd="${entry#*|}"
  warn_only=0
  case "$label" in warn:*) warn_only=1; label="${label#warn:}" ;; esac
  if wuc_limited "$CHECK_TIMEOUT" "$REPORT.checks.log" eval "$cmd"; then
    wuc_say "- ✅ $label"
  elif [ "$warn_only" = 1 ]; then
    step_warned "${label}（$(check_timeout_note "$label")詳見 $REPORT.checks.log）"
  else
    step_failed "${label}（$(check_timeout_note "$label")詳見 $REPORT.checks.log）"
  fi
done

# A Homebrew Python minor-version switch can leave python3 pointing at macOS's 3.9,
# which breaks scripts that need tomllib or PyYAML. Report it; never fix it silently.
# /usr/bin/python3 is macOS's built-in only on macOS; on Linux it is the normal system Python.
if [ -n "$PYTHON_MIN" ]; then
  py3="$(command -v python3 2>/dev/null)"
  py3_ver="$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null)"
  need_major="${PYTHON_MIN%%.*}"; need_minor="${PYTHON_MIN#*.}"
  macos_builtin=0
  [ "$py3" = "/usr/bin/python3" ] && [ "$(uname -s)" = "Darwin" ] && macos_builtin=1
  if [ "$macos_builtin" = 1 ] || ! python3 -c "import sys; sys.exit(sys.version_info < ($need_major, $need_minor))" 2>/dev/null; then
    step_failed "python3 指到 ${py3:-（找不到）}（${py3_ver:-?}），低於 $PYTHON_MIN 或是系統內建版；先 brew install python，再補需要的套件"
  else
    missing=""
    for mod in $PYTHON_MODULES; do
      python3 -c "import $mod" 2>/dev/null || missing="$missing $mod"
    done
    if [ -n "$missing" ]; then
      step_failed "python3 $py3_ver 缺少模組：$missing"
    else
      wuc_say "- ✅ python3 是 ${py3_ver}（${py3}）${PYTHON_MODULES:+，模組 $PYTHON_MODULES 可用}"
    fi
  fi
fi

[ "$CHECK_CLAUDE_MCP" = 1 ] && [ "$QUICK" = 1 ] && wuc_say "- ⏭️ --quick：略過 Claude MCP 連線檢查"
if [ "$CHECK_CLAUDE_MCP" = 1 ] && [ "$QUICK" != 1 ] && ! command -v claude >/dev/null 2>&1; then
  step_warned "設定要檢查 Claude MCP，但找不到 claude 指令，這次沒有檢查（沒裝 Claude Code 就設 CHECK_CLAUDE_MCP=0）"
fi
if [ "$CHECK_CLAUDE_MCP" = 1 ] && [ "$QUICK" != 1 ] && command -v claude >/dev/null 2>&1; then
  # A list that cannot be produced would otherwise read as "0 connected, 0 failed" and pass.
  if mcp_list="$(wuc_limited "$MCP_LIST_TIMEOUT" "" claude mcp list 2>>"$REPORT.checks.log")"; then
    claude_ok="$(printf '%s' "$mcp_list" | grep -cE '✔|✓' || true)"
    claude_bad="$(printf '%s' "$mcp_list" | grep -cE '✘|✗' || true)"
    # Servers in neither state, for example "! Needs authentication": "name: target - status".
    mcp_other="$(printf '%s\n' "$mcp_list" | awk '/ - / && !/✔|✓|✘|✗/ {
      name = $0; sub(/: .*/, "", name); state = $0; sub(/.* - /, "", state); print name "（" state "）" }')"
    other_count="$(printf '%s' "$mcp_other" | grep -c . || true)"
    wuc_say "- Claude MCP：$claude_ok 個連線正常，$claude_bad 個失敗，$other_count 個是其他狀態"
    [ "${claude_bad:-0}" -gt 0 ] && step_failed "有 Claude MCP 連線失敗"
    # Servers set up on this computer are expected to connect; claude.ai connectors are account
    # choices (some are left signed out on purpose), so they are listed without a warning.
    local_other="$(printf '%s\n' "$mcp_other" | awk 'NF && !/^claude\.ai / { printf "%s%s", (n++ ? "、" : ""), $0 }')"
    account_other="$(printf '%s\n' "$mcp_other" | awk '/^claude\.ai / { printf "%s%s", (n++ ? "、" : ""), $0 }')"
    [ -n "$local_other" ] && step_warned "本機設定的 MCP 沒有連上：${local_other}"
    [ -n "$account_other" ] && wuc_say "- ℹ️ claude.ai 連接器沒有連上（只回報）：${account_other}"
  else
    mcp_rc=$?
    printf '[weekly-update] claude mcp list exited %s\n' "$mcp_rc" >>"$REPORT.checks.log"
    if [ "$mcp_rc" -eq 124 ] && limits_on && [ "$MCP_LIST_TIMEOUT" != 0 ]; then
      step_failed "claude mcp list 逾時（${MCP_LIST_TIMEOUT} 秒）已停止，這次沒有檢查到 MCP 連線（詳見 $REPORT.checks.log）"
    else
      step_failed "claude mcp list 執行失敗，這次沒有檢查到 MCP 連線（詳見 $REPORT.checks.log）"
    fi
  fi
fi
wuc_say ""

# ---------------------------------------------------------------- versions ---
wuc_say "## 現在的版本"
wuc_say ""
wuc_say '```'
version_timeouts=""
for c in $VERSION_COMMANDS; do
  if command -v "$c" >/dev/null 2>&1; then
    ver="$(wuc_limited "$VERSION_TIMEOUT" "" wuc_with_stderr "$c" --version 2>&1)"; rc=$?
    if [ "$rc" -eq 124 ] && limits_on && [ "$VERSION_TIMEOUT" != 0 ]; then
      ver="逾時（${VERSION_TIMEOUT} 秒）已停止，查不到版本"
      version_timeouts="${version_timeouts:+${version_timeouts}、}${c}"
    fi
    wuc_say "$(printf '%-10s %s' "$c" "$(printf '%s\n' "$ver" | head -1)")"
  fi
done
wuc_say '```'
[ -n "$version_timeouts" ] && step_failed "版本查詢逾時（${VERSION_TIMEOUT} 秒）：${version_timeouts}"
wuc_say ""
wuc_say "失敗步驟：${FAILURES}／警告：$WARNINGS"

# Step logs that stayed empty and that the report never points to are this run's own files; drop them.
for step_log in "$REPORT".*.log; do
  [ -f "$step_log" ] && [ ! -s "$step_log" ] && ! grep -qF "$step_log" "$REPORT" && rm -f "$step_log"
done
printf '%s\n' "$REPORT"
[ "$FAILURES" -eq 0 ] || exit 1
AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_SCRIPTS_WEEKLY_UPDATE_CHECK_SH_35426F08C8
chmod +x "{{SYNC_ROOT}}/skills/weekly-update-check/scripts/weekly_update_check.sh"

# weekly-update-check/scripts/tests/test_repeat_warnings.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/weekly-update-check/scripts/tests/test_repeat_warnings.py")"
cat > "{{SYNC_ROOT}}/skills/weekly-update-check/scripts/tests/test_repeat_warnings.py" <<'AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_SCRIPTS_TESTS_TEST_REPEAT_WARNINGS_PY_EC4B7B02FF'
"""Tests for scripts/repeat_warnings.py (new warnings versus ones repeated from earlier weeks)."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "repeat_warnings.py"

EDGE = "- ⚠️ 語音合成檢查（失敗時會落到本機聲音）（詳見 /tmp/reports/{stamp}-apply.md.checks.log）"
PIN = "- ⚠️ demo-tool 已裝 1.{n}.0，比 latest 1.{n}.1 新，沒有更換"
FAILED = "- ⛔ 檢查失敗：快照還原"


def report(*lines):
    return "\n".join(["# 每週更新檢查", "", "## npm 全域套件", "", "- ✅ 已是最新", "", "## 驗證", "", *lines, "",
                      "失敗步驟：0／警告：0", ""])


class RepeatWarningsTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, stamp, *lines, mode="apply"):
        text = report(*[line.format(stamp=stamp, n=int(stamp[6:8])) for line in lines])
        (self.dir / f"{stamp}-{mode}.md").write_text(text, encoding="utf-8")

    def run_script(self, *extra):
        return subprocess.run([sys.executable, str(SCRIPT), "--report-dir", str(self.dir), *extra],
                              capture_output=True, text=True, timeout=60)

    def test_first_report_has_only_new_lines(self):
        self.write("20261206-040000", EDGE)
        res = self.run_script()
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("earlier_weeks=0", res.stdout)
        self.assertIn("NEW    ⚠️ [驗證] 語音合成檢查（失敗時會落到本機聲音）", res.stdout)
        self.assertNotIn("詳見", res.stdout)
        self.assertIn("SUMMARY new=1 repeated=0 escalate=0", res.stdout)

    def test_repeat_counts_weeks_in_a_row_and_escalates_at_three(self):
        self.write("20261206-040000", EDGE)
        self.write("20261213-040000", EDGE, PIN)
        self.write("20261220-040000", EDGE, PIN, FAILED)
        res = self.run_script()
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("REPEAT weeks=3 since=2026-12-06 escalate=yes ⚠️ [驗證] 語音合成檢查", res.stdout)
        # the version numbers in the line changed week to week; it is still the same warning
        self.assertIn("REPEAT weeks=2 since=2026-12-13 escalate=no ⚠️ [驗證] demo-tool 已裝 1.20.0", res.stdout)
        self.assertIn("NEW    ⛔ [驗證] 檢查失敗：快照還原", res.stdout)
        self.assertIn("SUMMARY new=1 repeated=2 escalate=1", res.stdout)
        self.assertIn("escalate=yes ⚠️ [驗證] demo-tool", self.run_script("--escalate-weeks", "2").stdout)

    def test_a_week_without_the_warning_restarts_the_count(self):
        self.write("20261206-040000", EDGE)
        self.write("20261213-040000", PIN)
        self.write("20261220-040000", EDGE)
        self.assertIn("NEW    ⚠️ [驗證] 語音合成檢查", self.run_script().stdout)

    def test_same_week_counts_once_and_dry_runs_are_left_out(self):
        self.write("20261213-040000", EDGE)
        self.write("20261214-090000", EDGE)       # Monday of the next ISO week
        self.write("20261216-090000", EDGE)       # same week as the 14th: a manual rerun
        self.write("20261217-090000", PIN, mode="dry-run")
        res = self.run_script()
        self.assertIn("20261216-090000-apply.md earlier_weeks=1", res.stdout)
        self.assertIn("REPEAT weeks=2 since=2026-12-13", res.stdout)
        any_mode = self.run_script("--mode", "any").stdout
        self.assertIn("20261217-090000-dry-run.md", any_mode)
        self.assertIn("NEW    ⚠️ [驗證] demo-tool", any_mode)

    def test_same_text_under_another_heading_is_a_different_warning(self):
        self.write("20261206-040000", EDGE)
        (self.dir / "20261213-040000-apply.md").write_text(
            "# 每週更新檢查\n\n## 自訂安裝器\n\n" + EDGE.format(stamp="x") + "\n", encoding="utf-8")
        self.assertIn("NEW    ⚠️ [自訂安裝器] 語音合成檢查", self.run_script().stdout)

    def test_no_report_and_bad_arguments(self):
        res = self.run_script()
        self.assertEqual(res.returncode, 2)
        self.assertIn("no apply report found", res.stderr)
        self.write("20261206-040000", EDGE)
        self.assertEqual(self.run_script("--escalate-weeks", "1").returncode, 2)

    def test_whole_numbers_and_names_after_at_keep_warnings_apart(self):
        node = "- ⛔ brew upgrade node@{v} 失敗（結束碼 1）"
        self.write("20261206-040000", node.format(v=22), "- ⚠️ python@3.12 沒有升級", "- ⚠️ 3 個套件沒有升級")
        self.write("20261213-040000", node.format(v=24), "- ⚠️ python@3.13 沒有升級", "- ⚠️ 5 個套件沒有升級",
                   "- ⚠️ demo 1.2.3 於 2026-12-13 04:00:07 檢查逾時（log 20261213-040000）")
        self.write("20261220-040000", node.format(v=24), "- ⚠️ python@3.13 沒有升級", "- ⚠️ 5 個套件沒有升級",
                   "- ⚠️ demo v1.3.0-rc1 於 2026-12-20 04:01:12 檢查逾時（log 20261220-040103）")
        res = self.run_script()
        self.assertEqual(res.returncode, 0, res.stderr)
        # node@22 failed two weeks ago; node@24 is another package and has failed for two weeks, not three
        self.assertIn("REPEAT weeks=2 since=2026-12-13 escalate=no ⛔ [驗證] brew upgrade node@24 失敗", res.stdout)
        self.assertIn("REPEAT weeks=2 since=2026-12-13 escalate=no ⚠️ [驗證] python@3.13 沒有升級", res.stdout)
        self.assertIn("REPEAT weeks=2 since=2026-12-13 escalate=no ⚠️ [驗證] 5 個套件沒有升級", res.stdout)
        # a version, a date, a time and a log stamp changed; still the same warning
        self.assertIn("REPEAT weeks=2 since=2026-12-13 escalate=no ⚠️ [驗證] demo v1.3.0-rc1 於", res.stdout)
        self.assertIn("SUMMARY new=0 repeated=4 escalate=0", res.stdout)

    def test_a_missed_week_ends_the_run_of_weeks(self):
        self.write("20261115-040000", EDGE)
        self.write("20261122-040000", EDGE)
        # nothing ran on 11-29
        self.write("20261206-040000", EDGE)
        self.write("20261213-040000", EDGE)
        self.write("20261220-040000", EDGE)
        res = self.run_script()
        self.assertIn("earlier_weeks=4", res.stdout)
        self.assertIn("REPEAT weeks=3 since=2026-12-06 escalate=yes ⚠️ [驗證] 語音合成檢查", res.stdout)

    def test_several_reports_within_days_are_not_several_weeks(self):
        self.write("20261213-040000", EDGE)
        for stamp in ("20261214-090000", "20261215-090000", "20261217-090000", "20261219-230000", "20261220-040000"):
            self.write(stamp, EDGE)  # reruns in the week that ends with the scheduled run on the 20th
        res = self.run_script()
        self.assertIn("20261220-040000-apply.md earlier_weeks=1", res.stdout)
        self.assertIn("REPEAT weeks=2 since=2026-12-13 escalate=no", res.stdout)
        # a run one day late still follows the week before it
        self.write("20261228-040000", EDGE)
        self.assertIn("REPEAT weeks=3 since=2026-12-13 escalate=yes", self.run_script().stdout)

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root can read every file")
    def test_report_that_cannot_be_read_is_a_message_not_a_traceback(self):
        self.write("20261206-040000", EDGE)
        self.write("20261213-040000", EDGE)
        self.write("20261220-040000", EDGE)
        newest, middle = self.dir / "20261220-040000-apply.md", self.dir / "20261213-040000-apply.md"
        newest.chmod(0)
        res = self.run_script()
        newest.chmod(0o600)
        self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
        self.assertIn("cannot read the newest report", res.stderr)
        self.assertNotIn("Traceback", res.stderr)
        self.assertEqual(res.stdout, "")
        middle.chmod(0)
        res = self.run_script()
        middle.chmod(0o600)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("earlier report could not be read", res.stderr)
        self.assertNotIn("Traceback", res.stderr)
        self.assertIn("NEW    ⚠️ [驗證] 語音合成檢查", res.stdout)  # cannot say it was there last week
        self.dir.chmod(0)
        res = self.run_script()
        self.dir.chmod(0o700)
        self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
        self.assertNotIn("Traceback", res.stderr)

    def test_reads_only(self):
        self.write("20261206-040000", EDGE)
        self.write("20261213-040000", EDGE)
        before = {p.name: (p.stat().st_mtime_ns, p.read_bytes()) for p in self.dir.iterdir()}
        self.run_script()
        self.assertEqual(before, {p.name: (p.stat().st_mtime_ns, p.read_bytes()) for p in self.dir.iterdir()})


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_SCRIPTS_TESTS_TEST_REPEAT_WARNINGS_PY_EC4B7B02FF

# weekly-update-check/scripts/tests/test_reports.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/weekly-update-check/scripts/tests/test_reports.py")"
cat > "{{SYNC_ROOT}}/skills/weekly-update-check/scripts/tests/test_reports.py" <<'AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_SCRIPTS_TESTS_TEST_REPORTS_PY_1BBD1AA34D'
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
import uuid


ENGINE = Path(os.environ.get("WEEKLY_UPDATE_ENGINE", Path(__file__).resolve().parents[1] / "weekly_update_check.sh"))
BASH = os.environ.get("BASH_BIN", "/bin/bash")

# The tests never run ENGINE itself: its three `brew shellenv` lines (macOS on Apple silicon and Intel,
# Linux) put the real Homebrew back in front of PATH. They run a copy without those lines (next to a copy
# of the example config, for --init-config), with a PATH of fake or guard commands plus the system
# folders, which hold no brew, npm or uv. A changed shellenv line stops the whole suite instead of
# running anything.
_COPY_DIR = tempfile.TemporaryDirectory()
RUN_ENGINE = Path(_COPY_DIR.name) / "skill" / "scripts" / "weekly_update_check.sh"
SHELLENV_LINES = 3


def setUpModule():
    text = ENGINE.read_text()
    shellenv = [line for line in text.splitlines() if "brew shellenv" in line and "eval" in line]
    if len(shellenv) != SHELLENV_LINES:
        raise RuntimeError("the engine's brew shellenv lines changed; update the test harness first")
    for line in shellenv:
        text = text.replace(line, ": # Homebrew PATH setup left out by the tests")
    if "brew shellenv" in text:
        raise RuntimeError("the engine copy still mentions brew shellenv")
    RUN_ENGINE.parent.mkdir(parents=True)
    RUN_ENGINE.write_text(text)
    assets = RUN_ENGINE.parents[1] / "assets"
    assets.mkdir()
    shutil.copy(ENGINE.parents[1] / "assets" / "weekly-update.example.conf", assets)


def tearDownModule():
    _COPY_DIR.cleanup()


SYSTEM_PATH = "/usr/bin:/bin:/usr/sbin:/sbin"

# bash prints "unbound variable" in English, or translated when its messages are localized (the bash 5
# from Homebrew does this on a Chinese system), so a guard on stderr has to know both.
UNBOUND = re.compile(r"unbound variable|未綁定的變數|未绑定的变量")

# Every config starts with this block, so a run never upgrades, restarts or contacts anything real, even
# when an argument check or the config loading is broken and the engine goes further than a test meant.
# EXTRA_PATH (filled in per test) puts guard or fake commands in front of the real brew, npm and uv.
SAFE_SETTINGS = (
    "UPDATE_BREW=0\nUPDATE_BREW_CASKS=0\nUPDATE_NPM=0\n"
    "UPDATE_UV=0\nUPDATE_UV_PYTHON=0\nQUIT_AND_REOPEN_APPS=0\nPREFETCH_CASKS=0\n"
    "CHECK_CLAUDE_MCP=0\nPYTHON_MODULES=''\nVERSION_COMMANDS=''\nPYTHON_MIN=''\n"
    "EXTRA_INSTALLERS=()\nRESTART_COMMANDS=()\nCHECKS=()\nSTATUS_COMMANDS=()\n"
)
GUARDED = ("brew", "npm", "uv", "claude", "osascript", "open", "pgrep", "launchctl", "curl", "node",
           "python-tools-python")

# Fake package managers for the failure paths. Each one appends its arguments to calls.log, so a
# test can prove what was (and was not) installed; nothing real is contacted or changed.
FAKE_BREW = r"""#!/bin/sh
echo "brew $*" >> "$FAKE_DIR/calls.log"
[ -n "${HOMEBREW_NO_AUTO_UPDATE:-}" ] && echo "brew $*" >> "$FAKE_DIR/no-auto-update.log"
case "$1" in
  update) [ -f "$FAKE_DIR/brew-update-fails" ] && { echo "Error: fake update failure" >&2; exit 1; }; exit 0 ;;
  outdated)
    [ -f "$FAKE_DIR/brew-outdated-fails" ] && { echo "Error: fake outdated failure" >&2; exit 1; }
    case "$*" in
      *--formula*)
        # After `brew upgrade --formula`: formula-after.txt (when present) is what is still outdated;
        # without it a failed upgrade left the list as it was and a successful one only the pinned formulae.
        if [ -f "$FAKE_DIR/upgraded-formula" ] && [ -f "$FAKE_DIR/recheck-fails" ]; then exit 1
        elif [ -f "$FAKE_DIR/upgraded-formula" ] && [ -f "$FAKE_DIR/formula-after.txt" ]; then cat "$FAKE_DIR/formula-after.txt"
        else
          if [ -f "$FAKE_DIR/formula.txt" ]; then cat "$FAKE_DIR/formula.txt"
          else printf '%s\n' "fake-node (26.15.0) < 27.0.1" "fake-lib (1.2.3, 1.2.4) < 1.2.5" "fake-uv (0.13.15) < 0.14.0" "fake-pinned (2.0) < 3.0 [pinned at 2.0]" "==> Fake notice"
          fi | if [ -f "$FAKE_DIR/upgraded-formula" ] && [ ! -f "$FAKE_DIR/brew-upgrade-fails" ]; then grep 'pinned at' || true; else cat; fi
        fi ;;
      *--cask*)
        if [ -f "$FAKE_DIR/cask.txt" ]; then cat "$FAKE_DIR/cask.txt"
        else printf '%s\n' "fake-app (1.5.30,6546) != 1.6.0,6289" "fake-font (latest) != latest"
        fi ;;
    esac
    exit 0 ;;
  info)
    for arg in "$@"; do token="$arg"; done
    if [ -f "$FAKE_DIR/caskinfo-$token.json" ]; then cat "$FAKE_DIR/caskinfo-$token.json"
    else echo '{"casks":[{"artifacts":[]}]}'
    fi
    exit 0 ;;
  upgrade)
    case "$*" in *--formula*) touch "$FAKE_DIR/upgraded-formula" ;; esac
    [ -f "$FAKE_DIR/upgrade-says.txt" ] && cat "$FAKE_DIR/upgrade-says.txt" >&2
    [ -f "$FAKE_DIR/brew-upgrade-fails" ] && exit 1
    case "$*" in *--cask*) [ -f "$FAKE_DIR/slow-upgrade" ] && sleep 20 ;; esac
    case "$*" in
      *fake-disabled*) echo "Warning: Not upgrading fake-disabled, it is disabled" >&2 ;;
      *fake-pinned-cask*) echo "Error: Not upgrading 1 pinned package:" >&2; exit 1 ;;
      *--formula*) [ -f "$FAKE_DIR/formula-pinned-note" ] && printf '%s\n' "Warning: Not upgrading 1 pinned package:" "fake-pinned 2.0" ;;
    esac
    exit 0 ;;
  --cache) echo "$FAKE_DIR/cache"; exit 0 ;;
esac
exit 0
"""
FAKE_NPM = r"""#!/bin/sh
echo "npm $*" >> "$FAKE_DIR/calls.log"
case "$*" in
  *outdated*)
    [ -f "$FAKE_DIR/npm-none" ] && { printf '{}\n'; exit 0; }
    [ -f "$FAKE_DIR/npm-empty-error" ] && { echo "npm error code EACCES" >&2; printf '{}\n'; exit 1; }
    [ -f "$FAKE_DIR/npm.json" ] && { cat "$FAKE_DIR/npm.json"; exit 1; }
    if [ -f "$FAKE_DIR/npm-outdated-error" ]; then
      printf '{\n  "error": {\n    "code": "ECONNREFUSED",\n    "summary": "fake",\n    "detail": "fake"\n  }\n}\n'
      exit 1
    fi
    printf '{"fake-cli":{"current":"15.39.0","wanted":"15.39.0","latest":"16.0.1"},"@scope/tool":{"current":"0.3.1","wanted":"0.3.1","latest":"0.3.2"}}\n'
    exit 1 ;;
  *install*)
    [ -f "$FAKE_DIR/install-reads-stdin" ] && cat >/dev/null
    [ -f "$FAKE_DIR/npm-install-fails" ] && exit 1; exit 0 ;;
esac
exit 0
"""
FAKE_UV = r"""#!/bin/sh
echo "uv $*" >> "$FAKE_DIR/calls.log"
case "$*" in
  "tool list --outdated")
    [ -f "$FAKE_DIR/uv-list-fails" ] && { echo "error: fake" >&2; exit 2; }
    if [ -f "$FAKE_DIR/upgraded-tools" ] && [ -f "$FAKE_DIR/recheck-fails" ]; then exit 2
    elif [ -f "$FAKE_DIR/upgraded-tools" ] && [ -f "$FAKE_DIR/tools-after.txt" ]; then cat "$FAKE_DIR/tools-after.txt"
    elif [ -f "$FAKE_DIR/upgraded-tools" ] && [ ! -f "$FAKE_DIR/uv-upgrade-fails" ]; then :
    elif [ -f "$FAKE_DIR/tools.txt" ]; then cat "$FAKE_DIR/tools.txt"
    else printf '%s\n' "fake-tool v0.19.2 [latest: 0.20.2]" "- fake-tool"
    fi ;;
  "tool upgrade --all") touch "$FAKE_DIR/upgraded-tools"; [ -f "$FAKE_DIR/uv-upgrade-fails" ] && exit 2 ;;
  "python list --only-installed --managed-python")
    [ -f "$FAKE_DIR/uv-python-list-fails" ] && { echo "error: fake" >&2; exit 2; }
    [ -f "$FAKE_DIR/uv-pythons.txt" ] && { cat "$FAKE_DIR/uv-pythons.txt"; exit 0; }
    printf '%s\n' "cpython-3.12.16-macos-aarch64-none    $FAKE_DIR/uv/cpython-3.12-macos-aarch64-none/bin/python3.12" \
                  "cpython-3.12.15-macos-aarch64-none    $FAKE_DIR/uv/cpython-3.12.15-macos-aarch64-none/bin/python3.12" ;;
  "python list --only-installed")
    printf '%s\n' "cpython-3.15.3-macos-aarch64-none     /opt/homebrew/bin/python3.15 -> ../Cellar/python@3.15/3.15.3/bin/python3.15" \
                  "cpython-3.12.16-macos-aarch64-none    $FAKE_DIR/uv/cpython-3.12-macos-aarch64-none/bin/python3.12" \
                  "cpython-3.9.6-macos-aarch64-none      /usr/bin/python3" ;;
  "python upgrade "*) [ -f "$FAKE_DIR/install-reads-stdin" ] && cat >/dev/null ;;
esac
exit 0
"""
FAKE_CLAUDE = r"""#!/bin/sh
case "$(cat "$FAKE_DIR/claude-mode" 2>/dev/null)" in
  crash) echo "fake crash" >&2; exit 1 ;;
  auth) printf '%s\n' "Checking MCP server health…" "" "a: x - ✔ Connected" "b: https://y - ! Needs authentication" \
          "claude.ai Fake Connector: https://z - ! Needs authentication" ;;
  account) printf '%s\n' "a: x - ✔ Connected" "claude.ai Fake Connector: https://z - ! Needs authentication" ;;
  *) printf '%s\n' "Checking MCP server health..." "" "a: x - ✓ Connected" "b: y - ✓ Connected" ;;
esac
"""
# A GUI app that is running until osascript asks it to quit (unless app-wont-quit is set).
FAKE_PGREP = r"""#!/bin/sh
echo "pgrep $*" >> "$FAKE_DIR/calls.log"
[ -f "$FAKE_DIR/app-quit" ] && exit 1
if [ -f "$FAKE_DIR/running-exe" ]; then [ "$2" = "$(cat "$FAKE_DIR/running-exe")" ]; exit $?; fi
exit 0
"""
FAKE_OSASCRIPT = r"""#!/bin/sh
echo "osascript $*" >> "$FAKE_DIR/calls.log"
[ -f "$FAKE_DIR/app-wont-quit" ] || touch "$FAKE_DIR/app-quit"
exit 0
"""
FAKE_OPEN = r"""#!/bin/sh
echo "open $*" >> "$FAKE_DIR/calls.log"
[ -f "$FAKE_DIR/open-fails" ] && { echo "LSOpenURLsWithRole() failed" >&2; exit 1; }
exit 0
"""


def write_executable(path, body):
    if path.is_symlink() or path.exists():
        path.unlink()  # bin/python3 is a link to the real interpreter: never write through it
    path.write_text(body)
    path.chmod(0o755)


class ReportTests(unittest.TestCase):
    def make_sandbox(self):
        """A temp folder with guard commands (they log and fail), python3 linked to the interpreter running
        the tests, a temp HOME and a safe config; returns (root, bin, env). The environment is built from
        scratch: PATH is that bin folder plus the system folders, so no real brew, npm or uv is on it."""
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        binary = root / "bin"
        binary.mkdir()
        (root / "home").mkdir()
        (root / "tmp").mkdir()
        guard_log = root / "guard.log"
        for name in GUARDED:
            write_executable(binary / name, f'#!/bin/sh\necho "{name} $*" >> {shlex.quote(str(guard_log))}\nexit 97\n')
        (binary / "python3").symlink_to(sys.executable)
        safe = root / "safe.conf"
        safe.write_text(SAFE_SETTINGS + f"EXTRA_PATH={shlex.quote(str(binary))}\n")
        env = {
            "HOME": str(root / "home"),
            "PATH": f"{binary}:{SYSTEM_PATH}",
            "TMPDIR": str(root / "tmp"),
            "FAKE_DIR": str(root),
            # Fallbacks in case an argument is not taken: still the safe config and a temp report folder.
            "WEEKLY_UPDATE_CONFIG": str(safe),
            "WEEKLY_UPDATE_REPORT_DIR": str(root / "fallback-reports"),
            "HOMEBREW_NO_AUTO_UPDATE": "1",  # only the --quick test takes it out, to see the engine set it
        }
        for name in ("LANG", "LC_ALL", "LC_MESSAGES"):
            if name in os.environ:
                env[name] = os.environ[name]
        return root, binary, env

    def assert_no_unbound(self, stderr):
        self.assertIsNone(UNBOUND.search(stderr), stderr)

    def run_report(self, extra="", mode="--dry-run", python_check=False, prepare=None, fake_python=True,
                   env_changes=None):
        root, binary, env = self.make_sandbox()
        for name, value in (env_changes or {}).items():
            if value is None:
                env.pop(name, None)
            else:
                env[name] = value
        config = root / "test.conf"
        if fake_python:
            write_executable(binary / "python3", '#!/bin/sh\ncase "$*" in *print*) printf "3.12\\n";; esac\nexit 0\n')
        if prepare:
            prepare(root, binary)
        config.write_text(
            SAFE_SETTINGS
            + f"EXTRA_PATH={shlex.quote(str(binary))}\n"
            + f"PYTHON_MIN={'3.12' if python_check else ''}\n"
            + extra
        )
        result = subprocess.run(
            [BASH, str(RUN_ENGINE), "--config", str(config), "--report-dir", str(root / "reports"), *mode.split()],
            text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=60,
            stdin=subprocess.DEVNULL, env=env,
        )
        reports = list((root / "reports").glob("*.md"))
        self.assertEqual(len(reports), 1, result.stdout + result.stderr)
        report = reports[0].read_text()
        self.assert_no_unbound(result.stderr)
        guard_log = root / "guard.log"
        self.assertFalse(guard_log.exists() and guard_log.read_text(), "a guarded command was called")
        return result, report, root

    def run_with_fakes(self, extra, mode="--dry-run", flags=(), claude_mode="", files=None, drop=(), home_files=None):
        """Fake brew, npm, uv, claude and the app helpers in front of PATH; flags are file names that
        switch a failure on, files maps a file name in the fake folder to its content."""
        def prepare(root, binary):
            for name, body in (("brew", FAKE_BREW), ("npm", FAKE_NPM), ("uv", FAKE_UV), ("claude", FAKE_CLAUDE),
                               ("pgrep", FAKE_PGREP), ("osascript", FAKE_OSASCRIPT), ("open", FAKE_OPEN)):
                write_executable(binary / name, body)
            for flag in flags:
                (root / flag).write_text("")
            for name, content in (files or {}).items():
                (root / name).write_text(content.replace("@ROOT@", str(root)))
            for name, content in (home_files or {}).items():
                (root / "home" / name).parent.mkdir(parents=True, exist_ok=True)
                (root / "home" / name).write_text(content)
            for name in drop:
                (binary / name).unlink()
            if claude_mode:
                (root / "claude-mode").write_text(claude_mode)
            (root / "calls.log").write_text("")

        result, report, root = self.run_report(extra, mode=mode, prepare=prepare, fake_python=False)
        return result, report, (root / "calls.log").read_text()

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
        root, _, env = self.make_sandbox()
        result = subprocess.run([BASH, str(RUN_ENGINE), "--config", str(root / "safe.conf"), "--report-dir",
                                 str(root / "reports"), "--apply", "--quick"], text=True, capture_output=True,
                                timeout=20, stdin=subprocess.DEVNULL, env=env)
        self.assertEqual(result.returncode, 2)
        self.assertFalse((root / "reports").exists())

    def test_failure_is_reported_with_failure_exit(self):
        result, report, _ = self.run_report('CHECKS=("無法連接測試服務|false")\n')
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("無法連接測試服務（詳見", report)
        self.assertIn("失敗步驟：1／警告：0", report)

    def test_missing_command_in_a_check_fails_the_run(self):
        result, report, _ = self.run_report('CHECKS=("不存在的指令|definitely-not-a-command-for-this-test")\n')
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("- ⛔ 不存在的指令（詳見", report)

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

    def fake_pypi(self, root, binary, packages):
        """dist-info folders on PYTHONPATH are the installed packages; a fake curl answers for the index."""
        site = root / "site"
        for name, version in packages:
            info = site / f"{name}-{version or '0'}.dist-info"
            info.mkdir(parents=True)
            (info / "METADATA").write_text(f"Metadata-Version: 2.1\nName: {name}\n"
                                           + (f"Version: {version}\n" if version else ""))
        write_executable(binary / "curl",
                         '#!/bin/sh\ncase "$*" in\n'
                         '  */fakeold/json*) printf \'{"info":{"version":"2.0"}}\' ;;\n'
                         '  */fakedate/json*) printf \'{"info":{"version":"2026.12.6"}}\' ;;\n'
                         '  */fakegone/json*|*/fakebroken/json*) printf \'{"info":{"version":"1.0"}}\' ;;\n'
                         '  *) exit 22 ;;\nesac\n')

    def test_pypi_status_compares_installed_package_with_index(self):
        # Offline: a fake curl in EXTRA_PATH answers for the index, dist-info folders on
        # PYTHONPATH are the installed packages, and the interpreter running the tests reads them.
        py = shlex.quote(sys.executable)
        entries = " ".join(
            f'"{label}|PYTHONPATH=\\"$CONFIG_DIR/site\\" pypi_status {py} {name}"'
            for label, name in [("舊版", "fakeold"), ("日期版", "fakedate"), ("離線", "fakeoffline"), ("沒裝", "fakegone")]
        )
        result, report, _ = self.run_report(
            f"STATUS_COMMANDS=({entries})\n",
            prepare=lambda root, binary: self.fake_pypi(
                root, binary, [("fakeold", "1.0"), ("fakedate", "2026.12.06"), ("fakeoffline", "1.0")]),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("- 🆕 舊版：fakeold 1.0，PyPI 有 2.0", report)
        self.assertIn("- ✅ 日期版：fakedate 2026.12.06（PyPI 最新 2026.12.6）", report)
        self.assertIn("- ⚠️ 離線：fakeoffline 1.0，查不到 PyPI 的最新版", report)
        self.assertIn("- ⚠️ 沒裝：fakegone 沒有裝在這個 Python", report)
        self.assertIn("失敗步驟：0／警告：2", report)

    def test_status_command_that_crashes_is_a_warning_not_a_newer_release(self):
        # Review bug 6: a crash exits 1 too (a traceback, bash's unbound variable), which used to read 🆕.
        def prepare(root, binary):
            self.fake_pypi(root, binary, [("fakebroken", None)])
            write_executable(binary / "crashpy", "#!/bin/sh\necho 'Traceback (most recent call last):' >&2\n"
                                                 "echo 'ModuleNotFoundError: No module named importlib' >&2\nexit 1\n")
        py = shlex.quote(sys.executable)
        result, report, _ = self.run_report(
            'my_status() { local wanted="$1"; echo "$wanted"; }\n'
            'STATUS_COMMANDS=("少打參數|pypi_status python3" '
            f'"壞 metadata|PYTHONPATH=\\"$CONFIG_DIR/site\\" pypi_status {py} fakebroken" '
            '"直譯器崩潰|pypi_status \\"$CONFIG_DIR/bin/crashpy\\" foo" '
            '"自寫函式出錯|my_status")\n',
            mode="--dry-run --quick", prepare=prepare,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("🆕", report)
        for label in ("少打參數", "壞 metadata", "直譯器崩潰", "自寫函式出錯"):
            self.assertIn(f"- ⚠️ {label}：", report)
        self.assertIn("ModuleNotFoundError", report)
        self.assertIn("失敗步驟：0／警告：4", report)

    # ---- package-manager paths with fake brew, npm, uv and claude -------------------------

    def test_outdated_lists_show_versions_and_flag_major_jumps(self):
        result, report, calls = self.run_with_fakes(
            "UPDATE_BREW=1\nUPDATE_BREW_CASKS=1\nUPDATE_NPM=1\nUPDATE_UV=1\n"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("fake-node (26.15.0) < 27.0.1", report)
        # The pinned formula is shown but neither counted, upgraded nor listed as a jump to read up on.
        self.assertIn("落後的 formula：3 個（另有被釘住、不升級的：fake-pinned）", report)
        self.assertIn("fake-pinned (2.0) < 3.0 [pinned at 2.0]", report)
        self.assertNotIn("fake-pinned（formula）", report)
        self.assertNotIn("Fake notice", report)
        self.assertIn("落後的 cask：2 個", report)
        self.assertIn("fake-cli 15.39.0 -> 16.0.1", report)
        self.assertIn("## 跨大版本（升級後要讀升級說明）", report)
        self.assertIn("- 大版本：fake-node（formula）26.15.0 → 27.0.1", report)
        self.assertIn("- 大版本：fake-cli（npm）15.39.0 → 16.0.1", report)
        self.assertIn("- 0.x 次版號（可能有不相容變更）：fake-uv（formula）0.13.15 → 0.14.0", report)
        self.assertIn("- 0.x 次版號（可能有不相容變更）：fake-tool（uv）0.19.2 → 0.20.2", report)
        self.assertNotIn("fake-lib（", report)       # patch release
        self.assertNotIn("fake-app（", report)       # 1.5 -> 1.6 is a minor release
        self.assertNotIn("fake-font（", report)      # "latest" has no number to compare
        self.assertNotIn("@scope/tool（", report)    # 0.3.1 -> 0.3.2 is a patch
        self.assertNotIn("install", calls)          # dry-run installs nothing
        self.assertNotIn("upgrade", calls)

    def test_no_major_jump_says_so(self):
        result, report, _ = self.run_with_fakes("UPDATE_NPM=1\n", flags=("npm-none",))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("全部已是最新。", report)
        self.assertIn("這次沒有跨大版本的更新。", report)

    def test_major_section_says_incomplete_when_a_listing_failed(self):
        result, report, _ = self.run_with_fakes("UPDATE_UV=1\n", flags=("uv-list-fails",))
        self.assertIn("這一節不完整", report)
        self.assertNotIn("這次沒有跨大版本的更新。", report)

    def test_empty_step_logs_are_dropped_but_referenced_ones_kept(self):
        result, report, _ = self.run_with_fakes("UPDATE_NPM=1\nCHECKS=(\"沒有輸出的失敗|false\")\n", flags=("npm-none",))
        report_path = Path(result.stdout.strip().splitlines()[-1])
        self.assertFalse(Path(f"{report_path}.npm.log").exists())
        self.assertTrue(Path(f"{report_path}.checks.log").exists())

    def test_failed_brew_listing_is_a_failure_not_all_current(self):
        result, report, calls = self.run_with_fakes(
            "UPDATE_BREW=1\nUPDATE_BREW_CASKS=1\n", mode="--apply", flags=("brew-outdated-fails",)
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("brew outdated --formula 查詢失敗", report)
        self.assertIn("brew outdated --cask 查詢失敗", report)
        # Review bug 8: a failed listing is "could not tell", never "0 outdated".
        self.assertIn("落後的 formula：查不到", report)
        self.assertNotIn("落後的 formula：0 個", report)
        self.assertNotIn("落後的 cask：0 個", report)
        # The incomplete major-version section is a counted warning.
        self.assertIn("失敗步驟：2／警告：1", report)
        self.assertNotIn("brew upgrade", calls)
        brew_log = Path(result.stdout.strip().splitlines()[-1] + ".brew.log")
        self.assertIn("brew outdated --formula exited 1", brew_log.read_text())

    def test_unchecked_brew_list_is_not_reported_as_zero(self):
        # Review bug 8: UPDATE_BREW=0 with casks on used to print "0 outdated formulae".
        result, report, calls = self.run_with_fakes("UPDATE_BREW_CASKS=1\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("落後的 formula：這次沒有檢查", report)
        self.assertNotIn("落後的 formula：0 個", report)
        self.assertNotIn("outdated --formula", calls)

    def test_failed_brew_update_is_a_warning(self):
        result, report, _ = self.run_with_fakes("UPDATE_BREW=1\n", flags=("brew-update-fails",))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("brew update 失敗，落後清單用的是上次的資料", report)
        self.assertIn("失敗步驟：0／警告：1", report)

    def test_failed_brew_upgrade_is_a_failure(self):
        result, report, calls = self.run_with_fakes("UPDATE_BREW=1\n", mode="--apply", flags=("brew-upgrade-fails",))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("formula 升級失敗", report)
        self.assertIn("brew upgrade --formula", calls)
        # Nothing was installed, so the jump is listed apart rather than as one to read up on.
        self.assertIn("這次沒有升級（不用讀升級說明）：fake-node（formula）26.15.0 → 27.0.1：formula 升級失敗", report)
        self.assertNotIn("- 大版本：fake-node", report)

    def test_quick_turns_off_homebrew_auto_update(self):
        # Review bug 12: --quick must not let `brew outdated` update Homebrew on its own.
        _, _, root = self.run_report(
            "UPDATE_BREW=1\n", mode="--dry-run --quick",
            prepare=lambda root, binary: write_executable(binary / "brew", FAKE_BREW), fake_python=False,
            env_changes={"HOMEBREW_NO_AUTO_UPDATE": None},
        )
        self.assertIn("brew outdated --formula --verbose", (root / "no-auto-update.log").read_text())
        self.assertNotIn("brew update", (root / "calls.log").read_text())

    def test_pinned_and_disabled_packages_are_not_reported_as_upgraded(self):
        # Review bug 5: pinned items are left out of the upgrade (no app is quit for them); a disabled
        # cask that brew skips with exit 0 is a warning, not "upgraded", and not a jump to read up on.
        files = {
            "formula.txt": "fake-pinned (2.0) < 3.0 [pinned at 2.0]\n",
            "cask.txt": "fake-pinned-cask (1.0) != 2.0 [pinned at 1.0]\nfake-disabled (1.0) != 2.0\n",
            "caskinfo-fake-pinned-cask.json": json.dumps({"casks": [{"artifacts": [{"app": ["Pinned Test App.app"]}]}]}),
        }
        result, report, calls = self.run_with_fakes(
            "UPDATE_BREW=1\nUPDATE_BREW_CASKS=1\nQUIT_AND_REOPEN_APPS=1\n", mode="--apply", files=files)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("brew upgrade --formula", calls)
        self.assertNotIn("upgrade --cask --greedy fake-pinned-cask", calls)
        self.assertNotIn("Pinned Test App", calls)
        self.assertIn("brew upgrade --cask --greedy fake-disabled", calls)
        self.assertIn("被釘住、不升級的：fake-pinned", report)
        self.assertIn("- ⚠️ cask fake-disabled 沒有升級：Warning: Not upgrading fake-disabled, it is disabled", report)
        self.assertNotIn("已升級", report)
        self.assertNotIn("- 大版本：", report)
        self.assertIn("這次沒有升級（不用讀升級說明）：fake-disabled（cask）1.0 → 2.0：brew 沒有升級", report)
        self.assertIn("失敗步驟：0／警告：1", report)

    def test_pinned_note_after_full_formula_upgrade_is_not_a_warning(self):
        files = {"formula.txt": "fake-node (26.15.0) < 27.0.1\nfake-pinned (2.0) < 3.0 [pinned at 2.0]\n"}
        result, report, calls = self.run_with_fakes(
            "UPDATE_BREW=1\n", mode="--apply", flags=("formula-pinned-note",), files=files)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("brew upgrade --formula", calls)
        self.assertIn("- ✅ formula 已升級", report)
        self.assertIn("- 大版本：fake-node（formula）26.15.0 → 27.0.1", report)
        self.assertIn("失敗步驟：0／警告：0", report)

    def cask_app_files(self):
        return {
            "cask.txt": "fake-gui (1.0) != 1.1\n",
            "caskinfo-fake-gui.json": json.dumps({"casks": [{"artifacts": [{"app": ["Fake GUI Test.app"]}]}]}),
        }

    def test_app_that_does_not_reopen_is_a_warning(self):
        # Review bug 4: the app was quit for the upgrade; failing to open it again must not go unnoticed.
        result, report, calls = self.run_with_fakes(
            "UPDATE_BREW_CASKS=1\nQUIT_AND_REOPEN_APPS=1\n", mode="--apply", flags=("open-fails",),
            files=self.cask_app_files())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('osascript -e tell application "Fake GUI Test" to quit', calls)
        self.assertIn("open -a Fake GUI Test", calls)
        self.assertIn("- ✅ cask fake-gui 已升級", report)
        self.assertIn("- ⚠️ 升級前關掉的 Fake GUI Test 沒能重新開啟，請手動打開", report)
        self.assertIn("失敗步驟：0／警告：1", report)

    def test_app_that_reopens_is_reported(self):
        result, report, _ = self.run_with_fakes(
            "UPDATE_BREW_CASKS=1\nQUIT_AND_REOPEN_APPS=1\n", mode="--apply", files=self.cask_app_files())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("- ↩️ 已重新開啟 Fake GUI Test", report)
        self.assertIn("失敗步驟：0／警告：0", report)

    def test_app_that_will_not_quit_is_skipped_and_counted(self):
        # The "did not quit" line is a counted warning; the skipped cask is a failure and is not upgraded.
        result, report, calls = self.run_with_fakes(
            "UPDATE_BREW_CASKS=1\nQUIT_AND_REOPEN_APPS=1\nAPP_QUIT_TIMEOUT=0\n", mode="--apply",
            flags=("app-wont-quit",), files=self.cask_app_files())
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("- ⚠️ Fake GUI Test 沒有在 0 秒內關閉", report)
        self.assertNotIn("upgrade --cask", calls)
        self.assertNotIn("open -a", calls)
        self.assertIn("失敗步驟：1／警告：1", report)

    def test_npm_error_object_is_a_failure_and_installs_nothing(self):
        result, report, calls = self.run_with_fakes("UPDATE_NPM=1\n", mode="--apply", flags=("npm-outdated-error",))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("npm -g outdated 查詢失敗", report)
        self.assertNotIn("error ? -> ?", report)
        self.assertNotIn("npm install", calls)
        self.assertNotIn("全部已是最新", report)

    def test_npm_apply_installs_each_outdated_package(self):
        result, report, calls = self.run_with_fakes("UPDATE_NPM=1\n", mode="--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("npm install -g fake-cli@latest", calls)
        self.assertIn("npm install -g @scope/tool@latest", calls)
        self.assertIn("- ✅ fake-cli 已升級", report)

    def test_npm_install_failure_is_counted(self):
        result, report, _ = self.run_with_fakes("UPDATE_NPM=1\n", mode="--apply", flags=("npm-install-fails",))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("失敗步驟：2／警告：0", report)
        self.assertIn("這次沒有升級（不用讀升級說明）：fake-cli（npm）15.39.0 → 16.0.1：升級失敗", report)

    def test_npm_never_downgrades_or_overwrites_a_link(self):
        # Review bug 2: latest older than a prerelease or a build of your own, and npm link folders, stay.
        outdated = {
            "fake-preview": {"current": "0.180.0-alpha.3", "wanted": "0.180.0-alpha.3", "latest": "0.179.0"},
            "fake-dev": {"current": "3.0.0-beta.2", "wanted": "3.0.0-beta.2", "latest": "2.4.1"},
            "fake-linked": {"current": "1.0.0", "wanted": "1.0.0", "latest": "2.0.0",
                            "location": "@ROOT@/node_modules/fake-linked"},
            "fake-beta-done": {"current": "2.0.0-beta.1", "wanted": "2.0.0-beta.1", "latest": "2.0.0"},
            "fake-normal": {"current": "1.0.0", "wanted": "1.1.0", "latest": "1.1.0",
                            "location": "@ROOT@/node_modules/fake-normal"},
        }
        # The config builds the npm link: node_modules/fake-linked is a symlink to a development folder.
        result, report, calls = self.run_with_fakes(
            "UPDATE_NPM=1\n"
            'mkdir -p "$CONFIG_DIR/node_modules/fake-normal" "$CONFIG_DIR/dev/fake-linked"\n'
            'ln -sfn "$CONFIG_DIR/dev/fake-linked" "$CONFIG_DIR/node_modules/fake-linked"\n',
            mode="--apply", files={"npm.json": json.dumps(outdated)})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("npm install -g fake-normal@latest", calls)
        self.assertIn("npm install -g fake-beta-done@latest", calls)
        for name in ("fake-preview", "fake-dev", "fake-linked"):
            self.assertNotIn(f"{name}@latest", calls)
            self.assertIn(f"- ⚠️ npm {name} 不升級：", report)
        self.assertIn("npm link 的開發版", report)
        self.assertNotIn("fake-dev（npm）", report)       # never a jump to read up on
        self.assertIn("失敗步驟：0／警告：3", report)

    def test_failed_uv_listing_is_a_failure_not_all_current(self):
        result, report, _ = self.run_with_fakes("UPDATE_UV=1\n", flags=("uv-list-fails",))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("uv tool list --outdated 查詢失敗", report)
        self.assertNotIn("uv 工具全部已是最新", report)

    def test_uv_python_upgrade_touches_only_uv_managed_pythons(self):
        # Review bug 1: the plain list also shows macOS's and Homebrew's Pythons, and `uv python upgrade`
        # for their series installed a new uv copy (3.9 and 3.15 on this machine).
        result, report, calls = self.run_with_fakes("UPDATE_UV=1\nUPDATE_UV_PYTHON=1\n", mode="--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("uv python list --only-installed --managed-python", calls)
        self.assertEqual(re.findall(r"uv python upgrade (\S+)", calls), ["3.12"])
        self.assertIn("- ✅ uv Python 3.12 已檢查／升級", report)

    def test_failed_uv_python_list_upgrades_no_python(self):
        result, report, calls = self.run_with_fakes(
            "UPDATE_UV=1\nUPDATE_UV_PYTHON=1\n", mode="--apply", flags=("uv-python-list-fails",))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("uv python list 查詢失敗", report)
        self.assertNotIn("uv python upgrade", calls)

    def test_claude_mcp_list_counts_connected_servers(self):
        result, report, _ = self.run_with_fakes("CHECK_CLAUDE_MCP=1\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Claude MCP：2 個連線正常，0 個失敗", report)

    def test_claude_mcp_list_crash_is_a_failure(self):
        result, report, _ = self.run_with_fakes("CHECK_CLAUDE_MCP=1\n", claude_mode="crash")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("claude mcp list 執行失敗", report)

    def test_local_mcp_needing_authentication_is_a_warning(self):
        result, report, _ = self.run_with_fakes("CHECK_CLAUDE_MCP=1\n", claude_mode="auth")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Claude MCP：1 個連線正常，0 個失敗，2 個是其他狀態", report)
        self.assertIn("- ⚠️ 本機設定的 MCP 沒有連上：b（! Needs authentication）", report)
        self.assertIn("claude.ai 連接器沒有連上（只回報）：claude.ai Fake Connector（! Needs authentication）", report)
        self.assertIn("失敗步驟：0／警告：1", report)

    def test_signed_out_claude_ai_connector_is_listed_without_a_warning(self):
        result, report, _ = self.run_with_fakes("CHECK_CLAUDE_MCP=1\n", claude_mode="account")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("1 個是其他狀態", report)
        self.assertIn("claude.ai 連接器沒有連上（只回報）：claude.ai Fake Connector", report)
        self.assertIn("失敗步驟：0／警告：0", report)

    # ---- config functions that misbehave (review bug 3) --------------------------------------

    def test_exit_in_a_check_ends_only_that_check(self):
        result, report, _ = self.run_report(
            'check_exits() { echo ok; exit 0; }\n'
            'CHECKS=("必要服務|false" "用了 exit 的檢查|check_exits" "之後的檢查|true")\n')
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("- ✅ 用了 exit 的檢查", report)
        self.assertIn("- ✅ 之後的檢查", report)
        self.assertIn("失敗步驟：1／警告：0", report)

    def test_trap_in_a_check_leaves_no_lock(self):
        result, report, root = self.run_report(
            'check_tmp() { local d; d="$(mktemp -d)"; trap \'rm -rf "$d"\' EXIT; [ -d "$d" ]; }\n'
            'CHECKS=("暫存檔檢查|check_tmp" "之後的檢查|true")\n')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("- ✅ 之後的檢查", report)
        self.assertFalse((root / "reports" / ".lock").exists())

    def test_check_with_a_missing_argument_fails_only_that_check(self):
        result, report, _ = self.run_report(
            'check_with_arg() { [ -n "$1" ]; }\n'
            'CHECKS=("忘了帶參數的檢查|check_with_arg" "之後的檢查|true")\n')
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("- ⛔ 忘了帶參數的檢查（詳見", report)
        self.assertIn("- ✅ 之後的檢查", report)
        self.assertIn("失敗步驟：1／警告：0", report)

    def test_exit_in_a_restart_command_does_not_end_the_run(self):
        result, report, root = self.run_report(
            'RESTART_COMMANDS=("合成服務|exit 0")\nCHECKS=("之後的檢查|true")\n', mode="--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("- ↻ 已重啟：合成服務", report)
        self.assertIn("- ✅ 之後的檢查", report)
        self.assertIn("失敗步驟：0／警告：0", report)
        self.assertFalse((root / "reports" / ".lock").exists())

    # ---- python3 check ---------------------------------------------------------------------

    @unittest.skipUnless(
        os.access("/usr/bin/python3", os.X_OK)
        and (sys.platform != "darwin" or subprocess.run(["/usr/bin/xcode-select", "-p"], capture_output=True,
                                                        stdin=subprocess.DEVNULL).returncode == 0),
        "needs a /usr/bin/python3 that runs without an install prompt")
    def test_usr_bin_python3_is_only_flagged_on_macos(self):
        # Review suggestion: /usr/bin/python3 is macOS's built-in only on macOS.
        def run(system):
            def prepare(root, binary):
                write_executable(binary / "uname", f"#!/bin/sh\necho {system}\n")
                (binary / "python3").unlink()  # so that python3 is /usr/bin/python3
            extra = f'EXTRA_PATH="$CONFIG_DIR/bin:/usr/bin"\nPYTHON_MIN="3.6"\n'
            return self.run_report(extra, prepare=prepare, fake_python=False)
        result, report, _ = run("Linux")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("（/usr/bin/python3）", report)
        result, report, _ = run("Darwin")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("python3 指到 /usr/bin/python3", report)

    # ---- missing package managers (review bug 7) --------------------------------------------

    def test_missing_package_managers_mark_major_section_incomplete(self):
        # The test PATH has no Homebrew folder, so without the fake brew, npm and uv they are not found.
        result, report, _ = self.run_with_fakes(
            "UPDATE_BREW=1\nUPDATE_BREW_CASKS=1\nUPDATE_NPM=1\nUPDATE_UV=1\n", mode="--apply", drop=("brew", "npm", "uv"))
        self.assertEqual(result.returncode, 1, result.stderr)
        for name in ("brew", "npm", "uv"):
            self.assertIn(f"- ⛔ 找不到 {name}", report)
        self.assertIn("這一節不完整", report)
        self.assertNotIn("這次沒有跨大版本的更新。", report)

    def test_harness_never_reaches_real_homebrew(self):
        # The safety net of every test here: the engine copy has no shellenv and PATH has no brew folder.
        self.assertNotIn("brew shellenv", RUN_ENGINE.read_text())
        _, _, env = self.make_sandbox()
        for folder in env["PATH"].split(":"):
            self.assertNotIn(folder, ("/opt/homebrew/bin", "/usr/local/bin", "/home/linuxbrew/.linuxbrew/bin"))
            for name in ("brew", "npm", "uv"):
                if (Path(folder) / name).exists():
                    self.assertIn("exit 97", (Path(folder) / name).read_text())  # only the guards

    # ---- refusals before anything runs -----------------------------------------------------

    def run_engine(self, *args, env, cwd=None):
        return subprocess.run([BASH, str(RUN_ENGINE), *args], text=True, capture_output=True, timeout=20,
                              stdin=subprocess.DEVNULL, cwd=cwd, env=env)

    def test_config_with_syntax_error_runs_nothing(self):
        root, _, env = self.make_sandbox()
        bad = root / "bad.conf"
        bad.write_text((root / "safe.conf").read_text()
                       + 'CHECKS=("未關閉的陣列|true"\nEXTRA_INSTALLERS=("x|touch marker")\n')
        result = self.run_engine("--config", str(bad), "--report-dir", str(root / "reports"), "--apply", env=env)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("syntax error", result.stderr)
        self.assertFalse((root / "reports").exists())

    def test_syntax_check_uses_the_bash_that_runs_the_engine(self):
        # Review bug 10: a different `bash` first on PATH (here one that accepts anything) must not
        # decide whether the config is valid for the bash that will source it.
        root, binary, env = self.make_sandbox()
        other = root / "other-bin"
        other.mkdir()
        write_executable(other / "bash", "#!/bin/sh\nexit 0\n")
        bad = root / "bad.conf"
        bad.write_text((root / "safe.conf").read_text()
                       + 'CHECKS=("未關閉的陣列|true"\nEXTRA_INSTALLERS=("x|touch marker")\n')
        env = {**env, "PATH": f"{other}:{env['PATH']}"}
        result = self.run_engine("--config", str(bad), "--report-dir", str(root / "reports"), "--apply", env=env)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertFalse((root / "reports").exists())

    def test_config_that_stops_while_loading_exits_2(self):
        # Review bug 9: an unset variable (set -u) or an exit in the config is a config problem: exit 2,
        # nothing run, as the docs say (it used to end with 1 and no report).
        for body in ('MY_TOOLS="$HOME/bin:$WEEKLY_UPDATE_TEST_UNSET_VARIABLE"\n', "exit 0\n"):
            with self.subTest(body=body):
                root, _, env = self.make_sandbox()
                env.pop("WEEKLY_UPDATE_TEST_UNSET_VARIABLE", None)
                conf = root / "stops.conf"
                conf.write_text((root / "safe.conf").read_text() + body
                                + 'EXTRA_INSTALLERS=("x|touch \\"$CONFIG_DIR/marker\\"")\n')
                result = self.run_engine("--config", str(conf), "--report-dir", str(root / "reports"), "--apply",
                                         env=env)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn("nothing was run", result.stderr)
                self.assertFalse((root / "reports").exists())
                self.assertFalse((root / "marker").exists())

    def test_missing_config_and_bad_arguments_exit_2(self):
        # Each call also carries --dry-run --quick, a safe config or a temp report folder, so a broken
        # argument check could at most read the outdated lists, never install anything.
        root, _, env = self.make_sandbox()
        safe = str(root / "safe.conf")
        reports = str(root / "reports")
        self.assertEqual(self.run_engine("--dry-run", "--quick", "--report-dir", reports,
                                         "--config", "/nonexistent/weekly.conf", env=env).returncode, 2)
        self.assertEqual(self.run_engine("--config", safe, "--report-dir", reports, "--dry-run", "--quick",
                                         "--no-such-flag", env=env).returncode, 2)
        self.assertEqual(self.run_engine("--config", safe, "--dry-run", "--quick", "--report-dir",
                                         env=env).returncode, 2)
        self.assertFalse(Path(reports).exists())

    def test_held_lock_exits_1_without_a_report(self):
        root, _, env = self.make_sandbox()
        (root / "reports" / ".lock").mkdir(parents=True)
        result = self.run_engine("--config", str(root / "safe.conf"), "--report-dir", str(root / "reports"), env=env)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Another run holds", result.stderr)
        self.assertEqual(list((root / "reports").glob("*.md")), [])
        self.assertTrue((root / "reports" / ".lock").is_dir())  # someone else's lock is left alone
        self.assertFalse((root / "home" / ".local" / "state" / "weekly-update-check" / "run.lock").exists())

    def test_init_config_writes_once_and_never_overwrites(self):
        root, _, env = self.make_sandbox()
        target = root / "sub" / "weekly.conf"
        first = self.run_engine("--init-config", "--config", str(target), env=env)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertIn("UPDATE_BREW=1", target.read_text())
        target.write_text("# mine\n")
        second = self.run_engine("--init-config", "--config", str(target), env=env)
        self.assertEqual(second.returncode, 0)
        self.assertIn("left unchanged", second.stdout)
        self.assertEqual(target.read_text(), "# mine\n")

    def test_no_bare_shell_variable_touches_non_ascii_text(self):
        ambiguous = []
        for number, line in enumerate(ENGINE.read_text().splitlines(), 1):
            if re.search(r"\$[A-Za-z_][A-Za-z0-9_]*[^\x00-\x7f]", line):
                ambiguous.append(number)
        self.assertEqual(ambiguous, [])

    def test_unbound_variable_guard_reads_translated_messages(self):
        # Review bug 11: the guard used to look only for the English text, which a localized bash 5
        # never prints. Whatever language this bash answers in, the guard has to see it.
        for lang in ("C", "zh_TW.UTF-8"):
            with self.subTest(lang=lang):
                result = subprocess.run([BASH, "-c", 'set -u; echo "$WEEKLY_UPDATE_TEST_UNSET_VARIABLE"'],
                                        text=True, encoding="utf-8", errors="replace", capture_output=True,
                                        timeout=20, stdin=subprocess.DEVNULL,
                                        env={**os.environ, "LANG": lang, "LC_ALL": lang})
                self.assertNotEqual(result.returncode, 0)
                self.assertIsNotNone(UNBOUND.search(result.stderr), result.stderr)


    # ---- second review (2026-12-19) ------------------------------------------------------------

    def test_failed_formula_upgrade_lists_only_what_is_still_outdated(self):
        # Review 2 bug 1: after a failed batch, a formula that did get installed is a jump to read up on.
        files = {"formula.txt": "fake-node (26.15.0) < 27.0.1\nfake-lib (1.2.3) < 2.0.0\n",
                 "formula-after.txt": "fake-lib (1.2.3) < 2.0.0\n"}
        result, report, calls = self.run_with_fakes(
            "UPDATE_BREW=1\n", mode="--apply", flags=("brew-upgrade-fails",), files=files)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(calls.count("brew outdated --formula"), 2)
        self.assertIn("- 大版本：fake-node（formula）26.15.0 → 27.0.1", report)
        self.assertIn("這次沒有升級（不用讀升級說明）：fake-lib（formula）1.2.3 → 2.0.0：formula 升級失敗", report)
        self.assertNotIn("沒有升級（不用讀升級說明）：fake-node", report)

    def test_unconfirmed_upgrade_says_so_when_the_recheck_fails(self):
        files = {"formula.txt": "fake-node (26.15.0) < 27.0.1\n"}
        result, report, _ = self.run_with_fakes(
            "UPDATE_BREW=1\n", mode="--apply", flags=("brew-upgrade-fails", "recheck-fails"), files=files)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("- 無法確認這次有沒有升級：fake-node（formula）26.15.0 → 27.0.1", report)
        self.assertNotIn("這次沒有升級（不用讀升級說明）：fake-node", report)

    def test_failed_uv_tool_upgrade_lists_only_tools_still_outdated(self):
        files = {"tools.txt": "tool-a v1.0.0 [latest: 2.0.0]\ntool-b v1.0.0 [latest: 2.0.0]\n",
                 "tools-after.txt": "tool-b v1.0.0 [latest: 2.0.0]\n"}
        result, report, _ = self.run_with_fakes(
            "UPDATE_UV=1\n", mode="--apply", flags=("uv-upgrade-fails",), files=files)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("- 大版本：tool-a（uv）1.0.0 → 2.0.0", report)
        self.assertIn("這次沒有升級（不用讀升級說明）：tool-b（uv）1.0.0 → 2.0.0：uv tool upgrade 失敗", report)

    def test_not_upgrading_one_formula_does_not_mark_a_similar_name(self):
        # Review 2 bug 2: "Not upgrading ffmpeg-full" must not mark ffmpeg (grep -w treats - as a boundary).
        files = {"formula.txt": "ffmpeg (8.1) < 9.0\nffmpeg-full (8.1) < 9.0\n",
                 "formula-after.txt": "ffmpeg-full (8.1) < 9.0\n",
                 "upgrade-says.txt": "Warning: Not upgrading ffmpeg-full, it is disabled\n"}
        result, report, _ = self.run_with_fakes("UPDATE_BREW=1\n", mode="--apply", files=files)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("- 大版本：ffmpeg（formula）8.1 → 9.0", report)
        self.assertIn("這次沒有升級（不用讀升級說明）：ffmpeg-full（formula）8.1 → 9.0：brew 沒有升級", report)
        self.assertIn("失敗步驟：0／警告：1", report)

    def test_npm_error_with_an_empty_object_is_a_failure(self):
        # Review 2 bug 3: npm exits 1 and prints {} (the error is on stderr): not "all current".
        result, report, calls = self.run_with_fakes("UPDATE_NPM=1\n", mode="--apply", flags=("npm-empty-error",))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("npm -g outdated 查詢失敗", report)
        self.assertNotIn("全部已是最新", report)
        self.assertNotIn("npm install", calls)

    def test_missing_config_named_by_the_environment_exits_2(self):
        # Review 2 bug 4: a WEEKLY_UPDATE_CONFIG that is not there used to mean "built-in defaults".
        root, _, env = self.make_sandbox()
        env["WEEKLY_UPDATE_CONFIG"] = str(root / "missing.conf")
        result = self.run_engine("--dry-run", "--quick", "--report-dir", str(root / "reports"), env=env)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("missing.conf", result.stderr)
        self.assertFalse((root / "reports").exists())
        self.assertFalse((root / "guard.log").exists())

    def test_apply_without_any_config_exits_2(self):
        # --apply never runs on built-in defaults (everything on, apps quit); a dry run still may.
        root, _, env = self.make_sandbox()
        env.pop("WEEKLY_UPDATE_CONFIG")
        result = self.run_engine("--apply", "--report-dir", str(root / "reports"), env=env)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("--init-config", result.stderr)
        self.assertFalse((root / "reports").exists())
        self.assertFalse((root / "guard.log").exists())

    @unittest.skipUnless(os.access("/usr/bin/plutil", os.X_OK), "reads Info.plist with macOS plutil")
    def test_app_process_is_found_by_its_bundle_executable(self):
        # Review 2 bug 5: LibreOffice.app runs as "soffice"; looking for the app name missed it.
        plist = ('<?xml version="1.0" encoding="UTF-8"?>\n<plist version="1.0"><dict>'
                 '<key>CFBundleExecutable</key><string>fakeoffice</string></dict></plist>\n')
        files = {"cask.txt": "fake-office (1.0) != 1.1\n", "running-exe": "fakeoffice",
                 "caskinfo-fake-office.json": json.dumps({"casks": [{"artifacts": [{"app": ["Fake Office Test.app"]}]}]})}
        result, report, calls = self.run_with_fakes(
            "UPDATE_BREW_CASKS=1\nQUIT_AND_REOPEN_APPS=1\n", mode="--apply", files=files,
            home_files={"Applications/Fake Office Test.app/Contents/Info.plist": plist})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("pgrep -x fakeoffice", calls)
        self.assertIn('osascript -e tell application "Fake Office Test" to quit', calls)
        self.assertIn("- ↩️ 已重新開啟 Fake Office Test", report)

    def test_npm_install_reading_stdin_does_not_skip_the_rest(self):
        # Review 2 bug 6: a command in a `while read` loop that reads stdin ate the rest of the list.
        result, report, calls = self.run_with_fakes("UPDATE_NPM=1\n", mode="--apply", flags=("install-reads-stdin",))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("npm install -g @scope/tool@latest", calls)
        self.assertIn("npm install -g fake-cli@latest", calls)

    def test_uv_python_upgrade_reading_stdin_does_not_skip_the_rest(self):
        files = {"uv-pythons.txt": "cpython-3.11.18-macos-aarch64-none    /x/cpython-3.11/bin/python3.11\n"
                                   "cpython-3.12.16-macos-aarch64-none    /x/cpython-3.12/bin/python3.12\n"}
        result, report, calls = self.run_with_fakes(
            "UPDATE_UV=1\nUPDATE_UV_PYTHON=1\n", mode="--apply", flags=("install-reads-stdin",), files=files)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(re.findall(r"uv python upgrade (\S+)", calls), ["3.11", "3.12"])

    def test_unreadable_uv_python_list_is_a_warning(self):
        # Review 2 bug 7: a list in a format the engine cannot read used to upgrade nothing, silently.
        result, report, calls = self.run_with_fakes(
            "UPDATE_UV=1\nUPDATE_UV_PYTHON=1\n", mode="--apply", files={"uv-pythons.txt": "3.12.16 cpython macos x\n"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("uv python upgrade", calls)
        self.assertIn("- ⚠️ uv python list 的內容看不懂", report)
        self.assertIn("失敗步驟：0／警告：1", report)

    def test_missing_claude_with_the_mcp_check_on_is_a_warning(self):
        # Review 2 bug 8: the MCP line used to vanish when claude is not installed.
        result, report, _ = self.run_with_fakes("CHECK_CLAUDE_MCP=1\n", drop=("claude",))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("- ⚠️ 設定要檢查 Claude MCP，但找不到 claude 指令", report)
        self.assertIn("失敗步驟：0／警告：1", report)

    def test_report_folder_that_cannot_be_created_exits_2(self):
        # Review 2 bug 9: this used to be reported as "another run holds the lock".
        root, _, env = self.make_sandbox()
        (root / "a-file").write_text("")
        result = self.run_engine("--config", str(root / "safe.conf"), "--report-dir", str(root / "a-file" / "reports"),
                                 env=env)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertNotIn("Another run holds", result.stderr)
        self.assertIn("report folder", result.stderr)

    def test_init_config_failure_is_not_reported_as_written(self):
        # Review 2 bug 10.
        root, _, env = self.make_sandbox()
        (root / "a-file").write_text("")
        result = self.run_engine("--init-config", "--config", str(root / "a-file" / "weekly.conf"), env=env)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Wrote", result.stdout)

    def test_terminated_run_says_so_at_the_end_of_the_report(self):
        # Review 2 suggestion: TERM or HUP (for example the scheduler stopping the job) leaves a last line.
        for sig, name in ((signal.SIGTERM, "TERM"), (signal.SIGHUP, "HUP")):
            with self.subTest(signal=name):
                root, _, env = self.make_sandbox()
                conf = root / "slow.conf"
                conf.write_text((root / "safe.conf").read_text() + 'CHECKS=("必要服務|false" "慢檢查|sleep 20")\n')
                proc = subprocess.Popen([BASH, str(RUN_ENGINE), "--config", str(conf), "--report-dir", str(root / "reports")],
                                        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                        env=env, start_new_session=True)
                self.addCleanup(lambda p=proc: p.poll() is None and os.killpg(p.pid, signal.SIGKILL))
                deadline = time.time() + 15
                report = None
                while time.time() < deadline:
                    found = list((root / "reports").glob("*.md")) if (root / "reports").exists() else []
                    if found and "必要服務" in found[0].read_text():
                        report = found[0]
                        break
                    time.sleep(0.2)
                self.assertIsNotNone(report, "the engine never reached the slow check")
                time.sleep(0.5)
                os.killpg(proc.pid, sig)
                proc.communicate(timeout=15)
                text = report.read_text()
                self.assertIn(f"- ⛔ 這次執行被中斷（收到 {name}），到這裡為止失敗步驟：1／警告：0", text)
                self.assertFalse((root / "reports" / ".lock").exists())
                self.assertNotEqual(proc.returncode, 0)

    def test_launchd_template_is_a_valid_plist_that_applies(self):
        # The template is filled in and loaded by launchd; a "--" inside its comment would break the XML.
        import plistlib
        text = (ENGINE.parents[1] / "assets" / "weekly-update.launchd.plist.template").read_text()
        data = plistlib.loads(text.replace("{{SKILL_DIR}}", "/skill").replace("{{HOME}}", "/home/x").encode())
        self.assertEqual(data["ProgramArguments"][-1], "--apply")
        self.assertIn("init-config", text)  # it tells that --apply needs a config file first

    def test_print_config_shows_uv_python_off_when_uv_is_off(self):
        root, _, env = self.make_sandbox()
        conf = root / "uv.conf"
        conf.write_text((root / "safe.conf").read_text() + "UPDATE_UV=0\nUPDATE_UV_PYTHON=1\n")
        result = self.run_engine("--config", str(conf), "--print-config", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("tools=0 pythons=0 (UPDATE_UV=0 turns it off)", result.stdout)

    # ---- third review (2026-12-19) -------------------------------------------------------------

    def fake_sandbox(self, extra, flags=(), files=None):
        """Like run_with_fakes, but returns (root, config, env) for a run the test starts itself."""
        root, binary, env = self.make_sandbox()
        for name, body in (("brew", FAKE_BREW), ("npm", FAKE_NPM), ("uv", FAKE_UV), ("claude", FAKE_CLAUDE),
                           ("pgrep", FAKE_PGREP), ("osascript", FAKE_OSASCRIPT), ("open", FAKE_OPEN)):
            write_executable(binary / name, body)
        for flag in flags:
            (root / flag).write_text("")
        for name, content in (files or {}).items():
            (root / name).write_text(content)
        (root / "calls.log").write_text("")
        conf = root / "test.conf"
        conf.write_text(SAFE_SETTINGS + f"EXTRA_PATH={shlex.quote(str(binary))}\n" + extra)
        return root, conf, env

    def stop_engine(self, root, conf, env, mode, ready, sig, group=True):
        """Start the engine, wait until ready(root) is true, send sig (to its process group or only to it)."""
        proc = subprocess.Popen([BASH, str(RUN_ENGINE), "--config", str(conf), "--report-dir", str(root / "reports"),
                                 *mode.split()], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, env=env, start_new_session=True, text=True)
        self.addCleanup(lambda: proc.poll() is None and os.killpg(proc.pid, signal.SIGKILL))
        deadline = time.time() + 15
        while time.time() < deadline and not ready(root):
            time.sleep(0.1)
        self.assertTrue(ready(root), "the engine never got to the point to stop it")
        time.sleep(0.4)
        (os.killpg if group else os.kill)(proc.pid, sig)
        out, _ = proc.communicate(timeout=30)
        report = next((root / "reports").glob("*.md"))
        return proc.returncode, out, report.read_text(), report

    def test_stopped_during_a_cask_upgrade_reopens_the_app(self):
        # Review 3 bug 1: the app quit for the upgrade stayed closed and the report did not say so.
        root, conf, env = self.fake_sandbox(
            "UPDATE_BREW_CASKS=1\nQUIT_AND_REOPEN_APPS=1\n", flags=("slow-upgrade",), files=self.cask_app_files())
        rc, out, text, report = self.stop_engine(
            root, conf, env, "--apply", lambda r: "brew upgrade --cask" in (r / "calls.log").read_text(), signal.SIGTERM)
        self.assertEqual(rc, 143)
        self.assertIn("這次執行被中斷（收到 TERM）", text)
        self.assertIn("- ↩️ 中斷前為了升級關掉的 Fake GUI Test 已重新開啟", text)
        self.assertIn("open -a Fake GUI Test", (root / "calls.log").read_text())
        self.assertEqual(out.strip().splitlines()[-1], str(report))
        self.assertFalse((root / "reports" / ".lock").exists())

    def test_other_signals_also_end_with_the_interrupted_line(self):
        # Review 3 bug 4: INT and QUIT (bash 3.2 left the lock on QUIT), USR1, ALRM and PIPE.
        cases = [(signal.SIGINT, "INT", True), (signal.SIGQUIT, "QUIT", True), (signal.SIGQUIT, "QUIT", False),
                 (signal.SIGUSR1, "USR1", False), (signal.SIGALRM, "ALRM", False), (signal.SIGPIPE, "PIPE", False)]
        for sig, name, group in cases:
            with self.subTest(signal=name, group=group):
                root, conf, env = self.fake_sandbox('CHECKS=("必要服務|false" "慢檢查|sleep 2")\n')
                ready = lambda r: any("必要服務" in f.read_text() for f in (r / "reports").glob("*.md"))
                rc, out, text, report = self.stop_engine(root, conf, env, "--dry-run", ready, sig, group)
                self.assertEqual(rc, 128 + sig.value)
                self.assertIn(f"- ⛔ 這次執行被中斷（收到 {name}），到這裡為止失敗步驟：1／警告：0", text)
                self.assertEqual(out.strip().splitlines()[-1], str(report))
                self.assertFalse((root / "reports" / ".lock").exists())

    def test_checks_that_call_say_or_log_reach_the_system_commands(self):
        # Review 3 bug 2: the engine's own say and log functions used to answer inside CHECKS.
        def prepare(root, binary):
            for name in ("say", "log"):
                write_executable(binary / name, f'#!/bin/sh\necho "{name} $*" >> "$FAKE_DIR/calls.log"\nexit 1\n')
        result, report, root = self.run_report(
            'CHECKS=("系統 say|say -o \\"$CONFIG_DIR/x.aiff\\" 測試" "系統 log|log show --last 1m")\n', prepare=prepare)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("- ⛔ 系統 say（詳見", report)
        self.assertIn("- ⛔ 系統 log（詳見", report)
        self.assertIn("say -o", (root / "calls.log").read_text())

    def test_latest_cask_is_reported_as_reinstalled(self):
        # Review 3 bug 3: --greedy stays (the user's choice); a `version :latest` cask is reinstalled, not upgraded.
        files = {"cask.txt": "fake-font (latest) != latest\nfake-app (1.0) != 2.0\n"}
        result, report, calls = self.run_with_fakes("UPDATE_BREW_CASKS=1\n", mode="--apply", files=files)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("brew upgrade --cask --greedy fake-font", calls)
        self.assertIn("- ✅ cask fake-font 已重新安裝（:latest，沒有版本可比）", report)
        self.assertIn("- ✅ cask fake-app 已升級", report)
        self.assertNotIn("fake-font 已升級", report)
        self.assertNotIn("fake-font（", report)

    def test_help_and_docs_list_every_exit_code(self):
        # Review 3 bug 6: exit 1 also for a failed --init-config; 128 + signal when stopped from outside.
        root, _, env = self.make_sandbox()
        help_text = self.run_engine("--help", env=env).stdout
        self.assertIn("--init-config could not write the config", help_text)
        self.assertIn("128 + the signal number", help_text)
        skill = (ENGINE.parents[1] / "SKILL.md").read_text()
        scheduling = (ENGINE.parents[1] / "references" / "scheduling.md").read_text()
        for text in (skill, scheduling):
            self.assertIn("128", text)
            self.assertIn("這次執行被中斷", text)

    def test_config_cannot_change_mode_quick_or_ifs(self):
        # Review 3 suggestion: these come from the command line; a config setting them is ignored.
        result, report, root = self.run_report(
            'MODE=apply\nQUICK=1\nIFS=,\n'
            'EXTRA_INSTALLERS=("本機合成安裝|printf done > \\"$CONFIG_DIR/marker\\"")\nCHECKS=("正常服務|true")\n')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("WARNING: the config sets MODE, QUICK or IFS", result.stderr)
        self.assertFalse((root / "marker").exists())
        self.assertIn("dry-run：不執行", report)
        self.assertIn("- ✅ 正常服務", report)

    def test_config_that_unsets_ifs_still_runs(self):
        # Final verification: `unset IFS` in a config hit set -u on the IFS check and stopped the run.
        result, report, _root = self.run_report('unset IFS\nCHECKS=("正常服務|true")\n')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("unbound variable", result.stderr)
        self.assertNotIn("未綁定的變數", result.stderr)
        self.assertIn("WARNING: the config sets MODE, QUICK or IFS", result.stderr)
        self.assertIn("- ✅ 正常服務", report)

    # ---- follow-up fixes (2026-12-19) ----------------------------------------------------------

    @staticmethod
    def global_lock(root):
        return root / "home" / ".local" / "state" / "weekly-update-check" / "run.lock"

    @staticmethod
    def lock_host():
        """The host name the engine writes into a lock (ComputerName on macOS, else hostname)."""
        for command in (["scutil", "--get", "ComputerName"], ["hostname"]):
            try:
                out = subprocess.run(command, capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL,
                                     env={"PATH": SYSTEM_PATH})
            except OSError:
                continue
            if out.returncode == 0 and out.stdout.strip():
                return out.stdout.rstrip("\n")
        return "unknown"

    @staticmethod
    def leftover(marker):
        """Processes whose command line still carries the marker (a step that was not stopped)."""
        out = subprocess.run(["ps", "-A", "-o", "command="], capture_output=True, text=True, stdin=subprocess.DEVNULL)
        return [line for line in out.stdout.splitlines() if marker in line]

    def test_global_lock_keeps_runs_with_different_report_folders_apart(self):
        # Follow-up 1: the lock used to live in the report folder only. A --dry-run --quick takes it too.
        root, conf, env = self.fake_sandbox('STATUS_COMMANDS=("慢的版本查詢|sleep 4; echo 甲 1.0")\n')
        first = subprocess.Popen([BASH, str(RUN_ENGINE), "--config", str(conf), "--report-dir", str(root / "reports-a"),
                                  "--dry-run", "--quick"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, env=env, start_new_session=True, text=True)
        self.addCleanup(lambda: first.poll() is None and os.killpg(first.pid, signal.SIGKILL))
        owner = self.global_lock(root) / "owner"
        deadline = time.time() + 15
        while time.time() < deadline and not owner.exists():
            time.sleep(0.1)
        text = owner.read_text()
        self.assertIn(f"pid={first.pid}\n", text)
        self.assertIn(f"host={self.lock_host()}\n", text)
        self.assertRegex(text, r"started=\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\n")
        second = self.run_engine("--config", str(conf), "--report-dir", str(root / "reports-b"), "--apply", env=env)
        self.assertEqual(second.returncode, 1, second.stderr)
        self.assertIn(f"Another run holds {self.global_lock(root)} (pid={first.pid}", second.stderr)
        self.assertFalse(list((root / "reports-b").glob("*.md")))
        self.assertNotIn("upgrade", (root / "calls.log").read_text())
        first.communicate(timeout=30)
        self.assertEqual(first.returncode, 0)
        self.assertFalse(self.global_lock(root).exists())

    def test_global_lock_of_a_run_that_is_gone_is_taken_over(self):
        # Follow-up 1: a dead pid, or a pid that now runs another program, on this host.
        gone = subprocess.Popen(["/usr/bin/true"], stdin=subprocess.DEVNULL)
        gone.wait()
        other = subprocess.Popen(["/bin/sleep", "30"], stdin=subprocess.DEVNULL)
        self.addCleanup(lambda: (other.kill(), other.wait()))
        for pid in (gone.pid, other.pid):
            with self.subTest(pid=pid):
                root, _, env = self.make_sandbox()
                lock = self.global_lock(root)
                lock.mkdir(parents=True)
                (lock / "owner").write_text(f"pid={pid}\nhost={self.lock_host()}\nstarted=2026-12-13 04:30:00\n"
                                            "script=weekly_update_check.sh\n")
                result = self.run_engine("--config", str(root / "safe.conf"), "--report-dir", str(root / "reports"),
                                         "--dry-run", "--quick", env=env)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"WARNING: took over the lock {lock} from a run that is gone (pid={pid}", result.stderr)
                report = next((root / "reports").glob("*.md")).read_text()
                self.assertIn(f"- ⚠️ 接手了過期的鎖 {lock}：上一次執行（pid={pid}", report)
                self.assertIn("失敗步驟：0／警告：1", report)
                self.assertFalse(lock.exists())

    def test_lock_from_another_host_or_without_an_owner_is_left_alone(self):
        # Also a dead pid on this host when ps cannot answer: it may be alive, so the lock stays.
        gone = subprocess.Popen(["/usr/bin/true"], stdin=subprocess.DEVNULL)
        gone.wait()
        here = f"pid={gone.pid}\nhost={self.lock_host()}\nstarted=2026-12-13 04:30:00\nscript=weekly_update_check.sh\n"
        # ps that cannot read the process table may exit 1 with no output, the same answer as "no such pid"
        # (review of the follow-up, item 4).
        cases = [(f"pid={gone.pid}\nhost=another-computer.invalid\nstarted=2026-12-13 04:30:00\n", None), (None, None),
                 (here, 2), (here, 1)]
        for owner, broken_ps in cases:
            with self.subTest(owner=owner, broken_ps=broken_ps):
                root, binary, env = self.make_sandbox()
                if broken_ps:
                    write_executable(binary / "ps", f"#!/bin/sh\necho 'ps: fake failure' >&2\nexit {broken_ps}\n")
                lock = self.global_lock(root)
                lock.mkdir(parents=True)
                if owner:
                    (lock / "owner").write_text(owner)
                result = self.run_engine("--config", str(root / "safe.conf"), "--report-dir", str(root / "reports"),
                                         "--dry-run", "--quick", env=env)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(f"Another run holds {lock}", result.stderr)
                self.assertTrue(lock.is_dir())
                self.assertEqual((lock / "owner").read_text() if owner else None, owner)
                self.assertFalse(list((root / "reports").glob("*.md")) if (root / "reports").exists() else [])

    def test_only_one_of_three_runs_takes_over_a_stale_lock(self):
        # Three runs start together against the same stale lock: one takes it over, the other two stop.
        gone = subprocess.Popen(["/usr/bin/true"], stdin=subprocess.DEVNULL)
        gone.wait()
        root, conf, env = self.fake_sandbox('STATUS_COMMANDS=("慢的版本查詢|sleep 3; echo 甲 1.0")\n')
        lock = self.global_lock(root)
        lock.mkdir(parents=True)
        (lock / "owner").write_text(f"pid={gone.pid}\nhost={self.lock_host()}\nstarted=2026-12-13 04:30:00\n"
                                    "script=weekly_update_check.sh\n")
        runs = [subprocess.Popen([BASH, str(RUN_ENGINE), "--config", str(conf), "--report-dir", str(root / f"reports-{n}"),
                                  "--dry-run", "--quick"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, env=env, start_new_session=True, text=True) for n in range(3)]
        for run in runs:
            self.addCleanup(lambda r=run: r.poll() is None and os.killpg(r.pid, signal.SIGKILL))
        codes = sorted(run.communicate(timeout=40) and run.returncode for run in runs)
        self.assertEqual(codes, [0, 1, 1])
        self.assertEqual(sum(len(list((root / f"reports-{n}").glob("*.md"))) for n in range(3)
                             if (root / f"reports-{n}").exists()), 1)
        self.assertFalse(lock.exists())

    def test_check_that_hangs_is_stopped_at_its_time_limit(self):
        # Follow-up 2: a stuck check used to hold the whole run (and its locks) until it ended.
        def prepare(root, binary):
            write_executable(binary / "hangcheck", "#!/bin/sh\nsleep 30.4321 &\nwait\n")
        start = time.time()
        result, report, root = self.run_report(
            'CHECK_TIMEOUT=2\nCHECKS=("卡住的檢查|hangcheck" "warn:卡住的選用檢查|hangcheck" "之後的檢查|true")\n',
            prepare=prepare)
        self.assertLess(time.time() - start, 25)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("- ⛔ 卡住的檢查（逾時 2 秒，已停止；詳見", report)
        self.assertIn("- ⚠️ 卡住的選用檢查（逾時 2 秒，已停止；詳見", report)
        self.assertIn("- ✅ 之後的檢查", report)
        self.assertIn("失敗步驟：1／警告：1", report)
        self.assertIn("卡住的檢查：逾時（2 秒），已停止", next((root / "reports").glob("*.checks.log")).read_text())
        time.sleep(0.5)
        self.assertEqual(self.leftover("sleep 30.4321"), [])

    def test_every_limited_step_stops_at_its_own_limit(self):
        # Follow-up 2: installers, restarts, report-only versions, --version and claude mcp list.
        def prepare(root, binary):
            write_executable(binary / "hangstep", "#!/bin/sh\nsleep 30.4322 &\nwait\n")
            write_executable(binary / "hangversion", "#!/bin/sh\nexec sleep 30.4323\n")
            write_executable(binary / "claude", "#!/bin/sh\nexec sleep 30.4324\n")
        extra = ('VERSION_TIMEOUT=1\nSTATUS_TIMEOUT=1\nCHECK_TIMEOUT=1\nINSTALLER_TIMEOUT=1\nMCP_LIST_TIMEOUT=1\n'
                 'CHECK_CLAUDE_MCP=1\nVERSION_COMMANDS="hangversion"\n'
                 'EXTRA_INSTALLERS=("卡住的安裝器|hangstep" "之後的安裝器|true")\n'
                 'RESTART_COMMANDS=("卡住的重啟|hangstep")\n'
                 'STATUS_COMMANDS=("卡住的版本查詢|hangstep" "正常的版本查詢|echo 甲 1.0")\n')
        start = time.time()
        result, report, _ = self.run_report(extra, mode="--apply", prepare=prepare)
        self.assertLess(time.time() - start, 40)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("- ⛔ 卡住的安裝器 逾時（1 秒）已停止，詳見", report)
        self.assertIn("- ✅ 之後的安裝器", report)
        self.assertIn("- ⛔ 重啟失敗：卡住的重啟（逾時 1 秒，已停止）", report)
        self.assertIn("- ⚠️ 卡住的版本查詢：逾時（1 秒）已停止，查不到版本", report)
        self.assertIn("- ✅ 正常的版本查詢：甲 1.0", report)
        self.assertIn("- ⛔ claude mcp list 逾時（1 秒）已停止", report)
        self.assertIn("hangversion 逾時（1 秒）已停止，查不到版本", report)
        self.assertIn("- ⛔ 版本查詢逾時（1 秒）：hangversion", report)
        self.assertIn("失敗步驟：4／警告：1", report)
        time.sleep(0.5)
        for marker in ("sleep 30.4322", "sleep 30.4323", "sleep 30.4324"):
            self.assertEqual(self.leftover(marker), [], marker)

    @unittest.skipIf(signal.getsignal(signal.SIGINT) == signal.SIG_IGN, "started with Ctrl-C ignored (a background job)")
    def test_limited_steps_run_as_before(self):
        # A limited step still runs in the foreground: Ctrl-C reaches its commands (a background job would
        # ignore it), and a config function's bare `wait` does not wait for the watchdog.
        probe = ("import signal, sys; sys.exit(0 if signal.getsignal(signal.SIGINT) is signal.default_int_handler"
                 " else 1)")
        start = time.time()
        result, report, _ = self.run_report(
            f'bg_wait() {{ sleep 0.2 & wait; }}\nCHECK_TIMEOUT=30\n'
            f'CHECKS=("Ctrl-C 照常送得到|python3 -c {shlex.quote(probe)}" "背景工作的 wait|bg_wait")\n',
            fake_python=False)
        self.assertLess(time.time() - start, 15)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("- ✅ Ctrl-C 照常送得到", report)
        self.assertIn("- ✅ 背景工作的 wait", report)

    def test_without_perl_steps_run_unlimited_with_a_warning(self):
        result, report, _ = self.run_report('TIMEOUT_PERL=/nonexistent/perl\nCHECK_TIMEOUT=1\n'
                                            'CHECKS=("兩秒的檢查|sleep 2")\n')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("WARNING: no perl at /nonexistent/perl", result.stderr)
        self.assertIn("- ⚠️ 找不到 /nonexistent/perl，這次的版本查詢、檢查、安裝器與 MCP 檢查都沒有逾時保護", report)
        self.assertIn("- ✅ 兩秒的檢查", report)
        self.assertIn("失敗步驟：0／警告：1", report)
        # All limits at 0 is a choice, not a missing tool: no warning.
        result, report, _ = self.run_report('TIMEOUT_PERL=/nonexistent/perl\nVERSION_TIMEOUT=0\nSTATUS_TIMEOUT=0\n'
                                            'CHECK_TIMEOUT=0\nINSTALLER_TIMEOUT=0\nMCP_LIST_TIMEOUT=0\n')
        self.assertNotIn("WARNING", result.stderr)
        self.assertIn("失敗步驟：0／警告：0", report)

    def test_print_config_shows_the_time_limits(self):
        root, _, env = self.make_sandbox()
        result = self.run_engine("--config", str(root / "safe.conf"), "--print-config", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("time limits      version=60 status=120 check=300 installer=1800 mcp-list=120", result.stdout)

    def test_stop_signal_during_a_stuck_check_waits_only_until_its_limit(self):
        # Follow-up 2: a TERM to the engine alone waits for the running step, as before; a stuck step used
        # to keep the run (and its locks) alive until it ended by itself, now only until its time limit.
        root, conf, env = self.fake_sandbox('CHECK_TIMEOUT=3\nCHECKS=("必要服務|false" "卡住的檢查|sleep 30.4325")\n')
        ready = lambda r: any("必要服務" in f.read_text() for f in (r / "reports").glob("*.md"))
        start = time.time()
        rc, out, text, report = self.stop_engine(root, conf, env, "--dry-run", ready, signal.SIGTERM, group=False)
        self.assertLess(time.time() - start, 20)
        self.assertEqual(rc, 143)
        self.assertIn("這次執行被中斷（收到 TERM）", text)
        self.assertEqual(out.strip().splitlines()[-1], str(report))
        time.sleep(0.5)
        self.assertEqual(self.leftover("sleep 30.4325"), [])
        self.assertFalse(self.global_lock(root).exists())

    def test_successful_batch_upgrade_that_left_packages_behind_is_a_warning(self):
        # Follow-up 3: brew or uv exit 0 but the package is still outdated afterwards.
        files = {"formula.txt": "fake-node (26.15.0) < 27.0.1\nfake-lib (1.2.3) < 2.0.0\n",
                 "formula-after.txt": "fake-lib (1.2.3) < 2.0.0\n",
                 "tools.txt": "tool-a v1.0.0 [latest: 2.0.0]\ntool-b v1.0.0 [latest: 2.0.0]\n",
                 "tools-after.txt": "tool-b v1.0.0 [latest: 2.0.0]\n"}
        result, report, calls = self.run_with_fakes("UPDATE_BREW=1\nUPDATE_UV=1\n", mode="--apply", files=files)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(calls.count("brew outdated --formula"), 2)
        self.assertEqual(calls.count("uv tool list --outdated"), 2)
        self.assertIn("- ✅ formula 已升級", report)
        self.assertIn("- ⚠️ brew 回報成功但沒有升級：fake-lib（詳見", report)
        self.assertIn("- ⚠️ uv 回報成功但沒有升級：tool-b（詳見", report)
        self.assertIn("- 大版本：fake-node（formula）26.15.0 → 27.0.1", report)
        self.assertIn("- 這次沒有升級（不用讀升級說明）：fake-lib（formula）1.2.3 → 2.0.0：brew 回報成功但沒有升級", report)
        self.assertIn("- 大版本：tool-a（uv）1.0.0 → 2.0.0", report)
        self.assertIn("- 這次沒有升級（不用讀升級說明）：tool-b（uv）1.0.0 → 2.0.0：uv 回報成功但沒有升級", report)
        self.assertIn("失敗步驟：0／警告：2", report)

    def test_recheck_failure_after_a_successful_batch_is_a_warning(self):
        files = {"formula.txt": "fake-node (26.15.0) < 27.0.1\n"}
        result, report, _ = self.run_with_fakes("UPDATE_BREW=1\n", mode="--apply", flags=("recheck-fails",), files=files)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("- ⚠️ brew 升級後重查落後清單失敗，無法確認是否全部升級", report)
        self.assertIn("- 大版本：fake-node（formula）26.15.0 → 27.0.1", report)
        self.assertIn("失敗步驟：0／警告：1", report)

    @unittest.skipUnless(os.access("/usr/bin/plutil", os.X_OK), "reads Info.plist with macOS plutil")
    def test_app_installed_under_a_target_name_is_quit_by_that_name(self):
        # Follow-up 4: `app "Download.app", target: "Other.app"`, as brew info --json=v2 lists it: the
        # stanza's own target inside the list, and the installed path next to it.
        def plist(exe):
            return ('<?xml version="1.0" encoding="UTF-8"?>\n<plist version="1.0"><dict>'
                    f'<key>CFBundleExecutable</key><string>{exe}</string></dict></plist>\n')
        cases = [
            ({"app": ["Download Name.app", {"target": "Fake Target Test.app"}]}, "Fake Target Test", "faketarget",
             {"Applications/Fake Target Test.app/Contents/Info.plist": plist("faketarget")}),
            ({"app": ["Download Name.app"], "target": "@ROOT@/home/Apps/Fake Path Test.app"}, "Fake Path Test", "fakepath",  # fake HOME under the test root  secret-scan: allow
             {"Apps/Fake Path Test.app/Contents/Info.plist": plist("fakepath")}),
        ]
        for artifact, name, exe, home_files in cases:
            with self.subTest(name=name):
                files = {"cask.txt": "fake-renamed (1.0) != 1.1\n", "running-exe": exe,
                         "caskinfo-fake-renamed.json": json.dumps({"casks": [{"artifacts": [artifact]}]})}
                result, report, calls = self.run_with_fakes(
                    "UPDATE_BREW_CASKS=1\nQUIT_AND_REOPEN_APPS=1\n", mode="--apply", files=files, home_files=home_files)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"pgrep -x {exe}", calls)
                self.assertIn(f'osascript -e tell application "{name}" to quit', calls)
                self.assertNotIn("Download Name", calls)
                self.assertIn(f"- ↩️ 已重新開啟 {name}", report)

    def test_uv_python_variants_are_not_upgraded_as_their_plain_series(self):
        # Follow-up 5: `uv python upgrade 3.14` for a free-threaded 3.14 installs a plain 3.14 next to it.
        files = {"uv-pythons.txt": "cpython-3.14.2+freethreaded-macos-aarch64-none    /x/a/bin/python3.14t\n"
                                   "cpython-3.13.9-macos-aarch64-none    /x/b/bin/python3.13\n"
                                   "cpython-3.15.0a2+debug-macos-aarch64-none    /x/c/bin/python3.15d\n"}
        result, report, calls = self.run_with_fakes("UPDATE_UV=1\nUPDATE_UV_PYTHON=1\n", mode="--apply", files=files)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(re.findall(r"uv python upgrade (\S+)", calls), ["3.13"])
        self.assertIn("- ℹ️ uv Python 的變體不在這裡升級（只升級一般版本）：3.14+freethreaded、3.15+debug", report)
        self.assertIn("失敗步驟：0／警告：0", report)
        files = {"uv-pythons.txt": "cpython-3.14.2+freethreaded-macos-aarch64-none    /x/a/bin/python3.14t\n"}
        result, report, calls = self.run_with_fakes("UPDATE_UV=1\nUPDATE_UV_PYTHON=1\n", mode="--apply", files=files)
        self.assertNotIn("uv python upgrade", calls)
        self.assertNotIn("看不懂", report)
        self.assertIn("失敗步驟：0／警告：0", report)

    def test_launchd_log_folder_is_created_before_loading(self):
        # Follow-up 6: launchd does not create the folder of StandardOutPath; on a new computer it is missing.
        import plistlib
        template = (ENGINE.parents[1] / "assets" / "weekly-update.launchd.plist.template").read_text()
        data = plistlib.loads(template.replace("{{SKILL_DIR}}", "/skill").replace("{{HOME}}", "~").encode())
        folder = os.path.dirname(data["StandardOutPath"])
        self.assertEqual(folder, os.path.dirname(data["StandardErrorPath"]))
        self.assertIn(f"mkdir -p {folder}", template)
        scheduling = (ENGINE.parents[1] / "references" / "scheduling.md").read_text()
        self.assertIn(f"mkdir -p {folder}", scheduling)

    def test_linux_homebrew_is_found_too(self):
        # Follow-up 7: Homebrew on Linux lives in /home/linuxbrew/.linuxbrew (the tests strip all three lines).
        self.assertIn('[ -x /home/linuxbrew/.linuxbrew/bin/brew ] && ! command -v brew', ENGINE.read_text())
        self.assertNotIn("brew shellenv", RUN_ENGINE.read_text())
        self.assertIn("拿掉三行 `brew shellenv`", (ENGINE.parents[1] / "SKILL.md").read_text())

    # ---- review of the follow-up (2026-12-19) ------------------------------------------------

    def test_watchdog_starts_while_a_short_step_is_still_there(self):
        # Review item 1: a step that ended before perl read getppid() left the watchdog watching the
        # process that adopted it (PID 1 on macOS; on Linux maybe `systemd --user`, whose tree it would stop).
        # A slow-starting perl shows it: it notes its parent after the short step has had time to end.
        def prepare(root, binary):
            write_executable(binary / "slowperl", '#!/bin/sh\nsleep 0.3\n'
                             '/bin/ps -o ppid= -p $$ >> "$FAKE_DIR/watchdog-parents"\nexec /usr/bin/perl "$@"\n')
        result, report, root = self.run_report(
            'TIMEOUT_PERL="$CONFIG_DIR/bin/slowperl"\nCHECK_TIMEOUT=5\n'
            'CHECKS=("很短的檢查一|true" "很短的檢查二|true" "很短的檢查三|:")\n', prepare=prepare)
        self.assertEqual(result.returncode, 0, result.stderr)
        time.sleep(1)  # a watchdog that the step did not wait for is still starting when the run ends
        parents = [int(p) for p in (root / "watchdog-parents").read_text().split()]
        self.assertEqual(len(parents), 3)
        self.assertNotIn(1, parents)
        self.assertNotIn("逾時", report)

    def test_late_watchdog_of_one_step_does_not_mark_the_next(self):
        # Review item 2: every step shared one flag file; the watchdog of a step that ended while it was
        # still listing processes wrote it later and the next step read as stopped. A slow ps makes it so.
        # A step that really hangs comes last, so the limits are shown to work in the same run.
        def prepare(root, binary):
            write_executable(binary / "ps", '#!/bin/sh\nsleep 2\nexec /bin/ps "$@"\n')
            write_executable(binary / "hangversion", "#!/bin/sh\nexec sleep 30.4327\n")
        result, report, _ = self.run_report(
            'INSTALLER_TIMEOUT=1\nEXTRA_INSTALLERS=("差一點逾時的安裝器|sleep 2.2")\n'
            'CHECK_TIMEOUT=30\nCHECKS=("接著的檢查|sleep 3.5")\n'
            'VERSION_TIMEOUT=1\nVERSION_COMMANDS="hangversion"\n', mode="--apply", prepare=prepare)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("- ✅ 差一點逾時的安裝器", report)
        self.assertIn("- ✅ 接著的檢查", report)
        self.assertIn("- ⛔ 版本查詢逾時（1 秒）：hangversion", report)
        self.assertIn("失敗步驟：1／警告：0", report)

    def test_background_process_holding_the_output_does_not_defeat_the_limit(self):
        # Review item 3: steps run inside $( ) waited for every process holding their output.
        def prepare(root, binary):
            write_executable(binary / "bgver", "#!/bin/sh\nsleep 8.124 &\necho bgver 1.0\n")
            write_executable(binary / "claude", "#!/bin/sh\nsleep 8.125 &\nprintf 'a: x - ✓ Connected\\n'\n")
        start = time.time()
        result, report, _ = self.run_report(
            'STATUS_TIMEOUT=1\nSTATUS_COMMANDS=("背景佔住輸出|sleep 8.123 & echo 甲 1.0")\n'
            'VERSION_TIMEOUT=1\nVERSION_COMMANDS="bgver"\nMCP_LIST_TIMEOUT=1\nCHECK_CLAUDE_MCP=1\n',
            prepare=prepare)
        self.assertLess(time.time() - start, 6)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("- ✅ 背景佔住輸出：甲 1.0", report)
        self.assertIn("bgver      bgver 1.0", report)
        self.assertIn("- Claude MCP：1 個連線正常，0 個失敗，0 個是其他狀態", report)

    def test_takeover_folder_left_by_a_killed_run_is_cleared(self):
        # Review suggestion: a run killed while taking the lock over left `takeover` behind for good.
        gone = subprocess.Popen(["/usr/bin/true"], stdin=subprocess.DEVNULL)
        gone.wait()
        alive = subprocess.Popen(["/bin/sh", "-c", "sleep 30; :", "weekly_update_check.sh"], stdin=subprocess.DEVNULL)
        self.addCleanup(lambda: (alive.kill(), alive.wait()))
        for taker, cleared in ((gone.pid, True), (alive.pid, False)):
            with self.subTest(cleared=cleared):
                root, _, env = self.make_sandbox()
                lock = self.global_lock(root)
                (lock / "takeover").mkdir(parents=True)
                stale = f"pid={gone.pid}\nhost={self.lock_host()}\nstarted=2026-12-13 04:30:00\nscript=weekly_update_check.sh\n"
                (lock / "owner").write_text(stale)
                (lock / "takeover" / "owner").write_text(
                    f"pid={taker}\nhost={self.lock_host()}\nstarted=2026-12-13 04:31:00\nscript=weekly_update_check.sh\n")
                result = self.run_engine("--config", str(root / "safe.conf"), "--report-dir", str(root / "reports"),
                                         "--dry-run", "--quick", env=env)
                if cleared:
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn(f"cleared {lock}/takeover", result.stderr)
                    self.assertIn(f"WARNING: took over the lock {lock}", result.stderr)
                    self.assertFalse(lock.exists())
                else:
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertTrue((lock / "takeover" / "owner").exists())
                    self.assertEqual((lock / "owner").read_text(), stale)

    # ---- takeover folders without an owner (0.6.2, two reviews) --------------------------------------

    def stale_takeover_sandbox(self, taker=None, age=20 * 60):
        """A sandbox whose global lock belongs to a run that is gone and holds a takeover folder (taker is
        its owner file, none when None) last changed age seconds ago. The engine is copied under a name no
        other process on this computer carries, so the check for other runs sees only what a test starts
        (an open editor or a second test suite cannot change the result).
        Returns (root, binary, env, engine, lock, stale owner)."""
        root, binary, env = self.make_sandbox()
        engine = root / f"wuc-{uuid.uuid4().hex}.sh"
        shutil.copy(RUN_ENGINE, engine)
        gone = subprocess.Popen(["/usr/bin/true"], stdin=subprocess.DEVNULL)
        gone.wait()
        stale = f"pid={gone.pid}\nhost={self.lock_host()}\nstarted=2026-12-13 04:30:00\nscript={engine.name}\n"
        lock = self.global_lock(root)
        (lock / "takeover").mkdir(parents=True)
        (lock / "owner").write_text(stale)
        if taker is not None:
            (lock / "takeover" / "owner").write_text(taker)
        mtime = time.time() - age
        os.utime(lock / "takeover", (mtime, mtime))
        return root, binary, env, engine, lock, stale

    def run_copy(self, engine, root, env, wrapper=()):
        return subprocess.run([*wrapper, BASH, str(engine), "--config", str(root / "safe.conf"), "--report-dir",
                               str(root / "reports"), "--dry-run", "--quick"], text=True, capture_output=True,
                              timeout=30, stdin=subprocess.DEVNULL, env=env)

    def assert_takeover_cleared(self, result, root, lock, warning, report_line):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"WARNING: cleared {lock}/takeover, {warning}", result.stderr)
        self.assertIn(f"WARNING: took over the lock {lock}", result.stderr)
        report = next((root / "reports").glob("*.md")).read_text()
        self.assertIn(f"- ⚠️ 清掉了留下來的 {lock}/takeover：{report_line}", report)
        self.assertIn(f"- ⚠️ 接手了過期的鎖 {lock}", report)
        self.assertIn("失敗步驟：0／警告：2", report)
        self.assertFalse(lock.exists())

    def assert_takeover_blocked(self, result, root, lock, stale):
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(f"Another run holds {lock}", result.stderr)
        self.assertNotIn("cleared", result.stderr)
        self.assertTrue((lock / "takeover").is_dir())
        self.assertEqual((lock / "owner").read_text(), stale)
        self.assertFalse((root / "reports").exists() and list((root / "reports").glob("*.md")))

    NO_OWNER_WARNING = "left by an older engine or a run killed before naming itself"
    NO_OWNER_REPORT = "裡面沒有寫明是哪一次執行"

    def test_takeover_folder_without_an_owner_is_cleared_only_when_safe(self):
        # 0.6.2: a `takeover` folder with no owner file (an older engine's, or a run killed after creating it
        # and before naming itself) blocked every later run for good. It is cleared only when the lock's owner
        # is gone, the folder has not changed for over 10 minutes and no other run of the script is alive;
        # anything else, or anything that cannot be told, still blocks as before.
        cases = [
            ("no owner file, 20 minutes old", None, 20 * 60, None, True),
            ("empty owner file, 20 minutes old", "", 20 * 60, None, True),
            ("no owner file, just made", None, 0, None, False),
            ("no owner file, time in the future", None, -3600, None, False),
            ("another run of the script is alive", None, 20 * 60, "alive", False),
            ("ps cannot list the processes", None, 20 * 60, "ps", False),
        ]
        for label, taker, age, obstacle, cleared in cases:
            with self.subTest(label):
                root, binary, env, engine, lock, stale = self.stale_takeover_sandbox(taker, age)
                if obstacle == "ps":  # ps -p still answers (the owner is gone), the full listing fails
                    write_executable(binary / "ps", '#!/bin/sh\ncase " $* " in *" -A "*) echo "ps: fake failure" >&2; '
                                                    'exit 1 ;; esac\nexec /bin/ps "$@"\n')
                alive = None
                if obstacle == "alive":
                    alive = subprocess.Popen(["/bin/sh", "-c", "sleep 30; :", engine.name], stdin=subprocess.DEVNULL)
                try:
                    result = self.run_copy(engine, root, env)
                finally:
                    if alive:
                        alive.kill()
                        alive.wait()
                if cleared:
                    self.assert_takeover_cleared(result, root, lock, self.NO_OWNER_WARNING, self.NO_OWNER_REPORT)
                else:
                    self.assert_takeover_blocked(result, root, lock, stale)

    def test_takeover_check_that_cannot_tell_other_runs_still_blocks(self):
        # Second review, item 1: the awk that looks for other runs printed nothing when it failed (a full
        # disk under the here-string, say), and nothing counted as "no other run". Only its explicit
        # `none` may count now; here another run is alive while that awk fails or stays silent.
        for label, fake in (("awk fails", "exit 1"), ("awk prints nothing", "exit 0")):
            with self.subTest(label):
                root, binary, env, engine, lock, stale = self.stale_takeover_sandbox()
                write_executable(binary / "awk", f'#!/bin/sh\n[ -n "${{WUC_SELF:-}}" ] && {fake}\nexec /usr/bin/awk "$@"\n')
                alive = subprocess.Popen(["/bin/sh", "-c", "sleep 30; :", engine.name], stdin=subprocess.DEVNULL)
                try:
                    result = self.run_copy(engine, root, env)
                finally:
                    alive.kill()
                    alive.wait()
                self.assert_takeover_blocked(result, root, lock, stale)

    def test_takeover_owner_written_meanwhile_is_not_removed(self):
        # Second review, item 2: clearing removed takeover/owner without reading it again, so an owner that
        # another run wrote after this run looked was deleted with the folder. Here `cat` hands out what is
        # there, then puts another run's owner in its place (from another computer, so no later look may
        # clear it either) and gives the folder its old time back.
        gone = subprocess.Popen(["/usr/bin/true"], stdin=subprocess.DEVNULL)
        gone.wait()
        newcomer = "pid=4242\nhost=another-computer.invalid\nstarted=2026-12-19 04:30:01\nscript=weekly_update_check.sh\n"
        swapping_cat = ('#!/bin/sh\ncase "$1" in */takeover/owner)\n'
                        '  if [ ! -e "$FAKE_DIR/swapped" ]; then\n'
                        '    : > "$FAKE_DIR/swapped"; /bin/cat "$1" 2>/dev/null; rc=$?\n'
                        '    /bin/cp "$FAKE_DIR/newcomer" "$1"; /usr/bin/touch -r "$FAKE_DIR/old-time" "${1%/owner}"\n'
                        '    exit $rc\n  fi ;;\nesac\nexec /bin/cat "$@"\n')
        for label, taker in (("its owner names a run that is gone", "gone"), ("no owner file", None)):
            with self.subTest(label):
                root, binary, env, engine, lock, stale = self.stale_takeover_sandbox()
                if taker == "gone":
                    taker = f"pid={gone.pid}\nhost={self.lock_host()}\nstarted=2026-12-13 04:31:00\nscript={engine.name}\n"
                    (lock / "takeover" / "owner").write_text(taker)
                old = time.time() - 20 * 60
                os.utime(lock / "takeover", (old, old))
                (root / "newcomer").write_text(newcomer)
                (root / "old-time").write_text("")
                os.utime(root / "old-time", (old, old))
                write_executable(binary / "cat", swapping_cat)
                result = self.run_copy(engine, root, env)
                self.assertTrue((root / "swapped").exists())
                self.assert_takeover_blocked(result, root, lock, stale)
                self.assertEqual((lock / "takeover" / "owner").read_text(), newcomer)

    def test_takeover_is_cleared_when_only_the_runs_own_starter_names_the_engine(self):
        # Second review, item 4: the process that started this run (a wrapper, the agent's shell) may carry
        # the engine's name; it is not another run.
        root, binary, env, engine, lock, stale = self.stale_takeover_sandbox()
        starter = (sys.executable, "-c", "import subprocess, sys; sys.exit(subprocess.call(sys.argv[2:]))", engine.name)
        result = self.run_copy(engine, root, env, wrapper=starter)
        self.assert_takeover_cleared(result, root, lock, self.NO_OWNER_WARNING, self.NO_OWNER_REPORT)

    def test_takeover_cleared_for_a_taker_that_is_gone_is_in_the_report(self):
        # Second review, item 4: the folder of a taker that died is cleared with a WARNING and a report line.
        gone = subprocess.Popen(["/usr/bin/true"], stdin=subprocess.DEVNULL)
        gone.wait()
        taker = f"pid={gone.pid}\nhost={self.lock_host()}\nstarted=2026-12-13 04:31:00\nscript=weekly_update_check.sh\n"
        root, binary, env, engine, lock, stale = self.stale_takeover_sandbox(taker, age=0)
        result = self.run_copy(engine, root, env)
        self.assert_takeover_cleared(
            result, root, lock, "left by a run that died while taking the lock over",
            f"接手到一半就停掉的那次執行（pid={gone.pid} host={self.lock_host()} started=2026-12-13 04:31:00 "
            "script=weekly_update_check.sh）已經不在了")

    def test_takeover_without_an_owner_waits_just_over_ten_minutes(self):
        # Second review, item 3: the wait is `find -mmin +10`. On macOS it holds from 601 seconds (measured
        # 2026-12-19: 595 no, 601 yes), so the docs say "over 600 seconds", not 11 minutes.
        for age, cleared in ((570, False), (630, True)):
            with self.subTest(age=age):
                root, binary, env, engine, lock, stale = self.stale_takeover_sandbox(age=age)
                result = self.run_copy(engine, root, env)
                if cleared:
                    self.assert_takeover_cleared(result, root, lock, self.NO_OWNER_WARNING, self.NO_OWNER_REPORT)
                else:
                    self.assert_takeover_blocked(result, root, lock, stale)
        skill = (ENGINE.parents[1] / "SKILL.md").read_text()
        self.assertIn("超過 600 秒沒有變動（`find -mmin +10`；macOS 實測 595 秒不算、601 秒算）", skill)

if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_WEEKLY_UPDATE_CHECK_SCRIPTS_TESTS_TEST_REPORTS_PY_1BBD1AA34D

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
  printf '%s\n' "weekly-update-check：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "weekly-update-check：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "weekly-update-check：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "weekly-update-check：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/weekly-update-check/SKILL.md" && echo "weekly-update-check installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
