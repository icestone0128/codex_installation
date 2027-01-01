# 32-VoxCPM2-Voice-Cloner-Skill-安裝

> 來源：`mathruffian-dot/voxcpm2-voice-cloner`，稽核 commit `3d151de3ce5e51762af4f28756ac47e00a867257`。本版已轉為 Codex、Claude、AntiGravity 共用，並支援 macOS Apple Silicon、CUDA 與 CPU 的全域 Skill。

> 路線定位：用已同意的克隆聲音朗讀一律經 [[37-Voice-Reply-Skill-安裝]] 的 `voice-reply --breeze-profile <name>`，克隆順序是 Ming → BreezyVoice → Breeze Blue 雲端克隆 → 本 Skill 的本機 VoxCPM2 → 停止；機密或只能離線的文字加 `--engine say`，跳過雲端克隆。只在本機的 profile（有 `gender` 與 `local_clone_consent: true`、沒有 `voice_id`，用 `mark-local` 寫入）永遠不走雲端。本機 VoxCPM2 只在 `engines.json` 開啟 `voxcpm2` 的電腦才會用。直接使用本 Skill 的情境是：安裝或檢查 runtime、建立／錄製本機 profile；`design` 只用來做短劇角色的參考聲音。

## 用途

這個 Skill 讓 Codex 以自然語言協助：

- 建立本機 VoxCPM2 Python 3.12 隔離環境。
- 錄製或匯入已授權的聲音參考檔與精確逐字稿。
- 使用已授權聲音生成語音。
- 使用文字描述設計不對應真實人物的合成聲音。
- 用 JSON 腳本生成多角色對話。
- 在 Apple Silicon 使用官方 `auto`／MPS 路徑。

## 安全與隱私

- 只允許克隆使用者自己的聲音，或已取得說話者明確授權的聲音。
- 禁止冒充、詐騙、偽造背書、散布不實資訊或繞過同意檢查。
- 對外分享且可能造成誤認時，明確標示為 AI 生成音訊。
- 聲音參考檔視為類生物辨識個資，不寫入 Git、LazyPack、Obsidian 或同步型 Skill 目錄；若是使用者自己的 reusable profile，放在私有全域助手資料層。
- runtime、`.venv`、VoxCPM2 模型權重與預設 output 一律放在本機 `{{CODEX_HOME}}/voxcpm2-voice-cloner` 實體資料夾；不要 symlink 到 `{{SYNC_ROOT}}/runtimes/voxcpm2-voice-cloner` 或其他 Google Drive 同步資料夾。
- `uv` 是通用套件快取，維持使用預設 `~/.cache/uv`；不要搬進 `python-tools` 或單一 skill runtime。

## 與來源版本的差異

- Windows BAT／PowerShell 安裝改為 `uv`＋Python 3.12 隔離環境。
- 新增 Apple Silicon MPS；不在 macOS 套用來源 repo 的 Intel XPU patch。
- 移除硬編碼人物名稱、XPU 裝置與 repo 內的 `voices/`、`output/` 寫入。
- 新增 Codex `SKILL.md`、`agents/openai.yaml`、trigger、validator 與 LazyPack／Obsidian 同步。
- 新增 `--consent` 強制授權旗標與只綁定 loopback 的 Gradio 錄音介面。
- 新增固定秒數 CLI 錄音 fallback；in-app Browser 無法取得麥克風時，仍可透過固定外部入口錄製授權 profile。
- 對話改用 JSON 輸入，不需要直接編輯 Python 原始碼。

## 系統需求

- macOS Apple Silicon、支援 CUDA 的主機，或 CPU。
- `uv`。
- 約數 GB 的 runtime 與模型空間。
- 模型第一次生成時才下載，安裝 Skill 與 runtime 時不下載模型權重。

官方目前要求 Python 3.10–3.12；本 Skill 固定建立 Python 3.12 環境。官方 VoxCPM2 支援 `auto`、`cpu`、`mps`、`cuda` 等裝置選項。

## 安裝後的固定路徑

```text
{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/
{{CODEX_HOME}}/voxcpm2-voice-cloner/.venv/
{{CODEX_HOME}}/voxcpm2-voice-cloner/model-cache/
{{SYNC_ROOT}}/knowledge/voice-profiles/<名字>/
{{CODEX_HOME}}/voxcpm2-voice-cloner/output/
```

只有第一個路徑是可攜 Skill package；runtime、模型快取與預設生成輸出放在本機 `{{CODEX_HOME}}/voxcpm2-voice-cloner`，reusable voice profile 放全域助手資產。

## 沙盒設定

在 `{{CODEX_CONFIG}}` 的 `[sandbox_workspace_write]` 中只加入窄路徑：

```toml
writable_roots = [
  "{{CODEX_HOME}}/voxcpm2-voice-cloner",
]
```

實際使用時合併進既有 `writable_roots`，不要覆蓋其他項目，也不要直接開放整個 `{{CODEX_HOME}}`。

在 `{{CODEX_HOME}}/rules/default.rules` 加入固定入口：

```text
prefix_rule(pattern=["bash", "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/setup_runtime.sh"], decision="allow")
prefix_rule(pattern=["{{CODEX_HOME}}/voxcpm2-voice-cloner/.venv/bin/python", "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/voice_cloner.py"], decision="allow")
prefix_rule(pattern=["{{CODEX_HOME}}/voxcpm2-voice-cloner/.venv/bin/python", "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/record_ui.py"], decision="allow")
prefix_rule(pattern=["{{CODEX_HOME}}/voxcpm2-voice-cloner/.venv/bin/python", "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/record_cli.py"], decision="allow")
```

Apple Silicon 的 Metal 裝置可能在一般 workspace sandbox 內被隱藏，造成 `mps=False`。後續 `doctor` 與生成動作應走上述固定外部入口；不要改成允許任意 Python。

## 安裝 runtime

本套設定不使用跨電腦共享 runtime；先確認本機 runtime 是實體資料夾：

```bash
mkdir -p "{{CODEX_HOME}}/voxcpm2-voice-cloner"
test ! -L "{{CODEX_HOME}}/voxcpm2-voice-cloner"
```

若 `{{CODEX_HOME}}/voxcpm2-voice-cloner/model-cache/` 已由另一台電腦同步完成，下一步不應重新下載模型；若 `.venv` 因平台或 Python 路徑不相容，可重跑 setup，但保留 `model-cache/`。

```bash
bash "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/setup_runtime.sh"
```

驗證：

```bash
"{{CODEX_HOME}}/voxcpm2-voice-cloner/.venv/bin/python" \
  "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/voice_cloner.py" doctor
```

Apple Silicon 應在外部固定入口看到 `mps=True`。

若 MPS 因記憶體不足無法載入，可用極短文字搭配 `--device cpu --steps 1 --max-len 8` 做 smoke test；此設定只驗證執行能力，使用者實測可能是無意義雜音，不代表正式音質。

本機實測：4.6 GB 模型完整下載；MPS float32 在約 9.05 GiB 觸及記憶體上限，因此不強行解除安全限制。CPU `--steps 1/2 --max-len 8` 只能證明流程能跑，使用者聽辨為無意義雜音；CPU 生成最低可判斷門檻為 `--steps 4 --max-len 32`，該設定可聽懂但音質仍偏低。

## 使用方式

顯式觸發：

```text
$voxcpm2-voice-cloner
```

自然語句範例：

- 「列出我本機已授權的 VoxCPM2 聲音。」
- 「我已取得這位說話者授權，幫我匯入參考音與逐字稿。」
- 「用我自己的聲音生成這段文字。」
- 「不要模仿真人，設計一個溫暖沉穩的旁白聲音。」

## 驗證清單

- `quick_validate.py` 通過。
- scripts 通過 shell／Python 語法檢查。
- runtime `doctor` 可載入 VoxCPM、PyTorch 與 Gradio。
- Apple Silicon 外部固定入口回報 `mps=True`。
- 未下載模型權重前，`list` 可正常執行。
- 沒有任何聲音、輸出、模型或 `.venv` 進入 Skill package。
- LazyPack 離線重建 package 與全域 Skill 逐檔一致。
- repo LazyPack 與 Obsidian 懶人包鏡像一致。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`voxcpm2-voice-cloner`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- voxcpm2-voice-cloner ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "voxcpm2-voice-cloner：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "voxcpm2-voice-cloner：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
assets/sample_text.txt
references/apple-acceleration.md
references/runtime.md
references/upstream.md
scripts/profile_audio.py
scripts/record_cli.py
scripts/record_ui.py
scripts/setup_runtime.sh
scripts/voice_cloner.py
tests/test_profile_audio.py
tests/test_recorders.py
tests/test_voice_cloner.py'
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
    printf '%s\n' "voxcpm2-voice-cloner：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/voxcpm2-voice-cloner.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "voxcpm2-voice-cloner：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/voxcpm2-voice-cloner.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "voxcpm2-voice-cloner：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "voxcpm2-voice-cloner：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "voxcpm2-voice-cloner：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner"
# voxcpm2-voice-cloner/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/SKILL.md" <<'AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_SKILL_MD_0E95F5A366'
---
name: voxcpm2-voice-cloner
description: "要安裝 VoxCPM2，或建立、錄製本機克隆 profile 時使用；用克隆聲音念稿一律經 voice-reply。"
metadata:
  short-description: Local authorized VoxCPM2 voice cloning
  version: "0.2.1"
  last-updated: "2026-12-27"
---

# VoxCPM2 Voice Cloner

Use this skill for local VoxCPM2 speech generation and authorized voice cloning. It adapts `mathruffian-dot/voxcpm2-voice-cloner` to Codex and current OpenBMB VoxCPM2 APIs.

Routing (2026-11-01): speaking text in a consented profile always goes through `voice-reply --breeze-profile <name>`; confidential or offline-only text adds `--engine say`, which skips the Fish Audio and Breeze Blue cloud clones. The clone order is in `knowledge/聲音生成路由.md`; this skill's VoxCPM2 clone is its last engine and runs only where `~/.codex/voice-reply/engines.json` sets `"voxcpm2": {"enabled": true}`. Use this skill directly only to install or check the runtime and to create or record a local profile. Multi-speaker dialogue goes through `local-ai-short-film`'s `film_voice_reply.py`. Of the upstream commands below, `design` is used only to make a character reference voice for `local-ai-short-film`'s upstream route (its license table lists it), and `dialogue` is not used for delivered audio.

What `voice-reply` needs before it can use a profile (checked in `voice-reply/scripts/voice_reply.py` `load_breeze_profile` and `voxcpm2_clone_file`):

- `<profiles dir>/<name>/breeze_voice.json` with `gender` and either a Breeze Blue `voice_id` (written by `breeze-voice clone`, cloud upload and credits) or, for a profile that stays on this machine, `"local_clone_consent": true` and no `voice_id` (a local-only profile, voice-reply 0.7.0+). A profile made with `import-voice` or the recorders has only `ref_voice.wav` and `prompt.txt`; after the speaker agrees to local cloning, run `mark-local` (below) to write that file. Without it `voice-reply --breeze-profile <name>` stops with `breeze-profile-unavailable`. Never write a placeholder `voice_id`.
- A local-only profile never reaches a cloud clone: voice-reply runs Ming -> BreezyVoice -> this VoxCPM2 clone -> stop.
- `"local_clone_consent": true`, `"voxcpm2": {"enabled": true}` in `engines.json`, and this runtime's `.venv/bin/python`; otherwise the VoxCPM2 step stops with `voxcpm2-skipped`, `voxcpm2-off`, or `voxcpm2-unavailable` and a `how=` hint.
- If the clone fails, `voice-reply` stops; it never switches to another person's voice or a general TTS voice.

## Safety Gate

Before importing, recording, or cloning a recognizable real-person voice, confirm that the user owns the voice or has explicit permission from the speaker. Do not help impersonate someone, bypass consent, commit fraud, create deceptive endorsements, or produce disinformation. Clearly label externally shared results as AI-generated when confusion is plausible.

The wrapper requires `--consent` for real-voice profile creation and cloning. Do not bypass that flag or weaken the check.

## Local Paths

- Skill package: `{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner`
- Runtime data: `${VOXCPM2_HOME:-$HOME/.codex/voxcpm2-voice-cloner}`. Keep this as a local real folder, not a symlink to Google Drive, so `.venv`, `model-cache`, `recordings`, and `output` stay fast on the current machine.
- Python environment: `$VOXCPM2_HOME/.venv`
- Voice profiles: `$VOXCPM2_HOME/voices/<voice-name>/`
- Outputs: `$VOXCPM2_HOME/output/`
- Model cache: `$VOXCPM2_HOME/model-cache/`; first model use downloads several GB
- Optional reusable profile root: `$VOXCPM2_VOICES_DIR/<voice-name>/`
- Optional project output root: `$VOXCPM2_OUTPUT_DIR/`

Never copy model weights, generated audio, or the runtime virtual environment into LazyPack, Obsidian, Git, the global skill package, or Google Drive sync folders. The canonical runtime is the local real folder `$HOME/.codex/voxcpm2-voice-cloner`; do not point it at `codex_symlink/runtimes`. Reusable personal voice profiles may live in the user's private assistant asset layer, linked into the runtime `voices/` folder; the actual folder name is recorded in `knowledge/聲音生成路由.md` (profile 主版本), not here. Generated outputs default to the local runtime `output/` unless `$VOXCPM2_OUTPUT_DIR` is explicitly set for a project.

- **自適應專案收納 (Adaptive Project Path Routing)**: 當在標準四盒專案（含有 `100_Todo/`）下執行時：
  - **過程素材與工程** 應置於相對路徑 `100_Todo/drafts/voxcpm2-voice-cloner/`。
  - **產出音檔成品** 應直接置於 `100_Todo/projects/voxcpm2-voice-cloner/` 底下，**不得建立額外的 `output/` 中間層**。
  - 執行指令前應自動將輸出變數設定為相對路徑：`export VOXCPM2_OUTPUT_DIR="100_Todo/projects/voxcpm2-voice-cloner"`。
  - 經 `voice-reply` 念稿時，輸出位置由 `voice-reply --out` 決定（它會自己傳 `--output`），這個變數不影響。
  - 生成的語音是個人聲音資料。寫檔前，如果目的地在 Git repo 裡、而且沒有任何 `.gitignore` 規則擋住，`clone`／`design`／`dialogue` 會印 `WARN:`（用 `git check-ignore` 判斷；照樣寫檔，不擋）。看到就先在專案 `.gitignore` 加音檔規則（`project-init-sync` 的範本已有〈Generated audio〉段），除非使用者明確要公開這個檔。

## Setup

Read `references/runtime.md` before installing or repairing the runtime.

Run:

```bash
bash "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/setup_runtime.sh"
```

The setup uses `uv`, creates an isolated Python 3.12 environment, and installs the latest `voxcpm` release with `--upgrade` (no version pin; only `numpy<2.5.0` is capped, see `references/runtime.md`). It does not download model weights until the first generation request.

## Commands

Set reusable paths:

```bash
SKILL="${CODEX_HOME:-$HOME/.codex}/skills/voxcpm2-voice-cloner"
HOME_DIR="${VOXCPM2_HOME:-$HOME/.codex/voxcpm2-voice-cloner}"
PY="$HOME_DIR/.venv/bin/python"
TOOL="$SKILL/scripts/voice_cloner.py"
```

For a local setup, ensure the runtime path is a real local directory before running setup or generation:

```bash
mkdir -p "$HOME/.codex/voxcpm2-voice-cloner"
test ! -L "$HOME/.codex/voxcpm2-voice-cloner"
```

Route reusable profiles and project outputs when needed:

```bash
export VOXCPM2_VOICES_DIR="/path/to/private-assistant/knowledge/voice-profiles"
export VOXCPM2_OUTPUT_DIR="/path/to/project/100_Todo/projects/voxcpm2-voice-cloner"
```

List profiles:

```bash
"$PY" "$TOOL" list
```

Import an authorized reference recording and exact transcript:

```bash
"$PY" "$TOOL" import-voice --voice "my-voice" --audio /path/ref.wav \
  --prompt-file /path/transcript.txt --consent
```

Let `voice-reply` clone a profile on this machine only (no cloud clone, nothing uploaded). Run it only after the speaker agrees to local cloning; it writes `gender` and `"local_clone_consent": true` into the profile's `breeze_voice.json`, keeps any existing keys (an existing `voice_id` stays), and refuses a gender that contradicts the file:

```bash
"$PY" "$TOOL" mark-local --voice "my-voice" --voice-gender male --consent
```

Launch the local-only recording UI:

```bash
"$PY" "$SKILL/scripts/record_ui.py" --host 127.0.0.1 --port 7860
```

Its **開始本機錄音** action captures an explicitly selected microphone through the local Python backend, so it still works when an embedded browser does not expose WebRTC microphone devices. Use a separate authorized profile name for each speaker.

- Codex adapter: open `http://127.0.0.1:7860` in the In-App Browser; run the fixed runtime Python + script through the prefix rules in LazyPack Item 32〈沙盒設定〉 (`{{CODEX_HOME}}/rules/default.rules`), because the workspace sandbox can hide the microphone and Metal.
- Claude adapter: start the UI from the Bash tool (it keeps running; stop it when done) and open the URL in the Browser pane or the user's browser; microphone permission belongs to the app that runs the shell.
- AntiGravity adapter: start it from the integrated terminal and open the URL in its browser or the user's browser.
- Verification (all three): the save message shows the profile path, and `voice_cloner.py list` prints the name.

If no browser path can reach a microphone, use the fixed-duration local recorder (Codex: through its prefix rule):

```bash
"$PY" "$SKILL/scripts/record_cli.py" --voice "my-voice" --seconds 20 --delay 15 --consent
```

Every save path (import, UI, CLI recorder) runs `scripts/profile_audio.py`: 16 kHz mono, peak at least 0.01 (quieter input is rejected instead of amplifying noise), leading and trailing silence trimmed to 0.25 s, at least 3 s of speech left, then peak-normalised. When background noise sits above the -40 dB silence threshold the trim cannot work; the tools still save but print `WARN:` (the UI shows ⚠️) asking for a re-recording in a quieter place. The trim matters because Ultimate Cloning continues from the end of the reference and the official `generate()` does not trim it. The transcript must match what was actually read; with the fixed-length recorders, finish reading before time runs out or record again.

Clone an authorized voice (`voice-reply` runs this itself; run it directly only to check a new profile):

```bash
"$PY" "$TOOL" clone --voice "my-voice" --text "要生成的內容" --consent
```

`clone`, `design`, and `dialogue` exit non-zero when the text is empty or the model returns empty or silent audio, and print `generated_seconds=… elapsed_seconds=… rtf=…` to stderr; `dialogue` checks every profile before loading the model.

Upstream commands limited by Routing above. Design a synthetic voice without cloning a real person (only for a `local-ai-short-film` character reference voice). `--voice-gender female|male` is required (know the gender before synthesis; ask if the request does not say). The wrapper puts the requested gender at the front of the description unless the description already states only that gender. It tells the speaker from the people mentioned: a person word (女兒、太太、媽媽、奶奶、阿姨、公主 … ／ 兒子、先生、丈夫、爸爸、爺爺 …, and English titles) right after 跟、對、叫、給、被、陪 and similar words, or after *to*, *with*, *for*, *his*, *her* in English, is a listener, not the speaker; *of* and *my* are not (「the voice of an old king」, 「my grandmother's voice」 name the speaker). A person word followed by 的 or English *'s* is an owner, not the speaker (「爸爸的朋友」, 「王先生的太太」 → 太太, "the king's daughter" → daughter), unless what it owns is the voice itself (「我奶奶的聲音」, 「老奶奶的口吻對孫子說話」, "my grandmother's warm voice"); "women's" / "men's" are category words and name the speaker. A negation counts only when it modifies the person or gender word itself (「不是老奶奶」, 「不要像媽媽」, 「不要女聲」, "not a man"): that person is not the speaker. A negation of anything else (「不要太快」, 「不用背景音樂」, "no background music", "without accent", "not angry") changes nothing. 男人、女人、man、woman、grandson、granddaughter count as speakers. It stops only when the speaker is clearly the other gender (「慈祥的老奶奶」, 「溫柔的老奶奶，不要太快」 or 「an old man」 against the requested gender). A listener or owner of the other gender (「跟爸爸撒嬌的女兒」, 「溫柔的太太，叫先生吃飯」 with female), a negated person or gender word, or a description whose speaker cannot be told (both genders as speakers, 「學媽媽說話」) prints `WARN:` and keeps going with the gender prefix. 「公主」「公司」「公園」 are not read as male:

```bash
"$PY" "$TOOL" design --voice-gender female --description "溫暖沉穩、語速自然" \
  --text "歡迎收聽今天的內容。"
```

Generate JSON-defined dialogue:

```bash
"$PY" "$TOOL" dialogue --script /path/dialogue.json --consent
```

Read `references/runtime.md` for the JSON schema, device selection, output paths, and troubleshooting.

## Device Rules

> **8 GB Apple Silicon Mac: set `VOICE_REPLY_VOXCPM2_DEVICE=cpu`** (in that machine's shell profile or the job's environment). With the default `auto`, every clone first loads the model onto MPS, runs out of Metal memory (the float32 model needs about 9 GiB), and only then starts again on CPU. That costs one extra model load per clone on top of the CPU run, which already takes about 18 minutes for one short sentence, most of it loading. The extra time was not measured; expect several minutes. Macs with 16 GB or more keep `auto`.

- Default to `--device auto`; the wrapper passes it to the official runtime unchanged. Official VoxCPM resolves `auto` as CUDA, then MPS, then CPU. `--device` takes `auto`, `cpu`, `mps`, `cuda`, `cuda:N` (N 0-63, ASCII digits, no leading zero), or `xpu` (checked by a validation function, case-insensitive). Official VoxCPM itself accepts only the first five; `xpu` is for a runtime patched for Intel Arc, and an unpatched runtime stops with a clear `Device 'xpu' cannot be used … Retry with --device auto` message. Any of these values can be set in `VOICE_REPLY_VOXCPM2_DEVICE`.
- On Apple Silicon, current official VoxCPM uses MPS when available and forces float32 there (lower precision glitches on MPS; `VOXCPM_MPS_DTYPE` overrides it for experiments only). `doctor` prints `auto_device=` and, on MPS, `mps_dtype=`. The float32 model needs roughly 9 GiB of Metal memory: an 8 GB Mac runs out (see `references/runtime.md`). `voice-reply` uses `auto` by default (also when written out) and retries once on CPU only after an MPS out-of-memory error, never after a CUDA or CPU one; set `VOICE_REPLY_VOXCPM2_DEVICE=cpu` on an 8 GB Mac to skip the failed MPS attempt. Faster Apple Silicon routes (GGUF on Metal, Neural Engine) are assessed in `references/apple-acceleration.md`; none is installed.
- The Codex workspace sandbox may hide Metal and report `mps=False`. Run the fixed runtime Python + `voice_cloner.py` entry through the approved external command rule for `doctor` and generation; do not broaden permission to arbitrary Python.
- Use `--device cpu` only for troubleshooting or unsupported hardware; generation can be slow.
- For a CPU-only smoke test, constrain a short request with `--steps 1 --max-len 8`; these settings verify execution only and can produce meaningless noise.
- For CPU output that the user must judge or use, do not go below `--steps 4 --max-len 32`. Treat this as the minimum floor, not a final-quality recommendation.
- Use CUDA only when the host has a supported NVIDIA environment.
- Do not apply the upstream Intel XPU patch on macOS. It is Windows-specific and remains source context only.

## Verification

Skill tests (no runtime, model, or microphone needed):

```bash
cd "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner" && python-tools-python -m unittest discover -s tests
```

After setup:

1. Run `voice_cloner.py doctor`.
   - On Apple Silicon, verify this through the approved external entry and require `mps=True`; a sandboxed `mps=False` result is not a valid hardware verdict.
2. Run `voice_cloner.py list` without downloading the model.
3. Validate one user-owned or explicitly authorized profile before cloning.
4. Treat the first full generation as a separate model-download step; report the expected multi-GB download before starting.
5. Confirm the output file exists and report its absolute path.

## Source And Maintenance

Read `references/upstream.md` before refreshing this skill from upstream. Preserve the consent gate, private local-data boundary, MPS support, current official API compatibility, LazyPack package, and Obsidian index during upgrades.
AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_SKILL_MD_0E95F5A366

# voxcpm2-voice-cloner/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/agents/openai.yaml" <<'AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "VoxCPM2 Voice Cloner"
  short_description: "Local VoxCPM2 profiles; last engine of the voice-reply clone route"
  default_prompt: "Use $voxcpm2-voice-cloner to set up the VoxCPM2 runtime or create an authorized local voice profile."
AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_AGENTS_OPENAI_YAML_DEB9755D27

# voxcpm2-voice-cloner/assets/sample_text.txt
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/assets/sample_text.txt")"
cat > "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/assets/sample_text.txt" <<'AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_ASSETS_SAMPLE_TEXT_TXT_6D1F2EBBC6'
今天我正在錄製一段授權的參考聲音。這段錄音會用於本機語音合成測試，我會保持自然語速、清楚發音，並完整朗讀與逐字稿相同的內容。
AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_ASSETS_SAMPLE_TEXT_TXT_6D1F2EBBC6

# voxcpm2-voice-cloner/references/apple-acceleration.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/references/apple-acceleration.md")"
cat > "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/references/apple-acceleration.md" <<'AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_REFERENCES_APPLE_ACCELERATION_MD_71E9CD871D'
# Apple Silicon 加速路線評估

2026-12-07 依官方頁面整理，**沒有安裝、沒有下載、沒有實跑**。任何一條路線要動手前，先把下面〈要下載的檔案〉列給使用者，取得同意後才開始。

> **8 GB 的 Apple Silicon Mac 請設 `VOICE_REPLY_VOXCPM2_DEVICE=cpu`。** 預設的 `auto` 每次克隆都會先把模型載入 MPS，記憶體不足（float32 約要 9 GiB）失敗後才改用 CPU 重來，等於每一句多載入一次模型。CPU 本身一句短句就要約 18 分鐘，大多花在載入模型；多出來的時間沒有實測，估計至少幾分鐘。16 GB 以上的 Mac 維持 `auto`。

## 現況（PyTorch 路線，本技能目前用的）

- `voice_cloner.py --device auto` 原樣交給官方 runtime，官方依序選 CUDA → MPS → CPU（`model/utils.py` 的 `auto_select_device`）。Apple Silicon 上選到 MPS 時一律用 float32（`pick_runtime_dtype`；`VOXCPM_MPS_DTYPE` 只給實驗用）。`doctor` 會印 `auto_device=` 與 `mps_dtype=`。
- float32 模型約要 9 GiB Metal 記憶體：8 GB 的 Mac 會 `MPS backend out of memory`（見 `runtime.md`〈Validated Apple Silicon Result〉），只能用 CPU，一句短句約 18 分鐘，大多花在載入模型。
- `voice-reply` 預設 `VOICE_REPLY_VOXCPM2_DEVICE=auto`（沒設，或明確寫 `auto` 都一樣）；只有官方 runtime 回報 MPS 記憶體不足時，才自動改 CPU 重試一次，CUDA 或 CPU 記憶體不足、或明確指定其他裝置時都不重試。記憶體大的 Mac（例如 64 GB）用 `auto` 就會走 MPS，不需要另外裝東西；第一次用仍要先下載約 4.6 GB 的官方權重（`openbmb/VoxCPM2`）。

下面兩條路線都**不經過 PyTorch**，目的是讓 8 GB 的 Mac 也能在合理時間內念完，或讓大 Mac 更快。兩條都還沒接進 `voice_cloner.py` 或 `voice-reply`。

## 路線 A：llama.cpp-omni＋VoxCPM2 GGUF（Metal）

- 來源：官方 VoxCPM README〈On-Device Inference (llama.cpp-omni)〉；引擎 `https://github.com/tc-mb/llama.cpp-omni`（MIT，程式在 `tools/omni/voxcpm2/`）；權重 `https://huggingface.co/DennisHuang648/VoxCPM2-GGUF`（模型卡標 Apache-2.0，權重來自 `openbmb/VoxCPM2`，沿用原授權）。
- 要裝的東西：Xcode Command Line Tools、`cmake`（都是 Homebrew／Apple 的一般工具），從原始碼建 `voxcpm2-cli`。CMake 在 macOS 會自動開 Metal。不需要 Python 或 PyTorch。
- 要下載的檔案（大小取自 Hugging Face API，2026-12-07）：

| 檔名 | 用途 | 大小 | SHA-256 |
| :-- | :-- | --: | :-- |
| `VoxCPM2-BaseLM-Q8_0.gguf` | 語言模型，8-bit（建議） | 1,727,309,920 bytes（約 1.61 GiB） | `0113177abd11303503bf0b705e1613ec5f0a8508cc74a7dfd0f99312b962a962` |
| `VoxCPM2-Acoustic-F16.gguf` | 聲學模型（一定要） | 1,825,096,352 bytes（約 1.70 GiB） | `5bde898488ad635ff55d24da53543768fa33d5e5cdc538ce190e5ef831038e85` |
| `VoxCPM2-BaseLM-F16.gguf` | 語言模型，全精度（Q8_0 的替代，不必兩個都抓） | 3,247,980,544 bytes（約 3.02 GiB） | `8be62e899f8f32b3c2109c99950b46671135a8f40b27b1df720f6823d36cc59e` |

  建議組合 Q8_0＋Acoustic，合計約 3.3 GiB；另外 `git clone` 原始碼約 56 MB（GitHub 回報的 repo 大小）。
- 預期速度：官方 README 寫 Q8_0 在 Apple M4 Pro／Metal 上 RTF 約 1.76（念 1 秒要算 1.76 秒），比即時慢，但不用每次載入 PyTorch。8 GB Mac 上的速度與記憶體**沒有任何公開數字**，要實測。
- 支援的功能：一般念稿、`-r` 參考音克隆、`--prompt-wav`＋`--prompt-text` 的 Ultimate Cloning（和本技能 `clone` 的做法相同）、`(描述)文字` 的聲音設計；參數 `--cfg`（預設 2.0）、`--timesteps`（預設 10）。
- 啟用步驟（每一步都要先取得同意）：
  1. 報告上表的檔名、來源、大小，等使用者同意下載。
  2. 在本機 runtime 外的工作資料夾 `git clone https://github.com/tc-mb/llama.cpp-omni.git`，`cmake -B build -DCMAKE_BUILD_TYPE=Release`，`cmake --build build --target voxcpm2-cli -j`。
  3. 下載 Q8_0 與 Acoustic 兩個檔，放在 `$VOXCPM2_HOME/model-cache/gguf/`（不進 Google Drive、Git、LazyPack），用上表 SHA-256 核對。
  4. 用使用者自己或已同意的 profile 跑一句短句：`build/bin/voxcpm2-cli -t "<短句>" --prompt-wav <profile>/ref_voice.wav --prompt-text "<prompt.txt 內容>" -o <暫存>.wav <BaseLM-Q8_0.gguf> <Acoustic-F16.gguf>`，記錄耗時與峰值記憶體，交給使用者試聽。
  5. 聽過可以用，再另外提案把它接成 `voice_cloner.py` 的後端或 `voice-reply` 的克隆引擎（目前沒有這段程式；`engines.json` 的 `voxcpm2` 只會呼叫本技能的 PyTorch `clone`）。

## 路線 B：VoxCPMANE2（Apple Neural Engine）

- 來源：官方 VoxCPM README〈Ecosystem〉列的 `https://github.com/0seba/VoxCPMANE`（預設分支 `voxcpmane2`；GitHub 上沒有授權檔，PyPI `voxcpmane2` 標 MIT）；CoreML 權重 `https://huggingface.co/seba/VoxCPM2ANE-Preview`（模型卡沒有標授權，權重來自 `openbmb/VoxCPM2`）。重新散布前要再確認授權。
- 要裝的東西：`uv tool install --python '>=3.10,<3.13' voxcpmane2`（Python 上限是它的套件要求；依賴含 `coremltools`、`fastapi`、`uvicorn`、`sounddevice` 等）。它是一個本機 HTTP 伺服器（`voxcpmane2-server`，預設 `localhost:8000`），附網頁試聽介面與 OpenAI 相容的 `/v1/audio/speech`。只綁 loopback，不要照 README 範例用 `--host 0.0.0.0`。
- 要下載的檔案：第一次啟動自動從 `seba/VoxCPM2ANE-Preview` 下載編譯好的 CoreML 套件，README 寫預設組合約 3.2 GB（BaseLM 1.71 GB、ResidualLM 615 MB、Feat encoder 420 MB、LocDiT 260 MB、VAE 編解碼各約 0.1 GB 等）；整個 repo 依 Hugging Face API 是 244 個檔、3,692,159,456 bytes（約 3.44 GiB，含內建聲音快取）。M1 Mac 載入失敗時要改用 beta 版與 `--split-base-lm`，會另外從 `seba/VoxCPMANE2-Debug-Models` 下載拆開的 BaseLM。
- 預期速度：README 的表格寫 RTF 約 0.59–1.08（依 `--lm-mode`；Ultimate Cloning 那一列 `preload` 約 0.59、預設 `single-length-16` 約 0.70），**沒寫是哪一台 Mac**。記憶體下限約等於 3.2 GB 的模型大小，`preload` 模式再多約 2.3 GB。8 GB Mac 能不能跑沒有公開數字。
- 克隆方式和本技能不同：要先 `POST /v1/voices` 用參考音（加逐字稿就是接續式克隆）建立快取聲音，存在 `~/.cache/ane_tts`；這份快取也是聲音個資，和 profile 一樣不同步、不提交。
- 啟用步驟（每一步都要先取得同意）：
  1. 報告套件與約 3.2 GB 權重的來源、大小，等使用者同意。
  2. `uv tool install --python 3.12 voxcpmane2`（3.12：套件要求 Python 低於 3.13），`voxcpmane2-server --host 127.0.0.1 --port 8000`（第一次會下載權重）。
  3. 用已同意的 profile 建一個快取聲音（帶 `prompt_text`），念一句短句，記錄耗時與峰值記憶體，交給使用者試聽。
  4. 聽過可以用，再另外提案接進 `voice-reply`（例如 `engines.json` 一個呼叫本機伺服器的克隆引擎）；接之前要確認伺服器只聽 loopback，文字不會離開這台電腦。

## 比較與建議

| | PyTorch（現況） | A：llama.cpp-omni GGUF | B：VoxCPMANE2 |
| :-- | :-- | :-- | :-- |
| 加速硬體 | MPS（float32）或 CPU | Metal（GPU） | Neural Engine |
| 下載量 | 約 4.6 GB | 約 3.3 GiB（Q8_0＋Acoustic） | 約 3.2 GB |
| 公開速度數字 | 本機 CPU 一句約 18 分鐘 | RTF 約 1.76（M4 Pro） | RTF 約 0.6–1.1（機型未寫） |
| 8 GB Mac | MPS 記憶體不足，只能 CPU | 未知，要實測 | 未知，要實測 |
| 和本技能的接法 | 已接 | 要寫新後端 | 要寫新引擎（HTTP） |
| 授權 | Apache-2.0 | 引擎 MIT、權重沿用 Apache-2.0 | GitHub 無授權檔、PyPI 標 MIT |

建議順序：8 GB Mac 先試 A（授權清楚、檔案最小、一支指令就能做 Ultimate Cloning）；記憶體大的 Mac 先用現況的 `auto`（MPS），有速度需求再試 B。兩條都等使用者同意下載後再實測，實測結果寫回本檔與 `runtime.md`。
AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_REFERENCES_APPLE_ACCELERATION_MD_71E9CD871D

# voxcpm2-voice-cloner/references/runtime.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/references/runtime.md")"
cat > "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/references/runtime.md" <<'AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_REFERENCES_RUNTIME_MD_C3A561024C'
# VoxCPM2 Runtime Guide

## Requirements

- Python 3.10–3.12 (official README: `>= 3.10, < 3.13`); this skill uses an isolated Python 3.12 environment.
- `uv` package manager.
- Several GB of free disk space for Python dependencies and model weights.
- Apple Silicon MPS, NVIDIA CUDA, or CPU.
- Microphone permission only when using the local recording UI or CLI recorder.

The source repo's PowerShell, BAT, Intel XPU patch, and hard-coded Windows paths are not used on macOS.

## Runtime Layout

```text
~/.codex/voxcpm2-voice-cloner/
├── .venv/
├── model-cache/
├── voices/
│   └── <voice-name>/
│       ├── ref_voice.wav
│       └── prompt.txt
└── output/
```

Set `VOXCPM2_HOME` to move this local private state. Keep it outside synced repos and notes.

The setup script leaves `uv` on its default cache path, normally `~/.cache/uv`. The generation wrapper pins `HF_HOME` to this runtime's `model-cache/` so VoxCPM2 model weights stay beside the local skill runtime without moving generic package caches into `python-tools`.

The runtime root must stay on the current machine as a real local folder:

```text
~/.codex/voxcpm2-voice-cloner/
├── .venv/
├── model-cache/
├── recordings/
├── voices/ -> profile symlinks or local fallback
└── output/
```

Do not symlink `~/.codex/voxcpm2-voice-cloner` to `codex_symlink/runtimes` or any Google Drive folder. Syncing `.venv`, model weights, or generated output through Google Drive makes generation and imports slow. On another computer, create that computer's own local runtime and model cache; keep only reusable personal voice profiles in the private assistant asset layer.

## Profile And Output Routing

By default, profiles and outputs live under the private local runtime. For reusable personal profiles, route the voice profile folder to the user's private assistant asset layer:

```bash
export VOXCPM2_VOICES_DIR="/path/to/private-assistant/knowledge/voice-profiles"
```

A reusable profile folder looks like this (the real folder name is in `knowledge/聲音生成路由.md`); the runtime `voices/<名字>` entry is a symlink to it. `voice-reply` additionally reads `breeze_voice.json` from the same folder (see SKILL.md〈Routing〉):

```text
{{SYNC_ROOT}}/knowledge/<voice-profile-folder>/<名字>/
├── ref_voice.wav
├── prompt.txt
├── breeze_voice.json   # needed by voice-reply: breeze-voice clone (cloud) or voice_cloner.py mark-local (local only)
└── profile.md
```

Generated audio belongs to the project where generation was requested:

```bash
export VOXCPM2_OUTPUT_DIR="$PWD/100_Todo/projects/voxcpm2-voice-cloner"
```

Keep generated audio and biometric voice material out of public Git repos, LazyPack, and Obsidian. Use `.gitignore` for project output folders unless the user explicitly wants to publish a generated audio artifact. Before writing, `clone`, `design`, and `dialogue` run `git check-ignore` when the destination is inside a Git work tree and print `WARN:` if no rule covers the file (the file is still written). New projects from `project-init-sync` get audio rules in their `.gitignore`; older projects need the rule added by hand.

## Dialogue JSON

```json
[
  {"voice": "speaker-a", "text": "第一句內容。"},
  {"voice": "speaker-b", "text": "第二句內容。"}
]
```

Every listed voice must already exist as a complete authorized profile.

## Device Selection

- `auto`: preferred and the default; passed to the official runtime unchanged, which picks CUDA, then MPS, then CPU. `doctor` prints the expected `auto_device=`.
- `mps`: force Apple Metal acceleration (float32 unless `VOXCPM_MPS_DTYPE` is set).
- `cuda`, `cuda:N`: supported NVIDIA runtime, optionally one indexed GPU (N 0-63, ASCII digits, no leading zero).
- `cpu`: slow fallback.
- `xpu`: accepted by the wrapper for a runtime patched for Intel Arc (the source repo's Windows-only patch replaces a file inside the installed package; it is not used on macOS). Official VoxCPM raises `Unsupported device` for it, which the wrapper turns into a clear stop that suggests `--device auto`.
- The value is checked by `device_value()` in `voice_cloner.py` instead of a fixed choice list, so `VOICE_REPLY_VOXCPM2_DEVICE` may hold any of the values above.

Codex workspace sandboxing can hide Metal and make `torch.backends.mps.is_available()` return false. LazyPack Item 32〈沙盒設定〉 adds narrow Codex prefix rules (`{{CODEX_HOME}}/rules/default.rules`) for the fixed VoxCPM2 runtime interpreter and the wrapper scripts; `setup_runtime.sh` itself does not write them. Claude and AntiGravity run the same commands in their terminals; if `doctor` reports `mps=False` there, check whether that agent runs commands in a sandbox before treating MPS as unavailable. Run `doctor` and model generation through that approved external entry; do not allow arbitrary Python executables or the whole `~/.codex` tree.

## Troubleshooting

- Wrong Python: rerun `scripts/setup_runtime.sh`; do not use the system Python or Python 3.14 for this runtime.
- `uv` cache permission error: use the setup script, which uses uv default cache; do not widen sandbox access to the whole `~/.cache` directory.
- Missing model: the first synthesis downloads `openbmb/VoxCPM2`; obtain approval before starting the multi-GB network operation.
- MPS failure: retry one short request with `--device cpu` and report the performance tradeoff. Through `voice-reply` with `auto` (default or written out), an MPS out-of-memory error is retried once on CPU automatically; CUDA or CPU out-of-memory errors are not.
- CPU smoke test: use a very short text plus `--steps 1 --max-len 8` to limit validation time; this only proves the pipeline can produce a non-silent WAV and may produce meaningless noise.
- CPU minimum for judgment-worthy output: do not go below `--steps 4 --max-len 32`. This was user-audited as understandable but low quality; it is a floor, not a recommended final-quality setting.
- Sandbox reports MPS false: rerun `doctor` through the approved external VoxCPM2 command prefix before treating MPS as unavailable.
- Microphone unavailable: grant microphone permission to Codex/Terminal, then use **重新抓取麥克風** in the local UI or upload an existing authorized recording.
- In-app Browser has no WebRTC microphone: use **開始本機錄音** in the UI. It records through the local Python backend and returns the result to the browser for preview and profile storage. `scripts/record_cli.py` remains the terminal fallback.
- Port 7860 occupied: choose another loopback port with `--port`.
- PyTorch or VoxCPM update: rerun `scripts/setup_runtime.sh` (it upgrades to the latest release), then run `doctor` and one authorized short synthesis.
- Dependency conflicts: `librosa` depends on `numba` which strictly requires `numpy<=2.4`. If packages automatically upgrade to `numpy>=2.5` (e.g., during `soundfile` or other updates), it raises `ImportError: Numba needs NumPy 2.4 or less`. Pin `numpy<2.5.0` to resolve. Also ensure `six` and `brotli` are installed if Gradio or other dependencies raise `ModuleNotFoundError`.

## Validated Apple Silicon Result

On the tested Mac, the complete 4.6 GB model cache downloaded successfully. MPS was detected, but float32 model transfer reached the Metal allocation ceiling at about 9.05 GiB and raised `MPS backend out of memory`. Do not disable the MPS high-watermark safety limit.

The initial CPU smoke test with `--steps 1 --max-len 8` produced a 48 kHz, 1.28 second non-silent WAV, but user listening confirmed it was meaningless noise. Do not call this an audio-quality success. A later synthetic CPU test with `--steps 4 --max-len 32` produced understandable but low-quality speech and is the current minimum floor for CPU generation that a user must judge.

## Privacy And Safety

- Voice profiles are biometric-like personal data. Do not sync or commit them.
- Require exact reference transcripts for Ultimate Cloning.
- Reference audio is checked by `scripts/profile_audio.py` on every save path: too quiet (peak below 0.01) or under 3 s of speech after trimming edge silence is rejected; edge silence is trimmed to 0.25 s because the official `generate()` feeds the whole prompt clip into the continuation.
- Do not use public Gradio shares.
- Do not clone celebrities, coworkers, clients, family, or any third party without explicit permission.
- Label externally distributed synthetic audio when listeners could reasonably mistake it for authentic speech.
AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_REFERENCES_RUNTIME_MD_C3A561024C

# voxcpm2-voice-cloner/references/upstream.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/references/upstream.md")"
cat > "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/references/upstream.md" <<'AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_REFERENCES_UPSTREAM_MD_5FFB542FCE'
# Upstream Adaptation Record

## Sources

- Requested source: `https://github.com/mathruffian-dot/voxcpm2-voice-cloner`
- Audited source commit: `f9811acfbb64ca46ad91cc7bf6e56d348c937f85` (first deep audit 2026-12-07; earlier review stopped at `3d151de3`)
- Official runtime checked at: `OpenBMB/VoxCPM` `300e4260b509066151d623dc9c0aa922cf82232b`, PyPI `voxcpm` 2.0.3
- Official runtime: `https://github.com/OpenBMB/VoxCPM`
- Official package: `voxcpm` (PyPI; setup installs the latest release)

The source README states that its scripts are MIT-licensed and VoxCPM2 is Apache-2.0. The requested source snapshot does not contain a standalone LICENSE file, so preserve attribution and re-check licensing before redistributing source-derived code outside this personal LazyPack.

## Codex Conversion

- Replaced Windows BAT/PowerShell setup with `uv` and an isolated Python 3.12 runtime.
- Replaced hard-coded project-relative voices and outputs with private local runtime state under `~/.codex/voxcpm2-voice-cloner`.
- Replaced CUDA/XPU/CPU-only detection with official `auto` device routing, including Apple Silicon MPS.
- Replaced hard-coded dialogue speakers and XPU device with JSON-defined dialogue and device selection.
- Added `agents/openai.yaml`, Codex metadata triggers, deterministic wrappers, validation, and LazyPack/Obsidian synchronization.
- Removed alternate AI-editor rule files and slash-command assumptions.
- Added explicit speaker-consent gates and local-only Gradio binding.

## Refresh Checklist

1. Inspect the latest requested-source commit and official VoxCPM release.
2. Re-check Python and PyTorch version constraints.
3. Review official device support, especially MPS and XPU.
4. Diff upstream Python behavior against `scripts/voice_cloner.py` and `scripts/record_ui.py`.
5. Preserve local private-data boundaries and consent checks.
6. Run syntax checks, official Skill validation, runtime doctor, LazyPack offline reconstruction, and Obsidian mirror diff.

## Deep Audit 2026-12-07 (summary)

Kept from upstream, now enforced in code: Ultimate Cloning with the same clip as prompt and reference, 16 kHz mono reference with peak normalisation, the "volume too low" rejection from `app.py` (now one shared check in `scripts/profile_audio.py` for import, UI, and CLI recorder), clone stops when the named voice is missing (no default voice), dialogue loads the model once with a 0.4 s pause.

Added because the upstream recorder stops on Enter but ours records a fixed length: edge-silence trim and a 3 s minimum, since official `generate()` does not trim prompt audio.

Intentionally not followed (with reason):

- Default voice name in `clone.py` / `record.py` (the author's own voice): a missing `--voice` must fail, never fall back to someone else's voice.
- `webui_record.py --share` public Gradio link: recording UI binds to loopback only.
- `install.ps1` / `install.bat` / `start.bat`, `.gpu_type`, `patches/` (Intel Arc XPU file replacement): Windows-only; macOS uses `setup_runtime.sh` and official `auto` device routing.
- `dialogue.py` hard-coded speakers and `device="xpu"`: replaced by JSON dialogue; delivered multi-speaker audio goes through `local-ai-short-film` / `voice-reply` instead.
- `clone.py --file`, `--reference`, `--text-file`: text input belongs to `voice-reply`; ad-hoc reference files become a profile through `import-voice` first.
- `CLAUDE.md` absolute Windows paths: author-machine specific.

Upstream inconsistencies seen (not copied): `clone.py`/`record.py` docstrings still default to the author's voice after `f9811ac` changed only `AGENTS.md`; `record.py` docstring shows `--seconds` that the parser lacks; `dialogue.py` forces `xpu`; README has an orphan install step and duplicate "錄製參考音" headings, calls `webui_record.py` the recommended UI while the layout section says `app.py` is the only UI, and lists two different Arc RTF figures.
AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_REFERENCES_UPSTREAM_MD_5FFB542FCE

# voxcpm2-voice-cloner/scripts/profile_audio.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/profile_audio.py")"
cat > "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/profile_audio.py" <<'AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_SCRIPTS_PROFILE_AUDIO_PY_64D0674F1F'
#!/usr/bin/env python3
"""Shared reference-audio checks for VoxCPM2 voice profiles.

Every path that writes `ref_voice.wav` (import-voice, the recording UI, the CLI
recorder) goes through `prepare_reference`, so a profile is always 16 kHz mono,
peak-normalised, trimmed of long leading/trailing silence, and rejected when it
is too quiet or too short to clone from.

Why the trim: VoxCPM2 Ultimate Cloning continues from the end of the prompt
audio, and the official `generate()` does not trim prompt silence. A fixed-length
recording that ends with several seconds of silence would feed that silence into
every clone.

numpy is imported inside the functions, so the scripts that import this module
still answer `--help` (and `voice_cloner.py list`) on an interpreter without numpy.
"""

from __future__ import annotations

import sys

SAMPLE_RATE = 16000
# Peak below this is treated as "too quiet": normalising it would mostly amplify noise.
MIN_PEAK = 0.01
# Same floor voice-reply uses for clone samples (3 s or longer).
MIN_SECONDS = 3.0
TARGET_PEAK = 0.95
# Frames quieter than this (relative to the peak) count as silence at the edges.
SILENCE_DB = -40.0
KEEP_PAD_SECONDS = 0.25
FRAME_SECONDS = 0.02
# Noise warning: trim kept at least this share of the clip, and the tail sits this close to the noise floor.
NOISE_KEEP_RATIO = 0.9
NOISE_TAIL_SECONDS = 0.5
NOISE_TAIL_FACTOR = 2.0
NOISE_MIN_SECONDS = MIN_SECONDS + 2.0


class ReferenceAudioError(ValueError):
    """The reference recording cannot be used for a voice profile."""


def to_mono(audio):
    import numpy as np

    data = np.asarray(audio, dtype=np.float64)
    if data.ndim > 1:
        data = data.mean(axis=1)
    return data.reshape(-1)


def resample(audio, source_rate: int, target_rate: int = SAMPLE_RATE):
    if int(source_rate) == int(target_rate):
        return audio
    import resampy  # only the runtime venv has it; tests feed 16 kHz input

    return resampy.resample(audio, int(source_rate), int(target_rate))


def frame_rms(audio, sample_rate: int = SAMPLE_RATE):
    import numpy as np

    frame = max(1, int(FRAME_SECONDS * sample_rate))
    count = int(np.ceil(audio.size / frame))
    padded = np.zeros(count * frame)
    padded[: audio.size] = audio
    return np.sqrt(np.mean(padded.reshape(count, frame) ** 2, axis=1)), frame


def trim_silence(audio, sample_rate: int = SAMPLE_RATE):
    """Drop leading/trailing frames quieter than SILENCE_DB below the peak, keeping a short pad."""
    import numpy as np

    if audio.size == 0:
        return audio
    peak = float(np.max(np.abs(audio)))
    if peak <= 0:
        return audio
    rms, frame = frame_rms(audio, sample_rate)
    threshold = peak * (10.0 ** (SILENCE_DB / 20.0))
    loud = np.flatnonzero(rms >= threshold)
    if loud.size == 0:
        return audio
    pad = int(KEEP_PAD_SECONDS * sample_rate)
    start = max(0, int(loud[0]) * frame - pad)
    end = min(audio.size, (int(loud[-1]) + 1) * frame + pad)
    return audio[start:end]


def noise_note(original, trimmed, sample_rate: int = SAMPLE_RATE) -> str | None:
    """Explain when the trim could not work because background noise sits above the silence threshold."""
    import numpy as np

    if original.size < NOISE_MIN_SECONDS * sample_rate or trimmed.size < NOISE_KEEP_RATIO * original.size:
        return None
    rms, frame = frame_rms(trimmed, sample_rate)
    tail_frames = max(1, int(NOISE_TAIL_SECONDS * sample_rate / frame))
    floor = float(np.percentile(rms, 10))
    tail = float(np.median(rms[-tail_frames:]))
    peak = float(np.max(np.abs(trimmed)))
    if floor <= 0 or peak <= 0:
        return None
    floor_db = 20.0 * np.log10(floor / peak)
    if floor_db <= SILENCE_DB or tail > NOISE_TAIL_FACTOR * floor:
        return None
    return (
        f"background noise about {floor_db:.0f} dB below the peak (above the {SILENCE_DB:.0f} dB silence threshold), "
        f"so edge silence could not be trimmed ({trimmed.size / sample_rate:.1f} of {original.size / sample_rate:.1f} s kept); "
        "the noise goes into every clone - re-record in a quieter room or closer to the microphone"
    )


def prepare_reference_with_notes(audio, sample_rate: int):
    """Return (16 kHz mono float32 audio, list of warnings), or raise ReferenceAudioError."""
    import numpy as np

    data = to_mono(audio)
    if data.size == 0:
        raise ReferenceAudioError("reference audio is empty")
    if not np.all(np.isfinite(data)):
        raise ReferenceAudioError("reference audio contains NaN or infinite samples")
    data = resample(data, sample_rate)
    peak = float(np.max(np.abs(data)))
    if peak < MIN_PEAK:
        raise ReferenceAudioError(
            f"reference audio is silent or too quiet (peak={peak:.4f}, need >= {MIN_PEAK}); record closer to the microphone"
        )
    trimmed = trim_silence(data)
    notes = [n for n in [noise_note(data, trimmed)] if n]
    seconds = trimmed.size / SAMPLE_RATE
    if seconds < MIN_SECONDS:
        raise ReferenceAudioError(
            f"reference speech is {seconds:.1f} s after trimming silence; need at least {MIN_SECONDS:g} s"
        )
    trimmed = trimmed / float(np.max(np.abs(trimmed))) * TARGET_PEAK
    return trimmed.astype(np.float32), notes


def prepare_reference(audio, sample_rate: int):
    """Like prepare_reference_with_notes, printing each warning to stderr as `WARN: ...`."""
    data, notes = prepare_reference_with_notes(audio, sample_rate)
    for note in notes:
        print(f"WARN: {note}", file=sys.stderr)
    return data


def check_generated(wav, sample_rate: int) -> float:
    """Return the duration of synthesized audio, or raise if it is empty or silent."""
    import numpy as np

    data = to_mono(wav)
    if data.size == 0 or not sample_rate:
        raise ReferenceAudioError("model returned empty audio")
    if not np.all(np.isfinite(data)) or float(np.max(np.abs(data))) <= 0:
        raise ReferenceAudioError("model returned silent or invalid audio")
    return data.size / float(sample_rate)
AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_SCRIPTS_PROFILE_AUDIO_PY_64D0674F1F

# voxcpm2-voice-cloner/scripts/record_cli.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/record_cli.py")"
cat > "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/record_cli.py" <<'AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_SCRIPTS_RECORD_CLI_PY_93ECB8D4BA'
#!/usr/bin/env python3
"""Record an authorized VoxCPM2 voice profile without browser microphone APIs."""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from profile_audio import SAMPLE_RATE, ReferenceAudioError, prepare_reference  # noqa: E402

SKILL_DIR = Path(__file__).resolve().parent.parent


def runtime_home() -> Path:
    return Path(os.environ.get("VOXCPM2_HOME", Path.home() / ".codex" / "voxcpm2-voice-cloner")).expanduser()


def voices_root() -> Path:
    return Path(os.environ.get("VOXCPM2_VOICES_DIR", runtime_home() / "voices")).expanduser()


def safe_name(value: str) -> str:
    name = value.strip()
    if not name or name in {".", ".."} or "/" in name or "\\" in name or "\x00" in name:
        raise argparse.ArgumentTypeError("voice name must be one directory-safe name")
    return name


def main() -> None:
    parser = argparse.ArgumentParser(description="Record an authorized local VoxCPM2 voice profile")
    parser.add_argument("--voice", required=True, type=safe_name)
    parser.add_argument("--seconds", type=float, default=20.0)
    parser.add_argument("--delay", type=int, default=15)
    parser.add_argument("--device", help="sounddevice input device id or exact name")
    parser.add_argument("--consent", action="store_true")
    args = parser.parse_args()

    if not args.consent:
        raise SystemExit("Refusing real-voice recording without --consent confirming speaker permission.")
    if args.seconds <= 0 or args.seconds > 120:
        raise SystemExit("--seconds must be between 0 and 120")
    # Audio libraries load after argument checks so --help works without the runtime venv.
    import numpy as np
    import sounddevice as sd
    import soundfile as sf

    transcript = (SKILL_DIR / "assets" / "sample_text.txt").read_text(encoding="utf-8").strip()
    device = int(args.device) if args.device and args.device.isdigit() else args.device
    selected = sd.query_devices(device, "input") if device is not None else sd.query_devices(kind="input")

    print(f"voice={args.voice}")
    print(f"input_device={selected['name']}")
    print(f"record_seconds={args.seconds}")
    print("Read this text exactly:")
    print(transcript)
    for remaining in range(args.delay, 0, -1):
        print(f"recording_starts_in={remaining}", flush=True)
        time.sleep(1)

    print("recording_started", flush=True)
    frames = int(args.seconds * SAMPLE_RATE)
    audio = sd.rec(frames, samplerate=SAMPLE_RATE, channels=1, dtype="float32", device=device)
    sd.wait()
    audio = np.asarray(audio).reshape(-1)
    peak = float(np.max(np.abs(audio))) if len(audio) else 0.0
    rms = float(np.sqrt(np.mean(np.square(audio)))) if len(audio) else 0.0
    if peak <= 0.001 or rms <= 0.0001:
        raise SystemExit(f"Recording is silent or too quiet: peak={peak:.6f} rms={rms:.6f}")
    try:
        # Same checks as import-voice and the UI: too-quiet rejection, edge-silence trim, peak normalise.
        audio = prepare_reference(audio, SAMPLE_RATE)
    except ReferenceAudioError as exc:
        raise SystemExit(f"Recording not saved: {exc}") from None

    folder = voices_root() / args.voice
    folder.mkdir(parents=True, exist_ok=True)
    wav_path = folder / "ref_voice.wav"
    sf.write(wav_path, audio, SAMPLE_RATE)
    (folder / "prompt.txt").write_text(transcript + "\n", encoding="utf-8")

    print("recording_saved")
    print(f"profile={folder.resolve()}")
    print(f"audio={wav_path.resolve()}")
    print(f"peak={peak:.6f}")
    print(f"rms={rms:.6f}")
    print(f"saved_seconds={len(audio) / SAMPLE_RATE:.1f}")


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_SCRIPTS_RECORD_CLI_PY_93ECB8D4BA
chmod +x "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/record_cli.py"

# voxcpm2-voice-cloner/scripts/record_ui.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/record_ui.py")"
cat > "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/record_ui.py" <<'AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_SCRIPTS_RECORD_UI_PY_6B389EF7CC'
#!/usr/bin/env python3
"""Local-only Gradio UI for authorized VoxCPM2 reference recording/import."""

from __future__ import annotations

import argparse
import os
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from profile_audio import SAMPLE_RATE, ReferenceAudioError, prepare_reference_with_notes  # noqa: E402

SKILL_DIR = Path(__file__).resolve().parent.parent
gr = np = sd = sf = None  # loaded by load_deps() so --help works without the runtime venv


def load_deps() -> None:
    global gr, np, sd, sf
    import gradio as gr
    import numpy as np
    import sounddevice as sd
    import soundfile as sf


def runtime_home() -> Path:
    return Path(os.environ.get("VOXCPM2_HOME", Path.home() / ".codex" / "voxcpm2-voice-cloner")).expanduser()


def voices_root() -> Path:
    return Path(os.environ.get("VOXCPM2_VOICES_DIR", runtime_home() / "voices")).expanduser()


def recordings_root() -> Path:
    return Path(os.environ.get("VOXCPM2_RECORDINGS_DIR", runtime_home() / "recordings")).expanduser()


def safe_name(value: str) -> str:
    name = value.strip()
    if not name or name in {".", ".."} or "/" in name or "\\" in name or "\x00" in name:
        raise ValueError("聲音名稱只能是一個安全的資料夾名稱")
    return name


def input_devices() -> list[str]:
    """Return backend-visible microphones for the In-App Browser UI."""
    devices: list[str] = []
    for index, device in enumerate(sd.query_devices()):
        if int(device["max_input_channels"]) > 0:
            devices.append(f"{index}: {device['name']}")
    return devices


def default_input_device(choices: list[str]) -> str | None:
    if not choices:
        return None
    try:
        default_name = str(sd.query_devices(kind="input")["name"])
    except Exception:
        return choices[0]
    return next((choice for choice in choices if choice.split(": ", 1)[-1] == default_name), choices[0])


def refresh_devices():
    choices = input_devices()
    return gr.Dropdown(
        choices=choices,
        value=default_input_device(choices),
        label="本機麥克風",
    ), ("✅ 已重新抓取本機麥克風。" if choices else "❌ 本機後端找不到可用麥克風。")


def record_from_backend(seconds: float, device_choice: str | None, consent: bool):
    """Record through local Python instead of browser media APIs."""
    if not consent:
        yield "❌ 錄音前請先確認你擁有此聲音或已取得說話者明確授權。", None
        return
    if not device_choice:
        yield "❌ 請先按「重新抓取麥克風」並選擇本機麥克風。", None
        return
    try:
        duration = float(seconds)
        if duration < 5 or duration > 120:
            raise ValueError
        device_index = int(device_choice.split(":", 1)[0])
    except (TypeError, ValueError):
        yield "❌ 錄音秒數必須介於 5 到 120 秒，且麥克風選擇必須有效。", None
        return

    for remaining in range(3, 0, -1):
        yield f"🎤 {remaining} 秒後開始錄音，請準備朗讀逐字稿。", None
        time.sleep(1)
    yield f"🔴 錄音中，請朗讀逐字稿（{duration:g} 秒）…", None

    try:
        frames = int(duration * SAMPLE_RATE)
        captured = sd.rec(
            frames,
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32",
            device=device_index,
        )
        sd.wait()
    except Exception as exc:
        yield f"❌ 本機錄音失敗：{type(exc).__name__}: {exc}", None
        return

    captured = np.asarray(captured).reshape(-1)
    peak = float(np.max(np.abs(captured))) if len(captured) else 0.0
    rms = float(np.sqrt(np.mean(np.square(captured)))) if len(captured) else 0.0
    if peak <= 0.001 or rms <= 0.0001:
        yield f"❌ 錄音為靜音或音量過低（peak={peak:.4f}, rms={rms:.4f}）。", None
        return

    temp_dir = recordings_root()
    temp_dir.mkdir(parents=True, exist_ok=True)
    temp_path = temp_dir / f"recording-{uuid.uuid4().hex}.wav"
    sf.write(temp_path, captured.astype("float32"), SAMPLE_RATE)
    yield f"✅ 錄音完成（peak={peak:.4f}, rms={rms:.4f}），請先預覽，再儲存 Profile。", str(temp_path)


def save_recording(audio_path: str | None, voice_name: str, transcript: str, consent: bool):
    if not consent:
        return "❌ 請確認你擁有此聲音或已取得說話者明確授權。", None
    if not audio_path:
        return "❌ 請先錄音或上傳音檔。", None
    try:
        name = safe_name(voice_name)
    except ValueError as exc:
        return f"❌ {exc}", None
    text = transcript.strip()
    if not text:
        return "❌ 逐字稿不可空白，且必須與參考音訊完全相符。", None
    audio, sample_rate = sf.read(audio_path)
    try:
        audio, notes = prepare_reference_with_notes(audio, sample_rate)
    except ReferenceAudioError as exc:
        return f"❌ 參考音不能用：{exc}", None
    folder = voices_root() / name
    folder.mkdir(parents=True, exist_ok=True)
    wav_path = folder / "ref_voice.wav"
    sf.write(wav_path, audio, SAMPLE_RATE)
    (folder / "prompt.txt").write_text(text + "\n", encoding="utf-8")
    warn = "".join(f"\n⚠️ {note}" for note in notes)
    return f"✅ 已儲存授權聲音：{folder.resolve()}{warn}", str(wav_path)


def build_ui():
    default_text = (SKILL_DIR / "assets" / "sample_text.txt").read_text(encoding="utf-8").strip()
    devices = input_devices()
    with gr.Blocks(title="VoxCPM2 授權聲音錄製") as app:
        gr.Markdown("# VoxCPM2 授權聲音錄製\n僅可錄製自己的聲音，或已取得說話者明確授權的聲音。")
        voice = gr.Textbox(label="聲音名稱")
        transcript = gr.Textbox(label="精確逐字稿", value=default_text, lines=6)
        consent = gr.Checkbox(label="我確認擁有此聲音或已取得說話者明確授權")
        gr.Markdown("## In-App Browser 本機錄音\n錄音由本機後端擷取，不依賴瀏覽器的麥克風裝置清單。")
        with gr.Row():
            device = gr.Dropdown(
                choices=devices,
                value=default_input_device(devices),
                label="本機麥克風",
            )
            refresh = gr.Button("重新抓取麥克風")
        seconds = gr.Slider(5, 120, value=20, step=1, label="錄音秒數")
        record = gr.Button("開始本機錄音", variant="secondary")
        audio = gr.Audio(label="錄音預覽／上傳既有音檔", type="filepath", sources=["upload"])
        save = gr.Button("儲存授權聲音", variant="primary")
        result = gr.Textbox(label="結果", interactive=False)
        preview = gr.Audio(label="已儲存 Profile 預覽", interactive=False)
        refresh.click(refresh_devices, [], [device, result])
        record.click(record_from_backend, [seconds, device, consent], [result, audio])
        save.click(save_recording, [audio, voice, transcript, consent], [result, preview])
    return app


def main() -> None:
    parser = argparse.ArgumentParser(description="Local-only recording UI for an authorized VoxCPM2 voice profile")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=7860)
    args = parser.parse_args()
    if args.host not in {"127.0.0.1", "localhost", "::1"}:
        raise SystemExit("recording UI must bind to a loopback address")
    load_deps()
    home = runtime_home()
    recordings = recordings_root()
    voices = voices_root()
    recordings.mkdir(parents=True, exist_ok=True)
    voices.mkdir(parents=True, exist_ok=True)
    build_ui().launch(
        server_name=args.host,
        server_port=args.port,
        share=False,
        allowed_paths=[str(recordings), str(voices)],
    )


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_SCRIPTS_RECORD_UI_PY_6B389EF7CC
chmod +x "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/record_ui.py"

# voxcpm2-voice-cloner/scripts/setup_runtime.sh
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/setup_runtime.sh")"
cat > "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/setup_runtime.sh" <<'AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_SCRIPTS_SETUP_RUNTIME_SH_C1963A1830'
#!/usr/bin/env bash
set -euo pipefail

RUNTIME_HOME="${VOXCPM2_HOME:-$HOME/.codex/voxcpm2-voice-cloner}"
VENV="$RUNTIME_HOME/.venv"

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is required. On macOS install it with: brew install uv" >&2
  exit 1
fi

mkdir -p "$RUNTIME_HOME/voices" "$RUNTIME_HOME/output"

if [ ! -x "$VENV/bin/python" ]; then
  # Python 3.12 is the newest interpreter VoxCPM2 officially supports (3.10-3.12), not a pin.
  uv venv --python 3.12 "$VENV"
fi

uv pip install --upgrade --python "$VENV/bin/python" \
  "numpy<2.5.0" \
  "six" \
  "brotli" \
  "voxcpm" \
  "gradio>=5,<7" \
  "sounddevice>=0.5,<1" \
  "soundfile>=0.13,<1" \
  "resampy>=0.4,<1"

uv pip check --python "$VENV/bin/python"

"$VENV/bin/python" -c 'import gradio, soundfile, torch, voxcpm; print("runtime_ok"); print("torch", torch.__version__); print("mps", bool(getattr(torch.backends, "mps", None) and torch.backends.mps.is_available()))'

echo "runtime_home=$RUNTIME_HOME"
echo "python=$VENV/bin/python"
echo "Model weights are downloaded only when generation first runs."
AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_SCRIPTS_SETUP_RUNTIME_SH_C1963A1830
chmod +x "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/setup_runtime.sh"

# voxcpm2-voice-cloner/scripts/voice_cloner.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/voice_cloner.py")"
cat > "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/voice_cloner.py" <<'AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_SCRIPTS_VOICE_CLONER_PY_57610C391A'
#!/usr/bin/env python3
"""Cross-agent VoxCPM2 voice profile and synthesis wrapper."""

from __future__ import annotations

# Monkeypatch linecache.getlines to bypass PyTorch/UV virtual environment file loading errors
import linecache
_old_getlines = linecache.getlines
def _patched_getlines(filename, module_globals=None):
    lines = _old_getlines(filename, module_globals)
    if not lines and filename and not filename.startswith('<') and not filename.endswith('>'):
        try:
            with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                lines = content.splitlines(keepends=True)
                linecache.cache[filename] = (len(lines), None, lines, filename)
        except Exception:
            pass
    return lines
linecache.getlines = _patched_getlines

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from profile_audio import ReferenceAudioError, check_generated, prepare_reference  # noqa: E402

# Official VoxCPM accepts auto, cpu, mps, cuda and cuda:N. xpu is accepted here for runtimes patched for
# Intel Arc (the upstream Windows patch); an unpatched runtime rejects it and load_model explains why.
# ASCII digits only (no full-width or other scripts), no leading zero, index 0-63.
DEVICE_PATTERN = re.compile(r"(?:auto|cpu|mps|xpu|cuda(?::(?P<index>0|[1-9][0-9]?))?)", re.ASCII)
MAX_CUDA_INDEX = 63
DEVICE_HELP = "auto (default: CUDA, then MPS, then CPU), cpu, mps, cuda, cuda:N (N 0-63), or xpu (patched runtimes only)"
GENDER_WORDS = {"female": "成年女性聲音", "male": "成年男性聲音"}
# Same reading as voice-reply's load_breeze_profile: hand-edited profiles may say 女 or " Male ".
GENDER_ALIASES = {"女": "female", "女性": "female", "女聲": "female", "男": "male", "男性": "male", "男聲": "male"}


def normalise_gender(value) -> str:
    gender = str(value or "").strip().lower()
    return GENDER_ALIASES.get(gender, gender)
# Person words that fix a gender. Whether one fixes the *speaker* depends on its role in the sentence
# (see speaker_genders): 「跟爸爸撒嬌的女兒」 is a daughter speaking to her father.
SPEAKER_TITLES = {
    "female": ("老奶奶", "老婆婆", "奶奶", "外婆", "婆婆", "阿嬤", "阿姨", "姑姑", "嬸嬸", "舅媽", "媽媽", "母親",
               "姊姊", "姐姐", "妹妹", "女兒", "孫女", "太太", "妻子", "老婆", "媳婦", "新娘", "女士",
               "小姐", "少女", "女孩", "女生", "女人", "公主", "皇后", "女王",
               "grandmother", "grandma", "granddaughter", "mother", "mom", "aunt", "sister", "daughter",
               "wife", "bride", "queen", "princess", "lady", "girl", "woman", "women"),
    "male": ("老爺爺", "老公公", "爺爺", "外公", "阿公", "公公", "叔叔", "伯伯", "舅舅", "姑丈", "爸爸", "父親",
             "哥哥", "弟弟", "兒子", "孫子", "先生", "丈夫", "老公", "女婿", "新郎", "少年", "男孩",
             "男生", "男人", "王子", "國王",
             "grandfather", "grandpa", "grandson", "father", "dad", "uncle", "brother", "son", "sons",
             "husband", "groom", "king", "prince", "gentleman", "boy", "man", "men"),
}
# A person word right after one of these is someone the speaker talks to or about, not the speaker:
# 跟爸爸、對女兒、叫先生、被媽媽、念給孫子 ... 「和」「與」「像」「學」 are left out on purpose, because
# 「媽媽和女兒」 may be two speakers and 「學媽媽說話」 says little about the speaker's own voice.
LISTENER_BEFORE_ZH = re.compile(r"(?:跟|對|向|朝|給|叫|喊|替|幫|為|陪|哄|問|找|教|罵|勸|求|催|被|讓|等|想念|思念)"
                                r"(?:著|自己|他|她|我|你|們|的)*$")
# English: "to his daughter", "with her mom", "and her sons" are someone else. "of", "my", "your" and
# "our" are not markers: "the voice of an old king" and "my grandmother's voice" name the speaker.
LISTENER_BEFORE_EN = re.compile(r"(?<![a-z])(?:to|with|at|for|about|from|by|towards?|his|her|their)\s+"
                                r"(?:(?:his|her|their|a|an|the|little|old|young|dear)\s+)*$")
# Possessives: a person word followed by 的 (or English 's) owns what follows, so it is not the speaker
# (「爸爸的朋友」, 「王先生的太太」, "the king's daughter") - unless what follows, up to the next person word
# or clause break, is the voice itself (「我奶奶的聲音」, 「老奶奶的口吻對孫子說話」, "my grandmother's
# warm voice"). "women's" / "men's" are category words ("women's choir leader") and name the speaker.
CLAUSE_BREAK = re.compile(r"[，,。.；;：:！!？?、\n]")
POSSESSIVE_AFTER = re.compile(r"的|'s(?![a-z])|’s(?![a-z])|s'(?![a-z])")
VOICE_NOUNS = re.compile(r"聲音|嗓音|聲線|音色|口吻|口氣|語氣|語調|腔調|說話|講話|(?<![a-z])(?:voice|tone|accent|way of speaking|speech)(?![a-z])",
                         re.IGNORECASE)
CATEGORY_POSSESSIVES = {"women", "men"}
# Negation that modifies the person word itself (「不是老奶奶」, 「不要像媽媽」, "not a girl"): that person is
# who the speaker is not, so it is never the speaker. Negation of anything else (「不要太快」, "no background
# music", "not angry") changes nothing.
NEGATED_BEFORE_ZH = re.compile(r"(?:不是|不要|不像|不用|而非|並非|別用|別像|別是)(?:像|是|用|個|位|一個|一位|那種|那個)*$")
NEGATED_BEFORE_EN = re.compile(r"(?<![a-z])(?:not|no|never|isn't|aren't|without|rather than)\s+"
                               r"(?:(?:a|an|the|like|some|any)\s+)*$")
# Any mention of a gender; only decides whether to warn and add the gender prefix. 「公」 alone is not
# here (公主、公司、公園); the 公 titles are matched as whole words in SPEAKER_TITLES.
GENDER_MENTIONS = {
    "female": re.compile(r"女|奶奶|婆|姨|嬸|媽|母|姊|姐|妹|妻|太太|公主|皇后|新娘|媳婦|(?<![a-z])(?:female|woman|women|girl|lady|grandmother|grandma|mother|mom|aunt|sister|daughter|wife|bride|queen|princess)(?![a-z])", re.IGNORECASE),
    "male": re.compile(r"男|爺|外公|阿公|公公|老公|叔|伯|舅|爸|父|哥|弟|兒子|孫子|丈夫|先生|女婿|新郎|少年|王子|國王|(?<![a-z])(?:male|man|men|boy|gentleman|grandfather|grandpa|father|dad|uncle|brother|son|husband|groom|king|prince)(?![a-z])", re.IGNORECASE),
}


def device_value(value: str) -> str:
    device = value.strip().lower()
    match = DEVICE_PATTERN.fullmatch(device)
    if not match or (match.group("index") and int(match.group("index")) > MAX_CUDA_INDEX):
        raise argparse.ArgumentTypeError(f"unsupported device {value!r}; use {DEVICE_HELP}")
    return device


def expected_auto_device(torch) -> str:
    """What official VoxCPM picks for --device auto (model/utils.py auto_select_device): CUDA, MPS, CPU."""
    if torch.cuda.is_available():
        return "cuda"
    mps = getattr(torch.backends, "mps", None)
    if mps is not None and mps.is_available():
        return "mps"
    return "cpu"


def runtime_home() -> Path:
    return Path(os.environ.get("VOXCPM2_HOME", Path.home() / ".codex" / "voxcpm2-voice-cloner")).expanduser()


def voices_root() -> Path:
    return Path(os.environ.get("VOXCPM2_VOICES_DIR", runtime_home() / "voices")).expanduser()


def output_root() -> Path:
    return Path(os.environ.get("VOXCPM2_OUTPUT_DIR", runtime_home() / "output")).expanduser()


def safe_voice_name(value: str) -> str:
    name = value.strip()
    if not name or name in {".", ".."} or "/" in name or "\\" in name or "\x00" in name:
        raise argparse.ArgumentTypeError("voice name must be one directory-safe name")
    return name


def require_consent(args: argparse.Namespace) -> None:
    if not getattr(args, "consent", False):
        raise SystemExit("Refusing real-voice operation without --consent confirming speaker permission.")


def profile_dir(name: str) -> Path:
    return voices_root() / safe_voice_name(name)


def resolve_profile(name: str) -> tuple[Path, str]:
    folder = profile_dir(name)
    audio = folder / "ref_voice.wav"
    prompt = folder / "prompt.txt"
    if not audio.is_file() or not prompt.is_file():
        raise SystemExit(f"Incomplete voice profile: {folder}")
    text = prompt.read_text(encoding="utf-8").strip()
    if not text:
        raise SystemExit(f"Empty transcript: {prompt}")
    return audio, text


def require_text(value: str, label: str = "--text") -> str:
    text = (value or "").strip()
    if not text:
        raise SystemExit(f"{label} cannot be empty")
    return text


def warn_if_committable(destination: Path) -> None:
    """Warn when the output lands in a Git work tree and no .gitignore rule covers it.

    Generated speech is personal voice data; a project folder such as 100_Todo/projects/ is often inside a
    repo. Outside a repo, or without git, nothing is printed.
    """
    import subprocess

    destination = Path(os.path.abspath(os.path.expanduser(str(destination))))
    folder = destination.parent
    while not folder.is_dir() and folder != folder.parent:
        folder = folder.parent
    try:
        top = subprocess.run(["git", "-C", str(folder), "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, timeout=10)
        if top.returncode != 0:
            return
        check = subprocess.run(["git", "-C", str(folder), "check-ignore", "-q", str(destination)],
                               capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return
    if check.returncode == 1:
        print(f"WARN: {destination} is inside the Git repo {top.stdout.strip()} and no .gitignore rule covers it; "
              "add an audio rule (for example *.wav) before committing, unless publishing this file is intended.",
              file=sys.stderr)


def write_generated(model, wav, destination: Path, started: float) -> None:
    import soundfile as sf

    sample_rate = model.tts_model.sample_rate
    try:
        duration = check_generated(wav, sample_rate)
    except ReferenceAudioError as exc:
        raise SystemExit(f"Generation failed: {exc}") from None
    warn_if_committable(destination)
    sf.write(destination, wav, sample_rate)
    elapsed = time.time() - started
    print(f"generated_seconds={duration:.2f} elapsed_seconds={elapsed:.1f} rtf={elapsed / duration:.2f}", file=sys.stderr)
    print(destination)


def output_path(value: str | None, default_name: str) -> Path:
    path = Path(value).expanduser() if value else output_root() / default_name
    path.parent.mkdir(parents=True, exist_ok=True)
    return path.resolve()


def load_model(device: str):
    model_cache = runtime_home() / "model-cache"
    model_cache.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("HF_HOME", str(model_cache))
    from voxcpm import VoxCPM

    print(f"Loading openbmb/VoxCPM2 on device={device}; first use may download several GB.")
    start = time.time()
    try:
        model = VoxCPM.from_pretrained(
            "openbmb/VoxCPM2",
            load_denoiser=False,
            device=device,
            optimize=False,
        )
    except ValueError as exc:
        if "device" not in str(exc).lower():
            raise
        hint = (" The official runtime has no Intel XPU support; xpu works only with a runtime patched for it."
                if device == "xpu" else "")
        raise SystemExit(f"Device {device!r} cannot be used: {exc}{hint} Retry with --device auto.") from None
    print(f"model_loaded_seconds={time.time() - start:.1f}")
    return model


def cmd_doctor(_: argparse.Namespace) -> None:
    import torch
    import voxcpm

    home = runtime_home()
    home.mkdir(parents=True, exist_ok=True)
    print(f"python={sys.executable}")
    print(f"runtime_home={home}")
    print(f"voices_root={voices_root()}")
    print(f"output_root={output_root()}")
    print(f"voxcpm={getattr(voxcpm, '__version__', 'installed')}")
    print(f"torch={torch.__version__}")
    print(f"cuda={torch.cuda.is_available()}")
    print(f"mps={bool(getattr(torch.backends, 'mps', None) and torch.backends.mps.is_available())}")
    auto = expected_auto_device(torch)
    print(f"auto_device={auto}")
    if auto == "mps":
        print(f"mps_dtype={os.environ.get('VOXCPM_MPS_DTYPE') or 'float32 (official default on MPS)'}")


def cmd_list(_: argparse.Namespace) -> None:
    root = voices_root()
    if not root.exists():
        print("No voice profiles.")
        return
    names = [p.name for p in root.iterdir() if p.is_dir() and (p / "ref_voice.wav").is_file() and (p / "prompt.txt").is_file()]
    if not names:
        print("No voice profiles.")
        return
    for name in sorted(names):
        print(name)


def cmd_import_voice(args: argparse.Namespace) -> None:
    require_consent(args)
    import soundfile as sf

    source = Path(args.audio).expanduser().resolve()
    prompt_source = Path(args.prompt_file).expanduser().resolve()
    if not source.is_file() or not prompt_source.is_file():
        raise SystemExit("audio and prompt file must both exist")
    prompt = prompt_source.read_text(encoding="utf-8").strip()
    if not prompt:
        raise SystemExit("prompt transcript cannot be empty")
    audio, sample_rate = sf.read(source)
    try:
        audio = prepare_reference(audio, sample_rate)
    except ReferenceAudioError as exc:
        raise SystemExit(str(exc)) from None
    folder = profile_dir(args.voice)
    folder.mkdir(parents=True, exist_ok=True)
    sf.write(folder / "ref_voice.wav", audio, 16000)
    (folder / "prompt.txt").write_text(prompt + "\n", encoding="utf-8")
    print(folder.resolve())


def cmd_mark_local(args: argparse.Namespace) -> None:
    """Let voice-reply use this profile for local clones only (no Breeze Blue voice_id needed).

    Writes "gender" and "local_clone_consent": true into the profile's breeze_voice.json, keeping every
    other key (a Breeze Blue voice_id stays as it is). voice-reply then treats a file without voice_id
    as a local-only profile: Ming -> BreezyVoice -> VoxCPM2 -> stop, never the cloud clone.
    """
    require_consent(args)
    resolve_profile(args.voice)
    path = profile_dir(args.voice) / "breeze_voice.json"
    data = {}
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            raise SystemExit(f"{path} is not valid JSON; fix it by hand first") from None
        except OSError as exc:
            raise SystemExit(f"cannot read {path}: {exc.strerror or type(exc).__name__}; fix it by hand first") from None
        if not isinstance(data, dict):
            raise SystemExit(f"{path} must hold a JSON object")
    old_gender = normalise_gender(data.get("gender"))
    if old_gender and old_gender != args.voice_gender:
        raise SystemExit(f"{path} already says gender={old_gender}; it is the speaker's own voice, so fix it by hand if it is wrong")
    data["gender"] = args.voice_gender
    data["local_clone_consent"] = True
    try:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except OSError as exc:
        raise SystemExit(f"cannot write {path}: {exc.strerror or type(exc).__name__}") from None
    kind = "Breeze Blue clone kept" if str(data.get("voice_id") or "").strip() else "local-only profile"
    print(f"{path} ({kind})")


def cmd_clone(args: argparse.Namespace) -> None:
    require_consent(args)
    text = require_text(args.text)
    audio, prompt = resolve_profile(args.voice)
    model = load_model(args.device)
    started = time.time()
    wav = model.generate(
        text=text,
        prompt_wav_path=str(audio),
        prompt_text=prompt,
        reference_wav_path=str(audio),
        cfg_value=args.cfg,
        inference_timesteps=args.steps,
        max_len=args.max_len,
    )
    write_generated(model, wav, output_path(args.output, f"{args.voice}-clone.wav"), started)


def title_hits(desc: str) -> list[tuple[int, int, str]]:
    """Person words in the description as (start, end, gender), longest match first, no overlaps."""
    lowered = desc.lower()
    words = sorted(((w, g) for g, ws in SPEAKER_TITLES.items() for w in ws), key=lambda item: -len(item[0]))
    taken = [False] * len(desc)
    hits = []
    for word, gender in words:
        pattern = rf"(?<![a-z]){re.escape(word)}(?![a-z])" if word.isascii() else re.escape(word)
        for match in re.finditer(pattern, lowered):
            start, end = match.span()
            if any(taken[start:end]):
                continue
            taken[start:end] = [True] * (end - start)
            hits.append((start, end, gender))
    return sorted(hits)


def speaker_genders(desc: str) -> tuple[set[str], set[str]]:
    """Genders of the person words that name the speaker, and of those that name a listener or someone mentioned."""
    speakers, mentioned = set(), set()
    lowered = desc.lower()
    hits = title_hits(desc)
    for index, (start, end, gender) in enumerate(hits):
        before = lowered[:start]
        not_speaker = bool(LISTENER_BEFORE_ZH.search(before) or LISTENER_BEFORE_EN.search(before)
                           or NEGATED_BEFORE_ZH.search(before) or NEGATED_BEFORE_EN.search(before))
        owner = POSSESSIVE_AFTER.match(lowered, end)
        if not not_speaker and owner and lowered[start:end] not in CATEGORY_POSSESSIVES:
            # What it owns runs to the next person word or clause break.
            stop = hits[index + 1][0] if index + 1 < len(hits) else len(desc)
            owned = desc[owner.end():stop]
            brk = CLAUSE_BREAK.search(owned)
            owned = owned[:brk.start()] if brk else owned
            # 「媽媽的，」 (nothing owned) or the voice itself: the speaker; anything else: the owner.
            not_speaker = bool(owned.strip()) and not VOICE_NOUNS.search(owned) or (
                not owned.strip() and not brk and index + 1 < len(hits))
        (mentioned if not_speaker else speakers).add(gender)
    return speakers, mentioned


def design_prompt(description: str, gender: str, text: str) -> str:
    """Build the official "(description)text" voice-design prompt with the gender stated.

    Conservative: it stops only when the speaker is clearly the other gender, that is a person word of
    the other gender names the speaker and none of the requested gender does. A listener, an owner or
    someone mentioned (「跟爸爸撒嬌的女兒」, 「叫先生吃飯」, 「爸爸的朋友」), a negated person or gender
    (「不要女聲」, 「不是奶奶的聲音」) or an unclear speaker only prints a WARN line; the requested gender
    then goes at the front of the description. A negation of something else (「不要太快」) changes nothing.
    """
    desc = require_text(description, "--description")
    other = "male" if gender == "female" else "female"
    speakers, _ = speaker_genders(desc)
    if other in speakers and gender not in speakers:
        raise SystemExit(f"--description names a {other} speaker but --voice-gender is {gender}")
    other_mention = bool(GENDER_MENTIONS[other].search(desc))
    same_mention = bool(GENDER_MENTIONS[gender].search(desc))
    if other_mention:
        print(f"WARN: --description also mentions the {other} gender; the prompt starts with "
              f"「{GENDER_WORDS[gender]}」 - check that the speaker is {gender}", file=sys.stderr)
    if other_mention or not same_mention:
        desc = f"{GENDER_WORDS[gender]}，{desc}"
    return f"({desc}){require_text(text)}"


def cmd_design(args: argparse.Namespace) -> None:
    text = design_prompt(args.description, args.voice_gender, args.text)
    model = load_model(args.device)
    started = time.time()
    wav = model.generate(
        text=text,
        cfg_value=args.cfg,
        inference_timesteps=args.steps,
        max_len=args.max_len,
    )
    write_generated(model, wav, output_path(args.output, "designed-voice.wav"), started)


def cmd_dialogue(args: argparse.Namespace) -> None:
    require_consent(args)
    import numpy as np

    script_path = Path(args.script).expanduser().resolve()
    rows = json.loads(script_path.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not rows:
        raise SystemExit("dialogue JSON must be a non-empty list")
    parsed: list[tuple[str, str]] = []
    for index, row in enumerate(rows, 1):
        if not isinstance(row, dict) or not str(row.get("voice") or "").strip() or not str(row.get("text") or "").strip():
            raise SystemExit(f"dialogue row {index} requires voice and text")
        try:
            name = safe_voice_name(str(row["voice"]))
        except argparse.ArgumentTypeError as exc:
            raise SystemExit(f"dialogue row {index}: {exc}") from None
        parsed.append((name, str(row["text"]).strip()))
    # Check every profile before the multi-minute model load, so a missing voice fails fast.
    profiles = {name: resolve_profile(name) for name, _ in parsed}
    model = load_model(args.device)
    started = time.time()
    clips = []
    sample_rate = model.tts_model.sample_rate
    for index, (name, text) in enumerate(parsed, 1):
        audio, prompt = profiles[name]
        print(f"[{index}/{len(parsed)}] {name}: {text}")
        wav = model.generate(
            text=text,
            prompt_wav_path=str(audio),
            prompt_text=prompt,
            reference_wav_path=str(audio),
            cfg_value=args.cfg,
            inference_timesteps=args.steps,
            max_len=args.max_len,
        )
        try:
            check_generated(wav, sample_rate)
        except ReferenceAudioError as exc:
            raise SystemExit(f"Generation failed at dialogue row {index}: {exc}") from None
        clips.extend([wav, np.zeros(int(args.pause * sample_rate), dtype=wav.dtype)])
    write_generated(model, np.concatenate(clips), output_path(args.output, "dialogue.wav"), started)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Authorized local VoxCPM2 voice cloning")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor").set_defaults(func=cmd_doctor)
    sub.add_parser("list").set_defaults(func=cmd_list)

    importer = sub.add_parser("import-voice")
    importer.add_argument("--voice", required=True, type=safe_voice_name)
    importer.add_argument("--audio", required=True)
    importer.add_argument("--prompt-file", required=True)
    importer.add_argument("--consent", action="store_true")
    importer.set_defaults(func=cmd_import_voice)

    marker = sub.add_parser("mark-local", help="let voice-reply clone this profile on this machine only")
    marker.add_argument("--voice", required=True, type=safe_voice_name)
    marker.add_argument("--voice-gender", required=True, choices=sorted(GENDER_WORDS))
    marker.add_argument("--consent", action="store_true")
    marker.set_defaults(func=cmd_mark_local)

    for name in ("clone", "design", "dialogue"):
        command = sub.add_parser(name)
        command.add_argument("--device", default="auto", type=device_value, help=DEVICE_HELP)
        command.add_argument("--cfg", type=float, default=2.0)
        command.add_argument("--steps", type=int, default=10)
        command.add_argument("--max-len", type=int, default=4096)
        command.add_argument("--output")
        if name == "clone":
            command.add_argument("--voice", required=True, type=safe_voice_name)
            command.add_argument("--text", required=True)
            command.add_argument("--consent", action="store_true")
            command.set_defaults(func=cmd_clone)
        elif name == "design":
            command.add_argument("--description", required=True)
            command.add_argument("--voice-gender", required=True, choices=sorted(GENDER_WORDS),
                                 help="required: the designed voice's gender must be known before synthesis")
            command.add_argument("--text", required=True)
            command.set_defaults(func=cmd_design)
        else:
            command.add_argument("--script", required=True)
            command.add_argument("--pause", type=float, default=0.4)
            command.add_argument("--consent", action="store_true")
            command.set_defaults(func=cmd_dialogue)
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_SCRIPTS_VOICE_CLONER_PY_57610C391A
chmod +x "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/voice_cloner.py"

# voxcpm2-voice-cloner/tests/test_profile_audio.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/tests/test_profile_audio.py")"
cat > "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/tests/test_profile_audio.py" <<'AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_TESTS_TEST_PROFILE_AUDIO_PY_0DCC1E9445'
import contextlib
import io
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import profile_audio as pa  # noqa: E402

SR = pa.SAMPLE_RATE


def tone(seconds, amp=0.5, freq=220.0):
    t = np.arange(int(seconds * SR)) / SR
    return amp * np.sin(2 * np.pi * freq * t)


class PrepareReferenceTests(unittest.TestCase):
    def test_normalises_to_target_peak_and_float32(self):
        out = pa.prepare_reference(tone(4, amp=0.2), SR)
        self.assertEqual(out.dtype, np.float32)
        self.assertAlmostEqual(float(np.max(np.abs(out))), pa.TARGET_PEAK, places=4)

    def test_stereo_becomes_mono(self):
        mono = tone(4)
        out = pa.prepare_reference(np.stack([mono, mono], axis=1), SR)
        self.assertEqual(out.ndim, 1)

    def test_rejects_empty(self):
        with self.assertRaises(pa.ReferenceAudioError):
            pa.prepare_reference(np.zeros(0), SR)

    def test_rejects_digital_silence(self):
        with self.assertRaises(pa.ReferenceAudioError):
            pa.prepare_reference(np.zeros(SR * 5), SR)

    def test_rejects_too_quiet_instead_of_amplifying_noise(self):
        with self.assertRaisesRegex(pa.ReferenceAudioError, "too quiet"):
            pa.prepare_reference(tone(5, amp=0.005), SR)

    def test_accepts_exactly_min_peak(self):
        out = pa.prepare_reference(tone(4, amp=pa.MIN_PEAK + 1e-4), SR)
        self.assertGreater(out.size, 0)

    def test_rejects_nan(self):
        data = tone(4)
        data[100] = np.nan
        with self.assertRaises(pa.ReferenceAudioError):
            pa.prepare_reference(data, SR)

    def test_trims_long_trailing_and_leading_silence(self):
        data = np.concatenate([np.zeros(SR * 2), tone(4), np.zeros(SR * 8)])
        out = pa.prepare_reference(data, SR)
        seconds = out.size / SR
        self.assertGreater(seconds, 4.0)
        self.assertLess(seconds, 4.0 + 2 * pa.KEEP_PAD_SECONDS + 0.05)

    def test_keeps_internal_pauses(self):
        data = np.concatenate([tone(2), np.zeros(SR), tone(2)])
        out = pa.prepare_reference(data, SR)
        self.assertGreaterEqual(out.size / SR, 5.0 - 0.05)

    def test_rejects_too_short_speech_after_trim(self):
        data = np.concatenate([tone(1.0), np.zeros(SR * 10)])
        with self.assertRaisesRegex(pa.ReferenceAudioError, "at least"):
            pa.prepare_reference(data, SR)

    def test_low_background_noise_is_trimmed_at_edges(self):
        rng = np.random.default_rng(0)
        noise = rng.normal(0, 0.0005, SR * 6)
        data = np.concatenate([noise[: SR * 3], tone(4, amp=0.5), noise[SR * 3 :]])
        out = pa.prepare_reference(data, SR)
        self.assertLess(out.size / SR, 5.0)

    def test_resample_skips_when_rate_matches(self):
        data = tone(1)
        self.assertIs(pa.resample(data, SR), data)


class NoiseWarningTests(unittest.TestCase):
    def test_noise_above_threshold_warns(self):
        rng = np.random.default_rng(1)
        noise_rms = 0.5 * 10 ** (-34 / 20)
        data = np.concatenate([tone(4, amp=0.5), rng.normal(0, noise_rms, SR * 10)])
        out, notes = pa.prepare_reference_with_notes(data, SR)
        self.assertGreater(out.size / SR, 13.0)  # trim could not remove the noise
        self.assertEqual(len(notes), 1)
        self.assertIn("quieter room", notes[0])

    def test_prepare_reference_prints_warn(self):
        rng = np.random.default_rng(2)
        data = np.concatenate([tone(4, amp=0.5), rng.normal(0, 0.01, SR * 10)])
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            pa.prepare_reference(data, SR)
        self.assertIn("WARN:", err.getvalue())

    def test_quiet_room_has_no_warning(self):
        rng = np.random.default_rng(3)
        data = np.concatenate([tone(4, amp=0.5), rng.normal(0, 0.0005, SR * 10)])
        _, notes = pa.prepare_reference_with_notes(data, SR)
        self.assertEqual(notes, [])

    def test_speech_filling_the_clip_has_no_warning(self):
        t = np.arange(SR * 8) / SR
        speechy = 0.5 * np.sin(2 * np.pi * 220 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t))
        _, notes = pa.prepare_reference_with_notes(speechy, SR)
        self.assertEqual(notes, [])


class CheckGeneratedTests(unittest.TestCase):
    def test_returns_duration(self):
        self.assertAlmostEqual(pa.check_generated(tone(2), SR), 2.0, places=3)

    def test_empty_fails(self):
        with self.assertRaises(pa.ReferenceAudioError):
            pa.check_generated(np.zeros(0), SR)

    def test_silent_fails(self):
        with self.assertRaises(pa.ReferenceAudioError):
            pa.check_generated(np.zeros(SR), SR)

    def test_zero_rate_fails(self):
        with self.assertRaises(pa.ReferenceAudioError):
            pa.check_generated(tone(1), 0)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_TESTS_TEST_PROFILE_AUDIO_PY_0DCC1E9445

# voxcpm2-voice-cloner/tests/test_recorders.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/tests/test_recorders.py")"
cat > "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/tests/test_recorders.py" <<'AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_TESTS_TEST_RECORDERS_PY_6B0590D1CF'
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import record_ui  # noqa: E402
from test_voice_cloner import FakeSoundfile, tone  # noqa: E402

SR = 16000


class HelpWithoutRuntimeTests(unittest.TestCase):
    """--help must work even where gradio/sounddevice are not installed (smoke tests, new machines)."""

    def run_help(self, name):
        return subprocess.run([sys.executable, str(SCRIPTS / name), "--help"], capture_output=True, text=True)

    def test_record_cli_help(self):
        done = self.run_help("record_cli.py")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("--consent", done.stdout)

    def test_record_ui_help(self):
        done = self.run_help("record_ui.py")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("--host", done.stdout)

    def test_record_cli_refuses_without_consent_before_loading_audio(self):
        done = subprocess.run([sys.executable, str(SCRIPTS / "record_cli.py"), "--voice", "me"],
                              capture_output=True, text=True)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("consent", done.stderr)

    def test_record_ui_refuses_public_host(self):
        done = subprocess.run([sys.executable, str(SCRIPTS / "record_ui.py"), "--host", "0.0.0.0"],
                              capture_output=True, text=True)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("loopback", done.stderr)


class NoNumpyTests(unittest.TestCase):
    """`python3 -S` has no site-packages, so numpy cannot be imported: the stdlib-only paths must still work."""

    def run_nosite(self, *args, env=None):
        return subprocess.run([sys.executable, "-S", *args], capture_output=True, text=True,
                              env={**os.environ, **(env or {})})

    def test_interpreter_really_lacks_numpy(self):
        done = self.run_nosite("-c", "import numpy")
        self.assertNotEqual(done.returncode, 0)

    def test_help_and_list_without_numpy(self):
        for args in (["record_cli.py", "--help"], ["record_ui.py", "--help"], ["voice_cloner.py", "--help"],
                     ["voice_cloner.py", "design", "--help"]):
            with self.subTest(args=args):
                done = self.run_nosite(str(SCRIPTS / args[0]), *args[1:])
                self.assertEqual(done.returncode, 0, done.stderr)
        with tempfile.TemporaryDirectory() as tmp:
            done = self.run_nosite(str(SCRIPTS / "voice_cloner.py"), "list",
                                   env={"VOXCPM2_HOME": tmp, "VOXCPM2_VOICES_DIR": tmp})
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("No voice profiles", done.stdout)

    def test_consent_refusal_without_numpy(self):
        done = self.run_nosite(str(SCRIPTS / "record_cli.py"), "--voice", "me")
        self.assertIn("consent", done.stderr)
        self.assertNotIn("ModuleNotFoundError", done.stderr)


class SaveRecordingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.env = mock.patch.dict(os.environ, {"VOXCPM2_VOICES_DIR": str(self.root / "voices")})
        self.env.start()
        self.sf = FakeSoundfile()
        self.patch = mock.patch.object(record_ui, "sf", self.sf)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.env.stop()
        self.tmp.cleanup()

    def test_needs_consent(self):
        msg, path = record_ui.save_recording("x.wav", "me", "逐字稿", False)
        self.assertIsNone(path)
        self.assertIn("授權", msg)

    def test_rejects_too_quiet_upload(self):
        self.sf.read_result = (tone(5, 0.003), SR)
        msg, path = record_ui.save_recording("x.wav", "me", "逐字稿", True)
        self.assertIsNone(path)
        self.assertIn("too quiet", msg)
        self.assertFalse((self.root / "voices" / "me").exists())

    def test_saves_trimmed_profile(self):
        self.sf.read_result = (np.concatenate([tone(4, 0.3), np.zeros(SR * 10)]), SR)
        msg, path = record_ui.save_recording("x.wav", "me", " 逐字稿 ", True)
        self.assertTrue(msg.startswith("✅"), msg)
        _, data, rate = self.sf.writes[-1]
        self.assertEqual(rate, SR)
        self.assertLess(data.size / SR, 5.0)
        self.assertEqual((self.root / "voices" / "me" / "prompt.txt").read_text(encoding="utf-8"), "逐字稿\n")

    def test_noisy_upload_is_saved_with_warning(self):
        rng = np.random.default_rng(4)
        self.sf.read_result = (np.concatenate([tone(4, 0.5), rng.normal(0, 0.01, SR * 10)]), SR)
        msg, path = record_ui.save_recording("x.wav", "me", "逐字稿", True)
        self.assertTrue(msg.startswith("✅"), msg)
        self.assertIn("⚠️", msg)

    def test_rejects_unsafe_name(self):
        msg, path = record_ui.save_recording("x.wav", "../me", "逐字稿", True)
        self.assertIsNone(path)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_TESTS_TEST_RECORDERS_PY_6B0590D1CF

# voxcpm2-voice-cloner/tests/test_voice_cloner.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/tests/test_voice_cloner.py")"
cat > "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/tests/test_voice_cloner.py" <<'AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_TESTS_TEST_VOICE_CLONER_PY_392B8B3FDE'
import contextlib
import io
import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import voice_cloner as vc  # noqa: E402

SR = 16000


def tone(seconds, amp=0.5):
    t = np.arange(int(seconds * SR)) / SR
    return amp * np.sin(2 * np.pi * 220 * t)


class FakeSoundfile(types.ModuleType):
    """Stands in for soundfile: the runtime venv has it, the test interpreter may not."""

    def __init__(self, read_result=None):
        super().__init__("soundfile")
        self.read_result = read_result
        self.writes = []

    def read(self, path):
        return self.read_result

    def write(self, path, data, rate):
        Path(path).write_bytes(b"RIFF-fake")
        self.writes.append((Path(path), np.asarray(data), rate))


class FakeModel:
    def __init__(self, wav):
        self.wav = wav
        self.calls = []
        self.tts_model = types.SimpleNamespace(sample_rate=48000)

    def generate(self, **kwargs):
        self.calls.append(kwargs)
        return self.wav


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.env = mock.patch.dict(os.environ, {
            "VOXCPM2_HOME": str(self.root / "home"),
            "VOXCPM2_VOICES_DIR": str(self.root / "voices"),
            "VOXCPM2_OUTPUT_DIR": str(self.root / "out"),
        })
        self.env.start()
        self.sf = FakeSoundfile()
        self.mods = mock.patch.dict(sys.modules, {"soundfile": self.sf})
        self.mods.start()

    def tearDown(self):
        self.mods.stop()
        self.env.stop()
        self.tmp.cleanup()

    def make_profile(self, name, transcript="這是參考逐字稿。"):
        folder = self.root / "voices" / name
        folder.mkdir(parents=True)
        (folder / "ref_voice.wav").write_bytes(b"RIFF")
        (folder / "prompt.txt").write_text(transcript, encoding="utf-8")
        return folder

    def run_main(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            vc.main(argv)
        return out.getvalue(), err.getvalue()

    def no_model(self):
        return mock.patch.object(vc, "load_model", side_effect=AssertionError("model must not load"))


class ParserTests(Base):
    def parse_device(self, value):
        return vc.build_parser().parse_args(["clone", "--voice", "a", "--text", "x", "--device", value]).device

    def test_accepts_official_devices_xpu_and_indexed_cuda(self):
        # voice-reply passes VOICE_REPLY_VOXCPM2_DEVICE straight to --device, so every value a machine may set must parse.
        for value, want in [("auto", "auto"), ("cpu", "cpu"), ("mps", "mps"), ("cuda", "cuda"), ("cuda:0", "cuda:0"),
                            ("cuda:12", "cuda:12"), ("cuda:63", "cuda:63"), ("xpu", "xpu"), (" MPS ", "mps"), ("CUDA:1", "cuda:1")]:
            with self.subTest(value=value):
                self.assertEqual(self.parse_device(value), want)

    def test_rejects_unknown_devices(self):
        for value in ("gpu", "metal", "cuda:", "cuda:x", "cuda0", "xpu:0", "", "cuda:01", "cuda:64", "cuda:99999999999",
                      "cuda:\uff10", "cuda:\u0661", "cuda:-1", "cuda: 1"):
            with self.subTest(value=value), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
                self.parse_device(value)
            self.assertEqual(cm.exception.code, 2)

    def test_default_device_is_auto(self):
        args = vc.build_parser().parse_args(["clone", "--voice", "a", "--text", "x"])
        self.assertEqual(args.device, "auto")

    def test_design_requires_voice_gender(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
            vc.build_parser().parse_args(["design", "--description", "溫暖", "--text", "你好"])
        self.assertEqual(cm.exception.code, 2)

    def test_voice_name_rejects_path(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            vc.build_parser().parse_args(["clone", "--voice", "../x", "--text", "x"])


class DesignPromptTests(unittest.TestCase):
    def test_adds_gender_when_description_has_none(self):
        self.assertEqual(vc.design_prompt("溫暖沉穩", "female", "你好"), "(成年女性聲音，溫暖沉穩)你好")
        self.assertTrue(vc.design_prompt("calm", "male", "hi").startswith("(成年男性聲音，"))

    def test_keeps_description_that_states_gender(self):
        self.assertEqual(vc.design_prompt("A young woman, gentle", "female", "Hi"), "(A young woman, gentle)Hi")
        self.assertEqual(vc.design_prompt("低沉的男聲", "male", "你好"), "(低沉的男聲)你好")

    def test_female_word_is_not_read_as_male(self):
        self.assertEqual(vc.design_prompt("female narrator", "female", "Hi"), "(female narrator)Hi")

    def dp(self, desc, gender, text="你好"):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            prompt = vc.design_prompt(desc, gender, text)
        return prompt, err.getvalue()

    def test_speaker_title_of_other_gender_stops(self):
        for desc, gender in [("慈祥的老奶奶", "male"), ("溫柔的媽媽", "male"), ("阿姨在念故事", "male"),
                             ("an old grandmother", "male"), ("低沉的爺爺", "female"), ("嚴肅的父親", "female"),
                             ("a kind uncle", "female")]:
            with self.subTest(desc=desc), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                vc.design_prompt(desc, gender, "你好")

    def test_listener_of_other_gender_does_not_stop(self):
        prompt, err = self.dp("低沉的父親，對女兒說話", "male")
        self.assertEqual(prompt, "(成年男性聲音，低沉的父親，對女兒說話)你好")
        self.assertIn("WARN", err)

    def test_negated_other_gender_does_not_stop(self):
        prompt, err = self.dp("不要女聲，低沉", "male")
        self.assertTrue(prompt.startswith("(成年男性聲音，不要女聲，低沉)"))
        self.assertIn("WARN", err)

    def test_generic_other_gender_word_warns_and_prefixes(self):
        # 男聲／female are voice words, not people, so they only warn. (「an old man」 names the speaker: see the review table.)
        for desc, gender, lead in [("低沉的男聲", "female", "成年女性聲音"), ("male narrator", "female", "成年女性聲音"),
                                   ("female narrator", "male", "成年男性聲音")]:
            with self.subTest(desc=desc):
                prompt, err = self.dp(desc, gender)
                self.assertTrue(prompt.startswith(f"({lead}，{desc})"), prompt)
                self.assertIn("WARN", err)

    def test_english_next_to_chinese_is_recognised(self):
        prompt, err = self.dp("溫柔female聲音", "female")
        self.assertEqual(prompt, "(溫柔female聲音)你好")
        self.assertEqual(err, "")
        prompt, err = self.dp("溫柔female聲音", "male")
        self.assertTrue(prompt.startswith("(成年男性聲音，"))
        self.assertIn("WARN", err)

    def test_title_of_both_genders_warns_but_does_not_stop(self):
        prompt, err = self.dp("爸爸學媽媽說話", "male")
        self.assertTrue(prompt.startswith("(成年男性聲音，"))
        self.assertIn("WARN", err)

    def test_speaker_and_listener_table(self):
        # (description, requested gender, expected: "ok" no warning, "warn" goes ahead with WARN, "stop")
        cases = [
            ("跟爸爸撒嬌的女兒", "female", "warn"),
            ("跟爸爸撒嬌的女兒", "male", "stop"),
            ("溫柔的太太，叫先生吃飯", "female", "warn"),
            ("溫柔的太太，叫先生吃飯", "male", "stop"),
            ("溫柔的妻子", "male", "stop"),
            ("慈祥的阿姨", "male", "stop"),
            ("哄孫子睡覺的奶奶", "female", "warn"),
            ("念故事給女兒聽的爸爸", "male", "warn"),
            ("念故事給女兒聽的爸爸", "female", "stop"),
            ("被媽媽罵的兒子", "male", "warn"),
            ("沉穩的丈夫", "female", "stop"),
            ("天真的公主", "female", "ok"),
            ("在公司上班的年輕人", "female", "ok"),
            ("公園裡散步的老奶奶", "female", "ok"),
            ("公園裡散步的老奶奶", "male", "stop"),
            ("a father talking to his daughter", "male", "warn"),
            ("a father talking to his daughter", "female", "stop"),
            ("a gentle wife", "male", "stop"),
            ("媽媽和女兒一起唱歌", "male", "stop"),
            ("爸爸和女兒一起唱歌", "male", "warn"),
            ("聲音很有磁性", "male", "ok"),
        ]
        for desc, gender, want in cases:
            with self.subTest(desc=desc, gender=gender):
                if want == "stop":
                    with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                        vc.design_prompt(desc, gender, "你好")
                    continue
                prompt, err = self.dp(desc, gender)
                self.assertEqual("WARN" in err, want == "warn", err)
                self.assertTrue(prompt.endswith(")你好"))

    def test_review_table_2026_12_07(self):
        # The independent review's 37 descriptions; its expected results are kept as written.
        cases = [
            ("溫柔的媽媽", "female", "ok"), ("溫柔的媽媽", "male", "stop"),
            ("對著女兒唱搖籃曲的爸爸", "male", "warn"), ("對著女兒唱搖籃曲的爸爸", "female", "stop"),
            ("不是奶奶的聲音，要年輕一點", "male", "warn"), ("我奶奶的聲音", "male", "stop"),
            ("像媽媽一樣溫柔的男生", "male", "warn"), ("低沉的中年男人", "female", "stop"), ("一位老人", "female", "ok"),
            ("王先生的太太", "female", "warn"), ("王先生的太太", "male", "stop"),
            ("因為媽媽生病而難過的兒子", "male", "warn"), ("小姐姐", "female", "ok"), ("老公公", "male", "ok"),
            ("公公婆婆吵架", "male", "warn"), ("新郎對新娘說", "male", "warn"), ("新郎對新娘說", "female", "stop"),
            ("等媽媽回家的小女孩", "male", "stop"), ("想念爸爸的女兒", "male", "stop"), ("找哥哥玩的妹妹", "female", "warn"),
            ("叫做小美的女孩", "male", "stop"), ("女王般威嚴", "male", "stop"), ("公主病的男生", "male", "warn"),
            ("a gentle mother", "male", "stop"), ("an old man", "female", "stop"),
            ("a man talking to his daughter", "female", "stop"), ("the voice of an old king", "female", "stop"),
            ("my grandmother's warm voice", "male", "stop"), ("a narrator for a princess story", "male", "warn"),
            ("Grandpa telling a story", "female", "stop"), ("a boy with his mom", "female", "stop"),
            ("a grandson reading", "female", "stop"), ("a person speaking calmly", "female", "ok"),
            ("a woman reading to her son", "female", "warn"), ("a woman reading to her son", "male", "stop"),
            ("a mother and her sons", "male", "stop"), ("Like a queen", "male", "stop"),
        ]
        self.assertEqual(len(cases), 37)
        for desc, gender, want in cases:
            with self.subTest(desc=desc, gender=gender):
                err = io.StringIO()
                try:
                    with contextlib.redirect_stderr(err):
                        vc.design_prompt(desc, gender, "你好")
                    got = "warn" if "WARN" in err.getvalue() else "ok"
                except SystemExit:
                    got = "stop"
                self.assertEqual(got, want)

    def test_review_table_round_2(self):
        # The second review's 23 descriptions (negation scope, possessives, 's); expected results as written.
        cases = [
            ("溫柔的老奶奶，不要太快", "male", "stop"), ("慈祥的媽媽，不用背景音樂", "male", "stop"),
            ("a gentle mother, no background music", "male", "stop"), ("a calm grandmother without accent", "male", "stop"),
            ("不是老奶奶，是爺爺", "female", "stop"), ("not a girl, a grown man", "female", "stop"),
            ("老奶奶的口吻對孫子說話", "male", "stop"), ("媽媽的語氣跟女兒說話", "male", "stop"),
            ("爸爸的朋友", "female", "warn"), ("王先生的太太", "female", "warn"), ("我媽媽的聲音", "male", "stop"),
            ("媽媽的聲音", "male", "stop"), ("奶奶的孫子", "female", "stop"), ("哥哥的女朋友", "male", "warn"),
            ("國王的女兒", "male", "stop"), ("國王的女兒", "female", "warn"), ("the king's daughter", "male", "stop"),
            ("a German woman", "male", "stop"), ("a human narrator", "female", "ok"),
            ("women's choir leader", "male", "stop"), ("a man, not angry", "female", "stop"),
            ("老公公的老婆", "male", "stop"), ("跟媽媽撒嬌的兒子，不要哭腔", "female", "stop"),
        ]
        self.assertEqual(len(cases), 23)
        for desc, gender, want in cases:
            with self.subTest(desc=desc, gender=gender):
                err = io.StringIO()
                try:
                    with contextlib.redirect_stderr(err):
                        vc.design_prompt(desc, gender, "你好")
                    got = "warn" if "WARN" in err.getvalue() else "ok"
                except SystemExit:
                    got = "stop"
                self.assertEqual(got, want)

    def test_negation_of_something_else_still_stops(self):
        for desc in ("溫柔的媽媽，不要太快", "a gentle mother, not angry", "慈祥的奶奶，不用背景音樂"):
            with self.subTest(desc=desc), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                vc.design_prompt(desc, "male", "你好")

    def test_negated_person_only_warns(self):
        for desc, gender in [("不是奶奶的聲音", "male"), ("不要像媽媽", "male"), ("not a grandmother", "male"),
                             ("並非爸爸", "female")]:
            with self.subTest(desc=desc):
                _, err = self.dp(desc, gender)
                self.assertIn("WARN", err)

    def test_possessive_names_the_second_person(self):
        self.assertEqual(vc.speaker_genders("王先生的太太"), ({"female"}, {"male"}))
        self.assertEqual(vc.speaker_genders("我奶奶的聲音"), ({"female"}, set()))
        self.assertEqual(vc.speaker_genders("爸爸的朋友"), (set(), {"male"}))
        self.assertEqual(vc.speaker_genders("老奶奶的口吻對孫子說話"), ({"female"}, {"male"}))
        self.assertEqual(vc.speaker_genders("the king's daughter"), ({"female"}, {"male"}))
        self.assertEqual(vc.speaker_genders("my grandmother's warm voice"), ({"female"}, set()))
        # a clause break ends the possessive: two separate speakers
        self.assertEqual(vc.speaker_genders("爸爸的，媽媽"), ({"male", "female"}, set()))

    def test_prefix_is_added_when_speaker_gender_is_unstated(self):
        prompt, _ = self.dp("天真的公主", "female")
        self.assertEqual(prompt, "(天真的公主)你好")
        prompt, _ = self.dp("在公司上班的年輕人", "female")
        self.assertEqual(prompt, "(成年女性聲音，在公司上班的年輕人)你好")
        prompt, _ = self.dp("跟爸爸撒嬌的女兒", "female")
        self.assertEqual(prompt, "(成年女性聲音，跟爸爸撒嬌的女兒)你好")

    def test_listener_words_are_not_speakers(self):
        self.assertEqual(vc.speaker_genders("跟爸爸撒嬌的女兒"), ({"female"}, {"male"}))
        self.assertEqual(vc.speaker_genders("溫柔的太太，叫先生吃飯"), ({"female"}, {"male"}))
        self.assertEqual(vc.speaker_genders("天真的公主在公司"), ({"female"}, set()))
        self.assertEqual(vc.speaker_genders("聲音很有磁性"), (set(), set()))

    def test_empty_text_or_description_stops(self):
        with self.assertRaises(SystemExit):
            vc.design_prompt("溫暖", "female", "   ")
        with self.assertRaises(SystemExit):
            vc.design_prompt("  ", "female", "你好")


class CloneTests(Base):
    def test_refuses_without_consent(self):
        self.make_profile("me")
        with self.no_model(), self.assertRaisesRegex(SystemExit, "consent"):
            self.run_main(["clone", "--voice", "me", "--text", "你好"])

    def test_empty_text_fails_before_model_load(self):
        self.make_profile("me")
        with self.no_model(), self.assertRaisesRegex(SystemExit, "cannot be empty"):
            self.run_main(["clone", "--voice", "me", "--text", "  ", "--consent"])

    def test_missing_profile_fails_before_model_load_and_names_no_other_voice(self):
        self.make_profile("someone-else")
        with self.no_model(), self.assertRaises(SystemExit) as cm:
            self.run_main(["clone", "--voice", "me", "--text", "你好", "--consent"])
        self.assertIn("Incomplete voice profile", str(cm.exception.code))
        self.assertNotIn("someone-else", str(cm.exception.code))

    def test_empty_transcript_fails(self):
        self.make_profile("me", transcript="  \n")
        with self.no_model(), self.assertRaisesRegex(SystemExit, "Empty transcript"):
            self.run_main(["clone", "--voice", "me", "--text", "你好", "--consent"])

    def test_writes_output_and_uses_ultimate_cloning(self):
        folder = self.make_profile("me")
        model = FakeModel(tone(1))
        with mock.patch.object(vc, "load_model", return_value=model):
            out, err = self.run_main(["clone", "--voice", "me", "--text", " 你好 ", "--consent"])
        target = (self.root / "out" / "me-clone.wav").resolve()
        self.assertEqual(out.strip(), str(target))
        self.assertTrue(target.is_file())
        call = model.calls[0]
        self.assertEqual(call["text"], "你好")
        self.assertEqual(call["prompt_wav_path"], str(folder / "ref_voice.wav"))
        self.assertEqual(call["reference_wav_path"], str(folder / "ref_voice.wav"))
        self.assertEqual(call["prompt_text"], "這是參考逐字稿。")
        self.assertIn("generated_seconds=", err)

    def test_silent_generation_fails_and_writes_nothing(self):
        self.make_profile("me")
        with mock.patch.object(vc, "load_model", return_value=FakeModel(np.zeros(SR))):
            with self.assertRaisesRegex(SystemExit, "Generation failed"):
                self.run_main(["clone", "--voice", "me", "--text", "你好", "--consent"])
        self.assertEqual(self.sf.writes, [])

    def test_empty_generation_fails(self):
        self.make_profile("me")
        with mock.patch.object(vc, "load_model", return_value=FakeModel(np.zeros(0))):
            with self.assertRaisesRegex(SystemExit, "Generation failed"):
                self.run_main(["clone", "--voice", "me", "--text", "你好", "--consent"])


class DesignTests(Base):
    def test_design_sends_gendered_prompt(self):
        model = FakeModel(tone(1))
        with mock.patch.object(vc, "load_model", return_value=model):
            self.run_main(["design", "--description", "溫暖", "--voice-gender", "male", "--text", "歡迎"])
        self.assertEqual(model.calls[0]["text"], "(成年男性聲音，溫暖)歡迎")

    def test_conflict_stops_before_model_load(self):
        with self.no_model(), self.assertRaises(SystemExit):
            self.run_main(["design", "--description", "甜美的少女", "--voice-gender", "male", "--text", "歡迎"])


class DialogueTests(Base):
    def write_script(self, rows):
        path = self.root / "d.json"
        path.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
        return str(path)

    def test_missing_voice_fails_before_model_load(self):
        self.make_profile("a")
        script = self.write_script([{"voice": "a", "text": "一"}, {"voice": "b", "text": "二"}])
        with self.no_model(), self.assertRaisesRegex(SystemExit, "Incomplete voice profile"):
            self.run_main(["dialogue", "--script", script, "--consent"])

    def test_blank_text_row_fails(self):
        self.make_profile("a")
        script = self.write_script([{"voice": "a", "text": "   "}])
        with self.no_model(), self.assertRaisesRegex(SystemExit, "row 1"):
            self.run_main(["dialogue", "--script", script, "--consent"])

    def test_unsafe_voice_in_script_is_a_clean_error(self):
        script = self.write_script([{"voice": "../x", "text": "一"}])
        with self.no_model(), self.assertRaisesRegex(SystemExit, "row 1"):
            self.run_main(["dialogue", "--script", script, "--consent"])

    def test_concatenates_with_pauses(self):
        self.make_profile("a")
        self.make_profile("b")
        script = self.write_script([{"voice": "a", "text": "一"}, {"voice": "b", "text": "二"}])
        model = FakeModel(tone(1).astype(np.float32))
        with mock.patch.object(vc, "load_model", return_value=model):
            self.run_main(["dialogue", "--script", script, "--consent", "--pause", "0.5"])
        written = self.sf.writes[-1][1]
        self.assertEqual(written.size, 2 * (SR + int(0.5 * 48000)))


class DeviceRuntimeTests(Base):
    def fake_torch(self, cuda=False, mps=False):
        return types.SimpleNamespace(
            __version__="fake",
            cuda=types.SimpleNamespace(is_available=lambda: cuda),
            backends=types.SimpleNamespace(mps=types.SimpleNamespace(is_available=lambda: mps)),
        )

    def test_expected_auto_device_follows_official_order(self):
        self.assertEqual(vc.expected_auto_device(self.fake_torch(cuda=True, mps=True)), "cuda")
        self.assertEqual(vc.expected_auto_device(self.fake_torch(mps=True)), "mps")
        self.assertEqual(vc.expected_auto_device(self.fake_torch()), "cpu")

    def test_doctor_reports_auto_device_and_mps_dtype(self):
        fake_voxcpm = types.ModuleType("voxcpm")
        with mock.patch.dict(sys.modules, {"torch": self.fake_torch(mps=True), "voxcpm": fake_voxcpm}), \
                mock.patch.dict(os.environ, {"VOXCPM_MPS_DTYPE": ""}):
            out, _ = self.run_main(["doctor"])
        self.assertIn("auto_device=mps", out)
        self.assertIn("mps_dtype=float32", out)

    def test_auto_is_passed_to_the_official_runtime_unchanged(self):
        seen = {}

        class FakeVoxCPM:
            @staticmethod
            def from_pretrained(name, **kwargs):
                seen.update(kwargs)
                return FakeModel(tone(1))

        fake = types.ModuleType("voxcpm")
        fake.VoxCPM = FakeVoxCPM
        with mock.patch.dict(sys.modules, {"voxcpm": fake}), contextlib.redirect_stdout(io.StringIO()):
            vc.load_model("auto")
        self.assertEqual(seen["device"], "auto")

    def test_unsupported_device_from_runtime_is_a_clean_error(self):
        class FakeVoxCPM:
            @staticmethod
            def from_pretrained(name, **kwargs):
                raise ValueError("Unsupported device 'xpu'. Supported values are 'auto', 'cpu', 'mps', 'cuda'")

        fake = types.ModuleType("voxcpm")
        fake.VoxCPM = FakeVoxCPM
        with mock.patch.dict(sys.modules, {"voxcpm": fake}), contextlib.redirect_stdout(io.StringIO()), \
                self.assertRaises(SystemExit) as cm:
            vc.load_model("xpu")
        self.assertIn("Intel XPU", str(cm.exception.code))
        self.assertIn("--device auto", str(cm.exception.code))


class MarkLocalTests(Base):
    def read(self, name="me"):
        return json.loads((self.root / "voices" / name / "breeze_voice.json").read_text(encoding="utf-8"))

    def test_writes_gender_and_consent_without_voice_id(self):
        self.make_profile("me")
        out, _ = self.run_main(["mark-local", "--voice", "me", "--voice-gender", "female", "--consent"])
        self.assertEqual(self.read(), {"gender": "female", "local_clone_consent": True})
        self.assertIn("local-only profile", out)

    def test_keeps_existing_keys(self):
        folder = self.make_profile("me")
        (folder / "breeze_voice.json").write_text('{"voice_id": "voc_keep", "gender": "male"}', encoding="utf-8")
        out, _ = self.run_main(["mark-local", "--voice", "me", "--voice-gender", "male", "--consent"])
        self.assertEqual(self.read(), {"voice_id": "voc_keep", "gender": "male", "local_clone_consent": True})
        self.assertIn("Breeze Blue clone kept", out)

    def test_refuses_without_consent_or_profile_or_with_other_gender(self):
        with self.assertRaisesRegex(SystemExit, "consent"):
            self.run_main(["mark-local", "--voice", "me", "--voice-gender", "male"])
        with self.assertRaisesRegex(SystemExit, "Incomplete voice profile"):
            self.run_main(["mark-local", "--voice", "me", "--voice-gender", "male", "--consent"])
        folder = self.make_profile("me")
        (folder / "breeze_voice.json").write_text('{"gender": "male"}', encoding="utf-8")
        with self.assertRaisesRegex(SystemExit, "already says gender=male"):
            self.run_main(["mark-local", "--voice", "me", "--voice-gender", "female", "--consent"])
        self.assertEqual(self.read(), {"gender": "male"})

    def test_unreadable_or_folder_profile_file_is_a_clean_error(self):
        folder = self.make_profile("me")
        (folder / "breeze_voice.json").mkdir()
        with self.assertRaisesRegex(SystemExit, "cannot read"):
            self.run_main(["mark-local", "--voice", "me", "--voice-gender", "male", "--consent"])
        other = self.make_profile("you")
        target = other / "breeze_voice.json"
        target.write_text("{}", encoding="utf-8")
        real_read, real_write = Path.read_text, Path.write_text

        def deny(real):
            def wrapped(path, *args, **kwargs):
                if path.name == "breeze_voice.json":
                    raise PermissionError(13, "Permission denied")
                return real(path, *args, **kwargs)
            return wrapped

        with mock.patch.object(Path, "read_text", deny(real_read)):
            with self.assertRaisesRegex(SystemExit, "cannot read .*Permission denied"):
                self.run_main(["mark-local", "--voice", "you", "--voice-gender", "male", "--consent"])
        with mock.patch.object(Path, "write_text", deny(real_write)):
            with self.assertRaisesRegex(SystemExit, "cannot write .*Permission denied"):
                self.run_main(["mark-local", "--voice", "you", "--voice-gender", "male", "--consent"])

    def test_stored_gender_is_normalised(self):
        folder = self.make_profile("me")
        for raw, flag in ((" Male ", "male"), ("女", "female"), ("女性", "female"), ("女聲", "female"),
                          ("男", "male"), ("男性", "male"), ("男聲", "male")):
            with self.subTest(raw=raw):
                (folder / "breeze_voice.json").write_text(json.dumps({"gender": raw}, ensure_ascii=False), encoding="utf-8")
                self.run_main(["mark-local", "--voice", "me", "--voice-gender", flag, "--consent"])
                self.assertEqual(self.read(), {"gender": flag, "local_clone_consent": True})

    def test_chinese_gender_that_contradicts_stops(self):
        folder = self.make_profile("me")
        (folder / "breeze_voice.json").write_text('{"gender": "女"}', encoding="utf-8")
        with self.assertRaisesRegex(SystemExit, "already says gender=female"):
            self.run_main(["mark-local", "--voice", "me", "--voice-gender", "male", "--consent"])
        self.assertEqual(self.read(), {"gender": "女"})

    def test_gender_is_required(self):
        self.make_profile("me")
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
            self.run_main(["mark-local", "--voice", "me", "--consent"])
        self.assertEqual(cm.exception.code, 2)


class GitIgnoreWarningTests(Base):
    def git(self, *args, cwd):
        import subprocess
        subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)

    def make_repo(self, ignore=None):
        repo = self.root / "repo"
        (repo / "100_Todo" / "projects" / "voxcpm2-voice-cloner").mkdir(parents=True)
        self.git("init", "-q", ".", cwd=repo)
        if ignore is not None:
            (repo / ".gitignore").write_text(ignore, encoding="utf-8")
        return repo / "100_Todo" / "projects" / "voxcpm2-voice-cloner"

    def clone_to(self, folder):
        self.make_profile("me")
        with mock.patch.object(vc, "load_model", return_value=FakeModel(tone(1))):
            return self.run_main(["clone", "--voice", "me", "--text", "你好", "--consent",
                                  "--output", str(folder / "line.wav")])

    def test_warns_when_output_in_repo_is_not_ignored(self):
        folder = self.make_repo()
        out, err = self.clone_to(folder)
        self.assertIn("WARN:", err)
        self.assertIn("no .gitignore rule", err)
        self.assertTrue((folder / "line.wav").is_file())  # still written: a warning, not a stop

    def test_silent_when_ignored(self):
        folder = self.make_repo("*.wav\n")
        _, err = self.clone_to(folder)
        self.assertNotIn("WARN:", err)

    def test_silent_outside_a_repo(self):
        folder = self.root / "plain"
        folder.mkdir()
        _, err = self.clone_to(folder)
        self.assertNotIn("WARN:", err)

    def test_silent_when_git_is_missing(self):
        folder = self.make_repo()
        import subprocess
        err, out = io.StringIO(), io.StringIO()
        with mock.patch.object(subprocess, "run", side_effect=FileNotFoundError("git")), \
                contextlib.redirect_stderr(err), contextlib.redirect_stdout(out):
            vc.warn_if_committable(folder / "x.wav")  # must not raise
        self.assertEqual((out.getvalue(), err.getvalue()), ("", ""))

    def warn_text(self, dest):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            vc.warn_if_committable(Path(dest))
        return err.getvalue()

    def test_relative_path_is_checked_from_the_current_folder(self):
        folder = self.make_repo()
        repo = folder.parents[2]
        old = os.getcwd()
        self.addCleanup(os.chdir, old)
        os.chdir(repo)
        self.assertIn("WARN:", self.warn_text("100_Todo/projects/voxcpm2-voice-cloner/a.wav"))
        (repo / ".gitignore").write_text("/100_Todo/projects/\n", encoding="utf-8")
        self.assertEqual(self.warn_text("100_Todo/projects/voxcpm2-voice-cloner/a.wav"), "")

    def test_folder_not_created_yet_is_still_checked(self):
        folder = self.make_repo()
        self.assertIn("WARN:", self.warn_text(folder / "new" / "deeper" / "a.wav"))

    def test_check_runs_before_writing(self):
        folder = self.make_repo()
        order = []
        with mock.patch.object(vc, "warn_if_committable", side_effect=lambda p: order.append("check")), \
                mock.patch.object(self.sf, "write", side_effect=lambda *a: order.append("write")):
            self.clone_to(folder)
        self.assertEqual(order, ["check", "write"])


class ListAndImportTests(Base):
    def test_list_only_complete_profiles(self):
        self.make_profile("b")
        self.make_profile("a")
        (self.root / "voices" / "half").mkdir()
        out, _ = self.run_main(["list"])
        self.assertEqual(out.split(), ["a", "b"])

    def test_list_empty(self):
        out, _ = self.run_main(["list"])
        self.assertIn("No voice profiles", out)

    def prompt_file(self, text="逐字稿"):
        path = self.root / "t.txt"
        path.write_text(text, encoding="utf-8")
        return str(path)

    def audio_file(self):
        path = self.root / "in.wav"
        path.write_bytes(b"RIFF")
        return str(path)

    def test_import_refuses_without_consent(self):
        with self.assertRaisesRegex(SystemExit, "consent"):
            self.run_main(["import-voice", "--voice", "me", "--audio", self.audio_file(), "--prompt-file", self.prompt_file()])

    def test_import_writes_trimmed_normalised_profile(self):
        self.sf.read_result = (np.concatenate([tone(4, 0.2), np.zeros(SR * 6)]), SR)
        self.run_main(["import-voice", "--voice", "me", "--audio", self.audio_file(),
                       "--prompt-file", self.prompt_file(), "--consent"])
        path, data, rate = self.sf.writes[-1]
        self.assertEqual(path.name, "ref_voice.wav")
        self.assertEqual(rate, SR)
        self.assertLess(data.size / SR, 5.0)
        self.assertAlmostEqual(float(np.max(np.abs(data))), 0.95, places=3)
        self.assertEqual((self.root / "voices" / "me" / "prompt.txt").read_text(encoding="utf-8"), "逐字稿\n")

    def test_import_rejects_too_quiet_without_creating_profile(self):
        self.sf.read_result = (tone(5, 0.004), SR)
        with self.assertRaisesRegex(SystemExit, "too quiet"):
            self.run_main(["import-voice", "--voice", "me", "--audio", self.audio_file(),
                           "--prompt-file", self.prompt_file(), "--consent"])
        self.assertFalse((self.root / "voices" / "me").exists())

    def test_import_rejects_empty_transcript(self):
        self.sf.read_result = (tone(5), SR)
        with self.assertRaisesRegex(SystemExit, "transcript"):
            self.run_main(["import-voice", "--voice", "me", "--audio", self.audio_file(),
                           "--prompt-file", self.prompt_file("  "), "--consent"])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VOXCPM2_VOICE_CLONER_TESTS_TEST_VOICE_CLONER_PY_392B8B3FDE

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
  printf '%s\n' "voxcpm2-voice-cloner：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "voxcpm2-voice-cloner：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "voxcpm2-voice-cloner：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "voxcpm2-voice-cloner：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/SKILL.md" && echo "voxcpm2-voice-cloner installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
