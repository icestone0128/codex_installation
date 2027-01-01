# 36 Voice Input Normalization

> 來源：`AGENT_SETUP_語音輸入文字正規化_跨Agent全域安裝.md`。本項只安裝 `voice-input-normalization`，用於把語音輸入文字正規化規則安全套用到支援的本機 AI Agent 全域設定。

## 用途

安裝 `voice-input-normalization` 全域 skill，並提供可重複執行的 installer：

- `--dry-run`：偵測 Codex、Claude Code、AntiGravity/Gemini、OpenCode 的設定位置，不寫入。
- `--apply`：建立備份後寫入受控 marker block 或專用 instruction 檔。
- `--remove --apply`：只移除受控區塊或專用規則檔，保留其他設定。
- OpenCode 會同步維護 `opencode.json` 的 `instructions` 陣列。

跨 Agent 全域設定規範不在本項獨立安裝；已併入 Item 16 `cross-device-sync` 的多 Agent 相容性與 global settings reference。

## 安裝位置

```text
{{SYNC_ROOT}}/skills/voice-input-normalization/
```

## 直接安裝

把本文文末「內建 Skill 完整安裝內容」整段複製執行；執行前先把 `{{SYNC_ROOT}}` 換成 README 設定表填的完整路徑（沒有另外的安裝腳本檔，安裝位置就是這個路徑底下的 `skills/voice-input-normalization/`）。

安裝後對 Codex、Claude、AntiGravity 分別開新對話或重載原生入口，讓 skill discovery 重新載入。

## 驗證安裝

```bash
test -f "{{SYNC_ROOT}}/skills/voice-input-normalization/SKILL.md"
test -f "{{SYNC_ROOT}}/skills/voice-input-normalization/references/normalization-rules.md"
test -x "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py"
python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" --dry-run
```

聽錯詞表的程式叫得起來（唯讀；還沒建自己的表時會印一行 `[INFO] 找不到聽錯詞表…略過`，結束代碼 0，這是正常的）：

```bash
python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/mishear_terms.py" list
```

要開始用這張表時跑 `mishear_terms.py init`，它會從內嵌的 `assets/聽錯詞表.template.md` 建一份到 `{{SYNC_ROOT}}/knowledge/聽錯詞表.md`（私有檔，不進任何公開 repo）。

若安裝者有 Codex 內建 validator，可當作 Codex adapter 的額外驗證；Claude 與 AntiGravity 仍要各自做原生 discovery 測試：

```bash
python3 "{{CODEX_HOME}}/skills/.system/skill-creator/scripts/quick_validate.py" "{{SYNC_ROOT}}/skills/voice-input-normalization"
```

## 語音輸入正規化安裝方式

預設先 dry-run，不寫入任何 Agent 設定：

```bash
python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" --dry-run
```

確認後才套用：

```bash
python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" --apply
```

移除受控區塊或專用規則檔：

```bash
python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" --remove --apply
```

安全邊界：

- installer 只改使用者層級全域設定，不改專案設定。
- 修改既有檔案前會建立 timestamp backup。
- Codex / Claude / Gemini 使用 Markdown 受控區塊 upsert。
- OpenCode 使用獨立 instruction 檔與 `opencode.json` 的 `instructions` 陣列。
- 不修改模型、MCP、API key、登入憑證、cookies、tokens 或 provider 設定。
- 一般 ChatGPT 雲端聊天無法由本機檔案 installer 安裝，需使用者手動設定。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`voice-input-normalization`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- voice-input-normalization ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "voice-input-normalization：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "voice-input-normalization：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/voice-input-normalization"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
assets/聽錯詞表.template.md
references/normalization-rules.md
scripts/install_voice_input_normalization.py
scripts/mishear_terms.py
scripts/test_install_voice_input_normalization.py
tests/test_mishear_terms.py'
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
    printf '%s\n' "voice-input-normalization：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/voice-input-normalization.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "voice-input-normalization：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/voice-input-normalization.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "voice-input-normalization：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "voice-input-normalization：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "voice-input-normalization：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/voice-input-normalization"
# voice-input-normalization/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-input-normalization/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/voice-input-normalization/SKILL.md" <<'AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_SKILL_MD_0E95F5A366'
---
name: voice-input-normalization
description: "觸發：語音輸入、聽寫錯字、語音轉文字（STT）誤辨識；在 Codex、Claude、AntiGravity 安裝、稽核或打包語音輸入理解規則時使用。"
metadata:
  short-description: Install speech-to-text correction rules
  version: "1.1.3"
  last-updated: "2027-01-01"
---

# Voice Input Normalization

Use this skill when the user wants AI agents to interpret speech-to-text mistakes safely, such as tool-name misrecognition, missing punctuation, homophones, or ambiguous file/path/command text.

## 聽錯詞表（語音理解時先查）

常被聽錯的工具名、人名、專案名與術語記在 `{{SYNC_ROOT}}/knowledge/聽錯詞表.md`（一張表：常被聽成｜正確寫法｜類別｜備註）。語音輸入、逐字稿校稿（`audio-to-md`）、字幕清字（`video-processing-automation`）共用這一張。

- 讀到怪詞、像音譯的工具名或對不上前後文的名稱時，先查表再理解；表裡的對應仍是語境提示，會影響實際動作的照舊先確認。
- 使用者更正了一個之後還會再出現的聽錯詞：問一句要不要記進表，同意才加。
- `apply` 只換整詞：識別字與檔名的一段不換（`my_art_file`、`art-file.md`、`foo.art`），程式碼區塊（``` 與 `~~~` 互不收尾）、Markdown 的縮排程式碼、字幕時間行也不動；用連字號連起來的詞（state-of-the-art）因此不會換，要換就把整個寫法加進表。完整規則在 `mishear_terms.py` 檔頭。
- 加條目時：中文沒有詞界，兩個字的詞會命中更長的詞裡面（「翻例」之於「推翻例外」），所以兩個中文字的詞前後還連著中文字時 `apply` 只列出、不換，要在句子裡也自動換就把前後的字一起寫進表；`add` 會提醒；單一個字一定要在備註標「只提示」才收；和既有條目方向相反的不收。`apply` 的輸出不能是來源檔或詞表自己。
- 表不在（剛下載安裝、還沒建）時程式印一行說明就略過，不擋任何流程；要用就從 `assets/聽錯詞表.template.md` 建一份（`mishear_terms.py init`）。

```bash
M="{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/mishear_terms.py"
python3 "$M" list                              # 列出每一筆
python3 "$M" check <文字檔>                     # 列出命中的詞與建議，不改檔（SRT、VTT、Markdown、純文字）
python3 "$M" apply <文字檔> --out <新檔>         # 套用後另存；多種可能與「只提示」的只列出、不換
python3 "$M" add --heard "<聽成>" --correct "<正確>" --kind 工具|人名|專案|術語 [--note "<備註>"]
```

比對規則、表的位置（`--table`、環境變數 `MISHEAR_TABLE`）與結束代碼寫在程式開頭的說明。三個 Agent 用同一支程式、同一組指令；沒有終端機的介面直接讀那張表。

## 機密內容改用本機聽寫

雲端聽寫服務會把聲音送到服務商。口述內容含機密或個資（學生資料、合約內容、密碼或金鑰這一類）時，請使用者改用本機聽寫（例如 MacWhisper）。Agent 切換不了使用者的聽寫工具，只做提醒：察覺使用者正要口述這類內容、或事後才發現時說一次，同一段對話不重複。

## Safety Boundaries

- Only modify user-level global settings when the user explicitly asks for installation or removal.
- Never overwrite a full config file. Use controlled-block upsert or a dedicated rule file.
- Always create timestamped backups before changing existing files. Backups are plain copies with a fresh modification time, so an mtime-based retention cleanup does not delete them early. They land next to each changed file by default; pass `--backup-dir <folder>` to collect them elsewhere (use it for Claude, so no `.bak-*` file sits inside `{{CLAUDE_HOME}}/rules/`; the next-to-file name does not end in `.md`, so it is not loaded as a rule, but a separate folder is cleaner). On a machine with the shared assistant layer, use `--backup-dir "{{SYNC_ROOT}}/backups"`.
- Never write the shared rules master through an agent entry. Each target is resolved first; when it is a symlink whose real file is `core-rules.md`, or whose real file sits outside that agent's own home folder, the script reports `skipped` and leaves it alone. Adding the block to the shared rules file is a separate proposal the user approves and makes once in the master copy.
- Two entries that resolve to the same real file are handled once.
- On the shared assistant layer, `core-rules.md`〈語音輸入的理解〉 already carries this rule for every agent entry, so the installer reports a shared master as covered and no longer asks for a proposal, but only when that section also carries every point of the managed block: a section with the heading and fewer points prints `covered-partial: missing <point>` for each one, is not counted as covered, and the missing points go into the master copy as a proposal (the phrases it looks for, and what this check cannot see, are in `references/normalization-rules.md`〈Coverage Check〉: it matches each point's core sentence, not meaning, so a reworded or reversed sentence passes). An equivalent heading is an ATX, setext or bold-only heading whose text, after numbering and brackets are stripped, is exactly `語音輸入的理解` or `語音輸入文字正規化` (one trailing note in parentheses is allowed, unless the note starts by marking the section as retired, such as `已停用`, `停用中`, `廢止`, `deprecated`, `removed` or `obsolete`; a note like `含移除口頭禪` only describes the content and still counts); a section that only starts with those words does not count.
- When `{{CLAUDE_HOME}}/CLAUDE.md` already loads such a heading, the installer does not create Claude's dedicated rules file: it reports Claude as `skipped`, because a second copy would load next to `CLAUDE.md`. When that `CLAUDE.md` section lacks some points the result lists them as `covered-partial: missing …` and still creates nothing (the two would overlap): complete the master copy, or pass `--force-claude-rules`. An earlier duplicate is left alone and reported; remove just that copy with `--remove --only claude --apply` (see〈Uninstall〉). Pass `--force-claude-rules` only when the user explicitly wants the extra copy. Only `CLAUDE.md` counts here: a covered Codex or Gemini entry does not reach Claude, so Claude still gets its rules file. `--remove` is not affected and still removes a duplicate.
- Do not print full config files, tokens, cookies, OAuth credentials, API keys, or passwords.
- Do not change models, providers, MCP servers, connector permissions, login settings, or project-local files.
- If only one controlled-block marker is present, stop and report the malformed file.

## Standard Workflow

1. Read `references/normalization-rules.md`.
2. If the user asks to install or audit, run a dry-run first:

```bash
python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" --dry-run
```

3. Show the Codex, Claude, and AntiGravity targets plus any optional detected Agent surfaces. The dry-run prints each target's resolved real path; point out every `skipped` entry and why.
4. Apply only after the user confirms. Pick the variant that matches the dry-run:

   - **With the shared assistant layer** (the dry-run shows Codex, Claude and AntiGravity as `skipped` and covered): those three need no change. Run `--apply` only when another target still shows a change, for example a detected OpenCode. Keep the backups in the shared folder:

     ```bash
     python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" --apply --backup-dir "{{SYNC_ROOT}}/backups"
     ```

     Claude stays `skipped` on that run; do not add `--force-claude-rules` unless the user asks for a second copy.

   - **Without the shared assistant layer** (a plain machine; the targets show `would create` or `would update`): apply, and the backups stay next to each file:

     ```bash
     python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" --apply
     ```

5. Verify marker counts and config syntax using the script output.
6. Tell the user which agents require restart or a fresh session.

## Supported Targets

- Codex: `{{CODEX_HOME}}/AGENTS.md`.
- Claude Code: `{{CLAUDE_HOME}}/rules/voice-input-normalization.md`.
- AntiGravity / Gemini: `{{GEMINI_HOME}}/GEMINI.md`.
- OpenCode (`{{HOME}}` here means the user's home folder, not one of the path constants in core-rules): `{{HOME}}/.config/opencode/instructions/voice-input-normalization.md` and `{{HOME}}/.config/opencode/opencode.json` when OpenCode is detected.

The first three targets are always prepared, even when the matching app binary
is not installed yet, so a new machine remains future-ready.

The marker name `SENSEBAR_VOICE_INPUT_NORMALIZATION_V1` is an old brand name kept on purpose: renaming it would make already installed blocks unfindable, so an update would add a second block and a removal would miss the first. Do not rename it.

## Agent execution notes

- Shared steps: every agent runs the same script with the same flags (`--dry-run` first, then `--apply`, `--force-claude-rules` only on explicit request) and reports the same result lines.
- Codex adapter: run the script from the terminal. In a read-only sandbox only `--dry-run` works; `--apply` needs `{{CODEX_HOME}}`, `{{CLAUDE_HOME}}` and `{{GEMINI_HOME}}` to be writable, so otherwise hand the command to the user.
- Claude adapter: run the script with Bash. Run `--apply` only after the user has confirmed the dry-run in chat (step 4): that confirmation is the gate in every permission mode, because a session that skips permission checks shows no prompt. When a hook or permission rule does block the command, do not retry it another way; show the command and let the user run it.
- AntiGravity adapter: run the script in the terminal tool. Without terminal access, show the dry-run command for the user to run, then continue from its output.

## Verification

Run the tests before shipping changes to the script. They build a throwaway home folder and never touch the real one:

```bash
# needs pytest; python-tools-python is the shared Python tools runtime (plain python3 has no pytest)
python-tools-python -m pytest -q -p no:cacheprovider "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/test_install_voice_input_normalization.py"
```

The term table script has its own tests (standard library only; they use a made-up table in a temporary folder):

```bash
python3 -m unittest discover -s "{{SYNC_ROOT}}/skills/voice-input-normalization/tests"
```

For a manual check, use `--home <temporary folder>`; never test `--apply` against the real home.

## Uninstall

Use the same script with `--remove --apply`. Without `--only` it removes the rule from **every** detected agent, OpenCode included. To take it out of one agent only, add `--only <agent>` (`codex`, `claude`, `gemini` or `antigravity` for the same target, `opencode`; repeat the flag for several). `--only` limits an install the same way. It removes only the managed block and the OpenCode `instructions` entry, and preserves unrelated settings. A dedicated rule file (Claude's `rules/voice-input-normalization.md`, OpenCode's `instructions/voice-input-normalization.md`) that holds nothing else afterwards is moved to the Trash with the `trash` command; without that command the empty file stays and the result says so. Shared entry files such as `AGENTS.md` or `GEMINI.md` are never deleted. A missing `opencode.json` is reported as skipped, not created. A file whose markers are damaged or out of order, or that is not UTF-8, is reported as failed and left unchanged; a target that is already current is not rewritten or backed up again.

```bash
# every detected agent
python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" --remove --apply
# only the duplicate Claude rules file on a shared-layer machine; OpenCode and the others stay
python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" --remove --only claude --apply
```

Run the same command with `--dry-run` in place of `--apply` first and check that only the intended agent is listed.
AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_SKILL_MD_0E95F5A366

# voice-input-normalization/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-input-normalization/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/voice-input-normalization/agents/openai.yaml" <<'AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "Voice Input Normalization"
  short_description: "Install speech-to-text correction rules"
  default_prompt: "Use $voice-input-normalization to install voice input normalization rules."
AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_AGENTS_OPENAI_YAML_DEB9755D27

# voice-input-normalization/assets/聽錯詞表.template.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-input-normalization/assets/聽錯詞表.template.md")"
cat > "{{SYNC_ROOT}}/skills/voice-input-normalization/assets/聽錯詞表.template.md" <<'AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_ASSETS_TEMPLATE_MD_1D8F0B30F0'
# 聽錯詞表

語音輸入與聽寫常把同一批詞聽成別的字。聽錯一次就記一筆，語音輸入的理解、逐字稿校稿、字幕清字共用這一張表。
這是範本：放到 `{{SYNC_ROOT}}/knowledge/聽錯詞表.md`（或用 `mishear_terms.py init` 建），把下面的例子換成你自己的。

## 格式

一列一筆，四欄：常被聽成｜正確寫法｜類別（工具／人名／專案／術語）｜備註。

- 英文不分大小寫比對，換上去的寫法照「正確寫法」那一格；只換整詞，不會改到更長的英文字。
- 備註以「只提示」開頭的那一筆只會列出、不會自動換（本身是正常用字的詞用這個）。
- 兩個中文字的詞，前後還連著中文字時也只列出（分不出是不是別的詞的一部分）；要在句子裡自動換，把前後的字一起寫進來。
- 同一個「常被聽成」寫了兩筆不同的正確寫法：只列出兩種可能，不自動換。
- 不放別人的個資。只有某一個專案才有的詞，放那個專案自己的詞彙表。

加一筆：`mishear_terms.py add --heard "聽成的字" --correct "正確寫法" --kind 工具`，或直接在表格最後加一列。

## 紀錄

| 常被聽成 | 正確寫法 | 類別 | 備註 |
| :-- | :-- | :-- | :-- |
| Git Hub | GitHub | 工具 | |
| Chat GPT | ChatGPT | 工具 | |
| scheme | Skill | 工具 | 只提示：scheme 本身是正常英文字 |
AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_ASSETS_TEMPLATE_MD_1D8F0B30F0

# voice-input-normalization/references/normalization-rules.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-input-normalization/references/normalization-rules.md")"
cat > "{{SYNC_ROOT}}/skills/voice-input-normalization/references/normalization-rules.md" <<'AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_REFERENCES_NORMALIZATION_RULES_MD_CC249321DA'
# Voice Input Normalization Rules

This reference holds the shared Codex, Claude, and AntiGravity instructions that the installer writes. `{{HOME}}` below means the user's home folder. The marker name keeps its old brand prefix on purpose so installed blocks stay findable.

## Managed Block

Installers must preserve the begin/end markers.

```markdown
<!-- BEGIN:SENSEBAR_VOICE_INPUT_NORMALIZATION_V1 -->
## 語音輸入文字正規化

使用者可能以語音輸入，文字中可能出現同音錯字、詞界切分錯誤、標點遺失、英文工具名稱音譯，以及路徑或指令辨識錯誤。

- 先依對話上下文理解使用者最合理的原意，不要逐字死讀。
- 明顯且不影響實際行動的小錯字，直接理解並繼續，不要逐項糾正或打斷使用者。
- 工具名稱可能被音譯或誤辨識。例如在 AI Agent 情境中，`Call Desk` 可能是 `Codex`、`Cloud Code` 可能是 `Claude Code`、`scheme` 可能是 `Skill`。這些只是語境提示，不得在所有情況下強制替換。
- 如果模糊內容會影響實際行動，例如人名、檔名、路徑、指令、工具名稱、數字、日期、金額或核心需求，而且無法從上下文可靠判斷，先用一句話確認理解，再執行。
- 不要默默把關鍵資訊改成猜測版本後直接執行。
- 不要捏造使用者沒有說過的數值、路徑、日期、名稱或授權。
- 回覆時使用自然、修正後的語意即可；除非使用者詢問，否則不必列出所有辨識錯字。
- 使用者改口時取修正後的意思，不要把前後兩種說法都執行。
- 長段口述先用一兩句回述目標，再動手。
- 口述內容含機密或個資（學生資料、合約內容、密碼或金鑰這一類）時，雲端聽寫服務會把聲音送到服務商。Agent 切換不了使用者的聽寫工具：察覺使用者正要口述這類內容、或事後才發現時，提醒一次改用本機聽寫（例如 MacWhisper），同一段對話不重複提醒。
<!-- END:SENSEBAR_VOICE_INPUT_NORMALIZATION_V1 -->
```

## Upsert Rules

1. Resolve the target to its real file first. If it is reached through a symlink and the real file is the shared rules master (`core-rules.md`) or lies outside that agent's own home folder, do not write it: report `skipped` and suggest adding the block to the master copy as a separate, user-approved proposal.
2. If two targets resolve to the same real file, process it once.
3. If the target Markdown file does not exist, create it with UTF-8.
4. If the target exists, back it up before modifying it with a plain copy that gets a fresh modification time (not a metadata-preserving copy). The default location is beside the file; `--backup-dir` moves it.
5. If both markers exist exactly once, replace only the managed block.
6. If neither marker exists, append the block after one blank line.
7. If only one marker exists or marker counts are greater than one, stop and report the file as malformed.
8. Verify each marker appears exactly once after writing.

## Coverage Check

A shared rules file counts as already covering this rule only when it has an equivalent heading (`語音輸入的理解` or `語音輸入文字正規化`) **and** the body of that section carries every point of the managed block. The installer looks for one phrase per point (`REQUIRED_POINTS` in the script): understand from context, do not correct every small slip, transliterations are context hints, confirm key facts in one sentence, do not act on a guess, do not make things up, answer in the corrected meaning, take the corrected version when the user changes their mind, restate the goal of a long dictation first, and remind about on-device dictation for confidential material. A section that lacks some prints `covered-partial: missing <point>` for each one and is reported as not covered: add the missing points to the master copy as a user-approved proposal. The exit code does not change (`skipped` is not a failure).

Precision of this check: each point is matched by its core sentence (the action together with its object, inside one sentence), so deleting that sentence is reported even when one of its words still appears elsewhere in the section. It does not compare meaning. A sentence rewritten to say the opposite, or a deleted side remark that is not one of the ten points (for example「不逐字死讀」or「除非使用者問」), is not detected; the covered result line says so. For a word-for-word comparison, read the section against the managed block above.

## Interpretation Rules

- Treat obvious low-risk speech-to-text mistakes as context, not as user errors to lecture about.
- Confirm before acting on ambiguous names, dates, commands, paths, file names, tool names, money, quantities, destructive operations, or authorization.
- Do not silently convert critical information into guessed values.
- Keep corrected responses natural; do not list every possible transcription mistake unless asked.
- Look odd terms up in the personal mishearing table (`{{SYNC_ROOT}}/knowledge/聽錯詞表.md`, script `scripts/mishear_terms.py`) before guessing; a match is still a context hint, not a forced replacement.
- Cloud dictation sends the audio to its provider. When the user is about to dictate confidential or personal material (student records, contract terms, passwords or keys), or has just done so, remind them once to switch to on-device dictation such as MacWhisper. The agent cannot switch the dictation tool itself.

## Target Notes

- Codex may use `{{CODEX_HOME}}/AGENTS.md`; this can be a symlink to a portable global rules file, and AntiGravity's `GEMINI.md` can point to the same file. The installer skips such links instead of editing the shared file through them.
- Claude Code should prefer a dedicated `{{HOME}}/.claude/rules/voice-input-normalization.md` rule file when supported.
- Gemini / AntiGravity can use `{{HOME}}/.gemini/GEMINI.md`.
- OpenCode uses a dedicated instruction file plus a JSON `instructions` entry.
AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_REFERENCES_NORMALIZATION_RULES_MD_CC249321DA

# voice-input-normalization/scripts/install_voice_input_normalization.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py")"
cat > "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py" <<'AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_SCRIPTS_INSTALL_VOICE_INPUT_NORMALIZATION_PY_B97D5B4209'
#!/usr/bin/env python3
from __future__ import annotations

# Standard library only, so it runs on a fresh machine before any setup.
import argparse
import json
import re
import shutil
import subprocess
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


BEGIN = "<!-- BEGIN:SENSEBAR_VOICE_INPUT_NORMALIZATION_V1 -->"
END = "<!-- END:SENSEBAR_VOICE_INPUT_NORMALIZATION_V1 -->"
BLOCK = """<!-- BEGIN:SENSEBAR_VOICE_INPUT_NORMALIZATION_V1 -->
## 語音輸入文字正規化

使用者可能以語音輸入，文字中可能出現同音錯字、詞界切分錯誤、標點遺失、英文工具名稱音譯，以及路徑或指令辨識錯誤。

- 先依對話上下文理解使用者最合理的原意，不要逐字死讀。
- 明顯且不影響實際行動的小錯字，直接理解並繼續，不要逐項糾正或打斷使用者。
- 工具名稱可能被音譯或誤辨識。例如在 AI Agent 情境中，`Call Desk` 可能是 `Codex`、`Cloud Code` 可能是 `Claude Code`、`scheme` 可能是 `Skill`。這些只是語境提示，不得在所有情況下強制替換。
- 如果模糊內容會影響實際行動，例如人名、檔名、路徑、指令、工具名稱、數字、日期、金額或核心需求，而且無法從上下文可靠判斷，先用一句話確認理解，再執行。
- 不要默默把關鍵資訊改成猜測版本後直接執行。
- 不要捏造使用者沒有說過的數值、路徑、日期、名稱或授權。
- 回覆時使用自然、修正後的語意即可；除非使用者詢問，否則不必列出所有辨識錯字。
- 使用者改口時取修正後的意思，不要把前後兩種說法都執行。
- 長段口述先用一兩句回述目標，再動手。
- 口述內容含機密或個資（學生資料、合約內容、密碼或金鑰這一類）時，雲端聽寫服務會把聲音送到服務商。Agent 切換不了使用者的聽寫工具：察覺使用者正要口述這類內容、或事後才發現時，提醒一次改用本機聽寫（例如 MacWhisper），同一段對話不重複提醒。
<!-- END:SENSEBAR_VOICE_INPUT_NORMALIZATION_V1 -->
"""


@dataclass
class Result:
    agent: str
    status: str
    target: str
    real: str
    verification: str
    restart: str


def command_exists(name: str) -> bool:
    return shutil.which(name) is not None


def find_trash() -> str | None:
    """Path of the `trash` command (macOS ships /usr/bin/trash), or None."""
    return shutil.which("trash")


# Files that hold nothing but this rule. When --remove empties one, it goes to the
# Trash instead of staying behind as an empty file; shared entry files are kept.
DEDICATED_NAME = "voice-input-normalization.md"


def read_text(path: Path) -> tuple[str | None, str]:
    """Return (text, error). A missing file reads as empty text."""
    if not path.exists():
        return "", ""
    try:
        return path.read_text(encoding="utf-8"), ""
    except UnicodeDecodeError:
        return None, f"{path} is not UTF-8 text; not changed"
    except OSError as exc:
        return None, f"cannot read {path}: {exc}"


def backup_file(path: Path, backup_dir: Path | None = None) -> str:
    """Copy an existing file before it is changed.

    shutil.copy (not copy2) gives the backup a fresh modification time, so a
    retention cleanup that looks at mtime keeps it for the full period.
    """
    if not path.exists():
        return "new file"
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    if backup_dir is None:
        backup = path.with_name(f"{path.name}.bak-{stamp}")
    else:
        backup_dir.mkdir(parents=True, exist_ok=True)
        backup = backup_dir / f"{path.name}.bak.{stamp}"
    base, n = backup, 1
    while backup.exists():
        backup = base.with_name(f"{base.name}.{n}")
        n += 1
    shutil.copy(path, backup)
    return str(backup)


SHARED_RULES_NAME = "core-rules.md"
# 主檔已有這類標題、而且那一節的內文有下面每一個要點時，等於本規則已涵蓋；不必再叫人提案。
EQUIVALENT_HEADINGS = ("語音輸入的理解", "語音輸入文字正規化")
# 安裝區塊的每個要點：（名稱, 在那一節內文裡要找得到的寫法）。只有標題、內文少了幾點的一節不算已涵蓋。
# 每個寫法都對到那一條的核心句（動作加對象），不是單一個詞：別的句子剛好用到同一個詞不算數。
# 精度限制：這是比關鍵句在不在，不是比意思。句子被改成相反的意思、或刪掉的是沒有列在這裡的附帶說明
# （例如「不逐字死讀」「除非使用者問」），查不出來；要確認到逐字一致，直接拿那一節和 BLOCK 對照。
REQUIRED_POINTS = (
    ("依上下文理解原意", r"上下文[^。；\n]{0,12}原意"),
    ("小錯字不逐項糾正", r"不(?:要)?逐項糾正"),
    ("音譯對照只是語境提示", r"只是[^。；\n]{0,4}語境提示"),
    ("關鍵資訊先用一句話確認", r"先用一句話確認"),
    ("不把猜測當事實執行", r"不(?:要)?[^。；\n]{0,6}把[^。；\n]{0,12}猜測"),
    ("不捏造沒說過的內容", r"不(?:要|可|得)?捏造"),
    ("回覆用修正後的語意", r"修正後[^。；\n]{0,6}語意"),
    ("改口時取修正後的意思", r"改口[^。；\n]{0,10}修正後"),
    ("長段口述先回述目標", r"長[段篇][^。；\n]{0,14}回述"),
    ("機密口述提醒改用本機聽寫", r"(?:機密|個資)[\s\S]{0,160}?本機聽寫"),
)
AUDIT_LIMIT = "稽核只比每個要點的關鍵句在不在，不比整句的意思；附帶說明被刪或句意被改查不出來"


WRAPPERS = {"〈": "〉", "<": ">", "《": "》", "「": "」", "【": "】", "[": "]", "（": "）", "(": ")"}


def heading_core(title: str) -> str:
    """Strip emphasis, numbering (1. / 三、 / (2)) and one pair of title brackets around a heading."""
    t = title.strip()
    while True:
        before = t
        m = re.fullmatch(r"(\*\*|__)(.+)\1", t)
        if m:
            t = m.group(2).strip()
        t = re.sub(r"^(?:[0-9]+(?:\.[0-9]+)*|[一二三四五六七八九十]+)[.、)）:：]?\s*", "", t)
        t = re.sub(r"^[（(]\s*(?:[0-9]+|[一二三四五六七八九十]+)\s*[)）]\s*", "", t)
        if len(t) >= 2 and WRAPPERS.get(t[0]) == t[-1]:
            t = t[1:-1].strip()
        t = t.rstrip("：: \t")
        if t == before:
            return t


def heading_candidates(text: str):
    """Yield heading titles: ATX (`## x`), setext (`x` over `===`/`---`) and a line that is only bold text.

    Fenced code blocks are skipped; list items, quotes and table rows never count.
    """
    for _, title in heading_lines(text):
        yield title


def heading_lines(text: str):
    """Like heading_candidates, but yields (line index, title)."""
    fence = None
    lines = text.splitlines()
    for i, line in enumerate(lines):
        m = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if m:
            mark = m.group(1)[0]
            fence = mark if fence is None else (None if fence == mark else fence)
            continue
        if fence:
            continue
        h = re.match(r"^ {0,3}#{1,6}[ \t]+(.+?)[ \t]*#*[ \t]*$", line)
        if h:
            yield i, h.group(1)
            continue
        plain = line.strip()
        if not plain or re.match(r"^(?:[-*+][ \t]|[>|#]|[0-9]+[.)][ \t]|[-=_*]+$)", plain):
            continue
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if re.match(r"^ {0,3}(?:=+|-+)[ \t]*$", nxt):
            yield i, plain
        elif re.fullmatch(r"(\*\*|__)[^*_].*?\1", plain):
            yield i, plain


def covered_heading(real: Path) -> str | None:
    """Return the equivalent section title when the shared file really has one.

    Only genuine markdown headings count (ATX, setext, or a line that is only bold text):
    fenced code blocks, HTML comments, struck-through titles, list items and other
    sections that merely start with the same words are ignored. After numbering and
    brackets are stripped the title must equal the key, optionally followed by one
    parenthetical note. A leading UTF-8 BOM is dropped.
    """
    found = equivalent_section(real)
    return found[0] if found else None


def equivalent_section(real: Path) -> tuple[str, str] | None:
    """(heading title, body of that section up to the next heading) of the equivalent section, or None."""
    try:
        text = real.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return None
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    lines = text.splitlines()
    headings = list(heading_lines(text))
    for place, (at, raw) in enumerate(headings):
        if "~~" in raw:
            continue
        core = heading_core(raw)
        for key in EQUIVALENT_HEADINGS:
            m = re.fullmatch(re.escape(key) + r"(?:\s*[（(]([^()（）]*)[)）])?", core)
            if m and not RETIRED_NOTE.search(m.group(1) or ""):
                end = headings[place + 1][0] if place + 1 < len(headings) else len(lines)
                return raw.strip(), "\n".join(lines[at + 1:end])
    return None


def missing_points(body: str) -> list[str]:
    """Names of the block's points that this section body does not carry."""
    return [name for name, pattern in REQUIRED_POINTS if not re.search(pattern, body)]


def coverage(real: Path) -> tuple[str | None, list[str]]:
    """(equivalent heading title or None, the points its section lacks). Covered means a title and no missing point."""
    found = equivalent_section(real)
    if not found:
        return None, []
    return found[0], missing_points(found[1])


def partial_note(title: str, missing: list[str]) -> str:
    return ("; ".join(f"covered-partial: missing {name}" for name in missing)
            + f"。主檔有同義標題「{title}」，但那一節少了這 {len(missing)} 點，不算已涵蓋")


# 括號註記寫明這一節已停用時，它不再涵蓋本規則（例：「語音輸入的理解（已停用）」「… (deprecated)」）。
# 只看註記開頭：「（含移除口頭禪）」「(handles removed filler words)」是在說內容，不是停用。
RETIRED_NOTE = re.compile(
    r"^\s*(?:(?:已經?|暫時|暫|目前)?(?:停用|廢止|廢除|棄用|作廢|移除|撤銷|淘汰|下架)"
    r"|(?:deprecated|removed|obsolete|retired|disabled|superseded)\b)",
    re.IGNORECASE)


def shared_reason(real: Path, lead: str) -> str:
    title, missing = coverage(real)
    if title and not missing:
        return (f"{lead}; not written. 主檔已含同義標題「{title}」，本機已涵蓋，不需要再提案"
                f"（{len(REQUIRED_POINTS)} 個要點的關鍵句都在；{AUDIT_LIMIT}）")
    if title:
        return f"{lead}; not written. {partial_note(title, missing)}；請把缺的要點以提案方式補進主版本"
    return f"{lead}; not written. 這是共用主規則檔，請把這段規則以提案方式加進主版本"


def resolve_target(path: Path, agent_home: Path) -> tuple[Path, bool, str]:
    """Return (real path, writable, reason).

    A target reached through a symlink (the file itself or a folder between it
    and the agent home) is not written when it lands on the shared rules master
    file or outside that agent's own home: writing there would silently change
    a file every agent shares.
    """
    real = path.resolve()
    linked = path.is_symlink()
    p = path.parent
    while not linked:
        linked = p.is_symlink()
        if p == agent_home or p == p.parent:
            break
        p = p.parent
    if not linked:
        return real, True, ""
    home_real = agent_home.resolve()
    outside = real != home_real and home_real not in real.parents
    if real.name == SHARED_RULES_NAME:
        return real, False, shared_reason(real, f"symlink to the shared rules master file {real}")
    if outside:
        return real, False, shared_reason(real, f"symlink resolves outside {agent_home} to {real}")
    return real, True, ""


def upsert_markdown(path: Path, *, apply: bool, remove: bool, backup_dir: Path | None = None) -> tuple[str, str]:
    old, error = read_text(path)
    if old is None:
        return "failed", error
    begin_count = old.count(BEGIN)
    end_count = old.count(END)
    if begin_count != end_count or begin_count > 1:
        return "failed", f"malformed markers begin={begin_count} end={end_count}"
    if begin_count == 1 and old.index(END) < old.index(BEGIN):
        return "failed", "malformed markers: END comes before BEGIN (wrong order); not changed"

    if remove:
        if begin_count == 0:
            return "skipped", "managed block absent"
        start = old.index(BEGIN)
        end = old.index(END) + len(END)
        new = (old[:start] + old[end:]).rstrip() + "\n"
    elif begin_count == 1:
        start = old.index(BEGIN)
        end = old.index(END) + len(END)
        new = old[:start] + BLOCK.rstrip() + old[end:]
    else:
        sep = "\n\n" if old.strip() else ""
        new = old.rstrip() + sep + BLOCK

    drop_file = remove and not new.strip() and path.name == DEDICATED_NAME
    if not apply:
        if new == old:
            return "dry-run", "already current"
        if drop_file:
            return "dry-run", "would move the emptied rule file to the Trash"
        return "dry-run", "would update" if path.exists() else "would create"
    if new == old:
        return "unchanged", "already current; not rewritten"

    path.parent.mkdir(parents=True, exist_ok=True)
    backup = backup_file(path, backup_dir)
    path.write_text(new, encoding="utf-8")
    check = path.read_text(encoding="utf-8")
    ok = check.count(BEGIN) == (0 if remove else 1) and check.count(END) == (0 if remove else 1)
    detail = f"backup={backup}; marker check={'ok' if ok else 'failed'}"
    if ok and drop_file:
        detail += "; " + trash_file(path)
    return ("updated" if ok else "failed"), detail


def trash_file(path: Path) -> str:
    """Move an emptied dedicated rule file to the Trash; keep it when that is not possible."""
    exe = find_trash()
    if not exe:
        return "no `trash` command found, kept the empty file"
    try:
        done = subprocess.run([exe, str(path)], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"`trash` did not run ({exc}), kept the empty file"
    if done.returncode != 0 or path.exists():
        msg = (done.stderr or done.stdout).strip()[:120]
        return f"`trash` exit {done.returncode} {msg}, kept the empty file".rstrip()
    return "emptied rule file moved to the Trash"


def update_opencode_config(config: Path, instruction_rel: str, *, apply: bool, remove: bool, backup_dir: Path | None = None) -> tuple[str, str]:
    if not config.exists():
        if remove:
            return "skipped", "opencode.json absent; nothing to remove"
        data = {}
        old = ""
    else:
        old, error = read_text(config)
        if old is None:
            return "failed", error
        try:
            data = json.loads(old or "{}")
        except json.JSONDecodeError as exc:
            return "failed", f"invalid JSON: {exc}"
        if not isinstance(data, dict):
            return "failed", f"top-level JSON is not an object ({type(data).__name__}); not changed"
    instructions = data.get("instructions", [])
    if not isinstance(instructions, list):
        return "failed", "top-level instructions is not an array"
    # Compare entries, not text: re-serialising alone would rewrite an untouched file.
    if remove and instruction_rel not in instructions:
        return ("dry-run" if not apply else "skipped"), "instruction absent; nothing to remove"
    if not remove and instructions.count(instruction_rel) == 1:
        return ("dry-run" if not apply else "unchanged"), "already current; not rewritten"
    if remove:
        new_instructions = [x for x in instructions if x != instruction_rel]
    else:
        new_instructions = [x for x in instructions if x != instruction_rel] + [instruction_rel]
    data["instructions"] = new_instructions
    new = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if not apply:
        return "dry-run", "would update opencode.json"
    config.parent.mkdir(parents=True, exist_ok=True)
    backup = backup_file(config, backup_dir)
    config.write_text(new, encoding="utf-8")
    json.loads(config.read_text(encoding="utf-8"))
    count = data["instructions"].count(instruction_rel)
    expected = 0 if remove else 1
    return ("updated" if count == expected else "failed"), f"backup={backup}; instruction count={count}"


def combine_status(md_status: str, cfg_status: str, apply: bool) -> str:
    both = {md_status, cfg_status}
    if "failed" in both:
        return "failed"
    if not apply:
        return "dry-run"
    if "updated" in both:
        return "updated"
    return "skipped" if both == {"skipped"} else "unchanged"


def detect_targets(home: Path) -> list[tuple[str, Path, str, Path]]:
    """Return (agent, target file, restart note, agent home) tuples."""
    targets: list[tuple[str, Path, str, Path]] = [
        ("ChatGPT Codex", home / ".codex" / "AGENTS.md", "fresh Codex session required", home / ".codex"),
        ("Claude Code", home / ".claude" / "rules" / "voice-input-normalization.md", "restart or fresh Claude session required", home / ".claude"),
        ("AntiGravity/Gemini", home / ".gemini" / "GEMINI.md", "restart or fresh Gemini/AntiGravity session required", home / ".gemini"),
    ]
    if (home / ".config" / "opencode").exists() or command_exists("opencode"):
        targets.append(("OpenCode", home / ".config" / "opencode" / "instructions" / "voice-input-normalization.md", "restart or fresh OpenCode session required", home / ".config" / "opencode"))
    return targets


def claude_md_cover(home: Path) -> str | None:
    """Equivalent heading that Claude already loads through ~/.claude/CLAUDE.md, if any.

    Only CLAUDE.md counts: a covered Codex or Gemini entry does not reach Claude,
    so Claude would still need its own rules file.
    """
    claude_md = home / ".claude" / "CLAUDE.md"
    return covered_heading(claude_md.resolve()) if claude_md.exists() else None


def claude_md_missing(home: Path) -> list[str]:
    """The points CLAUDE.md's equivalent section lacks (empty when it is complete or there is none)."""
    claude_md = home / ".claude" / "CLAUDE.md"
    return coverage(claude_md.resolve())[1] if claude_md.exists() else []


def claude_duplicate_note(target: Path, title: str) -> str:
    """Why the Claude rules file is left alone when CLAUDE.md already carries the rule."""
    text, _ = read_text(target)
    if text and BEGIN in text:
        return (f"CLAUDE.md 已載入同義標題「{title}」；已有一份專用規則檔（重複），這次沒有動它。"
                "不需要的話跑 --remove --only claude --apply（只拿掉這一份專用規則檔，其他 Agent 不動）")
    return (f"CLAUDE.md 已載入同義標題「{title}」，不建立重複的專用規則檔；"
            "確定要另外裝一份時加 --force-claude-rules")


# --only 的值 → detect_targets 裡的 Agent 名稱。antigravity 與 gemini 指同一個目標。
AGENT_KEYS = {
    "codex": "ChatGPT Codex",
    "claude": "Claude Code",
    "gemini": "AntiGravity/Gemini",
    "antigravity": "AntiGravity/Gemini",
    "opencode": "OpenCode",
}


def run(home: Path, *, apply: bool, remove: bool, backup_dir: Path | None = None,
        force_claude: bool = False, only: list[str] | None = None) -> list[Result]:
    """Install or remove for every detected agent, or only the agents named in `only` (AGENT_KEYS keys)."""
    results: list[Result] = []
    seen: dict[Path, str] = {}
    # 共用層機器上 CLAUDE.md 已載入同義規則：安裝時預設不建 Claude 專用規則檔（移除照常）。
    claude_cover = None if remove or force_claude else claude_md_cover(home)
    wanted = {AGENT_KEYS[k] for k in only} if only else None
    for agent, target, restart, agent_home in detect_targets(home):
        if wanted is not None and agent not in wanted:
            continue
        real, writable, reason = resolve_target(target, agent_home)
        if not writable:
            results.append(Result(agent, "skipped", str(target), str(real), reason, restart))
            continue
        if agent == "Claude Code" and claude_cover:
            note = claude_duplicate_note(target, claude_cover)
            lacking = claude_md_missing(home)
            if lacking:      # 少了幾點也不自動多裝一份（會和 CLAUDE.md 重疊）：照實列出，由使用者補主檔或明確要第二份
                note = (f"{partial_note(claude_cover, lacking)}。沒有自動建立專用規則檔（會和 CLAUDE.md 那一節重疊）："
                        "把缺的要點補進 CLAUDE.md 載入的主檔，或確定要另外裝一份時加 --force-claude-rules")
            results.append(Result(agent, "skipped", str(target), str(real), note, restart))
            continue
        if real in seen:
            results.append(Result(agent, "skipped", str(target), str(real), f"same file as {seen[real]}; handled once", restart))
            continue
        seen[real] = agent
        if agent == "OpenCode":
            status, detail = upsert_markdown(target, apply=apply, remove=remove, backup_dir=backup_dir)
            config = agent_home / "opencode.json"
            cfg_real, cfg_ok, cfg_reason = resolve_target(config, agent_home)
            if not cfg_ok:
                cfg_status, cfg_detail = "failed", cfg_reason
            else:
                cfg_status, cfg_detail = update_opencode_config(
                    config,
                    "./instructions/voice-input-normalization.md",
                    apply=apply,
                    remove=remove,
                    backup_dir=backup_dir,
                )
            combined_status = combine_status(status, cfg_status, apply)
            results.append(Result(agent, combined_status, f"{target}; {config}", f"{real}; {cfg_real}", f"{detail}; {cfg_detail}", restart))
        else:
            status, detail = upsert_markdown(target, apply=apply, remove=remove, backup_dir=backup_dir)
            results.append(Result(agent, status, str(target), str(real), detail, restart))
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Install voice input normalization for Codex, Claude, and AntiGravity, plus optional detected agents.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Preview detected targets, their resolved real paths and intended changes.")
    mode.add_argument("--apply", action="store_true", help="Apply changes with backups.")
    parser.add_argument("--remove", action="store_true", help="Remove managed blocks/files instead of installing them.")
    parser.add_argument("--home", default=str(Path.home()), help="Override home directory for testing.")
    parser.add_argument("--backup-dir", default=None, help="Folder for backups (default: next to each changed file).")
    parser.add_argument("--force-claude-rules", action="store_true",
                        help="Install Claude's dedicated rules file even when ~/.claude/CLAUDE.md already carries an equivalent heading.")
    parser.add_argument("--only", action="append", choices=sorted(AGENT_KEYS), default=None,
                        help="Limit install or --remove to this agent; repeat for several (default: every detected agent).")
    args = parser.parse_args(argv)
    apply = bool(args.apply)

    home = Path(args.home).expanduser()
    backup_dir = Path(args.backup_dir).expanduser() if args.backup_dir else None
    results = run(home, apply=apply, remove=args.remove, backup_dir=backup_dir,
                  force_claude=args.force_claude_rules, only=args.only)
    if not results:
        if args.only:
            print(f"No detected target matches --only {' '.join(args.only)} (OpenCode counts only when it is installed).")
        else:
            print("No AI agent targets available.")
        return 0

    print("語音輸入文字正規化：跨 Agent 安裝結果")
    for item in results:
        print(f"\n[{item.status}] {item.agent}")
        print(f"- 設定檔：{item.target}")
        print(f"- 實際路徑：{item.real}")
        print(f"- 驗證：{item.verification}")
        print(f"- 重啟：{item.restart}")

    return 1 if any(r.status == "failed" for r in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_SCRIPTS_INSTALL_VOICE_INPUT_NORMALIZATION_PY_B97D5B4209
chmod +x "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/install_voice_input_normalization.py"

# voice-input-normalization/scripts/mishear_terms.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/mishear_terms.py")"
cat > "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/mishear_terms.py" <<'AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_SCRIPTS_MISHEAR_TERMS_PY_B7001DB2D1'
#!/usr/bin/env python3
"""個人聽錯詞表：語音輸入、逐字稿校稿、字幕清字三處共用的「常被聽成 → 正確寫法」對照。

  mishear_terms.py list [--json]                       列出表裡每一筆
  mishear_terms.py check <文字檔> [--json]             列出命中的聽錯詞與建議，不改檔
  mishear_terms.py apply <文字檔> --out <新檔>          套用後另存；來源檔不動
  mishear_terms.py add --heard <聽成> --correct <正確> --kind <類別> [--note <備註>]   加一筆
  mishear_terms.py init                                表還不存在時，從 assets/ 的範本建一份

表在哪裡：--table <檔>；沒給就看環境變數 MISHEAR_TABLE（設成 off 是這次不用）；再沒有就是這個技能資料夾往上兩層的
knowledge/聽錯詞表.md（共用資料層的 {{SYNC_ROOT}}/knowledge/聽錯詞表.md）。找不到表時 list、check、apply 印一行說明、
結束代碼 0（apply 照樣寫出一份沒改的 --out），不擋任何流程。

表是一張 Markdown 表格，四欄：常被聽成｜正確寫法｜類別（工具／人名／專案／術語）｜備註。規則：

- 只換整詞：英數字開頭或結尾的詞，前後不能再接英數字或底線（Cloud 不會改到 Cloudflare），也不能用連字號或點
  和別的英數字連在一起：識別字與檔名的一段不換（my_art_file、art-file.md、foo.art 都不動，「這個 art 很好」照換；
  state-of-the-art 這種用連字號連起來的詞也因此不換，要換就把整個寫法加進表裡）。中文沒有詞界，命中處已經是
  正確寫法的一部分就跳過。詞中間的空白可以是一個以上的空格。
- 大小寫：英文不分大小寫比對（call desk、Call Desk 都算），換上去的寫法照表裡「正確寫法」那一格；已經和正確寫法
  一模一樣的不算命中。
- 同一個詞有兩筆以上不同的正確寫法：只列出（多種可能），apply 不換。
- 備註以「只提示」開頭：只列出，apply 不換（本身是正常用字的詞，例如 scheme）。
- 長的詞先比；已經被長詞命中的位置，短詞不再重複命中。
- 中文沒有詞界：兩個字的詞會命中更長的詞裡面（「翻例」會改到「推翻例外」）。所以兩個中文字的詞，命中處前面或後面
  還連著中文字時只列出、不自動換（分不出它是不是別的詞的一部分）；前後都是標點、空白或行首行尾才換。要它在句子裡也
  自動換，就把前後的字一起寫進表（「一個翻例」）。add 對兩個中文字的詞會提醒，單一個字的詞一定要標「只提示」才收；和既有條目方向相反的（A→B 之後又加 B→A）不收。
- apply 的 --out 不能是來源檔，也不能是詞表自己（加 --force 也不行）。

- 命中處落在正確寫法的範圍裡、只差大小寫（claude code 之於 Claude Code）：整個範圍換成正確寫法，不會只換一半。
  換上去的字不會再被別的規則比對。
- 不動的地方：行內 `程式碼`、``` 與 ~~~ 程式碼區塊（兩種圍欄互不結束對方，收尾的圍欄要和開頭同一種、一樣長或更長）、
  Markdown 裡四格或 tab 起頭的縮排程式碼（清單底下的縮排續行照常看）、網址、路徑與帶副檔名的檔名、
  Markdown 連結的目標（括號裡那一段）、任何檔裡的字幕時間行與它上面的段號。

看得懂的檔：SRT、VTT（只動文字行，段號、時間行〔有沒有毫秒都認〕、NOTE／STYLE 區塊不動）、Markdown（開頭的 YAML 不動）、
其他一律當純文字（副檔名是 .txt 但內容是字幕時，時間行與段號一樣不動）。一個詞被切在兩行或兩段字幕之間時抓不到。

add 會先拿鎖（同一張表一次一個行程），拿到後重讀、只加一行、寫完讀回確認自己那一行與其他行都在。

結束代碼：0 做完（有沒有命中都是 0；這是提醒，不是關卡）；1 add 等不到鎖，或寫完讀回發現少了行；2 參數或檔案有問題（讀不到、不是 UTF-8、--out 就是來源檔、
add 的內容不合格、要加一筆卻沒有表）。
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import hashlib
import shutil
import sys
import tempfile
import time

SCRIPT = Path(__file__).resolve()
TABLE_NAME = "聽錯詞表.md"
TEMPLATE = SCRIPT.parents[1] / "assets" / "聽錯詞表.template.md"
ENV = "MISHEAR_TABLE"
HEADER = ("常被聽成", "正確寫法", "類別", "備註")
KINDS = ("工具", "人名", "專案", "術語")
HINT_ONLY = "只提示"
TIMECODE = re.compile(r"\d{1,3}:\d{2}(?::\d{2})?(?:[,.]\d{1,3})?\s*-->\s*\d{1,3}:\d{2}(?::\d{2})?(?:[,.]\d{1,3})?")   # 毫秒可以沒有
SEPARATOR_CELL = re.compile(r":?-{2,}:?")
INLINE_CODE = re.compile(r"`[^`\n]*`")
# 不動的區段：行內程式碼、Markdown 連結的目標、網址、路徑、帶副檔名的檔名
KEPT = [INLINE_CODE,
        re.compile(r"\]\([^)\n]*\)"),
        re.compile(r"(?:https?://|www\.)[^\s<>「」（）]+", re.IGNORECASE),
        re.compile(r"[^\s（）()\[\]「」，。、；：]*[/\\][^\s（）()\[\]「」，。、；：]*"),
        re.compile(r"[A-Za-z0-9_\-.]+\.[A-Za-z][A-Za-z0-9]{0,4}(?![A-Za-z0-9])")]
LOCK_TRIES, LOCK_WAIT = 40, 0.25
WORD = "A-Za-z0-9"
# 英數詞的詞界：旁邊不能是英數字或底線，也不能隔著一個連字號或點接英數字（識別字、檔名的一段）。
NOT_AFTER_WORD = rf"(?<![{WORD}_])(?<![{WORD}_][-.])"
NOT_BEFORE_WORD = rf"(?![{WORD}_])(?![-.][{WORD}_])"
FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
LIST_ITEM = re.compile(r"^\s*(?:[-+*]|\d+[.)])\s")
INDENTED = re.compile(r"^(?: {4}|\t)")


class Problem(Exception):
    """給使用者看的錯誤，結束代碼 2。"""


def default_table() -> Path:
    return SCRIPT.parents[3] / "knowledge" / TABLE_NAME


def find_table(given: Path | None) -> tuple[Path | None, str]:
    """回傳（表的路徑或 None, 找不到時的一句說明）。"""
    if given is not None:
        if not given.is_file():
            raise Problem(f"--table 指的檔不存在：{given}")
        return given, ""
    told = os.environ.get(ENV, "").strip()
    if told.lower() == "off":
        return None, f"環境變數 {ENV}=off，這次不用聽錯詞表"
    place = Path(told).expanduser() if told else default_table()
    if place.is_file():
        return place, ""
    return None, (f"找不到聽錯詞表（{place}），略過；要用的話照 assets/{TEMPLATE.name} 建一份"
                  f"（mishear_terms.py init），或用 --table／{ENV} 指到你的表")


def split_row(line: str) -> list[str] | None:
    """表格的一列拆成各格；不是表格列回 None。格子裡的 \\| 算字。"""
    text = line.strip()
    if not text.startswith("|"):
        return None
    cells = [cell.replace("\\|", "|").strip() for cell in re.split(r"(?<!\\)\|", text.strip("|"))]
    return cells


def is_header(cells: list[str] | None) -> bool:
    return bool(cells) and len(cells) >= 2 and (cells[0], cells[1]) == HEADER[:2]


def is_data_row(cells: list[str] | None) -> bool:
    if not cells or len(cells) < 2 or not cells[0] or not cells[1]:
        return False
    if is_header(cells) or all(SEPARATOR_CELL.fullmatch(cell or "--") for cell in cells):
        return False
    return True


def read_text(path: Path) -> str:
    try:
        return path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        raise Problem(f"{path.name} 不是 UTF-8 文字檔") from None
    except OSError as exc:
        raise Problem(f"讀不到 {path}：{exc}") from None


def load_entries(table: Path) -> list[dict]:
    """表裡的每一筆：heard、correct、kind、note、line（表的第幾行）。只讀表頭是「常被聽成」的表格，
    同一個檔裡說明格式用的其他表格不算。"""
    entries, inside = [], False
    for number, line in enumerate(read_text(table).lstrip("\ufeff").splitlines(), 1):
        cells = split_row(line)
        if cells is None:
            inside = False
            continue
        if is_header(cells):
            inside = True
            continue
        if not inside or not is_data_row(cells):
            continue
        cells += [""] * (4 - len(cells))
        entries.append({"heard": cells[0], "correct": cells[1], "kind": cells[2], "note": cells[3], "line": number})
    return entries


def grouped(entries: list[dict]) -> list[dict]:
    """同一個「常被聽成」收成一組：{"heard", "suggest": [正確寫法…], "mode": auto／ambiguous／hint, "kind", "note"}。
    長的詞排前面。"""
    groups: dict[str, dict] = {}
    for entry in entries:
        key = " ".join(entry["heard"].split()).casefold()
        group = groups.setdefault(key, {"heard": entry["heard"], "suggest": [], "hint": False,
                                        "kind": entry["kind"], "note": entry["note"]})
        if entry["correct"] not in group["suggest"]:
            group["suggest"].append(entry["correct"])
        group["hint"] = group["hint"] or entry["note"].startswith(HINT_ONLY)
    found = []
    for group in groups.values():
        mode = "ambiguous" if len(group["suggest"]) > 1 else ("hint" if group["hint"] else "auto")
        found.append({"heard": group["heard"], "suggest": group["suggest"], "mode": mode,
                      "kind": group["kind"], "note": group["note"]})
    return sorted(found, key=lambda g: -len(g["heard"]))


def pattern_for(heard: str) -> re.Pattern:
    pieces = [re.escape(piece) for piece in heard.split()]
    body = r"[ \t\u3000]+".join(pieces)
    head = NOT_AFTER_WORD if re.match(rf"[{WORD}]", heard) else ""
    tail = NOT_BEFORE_WORD if re.search(rf"[{WORD}]$", heard) else ""
    return re.compile(head + body + tail, re.IGNORECASE)


_CJK_CHAR = re.compile(r"[\u3400-\u9fff]")
SHORT_IN_RUN = "兩個字、前後連著中文字，分不出詞界"


def kept_spans(text: str) -> list[tuple[int, int]]:
    return [match.span() for pattern in KEPT for match in pattern.finditer(text)]


def hits_in(text: str, groups: list[dict], kept: list[tuple[int, int]] = ()) -> list[dict]:
    """一行文字裡的命中：[{start, end, text, heard, suggest, mode, kind, note}]，照位置排。kept 是另外不能動的區段。

    命中處如果落在「正確寫法」的範圍裡（不分大小寫，例如 claude code 之於 Claude Code）：整個範圍已經和正確寫法
    一模一樣就不算命中；只差大小寫就把整個範圍當成一個命中、換成正確寫法，不會只換前半而多出一截（Claude Code code）。
    替換是照原文的位置一次做完的，換上去的字不會再被別的規則比對。"""
    taken = list(kept) + kept_spans(text)
    for group in groups:                                                 # 任何一筆的正確寫法已經寫對的地方，別的規則也不能進去改
        for correct in group["suggest"]:
            taken += [m.span() for m in pattern_for(correct).finditer(text) if m.group(0) == correct]
    found = []
    for group in groups:
        right = [match.span() for correct in group["suggest"] for match in pattern_for(correct).finditer(text)]
        for match in pattern_for(group["heard"]).finditer(text):
            start, end = match.span()
            if start == end:
                continue
            around = next(((a, b) for a, b in right if a <= start and end <= b), None)
            if around:
                start, end = around
            said = text[start:end]
            if said in group["suggest"]:                                 # 已經是正確寫法
                continue
            if any(start < b and a < end for a, b in taken):             # 長詞已經命中，或在不能動的區段裡
                continue
            taken.append((start, end))
            hit = {"start": start, "end": end, "text": said, **group}
            if hit["mode"] == "auto" and short_term(group["heard"]) == "short" and (
                    _CJK_CHAR.match(text[start - 1:start]) or _CJK_CHAR.match(text[end:end + 1])):
                hit["mode"] = "hint"                                     # 「翻例」在「推翻例外」裡：分不出詞界，只列出
                hit["note"] = (SHORT_IN_RUN + "；" + hit["note"]).rstrip("；")
            found.append(hit)
    return sorted(found, key=lambda hit: hit["start"])


def replaced(text: str, hits: list[dict]) -> str:
    for hit in sorted(hits, key=lambda h: -h["start"]):
        if hit["mode"] == "auto":
            text = text[:hit["start"]] + hit["suggest"][0] + text[hit["end"]:]
    return text


def file_kind(path: Path) -> str:
    suffix = path.suffix.lower()
    return {".srt": "srt", ".vtt": "vtt", ".md": "markdown", ".markdown": "markdown"}.get(suffix, "text")


def text_lines(lines: list[str], kind: str) -> list[tuple[int, int | None]]:
    """哪幾行是可以動的文字：[(行的位置, 第幾段字幕或 None)]。"""
    bodies = [line.rstrip("\r\n") for line in lines]
    found: list[tuple[int, int | None]] = []
    if kind in ("srt", "vtt"):
        cue, skipping = 0, False
        for at, body in enumerate(bodies):
            following = bodies[at + 1] if at + 1 < len(bodies) else ""
            if not body.strip():
                skipping = False
                continue
            if TIMECODE.search(body):
                cue += 1
                continue
            if skipping or TIMECODE.search(following):                   # 段號或 cue 名稱
                continue
            if kind == "vtt" and (cue == 0 or re.match(r"(NOTE|STYLE|REGION)\b", body)):
                skipping = bool(re.match(r"(NOTE|STYLE|REGION)\b", body)) or cue == 0
                continue
            if cue:
                found.append((at, cue))
        return found
    fence, front = None, False        # fence：開著的程式碼區塊 (圍欄字元, 長度)
    in_list = False                   # 上一個不縮排的文字行是清單項目（或它沒隔空行的續行）
    for at, body in enumerate(bodies):
        if kind == "markdown":
            if at == 0 and body.strip() == "---":
                front = True
                continue
            if front:
                front = body.strip() not in ("---", "...")
                continue
        opened = FENCE.match(body)
        if opened:                                                       # 程式碼區塊：純文字檔裡的也不動
            char, length = opened.group(1)[0], len(opened.group(1))
            if fence is None:
                fence = (char, length)
                continue
            if char == fence[0] and length >= fence[1] and not opened.group(2).strip():
                fence = None                                             # 同一種圍欄、一樣長或更長、後面沒有字：收尾
                continue
        if fence is not None:
            continue
        if not body.strip():
            continue
        if TIMECODE.search(body):                                        # 副檔名不是字幕、內容卻是：時間行不動
            continue
        following = bodies[at + 1] if at + 1 < len(bodies) else ""
        if body.strip().isdigit() and TIMECODE.search(following):        # 時間行上面的段號
            continue
        if kind == "markdown":
            if INDENTED.match(body):
                if not in_list and not LIST_ITEM.match(body):
                    continue                                             # 縮排程式碼：不在清單底下的四格或 tab 起頭，不動
            else:
                in_list = bool(LIST_ITEM.match(body)) or (in_list and at > 0 and bool(bodies[at - 1].strip()))
        found.append((at, None))
    return found


def scan(path: Path, groups: list[dict]) -> tuple[list[str], list[dict], str]:
    """回傳（原本的每一行含換行, 命中清單, 檔案類型）；命中多 line（第幾行）、cue（第幾段字幕或 None）。"""
    kind = file_kind(path)
    lines = read_text(path).splitlines(keepends=True)
    hits = []
    for at, cue in text_lines(lines, kind):
        body = lines[at].rstrip("\r\n").lstrip("\ufeff")
        offset = len(lines[at].rstrip("\r\n")) - len(body)
        for hit in hits_in(body, groups):
            hits.append({**hit, "start": hit["start"] + offset, "end": hit["end"] + offset, "line": at + 1, "cue": cue})
    return lines, hits, kind


MODE_WORDS = {"auto": "建議改成", "ambiguous": "多種可能，只列出", "hint": "只提示，不自動換"}


def describe(hit: dict) -> str:
    where = f"第 {hit['line']} 行" + (f"（第 {hit['cue']} 段）" if hit.get("cue") else "")
    why = SHORT_IN_RUN + "，只列出" if hit["mode"] == "hint" and hit["note"].startswith(SHORT_IN_RUN) else MODE_WORDS[hit["mode"]]
    return f"  {where}：「{hit['text']}」→ {'／'.join(hit['suggest'])}（{why}）"


def public(hit: dict) -> dict:
    return {key: hit[key] for key in ("line", "cue", "text", "heard", "suggest", "mode", "kind", "note")}


def write_new(path: Path, data: bytes) -> None:
    """先寫旁邊的暫存檔再換上；中途失敗時原檔還在。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, name = tempfile.mkstemp(prefix=".mishear-", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(handle, "wb") as out:
            out.write(data)
        os.replace(name, path)
    except OSError:
        if os.path.exists(name):
            os.replace(name, name + ".failed")
        raise


def command_list(args) -> int:
    table, why = find_table(args.table)
    if table is None:
        print(json.dumps({"found": False, "table": None, "entries": [], "said": why}, ensure_ascii=False)
              if args.json else f"[INFO] {why}")
        return 0
    entries = load_entries(table)
    if args.json:
        print(json.dumps({"found": True, "table": str(table), "entries": entries, "groups": grouped(entries)},
                         ensure_ascii=False))
        return 0
    print(f"[INFO] 聽錯詞表：{table}（{len(entries)} 筆）")
    for group in grouped(entries):
        extra = "" if group["mode"] == "auto" else f"　〔{MODE_WORDS[group['mode']]}〕"
        print(f"  {group['heard']} → {'／'.join(group['suggest'])}　[{group['kind'] or '沒寫類別'}]{extra}")
    odd = [entry for entry in entries if entry["kind"] not in KINDS]
    if odd:
        print(f"[WARN] {len(odd)} 筆的類別不是 {'／'.join(KINDS)}：" + "、".join(f"第 {e['line']} 行" for e in odd))
    return 0


def command_check(args) -> int:
    if not args.file.is_file():
        raise Problem(f"找不到 {args.file}")
    table, why = find_table(args.table)
    if table is None:
        print(json.dumps({"found": False, "table": None, "hits": [], "said": why}, ensure_ascii=False)
              if args.json else f"[INFO] {why}")
        return 0
    entries = load_entries(table)
    _, hits, kind = scan(args.file, grouped(entries))
    if args.json:
        print(json.dumps({"found": True, "table": str(table), "entries": len(entries), "kind": kind,
                          "hits": [public(hit) for hit in hits]}, ensure_ascii=False))
        return 0
    if not hits:
        print(f"[OK] {args.file.name}：聽錯詞表（{len(entries)} 筆）沒有命中")
        return 0
    sure = sum(hit["mode"] == "auto" for hit in hits)
    print(f"[提醒] {args.file.name}：聽錯詞表命中 {len(hits)} 處（{sure} 處可以直接套用，{len(hits) - sure} 處只列出）；"
          "命中不代表一定錯，看前後文再改")
    for hit in hits:
        print(describe(hit))
    return 0


def same_place(first: Path, second: Path) -> bool:
    """兩個路徑是不是同一個檔（其中一個還不存在也比得出來；捷徑、硬連結都算）。"""
    try:
        if first.exists() and second.exists() and os.path.samefile(first, second):
            return True
        return first.resolve() == second.resolve()
    except OSError:
        return False


def command_apply(args) -> int:
    if not args.file.is_file():
        raise Problem(f"找不到 {args.file}")
    if same_place(args.out, args.file):
        raise Problem("--out 不能就是來源檔（加 --force 也不行）：套用後另存新檔，來源留著對照")
    table, why = find_table(args.table)
    if table is not None and same_place(args.out, table):
        raise Problem("--out 指到聽錯詞表自己：套用的結果不能寫進詞表（加 --force 也不行），換一個輸出檔名")
    if args.out.exists() and not args.force:
        raise Problem(f"{args.out} 已經存在；換一個檔名，或確定可以換掉再加 --force")
    if table is None:
        write_new(args.out, args.file.read_bytes())
        print(f"[INFO] {why}；{args.out.name} 是沒改過的複本")
        return 0
    lines, hits, _ = scan(args.file, grouped(load_entries(table)))
    by_line: dict[int, list[dict]] = {}
    for hit in hits:
        by_line.setdefault(hit["line"], []).append(hit)
    for number, found in by_line.items():
        whole = lines[number - 1]
        body = whole.rstrip("\r\n")
        lines[number - 1] = replaced(body, found) + whole[len(body):]
    write_new(args.out, "".join(lines).encode("utf-8"))
    done = [hit for hit in hits if hit["mode"] == "auto"]
    left = [hit for hit in hits if hit["mode"] != "auto"]
    print(f"[OK] 輸出 {args.out}：換了 {len(done)} 處" + (f"，另有 {len(left)} 處只列出、沒有換" if left else ""))
    for hit in done + left:
        print(describe(hit))
    return 0


def short_term(heard: str) -> str:
    """這個詞會不會短到容易誤換：single＝只有一個字（中文字或一個英數字元）；short＝兩個中文字；其餘回空字串。
    英文有詞界，兩個字母以上不算短。"""
    text = "".join(heard.split())
    if len(text) <= 1:
        return "single"
    if all(not character.isascii() for character in text) and len(text) == 2:
        return "short"
    return ""


def cell_problem(name: str, value: str) -> str | None:
    if not value.strip():
        return f"{name} 不能是空的"
    if "\n" in value or "\r" in value or "|" in value:
        return f"{name} 不能有換行或 | 符號"
    return None


def command_add(args) -> int:
    heard, correct, note = (" ".join(value.split()) for value in (args.heard, args.correct, args.note or ""))
    for name, value in (("--heard", heard), ("--correct", correct)):
        wrong = cell_problem(name, value)
        if wrong:
            raise Problem(wrong)
    if "|" in note:
        raise Problem("--note 不能有 | 符號")
    if heard == correct:
        raise Problem("聽成的和正確的一樣，不用加")
    if args.kind not in KINDS:
        raise Problem(f"--kind 要是 {'／'.join(KINDS)} 其中一個")
    table, why = find_table(args.table)
    if table is None:
        raise Problem(f"{why.replace('，略過', '')}。沒有表可以加")
    table = table.resolve()
    with table_lock(table):
        return add_row(table, heard, correct, args.kind, note)


class Busy(Exception):
    """別的行程正在改這張表，等了還是拿不到鎖。"""


class table_lock:
    """同一張表一次只讓一個行程改。鎖檔放在系統暫存區（不放在表旁邊，雲端資料夾不多一個檔）；
    行程結束或當掉，鎖自己會放開。拿不到就每 LOCK_WAIT 秒再試，LOCK_TRIES 次後丟 Busy。"""

    def __init__(self, table: Path):
        name = hashlib.sha256(str(table).encode("utf-8")).hexdigest()[:24]
        self.place = Path(tempfile.gettempdir()) / f"mishear-{name}.lock"
        self.handle = None

    def __enter__(self):
        try:
            import fcntl
        except ImportError:                                               # 沒有 fcntl 的系統：用「檔案已存在」當鎖
            fcntl = None
        for _ in range(LOCK_TRIES):
            try:
                if fcntl is not None:
                    self.handle = open(self.place, "a+")
                    fcntl.flock(self.handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    return self
                self.handle = os.fdopen(os.open(self.place, os.O_CREAT | os.O_EXCL | os.O_WRONLY), "w")
                self.exclusive = True
                return self
            except OSError:
                if self.handle is not None:
                    self.handle.close()
                    self.handle = None
                time.sleep(LOCK_WAIT)
        raise Busy(f"別的行程正在改這張表，等了 {LOCK_TRIES * LOCK_WAIT:g} 秒還是拿不到鎖（{self.place}）：沒有加，稍後再跑一次")

    def __exit__(self, *exc):
        if self.handle is not None:
            self.handle.close()
            if getattr(self, "exclusive", False):
                os.unlink(self.place)
        return False


def add_row(table: Path, heard: str, correct: str, kind: str, note: str) -> int:
    before = read_text(table)                                            # 拿到鎖之後、寫入前一刻重讀
    rows = before.splitlines(keepends=True)
    entries = load_entries(table)
    if any(e["heard"].casefold() == heard.casefold() and e["correct"] == correct for e in entries):
        print(f"[INFO] 表裡已經有 {heard} → {correct}，沒有再加")
        return 0
    squash = lambda text: "".join(text.split()).casefold()               # noqa: E731
    for e in entries:                                                    # 反方向的條目：兩筆互相改來改去，原本那筆也會失效
        if squash(e["correct"]) == squash(heard) or (squash(e["heard"]) == squash(correct) and squash(e["correct"]) != squash(correct)):
            raise Problem(f"和第 {e['line']} 行（{e['heard']} → {e['correct']}）方向相反：兩筆會互相抵銷。"
                          "要改方向就直接改那一行；兩種寫法都對的話，這個詞不該放進表")
    hint_only = note.startswith(HINT_ONLY)
    risky = short_term(heard)
    if risky == "single" and not hint_only:
        raise Problem(f"「{heard}」只有一個字，到處都會命中、一定誤換：寫長一點（連前後的字一起），"
                      f"或在 --note 開頭寫「{HINT_ONLY}」讓它只列出、不自動換")
    last = max((e["line"] for e in entries), default=0)
    if not last:                                                         # 還沒有任何一筆：接在表頭的分隔列後面
        heads = [n for n, line in enumerate(rows, 1) if is_header(split_row(line))]
        if not heads:
            raise Problem(f"{table.name} 裡找不到表頭「| {' | '.join(HEADER)} |」，不知道要加在哪")
        last = heads[0] + (1 if heads[0] < len(rows) and (split_row(rows[heads[0]]) or [""])[0].startswith((":-", "--")) else 0)
    ending = "\r\n" if rows[last - 1].endswith("\r\n") else "\n"
    if not rows[last - 1].endswith(("\n", "\r")):
        rows[last - 1] += ending
    mine = f"| {heard} | {correct} | {kind} | {note} |"
    rows.insert(last, mine + ending)
    write_new(table, "".join(rows).encode("utf-8"))
    after = read_text(table).splitlines()                                # 寫完讀回：自己那一行在、其他行一行不少
    kept = before.splitlines()
    if after.count(mine) != 1 or len(after) != len(kept) + 1 or after[:last] != kept[:last] or after[last + 1:] != kept[last:]:
        raise Lost(f"寫完讀回 {table.name}，自己加的那一行不在，或其他行和寫入前不一樣（可能有別的程式同時在改）："
                   "先打開這個檔確認內容，再決定要不要重加")
    print(f"[OK] 加了一筆（{table} 第 {last + 1} 行）：{heard} → {correct}　[{kind}]")
    if risky and not hint_only:
        print(f"[提醒] 「{heard}」很短，中文沒有詞界，會命中更長的詞裡面（例如「翻例」會改到「推翻例外」）。"
              f"前後連著中文字的命中只會列出、不自動換；要在句子裡也自動換，把前後的字一起寫進去（詞寫長一點）")
    others = [e["correct"] for e in entries if e["heard"].casefold() == heard.casefold()]
    if others:
        print(f"[提醒] 「{heard}」現在有 {len(others) + 1} 種正確寫法（{'／'.join(others + [correct])}）：之後只列出、不會自動換")
    return 0


class Lost(Exception):
    """寫完讀回發現少了行。"""


def command_init(args) -> int:
    place = args.table or (Path(os.environ[ENV]).expanduser() if os.environ.get(ENV, "").strip() not in ("", "off")
                           else default_table())
    if place.exists():
        print(f"[INFO] {place} 已經在了，沒有動它")
        return 0
    if not TEMPLATE.is_file():
        raise Problem(f"找不到範本 {TEMPLATE}")
    place.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(TEMPLATE, place)
    print(f"[OK] 從範本建了 {place}；打開它換成你自己常被聽錯的詞")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog=SCRIPT.name, description="個人聽錯詞表：列出、檢查、套用、加一筆")
    commands = parser.add_subparsers(dest="command", required=True)

    def table_option(sub) -> None:
        sub.add_argument("--table", type=Path, help=f"表的位置（預設看 {ENV}，再來是共用資料層的 knowledge/{TABLE_NAME}）")

    listing = commands.add_parser("list", help="列出表裡每一筆")
    listing.add_argument("--json", action="store_true")
    check = commands.add_parser("check", help="列出命中的聽錯詞與建議，不改檔")
    check.add_argument("file", type=Path)
    check.add_argument("--json", action="store_true")
    apply = commands.add_parser("apply", help="套用後另存新檔")
    apply.add_argument("file", type=Path)
    apply.add_argument("--out", type=Path, required=True)
    apply.add_argument("--force", action="store_true", help="--out 已經存在時照樣換掉")
    add = commands.add_parser("add", help="加一筆")
    add.add_argument("--heard", required=True, help="常被聽成什麼")
    add.add_argument("--correct", required=True, help="正確寫法")
    add.add_argument("--kind", required=True, help="／".join(KINDS))
    add.add_argument("--note", default="", help=f"備註；以「{HINT_ONLY}」開頭的只列出、不自動換")
    init = commands.add_parser("init", help="表還不存在時從範本建一份")
    for sub in (listing, check, apply, add, init):
        table_option(sub)
    args = parser.parse_args(argv)
    run = {"list": command_list, "check": command_check, "apply": command_apply, "add": command_add, "init": command_init}
    try:
        return run[args.command](args)
    except Problem as exc:
        print(f"[ERR] {exc}", file=sys.stderr)
        return 2
    except (Busy, Lost) as exc:
        print(f"[ERR] {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"[ERR] 檔案寫不進去或讀不到：{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_SCRIPTS_MISHEAR_TERMS_PY_B7001DB2D1

# voice-input-normalization/scripts/test_install_voice_input_normalization.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/test_install_voice_input_normalization.py")"
cat > "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/test_install_voice_input_normalization.py" <<'AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_SCRIPTS_TEST_INSTALL_VOICE_INPUT_NORMALIZATION_PY_BF07CDF961'
"""Tests for install_voice_input_normalization.py, run against a throwaway home folder.

    python-tools-python -m pytest -q -p no:cacheprovider test_install_voice_input_normalization.py
"""
from __future__ import annotations

import importlib.util
import os
import sys
import time
from pathlib import Path

try:
    import pytest
except ImportError:  # 系統內建的 python3 沒有 pytest：說清楚怎麼跑，不只丟一行找不到模組
    NEEDS = ("這個檔的測試要用 pytest 跑：python-tools-python -m pytest -q -p no:cacheprovider "
             "test_install_voice_input_normalization.py（這個 Python 沒有 pytest）")
    if __name__ == "__main__":
        print("[SKIP] " + NEEDS)
        raise SystemExit(0)
    raise ModuleNotFoundError(NEEDS) from None

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("installer", HERE / "install_voice_input_normalization.py")
installer = importlib.util.module_from_spec(spec)
sys.modules["installer"] = installer
spec.loader.exec_module(installer)


FULL_BODY = (
    "- 依上下文理解最合理的原意，不逐字死讀；小錯字不逐項糾正。音譯對照只是語境提示。\n"
    "- 關鍵資訊讀不準時先用一句話確認再做，不把猜測當事實執行；不捏造沒說過的內容。\n"
    "- 回覆用修正後的自然語意。\n"
    "- 改口時取修正後的意思；長段口述先回述目標再動手。\n"
    "- 口述機密時提醒改用本機聽寫。\n"
)
FULL_SECTION = "## 語音輸入的理解\n\n" + FULL_BODY


@pytest.fixture(autouse=True)
def no_opencode(monkeypatch):
    # Keep the target list fixed no matter what is installed on the test machine.
    monkeypatch.setattr(installer, "command_exists", lambda name: False)


@pytest.fixture(autouse=True)
def never_real_trash(tmp_path, monkeypatch):
    # No test may send files to the user's real Trash: every --remove uses this stand-in
    # unless a test swaps in its own (fake_trash below, or None for "no trash command").
    can = tmp_path / "default-trash-can"
    can.mkdir()
    script = tmp_path / "default-trash"
    script.write_text(f'#!/bin/sh\nmv "$1" "{can}/"\n', encoding="utf-8")
    script.chmod(0o755)
    monkeypatch.setattr(installer, "find_trash", lambda: str(script))
    return can


def test_tests_never_reach_the_real_trash_command():
    assert "default-trash" in installer.find_trash()


def make_home(tmp_path: Path) -> Path:
    home = tmp_path / "home"
    for d in (".codex", ".claude", ".gemini"):
        (home / d).mkdir(parents=True)
    return home


def by_agent(results):
    return {r.agent: r for r in results}


def test_symlink_to_core_rules_is_skipped(tmp_path):
    home = make_home(tmp_path)
    shared = tmp_path / "sync" / "core-rules.md"
    shared.parent.mkdir()
    shared.write_text("# shared rules\n", encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(shared)
    (home / ".gemini" / "GEMINI.md").symlink_to(shared)

    dry = by_agent(installer.run(home, apply=False, remove=False))
    assert dry["ChatGPT Codex"].status == "skipped"
    assert dry["ChatGPT Codex"].real == str(shared.resolve())
    assert "共用主規則檔" in dry["ChatGPT Codex"].verification

    res = by_agent(installer.run(home, apply=True, remove=False))
    assert res["ChatGPT Codex"].status == "skipped"
    assert res["AntiGravity/Gemini"].status == "skipped"
    assert res["Claude Code"].status == "updated"
    assert shared.read_text(encoding="utf-8") == "# shared rules\n"
    assert not list(shared.parent.glob("*.bak*"))


def test_symlink_outside_agent_home_is_skipped(tmp_path):
    home = make_home(tmp_path)
    other = tmp_path / "elsewhere" / "AGENTS.md"
    other.parent.mkdir()
    other.write_text("x\n", encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(other)
    res = by_agent(installer.run(home, apply=True, remove=False))
    assert res["ChatGPT Codex"].status == "skipped"
    assert other.read_text(encoding="utf-8") == "x\n"


def test_two_entries_same_real_file(tmp_path):
    # V24: both entries must pass the "inside the agent home" rule so that only the
    # same-file check can stop the second write. ~/.gemini is a symlink to ~/.codex and
    # AGENTS.md links to GEMINI.md, so both targets resolve to one file inside that home.
    home = tmp_path / "home"
    (home / ".codex").mkdir(parents=True)
    (home / ".claude").mkdir()
    (home / ".gemini").symlink_to(home / ".codex")
    real = home / ".codex" / "GEMINI.md"
    real.write_text("# shared inside home\n", encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(real)
    res = by_agent(installer.run(home, apply=True, remove=False))
    assert res["ChatGPT Codex"].status == "updated"
    assert res["AntiGravity/Gemini"].status == "skipped"
    assert "handled once" in res["AntiGravity/Gemini"].verification
    assert res["ChatGPT Codex"].real == res["AntiGravity/Gemini"].real == str(real.resolve())
    assert real.read_text(encoding="utf-8").count(installer.BEGIN) == 1


def test_two_entries_outside_home_are_both_skipped(tmp_path):
    # Codex and Gemini both link to one portable rules file outside both homes.
    home = make_home(tmp_path)
    shared = tmp_path / "portable" / "rules.md"
    shared.parent.mkdir()
    shared.write_text("# portable\n", encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(shared)
    (home / ".gemini" / "GEMINI.md").symlink_to(shared)
    res = by_agent(installer.run(home, apply=True, remove=False))
    assert res["ChatGPT Codex"].status == "skipped"
    assert res["AntiGravity/Gemini"].status == "skipped"
    assert "outside" in res["AntiGravity/Gemini"].verification
    assert shared.read_text(encoding="utf-8") == "# portable\n"


def test_link_inside_agent_home_is_written(tmp_path):
    home = make_home(tmp_path)
    real = home / ".codex" / "rules" / "main.md"
    real.parent.mkdir()
    real.write_text("# codex\n", encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(real)
    res = by_agent(installer.run(home, apply=True, remove=False))
    assert res["ChatGPT Codex"].status == "updated"
    assert real.read_text(encoding="utf-8").count(installer.BEGIN) == 1
    assert (home / ".codex" / "AGENTS.md").is_symlink()


def test_dedupe_when_agent_home_is_shared(tmp_path, monkeypatch):
    home = make_home(tmp_path)
    target = home / ".codex" / "AGENTS.md"
    target.write_text("# codex\n", encoding="utf-8")
    orig = installer.detect_targets

    def doubled(h):
        items = orig(h)
        return items + [("Codex copy", target, "-", h / ".codex")]

    monkeypatch.setattr(installer, "detect_targets", doubled)
    res = by_agent(installer.run(home, apply=True, remove=False))
    assert res["ChatGPT Codex"].status == "updated"
    assert res["Codex copy"].status == "skipped"
    assert "handled once" in res["Codex copy"].verification
    assert target.read_text(encoding="utf-8").count(installer.BEGIN) == 1


def test_regular_files_updated_with_fresh_mtime_backup(tmp_path):
    home = make_home(tmp_path)
    target = home / ".codex" / "AGENTS.md"
    target.write_text("# codex\n", encoding="utf-8")
    old = time.time() - 30 * 86400
    os.utime(target, (old, old))
    backups = tmp_path / "backups"

    res = by_agent(installer.run(home, apply=True, remove=False, backup_dir=backups))
    assert res["ChatGPT Codex"].status == "updated"
    assert res["ChatGPT Codex"].real == str(target.resolve())
    made = list(backups.glob("AGENTS.md.bak.*"))
    assert len(made) == 1
    assert made[0].read_text(encoding="utf-8") == "# codex\n"
    assert made[0].stat().st_mtime > old + 86400
    assert not list(target.parent.glob("*.bak*"))

    # Running again keeps exactly one managed block; remove takes it out.
    installer.run(home, apply=True, remove=False, backup_dir=backups)
    assert target.read_text(encoding="utf-8").count(installer.BEGIN) == 1
    res = by_agent(installer.run(home, apply=True, remove=True, backup_dir=backups))
    assert res["ChatGPT Codex"].status == "updated"
    assert installer.BEGIN not in target.read_text(encoding="utf-8")


def test_default_backup_stays_next_to_file(tmp_path):
    home = make_home(tmp_path)
    target = home / ".gemini" / "GEMINI.md"
    target.write_text("# g\n", encoding="utf-8")
    installer.run(home, apply=True, remove=False)
    assert len(list(target.parent.glob("GEMINI.md.bak-*"))) == 1


def test_cli_dry_run_prints_real_path(tmp_path, capsys):
    home = make_home(tmp_path)
    shared = tmp_path / "core-rules.md"
    shared.write_text("r\n", encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(shared)
    code = installer.main(["--dry-run", "--home", str(home)])
    out = capsys.readouterr().out
    assert code == 0
    assert f"實際路徑：{shared.resolve()}" in out
    assert "[skipped] ChatGPT Codex" in out


def opencode_home(tmp_path: Path) -> Path:
    home = make_home(tmp_path)
    (home / ".config" / "opencode").mkdir(parents=True)
    return home


def test_end_before_begin_fails_without_writing(tmp_path):
    # V4: END then BEGIN passed the count check and the write added a second BEGIN.
    home = make_home(tmp_path)
    target = home / ".codex" / "AGENTS.md"
    text = f"# codex\n{installer.END}\nmiddle\n{installer.BEGIN}\n"
    target.write_text(text, encoding="utf-8")
    for apply in (False, True):
        res = by_agent(installer.run(home, apply=apply, remove=False))
        assert res["ChatGPT Codex"].status == "failed"
        assert "order" in res["ChatGPT Codex"].verification
    res = by_agent(installer.run(home, apply=True, remove=True))
    assert res["ChatGPT Codex"].status == "failed"
    assert target.read_text(encoding="utf-8") == text
    assert not list(target.parent.glob("*.bak*"))


def test_already_current_is_not_rewritten(tmp_path):
    # V12: a second install rewrote the file and made another backup.
    home = make_home(tmp_path)
    backups = tmp_path / "backups"
    installer.run(home, apply=True, remove=False, backup_dir=backups)
    target = home / ".codex" / "AGENTS.md"
    old = time.time() - 3600
    os.utime(target, (old, old))
    made = len(list(backups.iterdir())) if backups.exists() else 0
    res = by_agent(installer.run(home, apply=True, remove=False, backup_dir=backups))
    assert res["ChatGPT Codex"].status == "unchanged"
    assert "already current" in res["ChatGPT Codex"].verification
    assert target.stat().st_mtime == old
    assert (len(list(backups.iterdir())) if backups.exists() else 0) == made


@pytest.fixture
def fake_trash(tmp_path, monkeypatch):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    bin_trash = tmp_path / "trash-can"
    bin_trash.mkdir()
    script = bin_dir / "trash"
    script.write_text(f'#!/bin/sh\nmv "$1" "{bin_trash}/"\n', encoding="utf-8")
    script.chmod(0o755)
    monkeypatch.setattr(installer, "find_trash", lambda: str(script))
    return bin_trash


def test_remove_moves_empty_dedicated_rule_file_to_trash(tmp_path, fake_trash):
    # V9: --remove left a 1-byte file behind for Claude's dedicated rules file.
    home = make_home(tmp_path)
    installer.run(home, apply=True, remove=False)
    rule = home / ".claude" / "rules" / "voice-input-normalization.md"
    assert rule.exists()
    res = by_agent(installer.run(home, apply=True, remove=True))
    assert res["Claude Code"].status == "updated"
    assert "Trash" in res["Claude Code"].verification
    assert not rule.exists()
    assert (fake_trash / rule.name).exists()
    # Shared entry files that become empty are kept: they are not ours to delete.
    assert (home / ".codex" / "AGENTS.md").exists()


def test_remove_keeps_empty_file_when_trash_missing(tmp_path, monkeypatch):
    home = make_home(tmp_path)
    installer.run(home, apply=True, remove=False)
    monkeypatch.setattr(installer, "find_trash", lambda: None)
    rule = home / ".claude" / "rules" / "voice-input-normalization.md"
    res = by_agent(installer.run(home, apply=True, remove=True))
    assert res["Claude Code"].status == "updated"
    assert "kept the empty file" in res["Claude Code"].verification
    assert rule.read_text(encoding="utf-8").strip() == ""


def test_remove_keeps_dedicated_file_with_other_text(tmp_path, fake_trash):
    home = make_home(tmp_path)
    rule = home / ".claude" / "rules" / "voice-input-normalization.md"
    rule.parent.mkdir(parents=True)
    rule.write_text("# my own note\n", encoding="utf-8")
    installer.run(home, apply=True, remove=False)
    installer.run(home, apply=True, remove=True)
    assert rule.read_text(encoding="utf-8") == "# my own note\n"


def test_remove_does_not_create_opencode_json(tmp_path, fake_trash):
    # V10: --remove --apply created opencode.json when it did not exist.
    home = opencode_home(tmp_path)
    res = by_agent(installer.run(home, apply=True, remove=True))
    assert res["OpenCode"].status == "skipped"
    assert not (home / ".config" / "opencode" / "opencode.json").exists()


def test_opencode_install_then_remove(tmp_path, fake_trash):
    home = opencode_home(tmp_path)
    cfg = home / ".config" / "opencode" / "opencode.json"
    cfg.write_text('{"model": "x"}\n', encoding="utf-8")
    res = by_agent(installer.run(home, apply=True, remove=False))
    assert res["OpenCode"].status == "updated"
    assert "./instructions/voice-input-normalization.md" in cfg.read_text(encoding="utf-8")
    again = by_agent(installer.run(home, apply=True, remove=False))
    assert again["OpenCode"].status == "unchanged"
    res = by_agent(installer.run(home, apply=True, remove=True))
    assert res["OpenCode"].status == "updated"
    assert "voice-input-normalization" not in cfg.read_text(encoding="utf-8")
    assert not (home / ".config" / "opencode" / "instructions" / "voice-input-normalization.md").exists()


def test_opencode_json_array_fails_cleanly(tmp_path):
    # V11: a top-level array raised AttributeError.
    home = opencode_home(tmp_path)
    cfg = home / ".config" / "opencode" / "opencode.json"
    cfg.write_text("[1, 2]\n", encoding="utf-8")
    res = by_agent(installer.run(home, apply=True, remove=False))
    assert res["OpenCode"].status == "failed"
    assert "not an object" in res["OpenCode"].verification
    assert cfg.read_text(encoding="utf-8") == "[1, 2]\n"


def test_non_utf8_target_fails_cleanly(tmp_path, capsys):
    # V11: a non-UTF-8 file raised UnicodeDecodeError and stopped every agent.
    home = opencode_home(tmp_path)
    target = home / ".codex" / "AGENTS.md"
    target.write_bytes(b"\xff\xfe big5 \xa7\x41\n")
    cfg = home / ".config" / "opencode" / "opencode.json"
    cfg.write_bytes(b'{"a": "\xff"}')
    code = installer.main(["--apply", "--home", str(home)])
    out = capsys.readouterr().out
    assert code == 1
    assert "[failed] ChatGPT Codex" in out
    assert "[failed] OpenCode" in out
    assert "UTF-8" in out
    assert "[updated] Claude Code" in out
    assert target.read_bytes() == b"\xff\xfe big5 \xa7\x41\n"


def test_covered_master_does_not_ask_for_proposal(tmp_path):
    home = make_home(tmp_path)
    shared = tmp_path / "sync" / "core-rules.md"
    shared.parent.mkdir()
    shared.write_text("# 規則\n\n" + FULL_SECTION, encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(shared)
    res = by_agent(installer.run(home, apply=False, remove=False))["ChatGPT Codex"]
    assert res.status == "skipped"
    assert "已涵蓋" in res.verification
    assert "提案" in res.verification and "不需要再提案" in res.verification
    assert "請把這段規則以提案方式加進主版本" not in res.verification


def test_outside_home_covered_master_also_not_proposed(tmp_path):
    home = make_home(tmp_path)
    other = tmp_path / "elsewhere" / "AGENTS.md"
    other.parent.mkdir()
    other.write_text("## 語音輸入文字正規化\n\n" + FULL_BODY, encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(other)
    res = by_agent(installer.run(home, apply=False, remove=False))["ChatGPT Codex"]
    assert "已涵蓋" in res.verification


def test_uncovered_master_still_asks_for_proposal(tmp_path):
    home = make_home(tmp_path)
    shared = tmp_path / "sync" / "core-rules.md"
    shared.parent.mkdir()
    shared.write_text("# 規則\n\n## 別的章節\n", encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(shared)
    res = by_agent(installer.run(home, apply=False, remove=False))["ChatGPT Codex"]
    assert "請把這段規則以提案方式加進主版本" in res.verification
    assert "已涵蓋" not in res.verification


def test_dry_run_says_create_for_missing_file_and_update_for_existing(tmp_path):
    home = make_home(tmp_path)
    (home / ".gemini" / "GEMINI.md").write_text("舊內容\n", encoding="utf-8")
    res = by_agent(installer.run(home, apply=False, remove=False))
    assert res["Claude Code"].verification == "would create"
    assert res["AntiGravity/Gemini"].verification == "would update"


@pytest.mark.parametrize("body,expected", [
    ("## 語音輸入的理解\n", True),
    ("\ufeff## 語音輸入的理解\n", True),                       # BOM 開頭
    ("## 三、語音輸入文字正規化\n", True),
    ("```\n# 語音輸入的理解\n```\n", False),                    # 程式碼區塊
    ("<!--\n## 語音輸入的理解\n-->\n", False),                   # HTML 註解
    ("## ~~語音輸入的理解~~ (已移除)\n", False),                  # 刪除線
    ("## 為什麼不做語音輸入的理解功能\n", False),                  # 長句
    ("語音輸入的理解 這行不是標題\n", False),
    # L10：編號＋書名號、粗體標題、setext 標題都算；只是開頭相同的別的章節不算
    ("## 1. 〈語音輸入的理解〉\n", True),
    ("## **語音輸入的理解**\n", True),
    ("**語音輸入的理解**\n", True),
    ("語音輸入的理解\n===\n", True),
    ("語音輸入的理解\n---\n", True),
    ("## 語音輸入的理解（2026 更新）\n", True),
    ("## 語音輸入的理解錯誤紀錄\n", False),
    ("## 語音輸入文字正規化測試\n", False),
    ("- **語音輸入的理解**：見別處\n", False),                     # 清單裡的粗體不是標題
    ("前一段\n\n---\n語音輸入的理解\n", False),                    # 分隔線不是 setext
    ("```\n語音輸入的理解\n===\n```\n", False),                   # 程式碼區塊裡的 setext
    # N7：括號註記寫明已停用的章節不算涵蓋
    ("## 語音輸入的理解（已停用，改用別的）\n", False),
    ("## 語音輸入的理解 (deprecated)\n", False),
    ("## 語音輸入的理解（停用）\n", False),
    ("## 語音輸入的理解（廢止）\n", False),
    ("## 語音輸入文字正規化 (Removed)\n", False),
    ("## 語音輸入的理解 (obsolete)\n", False),
    ("## 語音輸入的理解（含工具名音譯）\n", True),                 # 一般註記照樣算
    # 最終複驗低 6：停用字只在註記開頭或整個註記就是停用語時才算
    ("## 語音輸入的理解（含移除口頭禪）\n", True),
    ("## 語音輸入的理解（不停用）\n", True),
    ("## 語音輸入的理解 (handles removed filler words)\n", True),
    ("## 語音輸入的理解（停用中）\n", False),
    ("## 語音輸入的理解（已移除）\n", False),
    ("## 語音輸入的理解 (Deprecated: use X)\n", False),
])
def test_covered_heading_only_real_headings(tmp_path, body, expected):
    f = tmp_path / "core-rules.md"
    f.write_text(body, encoding="utf-8")
    assert (installer.covered_heading(f) is not None) is expected


def shared_layer_home(tmp_path: Path) -> tuple[Path, Path]:
    """A machine with the shared assistant layer: all three entries link to a covered core-rules.md."""
    home = make_home(tmp_path)
    shared = tmp_path / "sync" / "core-rules.md"
    shared.parent.mkdir()
    shared.write_text("# 規則\n\n" + FULL_SECTION, encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(shared)
    (home / ".gemini" / "GEMINI.md").symlink_to(shared)
    (home / ".claude" / "CLAUDE.md").symlink_to(shared)
    return home, shared


CLAUDE_RULE = Path(".claude") / "rules" / "voice-input-normalization.md"


def test_apply_on_shared_layer_does_not_create_duplicate_claude_rules(tmp_path, capsys):
    # M3：共用層已涵蓋時，--apply 照樣建了 Claude 專用規則檔（等於載入兩份同義規則）。
    home, shared = shared_layer_home(tmp_path)
    code = installer.main(["--apply", "--home", str(home), "--backup-dir", str(tmp_path / "bk")])
    out = capsys.readouterr().out
    assert code == 0
    assert "[skipped] Claude Code" in out
    assert "--force-claude-rules" in out
    assert not (home / CLAUDE_RULE).exists()
    assert shared.read_text(encoding="utf-8") == "# 規則\n\n" + FULL_SECTION
    dry = by_agent(installer.run(home, apply=False, remove=False))["Claude Code"]
    assert dry.status == "skipped"
    assert "會建立重複" not in dry.verification


def test_force_claude_rules_installs_anyway(tmp_path, capsys):
    home, _ = shared_layer_home(tmp_path)
    code = installer.main(["--apply", "--force-claude-rules", "--home", str(home)])
    out = capsys.readouterr().out
    assert code == 0
    assert "[updated] Claude Code" in out
    assert (home / CLAUDE_RULE).read_text(encoding="utf-8").count(installer.BEGIN) == 1


def test_remove_still_cleans_duplicate_claude_rules_on_shared_layer(tmp_path, fake_trash):
    home, _ = shared_layer_home(tmp_path)
    installer.run(home, apply=True, remove=False, force_claude=True)
    assert (home / CLAUDE_RULE).exists()
    res = by_agent(installer.run(home, apply=True, remove=True))["Claude Code"]
    assert res.status == "updated"
    assert not (home / CLAUDE_RULE).exists()


def test_claude_still_installed_when_only_codex_entry_is_covered(tmp_path):
    # 只有 Codex 入口連到涵蓋的主檔、Claude 的 CLAUDE.md 沒載入它時，Claude 仍需要專用規則檔。
    home = make_home(tmp_path)
    shared = tmp_path / "sync" / "core-rules.md"
    shared.parent.mkdir()
    shared.write_text(FULL_SECTION, encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(shared)
    res = by_agent(installer.run(home, apply=True, remove=False))["Claude Code"]
    assert res.status == "updated"
    assert (home / CLAUDE_RULE).exists()


def test_dry_run_when_duplicate_already_installed_says_it_is_left_alone(tmp_path):
    # L9：已經裝過一份時，dry-run 還說「apply 會建立重複的一份」，實際 apply 什麼都不做。
    home, _ = shared_layer_home(tmp_path)
    installer.run(home, apply=True, remove=False, force_claude=True)
    rule = home / CLAUDE_RULE
    before = rule.read_text(encoding="utf-8")
    dry = by_agent(installer.run(home, apply=False, remove=False))["Claude Code"]
    assert "會建立重複" not in dry.verification
    assert "已有一份" in dry.verification
    assert "--remove --only claude --apply" in dry.verification   # N3：給只動 Claude 的具體指令
    done = by_agent(installer.run(home, apply=True, remove=False))["Claude Code"]
    assert done.status == "skipped"
    assert done.verification == dry.verification
    assert rule.read_text(encoding="utf-8") == before


def shared_layer_with_opencode(tmp_path: Path) -> Path:
    home, _ = shared_layer_home(tmp_path)
    (home / ".config" / "opencode").mkdir(parents=True)
    (home / ".config" / "opencode" / "opencode.json").write_text('{"model": "x"}\n', encoding="utf-8")
    code = installer.main(["--apply", "--force-claude-rules", "--home", str(home)])
    assert code == 0
    return home


OPENCODE_RULE = Path(".config") / "opencode" / "instructions" / "voice-input-normalization.md"
OPENCODE_ENTRY = "./instructions/voice-input-normalization.md"


def test_remove_only_claude_keeps_opencode(tmp_path, capsys, never_real_trash):
    # N3：提示叫人照〈Uninstall〉處理重複的專用規則檔，但 --remove --apply 會連 OpenCode 一起拿掉。
    home = shared_layer_with_opencode(tmp_path)
    cfg = home / ".config" / "opencode" / "opencode.json"
    capsys.readouterr()                      # 丟掉安裝那一輪的輸出
    code = installer.main(["--remove", "--only", "claude", "--apply", "--home", str(home)])
    out = capsys.readouterr().out
    assert code == 0
    assert "[updated] Claude Code" in out
    assert "OpenCode" not in out and "ChatGPT Codex" not in out
    assert not (home / CLAUDE_RULE).exists()
    assert (never_real_trash / "voice-input-normalization.md").exists()
    assert (home / OPENCODE_RULE).read_text(encoding="utf-8").count(installer.BEGIN) == 1
    assert OPENCODE_ENTRY in cfg.read_text(encoding="utf-8")


def test_only_can_repeat_and_limits_install_too(tmp_path, capsys):
    home = make_home(tmp_path)
    (home / ".config" / "opencode").mkdir(parents=True)
    code = installer.main(["--apply", "--only", "codex", "--only", "opencode", "--home", str(home)])
    out = capsys.readouterr().out
    assert code == 0
    assert "[updated] ChatGPT Codex" in out and "[updated] OpenCode" in out
    assert "Claude Code" not in out and "AntiGravity/Gemini" not in out
    assert not (home / CLAUDE_RULE).exists()
    assert not (home / ".gemini" / "GEMINI.md").exists()


def test_only_antigravity_alias_and_unknown_value(tmp_path, capsys):
    home = make_home(tmp_path)
    assert installer.main(["--dry-run", "--only", "antigravity", "--home", str(home)]) == 0
    assert "[dry-run] AntiGravity/Gemini" in capsys.readouterr().out
    with pytest.raises(SystemExit) as exc:
        installer.main(["--dry-run", "--only", "chatgpt", "--home", str(home)])
    assert exc.value.code == 2


def test_only_opencode_when_not_detected_says_so(tmp_path, capsys):
    home = make_home(tmp_path)
    code = installer.main(["--dry-run", "--only", "opencode", "--home", str(home)])
    out = capsys.readouterr().out
    assert code == 0
    assert "--only" in out and "opencode" in out


def test_remove_without_only_still_removes_every_agent(tmp_path, capsys):
    home = shared_layer_with_opencode(tmp_path)
    installer.main(["--remove", "--apply", "--home", str(home)])
    assert not (home / CLAUDE_RULE).exists()
    assert not (home / OPENCODE_RULE).exists()


def test_dry_run_without_shared_layer_has_no_duplicate_note(tmp_path):
    home = make_home(tmp_path)
    res = by_agent(installer.run(home, apply=False, remove=False))["Claude Code"]
    assert res.verification == "would create"


# ── 稽核比內文，不只比標題（2027-01-01） ────────────────────────────────

def shared_home(tmp_path, text):
    home = tmp_path / "home"
    (home / ".codex").mkdir(parents=True)
    shared = tmp_path / "sync" / "core-rules.md"
    shared.parent.mkdir(parents=True)
    shared.write_text(text, encoding="utf-8")
    (home / ".codex" / "AGENTS.md").symlink_to(shared)
    return home, shared


def test_block_itself_carries_every_required_point():
    assert installer.missing_points(installer.BLOCK) == []
    assert len(installer.REQUIRED_POINTS) == 10


def test_complete_section_is_covered(tmp_path):
    home, shared = shared_home(tmp_path, "# 規則\n\n" + FULL_SECTION + "\n## 下一節\n\n- 別的\n")
    assert installer.coverage(shared) == ("## 語音輸入的理解".lstrip("# "), [])
    res = by_agent(installer.run(home, apply=False, remove=False))["ChatGPT Codex"]
    assert res.status == "skipped"
    assert "已涵蓋" in res.verification
    assert "covered-partial" not in res.verification


@pytest.mark.parametrize("dropped, name", [
    ("不捏造沒說過的內容", "不捏造沒說過的內容"),
    ("音譯對照只是語境提示。", "音譯對照只是語境提示"),
    ("- 回覆用修正後的自然語意。\n", "回覆用修正後的語意"),
    ("長段口述先回述目標再動手", "長段口述先回述目標"),
    ("- 口述機密時提醒改用本機聽寫。\n", "機密口述提醒改用本機聽寫"),
])
def test_section_missing_one_point_names_it_and_is_not_covered(tmp_path, dropped, name):
    assert dropped in FULL_SECTION
    home, shared = shared_home(tmp_path, FULL_SECTION.replace(dropped, ""))
    title, missing = installer.coverage(shared)
    assert title == "語音輸入的理解"
    assert missing == [name]
    res = by_agent(installer.run(home, apply=False, remove=False))["ChatGPT Codex"]
    assert res.status == "skipped"
    assert f"covered-partial: missing {name}" in res.verification
    assert "已涵蓋，不需要再提案" not in res.verification
    assert "提案" in res.verification


def test_heading_only_section_lists_every_point(tmp_path, capsys):
    home, shared = shared_home(tmp_path, "## 語音輸入的理解\n\n- x\n")
    code = installer.main(["--dry-run", "--home", str(home)])
    out = capsys.readouterr().out
    assert code == 0                                  # skipped 不是失敗，結束碼照舊
    assert out.count("covered-partial: missing") == len(installer.REQUIRED_POINTS)
    assert shared.read_text(encoding="utf-8") == "## 語音輸入的理解\n\n- x\n"


def test_points_in_a_later_section_do_not_count(tmp_path):
    home, shared = shared_home(tmp_path, "## 語音輸入的理解\n\n- x\n\n## 別的章節\n\n" + FULL_BODY)
    assert len(installer.coverage(shared)[1]) == len(installer.REQUIRED_POINTS)


def test_partial_claude_md_is_reported_and_nothing_is_created(tmp_path):
    home = tmp_path / "home"
    (home / ".claude").mkdir(parents=True)
    (home / ".claude" / "CLAUDE.md").write_text(FULL_SECTION.replace("不捏造沒說過的內容", ""), encoding="utf-8")
    res = by_agent(installer.run(home, apply=True, remove=False, only=["claude"]))["Claude Code"]
    assert res.status == "skipped"
    assert "covered-partial: missing 不捏造沒說過的內容" in res.verification
    assert "--force-claude-rules" in res.verification
    assert not (home / CLAUDE_RULE).exists()


# ── 關鍵句對到核心句，不是單一個詞（審查 2027-01-01） ─────────────────────

@pytest.mark.parametrize("sentence, name, leftover", [
    ("不把猜測當事實執行；", "不把猜測當事實執行", "- 這一節的用詞不要寫成猜測語氣。\n"),
    ("不捏造沒說過的內容", "不捏造沒說過的內容", "- 曾經有人捏造過例子。\n"),
    ("改口時取修正後的意思；", "改口時取修正後的意思", "- 使用者常常改口。\n"),
    ("長段口述先回述目標再動手", "長段口述先回述目標", "- 短句不必回述。\n"),
    ("音譯對照只是語境提示。", "音譯對照只是語境提示", "- 語境提示這個詞見別處。\n"),
    ("- 口述機密時提醒改用本機聽寫。\n", "機密口述提醒改用本機聽寫", "- 本機聽寫工具是 MacWhisper。\n"),
])
def test_deleting_one_sentence_is_reported_even_when_its_word_appears_elsewhere(tmp_path, sentence, name, leftover):
    assert sentence in FULL_SECTION
    home, shared = shared_home(tmp_path, FULL_SECTION.replace(sentence, "") + leftover)
    assert installer.coverage(shared)[1] == [name]


def test_core_sentences_do_not_match_across_sentences():
    assert installer.missing_points("- 依上下文判斷。另外談原意。\n") != []
    assert "依上下文理解原意" in installer.missing_points("- 依上下文判斷。另外談原意。\n")
    assert "改口時取修正後的意思" in installer.missing_points("- 他會改口。回覆用修正後的語意。\n")


def test_covered_result_states_the_limit_of_the_audit(tmp_path):
    home, shared = shared_home(tmp_path, FULL_SECTION)
    res = by_agent(installer.run(home, apply=False, remove=False))["ChatGPT Codex"]
    assert "已涵蓋" in res.verification
    assert installer.AUDIT_LIMIT in res.verification
    # 做不到的：附帶說明被刪查不出來（照實寫在輸出與文件裡）
    assert installer.missing_points(FULL_BODY.replace("，不逐字死讀", "")) == []
AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_SCRIPTS_TEST_INSTALL_VOICE_INPUT_NORMALIZATION_PY_BF07CDF961

# voice-input-normalization/tests/test_mishear_terms.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-input-normalization/tests/test_mishear_terms.py")"
cat > "{{SYNC_ROOT}}/skills/voice-input-normalization/tests/test_mishear_terms.py" <<'AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_TESTS_TEST_MISHEAR_TERMS_PY_DA16914051'
"""聽錯詞表（mishear_terms.py）：list、check、apply、add、init；找不到表時安靜略過。全部用暫存資料夾裡的假表。"""
from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))

import mishear_terms as terms  # noqa: E402

TABLE = """# 聽錯詞表

| 欄 | 寫什麼 |
| :-- | :-- |
| 常被聽成 | 聽寫打出來的字 |
| 類別 | 四選一 |

| 常被聽成 | 正確寫法 | 類別 | 備註 |
| :-- | :-- | :-- | :-- |
| Call Desk | Codex | 工具 | |
| Cloud Code | Claude Code | 工具 | |
| Cloud | Claude | 工具 | |
| scheme | Skill | 工具 | 只提示：正常英文字 |
| github | GitHub | 工具 | |
| 翻例 | 範例 | 術語 | |
| 小明 | 王小明 | 人名 | |
| 阿貝 | Abe | 人名 | |
| 阿貝 | 阿北 | 人名 | |

結尾的說明文字。
"""


def run(*argv, env=None):
    out, err = io.StringIO(), io.StringIO()
    old = os.environ.get(terms.ENV)
    if env is None:
        os.environ.pop(terms.ENV, None)
    else:
        os.environ[terms.ENV] = env
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = terms.main([str(a) for a in argv])
            except SystemExit as exc:
                code = exc.code
    finally:
        if old is None:
            os.environ.pop(terms.ENV, None)
        else:
            os.environ[terms.ENV] = old
    return code, out.getvalue(), err.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        self.desk = tempfile.TemporaryDirectory()
        self.addCleanup(self.desk.cleanup)
        self.dir = Path(self.desk.name)
        self.table = self.dir / "聽錯詞表.md"
        self.table.write_text(TABLE, encoding="utf-8")

    def put(self, name, text):
        place = self.dir / name
        place.write_text(text, encoding="utf-8")
        return place


class ListTests(Base):
    def test_list_shows_every_group_and_marks_the_ones_not_applied(self):
        code, out, _ = run("list", "--table", self.table)
        self.assertEqual(code, 0)
        self.assertIn("Call Desk → Codex", out)
        self.assertIn("阿貝 → Abe／阿北", out)
        self.assertIn("多種可能", out)
        self.assertIn("只提示", out)

    def test_list_json(self):
        code, out, _ = run("list", "--json", "--table", self.table)
        told = json.loads(out)
        self.assertEqual((code, told["found"], len(told["entries"])), (0, True, 9))
        modes = {g["heard"]: g["mode"] for g in told["groups"]}
        self.assertEqual((modes["阿貝"], modes["scheme"], modes["Call Desk"]), ("ambiguous", "hint", "auto"))

    def test_an_odd_kind_is_only_a_warning(self):
        self.table.write_text(TABLE.replace("| 翻例 | 範例 | 術語 |", "| 翻例 | 範例 | 雜項 |"), encoding="utf-8")
        code, out, _ = run("list", "--table", self.table)
        self.assertEqual(code, 0)
        self.assertIn("[WARN]", out)


class MissingTableTests(Base):
    def test_no_table_is_one_line_and_exit_zero(self):
        source = self.put("a.txt", "打開 Call Desk\n")
        gone = self.dir / "nowhere" / "聽錯詞表.md"
        for argv in (("list",), ("check", source)):
            code, out, err = run(*argv, env=str(gone))
            self.assertEqual((code, err), (0, ""))
            self.assertEqual(len(out.strip().splitlines()), 1)
            self.assertIn("找不到聽錯詞表", out)

    def test_apply_without_a_table_writes_an_unchanged_copy(self):
        source = self.put("a.txt", "打開 Call Desk\n")
        target = self.dir / "b.txt"
        code, out, _ = run("apply", source, "--out", target, env="off")
        self.assertEqual(code, 0)
        self.assertEqual(target.read_text(encoding="utf-8"), "打開 Call Desk\n")
        self.assertIn("沒改過的複本", out)

    def test_check_json_without_a_table(self):
        source = self.put("a.txt", "x\n")
        code, out, _ = run("check", source, "--json", env="off")
        self.assertEqual((code, json.loads(out)["found"]), (0, False))

    def test_a_named_table_that_is_missing_is_an_error(self):
        code, _, err = run("list", "--table", self.dir / "no.md")
        self.assertEqual(code, 2)
        self.assertIn("[ERR]", err)

    def test_add_needs_a_table(self):
        code, _, err = run("add", "--heard", "甲乙", "--correct", "丙丁", "--kind", "術語", env="off")
        self.assertEqual(code, 2)
        self.assertIn("沒有表可以加", err)


class CheckTests(Base):
    def test_check_lists_hits_and_changes_nothing(self):
        source = self.put("a.txt", "先開 call desk，再看這個「翻例」。\n這個 scheme 很好。\n阿貝來了。\n")
        before = source.read_bytes()
        code, out, _ = run("check", source, "--table", self.table)
        self.assertEqual(code, 0)
        self.assertEqual(source.read_bytes(), before)
        self.assertIn("命中 4 處", out)
        self.assertIn("2 處可以直接套用", out)
        self.assertIn("「call desk」→ Codex", out)
        self.assertIn("「scheme」→ Skill（只提示", out)
        self.assertIn("「阿貝」→ Abe／阿北（多種可能", out)

    def test_whole_words_only(self):
        source = self.put("a.txt", "Cloudflare 和 iCloud 不是，Cloud 才是。schemes 也不是。\n")
        code, out, _ = run("check", source, "--json", "--table", self.table)
        hits = json.loads(out)["hits"]
        self.assertEqual([(h["text"], h["suggest"]) for h in hits], [("Cloud", ["Claude"])])

    def test_longer_term_wins_and_is_not_hit_twice(self):
        source = self.put("a.txt", "用 Cloud  Code 寫\n")
        hits = json.loads(run("check", source, "--json", "--table", self.table)[1])["hits"]
        self.assertEqual([(h["heard"], h["text"]) for h in hits], [("Cloud Code", "Cloud  Code")])

    def test_already_correct_is_not_a_hit(self):
        source = self.put("a.txt", "GitHub 上的王小明寫了 Claude Code 的範例\n")
        hits = json.loads(run("check", source, "--json", "--table", self.table)[1])["hits"]
        self.assertEqual(hits, [])

    def test_case_variants_of_the_right_spelling_are_hits(self):
        source = self.put("a.txt", "Github 和 GITHUB\n")
        hits = json.loads(run("check", source, "--json", "--table", self.table)[1])["hits"]
        self.assertEqual([h["text"] for h in hits], ["Github", "GITHUB"])

    def test_missing_file_is_exit_two(self):
        code, _, err = run("check", self.dir / "none.txt", "--table", self.table)
        self.assertEqual(code, 2)
        self.assertIn("找不到", err)

    def test_not_utf8_is_exit_two(self):
        bad = self.dir / "bad.txt"
        bad.write_bytes(b"\xff\xfe\x00bad")
        self.assertEqual(run("check", bad, "--table", self.table)[0], 2)


class ApplyTests(Base):
    def test_apply_writes_a_new_file_and_keeps_the_source(self):
        source = self.put("a.txt", "先開 call desk，再看「翻例」。\r\nscheme 和阿貝不動。\r\n")
        before = source.read_bytes()
        target = self.dir / "out.txt"
        code, out, _ = run("apply", source, "--out", target, "--table", self.table)
        self.assertEqual(code, 0)
        self.assertEqual(source.read_bytes(), before)
        self.assertEqual(target.read_bytes().decode("utf-8"), "先開 Codex，再看「範例」。\r\nscheme 和阿貝不動。\r\n")
        self.assertIn("換了 2 處", out)
        self.assertIn("2 處只列出", out)

    def test_apply_refuses_to_write_over_the_source_or_an_existing_file(self):
        source = self.put("a.txt", "call desk\n")
        other = self.put("b.txt", "別人的檔\n")
        self.assertEqual(run("apply", source, "--out", source, "--table", self.table)[0], 2)
        self.assertEqual(run("apply", source, "--out", other, "--table", self.table)[0], 2)
        self.assertEqual(other.read_text(encoding="utf-8"), "別人的檔\n")
        self.assertEqual(run("apply", source, "--out", other, "--force", "--table", self.table)[0], 0)
        self.assertEqual(other.read_text(encoding="utf-8"), "Codex\n")

    def test_srt_only_text_lines_change(self):
        srt = ("1\n00:00:01,000 --> 00:00:02,000\n打開 Call Desk\n\n"
               "2\n00:00:03,000 --> 00:00:04,000\n這是「翻例」\n第二行 github\n\n"
               "翻例\n00:00:05,000 --> 00:00:06,000\n「小明」說好\n")
        source = self.put("a.srt", srt)
        target = self.dir / "b.srt"
        self.assertEqual(run("apply", source, "--out", target, "--table", self.table)[0], 0)
        self.assertEqual(target.read_text(encoding="utf-8"),
                         "1\n00:00:01,000 --> 00:00:02,000\n打開 Codex\n\n"
                         "2\n00:00:03,000 --> 00:00:04,000\n這是「範例」\n第二行 GitHub\n\n"
                         "翻例\n00:00:05,000 --> 00:00:06,000\n「王小明」說好\n")
        hits = json.loads(run("check", source, "--json", "--table", self.table)[1])["hits"]
        self.assertEqual([h["cue"] for h in hits], [1, 2, 2, 3])

    def test_vtt_header_notes_and_cue_names_stay(self):
        vtt = ("WEBVTT - 翻例\n\nNOTE 翻例\n翻例還是備註\n\n翻例\n00:01.000 --> 00:02.000\n這是「翻例」\n")
        source = self.put("a.vtt", vtt)
        target = self.dir / "b.vtt"
        self.assertEqual(run("apply", source, "--out", target, "--table", self.table)[0], 0)
        self.assertEqual(target.read_text(encoding="utf-8"),
                         "WEBVTT - 翻例\n\nNOTE 翻例\n翻例還是備註\n\n翻例\n00:01.000 --> 00:02.000\n這是「範例」\n")

    def test_markdown_front_matter_code_and_inline_code_stay(self):
        text = ("---\ntitle: 翻例\n---\n\n這是「翻例」，指令是 `call desk`。\n\n```\ncall desk 翻例\n```\n\n**[00:12]** 打開 call desk\n")
        source = self.put("a.md", text)
        target = self.dir / "b.md"
        self.assertEqual(run("apply", source, "--out", target, "--table", self.table)[0], 0)
        self.assertEqual(target.read_text(encoding="utf-8"),
                         "---\ntitle: 翻例\n---\n\n這是「範例」，指令是 `call desk`。\n\n```\ncall desk 翻例\n```\n\n**[00:12]** 打開 Codex\n")

    def test_bom_and_missing_final_newline_are_kept(self):
        source = self.dir / "a.txt"
        source.write_bytes("\ufeff翻例 一\n翻例 二".encode("utf-8"))
        target = self.dir / "b.txt"
        self.assertEqual(run("apply", source, "--out", target, "--table", self.table)[0], 0)
        self.assertEqual(target.read_bytes(), "\ufeff範例 一\n範例 二".encode("utf-8"))


class AddTests(Base):
    def test_add_appends_exactly_one_row_after_the_last_row(self):
        before = self.table.read_text(encoding="utf-8").splitlines()
        code, out, _ = run("add", "--heard", "Notebook LM", "--correct", "NotebookLM", "--kind", "工具",
                           "--note", "測試", "--table", self.table)
        self.assertEqual(code, 0)
        after = self.table.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(after), len(before) + 1)
        at = after.index("| Notebook LM | NotebookLM | 工具 | 測試 |")
        self.assertEqual(after[at - 1], "| 阿貝 | 阿北 | 人名 | |")
        self.assertEqual(after[:at] + after[at + 1:], before)
        self.assertIn("加了一筆", out)

    def test_add_reads_the_file_again_right_before_writing(self):
        # 另一個 Agent 在這之前加了一行：那一行要還在
        self.table.write_text(TABLE + "別人剛加的一行\n", encoding="utf-8")
        run("add", "--heard", "甲乙", "--correct", "丙丁", "--kind", "術語", "--table", self.table)
        text = self.table.read_text(encoding="utf-8")
        self.assertIn("別人剛加的一行", text)
        self.assertIn("| 甲乙 | 丙丁 | 術語 |", text)

    def test_same_row_is_not_added_twice(self):
        before = self.table.read_bytes()
        code, out, _ = run("add", "--heard", "call desk", "--correct", "Codex", "--kind", "工具", "--table", self.table)
        self.assertEqual(code, 0)
        self.assertEqual(self.table.read_bytes(), before)
        self.assertIn("已經有", out)

    def test_second_spelling_warns_that_it_is_now_listed_only(self):
        code, out, _ = run("add", "--heard", "翻例", "--correct", "凡例", "--kind", "術語", "--table", self.table)
        self.assertEqual(code, 0)
        self.assertIn("只列出", out)

    def test_bad_input_is_refused_and_nothing_is_written(self):
        before = self.table.read_bytes()
        for argv in (("--heard", "a|b", "--correct", "c", "--kind", "工具"),
                     ("--heard", " ", "--correct", "c", "--kind", "工具"),
                     ("--heard", "same", "--correct", "same", "--kind", "工具"),
                     ("--heard", "甲", "--correct", "乙", "--kind", "其他")):
            self.assertEqual(run("add", *argv, "--table", self.table)[0], 2, argv)
        self.assertEqual(self.table.read_bytes(), before)

    def test_add_to_a_table_with_no_rows_yet(self):
        self.table.write_text("# 表\n\n| 常被聽成 | 正確寫法 | 類別 | 備註 |\n| :-- | :-- | :-- | :-- |\n\n後面的字\n", encoding="utf-8")
        self.assertEqual(run("add", "--heard", "甲乙", "--correct", "丙丁", "--kind", "術語", "--table", self.table)[0], 0)
        self.assertEqual(self.table.read_text(encoding="utf-8"),
                         "# 表\n\n| 常被聽成 | 正確寫法 | 類別 | 備註 |\n| :-- | :-- | :-- | :-- |\n| 甲乙 | 丙丁 | 術語 |  |\n\n後面的字\n")


class ReviewFixTests(Base):
    """審查（2027-01-01）指出的誤換與同時新增掉行。"""

    def table_with(self, rows):
        self.table.write_text("| 常被聽成 | 正確寫法 | 類別 | 備註 |\n| :-- | :-- | :-- | :-- |\n" + rows, encoding="utf-8")

    def applied(self, name, text):
        source, target = self.put(name, text), self.dir / ("out-" + name)
        self.assertEqual(run("apply", source, "--out", target, "--table", self.table)[0], 0)
        return target.read_text(encoding="utf-8")

    def test_right_spelling_in_another_case_is_replaced_whole_not_doubled(self):
        self.table_with("| claude | Claude Code | 工具 | |\n| Cloud Code | Claude Code | 工具 | |\n| code | 程式碼 | 術語 | |\n")
        self.assertEqual(self.applied("a.txt", "用 claude code 寫，再用 Claude Code 跑，還有 CLAUDE  CODE\n"),
                         "用 Claude Code 寫，再用 Claude Code 跑，還有 Claude Code\n")
        self.assertEqual(self.applied("b.txt", "問 claude 一下\n"), "問 Claude Code 一下\n")

    def test_replaced_text_is_not_matched_again_by_another_rule(self):
        self.table_with("| 甲乙 | 乙丙 | 術語 | |\n| 乙丙 | 丙丁 | 術語 | |\n")
        self.assertEqual(self.applied("a.txt", "甲乙\n"), "乙丙\n")

    def test_file_names_urls_link_targets_and_code_are_left_alone(self):
        text = ("打開 call-desk/github.md 和 Github.png\n"
                "網址 https://github.com/call desk 與 www.github.io\n"
                "見 [github 說明](docs/github/call%20desk.md) 與 [文件](<github>)\n"
                "指令 `github login`，一般的 github 要換\n"
                "```\ngithub clone\n```\n")
        for name in ("a.md", "a.txt"):
            out = self.applied(name, text).splitlines()
            self.assertEqual(out[0], "打開 call-desk/github.md 和 Github.png", name)
            self.assertEqual(out[1], "網址 https://github.com/call desk 與 www.github.io", name)
            self.assertEqual(out[2], "見 [GitHub 說明](docs/github/call%20desk.md) 與 [文件](<github>)", name)
            self.assertEqual(out[3], "指令 `github login`，一般的 GitHub 要換", name)
            self.assertEqual(out[5], "github clone", name)

    def test_time_lines_without_milliseconds_are_not_touched(self):
        self.table_with("| 00 | 零零 | 術語 | |\n| 翻例 | 範例 | 術語 | |\n")
        srt = "1\n00:00:01 --> 00:00:03\n翻例 00\n\n2\n00:00:04,5 --> 00:00:06\n翻例\n"
        self.assertEqual(self.applied("a.srt", srt), "1\n00:00:01 --> 00:00:03\n範例 零零\n\n2\n00:00:04,5 --> 00:00:06\n範例\n")
        vtt = "WEBVTT\n\n00:01 --> 00:03\n翻例 00\n"
        self.assertEqual(self.applied("a.vtt", vtt), "WEBVTT\n\n00:01 --> 00:03\n範例 零零\n")

    def test_eight_processes_adding_at_once_lose_nothing(self):
        import subprocess
        script = SKILL / "scripts" / "mishear_terms.py"
        for round_number in range(5):
            self.table.write_text(TABLE, encoding="utf-8")
            before = len(terms.load_entries(self.table))
            procs = [subprocess.Popen([sys.executable, str(script), "add", "--heard", f"詞{round_number}號{k}", "--correct", f"正確{k}",
                                       "--kind", "術語", "--table", str(self.table)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                     for k in range(8)]
            results = [(p.communicate(), p.returncode) for p in procs]
            self.assertEqual([code for _, code in results], [0] * 8, results)
            rows = terms.load_entries(self.table)
            self.assertEqual(len(rows), before + 8, f"第 {round_number + 1} 輪掉了行")
            self.assertEqual({row["heard"] for row in rows[before:]}, {f"詞{round_number}號{k}" for k in range(8)})
            self.assertTrue(self.table.read_text(encoding="utf-8").endswith("結尾的說明文字。\n"))

    def test_lock_that_cannot_be_taken_is_a_non_zero_exit(self):
        old = terms.LOCK_TRIES, terms.LOCK_WAIT
        terms.LOCK_TRIES, terms.LOCK_WAIT = 2, 0.01
        before = self.table.read_bytes()
        try:
            with terms.table_lock(self.table.resolve()):
                import subprocess
                done = subprocess.run([sys.executable, "-c",
                                       "import sys; sys.path.insert(0, sys.argv[1]); import mishear_terms as m; m.LOCK_TRIES, m.LOCK_WAIT = 2, 0.01; "
                                       "sys.exit(m.main(['add', '--heard', '甲乙', '--correct', '丙丁', '--kind', '術語', '--table', sys.argv[2]]))",
                                       str(SKILL / "scripts"), str(self.table)], capture_output=True, text=True)
        finally:
            terms.LOCK_TRIES, terms.LOCK_WAIT = old
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("拿不到鎖", done.stderr)
        self.assertNotIn("[OK]", done.stdout)
        self.assertEqual(self.table.read_bytes(), before)

    def test_row_lost_after_writing_is_reported_not_ok(self):
        real = terms.write_new
        terms.write_new = lambda path, data: real(path, TABLE.encode("utf-8"))       # 寫進去的東西被別人蓋掉
        try:
            code, out, err = run("add", "--heard", "甲乙", "--correct", "丙丁", "--kind", "術語", "--table", self.table)
        finally:
            terms.write_new = real
        self.assertEqual(code, 1)
        self.assertNotIn("[OK]", out)
        self.assertIn("自己加的那一行不在", err)


class RecheckFixes(ReviewFixTests):
    """獨立複驗（2027-01-01）：識別字中間的片段被換掉、兩種圍欄互相收尾、縮排程式碼與 .txt 裡的字幕時間行被改。"""

    test_right_spelling_in_another_case_is_replaced_whole_not_doubled = None   # 上一類的測試不在這裡重跑
    test_replaced_text_is_not_matched_again_by_another_rule = None
    test_file_names_urls_link_targets_and_code_are_left_alone = None
    test_time_lines_without_milliseconds_are_not_touched = None
    test_eight_processes_adding_at_once_lose_nothing = None
    test_lock_that_cannot_be_taken_is_a_non_zero_exit = None
    test_row_lost_after_writing_is_reported_not_ok = None

    def setUp(self):
        super().setUp()
        self.table_with("| art | ART | 術語 | |\n| Cloud Code | Claude Code | 工具 | |\n| Claude | Claude Code | 工具 | |\n"
                        "| 00 | 零零 | 術語 | |\n| 1 | 一 | 術語 | |\n")

    def test_a_piece_of_an_identifier_or_file_name_is_not_a_word(self):
        kept = "my_art_file art_file file_art art-file.md foo.art art.py x-art-y _art art_ state-of-the-art v1.art smart artist"
        self.assertEqual(self.applied("a.txt", kept + "\n"), kept + "\n")
        self.assertEqual(self.applied("a.md", kept + "\n"), kept + "\n")
        self.assertEqual(self.applied("a.srt", "1\n00:00:01,000 --> 00:00:02,000\nstart art my_art_file Art\n"),
                         "1\n00:00:01,000 --> 00:00:02,000\nstart ART my_art_file ART\n")

    def test_the_word_on_its_own_is_still_replaced(self):
        self.assertEqual(self.applied("a.txt", "這個 art 很好，art。Art! (art) art, 「art」 art-\n"),
                         "這個 ART 很好，ART。ART! (ART) ART, 「ART」 ART-\n")
        self.assertEqual(self.applied("b.txt", "句尾是 art.\n用 cloud code 與 claude code\n版本 1.5 與第 1 版\n"),
                         "句尾是 ART.\n用 Claude Code 與 Claude Code\n版本 1.5 與第 一 版\n")

    def test_backtick_and_tilde_fences_do_not_close_each_other(self):
        text = "art 一\n~~~\n```\nart 二\n~~~\nart 三\n```\n~~~\nart 四\n```\nart 五\n"
        for name in ("a.md", "a.txt"):
            self.assertEqual(self.applied(name, text),
                             "ART 一\n~~~\n```\nart 二\n~~~\nART 三\n```\n~~~\nart 四\n```\nART 五\n", name)

    def test_a_longer_fence_is_not_closed_by_a_shorter_one_or_by_one_with_words_after_it(self):
        text = "````\nart 一\n```\nart 二\n````\nart 三\n```\nart 四\n```python\nart 五\n```\nart 六\n"
        self.assertEqual(self.applied("a.md", text),
                         "````\nart 一\n```\nart 二\n````\nART 三\n```\nart 四\n```python\nart 五\n```\nART 六\n")

    def test_indented_code_in_markdown_is_left_alone_but_list_continuations_are_read(self):
        text = ("art 段落\n\n    art in indented code\n\tart after a tab\n\n"
                "- art 項目\n    - art 子項\n\n    art 清單底下的續行\n\nart 結尾\n")
        self.assertEqual(self.applied("a.md", text),
                         "ART 段落\n\n    art in indented code\n\tart after a tab\n\n"
                         "- ART 項目\n    - ART 子項\n\n    ART 清單底下的續行\n\nART 結尾\n")

    def test_subtitle_time_lines_in_a_text_file_are_not_touched(self):
        srt = "1\n00:00:01,000 --> 00:00:02,000\nart 1\n\n2\n00:01:03 --> 00:01:05\nart\n"
        want = "1\n00:00:01,000 --> 00:00:02,000\nART 一\n\n2\n00:01:03 --> 00:01:05\nART\n"
        for name in ("a.txt", "a.md", "a.srt"):
            self.assertEqual(self.applied(name, srt), want, name)


class FieldTestFixes(Base):
    """真實素材實測（2027-01-01）：輸出不可蓋掉詞表、短詞與反向條目。"""

    def test_apply_never_writes_over_the_table_even_with_force(self):
        source = self.put("a.txt", "打開 call desk\n")
        before = self.table.read_bytes()
        for extra in ((), ("--force",)):
            code, out, err = run("apply", source, "--out", self.table, "--table", self.table, *extra)
            self.assertEqual(code, 2, extra)
            self.assertIn("詞表自己", err)
            self.assertEqual(self.table.read_bytes(), before)
        code, _, err = run("apply", source, "--out", self.table, *("--force",), env=str(self.table))      # 表是用環境變數找到的
        self.assertEqual(code, 2)
        self.assertEqual(self.table.read_bytes(), before)
        link = self.dir / "link.md"
        link.symlink_to(self.table)
        self.assertEqual(run("apply", source, "--out", link, "--force", "--table", self.table)[0], 2)
        self.assertEqual(self.table.read_bytes(), before)

    def test_apply_never_writes_over_the_source_even_with_force(self):
        source = self.put("a.txt", "打開 call desk\n")
        code, _, err = run("apply", source, "--out", source, "--force", "--table", self.table)
        self.assertEqual(code, 2)
        self.assertEqual(source.read_text(encoding="utf-8"), "打開 call desk\n")

    def test_single_character_needs_hint_only_and_two_characters_warn(self):
        before = self.table.read_bytes()
        code, _, err = run("add", "--heard", "蚊", "--correct", "文", "--kind", "術語", "--table", self.table)
        self.assertEqual(code, 2)
        self.assertIn("只有一個字", err)
        self.assertEqual(self.table.read_bytes(), before)
        code, out, _ = run("add", "--heard", "蚊", "--correct", "文", "--kind", "術語", "--note", "只提示：看前後文", "--table", self.table)
        self.assertEqual(code, 0)
        code, out, _ = run("add", "--heard", "樂帶", "--correct", "熱帶", "--kind", "術語", "--table", self.table)
        self.assertEqual(code, 0)
        self.assertIn("很短", out)
        code, out, _ = run("add", "--heard", "風數半徑", "--correct", "風速半徑", "--kind", "術語", "--table", self.table)
        self.assertNotIn("很短", out)
        code, out, _ = run("add", "--heard", "AI", "--correct", "A.I.", "--kind", "術語", "--table", self.table)
        self.assertNotIn("很短", out)

    def test_reverse_entry_is_refused_and_the_first_one_keeps_working(self):
        before = self.table.read_bytes()
        for heard, correct in (("GitHub", "Git Hub"), ("Codex", "Call Desk"), ("範例", "翻例")):
            code, _, err = run("add", "--heard", heard, "--correct", correct, "--kind", "工具", "--table", self.table)
            self.assertEqual(code, 2, heard)
            self.assertIn("方向相反", err)
        self.assertEqual(self.table.read_bytes(), before)
        modes = {g["heard"]: g["mode"] for g in terms.grouped(terms.load_entries(self.table))}
        self.assertEqual(modes["github"], "auto")

    def test_the_real_table_example_that_misfired_is_hint_only_now(self):
        real = SKILL.parents[1] / "knowledge" / "聽錯詞表.md"
        if not real.is_file():
            self.skipTest("這台沒有個人聽錯詞表")
        source = self.put("a.txt", "這個判決被推翻例外情況不多，下面是翻例\n")
        target = self.dir / "b.txt"
        self.assertEqual(run("apply", source, "--out", target, "--table", real)[0], 0)
        self.assertIn("推翻例外", target.read_text(encoding="utf-8"))


class InitAndTemplateTests(Base):
    def test_init_copies_the_template_once(self):
        place = self.dir / "new" / "聽錯詞表.md"
        self.assertEqual(run("init", "--table", place)[0], 0)
        self.assertTrue(terms.load_entries(place))
        place.write_text("我改過了\n", encoding="utf-8")
        self.assertEqual(run("init", "--table", place)[0], 0)
        self.assertEqual(place.read_text(encoding="utf-8"), "我改過了\n")

    def test_template_has_no_personal_path(self):
        text = terms.TEMPLATE.read_text(encoding="utf-8")
        for word in ("/Users/", "GoogleDrive", "@gmail"):
            self.assertNotIn(word, text)
        self.assertIn("{{SYNC_ROOT}}/knowledge/聽錯詞表.md", text)

    def test_skill_points_at_the_table_with_a_placeholder(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("{{SYNC_ROOT}}/knowledge/聽錯詞表.md", text)
        self.assertIn("mishear_terms.py", text)


class ConfidentialDictationTests(unittest.TestCase):
    """機密口述改用本機聽寫：技能、安裝區塊、參考檔三處都要有，而且安裝區塊和參考檔的那一份相同。"""

    def test_rule_is_in_the_skill_the_block_and_the_reference(self):
        import install_voice_input_normalization as installer
        reference = (SKILL / "references" / "normalization-rules.md").read_text(encoding="utf-8")
        for text in ((SKILL / "SKILL.md").read_text(encoding="utf-8"), installer.BLOCK, reference):
            self.assertIn("本機聽寫", text)
            self.assertIn("MacWhisper", text)
            self.assertIn("提醒", text)
        self.assertIn(installer.BLOCK.strip(), reference)


class ShortChineseEntryInsideARun(Base):
    """2027-01-01 晚修：兩個中文字的詞前後連著中文字時只列出（修之前「推翻例外」被換成「推範例外」）。"""

    def test_inside_a_run_of_chinese_it_is_listed_not_replaced(self):
        source = self.put("a.txt", "這個規定被推翻例外情況很多。我舉一個翻例給你看。\n")
        target = self.dir / "b.txt"
        code, out, _ = run("apply", source, "--out", target, "--table", self.table)
        self.assertEqual(code, 0)
        self.assertEqual(target.read_text(encoding="utf-8"), "這個規定被推翻例外情況很多。我舉一個翻例給你看。\n")
        self.assertIn("換了 0 處", out)
        self.assertIn("2 處只列出", out)
        self.assertIn("分不出詞界", out)
        hits = json.loads(run("check", source, "--json", "--table", self.table)[1])["hits"]
        self.assertEqual([h["mode"] for h in hits], ["hint", "hint"])

    def test_standing_alone_or_written_longer_it_is_still_replaced(self):
        for text, want in (("翻例\n", "範例\n"), ("請看「翻例」，謝謝。\n", "請看「範例」，謝謝。\n"), ("翻例 A 和 翻例 B\n", "範例 A 和 範例 B\n")):
            source = self.put("a.txt", text)
            target = self.dir / ("b%d.txt" % len(text))
            self.assertEqual(run("apply", source, "--out", target, "--table", self.table)[0], 0)
            self.assertEqual(target.read_text(encoding="utf-8"), want)
        self.table.write_text(TABLE.replace("| 翻例 | 範例 | 術語 | |", "| 翻例 | 範例 | 術語 | |\n| 一個翻例 | 一個範例 | 術語 | |"), encoding="utf-8")
        source = self.put("c.txt", "這個規定被推翻例外情況很多。我舉一個翻例給你看。\n")
        target = self.dir / "d.txt"
        self.assertEqual(run("apply", source, "--out", target, "--table", self.table)[0], 0)
        self.assertEqual(target.read_text(encoding="utf-8"), "這個規定被推翻例外情況很多。我舉一個範例給你看。\n")

    def test_three_characters_and_english_are_not_affected(self):
        self.table.write_text(TABLE.replace("| 翻例 | 範例 | 術語 | |", "| 風數半 | 風速半 | 術語 | |"), encoding="utf-8")
        source = self.put("a.txt", "今天的風數半徑很大，先開call desk吧\n")
        target = self.dir / "b.txt"
        self.assertEqual(run("apply", source, "--out", target, "--table", self.table)[0], 0)
        self.assertEqual(target.read_text(encoding="utf-8"), "今天的風速半徑很大，先開Codex吧\n")


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VOICE_INPUT_NORMALIZATION_TESTS_TEST_MISHEAR_TERMS_PY_DA16914051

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
  printf '%s\n' "voice-input-normalization：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "voice-input-normalization：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "voice-input-normalization：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "voice-input-normalization：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/voice-input-normalization/SKILL.md" && echo "voice-input-normalization installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->

## 安全邊界

- 不打包任何個人 API key、token、cookie、OAuth secret、session、Claude/OpenCode/Gemini 實際設定檔或 Codex local state。
- `voice-input-normalization` 的 script 預設可 dry-run；只有 `--apply` 才寫檔。
- 若目標設定檔由 chezmoi、dotfiles repo 或企業設定管理控制，先更新同步來源或模板，不要只改生成結果。
