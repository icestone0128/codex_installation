# 28-Netlify Deploy Skill 安裝

> 版本：2026-12-01
> 定位：Netlify MCP／CLI 、靜態前端部署，以及「已驗證 Apps Script Web App 後端」與 Netlify 前端的交接邊界。

## 2026-08-12 邊界調整

- `netlify-deploy` 只負責 Netlify 的安裝、登入、site 連結、preview／production 部署與驗證。
- Apps Script 的 OAuth、clone／pull、manifest、`.claspignore`、push、deployment 與 Web App URL 取得，改由 [[41-Clasp-Apps-Script-Skill-安裝]] 的 `clasp-setup` 負責。
- 兩者交接只傳遞「clasp API 返回的 Web App URL＋HTTP contract」；不傳遞 `.clasprc.json`、script ID、OAuth 狀態或未驗證 URL。
- 2026-06 的 Clasp + Netlify 實作紀錄保留在 package 的 provenance reference，不再是 Item 28 的執行主線。

## 來源與轉換

- 最初參考：[mathruffian-dot/clasp-netlify-mcp-guide](https://github.com/mathruffian-dot/clasp-netlify-mcp-guide)
- CLI 路線另參考：[mathruffian-dot/netlify-deploy](https://github.com/mathruffian-dot/netlify-deploy)（MIT，只取想法、自己改寫；上游說「`netlify deploy` 會問要用哪個站」，在 Agent 的非互動 shell 裡不成立，見安全邊界）
- Netlify 現行路線：官方 `@netlify/mcp` 與 Netlify CLI。
- 三 Agent 共用目標、安全邊界與驗收；Codex、Claude、AntiGravity 只在各自原生 MCP 設定面有 adapter 差異。

## 前置條件

- Node.js 版本依 Netlify 官方文件的需求（`@netlify/mcp` 套件本身沒有宣告 `engines`，`npm view` 查不到）；不用舊文件的固定版本代替。
- Netlify 帳號。
- 如要用 MCP，要用當前 Agent 支援的原生設定面加入 `npx -y @netlify/mcp`，改完後開新對話或重啟對應 App。
- 如要串接 GAS，先完成 Item 41，並確認 Web App URL 與 HTTP contract。

## 安裝

本 Item 文末已內嵌完整 `netlify-deploy` package。先完成 Item 16 的 `{{SYNC_ROOT}}` 與三 Agent 原生入口，再執行文末安裝區塊。

Netlify MCP 執行入口：

```bash
npx -y @netlify/mcp
```

Netlify CLI 可選安裝：

```bash
npm install -g --allow-scripts=netlify-cli,esbuild,sharp netlify-cli
netlify login
netlify status
```

`netlify login` 要在使用者自己的終端機跑；Agent 要登入時改用 `netlify login --request "<用途>"`，把印出的網址交給使用者授權，再跑 `netlify login --check <ticket-id>`。

npm 12 起預設擋下相依套件的安裝腳本，要用 `--allow-scripts` 明列允許的套件；舊版 npm 會忽略這個參數並顯示 unknown config 警告，不影響安裝。npm 對 Node.js 的最低需求是 22 系列 22.22.2 以上，或 24.15.0 以上／26 以上。

`login`、site 建立、link、環境變數與部署都會改變外部狀態；要先確認 team、site、output folder 與 preview／production。

## Apps Script 後端交接

1. 只接受 Item 41 返回的 Web App URL，不從 `.clasp.json` 組合 URL。
2. 確認端點的公開性、執行身分、action／fields、錯誤格式、quota 與測試資料清理方式。
3. Apps Script 主機頁面可使用 `google.script.run`；Netlify 外部頁面不可使用，必須依 CORS、redirect、認證與資料敏感度選擇 `fetch`、只限公開低風險 GET 的 JSONP，或 server-side proxy。
4. 前端無法保存 secret；不把 token、OAuth 狀態、個資或特權 mutation 放進 query string、JSONP、source 或 build output。
5. 先做 local preview 與一次低風險端到端驗證，再依授權部署 Netlify preview 或 production。

## 唯讀驗證

```bash
npm view @netlify/mcp version --json
test -f "{{SYNC_ROOT}}/skills/netlify-deploy/SKILL.md"
test -f "{{SYNC_ROOT}}/skills/netlify-deploy/references/clasp-netlify-pattern.md"
cd "{{SYNC_ROOT}}/skills/netlify-deploy" && python3 -m unittest discover -s tests
python3 "{{SYNC_ROOT}}/skills/netlify-deploy/scripts/check_deploy_folder.py" --help
```

npm 12 起 `npm view --json` 一律輸出陣列，`version` 要從第一個元素讀。`@netlify/mcp` 沒有說明功能：`npx -y @netlify/mcp --help` 只會啟動 stdio 伺服器、什麼都不印，不能拿來驗證。

實際登入、建立 site 或部署不是安裝驗收的必要條件。

## 安全邊界

- 不把 Netlify PAT、`.env`、`.netlify/`、Google OAuth 或 `.clasprc.json` 寫入 LazyPack、Obsidian、repo 或對話摘要。
- production 部署一律逐次確認。
- MCP 的 `deploy-site` 沒有預覽選項，每次都直接上線；它會把指定資料夾連點檔一起上傳（只排除最上層的 `.env`；`.env.local`、子資料夾裡的 `.env`、`.clasp.json` 都會進去），所以只傳建置好的前端輸出資料夾，不傳 repo 根目錄。要先看預覽就改用 CLI 的 `netlify deploy`（不加 `--prod`）。
- 在 Agent 的 shell 裡（沒有 TTY）一律帶 `--site <site-id>`，或先 `netlify link --id <site-id>`，不跑裸的 `netlify deploy`：沒連結的資料夾會被 CLI 自動建一個隨機名稱的新站並部署上去，加了 `--prod` 就直接上正式站。要建新站時，先跟使用者確認名稱與 team，再用 `--site-name <名稱> --team <team-slug>`；名稱被佔用時 CLI 會自動加後綴，要把實際建好的名稱與 site ID 回報給使用者。
- 不用 `--allow-anonymous`，除非使用者明確要求。沒登入時 CLI 的錯誤訊息會建議這個參數，但它會把資料夾發布成帳號以外的公開站，60 分鐘內要認領（出處：匿名部署後 CLI 自己印的警告，netlify-cli 27.20.1 原始碼 `dist/commands/deploy/deploy.js`；`--help` 沒寫時限）。
- 每次部署前（MCP 或 CLI）先跑 `python3 "{{SYNC_ROOT}}/skills/netlify-deploy/scripts/check_deploy_folder.py" <資料夾> --route mcp|cli`，要印 `RESULT ok`，或剩下的每一行都經使用者接受。它會檢查最上層有沒有 `index.html`、會上傳的檔裡有沒有機密或後端程式、連結有沒有壞掉或大小寫不符，以及資料夾是不是原始碼根目錄。
- 點數制的 Free 方案每月 300 點，一次正式部署扣 15 點，用完後帳號下所有專案都會暫停；反覆修改用草稿部署，最後才做一次正式部署（數字以官方價目頁為準，見技能〈Plan credits〉）。
- GAS 專案目標、push 清單、deployment 與 OAuth 異常回到 Item 41 處理，不在 Item 28 重複實作。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`netlify-deploy`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- netlify-deploy ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "netlify-deploy：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "netlify-deploy：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/netlify-deploy"
lazypack_backup=""
lazypack_shipped='SKILL.md
references/clasp-netlify-pattern.md
references/source-adaptation.md
references/source-original-readme.md
scripts/check_deploy_folder.py
tests/test_check_deploy_folder.py'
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
    printf '%s\n' "netlify-deploy：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/netlify-deploy.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "netlify-deploy：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/netlify-deploy.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "netlify-deploy：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "netlify-deploy：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "netlify-deploy：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/netlify-deploy"
# netlify-deploy/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/netlify-deploy/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/netlify-deploy/SKILL.md" <<'AGENT_LAZYPACK_NETLIFY_DEPLOY_SKILL_MD_0E95F5A366'
---
name: netlify-deploy
description: "Use to install Netlify MCP or CLI, or deploy static and frontend projects to Netlify."
metadata:
  short-description: Netlify deploy workflow
  version: "0.3.6"
  last-updated: "2027-01-01"
---

# Netlify Deploy

Use this skill when the user asks to install Netlify MCP, deploy a site to Netlify, add Netlify as an extra deployment target, or connect a Netlify frontend to a verified Apps Script Web App. Use `clasp-setup` for Apps Script login, source synchronization, push, and deployment.

## Route

- Prefer the official Netlify MCP server: `@netlify/mcp`.
- Netlify's official guidance recommends adding the MCP server locally at the project root when the active MCP client supports project-local config. Verify the active Agent's current native MCP settings before editing it.
- Codex adapter: `{{CODEX_CONFIG}}`, usually `{{CODEX_HOME}}/config.toml`, may use this TOML shape:

```toml
[mcp_servers.netlify]
command = "env"
args = ["NPM_CONFIG_CACHE=/private/tmp/npm-cache", "npx", "-y", "@netlify/mcp"]
startup_timeout_sec = 60
tool_timeout_sec = 180
```

- Claude adapter: configure `@netlify/mcp` through Claude's currently supported native MCP surface; verify with current local help or official documentation instead of translating Codex TOML literally.
- AntiGravity adapter: configure `@netlify/mcp` through AntiGravity's currently supported native MCP surface; verify with current local help or official documentation instead of translating Codex TOML literally.
- All adapters use the same package name, auth boundary, project/team/site confirmations, and deployment verification.
- Do not hard-code or commit `NETLIFY_PERSONAL_ACCESS_TOKEN`. Prefer browser / CLI login first. If a PAT is unavoidable, keep it only in the local MCP config or a local secret store and never in repo, skills, Obsidian, screenshots, or chat summaries.

## Official MCP and CLI Usage Principle

- Treat Netlify MCP as the active Agent's native route when its tools are loaded. Use it for agent-managed actions such as reading user/team/site context, creating or managing projects, creating environment variables or secrets on Netlify, and deploying the confirmed output folder.
- Treat Netlify CLI as the local operator route. Use it for login and account checks, troubleshooting MCP authentication, linking a local folder to an existing site, checking deploy behavior, and fallback manual deploys when MCP tools are not loaded.
- Keep the two routes complementary: install the CLI because Netlify recommends it for MCP usage and troubleshooting, but do not replace MCP with CLI when the MCP tools are available and the task is an agent-managed deployment.
- Before any create, link, environment-variable, or production deploy action, confirm the Netlify team, site name or site ID, output folder, deploy context, and whether the action is production or draft/preview.
- Use browser / CLI login as the default auth route. Use a PAT only as a temporary local workaround for MCP authentication issues, and remove it from local MCP config when it is no longer needed.
- Do not copy Netlify auth state, local CLI preferences, `.netlify/`, `.env`, or token-bearing MCP config into LazyPack, Obsidian, screenshots, chat summaries, or a public repo.

## Netlify MCP Tools

`@netlify/mcp` groups its operations into one tool per domain, named
`netlify-<domain>-services-reader` (read-only) or
`netlify-<domain>-services-updater` (writes); the operation goes in the
tool's `operation` field. In verbose mode each operation is a separate tool
named `netlify-<domain>-<operation>`. Checked on 2026-11-30 against the
package source and a hosted Netlify connector:

| Task | Tool and operation |
|---|---|
| Account and teams | `netlify-user-services-reader` `get-user`; `netlify-team-services-reader` `get-teams` |
| Find an existing site | `netlify-project-services-reader` `get-projects` / `get-project` |
| Create a site | `netlify-project-services-updater` `create-new-project` (`name`, `teamSlug`) |
| Environment variables | `netlify-project-services-updater` `manage-env-vars` |
| Deploy | `netlify-deploy-services-updater` `deploy-site` |
| Deploy status | `netlify-deploy-services-reader` `get-deploy` / `get-deploy-for-site` |

Behavior that the tool descriptions do not make obvious:

- `create-new-project` is not idempotent. Every call makes another site, and
  a taken name is silently replaced by a suffixed one. Read the returned
  name and site ID back to the user; never retry a create just because the
  reply was unclear. Look the site up with `get-projects` first.
- `deploy-site` has no draft or preview switch: every MCP deploy is published
  to the live site. Treat it as a production deploy and get the same explicit
  confirmation. For a preview, use the CLI (`netlify deploy --dir <folder>`
  is a draft unless `--prod` is given).
- Local MCP `deploy-site` takes `siteId` and `deployDirectory`. It zips the
  whole directory, dotfiles included (it skips only `node_modules/`, `.git/`,
  `.netlify/`, `.DS_Store`, a top-level `.env`, `coverage/`, and `tmp/`; a
  `.env.local` or a `.env` in a subfolder is uploaded), and starts a build on
  Netlify from that upload. Its parameter hint asks for the
  repository root; ignore that when the root also holds an Apps Script
  folder, `.clasp.json`, `.env.*` files, keys, or backend code, and pass the
  confirmed frontend folder after checking its contents
  (`scripts/check_deploy_folder.py <folder> --route mcp`). Afterwards it writes
  `.netlify/state.json` with the site ID into that folder; keep `.netlify/`
  out of Git.
- Without a `siteId` it reads `<deployDirectory>/.netlify/state.json`; when
  that file does not exist the call fails with `ENOENT ... state.json`.
- The hosted Netlify MCP (for example an account connector) takes only
  `siteId` and returns a short-lived
  `npx -y @netlify/mcp@latest --site-id <id> --proxy-path <url>` command.
  That command zips and uploads its current working directory, so run it
  from the confirmed frontend folder; running it is the production deploy,
  and the same folder check and confirmation apply.
- `@netlify/mcp` has no `--help`; `npx -y @netlify/mcp --help` just starts the
  stdio server and prints nothing. Check the package with
  `npm view @netlify/mcp version` instead.
- A deploy call returns as soon as Netlify accepts the upload (deploy ID,
  build ID, monitor URL). Poll `get-deploy` until the state is `ready` before
  verifying the live site; an `error` state means the build failed.

## Prerequisites

- Node.js 22.22.2 or newer on the 22 line, or 24.15.0+ / 26+ (the current npm requires `^22.22.2 || ^24.15.0 || >=26`; this also covers Netlify CLI 27+'s Node.js 22.13.0+ and Netlify MCP's Node.js 22+ prerequisites).
- Netlify account.
- The active Agent is restarted or opened in a fresh session after editing its MCP config.
- Netlify CLI is optional but recommended for login troubleshooting: `npm install -g netlify-cli`, then `netlify login` and `netlify status`.
- For smoother Codex sandboxed npm / Netlify CLI checks, add only `~/.npm` and
  `~/Library/Preferences/netlify` to the Codex sandbox config when the user's
  environment allows it. Clasp auth permissions belong to `clasp-setup`.

## Netlify CLI

Install the CLI when the user wants local login, account checks, site linking, fallback deploys, environment-variable management, or deployment troubleshooting outside the MCP tool surface:

```bash
npm install -g --allow-scripts=netlify-cli,esbuild,sharp netlify-cli
netlify login
netlify --version
netlify status
```

npm 12 and later block dependency install scripts unless the package is named
in `--allow-scripts`; without it, `netlify-cli`, `esbuild`, and `sharp` skip
their install steps. Older npm ignores the flag with an unknown-config warning.
If the install output still lists "install scripts blocked" packages, confirm
they come from Netlify CLI's dependency tree and add them to the list.

Every Netlify CLI start, including `netlify --version`, rewrites
`~/Library/Preferences/netlify/config.json` (existing values are kept, only
missing defaults are added). Its modification time therefore says nothing
about whether a check changed account state. For checks that need no account
(`--version`, `--help`), point the CLI at a throwaway home:
`HOME="<temp-dir>" netlify --version`.

### Agent shells are non-interactive

An Agent's shell has no TTY, so the CLI never shows its prompts there and
takes a default instead (checked against the netlify-cli source and a
throwaway-`HOME` run on 2026-12-01):

- `netlify deploy` in a folder with no `.netlify/state.json` does not ask
  which site to use. With one team it creates a new site with a random name
  and deploys to it (to production when `--prod` is given); with several
  teams it stops with "Multiple teams available". Every rerun in another
  unlinked folder makes yet another site. So in an Agent shell always run
  `netlify status --json` first (`loggedIn`, `linked`), and deploy with
  `--site <site-id-or-name>` or after `netlify link --id <site-id>`.
- Create a site only on purpose, after the user confirmed name and team:
  `netlify deploy --site-name <name> --team <team-slug> --dir <folder>` or
  `netlify sites:create --name <name> --account-slug <team-slug>` (this one
  also links the current folder). A taken name is not an error: the CLI
  appends a random suffix and carries on, so read the returned name and
  site ID back to the user. Look first with `netlify sites:list --json`.
- When not logged in, the error suggests `--allow-anonymous`. Do not use it
  unless the user asks: it publishes the folder as a public site outside the
  user's account that has to be claimed within 60 minutes (the CLI's own
  warning after an anonymous deploy, `dist/commands/deploy/deploy.js` in
  netlify-cli 27.20.1; `--help` does not state the limit).
- To log in from an Agent, run `netlify login --request "<what it is for>"`,
  give the printed URL to the user, then poll `netlify login --check <ticket-id>`.
  Plain `netlify login` waits for a browser flow; ask the user to run it in
  their own terminal instead.
- `netlify deploy` runs the project's build first. For a folder that is
  already built or is plain HTML, add `--no-build`. Add `--json` to get the
  site ID, deploy URL and logs URL in a form you can parse.
- `netlify open` opens the Netlify admin page; `netlify open --site` opens
  the live site.
- Newer CLI versions may keep the login token in the macOS keychain, while
  older `@netlify/mcp` releases read only `config.json`. If the CLI says it is
  logged in but MCP says it is not, update `@netlify/mcp` and restart the Agent.

What the CLI uploads from `--dir`: everything except names starting with `.`
(`.well-known` is kept), `__MACOSX`, and `node_modules` when the folder is the
project root; `_redirects` and `_headers` are read as configuration. So `.env`
stays local, but `Code.gs`, `appsscript.json`, `credentials.json` or `*.key`
in that folder are published. MCP `deploy-site` follows different rules (see
Netlify MCP Tools). Check the folder with
`python3 {{SYNC_ROOT}}/skills/netlify-deploy/scripts/check_deploy_folder.py <folder> --route cli|mcp`
before every deploy (see Use Workflow). On the `cli` route the check lists
symbolic links on `NOTE` lines instead of counting them as uploads, and a page
that needs one fails as a missing file: copy the real file in. On the `mcp`
route a link still counts as an upload.

### Plan credits

Checked 2026-12-01 against <https://www.netlify.com/pricing/> and
<https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-credit-based-plans/how-credits-work/>:

- New accounts from 2025-09-04 on use credit-based plans; Free, Starter
  and Pro accounts created before that date are legacy plans with their own
  limits.
- Free: 300 credits per month, a hard limit with no top-up. When they are
  used up, every project on the account is paused and shows
  "Site not available" until the next billing cycle.
- A successful production deploy costs 15 credits; failed deploys and
  rollbacks to an earlier production deploy cost nothing.
- Bandwidth 20 credits per GB; web requests 2 credits per 10,000; compute
  10 credits per GB-hour; form submissions are free.
- Deploy Previews and branch deploys cost 0 credits. The docs do not name
  CLI draft deploys (`netlify deploy` without `--prod`); treat their cost as
  unconfirmed and check the team's usage page if it matters.

So iterate with draft deploys, make one production deploy at the end, and
tell the user when a task needs many production deploys. Re-check these
numbers on the two pages above before quoting them.

Use `NPM_CONFIG_CACHE=/private/tmp/npm-cache` if npm cache permissions are
broken or the current Codex sandbox has not been granted `~/.npm` write access.
In Codex sandboxed runs, `netlify --version` and `netlify status` may fail when
the CLI tries to write `~/Library/Preferences/netlify/`; either add that path to
the sandbox writable roots and restart/open a new Codex conversation, or rerun
those verification commands outside the sandbox when needed.

## Codex Adapter: Sandbox Writable Roots

When npm / npx or Netlify CLI checks are repeatedly blocked by
the Codex sandbox, keep the permission change narrow. Add only the
tool-specific cache or preferences folder to `{{CODEX_CONFIG}}` under
`[sandbox_workspace_write].writable_roots`:

```toml
[sandbox_workspace_write]
network_access = true
writable_roots = [
  "{{HOME}}/.npm",
  "{{HOME}}/Library/Preferences/netlify",
  "<existing project roots>"
]
```

After editing an Agent's adapter config, start a fresh Codex, Claude, or
AntiGravity session before testing again. Restart only the Agent whose native
config changed. Do not add the whole home directory or Homebrew prefix just
to make npm easier; `npm install -g` can still require a separate approval
because it writes outside these narrow tool folders.

Common CLI fallback commands:

```bash
netlify status --json
netlify sites:list --json
netlify link --id <site-id>
netlify deploy --site <site-id> --dir <output-folder> --no-build --json
netlify deploy --site <site-id> --dir <output-folder> --no-build --prod --json
netlify env:list
```

Drop `--no-build` only when the CLI should run the project's build. Use CLI
production deploys only after the user has confirmed `--prod`. For secrets, prefer Netlify's environment-variable or secrets controls rather than committing values to files.

## Use Workflow

1. Check the project deployment target and output folder.
   Start the output folder from empty. When the project has a build step and
   the output folder (`dist/`, `build/`, `public/`) is already there, move the
   old one out first (to the trash, or to a folder outside the repo) and build
   again: files left by an earlier build are still in the folder and would be
   published with the new ones. A hand-written folder with no build step has
   nothing to rebuild, so read the `--list` output of the folder check in
   step 2 and account for every file that is not recognised.
2. Confirm there is no secret in frontend code, `.env`, build output, or config examples.
   Then run the read-only folder check for the route you will use:
   `python3 {{SYNC_ROOT}}/skills/netlify-deploy/scripts/check_deploy_folder.py <folder> --route mcp`
   (or `--route cli`; add `--project-root <root>` when the folder is a
   subfolder, `--list` to see every file). It fails (exit 1) when
   `index.html` is not at the top of the folder, when a file that would be
   uploaded looks like a secret or backend code, or when a page links to a
   file that will not be published (missing, skipped by the upload rules, or
   spelled with different letter case: macOS ignores case, Netlify does not),
   a path outside the folder, `file://`, or a local disk path. It also flags
   a file the project keeps for itself (`AGENTS.md`, `CLAUDE.md`,
   `HANDOFF.md`, anything under `000_Agent/` or `100_Todo/`, and on the MCP
   route the `.claude/`, `.codex/` and `.agents/` folders),
   a folder that looks like a source tree (a `.git` at the top, or a
   `package.json` with a `build` or `build:*` script) and a `package.json`
   it cannot read or parse: deploy the build output instead, never `--dir=.`
   from the repository root.
   Do not deploy until it prints `RESULT ok`, or the user has accepted each
   remaining line.
   The script covers secret files, backend code and broken links. What it
   cannot see is in `{{SYNC_ROOT}}/knowledge/security-review-checklist.md`
   9.1 (an admin or debug page left in the folder, an API that trusts the
   front end) and 9.2 (a page or data file that shows other people's names,
   messages or records); read those two before every deploy. Screenshots,
   screen recordings and sample files in the folder count too: look at each
   one for other people's names, accounts or internal addresses, as the last
   item of 9.2 describes. Deploy the
   version the user approved: if a file changed after they looked, show the
   change and ask again (`verification-checklist.md` Phase 7
   〈批准的版本就是發布的版本〉).
3. Check whether Netlify CLI login is healthy when auth state is unknown or MCP auth is unstable: `netlify status --json` (in an Agent shell; `netlify status` in a terminal), and log in as described in Agent shells are non-interactive.
4. If Netlify MCP tools are available in the session, use the smallest safe action
   (tool names in Netlify MCP Tools):
   - read account / team status first;
   - look for an existing site before creating one; create a new site only
     after confirming the target name and team, and report the returned name;
   - create or update environment variables only after confirming scope and context;
   - deploy only the intended public output folder, and only after production
     confirmation, because MCP `deploy-site` always publishes live.
5. If MCP tools are not yet available, restart or open a fresh session in the active Agent after its native config edit.
6. Use CLI fallback only when MCP tools are unavailable, when the user explicitly asks for terminal deployment, or when troubleshooting requires a direct CLI check. From an Agent shell always pass `--site <site-id>` (or link first with `netlify link --id`), never a bare `netlify deploy`, which silently creates a new site.
7. For static projects, deploy the built output folder such as `dist/`, `build/`, `public/`, or a confirmed frontend folder.
8. Wait until the deploy reports `ready` (`get-deploy`, or the CLI output). Then verify the live home page, intended assets and browser console before reporting the URL and production or draft/preview context. For a client-side history-routing SPA, also open a deep route directly and reload it. Add an appropriate rewrite only when that app needs one; preserve API/functions and real 404 routes. Do not impose a catch-all on ordinary multi-page sites. Redeploying after adding a rewrite is another production deploy: ask for the same `--prod` confirmation again. Read the console with the agent's browser tool: Claude uses its built-in browser pane or Claude in Chrome, Codex and AntiGravity use their own browser or the shared `playwright` skill; with none available, ask the user to open the browser's developer tools and report errors.
   Then look at it as a stranger would, following
   `{{SYNC_ROOT}}/knowledge/security-review-checklist.md` 9.3: a private
   window, not signed in to anything, no debug page, admin screen or internal
   detail in an error message, and no data from an API without a login. The
   scripted half is
   `python3 {{SYNC_ROOT}}/skills/tool-integration-workflow/scripts/post_deploy_probe.py <url> --own-site`
   (GET only, signed out; exit 1 means something is public that should not
   be, so fix and redeploy before reporting; only for the user's own site).
   Give it the address visitors end up on: when the one you pass redirects
   to another host (a `netlify.app` name that forwards to the custom
   domain, `www` to the bare domain), it stops with exit 2 and prints that
   address, and nothing has been checked until you run it again with it.
   Two more looks while signed out:
   - An address that should not exist. Open one made-up path under the site
     (the probe does this and prints a `WARN` when it answers 200). An
     ordinary multi-page site must show its "not found" page there; a 200
     with the home page means a catch-all rewrite is in place that the site
     does not need. Also open one address that used to exist and was removed
     in this deploy, to confirm the old file is gone. Netlify serves a
     `404.html` at the top of the folder for paths it cannot find (redirect
     options page, read 2026-12-30); the status code was not checked here.
   - Whether search engines are told to stay away, only for a page that is
     meant to be found (a sales or sign-up page): `curl -sI <production URL>`
     shows no `X-Robots-Tag: noindex`, and the page source has no `noindex`
     meta tag left over from a draft. Netlify adds that header to Deploy
     Previews by itself (Deploy Previews page, read 2026-12-30); CLI draft
     deploys and deploy permalinks are not mentioned there, so do not assume
     either way.
     The reverse does not hold: `noindex`, an address nobody was given, or a
     long random path does not protect a page. A page for the user alone or a
     few people needs a real gate before it goes on a public host, checked in
     a private window. On Netlify's credit-based Free and Personal plans
     password protection is not available and the documented way is to make
     the project private (password protection page, read 2026-12-30; not
     tried on this account). When no gate is available, keep the page off the
     public host: an offline file, or an Apps Script Web App limited to the
     user's own account. The rule itself is in
     `{{SYNC_ROOT}}/knowledge/security-review-checklist.md` 9.1.
   Last, find the one thing this deploy changed on the live URL; if a cache
   still serves the old page, report "deployed, new content not visible yet"
   instead of done.
9. Optional, for classroom handouts: when the user wants a QR code for the
   verified URL, make it locally with the shared Python tools (`qrcode` is in
   LazyPack Item 34), for example
   `python-tools-python -c "import qrcode,sys; qrcode.make(sys.argv[1]).save(sys.argv[2])" <url> <out.png>`,
   and save the PNG in the project, not in the deployed folder.

## Rolling Back

For when the live site worked before a deploy and is broken after it. Putting
the earlier deploy back changes production: offer it as the first option
(`tool-integration-workflow` checklist "When A Deploy Fails"), name the deploy
that would go live again, and do it only after the user says yes.

- How (manage-deploys page, read 2026-12-30; not done on this account): in the
  Netlify UI open the project's Deploys list, open an earlier successful
  deploy, and press Publish deploy. It takes effect at once and does not
  build again, and it costs no credits (Plan credits above).
- From the terminal: `netlify-cli` has no rollback command of its own
  (`netlify --help`, read 2026-12-30). `netlify api --list` does list
  `restoreSiteDeploy`, `rollbackSiteDeploy`, `lockDeploy` and `unlockDeploy`,
  called as `netlify api <method> --data '{...}'`; their parameters were not
  read and none was run here, so use the UI unless the user asks for the
  terminal, and then read the method's page first. To see what can be put
  back: the MCP's deploy reader, or `netlify api listSiteDeploys --data
  '{"site_id":"<id>"}'` (read-only).
- A site connected to Git with auto publishing on: the next push publishes
  over the restored deploy. Before pushing anything, either fix the cause
  first, or lock the site to the restored deploy ("Lock to stop auto
  publishing" in the Deploys list) and unlock after the fix.
- What can still be put back: deploys are deleted after 30 days (90 on paid
  plans); the published deploy and the most recent successful production
  deploy are kept. An older version may be gone, and then the way back is a
  new deploy from the earlier commit.
- Afterwards, repeat step 8 of Use Workflow on the live URL and report which
  deploy is live now.

## Compatibility and Availability Check

When auditing this skill, verify these surfaces without creating or deploying a project unless the user asks:

| Surface | Check | Expected result |
|---|---|---|
| Shared skill | `{{SYNC_ROOT}}/skills/netlify-deploy/SKILL.md` and its references exist through all native entrypoints | Skill package is readable by Codex, Claude, and AntiGravity |
| Netlify MCP config | Active Agent native config references `npx -y @netlify/mcp` in its supported format | The active Agent can load the MCP server after restart/fresh session |
| Netlify MCP package | `npm view @netlify/mcp version` | Package resolves from npm |
| Netlify CLI | `netlify --version` and `netlify status` | CLI is installed; login status is readable outside the Codex sandbox |
| Codex sandbox npm / Netlify CLI writes | `{{CODEX_CONFIG}}` writable roots include `~/.npm` and `~/Library/Preferences/netlify` when sandboxed checks should run directly | npm / npx and Netlify CLI can avoid temporary or external workarounds after a new Codex session |
| Netlify API through CLI | `netlify api getCurrentUser` | Read-only API call returns current user metadata |
| Pre-deploy folder check | `cd {{SYNC_ROOT}}/skills/netlify-deploy && python3 -m unittest discover -s tests`, then `scripts/check_deploy_folder.py <temp folder>` | Tests pass; a folder with `index.html` and no risky files prints `RESULT ok` |
| Apps Script handoff | `clasp-setup` has returned a verified Web App URL and HTTP contract | Netlify receives no clasp credential, script ID, or unverified endpoint |

If the Netlify MCP server is configured but no Netlify MCP tools are exposed in the current Agent session, open a fresh session or restart that Agent before declaring MCP unavailable.

## Apps Script Backend Handoff

Use this boundary only after `clasp-setup` has prepared and verified the Apps
Script backend.

1. Keep `frontend/` and `apps-script/` separate. The backend skill owns
   `.claspignore`, `appsscript.json`, source synchronization, and deployment.
2. Accept only the Web App URL returned from clasp's API-backed
   `open-web-app` command. Do not derive a URL from `.clasp.json` or accept a
   script ID as a deployment URL.
3. Confirm the HTTP contract: actions, fields, authentication, public/private
   audience, rate and quota expectations, error shape, and test-data cleanup.
4. Apps Script-hosted HTML may use `google.script.run`; an external Netlify
   frontend cannot. Use the Web App HTTP endpoint and choose `fetch`, JSONP, or a
   server-side proxy based on CORS, redirects, authentication, and data
   sensitivity. Never put sensitive payloads in query strings or JSONP.
5. Keep the endpoint in a build-time environment variable or explicit public
   config only after deciding that it is safe to expose. URLs are not secrets,
   but a public endpoint can still authorize unintended operations if backend
   checks are weak.
6. Run a local frontend preview and verify desktop/mobile layout, error states,
   and one low-risk backend action before deploying Netlify.
7. Create or link the Netlify site, confirm preview versus production, then
   deploy the intended frontend folder.
8. Verify the live page, the final endpoint reference, the low-risk end-to-end
   action, and removal of temporary test records.

The detailed separation, HTTP, and verification checklist remains in
`references/clasp-netlify-pattern.md`.

## Agent Execution Notes

- Shared steps: confirm team/site/output/deploy context, use the same auth
  boundary, deploy the same folder, and verify the same public URL and status.
- Codex adapter: use the TOML example and narrow sandbox writable roots above.
- Claude adapter: use Claude's verified native MCP configuration and permission
  prompts; use the shared Netlify CLI when MCP tools are not loaded. A hosted
  Netlify connector's `deploy-site` returns a command instead of uploading
  (see Netlify MCP Tools).
- AntiGravity adapter: use AntiGravity's verified native MCP configuration and
  permission prompts; use the shared Netlify CLI when MCP tools are not loaded.
- Fallback: `netlify status`, `netlify link`, and preview/production deploy CLI
  commands provide the shared route after explicit production confirmation.
- Verification: require account/team readback, site identity, deploy context,
  public URL, HTTP response, intended asset check, the signed-out look and
  the "is this the new version" check from step 8 for every adapter.

## Troubleshooting

- A deploy ends in `error`, or the live site breaks after a production deploy:
  follow `{{SYNC_ROOT}}/skills/tool-integration-workflow/references/integration-route-checklist.md`
  "When A Deploy Fails" (put the last good deploy back first, read the deploy
  log, smallest fix). How to put an earlier deploy back on Netlify, what a
  later push does to it and how long old deploys are kept: Rolling Back above.
  It changes production, so ask first.
- If npm cache errors mention root-owned files, first check whether the current
  Codex session has reloaded `~/.npm` as a writable root. If not, restart/open a
  new Codex conversation after the config edit. Use
  `NPM_CONFIG_CACHE=/private/tmp/npm-cache` only as a temporary workaround.
- If `netlify` fails inside Codex with `EPERM` under
  `~/Library/Preferences/netlify/`, add that preferences folder to the sandbox
  writable roots and restart/open a new Codex conversation; rerun outside the
  sandbox only when the config change is not available.
- If Netlify auth is unstable, verify with `netlify status` or `netlify login`; use PAT only as a temporary local workaround.
- If using a PAT temporarily, store it only in local MCP config or local secret storage, restart the MCP client, and remove it after browser / CLI auth works again.
- If Netlify MCP deploy fails with `ENOENT ... state.json`, no `siteId` was
  passed and the folder has no `.netlify/state.json`. Find the site with
  `get-projects` or create it with `create-new-project`, then deploy with
  that site ID.
- If Apps Script login, source, deployment, or URL retrieval is incomplete, stop
  Netlify work and return to `clasp-setup` instead of improvising a backend URL.
- If calls to the Apps Script Web App come back as a Google "cannot open this
  file" or sign-in page instead of data, check in this order before changing
  transport: the owner finished the first-run authorization (see
  `clasp-setup`); the deployment's `access` matches the audience
  (`ANYONE_ANONYMOUS` for signed-out visitors); the result is the same in an
  incognito window (several signed-in Google accounts confuse Apps Script).
  Only if all three hold and `POST` still fails, choose between `GET` +
  JSONP and a server-side proxy using `references/clasp-netlify-pattern.md`:
  JSONP only for intentionally public, non-sensitive reads, never for
  writes, deletes, or personal data.
- If the frontend still sees old backend behavior after an Apps Script fix,
  the Web App deployment was probably not updated after the push; return to
  `clasp-setup` (Deploy A Web App) instead of changing the frontend.
- If `netlify deploy --site <site-name>` returns
  `Project with name "<site-name>" not found`, check the name with
  `netlify sites:list --json`; create the site only after confirming name and
  team (`netlify sites:create --name <site-name> --account-slug <team-slug>`,
  which links the current folder), or link an existing one with
  `netlify link --id <site-id>`, then deploy with `--site <site-id>`.
- If a CLI deploy printed "No project linked. Auto-creating a new project",
  the folder was not linked and the CLI made a new site. Tell the user the
  new site's name and ID, ask whether to keep or delete it, and redeploy to
  the intended site with `--site`.
- If frontend requests to Apps Script fail in a browser with multiple Google accounts, test in an incognito or clean browser session.

## References

- `references/source-adaptation.md`: how the source repo was converted into the shared three-agent skill.
- `references/source-original-readme.md`: source README provenance and extracted original checklist.
- `references/clasp-netlify-pattern.md`: external Netlify frontend boundary for
  a backend prepared by `clasp-setup`.
- `scripts/check_deploy_folder.py`: read-only pre-deploy check (exit 0 ok,
  1 problems, 2 usage error); tests in `tests/`. Besides environment and key
  files it names service-account and admin-SDK key files, SSH private keys,
  database dumps and the side files SQLite keeps next to a database, a site
  password file, saved copies of any of these (`.bak`, `.old`, `~`, a date),
  anything inside a nested `.git/` or a folder named `<name>.git`,
  the project's rule, handoff and memory files and backup copies of them,
  and a stylesheet `url()` that points at this computer's disk.
AGENT_LAZYPACK_NETLIFY_DEPLOY_SKILL_MD_0E95F5A366

# netlify-deploy/references/clasp-netlify-pattern.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/netlify-deploy/references/clasp-netlify-pattern.md")"
cat > "{{SYNC_ROOT}}/skills/netlify-deploy/references/clasp-netlify-pattern.md" <<'AGENT_LAZYPACK_NETLIFY_DEPLOY_REFERENCES_CLASP_NETLIFY_PATTERN_MD_792A3F7818'
# Apps Script Backend To Netlify Frontend Boundary

Use this checklist only after `clasp-setup` has prepared and verified the Apps
Script Web App. This reference owns the integration boundary and Netlify side;
it does not own clasp login, source synchronization, push, or deployment.

## Required Handoff

Receive these facts from `clasp-setup` before changing or deploying the
frontend:

- the Web App URL returned by clasp's API-backed `open-web-app` command;
- the deployment ID and the version it serves, confirmed after the last push
  (a push alone does not change what `/exec` runs);
- the manifest `access` level. A public site for visitors who are not signed
  in to Google needs `ANYONE_ANONYMOUS`; with `ANYONE` or `DOMAIN` the
  browser's cross-site request carries no Google session and gets a sign-in
  redirect instead of data;
- the supported actions, fields, response shape, and error shape;
- whether the app executes as the owner or the accessing user;
- a low-risk test case and the required test-data cleanup;
- rate, quota, privacy, and data-retention constraints.

Do not accept a script ID, a URL assembled from `.clasp.json`, raw OAuth state,
or a credential file as part of this handoff.

## Repository Separation

A combined repository can use this layout:

```text
project/
├── apps-script/
│   ├── appsscript.json
│   └── src/
├── frontend/
│   ├── index.html
│   └── src/
└── README.md
```

The Apps Script folder remains under `clasp-setup`. Netlify must deploy only the
confirmed frontend build output. Do not copy `.clasp.json`, `.clasprc.json`,
`appsscript.json`, backend source, or local OAuth files into the published
folder.

## Browser Transport Decision

- `google.script.run` works only inside HTML served by Apps Script. It is not
  available to a page hosted by Netlify.
- Try ordinary HTTPS requests only after confirming authentication, redirects,
  CORS behavior, and the response type in a clean browser session.
- JSONP is suitable only for intentionally public, non-sensitive `GET`
  operations with strict server-side action and callback validation. Never put
  secrets, personal data, or privileged mutations in query strings or JSONP.
- Use a server-side proxy or a different authenticated backend when the browser
  cannot safely satisfy the endpoint contract.
- Treat a public Web App URL as public configuration, not as authorization.
  Backend checks must prevent unintended actions.

## Frontend Configuration

Keep the endpoint out of source until the deployment and exposure decision is
confirmed. Then use either:

- a build-time public environment variable; or
- an explicit public configuration file that contains no credential.

Never commit Netlify tokens, Google OAuth state, `.env`, or secret-bearing
request examples. Client-side JavaScript cannot keep a secret.

## Verification

Before a Netlify production deploy:

1. Run the frontend locally and confirm the exact build output folder.
2. Verify loading, error, empty, timeout, and unauthorized states.
3. Run one low-risk end-to-end action against the confirmed Web App URL.
4. Confirm the result in the expected backend data store.
5. Remove temporary test data when the project requires it.
6. Scan the frontend source and build output for credentials and unexpected
   internal identifiers.
7. Deploy a preview first unless the user explicitly approved production. A
   preview means the CLI draft deploy (`netlify deploy --dir <folder>` without
   `--prod`); Netlify MCP `deploy-site` always publishes to the live site.
   Whichever route is used, upload only the frontend folder, never the
   repository root that also contains the Apps Script folder.

After deploy:

1. Wait for the deploy state `ready`, then confirm the Netlify site, team,
   URL, and preview/production context.
2. Confirm the published assets reference the intended endpoint.
3. Repeat the low-risk action in a clean or incognito browser session.
4. Verify mobile and desktop error states and remove test data.

If any Apps Script project, manifest, source, deployment, or URL issue appears,
stop the frontend workflow and return to `clasp-setup`.
AGENT_LAZYPACK_NETLIFY_DEPLOY_REFERENCES_CLASP_NETLIFY_PATTERN_MD_792A3F7818

# netlify-deploy/references/source-adaptation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/netlify-deploy/references/source-adaptation.md")"
cat > "{{SYNC_ROOT}}/skills/netlify-deploy/references/source-adaptation.md" <<'AGENT_LAZYPACK_NETLIFY_DEPLOY_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40'
# Source Adaptation

Source repo: `https://github.com/mathruffian-dot/clasp-netlify-mcp-guide`

Source commit first inspected: `460c86b Initialize clasp-netlify-mcp-guide with complete Agent setup instructions and troubleshooting tips` (2026-06-03).

Latest full audit: `c462722ad56f239858e1feb694158daac7e156d3` (clasp v3 command names, URL from `open-web-app --json`), audited line by line on 2026-11-30. The repository has no license file, so only ideas are used and all text is rewritten.

## What Was Kept

- The deployment intent: a frontend deployed to Netlify, with Google Sheets accessed through an Apps Script Web App API.
- The safety rules: do not commit Netlify tokens, GitHub tokens, OAuth secrets, Google account details, deployment IDs that should stay private, or `.env` files.
- The `.claspignore` warning: frontend files must not be pushed into Apps Script as server code.
- The operational order: prepare backend and frontend files, deploy Apps Script, inject the Apps Script URL, then deploy frontend to Netlify.
- The troubleshooting cases around Apps Script API enablement, first-run authorization, Netlify site creation before deploy, and browser multi-account confusion.

## 2026-08-12 Boundary Split

- Apps Script login, project targeting, source synchronization, push, versions,
  deployments, and API-returned Web App URLs now belong to the dedicated
  `clasp-setup` skill and LazyPack Item 41.
- `netlify-deploy` keeps only Netlify configuration/deployment and the external
  frontend handoff to an already verified Apps Script Web App.
- Historical source material remains here for provenance; its old clasp command
  aliases and combined ownership are not the current execution contract.
- The split was informed by `mathruffian-dot/clasp-gas-skill` at commit
  `da34a6a6e17ffdc210707c39914adaab99c6c7c7`, then rewritten for clasp v3 and
  the shared Codex, Claude, and AntiGravity skill root.

## Codex Changes

- Replaced client-specific wording with a shared Netlify workflow and native MCP adapters.
- Kept the official Netlify MCP package, `@netlify/mcp`. The guide's tool names `netlify-project-services-updater` (`create-new-project`) and `netlify-deploy-services-updater` (`deploy-site`) are that package's own grouped tool names, not an older API; an earlier version of this note wrongly called them outdated. `SKILL.md` now lists them with their operations.
- Kept Codex TOML as one adapter example and required Claude and AntiGravity to use their verified native MCP settings while sharing the same Netlify task contract.
- Added npm cache isolation with `NPM_CONFIG_CACHE=/private/tmp/npm-cache`, matching this LazyPack's MCP pattern.
- Added explicit restart/new-conversation guidance because new MCP servers load after config reload.
- Kept Netlify PAT as a local-only fallback, not an installer requirement.

## Current Official Netlify MCP Route

Codex TOML:

```toml
[mcp_servers.netlify]
command = "env"
args = ["NPM_CONFIG_CACHE=/private/tmp/npm-cache", "npx", "-y", "@netlify/mcp"]
startup_timeout_sec = 60
tool_timeout_sec = 180
```

Official Netlify docs currently list Node.js 22+, a Netlify account, and an MCP client as prerequisites, and show the MCP server command as `npx -y @netlify/mcp`.

## Official MCP / CLI Split

- Netlify MCP is the agent route: it gives Codex access to Netlify API and CLI-backed capabilities for project creation, project management, team/user reads, environment-variable or secret management, and deployment.
- Netlify CLI is the local operator route: install it globally, use it for `netlify login`, `netlify status`, `netlify link`, direct deploy checks, and authentication troubleshooting.
- Netlify's MCP docs recommend installing Netlify CLI so the MCP server can use it directly where possible, and they also suggest installing the MCP server locally at the project root when the client supports local MCP configuration.
- A Netlify PAT is a temporary local workaround for MCP auth issues only. Do not commit it, embed it in LazyPack, or copy it into Obsidian notes.

## 2026-11-30 Audit Notes

- Taken over from the guide: create the site first and deploy with its ID
  (the `state.json` error), test in an incognito window when several Google
  accounts are signed in, and use the concrete MCP tool and operation names.
- Added from the `@netlify/mcp` source: `create-new-project` is not
  idempotent and renames on a name clash; `deploy-site` always publishes live;
  the local tool zips the whole `deployDirectory` (dotfiles included) and
  starts a Netlify build, while its hint asks for the repository root; the
  hosted tool returns a command instead of uploading; deploys finish
  asynchronously.
- Added from the Netlify CLI source: every CLI start rewrites the global
  `config.json`, so credential-free checks use a temporary `HOME`.
- Corrected our own troubleshooting: a "cannot open this file" page is first
  checked for missing owner authorization, a too-strict `access` level, and
  multiple signed-in accounts; JSONP stays limited to public, non-sensitive
  reads, matching `clasp-netlify-pattern.md`.
- The clasp half of the guide (push change detection, redeploy after push,
  login link relay, `ANYONE_ANONYMOUS` for external frontends) is handled in
  `clasp-setup`.

## Second Source: mathruffian-dot/netlify-deploy

Source repo: `https://github.com/mathruffian-dot/netlify-deploy`, audited in
full at `3fef8c8c01d06ff74c936cb14853694a382a7c88` on 2026-12-01 (one
commit, MIT license; only ideas were taken and the text is our own, so no
license file is copied).

- Kept: CLI install, login and status; the three CLI routes (deploy a
  folder, link then deploy, create a site then deploy); draft first, then
  `--prod` after the user checks it; `index.html` at the top of the folder;
  relative asset paths; SPA rewrite only for history-routing apps (already
  added on 2026-10-24); report the URL; optional QR code for students.
- Made executable: `scripts/check_deploy_folder.py` checks `index.html`,
  broken or local asset links, and risky files for the CLI or MCP upload
  rules before any deploy (Use Workflow step 2, with tests).
- Corrected from the netlify-cli source instead of following the guide: a
  bare `netlify deploy` in an Agent shell does not ask for a site, it
  creates one; `netlify open` opens the admin page, not the site; the
  guide's "100GB bandwidth / 300 build minutes" applies only to legacy
  accounts, new accounts use 300 monthly credits.
- Not taken: the PowerShell `Copy-Item` install step and `--dir=.` from an
  arbitrary folder (we deploy only the confirmed output folder).

## 2026-06-03 Compatibility Audit

Audited surfaces:

| Surface | Result |
|---|---|
| Node.js | Local version satisfies Netlify MCP's Node.js 22+ prerequisite |
| Netlify MCP config | `{{CODEX_CONFIG}}` contains `[mcp_servers.netlify]` using `npx -y @netlify/mcp` |
| Netlify MCP package | npm package resolves successfully |
| Netlify CLI | CLI is installed and reports its version outside the Codex sandbox |
| Netlify API through CLI | Read-only current-user API call succeeds after browser login |
| Apps Script boundary | Dedicated `clasp-setup` owns clasp and returns only the verified Web App URL plus HTTP contract |
| Three-Agent portability | `SKILL.md`, LazyPack Item 28, and Obsidian mirror use a shared skill source, portable placeholders, and separate Codex／Claude／AntiGravity adapters |
AGENT_LAZYPACK_NETLIFY_DEPLOY_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40

# netlify-deploy/references/source-original-readme.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/netlify-deploy/references/source-original-readme.md")"
cat > "{{SYNC_ROOT}}/skills/netlify-deploy/references/source-original-readme.md" <<'AGENT_LAZYPACK_NETLIFY_DEPLOY_REFERENCES_SOURCE_ORIGINAL_README_MD_7EF24CE131'
# Source README Record

Source repo: `https://github.com/mathruffian-dot/clasp-netlify-mcp-guide`

Source commit inspected: `460c86b`; re-audited at `c462722` on 2026-11-30, which renamed the clasp steps to the v3 commands and takes the Web App URL from `open-web-app --json` instead of building it.

The source repo contains one main `README.md`. This reference preserves the source provenance and the original workflow concepts in a Codex-portable form. The operational instructions in `SKILL.md` and `source-adaptation.md` are the authoritative Codex version.

## Original Checklist Concepts

- Prepare local files before cloud deployment.
- Keep Apps Script backend files separate from frontend browser files.
- Use `appsscript.json` for Apps Script Web App configuration.
- Use `.claspignore` to prevent frontend files from being pushed to Apps Script.
- Use Clasp to log in, create the Apps Script project, push backend files, deploy the Web App, and identify the Web App URL.
- Inject the Apps Script Web App URL into frontend code only after the URL exists.
- Create a Netlify site before deploying frontend files.
- Deploy the frontend folder to Netlify and report the public URL.

## Original Troubleshooting Themes

- Apps Script API may need to be enabled manually.
- Frontend files pushed into Apps Script can cause DOM-related server errors.
- Apps Script projects may require first-run authorization in the browser.
- Netlify deploy requires a known site ID or an existing site.
- Browser sessions with multiple Google accounts can confuse Apps Script Web App tests; use an incognito or clean session for verification.

## Security Themes

- Do not commit Netlify PATs.
- Do not commit GitHub tokens.
- Do not commit OAuth secrets or Google account credentials.
- Do not hard-code deployment secrets into frontend code.
AGENT_LAZYPACK_NETLIFY_DEPLOY_REFERENCES_SOURCE_ORIGINAL_README_MD_7EF24CE131

# netlify-deploy/scripts/check_deploy_folder.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/netlify-deploy/scripts/check_deploy_folder.py")"
cat > "{{SYNC_ROOT}}/skills/netlify-deploy/scripts/check_deploy_folder.py" <<'AGENT_LAZYPACK_NETLIFY_DEPLOY_SCRIPTS_CHECK_DEPLOY_FOLDER_PY_E0D7ED5427'
#!/usr/bin/env python3
"""Read-only pre-deploy check for a folder that is about to go to Netlify.

It answers three questions before any upload:
  1. Is there an index.html at the top of the folder?
  2. Which files would actually be uploaded (CLI and MCP routes skip
     different things), and do any of them look like secrets, backend code or
     the project's own working files (agent rule files, handoff notes,
     000_Agent/ or 100_Todo/ content)?
  3. Do the HTML pages point at local files that will not exist on the site
     (missing files, paths outside the folder, file:// or local disk paths),
     and does any stylesheet load a url() from this computer's disk?

Exit codes: 0 = no problems, 1 = problems found, 2 = usage error.
Nothing is uploaded, written, or contacted over the network.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import posixpath
import re
import sys
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

# What `netlify deploy --dir` leaves out (netlify-cli getDeployFilesFilter):
# any name starting with "." except .well-known, __MACOSX, _redirects and
# _headers (those two are read as config, not served), and node_modules
# when the deploy folder is the project root.
CLI_CONFIG_FILES = {"_redirects", "_headers"}

# What local @netlify/mcp deploy-site leaves out of its zip (archiver glob
# ignore list, top level only, dot: true).
MCP_SKIP_DIRS = {"node_modules", ".git", ".netlify", "coverage", "tmp"}
MCP_SKIP_NAMES = {".DS_Store"}

RISKY_PATTERNS = [
    ("*.gs", "Apps Script server code"),
    ("appsscript.json", "Apps Script manifest"),
    (".clasp.json", "clasp project file"),
    (".clasprc.json", "clasp login token"),
    (".env", "environment file"),
    (".env.*", "environment file"),
    ("*.pem", "private key or certificate"),
    ("*.key", "private key"),
    ("*.p12", "key store"),
    ("*.pfx", "key store"),
    ("*.jks", "key store"),
    ("*.keystore", "key store"),
    ("*.ppk", "SSH key"),
    ("id_rsa*", "SSH key"),
    ("id_ed25519*", "SSH key"),
    ("id_ecdsa*", "SSH key"),
    ("id_dsa*", "SSH key"),
    ("credentials*.json", "credential file"),
    ("client_secret*.json", "OAuth client secret"),
    ("*service*account*.json", "service account key"),
    ("*adminsdk*.json", "service account key"),
    (".git-credentials", "saved Git login"),
    (".htpasswd", "site password file"),
    ("*.sql", "database dump"),
    ("*.sql.gz", "database dump"),
    ("*.sql.zip", "database dump"),
    ("*.dump", "database dump"),
    ("*.sqlite3", "database file"),
    ("token*.json", "token file"),
    ("secrets*.json", "secrets file"),
    (".npmrc", "npm config (may hold a registry token)"),
    (".netrc", "login credentials"),
    ("*.sqlite", "database file"),
    ("*.db", "database file"),
]
# The public half of an SSH key pair is meant to be handed out.
PUBLIC_KEY_SUFFIX = ".pub"
# A saved copy of a risky file is the same file: credentials.json.bak,
# .htpasswd.old, server.key~, dump.sql.orig. The ending is taken off (more
# than once: x.json.bak.old) and the rest is looked up again.
COPY_SUFFIX_RE = re.compile(r"(?:~|\.(?:bak|backup|old|orig|save|sav|swp|tmp|copy|\d{6,14}))$")
# Files SQLite keeps next to a database; they hold rows not yet written into it.
SQLITE_SIDE_RE = re.compile(r"\.(?:db|sqlite3?)-(?:wal|shm|journal)$")

# Files and folders an agent project keeps for itself. They say how the project
# is run, what is unfinished and where things live, and never belong on a site.
AGENT_WORK_FILES = {
    "agents.md": "agent rule file",
    "agents.override.md": "agent rule file",
    "claude.md": "agent rule file",
    "claude.local.md": "agent rule file",
    "gemini.md": "agent rule file",
    "handoff.md": "project handoff notes",
    "memory.md": "agent memory file",
}
# A copy of one of those files is the same material under another name:
# HANDOFF.md.bak, AGENTS.md~, MEMORY.bak.md, "CLAUDE (1).md".
WORK_COPY_RE = re.compile(r"^(?P<stem>[^.]+(?:\.(?:override|local))?)"
                          r"(?: \(\d+\)|[ ._-](?:bak|backup|old|orig|copy|conflict)[^.]*|[ ._-]\d{4}[\d._-]*)\.md$")
# What may follow a working-folder name in a renamed copy of it: 100_Todo.bak, 000_Agent-old.
DIR_COPY_NEXT = ".~ -_("
AGENT_WORK_DIRS = {
    "000_agent": "agent working folder",
    "100_todo": "drafts and task folder",
    ".claude": "agent settings folder",
    ".codex": "agent settings folder",
    ".agents": "agent settings folder",
}

LOCAL_PATH_RE = re.compile(r"^(?:[A-Za-z]:[\\/]|/Users/|/home/|\\\\)")


def would_upload(rel: PurePosixPath, route: str, folder_is_root: bool) -> bool:
    parts = rel.parts
    if route == "cli":
        for part in parts:
            if part.startswith(".") and part != ".well-known":
                return False
            if part.startswith("__MACOSX"):
                return False
        if folder_is_root and "node_modules" in parts:
            return False
        if rel.name in CLI_CONFIG_FILES:
            return False
        return True
    # mcp: its ignore globs are relative to the folder top, so they match
    # only there (a nested node_modules/ or sub/.env is zipped).
    if len(parts) > 1 and parts[0] in MCP_SKIP_DIRS:
        return False
    if len(parts) == 1 and (rel.name in MCP_SKIP_NAMES or rel.name == ".env"
                            or fnmatch.fnmatch(rel.name, "deploy-*.zip")):
        return False
    return True


def risky_reason(name: str) -> str | None:
    # fnmatch.fnmatch follows the OS case rule; compare lower-cased names
    # with fnmatchcase so Credentials.JSON and SERVER.KEY match everywhere.
    lowered = name.lower()
    if lowered.startswith("id_") and lowered.endswith(PUBLIC_KEY_SUFFIX):
        return None
    for pattern, reason in RISKY_PATTERNS:
        if fnmatch.fnmatchcase(lowered, pattern):
            return reason
    if SQLITE_SIDE_RE.search(lowered):
        return "database side file"
    stripped = COPY_SUFFIX_RE.sub("", lowered)
    if stripped and stripped != lowered:
        reason = risky_reason(stripped)
        if reason:
            return reason if reason.startswith("copy of a ") else "copy of a " + reason
    return None


def agent_work_reason(rel: PurePosixPath) -> str | None:
    """Why a file is project working material (rule file, handoff notes, a working folder), or None."""
    for part in rel.parts[:-1]:
        lowered = part.lower()
        if lowered == ".git":
            return "inside a .git/ folder, Git history and remote addresses"
        if lowered.endswith(".git"):
            # project.git/ is how a bare repository or a copied Git folder is named
            return f"inside {part}/, a Git folder under another name"
        for key, reason in AGENT_WORK_DIRS.items():
            if lowered == key:
                return f"inside {part}/, {reason}"
            if lowered.startswith(key) and lowered[len(key)] in DIR_COPY_NEXT:
                return f"inside {part}/, copy of a {reason}"
    name = rel.name.lower()
    if name == ".git":
        return "a .git file, which names where this folder's Git history is kept"
    if name in AGENT_WORK_FILES:
        return AGENT_WORK_FILES[name]
    for key, reason in AGENT_WORK_FILES.items():
        # HANDOFF.md.bak, AGENTS.md~, MEMORY.md.20261230
        if name.startswith(key) and name[len(key)] in ".~-_ ":
            return f"copy of an {reason}" if reason.startswith("agent") else f"copy of {reason}"
    copy = WORK_COPY_RE.match(name)
    if copy and copy.group("stem") + ".md" in AGENT_WORK_FILES:
        reason = AGENT_WORK_FILES[copy.group("stem") + ".md"]
        return f"copy of an {reason}" if reason.startswith("agent") else f"copy of {reason}"
    return None


CSS_URL_RE = re.compile(r"url\(\s*(?:\"([^\"]*)\"|'([^']*)'|([^)\s]+))\s*\)", re.I)


def check_css_urls(folder: Path, rel: str) -> list[str]:
    """url(...) values that only exist on this computer: a disk path or a file:// address.

    Only these two certain mistakes are reported; whether a relative url()
    resolves is not checked here.
    """
    try:
        text = (folder / rel).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    problems: list[str] = []
    for groups in CSS_URL_RE.findall(text):
        value = next((group for group in groups if group), "").strip()
        if LOCAL_PATH_RE.match(value):
            problems.append(f"{rel}: url() points at a local disk path {value!r}")
        elif value.lower().startswith("file:"):
            problems.append(f"{rel}: url() is a file:// link {value!r}")
    return problems


class _RefCollector(HTMLParser):
    ATTRS = {"src", "href", "poster", "data"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.refs: list[str] = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if not value:
                continue
            if key in self.ATTRS:
                self.refs.append(value.strip())
            elif key == "srcset":
                for item in value.split(","):
                    words = item.split()
                    if words:
                        self.refs.append(words[0])


def check_refs(folder: Path, html_rel: str, uploads: set[str],
               on_disk: dict[str, str]) -> list[str]:
    """Check links against the upload set, with Netlify's exact-case paths.

    uploads: posix paths that will be published (exact case).
    on_disk: lower-cased path -> actual path for every file in the folder,
             used only to explain why a link fails.
    """
    problems: list[str] = []
    parser = _RefCollector()
    html_file = folder / html_rel
    try:
        parser.feed(html_file.read_text(encoding="utf-8", errors="replace"))
    except Exception as exc:  # pragma: no cover - defensive
        return [f"{html_rel}: cannot parse ({exc})"]
    base_dir = posixpath.dirname(html_rel)
    for ref in parser.refs:
        if ref.startswith(("#", "mailto:", "tel:", "data:", "javascript:")):
            continue
        if LOCAL_PATH_RE.match(ref):
            problems.append(f"{html_rel}: local disk path {ref!r}")
            continue
        parts = urlsplit(ref)
        if parts.scheme == "file":
            problems.append(f"{html_rel}: file:// link {ref!r}")
            continue
        if parts.scheme or parts.netloc:
            continue  # remote URL
        path = unquote(parts.path)
        if not path:
            continue
        joined = path.lstrip("/") if path.startswith("/") else posixpath.join(base_dir, path)
        norm = posixpath.normpath(joined) if joined else "."
        if norm == ".." or norm.startswith("../"):
            problems.append(f"{html_rel}: {ref!r} points outside the deploy folder")
            continue
        norm = "" if norm == "." else norm
        if path.endswith("/") or not norm:
            candidates = [posixpath.join(norm, "index.html")]
        else:
            candidates = [norm]
            if not posixpath.splitext(norm)[1]:
                candidates += [norm + ".html", posixpath.join(norm, "index.html")]
        if any(c in uploads for c in candidates):
            continue
        actual = next((on_disk[c.lower()] for c in candidates if c.lower() in on_disk), None)
        if actual is None:
            problems.append(f"{html_rel}: {ref!r} not found in the deploy folder")
        elif actual in uploads:
            problems.append(f"{html_rel}: {ref!r} differs in case from {actual!r} "
                            "(Netlify paths are case-sensitive)")
        else:
            problems.append(f"{html_rel}: {ref!r} points to {actual!r}, which would not be uploaded")
    return problems


def project_root_signs(folder: Path) -> list[str]:
    """Signs that the folder is a source tree, not a built output folder.

    `netlify deploy --dir=.` from a repository root publishes source files
    next to the site; deploy the build output instead.
    """
    signs: list[str] = []
    if (folder / ".git").exists():
        signs.append("folder is a Git repository root; deploy the built output folder instead")
    pkg = folder / "package.json"
    if pkg.is_file():
        data = None
        try:
            # utf-8-sig: npm accepts a UTF-8 BOM; anything else that fails to
            # decode or parse (UTF-16, a missing brace) is reported, not passed.
            data = json.loads(pkg.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            data = None
        if not isinstance(data, dict):
            signs.append("package.json unreadable; confirm this is a build output folder")
            return signs
        scripts = data.get("scripts")
        if isinstance(scripts, dict) and any(
                name == "build" or name.startswith("build:") for name in scripts):
            signs.append("package.json has a build script; deploy its output folder "
                         "(for example dist/ or build/), not the source folder")
    return signs


def run(folder: Path, route: str, project_root: Path | None) -> dict:
    folder = folder.resolve()
    folder_is_root = project_root is None or project_root.resolve() == folder
    uploads: list[str] = []
    risky: list[str] = []
    on_disk: dict[str, str] = {}
    symlinks: list[str] = []
    for path in sorted(folder.rglob("*")):
        link = path.is_symlink()
        if not path.is_file() and not link:
            continue
        rel = PurePosixPath(path.relative_to(folder).as_posix())
        if link and route == "cli":
            # `netlify deploy --dir` leaves symbolic links out, so a link is not
            # an upload; a page that needs it is reported by check_refs below.
            # The mcp route is not known to do the same, so there a link to a
            # file still counts as an upload and is still checked by name.
            if path.is_file():
                on_disk.setdefault(rel.as_posix().lower(), rel.as_posix())
            if would_upload(rel, route, folder_is_root):
                symlinks.append(rel.as_posix())
            continue
        if not path.is_file():
            continue
        on_disk.setdefault(rel.as_posix().lower(), rel.as_posix())
        if not would_upload(rel, route, folder_is_root):
            continue
        uploads.append(rel.as_posix())
        reason = risky_reason(rel.name) or agent_work_reason(rel)
        if reason:
            risky.append(f"{rel.as_posix()} ({reason})")
    problems: list[str] = []
    upload_set = set(uploads)
    if "index.html" not in upload_set:
        problems.append("index.html is missing at the top of the deploy folder")
    problems.extend(project_root_signs(folder))
    for item in risky:
        problems.append(f"would upload {item}")
    for rel in uploads:
        if rel.lower().endswith((".html", ".htm")):
            problems.extend(check_refs(folder, rel, upload_set, on_disk))
            problems.extend(check_css_urls(folder, rel))
        elif rel.lower().endswith(".css"):
            problems.extend(check_css_urls(folder, rel))
    if not uploads:
        problems.append("no files would be uploaded")
    return {"folder": str(folder), "route": route, "upload_count": len(uploads),
            "uploads": uploads, "symlinks": symlinks, "problems": problems}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Read-only check of a folder before deploying it to Netlify.")
    ap.add_argument("folder", help="the folder you will pass to --dir or deployDirectory")
    ap.add_argument("--route", choices=["cli", "mcp"], default="cli",
                    help="cli = netlify deploy --dir (skips dotfiles); "
                         "mcp = @netlify/mcp deploy-site (uploads dotfiles)")
    ap.add_argument("--project-root",
                    help="project root, when the deploy folder is a subfolder (affects node_modules)")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    ap.add_argument("--list", action="store_true", help="also print every file that would upload")
    args = ap.parse_args(argv)
    folder = Path(args.folder)
    if not folder.is_dir():
        print(f"error: not a folder: {folder}", file=sys.stderr)
        return 2
    root = Path(args.project_root) if args.project_root else None
    result = run(folder, args.route, root)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"folder={result['folder']} route={result['route']} files={result['upload_count']}")
        if args.list:
            for rel in result["uploads"]:
                print(f"  upload {rel}")
        for rel in result["symlinks"]:
            print(f"NOTE symbolic link, not uploaded by this route: {rel} "
                  "(copy the real file in if the site needs it)")
        for problem in result["problems"]:
            print(f"PROBLEM {problem}")
        print("RESULT ok" if not result["problems"] else f"RESULT problems={len(result['problems'])}")
    return 0 if not result["problems"] else 1


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_NETLIFY_DEPLOY_SCRIPTS_CHECK_DEPLOY_FOLDER_PY_E0D7ED5427

# netlify-deploy/tests/test_check_deploy_folder.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/netlify-deploy/tests/test_check_deploy_folder.py")"
cat > "{{SYNC_ROOT}}/skills/netlify-deploy/tests/test_check_deploy_folder.py" <<'AGENT_LAZYPACK_NETLIFY_DEPLOY_TESTS_TEST_CHECK_DEPLOY_FOLDER_PY_7EDAAFA9B6'
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_deploy_folder as cdf  # noqa: E402


def write(root: Path, rel: str, text: str = "x") -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def run_main(*args):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = cdf.main(list(args))
    return code, out.getvalue(), err.getvalue()


class CheckDeployFolderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_clean_static_site_passes(self):
        write(self.root, "index.html",
              '<link href="css/a.css"><img src="/img/b.png" srcset="img/b.png 1x, img/c.png 2x">'
              '<a href="about">x</a><a href="https://example.com">y</a><a href="#top">z</a>')
        write(self.root, "css/a.css")
        write(self.root, "img/b.png")
        write(self.root, "img/c.png")
        write(self.root, "about.html")
        code, out, _ = run_main(str(self.root))
        self.assertEqual(code, 0, out)
        self.assertIn("RESULT ok", out)

    def test_missing_index_is_a_problem(self):
        write(self.root, "page.html")
        code, out, _ = run_main(str(self.root))
        self.assertEqual(code, 1)
        self.assertIn("index.html is missing", out)

    def test_cli_route_skips_dotfiles_but_uploads_backend_files(self):
        write(self.root, "index.html")
        write(self.root, ".env", "SECRET=1")
        write(self.root, "sub/.env.local", "SECRET=1")
        write(self.root, "apps-script/Code.gs")
        write(self.root, "credentials.json")
        write(self.root, "server.key")
        write(self.root, "_redirects", "/* /index.html 200")
        write(self.root, "node_modules/x/a.js")
        result = cdf.run(self.root, "cli", None)
        self.assertEqual(sorted(result["uploads"]),
                         ["apps-script/Code.gs", "credentials.json", "index.html", "server.key"])
        joined = "\n".join(result["problems"])
        self.assertIn("Code.gs", joined)
        self.assertIn("credentials.json", joined)
        self.assertIn("server.key", joined)
        self.assertNotIn(".env", joined)

    def test_cli_keeps_node_modules_when_folder_is_not_project_root(self):
        write(self.root, "dist/index.html")
        write(self.root, "dist/node_modules/x/a.js")
        result = cdf.run(self.root / "dist", "cli", self.root)
        self.assertIn("node_modules/x/a.js", result["uploads"])

    def test_cli_keeps_well_known(self):
        write(self.root, "index.html")
        write(self.root, ".well-known/security.txt")
        result = cdf.run(self.root, "cli", None)
        self.assertIn(".well-known/security.txt", result["uploads"])

    def test_mcp_route_uploads_dotfiles_except_top_level_env(self):
        write(self.root, "index.html")
        write(self.root, ".env", "SECRET=1")
        write(self.root, ".env.local", "SECRET=1")
        write(self.root, "sub/.env", "SECRET=1")
        write(self.root, ".clasp.json", "{}")
        write(self.root, "node_modules/x/a.js")
        write(self.root, "sub/node_modules/y/b.js")
        write(self.root, ".netlify/state.json", "{}")
        write(self.root, "deploy-123.zip")
        result = cdf.run(self.root, "mcp", None)
        ups = result["uploads"]
        self.assertNotIn(".env", ups)
        self.assertIn(".env.local", ups)
        self.assertIn("sub/.env", ups)
        self.assertIn(".clasp.json", ups)
        self.assertNotIn("node_modules/x/a.js", ups)
        self.assertIn("sub/node_modules/y/b.js", ups)
        self.assertNotIn(".netlify/state.json", ups)
        self.assertNotIn("deploy-123.zip", ups)
        joined = "\n".join(result["problems"])
        self.assertIn(".env.local", joined)
        self.assertIn(".clasp.json", joined)

    def test_broken_and_local_references(self):
        write(self.root, "index.html",
              '<script src="js/missing.js"></script>'
              '<img src="../outside.png">'
              '<img src="file:///Users/me/pic.png">'
              '<img src="C:\\Users\\me\\pic.png">'
              '<img src="/Users/me/pic.png">')
        code, out, _ = run_main(str(self.root))
        self.assertEqual(code, 1)
        self.assertIn("js/missing.js", out)
        self.assertIn("outside the deploy folder", out)
        self.assertIn("file://", out)
        self.assertEqual(out.count("local disk path"), 2)

    def test_directory_reference_needs_index(self):
        write(self.root, "index.html", '<a href="lesson/">x</a><a href="empty/">y</a>')
        write(self.root, "lesson/index.html")
        (self.root / "empty").mkdir()
        result = cdf.run(self.root, "cli", None)
        joined = "\n".join(result["problems"])
        self.assertNotIn("lesson/", joined)
        self.assertIn("empty/", joined)

    def test_links_to_files_that_will_not_upload_fail(self):
        write(self.root, "index.html",
              '<link href=".hidden/a.css"><script src="node_modules/x/a.js"></script>'
              '<a href="_headers">h</a>')
        write(self.root, ".hidden/a.css")
        write(self.root, "node_modules/x/a.js")
        write(self.root, "_headers")
        code, out, _ = run_main(str(self.root))
        self.assertEqual(code, 1, out)
        self.assertEqual(out.count("which would not be uploaded"), 3, out)

    def test_mcp_route_accepts_link_to_dotfolder_it_uploads(self):
        write(self.root, "index.html", '<link href=".hidden/a.css">')
        write(self.root, ".hidden/a.css")
        result = cdf.run(self.root, "mcp", None)
        self.assertEqual(result["problems"], [])

    def test_case_mismatch_fails(self):
        write(self.root, "index.html", '<img src="img/Pic.PNG"><img src="img/ok.png">')
        write(self.root, "Img/pic.png")
        result = cdf.run(self.root, "cli", None)
        joined = "\n".join(result["problems"])
        self.assertIn("img/Pic.PNG", joined)
        self.assertIn("case", joined)
        self.assertIn("img/ok.png", joined)

    def test_index_html_case_matters(self):
        write(self.root, "Index.html")
        result = cdf.run(self.root, "cli", None)
        self.assertIn("index.html is missing at the top of the deploy folder",
                      result["problems"])

    def test_risky_names_any_case_and_extra_patterns(self):
        write(self.root, "index.html")
        for name in ["Credentials.JSON", "SERVER.KEY", "secrets.json", ".npmrc"]:
            write(self.root, name)
        joined = "\n".join(cdf.run(self.root, "mcp", None)["problems"])
        for name in ["Credentials.JSON", "SERVER.KEY", "secrets.json", ".npmrc"]:
            self.assertIn(name, joined)
        cli = "\n".join(cdf.run(self.root, "cli", None)["problems"])
        self.assertNotIn(".npmrc", cli)  # dotfile: the CLI does not upload it
        self.assertIn("SERVER.KEY", cli)

    def test_project_working_files_are_problems(self):
        write(self.root, "index.html")
        write(self.root, "AGENTS.md", "rules")
        write(self.root, "docs/Handoff.md", "state")
        write(self.root, "CLAUDE.md", "@AGENTS.md")
        write(self.root, "100_Todo/drafts/a.md")
        write(self.root, "site/000_Agent/skills/x/SKILL.md")
        write(self.root, "notes/handoff-guide.md")      # a similar name is not the file
        write(self.root, "agents/index.html")           # a folder called agents is fine
        code, out, _ = run_main(str(self.root))
        self.assertEqual(code, 1, out)
        for line in ("would upload AGENTS.md (agent rule file)",
                     "would upload CLAUDE.md (agent rule file)",
                     "would upload docs/Handoff.md (project handoff notes)",
                     "would upload 100_Todo/drafts/a.md (inside 100_Todo/, drafts and task folder)",
                     "would upload site/000_Agent/skills/x/SKILL.md (inside 000_Agent/, agent working folder)"):
            self.assertIn(line, out)
        self.assertNotIn("handoff-guide.md", out)
        self.assertNotIn("agents/index.html", out)
        self.assertIn("RESULT problems=5", out)

    def test_more_secret_file_names(self):
        write(self.root, "index.html")
        risky = ["serviceAccountKey.json", "proj-firebase-adminsdk-ab12.json", "service_account.json",
                 "id_ed25519", "id_ecdsa", "deploy.ppk", "cert.pfx", "backup.sql", "dump.SQL.gz",
                 "site.dump", "data.sqlite3"]
        fine = ["id_ed25519.pub", "id_rsa.pub", "id_card.png", "account.json", "services.html",
                "sql-tutorial.html", "admin.html"]
        for name in risky + fine:
            write(self.root, name)
        for route in ("cli", "mcp"):
            joined = "\n".join(cdf.run(self.root, route, None)["problems"])
            for name in risky:
                self.assertIn("would upload %s (" % name, joined, route)
            for name in fine:
                self.assertNotIn("would upload %s" % name, joined, route)

    def test_password_file_and_nested_git_folder_on_the_route_that_uploads_them(self):
        write(self.root, "index.html")
        write(self.root, ".htpasswd", "user:hash")
        write(self.root, ".git-credentials", "https://user:pw@host")
        write(self.root, "sub/.git/config", "[remote \"origin\"]")
        write(self.root, "sub/.git/objects/ab/cdef")
        write(self.root, "sub/.gitignore", "node_modules")
        code, out, _ = run_main(str(self.root))                 # cli skips dot names
        self.assertEqual(code, 0, out)
        code, out, _ = run_main(str(self.root), "--route", "mcp")
        self.assertEqual(code, 1, out)
        self.assertIn("would upload .htpasswd (site password file)", out)
        self.assertIn("would upload .git-credentials (saved Git login)", out)
        self.assertIn("would upload sub/.git/config (inside a .git/ folder, Git history and remote addresses)", out)
        self.assertIn("would upload sub/.git/objects/ab/cdef (inside a .git/ folder", out)
        self.assertNotIn(".gitignore", out)

    def test_saved_copies_of_risky_files_and_database_side_files(self):
        # second re-check, 2026-12-30: a renamed copy is the same material
        write(self.root, "index.html")
        flagged = {"firebase-adminsdk.json.bak": "copy of a service account key",
                   "server.key~": "copy of a private key",
                   "dump.sql.orig": "copy of a database dump",
                   "credentials.json.bak.old": "copy of a credential file",
                   "db.sqlite-wal": "database side file",
                   "app.db-journal": "database side file",
                   "x.git/config": "inside x.git/, a Git folder under another name",
                   "handoff-2026.md": "copy of project handoff notes",
                   "HANDOFF_2026-12-30.md": "copy of project handoff notes"}
        fine = ["notes.bak", "photo.old", "keynote.html", "wal.html", "digit/config", "handoff-guide.md", "handoff-2026.html"]
        for name in list(flagged) + fine:
            write(self.root, name)
        joined = "\n".join(cdf.run(self.root, "cli", None)["problems"])
        for name, reason in flagged.items():
            self.assertIn("would upload %s (%s)" % (name, reason), joined)
        for name in fine:
            self.assertNotIn("would upload %s" % name, joined)

    def test_dot_copies_and_git_file_on_the_route_that_uploads_them(self):
        write(self.root, "index.html")
        write(self.root, ".htpasswd.bak", "user:hash")
        write(self.root, "sub/.env.old", "A=1")
        write(self.root, "sub/.git", "gitdir: ../.git/modules/sub")
        joined = "\n".join(cdf.run(self.root, "mcp", None)["problems"])
        self.assertIn("would upload .htpasswd.bak (copy of a site password file)", joined)
        self.assertIn("would upload sub/.env.old (environment file)", joined)
        self.assertIn("would upload sub/.git (a .git file", joined)
        self.assertEqual(cdf.run(self.root, "cli", None)["problems"], [])   # the cli route skips dot names

    def test_memory_file_and_copies_of_working_files(self):
        write(self.root, "index.html")
        flagged = ["MEMORY.md", "HANDOFF.md.bak", "AGENTS.md~", "docs/CLAUDE.md.bak.20261230-010101",
                   "HANDOFF (1).md", "Memory.bak.md", "agents.override.old.md",
                   "100_todo.bak/backlog.md", "000_Agent-old/skills/a.md", "100_Todo (1)/b.md"]
        fine = ["memory.html", "memory-game.md", "handoff-guide.md", "agents.html", "claude.mdx.html",
                "100_todos/c.md", "memories/d.md", "handoffs.md"]
        for name in flagged + fine:
            write(self.root, name)
        joined = "\n".join(cdf.run(self.root, "cli", None)["problems"])
        for name in flagged:
            self.assertIn("would upload %s (" % name, joined)
        for name in fine:
            self.assertNotIn("would upload %s" % name, joined)
        self.assertIn("would upload MEMORY.md (agent memory file)", joined)
        self.assertIn("would upload HANDOFF.md.bak (copy of project handoff notes)", joined)
        self.assertIn("would upload 100_todo.bak/backlog.md (inside 100_todo.bak/, copy of a drafts and task folder)", joined)

    def test_stylesheet_url_from_local_disk(self):
        write(self.root, "index.html", '<link href="css/a.css"><div style="background:url(file:///C:/x.png)"></div>')
        write(self.root, "css/a.css", "body{background:url(/Users/me/pic.png)}\n"
                                       ".a{background:url('../img/ok.png')} .b{background:url(\"C:\\pics\\b.png\")}\n"
                                       ".c{background:url(https://cdn.example.test/c.png)} .d{background:url(data:image/png;base64,AAAA)}")
        code, out, _ = run_main(str(self.root))
        self.assertEqual(code, 1, out)
        self.assertIn("css/a.css: url() points at a local disk path '/Users/me/pic.png'", out)
        self.assertIn("css/a.css: url() points at a local disk path 'C:\\\\pics\\\\b.png'", out)
        self.assertIn("index.html: url() is a file:// link 'file:///C:/x.png'", out)
        self.assertIn("RESULT problems=3", out)

    def test_agent_settings_folders_matter_on_the_route_that_uploads_them(self):
        write(self.root, "index.html")
        write(self.root, ".claude/settings.local.json", "{}")
        write(self.root, "sub/.codex/config.toml", "x = 1")
        code, out, _ = run_main(str(self.root))                 # cli skips dot folders
        self.assertEqual(code, 0, out)
        code, out, _ = run_main(str(self.root), "--route", "mcp")
        self.assertEqual(code, 1, out)
        self.assertIn("would upload .claude/settings.local.json (inside .claude/, agent settings folder)", out)
        self.assertIn("would upload sub/.codex/config.toml (inside .codex/, agent settings folder)", out)

    def test_srcset_with_tabs_and_newlines(self):
        write(self.root, "index.html", '<img srcset="a.png\t1x,\nb.png\t2x">')
        write(self.root, "a.png")
        write(self.root, "b.png")
        result = cdf.run(self.root, "cli", None)
        self.assertEqual(result["problems"], [])

    def test_root_and_parent_references(self):
        write(self.root, "index.html")
        write(self.root, "lesson/page.html", '<a href="/">home</a><a href="../index.html">up</a>'
              '<a href="../../x.html">out</a>')
        joined = "\n".join(cdf.run(self.root, "cli", None)["problems"])
        self.assertNotIn("'/'", joined)
        self.assertNotIn("../index.html", joined)
        self.assertIn("../../x.html", joined)
        self.assertIn("outside", joined)

    def test_repository_root_is_flagged(self):
        write(self.root, "index.html")
        (self.root / ".git").mkdir()
        write(self.root, "package.json", '{"scripts": {"build": "vite build"}}')
        joined = "\n".join(cdf.run(self.root, "cli", None)["problems"])
        self.assertIn("Git repository root", joined)
        self.assertIn("build script", joined)

    def test_package_json_without_build_is_fine(self):
        write(self.root, "index.html")
        write(self.root, "package.json", '{"scripts": {"start": "serve ."}}')
        self.assertEqual(cdf.run(self.root, "cli", None)["problems"], [])
        write(self.root, "package.json", '{"name": "x"}')
        self.assertEqual(cdf.run(self.root, "cli", None)["problems"], [])
        # a UTF-8 BOM is accepted by npm, so it must parse here too
        (self.root / "package.json").write_bytes(b'\xef\xbb\xbf{"scripts": {"start": "x"}}')
        self.assertEqual(cdf.run(self.root, "cli", None)["problems"], [])

    def test_unreadable_package_json_is_a_problem(self):
        write(self.root, "index.html")
        unreadable = "package.json unreadable; confirm this is a build output folder"
        for content in ['{"scripts": {"build": "vite build"}', "not json", "[1, 2]"]:
            write(self.root, "package.json", content)
            self.assertIn(unreadable, cdf.run(self.root, "cli", None)["problems"], content)
        (self.root / "package.json").write_text('{"scripts": {"build": "x"}}', encoding="utf-16")
        self.assertIn(unreadable, cdf.run(self.root, "cli", None)["problems"])

    def test_package_json_without_read_permission(self):
        import os
        write(self.root, "index.html")
        pkg = self.root / "package.json"
        pkg.write_text('{"scripts": {"build": "x"}}', encoding="utf-8")
        os.chmod(pkg, 0)
        try:
            if os.access(pkg, os.R_OK):  # e.g. running as root
                self.skipTest("file stays readable for this user")
            code, out, err = run_main(str(self.root))
        finally:
            os.chmod(pkg, 0o644)
        self.assertEqual(code, 1)
        self.assertIn("package.json unreadable", out)
        self.assertNotIn("Traceback", err)

    def test_build_variants_count_as_build_script(self):
        write(self.root, "index.html")
        for scripts in ['{"build:prod": "x"}', '{"build": "x"}', '{"build:css": "x", "start": "y"}']:
            write(self.root, "package.json", '{"scripts": %s}' % scripts)
            joined = "\n".join(cdf.run(self.root, "cli", None)["problems"])
            self.assertIn("build script", joined, scripts)
        write(self.root, "package.json", '{"scripts": {"prebuild": "x", "rebuild": "y"}}')
        self.assertEqual(cdf.run(self.root, "cli", None)["problems"], [])

    def test_json_output_and_usage_error(self):
        write(self.root, "index.html")
        code, out, _ = run_main(str(self.root), "--json", "--route", "mcp")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["route"], "mcp")
        self.assertEqual(data["uploads"], ["index.html"])
        code, _, err = run_main(str(self.root / "nope"))
        self.assertEqual(code, 2)
        self.assertIn("not a folder", err)

    def test_symbolic_links_are_not_counted_as_uploads_on_the_cli_route(self):
        other = tempfile.TemporaryDirectory()
        self.addCleanup(other.cleanup)
        outside = Path(other.name)
        (outside / "notes.txt").write_text("x", encoding="utf-8")
        write(self.root, "index.html", "<p>hi</p>")
        write(self.root, "real.txt")
        (self.root / "linked.txt").symlink_to(outside / "notes.txt")
        (self.root / "credentials.json").symlink_to(outside / "notes.txt")
        code, out, _ = run_main(str(self.root), "--list")
        self.assertEqual(code, 0, out)
        self.assertIn("files=2", out)
        self.assertIn("upload real.txt", out)
        self.assertNotIn("upload linked.txt", out)
        self.assertIn("NOTE symbolic link, not uploaded by this route: linked.txt", out)
        self.assertNotIn("would upload credentials.json", out)
        result = cdf.run(self.root, "cli", None)
        self.assertEqual(result["symlinks"], ["credentials.json", "linked.txt"])

    def test_page_that_needs_a_symbolic_link_fails_and_mcp_route_still_counts_it(self):
        write(self.root, "index.html", '<img src="pic.png">')
        write(self.root, "real.png")
        (self.root / "pic.png").symlink_to(self.root / "real.png")
        (self.root / "credentials.json").symlink_to(self.root / "real.png")
        code, out, _ = run_main(str(self.root))
        self.assertEqual(code, 1, out)
        self.assertIn("'pic.png' points to 'pic.png', which would not be uploaded", out)
        code, out, _ = run_main(str(self.root), "--route", "mcp", "--list")   # not loosened there
        self.assertEqual(code, 1, out)
        self.assertIn("upload pic.png", out)
        self.assertIn("would upload credentials.json", out)
        self.assertNotIn("NOTE symbolic link", out)

    def test_empty_folder(self):
        code, out, _ = run_main(str(self.root))
        self.assertEqual(code, 1)
        self.assertIn("no files would be uploaded", out)

    def test_read_only(self):
        write(self.root, "index.html", '<img src="a.png">')
        before = sorted((p.as_posix(), p.stat().st_mtime_ns) for p in self.root.rglob("*"))
        run_main(str(self.root), "--list")
        after = sorted((p.as_posix(), p.stat().st_mtime_ns) for p in self.root.rglob("*"))
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_NETLIFY_DEPLOY_TESTS_TEST_CHECK_DEPLOY_FOLDER_PY_7EDAAFA9B6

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
  printf '%s\n' "netlify-deploy：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "netlify-deploy：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "netlify-deploy：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "netlify-deploy：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/netlify-deploy/SKILL.md" && echo "netlify-deploy installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
