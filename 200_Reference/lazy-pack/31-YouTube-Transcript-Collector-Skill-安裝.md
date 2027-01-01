# 31-YouTube-Transcript-Collector-Skill-安裝

> 版本：2026-06-16 三 Agent 共用版
> 用途：安裝 `youtube-transcript-collector` 全域 skill，固定「先匯入 YouTube 影片總表，再判斷直播/中文字幕狀態，再逐支抓繁體中文字幕 MD」的工作流程。
> 成品：下載者可直接使用本文文末「內建 Skill 完整安裝內容」建立 `{{SYNC_ROOT}}/skills/youtube-transcript-collector/`。

## 來源與歷史紀錄

- 初次同步日期：2026-06-15。
- 來源：本次 Sense Bar YouTube 字幕整理工作流。
- Codex 全域 skill：`{{SYNC_ROOT}}/skills/youtube-transcript-collector/SKILL.md`。
- 本機驗證：`fetch_zh_tw_subtitles.py` 語法檢查通過；已用 6 欄 `總表.md` 驗證解析成功。
- 驗證依賴：若 `quick_validate.py` 缺 `yaml` module，改用已有 PyYAML 的直譯器（共用工具包 `python-tools-python` 就有）執行；不要對 Homebrew Python 跑 `pip install --user`，它會以 `externally-managed-environment` 拒絕。
- 2026-06-16 補強：非直播影片若 web client 因 PO-token 或字幕列表缺漏抓不到中文字幕，先改用 `yt-dlp --extractor-args "youtube:player_client=android"` 探測與下載，再判斷是否真的沒有字幕。
- 2026-06-16 補強：頻道層級搜尋必須同時抓 `/videos` 與 `/streams`，合併後用 video ID 去重；直播回放常只出現在 `/streams`。

## 這個 Skill 解決什麼

使用者未來提出 YouTube 字幕整理需求時，預設流程固定為：

1. 先搜尋或整理影片清單；頻道層級任務必須同時抓 `/videos` 與 `/streams`，合併去重後再篩關鍵字。
2. 先輸出或更新 `總表.md`，並讓總表成為唯一處理順序。
3. 先用 metadata 判斷直播與直播回放；直播影片只在總表標註，不下載字幕。
4. 先探測中文字幕語言代碼；優先不使用 browser cookie，只有使用者同意且必要時才用 cookies。
5. 依 `總表.md` 的影片順序逐支抓取字幕。
6. 只抓繁體中文字幕候選：優先 `zh-TW`，必要時處理 `zh-Hant`。
7. 若一般 web client 探測不到字幕但影片不是直播，先用 `--player-client android` fallback 重新探測/下載。
8. 每支字幕 MD 的檔名使用總表的「影片標題」。
9. `字幕 MD` 欄只放實際 MD 連結；狀態文字放 `字幕狀態` 欄。
10. 遇到 YouTube `429 Too Many Requests` 時停止，標記 `有 <lang> 字幕／限流待下載`，避免連續請求。

## yt-dlp 安裝

yt-dlp 由共用 Python 工具包安裝（[[34-Python-Tools-全域工具包安裝]]，含 `yt-dlp[default]` 與對應的 EJS solver），不要另外用 `pip install --user` 裝第二份：PATH 上較早出現的另一份 yt-dlp 不是前檢檢查過的那一份。

檢查（全部用同一個直譯器）：

```bash
python-tools-python -m yt_dlp --version
python-tools-python "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/check_youtube_runtime.py"
python-tools-python -m yt_dlp -v --js-runtimes node 2>&1 | grep 'JS runtimes'
```

- 前檢回報 `selected_runtime` 是 `node` 時，之後每個 yt-dlp 指令都要加 `--js-runtimes node`；yt-dlp 預設只啟用 Deno，沒加的話只有 Node 的電腦會顯示 `JS runtimes: none`，EJS solver 等於沒用。前檢選到 Deno 時不用加。
- 最後一行應該顯示 runtime 名稱（例如 `node-…`）；顯示 `none` 代表少了參數或 runtime。
- `fetch_zh_tw_subtitles.py` 會自動用同一個直譯器並套用前檢的 runtime 判斷（`--js-runtime auto`），不用手動加參數。
- 要升級 yt-dlp，照 [[58-Weekly-Update-Check-Skill-安裝]] 的每週更新或 Item 34 的安裝器，不在這裡單獨升級。每週更新只會重跑設定檔 `EXTRA_INSTALLERS` 裡列的安裝器，所以要先把 Item 34 的安裝器以「標籤｜指令」加進去，yt-dlp 才會跟著更新。

## yt-dlp 可以做到的功能

- 下載影片、音訊、playlist、channel 與直播封存。
- 匯出影片 metadata，例如標題、網址、ID、長度、頻道、上傳日期、描述、標籤與縮圖。
- 列出可下載格式，並選擇特定影像或音訊格式。
- 下載人工字幕與自動產生字幕。
- 將字幕輸出成 `vtt` 等格式。
- 使用 browser cookies 取用登入後才可讀的內容。
- 用 sleep / interval 參數降低請求頻率。

限制：YouTube 可能對字幕端點回 `HTTP 429 Too Many Requests`、`IpBlocked`，或要求 PO token。遇到限制時應停止、冷卻、稍後重試，不要平行或連續硬抓。

## 使用方式

建立任務資料夾後，先手動或半自動產生 `總表.md`。表格欄位固定如下：

```markdown
| # | 分類 | 影片標題 | YouTube URL | 字幕 MD | 字幕狀態 |
|---:|---|---|---|---|---|
```

逐支抓字幕：

```bash
python-tools-python "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/fetch_zh_tw_subtitles.py" --table "<task-folder>/總表.md" --next --cookies
```

指定第 N 支：

```bash
python-tools-python "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/fetch_zh_tw_subtitles.py" --table "<task-folder>/總表.md" --index 1 --cookies
```

下載 `zh-Hant` 字幕：

```bash
python-tools-python "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/fetch_zh_tw_subtitles.py" --table "<task-folder>/總表.md" --index 34 --lang zh-Hant --cookies
```

PO-token 或 web client 看不到字幕時，改用 android player client：

```bash
python-tools-python "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/fetch_zh_tw_subtitles.py" --table "<task-folder>/總表.md" --index 34 --lang zh-Hant --player-client android --sleep-after 0
```

只用既有 VTT 重新產生 MD，不連 YouTube：

```bash
python-tools-python "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/fetch_zh_tw_subtitles.py" --table "<task-folder>/總表.md" --index 1 --from-existing --sleep-after 0
```

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/youtube-transcript-collector/SKILL.md" && echo "skill ok"
test -f "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/fetch_zh_tw_subtitles.py" && echo "script ok"
python3 -m py_compile "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/fetch_zh_tw_subtitles.py"
python-tools-python -m unittest discover -s "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/tests"
python-tools-python -c 'import yaml; print(yaml.__version__)'
```

## 踩坑

- 不要一開始就抓字幕；先產生 `總表.md`，再讓總表成為唯一處理順序與檔名來源。
- 不要只抓頻道 `/videos`；YouTube 直播回放常出現在 `/streams`，頻道搜尋要兩邊都抓並用 video ID 去重。
- 不要把狀態文字寫進 `字幕 MD` 欄；該欄只放現有 MD 檔的 Markdown 連結，沒有檔案就留空。
- 直播或直播回放影片標註為 `直播影片`，不下載字幕；若已經有字幕 MD，要刪除 MD 與 raw subtitle，再清空 `字幕 MD`。
- 不要一次抓多部。YouTube 字幕端點容易限流。
- 不要抓所有語言。預設只探測/抓 `zh-TW` 與 `zh-Hant`，否則一支影片可能展開成上百個自動翻譯字幕請求。
- 非直播影片不能只因 web client 看不到字幕就判斷「影片本身無字幕」；若 yt-dlp 出現 PO-token 警告或中文字幕列表缺漏，要先試 `--extractor-args "youtube:player_client=android"`。
- 使用 Chrome cookie 前要取得使用者同意；搜尋與字幕可用性探測盡量先用非 cookie 路徑。
- 不要把 Google 帳號、cookie、token 或瀏覽器 profile 的敏感資訊寫進總表或輸出檔。
- 字幕 MD 檔名要跟總表影片標題一致；只有 `/` 需改成 `／`。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`youtube-transcript-collector`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- youtube-transcript-collector ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "youtube-transcript-collector：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "youtube-transcript-collector：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/youtube-transcript-collector"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
scripts/check_youtube_runtime.py
scripts/fetch_zh_tw_subtitles.py
scripts/tests/test_fetch_command.py
scripts/tests/test_probe_and_rows.py
scripts/tests/test_youtube_runtime.py'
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
    printf '%s\n' "youtube-transcript-collector：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/youtube-transcript-collector.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "youtube-transcript-collector：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/youtube-transcript-collector.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "youtube-transcript-collector：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "youtube-transcript-collector：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "youtube-transcript-collector：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/youtube-transcript-collector"
# youtube-transcript-collector/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/youtube-transcript-collector/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/youtube-transcript-collector/SKILL.md" <<'AGENT_LAZYPACK_YOUTUBE_TRANSCRIPT_COLLECTOR_SKILL_MD_0E95F5A366'
---
name: youtube-transcript-collector
description: "用 yt-dlp 建立 YouTube 影片清單表並抓繁中字幕 Markdown。觸發：整理頻道影片、建總表、辨識直播重播與中文字幕、逐支下載 zh-TW／zh-Hant 字幕。"
---

# YouTube Transcript Collector

## Default Workflow

Use this skill when a task involves YouTube videos, `yt-dlp`, subtitle downloads, transcript Markdown, or a request such as "先列出總表 MD，再抓繁體中文字幕 MD".

Default sequence:

1. Verify `yt-dlp` using the intended Python runtime, then run `scripts/check_youtube_runtime.py` with that same interpreter. It reports EJS solver and Deno/Node availability without downloading, installing or reading cookies; `ready-for-trial` is not proof of successful YouTube access. A missing solver/runtime is a diagnostic, not proof that subtitles do not exist. If repair is needed, use the current official yt-dlp EJS instructions and the shared runtime installer only after the installation is authorized; prefer an already-installed supported runtime instead of automatically installing Deno. Every later yt-dlp call must use what the preflight checked: the same interpreter (its `execution` list, e.g. `python-tools-python -m yt_dlp`) plus its `node_option` when `selected_runtime` is `node`. yt-dlp turns on only Deno by itself, so without `--js-runtimes node` a Node-only machine reports `JS runtimes: none` and the EJS solver is never used. `scripts/fetch_zh_tw_subtitles.py` applies both automatically (`--js-runtime auto`). Exit code 2 from that script means yt-dlp rejected the command itself (an unknown option or a bad value such as a missing cookies file): it is an environment problem, the row is not marked as failed, and the full output is in `yt-dlp-usage-error.log` next to `總表.md`. Fix the setup and rerun. Exit 1 is a problem with that video (a failed download or an inconclusive probe; the row status and a log say which); exit 0 means the download or the probe itself succeeded.
2. Search or collect the requested YouTube videos, then import the complete result set into `總表.md` before downloading subtitles. For channel-level jobs, collect both the channel `/videos` and `/streams` tabs, merge by video ID, and deduplicate before filtering keywords.
3. Use `總表.md` as the source of truth for processing order, video titles, filenames, and row status.
4. Identify livestreams or livestream replays before subtitle downloads. If `yt-dlp --dump-single-json` reports `live_status=was_live`, `is_live=true`, or `was_live=true`, mark the row as `直播影片` and do not download subtitles. `scripts/fetch_zh_tw_subtitles.py --probe` does steps 4 and 5 for one row in a single request and writes only `字幕狀態` (see Probe Chinese Subtitle Availability).
5. Probe Chinese subtitle availability before downloading. Prefer non-cookie metadata/subtitle probes first; use browser cookies only when the user agrees and the non-cookie route cannot determine availability or access the needed subtitles. If the normal YouTube web client cannot see subtitles or reports PO-token related subtitle warnings, retry the probe with `--extractor-args "youtube:player_client=android"` before deciding that a non-live video has no subtitles.
6. Fetch only Chinese subtitles (`zh-TW` first, `zh-Hant` when available) unless the user explicitly asks otherwise.
7. Process videos one by one; do not run subtitle downloads in parallel.
8. Name each subtitle Markdown file from the exact video title in `總表.md`; only replace `/` with `／` if needed for file paths.
9. Update `總表.md` after each success, livestream finding, missing-subtitle finding, or rate-limit failure.

## yt-dlp Setup

Check availability:

```bash
python-tools-python -m yt_dlp --version
python-tools-python <skill-dir>/scripts/check_youtube_runtime.py
python-tools-python -m yt_dlp -v --js-runtimes node 2>&1 | grep 'JS runtimes'
```

The last line should name the runtime (for example `node-…`); `JS runtimes: none` means the flag or the runtime is missing. Another `yt-dlp` earlier on PATH (an old user-site copy, for instance) is not the one the preflight checked, so call the interpreter directly instead of the bare `yt-dlp` command.

Use the shared runtime for installation rather than creating another user-site copy:

```bash
bash "{{SETUP_REPO}}/200_Reference/scripts/python-tools/install_python_tools.sh"
```

Only run installation after it is authorized; routine upgrades follow `weekly-update-check`. Do not use `yt-dlp -U`: this yt-dlp was installed with pip into the shared runtime, and `-U` only answers that pip installs must be updated with pip (the `--help` text of this build says so). When YouTube downloads that worked yesterday suddenly fail with extractor errors, compare `python-tools-python -m yt_dlp --version` with the newest release and, once the user agrees, rerun the Item 34 installer above, which upgrades every package to the latest release. Item 34 installs `yt-dlp[default]` so the resolver selects a matching EJS solver. Source the shared env loader or call `python-tools-python -m yt_dlp` when PATH points at another installation. Do not silently edit yt-dlp config or enable remote component downloads. The diagnostic minimums and explicit Node option follow the official EJS setup guide: https://github.com/yt-dlp/yt-dlp/wiki/EJS .

## yt-dlp Capabilities

The command examples in this skill use the shared runtime with Node as the JS runtime, which is what the preflight reports when Node is the only supported runtime. When the preflight selected Deno, drop `--js-runtimes node`; when your interpreter is not `python-tools-python`, put the preflight's `execution` list in its place.

Summarize these capabilities when the user asks what `yt-dlp` can do:

- Download videos, audio, playlists, channels, and livestream archives from supported sites.
- Extract metadata such as title, URL, ID, duration, upload date, channel, description, tags, and thumbnails.
- List available video/audio formats and select specific formats.
- Download manual subtitles and auto-generated subtitles.
- Convert subtitle formats, commonly to `vtt`, when the required converter is available.
- Use browser cookies with `--cookies-from-browser` for content that needs an authenticated session.
- Rate-limit and slow requests with options such as `--sleep-requests`, `--sleep-interval`, and `--max-sleep-interval`.

Important limitation: YouTube may return `HTTP 429 Too Many Requests`, `IpBlocked`, or require PO tokens for some subtitle endpoints. Slow down, stop after failures, and retry later instead of forcing many requests.

## Build The Summary Table First

Create a new task folder, then produce `總表.md` before fetching subtitles.

Recommended columns:

```markdown
| # | 分類 | 影片標題 | YouTube URL | 字幕 MD | 字幕狀態 |
|---:|---|---|---|---|---|
```

For channel research:

- For channel-level jobs, always fetch both channel tabs because non-live edited videos and livestream replays can appear in different inventories:

```bash
python-tools-python -m yt_dlp --js-runtimes node --flat-playlist --dump-json "https://www.youtube.com/@channel/videos"
python-tools-python -m yt_dlp --js-runtimes node --flat-playlist --dump-json "https://www.youtube.com/@channel/streams"
```

- Merge the `/videos` and `/streams` results by video ID before keyword filtering and table updates.
- Use playlist URLs as an additional source when the user supplies one.
- Cross-check with YouTube search or browser inspection when a channel mixes videos, streams, and Shorts.
- Filter by the user's keywords, such as Codex, AntiGravity, OpenCode, AI Agent.
- Keep the list stable in `總表.md`; use it as the source of truth for titles and processing order.
- Keep `字幕 MD` empty until an actual Markdown subtitle file exists.
- Put status text only in `字幕狀態`, never in `字幕 MD`.
- When a subtitle MD exists, `字幕 MD` must be a Markdown link to the file under `md/`, and `字幕狀態` should be `已下載`. Paths with spaces or parentheses go inside angle brackets (`[名稱.md](<md/名稱 含空白.md>)`), otherwise the link breaks in Markdown viewers; the helper writes links this way.
- YouTube titles often contain `|`. Write it as `\|` inside `總表.md` so the row keeps its six cells; the helper reads `\|` back as `|` for the Markdown title and file name.

When building file outputs, use this folder shape:

```text
<task-folder>/
├── 總表.md
├── md/
├── raw_subtitles/
├── live_status_report.json
└── status.json
```

## Detect Livestream Videos

Before subtitle downloads, check video metadata:

```bash
python-tools-python -m yt_dlp --js-runtimes node --skip-download --dump-single-json "<youtube-url>"
```

Use cookies only if the user agrees and public metadata access fails:

```bash
python-tools-python -m yt_dlp --js-runtimes node --cookies-from-browser "chrome:Profile 1" --skip-download --dump-single-json "<youtube-url>"
```

Rules:

- Treat `live_status=was_live`, `was_live=true`, or `is_live=true` as a livestream/livestream replay.
- Mark `字幕狀態` as `直播影片`.
- Do not download subtitles for livestream rows.
- If a livestream row already has a subtitle MD, remove that MD and matching raw subtitle files, clear `字幕 MD`, and keep only `直播影片` in `字幕狀態`.
- Store the metadata audit in `live_status_report.json` when processing many videos.

## Probe Chinese Subtitle Availability

Probe before downloading, so rows without usable Chinese subtitles are documented instead of producing avoidable failed downloads.

Preferred: let the helper probe one row. It asks yt-dlp once for the livestream state, the Chinese subtitle tracks, and the names (not contents) of all manual and automatic tracks, applies the status mapping below, writes only `字幕狀態` and a `probes` entry in `status.json`, and downloads nothing:

```bash
python-tools-python <skill-dir>/scripts/fetch_zh_tw_subtitles.py --table <task-folder>/總表.md --index 34 --probe --sleep-after 30
python-tools-python <skill-dir>/scripts/fetch_zh_tw_subtitles.py --table <task-folder>/總表.md --index 34 --probe --player-client android --sleep-after 30
```

The same probe by hand (non-cookie first):

```bash
python-tools-python -m yt_dlp --js-runtimes node --skip-download --write-auto-subs --write-subs --sub-langs "zh-TW,zh-Hant,zh-HK,zh" --sub-format vtt --print "%(requested_subtitles)j" --print "%(subtitles)l" "<youtube-url>"
```

Android player-client fallback for PO-token or missing-subtitle cases:

```bash
python-tools-python -m yt_dlp --js-runtimes node --extractor-args "youtube:player_client=android" --skip-download --write-auto-subs --write-subs --sub-langs "zh-TW,zh-Hant,zh-HK,zh" --sub-format vtt --print "%(requested_subtitles)j" --print "%(subtitles)l" "<youtube-url>"
```

Cookie fallback, only with user agreement:

```bash
python-tools-python -m yt_dlp --js-runtimes node --cookies-from-browser "chrome:Profile 1" --skip-download --write-auto-subs --write-subs --sub-langs "zh-TW,zh-Hant,zh-HK,zh" --sub-format vtt --print "%(requested_subtitles)j" --print "%(subtitles)l" "<youtube-url>"
```

`--print` makes yt-dlp simulate: it prints and saves nothing. That is right for a probe, and it is also the classic way to lose a whole batch: a download command that carries `--print` writes no subtitle files, and every video then looks as if it had no subtitles. Download commands never include `--print` unless `--no-simulate` is added too; when an entire batch comes back empty, check for this first. `%(subtitles)l` prints only the manual track codes (`NA` when there are none); `%(automatic_captions)l` lists every translation target, so the helper keeps only its count.

Status mapping (the helper applies it; use the same words by hand):

- `直播影片`: `live_status` is `is_live`, `was_live`, `post_live` or `is_upcoming`, or `was_live`/`is_live` is true. Checked first.
- `zh-TW` exists: `有 zh-TW 字幕／待下載` or `有 zh-TW 字幕／限流待下載` after a 429.
- `zh-Hant` exists: `有 zh-Hant 中文字幕／待下載`.
- Only `zh-HK` or a bare `zh` track exists: `有 zh-HK 中文字幕／待確認繁簡` or `有 zh 中文字幕／待確認繁簡`. These are Chinese subtitles whose script is not labelled; never record them as "no Chinese". Ask the user (or look at a few lines after fetching with `--lang zh`) before treating them as Traditional Chinese.
- Normal web client sees no Chinese track: `未見中文字幕／待 android 重試`; rerun the probe with `--player-client android`.
- After the Android probe, other subtitles exist but no Chinese subtitle exists: `有其他語言字幕／無中文字幕`.
- After the Android probe, no automatic captions and no subtitles: `影片本身無字幕`.
- Probe rate-limited: `字幕探測限流／稍後重試`. Any other inconclusive probe: `字幕探測失敗` (the helper keeps yt-dlp's output in `raw_subtitles/<nn>-<id>.probe-error.log`).

Avoid broad `--sub-langs all` probes because they return huge translated subtitle maps; the track-name prints above already separate "no Chinese subtitles" from "no subtitles at all".

When a row ends as `影片本身無字幕` (or the user rejects the available track) and the user still wants a transcript, offer the speech-to-text route instead of stopping: download only the audio (`python-tools-python -m yt_dlp --js-runtimes node -x --audio-format mp3 -o "<task-folder>/audio/<nn>-<id>.%(ext)s" "<youtube-url>"`, which needs the shared `ffmpeg`) after the user agrees, then hand the file to `audio-to-md`, which follows the global STT order. For interview, talk-show or podcast channels add `--speakers auto` (or `--speakers on` when the video clearly has two or more speakers), so WhisperX labels who speaks. `--speakers auto` stops without uploading when it cannot count the speakers (no WhisperX, which includes every Windows machine, or no Hugging Face token): tell the user, and either have WhisperX or the token set up, or use `--speakers off` once they confirm one speaker. Do not start audio downloads on your own.

## Android Player Client Fallback

Use this route when all of these are true:

- The row is not a livestream or livestream replay.
- The normal web-client probe/download cannot see `zh-TW` or `zh-Hant`, or yt-dlp warns that some YouTube clients need PO tokens.
- The user expects non-live replay videos to have subtitles.

Recommended sequence:

1. Probe with `--extractor-args "youtube:player_client=android"` and the narrow Chinese subtitle list.
2. If the probe exposes `zh-TW` or `zh-Hant`, download one language only with the same player client.
3. Convert the resulting VTT through the helper, or run the helper directly with `--player-client android`.
4. Record the chosen language in `status.json` through the generated VTT/MD source list; keep `總表.md` status as `已下載`.

Direct yt-dlp download example:

```bash
python-tools-python -m yt_dlp --js-runtimes node --extractor-args "youtube:player_client=android" --skip-download --write-auto-subs --write-subs --sub-langs "zh-Hant" --sub-format vtt -o "raw_subtitles/34-h8l5gNvrStE.%(ext)s" "<youtube-url>"
```

Helper example:

```bash
python-tools-python <skill-dir>/scripts/fetch_zh_tw_subtitles.py --table <task-folder>/總表.md --index 34 --lang zh-Hant --player-client android --sleep-after 0
```

Do not mark a non-live row as `影片本身無字幕` until the normal route and the Android player-client route have both failed to expose any subtitle list.

## Fetch Traditional Chinese Subtitles

Use the bundled helper when the task already has a `總表.md` in the expected table format. The helper supports both the legacy 5-column table and the preferred 6-column table with `字幕狀態`.

Without `--lang`, the helper fetches the code the probe wrote into `字幕狀態` (`有 zh-Hant …` fetches `zh-Hant`), else `zh-TW`. `--next` skips rows that are `已下載`, `直播影片`, `影片本身無字幕`, `有其他語言字幕／無中文字幕`, `…／待確認繁簡`, or still waiting for another probe (`未見中文字幕／待 android 重試`, `字幕探測限流／稍後重試`, `字幕探測失敗`). A failed download is recorded as `字幕下載失敗（<lang>）`, so the rerun fetches the same language; the helper also falls back to the last probe result in `status.json`. URLs may be `watch?v=`, `youtu.be/`, `/live/`, `/shorts/` or `/embed/`. A row marked `直播影片` is refused (exit 1) unless the user explicitly asked and `--force` is given.

```bash
python-tools-python <skill-dir>/scripts/fetch_zh_tw_subtitles.py --table <task-folder>/總表.md --next --cookies
```

Useful options:

```bash
python-tools-python <skill-dir>/scripts/fetch_zh_tw_subtitles.py --table <task-folder>/總表.md --index 1 --cookies
python-tools-python <skill-dir>/scripts/fetch_zh_tw_subtitles.py --table <task-folder>/總表.md --next --cookies --sleep-after 180
python-tools-python <skill-dir>/scripts/fetch_zh_tw_subtitles.py --table <task-folder>/總表.md --index 1 --from-existing --sleep-after 0
python-tools-python <skill-dir>/scripts/fetch_zh_tw_subtitles.py --table <task-folder>/總表.md --index 34 --lang zh-Hant --cookies
python-tools-python <skill-dir>/scripts/fetch_zh_tw_subtitles.py --table <task-folder>/總表.md --index 34 --lang zh-Hant --player-client android --sleep-after 0
```

Cookie rule:

- Avoid browser cookies for search and subtitle availability probing when public metadata is enough.
- Use `--cookies-from-browser` only with user agreement, usually for actual subtitle download attempts or when public probing fails.
- If the user says their YouTube is logged in with their Google account, use the relevant browser profile, commonly `chrome:Profile 1` in this user's environment.
- Do not reveal private account identifiers from cookie extraction logs.

Rate-limit rule:

- Process a single video per command.
- If one video returns `429`, mark `字幕狀態` as `有 <lang> 字幕／限流待下載`, stop, and retry later.
- Do not skip ahead unless the user explicitly says to continue with later videos.

## Table Update Rules

- `字幕 MD` contains only a Markdown link to an existing subtitle MD, or is blank.
- `字幕狀態` contains status text such as `已下載`, `直播影片`, `有 zh-TW 字幕／限流待下載`, `有 zh-Hant 中文字幕／待下載`, `有 zh 中文字幕／待確認繁簡`, `未見中文字幕／待 android 重試`, `有其他語言字幕／無中文字幕`, `影片本身無字幕`, `字幕探測限流／稍後重試`, `字幕探測失敗`, or `字幕下載失敗（zh-TW）`.
- Do not put status text in `字幕 MD`.
- When a subtitle MD is deleted, clear `字幕 MD` and update `字幕狀態`.

## Markdown Naming Rule

Subtitle Markdown filenames must follow the `影片標題` value in `總表.md`.

Example:

```text
AntiGravity 基本功 EP07:一句話生成 Padlet 課程牆_分區、投票、AI 插圖全自動完成.md
```

Only replace `/` with `／`; otherwise preserve title punctuation, spacing, Chinese characters, and casing.

## Validation Checklist

If Codex's `quick_validate.py` fails with `ModuleNotFoundError: No module named 'yaml'`, first check which interpreter is missing it:

```bash
python3 -c 'import yaml; print(yaml.__version__)'
python-tools-python -c 'import yaml; print(yaml.__version__)'
```

Run the validator with an interpreter that already has PyYAML (the shared Python tools runtime does). Do not `pip install --user` into Homebrew Python: it refuses with `externally-managed-environment`. If no interpreter has it, rebuild the shared runtime with LazyPack Item 34 after the user agrees.

Before finishing:

- `總表.md` exists and includes all requested videos.
- Each successful row links to an MD file under `md/` from `字幕 MD`.
- `字幕 MD` cells are either blank or Markdown links; all descriptive text is in `字幕狀態`.
- Each subtitle MD title matches the `影片標題` from `總表.md`.
- Raw subtitle files under `raw_subtitles/` are only for non-livestream rows and selected Chinese languages.
- Livestream rows are marked `直播影片` and have no subtitle MD/raw subtitle residue.
- `status.json` records successes, failures, subtitle probe results, and livestream findings when available.
- No parallel subtitle download processes are still running.
AGENT_LAZYPACK_YOUTUBE_TRANSCRIPT_COLLECTOR_SKILL_MD_0E95F5A366

# youtube-transcript-collector/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/youtube-transcript-collector/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/youtube-transcript-collector/agents/openai.yaml" <<'AGENT_LAZYPACK_YOUTUBE_TRANSCRIPT_COLLECTOR_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "YouTube Transcript Collector"
  short_description: "先列 YouTube 總表，再逐支抓繁中字幕"
  default_prompt: "Use $youtube-transcript-collector to build a YouTube video summary table first, then fetch Traditional Chinese subtitle Markdown files one by one."
policy:
  allow_implicit_invocation: true
AGENT_LAZYPACK_YOUTUBE_TRANSCRIPT_COLLECTOR_AGENTS_OPENAI_YAML_DEB9755D27

# youtube-transcript-collector/scripts/check_youtube_runtime.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/check_youtube_runtime.py")"
cat > "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/check_youtube_runtime.py" <<'AGENT_LAZYPACK_YOUTUBE_TRANSCRIPT_COLLECTOR_SCRIPTS_CHECK_YOUTUBE_RUNTIME_PY_5320BADA3B'
import argparse
import importlib.metadata
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys

MINIMUM_RUNTIME = {"deno": (2, 3, 0), "node": (22, 0, 0)}


def package_version(name):
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


def runtime_version(name):
    executable = shutil.which(name)
    if not executable:
        return {"available": False, "path": None}
    try:
        result = subprocess.run([executable, "--version"], capture_output=True, text=True, timeout=10)
        version = result.stdout.strip().splitlines()[0] if result.stdout.strip() else ""
        match = re.search(r"(\d+)\.(\d+)\.(\d+)", version)
        supported = bool(match and tuple(int(part) for part in match.groups()) >= MINIMUM_RUNTIME[name])
        return {"available": result.returncode == 0, "path": executable, "supported": supported,
                "version": version or None}
    except (OSError, subprocess.TimeoutExpired):
        return {"available": False, "path": executable}


def build_report(packages, runtimes):
    solver = bool(packages.get("yt-dlp-ejs"))
    available = [name for name, detail in runtimes.items() if detail["available"] and detail.get("supported", False)]
    complete = bool(packages.get("yt-dlp")) and solver and bool(available)
    return {"status": "ready-for-trial" if complete else "needs-review",
            "python": sys.executable, "execution": [sys.executable, "-m", "yt_dlp"],
            "packages": packages, "runtimes": runtimes,
            "selected_runtime": "deno" if "deno" in available else ("node" if "node" in available else None),
            # Only needed when Node is the runtime in use: yt-dlp turns on Deno by itself.
            "node_option": ["--js-runtimes", "node"] if "node" in available and "deno" not in available else [],
            "scope": "只檢查這個Python環境與PATH；沒有下載、登入或驗證YouTube可存取",
            "next_action": "若請求遇challenge，先核對此Python的solver與所選runtime版本；不自動安裝或索取Cookie"}


def main():
    parser = argparse.ArgumentParser(description="yt-dlp／EJS只讀前檢，不安裝、不下載、不讀Cookie")
    parser.add_argument("--strict", action="store_true", help="本環境缺少solver或JS runtime時回傳1")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    report = build_report({name: package_version(name) for name in ("yt-dlp", "yt-dlp-ejs")},
                          {name: runtime_version(name) for name in ("deno", "node")})
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        try:
            with args.out.open("x", encoding="utf-8") as stream:
                stream.write(rendered)
        except FileExistsError:
            print(f"ERROR {args.out} already exists; choose a new --out path", file=sys.stderr)
            return 2
    print(rendered, end="")
    return int(args.strict and report["status"] != "ready-for-trial")


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_YOUTUBE_TRANSCRIPT_COLLECTOR_SCRIPTS_CHECK_YOUTUBE_RUNTIME_PY_5320BADA3B

# youtube-transcript-collector/scripts/fetch_zh_tw_subtitles.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/fetch_zh_tw_subtitles.py")"
cat > "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/fetch_zh_tw_subtitles.py" <<'AGENT_LAZYPACK_YOUTUBE_TRANSCRIPT_COLLECTOR_SCRIPTS_FETCH_ZH_TW_SUBTITLES_PY_A5E1E6A1D1'
#!/usr/bin/env python3
from __future__ import annotations

import argparse
import html
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import parse_qs, urlparse


DEFAULT_LANG = "zh-TW"
SCRIPT_DIR = Path(__file__).resolve().parent
# yt-dlp exits 2 when it rejects the command line itself (for example an option
# an old release does not know); problems with a video exit 1.
USAGE_ERROR = 2
# Probe order: zh-TW and zh-Hant are fetched directly; zh-HK and a bare zh track are
# Chinese too, but which script they use has to be confirmed before fetching.
PROBE_LANGS = ("zh-TW", "zh-Hant", "zh-HK", "zh")
LIVE_STATES = {"is_live", "was_live", "post_live", "is_upcoming"}
LIVE_STATUS = "直播影片"
# Rows --next never picks: finished, livestream, nothing Chinese to fetch, or waiting for the user.
NEEDS_CONFIRM_SUFFIX = "／待確認繁簡"
ANDROID_RETRY = "未見中文字幕／待 android 重試"
PROBE_RATE_LIMITED = "字幕探測限流／稍後重試"
PROBE_FAILED = "字幕探測失敗"
# Probe outcomes that need another probe (Android client, or later) before anything is downloaded.
SKIP_STATUSES = {"已下載", LIVE_STATUS, "影片本身無字幕", "有其他語言字幕／無中文字幕",
                 ANDROID_RETRY, PROBE_RATE_LIMITED, PROBE_FAILED}
STATUS_LANG_RE = re.compile(r"^有 (zh(?:-[A-Za-z]+)?) ")
# A failed download keeps its language: 字幕下載失敗（zh-Hant）.
FAILED_LANG_RE = re.compile(r"^字幕下載失敗（(zh(?:-[A-Za-z]+)?)）$")
VIDEO_PATH_RE = re.compile(r"^/(?:live|shorts|embed|v)/([A-Za-z0-9_-]{6,})")
# A video ID or timestamp can contain "429", so only the HTTP status wording counts.
RATE_LIMIT_RE = re.compile(r"HTTP Error 429|Too Many Requests|status code 429|\b429 Client Error")


def is_rate_limited(output: str) -> bool:
    return bool(RATE_LIMIT_RE.search(output))


def load_runtime_check():
    spec = importlib.util.spec_from_file_location("youtube_runtime", SCRIPT_DIR / "check_youtube_runtime.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def supports_option(command, option: str):
    """True or False from `<command> --help`; None when the help could not be read (timeout or launch error)."""
    prefix = [command] if isinstance(command, str) else list(command)
    try:
        result = subprocess.run(prefix + ["--help"], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return option in result.stdout + result.stderr


def yt_dlp_command(js_runtime="auto", *, module_available=None, which=shutil.which, runtimes=None,
                   supports=supports_option):
    """Run yt-dlp the way check_youtube_runtime.py checked it.

    Same interpreter (`-m yt_dlp`) so the EJS solver it reported is the one used,
    plus `--js-runtimes node` when Node is the usable runtime: yt-dlp enables only
    Deno by default, so without the flag a Node-only machine solves nothing.
    """
    if module_available is None:
        module_available = importlib.util.find_spec("yt_dlp") is not None
    if module_available:
        cmd = [sys.executable, "-m", "yt_dlp"]
    else:
        executable = which("yt-dlp")
        if not executable:
            raise SystemExit("yt-dlp is not installed for this Python and not on PATH; see the skill's yt-dlp Setup.")
        print(f"warning: {sys.executable} has no yt_dlp module; using {executable}, which the preflight did not check",
              file=sys.stderr)
        cmd = [executable]
    if js_runtime == "auto":
        if runtimes is None:
            check = load_runtime_check()
            runtimes = {name: check.runtime_version(name) for name in ("deno", "node")}
        usable = [name for name, detail in runtimes.items() if detail.get("available") and detail.get("supported", False)]
        js_runtime = "deno" if "deno" in usable else ("node" if "node" in usable else "none")
    if js_runtime == "node":
        # An old yt-dlp (a PATH copy, or an old module inside this interpreter) rejects the option.
        supported = supports(cmd, "--js-runtimes")
        if supported is False:
            print(f"warning: {' '.join(cmd)} is too old for --js-runtimes, so YouTube challenges cannot use Node; "
                  "run this script with the interpreter check_youtube_runtime.py checked", file=sys.stderr)
            return cmd
        if supported is None:
            print(f"warning: could not read `{' '.join(cmd)} --help` to confirm --js-runtimes; adding it anyway",
                  file=sys.stderr)
        cmd += ["--js-runtimes", "node"]
    return cmd


def video_id_from_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.hostname == "youtu.be":
        video_id = parsed.path.strip("/").split("/")[0]
        if video_id:
            return video_id
    query = parse_qs(parsed.query)
    if "v" in query:
        return query["v"][0]
    match = VIDEO_PATH_RE.match(parsed.path)
    if match:
        return match.group(1)
    raise ValueError(f"Cannot parse video id from URL: {url}")


def safe_filename_from_title(title: str) -> str:
    title = title.replace("/", "／")
    title = re.sub(r"\s+", " ", title).strip()
    title = title.rstrip(". ")
    return title or "untitled"


CELL_SPLIT_RE = re.compile(r"(?<!\\)\|")


def split_cells(line: str) -> list[str]:
    """Table cells; a title may contain an escaped pipe (\\|), which stays inside its cell."""
    body = line.strip()
    body = body[1:] if body.startswith("|") else body
    body = body[:-1] if body.endswith("|") and not body.endswith("\\|") else body
    return [cell.strip().replace("\\|", "|") for cell in CELL_SPLIT_RE.split(body)]


def md_link(name: str, rel_path: str) -> str:
    """Markdown link to the subtitle file; angle brackets keep paths with spaces or parentheses intact."""
    label = name.replace("[", "\\[").replace("]", "\\]")
    target = rel_path if not re.search(r"[\s()<>]", rel_path) else f"<{rel_path}>"
    return f"[{label}]({target})"


def parse_table(table_path: Path) -> list[dict]:
    rows: list[dict] = []
    for line in table_path.read_text(encoding="utf-8").splitlines():
        # Header and separator rows fail the numeric-index check below; a title may contain "---".
        if not line.startswith("|"):
            continue
        cells = split_cells(line)
        if len(cells) not in {5, 6} or not cells[0].isdigit() or not cells[3].startswith(("http://", "https://")):
            continue
        rows.append(
            {
                "index": int(cells[0]),
                "category": cells[1],
                "title": cells[2],
                "url": cells[3],
                "subtitle": cells[4],
                "status": cells[5] if len(cells) == 6 else "",
                "column_count": len(cells),
            }
        )
    return rows


def load_status(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"successes": {}, "failures": {}, "last_run": None}


def save_status(path: Path, status: dict) -> None:
    path.write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")


def row_status(row: dict) -> str:
    """Status text of a row; the legacy 5-column table keeps it in the 字幕 MD cell when no link is there."""
    if row.get("status"):
        return row["status"]
    subtitle = row.get("subtitle", "")
    return "" if subtitle.startswith("[") else subtitle


def is_skipped(status_text: str) -> bool:
    return status_text in SKIP_STATUSES or status_text.endswith(NEEDS_CONFIRM_SUFFIX)


def next_index(rows: list[dict], status: dict) -> int:
    done = {int(k) for k in status.get("successes", {})}
    for row in rows:
        if row["index"] not in done and not is_skipped(row_status(row)):
            return row["index"]
    return 0


def lang_for_row(row: dict, requested: str | None, status: dict | None = None) -> str:
    """--lang, else the code in 字幕狀態 (有 zh-Hant … or 字幕下載失敗（zh-Hant）),
    else the code the last probe recorded in status.json, else zh-TW."""
    if requested:
        return requested
    text = row_status(row)
    for pattern in (STATUS_LANG_RE, FAILED_LANG_RE):
        match = pattern.match(text)
        if match:
            return match.group(1)
    probe_result = ((status or {}).get("probes", {}).get(str(row.get("index")), {}) or {}).get("result", "")
    match = STATUS_LANG_RE.match(probe_result)
    return match.group(1) if match else DEFAULT_LANG


def probe_options(row: dict, cookies: str | None, player_client: str | None) -> list[str]:
    # --print implies --simulate: yt-dlp prints and writes nothing, which is what a probe wants.
    # Never reuse these options to download; add --no-simulate or drop --print for that.
    options = [
        "--write-auto-subs", "--write-subs", "--skip-download",
        "--sub-langs", ",".join(PROBE_LANGS), "--sub-format", "vtt",
        "--sleep-requests", "8",
        "--print", "YTC-LIVE\t%(live_status)s\t%(was_live)s\t%(is_live)s",
        "--print", "YTC-REQ\t%(requested_subtitles)j",
        "--print", "YTC-SUBS\t%(subtitles)l",
        "--print", "YTC-AUTO\t%(automatic_captions)l",
        row["url"],
    ]
    if cookies:
        options[0:0] = ["--cookies-from-browser", cookies]
    if player_client:
        options[0:0] = ["--extractor-args", f"youtube:player_client={player_client}"]
    return options


def _key_list(value: str) -> list[str]:
    value = value.strip()
    return [] if value in {"", "NA"} else [key.strip() for key in value.split(",") if key.strip()]


def parse_probe(stdout: str) -> dict | None:
    """The four YTC- lines yt-dlp printed, or None when they are missing (the probe did not get that far)."""
    found: dict = {}
    for line in stdout.splitlines():
        tag, _, rest = line.partition("\t")
        if tag == "YTC-LIVE":
            parts = rest.split("\t")
            found["live_status"] = parts[0] if parts and parts[0] != "NA" else None
            found["was_live"] = len(parts) > 1 and parts[1] == "True"
            found["is_live"] = len(parts) > 2 and parts[2] == "True"
        elif tag == "YTC-REQ":
            rest = rest.strip()
            try:
                requested = {} if rest in {"", "NA"} else json.loads(rest)
            except json.JSONDecodeError:
                return None
            found["requested"] = sorted(requested) if isinstance(requested, dict) else []
        elif tag == "YTC-SUBS":
            found["manual"] = _key_list(rest)
        elif tag == "YTC-AUTO":
            found["auto"] = _key_list(rest)
    needed = {"live_status", "requested", "manual", "auto"}
    return found if needed <= found.keys() else None


def probe_status(probe: dict, player_client: str | None) -> str:
    if probe["live_status"] in LIVE_STATES or probe["was_live"] or probe["is_live"]:
        return LIVE_STATUS
    requested = probe["requested"]
    if "zh-TW" in requested:
        return "有 zh-TW 字幕／待下載"
    if "zh-Hant" in requested:
        return "有 zh-Hant 中文字幕／待下載"
    for code in ("zh-HK", "zh"):
        if code in requested:
            return f"有 {code} 中文字幕{NEEDS_CONFIRM_SUFFIX}"
    if player_client != "android":
        # The skill only settles "no Chinese" after the Android player client was tried too.
        return ANDROID_RETRY
    if probe["manual"] or probe["auto"]:
        return "有其他語言字幕／無中文字幕"
    return "影片本身無字幕"


def subtitle_label(path: Path, base: str) -> str:
    stem = path.name.removesuffix(".vtt")
    prefix = f"{base}."
    if stem.startswith(prefix):
        return stem.removeprefix(prefix)
    return stem


TIMESTAMP_RE = re.compile(r"^(\d{2}:\d{2}:\d{2})\.\d{3} --> ")
INLINE_TIME_RE = re.compile(r"<\d{2}:\d{2}:\d{2}\.\d{3}>")
TAG_RE = re.compile(r"<[^>]+>")
# NOTE, STYLE and REGION blocks carry no captions; the keyword must stand alone or be followed by whitespace.
NON_CUE_BLOCK_RE = re.compile(r"^(?:NOTE|STYLE|REGION)(?:\s|$)")


def strip_vtt(path: Path) -> list[tuple[str, str]]:
    """(HH:MM:SS, text) per cue, read block by block so caption text such as "2024" or
    "NOTEBOOK …" is kept: only the optional identifier line before the timing line is dropped."""
    rows: list[tuple[str, str]] = []
    text = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n").lstrip("\ufeff")
    blocks = [block.split("\n") for block in re.split(r"\n[ \t]*\n", text) if block.strip()]
    for number, block in enumerate(blocks):
        lines = [line.strip() for line in block]
        if number == 0 and lines[0].startswith("WEBVTT"):
            continue  # header block: WEBVTT, Kind:, Language:
        if NON_CUE_BLOCK_RE.match(lines[0]):
            continue
        timing = next((i for i, line in enumerate(lines) if TIMESTAMP_RE.match(line)), None)
        if timing is None:
            continue
        stamp = TIMESTAMP_RE.match(lines[timing]).group(1)
        parts = []
        for line in lines[timing + 1:]:
            cleaned = TAG_RE.sub("", INLINE_TIME_RE.sub("", line))
            cleaned = " ".join(html.unescape(cleaned).split())
            if cleaned:
                parts.append(cleaned)
        if not parts:
            continue
        caption = " ".join(parts)
        if not rows or rows[-1][1] != caption:
            rows.append((stamp, caption))
    return rows


def run_yt_dlp(
    row: dict,
    raw_dir: Path,
    cookies: str | None,
    timeout: int,
    lang: str,
    player_client: str | None,
    command: list[str],
) -> subprocess.CompletedProcess[str]:
    video_id = video_id_from_url(row["url"])
    base = f"{row['index']:02d}-{video_id}"
    output = str(raw_dir / f"{base}.%(ext)s")
    options = [
        "--ignore-errors",
        "--write-auto-subs",
        "--write-subs",
        "--skip-download",
        "--sub-langs",
        lang,
        "--sub-format",
        "vtt",
        "--sleep-requests",
        "8",
        "--sleep-interval",
        "10",
        "--max-sleep-interval",
        "20",
        "-o",
        output,
        row["url"],
    ]
    if cookies:
        options[0:0] = ["--cookies-from-browser", cookies]
    if player_client:
        options[0:0] = ["--extractor-args", f"youtube:player_client={player_client}"]
    return subprocess.run([*command, *options], text=True, capture_output=True, timeout=timeout)


def write_markdown(row: dict, vtts: list[Path], out_dir: Path) -> Path:
    video_id = video_id_from_url(row["url"])
    base = f"{row['index']:02d}-{video_id}"
    md = out_dir / f"{safe_filename_from_title(row['title'])}.md"
    lines = [
        f"# {row['title']}",
        "",
        f"- Index: `{row['index']:02d}`",
        f"- Category: {row['category']}",
        f"- YouTube: {row['url']}",
        f"- Video ID: `{video_id}`",
        f"- Subtitle sources: {', '.join(f'`{vtt.name}`' for vtt in vtts)}",
        "",
        "## Transcript",
        "",
    ]
    for vtt in vtts:
        label = subtitle_label(vtt, base)
        lines.extend([f"### {label}", ""])
        for ts, text in strip_vtt(vtt):
            lines.append(f"- `{ts}` {text}")
        lines.append("")
    md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return md


def update_table(table_path: Path, index: int, md_value: str | None = None, status_value: str | None = None) -> None:
    lines = table_path.read_text(encoding="utf-8").splitlines()
    out: list[str] = []
    for line in lines:
        if not line.startswith("|"):
            out.append(line)
            continue
        cells = split_cells(line)
        if len(cells) not in {5, 6} or not cells[0].isdigit() or int(cells[0]) != index:
            out.append(line)
            continue
        if md_value is not None:
            cells[4] = md_value
        if len(cells) == 6 and status_value is not None:
            cells[5] = status_value
        elif len(cells) == 5 and status_value is not None and md_value is None and not cells[4].startswith("["):
            # Legacy table: status shares the 字幕 MD cell, so never overwrite an existing link with text.
            cells[4] = status_value
        out.append("| " + " | ".join(cell.replace("|", "\\|") for cell in cells) + " |")
    table_path.write_text("\n".join(out) + "\n", encoding="utf-8")


def report_usage_error(root: Path, started: str, command: list[str], output: str) -> int:
    lines = output.strip().splitlines()
    log = root / "yt-dlp-usage-error.log"
    log.write_text(f"{started}\n{' '.join(command)}\n\n{output}", encoding="utf-8")
    print(lines[-1] if lines else "yt-dlp rejected the command line")
    print("yt-dlp rejected the command itself (exit 2): an option this yt-dlp does not know, or a bad value "
          "such as a missing --cookies file. That is a setup problem, not this video, so 總表.md and "
          f"status.json were left unchanged. Full output: {log}. If the option is unknown, run with the "
          "interpreter check_youtube_runtime.py checked, e.g. python-tools-python.")
    return USAGE_ERROR


def run_probe(row: dict, root: Path, table_path: Path, status: dict, args, started: str) -> int:
    """Probe one row (livestream state and Chinese subtitle list) and write only 字幕狀態."""
    command = yt_dlp_command(args.js_runtime)
    print(f"yt-dlp command: {' '.join(command)}")
    proc = subprocess.run([*command, *probe_options(row, args.cookies, args.player_client)],
                          text=True, capture_output=True, timeout=args.timeout)
    output = proc.stdout + "\n" + proc.stderr
    if proc.returncode == USAGE_ERROR:
        return report_usage_error(root, started, command, output)
    probe = parse_probe(proc.stdout)
    if probe is None:
        new_status = PROBE_RATE_LIMITED if is_rate_limited(output) else PROBE_FAILED
        log_path = root / "raw_subtitles" / f"{row['index']:02d}-{video_id_from_url(row['url'])}.probe-error.log"
        log_path.write_text(output, encoding="utf-8")
        print(f"PROBE FAILED ({new_status}): see {log_path}")
    else:
        new_status = probe_status(probe, args.player_client)
        print(f"PROBE: {new_status} requested={probe['requested']} live_status={probe['live_status']}")
    status.setdefault("probes", {})[str(row["index"])] = {
        "url": row["url"],
        "player_client": args.player_client or "default",
        "result": new_status,
        # Automatic captions list every translation target (150+ codes); keep the count and the Chinese ones.
        "probe": None if probe is None else {
            **{key: value for key, value in probe.items() if key != "auto"},
            "auto_count": len(probe["auto"]),
            "auto_chinese": [key for key in probe["auto"] if key.startswith("zh")],
        },
        "returncode": proc.returncode,
        "checked": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    update_table(table_path, row["index"], None, new_status)
    if new_status == LIVE_STATUS and row.get("subtitle", "").startswith("["):
        print("WARNING: this livestream row still links a subtitle MD; remove that MD and its raw subtitle files, "
              "then clear 字幕 MD, as the skill's livestream rules say.")
    if new_status == ANDROID_RETRY:
        print("Next: rerun this probe with --player-client android before deciding the video has no Chinese subtitles.")
    return 1 if probe is None else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Probe or fetch one Chinese YouTube subtitle from a 總表.md table.")
    parser.add_argument("--table", required=True, type=Path, help="Path to 總表.md")
    parser.add_argument("--index", type=int, help="1-based table index to process")
    parser.add_argument("--next", action="store_true",
                        help="Process the first unfinished table row; skips 已下載, 直播影片, rows with no Chinese "
                             "subtitles and rows waiting for 繁簡 confirmation")
    parser.add_argument("--probe", action="store_true",
                        help="Only probe: write livestream / Chinese-subtitle status into 字幕狀態, download nothing")
    parser.add_argument("--force", action="store_true", help="Fetch even when the row is marked 直播影片")
    parser.add_argument("--cookies", nargs="?", const="chrome:Profile 1", help="Use browser cookies, default chrome:Profile 1")
    parser.add_argument("--from-existing", action="store_true", help="Use existing VTT files without contacting YouTube")
    parser.add_argument("--lang", help="Subtitle language to fetch; default is the code a probe wrote into 字幕狀態 "
                                       "(有 zh-Hant …), else zh-TW")
    parser.add_argument("--player-client", help="Optional yt-dlp YouTube player client, e.g. android, for PO-token or missing-subtitle fallback")
    parser.add_argument("--sleep-after", type=int, default=120, help="Seconds to sleep after one attempt")
    parser.add_argument("--timeout", type=int, default=180, help="yt-dlp timeout in seconds")
    parser.add_argument("--js-runtime", choices=("auto", "deno", "node", "none"), default="auto",
                        help="JS runtime for YouTube challenges; auto picks Deno, else Node, as check_youtube_runtime.py does. "
                             "deno and none add no --js-runtimes flag (yt-dlp then uses its default, Deno); "
                             "node adds --js-runtimes node")
    args = parser.parse_args()
    if args.probe and args.from_existing:
        parser.error("--probe and --from-existing cannot be combined")

    table_path = args.table.resolve()
    root = table_path.parent
    raw_dir = root / "raw_subtitles"
    out_dir = root / "md"
    status_path = root / "status.json"
    raw_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = parse_table(table_path)
    status = load_status(status_path)
    index = args.index or (next_index(rows, status) if args.next else 1)
    row = next((item for item in rows if item["index"] == index), None)
    if not row:
        print("No valid table row to process.")
        return 1

    try:
        video_id = video_id_from_url(row["url"])
    except ValueError as error:
        print(f"#{index}: {error}. Use a watch?v=, youtu.be, /live/, /shorts/ or /embed/ URL in 總表.md.")
        return 1
    base = f"{index:02d}-{video_id}"
    started = time.strftime("%Y-%m-%d %H:%M:%S")
    print(f"Processing #{index}: {row['url']}")

    if args.probe:
        code = run_probe(row, root, table_path, status, args, started)
        if code == USAGE_ERROR:
            return code
        status["last_run"] = time.strftime("%Y-%m-%d %H:%M:%S")
        save_status(status_path, status)
        if args.sleep_after > 0:
            print(f"Sleeping {args.sleep_after}s to avoid rate limits.")
            time.sleep(args.sleep_after)
        return code

    if row_status(row) == LIVE_STATUS and not args.force and not args.from_existing:
        print(f"#{index} is marked {LIVE_STATUS}; livestream rows get no subtitles. Use --force only if the user asked.")
        return 1

    lang = lang_for_row(row, args.lang, status)
    print(f"Language: {lang}")
    if args.from_existing:
        returncode = 0
        output = "Used existing subtitle files.\n"
    else:
        command = yt_dlp_command(args.js_runtime)
        print(f"yt-dlp command: {' '.join(command)}")
        proc = run_yt_dlp(row, raw_dir, args.cookies, args.timeout, lang, args.player_client, command)
        returncode = proc.returncode
        output = proc.stdout + "\n" + proc.stderr
        if returncode == USAGE_ERROR:
            return report_usage_error(root, started, command, output)

    candidates = sorted(raw_dir.glob(f"{base}.{lang}.vtt"))
    exit_code = 0
    if returncode == 0 and candidates:
        old_md = status.get("successes", {}).get(str(index), {}).get("md")
        if old_md and (root / old_md).exists():
            (root / old_md).unlink()
        md = write_markdown(row, candidates, out_dir)
        rel_md = str(md.relative_to(root))
        status.setdefault("successes", {})[str(index)] = {
            "url": row["url"],
            "video_id": video_id,
            "title": row["title"],
            "vtts": [str(path.relative_to(root)) for path in candidates],
            "md": rel_md,
            "started": started,
            "finished": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        status.get("failures", {}).pop(str(index), None)
        update_table(table_path, index, md_link(md.name, rel_md), "已下載")
        print(f"OK: {md}")
    else:
        log_path = raw_dir / f"{base}.error.log"
        log_path.write_text(output, encoding="utf-8")
        status.setdefault("failures", {})[str(index)] = {
            "url": row["url"],
            "video_id": video_id,
            "title": row["title"],
            "error_log": str(log_path.relative_to(root)),
            "returncode": returncode,
            "started": started,
            "finished": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        failure_status = f"有 {lang} 字幕／限流待下載" if is_rate_limited(output) else f"字幕下載失敗（{lang}）"
        update_table(table_path, index, None, failure_status)
        print(f"FAILED: see {log_path}")
        exit_code = 1

    status["last_run"] = time.strftime("%Y-%m-%d %H:%M:%S")
    save_status(status_path, status)

    if args.sleep_after > 0:
        print(f"Sleeping {args.sleep_after}s to avoid rate limits.")
        time.sleep(args.sleep_after)
    # Exit 1 means this video failed (see the log); exit 2 is reserved for a rejected command line.
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_YOUTUBE_TRANSCRIPT_COLLECTOR_SCRIPTS_FETCH_ZH_TW_SUBTITLES_PY_A5E1E6A1D1
chmod +x "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/fetch_zh_tw_subtitles.py"

# youtube-transcript-collector/scripts/tests/test_fetch_command.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/tests/test_fetch_command.py")"
cat > "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/tests/test_fetch_command.py" <<'AGENT_LAZYPACK_YOUTUBE_TRANSCRIPT_COLLECTOR_SCRIPTS_TESTS_TEST_FETCH_COMMAND_PY_7E28CB4F41'
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

MODULE = Path(__file__).resolve().parents[1] / "fetch_zh_tw_subtitles.py"
SPEC = importlib.util.spec_from_file_location("fetch_subtitles", MODULE)
FETCH = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(FETCH)

NODE_ONLY = {"deno": {"available": False}, "node": {"available": True, "supported": True}}
DENO_AND_NODE = {"deno": {"available": True, "supported": True}, "node": {"available": True, "supported": True}}
OLD_NODE = {"deno": {"available": False}, "node": {"available": True, "supported": False}}


class FetchCommandTests(unittest.TestCase):
    def test_node_only_machine_passes_node_runtime(self):
        cmd = FETCH.yt_dlp_command(module_available=True, runtimes=NODE_ONLY, supports=lambda command, option: True)
        self.assertEqual(cmd, [sys.executable, "-m", "yt_dlp", "--js-runtimes", "node"])

    def test_old_module_in_this_interpreter_gets_no_unknown_option(self):
        cmd = FETCH.yt_dlp_command(module_available=True, runtimes=NODE_ONLY, supports=lambda command, option: False)
        self.assertEqual(cmd, [sys.executable, "-m", "yt_dlp"])

    def test_unreadable_help_still_adds_the_option(self):
        cmd = FETCH.yt_dlp_command(module_available=True, runtimes=NODE_ONLY, supports=lambda command, option: None)
        self.assertEqual(cmd[-2:], ["--js-runtimes", "node"])

    def test_supports_option_reads_help_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp) / "yt-dlp"
            fake.write_text("#!/bin/sh\necho '  --js-runtimes RUNTIMES'\n")
            fake.chmod(0o755)
            self.assertTrue(FETCH.supports_option(str(fake), "--js-runtimes"))
            self.assertFalse(FETCH.supports_option([str(fake)], "--no-such-option"))
            self.assertIsNone(FETCH.supports_option(str(Path(tmp) / "missing"), "--js-runtimes"))

    def test_deno_uses_yt_dlp_default(self):
        cmd = FETCH.yt_dlp_command(module_available=True, runtimes=DENO_AND_NODE)
        self.assertEqual(cmd, [sys.executable, "-m", "yt_dlp"])

    def test_unsupported_node_adds_nothing(self):
        cmd = FETCH.yt_dlp_command(module_available=True, runtimes=OLD_NODE)
        self.assertNotIn("--js-runtimes", cmd)

    def test_falls_back_to_path_when_interpreter_lacks_module(self):
        cmd = FETCH.yt_dlp_command("node", module_available=False, which=lambda name: "/opt/bin/yt-dlp",
                                   supports=lambda executable, option: True)
        self.assertEqual(cmd, ["/opt/bin/yt-dlp", "--js-runtimes", "node"])

    def test_old_path_yt_dlp_gets_no_unknown_option(self):
        cmd = FETCH.yt_dlp_command("node", module_available=False, which=lambda name: "/opt/bin/yt-dlp",
                                   supports=lambda executable, option: False)
        self.assertEqual(cmd, ["/opt/bin/yt-dlp"])

    def test_rejected_command_line_leaves_table_and_status_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fake = root / "yt-dlp"
            fake.write_text("#!/bin/sh\necho 'yt-dlp: error: no such option: --js-runtimes' >&2\nexit 2\n")
            fake.chmod(0o755)
            table = root / "總表.md"
            table.write_text(
                "| # | 分類 | 影片標題 | YouTube URL | 字幕 MD | 字幕狀態 |\n"
                "|---:|---|---|---|---|---|\n"
                "| 1 | 測試 | 測試影片 | https://www.youtube.com/watch?v=abc123 |  | 待下載 |\n",
                encoding="utf-8",
            )
            before = table.read_text(encoding="utf-8")
            original_command, original_argv = FETCH.yt_dlp_command, sys.argv
            FETCH.yt_dlp_command = lambda js_runtime: [str(fake)]
            sys.argv = ["fetch", "--table", str(table), "--index", "1", "--sleep-after", "0"]
            try:
                code = FETCH.main()
            finally:
                FETCH.yt_dlp_command, sys.argv = original_command, original_argv
            self.assertEqual(code, FETCH.USAGE_ERROR)
            self.assertEqual(table.read_text(encoding="utf-8"), before)
            status = root / "status.json"
            self.assertTrue(not status.exists()
                            or json.loads(status.read_text(encoding="utf-8")).get("failures", {}) == {})
            self.assertIn("no such option", (root / "yt-dlp-usage-error.log").read_text(encoding="utf-8"))

    def test_missing_everywhere_stops(self):
        with self.assertRaises(SystemExit):
            FETCH.yt_dlp_command("none", module_available=False, which=lambda name: None)

    def test_options_follow_the_command_prefix(self):
        captured = {}

        def fake_run(cmd, **kwargs):
            captured["cmd"] = cmd
            return None

        original = FETCH.subprocess.run
        FETCH.subprocess.run = fake_run
        try:
            row = {"index": 1, "url": "https://www.youtube.com/watch?v=abc123"}
            FETCH.run_yt_dlp(row, Path("/tmp"), "chrome", 5, "zh-TW", "android",
                             [sys.executable, "-m", "yt_dlp", "--js-runtimes", "node"])
        finally:
            FETCH.subprocess.run = original
        cmd = captured["cmd"]
        self.assertEqual(cmd[:5], [sys.executable, "-m", "yt_dlp", "--js-runtimes", "node"])
        self.assertEqual(cmd[5:9], ["--extractor-args", "youtube:player_client=android",
                                    "--cookies-from-browser", "chrome"])
        self.assertEqual(cmd[-1], row["url"])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_YOUTUBE_TRANSCRIPT_COLLECTOR_SCRIPTS_TESTS_TEST_FETCH_COMMAND_PY_7E28CB4F41

# youtube-transcript-collector/scripts/tests/test_probe_and_rows.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/tests/test_probe_and_rows.py")"
cat > "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/tests/test_probe_and_rows.py" <<'AGENT_LAZYPACK_YOUTUBE_TRANSCRIPT_COLLECTOR_SCRIPTS_TESTS_TEST_PROBE_AND_ROWS_PY_830508A29E'
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

MODULE = Path(__file__).resolve().parents[1] / "fetch_zh_tw_subtitles.py"
SPEC = importlib.util.spec_from_file_location("fetch_subtitles_probe", MODULE)
FETCH = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(FETCH)

HEADER = "| # | 分類 | 影片標題 | YouTube URL | 字幕 MD | 字幕狀態 |\n|---:|---|---|---|---|---|\n"


def probe_stdout(live="not_live", was="False", is_live="False", requested="NA", manual="NA", auto="NA"):
    return (f"YTC-LIVE\t{live}\t{was}\t{is_live}\nYTC-REQ\t{requested}\n"
            f"YTC-SUBS\t{manual}\nYTC-AUTO\t{auto}\n")


def fake_yt_dlp(root: Path, body: str) -> Path:
    """A stand-in yt-dlp: body is Python that sees `args` (argv after the program name)."""
    fake = root / "fake-yt-dlp"
    fake.write_text(f"#!{sys.executable}\nimport sys, pathlib\nargs = sys.argv[1:]\n{body}\n", encoding="utf-8")
    fake.chmod(0o755)
    return fake


def run_main(table: Path, fake: Path, *extra: str) -> int:
    original_command, original_argv = FETCH.yt_dlp_command, sys.argv
    FETCH.yt_dlp_command = lambda js_runtime: [str(fake)]
    sys.argv = ["fetch", "--table", str(table), "--sleep-after", "0", *extra]
    try:
        return FETCH.main()
    finally:
        FETCH.yt_dlp_command, sys.argv = original_command, original_argv


class RateLimitTests(unittest.TestCase):
    def test_video_id_containing_429_is_not_a_rate_limit(self):
        output = "[youtube] Extracting URL: https://www.youtube.com/watch?v=ab429cdEFgh\nERROR: Video unavailable"
        self.assertFalse(FETCH.is_rate_limited(output))

    def test_http_429_wording_is_a_rate_limit(self):
        self.assertTrue(FETCH.is_rate_limited("ERROR: Unable to download: HTTP Error 429: Too Many Requests"))
        self.assertTrue(FETCH.is_rate_limited("WARNING: Too Many Requests"))


class ProbeParsingTests(unittest.TestCase):
    def test_parses_all_four_lines(self):
        probe = FETCH.parse_probe(probe_stdout(requested='{"zh-Hant": {"ext": "vtt"}}', manual="zh-Hant",
                                               auto="zh-Hant, ab-zh-Hant"))
        self.assertEqual(probe["requested"], ["zh-Hant"])
        self.assertEqual(probe["manual"], ["zh-Hant"])
        self.assertEqual(probe["auto"], ["zh-Hant", "ab-zh-Hant"])
        self.assertEqual(probe["live_status"], "not_live")

    def test_missing_line_means_probe_did_not_finish(self):
        self.assertIsNone(FETCH.parse_probe("YTC-LIVE\tnot_live\tFalse\tFalse\n"))
        self.assertIsNone(FETCH.parse_probe(""))

    def test_na_values_are_empty(self):
        probe = FETCH.parse_probe(probe_stdout(live="NA"))
        self.assertEqual((probe["requested"], probe["manual"], probe["auto"]), ([], [], []))
        self.assertIsNone(probe["live_status"])

    def test_probe_options_print_and_never_download(self):
        options = FETCH.probe_options({"url": "https://www.youtube.com/watch?v=abc"}, None, "android")
        self.assertIn("--skip-download", options)
        self.assertNotIn("--no-simulate", options)
        self.assertEqual(options[:2], ["--extractor-args", "youtube:player_client=android"])
        self.assertEqual(options[options.index("--sub-langs") + 1], "zh-TW,zh-Hant,zh-HK,zh")


class ProbeStatusTests(unittest.TestCase):
    def status(self, player_client=None, **kwargs):
        return FETCH.probe_status(FETCH.parse_probe(probe_stdout(**kwargs)), player_client)

    def test_livestream_wins(self):
        self.assertEqual(self.status(live="was_live", requested='{"zh-TW": {}}'), "直播影片")
        self.assertEqual(self.status(live="post_live"), "直播影片")
        self.assertEqual(self.status(live="NA", was="True"), "直播影片")

    def test_language_priority(self):
        self.assertEqual(self.status(requested='{"zh-Hant": {}, "zh-TW": {}}'), "有 zh-TW 字幕／待下載")
        self.assertEqual(self.status(requested='{"zh-Hant": {}, "zh": {}}'), "有 zh-Hant 中文字幕／待下載")

    def test_bare_zh_is_chinese_but_needs_confirmation(self):
        self.assertEqual(self.status(requested='{"zh": {}}', manual="zh, en"), "有 zh 中文字幕／待確認繁簡")
        self.assertEqual(self.status(requested='{"zh-HK": {}}'), "有 zh-HK 中文字幕／待確認繁簡")

    def test_no_chinese_on_web_client_asks_for_android_retry(self):
        self.assertEqual(self.status(manual="en"), FETCH.ANDROID_RETRY)
        self.assertEqual(self.status(), FETCH.ANDROID_RETRY)

    def test_android_settles_the_final_status(self):
        self.assertEqual(self.status("android", manual="en"), "有其他語言字幕／無中文字幕")
        self.assertEqual(self.status("android", auto="en"), "有其他語言字幕／無中文字幕")
        self.assertEqual(self.status("android"), "影片本身無字幕")


class RowTests(unittest.TestCase):
    def test_next_skips_finished_live_and_blocked_rows(self):
        rows = [
            {"index": 1, "subtitle": "", "status": "直播影片"},
            {"index": 2, "subtitle": "", "status": "影片本身無字幕"},
            {"index": 3, "subtitle": "", "status": "有 zh 中文字幕／待確認繁簡"},
            {"index": 4, "subtitle": "直播影片", "status": ""},
            {"index": 5, "subtitle": "", "status": "有 zh-Hant 中文字幕／待下載"},
        ]
        self.assertEqual(FETCH.next_index(rows, {"successes": {}}), 5)
        self.assertEqual(FETCH.next_index(rows, {"successes": {"5": {}}}), 0)

    def test_lang_comes_from_probe_status(self):
        self.assertEqual(FETCH.lang_for_row({"status": "有 zh-Hant 中文字幕／待下載"}, None), "zh-Hant")
        self.assertEqual(FETCH.lang_for_row({"status": "有 zh-Hant 中文字幕／待下載"}, "zh-TW"), "zh-TW")
        self.assertEqual(FETCH.lang_for_row({"status": "待下載"}, None), "zh-TW")

    def test_escaped_pipe_and_dashes_in_title(self):
        with tempfile.TemporaryDirectory() as tmp:
            table = Path(tmp) / "總表.md"
            table.write_text(HEADER + "| 1 | 教學 | EP1 \\| 開場 --- 介紹 | https://www.youtube.com/watch?v=abc |  | 待探測 |\n",
                             encoding="utf-8")
            rows = FETCH.parse_table(table)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["title"], "EP1 | 開場 --- 介紹")
            FETCH.update_table(table, 1, FETCH.md_link("EP1 | 開場.md", "md/EP1 | 開場.md"), "已下載")
            text = table.read_text(encoding="utf-8")
            self.assertIn("EP1 \\| 開場 --- 介紹", text)
            self.assertIn("[EP1 \\| 開場.md](<md/EP1 \\| 開場.md>) | 已下載 |", text)
            self.assertEqual(FETCH.parse_table(table)[0]["subtitle"], "[EP1 | 開場.md](<md/EP1 | 開場.md>)")

    def test_link_without_spaces_stays_plain(self):
        self.assertEqual(FETCH.md_link("a.md", "md/a.md"), "[a.md](md/a.md)")
        self.assertEqual(FETCH.md_link("a b.md", "md/a b.md"), "[a b.md](<md/a b.md>)")

    def test_legacy_table_keeps_existing_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            table = Path(tmp) / "總表.md"
            table.write_text("| 1 | 測試 | 影片 | https://www.youtube.com/watch?v=abc | [影片.md](md/影片.md) |\n",
                             encoding="utf-8")
            FETCH.update_table(table, 1, None, "字幕下載失敗")
            self.assertIn("[影片.md](md/影片.md)", table.read_text(encoding="utf-8"))


class MainTests(unittest.TestCase):
    def make_table(self, root: Path, status_text: str, video_id: str = "abc123") -> Path:
        table = root / "總表.md"
        table.write_text(HEADER + f"| 1 | 測試 | 測試影片 | https://www.youtube.com/watch?v={video_id} |  | {status_text} |\n",
                         encoding="utf-8")
        return table

    def test_probe_writes_status_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            table = self.make_table(root, "待探測")
            out = probe_stdout(requested='{"zh-Hant": {"ext": "vtt"}}', manual="zh-Hant", auto="zh-Hant, en-zh-Hant, ja")
            fake = fake_yt_dlp(root, f"assert '--print' in args and '--skip-download' in args\nprint({out!r}, end='')")
            self.assertEqual(run_main(table, fake, "--index", "1", "--probe"), 0)
            text = table.read_text(encoding="utf-8")
            self.assertIn("|  | 有 zh-Hant 中文字幕／待下載 |", text)
            status = json.loads((root / "status.json").read_text(encoding="utf-8"))
            self.assertEqual(status["probes"]["1"]["result"], "有 zh-Hant 中文字幕／待下載")
            self.assertEqual(status["probes"]["1"]["probe"]["auto_count"], 3)
            self.assertEqual(status["probes"]["1"]["probe"]["auto_chinese"], ["zh-Hant"])
            self.assertNotIn("auto", status["probes"]["1"]["probe"])
            self.assertEqual(list((root / "md").iterdir()), [])
            self.assertEqual(list((root / "raw_subtitles").iterdir()), [])

    def test_probe_rate_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            table = self.make_table(root, "待探測")
            fake = fake_yt_dlp(root, "sys.stderr.write('ERROR: HTTP Error 429: Too Many Requests\\n'); sys.exit(1)")
            self.assertEqual(run_main(table, fake, "--index", "1", "--probe"), 1)
            self.assertIn("字幕探測限流／稍後重試", table.read_text(encoding="utf-8"))

    def test_probe_usage_error_leaves_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            table = self.make_table(root, "待探測")
            before = table.read_text(encoding="utf-8")
            fake = fake_yt_dlp(root, "sys.stderr.write('yt-dlp: error: no such option\\n'); sys.exit(2)")
            self.assertEqual(run_main(table, fake, "--index", "1", "--probe"), FETCH.USAGE_ERROR)
            self.assertEqual(table.read_text(encoding="utf-8"), before)

    def test_livestream_row_is_not_fetched(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            table = self.make_table(root, "直播影片")
            fake = fake_yt_dlp(root, "raise SystemExit('must not be called')")
            self.assertEqual(run_main(table, fake, "--index", "1"), 1)
            self.assertIn("| 直播影片 |", table.read_text(encoding="utf-8"))

    def test_fetch_uses_probed_language(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            table = self.make_table(root, "有 zh-Hant 中文字幕／待下載")
            body = ("langs = args[args.index('--sub-langs') + 1]\n"
                    "out = args[args.index('-o') + 1].replace('%(ext)s', langs + '.vtt')\n"
                    "pathlib.Path(out).write_text('WEBVTT\\n\\n00:00:01.000 --> 00:00:02.000\\n你好\\n', encoding='utf-8')")
            fake = fake_yt_dlp(root, body)
            self.assertEqual(run_main(table, fake, "--index", "1"), 0)
            self.assertTrue((root / "raw_subtitles" / "01-abc123.zh-Hant.vtt").exists())
            self.assertIn("[測試影片.md](md/測試影片.md) | 已下載", table.read_text(encoding="utf-8"))
            self.assertTrue((root / "md" / "測試影片.md").exists())

    def test_failure_with_429_in_video_id_is_not_rate_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            table = self.make_table(root, "有 zh-TW 字幕／待下載", video_id="ab429cdEFgh")
            fake = fake_yt_dlp(root, "print('[youtube] ab429cdEFgh: Downloading webpage'); "
                                     "sys.stderr.write('ERROR: Video unavailable\\n'); sys.exit(1)")
            self.assertEqual(run_main(table, fake, "--index", "1"), 1)
            self.assertIn("| 字幕下載失敗（zh-TW） |", table.read_text(encoding="utf-8"))


class ReviewFixTests(unittest.TestCase):
    def make_table(self, root: Path, status_text: str, url: str = "https://www.youtube.com/watch?v=abc123") -> Path:
        table = root / "總表.md"
        table.write_text(HEADER + f"| 1 | 測試 | 測試影片 | {url} |  | {status_text} |\n", encoding="utf-8")
        return table

    def test_failed_download_keeps_language_for_the_rerun(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            table = self.make_table(root, "有 zh-Hant 中文字幕／待下載")
            failing = fake_yt_dlp(root, "sys.stderr.write('ERROR: Unable to download\\n'); sys.exit(1)")
            self.assertEqual(run_main(table, failing, "--index", "1"), 1)
            self.assertIn("| 字幕下載失敗（zh-Hant） |", table.read_text(encoding="utf-8"))
            seen = root / "langs.txt"
            recorder = fake_yt_dlp(root, f"pathlib.Path({str(seen)!r}).write_text(args[args.index('--sub-langs') + 1])")
            run_main(table, recorder, "--index", "1")
            self.assertEqual(seen.read_text(), "zh-Hant")

    def test_language_falls_back_to_recorded_probe(self):
        row = {"index": 3, "status": "字幕下載失敗"}
        status = {"probes": {"3": {"result": "有 zh-Hant 中文字幕／待下載"}}}
        self.assertEqual(FETCH.lang_for_row(row, None, status), "zh-Hant")
        self.assertEqual(FETCH.lang_for_row(row, None, {}), "zh-TW")

    def test_next_waits_for_another_probe(self):
        rows = [{"index": i, "subtitle": "", "status": s} for i, s in
                enumerate([FETCH.ANDROID_RETRY, "字幕探測限流／稍後重試", "字幕探測失敗", "有 zh-TW 字幕／待下載"], 1)]
        self.assertEqual(FETCH.next_index(rows, {}), 4)

    def test_probe_success_exits_zero_and_failure_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            table = self.make_table(root, "待探測")
            broken = fake_yt_dlp(root, "print('garbage'); sys.exit(1)")
            self.assertEqual(run_main(table, broken, "--index", "1", "--probe"), 1)
            self.assertIn("| 字幕探測失敗 |", table.read_text(encoding="utf-8"))

    def test_live_shorts_embed_urls(self):
        for url in ("https://www.youtube.com/live/abcdefghijk", "https://www.youtube.com/shorts/abcdefghijk?feature=share",
                    "https://www.youtube.com/embed/abcdefghijk", "https://m.youtube.com/watch?v=abcdefghijk",
                    "https://youtu.be/abcdefghijk?t=3"):
            self.assertEqual(FETCH.video_id_from_url(url), "abcdefghijk", url)
        with self.assertRaises(ValueError):
            FETCH.video_id_from_url("https://www.youtube.com/@channel/videos")

    def test_unparseable_url_exits_one_without_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            table = self.make_table(root, "待下載", url="https://www.youtube.com/@channel")
            fake = fake_yt_dlp(root, "raise SystemExit('must not be called')")
            self.assertEqual(run_main(table, fake, "--index", "1"), 1)

    def test_vtt_keeps_numeric_and_note_like_captions(self):
        with tempfile.TemporaryDirectory() as tmp:
            vtt = Path(tmp) / "a.vtt"
            vtt.write_text("WEBVTT\nKind: captions\nLanguage: zh-Hant\n\nNOTE 這是註解\n不是字幕\n\n"
                           "1\n00:00:01.000 --> 00:00:02.000\n2024\n\n"
                           "intro\n00:00:02.000 --> 00:00:03.000 align:start\n１００\n\n"
                           "00:00:03.000 --> 00:00:04.000\nNOTEBOOK 很好用\n\n"
                           "00:00:04.000 --> 00:00:05.000\nNOTEBOOK 很好用\n\n"
                           "00:00:05.000 --> 00:00:06.000\n<c>大家</c>好 &amp; <00:00:05.500>歡迎\n", encoding="utf-8")
            self.assertEqual(FETCH.strip_vtt(vtt), [("00:00:01", "2024"), ("00:00:02", "１００"),
                                                    ("00:00:03", "NOTEBOOK 很好用"), ("00:00:05", "大家好 & 歡迎")])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_YOUTUBE_TRANSCRIPT_COLLECTOR_SCRIPTS_TESTS_TEST_PROBE_AND_ROWS_PY_830508A29E

# youtube-transcript-collector/scripts/tests/test_youtube_runtime.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/tests/test_youtube_runtime.py")"
cat > "{{SYNC_ROOT}}/skills/youtube-transcript-collector/scripts/tests/test_youtube_runtime.py" <<'AGENT_LAZYPACK_YOUTUBE_TRANSCRIPT_COLLECTOR_SCRIPTS_TESTS_TEST_YOUTUBE_RUNTIME_PY_D373E51119'
import importlib.util
from pathlib import Path
import unittest

MODULE = Path(__file__).resolve().parents[1] / "check_youtube_runtime.py"
SPEC = importlib.util.spec_from_file_location("youtube_runtime", MODULE)
RUNTIME = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNTIME)


class RuntimeTests(unittest.TestCase):
    def test_missing_solver_is_not_a_download_failure(self):
        report = RUNTIME.build_report({"yt-dlp": "test", "yt-dlp-ejs": None}, {"node": {"available": True, "supported": True}})
        self.assertEqual(report["status"], "needs-review")
        self.assertEqual(report["selected_runtime"], "node")

    def test_solver_and_runtime_only_allow_a_trial(self):
        report = RUNTIME.build_report({"yt-dlp": "test", "yt-dlp-ejs": "test"}, {"deno": {"available": True, "supported": True}})
        self.assertEqual(report["status"], "ready-for-trial")

    def test_solver_without_runtime_is_incomplete(self):
        report = RUNTIME.build_report({"yt-dlp": "test", "yt-dlp-ejs": "test"}, {"node": {"available": False}})
        self.assertEqual(report["status"], "needs-review")

    def test_old_runtime_is_not_ready(self):
        report = RUNTIME.build_report({"yt-dlp": "test", "yt-dlp-ejs": "test"}, {"node": {"available": True, "supported": False}})
        self.assertEqual(report["status"], "needs-review")


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_YOUTUBE_TRANSCRIPT_COLLECTOR_SCRIPTS_TESTS_TEST_YOUTUBE_RUNTIME_PY_D373E51119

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
  printf '%s\n' "youtube-transcript-collector：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "youtube-transcript-collector：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "youtube-transcript-collector：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "youtube-transcript-collector：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/youtube-transcript-collector/SKILL.md" && echo "youtube-transcript-collector installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
