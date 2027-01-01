# 41-Clasp + Apps Script Skill 安裝

> 版本：2026-12-28
> 定位：用官方 clasp v3 安全管理 Google Apps Script 的既有專案、新專案、原始碼、manifest、push 與 Web App deployment。

## 為什麼新增獨立 Item

舊版 Item 28 將 Clasp、GAS 與 Netlify 串成一條流程，但 Apps Script 並不只服務 Netlify。本 Item 將 GAS 的雲端原始碼與部署操作抽成 `clasp-setup`；Item 28 則專注 Netlify 前端與交接邊界。

## 來源比較與吸收結果

- 社群來源：[mathruffian-dot/clasp-gas-skill](https://github.com/mathruffian-dot/clasp-gas-skill)
- 檢視 commit：`d8b56933c9768b6591e5af95ff14676d1aeeff2b`（2026-12-28 重新核對）。
- 保留：既有專案 clone／pull、Apps Script Web App 操作、deployment ID 與可選 MCP 提示。
- 改寫：使用 clasp v3 正式指令 `create-script`、`clone-script`、`create-deployment`、`list-deployments`、`update-deployment`、`open-web-app`。
- 不吸收：只寫 `~/.claude/skills`、`~/.agents/skills` 的安裝方式、固定的 Node 版本需求（初版寫 22，現在寫 20 以上）、個人 Gmail 預設、直接組合 `/macros/s/<id>/exec` URL，以及將實驗性 MCP 當預設。
- 實際前置以 live npm `engines` 為準，不寫固定 Node 版本；一律用 `@google/clasp@latest` 取得最新版。
- 指令相容邊界：clasp v3 指令系列的 `create`、`clone`、`deploy`、`deployments`、`list`、`status`、`undeploy` 仍是可用 alias；本 Item 推薦正式 v3 名稱是為了清楚與向前相容，不代表舊名不存在。
- 真正破壞相容的舊形態另列：`login --status` 已移除；`open`／`open --web`／`open --addon` 與 `apis enable|disable` 已重整為獨立 v3 指令。

## 三 Agent 共用契約

- 主版本：`{{SYNC_ROOT}}/skills/clasp-setup`。
- Codex、Claude、AntiGravity 皆透過 Item 16 的 chezmoi 原生 symlink 入口讀取同一 package。
- 共用 CLI：`npx -y @google/clasp@latest`。
- 共用安全邊界：OAuth、新建、pull、push、deployment 與刪除都要依操作類型取得明確授權；不把 Agent 的設定格式直接複製給另一個 Agent。

## 安裝

1. 先完成 Item 16，建立 `{{SYNC_ROOT}}`、共用 skills 主版本與三 Agent 原生入口。
2. 執行文末的「內建 Skill 完整安裝內容」。
3. 開新 Agent 對話或重啟對應 App，讓 skill discovery 重新載入。

## 安裝後預檢

下列指令不改變 Google 授權或 Apps Script 專案：

```bash
node --version
npm --version
npm view @google/clasp@latest version engines --json
npx -y @google/clasp@latest --version
npx -y @google/clasp@latest --help
test -f "{{SYNC_ROOT}}/skills/clasp-setup/SKILL.md"
```

npm 12 起 `npm view --json` 一律輸出陣列（只查一個套件也一樣），`version` 與 `engines` 要從第一個元素讀。

如 npm cache 權限異常，只針對當次作業用 `NPM_CONFIG_CACHE=/private/tmp/clasp-npm-cache`，不放寬整個 home。

## 執行摘要

### 登入

clasp 內建的共用 OAuth 用戶端 **2027-03-01 停用**（官方 README 公告）。新登入一律用自己 Google Cloud 專案的 Desktop app 用戶端，建立步驟在技能的 `references/own-oauth-client.md`；用戶端 JSON 放在本機 secrets 資料夾，不進 repo 或同步資料夾。

```bash
npx -y @google/clasp@latest login --creds "<client-secret.json>"
npx -y @google/clasp@latest show-authorized-user --json 2>&1 | python3 "{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py" auth
```

- `auth` 結束碼 0 是用自己的用戶端登入；3 是還在用內建用戶端，可以繼續，但要告訴使用者停用日；2 是沒登入或登入已失效。
- `login` 會改變本機 OAuth 狀態，必須先說明帳號與 consent 邊界。回報只說明已／未授權，不回傳 email 或 raw JSON。

### 既有線上專案

```bash
npx -y @google/clasp@latest clone-script "<script-id-or-url>" --rootDir "<source-dir>"
```

已有本機 `.clasp.json` 時，先核對 target、Git 狀態與本地變更；`pull` 會寫入本機，不覆蓋未保存的修改。本機伺服器檔用 `.gs` 時，先在 `.clasp.json` 設 `"scriptExtensions": [".gs", ".js"]` 再 `pull`，否則會多出同名 `.js`，之後每次 push 都停在 `Conflicting files found`。

### 新專案

```bash
npx -y @google/clasp@latest create-script --type standalone --title "<title>"
npx -y @google/clasp@latest create-script --type sheets --title "<title>"
npx -y @google/clasp@latest create-script --title "<title>" --parentId "<drive-file-id>"
```

`--type sheets|docs|slides|forms` 會新建 container 與 bound script；要綁定既有 Drive 檔案時，使用 `--parentId` 的 standalone 路線。`--type webapp|api` 會被接受，但只建出 standalone project 並印一段提示，不會設定 manifest 也不會部署；所以直接建 standalone，再自己設定 `webapp` 並部署對應 entry point。

### Push 安全閘門

Clasp push 是整個線上專案的來源同步，不是單檔 patch。執行前要核對 `.clasp.json`、`.claspignore`、Git／備份基線與實際上傳清單。先存清單並檢查，看過結果才跑下一塊：

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
npx -y @google/clasp@latest show-file-status --json > "<暫存資料夾>/clasp-status.json" 2>&1
python3 "$CHECK" file-status --input "<暫存資料夾>/clasp-status.json"
```

Web App 專案在推送前也檢查一次，少了 `webapp` 段可以先補：

```bash
LINT="{{SYNC_ROOT}}/skills/clasp-setup/scripts/web_app_lint.py"
python3 "$LINT" --status "<暫存資料夾>/clasp-status.json"
```

通過後才推送：

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
STATUS="<暫存資料夾>/clasp-status.json"
{ test -f "$CHECK" || { echo "checker not found: $CHECK" >&2; false; }; } && \
  { test -s "$STATUS" || { echo "file status not found, save it first: $STATUS" >&2; false; }; } && \
  npx -y @google/clasp@latest push 2>&1 | python3 "$CHECK" push --approved "$STATUS"
```

- 兩道都交給檢查程式判讀，不要只看 clasp 的結束代碼：結束碼 0 才往下，1 是看不懂輸出、先讀原文再說，2 是有問題要停，3 是要使用者確認（例如推送清單有 `build/`、或有符號連結的程式檔會被 clasp 跳過）。檢查程式要在 clasp 執行時的同一個資料夾跑；不在那裡時，加 `--project-dir <clasp 當時執行的資料夾>`。
- `--approved` 會把實際上傳的檔和核准過的清單比對：clasp 讀不到的檔會直接跳過、不報錯，線上那份就跟著消失；比對不符會以 2 結束。
- push 不要加 `--json`：clasp 跳過符號連結時只在一般模式印 `Security Warning: Skipping symbolic link`，檢查程式靠這行擋下；push 會整包取代線上檔案，被跳過的檔在線上會消失。
- 非互動時 manifest 有變，clasp 會印 `Skipping push.` 並以 0 結束、什麼都沒傳，檢查程式會擋下。
- clasp 只比本機檔和線上同名檔，線上多出來的檔不比；修好 `.claspignore` 後 push 可能回「已是最新」卻沒清掉線上的壞檔。這次一定要上傳時，檢查程式加 `--expect-upload`。
- `push --force` 只是跳過「覆寫線上 `appsscript.json`」的確認；使用者看過 manifest 差異並同意後才加。
- 推送沒有回 0 時，要重存清單、重新檢查再推，不能原樣重跑第二塊。

### Web App deployment

部署前先檢查 manifest 與程式（結束碼 2 不可部署，最常見是 `appsscript.json` 沒有 `webapp` 段；3 要使用者確認公開範圍與執行身分）：

```bash
LINT="{{SYNC_ROOT}}/skills/clasp-setup/scripts/web_app_lint.py"
npx -y @google/clasp@latest show-file-status --json > "<暫存資料夾>/clasp-status.json" 2>&1
python3 "$LINT" --status "<暫存資料夾>/clasp-status.json"
```

這個檢查讀的是**本機檔**，部署用的卻是線上那一份。所以接著把線上內容抓下來和本機比對（唯讀，要先登入）：

```bash
COMPARE="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_online_compare.py"
python3 "$COMPARE"
```

結束碼 0 是線上和本機會推送的內容相同，才可以部署；2 是不同：自己改的就回〈Push 安全閘門〉重新推送，別人改過線上內容就先抓下來合併，不要直接蓋掉；1 是沒辦法比對（例如沒登入），也不可部署；3 是只差換行、檔尾空白這類小地方，或有讀不到的檔，要先問使用者。比對完到部署之間如果有人改了線上內容，仍然擋不住，所以部署後一定要取網址，並用低風險的資料實際試一次；要完全排除，照技能的〈Deploy An Exact Version〉先建版本再部署同一版。

第一次部署：

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
test -f "$CHECK" || { echo "checker not found: $CHECK" >&2; false; } && \
npx -y @google/clasp@latest --json create-deployment --description "<description>" 2>&1 | python3 "$CHECK" deployment
```

之後一律更新同一個 deployment，否則別人手上的網址會停在舊版。先查目前版本：

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
npx -y @google/clasp@latest --json list-deployments 2>&1 | python3 "$CHECK" deployment --deployment-id "<deployment-id>"
```

再更新：

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
test -f "$CHECK" || { echo "checker not found: $CHECK" >&2; false; } && \
npx -y @google/clasp@latest --json update-deployment "<deployment-id>" --description "<description>" 2>&1 | python3 "$CHECK" deployment --deployment-id "<deployment-id>" --previous-version <目前版本號>
```

建立或更新後結束碼是 1 時，先用 `list-deployments` 看有沒有成功，不直接重跑，否則會多建一個。退回舊版的指令在技能的 `references/clasp-v3-workflow.md`〈Roll Back〉。

每次部署與更新之後都要取一次網址；更新後回 2 並印 `No web app entry point found`，代表線上頁面已經打不開，要馬上修 manifest、重新推送、再更新同一個 deployment：

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
npx -y @google/clasp@latest --json open-web-app "<deployment-id>" 2>&1 | python3 "$CHECK" web-app-url
```

以 `open-web-app` 回傳 URL；不將 script ID 當 deployment ID，不手動拼接 `/exec` URL。如要保留原 URL，更新已確認 deployment，不反覆新建。

push 只更新 HEAD，`/exec` 網址仍停在部署當時的版本；push 之後要 `update-deployment`，再用 `list-deployments` 確認該 deployment 的版本號變大了，才算上線。

## 可選實驗性 MCP

Clasp v3 提供 `mcp`，但預設維持 CLI-first。只在使用者明確要求安裝或評估 MCP 時，才先檢查當前 CLI help、工具清單、Agent 原生設定與寫入範圍。不以 MCP 取代本機 Google Workspace MCP 的 Gmail／Drive／Calendar 路由。

## 安全邊界

- `.clasprc.json` 是 OAuth 憑證檔，Unix-like 環境建議權限 `600`；只檢查 metadata，不顯示內容。
- 不把 `.clasprc.json`、OAuth code／refresh token、custom OAuth client、`.env`、script ID 或 secret-bearing log 寫入 repo、LazyPack、Obsidian 或對話摘要。
- 公開 Web App、`ANYONE_ANONYMOUS`、執行身分與敏感資料上傳必須逐案確認。
- 每次雲端寫入都回報專案 target、實際檔案清單、deployment ID、API 返回 URL 與低風險端到端驗證。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`clasp-setup`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- clasp-setup ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "clasp-setup：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "clasp-setup：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/clasp-setup"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
references/agent-platform-notes.md
references/clasp-v3-workflow.md
references/own-oauth-client.md
references/source-adaptation.md
references/web-app-code.md
scripts/clasp_online_compare.py
scripts/clasp_output_check.py
scripts/clasp_project.py
scripts/web_app_lint.py
tests/test_clasp_online_compare.py
tests/test_clasp_output_check.py
tests/test_web_app_lint.py'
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
    printf '%s\n' "clasp-setup：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/clasp-setup.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "clasp-setup：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/clasp-setup.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "clasp-setup：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "clasp-setup：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "clasp-setup：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/clasp-setup"
# clasp-setup/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/SKILL.md" <<'AGENT_LAZYPACK_CLASP_SETUP_SKILL_MD_0E95F5A366'
---
name: clasp-setup
description: "觸發：Apps Script、clasp、GAS Web App、把試算表做成網頁表單；用 clasp 連線、推送、部署與排錯。"
metadata:
  short-description: Safe clasp v3 and Apps Script workflow
  version: "0.5.2"
  last-updated: "2026-12-30"
---

# Clasp + Apps Script

This skill manages Google Apps Script source and deployments through the official
`@google/clasp` CLI. It uses one CLI-first workflow shared by Codex, Claude, and
AntiGravity; browser OAuth and cloud writes remain explicit user-controlled
steps.

## Route And Scope

- Use `npx -y @google/clasp@latest` by default so every run resolves the newest
  release. A global npm install is optional and requires separate authorization.
- This workflow uses the clasp v3 command family. If `--version` reports a newer
  major, compare `--help` against `references/clasp-v3-workflow.md` before use.
- No API key is needed, but login needs an OAuth client. clasp's built-in client
  is switched off on 2027-03-01, so set up the user's own client for new logins
  (`references/own-oauth-client.md`).
- Use this skill for Apps Script project source, manifests, versions, and
  deployments. It does not replace the Google Workspace MCP route for ordinary
  Gmail, Drive, or Calendar operations.
- Clasp's built-in MCP server is experimental. Keep CLI as the default and read
  `references/agent-platform-notes.md` only when the user explicitly asks to
  install or evaluate MCP.
- If Netlify hosts an external frontend, finish the Apps Script backend and
  obtain its verified Web App URL here, then use `netlify-deploy` for the
  frontend boundary.

## Safety Boundaries

- Read-only inspection may check versions, help, local files, Git status, login
  status, file status, project lists, deployment lists, and the online files.
- `login`, `create-script`, `push`, `create-deployment`, `update-deployment`,
  `delete-script`, and `delete-deployment` change credentials or cloud state.
  State the target and wait for explicit authorization before running them.
- Clasp push replaces the online project content as a whole; it is not an
  atomic per-file patch. Before every push, verify the target project, review
  the file status, confirm `.claspignore`, and preserve a recoverable baseline
  in Git or a timestamped backup.
- Never judge clasp by its exit code. Validation errors, a skipped push, and API
  rejections during deployment (for example the version limit) all exit 0, and a
  dead login still reports `loggedIn: true`. Pipe each step through the checker
  below.
- `push --force` only skips clasp's confirmation before it overwrites the
  remote `appsscript.json`. Without it, a changed manifest in an Agent terminal
  (no TTY) uploads nothing. Show the user the manifest diff, and add `--force`
  only after they approve that manifest and file set.
- Do not add time-driven or other installable triggers (`ScriptApp.newTrigger`)
  unless the user asked for them; they keep running under the owner's account
  after the session ends.
- Never expose or commit `.clasprc.json`, OAuth codes, refresh tokens, custom
  OAuth client files, `.env`, or secret-bearing logs. The auth file should be
  readable only by its owner, normally mode `600` on Unix-like systems.
- `.clasp.json` identifies the target script. Do not overwrite an existing file
  or print its script ID unnecessarily. clasp also searches parent folders for
  it, so a command run in a subfolder acts on the parent's project.
- Never make a Web App public or use `ANYONE_ANONYMOUS` without confirming the
  data sensitivity, execution identity, and intended audience. Use the least
  broad Apps Script and OAuth permissions that satisfy the project.
- Do not upload identifiable or sensitive data merely because Apps Script or a
  Sheet is convenient. Follow the requesting project's data and privacy rules.

## Checker

`CHECK` judges clasp's output, `LINT` reads the project's files, and `COMPARE`
compares them with the online files before a push and before a deployment. An Agent often
gets a new shell for every call, so each block below sets them again; copy whole
blocks and run them from the Apps Script project folder. `test -f` stops a
cloud write before it starts when the path is wrong. Replace `<temp>` with one
temporary folder outside the project, and every placeholder with an absolute
path: `~` does not expand inside quotes. All scripts use the same exit codes:

- 0: go on. Read any `WARN` or `note` line first.
- 1: output not recognised, a wrong or empty argument, or a file (such as
  `.clasp.json`) that could not be understood. Nothing was confirmed; read the
  message and fix the command or file first.
- 2: failed or unsafe. Stop and fix it.
- 3: go on only after telling the user what is listed and getting a yes.

## Workflow Selector

1. Audit or install readiness: run only the preflight checks below.
2. Existing online project with no local checkout: use `clone-script` after the
   user identifies the project and destination.
3. Existing local clasp project: inspect `.clasp.json`, Git state, local files,
   and the intended remote before deciding whether to pull or push.
4. New Apps Script project: confirm the empty target folder and project type,
   then use `create-script`.
5. Web App deployment: follow Deploy A Web App, including the lint.
6. Netlify external frontend: complete steps 1-5 here, then hand off only the
   verified Web App URL and HTTP contract to `netlify-deploy`.

Read `references/clasp-v3-workflow.md` for command details, the alias and
breaking-change matrix, and the error map.

## Preflight

Run these without changing auth or cloud state:

```bash
node --version
npm --version
npm view @google/clasp@latest version engines --json
npx -y @google/clasp@latest --version
npx -y @google/clasp@latest --help
```

- Trust the live npm `engines` declaration instead of a hard-coded Node version.
  If Node is missing or outside that range, stop and ask before installing or
  upgrading it.
- From npm 12, `npm view --json` always returns an array, even for one package;
  read the fields from the first element (`[0].version`, `[0].engines`).
- If npm cache permissions fail, use a task-specific temporary cache such as
  `NPM_CONFIG_CACHE=/private/tmp/clasp-npm-cache`; do not broaden the whole home
  directory or Homebrew prefix.
- Check whether `.clasprc.json` exists and inspect only its metadata. Do not
  print its contents. On Unix-like systems, correct an overly broad mode to
  `600` after the user authorizes the permission repair.
- The Apps Script API switch is a browser/account setting at
  `https://script.google.com/home/usersettings` and cannot be read from the
  CLI. Ask the user to confirm it is on before the first create, clone, pull,
  or push. A newly enabled switch can take a few minutes to apply, so continue
  local preparation meanwhile. Do not create a test project merely to probe it
  during an audit.

## Authentication

Check first; the checker never prints the account or client ID:

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
npx -y @google/clasp@latest show-authorized-user --json 2>&1 | python3 "$CHECK" auth
```

- Exit 0: logged in with the user's own client. Exit 3: logged in through the
  built-in client that stops on 2027-03-01; tell the user once and agree on when
  to move. Exit 2: not logged in, or the saved login no longer works.
- For a new login follow `references/own-oauth-client.md`. State which account
  to select and let the user complete consent:

```bash
npx -y @google/clasp@latest login --creds "$HOME/.codex/secrets/clasp_oauth_client.json"
```

- `login` keeps running until Google redirects back to its local callback, so an
  Agent's foreground command can hit the tool timeout first. Start it in the
  background (or ask the user to run it in their own terminal), and if no
  browser window appeared, show the user the printed
  `Authorize clasp by visiting this url:` link unchanged.
- `login --no-localhost` is for a remote machine: it prints the link and then
  asks for the redirect URL to be pasted at a prompt. An Agent shell has no
  keyboard input, so run that variant only in a terminal the user types into.
- Managed Workspace accounts are not categorically unsupported. If
  `admin_policy_enforced` appears, stop and offer an authorized account or the
  domain-admin allowlist route; do not loop login attempts.
- Switching accounts: `logout` deletes the saved default credential before a
  new user-controlled `login`; the global `--user <name>` option keeps a
  separate named credential instead. Both change credential state and need
  authorization.

## Existing Project

1. Confirm project folder and intended online script.
2. If `.clasp.json` exists, inspect its presence and project layout without
   exposing the ID. Do not run `create-script` in that folder.
3. If no local project exists, clone from inside the confirmed destination
   folder; `--rootDir` must be a folder in it:

```bash
npx -y @google/clasp@latest clone-script "<script-id-or-url>" --rootDir "<source-dir>"
```

4. Before `pull`, check Git status or create a timestamped backup because pull
   writes local files. Do not overwrite uncommitted local work.
5. `clone-script` and `pull` save server files as `.js`. If the local files are
   `.gs`, first set `"scriptExtensions": [".gs", ".js"]` in `.clasp.json`;
   otherwise `Code.js` lands beside `Code.gs` and every later push stops with
   `Conflicting files found`.
6. After pull or clone, inspect `appsscript.json`, `.claspignore`, and the exact
   files that belong to Apps Script.

## New Project

Confirm that neither the folder nor a parent has `.clasp.json`, then choose the
project type:

```bash
npx -y @google/clasp@latest create-script --type standalone --title "<title>"
npx -y @google/clasp@latest create-script --type sheets --title "<title>"
npx -y @google/clasp@latest create-script --title "<title>" --parentId "<drive-file-id>"
```

- `--type sheets|docs|slides|forms` creates a new container with a bound script
  and silently ignores `--parentId`.
- `--parentId` without a container `--type` binds to an existing Drive file; the
  ID is the long segment between `/d/` and `/edit` in that file's URL.
- `--type webapp` and `--type api` only create a standalone script; set `webapp`
  or `executionApi` in `appsscript.json` yourself.
- When the server files will be `.gs`, set `scriptExtensions` right after
  creation as in step 5 of Existing Project.
- Creation is a cloud write and requires confirmation.

## Edit And Push

1. Keep only intended Apps Script sources and `appsscript.json` in the push set.
   Use `.claspignore` to exclude frontend builds, `.env`, credentials, local
   output, tests that should not run server-side, and unrelated project files.
   A custom `.claspignore` replaces clasp's default rules, including their
   `node_modules/**` and `.git/**` exclusions. Start it with `**/**` and
   re-include only the intended files: `!appsscript.json`, `!**/*.html`, and
   `!**/*.gs` or `!**/*.js`, whichever the project's server files use.
2. Before writing or changing a page or its server functions, read
   `references/web-app-code.md`. The rules that break real use: call the server
   with `google.script.run` and both handlers, never by fetching the project's
   own `/exec`; send no `Date` objects across; hold `getScriptLock()` around
   every read-then-write; validate input on the server.
3. Run relevant lint or tests, then review the local Git diff.
4. Save the exact upload set and check it. `filesToPush` replaces the remote
   project; `untrackedFiles` stays local:

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
npx -y @google/clasp@latest show-file-status --json > "<temp>/clasp-status.json" 2>&1
python3 "$CHECK" file-status --input "<temp>/clasp-status.json"
```

   For a Web App also lint those files now, so a missing `webapp` section is
   fixed before the push:

```bash
LINT="{{SYNC_ROOT}}/skills/clasp-setup/scripts/web_app_lint.py"
python3 "$LINT" --status "<temp>/clasp-status.json"
```

   Exit 2 of the first check is usually a `.claspignore` mistake: an empty set,
   no manifest in the root folder or a second one in a subfolder, no server file,
   or `node_modules`. Exit 3 lists what the user must confirm: build, test, or
   frontend files in the set, cloud-drive conflict copies such as `Code (1).gs`,
   and code that stays local because it is ignored (also inside whole folders),
   unreadable, in a folder that cannot be opened, a symbolic link, or uncompiled
   `.ts`. The push deletes the online copy of those.
5. A push replaces the whole online project, including changes that somebody
   else, another computer, or the browser editor made. When the project already
   has code online, compare first:

```bash
COMPARE="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_online_compare.py"
python3 "$COMPARE"
```

   Exit 2 is normal here, but every line it lists must be a change made in this
   folder. If one is not, or nobody can tell, follow the steps it prints: fetch
   the current online files with `--keep`, merge, and compare again. On exit 1 the
   online copy is unknown, so do not push yet. Never merge from a `--version`
   copy; it is older than what is online. Then confirm the target project and
   upload set with the user, and the `appsscript.json` diff if it changed.
   clasp has no lock, so push soon after this comparison and repeat it when the
   user's answer took a while.
6. Push without force first, against the approved list:

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
STATUS="<temp>/clasp-status.json"
{ test -f "$CHECK" || { echo "checker not found: $CHECK" >&2; false; }; } && \
  { test -s "$STATUS" || { echo "file status not found, save it first: $STATUS" >&2; false; }; } && \
  npx -y @google/clasp@latest push 2>&1 \
  | python3 "$CHECK" push --approved "$STATUS"
```

7. Read the result. After any exit other than 0, fix the cause and go back to
   step 4: save the file status, compare with the online copy, and let the user
   confirm again. Never rerun a failed push with the old list; `up to date` could
   then hide the failure.
   - Exit 0 with files: report the pushed set. Do not deploy automatically just
     because push succeeded.
   - Exit 0 with `up to date`: nothing was uploaded; never report it as a
     successful upload. Files that exist only online are not noticed (step 8).
     Exit 2 on it means clasp skipped an approved file it could not read.
   - Exit 2, `push skipped`: the online manifest differs and nothing was
     uploaded. Somebody may have changed it online, so repeat steps 4 and 5. After
     the user approved the manifest diff, run the same block with `push --force`.
   - Exit 2, files `approved but not uploaded` or a symbolic-link warning: the
     online copies of those files are already gone. Check their permissions, make
     them readable, real files, and go back to step 4 right away.
   - Do not add `--json` to push; clasp then hides the symbolic-link warning.
8. clasp compares local files with their online copies only. To remove files
   that exist only online (typically browser files pushed before `.claspignore`
   was fixed, seen as `ReferenceError: document is not defined`), add
   `--expect-upload`; if it fails on `up to date`, change one pushed file (a
   comment) and go back to step 4. Step 5 lists the online-only files; check that
   none is somebody else's work.

## Deploy A Web App

A push changes only the project's HEAD, which the `/dev` test URL runs and only
people with edit access to the script can open. Each `/exec` deployment keeps
serving the version it was given until that deployment is updated.

1. Save the file status once more, then lint:

```bash
LINT="{{SYNC_ROOT}}/skills/clasp-setup/scripts/web_app_lint.py"
npx -y @google/clasp@latest show-file-status --json > "<temp>/clasp-status.json" 2>&1
python3 "$LINT" --status "<temp>/clasp-status.json"
```

   Exit 2 blocks the deployment, most often because `appsscript.json` has no
   `webapp` section. Updating a deployment that was created in the browser editor
   without that section takes its `/exec` page down. After a fix, go back to step
   4 of Edit And Push. Exit 3 names the public access level and whose permissions
   the code uses; confirm both. Review every `WARN`.

   Then compare with the online copy, because that is what a deployment uses:

```bash
COMPARE="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_online_compare.py"
python3 "$COMPARE"
```

   It fetches the online files with `clone-script` into a new temporary folder,
   compares each one with what this folder would push, and deletes the folder. It
   changes nothing, but needs network access and the user's login. Deploy only on
   exit 0, or on exit 3 after the user agreed to what it lists, and only when the
   listed files are the ones the user approved before the push. Exit 1 means the
   online copy could not be checked. Exit 2 names the files that differ and prints
   the steps to follow. They start with the current online files, so that a push
   does not erase somebody else's work. Then repeat this whole step.

   Deploy right away. A change made online after this comparison is not seen, so
   steps 5 and 7 stay required. If other people edit the project, deploy an exact
   version instead (`references/clasp-v3-workflow.md`, Deploy An Exact Version).
2. Match `access` to who calls the endpoint. Visitors who are not signed in to
   Google, including any page on another site such as Netlify, need
   `ANYONE_ANONYMOUS`; `ANYONE` means signed-in Google users only and `DOMAIN`
   only the deployer's domain.
3. First deployment:

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
test -f "$CHECK" || { echo "checker not found: $CHECK" >&2; false; } && \
  npx -y @google/clasp@latest --json create-deployment --description "<description>" 2>&1 \
  | python3 "$CHECK" deployment
```

   Keep the deployment ID it prints; every later step needs it.

4. Later releases must update the same deployment, or the URL people already
   have keeps the old code. Read its current version, then require a higher one:

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
npx -y @google/clasp@latest --json list-deployments 2>&1 | python3 "$CHECK" deployment --deployment-id "<deployment-id>"
```

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
test -f "$CHECK" || { echo "checker not found: $CHECK" >&2; false; } && \
  npx -y @google/clasp@latest --json update-deployment "<deployment-id>" --description "<description>" 2>&1 \
  | python3 "$CHECK" deployment --deployment-id "<deployment-id>" --previous-version <current>
```

   Create and update snapshot HEAD as a new version. An omitted `--description`
   clears the existing one. When the check exits 1 or did not run after a create
   or update, the command may still have worked: run the `list-deployments`
   command without the check and read it before trying again. Repeating
   `create-deployment` leaves an extra deployment.

   To roll back, use the Roll Back block in `references/clasp-v3-workflow.md`.
5. After every create or update, get the URL from the API:

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
npx -y @google/clasp@latest --json open-web-app "<deployment-id>" 2>&1 | python3 "$CHECK" web-app-url
```

   Never substitute `scriptId` for `deploymentId` or construct an `/exec` URL.
   Exit 2 with `No web app entry point found` right after an update means the
   live page is down: fix the manifest, push, and update the same deployment.
   Do not repeatedly create deployments.
6. The owner must authorize the script's scopes: open the editor, run one
   function, and consent. With `USER_DEPLOYING` the page itself never asks, so
   repeat this whenever the code needs a new permission. If the "app isn't
   verified" screen appears, confirm that the user's own account owns the
   project and that the listed scopes match the code before they continue
   through Advanced. If either is unclear, stop.
7. Test the `/exec` URL with a low-risk record; for a form several people use,
   submit from two windows at once. Remove test data when required, and ask the
   user to verify the real Sheet or expected result before declaring completion.
8. Check what a stranger gets. The rules are in
   `{{SYNC_ROOT}}/knowledge/security-review-checklist.md`: 9.1 before the
   deployment (no key or sheet ID that should stay private in the page code,
   the server checks who is calling, the version being deployed is the one the
   user approved), 9.2 when `doGet` or `doPost` returns rows about other people
   (return only what that caller may see, never the whole sheet), and 9.3
   after it: open the `/exec` URL in a private window, not signed in to Google.
   The result must match the `access` chosen in step 2 (a public form opens, a
   signed-in-only app sends the visitor to Google's sign-in), with no stack
   trace or internal ID in an error page. The scripted half is
   `python3 {{SYNC_ROOT}}/skills/tool-integration-workflow/scripts/post_deploy_probe.py "<exec-url>" --own-site`;
   on Google's shared host it reads only that page and skips its path list.
   Confirm the page shows the change this version made before reporting it
   as live.

## Failure Handling

- Retry the same login or API error at most twice after applying a specific
  correction. Then stop and offer a browser/manual editor route or an admin
  action instead of looping.
- The checker prints the next step for known messages. Look up anything else in
  the error table of `references/clasp-v3-workflow.md`; login and OAuth client
  errors are in `references/own-oauth-client.md`.
- The `/exec` URL still behaves like the old code after a successful push: the
  deployment still points at an older version; follow Deploy A Web App from step
  1, so that the lint and the comparison run before the update.
- A Web App that worked before an update and is broken after it: the order
  (go back to the last good version first, then read the executions log,
  then the smallest fix) is in
  `{{SYNC_ROOT}}/skills/tool-integration-workflow/references/integration-route-checklist.md`
  "When A Deploy Fails"; going back here is the Roll Back block in
  `references/clasp-v3-workflow.md`.
- Local file or auth permission error: repair only the narrow npm cache or auth
  file boundary and retry after the active Agent reloads its permissions.

## Agent Execution Notes

- Shared steps: use the same `npx -y @google/clasp@latest` commands, OAuth boundary,
  project target, backup rule, file-status gate, `clasp_output_check.py`,
  `web_app_lint.py`, and `clasp_online_compare.py` checks, write confirmation, and
  deployment verification in all three Agents. The comparison runs `npx` itself
  and needs the same network and auth-file permission as clasp.
- Codex adapter: use the terminal and, when sandboxed, grant only the needed
  project root, npm cache, and `{{HOME}}/.clasprc.json`; start a fresh task after
  changing adapter permissions.
- Claude adapter: use the same CLI through Claude's terminal and native
  permission prompts; do not copy Codex TOML into Claude settings.
- AntiGravity adapter: use the same CLI through AntiGravity's terminal and
  native permission prompts; verify the current config surface before any MCP
  experiment.
- Fallback: use the Apps Script browser editor with an explicit copy/paste and
  deployment checklist when CLI login or API access remains blocked.
- Verification: every adapter must report the clasp version, auth state without
  credential disclosure, intended project, exact push set, deployment ID and
  its version after the update, API-returned URL, low-risk end-to-end
  result, and what a signed-out visitor sees (Deploy A Web App, step 8).

## References

- `references/clasp-v3-workflow.md`: command details, manifest values, alias
  matrix, error table, and completion checklist.
- `references/own-oauth-client.md`: the user's own OAuth client, before login or
  when a login is rejected.
- `references/web-app-code.md`: page and server code rules with a working
  starter.
- `references/agent-platform-notes.md`: three Agent discovery/permission notes
  and the optional experimental MCP route.
- `references/source-adaptation.md`: inspected source, official checks, retained
  ideas, and rejected assumptions.
- `scripts/clasp_output_check.py`: judges clasp output by its text; reads stdin
  or `--input` and never calls clasp.
- `scripts/web_app_lint.py`: read-only manifest and code checks on the local
  files, before a push and before a Web App deployment.
- `scripts/clasp_online_compare.py`: fetches the online files and compares them
  with what would be pushed, before a deployment.
- The scripts share `scripts/clasp_project.py` (reads `.clasp.json` the way
  clasp does) and use only the standard library. Tests:
  `python3 -m unittest discover -s tests` in this folder.
AGENT_LAZYPACK_CLASP_SETUP_SKILL_MD_0E95F5A366

# clasp-setup/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/agents/openai.yaml" <<'AGENT_LAZYPACK_CLASP_SETUP_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "Clasp + Apps Script"
  short_description: "Safely maintain and deploy Apps Script with clasp v3"
  default_prompt: "Use $clasp-setup to connect to and safely maintain an Apps Script project."
AGENT_LAZYPACK_CLASP_SETUP_AGENTS_OPENAI_YAML_DEB9755D27

# clasp-setup/references/agent-platform-notes.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/references/agent-platform-notes.md")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/references/agent-platform-notes.md" <<'AGENT_LAZYPACK_CLASP_SETUP_REFERENCES_AGENT_PLATFORM_NOTES_MD_92749FA9A5'
# Agent Platform Notes

The shared package and CLI workflow are authoritative. Native paths and MCP
configurations are adapters only.

## Shared Skill Discovery

- Shared source: `{{SYNC_ROOT}}/skills/clasp-setup`.
- Codex entrypoint: `{{CODEX_HOME}}/skills/clasp-setup`.
- Claude entrypoint: `{{CLAUDE_HOME}}/skills/clasp-setup`.
- AntiGravity entrypoint: `{{GEMINI_CONFIG}}/skills/clasp-setup`.
- Item 16 and chezmoi create the native entrypoint symlinks. Do not copy the
  package into alternate `.agents/skills` or project-vendor directories.

## Browser OAuth

All three Agents use the same clasp credential and user-controlled browser
consent. Use `login --no-localhost` only when the active terminal cannot receive
the local browser callback. Never automate selection of a Google account or
approval of OAuth scopes. All three Agents share one saved login, so moving to
the user's own OAuth client (`own-oauth-client.md`) is done once per computer.

## Permissions

- Shared project access: grant only the intended Apps Script project folder.
- npm: grant the normal npm cache or use a task-specific temporary cache.
- clasp auth: grant only `{{HOME}}/.clasprc.json` when the Agent must refresh it;
  keep Unix mode `600`.
- Do not grant the whole home directory, Homebrew prefix, Google Drive root, or
  secrets directory to solve a narrow CLI permission problem.

## Experimental Clasp MCP

Clasp v3 includes an experimental stdio MCP server:

```bash
npx -y @google/clasp@latest mcp
```

Do not configure it by default. It adds tool definitions and currently exposes
only a limited subset of clasp capabilities. Add it only after the user asks for
long-running Agent-native Apps Script maintenance and accepts the context cost.
It reuses the CLI credential, so the user-controlled `login` and the Apps
Script API switch must already be done; switching credentials needs an MCP
server restart.

### Codex adapter

Verify the current Codex MCP schema before editing `{{CODEX_CONFIG}}`. A current
stdio shape may resemble:

```toml
[mcp_servers.clasp]
command = "npx"
args = ["-y", "@google/clasp@latest", "mcp"]
```

Restart Codex or open a fresh task, then run the current MCP list command.

### Claude adapter

Verify current Claude help first. The official clasp README documents a
native plugin (`/plugin install @google/clasp`, typed inside Claude Code) and a
manual stdio command similar to:

```bash
claude mcp add clasp -- npx -y @google/clasp@latest mcp
```

Do not translate Codex TOML into Claude configuration.

### AntiGravity adapter

Open AntiGravity's current installed-MCP raw configuration from its settings UI
rather than guessing a version-specific file. Configure the same stdio command,
refresh the MCP list, and verify through a read-only action.

### Fallback And Verification

- Fallback: use the shared CLI workflow; MCP is never required to complete an
  Apps Script project.
- Verification: all adapters must identify the same authenticated account
  privately, project target, source set, deployment, and Web App URL. Do not
  accept different result contracts merely because the native tool differs.
AGENT_LAZYPACK_CLASP_SETUP_REFERENCES_AGENT_PLATFORM_NOTES_MD_92749FA9A5

# clasp-setup/references/clasp-v3-workflow.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/references/clasp-v3-workflow.md")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/references/clasp-v3-workflow.md" <<'AGENT_LAZYPACK_CLASP_SETUP_REFERENCES_CLASP_V3_WORKFLOW_MD_4A67B38E4E'
# Clasp v3 Workflow Reference

Use this reference after `SKILL.md` selects the concrete Apps Script task.

## Contents

1. Read-only audit
2. Project lifecycle
3. Web App deployment
4. v2 compatibility and breaking changes
5. Errors and recovery
6. Completion checklist

## Read-Only Audit

Run the preflight commands in `SKILL.md`, then the two that read the account:

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
npx -y @google/clasp@latest show-authorized-user --json 2>&1 | python3 "$CHECK" auth
npx -y @google/clasp@latest list-scripts --json
```

Do not print raw authentication files. The `auth` check reports only whether
the login works and which kind of OAuth client it uses.

## Project Lifecycle

### Existing Online Project

```bash
npx -y @google/clasp@latest clone-script "<script-id-or-url>" --rootDir "<source-dir>"
```

Use `pull` only after preserving uncommitted local work:

```bash
npx -y @google/clasp@latest pull
```

`pull` and `clone-script` write server files with the first extension listed in
`scriptExtensions` of `.clasp.json`, which is `.js` by default. In a folder that
holds `Code.gs`, a pull therefore adds `Code.js`, and `show-file-status` and
`push` stop with `Conflicting files found`. Put `.gs` first when the project
uses `.gs` files:

```json
{ "scriptExtensions": [".gs", ".js"] }
```

`pull` does not delete local files that were removed online.

clasp looks for `.clasp.json` in the current folder and then in each parent. In
a subfolder it lists and pushes the parent's project, with paths that start with
`../`. Work from the project folder. `--project` needs an absolute, real path:
relative paths fail in some releases with `escapes project root`, and paths
through a symbolic link fail with `Content directory is a symlink`.

### New Project

```bash
npx -y @google/clasp@latest create-script --type standalone --title "<title>"
npx -y @google/clasp@latest create-script --type sheets --title "<title>"
npx -y @google/clasp@latest create-script --title "<title>" --parentId "<drive-file-id>"
```

Use `--type sheets|docs|slides|forms` to create a new container and bound
script; with a container type clasp ignores `--parentId` and always creates a
new file. Use `--parentId` with the standalone route to bind to an existing
supported Drive file. If that answers with an invalid-argument or not-found
error for a file that was just created, give the file a title or type something
in it first, then retry once (reported by clasp's maintainer). `--type webapp`
and `--type api` are accepted, but they only create a standalone script and
print a tip; set the `webapp` or `executionApi` manifest resource yourself and
deploy the entry point afterward. The tip spells the key `webApp`; the manifest
key is lowercase `webapp`.
Any other value fails with `Invalid script type "<type>"`.

Never create over an existing `.clasp.json`.

### Push Gate

Clasp replaces the remote source set. Before push:

1. Verify the intended script and folder.
2. Preserve a recoverable Git or timestamped baseline.
3. Review `appsscript.json` and `.claspignore`.
4. Run lint/tests.
5. Save `show-file-status --json` to a temporary file, run the `file-status`
   check on it, and review every path in `filesToPush`.
6. Compare with the online copy (`clasp_online_compare.py`). Every difference
   must be a change made in this folder; merge anything else first. Ask for
   confirmation, then run `push` without `--force`.
7. Read the push output. Without a TTY, a changed `appsscript.json` makes clasp
   print `Skipping push.` (nothing with `--json`) and exit 0 without uploading.
   `--force` only skips that manifest-overwrite confirmation; use it after the
   user approved the manifest diff.
8. Decide whether anything had to change online. clasp pushes only when some
   local file is new or differs from its online copy; files present only
   online are ignored by that comparison. When the goal is to remove online
   files (for example browser files pushed before `.claspignore` was fixed),
   use `--expect-upload`, edit one pushed file if it reports `up to date`, and
   repeat this gate from step 5. The upload itself replaces the full online file
   list, so check in step 6 that no online-only file is somebody else's work.

The status, lint, and push blocks are in `SKILL.md`, Edit And Push. When
online-only files must disappear, push with `--expect-upload`:

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
STATUS="<temp>/clasp-status.json"
{ test -f "$CHECK" || { echo "checker not found: $CHECK" >&2; false; }; } && \
  { test -s "$STATUS" || { echo "file status not found, save it first: $STATUS" >&2; false; }; } && \
  npx -y @google/clasp@latest push 2>&1 \
  | python3 "$CHECK" push --approved "$STATUS" --expect-upload
```

A deployment snapshots the online copy, while `web_app_lint.py` reads the local
files. The two differ when a fix was never pushed, when a file was saved while a
push was running, or when somebody changed the project online or from another
computer. `clasp_online_compare.py` therefore fetches the online files before a
deployment and compares them; see Compare With The Online Copy.

`--approved` compares the uploaded files with the list the user confirmed. It
matters because clasp drops a file it cannot read without printing anything,
and the push then deletes the online copy. That can happen in a Google Drive
folder when a file has not been downloaded to this computer yet, or when it has
no read permission. Drive also creates conflict copies such as `Code (1).gs`;
clasp pushes them like any other file, and functions with the same name replace
each other. The file-status check exits 3 for both.

The file-status check exits 2 when the push set has no `.gs`/`.js` server file
or a manifest anywhere but the root of `rootDir` (clasp sends every
`appsscript.json` as the project manifest, whatever folder it is in). It exits
3 when the user must confirm paths, because a push replaces the online set and
deletes the online copy of anything left out:

- build or test files in the set;
- code files that stay local. clasp lists a fully ignored folder as one line
  such as `lib/`, so the check searches it and names the code files inside. It
  stops after 20,000 entries and says so;
- `.ts` files. clasp 3 does not compile TypeScript and skips them without a
  message unless `scriptExtensions` lists `ts`; bundle them to `.js` first;
- folders that cannot be listed or entered. clasp leaves them out of both lists,
  so the check looks for them itself;
- symbolic links, unless `allowSymlinks` or `--allow-symlinks` pushed them. When
  clasp skips one, push prints `Security Warning: Skipping symbolic link ...`,
  which the push check turns into exit 2, except under `--json`, where the
  warning is not printed.

`Script is already up to date.` does not cover files clasp could not read. With
`--approved` the push check opens each approved file and exits 2 if one fails.

`show-file-status` lists local files only, so it cannot reveal stray online
files. To look at the online files without touching the working folder:

```bash
COMPARE="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_online_compare.py"
python3 "$COMPARE" --keep
```

It prints where the fetched files are; delete that folder afterwards. Running
`clone-script` by hand works only from inside an empty folder that has no
`.clasp.json` above it. From the project folder it prints
`Project file already exists.` and exits 0, and `--rootDir` cannot point outside
the current folder.

A custom `.claspignore` replaces the default rules, including the
`node_modules/**` and `.git/**` exclusions. An allowlist form keeps the upload
set explicit. The file sits next to `.clasp.json`, but its patterns are relative
to `rootDir`. Use `!**/*.js` instead of `!**/*.gs` when the project's server
files are `.js`, as they are after a default clone; with the wrong one the
online code would be deleted:

```text
**/**
!appsscript.json
!**/*.gs
!**/*.html
```

## Web App Deployment

Apps Script Web Apps need `doGet(e)` or `doPost(e)` returning an Apps Script
HTML or text output. The manifest `webapp` resource can define:

```json
{
  "timeZone": "Asia/Taipei",
  "runtimeVersion": "V8",
  "webapp": {
    "executeAs": "USER_DEPLOYING",
    "access": "ANYONE"
  }
}
```

The `webapp` section must be in the pushed manifest of every version you deploy.
A project first deployed from the browser editor may not have it locally; users
report that updating such a deployment through clasp removes its Web App entry
point and the `/exec` page stops opening. `scripts/web_app_lint.py` blocks this
before the deployment, and the `web-app-url` check catches it afterwards.

Choose values intentionally. Google's manifest reference defines the `access`
levels as:

| `access` | Who can call the Web App |
|---|---|
| `MYSELF` | Only the deploying user |
| `DOMAIN` | Signed-in users in the deployer's domain |
| `ANYONE` | Any signed-in Google user |
| `ANYONE_ANONYMOUS` | Anyone, signed in or not |

A frontend hosted elsewhere (for example Netlify) for visitors who are not
signed in can only work with `ANYONE_ANONYMOUS`: a cross-site browser request
does not carry the visitor's Google session, so the stricter levels answer
with a sign-in redirect instead of data. `ANYONE_ANONYMOUS` exposes the
endpoint without login and requires explicit confirmation. Explicit
`oauthScopes` should be the least permissive set that supports the code.

| URL | Runs | Who can open it | Use |
|---|---|---|---|
| `/dev` | The latest pushed code (HEAD) | Accounts with edit access to the script | Testing; never hand it out |
| `/exec` | The version its deployment is pinned to | Whoever `access` allows | Everyone else |

The commands and checks are in `SKILL.md`, Deploy A Web App. Details:

- Without `--versionNumber`, `create-deployment` and `update-deployment`
  snapshot HEAD as a new version first. `list-versions` prints them newest first
  as `<number> - <description>`. A script can hold 200 versions; when it
  is full, clasp prints the API's message, changes nothing, and still exits 0.
  Delete old versions in the editor's project history; clasp has no command for
  it.
- `update-deployment` without `--description` replaces the description with an
  empty one.
- The `@HEAD` entry in `list-deployments` is the `/dev` test deployment. The
  `deployment` check rejects it.
- A script deployed before 2026 may be pinned to a version that still uses the
  retired Rhino runtime. Set `"runtimeVersion": "V8"`, push, and update the
  deployment.

### Compare With The Online Copy

Run it before a push, to see what the push would replace, and before a
deployment. `clasp_online_compare.py` keeps no record of earlier pushes. On every
run it fetches the online files into a folder it has just created, checks that
the clone is complete and belongs to the same script, lists what would be pushed,
and matches the two. It never prints the script ID or any code.

- Names: online files have a name and a type but no extension. `Code.gs` and
  `Code.js` are both the server file `Code`. Letter case and accents must match.
  Two online names that differ only in case cannot be told apart on a Mac or
  Windows disk; rename one.
- Content must be identical. Neither Google's API reference nor clasp's issue
  tracker says that the server changes a file, and clasp itself compares exact
  text before it says `up to date`. If only line endings, a byte order mark, or
  white space at the end differ, the check exits 3 and the user decides. Any other
  difference, including an extra blank line at the start, exits 2.
- Server files share one global scope and load in their online order. When
  `.clasp.json` sets `filePushOrder`, the online order must follow it. clasp does
  not notice a changed order and says `up to date`, so the push must also change
  one file (a comment). clasp compares each entry with the path that
  `show-file-status` prints, extension and `rootDir` included. It ignores an entry
  that matches nothing; the check prints a `NOTE`. Without `filePushOrder` the
  order is not compared.
- The manifest may be written in another key order or layout; its settings must
  be the same.
- clasp lists an empty online file but does not write it to disk. The check
  treats it as empty content.
- Code files or folders that cannot be read exit 3, because clasp leaves them
  out of the push without a message.
- Use `--user <name>` or `--allow-symlinks` when the project is pushed that way.

### Deploy An Exact Version

A change made online between the comparison and the deployment is not seen,
because `create-deployment` and `update-deployment` snapshot whatever is online
at that moment. When other people edit the project, create the version first,
compare that version, and deploy it. A version never changes. Creating one is a
cloud write that needs the user's approval, and a script can hold 200.

```bash
npx -y @google/clasp@latest --json create-version "<description>"
```

```bash
COMPARE="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_online_compare.py"
python3 "$COMPARE" --version <new>
```

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
test -f "$CHECK" || { echo "checker not found: $CHECK" >&2; false; } && \
  npx -y @google/clasp@latest --json update-deployment "<deployment-id>" --versionNumber <new> --description "<description>" 2>&1 \
  | python3 "$CHECK" deployment --deployment-id "<deployment-id>" --expect-version <new>
```

When the comparison exits 2, repeating it with the same number cannot help,
because that version never changes. It is also the wrong thing to merge: it is a
snapshot, and other people may have changed the project online since. Follow the
steps it prints: fetch the current online files with `--keep` and **without**
`--version`, merge what was not made in this folder, compare again without
`--version`, push, run `create-version` again, and compare the new number.

For a first deployment use `create-deployment --versionNumber <new>` and leave
out `--deployment-id`.

### Roll Back

Find the last good version, then point the same deployment at it. HEAD keeps the
newer code, so the next update without `--versionNumber` brings that code back.

```bash
npx -y @google/clasp@latest list-versions
```

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
test -f "$CHECK" || { echo "checker not found: $CHECK" >&2; false; } && \
  npx -y @google/clasp@latest --json update-deployment "<deployment-id>" --versionNumber <old> --description "<reason>" 2>&1 \
  | python3 "$CHECK" deployment --deployment-id "<deployment-id>" --expect-version <old>
```

Then run the `web-app-url` check below: an old version without a `webapp`
section has no page.

### Web App URL

Retrieve the Web App URL from the API-backed command:

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
npx -y @google/clasp@latest --json open-web-app "<deployment-id>" 2>&1 | python3 "$CHECK" web-app-url
```

Do not build a URL from `.clasp.json`; `scriptId` and `deploymentId` are not
interchangeable. Without a TTY the command cannot open a browser and prints
`Open <url> in your browser to continue.` after the JSON object; read the
`url` field rather than parsing the whole output.

## v2 Compatibility And Breaking Changes

Do not use "v2 command" as a synonym for "unavailable." The clasp v3 command family retains
the following compatibility aliases. This workflow uses the canonical v3 names
for clarity and forward durability, not because the aliases are missing.

| Compatibility alias that still works in v3 | Canonical v3 name |
|---|---|
| `create` | `create-script` |
| `clone` | `clone-script` |
| `deploy` | `create-deployment` |
| `redeploy` | `update-deployment` |
| `deployments` | `list-deployments` |
| `list` | `list-scripts` |
| `status` | `show-file-status` |
| `undeploy` | `delete-deployment` |
| `delete` | `delete-script` (deletes the online project) |

The following older command shapes are removed or restructured in v3 and
must use the current form:

| Removed or restructured v2 form | Current form |
|---|---|
| `login --status` | `show-authorized-user` |
| `open` | `open-script` |
| `open --web` | `open-web-app` |
| `open --addon` | `open-container` |
| `apis enable <api>` | `enable-api <api>` |
| `apis disable <api>` | `disable-api <api>` |

Precise scope: among `create`, `deploy`, `deployments`, `list`, `status`, and
`undeploy`, none disappeared in the clasp v3 command family; all remain aliases. In that
shortlist plus `login --status`, only `login --status` is unavailable. The
separate `open ...` and `apis ...` command shapes above are also breaking v2
forms and should not be described as retained aliases.

## Errors And Recovery

Login and OAuth client errors (`invalid_grant`, `disabled_client`,
`client_user_mismatch`, a disabled API) are in `own-oauth-client.md`.

"Push" in this table always means Edit And Push in `SKILL.md` from step 4 on,
including the comparison with the online copy in step 5. A push replaces the
whole online project.

| Signal | Meaning | Response |
|---|---|---|
| `admin_policy_enforced` | Workspace admin blocks the OAuth client | Stop; use an authorized account or request domain-admin allowlisting. |
| `User has not enabled the Apps Script API` | Account-level API switch is off or propagating | Enable it at Apps Script user settings, wait briefly, retry once. |
| `No credentials found` | Clasp has no usable local auth | Run user-controlled login; never paste credentials into project files. |
| `Conflicting files found` | `Code.gs` and `Code.js` both exist, usually after a pull | Compare them, keep one, and put `.gs` first in `scriptExtensions`. |
| Pushed files differ from the approved list | clasp could not read a file and left it out | Make the file readable (download it from Drive, fix permissions) and push again at once. |
| `Content directory is a symlink` / `escapes project root` | The project path was given through a link or as a relative `--project` | `cd` into the real project folder. |
| `Script has reached the limit` or any other API message from a deployment command | The API refused; clasp exits 0 | Nothing was deployed. Fix the cause, then run the command and its check again. |
| `/exec` page "unable to open the file" right after an update | The new version has no `webapp` section, or the owner never authorized the script | Run the `web-app-url` check, restore the manifest section, push, and update the same deployment; then have the owner run a function in the editor. |
| `Deployment ID is required` | Non-interactive open omitted its target | Run `list-deployments`, select the intended ID, and retry explicitly. |
| `No web app entry point found` | The deployment is not exposed as a Web App | Check `doGet`/`doPost`, manifest access settings, and deployment type; also confirm the last push was not skipped. |
| `Skipping push.` | Manifest changed in a non-interactive session; nothing uploaded | Compare with the online copy: somebody may have changed the manifest there. Show the manifest diff; after approval rerun `push --force`. |
| `Script is already up to date.` when online files must go | Local files all match their online copies; online-only files are not compared | Edit one pushed file, push again through `--expect-upload`, then update the deployment. |
| `ReferenceError: document is not defined` in the execution log | Browser code was uploaded as server code | Fix `.claspignore`, force a real push as above, update the deployment. |
| `/exec` still runs old code after push | The deployment points at an older version | Follow Deploy A Web App in `SKILL.md` from step 1. |
| `Invalid script type "<type>"` | `create-script --type` value is unknown | Use a listed type; prefer `standalone` plus an explicit manifest. |
| `Project file already exists.` | The folder already has `.clasp.json` | Confirm the intended project; do not create or clone over it. |
| npm cache `EPERM` | The Agent cannot write npm cache | Use a task-specific cache or narrowly grant the cache path. |
| auth-file `EPERM` | The Agent cannot refresh the local clasp credential | Narrowly grant the auth file, keep mode `600`, then reload the Agent. |

Exit codes are not a reliable signal: the validation messages above
(`Deployment ID is required`, `No web app entry point found`, `Skipping push.`,
`Invalid script type`, `Project file already exists.`), a missing argument, and
invalid-argument replies from the API during `create-deployment` and
`update-deployment` end with exit code 0, while thrown errors such as
`No credentials found.` and unknown commands end with 1. Match on the printed
message or the expected `--json` fields; `scripts/clasp_output_check.py` does
this for `auth`, `file-status`, `push`, `deployment`, and `web-app-url`.

After two failed attempts with the same error, stop and propose the manual Apps
Script editor or a specific admin action.

## Completion Checklist

- Clasp major version and Node engine contract were checked live.
- Authorization is confirmed without publishing account or token details, and the
  user knows if the login still depends on clasp's built-in client.
- The intended script and local folder are unambiguous.
- Local changes and upload set were reviewed, and the push check shows that the
  uploaded files match the approved list.
- `web_app_lint.py` reports no errors and every `WARN` was read. Right before the
  deployment, `clasp_online_compare.py` exited 0, or 3 with the user's approval. Apps
  Script-hosted HTML calls the server through `google.script.run` with a failure
  handler, and read-then-write code holds a script lock.
- First-run authorization scopes were checked against the code before the user
  continued past any unverified-app screen.
- `.claspignore` excludes unrelated and secret-bearing files.
- Push/deployment received explicit authorization.
- The same deployment ID was updated, its version advanced after the last push
  that had to go live, and it still has a Web App URL.
- When files were removed from the push set, a real upload happened and the
  online file list no longer contains them.
- Deployment ID and API-returned Web App URL are recorded safely.
- A low-risk end-to-end check passed and temporary records were removed.
- Netlify handoff, if any, contains only the verified URL and HTTP contract.
AGENT_LAZYPACK_CLASP_SETUP_REFERENCES_CLASP_V3_WORKFLOW_MD_4A67B38E4E

# clasp-setup/references/own-oauth-client.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/references/own-oauth-client.md")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/references/own-oauth-client.md" <<'AGENT_LAZYPACK_CLASP_SETUP_REFERENCES_OWN_OAUTH_CLIENT_MD_CEF9DA5A97'
# Logging In With The User's Own OAuth Client

Read this before any new `login`, and when the `auth` check reports the
built-in client or a rejected login.

## Why

clasp ships with a shared OAuth client. Its maintainers announced that this
client is switched off on **2027-03-01**
([clasp README](https://github.com/google/clasp#bring-your-own-projectcredentials)).
From then on every clasp command that talks to Google fails until the user logs
in with a client from their own Google Cloud project. Web Apps that are already
deployed do not use clasp's client to run, so this concerns maintenance, not
the live pages.

Only clasp releases made after the announcement print the warning, and
`npx ...@latest` can still resolve to one that does not. No warning is not proof
that the login is safe; use the `auth` check.

- New login: set up the user's own client from the start.
- Existing login through the built-in client: it works until that date. Tell
  the user once and agree on when to move.

## What The User Does In The Browser

Creating the project and client and giving consent belong to the user. Show the
steps, then wait.

1. Choose the audience. It decides how long a login lasts:

   | Audience | Use it when | Consequence |
   |---|---|---|
   | Personal | One Google account runs clasp (most cases) | No app review, no "unverified app" screen, no 7-day expiry. Only the creating account can sign in, others get `client_user_mismatch`. The choice is permanent for that project |
   | Internal | The project belongs to the user's Workspace organization | Members only; an admin may still have to allow restricted services |
   | External | Several unrelated accounts must log in | In `Testing` every login expires after 7 days and accounts must be listed as test users. Choose `Publish app` to avoid the expiry; the unverified-app screen then appears |

2. Personal: open <https://console.cloud.google.com/auth/overview/personal>
   with the account that owns the scripts, create a new project, and choose
   application type **Desktop app**. Internal or External: create the project,
   set the audience, then create a **Desktop app** client under Clients.
3. Download the client JSON at once. Google shows the full secret only at
   creation; a lost secret has to be replaced with a new one.
4. In the same project enable the **Apps Script API**. Also enable the **Google
   Drive API** when `list-scripts` or `create-script --type sheets|docs|slides|forms`
   is needed. The switch at `https://script.google.com/home/usersettings` is a
   separate setting and must stay on.
5. Google's client form has a "Use this client for an AI-powered agent" option
   and its help page asks for a separate client for agent use. Tell the user
   that an Agent will run clasp with this client and let them decide. Do not
   reuse the client of another tool, such as a Google Workspace MCP server.

## Store The File And Log In

Keep the JSON out of every repository and synced folder. The shared location is
`$HOME/.codex/secrets/clasp_oauth_client.json`, mode `600`. Never print it.

Move the downloaded file there; `mv -n` keeps an existing file instead of
overwriting it, so check afterwards that the download is gone:

```bash
mkdir -p "$HOME/.codex/secrets" && chmod 700 "$HOME/.codex/secrets"
mv -n "$HOME/Downloads/<downloaded-client-secret.json>" "$HOME/.codex/secrets/clasp_oauth_client.json"
chmod 600 "$HOME/.codex/secrets/clasp_oauth_client.json"
```

`login` waits for the browser, so run it in the background or in the user's own
terminal (`SKILL.md`, Authentication):

```bash
npx -y @google/clasp@latest login --creds "$HOME/.codex/secrets/clasp_oauth_client.json"
```

```bash
CHECK="{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py"
npx -y @google/clasp@latest show-authorized-user --json 2>&1 | python3 "$CHECK" auth
```

The check must exit 0 with `logged in with the user's own OAuth client`.
`Warning: You seem to already be logged in.` is expected when an older login
exists; the new one replaces it. To keep both, add `--user <name>` to `login`
and to every later command. `--creds` is needed only for `login`, because the
saved login remembers its client.

## Problems

| Signal | Cause | Response |
|---|---|---|
| `Invalid credentials` | The file is not an OAuth client JSON | Download the client file again; an API key or service-account file does not work |
| `Invalid redirect URL` | The client JSON lists no redirect URL | Create a Desktop app client and download its JSON |
| `No localhost redirect URL found` | The client is a Web application | Create a Desktop app client |
| `client_user_mismatch` in the browser | A Personal project and a different Google account | Sign in with the account that created the project |
| "App is blocked" or access denied in the browser | External app in Testing without this test user, an organization policy, or extra scopes on the built-in client | Add the test user, ask the admin, or use the user's own client |
| `has not been used in project ... or it is disabled` | The API in step 4 is off | Enable the API named in the message, wait a few minutes, retry once |
| `invalid_grant` after about a week | External audience still in Testing | Publish the app, or start a new Personal project, then log in again |
| `invalid_grant` or `deleted_client` after months | Logins unused for six months stop working, and clients unused for six months are deleted | Log in again; restore or recreate the client if it was deleted |
| `disabled_client`, `invalid_client` | Google no longer accepts the client | Log in with the user's own client |
| `show-authorized-user` says `loggedIn: true` without an email | clasp only sees a saved file; Google did not confirm it | Treat it as logged out; the `auth` check exits 2 |

`invalid_grant`, `disabled_client`, and the missing email were reproduced with
clasp's own code against simulated Google replies. The browser messages come
from Google's documentation and clasp's issue tracker.
AGENT_LAZYPACK_CLASP_SETUP_REFERENCES_OWN_OAUTH_CLIENT_MD_CEF9DA5A97

# clasp-setup/references/source-adaptation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/references/source-adaptation.md")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/references/source-adaptation.md" <<'AGENT_LAZYPACK_CLASP_SETUP_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40'
# Source Adaptation

## Inspected Sources

- Community source: `mathruffian-dot/clasp-gas-skill` (MIT).
- Source commit: `da34a6a6e17ffdc210707c39914adaab99c6c7c7`, first inspected
  2026-08-12; re-audited line by line at
  `d8b56933c9768b6591e5af95ff14676d1aeeff2b` on 2026-11-29 and again, with no new
  commits, on 2026-12-28.
- Official verification: `google/clasp` README, release notes, package metadata,
  source code, and CLI help; Google's Apps Script guides (manifest,
  authorization, Web Apps, client-server communication, locks, quotas, V8); and
  Google Cloud's help pages on OAuth audiences and clients.

The community repository was treated as untrusted static reference. Its install
scripts and embedded instructions were not executed.

## Retained

- CLI-first `pull -> edit -> push` maintenance loop.
- On-demand `npx` use instead of requiring a global install.
- Explicit clasp v3 command names and v2-to-v3 mapping.
- `show-authorized-user --json` for precise login status.
- Existing `.clasp.json` overwrite protection.
- `open-web-app` with an explicit deployment ID in non-interactive sessions.
- API-returned Web App URL instead of confusing `scriptId` and `deploymentId`.
- Headless `login --no-localhost`, managed-account error diagnosis, bounded
  retries, and a browser-editor fallback.
- Clasp MCP as experimental and optional, not the default route.
- Added in the 2026-11-29 audit: `google.script.run` for Apps Script-hosted
  HTML instead of fetching the project's own `/exec`; no unrequested
  installable triggers; asking about the Apps Script API switch before the
  first cloud step; account switching through `logout` or `--user`; the Drive
  file ID location for `--parentId`.

## Changed Or Rejected

- Replaced the source installer's copies to `~/.agents/skills` and
  `~/.claude/skills` with the documented shared `{{SYNC_ROOT}}/skills` package
  and chezmoi-managed native entrypoints.
- Rejected a fixed Node requirement (Node 22 in the source's first version, Node
  20 or later since `d8b5693`). The workflow reads the live npm `engines` field.
- Rejected the blanket claim that v2 command names are unavailable. In the clasp v3
  command family, `create`, `clone`, `deploy`, `deployments`, `list`, `status`, and
  `undeploy` remain compatibility aliases. `login --status` is removed; older
  `open ...` and `apis enable|disable` shapes are separately restructured.
- Replaced "personal Gmail only" with a precise rule: managed Workspace accounts
  may work when their administrator allows the OAuth client; on
  `admin_policy_enforced`, stop and use an authorized route.
- Replaced blanket bans on names or personal data with project-specific data
  minimization and privacy controls.
- Replaced the source's plain `login` through clasp's shared OAuth client with
  the user's own client, because the shared one is switched off on 2027-03-01.
- Limited `google.script.run` guidance to Apps Script-hosted HTML. External
  Netlify frontends use an HTTP Web App contract and the `netlify-deploy` skill.
- Removed automatic QR generation and other adjacent features that were not part
  of the requested Apps Script connection.
- Replaced unconditional unverified-app warning bypass instructions with scope,
  project-ownership, and OAuth verification checks.
- Added the official warning that clasp push replaces the whole remote source
  set, plus backup, file-status, and confirmation gates.
- Corrected the source's claim that `--parentId` makes `--type` irrelevant:
  the installed clasp v3 code does the reverse (a container type creates a new
  file and drops `--parentId`), and `webapp`/`api` are standalone aliases.
- Corrected the source's note that `open-web-app` also opens the browser:
  without a TTY it prints an extra plain-text line after the JSON instead.
- Added facts from the installed clasp v3 code that the source does not cover:
  without a TTY a changed manifest makes `push` skip silently with exit 0
  unless `--force` is given, and command validation errors also exit 0.
  `scripts/clasp_output_check.py` turns those outputs into non-zero exits so
  the push and URL steps cannot pass on the exit code alone.
- Required explicit authorization for create, push, deployment, update, and
  deletion operations.

## 2026-11-30 Audit Against `clasp-netlify-mcp-guide`

The combined guide `mathruffian-dot/clasp-netlify-mcp-guide` (single README, no
license file, so ideas only) was re-read at
`c462722ad56f239858e1feb694158daac7e156d3`. Its clasp half maps onto this skill;
its Netlify half belongs to `netlify-deploy`.

- Taken over, checked against the installed clasp v3 source: push decides
  whether to upload by comparing local files with their online copies only,
  so removing files from the push set needs one edited file to force a real
  upload (the guide's "touch the code file" advice); a real upload replaces
  the online file list. The checker gained `push --expect-upload` for this.
- Taken over: deployments stay on their version after a push, so the change
  goes live only through `update-deployment` or `create-deployment`; the
  guide's redeploy step is now an explicit version check.
- Taken over: relay the printed authorization link when no browser opens.
  Added from the source code: `login` blocks until the callback arrives, and
  `--no-localhost` needs a pasted URL, which an Agent shell cannot provide.
- Taken over: an external frontend for signed-out visitors needs
  `ANYONE_ANONYMOUS`, still behind this skill's explicit confirmation.
- Corrected: the guide says to read `webApp.url`; `open-web-app --json`
  prints a top-level `url` field (that is what the checker reads).
- Kept stricter: the guide always pushes with `-f`; this skill pushes without
  it and adds `--force` only after the user approves the manifest diff.
- Added from the source code: the opt-in `CLASP_ENABLE_USER_HINTS` experiment
  appends `authUser=<account>` to the Web App URL; the checker strips it.
- Added after an independent review of the checker, confirmed against the
  clasp 3 source and a local `show-file-status` run: clasp skips symbolic
  links (file-status shows only the collapsed folder, push prints a security
  warning and still replaces the online set), so the checker now inspects
  untracked paths for links and fails on the push warning; a push set without
  any `.gs`/`.js` file is blocked; paths that need the user's yes exit 3
  instead of 0. "Pushed no files" cannot normally occur (an empty local set
  prints "already up to date"), so the file-status gate is what catches it.

## 2026-12-28 Audit

The source had not changed; the product facts had. Behaviour marked "run" was
reproduced with clasp's own code against an offline stand-in for the Apps Script
API, without a login or a network call.

- Added from the clasp README and release notes: the end date of the built-in
  OAuth client. The npm release that `@latest` resolved to that day did not print
  the warning yet, so the `auth` check reports the client type itself.
- Added from Google Cloud's help pages: the Personal audience, the 7-day expiry
  in Testing, one-time download of the client secret, deletion of unused
  clients, and the separate-client advice for AI agents.
- Added (run): a dead login still prints `loggedIn: true` and exits 0; API
  invalid-argument replies to deployment commands exit 0; an unreadable file is
  left out of a push without a message and disappears online; `pull` writes
  `Code.js` beside `Code.gs` and blocks later pushes; a subfolder uses the
  parent's `.clasp.json`; updating without a description clears it.
- Added from clasp's issue tracker, not reproduced: updating a deployment made
  in the browser editor without a `webapp` manifest section removes its Web App.
- Added from Google's guides, which the source does not cover: failure handlers,
  value types, script locks, formula input, private functions, and runtime
  limits. They are in `web-app-code.md` with a tested starter, and
  `scripts/web_app_lint.py` looks for them.
- Added after an independent review of both scripts (run): code inside fully
  ignored folders, uncompiled `.ts` files, manifests in subfolders, and approved
  files that become unreadable before an "up to date" push are now reported;
  `.clasp.json` is read as JSON5 like clasp does; and the JavaScript scanner
  follows code inside template literals. The scanner's list of top-level
  functions matched the acorn parser on 2,877 real JavaScript files.
- Added after acceptance reviews (run): folders without permission are reported
  although clasp lists them nowhere, and every command block sets its own script
  path and stops before a cloud write when the checker or the approved list is
  missing.
- Tried and removed: a local record of what was pushed, meant to prove before a
  deployment that the online copy equals the local files. It cannot know about
  edits made online or during a push. `clasp_online_compare.py` replaced it: it
  fetches the online files every time and compares them. A random simulation in
  `tests/test_clasp_online_compare.py` checks its answer against the real state,
  and was also run with clasp's own code in place of the model.
- Corrected in this skill after an acceptance review (run): when an exact version
  differed, the advice was to merge that version and push, which could erase
  later online edits by somebody else. Every path to a push now starts from the
  files that are online at that moment, and the tests follow the printed steps
  literally to check it.
- Corrected in this skill: cloning into a folder outside the current one, or
  from inside a project, does not work, although the reference told readers to.
- Corrected in this skill: the suggested `.claspignore` allowlist dropped the
  `.js` files a default clone creates, and `/dev` was called owner-only although
  every editor of the script can open it.

## Distribution Decision

This is a standalone shared global skill. LazyPack Item 41 contains its complete
portable package. `netlify-deploy` retains only the external-frontend integration
boundary and refers Apps Script source/deployment work to this skill.
AGENT_LAZYPACK_CLASP_SETUP_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40

# clasp-setup/references/web-app-code.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/references/web-app-code.md")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/references/web-app-code.md" <<'AGENT_LAZYPACK_CLASP_SETUP_REFERENCES_WEB_APP_CODE_MD_7858D60E48'
# Writing Web App Code That Survives Real Use

Read this before writing or changing a page served by Apps Script and the
server functions behind it. These mistakes push and deploy without any error
and only show up when people use the page.

`scripts/web_app_lint.py` looks for most of them. Its `WARN` lines are text
matches: read the code before you change it or dismiss the line.

## Contents

1. Working starter
2. Page to server calls
3. What can cross the boundary
4. Forms
5. Several people at once
6. Input safety
7. Runtime limits
8. Who the code runs as

## Working Starter

For a script bound to a Sheet that has a tab named `Responses` with a header
row. Write the visible text in the user's language. A standalone script has no
active spreadsheet; use `SpreadsheetApp.openById(...)` there.

`Code.gs`:

```javascript
const SHEET_NAME = 'Responses';

function doGet() {
  return HtmlService.createHtmlOutputFromFile('index')
    .setTitle('Entry form')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1');
}

// Called from the page. Takes and returns plain values only.
function saveEntry(entry) {
  const code = String((entry && entry.code) || '').trim();
  const note = String((entry && entry.note) || '').trim();
  if (!code || code.length > 20 || note.length > 500) {
    throw new Error('Check the code and the note, then send again.');
  }
  const lock = LockService.getScriptLock();
  lock.waitLock(20000); // throws if the lock is not free in time
  try {
    const sheet = SpreadsheetApp.getActive().getSheetByName(SHEET_NAME);
    const number = sheet.getLastRow(); // the header is row 1, so the first entry is 1
    sheet.appendRow([number, new Date(), asText_(code), asText_(note)]);
    SpreadsheetApp.flush(); // finish the write before anyone else gets the lock
    return { number: number };
  } finally {
    lock.releaseLock();
  }
}

// The trailing underscore keeps this out of reach of the page.
function asText_(value) {
  return /^[=+]/.test(value) ? "'" + value : value;
}
```

`index.html`:

```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <base target="_top">
</head>
<body>
  <form id="entry">
    <label>Code <input name="code" maxlength="20" required></label>
    <label>Note <textarea name="note" maxlength="500"></textarea></label>
    <button>Send</button>
    <p id="message" role="status"></p>
  </form>
  <script>
    const form = document.getElementById('entry');
    const button = form.querySelector('button');
    const message = document.getElementById('message');
    form.addEventListener('submit', (event) => {
      event.preventDefault();
      button.disabled = true;
      message.textContent = 'Sending...';
      google.script.run
        .withSuccessHandler((saved) => {
          message.textContent = 'Saved as no. ' + saved.number + '.';
          form.reset();
          button.disabled = false;
        })
        .withFailureHandler((error) => {
          message.textContent = 'Not saved: ' + error.message;
          button.disabled = false;
        })
        .saveEntry({ code: form.elements.code.value, note: form.elements.note.value });
    });
  </script>
</body>
</html>
```

## Page To Server Calls

- `google.script.run.fn()` returns nothing. The result arrives later, in the
  success handler. `const x = google.script.run.fn()` is always `undefined`.
- Always attach `withFailureHandler`. Without it an exception only reaches the
  browser console, and the visitor believes the data was saved.
- Calls run in parallel and finish in any order. When one depends on another,
  start it inside the first one's success handler. At most 10 run at a time and
  browsers allow fewer.
- Disable the submit button while a call is running, or a double click becomes
  two rows.
- Inside the project's own page do not `fetch` its `/exec` URL. An external
  site cannot use `google.script.run`; that is the `netlify-deploy` case.

## What Can Cross The Boundary

| Value | Page to server | Server to page |
|---|---|---|
| Text, number, boolean, null, and arrays or objects made of them | yes | yes |
| `Date`, function, DOM element, circular object, also when nested | the call fails | not allowed |
| A `<form>` element | yes, as the only argument | no |
| `undefined` inside an array | becomes `null` | becomes `null` |

The usual trap is `getValues()`: cells formatted as dates come back as `Date`
objects, so returning the rows breaks as soon as a date column exists. Return
`getDisplayValues()`, or `JSON.stringify(rows)` and parse it on the page.

## Forms

- Call `event.preventDefault()` on submit. Otherwise the frame navigates away
  and the page goes blank.
- When passing the form element itself, it must be the only argument. The
  server receives an object keyed by each field's `name`; values are text and a
  file input becomes a Blob.
- Do not name URL parameters `c` or `sid`; Apps Script reserves them and can
  answer with HTTP 405.

## Several People At Once

- Hold a lock around every read-then-write: next row, serial number, duplicate
  or quota check, counters in script properties.
- Use `LockService.getScriptLock()`. `getDocumentLock()` returns `null` in a
  Web App, and `getUserLock()` only separates runs of the same user.
- `waitLock(ms)` throws when time runs out. `tryLock(ms)` returns `false`, so
  code that ignores its result carries on without a lock.
- Call `SpreadsheetApp.flush()` before `releaseLock()`, and release in
  `finally`. Keep slow work such as mail or `UrlFetchApp` outside the lock.
- Test it: submit from two windows at the same moment and check that both rows
  exist with different numbers.

## Input Safety

- Every top-level server function without a trailing underscore can be called
  by anyone who can open the page, with any arguments. Validate on the server,
  and end internal helpers with `_`.
- Text starting with `=` that is written with `appendRow`, `setValue`, or
  `setValues` becomes a live formula in the owner's Sheet. Prefix it, as
  `asText_` does, or reject it.
- Show data on the page with `textContent`, or `<?= ?>` in templates. `<?!= ?>`
  and `innerHTML` run whatever markup a visitor typed.
- Never send `ScriptApp.getOAuthToken()` or script properties to the page.

## Runtime Limits

- Set `"runtimeVersion": "V8"`. Google stopped running the older Rhino runtime
  after 2026-01-31, and the manifest reference still documents it as the default.
- No `import`/`export`, `setTimeout`, `fetch`, or `URL` on the server; use
  `Utilities.sleep` and `UrlFetchApp`.
- All `.gs` files share one global scope. Two functions with the same name do
  not conflict visibly; one of them just disappears.
- One execution may run 6 minutes. A user may have 30 executions at the same
  time and a script 1,000. With `USER_DEPLOYING` every visitor runs as the
  owner, so assume the limit of 30 applies to all visitors together (inferred
  from the documentation, not measured).

## Who The Code Runs As

| `executeAs` | Permissions used | Authorization |
|---|---|---|
| `USER_DEPLOYING` | The owner's, for every visitor | Visitors see no prompt. The page does not prompt the owner either, so the owner must run a function in the editor once, and again whenever the code needs a new permission |
| `USER_ACCESSING` | The visitor's own | Each visitor signs in and consents, and needs access to the Sheet themselves |

A class or public form that writes to the owner's Sheet normally needs
`USER_DEPLOYING`.

Sources: Google's guides on
[client-server communication](https://developers.google.com/apps-script/guides/html/communication),
[Web Apps](https://developers.google.com/apps-script/guides/web),
[Lock Service](https://developers.google.com/apps-script/reference/lock/lock-service),
[the V8 runtime](https://developers.google.com/apps-script/guides/v8-runtime),
[authorization](https://developers.google.com/apps-script/guides/services/authorization), and
[quotas](https://developers.google.com/apps-script/guides/services/quotas).
AGENT_LAZYPACK_CLASP_SETUP_REFERENCES_WEB_APP_CODE_MD_7858D60E48

# clasp-setup/scripts/clasp_online_compare.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_online_compare.py")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_online_compare.py" <<'AGENT_LAZYPACK_CLASP_SETUP_SCRIPTS_CLASP_ONLINE_COMPARE_PY_463835B71F'
#!/usr/bin/env python3
"""部署前把線上的 Apps Script 內容抓下來，和本機現在會推送的內容逐檔比對。

部署用的是線上那一版，本機檔再正確也不算數，所以直接去看線上：
  1. 建一個全新的空暫存資料夾，在裡面跑 `clone-script`（唯讀，但要已登入）。
  2. 在專案資料夾跑 `show-file-status --json`，取得現在會推送的清單。
  3. 一一對應、比內容，然後刪掉暫存資料夾。
資料夾是這支程式剛建的、內容是剛抓的，script ID 直接從 .clasp.json 讀，抓完再核對一次；都不印出來。
不留、也不讀任何「上次推了什麼」的紀錄。

用法（在 clasp 專案資料夾，推送前與部署前都用）：
  python3 scripts/clasp_online_compare.py
  python3 scripts/clasp_online_compare.py --keep          # 留下目前的線上內容，用來看差在哪、合併別人的修改
  python3 scripts/clasp_online_compare.py --version <N>   # 比對已建立的版本 N；版本不會再變，也可能比線上舊

推送會整包取代線上內容，所以每一條叫人推送的提示，都先要求看過「目前」的線上內容、合併別人的修改。版本 N 是當時
的快照，不能拿來合併。

比對規則：
- 檔名：線上沒有副檔名，只有名稱與類型。本機照 .clasp.json 的 scriptExtensions／htmlExtensions 換算，大小寫與
  Unicode 寫法都要相同。
- 內容：逐字相同才算同。clasp 自己就是逐字比對才會說「已是最新」，官方文件也沒有說伺服器會改內容，所以不替它找
  理由；只有換行、開頭的 BOM 或檔尾空白不同時回 3，讓使用者決定。
- 順序：所有伺服器檔共用一個執行環境，載入順序會影響結果。.clasp.json 有設 filePushOrder 時，線上的順序也要照它；
  沒設就不比。clasp 只比內容，改了 filePushOrder 卻沒改檔案時會說「已是最新」而不重推。clasp 用整段路徑逐字比對
  filePushOrder（副檔名、rootDir 都要寫對），對不到的項目它不理會，這裡會提醒。
- manifest：文字不同但解析後的 JSON 完全相同（鍵的順序、縮排）算相同，會印 NOTE。
- 空檔：線上的空檔 clasp 不會寫到磁碟，以它印出的清單為準，當成空內容比對。

結束代碼（和其他檢查相同）：0 線上就是這些檔；1 沒辦法比對（沒登入、沒網路、參數錯）；2 不同，不可部署；
3 先讓使用者確認列出的事。只有 0，或 3 而且使用者同意，才可以部署。
比對之後到部署之前別人改了線上，這支程式不會知道；要連這段空檔都排除，用 --version。
"""
from __future__ import annotations

import argparse
import contextlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path, PurePosixPath
from typing import Callable, Iterator

from clasp_output_check import find_known_errors, locked_folders, meaningful_lines, scan_untracked, shorten
from clasp_project import CONFIRM, FAILED, OK, UNKNOWN, ConfigError, Project, folded, load_project, normalise, parse_status

SERVER, PAGE, MANIFEST = "SERVER_JS", "HTML", "JSON"
SHOWN_SUFFIX = {SERVER: ".gs", PAGE: ".html", MANIFEST: ".json"}
CLONED = re.compile(r"^Cloned (no files|one file|(\d[\d,.\s]*) files)\.")
CLASP_SECONDS = 180  # 一個 clasp 指令最多等這麼久
MAX_SECONDS = 300  # 從開始抓到比完超過這麼久，線上那份就不算「剛抓的」
STOP_SIGNALS = [getattr(signal, name) for name in ("SIGINT", "SIGTERM", "SIGHUP") if hasattr(signal, name)]
Key = tuple[str, str]  # (線上的名稱, 類型)
Runner = Callable[[list[str], Path], str]


class CannotCompare(Exception):
    """沒辦法比對；code 是要回的結束代碼。"""

    def __init__(self, message: str, code: int = UNKNOWN):
        super().__init__(message)
        self.code = code


def run_clasp(args: list[str], folder: Path) -> str:
    """跑 npx clasp，回傳合在一起的輸出。clasp 的結束代碼不可靠，由呼叫端看文字。"""
    npx = shutil.which("npx")
    if not npx:
        raise CannotCompare("npx was not found; install Node.js or fix PATH")
    # npx 會再開 node；放進自己的程序群組，逾時或被中斷時才能整組停掉，不會在資料夾刪掉之後又寫檔。
    process = subprocess.Popen(
        [npx, "-y", "@google/clasp@latest", *args], cwd=folder, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, start_new_session=True,
    )
    try:
        return process.communicate(timeout=CLASP_SECONDS)[0].decode("utf-8", errors="replace")
    except BaseException as exc:  # 逾時，或中斷訊號變成的 SystemExit
        with on_stop(signal.SIG_IGN):  # 停到一半不再被打斷
            stop_group(process)
        if isinstance(exc, subprocess.TimeoutExpired):
            raise CannotCompare(f"clasp did not answer within {CLASP_SECONDS} seconds; check the network and try again") from exc
        raise


def stop_group(process: subprocess.Popen) -> None:
    """停掉整個程序群組。npx 可能已經先結束、只剩它開的子程序，所以不看 npx 還在不在。"""
    if hasattr(os, "killpg"):
        for _ in range(100):  # 送一次就夠；重複送是為了等到群組裡真的沒有程序，才去刪資料夾
            try:
                os.killpg(process.pid, signal.SIGKILL)  # start_new_session：群組編號就是它的 pid
            except (ProcessLookupError, PermissionError):  # 都結束了（macOS 對只剩殭屍的群組回 PermissionError）
                break
            process.poll()
            time.sleep(0.02)
    elif process.poll() is None:
        process.kill()
    process.wait()


@contextlib.contextmanager
def on_stop(action: object) -> Iterator[None]:
    """這段期間收到中斷訊號時改做 action，結束後還原。不在主執行緒時訊號送不到這裡，略過。"""
    before = {}
    if threading.current_thread() is threading.main_thread():
        before = {name: signal.signal(name, action) for name in STOP_SIGNALS}
    try:
        yield
    finally:
        for name, handler in before.items():
            signal.signal(name, handler)


def leave_cleanly(number: int, _frame: object) -> None:
    """收到中斷訊號時改成正常離開，讓 finally 把程序與暫存資料夾收乾淨。"""
    print("interrupted; the online copy was not confirmed, so do not push or deploy yet", file=sys.stderr)
    sys.exit(128 + number)


def split_type(path: str, server: tuple[str, ...], pages: tuple[str, ...]) -> Key | None:
    """照 clasp 的規則把檔案路徑換成 (線上名稱, 類型)；不會推送的副檔名回傳 None。"""
    folder, _, base = path.rpartition("/")
    stem, suffix = os.path.splitext(base)
    if suffix.lower() in server:
        kind = SERVER
    elif suffix.lower() in pages:
        kind = PAGE
    elif base == "appsscript.json":
        return ("appsscript", MANIFEST)  # 不論在哪個資料夾，clasp 都當成專案的 manifest
    else:
        return None
    # clasp 用 normalize-path 組名稱：反斜線會變成斜線，連續斜線併成一個。
    return (re.sub(r"[\\/]+", "/", f"{folder}/{stem}" if folder else stem), kind)


def shown(key: Key) -> str:
    return key[0] + SHOWN_SUFFIX[key[1]]


def fetch_online(project: Project, folder: Path, options: list[str], version: int | None, run: Runner) -> dict[Key, bytes]:
    """在全新的空資料夾抓線上內容，照線上的順序排；任何一點對不上就丟 CannotCompare。"""
    above = next((f for f in (folder, *folder.parents) if (f / ".clasp.json").exists()), None)
    if above:
        raise CannotCompare(f"{above} holds a .clasp.json, so clasp cannot clone below it; set TMPDIR to another folder")
    text = run([*options, "clone-script", project.script_id, *([str(version)] if version else [])], folder)
    text = text.replace(project.script_id, "<script-id>")
    lines = meaningful_lines(text)
    result = next((match for match in map(CLONED.match, lines) if match), None)
    if not result:
        errors = find_known_errors(text)
        raise CannotCompare("\n".join(["the online copy could not be fetched:", *(errors or lines[:10] or ["clasp printed nothing"])]))
    skipped = [ln for ln in lines if ln.startswith("Security Warning")]
    if skipped:
        raise CannotCompare("\n".join(["clasp did not write every online file:", *skipped]))
    listed = [ln[len("└─ "):] for ln in lines if ln.startswith("└─ ")]
    expected = {"no files": 0, "one file": 1}.get(result[1])
    if expected is None:
        expected = int(re.sub(r"\D", "", result[2]))
    if len(listed) != expected:
        raise CannotCompare(f"clasp reports {expected} online file(s) but lists {len(listed)}; the output is cut off")
    try:
        cloned = load_project(folder)
    except ConfigError as exc:
        raise CannotCompare(f"the fetched folder has no usable .clasp.json: {exc}") from exc
    if cloned.root != folder or cloned.script_id != project.script_id:
        raise CannotCompare("the fetched folder belongs to another script", FAILED)
    names = [folded(name) for name in listed]
    double = sorted({name for name, key in zip(listed, names) if names.count(key) > 1})
    if double:
        raise CannotCompare(
            "these online names differ only in letter case or accents, or repeat, so this disk cannot hold them side by "
            f"side and they cannot be compared: {', '.join(double)}. Rename one of each pair in the browser editor, then "
            + (f"create a new version and compare that number (version {version} never changes)" if version else "run this again")
            + ". Do not push first: a push would replace online code that nobody has looked at", FAILED)
    on_disk = [p.relative_to(folder).as_posix() for p in folder.rglob("*") if not p.is_dir()]
    extra = sorted(name for name in on_disk if name != ".clasp.json" and folded(name) not in names)
    if extra:
        raise CannotCompare(f"the fetched folder holds files that clasp did not list: {', '.join(extra)}")
    online: dict[Key, bytes] = {}
    for name in listed:
        key = split_type(name, (".js",), (".html",))
        if key is None:
            raise CannotCompare(f"unexpected online file: {name}")
        path = folder / name
        online[key] = path.read_bytes() if path.exists() else b""  # clasp 不寫空檔，但清單裡有
    return online


def read_local(
    project: Project, project_dir: Path, files: list[str],
) -> tuple[dict[Key, tuple[str, bytes]], set[Key], list[str]]:
    """回傳 (線上名稱 → (本機路徑, 內容), 讀不到的, 問題)。"""
    local: dict[Key, tuple[str, bytes]] = {}
    unread: set[Key] = set()
    problems: list[str] = []
    for name in files:
        path = Path(os.path.normpath(project_dir.resolve() / name))
        key = split_type(os.path.relpath(path, project.content).replace(os.sep, "/"), project.script_extensions, project.html_extensions)
        if key is None:
            problems.append(f"{name}: unexpected file type in the push set")
        elif key in local:
            problems.append(f"{name} and {local[key][0]} get the same online name; keep one")
        else:
            try:
                local[key] = (name, path.read_bytes())
            except OSError:
                unread.add(key)
                problems.append(f"{name} cannot be read: check its permission first, and that a cloud drive has downloaded it")
    return local, unread, problems


def manifest_value(text: str) -> str | None:
    """manifest 的內容，去掉鍵順序與排版；不是合法 JSON 或有重複的鍵就回傳 None。"""
    def unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
        if len({key for key, _ in pairs}) != len(pairs):
            raise ValueError("repeated key")
        return dict(pairs)

    try:
        return json.dumps(json.loads(text, object_pairs_hook=unique), sort_keys=True)
    except ValueError:
        return None


def plain(text: str) -> str:
    """去掉 BOM、換行寫法與檔尾空白的差別；這些不影響 JavaScript 與 HTML 的執行。"""
    return text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").rstrip()


def compare(local: dict[Key, tuple[str, bytes]], online: dict[Key, bytes]) -> tuple[list[str], list[str], list[str]]:
    """回傳 (不同的地方, 要使用者確認的, 提醒)。"""
    problems = [f"{shown(key)} is online but not in this folder's push set" for key in sorted(online.keys() - local.keys())]
    problems += [f"{local[key][0]} is not online" for key in sorted(local.keys() - online.keys())]
    confirms: list[str] = []
    notes: list[str] = []
    for key in sorted(local.keys() & online.keys()):
        name, data = local[key]
        if data == online[key]:
            continue
        try:
            here, there = data.decode("utf-8"), online[key].decode("utf-8")
        except UnicodeDecodeError:
            problems.append(f"{name} is not UTF-8 text, so clasp uploads it garbled; convert it to UTF-8")
            continue
        if key[1] == MANIFEST and manifest_value(here) is not None and manifest_value(here) == manifest_value(there):
            notes.append(f"{name} has the same settings online, written in another order or layout")
        elif plain(here) == plain(there):
            confirms.append(
                f"{name} differs from the online copy only in line endings, a byte order mark, or white space at its end"
            )
        else:
            pairs = enumerate(zip(here.split("\n") + [None], there.split("\n") + [None]), 1)
            line = next((number for number, (a, b) in pairs if a != b), 0)
            problems.append(f"{name} differs from the online copy" + (f" (first at line {line})" if line else ""))
    return problems, confirms, notes


def check_order(
    project: Project, files: list[str], local: dict[Key, tuple[str, bytes]], online: dict[Key, bytes],
) -> tuple[str, list[str]]:
    """有設 filePushOrder 時，線上的伺服器檔要先照它排；回傳 (問題, clasp 不認的項目)。

    照 clasp 的比法：把項目與檔案路徑（相對於執行 clasp 的資料夾）各自整理後逐字比對，副檔名或 rootDir 寫錯就不算；
    結尾多一個斜線也不算（Node 的 path.normalize 會留著它，Python 的會去掉）。
    只看伺服器檔的順序：HTML 與 manifest 的位置不影響執行。清單以外的檔排在後面就好，不管彼此的順序。
    """
    pushed = {os.path.normpath(name) for name in files}
    keys = {os.path.normpath(name): key for key, (name, _) in local.items()}
    wanted: list[Key] = []
    ignored: list[str] = []
    for entry in project.push_order:
        path = os.path.normpath(entry)
        key = keys.get(path)
        if path not in pushed or entry.endswith("/"):
            ignored.append(entry)
        elif key in online and key[1] == SERVER and key not in wanted:
            wanted.append(key)
    actual = [key for key in online if key[1] == SERVER][: len(wanted)]
    if wanted == actual:
        return "", ignored
    return (
        f"the online files load in another order than filePushOrder says: {', '.join(map(shown, actual))} instead of "
        f"{', '.join(map(shown, wanted))}. clasp does not notice an order change, so the next push must also change one "
        "pushed file (a comment)"
    ), ignored


# 逐字照做也不能蓋掉別人的線上修改：先拿到目前的線上內容，合併，再確認剩下的差異都是自己的，才推送。
LOOK_FIRST = (
    "A push replaces the whole online project. Before you push:",
    "  1. {fetch} to get the files that are online now.",
    "  2. Merge every change in them that was not made in this folder. Server files are saved there as .js.",
    "  3. Run this again without --keep{plain}. Everything it still lists must be a change made in this folder; if not, go back to 1.",
    "  4. Go back to step 4 of Edit And Push and push until its check exits 0 (with --expect-upload when files must disappear online).",
)

DEPLOY_WHEN = "Deploy only on exit 0, or on exit 3 after the user agreed to what it lists."


def next_steps(version: int | None) -> list[str]:
    if not version:
        lines = [line.format(fetch="Run this with --keep", plain="") for line in LOOK_FIRST]
        return ["Do not deploy.", *lines, f"  5. Run this again. {DEPLOY_WHEN}"]
    lines = [line.format(fetch="Run this with --keep and without --version", plain=" and without --version") for line in LOOK_FIRST]
    return [
        f"Do not deploy version {version}. It is a snapshot that never changes, so repeating this command cannot succeed, and the "
        "project may have changed online since then.", *lines,
        f"  5. Create a new version with create-version and compare that new number. {DEPLOY_WHEN}",
    ]


def kept_message(folder: Path, version: int | None, complete: bool) -> str:
    if not complete:
        return (
            f"whatever was fetched is kept in {folder}. It may be incomplete or out of date: do not merge it into this folder. Solve "
            "the error, run this again, and delete the folder when done"
        )
    if version:
        return (
            f"files of version {version} kept in {folder}. This is an old snapshot, not what is online now: do not merge it into "
            "this folder. To get the current online files, run this with --keep and without --version. Delete the folder when done"
        )
    return f"the files that are online now are kept in {folder} (server files as .js); delete the folder when done"


def check(project_dir: Path, folder: Path, options: list[str], version: int | None, run: Runner, list_all: bool = False) -> int:
    project = load_project(project_dir)
    if not project.found:
        raise CannotCompare(f"no .clasp.json for {project_dir.resolve()}; run this in the project folder")
    if not re.fullmatch(r"\w[\w-]*", project.script_id, re.ASCII):
        raise CannotCompare("the scriptId in .clasp.json is missing or not a script ID")
    started = time.monotonic()
    online = fetch_online(project, folder, options, version, run)
    text = run([*options, "show-file-status", "--json"], project_dir)
    try:
        status = parse_status(text)
    except ValueError as exc:
        errors = find_known_errors(text)
        raise CannotCompare("\n".join(["the files to push could not be listed:", *(errors or meaningful_lines(text)[:10])])) from exc
    local, unread, problems = read_local(project, project_dir, status.files)
    # 讀不到的那幾個檔已經報過，不要再說「線上多了它」；別人放上去的檔照樣要列。
    differences, confirms, notes = compare(local, {key: data for key, data in online.items() if key not in unread})
    problems += differences
    if ("appsscript", MANIFEST) not in local.keys() | online.keys():
        problems.append(
            "appsscript.json is neither online nor in this folder's push set, and every project needs it: check that the file "
            "exists, is not ignored, and can be read"
        )
    order, ignored = check_order(project, status.files, local, online)
    if order:
        problems.append(order)
    notes += [
        f"filePushOrder lists {entry}, which matches no pushed file the way clasp compares them, so clasp ignores it and that "
        "order is not applied. Write the path exactly as show-file-status prints it" for entry in ignored
    ]
    left_out = scan_untracked(status.untracked, project_dir, project, [normalise(f) for f in status.files])
    locked, cut_off = locked_folders(project, project_dir)
    hidden = left_out.unreadable + [f"{name}/" for name in locked]
    if left_out.cut_off or cut_off:
        confirms.append(
            "this folder holds too many files to search them all, so unreadable code that clasp leaves out may have been missed; "
            "move large output folders out of the project, or confirm that nothing is missing from the list"
        )
    if hidden:
        confirms.append(
            f"these cannot be read, so clasp leaves them out and nobody can tell whether they belong online: {', '.join(hidden)}"
        )
    if time.monotonic() - started > MAX_SECONDS:
        raise CannotCompare("this took too long, so the online copy may be out of date; run it again")
    for label, lines in (("ERROR", problems), ("CONFIRM", confirms), ("NOTE", notes)):
        for line in lines:
            print(f"{label}: {line}")
    where = f"version {version}" if version else "the online copy"
    if problems:
        print(f"ERROR: {where} is not what this folder would push.")
        print("\n".join(next_steps(version)))
        return FAILED
    print(f"{'apart from that, ' if confirms else ''}{where} holds exactly the {len(local)} file(s) this folder would push:")
    names = sorted(name for name, _ in local.values())  # 相同不等於核准過，列出來讓使用者看得到
    for line in [f"  {name}" for name in names] if list_all else shorten(names):
        print(line + ("; add --list-all to see every name" if line.startswith("  ... and ") and not list_all else ""))
    if version:
        print(f"deploy this same version: add --versionNumber {version}")
    return CONFIRM if confirms else OK


class Parser(argparse.ArgumentParser):
    """參數打錯時以 1 結束；2 在這裡代表「不同，不可部署」。"""

    def error(self, message: str):
        self.print_usage(sys.stderr)
        self.exit(UNKNOWN, f"{self.prog}: error: {message}\n")


def main(argv: list[str] | None = None, run: Runner = run_clasp) -> int:
    parser = Parser(description="Fetch the online Apps Script files and compare them with what this folder would push.")
    parser.add_argument("--project-dir", default=".", help="the clasp project folder (default: current folder)")
    parser.add_argument("--version", type=int, help="compare this existing version instead of the current online code")
    parser.add_argument("--user", help="named clasp login, when the project uses `clasp --user <name>`")
    parser.add_argument("--allow-symlinks", action="store_true", help="when the project is pushed with clasp's --allow-symlinks")
    parser.add_argument("--keep", action="store_true", help="keep the fetched files and print where they are; with --version these are old files, not for merging")
    parser.add_argument("--list-all", action="store_true", help="on success, print every file name instead of the first 20")
    args = parser.parse_args(argv)
    if "" in (args.project_dir, args.user) or not Path(args.project_dir).is_dir():
        parser.error("--project-dir must be a folder and --user a name; a variable in the command was probably not set")
    if args.version is not None and args.version < 1:
        parser.error("--version must be 1 or higher")
    for name in ("clasp_config_project", "clasp_config_ignore"):
        if os.environ.get(name):
            parser.error(f"unset {name} first; it would point clasp at another project")
    options = (["--user", args.user] if args.user else []) + (["--allow-symlinks"] if args.allow_symlinks else [])
    with on_stop(leave_cleanly):
        return compare_and_clean_up(args, options, run)


def compare_and_clean_up(args: argparse.Namespace, options: list[str], run: Runner) -> int:
    folder = None
    complete = False
    try:
        folder = Path(tempfile.mkdtemp(prefix="clasp-online-")).resolve()
        result = check(Path(args.project_dir), folder, options, args.version, run, args.list_all)
        complete = True
        return result
    except CannotCompare as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        print("The online copy was not confirmed, so do not push or deploy yet.", file=sys.stderr)
        return exc.code
    except (OSError, ValueError) as exc:  # ConfigError 也是 ValueError
        print(f"ERROR: cannot compare: {exc}", file=sys.stderr)
        return UNKNOWN
    finally:
        if folder is None:
            pass
        elif args.keep:
            print(kept_message(folder, args.version, complete), file=sys.stderr)
        else:
            with on_stop(signal.SIG_IGN):  # 刪到一半不再被打斷
                shutil.rmtree(folder, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_CLASP_SETUP_SCRIPTS_CLASP_ONLINE_COMPARE_PY_463835B71F

# clasp-setup/scripts/clasp_output_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py" <<'AGENT_LAZYPACK_CLASP_SETUP_SCRIPTS_CLASP_OUTPUT_CHECK_PY_C114B91F7E'
#!/usr/bin/env python3
"""檢查 clasp 的輸出文字，不靠結束代碼判斷成敗。

clasp v3 的指令驗證錯誤（例如 `Deployment ID is required.`）、`Skipping push.`，以及部署時
API 回 400 的錯誤（例如版本數到上限）都以結束代碼 0 結束；登入憑證失效時
`show-authorized-user` 也照樣回 `loggedIn: true`。Agent 只看結束代碼會把失敗當成成功。這支腳本讀 clasp 的輸出
（建議用 `2>&1` 把錯誤訊息一起送進來），判斷結果，失敗或要人確認時以非 0 結束。
讀標準輸入或 `--input` 檔案，不呼叫 clasp、不連網、不寫檔。file-status 另外唯讀查看專案資料夾
（預設目前資料夾，可用 `--project-dir` 指定）：讀 .clasp.json，並找出沒被推送的程式檔（整個被忽略的
資料夾裡的也算）、符號連結與讀不到的檔。push 是整包取代，沒推的檔線上那份會被刪掉。

用法（在 clasp 專案資料夾，腳本路徑相對於本技能資料夾；<status.json> 放暫存資料夾）：
  npx -y @google/clasp@latest show-authorized-user --json 2>&1 | python3 scripts/clasp_output_check.py auth
  npx -y @google/clasp@latest show-file-status --json > <status.json> 2>&1
  python3 scripts/clasp_output_check.py file-status --input <status.json>
  # --approved：實際推上去的檔要和使用者確認過的清單一模一樣。clasp 讀不到的檔（雲端硬碟還沒
  # 下載、權限不足）會直接略過、不印任何訊息，push 又是整包取代，線上那份就沒了。
  npx -y @google/clasp@latest push 2>&1 | python3 scripts/clasp_output_check.py push --approved <status.json>
  # 這次一定要上傳（例如修好 .claspignore 後要清掉線上多出來的檔）時加 --expect-upload，
  # clasp 回「已是最新」就算失敗：它只拿本機檔和線上同名檔比，線上獨有的檔不會被比到。
  npx -y @google/clasp@latest push 2>&1 | python3 scripts/clasp_output_check.py push --expect-upload
  npx -y @google/clasp@latest --json update-deployment "<deployment-id>" --description "<說明>" 2>&1 \
    | python3 scripts/clasp_output_check.py deployment --deployment-id "<deployment-id>" --previous-version <N>
  npx -y @google/clasp@latest --json open-web-app "<deployment-id>" 2>&1 \
    | python3 scripts/clasp_output_check.py web-app-url

結束代碼：0 成功；1 輸出無法辨識、參數打錯或輸入檔讀不到；2 偵測到失敗或風險（不可照原樣往下）；
3 可以往下，但必須先讓使用者知道並確認列出的事（file-status 的路徑、auth 的登入方式）。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from clasp_project import (
    CONFIRM, FAILED, OK, SKIP_DIRS, UNKNOWN, ConfigError, Project,
    file_list, folded, is_code, load_project, normalise, paths_in_content, read_status, unreadable_files,
)

# clasp 會印出、但結束代碼不一定反映的訊息 → 給 Agent 的下一步。
KNOWN_ERRORS = {
    "Deployment ID is required": "pass the intended deployment ID; run list-deployments to find it",
    "No web app entry point found": (
        "the deployment exposes no Web App; check doGet/doPost, the webapp manifest "
        "resource, and that the last push was not skipped"
    ),
    "No credentials found": "clasp has no usable login; the user must run login themselves",
    "Project settings not found": "no .clasp.json for this folder; confirm the project folder",
    "Script ID not set": "no .clasp.json for this folder; confirm the project folder",
    "Script ID is not set": "no .clasp.json for this folder; confirm the project folder",
    "Project file already exists": "the folder already has .clasp.json; confirm the intended project",
    "Invalid script type": "unknown create-script --type value; use one of the listed types",
    "User has not enabled the Apps Script API": (
        "the Apps Script API switch is off or still propagating; ask the user to check it"
    ),
    "admin_policy_enforced": "a Workspace admin blocks the clasp OAuth client; stop and offer an authorized route",
    "Unknown command": "not a clasp v3 command; check the alias table in references/clasp-v3-workflow.md",
    "missing required argument": "a required ID or name was left out, so nothing was done",
    "Conflicting files found": (
        "two server files share one name (for example Code.gs next to Code.js after a pull); keep one, and "
        "list .gs first in scriptExtensions of .clasp.json so pull writes .gs files"
    ),
    "Content directory is a symlink": "the project path goes through a symbolic link; use the real path, or cd into the folder",
    "escapes project root": "cd into the project folder, or pass --project as an absolute path",
    "invalid_grant": (
        "the saved login expired or was revoked; the user must run login again (an External OAuth client "
        "in Testing status expires every 7 days)"
    ),
    "disabled_client": "Google disabled this OAuth client; log in with the user's own client (references/own-oauth-client.md)",
    "deleted_client": "this OAuth client was deleted; log in with the user's own client (references/own-oauth-client.md)",
    "invalid_client": "Google rejected this OAuth client; check the client file or create a new one (references/own-oauth-client.md)",
    "insufficient authentication scopes": "this login lacks a scope clasp needs; the user must run login again",
    "has not been used in project": (
        "an API is off in the user's own Google Cloud project; enable the API named in the message "
        "(references/own-oauth-client.md)"
    ),
    "Invalid script ID": "the script ID or URL is wrong; ask the user for the project again",
}

# clasp 較新的版本在使用內建 OAuth 用戶端登入時，每個指令都會在 stderr 印這行；它不是指令結果。
CLIENT_NOTICE = "The default OAuth client for Clasp will be disabled"
CLIENT_RETIREMENT_MESSAGE = (
    "logged in through clasp's built-in OAuth client, which Google disables on 2027-03-01; after that every "
    "clasp command fails until the user logs in with their own client. Tell the user and plan the move "
    "(references/own-oauth-client.md)."
)

UP_TO_DATE_MESSAGE = (
    "up to date: every local file in the push set matches its online copy, so nothing was "
    "uploaded. Files that exist only online are not compared and stay online. If they must go (for "
    "example after fixing .claspignore), first see with clasp_online_compare.py that none of them is "
    "somebody else's work, then push with --expect-upload."
)
EXPECTED_UPLOAD_MESSAGE = (
    "nothing was uploaded although an upload was expected: clasp compares local files with their "
    "online copies only, so files that exist only online were left in place. They may be somebody "
    "else's work: run clasp_online_compare.py first to see them. If they must go, change one file in "
    "the push set (a comment is enough) and go back to step 4 of Edit And Push; a real push replaces "
    "the whole online file set."
)

SKIPPED_MESSAGE = (
    "push skipped: the online appsscript.json differs from the local one and clasp had no TTY to ask, so nothing "
    "was uploaded. Somebody may have changed it online: compare with clasp_online_compare.py and merge first. Show "
    "the user the manifest diff; only after approval repeat Edit And Push from step 4 with `push --force`."
)

SYMLINK_WARNING = "Security Warning: Skipping symbolic link"

# 走進沒被推送的資料夾時，最多看這麼多個項目；超過就說沒看完，不當成沒問題。
MAX_WALK_ENTRIES = 20000
MAX_LISTED = 20  # 每個資料夾最多列這麼多個檔名

# show-file-status：這些路徑出現在 filesToPush 幾乎一定是 .claspignore 寫錯。
BLOCKING_SEGMENTS = ("node_modules", ".git")
# 雲端硬碟同步衝突的副本（`Code (1).gs`、`lib (1)/`）：推上去後同名函式會互相覆蓋。
CONFLICT_COPY = re.compile(r"( \(\d+\)|\[conflict\]|conflict(ed|ing) copy.*)$", re.IGNORECASE)
# 這些常是本機用的檔案，列出來請使用者確認（比對時不分大小寫）。
REVIEW_SEGMENTS = {"dist", "build", "test", "tests", "__tests__", "coverage", "frontend"}
REVIEW_NAME = re.compile(r"\.(test|spec|config)\.(js|gs|ts|html)$", re.IGNORECASE)


def meaningful_lines(text: str) -> list[str]:
    """去掉空行、npm 自己的訊息（`npm notice run …`、`npm warn …`）與 clasp 的用戶端停用公告。"""
    return [
        ln for ln in (raw.rstrip("\r") for raw in text.split("\n"))
        if ln.strip() and not ln.lower().startswith(("npm notice", "npm warn")) and CLIENT_NOTICE not in ln
    ]


def find_known_errors(text: str) -> list[str]:
    return [f"{msg}: {hint}" for msg, hint in KNOWN_ERRORS.items() if msg in text]


def split_json(text: str) -> tuple[object, str]:
    """回傳 (輸出裡第一個完整的 JSON 物件或陣列, 其餘文字)；沒有就回傳 (None, 原文)。

    clasp 印 JSON 一定從行首開始，所以只看行首：截斷的陣列裡面那個完整的物件不能當成結果。
    """
    decoder = json.JSONDecoder()
    for match in re.finditer(r"^[{\[]", text, re.M):
        try:
            value, end = decoder.raw_decode(text[match.start():])
        except json.JSONDecodeError:
            continue
        return value, text[:match.start()] + text[match.start() + end:]
    return None, text


def first_json_value(text: str):
    return split_json(text)[0]


def report(code: int, lines: list[str]) -> int:
    stream = sys.stdout if code == OK else sys.stderr
    for line in lines:
        print(line, file=stream)
    return code


def up_to_date(expect_upload: bool, approved: set[str] | None, project_dir: Path) -> int:
    if expect_upload:
        return report(FAILED, [EXPECTED_UPLOAD_MESSAGE])
    if not approved:
        return report(OK, [UP_TO_DATE_MESSAGE])
    # clasp 比對時一樣會略過讀不到的檔，所以「已是最新」不包含它們。
    blocked = unreadable_files([project_dir / f for f in approved])
    unread = sorted(f for f in approved if project_dir / f in blocked)
    if len(unread) == len(approved):
        return report(UNKNOWN, [
            f"nothing was uploaded, and none of the approved files can be read from {project_dir.resolve()}; run this "
            "check from the project folder (or pass --project-dir)",
        ])
    if unread:
        return report(FAILED, [
            "these approved files cannot be read. Check their read permission first, and that a cloud drive has "
            "downloaded them. Nothing was uploaded, and clasp never compared them, so their local changes are not "
            "online and the next real push would delete their online copies. Then go back to step 4 of Edit And Push:",
        ] + [f"  {f}" for f in unread])
    return report(OK, [UP_TO_DATE_MESSAGE])


def pushed_result(files: list[str], approved: set[str] | None) -> int:
    summary = [f"pushed {len(files)} file(s):"] + [f"  {f}" for f in files]
    if approved is None:
        return report(OK, summary)
    pushed = {normalise(f) for f in files}
    missing, extra = sorted(approved - pushed), sorted(pushed - approved)
    if not missing and not extra:
        return report(OK, summary + ["matches the approved file list"])
    problems = ["the pushed files are not the approved ones:"]
    if missing:
        problems += [
            "approved but not uploaded — the push replaced the online file set, so their online copies are gone. "
            "Check their read permission first, and that a cloud drive has downloaded them: clasp silently leaves "
            "out files it cannot read. Then go back to step 4 of Edit And Push at once:",
        ] + [f"  {f}" for f in missing]
    if extra:
        problems += ["uploaded without approval; tell the user:"] + [f"  {f}" for f in extra]
    return report(FAILED, summary + problems)


PUSHED_LINE = re.compile(r"^Pushed (no files|one file|(\d[\d,.\s]*) files) at ")


def check_push(text: str, expect_upload: bool, approved: set[str] | None, project_dir: Path) -> int:
    lines = meaningful_lines(text)
    if any(ln.strip() == "Skipping push." for ln in lines):
        return report(FAILED, [SKIPPED_MESSAGE])
    if not lines:
        # push --json 遇到 manifest 變更且沒有 TTY 時什麼都不印。
        return report(FAILED, ["no output: with --json this means the push was skipped; " + SKIPPED_MESSAGE])
    symlinks = [ln.strip() for ln in lines if ln.strip().startswith(SYMLINK_WARNING)]
    if symlinks:
        # 被跳過的檔不在這次上傳裡；push 整包取代線上檔案，所以它在線上的那份已被刪掉。
        return report(FAILED, [
            "push skipped symbolic links; the upload replaced the online file set, so any online "
            "copy of these files is gone. Replace each link with a real file (or rerun with clasp's "
            "--allow-symlinks after the user agrees), then go back to step 4 of Edit And Push at once:",
        ] + [f"  {ln}" for ln in symlinks])
    pushed = [match for match in map(PUSHED_LINE.match, lines) if match]
    if len(pushed) > 1:
        return report(UNKNOWN, ["the output holds more than one push; run push once, without --watch"])
    if pushed:
        # 依 clasp 3 原始碼，本機一個檔都沒有時印的是「已是最新」，這行實際上走不到；留著當防呆。
        if pushed[0][1] == "no files":
            return report(FAILED, ["push reported no files; check .claspignore and rootDir"])
        files = [ln[len("└─ "):] for ln in lines if ln.startswith("└─ ")]  # 檔名開頭可能有空白，不修剪
        expected = int(re.sub(r"\D", "", pushed[0][2])) if pushed[0][2] else 1
        if len(files) != expected:
            return report(UNKNOWN, [f"clasp reports {expected} pushed file(s) but the output lists {len(files)}; it is cut off"])
        return pushed_result(files, approved)
    if any(ln.strip() == "Script is already up to date." for ln in lines):
        return up_to_date(expect_upload, approved, project_dir)
    errors = find_known_errors(text)
    if errors:
        return report(FAILED, ["push failed:"] + errors)
    value, rest = split_json(text)
    # push --json 成功時只印一個陣列；旁邊還有別的文字就是出了事，不能當成功。
    if isinstance(value, list) and all(isinstance(f, str) for f in value) and not meaningful_lines(rest):
        return pushed_result(value, approved) if value else up_to_date(expect_upload, approved, project_dir)
    return report(UNKNOWN, ["unrecognised push output; read it before reporting success:"] + lines[:10])


def check_auth(text: str) -> int:
    """看 show-authorized-user --json；不印帳號與用戶端 ID。"""
    value = first_json_value(text)
    if not isinstance(value, dict) or "loggedIn" not in value:
        errors = find_known_errors(text)
        if errors:
            return report(FAILED, ["show-authorized-user failed:"] + errors)
        return report(UNKNOWN, ["no {\"loggedIn\": ...} object found; run show-authorized-user with --json"])
    if value["loggedIn"] is not True:
        return report(FAILED, ["not logged in; the user must run login themselves"])
    if not value.get("email"):
        # clasp 取不到帳號資訊時把錯誤吃掉，loggedIn 仍是 true（憑證過期、撤銷、用戶端停用、沒有網路）。
        return report(FAILED, [
            "a login is saved but Google did not confirm the account: it expired, was revoked, its OAuth client "
            "was disabled, or there is no network. Do not report it as logged in; check the network, then the "
            "user must run login again.",
        ])
    if value.get("clientType") == "google-provided":
        return report(CONFIRM, [CLIENT_RETIREMENT_MESSAGE])
    if value.get("clientType") == "user-provided":
        return report(OK, ["logged in with the user's own OAuth client"])
    return report(OK, ["logged in; this clasp release does not say which OAuth client is used"])


DEPLOYED_LINE = re.compile(r"^(?:Deployed|Redeployed) (\S+) @(\S+)$")
LISTED_LINE = re.compile(r"^- (\S+) @(\S+)")


def read_deployments(text: str) -> list[tuple[str, int | None]]:
    """從 create／update／list-deployments 的 JSON 或文字輸出取出 (deployment ID, 版本；@HEAD 為 None)。"""
    value = first_json_value(text)
    items = value if isinstance(value, list) else [value]
    found = [
        (item["deploymentId"], item.get("versionNumber"))
        for item in items if isinstance(item, dict) and isinstance(item.get("deploymentId"), str)
    ]
    if found:
        return [(name, int(version) if str(version).isdigit() else None) for name, version in found]
    for line in meaningful_lines(text):
        match = DEPLOYED_LINE.match(line.strip()) or LISTED_LINE.match(line.strip())
        if match:
            found.append((match[1], int(match[2]) if match[2].isdigit() else None))
    return found


def check_deployment(
    text: str, deployment_id: str | None = None, previous_version: int | None = None, expect_version: int | None = None,
) -> int:
    found = read_deployments(text)
    if not found:
        errors = find_known_errors(text)
        if errors:
            return report(FAILED, ["the deployment command failed:"] + errors)
        # API 回 400 時 clasp 只印訊息、結束代碼 0；訊息種類不固定，所以看不到部署結果就不算成功。
        return report(
            UNKNOWN,
            ["no deployment in the output, so nothing shows that it changed:"] + meaningful_lines(text)[:10]
            + ["run list-deployments before trying again; repeating create-deployment can leave an extra deployment"],
        )
    if deployment_id is None:
        if len(found) > 1:
            return report(UNKNOWN, ["several deployments listed; pass --deployment-id to pick one"])
        deployment_id = found[0][0]
    versions = [version for name, version in found if name == deployment_id]
    if not versions:
        return report(FAILED, [
            "the output names another deployment, not the intended one; the /exec URL people already use was not "
            "updated. Use update-deployment with the intended ID.",
        ])
    version = versions[0]
    if version is None:
        return report(FAILED, ["this is the @HEAD test deployment, not a versioned /exec deployment; pick a versioned one"])
    if previous_version is not None and version <= previous_version:
        return report(FAILED, [
            f"the deployment serves version {version}, not newer than {previous_version}; the pushed code is not live",
        ])
    if expect_version is not None and version != expect_version:
        return report(FAILED, [f"the deployment serves version {version}, not {expect_version}"])
    return report(OK, [f"deployment {deployment_id} serves version {version}"])


def check_web_app_url(text: str) -> int:
    value = first_json_value(text)
    if not isinstance(value, dict) or not isinstance(value.get("url"), str):
        errors = find_known_errors(text)
        if errors:
            return report(FAILED, ["open-web-app failed:"] + errors)
        return report(UNKNOWN, ["no {\"url\": ...} object found; was --json passed to open-web-app?"])
    # clasp 的實驗旗標 CLASP_ENABLE_USER_HINTS 會在網址加 authUser=<擁有者帳號的數字 ID>；網址要交給
    # 別人用，所以任何訊息印出網址前先拿掉這個參數，提示寫到 stderr，stdout 只留網址。
    url = value["url"]
    parsed = urlparse(url)
    query = parse_qsl(parsed.query, keep_blank_values=True)
    if any(key.lower() == "authuser" for key, _ in query):
        parsed = parsed._replace(query=urlencode([(k, v) for k, v in query if k.lower() != "authuser"]))
        url = urlunparse(parsed)
        print("removed the authUser query parameter (the owner's account ID); do not publish it", file=sys.stderr)
    path = parsed.path
    if parsed.scheme != "https" or parsed.hostname != "script.google.com":
        return report(FAILED, [f"unexpected Web App host: {url}"])
    if "/macros/" not in path or not (path.endswith("/exec") or path.endswith("/dev")):
        return report(FAILED, [f"unexpected Web App path: {url}"])
    if path.endswith("/dev"):
        return report(FAILED, [f"this is the /dev test URL, which only the script's editors can open: {url}"])
    return report(OK, [url])


@dataclass
class LocalCode:
    """沒有被推送、但看起來是專案程式的東西。"""

    code: list[str] = field(default_factory=list)  # 直接列出的程式檔
    folders: dict[str, list[str]] = field(default_factory=dict)  # 整個沒推送的資料夾 → 裡面的程式檔
    links: list[str] = field(default_factory=list)
    unreadable: list[str] = field(default_factory=list)
    existing: int = 0  # 在磁碟上找得到的路徑數
    locked: list[str] = field(default_factory=list)  # 不能列出或不能進入的資料夾
    cut_off: bool = False


def locked_folders(project: Project, base: Path) -> tuple[list[str], bool]:
    """找出專案裡不能列出或不能進入的資料夾；回傳 (路徑, 是不是沒看完)。

    clasp 遇到這種資料夾直接略過，要推的和沒推的兩份清單都不會有它，所以要自己走一遍。
    """
    found: list[str] = []
    walked = 0
    if not project.content.is_dir():
        return [], False
    if not os.access(project.content, os.R_OK | os.X_OK):
        return [normalise(os.path.relpath(project.content, base.resolve()))], False
    for root, dirs, names in os.walk(project.content, followlinks=False):
        walked += len(dirs) + len(names)
        keep = []
        for name in sorted(dirs):
            folder = Path(root) / name
            if name in SKIP_DIRS or folder.is_symlink():
                continue
            if os.access(folder, os.R_OK | os.X_OK):
                keep.append(name)
            else:
                found.append(normalise(os.path.relpath(folder, base.resolve())))
        dirs[:] = keep
        if walked > MAX_WALK_ENTRIES:
            return found, True
    return found, False


def scan_untracked(entries: list[str], base: Path, project: Project, pushed: list[str]) -> LocalCode:
    """clasp 會把整個沒推送的資料夾收成一行（`lib/`），所以要走進去看有沒有程式檔。

    連結只用 lstat 看，不跟進。程式檔都要真的讀得到第一個位元組，雲端硬碟還沒下載的檔只看權限看不出來。
    """
    result = LocalCode()
    walked = 0
    inside: dict[str, str] = {}  # 資料夾裡的程式檔 → 它屬於哪一個沒推送的資料夾

    def covered(name: str) -> bool:  # 連結已經跟著推上去（allowSymlinks 或 --allow-symlinks）
        return any(f == name or f.startswith(name + "/") for f in pushed)

    for entry in entries:
        rel = normalise(entry)
        path = base / rel
        if not os.path.lexists(path):
            if is_code(rel, project):
                result.code.append(rel)
            continue
        result.existing += 1
        if path.is_symlink():
            if (path.is_dir() or is_code(rel, project)) and not covered(rel):
                result.links.append(rel)
            continue
        if not path.is_dir():
            if is_code(rel, project):
                result.code.append(rel)
            continue
        if path.name in SKIP_DIRS or result.cut_off:
            continue
        for root, dirs, names in os.walk(path, followlinks=False):
            linked = [d for d in dirs if (Path(root) / d).is_symlink()]
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and d not in linked)
            for item in linked + sorted(names):
                walked += 1
                candidate = Path(root) / item
                name = normalise(os.path.relpath(candidate, base))
                if candidate.is_symlink():
                    if (item in linked or is_code(item, project)) and not covered(name):
                        result.links.append(name)
                elif is_code(item, project):
                    inside[name] = rel
            if walked > MAX_WALK_ENTRIES:
                result.cut_off = True
                break
    on_disk = [name for name in (*result.code, *inside) if os.path.lexists(base / name)]
    blocked = unreadable_files([base / name for name in on_disk])
    result.unreadable = [name for name in on_disk if base / name in blocked]
    result.code = [name for name in result.code if name not in result.unreadable]
    for name, folder in inside.items():
        if name not in result.unreadable:
            result.folders.setdefault(folder, []).append(name)
    return result


def shorten(names: list[str]) -> list[str]:
    extra = len(names) - MAX_LISTED
    return [f"  {n}" for n in names[:MAX_LISTED]] + ([f"  ... and {extra} more"] if extra > 0 else [])


def check_file_status(text: str, project_dir: str = ".") -> int:
    value = first_json_value(text)
    files, untracked = file_list(value, "filesToPush"), file_list(value, "untrackedFiles")
    if files is None or untracked is None:
        errors = find_known_errors(text)
        if errors:
            return report(FAILED, ["show-file-status failed:"] + errors)
        return report(UNKNOWN, ["no complete filesToPush and untrackedFiles lists found; run show-file-status with --json"])
    base = Path(project_dir)
    try:
        project = load_project(base)
    except ConfigError as exc:
        return report(UNKNOWN, [f"{exc}. Without it the project folder is unknown, so nothing was checked; fix the file first"])
    if not files:
        return report(FAILED, ["filesToPush is empty; check .claspignore and rootDir before pushing"])
    blocking: list[str] = []
    review: list[str] = []
    copies: list[str] = []
    has_manifest = False
    # 路徑相對於 rootDir 來看，所以 rootDir 本身叫 dist 或 build 時不算。
    for name, parts in paths_in_content(project, base, files).items():
        if any(seg in BLOCKING_SEGMENTS for seg in parts):
            blocking.append(name)
        elif parts[-1] == "appsscript.json":
            if len(parts) == 1:
                has_manifest = True
            else:
                # clasp 把每一份 appsscript.json 都當成專案的 manifest 送出去，不看它在哪個資料夾。
                blocking.append(f"{name} (a second manifest in a subfolder; clasp would send it as the project manifest)")
        elif any(CONFLICT_COPY.search(seg) for seg in (*parts[:-1], PurePosixPath(parts[-1]).stem)):
            copies.append(name)
        elif {seg.lower() for seg in parts[:-1]} & REVIEW_SEGMENTS or REVIEW_NAME.search(name):
            review.append(name)
    if not has_manifest:
        blocking.append("(appsscript.json is missing from the project's root folder in filesToPush)")
    if not any(f.lower().endswith((*project.script_extensions, ".gs", ".js")) for f in files):
        # push 整包取代：只推 manifest 或只有 HTML，線上所有程式都會被刪掉。
        blocking.append("(no server script (.gs/.js) in filesToPush; pushing would delete the online code)")
    # 線上沒有副檔名：Old.gs 與 old.js 會變成 Old 與 old，抓回來都是 .js，在這種磁碟上會互相蓋掉。
    same_name: dict[str, list[str]] = {}
    for name in files:
        if name.lower().endswith((*project.script_extensions, ".gs", ".js")):
            same_name.setdefault(folded(os.path.splitext(name)[0]), []).append(name)
    twins = [", ".join(names) for names in same_name.values() if len(names) > 1]
    local = scan_untracked(untracked, base, project, [normalise(f) for f in files])
    if project.found:  # 沒有 .clasp.json 就不知道專案在哪，不去走不相干的資料夾
        local.locked, cut_off = locked_folders(project, base)
        local.cut_off = local.cut_off or cut_off
    summary = [f"filesToPush ({len(files)}):"] + [f"  {f}" for f in files]
    if project.found and project.root != base.resolve():
        summary.append(
            f"note: no .clasp.json here, so clasp uses the project in {project.root}; confirm it is the intended one"
        )
    if project.found and any(f.lower().endswith(".gs") for f in files) and project.script_extensions[0] != ".gs":
        summary.append(
            'note: a later pull would save these .gs files as .js beside them and break every push; set '
            '"scriptExtensions": [".gs", ".js"] in .clasp.json'
        )
    if blocking:
        return report(FAILED, summary + ["blocking — fix .claspignore before pushing:"] + [f"  {f}" for f in blocking])
    confirm: list[str] = []
    if review:
        confirm += ["confirm with the user that these belong on the server:"] + [f"  {f}" for f in review]
    if copies:
        confirm += [
            "these look like cloud-drive conflict copies; all server files share one global scope, so a second "
            "copy silently replaces functions of the same name. Remove them from the push set unless intended:",
        ] + [f"  {f}" for f in copies]
    if twins:
        confirm += [
            "the online names of these files differ only in letter case or accents. A pull or clone on this computer keeps "
            "only one of them, and the comparison before a deployment cannot tell them apart. Rename one:",
        ] + [f"  {names}" for names in twins]
    if local.unreadable:
        confirm += [
            "these code files cannot be read. Check their permission first, and that a cloud drive has downloaded "
            "them. clasp leaves them out without any message, so a push would delete their online copies. If they "
            "belong on the server, make them readable and check again:",
        ] + shorten(local.unreadable)
    if local.locked:
        confirm += [
            "these folders cannot be opened, so clasp leaves out everything in them without any message and a push "
            "would delete the online copies. Fix their permissions and check again, or confirm that no project code "
            "is in them:",
        ] + shorten([f"{f}/" for f in local.locked])
    if local.code or local.folders:
        confirm += [
            "confirm with the user that these code files stay local "
            "(push replaces the online file set, so an online copy of them would be deleted):",
        ] + shorten(local.code)
        for folder, names in local.folders.items():
            confirm += [f"  {folder}/ ({len(names)} code file(s)):"] + [f"  {ln}" for ln in shorten(names)]
    typescript = [n for n in (*local.code, *(n for names in local.folders.values() for n in names)) if n.lower().endswith(".ts")]
    if typescript and ".ts" not in project.script_extensions:
        confirm.append("note: clasp 3 does not compile TypeScript and skips .ts files; bundle them to .js before pushing")
    if local.links:
        confirm += [
            "these symbolic links are not in the push set; if they belong on the server, "
            + ("check .claspignore:" if project.allow_symlinks else
               "replace them with real files (or use clasp's --allow-symlinks after the user agrees):"),
        ] + shorten(local.links)
    if local.cut_off:
        confirm.append(
            f"stopped after {MAX_WALK_ENTRIES} entries, so some folders were not searched for code or for missing "
            "permissions; confirm with the user that no project code is missing from filesToPush. Folders that stay local:"
        )
        confirm += shorten([f for f in untracked if f.endswith("/")])
    if untracked and not local.existing:
        summary.append(
            f"note: no untracked path exists under {base.resolve()}; run this check from the project folder (or pass "
            "--project-dir) so ignored folders and symbolic links can be searched"
        )
    if confirm:
        return report(CONFIRM, summary + confirm)
    return report(OK, summary)


CHECKS = ("auth", "deployment", "file-status", "push", "web-app-url")


class Parser(argparse.ArgumentParser):
    """參數打錯時以 1 結束；argparse 預設的 2 在這裡代表「偵測到失敗」。"""

    def error(self, message: str):
        self.print_usage(sys.stderr)
        self.exit(UNKNOWN, f"{self.prog}: error: {message}\n")


def read_input(path: str | None) -> str:
    if path is not None:
        return Path(path).read_text(encoding="utf-8")
    stream = getattr(sys.stdin, "buffer", None)
    return stream.read().decode("utf-8", errors="replace") if stream else sys.stdin.read()


def main(argv: list[str] | None = None) -> int:
    parser = Parser(
        description="Judge clasp output by its text, because clasp v3 exits 0 on several failures.",
    )
    parser.add_argument("check", choices=CHECKS, help="which clasp output to check")
    parser.add_argument("--input", help="read clasp output from this file instead of stdin")
    parser.add_argument(
        "--project-dir",
        default=".",
        help="file-status and push: folder the clasp command ran in (default: current folder)",
    )
    parser.add_argument(
        "--expect-upload",
        action="store_true",
        help="push only: treat 'already up to date' as a failure (use after removing files from the push set)",
    )
    parser.add_argument(
        "--approved",
        metavar="STATUS_JSON",
        help="push only: saved show-file-status --json output the user approved; the pushed files must match it",
    )
    parser.add_argument("--deployment-id", help="deployment only: the deployment that must be the one changed or listed")
    parser.add_argument(
        "--previous-version",
        type=int,
        help="deployment only: version it served before; the new one must be higher (leave out for a rollback)",
    )
    parser.add_argument("--expect-version", type=int, help="deployment only: the exact version it must serve (for a rollback)")
    args = parser.parse_args(argv)
    for option in ("input", "approved", "deployment_id", "project_dir"):
        if getattr(args, option) == "":
            parser.error(f"--{option.replace('_', '-')} is empty; a variable in the command was probably not set")
    if args.expect_upload and args.check != "push":
        parser.error("--expect-upload applies only to the push check")
    if args.approved is not None and args.check != "push":
        parser.error("--approved applies only to the push check")
    deployment_options = (args.deployment_id, args.previous_version, args.expect_version)
    if any(value is not None for value in deployment_options) and args.check != "deployment":
        parser.error("--deployment-id, --previous-version and --expect-version apply only to the deployment check")
    if not Path(args.project_dir).is_dir():
        parser.error(f"--project-dir {args.project_dir} is not a folder")
    try:
        text = read_input(args.input)
    except UnicodeDecodeError:
        return report(UNKNOWN, [f"{args.input} is not UTF-8 text, so it is not clasp output"])
    except OSError as exc:
        return report(UNKNOWN, [f"cannot read {args.input}: {exc}"])
    if CLIENT_NOTICE in text and args.check != "auth":
        print("note: " + CLIENT_RETIREMENT_MESSAGE, file=sys.stderr)
    if args.check == "push":
        approved, problem = None, ""
        if args.approved is not None:
            try:
                approved = {normalise(f) for f in read_status(Path(args.approved)).files} or None
                problem = "" if approved else "it lists no files"
            except (OSError, ValueError) as exc:
                problem = str(exc)
        code = check_push(text, args.expect_upload, approved, Path(args.project_dir))
        if problem:
            print(f"cannot use the approved file list {args.approved} ({problem}); compare the pushed files yourself", file=sys.stderr)
            return code or UNKNOWN
        return code
    if args.check == "deployment":
        return check_deployment(text, args.deployment_id, args.previous_version, args.expect_version)
    if args.check == "file-status":
        return check_file_status(text, project_dir=args.project_dir)
    return check_auth(text) if args.check == "auth" else check_web_app_url(text)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_CLASP_SETUP_SCRIPTS_CLASP_OUTPUT_CHECK_PY_C114B91F7E

# clasp-setup/scripts/clasp_project.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_project.py")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_project.py" <<'AGENT_LAZYPACK_CLASP_SETUP_SCRIPTS_CLASP_PROJECT_PY_2EE67FA40C'
"""三支檢查程式共用：照 clasp 的規則找專案、讀 .clasp.json。只讀檔，不連網。

clasp 用 JSON5 讀 .clasp.json（可以有註解、結尾逗號、單引號、沒加引號的鍵、BOM），這裡讀同樣的寫法。
讀不懂就丟 ConfigError，不當成空設定：猜錯根目錄，後面的檢查會全部對錯地方。
"""
from __future__ import annotations

import json
import os
import re
import threading
import time
import unicodedata
from collections import deque
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

OK, UNKNOWN, FAILED, CONFIRM = 0, 1, 2, 3
SKIP_DIRS = {"node_modules", ".git"}
JSON5_TOKEN = re.compile(
    r"""(?P<skip>[\s\ufeff]+|//[^\n\r\u2028\u2029]*|/\*.*?\*/)|(?P<double>"(?:\\.|[^"\\\n])*")|(?P<single>'(?:\\.|[^'\\\n])*')"""
    r"""|(?P<mark>[{}\[\]:,])|(?P<word>[^\s{}\[\]:,"'/]+)""",
    re.S,
)


class ConfigError(ValueError):
    """`.clasp.json` 讀不到或看不懂。"""


def parse_json5(text: str) -> object:
    """把 .clasp.json 會用到的 JSON5 寫法轉成 JSON 再解析；不合語法就丟 ValueError。"""
    tokens: list[tuple[str, str]] = []
    position = 0
    while position < len(text):
        match = JSON5_TOKEN.match(text, position)
        if not match:
            raise ValueError(f"unexpected character at position {position}")
        position = match.end()
        if match.lastgroup != "skip":
            tokens.append((match.lastgroup or "", match[0]))
    out: list[str] = []
    for index, (kind, token) in enumerate(tokens):
        following = tokens[index + 1][1] if index + 1 < len(tokens) else ""
        if kind == "single":
            body = token[1:-1].replace("\\'", "'")
            token = '"' + re.sub(r'(?<!\\)((?:\\\\)*)"', r'\1\\"', body) + '"'
        elif kind == "word" and following == ":":
            token = json.dumps(token)
        elif token == "," and following in ("}", "]") and out and out[-1] not in ("{", "["):
            continue
        out.append(token)
    return json.loads(" ".join(out))


def extensions(value: object, default: tuple[str, ...]) -> tuple[str, ...]:
    names = value if isinstance(value, list) else [value]
    cleaned = tuple("." + n.lower().strip().lstrip(".") for n in names if isinstance(n, str) and n.strip())
    return cleaned or default


@dataclass(frozen=True)
class Project:
    root: Path  # 放 .clasp.json 的資料夾；沒有就是指定的資料夾
    content: Path  # rootDir／srcDir 指到的資料夾
    found: bool  # 有沒有找到 .clasp.json
    script_extensions: tuple[str, ...] = (".js", ".gs")
    html_extensions: tuple[str, ...] = (".html",)
    allow_symlinks: bool = False
    script_id: str = ""
    push_order: tuple[str, ...] = ()  # filePushOrder 原文；clasp 拿它和檔案相對於執行資料夾的路徑逐字比對


def load_project(project_dir: Path) -> Project:
    """clasp 會從目前資料夾往上找 .clasp.json，這裡照做。"""
    resolved = project_dir.resolve()
    folder = next((f for f in (resolved, *resolved.parents) if (f / ".clasp.json").exists()), None)
    if folder is None:
        return Project(resolved, resolved, False)
    path = folder / ".clasp.json"
    try:
        config = parse_json5(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:  # UnicodeDecodeError 與 JSONDecodeError 都是 ValueError
        raise ConfigError(f"cannot understand {path}: {exc}") from exc
    if not isinstance(config, dict):
        raise ConfigError(f"cannot understand {path}: it is not an object")
    source = config.get("srcDir") or config.get("rootDir") or "."
    if not isinstance(source, str):
        raise ConfigError(f"cannot understand {path}: rootDir is not text")
    return Project(
        root=folder,
        content=Path(os.path.normpath(folder / source)),
        found=True,
        script_extensions=extensions(config.get("scriptExtensions") or config.get("fileExtension"), (".js", ".gs")),
        html_extensions=extensions(config.get("htmlExtensions"), (".html",)),
        allow_symlinks=bool(config.get("allowSymlinks")),
        script_id=str(config.get("scriptId") or ""),
        push_order=tuple(n for n in config.get("filePushOrder") or [] if isinstance(n, str)) if isinstance(
            config.get("filePushOrder"), list) else (),
    )


def normalise(name: object) -> str:
    return PurePosixPath(str(name).replace("\\", "/")).as_posix()


def folded(name: str) -> str:
    """不分大小寫、不分 Unicode 寫法的磁碟（Mac、Windows 預設）會當成同一個檔的名稱。"""
    return unicodedata.normalize("NFC", unicodedata.normalize("NFC", name).casefold())


def paths_in_content(project: Project, project_dir: Path, files: list[str]) -> dict[str, tuple[str, ...]]:
    """clasp 列的路徑是相對於執行位置；回傳每個檔相對於 rootDir 的路徑各段。

    找不到 .clasp.json 時（例如只拿到一份存檔），用所有檔案共同的資料夾代替 rootDir。
    """
    if project.found:
        here = project_dir.resolve()
        return {
            name: PurePosixPath(normalise(os.path.relpath(os.path.normpath(here / normalise(name)), project.content))).parts
            for name in files
        }
    split = {name: PurePosixPath(normalise(name)).parts for name in files}
    depth = 0
    for level in zip(*(parts[:-1] for parts in split.values())):
        if len(set(level)) > 1:
            break
        depth += 1
    return {name: parts[depth:] for name, parts in split.items()}


def file_list(value: object, key: str) -> list[str] | None:
    """show-file-status 的清單欄位；不是文字清單就回傳 None。"""
    items = value.get(key) if isinstance(value, dict) else None
    if isinstance(items, list) and all(isinstance(item, str) for item in items):
        return items
    return None


@dataclass(frozen=True)
class Status:
    """一次 show-file-status --json 的結果。"""

    files: list[str]
    untracked: list[str]


def parse_status(text: str) -> Status:
    """從 clasp 的輸出取出清單；不完整就丟 ValueError。"""
    for match in re.finditer(r"^\{", text, re.M):
        try:
            value, _ = json.JSONDecoder().raw_decode(text[match.start():])
        except json.JSONDecodeError:
            continue
        files, untracked = file_list(value, "filesToPush"), file_list(value, "untrackedFiles")
        if files is not None and untracked is not None:
            return Status(files, untracked)
    raise ValueError("no complete filesToPush and untrackedFiles lists")


def read_status(path: Path) -> Status:
    """讀存檔；讀不到或不完整就丟 OSError／ValueError。"""
    try:
        return parse_status(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc


def can_read(path: Path) -> bool:
    try:
        with open(path, "rb") as handle:
            handle.read(1)
    except OSError:
        return False
    return True


def unreadable_files(paths: list[Path], seconds: float = 20) -> set[Path]:
    """真的讀出第一個位元組才算讀得到；雲端硬碟離線時讀取會卡住，超過時限也算讀不到。

    用背景執行緒讀，卡住的那幾個不會拖住整支程式。
    """
    waiting = deque(paths)
    results: dict[Path, bool] = {}

    def work() -> None:
        while True:
            try:
                path = waiting.popleft()
            except IndexError:
                return
            results[path] = can_read(path)

    threads = [threading.Thread(target=work, daemon=True) for _ in range(min(8, len(paths)))]
    for thread in threads:
        thread.start()
    deadline = time.monotonic() + seconds
    for thread in threads:
        thread.join(max(0.0, deadline - time.monotonic()))
    return {path for path in paths if not results.get(path, False)}


def is_code(name: str, project: Project) -> bool:
    """看起來是專案程式的檔名。.ts 也算：clasp 3 不轉譯，沒設定副檔名時會默默略過；型別宣告 .d.ts 不算。"""
    lower = name.lower()
    suffixes = (*project.script_extensions, *project.html_extensions, ".js", ".gs", ".html", ".ts")
    return lower.endswith(suffixes) and not lower.endswith(".d.ts")
AGENT_LAZYPACK_CLASP_SETUP_SCRIPTS_CLASP_PROJECT_PY_2EE67FA40C

# clasp-setup/scripts/web_app_lint.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/scripts/web_app_lint.py")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/scripts/web_app_lint.py" <<'AGENT_LAZYPACK_CLASP_SETUP_SCRIPTS_WEB_APP_LINT_PY_8D6E0CF0EE'
#!/usr/bin/env python3
"""部署 Web App 前，唯讀檢查 Apps Script 專案的 manifest 與程式。

抓的是「推得上去、部署也成功，實際用起來才壞」的問題：manifest 沒有 webapp 設定（更新既有部署後
/exec 會打不開）、執行環境是已停用的 Rhino、頁面呼叫後端沒有接錯誤、把日期物件傳回頁面、
多人同時寫試算表沒有上鎖。不呼叫 clasp、不連網、不寫檔；只用標準函式庫。

用法（在 clasp 專案資料夾，推送前與部署前都用剛存的清單跑）：
  python3 scripts/web_app_lint.py --status <show-file-status --json 的存檔>

只讀本機檔，看不到線上；線上是不是這些內容，由 clasp_online_compare.py 去抓來比。沒給 --status 時，掃
.clasp.json 的 rootDir（沒有就是專案資料夾）底下的 .gs／.js／.html。
結束代碼（和 clasp_output_check.py 相同）：0 沒有會擋的問題（WARN 要看過）；1 參數打錯，或專案檔、
.clasp.json 讀不到、看不懂；
2 確定會壞，先修；3 可以往下，但必須先讓使用者確認公開範圍。
WARN 是文字比對的提醒，可能誤報，看過原始碼再決定要不要改。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

from clasp_project import (
    CONFIRM, FAILED, OK, SKIP_DIRS, UNKNOWN, Project, Status, load_project, read_status,
)

NAME = r"(?:[^\W\d]|\$)[\w$]*"  # JavaScript 名稱可以是中文
ACCESS_VALUES = ("MYSELF", "DOMAIN", "ANYONE", "ANYONE_ANONYMOUS")
EXECUTE_AS_VALUES = ("USER_ACCESSING", "USER_DEPLOYING")
PUBLIC_ACCESS = {
    "ANYONE": "any signed-in Google user can open it",
    "ANYONE_ANONYMOUS": "anyone with the URL can open it, without signing in",
}
HANDLER_METHODS = {"withSuccessHandler", "withFailureHandler", "withUserObject"}
SHEET_WRITE = re.compile(r"\.(appendRow|setValues?|insertRow\w*|deleteRows?|setProperty)\s*\(")
CELL_WRITE = re.compile(r"\.(appendRow|setValues?)\s*\(")
CELL_READ = re.compile(r"\.getValues?\s*\(")
DATE_SAFE = re.compile(r"getDisplayValues?|JSON\.stringify|toISOString|formatDate|toLocale\w*String|getTime\s*\(")
FORMULA_GUARD = re.compile(r"""startsWith\(\s*['"]=|\^\[?[^\]\s]*=|['"]'['"]\s*\+|charAt\(0\)|\[0\]\s*===?\s*['"]=""")


REGEX_BEFORE = set("(,=:[!&|?{};+-*%<>~^")
REGEX_KEYWORDS = {
    "return", "typeof", "case", "in", "of", "do", "else", "void", "delete", "throw", "new", "yield", "await", "instanceof",
}
CONDITION_KEYWORDS = {"if", "while", "for", "with"}


def literal_end(text: str, start: int) -> int:
    """text[start] 是引號或正規表示式的斜線；回傳字面值結束後的位置，沒收尾就停在換行。"""
    quote, i, in_class = text[start], start + 1, False
    while i < len(text):
        char = text[i]
        if char == "\\":
            i += 3 if text.startswith("\r\n", i + 1) else 2  # 反斜線接換行是續行
            continue
        if char == "\n":
            return i
        if quote == "/" and char in "[]":
            in_class = char == "["
        elif char == quote and not in_class:
            return i + 1
        i += 1
    return len(text)


def template_end(text: str, i: int) -> tuple[int, bool]:
    """從樣板字串的文字部分開始讀；回傳 (停下的位置, 是不是停在 ${ 後面)。"""
    while i < len(text):
        if text[i] == "\\":
            i += 2
        elif text[i] == "`":
            return i + 1, False
        elif text.startswith("${", i):
            return i + 2, True
        else:
            i += 1
    return len(text), False


def scan_js(text: str) -> tuple[str, str]:
    """回傳兩份和原文等長的文字：(去掉註解, 再把字串、樣板文字與正規表示式換成 "    ")。

    第二份用來配對括號、找函式；位置和第一份完全對得上。樣板字串的 ${...} 裡面是程式碼，
    照程式碼掃（裡面可以再有字串、註解、正規表示式與樣板）。
    """
    clean, masked = list(text), list(text)

    def blank(target: list[str], start: int, end: int, edge: str = " ") -> None:
        for k in range(start, end):
            if target[k] != "\n":
                target[k] = edge if k in (start, end - 1) else " "

    i, depth = 0, 0
    templates: list[int] = []  # 每個還沒收尾的 ${ 記住當時的大括號深度
    parens: list[bool] = []  # 每個左括號前面是不是 if／while／for
    last, word, after_condition = "", "", False  # 前一個有意義的字元、它所屬的單字、它是不是 if (...) 的右括號
    while i < len(text):
        char = text[i]
        if text.startswith(("//", "/*"), i):
            line = text[i + 1] == "/"
            end = text.find("\n" if line else "*/", i + (0 if line else 2))
            end = len(text) if end < 0 else end + (0 if line else 2)
            blank(clean, i, end)
            blank(masked, i, end)
            i = end
            continue
        if char == "`" or (char == "}" and templates and templates[-1] == depth):
            if char == "}":
                templates.pop()
            end, opened = template_end(text, i + 1)
            blank(masked, i, end, '"')
            if opened:
                templates.append(depth)
            i, last, word = end, "(" if opened else '"', ""
            continue
        starts_regex = char == "/" and (
            not last or word in REGEX_KEYWORDS or (last == ")" and after_condition)
            or (last in REGEX_BEFORE and not word.endswith(("++", "--")))
        )
        if char in "'\"" or starts_regex:
            end = literal_end(text, i)
            blank(masked, i, end, '"')
            i, last, word = end, '"', ""
            continue
        if not char.isspace():
            if char == "(":
                parens.append(word in CONDITION_KEYWORDS)
            elif char == ")":
                after_condition = parens.pop() if parens else False
            depth += {"{": 1, "}": -1}.get(char, 0)
            joined = i > 0 and not text[i - 1].isspace() and bool(word)
            if re.match(r"[\w$]", char):
                word = word + char if joined and re.match(r"[\w$.]", word[-1]) else char
            elif char == ".":
                word = "."  # obj.return 這種屬性名不是關鍵字
            elif char in "+-":
                word = word + char if joined and word[-1] == char else char
            else:
                word = ""
            last = char
        i += 1
    return "".join(clean), "".join(masked)


def balanced(masked: str, start: int, pair: str = "()") -> int:
    """masked[start] 是左括號；回傳對應右括號的下一個位置，找不到回傳 -1。"""
    depth = 0
    for i in range(start, len(masked)):
        if masked[i] == pair[0]:
            depth += 1
        elif masked[i] == pair[1]:
            depth -= 1
            if depth == 0:
                return i + 1
    return -1


FUNCTION = re.compile(rf"(?<![\w$.])(?:async\s+)?function\s*\*?\s*({NAME})\s*\(")
# function 前面是這些字元或單字時，它是運算式（例如 `app.doGet = function doGet() {}`），不是全域函式。
EXPRESSION_BEFORE = re.compile(r"(?:[=(,:?&|!~+\-*/%<>\[^]|\b(?:return|typeof|new|void|delete|in|of|await|yield|throw|case))\s*$")


def top_level_functions(code: str) -> dict[str, str]:
    """回傳最外層 function 宣告：名稱 → 去掉註解的內容。"""
    clean, masked = scan_js(code)
    found: dict[str, str] = {}
    depth = position = 0
    for match in FUNCTION.finditer(masked):
        if match.start() < position:
            continue  # 在上一個函式裡面
        between = masked[position:match.start()]
        depth += between.count("{") - between.count("}")
        position = match.start()
        args_end = balanced(masked, match.end() - 1)
        brace = masked.find("{", args_end) if args_end > 0 else -1
        body_end = balanced(masked, brace, "{}") if brace >= 0 else -1
        if body_end < 0:
            break
        if depth <= 0 and not EXPRESSION_BEFORE.search(masked, max(0, match.start() - 200), match.start()):
            found[match[1]] = clean[brace:body_end]
        position = body_end
    return found


def scan_page(html: str) -> tuple[str, str]:
    """HTML 版的 scan_js：HTML 註解塗白，<script> 內容再照 JavaScript 處理；兩份等長。"""
    html = re.sub(r"<!--.*?-->", lambda m: re.sub(r"[^\n]", " ", m[0]), html, flags=re.S)
    clean, masked, position = [], [], 0
    for match in re.finditer(r"<script\b[^>]*>(.*?)</script>", html, re.S | re.I):
        outside = html[position:match.start(1)]
        inner_clean, inner_masked = scan_js(match[1])
        clean += [outside, inner_clean]
        masked += [outside, inner_masked]
        position = match.end(1)
    return "".join(clean) + html[position:], "".join(masked) + html[position:]


METHOD = re.compile(rf"\s*\.\s*({NAME})\s*\(")
ASSIGNED = re.compile(rf"(?<![\w$.])({NAME})\s*=\s*$")
# 把整個 google.script 存起來或解構（`const { run } = google.script`），後面的呼叫就看不到了。
WHOLE_OBJECT = re.compile(r"google\.script\b(?!\s*\.\s*(?:run|host|history|url)\b)")


def only_tested(masked: str, start: int, end: int) -> bool:
    """`if (google.script.run)`、`google.script.run && …` 只是在看有沒有這個功能，不是呼叫。"""
    if re.match(r"\s*(?:&&|\|\||\?(?!\.)|[!=]==?)", masked[end:end + 40]):
        return True
    if not re.match(r"\s*\)", masked[end:end + 40]):
        return False
    depth = 0
    for i in range(start - 1, -1, -1):  # 找包住它的左括號，看前面是不是 if 或 while
        depth += {")": 1, "(": -1}.get(masked[i], 0)
        if depth < 0:
            return bool(re.search(r"\b(?:if|while)\s*$", masked[max(0, i - 20):i]))
    return False


def server_calls(clean: str, masked: str) -> tuple[list[tuple[str, bool, str]], bool]:
    """找出頁面對後端的呼叫：(後端函式名, 有沒有接 withFailureHandler, 傳入的參數文字)。

    `const server = google.script.run…` 這種存進變數的會再追一層。第二個回傳值：有沒有追不到、又看不到
    withFailureHandler 的用法（傳給別的函式、放進物件、用算出來的名稱呼叫）。
    """
    calls: list[tuple[str, bool, str]] = []
    lost = False

    def follow(position: int, handled: bool) -> tuple[bool, bool, int]:
        """沿著 .withX(...).fn(...) 往下讀；回傳 (有沒有讀到呼叫, 有沒有接錯誤, 停下的位置)。"""
        while True:
            step = METHOD.match(masked, position)
            end = balanced(masked, step.end() - 1) if step else -1
            if end < 0:
                return False, handled, position
            if step[1] not in HANDLER_METHODS:
                calls.append((step[1], handled, clean[step.end():end - 1]))
                return True, handled, end
            handled = handled or step[1] == "withFailureHandler"
            position = end

    stored: dict[str, bool] = {}
    for start in re.finditer(r"google\.script\.run\b", masked):
        called, handled, end = follow(start.end(), False)
        if called:
            continue
        name = ASSIGNED.search(masked, max(0, start.start() - 200), start.start())
        if name and not re.match(r"\s*\[", masked[end:]):
            stored[name[1]] = stored.get(name[1], True) and handled
        elif not handled and not only_tested(masked, start.start(), end):
            lost = True
    lost = lost or any(not only_tested(masked, m.start(), m.end()) for m in WHOLE_OBJECT.finditer(masked))
    for name, handled in stored.items():
        for use in re.finditer(rf"(?<![\w$.]){re.escape(name)}(?![\w$])", masked):
            declared = re.search(r"\b(?:var|let|const)\s+$", masked[max(0, use.start() - 20):use.start()])
            if declared or re.match(r"\s*=(?!=)", masked[use.end():]):
                continue  # 宣告或指定它的地方
            called, safe, end = follow(use.end(), handled)
            if not called and not safe and not only_tested(masked, use.start(), end):
                lost = True
    return calls, lost


def collect_files(project_dir: Path, project: Project, status: Status | None) -> list[Path]:
    if status is not None:
        return [Path(os.path.normpath(project_dir.resolve() / name)) for name in status.files]
    found: list[Path] = []
    for folder, dirs, names in os.walk(project.content):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        found += [
            Path(folder) / n for n in sorted(names)
            if n.lower().endswith((*project.script_extensions, *project.html_extensions))
        ]
    return found


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        # clasp 一律當 UTF-8 送出，Big5 這類編碼推上去就是亂碼。
        raise ValueError(f"{path} is not UTF-8 text; convert it first, or it is pushed as garbled text") from exc


def check_manifest(manifest: object) -> tuple[list[str], list[str], list[str]]:
    errors: list[str] = []
    confirms: list[str] = []
    warnings: list[str] = []
    if not isinstance(manifest, dict):
        return ["appsscript.json is not a JSON object"], confirms, warnings
    web_app = manifest.get("webapp")
    if not isinstance(web_app, dict):
        miscased = next((key for key in manifest if key.lower() == "webapp" and key != "webapp"), None)
        errors.append(
            f'appsscript.json uses "{miscased}"; the key must be lowercase "webapp"' if miscased else
            'appsscript.json has no "webapp" section: a deployment made from it has no Web App entry point, and '
            "updating an existing deployment (for example one created in the browser editor) takes its /exec page down"
        )
    else:
        for key, allowed in (("access", ACCESS_VALUES), ("executeAs", EXECUTE_AS_VALUES)):
            if key not in web_app:
                warnings.append(f'webapp has no "{key}"; set it explicitly ({", ".join(allowed)})')
            elif web_app[key] not in allowed:
                errors.append(f'webapp "{key}" is {web_app[key]!r}; use one of {", ".join(allowed)}')
        if web_app.get("access") in PUBLIC_ACCESS:
            identity = (
                "the code runs with the owner's permissions" if web_app.get("executeAs") == "USER_DEPLOYING"
                else "the code runs as each visitor"
            )
            confirms.append(f'access is {web_app["access"]}: {PUBLIC_ACCESS[web_app["access"]]}, and {identity}')
    runtime = manifest.get("runtimeVersion")
    if runtime == "DEPRECATED_ES5":
        errors.append('runtimeVersion is DEPRECATED_ES5 (Rhino), which Google no longer runs; set "V8"')
    elif runtime != "V8":
        warnings.append('runtimeVersion is not "V8"; the documented default is still the retired Rhino runtime, so set "V8"')
    return errors, confirms, warnings


def check_server(sources: dict[str, str]) -> tuple[dict[str, str], list[str], list[str]]:
    """回傳 (最外層函式 → 內容, 錯誤, 提醒)。"""
    functions: dict[str, str] = {}
    owners: dict[str, list[str]] = {}
    errors: list[str] = []
    warnings: list[str] = []
    everything = "\n".join(scan_js(code)[0] for code in sources.values())
    for name, code in sources.items():
        for function, body in top_level_functions(code).items():
            functions[function] = body
            owners.setdefault(function, []).append(name)
        if re.search(r"(?m)^\s*(import\s+[\w{*'\"]|export\s+(default|const|let|function|class|\{))", scan_js(code)[1]):
            warnings.append(f"{name}: import/export does not work in Apps Script; bundle the code or drop the statement")
    if not {"doGet", "doPost"} & set(functions):
        if any(re.search(r"(?<![\w$.])(?:(?:globalThis|global|this)\.)?(doGet|doPost)\s*=(?!=)", scan_js(c)[1]) for c in sources.values()):
            warnings.append("doGet/doPost is assigned to a variable; declare it as `function doGet(e) {...}`")
        else:
            errors.append("no top-level doGet or doPost function, so the Web App has nothing to run")
    for function, files in owners.items():
        if len(files) > 1:
            warnings.append(f"function {function} is defined in {', '.join(files)}; all files share one scope, so only one survives")
    if SHEET_WRITE.search(everything) and "LockService" not in everything:
        warnings.append(
            "the server code writes data without LockService; two visitors submitting together can overwrite each "
            "other when a handler reads first (next row, serial number, duplicate check)"
        )
    if re.search(r"LockService\s*\.\s*getDocumentLock\b", everything):
        warnings.append("getDocumentLock() returns null in a Web App; use getScriptLock()")
    if re.search(r"(?m)(?:^|[;{}])[ \t]*[\w.()]+\.tryLock\([^)]*\)\s*(;|$)", everything):
        warnings.append("the tryLock() result is ignored; it returns false instead of throwing, so check it or use waitLock()")
    if CELL_WRITE.search(everything) and not FORMULA_GUARD.search(everything):
        warnings.append('text starting with "=" is stored as a formula; neutralise visitor input before writing it to a Sheet')
    return functions, errors, warnings


def check_pages(pages: dict[str, str], functions: dict[str, str]) -> list[str]:
    warnings: list[str] = []
    for name, source in pages.items():
        page, masked = scan_page(source)
        calls, lost = server_calls(page, masked)
        unhandled = sorted({function for function, handled, _ in calls if not handled})
        if unhandled:
            warnings.append(f"{name}: {', '.join(unhandled)} called without withFailureHandler, so visitors never see an error")
        if lost:
            warnings.append(
                f"{name}: google.script.run is handed on or called by a computed name where no withFailureHandler is visible; "
                "check that every such call has one"
            )
        for function in sorted({function for function, _, _ in calls}):
            if function.endswith("_"):
                warnings.append(f"{name}: {function} ends with an underscore, so it is private and the page cannot call it")
            elif function not in functions:
                warnings.append(f"{name}: {function} is not a top-level server function in this push set")
            else:
                body = functions[function]
                if CELL_READ.search(body) and "return" in body and not DATE_SAFE.search(body):
                    warnings.append(
                        f"{name}: {function} reads cells and returns data; date cells become Date objects, which cannot "
                        "be sent to the page. Return getDisplayValues() or a JSON string"
                    )
        if any("new Date" in args and not DATE_SAFE.search(args) for _, _, args in calls):
            warnings.append(f"{name}: a Date object is passed to the server; send text or a number instead")
        if re.search(r"(fetch|axios|XMLHttpRequest|\.open|\.ajax|\.post|\.get)\b[^;]{0,200}?(/exec\b|script\.google\.com/macros)", page, re.S):
            warnings.append(f"{name}: the page requests an /exec URL; inside this project use google.script.run instead")
        if calls and re.search(r"<form\b", page, re.I) and not re.search(r"preventDefault|return\s+false", page):
            warnings.append(f"{name}: the form is submitted by script but its default submit is not stopped (preventDefault)")
    return warnings


def lint(project: Project, files: list[Path]) -> tuple[list[str], list[str], list[str]]:
    content = project.content
    sources: dict[str, str] = {}
    pages: dict[str, str] = {}
    for path in files:
        name = Path(os.path.relpath(path, content)).as_posix()
        if path.suffix.lower() in project.script_extensions:
            sources[name] = read_text(path)
        elif path.suffix.lower() in project.html_extensions:
            pages[name] = read_text(path)
    manifest_path = content / "appsscript.json"
    if not manifest_path.exists():
        return [f"no appsscript.json in {content}"], [], []
    try:
        manifest = json.loads(read_text(manifest_path))
    except json.JSONDecodeError as exc:
        return [f"appsscript.json is not valid JSON: {exc}"], [], []
    errors, confirms, warnings = check_manifest(manifest)
    functions, server_errors, server_warnings = check_server(sources)
    return errors + server_errors, confirms, warnings + server_warnings + check_pages(pages, functions)


LOCAL_ONLY = "NOTE: checked local files, not the online copy; clasp_online_compare.py compares the two before a push or a deployment"


class Parser(argparse.ArgumentParser):
    """參數打錯時以 1 結束；argparse 預設的 2 在這裡代表「確定會壞」。"""

    def error(self, message: str):
        self.print_usage(sys.stderr)
        self.exit(UNKNOWN, f"{self.prog}: error: {message}\n")


def main(argv: list[str] | None = None) -> int:
    parser = Parser(description="Read-only checks on an Apps Script Web App before it is deployed.")
    parser.add_argument("--project-dir", default=".", help="folder the clasp commands run in (default: current folder)")
    parser.add_argument("--status", help="saved show-file-status --json output; checks exactly the files that will be pushed")
    args = parser.parse_args(argv)
    for option in ("project_dir", "status"):
        if getattr(args, option) == "":
            parser.error(f"--{option.replace('_', '-')} is empty; a variable in the command was probably not set")
    project_dir = Path(args.project_dir)
    if not project_dir.is_dir():
        parser.error(f"--project-dir {args.project_dir} is not a folder")
    try:
        project = load_project(project_dir)
        status = read_status(Path(args.status)) if args.status is not None else None
        errors, confirms, warnings = lint(project, collect_files(project_dir, project, status))
    except PermissionError as exc:
        print(f"cannot read {exc.filename}: check its permission first", file=sys.stderr)
        return UNKNOWN
    except (OSError, ValueError) as exc:  # ConfigError 也是 ValueError
        print(f"cannot read the project: {exc}", file=sys.stderr)
        return UNKNOWN
    for label, lines in (("ERROR", errors), ("CONFIRM", confirms), ("WARN", warnings)):
        for line in lines:
            print(f"{label}: {line}")
    if not errors and not confirms and not warnings:
        print("no problems found")
    print(LOCAL_ONLY)
    return FAILED if errors else CONFIRM if confirms else OK


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_CLASP_SETUP_SCRIPTS_WEB_APP_LINT_PY_8D6E0CF0EE

# clasp-setup/tests/test_clasp_online_compare.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/tests/test_clasp_online_compare.py")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/tests/test_clasp_online_compare.py" <<'AGENT_LAZYPACK_CLASP_SETUP_TESTS_TEST_CLASP_ONLINE_COMPARE_PY_26D12992FC'
"""clasp_online_compare.py 測試：各種不同都要擋、相同才放行，另有隨機模擬。

執行：python3 -m unittest discover -s tests（在 clasp-setup 資料夾裡；只用標準函式庫，不連網、不需要 clasp）
隨機模擬放大：CLASP_SIM_RUNS=20000 CLASP_SIM_SEED=1 python3 tests/test_clasp_online_compare.py
ModelClasp 照 clasp 3 原始碼的 clone-script（fetchRemote、WriteFiles）與 show-file-status 寫成。
"""
from __future__ import annotations

import io
import json
import os
import random
import re
import signal
import subprocess
import sys
import tempfile
import time
import unicodedata
import unittest
from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))

import clasp_online_compare as online_compare  # noqa: E402

OK, UNKNOWN, FAILED, CONFIRM = 0, 1, 2, 3
MANIFEST = {"timeZone": "Asia/Taipei", "runtimeVersion": "V8", "webapp": {"executeAs": "USER_DEPLOYING", "access": "MYSELF"}}
SERVER = "function doGet() { return HtmlService.createHtmlOutput('x'); }\n"
SUFFIX = {"SERVER_JS": ".js", "HTML": ".html", "JSON": ".json"}
SCRIPT = "FAKE-script_ID"


class ModelClasp:
    """假的 clasp：online 是「線上」，key 是 (名稱, 類型)。"""

    def __init__(self, script: str = SCRIPT):
        self.script = script
        self.online: dict[tuple[str, str], str] = {}
        self.versions: list[dict[tuple[str, str], str]] = []
        self.calls: list[list[str]] = []

    def __call__(self, args: list[str], folder: Path) -> str:
        self.calls.append(args)
        if "show-file-status" in args:
            return self.show_status(folder)
        return self.clone(args[args.index("clone-script") + 1:], folder)

    def clone(self, args: list[str], folder: Path) -> str:
        if args[0] != self.script:
            return "Requested entity was not found.\n"
        files = self.versions[int(args[1]) - 1] if len(args) > 1 else self.online
        lines = []
        for (name, kind), text in files.items():
            path = folder / (name + SUFFIX[kind])
            lines.append("└─ " + name + SUFFIX[kind])
            if text:  # clasp 不寫空檔
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(text.encode("utf-8"))
        (folder / ".clasp.json").write_text(json.dumps({"scriptId": self.script, "rootDir": ""}), encoding="utf-8")
        total = {0: "no files", 1: "one file"}.get(len(lines), f"{len(lines)} files")
        return "\n".join(["npm notice run npx", *lines, f"Cloned {total}."]) + "\n"

    @staticmethod
    def rules(root: Path) -> list[str]:
        path = root / ".claspignore"
        return [ln for ln in path.read_text(encoding="utf-8").split("\n") if ln] if path.exists() else []

    @staticmethod
    def config(root: Path) -> dict:
        return json.loads((root / ".clasp.json").read_text(encoding="utf-8"))

    def collect(self, root: Path) -> dict[tuple[str, str], list[bytes]]:
        """現在會推送的內容：(線上名稱, 類型) → 每一個對應到它的本機檔內容。"""
        extensions = self.config(root).get("scriptExtensions", [".js", ".gs"])
        source, found = root / "src", {}
        for path in sorted(p for p in source.rglob("*") if p.is_file()):
            name = path.relative_to(source).as_posix()
            if any(name == rule or (rule.endswith("/**") and name.startswith(rule[:-2])) for rule in self.rules(root)):
                continue
            kind = "SERVER_JS" if path.suffix in extensions else "HTML" if path.suffix == ".html" else "JSON" if path.name == "appsscript.json" else ""
            try:
                data = path.read_bytes()
            except OSError:
                continue
            if kind:
                key = ("appsscript" if kind == "JSON" else name[: -len(path.suffix)], kind)
                found.setdefault(key, []).append((name, data))
        return found

    def show_status(self, root: Path) -> str:
        found = self.collect(root)
        if any(len(v) > 1 and k[1] == "SERVER_JS" for k, v in found.items()):
            return "Conflicting files found\n"
        tracked = {name for files in found.values() for name, _ in files}
        keep = {parent for name in tracked for parent in map(str, Path(name).parents)}
        untracked = set()
        for path in (p for p in (root / "src").rglob("*") if p.is_file()):
            label = name = path.relative_to(root / "src").as_posix()
            if name in tracked:
                continue
            for parent in map(str, Path(name).parents):
                if parent == "." or parent in keep:
                    break
                label = parent + "/"
            untracked.add("src/" + label)
        return json.dumps({"filesToPush": ["src/" + n for n in sorted(tracked)], "untrackedFiles": sorted(untracked)}, ensure_ascii=False) + "\n"


class World:
    """一個專案資料夾，加上它的線上內容。"""

    def __init__(self, folder: Path, clasp: ModelClasp | None = None):
        self.root = folder / "我的 專案"
        self.src = self.root / "src"
        self.src.mkdir(parents=True)
        self.clasp = clasp or ModelClasp()
        self.configure()
        self.write("appsscript.json", json.dumps(MANIFEST))
        self.write("Code.gs", SERVER)

    def configure(self, **settings) -> None:
        base = {"scriptId": self.clasp.script, "rootDir": "src", "scriptExtensions": [".gs", ".js"]}
        (self.root / ".clasp.json").write_text(json.dumps({**base, **settings}), encoding="utf-8")

    def write(self, name: str, text: str) -> None:
        path = self.src / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def push(self) -> None:
        """完整推送：線上整包換成本機現在的內容。"""
        self.clasp.online = {key: files[0][1].decode("utf-8", errors="replace") for key, files in self.clasp.collect(self.root).items()}

    def compare(self, *extra: str) -> tuple[int, str]:
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(out):
            try:
                code = online_compare.main(["--project-dir", str(self.root), *extra], run=self.clasp)
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue()


class CompareTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name).resolve()
        self.world = World(self.folder)
        self.online = self.world.clasp.online

    def pushed(self) -> World:
        self.world.push()
        self.online = self.world.clasp.online
        return self.world

    def expect(self, code: int, *words: str) -> str:
        got, text = self.world.compare()
        self.assertEqual(got, code, text)
        for word in words:
            self.assertIn(word, text)
        self.assertNotIn(SCRIPT, text)
        return text

    def test_same_content_passes_for_every_file_type(self):
        for name, text in (("lib/工具.js", "// a\r\n"), ("頁面.html", "<p>é</p>"), ("x.server.gs", "\ufeff// b"), (" lead.gs", "//"), ("空.gs", ""), ("空.html", "")):
            self.world.write(name, text)
        self.pushed()
        self.expect(OK, "the online copy holds exactly the 8 file(s)", "\n  src/lib/工具.js\n")

    def test_both_commands_are_read_only_and_run_where_they_should(self):
        self.pushed().compare("--user", "work", "--allow-symlinks")
        first, second = self.world.clasp.calls
        self.assertEqual(first, ["--user", "work", "--allow-symlinks", "clone-script", SCRIPT])
        self.assertEqual(second, ["--user", "work", "--allow-symlinks", "show-file-status", "--json"])

    def test_local_change_or_new_file_that_was_never_pushed(self):
        self.pushed().write("Code.gs", SERVER + "// v2\n")
        self.world.write("Helpers.gs", "// new\n")
        text = self.expect(FAILED, "src/Code.gs differs from the online copy (first at line 2)", "src/Helpers.gs is not online", "Do not deploy")
        self.assertNotIn("v2", text)  # 不把程式內容印出來

    def test_removed_file_that_is_still_online(self):
        self.world.write("Old.gs", "//")
        self.pushed()
        (self.world.src / "Old.gs").unlink()
        self.expect(FAILED, "Old.gs is online but not in this folder's push set", "--expect-upload")

    def test_somebody_changed_the_project_online(self):
        self.pushed()
        for change in ({("Code", "SERVER_JS"): SERVER + "// 別人改的"}, {("New", "HTML"): "<p>"}, {("Code", "SERVER_JS"): ""}):
            before = dict(self.online)
            self.online.update(change)
            self.expect(FAILED, "Before you push", "1. Run this with --keep to get the files that are online now", "2. Merge every change",
                        "5. Run this again. Deploy only on exit 0, or on exit 3 after the user agreed")
            self.online.clear()
            self.online.update(before)
        self.expect(OK)

    def test_same_name_with_another_type_or_letter_case(self):
        self.world.write("Page.html", "<p>")
        self.pushed()
        text = self.online.pop(("Page", "HTML"))
        self.online[("Page", "SERVER_JS")] = text
        self.expect(FAILED, "Page.gs is online", "src/Page.html is not online")
        del self.online[("Page", "SERVER_JS")]
        self.online[("page", "HTML")] = text
        self.expect(FAILED, "page.html is online", "src/Page.html is not online")
        del self.online[("page", "HTML")]
        self.online[(unicodedata.normalize("NFD", "é"), "HTML")] = "x"
        self.online[("Page", "HTML")] = text
        self.world.write(unicodedata.normalize("NFC", "é") + ".html", "x")
        self.expect(FAILED)

    def test_online_names_that_differ_only_in_case(self):
        self.pushed()
        self.online[("lib/b", "SERVER_JS")] = "// a"
        self.online[("lib/B", "SERVER_JS")] = "// b"
        self.expect(FAILED, "differ only in letter case", "in the browser editor", "Do not push first")

    def test_js_and_gs_are_the_same_type(self):
        self.pushed()
        (self.world.src / "Code.gs").rename(self.world.src / "Code.js")
        self.expect(OK)
        self.world.write("Code.gs", SERVER)
        self.expect(UNKNOWN, "Conflicting files found")

    def test_typescript_extension_from_the_config(self):
        self.world.configure(scriptExtensions=["ts"])
        (self.world.src / "Code.gs").rename(self.world.src / "Code.ts")
        self.world.clasp.config = lambda root: {"scriptExtensions": [".ts"]}
        self.pushed()
        self.expect(OK)

    def test_white_space_only_differences_need_the_user(self):
        self.world.write("Page.html", "<p>\n</p>\n")
        self.pushed()
        for name, text in (("Code", SERVER.replace("\n", "\r\n")), ("Code", SERVER.rstrip()), ("Code", "\ufeff" + SERVER), ("Code", SERVER + "\n \n")):
            self.online[(name, "SERVER_JS")] = text
            self.expect(CONFIRM, "only in line endings, a byte order mark, or white space at its end", "apart from that")
        for text in (" " + SERVER, "\n" + SERVER):  # 檔頭的空白不算
            self.online[("Code", "SERVER_JS")] = text
            self.expect(FAILED, "Code.gs differs")
        self.online[("Code", "SERVER_JS")] = SERVER.replace("{ ", "{")
        self.expect(FAILED)

    def test_manifest_layout_and_key_order_do_not_matter(self):
        self.pushed()
        key = ("appsscript", "JSON")
        self.online[key] = json.dumps(dict(reversed(MANIFEST.items())), indent=4) + "\n"
        self.expect(OK, "same settings online")
        for text in (
            json.dumps({**MANIFEST, "runtimeVersion": "V9"}), json.dumps({**MANIFEST, "exceptionLogging": "NONE"}), "{}", "not json",
            json.dumps(MANIFEST)[:-1] + ', "timeZone": "Asia/Taipei"}',
        ):
            self.online[key] = text
            self.expect(FAILED, "appsscript.json differs")
        self.world.write("appsscript.json", '{"a": 1}')
        self.online[key] = '{"a": true}'
        self.expect(FAILED)
        self.online[key] = '{"a": 1.0}'
        self.expect(FAILED)

    def test_second_manifest_in_a_subfolder(self):
        self.pushed()
        self.world.write("backup/appsscript.json", "{}")
        self.expect(FAILED, "get the same online name")

    def test_ignored_code_is_not_part_of_the_comparison(self):
        self.world.write("draft/New.gs", "//")
        (self.world.root / ".claspignore").write_text("draft/**\n", encoding="utf-8")
        self.pushed()
        self.expect(OK)
        (self.world.root / ".claspignore").unlink()
        self.expect(FAILED, "src/draft/New.gs is not online")

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "root can read everything")
    def test_unreadable_files(self):
        self.world.write("Lib.gs", "//")
        self.world.write("secret/S.gs", "//")
        self.pushed()
        lib, secret = self.world.src / "Lib.gs", self.world.src / "secret"
        self.addCleanup(secret.chmod, 0o700)
        lib.chmod(0)
        self.expect(FAILED, "Lib.gs is online but not in this folder's push set", "cannot be read")
        del self.online[("Lib", "SERVER_JS")]
        self.expect(CONFIRM, "src/Lib.gs")
        lib.chmod(0o600)
        lib.unlink()
        secret.chmod(0)
        self.expect(FAILED, "secret/S.gs is online", "src/secret/")
        secret.chmod(0o700)

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "root can read everything")
    def test_manifest_that_is_missing_on_both_sides(self):
        manifest = self.world.src / "appsscript.json"
        manifest.chmod(0)
        self.pushed()  # 讀不到的 manifest 沒推上去，兩邊「一樣」都沒有
        self.expect(FAILED, "appsscript.json is neither online nor in this folder's push set")
        manifest.chmod(0o600)
        self.expect(FAILED, "src/appsscript.json is not online")

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "root can read everything")
    def test_files_that_become_unreadable_do_not_hide_online_additions(self):
        self.world.write("Lib.gs", "//")
        self.pushed()
        self.online[("Colleague", "SERVER_JS")] = "// 同事新增的"
        lib, real = self.world.src / "Lib.gs", self.world.clasp.show_status

        def then_lock(root):
            text = real(root)
            lib.chmod(0)
            return text

        self.world.clasp.show_status = then_lock
        self.world.configure(filePushOrder=["src/Lib.gs"])
        text = self.expect(FAILED, "src/Lib.gs cannot be read", "Colleague.gs is online but not in this folder's push set")
        self.assertNotIn("Lib.gs is online but", text)
        self.assertNotIn("filePushOrder lists", text)  # 路徑沒寫錯，只是讀不到
        lib.chmod(0o600)

    def test_file_that_is_not_utf8(self):
        (self.world.src / "Big5.gs").write_bytes("// 中文".encode("big5"))
        self.pushed()
        self.expect(FAILED, "src/Big5.gs is not UTF-8 text")

    def test_version(self):
        self.pushed()
        self.world.clasp.versions = [{}, dict(self.online)]
        self.online[("Code", "SERVER_JS")] = "// 之後線上又被改了"
        code, text = self.world.compare("--version", "2")
        self.assertEqual(code, OK, text)
        self.assertIn("--versionNumber 2", text)
        code, text = self.world.compare("--version", "1")
        self.assertEqual(code, FAILED)
        self.assertIn("Deploy only on exit 0, or on exit 3 after the user agreed", text)
        self.assertIn("5. Create a new version with create-version", text)  # 版本不會變，重跑同一行沒有用
        self.assertIn("a snapshot that never changes", text)
        self.assertIn("1. Run this with --keep and without --version", text)
        self.assertIn("3. Run this again without --keep and without --version", text)
        code, text = self.world.compare()  # 不帶 --version 比的是目前線上，提示也不提版本
        self.assertEqual(code, FAILED)
        self.assertNotIn("version", text)

    def test_kept_version_is_not_offered_for_merging(self):
        self.pushed()
        self.world.clasp.versions = [dict(self.online)]
        for extra, words, other in ((["--version", "1"], "do not merge it into this folder", "online now are kept"),
                                    ([], "files that are online now are kept", "do not merge")):
            code, text = self.world.compare("--keep", *extra)
            self.assertEqual(code, OK)
            self.assertIn(words, text)
            self.assertNotIn(other, text)
            online_compare.shutil.rmtree(re.search(r"kept in (/.*?clasp-online-\w+)", text)[1])

    def test_kept_files_of_a_failed_fetch_are_not_offered_for_merging(self):
        self.pushed()
        real = self.world.clasp.clone
        for broken in (lambda args, folder: real(args, folder).replace("Cloned 2", "Cloned 3"), lambda args, folder: "No credentials found.\n"):
            self.world.clasp.clone = broken
            code, text = self.world.compare("--keep")
            self.assertEqual(code, UNKNOWN)
            self.assertIn("do not merge it into this folder", text)
            self.assertNotIn("online now", text)
            online_compare.shutil.rmtree(re.search(r"kept in (/.*?clasp-online-\w+)", text)[1])

    def test_names_that_clash_in_a_version_need_a_new_version(self):
        self.pushed()
        self.online[("code", "SERVER_JS")] = "// 大小寫不同"
        self.world.clasp.versions = [dict(self.online)]
        code, text = self.world.compare("--version", "1")
        self.assertEqual(code, FAILED)
        self.assertIn("create a new version and compare that number", text)
        self.assertNotIn("run this again", text)

    def test_order_only_matters_with_file_push_order(self):
        self.world.write("A.gs", "const total = BASE + 1;")
        self.world.write("B.gs", "const BASE = 1;")
        self.world.write("Page.html", "<p>")
        self.pushed()

        def online_order(*names: str) -> None:
            items = {name: (key, text) for key, text in self.online.items() for name in [key[0]]}
            self.online.clear()
            self.online.update([items[name] for name in names])

        online_order("appsscript", "Page", "Code", "B", "A")
        self.expect(OK)
        self.world.configure(filePushOrder=["src/B.gs", "./src//A.gs", "src/Gone.gs", "src/Page.html"])
        self.expect(FAILED, "Code.gs, B.gs instead of B.gs, A.gs", "must also change one pushed file", "filePushOrder lists src/Gone.gs")
        online_order("appsscript", "A", "B", "Code", "Page")
        self.expect(FAILED, "A.gs, B.gs instead of B.gs, A.gs")
        for names in (("B", "A", "Code", "Page", "appsscript"), ("appsscript", "Page", "B", "A", "Code")):
            online_order(*names)
            self.expect(OK)
        # clasp 逐字比對整段路徑：副檔名不同、少了 rootDir、絕對路徑都不認，順序沒有套用，所以線上照原本的排也對。
        online_order("Code", "A", "B", "Page", "appsscript")
        for entry in ("src/B.js", "B.gs", str(self.world.src / "B.gs"), "SRC/B.gs", "src/B", "src/B.gs/"):
            self.world.configure(filePushOrder=[entry])
            self.expect(OK, f"NOTE: filePushOrder lists {entry}, which matches no pushed file")
        for value in ([], None, "src/B.gs"):
            self.world.configure(filePushOrder=value)
            online_order("Code", "A", "B", "Page", "appsscript")
            self.expect(OK)

    def test_folder_that_was_not_searched_completely(self):
        self.pushed()
        checker = sys.modules["clasp_output_check"]
        old, checker.MAX_WALK_ENTRIES = checker.MAX_WALK_ENTRIES, 5
        self.addCleanup(setattr, checker, "MAX_WALK_ENTRIES", old)
        self.expect(OK)
        for n in range(8):
            self.world.write(f"docs/{n}.txt", "x")
        self.expect(CONFIRM, "too many files to search them all")

    def test_long_success_list(self):
        for n in range(25):
            self.world.write(f"f{n:02}.gs", "//")
        self.pushed()
        text = self.expect(OK, "exactly the 27 file(s)", "... and 7 more; add --list-all")
        self.assertNotIn("f24.gs", text)
        code, text = self.world.compare("--list-all")
        self.assertEqual(code, OK)
        self.assertIn("f24.gs", text)
        self.assertNotIn("more", text)

    def test_output_of_clasp_that_is_not_a_complete_clone(self):
        self.pushed()
        good = self.world.clasp.clone([SCRIPT], Path(tempfile.mkdtemp(dir=self.folder)))
        cases = {
            "No credentials found.\n": "the user must run login", "invalid_grant\n": "login expired", "Project file already exists.\n": "already has .clasp.json",
            "request failed, reason: getaddrinfo ENOTFOUND\n": "could not be fetched", "": "printed nothing", good.replace("Cloned 2", "Cloned 3"): "cut off",
            good.replace("└─ Code.js\n", ""): "cut off", "Security Warning: Skipping write of a.js (x).\n" + good: "did not write every online file",
        }
        real = self.world.clasp.clone
        for output, words in cases.items():
            self.world.clasp.clone = lambda args, folder, output=output: (real(args, folder), output)[1]
            code, text = self.world.compare()
            self.assertEqual(code, UNKNOWN, output)
            self.assertIn(words, text)
            self.assertIn("do not push or deploy yet", text)
        self.world.clasp.clone = real
        self.world.clasp.show_status = lambda root: '{"filesToPush":["src/Co'
        self.assertEqual(self.world.compare()[0], UNKNOWN)

    def test_fetched_folder_must_be_this_script_and_nothing_else(self):
        self.pushed()
        real = self.world.clasp.clone

        def other_script(args, folder):
            text = real(args, folder)
            (folder / ".clasp.json").write_text('{"scriptId": "OTHER"}', encoding="utf-8")
            return text

        def left_over(args, folder):
            (folder / "old.js").write_text("//", encoding="utf-8")
            return real(args, folder)

        for clone, code, words in ((other_script, FAILED, "another script"), (left_over, UNKNOWN, "did not list: old.js")):
            self.world.clasp.clone = clone
            self.expect(code, words)

    def test_slow_run_is_not_trusted(self):
        self.pushed()
        old, online_compare.MAX_SECONDS = online_compare.MAX_SECONDS, -1
        self.addCleanup(setattr, online_compare, "MAX_SECONDS", old)
        self.expect(UNKNOWN, "took too long")

    def test_temporary_folder_is_removed_unless_kept(self):
        self.pushed()
        folders = []
        real = self.world.clasp.clone
        self.world.clasp.clone = lambda args, folder: (folders.append(folder), self.assertEqual(list(folder.iterdir()), []), real(args, folder))[2]
        self.expect(OK)
        self.assertFalse(folders[0].exists())
        code, text = self.world.compare("--keep")
        self.assertEqual(code, OK)
        self.assertIn(str(folders[1]), text)
        self.assertEqual((folders[1] / "Code.js").read_text(encoding="utf-8"), SERVER)
        online_compare.shutil.rmtree(folders[1])

    def test_project_that_cannot_be_used(self):
        for config in ('{"rootDir": "src"}', '{"scriptId": "--help"}', '{"scriptId": "a b"}', "not json"):
            (self.world.root / ".clasp.json").write_text(config, encoding="utf-8")
            self.assertEqual(self.world.compare()[0], UNKNOWN, config)
        (self.world.root / ".clasp.json").unlink()
        self.expect(UNKNOWN, "no .clasp.json")
        self.assertEqual(self.world.clasp.calls, [])

    def test_wrong_arguments(self):
        for extra in (["--version", "0"], ["--version", "x"], ["--user", ""], ["--project-dir", ""], ["--project-dir", "/nonexistent"], ["--onlin", "x"]):
            self.assertEqual(self.world.compare(*extra)[0], UNKNOWN, extra)
        os.environ["clasp_config_project"] = "/x"
        self.addCleanup(os.environ.pop, "clasp_config_project", None)
        self.expect(UNKNOWN, "unset clasp_config_project")

    def test_real_process_uses_npx_in_the_right_folders(self):
        bin_dir = self.folder / "bin"
        bin_dir.mkdir()
        npx = bin_dir / "npx"
        npx.write_text(f'#!/bin/sh\necho "$PWD|$*" >> "{self.folder}/log"\necho "No credentials found."\n', encoding="utf-8")
        npx.chmod(0o700)
        done = subprocess.run(
            [sys.executable, str(SKILL / "scripts" / "clasp_online_compare.py")], cwd=self.world.root, capture_output=True, text=True,
            env={**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"}, stdin=subprocess.DEVNULL, check=False)
        self.assertEqual(done.returncode, UNKNOWN)
        self.assertNotIn(SCRIPT, done.stdout + done.stderr)
        where, command = (self.folder / "log").read_text(encoding="utf-8").strip().split("|")
        self.assertIn("clasp-online-", where)
        self.assertEqual(command, f"-y @google/clasp@latest clone-script {SCRIPT}")


@unittest.skipUnless(hasattr(os, "killpg"), "needs process groups")
class InterruptTests(unittest.TestCase):
    """被中斷或逾時：npx 開的子程序要一起停，抓到一半的線上程式碼不能留在暫存資料夾。"""

    # 子程序自己報到之後才送訊號、才開始計時，所以那時它一定活著；放著不管，過幾秒會重建資料夾、寫出 late.js。
    CHILD = 'echo $$ > "{0}/pid.tmp"; mv "{0}/pid.tmp" "{0}/pid"; sleep 8; mkdir -p "$PWD"; echo late > "$PWD/late.js"; touch "{0}/survived"'

    def start(self, seconds: str = "180", leader_exits: bool = False, setup: str = "") -> tuple[subprocess.Popen, Path]:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name).resolve()
        world = World(folder)
        (folder / "bin").mkdir()
        self.temp = folder / "tmp"
        self.temp.mkdir()
        npx = folder / "bin" / "npx"
        ending = "&\nexit 0" if leader_exits else "\necho done"  # npx 先結束、子程序還占著輸出，也是真的會發生的
        npx.write_text(f"#!/bin/sh\necho code > Code.js\nsh -c '{self.CHILD.format(folder)}' {ending}\n", encoding="utf-8")
        npx.chmod(0o700)
        code = f"import os, signal, sys; sys.argv = ['x']; sys.path.insert(0, {str(SKILL / 'scripts')!r}); import clasp_online_compare as c\n" \
               f"c.CLASP_SECONDS = {seconds}\nreal_wait = c.subprocess.Popen.communicate\ndef wait(process, timeout=None):\n" \
               f"    while not os.path.exists({str(folder / 'pid')!r}): c.time.sleep(0.02)\n    return real_wait(process, timeout=timeout)\n" \
               f"c.subprocess.Popen.communicate = wait\n{setup}\nsys.exit(c.main())"
        process = subprocess.Popen([sys.executable, "-c", code], cwd=world.root, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, text=True, env={**os.environ, "PATH": f"{folder / 'bin'}:{os.environ['PATH']}", "TMPDIR": str(self.temp)})
        for _ in range(1200):
            if (folder / "pid").exists():
                return process, folder
            time.sleep(0.05)
        self.fail("the child never started")

    @staticmethod
    def stopped(pid: int, seconds: float = 5) -> bool:
        """等子程序結束。電腦忙時系統會晚一點才收掉它，殭屍狀態（Z）也算已停；等待時間比子程序自己跑完短。"""
        end = time.monotonic() + seconds
        while True:
            state = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], stdout=subprocess.PIPE, text=True).stdout.strip()
            if not state or state.startswith("Z"):
                return True
            if time.monotonic() > end:
                return False
            time.sleep(0.05)

    def finish(self, process: subprocess.Popen, folder: Path) -> tuple[int, str]:
        text = process.communicate(timeout=30)[0]
        self.assertTrue(self.stopped(int((folder / "pid").read_text())), "子程序還活著")
        self.assertFalse((folder / "survived").exists())
        self.assertEqual(list(self.temp.iterdir()), [])
        return process.returncode, text

    def test_the_child_really_outlives_a_kill_of_npx_alone(self):
        # 對照組：只砍 npx 時子程序會活下來，上面的檢查才有意義。
        process, folder = self.start(setup="c.os.killpg = os.kill", seconds="0.5")
        process.communicate(timeout=30)
        pid = int((folder / "pid").read_text())
        self.assertFalse(self.stopped(pid, seconds=0.3))
        os.kill(pid, signal.SIGKILL)
        self.assertTrue(self.stopped(pid))

    def test_signals(self):
        for name in ("SIGTERM", "SIGHUP", "SIGINT"):
            for leader_exits in (False, True):
                process, folder = self.start(leader_exits=leader_exits)
                time.sleep(0.2)
                process.send_signal(getattr(signal, name))
                code, text = self.finish(process, folder)
                self.assertEqual(code, 128 + getattr(signal, name), (name, leader_exits))
                self.assertIn("do not push or deploy yet", text)
                self.assertNotIn("Traceback", text)

    def test_time_limit(self):
        for leader_exits in (False, True):
            process, folder = self.start(seconds="0.5", leader_exits=leader_exits)
            code, text = self.finish(process, folder)
            self.assertEqual(code, UNKNOWN)
            self.assertIn("did not answer within", text)

    def test_removing_the_folder_is_not_interrupted(self):
        setup = "real = c.shutil.rmtree\ndef slow(path, **options):\n    os.kill(os.getpid(), signal.SIGTERM); real(path, **options)\nc.shutil.rmtree = slow"
        process, folder = self.start(seconds="0.5", setup=setup)
        code, _ = self.finish(process, folder)
        self.assertEqual(code, UNKNOWN)  # 刪除途中的訊號不算數，照原本的結果結束


class FollowTheStepsTests(unittest.TestCase):
    """把印出來的步驟當成使用者會逐字照做，確認同事的線上修改不會被蓋掉。"""

    MINE, THEIRS = SERVER + "// 我改的\n", SERVER + "// 同事改的\n"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.world = World(Path(tmp.name).resolve())
        for name in ("Shared.gs", "Mine.gs", "Old.gs"):
            self.world.write(name, SERVER.replace("doGet", name[:-3]))
        self.world.push()
        self.mine = {"src/Mine.gs"}  # 在這個資料夾改過的檔

    def colleague(self) -> None:
        online = self.world.clasp.online
        online[("Shared", "SERVER_JS")] = self.THEIRS
        online[("New", "SERVER_JS")] = "// 同事新增的"
        online.pop(("Old", "SERVER_JS"), None)

    def assert_safe(self) -> None:
        online = self.world.clasp.online
        self.assertEqual(online[("Shared", "SERVER_JS")], self.THEIRS)
        self.assertEqual(online[("New", "SERVER_JS")], "// 同事新增的")
        self.assertNotIn(("Old", "SERVER_JS"), online)
        self.assertEqual(online[("Mine", "SERVER_JS")], self.MINE)

    def do(self, text: str, version: int | None) -> tuple[int, str]:
        """照編號一步一步做，只看印出來的字。"""
        steps = dict(re.findall(r"^  (\d)\. (.*)$", text, re.M))
        self.assertEqual(sorted(steps), ["1", "2", "3", "4", "5"], text)
        same = ["--version", str(version)] if version else []
        fetched = self.world.compare("--keep", *([] if "without --version" in steps["1"] else same))[1]
        folder = Path(re.search(r"kept in (/.*?clasp-online-\w+)", fetched)[1])
        self.assertNotIn("do not merge", fetched)
        for path in self.world.src.glob("*.gs"):  # 2. 不是在這裡改的，一律以抓回來的為準
            theirs = folder / (path.stem + ".js")
            if f"src/{path.name}" not in self.mine:
                path.write_bytes(theirs.read_bytes()) if theirs.exists() else path.unlink()
        for theirs in folder.glob("*.js"):
            if not (self.world.src / (theirs.stem + ".gs")).exists():
                (self.world.src / (theirs.stem + ".gs")).write_bytes(theirs.read_bytes())
        online_compare.shutil.rmtree(folder)
        code, again = self.world.compare(*([] if not version or "without --version" in steps["3"] else same))
        left = set(re.findall(r"^ERROR: (\S+) (?:differs|is )", again, re.M))
        self.assertLessEqual(left, self.mine, again)  # 3. 剩下的都是自己的
        self.world.push()  # 4.
        if version:
            self.assertIn("create-version", steps["5"])
            self.world.clasp.versions.append(dict(self.world.clasp.online))
            return self.world.compare("--version", str(len(self.world.clasp.versions)))
        return self.world.compare()

    def test_colleague_changed_the_project_before_the_comparison(self):
        self.world.write("Mine.gs", self.MINE)
        self.colleague()
        code, text = self.world.compare()
        self.assertEqual(code, FAILED)
        self.assertEqual(self.do(text, None)[0], OK)
        self.assert_safe()

    def test_colleague_changed_the_project_after_the_version_was_created(self):
        # 驗收找到的漏洞：版本 1 裡沒有同事後來的修改，拿版本 1 來合併再推送，同事的修改就不見了。
        self.world.clasp.versions = [dict(self.world.clasp.online)]
        self.world.write("Mine.gs", self.MINE)
        self.colleague()
        code, text = self.world.compare("--version", "1")
        self.assertEqual(code, FAILED)
        self.assertEqual(self.do(text, 1)[0], OK)
        self.assert_safe()

    def test_no_message_tells_the_user_to_push_before_looking(self):
        """每一種會回 1、2、3 的訊息：提到推送的地方，前面都要先說看過目前的線上內容。"""
        cases = []
        self.world.write("Mine.gs", self.MINE)
        cases.append(self.world.compare())
        (self.world.src / "Big5.gs").write_bytes("// 中文".encode("big5"))
        cases.append(self.world.compare())
        self.world.clasp.online[("Big5", "SERVER_JS")] = "x"
        cases.append(self.world.compare())
        self.world.configure(filePushOrder=["src/Shared.gs"])
        cases.append(self.world.compare())
        self.world.clasp.online[("shared", "SERVER_JS")] = "x"
        cases.append(self.world.compare())
        self.world.clasp.clone = lambda args, folder: "No credentials found.\n"
        cases.append(self.world.compare())
        for code, text in cases:
            self.assertIn(code, (UNKNOWN, FAILED))
            self.assertIn("do not push or deploy yet" if code == UNKNOWN or "letter case" in text else "Before you push", text)
            for line in text.split("Before you push:")[0].split("\n"):
                told = re.sub(r"push set|would push|Do not push first: a push would replace|A push replaces the whole online project\.", "", line)
                self.assertNotRegex(told, r"\b(then|and) push\b|\bpush (it )?again\b", line)


# ---- 隨機模擬 ----
NAMES = ["Old.gs", "old.js", "Help.gs", "Help.js", "頁面.html", "é頁.html", unicodedata.normalize("NFD", "é頁.html"), "lib/工具.gs", "lib/b.gs",
         "Lib/b.gs", "draft/New.gs", "draft/deep/x.html", "sub dir/c.gs", "sub dir/appsscript.json", "docs/readme.md", "m.ts", "Code.html", " lead.gs"]
TEXTS = ["// a\n", "// b\n", "// a", "// a\r\n", "\ufeff// a\n", "", " \n", "<p>x</p>\n"]
IGNORES = ["Old.gs", "draft/**", "lib/**", "sub dir/**"]


def soft(text: str) -> str:
    return text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").rstrip()


def truth(world: World) -> str:
    """標準答案：same、soft（只差換行與頭尾空白）、different。"""
    local, online = world.clasp.collect(world.root), world.clasp.online
    if any(len(files) > 1 for files in local.values()) or local.keys() != online.keys():
        return "different"
    answer = "same"
    for key, files in local.items():
        here, there = files[0][1].decode("utf-8"), online[key]
        if here == there or (key[1] == "JSON" and sorted(json.loads(here).items(), key=str) == sorted(json.loads(there).items(), key=str)):
            continue
        if soft(here) != soft(there):
            return "different"
        answer = "soft"
    return answer


def hidden(world: World) -> bool:
    """有沒有讀不到的程式檔或打不開的資料夾。"""
    return any(not os.access(p, os.R_OK | (os.X_OK if p.is_dir() else 0)) and (p.is_dir() or p.suffix in (".gs", ".js", ".html", ".ts"))
               for p in world.src.rglob("*"))


def random_step(world: World, rng: random.Random) -> str:
    clasp = world.clasp
    files = [p for p in world.src.rglob("*") if p.is_file() and p.name not in ("appsscript.json", "Code.gs")]
    step = rng.choice(["edit", "add", "add", "delete", "rename", "manifest", "ignore", "unignore", "lock", "lock folder", "extension",
                       "push", "push", "push", "push", "push", "online edit", "online add", "online delete", "online rename", "online type",
                       "online manifest", "online empty", "online spaces", "online spaces", "online spaces", "undo"])
    keys = [k for k in clasp.online if k[1] != "JSON"]
    if step == "edit":
        (rng.choice(files) if files and rng.random() < 0.7 else world.src / "Code.gs").write_bytes(rng.choice(TEXTS).encode("utf-8"))
    elif step == "add":
        name = rng.choice(NAMES)
        world.write(name, json.dumps(MANIFEST) if name.endswith(".json") else rng.choice(TEXTS))
    elif step == "delete" and files:
        rng.choice(files).unlink()
    elif step == "rename" and files:
        path = rng.choice(files)
        path.rename(path.with_name(rng.choice([path.name.swapcase()[:-len(path.suffix)] + path.suffix, path.stem + rng.choice([".gs", ".js", ".html"])])))
    elif step == "manifest":
        world.write("appsscript.json", json.dumps({**MANIFEST, "timeZone": rng.choice(["Asia/Taipei", "Asia/Tokyo"])}, indent=rng.choice([None, 2])))
    elif step == "ignore":
        (world.root / ".claspignore").write_text("\n".join(rng.sample(IGNORES, rng.randint(1, 2))), encoding="utf-8")
    elif step == "unignore":
        (world.root / ".claspignore").unlink(missing_ok=True)
    elif step == "lock" and files:
        rng.choice(files).chmod(rng.choice([0o000, 0o600]))
    elif step == "lock folder":
        folders = [p for p in world.src.rglob("*") if p.is_dir()]
        if folders:
            rng.choice(folders).chmod(rng.choice([0o000, 0o700]))
    elif step == "extension":
        world.configure(scriptExtensions=rng.choice([[".gs", ".js"], [".js", ".gs"], [".gs", ".js", ".ts"]]))
    elif step == "push" and all(len(v) == 1 for v in clasp.collect(world.root).values()):
        world.push()
    elif step == "online edit" and keys:
        clasp.online[rng.choice(keys)] = rng.choice(TEXTS)
    elif step == "online add":
        name = rng.choice(NAMES)
        kind = {".gs": "SERVER_JS", ".js": "SERVER_JS", ".html": "HTML"}.get(Path(name).suffix)
        if kind:
            clasp.online[(name[: -len(Path(name).suffix)], kind)] = rng.choice(TEXTS)
    elif step == "online delete" and keys:
        del clasp.online[rng.choice(keys)]
    elif step == "online rename" and keys:
        name, kind = rng.choice(keys)
        clasp.online[(name.swapcase() if rng.random() < 0.5 else name + "2", kind)] = clasp.online.pop((name, kind))
    elif step == "online type" and keys:
        name, kind = rng.choice(keys)
        clasp.online[(name, "HTML" if kind == "SERVER_JS" else "SERVER_JS")] = clasp.online.pop((name, kind))
    elif step == "online manifest" and ("appsscript", "JSON") in clasp.online:
        value = json.loads(clasp.online[("appsscript", "JSON")])
        if rng.random() < 0.3:
            value["exceptionLogging"] = "STACKDRIVER"
        clasp.online[("appsscript", "JSON")] = json.dumps(dict(sorted(value.items(), reverse=rng.random() < 0.5)), indent=rng.choice([None, 2]))
    elif step == "online empty" and keys:
        clasp.online[rng.choice(keys)] = ""
    elif step == "online spaces" and keys:
        key = rng.choice(keys)
        text = clasp.online[key]
        clasp.online[key] = rng.choice([text.replace("\n", "\r\n"), text + "\n", text.rstrip(), "\ufeff" + text])
    elif step == "undo" and clasp.online:  # 本機改成和線上一樣
        for (name, kind), text in clasp.online.items():
            world.write(name + {"SERVER_JS": ".gs", "HTML": ".html", "JSON": ".json"}[kind], text)
    return step


def unlock(world: World) -> None:
    for _ in range(5):  # 一層一層打開
        for path in [world.src, *world.src.rglob("*")]:
            path.chmod(0o700 if path.is_dir() else 0o600)


def simulate(seed: int, totals: Counter, make=ModelClasp) -> list[str]:
    rng = random.Random(seed)
    problems: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        world = World(Path(tmp).resolve(), make())
        history: list[str] = []

        def check(label: str) -> None:
            answer, locked = truth(world), hidden(world)
            code, text = world.compare()
            totals[f"{answer}{'＋讀不到' if locked else ''} → {code}"] += 1
            folds = Counter(online_compare.folded(n + SUFFIX[k]) for n, k in world.clasp.online)
            wrong = (
                (code == OK and (answer != "same" or locked))  # 放行錯誤
                or (code == CONFIRM and answer == "different")
                or (answer == "same" and not locked and code != OK and max(folds.values(), default=0) < 2)  # 誤擋
                or (answer != "different" and code not in (OK, CONFIRM) and max(folds.values(), default=0) < 2)
            )
            if wrong:
                problems.append(f"seed {seed}: 標準答案 {answer}（讀不到：{locked}）卻回 {code}；{label}；{history}；{text}")

        try:
            for _ in range(rng.randint(2, 12)):
                try:
                    history.append(random_step(world, rng))
                except OSError:  # 動到鎖住的檔，等於沒做
                    history.append("(鎖住)")
                check("隨機操作後")
            # 正常流程：不論前面多亂，修好權限、去掉重名、完整推送之後一定要放行。
            unlock(world)
            seen: set[str] = set()
            for (online_name, kind), files in sorted(world.clasp.collect(world.root).items()):
                for name, _ in files:  # 線上名稱重複或只差大小寫的，照提示改名
                    if online_compare.folded(online_name + kind) in seen:
                        path = world.src / name
                        path.unlink() if kind == "JSON" else path.rename(path.with_name(f"改名{len(seen)}{path.suffix}"))
                        totals["改名"] += 1
                    seen.add(online_compare.folded(online_name + kind))
            world.push()
            check("完整推送之後")
            totals["正常流程"] += 1
            if world.compare()[0] != OK:
                problems.append(f"seed {seed}: 完整推送後仍不能部署；{history}")
        finally:
            unlock(world)
    return problems


def run_many(first: int, runs: int, make=ModelClasp) -> tuple[Counter, list[str]]:
    totals: Counter = Counter()
    problems: list[str] = []
    for seed in range(first, first + runs):
        problems += simulate(seed, totals, make)
    totals["組數"] = runs
    return totals, problems


@unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "root can read everything")
class SimulationTests(unittest.TestCase):
    def test_only_identical_content_is_allowed(self):
        totals, problems = run_many(int(os.environ.get("CLASP_SIM_SEED", "1")), int(os.environ.get("CLASP_SIM_RUNS", "150")))
        self.assertEqual(problems[:3], [])
        for expected in ("same → 0", "soft → 3", "different → 2"):
            self.assertGreater(totals[expected], 5, totals)  # 每一種都真的測到


if __name__ == "__main__":
    result, found = run_many(int(os.environ.get("CLASP_SIM_SEED", "1")), int(os.environ.get("CLASP_SIM_RUNS", "150")))
    print(json.dumps(dict(sorted(result.items())), ensure_ascii=False))
    print(f"問題 {len(found)} 個")
    print("\n".join(found[:5]))
    sys.exit(bool(found))
AGENT_LAZYPACK_CLASP_SETUP_TESTS_TEST_CLASP_ONLINE_COMPARE_PY_26D12992FC

# clasp-setup/tests/test_clasp_output_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/tests/test_clasp_output_check.py")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/tests/test_clasp_output_check.py" <<'AGENT_LAZYPACK_CLASP_SETUP_TESTS_TEST_CLASP_OUTPUT_CHECK_PY_EF94F997B4'
"""clasp_output_check.py 測試：push 被跳過、驗證錯誤結束代碼 0、Web App 網址擷取、上傳清單風險、
「已是最新」不代表線上檔案一致（--expect-upload）、網址上的 authUser 參數、符號連結被跳過、
推送清單沒有程式檔、要人確認時的結束代碼 3、登入是否真的有效、推上去的檔和核准清單是否一致、
部署的 ID 與版本、讀不到的檔與雲端硬碟衝突副本。

執行：python3 -m unittest discover -s tests（在 clasp-setup 資料夾裡；只用標準函式庫）

樣本來源：file-status 與錯誤訊息是 2026-11-29 在暫存假專案實跑 clasp 印出的原文；
push、部署、登入狀態與 open-web-app 的輸出是 2026-12-28 用同一份 clasp 程式接離線假 API 跑出的原文。
"""
from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts" / "clasp_output_check.py"
sys.path.insert(0, str(SKILL / "scripts"))

import clasp_output_check as coc  # noqa: E402

NPM_NOTICE = "npm notice run npx\nnpm notice run 'clasp' push\n"


def run_split(check: str, text: str, *extra: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    old_stdin = sys.stdin
    sys.stdin = io.StringIO(text)
    try:
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = coc.main([check, *extra])
            except SystemExit as exc:  # 參數打錯時 argparse 直接結束
                code = exc.code
    finally:
        sys.stdin = old_stdin
    return code, out.getvalue(), err.getvalue()


def run(check: str, text: str, *extra: str) -> tuple[int, str]:
    code, out, err = run_split(check, text, *extra)
    return code, out + err


class PushTests(unittest.TestCase):
    def test_skipping_push_fails(self):
        code, text = run("push", NPM_NOTICE + "Skipping push.\n")
        self.assertEqual(code, coc.FAILED)
        self.assertIn("--force", text)

    def test_json_mode_silent_skip_fails(self):
        code, text = run("push", NPM_NOTICE)
        self.assertEqual(code, coc.FAILED)
        self.assertIn("skipped", text)

    def test_pushed_files_pass_and_are_listed(self):
        output = "Pushed 3 files at 10:00:00 AM.\n└─ appsscript.json\n└─ Code.gs\n└─ index.html\n"
        code, text = run("push", NPM_NOTICE + output)
        self.assertEqual(code, coc.OK)
        self.assertIn("pushed 3 file(s)", text)
        self.assertIn("index.html", text)

    def test_one_file(self):
        code, _ = run("push", "Pushed one file at 10:00:00.\n└─ Code.gs\n")
        self.assertEqual(code, coc.OK)

    def test_pushed_no_files_fails(self):
        code, _ = run("push", "Pushed no files at 10:00:00.\n")
        self.assertEqual(code, coc.FAILED)

    def test_up_to_date_passes(self):
        code, text = run("push", "Script is already up to date.\n")
        self.assertEqual(code, coc.OK)
        self.assertIn("up to date", text)
        # clasp 只比本機檔與線上同名檔；訊息不能說成「線上和本機一致」。
        self.assertIn("only online", text)
        self.assertNotIn("nothing differed from the remote project", text)

    def test_up_to_date_fails_when_upload_expected(self):
        # 修好 .claspignore 後線上還留著前端檔：本機剩下的檔都沒變，clasp 回「已是最新」什麼都沒傳。
        code, text = run("push", NPM_NOTICE + "Script is already up to date.\n", "--expect-upload")
        self.assertEqual(code, coc.FAILED)
        self.assertIn("comment", text)

    def test_empty_json_fails_when_upload_expected(self):
        self.assertEqual(run("push", "[]\n", "--expect-upload")[0], coc.FAILED)

    def test_real_push_passes_when_upload_expected(self):
        output = "Pushed 2 files at 10:00:00.\n└─ appsscript.json\n└─ Code.gs\n"
        self.assertEqual(run("push", output, "--expect-upload")[0], coc.OK)
        self.assertEqual(run("push", '["appsscript.json"]', "--expect-upload")[0], coc.OK)

    def test_skip_still_fails_when_upload_expected(self):
        self.assertEqual(run("push", "Skipping push.\n", "--expect-upload")[0], coc.FAILED)

    def test_expect_upload_rejected_for_other_checks(self):
        code, text = run("web-app-url", '{"url": "https://script.google.com/macros/s/AKfyX/exec"}', "--expect-upload")
        self.assertEqual(code, coc.UNKNOWN)
        self.assertIn("only to the push check", text)

    def test_credentials_error_fails(self):
        code, text = run("push", "No credentials found.\n")
        self.assertEqual(code, coc.FAILED)
        self.assertIn("login", text)

    def test_file_name_that_looks_like_error_still_passes(self):
        output = "Pushed 2 files at 10:00:00.\n└─ appsscript.json\n└─ admin_policy_enforced.gs\n"
        code, _ = run("push", output)
        self.assertEqual(code, coc.OK)

    def test_json_array_output(self):
        self.assertEqual(run("push", '[\n  "appsscript.json",\n  "Code.gs"\n]\n')[0], coc.OK)
        self.assertEqual(run("push", "[]\n")[0], coc.OK)

    def test_cut_off_output_is_not_success(self):
        code, text = run("push", "Pushed 5 files at 1:00.\n└─ appsscript.json\n└─ Code.gs\n")
        self.assertEqual(code, coc.UNKNOWN)
        self.assertIn("cut off", text)

    def test_json_next_to_an_error_is_not_success(self):
        self.assertEqual(run("push", "Error: x\n[]\n")[0], coc.UNKNOWN)
        self.assertEqual(run("push", 'Error: x\n["Code.gs"]\n')[0], coc.UNKNOWN)
        self.assertEqual(run("push", NPM_NOTICE + '["Code.gs"]\n')[0], coc.OK)

    def test_unrecognised_output_is_not_success(self):
        code, _ = run("push", "Something unexpected happened\n")
        self.assertEqual(code, coc.UNKNOWN)

    def test_symlink_warning_fails_even_when_files_were_pushed(self):
        # 訊息格式照 clasp 3 commands/push.js；跳過的檔沒上傳，整包取代後線上那份也沒了。
        output = (
            "Security Warning: Skipping symbolic link lib/Shared.gs. Symbolic links are not supported.\n"
            "Pushed 2 files at 10:00:00.\n└─ appsscript.json\n└─ Code.gs\n"
        )
        code, text = run("push", NPM_NOTICE + output)
        self.assertEqual(code, coc.FAILED)
        self.assertIn("lib/Shared.gs", text)
        self.assertIn("--allow-symlinks", text)


class ApprovedPushTests(unittest.TestCase):
    PUSHED = "Pushed 3 files at 4:13:34 AM.\n└─ appsscript.json\n└─ Code.gs\n└─ index.html\n"

    def approve(self, files, prefix=""):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "status.json"
        path.write_text(prefix + json.dumps({"filesToPush": files, "untrackedFiles": []}), encoding="utf-8")
        return str(path)

    def test_same_files_pass_in_any_order(self):
        path = self.approve(["index.html", "Code.gs", "appsscript.json"], prefix="npm notice run npx\n")
        code, text = run("push", self.PUSHED, "--approved", path)
        self.assertEqual(code, coc.OK)
        self.assertIn("matches the approved", text)

    def test_silently_dropped_file_fails(self):
        # 實跑：Lib.gs 讀不到時 clasp 什麼都不印，照樣整包取代，線上的 Lib 就不見了。
        path = self.approve(["appsscript.json", "Code.gs", "index.html", "Lib.gs"])
        code, text = run("push", self.PUSHED, "--approved", path)
        self.assertEqual(code, coc.FAILED)
        self.assertIn("Lib.gs", text)
        self.assertIn("online copies are gone", text)
        self.assertEqual(run("push", self.PUSHED)[0], coc.OK)

    def test_messages_start_with_the_permission(self):
        path = self.approve(["appsscript.json", "Code.gs", "index.html", "Lib.gs"])
        self.assertIn("Check their read permission first", run("push", self.PUSHED, "--approved", path)[1])

    def test_watch_output_is_not_accepted(self):
        output = self.PUSHED + "Waiting for changes...\nPushed one file at 4:14:00 AM.\n└─ Lib.gs\n"
        self.assertEqual(run("push", output)[0], coc.UNKNOWN)

    def test_unapproved_file_fails(self):
        code, text = run("push", self.PUSHED, "--approved", self.approve(["appsscript.json", "Code.gs"]))
        self.assertEqual(code, coc.FAILED)
        self.assertIn("uploaded without approval", text)

    def test_json_push_is_compared_too(self):
        path = self.approve(["appsscript.json", "Code.gs"])
        self.assertEqual(run("push", '["appsscript.json"]', "--approved", path)[0], coc.FAILED)

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "root can read everything")
    def test_up_to_date_checks_that_approved_files_are_readable(self):
        # 實跑（審查情境 late2）：核准後 Lib.gs 變成讀不到，clasp 略過它、回「已是最新」。
        path = self.approve(["appsscript.json", "Code.gs"])
        base = Path(path).parent
        args = ("--approved", path, "--project-dir", str(base))
        for name in ("appsscript.json", "Code.gs"):
            (base / name).write_text("{}", encoding="utf-8")
        for output in ("Script is already up to date.\n", "[]\n"):
            self.assertEqual(run("push", output, *args)[0], coc.OK)
        (base / "Code.gs").chmod(0)
        for output in ("Script is already up to date.\n", "[]\n"):
            code, text = run("push", output, *args)
            self.assertEqual(code, coc.FAILED)
            self.assertIn("Code.gs", text)
        (base / "Code.gs").chmod(0o600)

    def test_up_to_date_from_another_folder_is_not_success(self):
        path = self.approve(["src/appsscript.json", "src/Code.gs"])
        code, text = run("push", "Script is already up to date.\n", "--approved", path, "--project-dir", str(Path(path).parent))
        self.assertEqual(code, coc.UNKNOWN)
        self.assertIn("project folder", text)

    def test_skip_wins_over_the_approved_list(self):
        self.assertEqual(run("push", "Skipping push.\n", "--approved", self.approve(["Code.gs"]))[0], coc.FAILED)

    def test_names_with_leading_spaces_match(self):
        path = self.approve([" lead.gs", "trail .gs"])
        output = "Pushed 2 files at 1:00.\n└─  lead.gs\n└─ trail .gs\n"
        self.assertEqual(run("push", output, "--approved", path)[0], coc.OK)
        self.assertEqual(run("push", output.replace("\n", "\r\n"), "--approved", path)[0], coc.OK)

    def test_empty_option_is_an_error(self):
        # 變數沒設定時會變成空字串；不能當成「沒給這個選項」而略過比對。
        for option in ("--approved", "--input", "--project-dir"):
            code, text = run("push", self.PUSHED, option, "")
            self.assertEqual(code, coc.UNKNOWN, option)
            self.assertIn("is empty", text)
        self.assertEqual(run("deployment", "Deployed A @1\n", "--deployment-id", "")[0], coc.UNKNOWN)

    def test_unreadable_list_is_not_success(self):
        for path in ("/nonexistent/status.json", self.approve("not a list")):
            code, text = run("push", self.PUSHED, "--approved", path)
            self.assertEqual(code, coc.UNKNOWN)
            self.assertIn("compare the pushed files yourself", text)
        self.assertEqual(run("push", "Skipping push.\n", "--approved", "/nonexistent/status.json")[0], coc.FAILED)

    def test_only_for_push(self):
        self.assertEqual(run("auth", '{"loggedIn": false}', "--approved", "x")[0], coc.UNKNOWN)


class AuthTests(unittest.TestCase):
    ACCOUNT = "owner@example.com"
    CLIENT = "placeholder-client.apps.googleusercontent.com"

    def status(self, **fields):
        return run("auth", NPM_NOTICE + json.dumps({"loggedIn": True, "clientId": self.CLIENT, **fields}, indent=2))

    def test_own_client_passes_without_showing_the_account(self):
        code, text = self.status(email=self.ACCOUNT, clientType="user-provided")
        self.assertEqual(code, coc.OK)
        self.assertNotIn(self.ACCOUNT, text)
        self.assertNotIn(self.CLIENT, text)

    def test_built_in_client_needs_telling_the_user(self):
        code, text = self.status(email=self.ACCOUNT, clientType="google-provided")
        self.assertEqual(code, coc.CONFIRM)
        self.assertIn("2027-03-01", text)
        self.assertNotIn(self.ACCOUNT, text)

    def test_dead_login_still_says_logged_in(self):
        # 實跑：Google 回 invalid_grant 或 disabled_client 時，clasp 印 loggedIn: true、少了 email、結束代碼 0。
        code, text = self.status(clientType="user-provided")
        self.assertEqual(code, coc.FAILED)
        self.assertIn("Do not report it as logged in", text)

    def test_logged_out(self):
        self.assertEqual(run("auth", '{\n  "loggedIn": false\n}\n')[0], coc.FAILED)

    def test_older_release_without_client_type(self):
        self.assertEqual(self.status(email=self.ACCOUNT)[0], coc.OK)

    def test_other_output(self):
        self.assertEqual(run("auth", "You are logged in as an unknown user.\n")[0], coc.UNKNOWN)
        self.assertEqual(run("auth", "invalid_grant\n")[0], coc.FAILED)


class ClientNoticeTests(unittest.TestCase):
    # clasp 較新的版本會在 stderr 印這行（官方原始碼 src/commands/program.ts）。
    NOTICE = (
        "The default OAuth client for Clasp will be disabled on March 1st, 2027. Reauthorize clasp using your own "
        "project and Client ID. See https://github.com/google/clasp#bring-your-own-projectcredentials\n"
    )

    def test_notice_is_relayed_but_does_not_change_the_result(self):
        code, out, err = run_split("push", self.NOTICE + "Pushed one file at 10:00:00.\n└─ Code.gs\n")
        self.assertEqual(code, coc.OK)
        self.assertNotIn("2027", out)
        self.assertIn("2027-03-01", err)

    def test_notice_does_not_hide_a_silent_skip(self):
        # --json 又沒有 TTY 時，被跳過的 push 什麼都不印；公告不能讓它看起來像有輸出。
        code, text = run("push", self.NOTICE + "npm warn deprecated something\n")
        self.assertEqual(code, coc.FAILED)
        self.assertIn("skipped", text)

    def test_url_stays_clean(self):
        url = "https://script.google.com/macros/s/AKfyPLACEHOLDER/exec"
        code, out, _ = run_split("web-app-url", self.NOTICE + '{"url": "%s"}\n' % url)
        self.assertEqual((code, out.strip()), (coc.OK, url))


class DeploymentTests(unittest.TestCase):
    UPDATED = '{\n  "deploymentId": "DEP_1",\n  "versionNumber": 3,\n  "description": "v3"\n}\n'
    LIST = json.dumps([
        {"deploymentId": "HEAD_ID"},
        {"deploymentId": "DEP_1", "versionNumber": 3, "description": ""},
        {"deploymentId": "DEP_2", "versionNumber": 7, "description": "other"},
    ], indent=2)

    def test_new_deployment(self):
        self.assertEqual(run("deployment", self.UPDATED)[0], coc.OK)
        self.assertEqual(run("deployment", "Deployed DEP_1 @1\n")[0], coc.OK)

    def test_update_moves_forward(self):
        args = ("--deployment-id", "DEP_1", "--previous-version", "2")
        self.assertEqual(run("deployment", self.UPDATED, *args)[0], coc.OK)
        self.assertEqual(run("deployment", NPM_NOTICE + "Redeployed DEP_1 @3\n", *args)[0], coc.OK)

    def test_version_did_not_move(self):
        code, text = run("deployment", self.UPDATED, "--deployment-id", "DEP_1", "--previous-version", "3")
        self.assertEqual(code, coc.FAILED)
        self.assertIn("not live", text)

    def test_another_deployment_was_created(self):
        code, text = run("deployment", "Deployed DEP_9 @4\n", "--deployment-id", "DEP_1")
        self.assertEqual(code, coc.FAILED)
        self.assertIn("update-deployment", text)

    def test_api_refusal_with_exit_code_zero_is_not_success(self):
        # 實跑：API 回 400 時 clasp 只印訊息、結束代碼 0。
        code, text = run("deployment", "Script has reached the limit of 200 versions.\n", "--deployment-id", "DEP_1")
        self.assertEqual(code, coc.UNKNOWN)
        self.assertIn("nothing shows that it changed", text)

    def test_known_errors(self):
        for line in ("error: missing required argument 'deploymentId'\n", "No credentials found.\n", "invalid_grant\n"):
            self.assertEqual(run("deployment", line)[0], coc.FAILED, line)

    def test_current_version_from_a_list(self):
        for output in (self.LIST, "Found 3 deployments.\n- HEAD_ID @HEAD \n- DEP_1 @3 \n- DEP_2 @7 - other\n"):
            code, text = run("deployment", output, "--deployment-id", "DEP_1")
            self.assertEqual(code, coc.OK)
            self.assertIn("version 3", text)
            self.assertEqual(run("deployment", output, "--deployment-id", "HEAD_ID")[0], coc.FAILED)
            self.assertEqual(run("deployment", output, "--deployment-id", "GONE")[0], coc.FAILED)
            self.assertEqual(run("deployment", output)[0], coc.UNKNOWN)

    def test_success_names_the_deployment(self):
        self.assertIn("deployment DEP_1 serves version 3", run("deployment", self.UPDATED)[1])
        self.assertIn("deployment DEP_7 serves version 1", run("deployment", "Deployed DEP_7 @1\n")[1])

    def test_rollback_must_reach_the_exact_version(self):
        args = ("--deployment-id", "DEP_1", "--expect-version")
        self.assertEqual(run("deployment", self.UPDATED, *args, "3")[0], coc.OK)
        code, text = run("deployment", self.UPDATED, *args, "2")
        self.assertEqual(code, coc.FAILED)
        self.assertIn("not 2", text)

    def test_unclear_result_says_to_look_before_repeating(self):
        self.assertIn("run list-deployments before trying again", run("deployment", "Something odd\n")[1])

    def test_cut_off_list_is_not_success(self):
        for output in (self.LIST[:-40], self.LIST.replace("\n", "").replace("  ", "")[:-20]):
            self.assertEqual(run("deployment", output)[0], coc.UNKNOWN)
            self.assertEqual(run("deployment", output, "--deployment-id", "DEP_1")[0], coc.UNKNOWN)

    def test_version_as_text(self):
        self.assertEqual(run("deployment", '{"deploymentId": "A", "versionNumber": "3"}')[0], coc.OK)

    def test_options_are_rejected_elsewhere(self):
        self.assertEqual(run("push", "Pushed one file at 1.\n", "--deployment-id", "X")[0], coc.UNKNOWN)
        self.assertEqual(run("push", "Pushed one file at 1.\n", "--previous-version", "0")[0], coc.UNKNOWN)


class WebAppUrlTests(unittest.TestCase):
    URL = "https://script.google.com/macros/s/AKfyPLACEHOLDER/exec"

    def test_json_followed_by_plain_line(self):
        output = '{\n  "url": "%s"\n}\nOpen %s in your browser to continue.\n' % (self.URL, self.URL)
        code, text = run("web-app-url", NPM_NOTICE + output)
        self.assertEqual(code, coc.OK)
        self.assertEqual(text.strip(), self.URL)

    def test_workspace_domain_url(self):
        url = "https://script.google.com/a/macros/example.org/s/AKfyPLACEHOLDER/exec"
        code, _ = run("web-app-url", '{"url": "%s"}' % url)
        self.assertEqual(code, coc.OK)

    def test_missing_deployment_id_fails(self):
        # 2026-11-29 實跑：clasp 印出這行但結束代碼是 0。
        code, text = run("web-app-url", "Deployment ID is required.\n")
        self.assertEqual(code, coc.FAILED)
        self.assertIn("list-deployments", text)

    def test_no_entry_point_fails(self):
        code, text = run("web-app-url", "No web app entry point found.\n")
        self.assertEqual(code, coc.FAILED)
        self.assertIn("push was not skipped", text)

    def test_dev_url_rejected(self):
        code, _ = run("web-app-url", '{"url": "https://script.google.com/macros/s/AKfyX/dev"}')
        self.assertEqual(code, coc.FAILED)

    def test_other_host_rejected(self):
        code, _ = run("web-app-url", '{"url": "https://example.com/macros/s/AKfyX/exec"}')
        self.assertEqual(code, coc.FAILED)

    def test_no_json_is_unknown(self):
        code, _ = run("web-app-url", "Opening something in your browser.\n")
        self.assertEqual(code, coc.UNKNOWN)

    def test_auth_user_hint_is_removed(self):
        # CLASP_ENABLE_USER_HINTS=1 時 clasp 會把擁有者帳號加在網址上（原始碼 open-webapp.js）。
        output = '{"url": "%s?authUser=owner%%40example.com"}' % self.URL
        code, out, err = run_split("web-app-url", output)
        self.assertEqual(code, coc.OK)
        self.assertEqual(out.strip(), self.URL)
        self.assertNotIn("example.com", out)
        self.assertIn("authUser", err)

    def test_account_hint_is_not_printed_by_errors_either(self):
        for url in ("https://script.google.com/macros/s/A/dev?authUser=1234567890", "https://example.com/x?authuser=1234567890"):
            code, text = run("web-app-url", '{"url": "%s"}' % url)
            self.assertEqual(code, coc.FAILED)
            self.assertNotIn("1234567890", text)

    def test_other_query_parameters_are_kept(self):
        output = '{"url": "%s?authUser=a%%40example.com&x=1"}' % self.URL
        code, out, _ = run_split("web-app-url", output)
        self.assertEqual(code, coc.OK)
        self.assertEqual(out.strip(), self.URL + "?x=1")


class FileStatusTests(unittest.TestCase):
    def setUp(self):
        # file-status 會唯讀查看專案資料夾裡的符號連結；測試一律指到空的暫存資料夾。
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = self.tmp.name

    def status(self, text: str) -> tuple[int, str]:
        return run("file-status", text, "--project-dir", self.dir)

    # 以下三筆是 2026-11-29 在暫存假專案實跑 `clasp show-file-status --json` 的原文。
    ALLOWLIST = (
        '{"filesToPush":["appsscript.json","Code.gs","index.html"],'
        '"untrackedFiles":[".clasp.json",".claspignore",".env","build/","node_modules/","tests/"]}'
    )
    CUSTOM_IGNORE_WITHOUT_NODE_MODULES = (
        '{"filesToPush":["appsscript.json","Code.gs","index.html","tests/code.test.js",'
        '"node_modules/pkg/index.js"],"untrackedFiles":[".clasp.json",".claspignore",".env","build/"]}'
    )
    DEFAULT_RULES = (
        '{"filesToPush":["appsscript.json","Code.gs","index.html","build/app.js","tests/code.test.js"],'
        '"untrackedFiles":[".clasp.json",".env","node_modules/"]}'
    )

    def test_allowlist_passes(self):
        code, text = self.status(self.ALLOWLIST)
        self.assertEqual(code, coc.OK)
        self.assertNotIn("confirm with the user", text)

    def test_node_modules_blocks(self):
        code, text = self.status(self.CUSTOM_IGNORE_WITHOUT_NODE_MODULES)
        self.assertEqual(code, coc.FAILED)
        self.assertIn("node_modules/pkg/index.js", text)

    def test_local_build_and_tests_need_confirmation_exit_3(self):
        code, text = self.status(self.DEFAULT_RULES)
        self.assertEqual(code, coc.CONFIRM)
        self.assertIn("confirm with the user", text)
        self.assertIn("build/app.js", text)
        self.assertIn("tests/code.test.js", text)

    def test_github_folder_is_not_git(self):
        status = '{"filesToPush":["appsscript.json",".github/x.js"],"untrackedFiles":[]}'
        self.assertEqual(self.status(status)[0], coc.OK)

    def test_empty_push_set_fails(self):
        self.assertEqual(self.status('{"filesToPush":[],"untrackedFiles":[]}')[0], coc.FAILED)

    def test_missing_manifest_fails(self):
        code, text = self.status('{"filesToPush":["Code.gs"],"untrackedFiles":[]}')
        self.assertEqual(code, coc.FAILED)
        self.assertIn("appsscript.json", text)

    def test_manifest_only_push_set_fails(self):
        # 審查反例：.claspignore 寫錯，程式全跑到 untracked；push 會把線上程式清空。
        code, text = self.status('{"filesToPush":["appsscript.json"],"untrackedFiles":["Code.gs","lib/"]}')
        self.assertEqual(code, coc.FAILED)
        self.assertIn("no server script", text)

    def test_html_only_push_set_fails(self):
        code, _ = self.status('{"filesToPush":["appsscript.json","index.html"],"untrackedFiles":[]}')
        self.assertEqual(code, coc.FAILED)

    def test_untracked_code_files_need_confirmation(self):
        status = '{"filesToPush":["appsscript.json","Code.gs"],"untrackedFiles":["app.js","Old.gs",".env","frontend/"]}'
        code, text = self.status(status)
        self.assertEqual(code, coc.CONFIRM)
        self.assertIn("stay local", text)
        self.assertIn("app.js", text)
        self.assertIn("Old.gs", text)

    @unittest.skipUnless(hasattr(os, "symlink"), "needs symlink support")
    def test_symlinked_file_in_collapsed_folder_needs_confirmation(self):
        # 2026-11-30 實跑 clasp 3.4.1：lib/Shared.gs 是符號連結時，untrackedFiles 只列出 "lib/"。
        base = Path(self.dir)
        (base / "src").mkdir()
        (base / "src" / "Shared.gs").write_text("function shared(){}\n", encoding="utf-8")
        (base / "lib").mkdir()
        os.symlink(base / "src" / "Shared.gs", base / "lib" / "Shared.gs")
        status = (
            '{"filesToPush":["appsscript.json","Code.gs","index.html"],'
            '"untrackedFiles":[".clasp.json",".claspignore","frontend/","lib/","node_modules/"]}'
        )
        code, text = self.status(status)
        self.assertEqual(code, coc.CONFIRM)
        self.assertIn("lib/Shared.gs", text)
        self.assertIn("symbolic links", text)

    @unittest.skipUnless(hasattr(os, "symlink"), "needs symlink support")
    def test_symlinks_inside_node_modules_are_ignored(self):
        base = Path(self.dir)
        (base / "node_modules" / ".bin").mkdir(parents=True)
        (base / "node_modules" / "tool.js").write_text("x\n", encoding="utf-8")
        os.symlink(base / "node_modules" / "tool.js", base / "node_modules" / ".bin" / "tool.js")
        status = '{"filesToPush":["appsscript.json","Code.gs"],"untrackedFiles":["node_modules/"]}'
        self.assertEqual(self.status(status)[0], coc.OK)

    @unittest.skipUnless(hasattr(os, "symlink"), "needs symlink support")
    def test_symlinked_folder_needs_confirmation(self):
        base = Path(self.dir)
        (base / "real").mkdir()
        (base / "real" / "Lib.gs").write_text("x\n", encoding="utf-8")
        os.symlink(base / "real", base / "shared")
        status = '{"filesToPush":["appsscript.json","Code.gs"],"untrackedFiles":["shared/"]}'
        code, text = self.status(status)
        self.assertEqual(code, coc.CONFIRM)
        self.assertIn("shared", text)

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "root can read everything")
    def test_unreadable_files_need_confirmation(self):
        # 實跑：Lib.gs 權限 000 時 clasp 把它列進 untrackedFiles，沒有任何訊息。
        base = Path(self.dir)
        (base / "lib").mkdir()
        for path in (base / "Lib.gs", base / "lib" / "Deep.gs"):
            path.write_text("function lib(){}\n", encoding="utf-8")
            path.chmod(0)
            self.addCleanup(path.chmod, 0o600)
        status = '{"filesToPush":["appsscript.json","Code.gs"],"untrackedFiles":[".clasp.json","Lib.gs","lib/"]}'
        code, text = self.status(status)
        self.assertEqual(code, coc.CONFIRM)
        self.assertIn("cannot be read", text)
        self.assertIn("Lib.gs", text)
        self.assertIn("lib/Deep.gs", text)
        self.assertNotIn("stay local", text)

    def test_names_that_collide_after_a_pull(self):
        code, text = self.status('{"filesToPush":["appsscript.json","Old.gs","lib/old.js","old.js","Page.html","page.gs"],"untrackedFiles":[]}')
        self.assertEqual(code, coc.CONFIRM)
        self.assertIn("  Old.gs, old.js\n", text)
        self.assertNotIn("Page.html,", text)
        self.assertEqual(self.status('{"filesToPush":["appsscript.json","Old.gs","Old.html","lib/Old.gs"],"untrackedFiles":[]}')[0], coc.OK)

    def test_drive_conflict_copies_need_confirmation(self):
        status = '{"filesToPush":["appsscript.json","Code.gs","Code (1).gs","lib/index [Conflict].html"],"untrackedFiles":[]}'
        code, text = self.status(status)
        self.assertEqual(code, coc.CONFIRM)
        self.assertIn("Code (1).gs", text)
        self.assertIn("lib/index [Conflict].html", text)

    def test_ordinary_names_are_not_conflict_copies(self):
        status = '{"filesToPush":["appsscript.json","Code.gs","conflict.gs","Unit(1).gs","v2 (draft).html"],"untrackedFiles":[]}'
        self.assertEqual(self.status(status)[0], coc.OK)

    def test_config_that_cannot_be_understood_is_not_ignored(self):
        config = Path(self.dir) / ".clasp.json"
        for text in ("not json", "[]", '{"rootDir": 5}'):
            config.write_text(text, encoding="utf-8")
            code, output = self.status('{"filesToPush":["appsscript.json","Code.gs"],"untrackedFiles":[]}')
            self.assertEqual(code, coc.UNKNOWN, text)
            self.assertIn(".clasp.json", output)

    def write(self, *names: str) -> None:
        for name in names:
            path = Path(self.dir) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x\n", encoding="utf-8")

    def test_code_inside_ignored_folders_needs_confirmation(self):
        # 實跑（審查情境 collapsed、skipsub）：clasp 只列出 "lib/"，裡面的程式碼線上那份會被刪掉。
        self.write("lib/Utils.gs", "lib/deep/page.html", "lib/node_modules/x/a.js", "docs/readme.md", "types/gas.d.ts")
        status = '{"filesToPush":["appsscript.json","Code.gs"],"untrackedFiles":["docs/","lib/","types/","node_modules/"]}'
        code, text = self.status(status)
        self.assertEqual(code, coc.CONFIRM)
        self.assertIn("lib/ (2 code file(s))", text)
        self.assertIn("lib/deep/page.html", text)
        for other in ("node_modules", "docs", "types"):
            self.assertNotIn(other, text)

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "root can open everything")
    def test_folders_that_cannot_be_opened_need_confirmation(self):
        # 實跑：secret/ 權限 000 時，clasp 的 filesToPush 與 untrackedFiles 都沒有它，推完線上那份就不見了。
        base = Path(self.dir)
        (base / ".clasp.json").write_text('{"rootDir": "src"}', encoding="utf-8")
        self.write("src/secret/S.gs", "src/lib/deep/D.gs", "src/node_modules/x/a.js", "outside/x.gs")
        status = '{"filesToPush":["src/appsscript.json","src/Code.gs"],"untrackedFiles":[]}'
        self.assertEqual(self.status(status)[0], coc.OK)
        for mode in (0o000, 0o600, 0o300):  # 不能進入、不能列出都算
            for name in ("src/secret", "src/lib/deep", "src/node_modules", "outside"):
                (base / name).chmod(mode)
                self.addCleanup((base / name).chmod, 0o700)
            code, text = self.status(status)
            self.assertEqual(code, coc.CONFIRM, oct(mode))
            self.assertIn("src/secret/", text)
            self.assertIn("src/lib/deep/", text)
            self.assertNotIn("node_modules", text)
            self.assertNotIn("outside", text)
            for name in ("src/secret", "src/lib/deep", "src/node_modules", "outside"):
                (base / name).chmod(0o700)

    def test_long_folder_lists_are_shortened(self):
        self.write(*(f"out/f{n:03}.js" for n in range(30)))
        code, text = self.status('{"filesToPush":["appsscript.json","Code.gs"],"untrackedFiles":["out/"]}')
        self.assertEqual(code, coc.CONFIRM)
        self.assertIn("out/ (30 code file(s))", text)
        self.assertIn("and 10 more", text)

    def test_search_limit_is_reported(self):
        self.write(*(f"out/{n}.txt" for n in range(6)), "zlib/Utils.gs")
        old, coc.MAX_WALK_ENTRIES = coc.MAX_WALK_ENTRIES, 5
        self.addCleanup(setattr, coc, "MAX_WALK_ENTRIES", old)
        code, text = self.status('{"filesToPush":["appsscript.json","Code.gs"],"untrackedFiles":["out/","zlib/"]}')
        self.assertEqual(code, coc.CONFIRM)
        self.assertIn("not searched for code", text)
        self.assertIn("zlib/", text)

    def test_typescript_is_reported_unless_configured(self):
        self.write("Utils.ts", "Types.d.ts")
        status = '{"filesToPush":["appsscript.json","Code.js"],"untrackedFiles":["Types.d.ts","Utils.ts"]}'
        code, text = self.status(status)
        self.assertEqual(code, coc.CONFIRM)
        self.assertIn("Utils.ts", text)
        self.assertIn("does not compile TypeScript", text)
        self.assertNotIn("Types.d.ts", text)
        (Path(self.dir) / ".clasp.json").write_text('{"scriptExtensions": ["ts"]}', encoding="utf-8")
        self.assertEqual(self.status('{"filesToPush":["appsscript.json","Code.ts"],"untrackedFiles":[]}')[0], coc.OK)
        self.assertNotIn("does not compile", self.status(status.replace("Code.js", "Code.ts"))[1])

    def test_only_the_root_manifest_counts(self):
        # 實跑：clasp 把每一份 appsscript.json 都當成專案 manifest 送出去。
        for with_config in (False, True):
            if with_config:
                (Path(self.dir) / ".clasp.json").write_text('{"rootDir": "."}', encoding="utf-8")
            for files in ('["Code.gs","old/appsscript.json"]', '["appsscript.json","Code.gs","backup/appsscript.json"]'):
                code, text = self.status('{"filesToPush":%s,"untrackedFiles":[]}' % files)
                self.assertEqual(code, coc.FAILED, files)
                self.assertIn("second manifest", text)

    def test_root_dir_name_is_not_a_reason_to_confirm(self):
        self.assertEqual(self.status('{"filesToPush":["dist/Code.js","dist/appsscript.json"],"untrackedFiles":[]}')[0], coc.OK)
        (Path(self.dir) / ".clasp.json").write_text('{"rootDir": "dist"}', encoding="utf-8")
        self.assertEqual(self.status('{"filesToPush":["dist/Code.js","dist/appsscript.json"],"untrackedFiles":[]}')[0], coc.OK)
        code, text = self.status('{"filesToPush":["dist/Code.js","dist/tests/a.js","dist/appsscript.json"],"untrackedFiles":[]}')
        self.assertEqual(code, coc.CONFIRM)
        self.assertNotIn("belong on the server:\n  dist/Code.js", text)

    def test_paths_from_a_subfolder(self):
        base = Path(self.dir)
        (base / ".clasp.json").write_text('{"rootDir": ""}', encoding="utf-8")
        (base / "sub").mkdir()
        good = '{"filesToPush":["../appsscript.json","../Code.js","Other.js"],"untrackedFiles":[]}'
        self.assertEqual(run("file-status", good, "--project-dir", str(base / "sub"))[0], coc.OK)
        nested = '{"filesToPush":["../appsscript.json","../Code.js","appsscript.json"],"untrackedFiles":[]}'
        self.assertEqual(run("file-status", nested, "--project-dir", str(base / "sub"))[0], coc.FAILED)

    def test_more_names_that_need_confirmation(self):
        for name in ("lib (1)/Utils.gs", "Tests/a.gs", "code.test.gs", "Code.Spec.JS", "Code (conflicted copy 2026-12-28).gs"):
            code, text = self.status('{"filesToPush":["appsscript.json","Code.gs","%s"],"untrackedFiles":[]}' % name)
            self.assertEqual(code, coc.CONFIRM, name)
            self.assertIn(name, text)

    @unittest.skipUnless(hasattr(os, "symlink"), "needs symlink support")
    def test_links_that_were_pushed_are_not_reported(self):
        # 實跑（審查情境 allowsym）：.clasp.json 開了 allowSymlinks，連結資料夾本身仍列在 untrackedFiles。
        base = Path(self.dir)
        self.write("real/a.txt")
        os.symlink(base / "real", base / "linkdir")
        os.symlink(base / "real", base / "other")
        (base / ".clasp.json").write_text('{"allowSymlinks": true}', encoding="utf-8")
        status = '{"filesToPush":["appsscript.json","Code.gs","linkdir/a.gs"],"untrackedFiles":["linkdir"]}'
        self.assertEqual(self.status(status)[0], coc.OK)
        code, text = self.status(status.replace('["linkdir"]', '["linkdir","other"]'))
        self.assertEqual(code, coc.CONFIRM)
        self.assertIn("check .claspignore", text)
        self.assertNotIn("--allow-symlinks", text)

    def test_broken_lists_are_not_success(self):
        for status in ('{"filesToPush":null,"untrackedFiles":[]}', '{"filesToPush":["a.gs"],"untrackedFiles":5}',
                       '{"filesToPush":[1],"untrackedFiles":[]}', '{"filesToPush":["a.gs"]}'):
            self.assertEqual(self.status(status)[0], coc.UNKNOWN, status)

    def test_parent_project_is_named(self):
        base = Path(self.dir).resolve()
        (base / ".clasp.json").write_text("{}", encoding="utf-8")
        (base / "sub").mkdir()
        status = '{"filesToPush":["../appsscript.json","../Code.js"],"untrackedFiles":[]}'
        code, text = run("file-status", status, "--project-dir", str(base / "sub"))
        self.assertEqual(code, coc.OK)
        self.assertIn(str(base), text)
        here = '{"filesToPush":["appsscript.json","Code.js"],"untrackedFiles":[]}'
        self.assertNotIn("no .clasp.json here", run("file-status", here, "--project-dir", str(base))[1])

    def test_extension_note_only_when_pull_would_write_js(self):
        config = Path(self.dir) / ".clasp.json"
        cases = [
            ('{"scriptExtensions": [".js", ".gs"]}', "Code.gs", True),
            ('{}', "Code.gs", True),
            ('{"scriptExtensions": [".gs", ".js"]}', "Code.gs", False),
            ('{"fileExtension": "gs"}', "Code.gs", False),
            ('{"scriptExtensions": [".js", ".gs"]}', "Code.js", False),
            ('{// main\n scriptExtensions: [\'.js\', ".gs",],}', "Code.gs", True),
        ]
        for text, name, expected in cases:
            config.write_text(text, encoding="utf-8")
            code, output = self.status('{"filesToPush":["appsscript.json","%s"],"untrackedFiles":[]}' % name)
            self.assertEqual(code, coc.OK)
            self.assertEqual("scriptExtensions" in output, expected, (text, name))

    def test_same_name_conflict_fails(self):
        code, text = self.status("Conflicting files found\n")
        self.assertEqual(code, coc.FAILED)
        self.assertIn("scriptExtensions", text)

    def test_note_when_paths_are_not_on_disk(self):
        code, text = self.status(self.ALLOWLIST)
        self.assertEqual(code, coc.OK)
        self.assertIn("--project-dir", text)

    def test_project_error_fails(self):
        self.assertEqual(self.status("Project settings not found.\n")[0], coc.FAILED)

    def test_plain_text_is_unknown(self):
        self.assertEqual(self.status("Tracked files:\n└─ Code.gs\n")[0], coc.UNKNOWN)


class CliTests(unittest.TestCase):
    def test_exit_codes_through_a_real_pipe(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "push"],
            input="Skipping push.\n", capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, coc.FAILED)
        self.assertIn("--force", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_expect_upload_through_a_real_pipe(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "push", "--expect-upload"],
            input="Script is already up to date.\n", capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, coc.FAILED)
        self.assertEqual(result.stdout, "")

    def test_wrong_arguments_exit_1(self):
        # 2 代表「偵測到失敗」；參數打錯不能混進去。
        for args in (["push", "--aproved", "x"], ["nope"], ["deployment", "--previous-version", "v3"],
                     ["file-status", "--project-dir", "/nonexistent-folder"]):
            result = subprocess.run([sys.executable, str(SCRIPT), *args], input="", capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, coc.UNKNOWN, args)
            self.assertIn("error:", result.stderr)

    def test_input_that_is_not_utf8(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "out.txt"
            path.write_bytes("中文".encode("big5"))
            result = subprocess.run([sys.executable, str(SCRIPT), "push", "--input", str(path)], capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, coc.UNKNOWN)
            self.assertIn("not UTF-8", result.stderr)
            result = subprocess.run([sys.executable, str(SCRIPT), "push"], input="中文".encode("big5"), capture_output=True, check=False)
            self.assertEqual(result.returncode, coc.UNKNOWN)
            self.assertNotIn(b"Traceback", result.stderr)

    def test_input_file_and_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "out.txt"
            path.write_text('{"url": "https://script.google.com/macros/s/AKfyX/exec"}', encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(coc.main(["web-app-url", "--input", str(path)]), coc.OK)
            with redirect_stderr(io.StringIO()):
                self.assertEqual(coc.main(["web-app-url", "--input", str(Path(tmp) / "none.txt")]), coc.UNKNOWN)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CLASP_SETUP_TESTS_TEST_CLASP_OUTPUT_CHECK_PY_EF94F997B4

# clasp-setup/tests/test_web_app_lint.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/tests/test_web_app_lint.py")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/tests/test_web_app_lint.py" <<'AGENT_LAZYPACK_CLASP_SETUP_TESTS_TEST_WEB_APP_LINT_PY_65397E926E'
"""web_app_lint.py 測試：manifest、後端程式、頁面呼叫，以及 references/web-app-code.md 的範例本身。

執行：python3 -m unittest discover -s tests（在 clasp-setup 資料夾裡；只用標準函式庫）
有裝 Node 時，另外把文件裡的範例後端真的跑一次（用假的 LockService 與試算表，不連網）。
"""
from __future__ import annotations

import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))

import web_app_lint as lint  # noqa: E402

MANIFEST = {"runtimeVersion": "V8", "webapp": {"executeAs": "USER_DEPLOYING", "access": "MYSELF"}}
SERVER = "function doGet() { return HtmlService.createHtmlOutputFromFile('index'); }\n"


def doc_blocks() -> tuple[str, str]:
    text = (SKILL / "references" / "web-app-code.md").read_text(encoding="utf-8")
    server = re.search(r"`Code\.gs`:\n\n```javascript\n(.*?)```", text, re.S)
    page = re.search(r"`index\.html`:\n\n```html\n(.*?)```", text, re.S)
    assert server and page, "找不到 web-app-code.md 的範例區塊"
    return server[1], page[1]


class Project(unittest.TestCase):
    def project(self, files: dict[str, str], manifest: object = MANIFEST) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        if manifest is not None:
            files = {"appsscript.json": manifest if isinstance(manifest, str) else json.dumps(manifest), **files}
        for name, text in files.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text(text, encoding="utf-8")
        return root

    def run_lint(self, root: Path, *extra: str) -> tuple[int, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = lint.main(["--project-dir", str(root), *extra])
            except SystemExit as exc:  # 參數打錯時 argparse 直接結束
                code = exc.code
        text = out.getvalue()
        if code in (lint.OK, lint.FAILED, lint.CONFIRM):
            # 一定要說明只看了本機檔、看不到線上；其他測試不必重複比對這一行。
            self.assertTrue(text.endswith(lint.LOCAL_ONLY + "\n"), text)
        return code, text.replace(lint.LOCAL_ONLY + "\n", "") + err.getvalue()

    def warnings(self, server: str = SERVER, page: str = "") -> str:
        code, text = self.run_lint(self.project({"Code.gs": server, "index.html": page}))
        self.assertEqual(code, lint.OK, text)
        return text


class ManifestTests(Project):
    def check(self, manifest: object) -> tuple[int, str]:
        return self.run_lint(self.project({"Code.gs": SERVER}, manifest))

    def test_clean_project(self):
        self.assertEqual(self.check(MANIFEST), (lint.OK, "no problems found\n"))

    def test_missing_webapp_section_blocks(self):
        code, text = self.check({"runtimeVersion": "V8"})
        self.assertEqual(code, lint.FAILED)
        self.assertIn("/exec page down", text)

    def test_key_spelled_like_the_clasp_tip_blocks(self):
        code, text = self.check({"runtimeVersion": "V8", "webApp": MANIFEST["webapp"]})
        self.assertEqual(code, lint.FAILED)
        self.assertIn("lowercase", text)

    def test_invalid_values_block(self):
        code, text = self.check({"runtimeVersion": "V8", "webapp": {"executeAs": "ME", "access": "PUBLIC"}})
        self.assertEqual(code, lint.FAILED)
        self.assertIn("'ME'", text)
        self.assertIn("'PUBLIC'", text)

    def test_public_access_needs_confirmation(self):
        for access in ("ANYONE", "ANYONE_ANONYMOUS"):
            code, text = self.check({"runtimeVersion": "V8", "webapp": {"executeAs": "USER_DEPLOYING", "access": access}})
            self.assertEqual(code, lint.CONFIRM)
            self.assertIn("owner's permissions", text)
        self.assertEqual(self.check({"runtimeVersion": "V8", "webapp": {"executeAs": "USER_DEPLOYING", "access": "DOMAIN"}})[0], lint.OK)

    def test_runtime(self):
        self.assertEqual(self.check({**MANIFEST, "runtimeVersion": "DEPRECATED_ES5"})[0], lint.FAILED)
        code, text = self.check({"webapp": MANIFEST["webapp"]})
        self.assertEqual(code, lint.OK)
        self.assertIn('set "V8"', text)

    def test_broken_or_missing_manifest(self):
        self.assertEqual(self.check("{not json")[0], lint.FAILED)
        self.assertEqual(self.check("[]")[0], lint.FAILED)
        self.assertEqual(self.check(None)[0], lint.FAILED)


class ServerTests(Project):
    def test_no_entry_point_blocks(self):
        for server in ("function save() {}\n", "// function doGet() {}\n", "function outer() { function doGet() {} }\n"):
            code, text = self.run_lint(self.project({"Code.gs": server}))
            self.assertEqual(code, lint.FAILED, server)
            self.assertIn("no top-level doGet", text)

    def test_do_post_only_is_enough(self):
        self.assertIn("no problems", self.warnings("function doPost(e) { return ContentService.createTextOutput('ok'); }\n"))

    def test_strings_comments_and_regex_do_not_confuse_the_parser(self):
        server = (
            "const URL_ = 'https://example.com/{'; /* } */ const R = /[/{]}/;\n"
            "const T = `a ${1} {`;\n" + SERVER
        )
        self.assertIn("no problems", self.warnings(server))

    def test_quotes_and_braces_inside_regex_and_nested_templates(self):
        server = (
            "function clean_(v) { return /['\"{]/.test(v) ? v.replace(/\\/{2}/g, '') : v; }\n"
            "function label_(a) { return `x ${a ? `{${a}` : '}'} y`; }\n"
            "const half = 10 / 2; const other = half / 5;\n" + SERVER
        )
        self.assertEqual(sorted(lint.top_level_functions(server)), ["clean_", "doGet", "label_"])
        self.assertIn("no problems", self.warnings(server))

    def test_code_inside_template_literals(self):
        # 審查找到的誤判：${} 裡的正規表示式含引號、或有註解時，後面整份程式都被當成字串。
        helpers = [
            "function row(v){return `<td title=\"${v.replace(/\"/g,'&quot;')}\">${v}</td>`;}",
            "function csv(r){return r.map(c => `\"${String(c).replace(/\"/g, '\"\"')}\"`).join(',');}",
            "function msg(n){return `Dear ${n /* user's name */},`;}",
            "function j(o){return `${o.name.split('}')[0]} - ${/[{`]/.test(o.name) ? 'y' : 'n'}`;}",
            "function fill(t,d){return `<p>${t.replace(/{{(\\w+)}}/g, (_, k) => { return `${d[k]}`; })}</p>`;}",
        ]
        for helper in helpers:
            self.assertIn("doGet", lint.top_level_functions(helper + "\n" + SERVER), helper)
            self.assertIn("no problems", self.warnings(helper + "\n" + SERVER))

    def test_division_and_regex_are_told_apart(self):
        for line in (
            "function mid(a) { let i = 0; const half = i++ / 2; if (half) { i = 1 / 2; } return i; }",
            "function q(s) { if (s) /[\"'`{]/.test(s); while (s) /`/.test(s); return (s) / 2 + s / 4; }",
            "function r(o) { return o.return / 2 / 3; }",
            "var T = 'abc\\\r\ndef {';",
        ):
            self.assertIn("doGet", lint.top_level_functions(line + "\n" + SERVER), line)

    def test_function_expressions_are_not_global(self):
        for server in (
            "app.doGet = function doGet(e) { return 1; };\n", "run(function doGet() { return 1; });\n",
            "const o = { a: function doGet() { return 1; } };\n", "var f = cond ? function doGet() {} : null;\n",
        ):
            code, text = self.run_lint(self.project({"Code.gs": server}))
            self.assertEqual(code, lint.FAILED, server)
        for server in ("const a = 'x'\n" + SERVER, "a = 1 // =\n" + SERVER, "const re = /x/\n" + SERVER, "f()\nasync " + SERVER):
            self.assertIn("doGet", lint.top_level_functions(server), server)

    def test_assigned_entry_point_is_a_warning(self):
        for server in ("globalThis.doGet = () => 1;\n", "var doGet = Lib.doGet;\n"):
            self.assertIn("assigned to a variable", self.warnings(server))
        self.assertEqual(self.run_lint(self.project({"Code.gs": "if (x.doGet == 1) { log('doGet = 1'); }\n"}))[0], lint.FAILED)

    def test_scans_keep_positions(self):
        code = "a = 'x{'; // }\n/* {\n */ b = `${'}'}`; c = /[/}]/g; d = 1 / 2;\n"
        for text in lint.scan_js(code):
            self.assertEqual(len(text), len(code))
            self.assertEqual(text.count("\n"), code.count("\n"))
        self.assertNotIn("}", lint.scan_js(code)[1])

    def test_custom_script_extension(self):
        root = self.project({".clasp.json": '{"scriptExtensions": ["ts"]}', "Code.ts": SERVER})
        self.assertIn("no problems", self.run_lint(root)[1])

    def test_write_without_lock(self):
        write = SERVER + "function save(d) { sheet.appendRow([String(d).replace(/^=/, '')]); }\n"
        self.assertIn("without LockService", self.warnings(write))
        locked = write.replace("sheet.append", "LockService.getScriptLock().waitLock(1000); sheet.append")
        self.assertNotIn("LockService", self.warnings(locked))
        self.assertIn("without LockService", self.warnings(write + "// LockService\n"))

    def test_document_lock_and_ignored_try_lock(self):
        text = self.warnings(SERVER + "function a() { LockService.getDocumentLock().waitLock(1); }\n")
        self.assertIn("returns null", text)
        text = self.warnings(SERVER + "function a() {\n  const l = LockService.getScriptLock();\n  l.tryLock(5000);\n}\n")
        self.assertIn("tryLock() result is ignored", text)
        text = self.warnings(SERVER + "function a() {\n  const l = LockService.getScriptLock();\n  if (!l.tryLock(5000)) throw new Error('busy');\n}\n")
        self.assertNotIn("tryLock", text)

    def test_formula_input(self):
        self.assertIn('starting with "="', self.warnings(SERVER + "function s(d) { LockService; r.setValue(d); }\n"))

    def test_duplicate_functions_across_files(self):
        root = self.project({"Code.gs": SERVER, "Code (1).gs": SERVER})
        self.assertIn("doGet is defined in", self.run_lint(root)[1])

    def test_modules(self):
        self.assertIn("import/export", self.warnings("import { a } from './a';\n" + SERVER))
        self.assertNotIn("import/export", self.warnings(SERVER + "function s() { return `\nimport x from y\n`; }\n"))


class PageTests(Project):
    READ = SERVER + "function rows() { return sheet.getDataRange().getValues(); }\nfunction save(x) { return 1; }\nfunction hide_() {}\n"

    @staticmethod
    def script(code: str) -> str:
        return f"<html><body><script>{code}</script></body></html>"

    def test_missing_failure_handler(self):
        text = self.warnings(self.READ, self.script("google.script.run.withSuccessHandler((r) => show(r)).save({a: ')'});"))
        self.assertIn("save called without withFailureHandler", text)

    def test_handled_call_is_clean(self):
        page = self.script("google.script.run\n  .withSuccessHandler(ok)\n  .withFailureHandler((e) => { alert(e.message); })\n  .save({a: 1});")
        self.assertIn("no problems", self.warnings(self.READ, page))

    def test_promise_wrapper_is_not_reported(self):
        page = self.script("const call = (fn, ...a) => new Promise((ok, no) => google.script.run.withSuccessHandler(ok).withFailureHandler(no)[fn](...a));")
        self.assertIn("no problems", self.warnings(self.READ, page))

    def test_chinese_function_names(self):
        server = SERVER + "function 送出表單(資料) { return 1; }\nfunction $a() {}\n"
        self.assertIn("送出表單 called without withFailureHandler", self.warnings(server, self.script("google.script.run.送出表單({a: 1});")))
        self.assertIn("no problems", self.warnings(server, self.script("google.script.run.withFailureHandler(f).送出表單(1); google.script.run.withFailureHandler(f).$a();")))

    def test_call_after_a_template_with_quotes(self):
        page = self.script("const t = `<i title=\"${v.replace(/\"/g, '&quot;')}\">`;\ngoogle.script.run.save(1);")
        self.assertIn("save called without", self.warnings(self.READ, page))

    def test_stored_runner_is_followed_one_level(self):
        for code in (
            "const server = google.script.run;\nserver.withSuccessHandler(ok).save(1);",
            "let api = google.script.run.withSuccessHandler(ok); function go() { api.save(1); }",
            "var r;\nr = google.script.run;\nr\n  .save({a: 1});",
        ):
            text = self.warnings(self.READ, self.script(code))
            self.assertIn("save called without withFailureHandler", text, code)
            self.assertNotIn("handed on", text, code)
        for code in (
            "const server = google.script.run.withFailureHandler(f);\nserver.save(1); server.withSuccessHandler(ok).save(2);",
            "const server = google.script.run;\nserver.withFailureHandler(f).save(1);",
        ):
            self.assertIn("no problems", self.warnings(self.READ, self.script(code)), code)
        code = "const s = google.script.run.withFailureHandler(f); s.rows(); s.nope(); s.save(new Date());"
        text = self.warnings(self.READ, self.script(code))
        for words in ("rows reads cells", "nope is not a top-level", "Date object is passed"):
            self.assertIn(words, text)

    def test_runner_that_cannot_be_followed_is_a_warning(self):
        for code in (
            "wrap(google.script.run);", "const api = { run: google.script.run };", "google.script.run[name](1);",
            "const s = google.script.run; wrap(s);", "const s = google.script.run; s[name](1);",
            "const { run } = google.script; run.save(1);", "const g = google.script; g.run.save(1);",
        ):
            self.assertIn("handed on or called by a computed name", self.warnings(self.READ, self.script(code)), code)
        for code in (
            "wrap(google.script.run.withFailureHandler(f));", "if (google.script.run) { start(); }",
            "if (window.google && google.script && google.script.run) { start(); }", "const live = google.script.run ? 1 : 0;",
            "google.script.host.close();", "google.script.history.push(null); google.script.url.getLocation(f);",
        ):
            self.assertIn("no problems", self.warnings(self.READ, self.script(code)), code)

    def test_inline_handler_attribute(self):
        self.assertIn("save called without", self.warnings(self.READ, '<button onclick="google.script.run.save(1)">x</button>'))

    def test_commented_calls_are_ignored(self):
        page = "<!-- google.script.run.save() -->" + self.script("// google.script.run.save()\n/* google.script.run.save() */")
        self.assertIn("no problems", self.warnings(self.READ, page))

    def test_date_cells_returned(self):
        call = self.script("google.script.run.withFailureHandler(f).rows();")
        self.assertIn("Date objects", self.warnings(self.READ, call))
        self.assertNotIn("Date objects", self.warnings(self.READ.replace("getValues", "getDisplayValues"), call))
        self.assertNotIn("Date objects", self.warnings(self.READ))

    def test_date_argument(self):
        self.assertIn("Date object is passed", self.warnings(self.READ, self.script("google.script.run.withFailureHandler(f).save(new Date());")))
        self.assertNotIn("Date object", self.warnings(self.READ, self.script("google.script.run.withFailureHandler(f).save(new Date().toISOString());")))

    def test_private_and_unknown_functions(self):
        text = self.warnings(self.READ, self.script("google.script.run.withFailureHandler(f).hide_(); google.script.run.withFailureHandler(f).nope();"))
        self.assertIn("hide_ ends with an underscore", text)
        self.assertIn("nope is not a top-level server function", text)

    def test_fetching_exec(self):
        self.assertIn("/exec", self.warnings(self.READ, self.script("fetch('https://script.google.com/macros/s/X/exec', {method: 'POST'});")))
        self.assertIn("no problems", self.warnings(self.READ, self.script("fetch('https://api.example.com/data');")))

    def test_form_default_submit(self):
        call = "google.script.run.withFailureHandler(f).save(1);"
        self.assertIn("default submit", self.warnings(self.READ, "<form></form>" + self.script(call)))
        self.assertNotIn("default submit", self.warnings(self.READ, "<form></form>" + self.script("e.preventDefault();" + call)))


class FileSelectionTests(Project):
    def test_root_dir_and_status_list(self):
        root = self.project({
            ".clasp.json": '{"scriptId": "FAKE", "rootDir": "src"}',
            "src/appsscript.json": json.dumps(MANIFEST), "src/Code.js": SERVER,
            "src/draft.gs": "function a() { s.appendRow([1]); }\n", "outside.gs": "function doGet() {}\n",
        }, manifest=None)
        self.assertIn("without LockService", self.run_lint(root)[1])
        status = root / "status.json"
        status.write_text('npm notice x\n{"filesToPush":["src/appsscript.json","src/Code.js"],"untrackedFiles":["src/draft.gs"]}', encoding="utf-8")
        self.assertEqual(self.run_lint(root, "--status", str(status)), (lint.OK, "no problems found\n"))

    def test_bad_input_is_not_success(self):
        root = self.project({"Code.gs": SERVER, "bad.json": "{}", "null.json": '{"filesToPush": null}', "cut.json": '{"filesToPush": ["Co'})
        for name in ("bad.json", "none.json", "null.json", "cut.json"):
            self.assertEqual(self.run_lint(root, "--status", str(root / name))[0], lint.UNKNOWN, name)

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "root can read everything")
    def test_unreadable_file_points_to_its_permission(self):
        root = self.project({"Code.gs": SERVER, "Lib.gs": "function a_() {}\n"})
        (root / "Lib.gs").chmod(0)
        self.addCleanup((root / "Lib.gs").chmod, 0o600)
        code, text = self.run_lint(root)
        self.assertEqual(code, lint.UNKNOWN)
        self.assertIn("Lib.gs: check its permission first", text)

    def test_wrong_arguments_exit_1(self):
        root = self.project({"Code.gs": SERVER})
        for extra in (["--status", ""], ["--stats", "x"], ["--project-dir", ""], ["--project-dir", str(root / "missing")]):
            self.assertEqual(self.run_lint(root, *extra)[0], lint.UNKNOWN, extra)

    def test_config_is_read_the_way_clasp_reads_it(self):
        files = {"src/appsscript.json": json.dumps(MANIFEST), "src/Code.gs": SERVER}
        for config in ('{\n  // main project\n  "scriptId": "FAKE",\n  "rootDir": "src",\n}\n', "\ufeff{'rootDir': 'src'}", "{rootDir: './src/' /* x */}"):
            root = self.project({**files, ".clasp.json": config}, manifest=None)
            self.assertEqual(self.run_lint(root), (lint.OK, "no problems found\n"), config)

    def test_config_that_cannot_be_understood(self):
        code, text = self.run_lint(self.project({"Code.gs": SERVER, ".clasp.json": "{rootDir: src}"}))
        self.assertEqual(code, lint.UNKNOWN)
        self.assertIn(".clasp.json", text)

    def test_other_encoding_names_the_file(self):
        root = self.project({"Code.gs": SERVER})
        (root / "舊檔.gs").write_bytes("// 中文\n".encode("big5"))
        code, text = self.run_lint(root)
        self.assertEqual(code, lint.UNKNOWN)
        self.assertIn("舊檔.gs is not UTF-8", text)

    def test_node_modules_are_skipped(self):
        root = self.project({"Code.gs": SERVER, "node_modules/x/index.js": "function doGet() {}\n"})
        self.assertIn("no problems", self.run_lint(root)[1])


class CommandBlockTests(unittest.TestCase):
    """Agent 每次呼叫常是新的 shell：每個指令區塊都要自己設好路徑，寫入雲端前先確認腳本存在。"""

    def blocks(self):
        for path in (SKILL / "SKILL.md", *sorted((SKILL / "references").glob("*.md"))):
            for block in re.findall(r"```bash\n(.*?)```", path.read_text(encoding="utf-8"), re.S):
                yield path.name, block

    def test_every_block_sets_the_paths_it_uses(self):
        used = 0
        for name, block in self.blocks():
            for variable, script in (("CHECK", "clasp_output_check.py"), ("LINT", "web_app_lint.py"), ("COMPARE", "clasp_online_compare.py")):
                if f'"${variable}"' in block:
                    used += 1
                    self.assertTrue(block.startswith(f'{variable}="{{{{SYNC_ROOT}}}}/skills/clasp-setup/scripts/{script}"\n'), (name, block))
        self.assertGreater(used, 8)

    def test_cloud_writes_check_the_script_first(self):
        for name, block in self.blocks():
            write = re.search(r"@latest (--json )?(push|create-deployment|update-deployment)\b", block)
            if '"$CHECK"' in block and write:
                self.assertIn('test -f "$CHECK" || { echo "checker not found: $CHECK" >&2; false; }', block.split("npx")[0], (name, block))
                self.assertEqual('test -s "$STATUS" ||' in block.split("npx")[0], write[2] == "push", (name, block))
                self.assertEqual(block.count("npx"), 1, (name, block))

    @unittest.skipUnless(shutil.which("bash"), "needs bash")
    def test_missing_approved_list_stops_before_the_push(self):
        # 核准清單不存在或是空的時，推送之後才發現就太晚了：線上已經被取代。
        pushes = [b for _, b in self.blocks() if 'test -s "$STATUS"' in b]
        self.assertEqual(len(pushes), 2)
        for shell in filter(shutil.which, ("bash", "zsh")):
            for block in pushes:
                for content, runs in ((None, False), ("", False), ("{}", True)):
                    with tempfile.TemporaryDirectory() as tmp:
                        if content is not None:
                            (Path(tmp) / "clasp-status.json").write_text(content, encoding="utf-8")
                        script = f"npx() {{ touch '{tmp}/ran'; }}\n" + block.replace("{{SYNC_ROOT}}", str(SKILL.parents[1])).replace("<temp>", tmp)
                        done = subprocess.run([shell, "-c", script], capture_output=True, text=True, stdin=subprocess.DEVNULL, check=False)
                        self.assertNotEqual(done.returncode, 0)
                        self.assertEqual((Path(tmp) / "ran").exists(), runs, (shell, content, done.stderr))
                        self.assertEqual("file status not found, save it first" in done.stderr, not runs, (shell, done.stderr))

    @unittest.skipUnless(shutil.which("bash"), "needs bash")
    def test_missing_checker_stops_before_clasp_runs(self):
        writes = [b for _, b in self.blocks() if 'test -f "$CHECK"' in b]
        self.assertGreaterEqual(len(writes), 4)
        for shell in filter(shutil.which, ("bash", "zsh")):
            for block in writes:
                with tempfile.TemporaryDirectory() as tmp:
                    (Path(tmp) / "clasp-status.json").write_text("{}", encoding="utf-8")
                    for root, runs in (("/nonexistent", False), (str(SKILL.parents[1]), True)):
                        script = f"npx() {{ touch '{tmp}/ran'; }}\n" + block.replace("{{SYNC_ROOT}}", root).replace("<temp>", tmp)
                        for name in ("<current>", "<old>", "<new>"):
                            script = script.replace(name, "1")
                        done = subprocess.run([shell, "-c", script], capture_output=True, text=True, stdin=subprocess.DEVNULL, check=False)
                        self.assertNotEqual(done.returncode, 0)  # 假的 npx 沒有輸出，檢查一定不會通過
                        self.assertEqual((Path(tmp) / "ran").exists(), runs, (shell, block, done.stderr))
                        self.assertEqual("checker not found: /nonexistent" in done.stderr, not runs, (shell, done.stderr))

    def test_no_tilde_or_home_placeholder_inside_quotes(self):
        # {{CODEX_HOME}} 是 ~/.codex；放進雙引號後 ~ 不會展開，檔案會落在目前資料夾。
        for name, block in self.blocks():
            self.assertIsNone(re.search(r'"(~|\{\{(CODEX|CLAUDE|GEMINI)_|\{\{HOME)', block), (name, block))


class DocumentedStarterTests(Project):
    def test_starter_passes_its_own_lint(self):
        server, page = doc_blocks()
        self.assertEqual(self.warnings(server, page), "no problems found\n")

    @unittest.skipUnless(shutil.which("node"), "needs Node.js")
    def test_starter_server_code_runs(self):
        server, _ = doc_blocks()
        harness = """
const log = []; const rows = [['no', 'time', 'code', 'note']]; let held = false;
const LockService = { getScriptLock: () => ({
  waitLock: () => { if (held) throw new Error('busy'); held = true; log.push('lock'); },
  releaseLock: () => { held = false; log.push('release'); } }) };
const sheet = { getLastRow: () => rows.length, appendRow: (r) => { if (r[2] === 'boom') throw new Error('sheet'); log.push('write'); rows.push(r); } };
const SpreadsheetApp = { getActive: () => ({ getSheetByName: () => sheet }), flush: () => log.push('flush') };
""" + server + """
const result = [saveEntry({ code: 'A1', note: '=IMPORTXML("x")' }), saveEntry({ code: ' B2 ' })];
const failures = [null, {}, { code: 'boom' }, { code: 'A', note: 'x'.repeat(501) }].map((e) => { try { saveEntry(e); return 'saved'; } catch (err) { return 'error'; } });
console.log(JSON.stringify({ result, failures, held, log, cells: rows.slice(1).map((r) => [r[0], r[2], r[3]]) }));
"""
        done = subprocess.run(["node", "-e", harness], capture_output=True, text=True, stdin=subprocess.DEVNULL, check=False)
        self.assertEqual(done.returncode, 0, done.stderr)
        value = json.loads(done.stdout)
        self.assertEqual(value["result"], [{"number": 1}, {"number": 2}])
        self.assertEqual(value["cells"], [[1, "A1", "'=IMPORTXML(\"x\")"], [2, "B2", ""]])
        self.assertEqual(value["failures"], ["error"] * 4)
        self.assertFalse(value["held"])
        self.assertEqual(value["log"][:4], ["lock", "write", "flush", "release"])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CLASP_SETUP_TESTS_TEST_WEB_APP_LINT_PY_65397E926E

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
  printf '%s\n' "clasp-setup：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "clasp-setup：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "clasp-setup：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "clasp-setup：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/clasp-setup/SKILL.md" && echo "clasp-setup installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
