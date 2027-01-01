# 25-Gemini-Free-API-Skill-安裝

> 版本：三 Agent 共用版；技能的更新日期以文末內嵌 `SKILL.md` 的 `metadata.last-updated` 為準（這一行不另外寫日期，免得和內嵌內容對不上）。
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
| 3 | 明確區分 Google AI Plus／Pro／Ultra 訂閱和 Gemini API 計費；API 是否收費取決於 Google AI Studio 專案的 Billing Tier。 |
| 4 | 依 Google 官方文件更新 Free / Paid / Prepay / Postpay / spend cap 邊界，不承諾「永遠完全免費」。 |
| 5 | 不在 skill 中指定或固定任何 Gemini 模型；由使用者的 Free Tier 帳號、Google AI Studio 專案與實際整合工具的預設設定決定。 |
| 6 | 加入 `references/setup-and-billing.md` 與 `agents/openai.yaml`，讓下載者可以直接安裝並重複使用。 |

## 安裝方式

1. 打開本文文末「內建 Skill 完整安裝內容」。
2. 把整段安裝腳本複製到自己的環境執行。
3. 執行前先把 `{{SYNC_ROOT}}` 替換成自己的共用技能母資料夾（README 設定表）。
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
test -f "{{SYNC_ROOT}}/skills/gemini-free-api/scripts/check_gemini_setup.py" && echo "gemini-free-api checker ok"
cd "{{SYNC_ROOT}}/skills/gemini-free-api" && python3 -m unittest discover -s tests
```

合理結果是每一行都顯示 `ok`，測試最後是 `OK`。

存好金鑰後，先做離線檢查（不印金鑰、不連網）：

```bash
python3 "{{SYNC_ROOT}}/skills/gemini-free-api/scripts/check_gemini_setup.py" --check-format
```

若已經在本機設定好 `GEMINI_API_KEY`，可用不指定模型的低風險請求確認 key 可用，只看狀態碼：

```bash
curl -sS -o /dev/null -w '%{http_code}\n' "https://generativelanguage.googleapis.com/v1beta/models" \
  -H "x-goog-api-key: $GEMINI_API_KEY"
```

`200` 才是可用。金鑰錯誤時 `AIza` 開頭的舊式金鑰回 `400`、`AQ.` 開頭的新式金鑰回 `401`，兩種都會附 JSON，所以不能只看有沒有回傳內容。這只驗證 key 與專案可讀，不會在 LazyPack 中固定任何模型。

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

### 1. Google AI 訂閱不是 Gemini API 付款方案

Google AI Plus／Pro／Ultra 是消費者訂閱；Gemini API 是否收費看 Google AI Studio 專案的 Billing Tier、Billing account 與使用量。不能因為有訂閱就假設 API 已包含或不會收費。

### 2. Free Tier 不是無限制免費

Free Tier 可免費開始使用，但有速率、功能與資料使用條款限制。若專案升級或連到 billing account，可能進入 paid / prepay / postpay 流程。免費層送出的內容會被用來改善 Google 產品，學生資料、客戶資料這類個資不要走免費層。

### 3. API key 沒有自己的計費設定

API key 屬於某個 Google AI Studio / Cloud project。key 會繼承 project 的 tier、billing 狀態與限制。若同一個 project 內有多把 key，使用量會累加到同一個 project。

### 4. 不要在前端直放 key

前端 HTML / JS 會被使用者看到。教學測試可以用本機臨時請求，但可公開或可部署的工具應使用 serverless function、backend route 或本機 CLI 代理 Gemini API。

## 最終檢查清單

- [ ] `{{SYNC_ROOT}}/skills/gemini-free-api/SKILL.md` 存在。
- [ ] `{{SYNC_ROOT}}/skills/gemini-free-api/references/setup-and-billing.md` 存在。
- [ ] `{{SYNC_ROOT}}/skills/gemini-free-api/agents/openai.yaml` 存在。
- [ ] `{{SYNC_ROOT}}/skills/gemini-free-api/scripts/check_gemini_setup.py` 存在，而且〈驗證〉那一段的測試最後是 `OK`。
- [ ] package 內沒有真實 API key、token、密碼或個人專案 ID。
- [ ] package 共用核心沒有來源工具專屬路徑、單一 Agent frontmatter 或原作者本機絕對路徑。
- [ ] 本機 `GEMINI_API_KEY` 可用低風險請求驗證。
- [ ] 若要給前端工具使用，已確認 key 不會出現在 browser bundle 或公開 repo。

## 官方參考

- [Gemini Developer API pricing](https://aistudio.google.com/docs/pricing)
- [Gemini API billing](https://aistudio.google.com/docs/billing)
- [Google AI Studio API keys](https://aistudio.google.com/api-keys)

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`gemini-free-api`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- gemini-free-api ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "gemini-free-api：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "gemini-free-api：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/gemini-free-api"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
references/setup-and-billing.md
scripts/check_gemini_setup.py
tests/test_check_gemini_setup.py'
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
    printf '%s\n' "gemini-free-api：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/gemini-free-api.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "gemini-free-api：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/gemini-free-api.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "gemini-free-api：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "gemini-free-api：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "gemini-free-api：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/gemini-free-api"
# gemini-free-api/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/gemini-free-api/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/gemini-free-api/SKILL.md" <<'AGENT_LAZYPACK_GEMINI_FREE_API_SKILL_MD_0E95F5A366'
---
name: gemini-free-api
description: "觸發：設定、驗證或排除 Google AI Studio Gemini API 免費層，含 key 保存、額度檢查與安全整合。"
metadata:
  short-description: Set up and verify Gemini API Free Tier safely for all three Agent environments
  last-updated: "2026-12-26"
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
- Use placeholders such as `{{GEMINI_API_KEY}}`, `AIza***` or `AQ.***` in documentation.
- On the Free Tier, prompts and responses are used to improve Google's products
  (paid-tier content is not). Never send student, client or other personal data,
  or unpublished material, through a Free Tier key; say so before integrating.
- If a tool output or user message includes a real key, do not repeat it.

## Billing Principles

A Google AI Plus, Pro or Ultra subscription is separate from Gemini API billing.
API billing depends on the Google AI Studio / Google Cloud project that owns the
API key. Pro and Ultra include monthly Google Cloud credits, but those only pay
for requests made with a paid key; they do not turn a project into a free one.

Not every model has a Free Tier (none of the image generation models did on
2026-12-26), and some projects must be verified before the Free Tier works.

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
4. Check the *Key Type* column on the AI Studio API Keys page. Keys created there
   since 2026-05-28 are auth keys (`AQ.…`), already limited to the Gemini API. An
   older standard key (`AIza…`) must be restricted: click its *Unrestricted* label,
   then *Restrict to Gemini API only*. The Gemini API rejects unrestricted standard
   keys. Where possible also limit the calling app, IP, or site.
5. Store the key locally:
   - macOS / Linux / WSL: `{{CODEX_HOME}}/secrets/gemini_api_key`, permission
     `600`, loaded into `GEMINI_API_KEY`.
   - Windows: user-level environment variable or a local secret manager.
6. Run the offline check (no network; `--check-format` looks at the key inside the
   script to find a damaged one, and never prints it) and stop on any `ERROR` line:
   `python3 "{{SYNC_ROOT}}/skills/gemini-free-api/scripts/check_gemini_setup.py" --check-format`
   (add `--project <dir>` before integrating into a project, and again after a
   frontend build, because it scans `dist/` and `build/` for a leaked key; it
   reads the current files only, not the Git history, and it only counts pictures,
   media, archives, PDF and Office files, so open those yourself; on Windows, where the key
   lives in an environment variable, add `--skip-secret`). It also fails when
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

Expected result: `200`. A wrong, truncated, or revoked key gives `400`
(`API_KEY_INVALID`) for an `AIza…` key and `401` (`UNAUTHENTICATED`) for an
`AQ.…` key (confirmed 2026-12-26 with made-up keys); a brand-new auth key can also
answer `401` for about a minute, so wait and retry once. `402` means the Prepay
balance is empty (a paid project), `403` a project/API restriction, a pending
verification or billing state, `429` a rate limit. Drop `-o /dev/null -w ...` to
see the error body. A `200` proves the key works; it does not prove the project is on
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
- The intended model is available in that tier (the pricing page shows "Not
  available" under Free Tier for some, including every image generation model on
  2026-12-26).
- The project does not show **Verification needed** or **Free tier unavailable**.
  A new key in the same project does not fix that; verify the project, or use
  another one.
- The content may be used by Google: on the Free Tier it is used to improve
  Google's products. No personal, student, client, or unpublished material.
- The user's intended traffic fits within rate limits.
- `GOOGLE_API_KEY` is not also set in the environment. Google's SDKs read
  `GOOGLE_API_KEY` first when both exist, so a key from another project (maybe
  a paid one) would be used silently. `scripts/check_gemini_setup.py` fails on
  this. Google's `gemini-api` CLI ignores `GOOGLE_API_KEY`, so a working CLI does
  not prove that the SDK uses the same key.
- The key is an auth key (`AQ.…`, the only type AI Studio creates since
  2026-05-28), or a standard key (`AIza…`) restricted to the Gemini API;
  unrestricted standard keys are rejected. Limit the app, IP, or site where
  possible.

Avoid absolute claims such as "this can never charge you." Use precise wording:

```text
This key is currently in a Free Tier project, so ordinary requests should use
free-tier quota. If billing is later enabled or the key is moved to a paid
project, usage can become billable.
```

## Google AI Plus / Pro / Ultra

A Google AI subscription is not the same thing as Gemini API billing. It gives
app-level features and a larger daily quota inside the AI Studio web page, but API
keys belong to AI Studio / Cloud projects and follow those projects' billing
settings. Pro and Ultra also include monthly Google Cloud credits that can be
claimed in AI Studio; they apply only to a paid key (a new Prepay account must
first buy the minimum credits), never to a Free Tier project. Claiming them sets
up billing, so the user decides and does it.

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
python3 "{{SYNC_ROOT}}/skills/gemini-free-api/scripts/check_gemini_setup.py" --check-format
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
| 400 `API_KEY_INVALID` ("API key not valid") | Wrong, truncated, or revoked standard key (`AIza…`) | Re-save the full key, or create a new key in the intended project |
| 401 `UNAUTHENTICATED` | Wrong or truncated auth key (`AQ.…`), or one created less than a minute ago; an old SDK or third-party tool that only knows `AIza…` keys | Wait a minute and retry, re-save the full key, update the SDK or tool |
| 402 | Prepay balance is empty: this is a paid project, not the Free Tier | Check the project; adding credits is the user's decision |
| 403 | API/project/billing restriction, `FREE_TIER_VERIFICATION_REQUIRED`, or a key reported as leaked | Read the message; check project status, permissions, and billing tier; replace a leaked key |
| An old `AIza…` key stops working | It is unrestricted (rejected), or was unused for long and shows **Blocked** in AI Studio | Restrict it to the Gemini API, or create a new key |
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

Checked 2026-12-26 (`ai.google.dev/gemini-api/docs/...` redirects to
`aistudio.google.com/docs/...`).

- Gemini Developer API pricing: https://aistudio.google.com/docs/pricing
- Gemini API billing (tiers, Prepay/Postpay, spend caps): https://aistudio.google.com/docs/billing
- Rate limits: https://aistudio.google.com/docs/rate-limits
- API keys (key types, env var precedence, restrictions): https://aistudio.google.com/docs/api-key
- Project verification: https://aistudio.google.com/docs/verification
- Error codes and restricted projects: https://aistudio.google.com/docs/api-errors, https://aistudio.google.com/docs/troubleshooting
- Google AI plans and monthly credits: https://aistudio.google.com/docs/google-ai-plans
- Google AI Studio API key page (needs login): https://aistudio.google.com/api-keys
AGENT_LAZYPACK_GEMINI_FREE_API_REFERENCES_SETUP_AND_BILLING_MD_147DC57118

# gemini-free-api/scripts/check_gemini_setup.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/gemini-free-api/scripts/check_gemini_setup.py")"
cat > "{{SYNC_ROOT}}/skills/gemini-free-api/scripts/check_gemini_setup.py" <<'AGENT_LAZYPACK_GEMINI_FREE_API_SCRIPTS_CHECK_GEMINI_SETUP_PY_9FB19ADB85'
#!/usr/bin/env python3
"""Local, offline checks for a Gemini API key setup. Never prints the key.

Checks (no network, no API call):
  - secret folder is 700 and the key file is a regular file with 600, long enough to hold a key
  - the key file is not inside a Git working tree
  - GEMINI_API_KEY is set; GOOGLE_API_KEY is NOT set (Google's SDKs prefer
    GOOGLE_API_KEY when both exist, so another project's key would be used)
  - optional --project DIR: .gitignore covers .env (warns about .env.local) and
    every .env* file that exists, no tracked .env files, no Google key strings in
    the current files (reports path:line only; Git history is not searched).
    Built bundles (dist/, build/) are scanned too: that is where a frontend key
    ends up. Pictures, sound, video, fonts, archives, PDF and Office files are
    not searched, only counted; anything else that could not be scanned is listed
    as a warning
  - optional --check-format: key looks like a Google API key, no whitespace or
    foreign characters (reads the file in-process, never prints it)

Key formats: "AIza..." (standard keys, 39 characters) and "AQ...." (auth keys;
every key AI Studio creates since 2026-05-28).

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

# AIza keys count wherever they stand; "AIzaXXX..." is a placeholder. The docs give no pattern for auth keys, so their
# length stays open: a letter, digit or dot in front ("FAQ.xxx", a JWT) or no digit at all (React's
# "AQ.__SECRET_INTERNALS...") rules one out; the second byte of a Big5 character in front may be a letter.
KEY_RE = re.compile(rb"AIza(?!(?:Sy)?[Xx]{33})[0-9A-Za-z_\-]{35}"
                    rb"|(?:(?<![0-9A-Za-z.])|(?<=[\x81-\xfe][0-9A-Za-z]))AQ\.(?=[A-Za-z_\-]*[0-9])[0-9A-Za-z_\-]{30,}")
# Read as a space: pictures inside the text (any letters can turn up there), terminal colour codes, and escapes such
# as backslash-n, \x3d, \u003d, %3D and the =3D of a saved mail, whose last letter would look like part of the word before a key.
NOT_TEXT = re.compile(rb"data:[\w.+/;=-]*;base64,[0-9A-Za-z+/=]*|(?:\x1b|\\(?:033|e|x1[bB]|u001[bB]))\[[0-9;]*[A-Za-z]"
                      rb"|=3[Dd]|\\x[0-9A-Fa-f]{2}|\\u[0-9A-Fa-f]{4}|\\[0-7]{1,3}|\\[nrtbfv]|%(?:25)*[0-9A-Fa-f]{2}")
KEY_IN_A_NAME = re.compile(rb"(?:AIza|AQ\.)[0-9A-Za-z_\-]{20,}")   # also a key that lost a few characters
MIN_KEY_BYTES = 33
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__"}
MAX_SCAN_BYTES = 20_000_000
# Not searched, only counted: pictures, sound, video, fonts, archives, PDF, Office files (compressed inside) and models.
BINARY_SUFFIXES = set(".png .jpg .jpeg .gif .webp .avif .heic .ico .bmp .tif .tiff .psd .mp3 .wav .m4a .aac .flac .ogg "
                      ".mp4 .mov .m4v .mkv .webm .avi .woff .woff2 .ttf .otf .ttc .zip .gz .tgz .bz2 .xz .zst .7z .rar "
                      ".dmg .pdf .docx .xlsx .pptx .epub .jar .safetensors .gguf .onnx .pt .pth".split())
ENV_TEMPLATES = (".example", ".sample", ".template")   # .env.example, .env.local.example


def default_secret_file() -> Path:
    codex_home = os.environ.get("CODEX_HOME") or str(Path.home() / ".codex")
    return Path(codex_home).expanduser() / "secrets" / "gemini_api_key"


def mode_of(p: Path) -> int:
    return stat.S_IMODE(p.stat().st_mode)


def inside_git_tree(p: Path) -> Path | None:
    """The working tree that holds the file p (give folder / "x" to ask about a folder)."""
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
    elif not os.access(folder, os.R_OK | os.X_OK):
        out.append(("ERROR", f"secret folder cannot be opened (mode {oct(mode_of(folder))}, expected 0o700): {folder}"))
        return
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
    elif size < MIN_KEY_BYTES:
        out.append(("ERROR", f"key file has only {size} bytes; a Google API key is longer, paste it again in full"))
    else:
        out.append(("OK", f"key file is non-empty ({size} bytes)"))
    repo = inside_git_tree(secret)
    if repo:
        out.append(("ERROR", f"key file sits inside a Git working tree: {repo}"))
    if check_format and size:
        try:
            raw = secret.read_bytes()
        except OSError as error:
            out.append(("ERROR", f"key file cannot be read: {error.strerror}"))
            return
        if raw != raw.strip():
            out.append(("ERROR", "key file has leading/trailing whitespace or newline"))
        elif not re.fullmatch(rb"[\x21-\x7e]+", raw):
            out.append(("ERROR", "key file has characters no key has (saved as UTF-16, or extra text pasted with it)"))
        elif KEY_RE.fullmatch(raw):
            out.append(("OK", "key format looks like a Google API key"))
        elif b"AIza" in raw or b"AQ." in raw:   # cut short, pasted twice, in quotes, or a whole NAME=key line
            out.append(("ERROR", "key file holds a damaged key: it must be exactly one key, AIza... (39 characters) or "
                        "AQ...., without quotes or NAME="))
        else:
            out.append(("WARN", "key format is neither AIza... (39 chars) nor AQ....; check it was pasted fully"))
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


def git(project: Path, *args: str, stdin: bytes = b"") -> tuple[int, bytes, str]:
    """(return code, stdout, first line of the error); -1 when Git is missing or hangs."""
    try:
        res = subprocess.run(["git", "-C", str(project), *args], input=stdin, capture_output=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as error:
        return -1, b"", type(error).__name__
    return res.returncode, res.stdout, (res.stderr.decode("utf-8", "replace").strip().splitlines() or [""])[0]


def is_env_file(name: str) -> bool:
    base = name.rsplit("/", 1)[-1]
    return base == ".env" or (base.startswith(".env.") and not base.endswith(ENV_TEMPLATES))


def tracked_env_files(project: Path) -> tuple[list[str], str]:
    """(tracked .env files, why Git could not say)."""
    # -z: raw NUL-separated paths; without it core.quotepath quotes non-ASCII names.
    code, stdout, error = git(project, "ls-files", "-z")
    if code != 0:
        return [], error or f"git exit {code}"
    return [name for name in stdout.decode("utf-8", "surrogateescape").split("\0") if name and is_env_file(name)], ""


def ignored_by_files(project: Path, name: str) -> bool:
    """name against the project's .gitignore files, for a folder without a working Git: the last match wins, with
    !negation, folder-only patterns (secrets/), /anchored and **/ ones."""
    parts, verdict = name.split("/"), False
    for depth in range(len(parts)):   # the root .gitignore, then one per folder on the way down
        rules = project.joinpath(*parts[:depth]) / ".gitignore"
        below = parts[depth:]
        lines = rules.read_text(encoding="utf-8-sig", errors="replace").splitlines() if rules.is_file() else []
        for line in lines:
            pattern = line.rstrip(" ")   # to Git, spaces in front and a tab behind are part of the name
            if not pattern or pattern.startswith("#"):
                continue
            negated, pattern = pattern.startswith("!"), pattern.lstrip("!")
            folder_only, pattern = pattern.endswith("/"), pattern.rstrip("/")
            while pattern.startswith("**/"):
                pattern = pattern[3:]
            anchored, pattern = "/" in pattern, pattern.lstrip("/")
            for i in range(1, len(below) + 1):   # each folder above the file, then the file itself
                if folder_only and i == len(below):
                    continue
                if fnmatch.fnmatchcase("/".join(below[:i]) if anchored else below[i - 1], pattern):
                    verdict = not negated
                    break
    return verdict


def ignore_status(project: Path, names: list[str]) -> dict[str, str]:
    """name -> "project" (a .gitignore of the project), "personal" (only this computer's Git settings) or "" (not
    ignored). --no-index: a tracked file still counts as covered by the rule."""
    code, stdout, _ = git(project, "check-ignore", "-v", "-z", "--no-index", "--stdin",
                          stdin="".join(name + "\0" for name in names).encode("utf-8", "surrogateescape"))
    if code not in (0, 1):   # not a repository, or Git failed (check_env_files reports that)
        return {name: "project" if ignored_by_files(project, name) else "" for name in names}
    status = dict.fromkeys(names, "")
    fields = iter(stdout.decode("utf-8", "surrogateescape").split("\0"))
    for source, _line, pattern, name in zip(fields, fields, fields, fields):
        if not pattern.startswith("!"):
            shared = source.rsplit("/", 1)[-1] == ".gitignore" and not os.path.isabs(source)
            status[name] = "project" if shared else "personal"
    return status


def check_env_files(project: Path, found: list[str], out: list[tuple[str, str]]) -> None:
    """.gitignore coverage of .env, .env.local and every .env* file that exists; tracked ones."""
    tracked, problem = tracked_env_files(project)
    if problem and inside_git_tree(project / "x"):
        out.append(("ERROR", f"Git did not answer ({problem}); whether an .env file is tracked was NOT checked"))
    for name in tracked:
        out.append(("ERROR", f"tracked env file in Git: {name}"))
    for name, state in ignore_status(project, list(dict.fromkeys([".env", ".env.local", *found]))).items():
        if state == "personal":
            out.append(("WARN", f"{name} is ignored only by this computer's own Git settings, not by the project's "
                        ".gitignore; anyone who clones the project is not covered"))
        elif name == ".env":
            out.append(("OK", ".gitignore covers .env") if state else ("ERROR", ".gitignore does not list .env"))
        elif state or name in tracked:
            continue
        elif name in found:
            out.append(("ERROR", f"env file exists and is not covered by .gitignore: {name}"))
        else:
            out.append(("WARN", f"{name} is not covered by .gitignore (frontend templates often keep keys there)"))


def readable_bytes(fp: Path) -> bytes:
    """The file's bytes, with UTF-16 text turned into plain ASCII letters so that a key in it matches."""
    data = fp.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        data = data.decode("utf-16", "replace").encode("utf-8", "replace")
    if fp.suffix.lower() in (".eml", ".mht", ".mhtml"):   # a saved mail breaks long lines with = at the end
        data = re.sub(rb"=\r?\n", b"", data)
    return NOT_TEXT.sub(b" ", data.replace(b"\0", b""))   # NUL: UTF-16 without a mark, or a stray one in a script


def check_project(project: Path, out: list[tuple[str, str]]) -> None:
    if not project.is_dir():
        out.append(("ERROR", f"project folder missing: {project}"))
        return
    hits = by_type = 0
    skipped: list[str] = []
    env_files: list[str] = []
    top = project.resolve()

    def shown(path: Path) -> str:
        return path.relative_to(project).as_posix()

    def leads_out(link: Path) -> bool:   # what a link inside the project points to is searched under its real name
        target = link.resolve()
        return not target.exists() or not (target == top or top in target.parents)

    for root, dirs, files in os.walk(project, onerror=lambda error: skipped.append(shown(Path(error.filename)) + "/")):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for d in dirs:
            if (Path(root) / d).is_symlink() and leads_out(Path(root) / d):
                skipped.append(shown(Path(root) / d) + "/ (link)")
        for fn in files:
            fp = Path(root) / fn
            if is_env_file(fn):
                env_files.append(shown(fp))
            try:
                if fp.is_symlink():
                    if leads_out(fp):
                        skipped.append(shown(fp) + " (link)")
                    continue
                if not stat.S_ISREG(fp.stat().st_mode):
                    continue   # opening a pipe would wait forever, and it keeps nothing
                if fp.suffix.lower() in BINARY_SUFFIXES:
                    by_type += 1
                    continue
                if fp.stat().st_size > MAX_SCAN_BYTES:
                    skipped.append(shown(fp))
                    continue
                data = readable_bytes(fp)
            except OSError:
                skipped.append(shown(fp))
                continue
            for no, line in enumerate(data.splitlines(), 1):
                found = KEY_RE.search(line)
                if not found:
                    continue
                hits += 1
                message = f"key-like string at {shown(fp)}:{no} (value not shown)"
                if found.group().startswith(b"AIza") and re.search(rb"authDomain|firebase", data, re.I):
                    message += ("; the apiKey of a Firebase web config is public by design: fine only when it is not the "
                                "key you use for Gemini and its API restrictions leave the Gemini API out")
                out.append(("ERROR", message))
    check_env_files(project, env_files, out)
    if skipped:
        out.append(("WARN", f"{len(skipped)} item(s) not scanned (over {MAX_SCAN_BYTES // 1_000_000} MB, unreadable, or "
                    "a link out of the project): " + ", ".join(skipped[:5]) + (" ..." if len(skipped) > 5 else "")))
    if by_type:
        out.append(("NOTE", f"{by_type} file(s) not searched because of their type: pictures, sound, video, fonts, "
                    "archives, PDF, Office files; look into handouts and exports yourself"))
    if not hits:
        out.append(("OK", "no Google API key strings (AIza... or AQ....) found in "
                    + ("the scanned text files" if skipped else "project text files")
                    + " (current files only; Git history is not searched)"))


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
    if hasattr(sys.stdout, "reconfigure"):   # a console that cannot show a path's characters
        sys.stdout.reconfigure(errors="backslashreplace")
    for level, msg in out:   # a file can be named after its key, or the key given as --secret-file
        shown = KEY_IN_A_NAME.sub(b"(a key, not shown)", msg.encode("utf-8", "surrogateescape")).decode("utf-8", "surrogateescape")
        print(f"{level} {shown}".encode("utf-8", "backslashreplace").decode("utf-8"))
    errors = sum(1 for level, _ in out if level == "ERROR")
    print(f"summary errors={errors} warnings={sum(1 for level, _ in out if level == 'WARN')}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_GEMINI_FREE_API_SCRIPTS_CHECK_GEMINI_SETUP_PY_9FB19ADB85

# gemini-free-api/tests/test_check_gemini_setup.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/gemini-free-api/tests/test_check_gemini_setup.py")"
cat > "{{SYNC_ROOT}}/skills/gemini-free-api/tests/test_check_gemini_setup.py" <<'AGENT_LAZYPACK_GEMINI_FREE_API_TESTS_TEST_CHECK_GEMINI_SETUP_PY_0024BA1A9D'
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_gemini_setup.py"
# Built at runtime so no key-shaped literal sits in the repo.
FAKE_KEY = "AIza" + "Sy0_-" * 7
FAKE_AUTH_KEY = "AQ" + "." + "Ab8" + "x_-9" * 12   # the auth keys AI Studio creates since 2026-05-28


def run(args, env_extra=None, drop=("GEMINI_API_KEY", "GOOGLE_API_KEY", "CODEX_HOME"), cwd=None):
    env = {k: v for k, v in os.environ.items() if k not in drop}
    # the user's own Git ignore rules must not decide a test
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", XDG_CONFIG_HOME=os.devnull)
    env.update(env_extra or {})
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], capture_output=True, text=True,
                          env=env, cwd=cwd, timeout=60)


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

    def scan(self, name, data, ignore=".env\n.env.local\n"):
        proj = Path(tempfile.mkdtemp(dir=self.root)) / "專案 夾"
        (proj / name).parent.mkdir(parents=True)
        (proj / ".gitignore").write_text(ignore)
        (proj / name).write_bytes(data)
        return run(["--skip-secret", "--project", str(proj)], {"GEMINI_API_KEY": "set"})

    def test_auth_key_format_is_known(self):
        self.key.write_text(FAKE_AUTH_KEY)
        r = run(["--secret-file", str(self.key), "--check-format"], {"GEMINI_API_KEY": "set"})
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("key format looks like", r.stdout)
        self.assertIn("warnings=0", r.stdout)
        r = self.scan("app.js", ("const k = '%s';\n" % FAKE_AUTH_KEY).encode())
        self.assertEqual(r.returncode, 1)
        self.assertIn("app.js:1", r.stdout)
        self.assertNotIn(FAKE_AUTH_KEY, r.stdout + r.stderr)

    def test_words_and_tokens_that_only_contain_the_prefix_pass(self):
        long = "x" * 50
        for text in ("FAQ." + long, "eyJhbGciAQ." + long, "See AQ.md and AQ.short"):
            r = self.scan("notes.md", text.encode())
            self.assertEqual(r.returncode, 0, text + r.stdout)

    def test_key_is_found_in_bundles_big_files_and_other_encodings(self):
        key = FAKE_KEY.encode()
        cases = {"dist/assets/index.js": key, "build/app.js": key, "public/bundle.js": b"/*" + b"x" * 1_200_000 + b"*/" + key,
                 "設定.txt": ("KEY=" + FAKE_KEY).encode("utf-16"), "說明.txt": "金鑰：".encode("big5") + key}
        for name, data in cases.items():
            r = self.scan(name, data)
            self.assertEqual(r.returncode, 1, name + r.stdout)
            self.assertIn(name + ":1", r.stdout)

    def test_files_it_could_not_scan_are_reported(self):
        spec = importlib.util.spec_from_file_location("check_gemini_setup", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.MAX_SCAN_BYTES = 1000
        proj = self.root / "proj"
        proj.mkdir()
        (proj / ".gitignore").write_text(".env\n.env.local\n")
        (proj / "big.csv").write_bytes(b"a,b\n" * 500)
        (proj / "clip.mp4").write_bytes(b"\0\0\0 ftyp" + b"\1" * 2000)
        out = []
        module.check_project(proj, out)
        text = "\n".join(f"{level} {msg}" for level, msg in out)
        self.assertIn("WARN 1 item(s) not scanned", text)
        self.assertIn("big.csv", text)
        self.assertNotIn("clip.mp4", text)
        self.assertIn("in the scanned text files", text)

    def test_env_local_not_ignored_warns(self):
        r = self.scan("a.txt", b"x", ignore=".env\n")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN .env.local is not covered by .gitignore", r.stdout)

    def test_short_or_garbled_key_file_fails(self):
        self.key.write_text(FAKE_KEY[:5])
        r = run(["--secret-file", str(self.key)], {"GEMINI_API_KEY": "set"})   # no --check-format: size alone
        self.assertEqual(r.returncode, 1)
        self.assertIn("only 5 bytes", r.stdout)
        self.key.write_bytes(FAKE_KEY.encode("utf-16"))
        r = run(["--secret-file", str(self.key), "--check-format"], {"GEMINI_API_KEY": "set"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("UTF-16", r.stdout)

    @unittest.skipIf(os.name == "nt" or (hasattr(os, "geteuid") and os.geteuid() == 0), "needs POSIX permissions")
    def test_unreadable_key_file_reports_instead_of_traceback(self):
        os.chmod(self.key, 0o000)
        r = run(["--secret-file", str(self.key), "--check-format"], {"GEMINI_API_KEY": "set"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("cannot be read", r.stdout)
        self.assertNotIn("Traceback", r.stderr)
        os.chmod(self.key, 0o600)
        os.chmod(self.secrets, 0o000)
        r = run(["--secret-file", str(self.key)], {"GEMINI_API_KEY": "set"})
        os.chmod(self.secrets, 0o700)
        self.assertEqual(r.returncode, 1)
        self.assertIn("cannot be opened", r.stdout)
        self.assertNotIn("Traceback", r.stderr)

    def test_damaged_key_fails(self):
        for text in (FAKE_KEY[:-3], FAKE_KEY + FAKE_KEY, '"%s"' % FAKE_KEY, "GEMINI_API_KEY=" + FAKE_KEY,
                     FAKE_AUTH_KEY + FAKE_AUTH_KEY, "'%s'" % FAKE_AUTH_KEY):
            self.key.write_text(text)
            r = run(["--secret-file", str(self.key), "--check-format"], {"GEMINI_API_KEY": "set"})
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("damaged key", r.stdout)
            self.assertNotIn(FAKE_KEY[:20], r.stdout + r.stderr)
        self.key.write_text("k" * 40)   # an unknown kind of key is only a warning
        self.assertEqual(run(["--secret-file", str(self.key), "--check-format"], {"GEMINI_API_KEY": "set"}).returncode, 0)

    def test_group_readable_or_linked_key_file_fails(self):
        os.chmod(self.key, 0o640)
        self.assertEqual(run(["--secret-file", str(self.key)], {"GEMINI_API_KEY": "set"}).returncode, 1)
        os.chmod(self.key, 0o600)
        link = self.secrets / "link"
        link.symlink_to(self.key)
        r = run(["--secret-file", str(link)], {"GEMINI_API_KEY": "set"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("not a regular file", r.stdout)

    def project(self, files, git=True):
        proj = Path(tempfile.mkdtemp(dir=self.root)) / "專案"
        for name, text in files.items():
            (proj / name).parent.mkdir(parents=True, exist_ok=True)
            (proj / name).write_text(text)
        if git:
            git_init(proj)
        return proj

    def check(self, proj, env=None):
        return run(["--skip-secret", "--project", str(proj)], {"GEMINI_API_KEY": "set", **(env or {})})

    def test_git_that_does_not_answer_is_an_error(self):
        proj = self.project({".gitignore": ".env\n.env.local\n", "a.txt": "x"})
        self.assertEqual(self.check(proj).returncode, 0)
        r = self.check(proj, {"PATH": str(self.root / "nowhere")})   # no git program
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("NOT checked", r.stdout)
        (proj / ".git" / "index").write_bytes(b"broken")
        for folder in (proj, proj / "sub"):
            folder.mkdir(exist_ok=True)
            r = self.check(folder)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("Git did not answer", r.stdout)
        outside = self.project({".gitignore": ".env\n.env.local\n"}, git=False)
        self.assertEqual(self.check(outside, {"PATH": str(self.root / "nowhere")}).returncode, 0)

    def test_every_existing_env_file_is_checked(self):
        rules = "/.env\n/.env.local\n"
        for git in (True, False):
            r = self.check(self.project({".gitignore": rules, "api/.env": "X=1", "api/.env.example": "X="}, git))
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("not covered by .gitignore: api/.env\n", r.stdout)
            self.assertNotIn(".env.example", r.stdout)
            r = self.check(self.project({".gitignore": rules, ".env.local.example": "X=", "web/.env.production.sample": "X="}, git))
            self.assertEqual(r.returncode, 0, r.stdout)
            r = self.check(self.project({".gitignore": rules, "api/.env": "X=1", "api/.gitignore": ".env\n"}, git))
            self.assertEqual(r.returncode, 0, r.stdout)

    def test_personal_git_settings_do_not_count_as_the_project_rule(self):
        proj = self.project({"a.txt": "x"})
        ignore, config = self.root / "my-ignore", self.root / "my-config"
        ignore.write_text(".env\n.env.local\n")
        config.write_text(f"[core]\n\texcludesFile = {ignore}\n")
        r = self.check(proj, {"GIT_CONFIG_GLOBAL": str(config)})
        self.assertIn("WARN .env is ignored only by this computer's own Git settings", r.stdout)
        self.assertNotIn(".gitignore covers .env", r.stdout)
        (proj / ".git" / "info").mkdir(exist_ok=True)
        (proj / ".git" / "info" / "exclude").write_text(".env\n")
        self.assertIn("WARN .env is ignored only by this computer's own Git settings", self.check(proj).stdout)

    def test_gitignore_reads_the_same_with_and_without_git(self):
        for rules, covered in ((".env\n", True), (".env\n!.env\n", False), ("!.env\n.env\n", True), (".env/\n", False),
                               ("**/.env\n", True), ("/.env\n", True), ("*\n", True), (".env*\n", True), ("# .env\n", False),
                               ("config/.env\n", False), ("node_modules/\n", False), (" .env\n", False), (".env\t\n", False), (".env  \n", True)):
            for git in (True, False):
                r = self.check(self.project({".gitignore": rules}, git))
                self.assertEqual("OK .gitignore covers .env" in r.stdout, covered, (rules, git, r.stdout))

    def test_key_behind_an_escape_or_a_nul_is_found(self):
        for text in ("a\\n" + FAKE_AUTH_KEY, "?key%3D" + FAKE_AUTH_KEY, "key\\u003d" + FAKE_AUTH_KEY, "\0;" + FAKE_KEY):
            r = self.scan("app.js", text.encode())
            self.assertEqual(r.returncode, 1, repr(text[:12]) + r.stdout)
        self.assertEqual(self.scan("no-mark.txt", FAKE_KEY.encode("utf-16-le")).returncode, 1)
        for text in ("\\x1B[31m", "\\u001B[1;32m", "\\033[0K", "\\101\\n", "\\v", "%253D", "%25253D", "key=3D", "key=3d"):   # colour codes, octal, double escapes, saved mail
            self.assertEqual(self.scan("log.txt", (text + FAKE_AUTH_KEY).encode()).returncode, 1, text)
        for text in ("key\\u003d", "\\n", "key=3D"):   # the same in a UTF-16 file with its mark
            self.assertEqual(self.scan("notes.txt", (text + FAKE_AUTH_KEY).encode("utf-16")).returncode, 1, text)
        for text in ("AIza" + "x" * 35, "AIzaSy" + "X" * 33):
            self.assertEqual(self.scan("doc.md", text.encode()).returncode, 0, text)

    def test_key_broken_over_two_lines_of_a_saved_mail_is_found(self):
        text = "key=3D" + FAKE_AUTH_KEY[:20] + "=\r\n" + FAKE_AUTH_KEY[20:]
        self.assertEqual(self.scan("mail.eml", text.encode()).returncode, 1)
        r = run(["--secret-file", str(self.secrets / FAKE_KEY[:-1])], {"GEMINI_API_KEY": "set"})
        self.assertNotIn(FAKE_KEY[:-1], r.stdout + r.stderr)

    def test_a_key_used_as_a_name_is_not_printed(self):
        proj = self.project({".gitignore": ".env*\n", f"{FAKE_KEY}.txt": FAKE_AUTH_KEY}, False)
        for r in (self.check(proj), run(["--secret-file", FAKE_KEY], {"GEMINI_API_KEY": "set"}, cwd=self.secrets),
                  run(["--secret-file", str(self.secrets / FAKE_AUTH_KEY)], {"GEMINI_API_KEY": "set"})):
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("(a key, not shown)", r.stdout)
            self.assertNotIn(FAKE_KEY, r.stdout + r.stderr)
            self.assertNotIn(FAKE_AUTH_KEY, r.stdout + r.stderr)

    def test_paths_a_console_cannot_show_do_not_crash(self):
        proj = self.project({".gitignore": ".env*\n", "金鑰💬.txt": FAKE_KEY}, False)
        for name in ("ascii", "cp950"):
            r = run(["--skip-secret", "--project", str(proj)], {"GEMINI_API_KEY": "set", "PYTHONIOENCODING": name})
            self.assertEqual((r.returncode, r.stderr), (1, ""))

    def test_letters_inside_embedded_data_are_not_a_key(self):
        run_of, looks_like_one = "iVBORw0KGgo" + "Qk3/x+" * 20, "AIza" + "Sy0a9" * 7
        for mark in ("/", "+", ""):
            text = '<img src="data:image/png;base64,%s%s%s%s">' % (run_of, mark, looks_like_one, run_of)
            r = self.scan("page.html", text.encode())
            self.assertEqual(r.returncode, 0, r.stdout)
        r = self.scan("page.html", ('<img src="data:image/png;base64,%s"><p>%s</p>' % (run_of, FAKE_KEY)).encode())
        self.assertEqual(r.returncode, 1, r.stdout)   # a real key next to a picture still counts

    def test_key_is_found_whatever_stands_in_front_of_it(self):
        for front in ("key\\x3d", "\x1b[32m", "\x1b[1;31m", 'echo "\\033[32m', "_", "**", "+", "key-", "key_", "/tmp/", "金鑰", "sk+"):
            for key in (FAKE_KEY, FAKE_AUTH_KEY):
                r = self.scan("run.log", (front + key + "\n").encode())
                self.assertEqual(r.returncode, 1, repr(front) + key[:3] + r.stdout)
        for front in ("-k", "KEY2", "v1."):   # standard keys: no boundary at all
            self.assertEqual(self.scan("a.txt", (front + FAKE_KEY).encode()).returncode, 1, front)
        for key in (FAKE_KEY, FAKE_AUTH_KEY):
            self.assertEqual(self.scan("big5.txt", "金鑰：".encode("big5") + key.encode()).returncode, 1)

    def test_placeholders_and_library_names_are_not_keys(self):
        for text in ("GEMINI_API_KEY=AIza" + "X" * 35, "AIza" + "x" * 35, "var r=AQ.__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED;",
                     "AQ.UNSAFE_componentWillReceiveProps=function(){}", "AIza*** or AQ.***"):
            r = self.scan("a.js", text.encode())
            self.assertEqual(r.returncode, 0, text + r.stdout)

    def test_files_left_out_by_type_are_counted(self):
        proj = self.project({".gitignore": ".env\n.env.local\n", "a.txt": "x", "handout.docx": "x", "sub/b.PDF": "x",
                             "node_modules/c.png": "x"})
        r = self.check(proj)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("NOTE 2 file(s) not searched because of their type", r.stdout)
        self.assertIn("warnings=0", r.stdout)
        self.assertNotIn("NOTE", self.scan("a.txt", b"x").stdout)

    def test_firebase_key_gets_an_explanation(self):
        r = self.scan("firebase.js", ('{apiKey: "%s", authDomain: "x"}' % FAKE_KEY).encode())
        self.assertEqual(r.returncode, 1)
        self.assertIn("Firebase web config is public by design", r.stdout)
        self.assertNotIn("Firebase", self.scan("app.js", FAKE_KEY.encode()).stdout)

    def test_clean_result_says_what_was_not_searched(self):
        self.assertIn("Git history is not searched", self.scan("a.txt", b"x").stdout)

    @unittest.skipIf(os.name == "nt" or (hasattr(os, "geteuid") and os.geteuid() == 0), "needs POSIX permissions")
    def test_places_it_could_not_look_into_are_named(self):
        proj = self.project({".gitignore": ".env\n.env.local\n", "shut/a.txt": "x", "src/real.js": "x",
                             "node_modules/m/index.js": FAKE_KEY}, git=False)
        outside = self.root / "outside"
        outside.mkdir()
        (outside / "k.js").write_text(FAKE_KEY)
        (proj / "out.js").symlink_to(outside / "k.js")
        (proj / "outdir").symlink_to(outside)
        (proj / "inside.js").symlink_to(proj / "src" / "real.js")
        os.mkfifo(proj / "pipe")   # opening it would wait forever
        os.chmod(proj / "shut", 0)
        r = self.check(proj)
        os.chmod(proj / "shut", 0o700)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("WARN 3 item(s) not scanned", r.stdout)
        for name in ("shut/", "out.js (link)", "outdir/ (link)"):
            self.assertIn(name, r.stdout)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_GEMINI_FREE_API_TESTS_TEST_CHECK_GEMINI_SETUP_PY_0024BA1A9D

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
  printf '%s\n' "gemini-free-api：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "gemini-free-api：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "gemini-free-api：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "gemini-free-api：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/gemini-free-api/SKILL.md" && echo "gemini-free-api installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
