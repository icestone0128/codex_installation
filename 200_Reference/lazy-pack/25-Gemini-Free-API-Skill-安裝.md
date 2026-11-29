# 25-Gemini-Free-API-Skill-安裝

> 版本：2026-05-27 三 Agent 共用版
> 用途：建立 `gemini-free-api` 全域 skill，協助使用者在 Codex、Claude、AntiGravity 執行的專案中安全設定、驗證與使用 Google AI Studio Gemini API Free Tier。
> 成品：下載者可直接使用本文文末「內建 Skill 完整安裝內容」建立 `{{SYNC_ROOT}}/skills/gemini-free-api/`，不需要取得原作者本機資料夾，也不需要任何真實 API key。

## 來源與歷史紀錄

- 初次同步日期：2026-05-27。
- 來源文件：使用者提供的 `06-設定Gemini免費API.md`。
- 三 Agent 共用全域 skill：`{{SYNC_ROOT}}/skills/gemini-free-api/SKILL.md`。
- 這版定位：把原本「設定 Gemini 免費 API」改成三 Agent 共用 skill，並加入 API key 安全儲存、Free Tier／Paid Tier 判斷、低風險驗證與 Agent adapter 註記。

## 這版和來源文件的差異

| 項目 | 三 Agent 共用版調整 |
|---|---|
| 1 | 整理成三 Agent 共用全域 skill package，正式 skill name 使用可攜式英文 ID `gemini-free-api`。 |
| 2 | 移除「把 Key 貼給 Codex」與「直接 echo 到 shell 設定檔」的做法，改為只把 key 放在本機 secret 檔或環境變數。 |
| 3 | 明確區分 Gemini Plus / Google AI Pro 訂閱和 Gemini API 計費；API 是否收費取決於 Google AI Studio 專案的 Billing Tier。 |
| 4 | 依 Google 官方文件更新 Free / Paid / Prepay / Postpay / spend cap 邊界，不承諾「永遠完全免費」。 |
| 5 | 不在 skill 中指定或固定任何 Gemini 模型；由使用者的 Free Tier 帳號、Google AI Studio 專案與實際整合工具的預設設定決定。 |
| 6 | 加入 `references/setup-and-billing.md` 與 `agents/openai.yaml`，讓下載者可以直接安裝並重複使用。 |

## 安裝方式

1. 打開本文文末「內建 Skill 完整安裝內容」。
2. 把整段安裝腳本複製到自己的環境執行。
3. 執行前先把 `{{CODEX_HOME}}` 替換成自己的 Codex 設定資料夾，例如 `{{HOME}}/.codex`。
4. 安裝後依 Item 16 確認三 Agent 原生入口，分別重載 skill 清單。

## API key 安全原則

這個 LazyPack 不內嵌任何真實 API key。下載者必須到自己的 Google AI Studio 建立自己的 key，並只存在本機：

```text
{{CODEX_HOME}}/secrets/gemini_api_key
```

若使用 macOS / Linux / WSL，可讓 shell 啟動時讀取：

```bash
export GEMINI_API_KEY="$(cat "{{CODEX_HOME}}/secrets/gemini_api_key")"
```

不要把 `GEMINI_API_KEY` 寫進：

- GitHub repo
- `.env` 範例以外的可追蹤檔案
- README / docs / skill 檔案
- Obsidian 公開同步筆記
- 前端 HTML / JS
- 聊天紀錄或截圖

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/gemini-free-api/SKILL.md" && echo "gemini-free-api SKILL.md ok"
test -f "{{SYNC_ROOT}}/skills/gemini-free-api/references/setup-and-billing.md" && echo "gemini-free-api reference ok"
test -f "{{SYNC_ROOT}}/skills/gemini-free-api/agents/openai.yaml" && echo "gemini-free-api agent metadata ok"
```

合理結果是每一行都顯示 `ok`。

若已經在本機設定好 `GEMINI_API_KEY`，可用不指定模型的低風險請求確認 key 可用：

```bash
curl -sS "https://generativelanguage.googleapis.com/v1beta/models" \
  -H "x-goog-api-key: $GEMINI_API_KEY"
```

正常狀態會回傳 JSON。這只驗證 key 與專案可讀，不會在 LazyPack 中固定任何模型。

## 使用方式

安裝後可用下列語句觸發：

- 「使用 gemini-free-api，幫我設定 Gemini API key」
- 「幫我確認這個 Codex 專案可不可以用 Gemini Free Tier」
- 「這個工具的 AI 功能用 Gemini API，從環境變數讀 Key」
- 「幫我檢查 Gemini API 是否會收費」
- 「把這個網頁工具的 AI 呼叫改成後端讀取 GEMINI_API_KEY」

觸發語意包含：Gemini API、Google AI Studio、Gemini Free Tier、GEMINI_API_KEY、AI Studio API key、API 收費、API billing。

## 預設工作流程

1. 先判斷使用者是要設定 key、驗證 key、檢查收費，還是把專案改成呼叫 Gemini。
2. 若涉及目前方案、預設可用能力或額度，優先查 Google AI Studio 專案的 Billing Tier 與 Rate limits 頁面。
3. 若使用者尚未有 key，引導到 Google AI Studio 建立 API key；不要要求使用者把完整 key 貼到對話。
4. 將 key 存到本機 secret 檔或系統環境變數，並設定權限。
5. 用最小請求驗證 API 能否回應。
6. 在專案中使用時，只從後端、CLI、serverless function 或本機工具讀取 `GEMINI_API_KEY`。
7. 若是前端網頁工具，正式版必須透過後端代理；不要把 key 放進 browser 可讀的 HTML / JS。

## 踩坑紀錄

### 1. Gemini Plus 不是 Gemini API 付款方案

Gemini Plus / Google AI Pro 是消費者訂閱；Gemini API 是否收費看 Google AI Studio 專案的 Billing Tier、Billing account 與使用量。不能因為有訂閱 Gemini Plus 就假設 API 已包含或不會收費。

### 2. Free Tier 不是無限制免費

Free Tier 可免費開始使用，但有速率、功能與資料使用條款限制。若專案升級或連到 billing account，可能進入 paid / prepay / postpay 流程。

### 3. API key 沒有自己的計費設定

API key 屬於某個 Google AI Studio / Cloud project。key 會繼承 project 的 tier、billing 狀態與限制。若同一個 project 內有多把 key，使用量會累加到同一個 project。

### 4. 不要在前端直放 key

前端 HTML / JS 會被使用者看到。教學測試可以用本機臨時請求，但可公開或可部署的工具應使用 serverless function、backend route 或本機 CLI 代理 Gemini API。

## 最終檢查清單

- [ ] `{{SYNC_ROOT}}/skills/gemini-free-api/SKILL.md` 存在。
- [ ] `{{SYNC_ROOT}}/skills/gemini-free-api/references/setup-and-billing.md` 存在。
- [ ] `{{SYNC_ROOT}}/skills/gemini-free-api/agents/openai.yaml` 存在。
- [ ] package 內沒有真實 API key、token、密碼或個人專案 ID。
- [ ] package 共用核心沒有來源工具專屬路徑、單一 Agent frontmatter 或原作者本機絕對路徑。
- [ ] 本機 `GEMINI_API_KEY` 可用低風險請求驗證。
- [ ] 若要給前端工具使用，已確認 key 不會出現在 browser bundle 或公開 repo。

## 官方參考

- [Gemini Developer API pricing](https://ai.google.dev/gemini-api/docs/pricing)
- [Gemini API billing](https://ai.google.dev/gemini-api/docs/billing)
- [Google AI Studio API keys](https://aistudio.google.com/apikey)

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`gemini-free-api`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- gemini-free-api ----
mkdir -p "{{SYNC_ROOT}}/skills/gemini-free-api"
# gemini-free-api/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/gemini-free-api/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/gemini-free-api/SKILL.md" <<'AGENT_LAZYPACK_GEMINI_FREE_API_SKILL_MD_0E95F5A366'
---
name: gemini-free-api
description: "觸發：設定、驗證或排除 Google AI Studio Gemini API 免費層，含 key 保存、額度檢查與安全整合。"
metadata:
  short-description: Set up and verify Gemini API Free Tier safely for all three Agent environments
---

# Gemini Free API

## Role

Help the user safely connect Codex, Claude, or AntiGravity projects to the Gemini API through Google AI
Studio. Prioritize secret safety, current billing status, and a low-risk
verification request before changing any project code.

Use Traditional Chinese by default unless the user asks for another language.

## Trigger Context

Use this skill when the user asks about:

- Gemini API setup;
- Google AI Studio API keys;
- Gemini Free Tier or API billing;
- `GEMINI_API_KEY`;
- Gemini API defaults in a tool built with Codex, Claude, or AntiGravity;
- checking whether an API call may cost money;
- moving a frontend Gemini call behind a backend or serverless proxy.

## Hard Safety Rules

- Never write real API keys, tokens, passwords, or OAuth secrets into repos,
  skills, README files, docs, Obsidian notes, screenshots, or chat summaries.
- Do not ask the user to paste the full API key into the conversation unless
  there is no safer route. Prefer asking them to paste it into Google AI Studio,
  a local secret file, a password manager, or a hidden shell prompt.
- Never put `GEMINI_API_KEY` in browser-visible HTML, JavaScript, static site
  config, or committed `.env` files.
- Use placeholders such as `{{GEMINI_API_KEY}}` or `AIza***` in documentation.
- If a tool output or user message includes a real key, do not repeat it.

## Billing Principles

Gemini Plus or Google AI Pro subscription is separate from Gemini API billing.
API billing depends on the Google AI Studio / Google Cloud project that owns the
API key.

Before saying whether usage is free, check the project's current Billing Tier in
AI Studio when possible. A Free Tier project usually shows a free status or a
prompt such as "Set up billing". A paid project can use Prepay or Postpay and may
have project-level or billing-account spend caps.

API keys do not have independent billing settings. A key inherits the tier,
billing status, rate limits, and spend-cap behavior of its project.

## Setup Workflow

1. Clarify whether the user wants to create a key, verify an existing key, check
   billing, or integrate Gemini into a project.
2. If current billing, free-tier status, or default availability matters,
   check the project's Billing Tier in Google AI Studio (see
   〈Three-Agent Adapters〉) or ask the user to confirm it.
3. If creating a key, have the user create it in Google AI Studio under the
   correct project. Prefer a separate project for free-tier experiments.
4. In AI Studio / Google Cloud console, restrict the key to the Gemini API
   (Generative Language API) and, where possible, to the calling app, IP, or
   site. An unrestricted key that leaks can be used for any enabled API.
5. Store the key locally:
   - macOS / Linux / WSL: `{{CODEX_HOME}}/secrets/gemini_api_key`, permission
     `600`, loaded into `GEMINI_API_KEY`.
   - Windows: user-level environment variable or a local secret manager.
6. Run the offline check (no network, never prints the key) and stop on any
   `ERROR` line:
   `python3 "{{SYNC_ROOT}}/skills/gemini-free-api/scripts/check_gemini_setup.py"`
   (add `--project <dir>` before integrating into a project; on Windows, where the
   key lives in an environment variable, add `--skip-secret`). It also fails when
   `GOOGLE_API_KEY` is set, because Google's SDKs use `GOOGLE_API_KEY` before
   `GEMINI_API_KEY`; a key from another, possibly paid, project would then be
   used without any visible error.
7. Make the minimal verification request in 〈Verification〉 (lists models,
   uses no generation quota). Send a real `generateContent` call only when the
   user wants an end-to-end test; it counts against quota.
8. If integrating into an app, read the key only on the backend, CLI, or
   serverless side.

## Recommended Local Secret Pattern

For macOS / Linux / WSL, use a local secret file and load it into the shell
environment:

```bash
mkdir -p "$HOME/.codex/secrets"
chmod 700 "$HOME/.codex/secrets"
# Hidden prompt: the key never appears on screen or in shell history.
# zsh (macOS default); in bash use: read -rsp "Gemini API key: " GEMINI_KEY_INPUT
read -rs "GEMINI_KEY_INPUT?Gemini API key: "; echo
( umask 077; printf "%s" "$GEMINI_KEY_INPUT" > "$HOME/.codex/secrets/gemini_api_key" )
unset GEMINI_KEY_INPUT
chmod 600 "$HOME/.codex/secrets/gemini_api_key"
```

The user runs this in their own terminal. Do not put the key itself on a
command line (`printf "AIza..." > file`): it is saved to shell history.

Then add this to the user's shell startup file if it is appropriate for their
environment:

```bash
if [ -r "$HOME/.codex/secrets/gemini_api_key" ]; then
  export GEMINI_API_KEY="$(cat "$HOME/.codex/secrets/gemini_api_key")"
fi
```

When working on the user's actual machine, adapt the path to their real
`CODEX_HOME`. Do not place the secret file inside a project repo.

## Verification

First verify the variable exists without printing it:

```bash
test -n "$GEMINI_API_KEY" && echo "GEMINI_API_KEY is set"
```

Verify the key without hardcoding any model (prints only the HTTP status; the
model list uses no generation quota):

```bash
curl -sS -o /dev/null -w '%{http_code}\n' \
  "https://generativelanguage.googleapis.com/v1beta/models" \
  -H "x-goog-api-key: $GEMINI_API_KEY"
```

Expected result: `200`. `400` with reason `API_KEY_INVALID` means a wrong,
truncated, or revoked key (the Gemini API answers a bad key with 400, not 401;
confirmed 2026-11-29 with a fake key). `403` means project/API restriction or
billing state; `429` means rate limit. Drop `-o /dev/null -w ...` to see the
error body. A `200` proves the key works; it does not prove the project is on
the Free Tier, so still check the Billing Tier (〈Billing Principles〉).

## Three-Agent Adapters

- **Shared steps**: everything above is plain shell and the offline checker;
  results are the same in every Agent. Billing Tier is read from the AI Studio
  Projects page (column *Billing Tier*), which needs the user's Google login.
- **Codex adapter**: run the shell steps in the sandbox terminal; ask the user to
  open AI Studio and report the Billing Tier.
- **Claude adapter**: run the shell steps with Bash; if a browser tool is
  connected and the user is already signed in, it may read the Projects page;
  otherwise ask the user. Never type the key or a password into a page.
- **AntiGravity adapter**: run the shell steps in its terminal; same browser rule
  as Claude, else ask the user.
- **Verification**: `check_gemini_setup.py` exits 0, the curl check prints `200`,
  and the user (or a signed-in page read) confirms the Billing Tier.

## Project Integration Rules

For backend code:

- Read `process.env.GEMINI_API_KEY`, `Deno.env.get("GEMINI_API_KEY")`, server
  runtime secrets, or the platform's secret manager.
- Do not hardcode a Gemini model in this skill. Use the Free Tier account,
  Google AI Studio project, SDK, or integration tool's default Gemini setting
  unless the user explicitly asks for a model override.
- Keep prompts and non-secret config in code; keep the key outside code.

For frontend apps:

- Do not call Gemini directly from browser code with a real API key.
- Add a backend route, serverless function, edge function, or local CLI bridge.
- Validate user input and cap request size before forwarding to Gemini.

For public templates:

- In standard four-box projects, put the public template at `200_Reference/templates/env.example` with `GEMINI_API_KEY=<load-from-local-secret>`; do not create a project-root `.env.example` unless the framework explicitly requires it.
- Add `.env`, `.env.local`, and local secret files to `.gitignore`.
- Include setup instructions, not a real key.

## When To Browse Or Recheck

Free-tier limits, rate limits, billing plans, default settings, and pricing can
change. For cost, defaults, or "latest" questions, verify against official
Google AI documentation or the user's current AI Studio project before making a
firm statement.

## Reference Files

Read `references/setup-and-billing.md` when the user asks for detailed setup,
cost, billing-tier, or troubleshooting guidance.

Script: `scripts/check_gemini_setup.py` (offline checker; `--help`). Tests:
`cd "{{SYNC_ROOT}}/skills/gemini-free-api" && python3 -m unittest discover -s tests`.
AGENT_LAZYPACK_GEMINI_FREE_API_SKILL_MD_0E95F5A366

# gemini-free-api/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/gemini-free-api/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/gemini-free-api/agents/openai.yaml" <<'AGENT_LAZYPACK_GEMINI_FREE_API_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "Gemini Free API 設定"
  short_description: "安全設定、驗證與使用 Google AI Studio Gemini API Free Tier"
  default_prompt: "Use $gemini-free-api to verify my Gemini API Free Tier setup and help my Codex project read GEMINI_API_KEY safely."

policy:
  allow_implicit_invocation: true
AGENT_LAZYPACK_GEMINI_FREE_API_AGENTS_OPENAI_YAML_DEB9755D27

# gemini-free-api/references/setup-and-billing.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/gemini-free-api/references/setup-and-billing.md")"
cat > "{{SYNC_ROOT}}/skills/gemini-free-api/references/setup-and-billing.md" <<'AGENT_LAZYPACK_GEMINI_FREE_API_REFERENCES_SETUP_AND_BILLING_MD_147DC57118'
# Gemini API Setup And Billing Reference

## Purpose

Use this reference to help a Codex, Claude, or AntiGravity user create, store,
verify, and use a Gemini API key without leaking secrets or making incorrect
billing promises.

## Recommended Project Pattern

For experiments, create a separate Google AI Studio project dedicated to the
current tool. This keeps usage and billing easier to inspect.

Suggested project naming:

```text
Codex Free Gemini API
```

The exact name is optional. What matters is that the user can recognize it in AI
Studio and confirm its Billing Tier.

## Free Tier Checklist

Before telling the user a project is free-tier, verify as much of this as
possible:

- The API key belongs to the intended Google AI Studio project.
- The project's Billing Tier is Free or asks the user to set up billing.
- The project is not linked to a paid billing account unless the user intends
  paid usage.
- The intended API capability is available in that tier.
- The user's intended traffic fits within rate limits.
- `GOOGLE_API_KEY` is not also set in the environment. Google's SDKs read
  `GOOGLE_API_KEY` first when both exist, so a key from another project (maybe
  a paid one) would be used silently. `scripts/check_gemini_setup.py` fails on
  this.
- The key is restricted to the Gemini API (and to the app, IP, or site where
  possible).

Avoid absolute claims such as "this can never charge you." Use precise wording:

```text
This key is currently in a Free Tier project, so ordinary requests should use
free-tier quota. If billing is later enabled or the key is moved to a paid
project, usage can become billable.
```

## Gemini Plus / Google AI Pro

Gemini Plus or Google AI Pro is not the same thing as Gemini API billing. It may
give the user app-level features in Gemini, but API keys belong to AI Studio /
Cloud projects and follow those projects' billing settings.

## Key Storage

Good places:

- local secret file outside repos;
- OS keychain or password manager;
- deployment platform secret manager;
- CI/CD secret store.

Bad places:

- Git repo;
- `AGENTS.md`;
- `SKILL.md`;
- README or docs;
- Obsidian notes synced to public or shared storage;
- browser JavaScript;
- screenshots or chat logs.

## macOS / Linux / WSL Local Setup

Store (the user types the key at a hidden prompt; it never reaches the screen
or shell history):

```bash
mkdir -p "$HOME/.codex/secrets"
chmod 700 "$HOME/.codex/secrets"
# zsh; in bash use: read -rsp "Gemini API key: " GEMINI_KEY_INPUT
read -rs "GEMINI_KEY_INPUT?Gemini API key: "; echo
( umask 077; printf "%s" "$GEMINI_KEY_INPUT" > "$HOME/.codex/secrets/gemini_api_key" )
unset GEMINI_KEY_INPUT
chmod 600 "$HOME/.codex/secrets/gemini_api_key"
```

Load:

```bash
if [ -r "$HOME/.codex/secrets/gemini_api_key" ]; then
  export GEMINI_API_KEY="$(cat "$HOME/.codex/secrets/gemini_api_key")"
fi
```

Verify without printing:

```bash
test -n "$GEMINI_API_KEY" && echo "GEMINI_API_KEY is set"
python3 "{{SYNC_ROOT}}/skills/gemini-free-api/scripts/check_gemini_setup.py"
```

## Windows PowerShell Local Setup

Use a user-level environment variable. Read the key at a hidden prompt so it
is not saved in PowerShell history:

```powershell
$k = Read-Host "Gemini API key" -AsSecureString
$plain = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($k))
[Environment]::SetEnvironmentVariable("GEMINI_API_KEY", $plain, "User")
Remove-Variable k, plain
```

Open a new terminal, then verify:

```powershell
if ($env:GEMINI_API_KEY) { "GEMINI_API_KEY is set" }
```

## API Verification

Verify the key without hardcoding any model:

```bash
curl -sS -o /dev/null -w '%{http_code}\n' \
  "https://generativelanguage.googleapis.com/v1beta/models" \
  -H "x-goog-api-key: $GEMINI_API_KEY"
```

`200` means the key works (not that the project is free). Remove
`-o /dev/null -w ...` to read the error body.

## Troubleshooting

| Symptom | Likely Cause | Action |
|---|---|---|
| 400 `API_KEY_INVALID` ("API key not valid") | Wrong, truncated, or revoked key (the Gemini API uses 400 here, not 401) | Re-save the full key, or create a new key in the intended project |
| 403 | API/project/billing restriction | Check project, permissions, and billing tier |
| 404 endpoint not found | Wrong endpoint or API version | Verify the endpoint and API version |
| 429 | Rate limit exceeded | Wait, reduce request volume, or inspect rate limits |
| Environment variable empty | Shell did not load secret | Open a new shell or check startup file |
| Works in curl but SDK uses another project | `GOOGLE_API_KEY` also set and preferred by the SDK | Unset `GOOGLE_API_KEY` or pass the key explicitly |
| Unexpected charge risk | Project linked to billing | Check AI Studio Billing and Spend pages |

## Backend Integration Examples

Node.js:

```js
const apiKey = process.env.GEMINI_API_KEY;
if (!apiKey) {
  throw new Error("GEMINI_API_KEY is not set");
}
```

Deno:

```js
const apiKey = Deno.env.get("GEMINI_API_KEY");
if (!apiKey) {
  throw new Error("GEMINI_API_KEY is not set");
}
```

`200_Reference/templates/env.example`:

```text
GEMINI_API_KEY=<load-from-local-secret>
```

`.gitignore`:

```text
.env
.env.local
*.secret
secrets/
```

## Official References

Checked 2026-11-29: the `ai.google.dev/gemini-api/docs/...` pages now redirect
to `aistudio.google.com/docs/...`.

- Gemini Developer API pricing: https://aistudio.google.com/docs/pricing
- Gemini API billing (tiers, Prepay/Postpay, spend caps): https://aistudio.google.com/docs/billing
- Rate limits: https://aistudio.google.com/docs/rate-limits
- API keys (env var precedence, key restrictions): https://aistudio.google.com/docs/api-key
- Google AI Studio API key page (needs login): https://aistudio.google.com/api-keys
AGENT_LAZYPACK_GEMINI_FREE_API_REFERENCES_SETUP_AND_BILLING_MD_147DC57118

# gemini-free-api/scripts/check_gemini_setup.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/gemini-free-api/scripts/check_gemini_setup.py")"
cat > "{{SYNC_ROOT}}/skills/gemini-free-api/scripts/check_gemini_setup.py" <<'AGENT_LAZYPACK_GEMINI_FREE_API_SCRIPTS_CHECK_GEMINI_SETUP_PY_9FB19ADB85'
#!/usr/bin/env python3
"""Local, offline checks for a Gemini API key setup. Never prints the key.

Checks (no network, no API call):
  - secret folder is 700 and the key file is a non-empty regular file with 600
  - the key file is not inside a Git working tree
  - GEMINI_API_KEY is set; GOOGLE_API_KEY is NOT set (Google's SDKs prefer
    GOOGLE_API_KEY when both exist, so another project's key would be used)
  - optional --project DIR: .gitignore covers .env, no tracked .env files,
    no AIza-style key strings in text files (reports path:line only)
  - optional --check-format: key looks like a Google API key, no trailing
    whitespace (reads the file in-process, never prints it)

Exit code 0 = no ERROR lines, 1 = at least one ERROR.
"""
from __future__ import annotations

import argparse
import fnmatch
import os
import re
import stat
import subprocess
import sys
from pathlib import Path

KEY_RE = re.compile(r"AIza[0-9A-Za-z_\-]{35}")
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build"}
MAX_SCAN_BYTES = 1_000_000


def default_secret_file() -> Path:
    codex_home = os.environ.get("CODEX_HOME") or str(Path.home() / ".codex")
    return Path(codex_home).expanduser() / "secrets" / "gemini_api_key"


def mode_of(p: Path) -> int:
    return stat.S_IMODE(p.stat().st_mode)


def inside_git_tree(p: Path) -> Path | None:
    p = p.resolve()  # relative paths must be anchored before walking up
    for parent in [p.parent, *p.parent.parents]:
        if (parent / ".git").exists():
            return parent
    return None


def check_secret(secret: Path, check_format: bool, out: list[tuple[str, str]]) -> None:
    folder = secret.parent
    if not folder.is_dir():
        out.append(("ERROR", f"secret folder missing: {folder}"))
        return
    if mode_of(folder) & 0o077:
        out.append(("ERROR", f"secret folder mode is {oct(mode_of(folder))}, expected 0o700: {folder}"))
    else:
        out.append(("OK", f"secret folder mode 0o700: {folder}"))
    if not secret.exists():
        out.append(("ERROR", f"key file missing: {secret}"))
        return
    if not secret.is_file() or secret.is_symlink():
        out.append(("ERROR", f"key file is not a regular file: {secret}"))
        return
    if mode_of(secret) & 0o077:
        out.append(("ERROR", f"key file mode is {oct(mode_of(secret))}, expected 0o600: {secret}"))
    else:
        out.append(("OK", f"key file mode 0o600: {secret}"))
    size = secret.stat().st_size
    if size == 0:
        out.append(("ERROR", "key file is empty"))
    else:
        out.append(("OK", f"key file is non-empty ({size} bytes)"))
    repo = inside_git_tree(secret)
    if repo:
        out.append(("ERROR", f"key file sits inside a Git working tree: {repo}"))
    if check_format and size:
        raw = secret.read_bytes().decode("utf-8", "replace")
        if raw != raw.strip():
            out.append(("ERROR", "key file has leading/trailing whitespace or newline"))
        elif KEY_RE.fullmatch(raw):
            out.append(("OK", "key format looks like a Google API key"))
        else:
            out.append(("WARN", "key format does not look like AIza... (39 chars); check it was pasted fully"))
        del raw


def check_env(allow_google: bool, out: list[tuple[str, str]]) -> None:
    if os.environ.get("GEMINI_API_KEY"):
        out.append(("OK", "GEMINI_API_KEY is set (value not shown)"))
    else:
        out.append(("WARN", "GEMINI_API_KEY is not set in this shell; load it from the secret file"))
    if os.environ.get("GOOGLE_API_KEY"):
        level = "WARN" if allow_google else "ERROR"
        out.append((level, "GOOGLE_API_KEY is also set; Google's SDKs use it before GEMINI_API_KEY, "
                    "so requests may bill another project. Unset it or pass the key explicitly."))


def tracked_env_files(project: Path) -> list[str]:
    try:
        # -z: raw NUL-separated paths; without it core.quotepath quotes non-ASCII names.
        res = subprocess.run(["git", "-C", str(project), "ls-files", "-z"], capture_output=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return []
    if res.returncode != 0:
        return []
    bad = []
    for name in res.stdout.decode("utf-8", "surrogateescape").split("\0"):
        if not name:
            continue
        base = name.rsplit("/", 1)[-1]
        if base == ".env" or (base.startswith(".env.") and base not in {".env.example", ".env.sample", ".env.template"}):
            bad.append(name)
    return bad


def env_is_ignored(project: Path) -> bool:
    """Ask Git when the project is a Git tree (handles *.env, nested rules,
    global excludes); otherwise match .gitignore lines with fnmatch."""
    try:
        res = subprocess.run(["git", "-C", str(project), "check-ignore", "-q", "--no-index", ".env"],
                             capture_output=True, timeout=30)
        if res.returncode in (0, 1):  # 0 ignored, 1 not ignored, 128 not a repo / error
            return res.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        pass
    gi = project / ".gitignore"
    lines = gi.read_text(encoding="utf-8", errors="replace").splitlines() if gi.exists() else []
    for line in lines:
        pat = line.strip()
        if not pat or pat.startswith(("#", "!")):
            continue
        pat = pat.lstrip("/").rstrip("/")
        if fnmatch.fnmatchcase(".env", pat):
            return True
    return False


def check_project(project: Path, out: list[tuple[str, str]]) -> None:
    if not project.is_dir():
        out.append(("ERROR", f"project folder missing: {project}"))
        return
    if env_is_ignored(project):
        out.append(("OK", ".gitignore covers .env"))
    else:
        out.append(("ERROR", ".gitignore does not list .env"))
    for name in tracked_env_files(project):
        out.append(("ERROR", f"tracked env file in Git: {name}"))
    hits = 0
    for root, dirs, files in os.walk(project):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in files:
            fp = Path(root) / fn
            try:
                if fp.is_symlink() or fp.stat().st_size > MAX_SCAN_BYTES:
                    continue
                text = fp.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            for no, line in enumerate(text.splitlines(), 1):
                if KEY_RE.search(line):
                    hits += 1
                    out.append(("ERROR", f"key-like string at {fp.relative_to(project)}:{no} (value not shown)"))
    if not hits:
        out.append(("OK", "no AIza-style key strings found in project text files"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Offline checks for a Gemini API key setup; never prints the key.")
    ap.add_argument("--secret-file", type=Path, default=None,
                    help="key file (default: $CODEX_HOME/secrets/gemini_api_key or ~/.codex/secrets/gemini_api_key)")
    ap.add_argument("--project", type=Path, help="project folder to scan for leaked keys and .env handling")
    ap.add_argument("--check-format", action="store_true",
                    help="read the key in-process to check its shape (never printed)")
    ap.add_argument("--allow-google-api-key", action="store_true",
                    help="downgrade the GOOGLE_API_KEY-also-set error to a warning")
    ap.add_argument("--skip-secret", action="store_true", help="skip the key file checks (e.g. Windows setups)")
    args = ap.parse_args(argv)

    out: list[tuple[str, str]] = []
    if not args.skip_secret:
        check_secret((args.secret_file or default_secret_file()).expanduser(), args.check_format, out)
    check_env(args.allow_google_api_key, out)
    if args.project:
        check_project(args.project.expanduser(), out)
    for level, msg in out:
        print(f"{level} {msg}")
    errors = sum(1 for level, _ in out if level == "ERROR")
    print(f"summary errors={errors} warnings={sum(1 for level, _ in out if level == 'WARN')}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_GEMINI_FREE_API_SCRIPTS_CHECK_GEMINI_SETUP_PY_9FB19ADB85

# gemini-free-api/tests/test_check_gemini_setup.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/gemini-free-api/tests/test_check_gemini_setup.py")"
cat > "{{SYNC_ROOT}}/skills/gemini-free-api/tests/test_check_gemini_setup.py" <<'AGENT_LAZYPACK_GEMINI_FREE_API_TESTS_TEST_CHECK_GEMINI_SETUP_PY_0024BA1A9D'
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_gemini_setup.py"
# Built at runtime so no key-shaped literal sits in the repo.
FAKE_KEY = "AIza" + "x" * 35


def run(args, env_extra=None, drop=("GEMINI_API_KEY", "GOOGLE_API_KEY", "CODEX_HOME"), cwd=None):
    env = {k: v for k, v in os.environ.items() if k not in drop}
    env.update(env_extra or {})
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], capture_output=True, text=True,
                          env=env, cwd=cwd)


def git_init(path):
    git = ["git", "-C", str(path)]
    if subprocess.run(git + ["init", "-q"], capture_output=True).returncode != 0:
        raise unittest.SkipTest("git not available")
    return git


class CheckGeminiSetupTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.secrets = self.root / "home" / "secrets"
        self.secrets.mkdir(parents=True)
        os.chmod(self.secrets, 0o700)
        self.key = self.secrets / "gemini_api_key"
        self.key.write_text(FAKE_KEY)
        os.chmod(self.key, 0o600)

    def tearDown(self):
        self.tmp.cleanup()

    def test_good_setup_passes_and_never_prints_key(self):
        r = run(["--secret-file", str(self.key), "--check-format"], {"GEMINI_API_KEY": FAKE_KEY})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("key format looks like", r.stdout)
        self.assertNotIn(FAKE_KEY, r.stdout + r.stderr)

    def test_loose_permissions_fail(self):
        os.chmod(self.key, 0o644)
        r = run(["--secret-file", str(self.key)], {"GEMINI_API_KEY": "set"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("expected 0o600", r.stdout)

    def test_loose_folder_fails(self):
        os.chmod(self.secrets, 0o755)
        r = run(["--secret-file", str(self.key)], {"GEMINI_API_KEY": "set"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("expected 0o700", r.stdout)

    def test_missing_and_empty_file_fail(self):
        r = run(["--secret-file", str(self.secrets / "nope")])
        self.assertEqual(r.returncode, 1)
        self.key.write_text("")
        r = run(["--secret-file", str(self.key)])
        self.assertEqual(r.returncode, 1)
        self.assertIn("empty", r.stdout)

    def test_trailing_newline_fails_format(self):
        self.key.write_text(FAKE_KEY + "\n")
        r = run(["--secret-file", str(self.key), "--check-format"], {"GEMINI_API_KEY": "set"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("whitespace", r.stdout)

    def test_google_api_key_precedence_is_error_unless_allowed(self):
        env = {"GEMINI_API_KEY": "set", "GOOGLE_API_KEY": "other"}
        r = run(["--secret-file", str(self.key)], env)
        self.assertEqual(r.returncode, 1)
        self.assertIn("GOOGLE_API_KEY is also set", r.stdout)
        r = run(["--secret-file", str(self.key), "--allow-google-api-key"], env)
        self.assertEqual(r.returncode, 0)

    def test_key_inside_git_tree_fails(self):
        repo = self.root / "repo"
        (repo / ".git").mkdir(parents=True)
        inner = repo / "secrets"
        inner.mkdir()
        os.chmod(inner, 0o700)
        k = inner / "gemini_api_key"
        k.write_text(FAKE_KEY)
        os.chmod(k, 0o600)
        r = run(["--secret-file", str(k)], {"GEMINI_API_KEY": "set"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("inside a Git working tree", r.stdout)

    def test_default_path_follows_codex_home(self):
        r = run([], {"CODEX_HOME": str(self.root / "home"), "GEMINI_API_KEY": "set"})
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn(str(self.key), r.stdout)

    def test_project_scan_reports_location_not_value(self):
        proj = self.root / "proj"
        proj.mkdir()
        (proj / "app.js").write_text("const k = '%s';\n" % FAKE_KEY)
        r = run(["--skip-secret", "--project", str(proj)], {"GEMINI_API_KEY": "set"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("app.js:1", r.stdout)
        self.assertIn(".gitignore does not list .env", r.stdout)
        self.assertNotIn(FAKE_KEY, r.stdout)

    def test_clean_project_passes(self):
        proj = self.root / "proj"
        proj.mkdir()
        (proj / ".gitignore").write_text(".env\n.env.local\n")
        (proj / "server.js").write_text("const k = process.env.GEMINI_API_KEY;\n")
        r = run(["--skip-secret", "--project", str(proj)], {"GEMINI_API_KEY": "set"})
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_tracked_env_file_fails(self):
        proj = self.root / "proj"
        proj.mkdir()
        (proj / ".gitignore").write_text(".env\n")
        (proj / ".env").write_text("GEMINI_API_KEY=<load-from-local-secret>\n")
        git = ["git", "-C", str(proj)]
        if subprocess.run(git + ["init", "-q"], capture_output=True).returncode != 0:
            self.skipTest("git not available")
        subprocess.run(git + ["add", "-f", ".env"], capture_output=True)
        r = run(["--skip-secret", "--project", str(proj)], {"GEMINI_API_KEY": "set"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("tracked env file in Git: .env", r.stdout)

        self.assertNotIn(".gitignore does not list .env", r.stdout)

    def test_tracked_env_under_non_ascii_folder_fails(self):
        proj = self.root / "proj"
        (proj / "中文").mkdir(parents=True)
        (proj / ".gitignore").write_text(".env\n")
        (proj / "中文" / ".env").write_text("X=1\n")
        git = git_init(proj)
        subprocess.run(git + ["config", "core.quotepath", "true"], capture_output=True)
        subprocess.run(git + ["add", "-f", "中文/.env"], capture_output=True)
        r = run(["--skip-secret", "--project", str(proj)], {"GEMINI_API_KEY": "set"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("tracked env file in Git: 中文/.env", r.stdout)

    def test_relative_secret_path_inside_repo_fails(self):
        repo = self.root / "repo"
        sub = repo / "sub"
        (repo / ".git").mkdir(parents=True)
        (sub / "secrets").mkdir(parents=True)
        os.chmod(sub / "secrets", 0o700)
        k = sub / "secrets" / "gemini_api_key"
        k.write_text(FAKE_KEY)
        os.chmod(k, 0o600)
        r = run(["--secret-file", "secrets/gemini_api_key"], {"GEMINI_API_KEY": "set"}, cwd=str(sub))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("inside a Git working tree", r.stdout)

    def test_glob_gitignore_counts_without_git(self):
        proj = self.root / "proj"
        proj.mkdir()
        (proj / ".gitignore").write_text("# secrets\n*.env\n")
        r = run(["--skip-secret", "--project", str(proj)], {"GEMINI_API_KEY": "set"})
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn(".gitignore covers .env", r.stdout)

    def test_glob_gitignore_counts_in_git_repo(self):
        proj = self.root / "proj"
        proj.mkdir()
        (proj / ".gitignore").write_text("*.env\n")
        git_init(proj)
        r = run(["--skip-secret", "--project", str(proj)], {"GEMINI_API_KEY": "set"})
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn(".gitignore covers .env", r.stdout)

    def test_negated_or_unrelated_gitignore_still_fails(self):
        proj = self.root / "proj"
        proj.mkdir()
        (proj / ".gitignore").write_text("node_modules/\n!.env\n")
        r = run(["--skip-secret", "--project", str(proj)], {"GEMINI_API_KEY": "set"})
        self.assertEqual(r.returncode, 1)
        self.assertIn(".gitignore does not list .env", r.stdout)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_GEMINI_FREE_API_TESTS_TEST_CHECK_GEMINI_SETUP_PY_0024BA1A9D

test -f "{{SYNC_ROOT}}/skills/gemini-free-api/SKILL.md" && echo "gemini-free-api installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
