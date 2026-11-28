# 41-Clasp + Apps Script Skill 安裝

> 版本：2026-08-13
> 定位：用官方 clasp v3 安全管理 Google Apps Script 的既有專案、新專案、原始碼、manifest、push 與 Web App deployment。

## 為什麼新增獨立 Item

舊版 Item 28 將 Clasp、GAS 與 Netlify 串成一條流程，但 Apps Script 並不只服務 Netlify。本 Item 將 GAS 的雲端原始碼與部署操作抽成 `clasp-setup`；Item 28 則專注 Netlify 前端與交接邊界。

## 來源比較與吸收結果

- 社群來源：[mathruffian-dot/clasp-gas-skill](https://github.com/mathruffian-dot/clasp-gas-skill)
- 檢視 commit：`da34a6a6e17ffdc210707c39914adaab99c6c7c7`（2026-08-09）。
- 保留：既有專案 clone／pull、Apps Script Web App 操作、deployment ID 與可選 MCP 提示。
- 改寫：使用 clasp v3 正式指令 `create-script`、`clone-script`、`create-deployment`、`list-deployments`、`update-deployment`、`open-web-app`。
- 不吸收：只寫 `~/.claude/skills`、`~/.agents/skills` 的安裝方式、「Node 22+」固定值、個人 Gmail 預設、直接組合 `/macros/s/<id>/exec` URL，以及將實驗性 MCP 當預設。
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

```bash
npx -y @google/clasp@latest login
npx -y @google/clasp@latest show-authorized-user --json
```

`login` 會改變本機 OAuth 狀態，必須先說明帳號與 consent 邊界。回報只說明已／未授權，不回傳 email 或 raw JSON。

### 既有線上專案

```bash
npx -y @google/clasp@latest clone-script "<script-id-or-url>" --rootDir "<source-dir>"
```

已有本機 `.clasp.json` 時，先核對 target、Git 狀態與本地變更；`pull` 會寫入本機，不覆蓋未保存的修改。

### 新專案

```bash
npx -y @google/clasp@latest create-script --type standalone --title "<title>"
npx -y @google/clasp@latest create-script --type sheets --title "<title>"
npx -y @google/clasp@latest create-script --title "<title>" --parentId "<drive-file-id>"
```

`--type sheets|docs|slides|forms` 會新建 container 與 bound script；要綁定既有 Drive 檔案時，使用 `--parentId` 的 standalone 路線。clasp v3 help 文字雖提到 web app／API，實際實作不接受 `--type webapp|api`；Web App 要建 standalone project，再部署對應 entry point。

### Push 安全閘門

Clasp push 是整個線上專案的來源同步，不是單檔 patch。執行前要核對 `.clasp.json`、`.claspignore`、Git／備份基線與實際上傳清單：

```bash
npx -y @google/clasp@latest show-file-status --json
npx -y @google/clasp@latest push
```

不為繞過 mismatch 直接使用 `push --force`。

### Web App deployment

```bash
npx -y @google/clasp@latest create-deployment --description "<description>"
npx -y @google/clasp@latest list-deployments
npx -y @google/clasp@latest --json open-web-app "<deployment-id>"
npx -y @google/clasp@latest update-deployment "<deployment-id>" --description "<description>"
```

以 `open-web-app` 回傳 URL；不將 script ID 當 deployment ID，不手動拼接 `/exec` URL。如要保留原 URL，更新已確認 deployment，不反覆新建。

## 可選實驗性 MCP

Clasp v3 提供 `mcp`，但預設維持 CLI-first。只在使用者明確要求安裝或評估 MCP 時，才先檢查當前 CLI help、工具清單、Agent 原生設定與寫入範圍。不以 MCP 取代本機 Google Workspace MCP 的 Gmail／Drive／Calendar 路由。

## 安全邊界

- `.clasprc.json` 是 OAuth 憑證檔，Unix-like 環境建議權限 `600`；只檢查 metadata，不顯示內容。
- 不把 `.clasprc.json`、OAuth code／refresh token、custom OAuth client、`.env`、script ID 或 secret-bearing log 寫入 repo、LazyPack、Obsidian 或對話摘要。
- 公開 Web App、`ANYONE_ANONYMOUS`、執行身分與敏感資料上傳必須逐案確認。
- 每次云端寫入都回報專案 target、實際檔案清單、deployment ID、API 返回 URL 與低風險端到端驗證。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`clasp-setup`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- clasp-setup ----
mkdir -p "{{SYNC_ROOT}}/skills/clasp-setup"
# clasp-setup/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/SKILL.md" <<'AGENT_LAZYPACK_CLASP_SETUP_SKILL_MD_0E95F5A366'
---
name: clasp-setup
description: "觸發：Apps Script、clasp、GAS Web App、把試算表做成網頁表單；用 clasp 連線、推送、部署與排錯。"
metadata:
  short-description: Safe clasp v3 and Apps Script workflow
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
- Treat the CLI channel and Google OAuth credential as separate decisions. The
  skill needs no API key.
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
  status, file status, project lists, and deployment lists.
- `login`, `create-script`, `push`, `create-deployment`, `update-deployment`,
  `delete-script`, and `delete-deployment` change credentials or cloud state.
  State the target and wait for explicit authorization before running them.
- Clasp push replaces the online project content as a whole; it is not an
  atomic per-file patch. Before every push, verify the target project, review
  `show-file-status --json`, confirm `.claspignore`, and preserve a recoverable
  baseline in Git or a timestamped backup.
- `push --force` only skips clasp's confirmation before it overwrites the
  remote `appsscript.json`. In an Agent terminal (no TTY) a changed manifest
  without `--force` makes clasp print `Skipping push.` and exit 0 with nothing
  uploaded; with `--json` it prints nothing at all. Show the user the manifest
  diff, and add `--force` only after they approve that manifest and file set.
- clasp v3 prints its own validation errors (`Deployment ID is required.`,
  `No web app entry point found.`, `Project file already exists.`,
  `Invalid script type ...`) and still exits 0. Judge every clasp step by its
  output or the expected `--json` fields, never by the exit code alone. Pipe
  the file-status, push, and open-web-app output through
  `scripts/clasp_output_check.py` (see Edit And Push); it exits non-zero on
  these cases.
- Do not add time-driven or other installable triggers (`ScriptApp.newTrigger`)
  unless the user asked for them; they keep running under the owner's account
  after the session ends.
- Never expose or commit `.clasprc.json`, OAuth codes, refresh tokens, custom
  OAuth client files, `.env`, or secret-bearing logs. The auth file should be
  readable only by its owner, normally mode `600` on Unix-like systems.
- `.clasp.json` identifies the target script. Do not overwrite an existing file
  or print its script ID unnecessarily.
- Never make a Web App public or use `ANYONE_ANONYMOUS` without confirming the
  data sensitivity, execution identity, and intended audience. Use the least
  broad Apps Script and OAuth permissions that satisfy the project.
- Do not upload identifiable or sensitive data merely because Apps Script or a
  Sheet is convenient. Follow the requesting project's data and privacy rules.

## Workflow Selector

1. Audit or install readiness: run only the preflight checks below.
2. Existing online project with no local checkout: use `clone-script` after the
   user identifies the project and destination.
3. Existing local clasp project: inspect `.clasp.json`, Git state, local files,
   and the intended remote before deciding whether to pull or push.
4. New Apps Script project: confirm the empty target folder and project type,
   then use `create-script`.
5. Web App deployment: validate `doGet` or `doPost`, manifest access settings,
   deployment target, and test data before deploying.
6. Netlify external frontend: complete steps 1-5 here, then hand off only the
   verified Web App URL and HTTP contract to `netlify-deploy`.

Read `references/clasp-v3-workflow.md` for the detailed v3 commands, deployment
sequence, compatibility-alias and breaking-change matrix, and error map.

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

Explain that Google opens a browser, state which account should be selected,
and let the user complete consent:

```bash
npx -y @google/clasp@latest login
npx -y @google/clasp@latest show-authorized-user --json
```

- In a remote or headless environment, use `login --no-localhost` and wait for
  the user to complete the displayed flow.
- Summarize login as authorized/not authorized and, when useful, Google-provided
  or custom client. Do not echo the email address or raw JSON unless requested.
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
3. If no local project exists, clone into the confirmed destination:

```bash
npx -y @google/clasp@latest clone-script "<script-id-or-url>" --rootDir "<source-dir>"
```

4. Before `pull`, check Git status or create a timestamped backup because pull
   writes local files. Do not overwrite uncommitted local work.
5. After pull or clone, inspect `appsscript.json`, `.claspignore`, and the exact
   files that belong to Apps Script.

## New Project

Confirm that the folder has no `.clasp.json`, then choose the project type:

```bash
npx -y @google/clasp@latest create-script --type standalone --title "<title>"
npx -y @google/clasp@latest create-script --type sheets --title "<title>"
npx -y @google/clasp@latest create-script --title "<title>" --parentId "<drive-file-id>"
```

Use `--parentId` without a container `--type` to bind the script to an existing
supported Drive file; the ID is the long segment between `/d/` and `/edit` in
that file's URL. Use `--type sheets|docs|slides|forms` when clasp should create
a new container and its bound script; a container `--type` always creates a new
file and silently ignores `--parentId`. `--type webapp` and `--type api` are
accepted but only create a standalone script and print a tip; they neither
configure the manifest nor deploy, so prefer `standalone` and set `webapp` or
`executionApi` in `appsscript.json` explicitly.
Creation is a cloud write and requires confirmation.

## Edit And Push

1. Keep only intended Apps Script sources and `appsscript.json` in the push set.
   Use `.claspignore` to exclude frontend builds, `.env`, credentials, local
   output, tests that should not run server-side, and unrelated project files.
   A custom `.claspignore` replaces clasp's default rules, including their
   `node_modules/**` and `.git/**` exclusions. Start it with `**/**` and
   re-include only the intended files (`!appsscript.json`, `!**/*.gs`,
   `!**/*.html`); otherwise every local `.js`, `.ts`, or `.html` file that the
   custom rules do not exclude is pushed.
2. For HTML served by this same project through `HtmlService` (for example
   `Code.gs` plus `index.html`), call server functions with
   `google.script.run` and its success and failure handlers. Do not `fetch` the
   project's own `/exec` URL from that page: it runs on a separate sandbox
   origin, so CORS preflight, redirects, and sign-in make the call unreliable.
   An external frontend is the HTTP-contract case owned by `netlify-deploy`.
3. Run relevant lint or tests, then review the local Git diff.
4. Inspect the exact upload set; `filesToPush` is what will replace the remote
   project and `untrackedFiles` is what stays local. Run the commands from the
   Apps Script project folder with `CHECK` set to this skill's checker (shared
   path `{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py`):

```bash
npx -y @google/clasp@latest show-file-status --json 2>&1 | python3 "$CHECK" file-status
```

   Exit 2 means clasp reported an error, or the push set is empty, lacks
   `appsscript.json`, or contains `node_modules` or `.git` paths; fix that
   (usually `.claspignore`) first. Files it lists under "confirm with
   the user" (build, test, or frontend paths) need an explicit yes.
5. Confirm the target project and upload set with the user. If
   `appsscript.json` changed, show that diff too.
6. Push without force first:

```bash
npx -y @google/clasp@latest push 2>&1 | python3 "$CHECK" push
```

7. Exit 0 lists the pushed files, or says nothing differed. Exit 2 with
   `push skipped` means clasp printed `Skipping push.` and uploaded nothing
   because the manifest changed in a non-interactive session; repeat with
   `push --force` only after the user approved the manifest diff. Exit 1 means
   the output was not recognised; read it before reporting anything. Report
   the pushed file set. Do not deploy automatically just because push
   succeeded.

## Deploy A Web App

- Google requires a `doGet(e)` or `doPost(e)` function returning `HtmlOutput` or
  `TextOutput` for a Web App.
- Review the `webapp` manifest resource, especially `executeAs` and `access`.
  Confirm public access and owner-execution implications before deployment.
- Use explicit v3 command names:

```bash
npx -y @google/clasp@latest create-deployment --description "<description>"
npx -y @google/clasp@latest list-deployments
npx -y @google/clasp@latest --json open-web-app "<deployment-id>" 2>&1 | python3 "$CHECK" web-app-url
```

- To preserve an existing URL, update the confirmed deployment instead of
  creating another one:

```bash
npx -y @google/clasp@latest update-deployment "<deployment-id>" --description "<description>"
```

- Use the URL returned by `open-web-app`; never substitute `scriptId` for
  `deploymentId` or construct an `/exec` URL from `.clasp.json`.
- In an Agent terminal (no TTY) `open-web-app` does not open a browser. With
  `--json` it prints the `{"url": ...}` object and then a plain line
  `Open <url> in your browser to continue.`; the checker reads only the `url`
  field, prints it on exit 0, and rejects a non-`script.google.com` host or an
  owner-only `/dev` URL.
- The first run or first visit asks the owner to authorize the script's
  scopes, and an unverified personal project shows Google's "app isn't
  verified" screen. Before telling the user to continue through Advanced,
  confirm that their own account owns this project and that the listed scopes
  match what the code uses. If either is unclear, stop.
- If no Web App entry point exists, inspect `doGet`/`doPost`, manifest settings,
  and deployment type. Do not repeatedly create deployments.
- Test with a low-risk record or health route, remove test data when required,
  and ask the user to verify the real Sheet or expected result before declaring
  completion.

## Failure Handling

- Retry the same login or API error at most twice after applying a specific
  correction. Then stop and offer a browser/manual editor route or an admin
  action instead of looping.
- `User has not enabled the Apps Script API`: enable the account setting and
  wait briefly for propagation.
- `Invalid script type "<type>"`: use one of the types listed in that message
  (`standalone`, `sheets`, `docs`, `slides`, `forms`; `webapp` and `api` also
  create a standalone script). A standalone project can still be deployed as a
  Web App.
- `Skipping push.`: the manifest changed in a non-interactive session and
  nothing was uploaded; follow step 7 of Edit And Push.
- `Project file already exists.`: the folder already has `.clasp.json`; confirm
  whether it is the intended project instead of creating or cloning over it.
- `Deployment ID is required`: list deployments and pass the intended ID in
  non-interactive sessions.
- `No web app entry point found`: inspect Web App requirements and deployment
  configuration, and confirm the last push was not skipped (a skipped push
  leaves the old manifest online); do not assemble a URL manually.
- Local file or auth permission error: repair only the narrow npm cache or auth
  file boundary and retry after the active Agent reloads its permissions.

## Agent Execution Notes

- Shared steps: use the same `npx -y @google/clasp@latest` commands, OAuth boundary,
  project target, backup rule, file-status gate, `clasp_output_check.py`
  checks, write confirmation, and deployment verification in all three Agents.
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
  credential disclosure, intended project, exact push set, deployment ID, API-
  returned URL, and low-risk end-to-end result.

## References

- `references/clasp-v3-workflow.md`: command matrix, Web App deployment flow,
  error handling, and verification checklist.
- `references/agent-platform-notes.md`: three Agent discovery/permission notes
  and the optional experimental MCP route.
- `references/source-adaptation.md`: inspected source, official checks, retained
  ideas, and rejected assumptions.
- `scripts/clasp_output_check.py`: judges file-status, push, and open-web-app
  output by text (standard library only; reads stdin or `--input`, never calls
  clasp). Tests: `python3 -m unittest discover -s tests` in this folder.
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
approval of OAuth scopes.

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

```bash
node --version
npm --version
npm view @google/clasp@latest version engines --json
npx -y @google/clasp@latest --version
npx -y @google/clasp@latest --help
npx -y @google/clasp@latest show-authorized-user --json
npx -y @google/clasp@latest list-scripts --json
```

From npm 12, `npm view --json` always returns an array; read `version` and
`engines` from its first element.

Do not print raw authentication files. Reduce authorization output to the
minimum useful status.

## Project Lifecycle

### Existing Online Project

```bash
npx -y @google/clasp@latest clone-script "<script-id-or-url>" --rootDir "<source-dir>"
```

Use `pull` only after preserving uncommitted local work:

```bash
npx -y @google/clasp@latest pull
```

### New Project

```bash
npx -y @google/clasp@latest create-script --type standalone --title "<title>"
npx -y @google/clasp@latest create-script --type sheets --title "<title>"
npx -y @google/clasp@latest create-script --title "<title>" --parentId "<drive-file-id>"
```

Use `--type sheets|docs|slides|forms` to create a new container and bound
script; with a container type clasp ignores `--parentId` and always creates a
new file. Use `--parentId` with the standalone route to bind to an existing
supported Drive file. `--type webapp` and `--type api` are accepted, but they
only create a standalone script and print a tip; set the `webapp` or
`executionApi` manifest resource yourself and deploy the entry point afterward.
Any other value fails with `Invalid script type "<type>"`.

Never create over an existing `.clasp.json`.

### Push Gate

Clasp replaces the remote source set. Before push:

1. Verify the intended script and folder.
2. Preserve a recoverable Git or timestamped baseline.
3. Review `appsscript.json` and `.claspignore`.
4. Run lint/tests.
5. Run `show-file-status --json` and review every path in `filesToPush`.
6. Ask for confirmation, then run `push` without `--force`.
7. Read the push output. Without a TTY, a changed `appsscript.json` makes clasp
   print `Skipping push.` (nothing with `--json`) and exit 0 without uploading.
   `--force` only skips that manifest-overwrite confirmation; use it after the
   user approved the manifest diff.

```bash
# CHECK = this skill's scripts/clasp_output_check.py
npx -y @google/clasp@latest show-file-status --json 2>&1 | python3 "$CHECK" file-status
npx -y @google/clasp@latest push 2>&1 | python3 "$CHECK" push
```

A custom `.claspignore` replaces the default rules, including the
`node_modules/**` and `.git/**` exclusions. An allowlist form keeps the upload
set explicit:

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
  "webapp": {
    "executeAs": "USER_DEPLOYING",
    "access": "ANYONE"
  }
}
```

Choose values intentionally. `ANYONE_ANONYMOUS` exposes the endpoint without
login and requires explicit confirmation. Explicit `oauthScopes` should be the
least permissive set that supports the code.

Create or update a deployment:

```bash
npx -y @google/clasp@latest create-deployment --description "<description>"
npx -y @google/clasp@latest list-deployments
npx -y @google/clasp@latest update-deployment "<deployment-id>" --description "<description>"
```

Retrieve the Web App URL from the API-backed command:

```bash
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

| Signal | Meaning | Response |
|---|---|---|
| `admin_policy_enforced` | Workspace admin blocks the OAuth client | Stop; use an authorized account or request domain-admin allowlisting. |
| `User has not enabled the Apps Script API` | Account-level API switch is off or propagating | Enable it at Apps Script user settings, wait briefly, retry once. |
| `No credentials found` | Clasp has no usable local auth | Run user-controlled login; never paste credentials into project files. |
| `Deployment ID is required` | Non-interactive open omitted its target | Run `list-deployments`, select the intended ID, and retry explicitly. |
| `No web app entry point found` | The deployment is not exposed as a Web App | Check `doGet`/`doPost`, manifest access settings, and deployment type; also confirm the last push was not skipped. |
| `Skipping push.` | Manifest changed in a non-interactive session; nothing uploaded | Show the manifest diff; after approval rerun `push --force`. |
| `Invalid script type "<type>"` | `create-script --type` value is unknown | Use a listed type; prefer `standalone` plus an explicit manifest. |
| `Project file already exists.` | The folder already has `.clasp.json` | Confirm the intended project; do not create or clone over it. |
| npm cache `EPERM` | The Agent cannot write npm cache | Use a task-specific cache or narrowly grant the cache path. |
| auth-file `EPERM` | The Agent cannot refresh the local clasp credential | Narrowly grant the auth file, keep mode `600`, then reload the Agent. |

Exit codes are not a reliable signal: the validation messages above
(`Deployment ID is required`, `No web app entry point found`, `Skipping push.`,
`Invalid script type`, `Project file already exists.`) end with exit code 0,
while thrown errors such as `No credentials found.` and unknown commands end
with 1. Match on the printed message or the expected `--json` fields;
`scripts/clasp_output_check.py` does this for file-status, push, and
open-web-app and exits 2 on these messages.

After two failed attempts with the same error, stop and propose the manual Apps
Script editor or a specific admin action.

## Completion Checklist

- Clasp major version and Node engine contract were checked live.
- Authorization is confirmed without publishing account or token details.
- The intended script and local folder are unambiguous.
- Local changes and upload set were reviewed, and the push output (not its exit
  code) shows the files were pushed.
- Apps Script-hosted HTML calls the server through `google.script.run`.
- First-run authorization scopes were checked against the code before the user
  continued past any unverified-app screen.
- `.claspignore` excludes unrelated and secret-bearing files.
- Push/deployment received explicit authorization.
- Deployment ID and API-returned Web App URL are recorded safely.
- A low-risk end-to-end check passed and temporary records were removed.
- Netlify handoff, if any, contains only the verified URL and HTTP contract.
AGENT_LAZYPACK_CLASP_SETUP_REFERENCES_CLASP_V3_WORKFLOW_MD_4A67B38E4E

# clasp-setup/references/source-adaptation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/references/source-adaptation.md")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/references/source-adaptation.md" <<'AGENT_LAZYPACK_CLASP_SETUP_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40'
# Source Adaptation

## Inspected Sources

- Community source: `mathruffian-dot/clasp-gas-skill` (MIT).
- Source commit: `da34a6a6e17ffdc210707c39914adaab99c6c7c7`, first inspected
  2026-08-12; re-audited line by line at
  `d8b56933c9768b6591e5af95ff14676d1aeeff2b` on 2026-11-29.
- Official verification: `google/clasp` README, package metadata, current CLI
  help, and Google Apps Script manifest, authorization, and Web App guides.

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
- Rejected the blanket Node 22 requirement. The workflow checks live npm engine
  metadata instead of a fixed Node version.
- Rejected the blanket claim that v2 command names are unavailable. In the clasp v3
  command family, `create`, `clone`, `deploy`, `deployments`, `list`, `status`, and
  `undeploy` remain compatibility aliases. `login --status` is removed; older
  `open ...` and `apis enable|disable` shapes are separately restructured.
- Replaced "personal Gmail only" with a precise rule: managed Workspace accounts
  may work when their administrator allows the OAuth client; on
  `admin_policy_enforced`, stop and use an authorized route.
- Replaced blanket bans on names or personal data with project-specific data
  minimization and privacy controls.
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

## Distribution Decision

This is a standalone shared global skill. LazyPack Item 41 contains its complete
portable package. `netlify-deploy` retains only the external-frontend integration
boundary and refers Apps Script source/deployment work to this skill.
AGENT_LAZYPACK_CLASP_SETUP_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40

# clasp-setup/scripts/clasp_output_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/scripts/clasp_output_check.py" <<'AGENT_LAZYPACK_CLASP_SETUP_SCRIPTS_CLASP_OUTPUT_CHECK_PY_C114B91F7E'
#!/usr/bin/env python3
"""檢查 clasp 的輸出文字，不靠結束代碼判斷成敗。

clasp v3 的指令驗證錯誤（例如 `Deployment ID is required.`）與 `Skipping push.`
都以結束代碼 0 結束；Agent 只看結束代碼會把失敗當成成功。這支腳本讀 clasp 的輸出
（建議用 `2>&1` 把錯誤訊息一起送進來），判斷結果，失敗或有風險時以非 0 結束。
只讀標準輸入或 `--input` 檔案，不呼叫 clasp、不連網、不寫檔。

用法（在 clasp 專案資料夾，腳本路徑相對於本技能資料夾）：
  npx -y @google/clasp@latest show-file-status --json | python3 scripts/clasp_output_check.py file-status
  npx -y @google/clasp@latest push 2>&1 | python3 scripts/clasp_output_check.py push
  npx -y @google/clasp@latest --json open-web-app "<deployment-id>" 2>&1 \
    | python3 scripts/clasp_output_check.py web-app-url

結束代碼：0 成功；1 輸出無法辨識或輸入錯誤；2 偵測到失敗或風險。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import PurePosixPath
from urllib.parse import urlparse

OK, UNKNOWN, FAILED = 0, 1, 2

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
    "Project file already exists": "the folder already has .clasp.json; confirm the intended project",
    "Invalid script type": "unknown create-script --type value; use one of the listed types",
    "User has not enabled the Apps Script API": (
        "the Apps Script API switch is off or still propagating; ask the user to check it"
    ),
    "admin_policy_enforced": "a Workspace admin blocks the clasp OAuth client; stop and offer an authorized route",
    "Unknown command": "not a clasp v3 command; check the alias table in references/clasp-v3-workflow.md",
}

SKIPPED_MESSAGE = (
    "push skipped: appsscript.json changed and clasp had no TTY to ask, so nothing was "
    "uploaded. Show the user the manifest diff; rerun with `push --force` only after approval."
)

# show-file-status：這些路徑出現在 filesToPush 幾乎一定是 .claspignore 寫錯。
BLOCKING_SEGMENTS = ("node_modules", ".git")
# 這些常是本機用的檔案，列出來請使用者確認。
REVIEW_SEGMENTS = ("dist", "build", "test", "tests", "__tests__", "coverage", "frontend")
REVIEW_SUFFIXES = (".test.js", ".spec.js", ".test.ts", ".spec.ts", ".config.js")


def meaningful_lines(text: str) -> list[str]:
    """去掉空行與 npm 自己的 notice（npm 12 會在 stderr 印 `npm notice run …`）。"""
    return [ln for ln in text.splitlines() if ln.strip() and not ln.startswith("npm notice")]


def find_known_errors(text: str) -> list[str]:
    return [f"{msg}: {hint}" for msg, hint in KNOWN_ERRORS.items() if msg in text]


def first_json_value(text: str):
    """回傳輸出裡第一個完整的 JSON 物件或陣列；沒有就回傳 None。"""
    decoder = json.JSONDecoder()
    for index, char in enumerate(text):
        if char not in "{[":
            continue
        try:
            value, _ = decoder.raw_decode(text[index:])
        except json.JSONDecodeError:
            continue
        return value
    return None


def report(code: int, lines: list[str]) -> int:
    stream = sys.stdout if code == OK else sys.stderr
    for line in lines:
        print(line, file=stream)
    return code


def check_push(text: str) -> int:
    lines = meaningful_lines(text)
    if any(ln.strip() == "Skipping push." for ln in lines):
        return report(FAILED, [SKIPPED_MESSAGE])
    if not lines:
        # push --json 遇到 manifest 變更且沒有 TTY 時什麼都不印。
        return report(FAILED, ["no output: with --json this means the push was skipped; " + SKIPPED_MESSAGE])
    pushed = [ln for ln in lines if re.match(r"^Pushed (no files|one file|\d+ files) at ", ln)]
    if pushed:
        if pushed[0].startswith("Pushed no files"):
            return report(FAILED, ["push reported no files; check .claspignore and rootDir"])
        files = [ln.split("└─", 1)[1].strip() for ln in lines if "└─" in ln]
        return report(OK, [f"pushed {len(files)} file(s):"] + [f"  {f}" for f in files])
    if any(ln.strip() == "Script is already up to date." for ln in lines):
        return report(OK, ["up to date: nothing differed from the remote project"])
    errors = find_known_errors(text)
    if errors:
        return report(FAILED, ["push failed:"] + errors)
    value = first_json_value(text)
    if isinstance(value, list) and all(isinstance(f, str) for f in value):
        if not value:
            return report(OK, ["up to date: nothing differed from the remote project"])
        return report(OK, [f"pushed {len(value)} file(s):"] + [f"  {f}" for f in value])
    return report(UNKNOWN, ["unrecognised push output; read it before reporting success:"] + lines[:10])


def check_web_app_url(text: str) -> int:
    value = first_json_value(text)
    if not isinstance(value, dict) or not isinstance(value.get("url"), str):
        errors = find_known_errors(text)
        if errors:
            return report(FAILED, ["open-web-app failed:"] + errors)
        return report(UNKNOWN, ["no {\"url\": ...} object found; was --json passed to open-web-app?"])
    url = value["url"]
    parsed = urlparse(url)
    path = parsed.path
    if parsed.scheme != "https" or parsed.hostname != "script.google.com":
        return report(FAILED, [f"unexpected Web App host: {url}"])
    if "/macros/" not in path or not (path.endswith("/exec") or path.endswith("/dev")):
        return report(FAILED, [f"unexpected Web App path: {url}"])
    if path.endswith("/dev"):
        return report(FAILED, [f"this is the owner-only /dev test URL, not a deployment URL: {url}"])
    return report(OK, [url])


def check_file_status(text: str) -> int:
    value = first_json_value(text)
    if not isinstance(value, dict) or not isinstance(value.get("filesToPush"), list):
        errors = find_known_errors(text)
        if errors:
            return report(FAILED, ["show-file-status failed:"] + errors)
        return report(UNKNOWN, ["no filesToPush list found; run show-file-status with --json"])
    files = [str(f) for f in value["filesToPush"]]
    if not files:
        return report(FAILED, ["filesToPush is empty; check .claspignore and rootDir before pushing"])
    blocking, review = [], []
    for name in files:
        parts = PurePosixPath(name.replace("\\", "/")).parts
        if any(seg in BLOCKING_SEGMENTS for seg in parts):
            blocking.append(name)
        elif any(seg in REVIEW_SEGMENTS for seg in parts[:-1]) or name.endswith(REVIEW_SUFFIXES):
            review.append(name)
    if not any(PurePosixPath(f).name == "appsscript.json" for f in files):
        blocking.append("(appsscript.json is missing from filesToPush)")
    summary = [f"filesToPush ({len(files)}):"] + [f"  {f}" for f in files]
    if blocking:
        return report(FAILED, summary + ["blocking — fix .claspignore before pushing:"] + [f"  {f}" for f in blocking])
    if review:
        summary += ["confirm with the user that these belong on the server:"] + [f"  {f}" for f in review]
    return report(OK, summary)


CHECKS = {"push": check_push, "web-app-url": check_web_app_url, "file-status": check_file_status}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Judge clasp output by its text, because clasp v3 exits 0 on several failures.",
    )
    parser.add_argument("check", choices=sorted(CHECKS), help="which clasp output to check")
    parser.add_argument("--input", help="read clasp output from this file instead of stdin")
    args = parser.parse_args(argv)
    if args.input:
        try:
            with open(args.input, encoding="utf-8") as handle:
                text = handle.read()
        except OSError as exc:
            return report(UNKNOWN, [f"cannot read {args.input}: {exc}"])
    else:
        text = sys.stdin.read()
    return CHECKS[args.check](text)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_CLASP_SETUP_SCRIPTS_CLASP_OUTPUT_CHECK_PY_C114B91F7E

# clasp-setup/tests/test_clasp_output_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/clasp-setup/tests/test_clasp_output_check.py")"
cat > "{{SYNC_ROOT}}/skills/clasp-setup/tests/test_clasp_output_check.py" <<'AGENT_LAZYPACK_CLASP_SETUP_TESTS_TEST_CLASP_OUTPUT_CHECK_PY_EF94F997B4'
"""clasp_output_check.py 測試：push 被跳過、驗證錯誤結束代碼 0、Web App 網址擷取、上傳清單風險。

執行：python3 -m unittest discover -s tests（在 clasp-setup 資料夾裡；只用標準函式庫）

樣本來源：file-status 與錯誤訊息是 2026-11-29 在暫存假專案實跑 clasp 印出的原文；
push 與 open-web-app 成功輸出照已安裝 clasp v3 原始碼的訊息格式組成（要登入才能實跑）。
"""
from __future__ import annotations

import io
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


def run(check: str, text: str) -> tuple[int, str]:
    out, err = io.StringIO(), io.StringIO()
    old_stdin = sys.stdin
    sys.stdin = io.StringIO(text)
    try:
        with redirect_stdout(out), redirect_stderr(err):
            code = coc.main([check])
    finally:
        sys.stdin = old_stdin
    return code, out.getvalue() + err.getvalue()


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

    def test_unrecognised_output_is_not_success(self):
        code, _ = run("push", "Something unexpected happened\n")
        self.assertEqual(code, coc.UNKNOWN)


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


class FileStatusTests(unittest.TestCase):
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
        code, text = run("file-status", self.ALLOWLIST)
        self.assertEqual(code, coc.OK)
        self.assertNotIn("confirm with the user", text)

    def test_node_modules_blocks(self):
        code, text = run("file-status", self.CUSTOM_IGNORE_WITHOUT_NODE_MODULES)
        self.assertEqual(code, coc.FAILED)
        self.assertIn("node_modules/pkg/index.js", text)

    def test_local_build_and_tests_need_review(self):
        code, text = run("file-status", self.DEFAULT_RULES)
        self.assertEqual(code, coc.OK)
        self.assertIn("confirm with the user", text)
        self.assertIn("build/app.js", text)
        self.assertIn("tests/code.test.js", text)

    def test_github_folder_is_not_git(self):
        status = '{"filesToPush":["appsscript.json",".github/x.js"],"untrackedFiles":[]}'
        self.assertEqual(run("file-status", status)[0], coc.OK)

    def test_empty_push_set_fails(self):
        self.assertEqual(run("file-status", '{"filesToPush":[],"untrackedFiles":[]}')[0], coc.FAILED)

    def test_missing_manifest_fails(self):
        code, text = run("file-status", '{"filesToPush":["Code.gs"],"untrackedFiles":[]}')
        self.assertEqual(code, coc.FAILED)
        self.assertIn("appsscript.json", text)

    def test_project_error_fails(self):
        self.assertEqual(run("file-status", "Project settings not found.\n")[0], coc.FAILED)

    def test_plain_text_is_unknown(self):
        self.assertEqual(run("file-status", "Tracked files:\n└─ Code.gs\n")[0], coc.UNKNOWN)


class CliTests(unittest.TestCase):
    def test_exit_codes_through_a_real_pipe(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "push"],
            input="Skipping push.\n", capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, coc.FAILED)
        self.assertIn("--force", result.stderr)
        self.assertEqual(result.stdout, "")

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

test -f "{{SYNC_ROOT}}/skills/clasp-setup/SKILL.md" && echo "clasp-setup installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
